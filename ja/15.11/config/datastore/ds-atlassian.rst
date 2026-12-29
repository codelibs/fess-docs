==================================
Atlassianコネクタ
==================================

概要
====

Atlassianコネクタは、Atlassian製品（Jira、Confluence）からデータを取得して
|Fess| のインデックスに登録する機能を提供します。

この機能には ``fess-ds-atlassian`` プラグインが必要です。

対応製品
========

- Jira（Cloud / Server / Data Center）
- Confluence（Cloud / Server / Data Center）

前提条件
========

1. プラグインのインストールが必要です
2. Atlassian製品への適切な認証情報が必要です
3. Cloud版の場合はOAuth 2.0、Server版の場合はOAuth 1.0aまたはBasic認証が利用可能です

プラグインのインストール
------------------------

管理画面の「システム」→「プラグイン」からインストールします:

1. `CodeLibsリポジトリ <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ から ``fess-ds-atlassian-X.X.X.jar`` をダウンロード（15.8.0以降はMaven Centralにありません）
2. プラグイン管理画面からアップロードしてインストール
3. |Fess| を再起動

設定方法
========

管理画面から「クローラー」→「データストア」→「新規作成」で設定します。

基本設定
--------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 項目
     - 設定例
   * - 名前
     - Company Jira/Confluence
   * - ハンドラ名
     - JiraDataStore または ConfluenceDataStore
   * - 有効
     - オン

パラメーター設定
----------------

Cloud版（OAuth 2.0）の例:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Server版（Basic認証）の例:

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Server版（OAuth 1.0a）の例:

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

パラメーター一覧
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - パラメーター
     - 必須
     - 説明
   * - ``home``
     - はい
     - AtlassianインスタンスのURL
   * - ``deployment``
     - いいえ
     - Atlassian Cloudの場合は ``cloud``、Data CenterまたはServerの場合は ``datacenter``\ （``data_center``、``dc`` も指定可能）。省略した場合は、ホスト名が ``.atlassian.net`` で終わるURLをCloud、それ以外をData Centerとみなします
   * - ``is_cloud``
     - いいえ
     - 非推奨（``deployment`` を使用してください）。Cloud版の場合は ``true``、Data Center / Server版の場合は ``false``。現在も有効で、使用するとログに警告が出力されますが、両方指定した場合は ``deployment`` が優先されます。16.0で削除される予定です
   * - ``auth_type``
     - はい
     - 認証タイプ: ``oauth``、``oauth2``、``basic``、``pat``
   * - ``oauth.consumer_key``
     - OAuth 1.0aの場合
     - コンシューマーキー（通常は ``OauthKey``）
   * - ``oauth.private_key``
     - OAuth 1.0aの場合
     - RSA秘密鍵（PEM形式）
   * - ``oauth.secret``
     - OAuth 1.0aの場合
     - 検証コード
   * - ``oauth.access_token``
     - OAuth 1.0aの場合
     - アクセストークン
   * - ``oauth2.client_id``
     - OAuth 2.0の場合
     - クライアントID
   * - ``oauth2.client_secret``
     - OAuth 2.0の場合
     - クライアントシークレット
   * - ``oauth2.access_token``
     - OAuth 2.0の場合
     - アクセストークン
   * - ``oauth2.refresh_token``
     - いいえ
     - リフレッシュトークン（OAuth 2.0）
   * - ``oauth2.token_url``
     - いいえ
     - トークンURL（OAuth 2.0、デフォルト: ``https://auth.atlassian.com/oauth/token``）
   * - ``oauth2.grant_type``
     - いいえ
     - OAuth 2.0のグラントタイプ: ``authorization_code``\ （デフォルト）または ``client_credentials``。``client_credentials`` の場合は ``oauth2.client_id`` と ``oauth2.client_secret`` のみ必須で、取得したトークンはデータストア設定に書き戻されません
   * - ``basic.username``
     - Basic認証の場合
     - ユーザー名
   * - ``basic.password``
     - Basic認証の場合
     - パスワード
   * - ``pat.token``
     - PAT認証の場合
     - パーソナルアクセストークン（``auth_type=pat``、Data Centerのみ）
   * - ``user_name``
     - 権限同期の場合
     - |Fess| の利用者をAtlassianのどの値で表すか。Cloudは ``email`` または ``account_id``、Data Centerは ``username`` または ``email``。「権限の同期（Experimental）」を参照
   * - ``default_permissions``
     - いいえ
     - 権限同期で、すべての文書に追加する権限（例: ``{role}admin``）
   * - ``public_permissions``
     - いいえ
     - Jiraの権限同期で、匿名ユーザーを含む誰でも参照できる課題の文書に追加する権限（例: ``{role}guest``）
   * - ``max_permissions``
     - いいえ
     - Cloudの権限同期で、セキュリティレベルのある課題や閲覧制限のあるコンテンツに付けるユーザーとグループの上限（デフォルト: ``1000``）
   * - ``jira.jql``
     - いいえ
     - JQL（Jiraのみ、高度な検索条件）。未指定の場合はすべての課題（``created is not empty``）が対象になります
   * - ``jira.max_results``
     - いいえ
     - Jira APIの1リクエストあたりの最大取得件数（デフォルト: ``50``、Jiraのみ）
   * - ``confluence.limit``
     - いいえ
     - Confluence APIの1リクエストあたりの最大取得件数（デフォルト: ``25``、Confluenceのみ）
   * - ``issue.jql``
     - いいえ
     - 非推奨（``jira.jql`` を使用してください）。現在も有効でログに警告が出力されますが、両方指定した場合は新しい名前が優先されます。16.0で削除される予定です
   * - ``issue_max_results``
     - いいえ
     - 非推奨（``jira.max_results`` を使用してください）。扱いは上記と同じです
   * - ``content_limit``
     - いいえ
     - 非推奨（``confluence.limit`` を使用してください）。扱いは上記と同じです
   * - ``ignore_error``
     - いいえ
     - エラー時に処理を継続するかどうか（デフォルト: ``true``）
   * - ``include_pattern``
     - いいえ
     - 取得対象のURLパターン（正規表現）
   * - ``exclude_pattern``
     - いいえ
     - 除外するURLパターン（正規表現）
   * - ``number_of_threads``
     - いいえ
     - 並列処理のスレッド数（デフォルト: ``1``）
   * - ``proxy_host``
     - いいえ
     - HTTPプロキシのホスト名
   * - ``proxy_port``
     - いいえ
     - HTTPプロキシのポート番号
   * - ``connection_timeout``
     - いいえ
     - HTTP接続タイムアウト（ミリ秒、デフォルト: ``20000``）
   * - ``read_timeout``
     - いいえ
     - HTTP読み取りタイムアウト（ミリ秒、デフォルト: ``60000``）
   * - ``read_interval``
     - いいえ
     - APIリクエスト間の最小間隔（ミリ秒、デフォルト: ``0``）。間隔はすべてのスレッドで共有されるため、``number_of_threads`` が ``1`` より大きい場合も維持されます

スクリプト設定
--------------

Jiraの場合
~~~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

利用可能なフィールド:

- ``issue.view_url`` - 課題のURL
- ``issue.summary`` - 課題のサマリー
- ``issue.description`` - 課題の説明
- ``issue.comments`` - 課題のコメント
- ``issue.last_modified`` - 最終更新日時
- ``issue.roles`` - 課題を参照できる利用者のロール（「権限の同期（Experimental）」を参照）

Confluenceの場合
~~~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

利用可能なフィールド:

- ``content.view_url`` - ページのURL
- ``content.title`` - ページのタイトル
- ``content.body`` - ページの本文
- ``content.comments`` - ページのコメント
- ``content.last_modified`` - 最終更新日時
- ``content.roles`` - コンテンツを参照できる利用者のロール（Cloudのみ。「権限の同期（Experimental）」を参照）

.. note::
   Confluenceコネクタは、通常のページ（page）とブログ投稿（blogpost）の両方を取得対象とします。

権限の同期（Experimental）
==========================

``JiraDataStore`` は課題の権限を、``ConfluenceDataStore`` はページやブログ投稿の閲覧権限を、文書に付けることができます。
スクリプトで ``issue.roles`` または ``content.roles`` を参照すると有効になります。有効にするためのパラメーターはありません。
参照しない場合の動作は変わりません。
Confluenceの権限同期はCloudのみです。Data Centerでスクリプトが ``content.roles`` を使うと、クロールは失敗します。

パラメーター:

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

スクリプト（Jiraの場合。Confluenceの場合は ``role=content.roles``）:

::

    role=issue.roles

``public_permissions`` はJiraだけで使います。

.. warning::

   データ設定の「パーミッション」欄から ``{role}guest`` を削除してください。新規作成画面にはこの値があらかじめ入力されており、
   残すと、すべての課題やコンテンツがログインしていない利用者の検索にも表示されます。

``default_permissions`` と「パーミッション」欄の値は、取得元の権限に加えて付けます。
グループ名はAtlassianの名前をそのまま使うため、 |Fess| の利用者には同じ名前のグループが必要です（LDAPやSSOから取得するなど）。
Atlassian Cloudはメールアドレスを非公開にしていることがよくあります。 ``user_name=email`` では、アドレスを読めないユーザーは除外してログに出力します。
``account_id`` はメールアドレスに依存しません。

権限はクロールした時点のものです。変更を反映するため、定期的にクロールしてください。
スクリプトで権限を参照する場合、パラメーターで指定しない限り ``keep_expires_docs=false`` になり、
クロールが成功すると、そのクロールで読み込まれなかった文書を削除します。

Jiraの権限
----------

``issue.roles`` には、プロジェクトの権限スキームで **プロジェクトの参照** （Browse Projects）を持つ対象が入ります。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 権限の対象
     - 文書に付くもの
   * - グループ
     - そのグループ
   * - ユーザー、プロジェクトリーダー、報告者、現在の担当者
     - そのユーザー
   * - プロジェクトロール
     - プロジェクト内でそのロールに割り当てられたユーザーとグループ
   * - アプリケーションアクセス
     - アプリケーションのグループ（「ログインしているすべてのユーザー」はすべてのアプリケーションのグループ）
   * - 全員（anyone）
     - ``public_permissions``
   * - カスタムフィールド、サービスプロジェクトの顧客（ポータル）
     - なし

Cloudでセキュリティレベルのある課題は、プロジェクトを参照でき、かつレベルに含まれる利用者が参照できます。
文書には、両方で指定されたグループと、グループをメンバーに展開したうえで両方に含まれるユーザーを付けます。
``public_permissions`` は、両方を誰でも満たす場合だけ付けます。
両方にあるグループのメンバーはユーザーとしても付くため、大きなグループでは ``max_permissions`` を超えることがあります。
``max_permissions`` を超える課題や、レベルがクロールするユーザーに見えない課題は、権限を読み取れない課題として扱います。

次の文書は索引せず、以前のクロールで索引していた場合は削除します。

- Data Centerの、セキュリティレベルのある課題
- チーム管理対象（次世代）プロジェクトの課題（権限を読み取れないため）。プロジェクトごとに1回ログに出力します
- ``default_permissions`` と「パーミッション」欄が空の場合に、誰も参照できない課題

Jiraがプロジェクトや課題の権限の取得を拒否した場合（403や404など）や、想定外の応答を返した場合、その文書には ``default_permissions`` だけを付け、空の場合は索引しません。
一時的な失敗（ネットワークエラー、再試行後の401、408、429、5xx）と、課題、グループメンバー、セキュリティレベルのメンバーの一覧が途中で打ち切られた場合は、クロールが失敗し、そのために文書が削除されることはありません。
グループやロールに限定されたコメントと、サービスプロジェクトの内部コメントは ``issue.comments`` に含めません。
Data Centerでは、サービスプロジェクトのコメントは公開と指定されている場合だけ含めます。

クロールするユーザーには **Jiraの管理** （Administer Jira）グローバル権限と、課題を参照する権限が必要です。
OAuth 2.0では、スコープ ``read:jira-work``、``read:jira-user``、``manage:jira-configuration`` が必要です。
権限の取得が拒否される場合や、セキュリティレベルのメンバーを読み取れない場合、クロールは何も登録せずに失敗します。

Confluenceの権限（Cloud）
-------------------------

スペースを閲覧でき、かつ適用されるすべての閲覧制限に指定されている利用者が参照できます。
閲覧制限は、コンテンツ自身のものと、ページの場合は上位のすべてのページ、フォルダ、ホワイトボード、データベースのものです。
閲覧制限で指定されるのは、閲覧できる利用者と編集できる利用者です。編集だけの制限は、閲覧できる利用者を絞りません。
ブログ投稿は何も継承しません。対象を絞る階層が1つならそのユーザーとグループを付けます。
複数ある場合は、すべての階層で指定されたグループと、グループをメンバーに展開したうえですべての階層に含まれるユーザーを付けます。

- スペースの閲覧権限を持つユーザーとグループだけを読み取ります。スペースロールや利用者の区分（すべてのライセンスユーザー、匿名ユーザー）に与えた権限は反映されないため、匿名アクセスは判別できず、``public_permissions`` は使いません。
- 読み取れない階層がある場合（埋め込み（Smart Link）の下など）や、制限のあるコンテンツで ``max_permissions`` を超える場合は、``default_permissions`` だけを付けます。
- ロールが1つもないコンテンツは索引せず、以前のクロールで索引していた場合は削除します。
- コンテンツ、閲覧制限、上位コンテンツ、スペース権限、グループメンバーの一覧が途中で打ち切られた場合や、権限の読み取りが一時的な失敗（ネットワークエラー、再試行後の401、408、429、5xx）になった場合、クロールは失敗し、そのために文書が削除されることはありません。
- 本文とコメントは、表示用のページではなくストレージ形式から作ります。そのため、*Include Page* や *Excerpt Include* などのマクロが他のコンテンツから取り込むテキストは索引しません。
- コメントには個別の閲覧制限がないため、すべて含めます。

クロールするユーザーには、索引するスペースとコンテンツの閲覧権限が必要です。
OAuth 2.0では、コンテンツの検索に使うスコープに加えて、``read:space:confluence``、``read:page:confluence``、
``read:content.metadata:confluence``、``read:folder:confluence``、``read:whiteboard:confluence``、``read:database:confluence``、
``read:confluence-groups``、``read:confluence-user`` が必要です。
権限をまったく読み取れない場合、クロールは何も登録せずに失敗します。

OAuth 2.0認証の設定
===================

Cloud版の場合（推奨）
---------------------

1. Atlassian Developer Consoleでアプリケーションを作成
2. OAuth 2.0認証情報を取得
3. 必要なスコープを設定:

   - Jira: ``read:jira-work``、``read:jira-user``
   - Confluence: ``search:confluence``、``read:confluence-content.all``、``read:confluence-user``
   - 権限の同期を使う場合は、追加のスコープが必要です（「権限の同期（Experimental）」を参照）

4. アクセストークンとリフレッシュトークンを取得

OAuth 1.0a認証の設定
====================

Server版の場合
--------------

1. JiraまたはConfluenceでApplication Linkを作成
2. RSA鍵ペアを生成:

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. 公開鍵をApplication Linkに登録
4. 秘密鍵をパラメーターに設定

Basic認証の設定
===============

Server版のシンプルな設定
------------------------

.. warning::
   Basic認証はセキュリティ上推奨されません。可能な限りOAuth認証を使用してください。

Basic認証を使用する場合:

1. 管理者権限を持つユーザーアカウントを用意
2. ユーザー名とパスワードをパラメーターに設定
3. HTTPSを使用してセキュアな接続を確保

JQLによる高度な検索
===================

Jiraの課題をJQLで絞り込む
--------------------------

特定の条件に合致する課題のみをクロール:

::

    # 特定のプロジェクトのみ
    jira.jql=project = "MYPROJECT"

    # 特定のステータスを除外
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # 期間を指定
    jira.jql=updated >= -30d

    # 複数条件の組み合わせ
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

JQLの詳細は `Atlassian JQLドキュメント <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_ を参照してください。

使用例
======

Jira Cloudのクロール
--------------------

パラメーター:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

スクリプト:

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\nコメント:\n" + issue.comments
    last_modified=issue.last_modified

Confluence Serverのクロール
---------------------------

パラメーター:

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

スクリプト:

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\nコメント:\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

トラブルシューティング
======================

認証エラー
----------

**症状**: ``401 Unauthorized`` または ``403 Forbidden``

**確認事項**:

1. 認証情報が正しいか確認
2. Cloud版の場合、適切なスコープが設定されているか確認
3. Server版の場合、ユーザーに適切な権限があるか確認
4. OAuth 2.0の場合、トークンの有効期限を確認

接続エラー
----------

**症状**: ``Connection refused`` または接続タイムアウト

**確認事項**:

1. ``home`` URLが正しいか確認
2. ファイアウォール設定を確認
3. Atlassianインスタンスが稼働しているか確認
4. ``deployment`` パラメーターが正しく設定されているか（省略している場合は ``home`` のホスト名が環境に合っているか）確認

データが取得できない
--------------------

**症状**: クロールは成功するがドキュメントが0件

**確認事項**:

1. JQLで絞り込みすぎていないか確認
2. ユーザーに読み取り権限があるプロジェクト/スペースか確認
3. スクリプト設定が正しいか確認
4. ログでエラーが発生していないか確認

OAuth 2.0トークンの更新
-----------------------

**症状**: しばらくすると認証エラーが発生

**解決方法**:

OAuth 2.0のアクセストークンには有効期限があります。リフレッシュトークンを設定することで自動更新が可能です:

::

    oauth2.refresh_token=your_refresh_token

トークンが更新されると、新しいアクセストークンとリフレッシュトークンはデータストア設定のパラメーターに自動的に保存されます。そのため、次回以降のクロールでは更新後のトークンが使用されます（手動での更新は不要です）。

参考情報
========

- :doc:`ds-overview` - データストアコネクタ概要
- :doc:`ds-database` - データベースコネクタ
- :doc:`../../admin/dataconfig-guide` - データストア設定ガイド
- `Atlassian Developer <https://developer.atlassian.com/>`_
