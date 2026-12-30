===================
認証・セッションAPI
===================

概要
====

v2 API はセッションベースの認証を採用しています。
ログインは ``POST /auth/login`` で行い、成功するとセッションが確立され、CSRF トークンが発行されます。

状態を変更するリクエスト（ ``POST`` ）には、 ``X-Fess-CSRF-Token`` ヘッダーが必要です。
CSRF トークンの取得方法やローテーションの仕組み、共通のレスポンスエンベロープおよびエラーモデルについては :doc:`api-overview` を参照してください。

このページでは以下の4つのエンドポイントを説明します。

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: エンドポイント一覧
   :header-rows: 1
   :widths: 25 15 60

   * - エンドポイント
     - メソッド
     - 説明
   * - ``/auth/me``
     - GET
     - 現在の認証済みユーザーを取得します。
   * - ``/auth/login``
     - POST
     - ユーザー名とパスワードでログインします。
   * - ``/auth/logout``
     - POST
     - ログアウトします（冪等）。
   * - ``/auth/password``
     - POST
     - 現在のユーザーのパスワードを変更します。

.. _api-auth-userpayload:

共通のユーザー情報 (UserPayload)
================================

``GET /auth/me`` および ``POST /auth/login`` のレスポンスに含まれるユーザー情報は、共通の ``UserPayload`` 構造で返されます。
すべての配列フィールドは非 null であり、値がない場合は空配列が返されます。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: UserPayload
   :header-rows: 1
   :widths: 25 15 60

   * - フィールド
     - 型
     - 説明
   * - ``user_id``
     - string
     - ユーザーID。（必須）
   * - ``username``
     - string
     - SPA のアカウントメニュー用の表示ユーザー名。現状は ``user_id`` と同じ値ですが、将来バックエンドが独立して提供する可能性があります。（必須）
   * - ``name``
     - string
     - SPA のアカウントメニュー用の表示名。現状は ``user_id`` と同じ値です。（必須）
   * - ``roles``
     - string[]
     - ユーザーのロールの配列。（必須）
   * - ``groups``
     - string[]
     - ユーザーのグループの配列。（必須）
   * - ``permissions``
     - string[]
     - ユーザーのパーミッションの配列。（必須）
   * - ``editable``
     - boolean
     - ユーザー情報が編集可能かどうか。（必須）
   * - ``admin``
     - boolean
     - ユーザーが、設定済みの ``authentication.admin.roles`` のいずれかを持つとき ``true`` になります。SPA の「Administration」項目の表示を制御します。（必須）
   * - ``permission_state``
     - string
     - ユーザーのグループ・ロールの権限がどこまで解決されているか（ ``RESOLVED`` ・ ``PENDING`` ・ ``FAILED`` ）。 ``PENDING`` （解決中）と ``FAILED`` （失敗、または一部のみ解決）は、ユーザーが本来より少ない権限しか持たず、検索で本来見えるはずの文書が見えない可能性があることを示します。（必須）

認証状態の取得
==============

リクエスト
----------

==================  ====================================================
HTTPメソッド         GET
エンドポイント        ``/api/v2/auth/me``
==================  ====================================================

現在の認証済みユーザーを取得します。
匿名の呼び出しに対してはエラーにはならず、 ``authenticated: false`` を返します。
認証済みのときは ``user`` が :ref:`UserPayload <api-auth-userpayload>` を持ちます。

レスポンス
----------

成功時（HTTP 200）には、以下のような共通エンベロープ形式のレスポンスが返ります（認証済みの例）。

.. code-block:: json

    {
      "response": {
        "status": 0,
        "authenticated": true,
        "user": {
          "user_id": "taro",
          "username": "taro",
          "name": "taro",
          "roles": ["admin"],
          "groups": [],
          "permissions": ["1taro"],
          "editable": true,
          "admin": true,
          "permission_state": "RESOLVED"
        }
      }
    }

``response`` の各要素については以下の通りです。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: レスポンス情報
   :header-rows: 1
   :widths: 25 15 60

   * - フィールド
     - 型
     - 説明
   * - ``authenticated``
     - boolean
     - 認証済みかどうか。（必須）
   * - ``user``
     - object
     - :ref:`UserPayload <api-auth-userpayload>` 。 ``authenticated`` が ``true`` のときのみ存在します。

エラーレスポンス
----------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス
   :header-rows: 1
   :widths: 25 75

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - デコードできないリクエストパラメーター（ ``?q=%ff`` など）が指定された場合。 ``error.code`` は ``invalid_request`` です。
   * - 405 Method Not Allowed
     - サポートされていない HTTP メソッドが指定された場合。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。

ログイン
========

リクエスト
----------

==================  ====================================================
HTTPメソッド         POST
エンドポイント        ``/api/v2/auth/login``
==================  ====================================================

ユーザー名とパスワードでログインします。
ログイン成功時には、サーブレットのセッションIDがローテーションされ、新しい CSRF トークンが発行されます。また、同じ呼び出し元 IP とユーザー名の組でそれまでに失敗した試行の記録（ユーザー単位のバケット）はクリアされます。IP 単位のバケットは、同じ IP から他のユーザーに対して行われた試行も数えているためクリアされず、この試行が消費した 1 回分だけが戻されます。

レート制限は、呼び出し元 IP 単位とユーザー単位の2系統で行われます。IP 単位の上限を超えた場合は ``429 Too Many Requests`` を返し、 ``Retry-After`` ヘッダー（秒）を付与します。ユーザー単位の上限を超えた場合は、カウンターの状態が外部から推測されることを防ぐため、認証情報が不正な場合と同じ ``401 Unauthorized`` を（ ``Retry-After`` なしで）返します。

既に認証済みのセッションでもショートサーキットせず、渡された資格情報は常に検証されます。

``return_to`` は ``^/[A-Za-z0-9_\-/.?&=%:@+~#*!,;]*$`` に一致する相対パスでなければなりません。
さらに、プロトコル相対（先頭 ``//`` ）のパスや ASCII 制御文字を含むパスは拒否され、エコーされるレスポンスから無言で除去されます。

.. note::

   このエンドポイントは **CSRF の対象外** です（ログイン前にトークンが存在しないため）。

.. note::

   他の状態変更エンドポイントと異なり、このエンドポイントは過大なリクエストボディや非対応の ``Content-Type`` を ``400 invalid_request`` にまとめます（他のエンドポイントは ``413`` / ``415`` を返します）。

.. note::

   ログインとパスワード変更のレート制限は、以下のプロパティで設定できます（かっこ内は既定値）。

   - ``theme.api.login.rate.limit.per.ip.per.minute`` （ ``10`` ）: IP アドレス単位の毎分あたりの試行回数上限。 ``/auth/login`` と、ログインフォームの ``POST /login/login`` の両方に適用され、両者は同じバケットを共有します。
   - ``theme.api.login.rate.limit.per.user.per.minute`` （ ``5`` ）: ユーザー単位の毎分あたりの試行回数上限。 ``/auth/login`` と ``POST /login/login`` （呼び出し元 IP とユーザー名の組ごとに同じバケットを共有）、および ``/auth/password`` に適用されます。ログインでは、ユーザー名の大文字と小文字を区別せずに数えます（ ``alice`` と ``Alice`` は同じバケットを共有します）。
   - ``theme.api.login.lockout.seconds`` （ ``900`` ）: 上限を超えた後のロックアウト時間（秒）。 ``Retry-After`` ヘッダーの値として返されます。

   ログインフォーム（ ``POST /login/login`` ）は ``/auth/login`` と同じバケットとロックアウトを共有しているため、フォームでの失敗も ``/auth/login`` の上限に数えられ、その逆も同様です。フォームで上限を超えた場合は、 ``429`` ではなく通常のログインエラーとして扱われます。

   ``rate.limit.trusted.proxies`` （既定値は ``127.0.0.1,::1`` ）に含まれないリバースプロキシの背後では、すべてのクライアントが同じ IP アドレス（プロキシのアドレス）として扱われます。そのため、失敗したログインが続くと、ロックアウト時間の間、全ユーザーがログインできなくなる場合があります。プロキシのアドレスを ``rate.limit.trusted.proxies`` に追加し、 ``X-Forwarded-For`` から実際のクライアント IP が使われるようにしてください。

リクエストボディ (LoginRequest)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Content-Type は ``application/json`` （文字コードは UTF-8）です。リクエストボディの上限は 4 KiB です。

.. tabularcolumns:: |p{3cm}|p{2cm}|p{2cm}|p{7cm}|
.. list-table:: LoginRequest
   :header-rows: 1
   :widths: 20 12 12 56

   * - フィールド
     - 型
     - 必須
     - 説明
   * - ``username``
     - string
     - はい
     - ユーザー名。 ``minLength`` は1です。
   * - ``password``
     - string
     - はい
     - パスワード。 ``minLength`` は1です。
   * - ``return_to``
     - string
     - いいえ
     - ログイン後のリダイレクト先。上記パターンに一致する相対パスである必要があります。

リクエスト例:

.. code-block:: json

    {
      "username": "taro",
      "password": "secret",
      "return_to": "/search"
    }

レスポンス
----------

成功時（HTTP 200, LoginResponse）には、以下のような共通エンベロープ形式のレスポンスが返ります。

.. code-block:: json

    {
      "response": {
        "status": 0,
        "user": {
          "user_id": "taro",
          "username": "taro",
          "name": "taro",
          "roles": ["admin"],
          "groups": [],
          "permissions": ["1taro"],
          "editable": true,
          "admin": true,
          "permission_state": "RESOLVED"
        },
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f",
        "return_to": "/search"
      }
    }

``response`` の各要素については以下の通りです。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: レスポンス情報
   :header-rows: 1
   :widths: 25 15 60

   * - フィールド
     - 型
     - 説明
   * - ``user``
     - object
     - :ref:`UserPayload <api-auth-userpayload>` 。
   * - ``csrf_token``
     - string
     - 新しいセッションに紐づく新規 CSRF トークン。（必須）
   * - ``return_to``
     - string
     - リクエスト値が許可リストを通過した場合のみエコーされます。
   * - ``password_change_required``
     - boolean
     - ログインに使ったパスワードが ``password.invalid.admin.passwords`` に含まれる場合にだけ、 ``true`` で返します。ローカルユーザーのセッションは、パスワードを変更するまでほかの操作ができません（ :ref:`api-password-change-required` を参照）。

エラーレスポンス
----------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス
   :header-rows: 1
   :widths: 25 75

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - リクエストが不正な場合（過大なリクエストボディや非対応の ``Content-Type`` を含む）。
   * - 401 Unauthorized
     - 認証情報が不正な場合。
   * - 403 Forbidden
     - ``Origin`` （または ``Referer`` ）ヘッダーが許可されていないオリジンを示し、クロスサイトのリクエストとしてブロックされた場合。状態を変更するリクエスト共通の基本チェックで、ログインに不要な CSRF トークンとは別のものです。
   * - 405 Method Not Allowed
     - サポートされていない HTTP メソッドが指定された場合。
   * - 429 Too Many Requests
     - レート制限を超えた場合。 ``Retry-After`` ヘッダーに待機すべき秒数が示されます。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。
   * - 503 Service Unavailable
     - 検索エンジンがリクエストを処理できなかった場合（到達できない、または処理能力の不足で拒否された場合）。 ``error.code`` は ``service_unavailable`` で、待つべき秒数（ ``5`` ）を示す ``Retry-After`` ヘッダーが付きます。リクエストに問題はないため、しばらく待って再試行してください。

ログアウト
==========

リクエスト
----------

==================  ====================================================
HTTPメソッド         POST
エンドポイント        ``/api/v2/auth/logout``
==================  ====================================================

ログアウトします。この操作は冪等であり、アクティブなセッションがなくても no-op となりエラーにはなりません。常に ``ok: true`` を返します。

``X-Fess-CSRF-Token`` ヘッダーが必要です。

レスポンス
----------

成功時（HTTP 200, OkResponse）には、以下のような共通エンベロープ形式のレスポンスが返ります。

.. code-block:: json

    {
      "response": {
        "status": 0,
        "ok": true
      }
    }

``response`` の各要素については以下の通りです。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: レスポンス情報
   :header-rows: 1
   :widths: 25 15 60

   * - フィールド
     - 型
     - 説明
   * - ``ok``
     - boolean
     - 常に ``true`` です。（必須）

エラーレスポンス
----------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス
   :header-rows: 1
   :widths: 25 75

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - デコードできないリクエストパラメーター（ ``?q=%ff`` など）が指定された場合。 ``error.code`` は ``invalid_request`` です。
   * - 403 Forbidden
     - CSRF トークンが欠落・失効している場合。
   * - 405 Method Not Allowed
     - POST 以外のメソッドが指定された場合。 ``Allow: POST`` ヘッダーが付与されます。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。

パスワード変更
==============

リクエスト
----------

==================  ====================================================
HTTPメソッド         POST
エンドポイント        ``/api/v2/auth/password``
==================  ====================================================

現在のユーザーのパスワードを変更します。
``current_password`` を検証し、 ``new_password`` に設定済みのパスワードポリシーを適用し、現在のセッションを無効化し、 ``re_login_required: true`` で SPA にログインページへのリダイレクトを促します。

セッションがサーバー側で破棄されるため ``csrf_token`` は返りません。SPA は再認証後に新しいトークンを取得する必要があります。

``X-Fess-CSRF-Token`` ヘッダーが必要です。

このエンドポイントにはユーザー単位のレート制限が適用され、上限を超えた場合は ``Retry-After`` ヘッダー付きで ``429 Too Many Requests`` を返します（設定はログインと共通です）。

同じローカルユーザーの、同じ ``current_password`` を持つ 2 つのリクエストが同時に届いた場合、パスワードを変更するのは先に処理された 1 つだけです。後から処理されたリクエストは ``409`` （ ``conflict`` ）を返し、パスワードを変更しません。これは保存されているローカルユーザーのパスワードとの照合です。ディレクトリ（LDAP）でログインするユーザーでは、現在のパスワードをローカルのハッシュとは照合せず、パスワードはディレクトリで変更されるため、同時に届いた 2 つのリクエストが両方成功することがあります。

リクエストボディ (PasswordChangeRequest)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Content-Type は ``application/json`` （文字コードは UTF-8）です。リクエストボディの上限は 4 KiB です。

.. tabularcolumns:: |p{3.5cm}|p{2cm}|p{2cm}|p{6.5cm}|
.. list-table:: PasswordChangeRequest
   :header-rows: 1
   :widths: 22 12 12 54

   * - フィールド
     - 型
     - 必須
     - 説明
   * - ``current_password``
     - string
     - はい
     - 現在のパスワード。 ``minLength`` は1です。
   * - ``new_password``
     - string
     - はい
     - 新しいパスワード。設定済みのパスワードポリシー（既定では最小8文字）を満たす必要があります。 ``minLength`` は1です。
   * - ``confirm_password``
     - string
     - はい
     - 確認用のパスワード。 ``new_password`` と一致する必要があります。 ``minLength`` は1です。

レスポンス
----------

成功時（HTTP 200）には、以下のような共通エンベロープ形式のレスポンスが返ります。

.. code-block:: json

    {
      "response": {
        "status": 0,
        "ok": true,
        "re_login_required": true
      }
    }

``response`` の各要素については以下の通りです。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: レスポンス情報
   :header-rows: 1
   :widths: 25 15 60

   * - フィールド
     - 型
     - 説明
   * - ``ok``
     - boolean
     - 常に ``true`` です。（必須）
   * - ``re_login_required``
     - boolean
     - 常に ``true`` です。現在のセッションはサーバー側で無効化済みです。SPA はログインページへリダイレクトして、新しいセッションと CSRF トークンを取得しなければなりません。（必須）

エラーレスポンス
----------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス
   :header-rows: 1
   :widths: 25 75

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - リクエストが不正な場合。
   * - 401 Unauthorized
     - 認証が必要、または ``current_password`` が不正な場合。
   * - 403 Forbidden
     - CSRF トークンが欠落・失効している場合。
   * - 405 Method Not Allowed
     - サポートされていない HTTP メソッドが指定された場合。
   * - 409 Conflict
     - ``current_password`` を検証した後に別のリクエストがローカルユーザーのパスワードを変更したため（たとえば同じ ``current_password`` の 2 つのリクエストを同時に送った場合）、何も変更されなかった場合。 ``error.code`` は ``conflict`` です。現在のパスワードを確認してやり直してください。
   * - 413 Payload Too Large
     - リクエストボディがサイズ上限を超えた場合。
   * - 415 Unsupported Media Type
     - サポートされていない ``Content-Type`` の場合。
   * - 429 Too Many Requests
     - レート制限を超えた場合。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。
   * - 503 Service Unavailable
     - 検索エンジンがリクエストを処理できなかった場合（到達できない、または処理能力の不足で拒否された場合）。 ``error.code`` は ``service_unavailable`` で、待つべき秒数（ ``5`` ）を示す ``Retry-After`` ヘッダーが付きます。リクエストに問題はないため、しばらく待って再試行してください。設定インデックスやユーザーインデックスの再構築中は、変更のリクエストもこのコードで拒否します（ ``error.details.reason`` は ``rebuild_in_progress`` ）。再構築は ``Retry-After`` の秒数より長くかかることがあります。
