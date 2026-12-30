==================
セキュリティ設定
==================

このページでは、本番環境で |Fess| を安全に運用するために推奨されるセキュリティ設定について説明します。

.. danger::

   **セキュリティは非常に重要です**

   本番環境では、このページに記載されている全てのセキュリティ設定を実施することを強く推奨します。
   セキュリティ設定を怠ると、不正アクセス、データ漏洩、システムの侵害などのリスクが高まります。

必須のセキュリティ設定
======================

管理者パスワードの変更
----------------------

デフォルトの管理者パスワード（``admin`` / ``admin``）は必ず変更してください。

**手順:**

1. 管理画面にログイン: http://localhost:8080/admin
2. 「ユーザー」→「ユーザー」をクリック
3. ``admin`` ユーザーを選択
4. 強力なパスワードを設定
5. 「更新」ボタンをクリック

.. note::

   一度 ``admin`` から変更したパスワードは、``admin`` のような単純な文字列には戻せません（``password.invalid.admin.passwords`` により管理者パスワードのブラックリストが設定されています）。また、初回起動前であれば ``fess_config.properties`` の ``index.user.initial_password`` で ``admin`` ユーザーの初期パスワードを変更できます。``bin/fess-setup init`` で設定することもできます（ :doc:`fess-setup` を参照）。

.. note::

   ローカルユーザーが ``password.invalid.admin.passwords`` に含まれるパスワード（既定では ``admin`` ）でログインすると、パスワードを変更するまで、そのセッションではパスワードの変更しかできません。管理画面などの画面はパスワードの変更画面に移動し、 ``/api/v2`` は ``403 password_change_required`` を返します（ :ref:`api-password-change-required` を参照）。プラグインが提供する Web API（ ``/api/v1`` 、 ``/json`` 、 ``/suggest`` 、 ``/mcp`` など）も、このようなセッションには ``403 password_change_required`` を返します。Admin API の呼び出しなど、アクセストークンだけを使うセッションのないリクエストは影響を受けません。LDAP や SSO のユーザーは対象外です。 ``password.invalid.admin.passwords`` を空にすると、この確認は無効になります。初期パスワードでログインしたセッションを使うスクリプトがある場合は、先にパスワードを変更してください。新規に構築する場合は、初回起動の前に ``bin/fess-setup init`` または ``index.user.initial_password`` で別の初期パスワードを設定できます。

**推奨パスワードポリシー:**

|Fess| はパスワードの最小・最大文字数と文字種の要件を強制する機能を備えています。\ ``fess_config.properties`` で以下のプロパティを設定してください（括弧内は既定値）。

- ``password.min.length`` （既定値: ``8``）: 最小文字数。12 以上を推奨します。
- ``password.max.length`` （既定値: ``100``）: 最大文字数。この値にかかわらず、パスワードはパスワードのハッシュアルゴリズムによって UTF-8 のバイト数でも制限されます（後述）。
- ``password.require.uppercase`` （既定値: ``false``）: 英大文字を必須にする。
- ``password.require.lowercase`` （既定値: ``false``）: 英小文字を必須にする。
- ``password.require.digit`` （既定値: ``false``）: 数字を必須にする。
- ``password.require.special.char`` （既定値: ``false``）: 記号を必須にする。

.. note::

   既定では最小文字数は ``8`` で、文字種の要件はすべて無効です。パスワード強度を高めるには、上記のプロパティを明示的に設定してください。なお、|Fess| にはパスワードの有効期限（定期変更の強制）機能はありません。定期的なパスワード変更を運用ルールとする場合は、手動で対応してください。

**パスワードのハッシュ化とバイト数の制限:**

|Fess| は、ローカルユーザーのパスワードをハッシュにして保存します。 ``app.password.algorithm`` （既定値: ``bcrypt``）は新規または変更されたパスワードのアルゴリズムを、 ``app.password.bcrypt.cost`` （既定値: ``10``）は BCrypt のコストを決めます。 ``app.password.upgrade.enabled`` が ``true`` （既定値）の間、保存されているハッシュが古い（ ``{id}`` の接頭辞がない従来のハッシュ、別のアルゴリズムのハッシュ、コストの低い BCrypt のハッシュ）ユーザーには、次のログイン成功時に新しいハッシュを作ります。アルゴリズムはコンポーネントなので、プラグインで別のものを提供できます（ :ref:`webapp-plugin-password-encoder` を参照）。

バイト数の制限はアルゴリズムのものです。BCrypt は UTF-8 のパスワードの先頭 72 バイトしか読まないため、15.10 から、72 バイトを超えるパスワードは設定時（ユーザー管理画面、ログインフォームの強制パスワード変更、 ``/api/v2/auth/password`` 、Admin API）に「パスワードは72バイト以内である必要があります。」として拒否されます。 ``password.max.length`` （既定は 100 文字）が許可する長さにかかわらず適用されます。ASCII 以外の文字は 1 文字が複数バイトになります（日本語・中国語・韓国語の文字の多くは 3 バイト）。それ以前に 72 バイトを超えて設定されたパスワードのアカウントは、パスワードの検証では長さの制限を適用しないため、引き続きログインできます。ただし先頭の 72 バイトしか比較されないため、72 バイト目より後ろはどのような内容でも受け付けられます。新しいパスワード（72 バイト以内）を設定すると、これは解消されます。

**パスワード変更後のセッション:**

ローカルユーザーのパスワードが変更されると（ユーザー自身による変更でも、管理者がユーザー管理画面または Admin API で行った変更でも）、そのユーザーの他のログインセッションは次の確認時に終了します（下記）。各ログインセッションは、最後のパスワード変更の時刻をユーザーインデックスから、 ``fess_config.properties`` の ``password.changed.check.interval`` （既定値: ``60`` 秒）に 1 回までの間隔で確認します。そのため、他のセッションはどのノードでも、この秒数以内に終了します。 ``0`` 以下を指定すると、リクエストごとに確認します。LDAP や SSO のユーザーはパスワードが |Fess| の外にあるため、対象外です。

**ロール・グループ変更後のセッション:**

ローカルユーザーのロールまたはグループが、セッションを開いた後に変更されると、そのユーザーのログインセッションは終了します。ユーザーの編集（ユーザー管理画面または Admin API）のほか、ユーザーが持つロールやグループの削除も対象です。確認の間隔は、パスワード変更の場合と同じ ``password.changed.check.interval`` （既定値: ``60`` 秒）です。パスワード変更と違い、変更を行ったセッションも例外ではありません。たとえば管理者が自分自身のロールを変更すると、その管理者のセッションも終了し、再度ログインが必要になります。終了したセッションは、監査ログに ``SESSION_END`` （ ``reason`` は ``permissions_changed`` ）として記録されます。LDAP や SSO のユーザーは、ロールとグループがログインのたびに認証元から取得されるため、対象外です。

暗号化キーの変更
----------------

``fess_config.properties`` の ``app.cipher.key`` は、クロール設定やデータストア設定に保存されるパスワードを暗号化するキーです。同梱の値（ ``___change__me___`` ）は公開されています。キーが同梱の値のままの場合、 |Fess| は起動時に ``fess.log`` へ警告を出力します。キーが空の場合は、 |Fess| は起動を中止します（ :ref:`upgrade-1510-cipher-key` を参照）。 |Fess| がキーを自動で変更することはありません。

初回起動の前に、 ``admin`` ユーザーの初期パスワードと合わせて設定します::

    $ bin/fess-setup init

RPM / DEB パッケージでは ``/usr/share/fess/bin/fess-setup init`` を実行します。コマンドはランダムなキーを生成します。 ``--cipher-key`` で指定することもできます（ :doc:`fess-setup` を参照）。手動で設定する場合は、 ``fess_config.properties`` の ``app.cipher.key`` を編集します（ZIP パッケージは ``app/WEB-INF/classes/fess_config.properties`` 、RPM / DEB パッケージは ``/etc/fess/fess_config.properties`` ）。既定の ``app.cipher.algorithm`` （ ``aes`` ）では、キーは 16、24、32 文字のいずれかにします。

.. warning::

   クロール設定やデータストア設定にパスワードを保存した後でキーを変更すると、それらの値は復号できなくなります。キーは ``fess_config.properties`` のバックアップと一緒に保管し、別の環境へ移行するときは同じキーを使ってください。

   保存済みの値を新しいキーに移行するには ``bin/fess-setup rekey`` を使います（ :doc:`fess-setup` を参照）。

OpenSearch のセキュリティプラグイン有効化
-----------------------------------------

**手順:**

1. ``opensearch.yml`` から以下の行を削除またはコメントアウト::

       # plugins.security.disabled: true

2. セキュリティプラグインの設定::

       plugins.security.allow_default_init_securityindex: true
       plugins.security.authcz.admin_dn:
         - CN=admin,OU=SSL,O=Test,L=Test,C=DE

3. TLS/SSL証明書の設定

4. OpenSearch を再起動

5. |Fess| 側で OpenSearch への接続情報を設定します。

   Linux / macOS では、接続先 URL を環境変数 ``SEARCH_ENGINE_HTTP_URL`` で指定します（``bin/fess.in.sh`` またはサービスの環境設定ファイルを編集します。既定値は ``fess_config.properties`` の ``search_engine.http.url``）::

       SEARCH_ENGINE_HTTP_URL=https://opensearch:9200

   Windows の ZIP 版はこの環境変数を参照しません。``bin\fess.in.bat`` の次の行の ``REM`` を削除して指定します（Windows サービスに登録している場合は、登録し直してください）::

       set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.search_engine.http_address=https://opensearch:9200

   認証情報は ``fess_config.properties`` の以下のプロパティで指定します（zip・RPM・DEB パッケージには ``SEARCH_ENGINE_USERNAME`` / ``SEARCH_ENGINE_PASSWORD`` という環境変数はありません。docker-fess のイメージでは使えます）::

       search_engine.username=admin
       search_engine.password=<strong_password>

詳細は `OpenSearch Security Plugin <https://opensearch.org/docs/latest/security-plugin/>`__ を参照してください。

HTTPS の有効化
--------------

HTTP 通信は暗号化されていないため、盗聴や改ざんのリスクがあります。本番環境では必ず HTTPS を使用してください。

**方法 1: リバースプロキシの使用（推奨）**

Nginx または Apache を |Fess| の前段に配置し、HTTPS 終端を行います。

Nginx の設定例::

    server {
        listen 443 ssl http2;
        server_name your-fess-domain.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }

TLS をリバースプロキシで終端する場合は、セッション Cookie に ``Secure`` 属性が付くよう、``tomcat_config.properties`` に次の設定も追加してください。変更後は |Fess| を再起動します。設定すると HTTP ではセッションを確立できなくなるため、HTTP でもアクセスさせる場合は設定しないでください::

    tomcat.sessionCookieSecure=true

**方法 2:** |Fess| **自体で HTTPS を設定**

``tomcat_config.properties`` に以下を追加::

    tomcat.secure=true
    tomcat.scheme=https
    tomcat.SSLEnabled=true
    tomcat.certificateKeystoreFile=[キーストアファイルのパス]
    tomcat.certificateKeystorePassword=[キーストアファイル作成時に指定したパスワード]
    tomcat.certificateKeyAlias=[証明書のエイリアス]
    tomcat.sslProtocol=[SSL プロトコル（例: TLS）]
    tomcat.enabledProtocols=有効なプロトコル一覧（カンマ区切り）（例: TLSv1.2,TLSv1.3）

推奨のセキュリティ設定
======================

ファイアウォール設定
--------------------

必要なポートのみを開放し、不要なポートは閉じてください。

**開放すべきポート:**

- **8080** (または HTTPS の 443): |Fess| Web インターフェース（外部からのアクセスが必要な場合）
- **22**: SSH（管理用、信頼できる IP アドレスからのみ）

**閉じるべきポート:**

- **9200, 9300**: OpenSearch（内部通信のみ、外部からのアクセスを遮断）

Linux (firewalld) の設定例::

    $ sudo firewall-cmd --permanent --add-service=https
    $ sudo firewall-cmd --permanent --add-port=8080/tcp  # 8080 で直接アクセスさせる場合のみ
    $ sudo firewall-cmd --reload

IP アドレス制限::

    $ sudo firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="192.168.1.0/24" port port="8080" protocol="tcp" accept'

アクセス制御の設定
------------------

管理画面へのアクセスを特定の IP アドレスに制限することを検討してください。

Nginx でのアクセス制限例::

    location /admin {
        allow 192.168.1.0/24;
        deny all;

        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
    }

ロールとアクセス制御
--------------------

|Fess| には、あらかじめ 2 つのロールが用意されています。

- ``admin``: 管理画面を含むすべての操作が可能な管理者ロール
- ``guest``: 未ログイン（匿名）ユーザーに割り当てられるロール

これら以外のロールは、管理画面から自由に作成できます。\ |Fess| のロールは名前のみを持つタグであり、主に検索結果へのアクセス制御（どのドキュメントを表示できるか）に使用されます。ただし、``admin-user`` や ``admin-scheduler`` のように ``admin-`` に管理画面名を続けた名前のロールは、その管理画面を開くための権限になります（``admin-user-view`` のように ``-view`` を付けたロールは参照のみです）。

.. warning::

   ``admin-*`` ロールは、日常的な管理画面を運用担当者に分担させるためのものであり、権限の境界ではありません。たとえば ``admin-user`` を持つユーザーは、管理者ロールを含む既存の任意のロールを任意のユーザーに付与できます。``admin-accesstoken`` では Admin API のすべての機能を使える ``Radmin-api`` パーミッションのアクセストークンを発行でき、``admin-scheduler`` ではサーバー上でスクリプトジョブを実行でき、``admin-plugin`` ではプラグインをインストールできます。すべての ``admin-*`` ロールを管理者ロール（``authentication.admin.roles``、既定値は ``admin``）と同等として扱い、信頼できる運用担当者にのみ付与してください。

最小権限の原則に従い、管理者ロール（``admin``）は管理業務を行うユーザーにのみ付与し、一般の検索ユーザーには付与しないでください。

**手順:**

1. 管理画面で「ユーザー」→「ロール」をクリック
2. 必要なロールを作成
3. 「ユーザー」→「ユーザー」でユーザーにロールを割り当て

.. _session-timeout:

セッションの有効期限
--------------------

HTTP セッション（ログイン状態を含む）は、30 分間リクエストがないと無効になります。変更するには、 ``tomcat_config.properties`` の ``tomcat.sessionTimeout`` に分単位の値を指定して |Fess| を再起動します::

    tomcat.sessionTimeout=60

``tomcat_config.properties`` は次の場所にあります。

- ZIP 版: 展開したディレクトリの ``lib/classes/tomcat_config.properties``
- RPM / DEB 版: ``/etc/fess/tomcat_config.properties``

``tomcat_config.properties`` のキーは、システムプロパティ ``fess.<キー>`` または環境変数でも指定できます。たとえば、JVM オプション ``-Dfess.tomcat.sessionTimeout=60`` 、環境変数 ``FESS_TOMCAT_SESSIONTIMEOUT=60`` です。環境変数名は、 ``fess.<キー>`` を大文字にして ``.`` を ``_`` に置き換えたものです。システムプロパティ、環境変数、ファイルの順に優先されます。Docker では環境変数で指定してください。環境変数の設定場所は :ref:`config-env-override` を参照してください。

.. _session-cookie-name:

セッション Cookie の名前
------------------------

セッション Cookie の名前は ``JSESSIONID`` です。ブラウザは同じホスト名の Cookie をポート間で共有するため、別々の |Fess| を 1 つのホスト名で動かすと、一方にログインしたときにもう一方のセッションが失われます。その場合は、 ``tomcat_config.properties`` の ``tomcat.sessionCookieName`` （または JVM オプション ``-Dfess.tomcat.sessionCookieName`` ）で、それぞれに別の名前を指定してください。1 つのクラスタを構成するノードには、同じ名前を指定します。

セッションの追跡方法は ``tomcat.sessionTrackingModes`` （既定値 ``cookie`` ）で指定します。

監査ログ
--------

認証や管理操作などのシステムの操作履歴は、監査ログとしてデフォルトで記録されます。監査ログは ``log4j2.xml`` に定義された ``fess.log.audit`` ロガーによって出力され、既定の出力先は ``audit.log`` です。

デフォルトで有効になっているため、追加の設定は不要です。出力先やログレベルをカスタマイズする場合は、``log4j2.xml`` の以下の定義を編集してください::

    <Logger name="fess.log.audit" additivity="false" level="info">
        <AppenderRef ref="AuditFile"/>
    </Logger>

監査ログの 1 件は、タブ区切りの ``key:value`` を並べた 1 行（LTSV）です。 ``action`` で始まり、 ``ip`` （クライアントの IP アドレス）と ``time`` （UTC、ISO 8601）で終わります。 ``app.audit.log.format`` が ``ecs`` の場合、または空で環境変数 ``FESS_APP_TYPE`` が ``docker`` の場合は、代わりに ECS 形式の JSON で出力され、各項目は ``labels.<key>`` になります。

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - action
     - 項目
     - 記録されるとき
   * - ``LOGIN``
     - ``user`` 、 ``permissions``
     - ユーザーがログインしたとき。
   * - ``LOGOUT``
     - ``user`` 、 ``permissions``
     - ユーザーがログアウトしたとき。
   * - ``SESSION_END``
     - ``user`` 、 ``reason``
     - |Fess| が自らログインセッションを終了したとき（ユーザーが求めたログアウトは ``LOGOUT`` です）。終了したセッション 1 つにつき 1 件が記録されます。
   * - ``LOGIN_FAILURE``
     - ``class`` 、 ``user``
     - ログインフォーム、ログイン API、SSO でログインが拒否されたとき。SSO の認証処理が例外でログインを拒否した場合も記録されます。
   * - ``ACCESS``
     - ``user`` 、 ``path`` 、 ``execute`` 、 ``method`` 、 ``id``
     - 管理画面または Admin API へのリクエストが、処理が実行される前に届いたとき。Admin API では、アクセストークンが受け付けられた後です。
   * - ``ACCESS_DENIED``
     - ``user`` 、 ``path``
     - 管理画面へのリクエストがユーザーのロールにより拒否されたとき、または Admin API へのリクエストがアクセストークンの検査で拒否されたとき（API は HTTP 401 を返します）。
   * - ``UPDATE_PASSWORD``
     - ``user`` 、 ``target``
     - パスワードが変更されたとき。ユーザー自身がログイン画面または ``/api/v2/auth/password`` から変更した場合と、管理者がユーザー管理画面または Admin API でユーザーに新しいパスワードを設定した場合です。
   * - ``UPDATE_PERMISSION``
     - ``user`` 、 ``permissions``
     - LDAP ユーザーのパーミッションが更新されたとき。
   * - ``REGISTER_PASSKEY``
     - ``user`` 、 ``target`` 、 ``credentialId``
     - パスキーが登録されたとき。
   * - ``DELETE_PASSKEY``
     - ``user`` 、 ``target`` 、 ``credentialId``
     - パスキーが削除されたとき。ユーザー自身が削除した場合と、管理者がユーザー管理画面で削除した場合です。管理者がユーザーに新しいパスワードを設定すると、そのユーザーのパスキーはすべて削除され、パスキー 1 つにつき 1 件が記録されます。
   * - ``SCRIPT_EXECUTION``
     - ``scriptType`` 、 ``source`` 、 ``user`` 、 ``result`` 、 ``script``
     - スクリプトが実行されたとき。 :doc:`../config/scripting-overview` を参照してください。

- ``LOGIN_FAILURE``: ``user`` は入力されたユーザー名、 ``class`` は資格情報の種類です。SSO の認証処理が例外でログインを拒否した場合は、資格情報が確定していないため、 ``user`` も ``class`` も記録されず、例外の内容も書き込まれません。
- ``ACCESS``: ``user`` は、セッションを持つリクエストではログインしているユーザーです。Admin API を、セッションを持たずアクセストークンだけで呼び出した場合は、そのアクセストークンの名前が記録されます（トークンそのものは記録されません。名前を取得できない場合は ``-`` です）。 ``ACCESS_DENIED`` の ``user`` も同じ規則です。 ``method`` は HTTP メソッドです。 ``id`` はリクエストパラメーター ``id`` の値で、リクエストにある場合にだけ記録されます（アップロードのリクエストからは読み取りません）。管理画面のフォームにはパスワードや鍵が含まれるため、それ以外のリクエストパラメーターは記録されません。
- ``ACCESS_DENIED``: 拒否された Admin API のリクエストでは、リクエストのパスだけが記録されます。アクセストークンも、それを渡したパラメーターも記録されません。
- ``REGISTER_PASSKEY`` ・ ``DELETE_PASSKEY``: ``user`` は操作したユーザー、 ``target`` はパスキーの持ち主のユーザーの名前です。 ``credentialId`` は認証情報 ID の先頭 8 文字で、それより長い場合は末尾に ``...`` が付きます。パスキーの鍵は記録されません。
- ``UPDATE_PASSWORD``: ``user`` はパスワードを変更したユーザー、 ``target`` はパスワードを変更されたユーザーの名前です。パスワードやそのハッシュは記録されず、拒否された変更は記録されません。
- ``SESSION_END``: ``user`` はセッションが終了したユーザー、 ``reason`` は終了した理由です。 ``password_changed`` はセッションを開いた後にユーザーのパスワードが変更されたこと、 ``permissions_changed`` はセッションを開いた後にローカルユーザーのロールまたはグループが変更されたこと（ユーザーの編集のほか、ユーザーが持つロールやグループの削除でも起こります）、 ``user_not_found`` はローカルユーザーのドキュメントが存在しなくなったこと（たとえばユーザーの削除や名前の変更）、 ``idp_session_ended`` は IdP（アイデンティティプロバイダ）が自身のセッションを終了したこと（SAML の ``SessionNotOnOrAfter`` 、または OpenID Connect のバックチャネルログアウト。 :doc:`../config/sso-saml` 、 :doc:`../config/sso-oidc` を参照）を表します。

定期的なセキュリティアップデート
--------------------------------

|Fess| および OpenSearch のセキュリティアップデートを定期的に適用してください。

**推奨手順:**

1. セキュリティ情報を定期的に確認

   - `Fess リリース情報 <https://github.com/codelibs/fess/releases>`__
   - `OpenSearch セキュリティアドバイザリ <https://github.com/opensearch-project/OpenSearch/security/advisories>`__

2. テスト環境でアップデートを検証
3. 本番環境にアップデートを適用

データ保護
==========

バックアップの暗号化
--------------------

バックアップデータには機密情報が含まれる可能性があります。バックアップファイルを暗号化して保存してください。

暗号化バックアップの例::

    $ tar czf fess-backup.tar.gz /etc/fess
    $ gpg --symmetric --cipher-algo AES256 fess-backup.tar.gz

稼働中の OpenSearch のデータディレクトリ（``/var/lib/opensearch``）は、ファイルのコピーでは整合したバックアップを取れません。インデックスのデータには `OpenSearch のスナップショット機能 <https://docs.opensearch.org/latest/tuning-your-cluster/availability-and-recovery/snapshots/index/>`__ を使用してください。|Fess| の設定データは、管理画面のバックアップページからダウンロードできます（:doc:`../admin/backup-guide` を参照）。

セキュリティベストプラクティス
==============================

最小権限の原則
--------------

- |Fess| および OpenSearch を root ユーザーで実行しない
- 専用のユーザーアカウントで実行
- 必要最小限のファイルシステム権限を付与

ネットワーク分離
----------------

- OpenSearch をプライベートネットワークに配置
- 内部通信には VPN またはプライベートネットワークを使用
- DMZ に |Fess| の Web インターフェースのみを配置

定期的なセキュリティ監査
------------------------

- アクセスログを定期的に確認
- 異常なアクセスパターンを検出
- 定期的に脆弱性スキャンを実施

セキュリティヘッダーの設定
--------------------------

|Fess| は既定で HTML の応答に ``X-Frame-Options: SAMEORIGIN`` を付与するため（``fess_config.properties`` の ``response.headers``）、プロキシで追加する必要はありません。

必要に応じて、Nginx または Apache でセキュリティヘッダーを設定してください::

    add_header X-Content-Type-Options "nosniff" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

セキュリティチェックリスト
==========================

本番環境にデプロイする前に、以下のチェックリストを確認してください：

基本設定
--------

- [ ] 管理者パスワードを変更済み
- [ ] 暗号化キー（ ``app.cipher.key`` ）を同梱の値から変更済み
- [ ] HTTPS を有効化済み
- [ ] デフォルトのポート番号を変更（オプション）

ネットワークセキュリティ
------------------------

- [ ] ファイアウォールで不要なポートを閉鎖済み
- [ ] 管理画面へのアクセスを IP 制限済み（可能な場合）
- [ ] OpenSearch へのアクセスを内部ネットワークのみに制限済み

アクセス制御
------------

- [ ] ロールとアクセス権限を適切に設定済み（管理者ロールを必要なユーザーのみに付与）
- [ ] 不要なユーザーアカウントを削除済み
- [ ] パスワードポリシーを設定済み

監視とログ
----------

- [ ] 監査ログが有効になっていることを確認済み
- [ ] ログの保存期間を設定済み
- [ ] ログ監視の仕組みを構築済み（可能な場合）

バックアップとリカバリ
----------------------

- [ ] 定期的なバックアップスケジュールを設定済み
- [ ] バックアップデータを暗号化済み
- [ ] リストア手順を検証済み

アップデートとパッチ管理
------------------------

- [ ] セキュリティアップデートの通知を受信する仕組みを構築済み
- [ ] アップデート手順を文書化済み
- [ ] テスト環境でアップデートを検証する体制を構築済み

セキュリティインシデント対応
============================

セキュリティインシデントが発生した場合の対応手順：

1. **インシデントの検知**

   - ログの確認
   - 異常なアクセスパターンの検出
   - システムの挙動異常の確認

2. **初期対応**

   - 影響範囲の特定
   - 被害の拡大防止（該当サービスの停止など）
   - 証拠の保全

3. **調査と分析**

   - ログの詳細分析
   - 侵入経路の特定
   - 漏洩した可能性のあるデータの特定

4. **復旧**

   - 脆弱性の修正
   - システムの復旧
   - 監視の強化

5. **事後対応**

   - インシデントレポートの作成
   - 再発防止策の実施
   - 関係者への報告

参考情報
========

- `OpenSearch Security Plugin <https://opensearch.org/docs/latest/security-plugin/>`__
- `OWASP Top 10 <https://owasp.org/www-project-top-ten/>`__
- `CIS Benchmarks <https://www.cisecurity.org/cis-benchmarks/>`__

セキュリティに関する質問や問題がある場合は、以下にお問い合わせください：

- Issues: https://github.com/codelibs/fess/issues
- 商用サポート: https://www.n2sm.net/
