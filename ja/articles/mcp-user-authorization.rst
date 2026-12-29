===============================================
MCP の利用者認証を設定する（fess_oauth モード）
===============================================

はじめに
========

``fess-webapp-mcp`` プラグインの ``fess_oauth`` モードでは、|Fess| が OAuth 2.1 の認可サーバーとして動作します。
MCP クライアントの利用者は |Fess| にログインして接続を許可し、クライアントはその利用者のパーミッションで検索します。

本ページでは、``fess_oauth`` モードの要件、設定項目、公開するパス、許可の管理方法を説明します。
プラグインの導入方法と ``/mcp`` が提供するツールは :doc:`guide-20` を参照してください。

認証モードの選び方
==================

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - 検索に使うパーミッション
     - 用途
   * - ``none`` （初期値）
     - ゲスト
     - 認証なし。手元での動作確認
   * - ``fess_token``
     - アクセストークンに設定したもの
     - バッチや、利用者を区別しないエージェント
   * - ``oauth``
     - 外部の認可サーバーが発行した JWT から決まるもの
     - 既存の認可サーバーを使う環境
   * - ``fess_oauth``
     - ログインした利用者のもの
     - 利用者ごとに検索範囲を分ける環境。外部の認可サーバーは不要

要件
====

- |Fess| 15.10 と ``fess-webapp-mcp`` 15.10.1 以降
- 利用者のアカウント（|Fess| のユーザー、LDAP、または設定済みの SSO）
- ``https`` の公開 URL。``http`` を使えるのは、``localhost``・``127.0.0.1``・``[::1]`` だけです

.. warning::

   ``fess-webapp-mcp`` 15.10.0 は ``fess_oauth`` に対応していません。
   15.10.0 のまま ``mcp.auth.mode=fess_oauth`` を設定すると、``/mcp`` は認証なしで動作します。
   複数のノードで構成している場合は、すべてのノードのプラグインを更新してから設定してください。

有効にする
==========

``system.properties`` に次の 2 行を追加します。
ファイルの場所は、ZIP 版が ``app/WEB-INF/conf/system.properties``、RPM/DEB 版が ``/etc/fess/system.properties`` です。

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

``mcp.oauth.server.issuer`` には、利用者がアクセスする |Fess| の URL を指定します。
コンテキストパスがある場合は、それも含めます。
変更は数秒で反映され、再起動は不要です。

Docker 版では、``compose.yaml`` の ``fess01`` に環境変数で指定し、コンテナを作り直します。

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

設定を確かめる
--------------

認可サーバーのメタデータを取得します。
HTTP 200 が返り、``issuer`` が設定した URL と一致することを確認します。

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

次に、認証情報を付けずに ``/mcp`` を呼び出します。
HTTP 401 が返れば、認証が有効です。

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

Web サービスからの接続を許可する
================================

初期設定で登録できるのは、認可の結果を利用者のコンピューターで受け取るクライアント（Claude Code など）だけです。
claude.ai のような Web サービスを使う場合は、そのサービスのリダイレクト URI を登録します。

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - サービス
     - リダイレクト URI
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT（Experimental）
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

複数の URI はカンマで区切ります。
``https`` の URL を完全な形で指定します。ワイルドカードは使えません。

.. warning::

   許可したサービスには、利用者の検索結果と文書の本文が送信されます。
   送信してよい文書の範囲を決めてから登録してください。

クライアントに登録する
======================

どのクライアントにも ``https://fess.example.com/mcp`` を登録します。
クライアントは動的クライアント登録（RFC 7591）で自動的に登録されるため、クライアント ID とシークレットの発行は不要です。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - クライアント
     - 登録方法
   * - Claude Code
     - ``claude mcp add --transport http fess https://fess.example.com/mcp`` を実行し、``/mcp`` から認証します
   * - Claude（claude.ai）
     - カスタムコネクタとして追加します。サインイン方法は OAuth、OAuth クライアントは自動登録（DCR）です。Team プランと Enterprise プランでは、組織のオーナーが追加します
   * - ChatGPT（Experimental）
     - OAuth を使うカスタム MCP サーバーとして追加します。Business、Enterprise、Edu のワークスペースが対象です

.. warning::

   利用者には、自分で始めた接続だけを許可するように伝えてください。
   他人から送られたリンクを許可すると、その人が利用者のパーミッションで検索できるようになるおそれがあります。
   許可の画面にも、この注意が表示されます。

リバースプロキシを構成する
==========================

|Fess| の設定
-------------

リバースプロキシの背後で動かす場合は、``fess_config.properties`` で次の値を設定します。

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - キー
     - 設定値
   * - ``rate.limit.trusted.proxies``
     - プロキシの IP アドレスを、初期値 ``127.0.0.1,::1`` に追加します。追加しないと、IP アドレス単位で数えるサインイン（クライアントの登録とトークンの要求）の上限を、すべての利用者が共有します
   * - ``session.cookie.secure``
     - ``true``

公開するパス
------------

Web サービスは、サービス側のサーバーから |Fess| に接続します。
インターネットに公開する必要があるのは、次のパスだけです。

- ``/mcp``
- ``/mcp-oauth/register``、``/mcp-oauth/token``、``/mcp-oauth/revoke``、``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``、``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

ログイン画面と許可の画面は利用者のブラウザーが開くため、社内ネットワークだけに公開する構成にもできます。

パスは完全一致で許可してください。
``/css/`` のような前方一致の規則を加えると、``/css/..;/admin/`` のようなパスで制限を回避されるおそれがあります。
前方一致を使う場合は、パスに ``;``、``%``、``\``、``//``、``/..`` を含むリクエストを拒否します。

コンテキストパスを使う場合
--------------------------

クライアントは、メタデータをホストの直下で探します。
|Fess| を ``https://fess.example.com/fess`` で公開している場合は、次の転送をプロキシに設定します。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - リクエスト
     - 転送先
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

許可を管理する
==============

有効期間
--------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 利用者
     - 許可の期間
     - 期限の前に終了する条件
   * - |Fess| のユーザー
     - 7 日
     - 取り消し、パスワード・ロール・グループの変更、ユーザーの削除
   * - LDAP、SSO の利用者
     - 8 時間
     - 取り消し

アクセストークンの有効期間は 1 時間で、許可が有効な間はクライアントが更新します。
LDAP と SSO の利用者には、ログインした時点のパーミッションが許可の終了まで使われます。
認証基盤でアカウントを無効にした場合も、許可を取り消すか期限が切れるまで検索できます。

取り消し
--------

``https://fess.example.com/mcp-oauth/grants`` を開くと、許可の一覧の確認と取り消しができます。
利用者には自分の許可が、管理者にはすべての利用者の許可が表示されます。

次の操作では、許可は取り消されません。

- |Fess| からのログアウト
- ``mcp.auth.mode`` の変更
- ``mcp.oauth.server.allowed.redirect.uris`` からの URI の削除（新しい許可だけが止まります）

クライアント側で接続を削除しても、|Fess| の許可が残る場合があります。
利用を終えたら、一覧で取り消されていることを確認してください。

監査ログ
--------

許可と取り消しは、監査ログ（``audit.log``）に ``MCP_OAUTH_GRANT``、``MCP_OAUTH_REVOKE`` として記録されます。

設定項目
========

次の項目は ``system.properties`` に指定します。

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - キー
     - 初期値
     - 内容
   * - ``mcp.oauth.server.issuer``
     - （空）
     - |Fess| の公開 URL。必須です
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - （空）
     - 接続を許可する Web サービスのリダイレクト URI
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - アクセストークンの有効期間（秒）
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - |Fess| のユーザーの許可の有効期間（秒）
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - LDAP、SSO の利用者の許可の有効期間（秒）

``mcp.oauth.issuer`` など、``server`` を含まないキーは ``oauth`` モードの設定です。

トラブルシューティング
======================

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 症状
     - 原因と対処
   * - ``/mcp`` が認証なしで応答する
     - プラグインが 15.10.1 より古いか、``mcp.auth.mode`` が反映されていません。管理画面の［システム］>［プラグイン］でバージョンを確認します
   * - ``/mcp`` が HTTP 503 を返す
     - ``mcp.oauth.server.issuer`` が空か、「要件」に合わない ``http`` の URL です。``mcp.auth.mode`` の値の誤りでも発生します
   * - クライアントの登録が ``invalid_redirect_uri`` で失敗する
     - サービスのリダイレクト URI が ``mcp.oauth.server.allowed.redirect.uris`` にありません
   * - 別の利用者として接続される
     - ブラウザーに |Fess| のログインが残っています。``/logout/`` を開いてから接続し直します
   * - 特定の文書が検索されない
     - 利用者のパーミッションに、文書のロールが含まれていません。同じ利用者で検索画面から検索し、結果を比べます

試用環境
========

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ は、``fess_oauth`` モードを設定済みの Docker Compose 環境です。
サンプルの文書と 2 人の利用者を含みます。
公開 URL を持たないコンピューターでも、付属の ``bin/tunnel.py`` で一時的な ``https`` の URL を作り、claude.ai から接続できます。
手順と制限事項は、リポジトリーの README を参照してください。

次に読む記事
============

- ``/mcp`` のツールとアクセストークンによる接続: :doc:`guide-20`
- 文書のパーミッションの設計: :doc:`guide-05`
- LDAP と SSO の設定: :doc:`guide-15`

参考資料
========

- `fess-webapp-mcp README（15.10.1） <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Claude のカスタムコネクタ <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
