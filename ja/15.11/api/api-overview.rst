=========
APIの概要
=========


|Fess| の提供するAPI
====================

このドキュメントでは、 |Fess| が提供する Web API (v2) について説明します。
APIを利用することで、既存のウェブシステムやシングルページアプリケーション (SPA) などからも、 |Fess| を検索サーバーとして利用できます。

.. note::

   |Fess| 15.7 では、API が **v2** に刷新されました。従来の ``/api/v1`` の
   JSON 検索 API およびチャット API は廃止され、 ``/api/v2`` に統合されています。
   ``/api/v1`` を利用していたクライアントは ``/api/v2`` へ移行してください。

ベースURL
=========

|Fess| の v2 API エンドポイントは以下のベースURLで提供されます。

::

    http://<Server Name>/api/v2/

例えば、ローカル環境で動作している場合は次のようになります。

::

    http://localhost:8080/api/v2/

レスポンスエンベロープ
======================

v2 のすべての JSON レスポンスは、共通のエンベロープ構造で返されます。

::

    {
      "response": {
        "status": 0,
        ...
      }
    }

``response.status`` は処理結果を表し、v1 の規約を踏襲しています。

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: status の値

   * - 0
     - 成功
   * - 1
     - クライアントエラー
   * - 9
     - システムエラー

表: status の値

なお、 ``response.status >= 1`` であることと HTTP ステータスコードが ``400`` 以上であることは常に一致します。

フィールド名
------------

リクエストボディ・レスポンスボディ・SSE イベントデータを含め、すべての JSON のキーは ``snake_case`` で統一されています。

エラーレスポンス
================

エラー時には、エンベロープに ``error`` オブジェクトが追加されます。

::

    {
      "response": {
        "status": 1,
        "error": {
          "code": "invalid_request",
          "message": "..."
        }
      }
    }

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: error の要素

   * - code
     - 安定したエラーコード（ ``snake_case`` ）。クライアントはこの値を基にローカライズすることを推奨します。
   * - message
     - 人間が読めるエラーメッセージ。検索パラメーターやタグ API の入力を拒否するメッセージなど、翻訳が用意されているメッセージは ``Accept-Language`` リクエストヘッダーの言語で返されます。 ``Accept-Language`` ヘッダーがないリクエストでは英語で返されます。それ以外のメッセージ（例: ``internal error`` 、 ``invalid access token`` ）は、どの言語でも英語の固定文です。 ``code`` と HTTP ステータスコードは言語によって変わらないため、判定には ``message`` の文言ではなく ``code`` を使用してください。すべてのメッセージを利用者の言語で表示する必要がある場合は、クライアント側で ``code`` を基にローカライズしてください。
   * - details
     - 追加の構造化情報を含む任意のオブジェクト（省略される場合があります）。一部のエンドポイントのみが付与します。例えば :doc:`api-health` では、検索エンジンクラスターのスナップショットが ``error.details.engine`` に埋め込まれます。

表: error の要素

エラーコードと HTTP ステータスコード
------------------------------------

``error.code`` に応じて、既定の HTTP ステータスコードが決まります。

.. tabularcolumns:: |p{5cm}|p{3cm}|p{7cm}|
.. list-table:: エラーコード一覧

   * - error.code
     - HTTPステータス
     - 説明
   * - ``invalid_request``
     - 400
     - リクエストが不正です。
   * - ``auth_required``
     - 401
     - 認証が必要、または認証情報が不正です。
   * - ``forbidden``
     - 403
     - 許可されていません（CSRF トークンの欠落・失効など）。
   * - ``password_change_required``
     - 403
     - パスワードの変更が必要なログインセッションです（ :ref:`api-password-change-required` を参照）。
   * - ``not_found``
     - 404
     - リソースが見つかりません。
   * - ``method_not_allowed``
     - 405
     - HTTP メソッドが許可されていません。 ``Allow`` ヘッダーに対応メソッドが列挙されます。
   * - ``not_acceptable``
     - 406
     - 受理できないリクエストです。予約されたコードで、現在はどのエンドポイントも返しません（ ``Accept`` ヘッダーの値でリクエストを拒否することはありません）。
   * - ``conflict``
     - 409
     - リソースの競合が発生しました。
   * - ``payload_too_large``
     - 413
     - リクエストボディがサイズ上限を超えています。
   * - ``unsupported_media_type``
     - 415
     - サポートされていない ``Content-Type`` です（多くのエンドポイントは ``application/json`` を要求します）。
   * - ``rate_limited``
     - 429
     - ログイン、パスワード変更、チャットなどのエンドポイントごとの試行回数の上限を超えました。 ``Retry-After`` ヘッダーに待機すべき秒数が示されます。
   * - ``internal_error``
     - 500
     - サーバー内部でエラーが発生しました。
   * - ``service_unavailable``
     - 503
     - サービスを一時的に利用できません。

表: エラーコード一覧

.. note::

   ``method_not_allowed`` のレスポンスには、対応する HTTP メソッドを列挙した
   ``Allow`` ヘッダーが付与されます。

.. note::

   サーバー全体の HTTP リクエストのレート制限（ ``rate.limit.enabled=true`` 、 :doc:`../config/rate-limiting` を参照）
   は v2 API より前の段階で適用されるため、その応答は上記のエンベロープ形式ではありません。
   制限を超えたリクエストには HTTP 429 と ``Retry-After`` ヘッダー（ ``rate.limit.retry.after.seconds`` 、既定 ``60`` ）が付き、
   本文は次のとおりです。

   ::

       {"error":"rate_limit_exceeded","message":"Too many requests. Please retry after 60 seconds.","retry_after":60}

   制限を超えた IP アドレスは ``rate.limit.block.duration.ms`` の間ブロックされ、その間のリクエスト
   （ ``rate.limit.blocked.ips`` に含まれる IP アドレスからのリクエストも同様）には HTTP 403 と次の本文が返されます。
   この応答には ``Retry-After`` ヘッダーは付きません。

   ::

       {"error":"ip_blocked","message":"Access denied."}

認証とセッション
================

v2 API はセッションベースの認証を採用しています。
ログインは ``POST /auth/login`` で行い、成功するとセッションが確立され、CSRF トークンが発行されます。
現在の認証状態は ``GET /auth/me`` で確認できます。詳細は :doc:`api-auth` を参照してください。

ログインが不要な検索などのエンドポイントは、匿名のまま利用できます（システム設定の「ログインが必要」に依存します）。

.. _api-password-change-required:

パスワードの変更が必要なセッション
----------------------------------

ローカルユーザーが ``password.invalid.admin.passwords`` に含まれるパスワード（既定では ``admin`` ）でログインすると、パスワードを変更するまで、そのセッションではパスワードの変更しかできません。ログイン画面（ ``/login/`` ）と ``POST /auth/login`` のどちらのログインも対象です。その間、v2 API は次のエンドポイントを除いて ``403 password_change_required`` を返します。

- ``/auth/password``
- ``/auth/me`` 、 ``/auth/login`` 、 ``/auth/logout``
- パスキーのログイン（ ``/auth/passkey/login/options`` 、 ``/auth/passkey/login/verify`` ）
- ``/ui/config`` 、 ``/health``

``POST /auth/password`` でパスワードを変更すると解除されます。変更に成功するとセッションは無効になるため、新しいパスワードでログインし直してください。LDAP や SSO のユーザーは対象外です（該当するパスワードで ``POST /auth/login`` した LDAP のユーザーには、レスポンスの ``password_change_required`` が付くだけです）。 ``password.invalid.admin.passwords`` を空にすると、この確認は無効になります。

プラグインが提供する Web API（ ``/api/v1`` 、 ``/json`` 、 ``/suggest`` 、 ``/mcp`` など）も、このようなセッションには ``403 password_change_required`` を返します。Admin API の呼び出しなど、アクセストークンだけを使うセッションのないリクエストは影響を受けません。

認証情報
--------

v2 API の OpenAPI 定義（ ``openapi-user.yaml`` ）では、各操作が受け付ける認証情報を ``security`` に列挙しています。認証情報は次の 2 種類です。

- ``sessionCookie``: ``POST /auth/login`` （またはパスキーのログイン）のレスポンスが設定するセッション Cookie ``JSESSIONID`` です。ログイン後のすべてのリクエストで送ってください。ログインでセッション ID が更新されるため、ログインのレスポンスの Cookie を使い続けてください。この Cookie は ``HttpOnly`` で、 ``tomcat.sessionCookieSecure`` が有効なときは ``Secure`` 属性が付き、 ``SameSite`` は既定で ``Lax`` です（ ``tomcat.sameSiteCookies`` ）。セッションを検索エンジンに保存しても（ ``FESS_SESSION_STORE`` ）、名前は変わりません。名前は ``tomcat.sessionCookieName`` で変更できます（ :ref:`session-cookie-name` ）。
- ``accessToken``: 管理者が作成したアクセストークンで、 ``Authorization: Bearer <トークン>`` として送ります（ ``Authorization: <トークン>`` だけの形式も受け付けます）。検索系の操作だけがこれを列挙しています。 ``/search`` 、 ``/documents/all`` 、 ``/documents/export`` 、 ``/documents/{docId}/similar`` 、 ``/suggest-words`` 、 ``/labels`` 、 ``/popular-words`` です。トークンはこれらが返す文書を決め、「ログインが必要」が有効な間は、ログインの代わりになります。ほかのエンドポイント（お気に入り、タグ、検索履歴、パスワード変更、パスキー、チャット、AI要約、クリック、キャッシュ）では、ログインの代わりになりません。形式が正しくない、登録されていない、または期限切れのトークンには ``401 auth_required`` が返ります。

``security`` に空のエントリがある操作は、認証情報なしでも使えます。これが成り立つのは「ログインが必要」が無効な間だけです。 ``X-Fess-CSRF-Token`` ヘッダーは認証情報ではなく、別の要件です（後述）。

CSRF トークン
-------------

状態を変更するリクエスト（ ``POST`` / ``PUT`` / ``DELETE`` ）には、 ``X-Fess-CSRF-Token`` ヘッダーが必要です。
CSRF トークンは以下の方法で取得できます。

- ``POST /auth/login`` のレスポンスの ``csrf_token`` フィールド
- ``GET /ui/config`` のレスポンス（ ``csrf_required=true`` の場合の ``csrf_token`` フィールド）

トークンは、ログイン・ログアウト・パスワード変更のたびにローテーションされます。

.. note::

   CSRF の検証は認証よりも **先** に行われます。そのため、セッションも有効な
   CSRF トークンも持たない状態変更リクエストは、 ``401 auth_required`` ではなく
   ``403 forbidden`` を受け取ります。 ``/auth/login`` はログイン前にトークンが
   存在しないため、CSRF 検証の対象外です。

ストリーミング形式
==================

一部のエンドポイントは、通常の JSON ではなくストリーミング形式でレスポンスを返します。

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: ストリーミング形式

   * - エンドポイント
     - Content-Type
     - 説明
   * - ``/chat/stream``
     - ``text/event-stream``
     - Server-Sent Events (SSE)。詳細は :doc:`api-chat` を参照してください。
   * - ``/search/summary``
     - ``text/event-stream``
     - Server-Sent Events (SSE)。詳細は :doc:`api-summary` を参照してください。
   * - ``/documents/all``
     - ``application/x-ndjson``
     - NDJSON（各行が ``{"data":{...}}`` 形式の1ドキュメント。ストリーム途中で失敗した場合のみ、最終行が ``{"error":{...}}`` になります）。詳細は :doc:`api-search` を参照してください。

表: ストリーミング形式

APIの種類
=========

|Fess| は以下の v2 API を提供しています。

.. tabularcolumns:: |p{3cm}|p{4cm}|p{8cm}|
.. list-table::

   * - 種類
     - 主なエンドポイント
     - 説明
   * - :doc:`search <api-search>`
     - ``/search`` , ``/documents/all``
     - ドキュメントを検索し、全件取得（スクロール）を行う API。
   * - :doc:`label <api-label>`
     - ``/labels``
     - 登録済みのラベル一覧を取得する API。
   * - :doc:`suggest <api-suggest>`
     - ``/suggest-words``
     - サジェストワードを取得する API。
   * - :doc:`popularword <api-popularword>`
     - ``/popular-words``
     - 人気ワードを取得する API。
   * - :doc:`related <api-related>`
     - ``/related-queries`` , ``/related-content``
     - 関連クエリ・関連コンテンツを取得する API。
   * - :doc:`health <api-health>`
     - ``/health``
     - 検索エンジンクラスターの状態を取得する API。
   * - :doc:`auth <api-auth>`
     - ``/auth/login`` , ``/auth/logout`` , ``/auth/me`` , ``/auth/password``
     - 認証・セッション操作（ログイン、ログアウト、認証状態取得、パスワード変更）を行う API。
   * - :doc:`ui <api-uiconfig>`
     - ``/ui/config``
     - SPA 向けの初期設定（UI 設定）を取得する API。
   * - :doc:`favorite <api-favorite>`
     - ``/favorites`` , ``/documents/{docId}/favorite``
     - お気に入りドキュメントを操作する API。
   * - :doc:`click <api-click>`
     - ``/click``
     - 検索結果のクリックを記録する API。
   * - :doc:`cache <api-cache>`
     - ``/cache/{docId}``
     - キャッシュされたドキュメント本文を取得する API。
   * - :doc:`similar <api-similar>`
     - ``/documents/{docId}/similar``
     - ドキュメントと内容が同じドキュメントを取得する API。
   * - :doc:`summary <api-summary>`
     - ``/search/summary``
     - 検索結果の AI 要約を取得する API（Experimental）。
   * - :doc:`chat <api-chat>`
     - ``/chat`` , ``/chat/stream``
     - AI 検索モード（RAG チャット）機能を利用する API。

表: APIの種類
