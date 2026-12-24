==============================
OpenID ConnectによるSSO設定
==============================

概要
====

|Fess| では、OpenID Connect（OIDC）を使用したシングルサインオン（SSO）認証をサポートしています。
OpenID ConnectはOAuth 2.0を基盤とした認証プロトコルで、ID Token（JWT）を使用してユーザー認証を行います。
OpenID Connect認証を使用することで、OIDCプロバイダー（OP）で認証されたユーザー情報を |Fess| に連携できます。

.. note::
   OpenID Connect認証への対応は ``fess-sso-oidc`` プラグインから提供されます。配布物には
   同梱されていないため、管理画面の「システム > プラグイン」ページ、または
   ``bin/fess-setup install plugin fess-sso-oidc`` で導入してください。プラグイン名は
   ``fess-sso-oidc`` ですが、 ``sso.type`` の値は ``oic`` のままです。
   導入するまで、 ``sso.type=oic`` を設定しても ``/sso/`` へのリクエストはログインページへ
   リダイレクトされるだけです。

OpenID Connect認証の仕組み
--------------------------

OpenID Connect認証では、|Fess| がRelying Party（RP）として動作し、外部のOpenIDプロバイダー（OP）と連携して認証を行います。

1. ユーザーが |Fess| のSSOエンドポイント（``/sso/``）にアクセス
2. |Fess| がOPの認可エンドポイントにリダイレクト
3. ユーザーがOPで認証を実行
4. OPが認可コードを |Fess| にリダイレクト
5. |Fess| が認可コードを使用してトークンエンドポイントからID Tokenを取得
6. |Fess| がID Token（JWT）のクレームを検証したうえでユーザー情報を取得し、ユーザーをログイン

.. note::
   |Fess| は認可コードフロー（Authorization Code Flow）を使用します。ID Tokenは、ブラウザを経由せず、|Fess| とOPの間のバックチャネル（サーバー間通信）でトークンエンドポイントから直接取得されます。
   |Fess| はID Tokenをデコードしてクレーム（``email`` や ``groups`` など）を取り出してユーザー情報を構成しますが、JWT署名の暗号的な検証は行いません。トークンはトークンエンドポイントからTLS経由で直接受け取るため、OpenID Connect Coreはこれを認めています。そのため、トークンエンドポイントのURL（``oic.token.server.url``）はHTTPSである必要があります（``http`` が使えるのは ``localhost``、``127.x.x.x``、``::1`` のみです）。
   クレームは次のように検証します。``aud`` に ``oic.client.id`` が含まれていること（``azp`` がある場合は ``oic.client.id`` と一致すること）、``exp`` があり期限切れでないこと（300秒までの時刻のずれは許容します）、``oic.issuer`` を設定した場合は ``iss`` がそれと一致すること。``oic.issuer`` を設定しない場合は ``iss`` を検証せず、起動後の最初のログインで警告をログに出力します。``nonce`` は認可リクエストごとに送信し、ID Tokenの ``nonce`` クレームが送信した値と一致することを検証します。クレームがない場合や値が異なる場合は、ログインを拒否します。``nonce`` を返さないOPは利用できず、この検証を無効にする設定はありません。PKCE（S256）は既定で使用します。認可リクエストに ``code_challenge`` を付け、トークンリクエストで ``code_verifier`` を送ります。PKCEを拒否するOPに対してのみ、``system.properties`` に ``oic.pkce=false`` を設定してください（管理画面に項目はありません。ログインごとに読み込むため、再起動は不要です）。``iat`` と ``nbf`` は検証しません。

ロールベース検索との連携については、:doc:`security-role` を参照してください。

.. note::
   |Fess| のログインセッションは、OP が発行したトークンの有効期限が切れても終了しません。 |Fess| は ID トークンの ``exp`` をユーザーがログインするときにだけ確認し、トークンの有効期間をセッションには使いません。``oic.jwks.uri`` を設定していない場合、ログインは、ユーザーがログアウトするか、セッションタイムアウトに達するまで続きます。OPでのログアウトに合わせて |Fess| のセッションを終了するには、 `バックチャネルログアウト`_ を設定してください。SAML は異なり、IdP のセッションとともに終了します（ :doc:`sso-saml` を参照）。

.. note::
   複数のノードを動かす場合は、ノード間でHTTPセッションを共有する環境変数 ``FESS_SESSION_STORE=opensearch`` を設定すると、あるノードで始めたログインを別のノードで完了できます。有効にする前に、すべてのノードのプラグインを15.11に更新してください。15.9.0のプラグインはログインの状態を共有せず、別のノードに戻ってきた利用者は未ログインのままになります。セッションを共有するかどうかに関わらず、ロードバランサーでスティッキーセッションを設定してください。

   ``FESS_SESSION_STORE=opensearch`` を設定している場合、SSO プラグイン（ ``fess-sso-saml`` 、 ``fess-sso-oidc`` 、 ``fess-sso-entraid`` ）を追加または削除すると、保存されているセッションの形式バージョンが変わります。その結果、保存されているすべてのセッションが無効になり、すべての利用者が再ログインする必要があります。これらのプラグインは、すべてのノードで同じように追加または削除してください。これらのプラグインの組み合わせが他のノードと異なるノードは、他のノードが保存したセッションを読めず、他のノードもそのノードのセッションを読めません。ストレージ、スクリプト、SPNEGO などの他のプラグインは、形式を変えません。

前提条件
========

OpenID Connect認証を設定する前に、以下の前提条件を確認してください。

- |Fess| 15.11 以降がインストールされていること
- OpenID Connect対応のプロバイダー（OP）が利用可能であること
- |Fess| がHTTPSでアクセス可能であること（本番環境では必須）
- OP側で |Fess| をクライアント（RP）として登録できる権限があること

対応するプロバイダーの例:

- Microsoft Entra ID（Azure AD）
- Google Workspace / Google Cloud Identity
- Okta
- Keycloak
- Auth0
- その他のOpenID Connect対応プロバイダー

基本設定
========

SSO機能の有効化
---------------

OpenID Connect認証を有効にするには、``app/WEB-INF/conf/system.properties`` に以下の設定を追加します。

::

    sso.type=oic

.. note::
   ``sso.type`` および以降で説明する ``oic.*`` の各設定（``oic.issuer``、``oic.jwks.uri``、``oic.email.verified.required`` を除く）は、管理画面の「システム > 全般」ページからも設定・変更できます。
   管理画面で変更した設定は ``system.properties`` に保存され、再起動後も保持されます。
   ``oic.issuer``、``oic.jwks.uri``、``oic.email.verified.required`` は管理画面に項目がありません。``system.properties`` に記述するか、次に示す方法で指定してください。

.. note::
   ``system.properties`` にない ``oic.*`` キーは、 ``-Dfess.system.<key>`` オプションと環境変数 ``FESS_SYSTEM_<KEY>``
   からも読み込まれます（ ``oic.client.secret`` は ``FESS_SYSTEM_OIC_CLIENT_SECRET`` ）。 ``system.properties`` に保存された値が
   最も優先され、次に値のあるオプション、その次に環境変数です。クライアントシークレットは環境変数で指定してください。
   オプションはプロセス一覧に表示されます。詳しくは :ref:`config-env-override` を参照してください。

プロバイダー設定
----------------

OPから取得した情報を設定します。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - プロパティ
     - 説明
     - デフォルト
   * - ``oic.auth.server.url``
     - 認可エンドポイントURL
     - ``https://accounts.google.com/o/oauth2/auth``
   * - ``oic.token.server.url``
     - トークンエンドポイントURL
     - ``https://accounts.google.com/o/oauth2/token``
   * - ``oic.issuer``
     - 発行者（issuer）の識別子（省略可）。設定すると、ID Tokenの ``iss`` クレームがこの値と完全に一致する必要があります（末尾のスラッシュも区別されます）
     - （空文字：``iss`` を検証しない）
   * - ``oic.jwks.uri``
     - OPの ``jwks_uri`` （省略可）。設定するとバックチャネルログアウトが有効になります（ `バックチャネルログアウト`_ を参照）
     - （空文字：バックチャネルログアウトを使用しない）

.. note::
   これらのURLと発行者は、OPのDiscoveryエンドポイント（``/.well-known/openid-configuration``）から取得できます。発行者は、その ``issuer`` の値です。
   トークンエンドポイントのURL（``oic.token.server.url``）はHTTPSである必要があります。 ``http`` が使えるのは、ホストが ``localhost`` （大文字小文字は区別しません）、``127.x.x.x`` の形式のIPv4アドレス、``::1`` のいずれかである場合のみです。ホスト名は書かれたとおりに文字列として比較し、名前解決は行いません。そのため、Docker Composeのサービス名（``http://keycloak:8080/...`` など）や社内のホスト名は、同じマシンを指していても ``http`` では拒否されます。

   この確認の対象はトークンエンドポイントだけで、認可エンドポイント（``oic.auth.server.url``）には行いません。確認はログイン時に行われ、起動時には行われません。 ``oic.issuer`` を設定してもこの規則は緩和されず、``iss`` クレームの検証が有効になるだけです。

クライアント設定
----------------

OP側で登録したクライアント情報を設定します。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - プロパティ
     - 説明
     - デフォルト
   * - ``oic.client.id``
     - クライアントID
     - （空文字）
   * - ``oic.client.secret``
     - クライアントシークレット
     - （空文字）
   * - ``oic.scope``
     - 要求するスコープ
     - （空文字）

.. note::
   スコープには少なくとも ``openid`` を含める必要があります。
   ユーザーのメールアドレスを取得する場合は ``openid email`` を指定します。

リダイレクトURL設定
-------------------

認証後のコールバックURLを設定します。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - プロパティ
     - 説明
     - デフォルト
   * - ``oic.redirect.url``
     - リダイレクトURL（コールバックURL）
     - ``{oic.base.url}/sso/``
   * - ``oic.base.url``
     - |Fess| のベースURL
     - ``http://localhost:8080``

.. note::
   ``oic.redirect.url`` を省略した場合、``oic.base.url`` から自動的に構成されます。
   本番環境では、``oic.base.url`` にHTTPSのURLを設定してください。

.. warning::
   省略とは、キー自体が存在しないことです。管理画面の「システム > 全般」で ``oic.redirect.url`` を空欄のまま保存するとキーが削除されるため、 ``{oic.base.url}/sso/`` が使われます。一方、 ``system.properties`` に ``oic.redirect.url=`` （値だけが空）と書いた場合は、省略ではなく空の値として扱われ、認可リクエストに値のない ``redirect_uri`` が付きます。これはOPに登録したリダイレクトURIと一致しないため、OPに拒否されてログインできません。値を指定するか、その行を削除してください。
   環境変数を設定せずに、値が空の ``-Dfess.system.oic.redirect.url=`` オプションを指定した場合も同じです。

ユーザー属性設定
----------------

OIDCで認証されたユーザーに割り当てるデフォルトのグループ・ロールを設定します。
ユーザーID・グループ・ロールは、それぞれ以下のように決定されます。

- **ユーザーID**: ID Token（JWT）の ``email`` クレームから取得されます。このため、スコープには実質的に ``email`` を含める必要があります（``email`` クレームが取得できない場合、ログインは正しく行われません）。
- **グループ**: ID Tokenの ``groups`` クレームから取得されます。\ ``groups`` クレームが存在しない場合は ``oic.default.groups`` の値が使用されます。\ ``groups`` クレームが空の配列で送られてきた場合は「存在する」とみなされるため、\ ``oic.default.groups`` は使用されず、グループなしとして扱われます。
- **ロール**: 常に ``oic.default.roles`` の値が使用されます（ID Tokenのクレームからロールを取得する仕組みはありません）。

.. note::
   |Fess| は ``groups`` クレームの値をそのまま使用し、ディレクトリへの問い合わせや
   ネストされたグループ（親グループ）の展開は行いません。
   親グループが含まれるかどうかは、OP側のクレーム設定だけで決まります。
   Microsoft Graph APIで親グループを解決する :doc:`sso-entraid` とは動作が異なります。
   クレームの値はそのまま検索権限になります。OP側でグループのフルパスを出力する設定にしている場合は
   ``/親グループ/子グループ`` のような値がそのまま権限名になり、グループ名だけを付与した文書とは一致しません。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - プロパティ
     - 説明
     - デフォルト
   * - ``oic.default.groups``
     - デフォルトグループ（カンマ区切り）
     - （空文字）
   * - ``oic.default.roles``
     - デフォルトロール（カンマ区切り）
     - （空文字）
   * - ``oic.email.verified.required``
     - ``true`` にすると、ID Tokenの ``email_verified`` クレームがtrueでないログインを拒否します。ログインごとに読み込まれるため、再起動は不要です
     - ``false``

.. note::
   |Fess| はデフォルトでは、\ ``email`` クレームのアドレスがOPで確認済みかどうかを検査しません。
   OP側でユーザーが自分のアドレスを登録・変更できる場合は、\ ``oic.email.verified.required=true`` を設定してください。
   設定すると、\ ``email_verified`` クレームがfalseの場合や存在しない場合はログインが拒否されます。対象のユーザーについてOPがこのクレームをtrueで送信することを、事前に確認してください。
   たとえばKeycloakは、管理者が「Email verified」をオンにせずに作成したユーザーについて ``false`` を送信します。

.. note::
   ロールベース検索を使用する場合は、ユーザーに適切なグループまたはロールを割り当てる必要があります。
   詳細は :doc:`security-role` を参照してください。

OP側での設定
============

OP側で |Fess| をクライアント（RP）として登録する際に、以下の情報を設定します。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 設定項目
     - 設定値
   * - アプリケーションの種類
     - Webアプリケーション
   * - リダイレクトURI / コールバックURL
     - ``https://<Fessのホスト>/sso/``
   * - 許可するスコープ
     - ``openid`` および必要なスコープ（``email``, ``profile`` など）

OPから取得する情報
------------------

OPの設定画面またはDiscoveryエンドポイントから以下の情報を取得し、|Fess| の設定に使用します。

- **認可エンドポイント（Authorization Endpoint）**: ユーザー認証を開始するURL
- **トークンエンドポイント（Token Endpoint）**: トークンを取得するURL
- **発行者（Issuer）**: 省略可。Discoveryドキュメントの ``issuer`` の値で、``oic.issuer`` に使用します
- **クライアントID**: OPで発行されたクライアント識別子
- **クライアントシークレット**: クライアント認証に使用する秘密鍵

.. note::
   多くのOPでは、Discoveryエンドポイント（``https://<OP>/.well-known/openid-configuration``）から
   認可エンドポイントとトークンエンドポイントのURLを確認できます。

バックチャネルログアウト
========================

`OpenID Connect Back-Channel Logout 1.0 <https://openid.net/specs/openid-connect-backchannel-1_0.html>`__ を使用すると、OPでログインが終了したときに、OPがサーバー間通信で |Fess| に通知し、|Fess| はそのログインのセッションを終了します。
この機能を使用しない場合、|Fess| のセッションはOPでログアウトした後も続きます。

有効化
------

``app/WEB-INF/conf/system.properties`` に、OPの ``jwks_uri`` を設定します。設定するとバックチャネルログアウトが有効になります。ほかに切り替える設定はありません。

::

    oic.jwks.uri=https://op.example.com/jwks

- ``oic.jwks.uri`` は管理画面に項目がありません。
- ログアウトトークンの検証に使用するため、 ``oic.issuer`` と ``oic.client.id`` も設定する必要があります。どちらかが空の場合、通知はすべて拒否されます。
- ``oic.jwks.uri`` はHTTPSである必要があります。トークンエンドポイントと同じく、 ``http`` が使えるのはホストが ``localhost`` 、 ``127.x.x.x`` 、 ``::1`` の場合のみです。この確認は通知を受けて鍵を取得するときに行われ、満たさない場合は通知が拒否されます。
- ``jwks_uri`` と ``issuer`` は、OPのDiscoveryエンドポイント（ ``/.well-known/openid-configuration`` ）から取得できます。OPが対応しているかどうかは、同じドキュメントの ``backchannel_logout_supported`` で確認できます。

OPへの登録
----------

- OPのクライアント設定で、 ``https://<Fessのホスト>/sso/logout`` をバックチャネルログアウトURLとして登録します。
- OPに設定がある場合（ ``backchannel_logout_session_required`` ）は、ログアウトトークンにセッションID（ ``sid`` ）を含めるようにしてください。 ``sid`` があると、ユーザーのすべてのセッションではなく、該当する1つのセッションだけが終了します。ログイン時のID Tokenにも同じ ``sid`` が含まれている必要があります。

動作
----

- OPは ``/sso/logout`` に ``logout_token`` パラメーターをPOSTします。 |Fess| は、ログアウトを記録できた場合は ``200`` を、それ以外の場合は ``400`` を返します。どちらの応答にも ``Cache-Control: no-store`` が付きます。
- ログアウトトークンは、署名（ ``jwks_uri`` の鍵によるRS256、RS384、RS512、ES256、ES384、ES512）、 ``iss`` （ ``oic.issuer`` ）、 ``aud`` （ ``oic.client.id`` ）、 ``iat`` と ``exp`` （ID Tokenと同じく300秒までの時刻のずれを許容し、1時間より前に発行されたトークンは拒否します）、 ``jti`` 、 ``events`` 、 ``nonce`` がないこと、 ``sid`` または ``sub`` があることを検証します。検証に失敗したトークンと、一度受け付けたトークン（同じ ``jti`` ）は ``400`` で拒否され、セッションは終了しません。 ``oic.jwks.uri`` を設定していない場合も、通知はすべて ``400`` で拒否されます。
- ``sid`` を含むトークンでは、その ``sid`` のログインのセッションだけが終了します。 ``sub`` だけを含むトークンでは、そのユーザーのセッションのうち、 |Fess| が通知を受け取る前に開始されたものがすべて終了します。ID Tokenに ``sid`` がなかったログインは、 ``sid`` を含むトークンでは終了しません。
- セッションは、次にそのセッションでリクエストがあったときに終了し、そのリクエストは未ログインとして扱われます。ログアウトはOPには送られず、 |Fess| のセッションだけが終了します。監査ログには、 ``reason`` が ``idp_session_ended`` の ``SESSION_END`` が記録されます（ :doc:`../install/security` を参照）。
- ログアウトは検索エンジンのコーディネーターインデックス（ ``fess_config.coordinator`` ）に記録され、すべてのノードがそれを参照します。そのため、複数のノードを動かす場合も、 ``FESS_SESSION_STORE=opensearch`` でHTTPセッションを共有しているかどうかに関わらず動作します。通知を受けたノードでは、次のリクエストでただちにセッションが終了します。ほかのノードは最大30秒ごとに記録を確認するため、通知から最大30秒間はセッションが続くことがあります。
- コーディネーターインデックスを読み取れない場合、セッションは終了しません（警告を1回ログに出力します）。 ``sub`` だけを含むトークンでは、ログインした時刻と、別のノードが通知を受け取った時刻を比較することがあるため、ノードの時計を同期してください。
- 拒否した通知は、種類ごとに最初の1件を警告としてログに出力し、2件目以降はDEBUGレベルで出力します。トークン、 ``sid`` 、 ``sub`` はログに出力しません。
- 暗号化されたログアウトトークン（JWE）とフロントチャネルログアウトには対応していません。

設定例
======

最小構成（検証環境向け）
------------------------

以下は、検証環境で動作確認を行うための最小限の設定例です。

::

    # SSO有効化
    sso.type=oic

    # プロバイダー設定（OPから取得した値を設定）
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # クライアント設定
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email

    # リダイレクトURL（検証環境）
    oic.redirect.url=http://localhost:8080/sso/

推奨構成（本番環境向け）
------------------------

以下は、本番環境で使用する際の推奨設定例です。

::

    # SSO有効化
    sso.type=oic

    # プロバイダー設定
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # 発行者（Discoveryドキュメントの "issuer" の値）
    oic.issuer=https://op.example.com

    # クライアント設定
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email profile

    # ベースURL（本番環境ではHTTPSを使用）
    oic.base.url=https://fess.example.com

トラブルシューティング
======================

よくある問題と解決方法
----------------------

認証後に |Fess| に戻れない
~~~~~~~~~~~~~~~~~~~~~~~~~~

- OP側のリダイレクトURIが正しく設定されているか確認してください
- ``oic.redirect.url`` または ``oic.base.url`` の値がOP側の設定と一致しているか確認してください
- プロトコル（HTTP/HTTPS）が一致しているか確認してください

認証エラーが発生する
~~~~~~~~~~~~~~~~~~~~

- クライアントIDとクライアントシークレットが正しく設定されているか確認してください
- スコープに ``openid`` が含まれているか確認してください
- 認可エンドポイントURLとトークンエンドポイントURLが正しいか確認してください
- ログインに失敗すると、``fess.log`` に ``Failed to process the OpenID Connect callback:`` で始まる警告が、続けて理由とともに出力されます
- ``The ID token was not issued for this client``: ID Tokenの ``aud`` が ``oic.client.id`` ではありません。クライアントIDを確認してください
- ``The ID token has expired``: |Fess| のホストとOPの時計が300秒を超えてずれています。時刻を同期（NTP）してください
- ``The ID token was not issued by the configured issuer``: ``oic.issuer`` がメッセージに表示された ``iss`` と異なります。Discoveryドキュメントの ``issuer`` の値を正確にコピーしてください
- ``oic.token.server.url must be https``: HTTPSのトークンエンドポイントURLを指定してください（``http`` が使えるのは ``localhost``、``127.x.x.x``、``::1`` のみです。Docker Composeのサービス名や社内のホスト名への ``http`` も拒否されます）
- ``The email_verified claim of the ID token is absent or not true``: ``oic.email.verified.required`` が ``true`` ですが、OPが ``email_verified`` をtrueで送信していません。OP側でユーザーのアドレスを確認済みにするか、OPがこのクレームを送信しているか確認してください

ユーザー情報が取得できない
~~~~~~~~~~~~~~~~~~~~~~~~~~

- スコープに必要な権限（``email``, ``profile`` など）が含まれているか確認してください
- OP側でクライアントに必要なスコープが許可されているか確認してください
- Microsoft Entra IDでは、ソース属性を変更しない限り ``groups`` クレームの値はグループの ``ObjectId`` （GUID）になるため、
  グループ名とは一致しません
- ユーザーが200を超えるグループに所属している場合、Microsoft Entra IDは ``groups`` クレーム自体を送信しません
  （ネストされたグループもこの上限に数えられます）。このとき |Fess| は ``oic.default.groups`` にフォールバックします

デバッグ設定
------------

問題を調査する際は、|Fess| のログレベルを調整することで、OpenID Connect関連の詳細なログを出力できます。

``app/WEB-INF/classes/log4j2.xml`` で、以下のロガーを追加してログレベルを変更できます。

::

    <Logger name="org.codelibs.fess.sso.oic" level="DEBUG"/>

.. warning::
   このロガーをDEBUGにすると、ID Tokenのクレーム（\ ``email`` や ``groups`` など）がログファイルに出力されます。
   調査が終わったらログレベルを元に戻し、出力されたログの取り扱いに注意してください。

参考情報
========

- :doc:`security-role` - ロールベース検索の設定について
- :doc:`sso-saml` - SAML認証によるSSO設定について
- :doc:`sso-entraid` - Microsoft Entra ID専用のSSO設定について（Entra IDを利用する場合は、汎用のOpenID Connect設定の代わりに専用の設定を利用することもできます）
