==================================
GitHubコネクタ
==================================

概要
====

GitHubコネクタは、GitHubのリポジトリのIssue、プルリクエスト、テキストファイルを取得して |Fess| のインデックスに登録する機能を提供します。GitHubのAPIを使用し、個人アクセストークンまたはGitHub Appで認証します。各文書は、そのリポジトリを閲覧できるユーザーだけが検索できるように制限できます（後述の「権限」を参照）。

この機能には ``fess-ds-github`` プラグインが必要です。

.. note::

   このプラグインは新しく、実験的（Experimental）な位置づけです。今後、パラメーターや動作が変わる可能性があります。問題の報告や機能の要望は、リポジトリの `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__ にお寄せください。

対応コンテンツ
==============

- Issue（コメントを含む）
- プルリクエスト（コメントとレビューコメントを含む）
- デフォルトブランチのテキストファイル（拡張子は ``file_suffixes`` で指定）

クロールは毎回フルクロールです。

Gitコネクタとの使い分け
-----------------------

:doc:`ds-git` もリポジトリを読み取ります。両者が重なるのは、デフォルトブランチのテキストファイルだけです。

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - 項目
     - Gitコネクタ
     - GitHubコネクタ
   * - 対象
     - 任意のGitリポジトリのファイル（抽出器を通してバイナリ形式も対象）
     - GitHubのIssue、プルリクエスト、コメント、テキストファイル
   * - 読み取り方法
     - リポジトリをクローンし、前回のクロール以降の変更を読み取る
     - GitHubのAPIを呼び出し、毎回すべてを読み取る
   * - 権限
     - データストア設定で指定する
     - リポジトリを閲覧できるユーザーから取得できる

ソースコードやGitHub以外のGitサーバーにはGitコネクタを、Issueやプルリクエストやリポジトリごとの権限制御にはGitHubコネクタを使用します。同じリポジトリに両方を使う場合は、GitHubコネクタに ``content=issues,pulls`` を指定すると、ファイルが二重に索引化されません。

前提条件
========

1. |Fess| 15.11以降が必要です
2. プラグインのインストールが必要です
3. GitHubの認証情報（GitHub Appのインストール、または個人アクセストークン）が必要です

プラグインのインストール
------------------------

管理画面の「システム」→「プラグイン」からインストールするか、``bin/fess-setup install plugin fess-ds-github`` を実行して |Fess| を再起動します。詳細は :doc:`../../admin/plugin-guide` を参照してください。

GitHub側の設定
--------------

次のいずれかの方法で認証します。``token`` を指定した場合は ``token`` が使用され、GitHub Appのパラメーターは使われません。

**GitHub App**

1. GitHub Appを作成し、リポジトリの権限としてMetadata、Contents、Issues、Pull requestsの読み取りを与えます。``user_name`` に ``saml`` または ``verified_email`` を使う場合は、Organizationのメンバーの読み取りも与えます。
2. Appを対象の組織またはアカウントにインストールします。
3. App ID（またはクライアントID）、インストールID、秘密鍵を ``app_id`` 、 ``installation_id`` 、 ``private_key`` に指定します。秘密鍵は暗号化されていないPEM（PKCS#1またはPKCS#8）で、改行を ``\n`` に置き換えて1行で指定します。

**個人アクセストークン**

トークンを ``token`` に指定します。``github.roles`` を使う場合、GitHubはリポジトリに対して十分な権限を持つ認証情報にしかコラボレーターの一覧を返さないため、トークンにはリポジトリへのプッシュ権限が必要です。トークンがプッシュ権限のないリポジトリも参照できる場合は、``repositories`` にプッシュ権限のあるリポジトリを列挙してください。

``token`` と ``private_key`` は保存時に暗号化され、スクリプトには渡されません。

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
     - Company GitHub
   * - ハンドラ名
     - GitHubDataStore
   * - 権限
     - （ ``role=github.roles`` を使う場合は空にします。「権限」を参照）
   * - 有効
     - オン

パラメーター設定
----------------

GitHub Appで認証する例:

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

個人アクセストークンで認証する例:

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

パラメーター一覧
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - パラメーター
     - 必須
     - 説明
   * - ``token``
     - 条件付き
     - 個人アクセストークン。GitHub Appを使わない場合は必須です
   * - ``app_id``
     - 条件付き
     - GitHub AppのApp IDまたはクライアントID。``token`` がない場合は必須です
   * - ``private_key``
     - 条件付き
     - GitHub Appの秘密鍵（改行を ``\n`` にした1行のPEM）。``token`` がない場合は必須です
   * - ``installation_id``
     - 条件付き
     - GitHub AppのインストールID。``token`` がない場合は必須です
   * - ``api_url``
     - いいえ
     - APIのベースURL。GitHub Enterprise Serverでは ``https://ホスト名/api/v3`` を指定します（デフォルト: ``https://api.github.com``）
   * - ``repositories``
     - いいえ
     - クロール対象の ``owner/name`` のカンマ区切りリスト。空の場合、GitHub Appではインストール先のすべてのリポジトリ、トークンではそのトークンで参照できるすべてのリポジトリが対象です
   * - ``include_archived``
     - いいえ
     - 一覧から取得したリポジトリのうち、アーカイブされたものもクロールします（デフォルト: ``false``）。``repositories`` で指定したリポジトリは常にクロールします
   * - ``content``
     - いいえ
     - ``issues`` 、 ``pulls`` 、 ``files`` のカンマ区切りリスト（デフォルト: ``issues,pulls,files``）
   * - ``file_suffixes``
     - いいえ
     - 索引化するファイルの拡張子のカンマ区切りリスト（大文字小文字は区別しません。デフォルト: ``.md,.txt,.rst,.adoc``）
   * - ``max_file_size``
     - いいえ
     - このバイト数を超えるファイルはスキップします（デフォルト: ``10485760``）
   * - ``user_name``
     - 条件付き
     - |Fess| のユーザー名に対応する名前の種類。``login`` 、 ``verified_email`` 、 ``saml`` のいずれか。スクリプトが ``github.roles`` を使う場合は必須です
   * - ``default_permissions``
     - いいえ
     - ``github.roles`` に追加する権限のカンマ区切りリスト（``{user}name`` 、 ``{group}name`` 、 ``{role}name``）
   * - ``public_permissions``
     - いいえ
     - パブリックリポジトリの ``github.roles`` に追加する権限のカンマ区切りリスト
   * - ``max_retry_count``
     - いいえ
     - 接続失敗とHTTP 5xxのリトライ回数（デフォルト: ``3``）
   * - ``max_rate_limit_wait``
     - いいえ
     - 1回のクロールでレート制限の解除を待つ時間の合計の上限（秒、デフォルト: ``14400``）
   * - ``connection_timeout``
     - いいえ
     - 接続タイムアウト（ミリ秒、デフォルト: ``10000``）
   * - ``read_timeout``
     - いいえ
     - 読み取りタイムアウト（ミリ秒、デフォルト: ``30000``）

.. note::

   ``content`` 、 ``repositories`` 、 ``user_name`` 、数値、権限の指定が不正な場合、クロールは失敗します。

スクリプト設定
--------------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

利用可能なフィールド
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - フィールド
     - 対象
     - 説明
   * - ``github.type``
     - すべて
     - ``issue`` 、 ``pull_request`` 、 ``file`` のいずれか
   * - ``github.repository``
     - すべて
     - ``owner/name``
   * - ``github.url``
     - すべて
     - GitHub上のページのURL（ファイルはデフォルトブランチの ``/blob/`` のURL）
   * - ``github.title``
     - すべて
     - Issueとプルリクエストはタイトル、ファイルはパス
   * - ``github.content``
     - すべて
     - Issueとプルリクエストは本文とコメント（プルリクエストはレビューコメントも含む）、ファイルは内容
   * - ``github.number`` 、 ``github.author`` 、 ``github.labels`` 、 ``github.state``
     - Issue、プルリクエスト
     - 番号、作成者のログイン名、ラベル名のリスト、状態
   * - ``github.created`` 、 ``github.updated``
     - Issue、プルリクエスト
     - 作成日時と更新日時。ファイルには値がありません
   * - ``github.path``
     - ファイル
     - リポジトリ内のパス
   * - ``github.roles``
     - すべて
     - 検索ロール（「権限」を参照）。スクリプトで参照する場合のみ設定されます

権限
====

「権限」フィールドとスクリプトの関係
------------------------------------

- スクリプトに ``role=`` の行がない場合、文書のロールはデータストア設定の「権限」フィールドの値だけです。コラボレーターは取得せず、``user_name`` は不要で、``default_permissions`` と ``public_permissions`` は効果がありません。プライベートリポジトリの内容も、「権限」フィールドで指定したユーザーが検索できます。
- ``role=github.roles`` を指定した場合、文書のロールは ``github.roles`` の値に置き換わります。コネクタは「権限」フィールドの値を ``github.roles`` に含めるため、「権限」フィールドの値も引き続き適用されます。
- ロールが1つもない文書は、検索されません。

``github.roles`` には次のものが含まれます:

- リポジトリを読めるコラボレーター（チーム経由、Organizationの基本権限、オーナーとしてのアクセスを含む）
- ``default_permissions`` の値
- データストア設定の「権限」フィールドの値
- パブリックリポジトリの場合は ``public_permissions`` の値

チームやグループのロールはありません。

.. warning::

   ``github.roles`` を使う場合は、「権限」フィールドから ``{role}guest`` を削除してください。新規作成画面は、このフィールドに ``{role}guest`` （ログインしていない匿名の検索ユーザーに与えられるロール）を初期入力します。そのままにすると ``github.roles`` に加えられ、プライベートな内容もログインせずに検索できるようになります。「権限」フィールドまたは ``default_permissions`` にゲストロールがある場合、コネクタはクロールごとに警告をログに出力します。

ユーザー名の対応
----------------

``user_name`` は、GitHubユーザーのどの名前が |Fess| のユーザー名と一致するかを指定します。

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - 使用する名前
     - 注意
   * - ``saml``
     - Organization内のSAMLアイデンティティのNameID
     - OrganizationでSAMLシングルサインオンを使っている必要があります
   * - ``verified_email``
     - Organizationが検証済みのドメインのメールアドレス
     - Organizationのメンバーのみが対象です。外部コラボレーターにはロールが付与されません
   * - ``login``
     - GitHubのログイン名
     - ログイン名がディレクトリから発行される環境（Enterprise Managed Users、GitHub Enterprise Server）でのみ使用してください。それ以外ではログイン名を本人が選べるため、|Fess| の別の人の名前と一致する可能性があります

``saml`` と ``verified_email`` は、Organizationが所有するリポジトリが対象です。

名前は、GitHubが返すとおりに（大文字小文字を変えずに）使用します。|Fess| はロールを大文字小文字を区別して照合するため、|Fess| のユーザー名と大文字小文字まで一致している必要があります。名前を持たないコラボレーターと、ロールにできない名前（ゲストユーザー名など）のコラボレーターは除外し、ログに出力します。

パブリックリポジトリ
--------------------

パブリックリポジトリにだけ付与したい権限は、``default_permissions`` ではなく ``public_permissions`` に指定します。``internal`` のリポジトリは、プライベートと同じ扱いです。

``{role}guest`` が適用されるのは匿名の検索だけで、ログインした |Fess| ユーザーはゲストロールを持ちません。ログインしたユーザーにもパブリックリポジトリを表示するには、全員が持つ権限を ``public_permissions`` に追加します（例: ``{role}guest,{group}staff``）。

削除されたコンテンツと取り消されたアクセス権
============================================

スクリプトが ``github.roles`` を使う場合、データストア設定で指定していなければ ``keep_expires_docs=false`` になります。クロールが成功すると、そのクロールで読み取られなかった文書は削除されます。アクセス権を取り消されたユーザーのロールを持つ古い文書も削除されます。

``github.roles`` を使わない場合は |Fess| の既定の動作になり、GitHubで削除した内容は、文書の有効期限（全般設定の「以前のドキュメントを削除」、既定は3日）が切れるまで検索できる状態で残ります。

.. warning::

   クロールが失敗している間は、古い文書は削除されず、有効期限が切れるまで検索できる状態で残ります。取り消されたアクセス権を持つ文書も同様です。「システム情報」→「障害URL」を監視してください。

エラー処理
==========

- リポジトリの一覧取得、権限の取得、ファイルの取得などに失敗すると、そのリポジトリの処理を打ち切って次のリポジトリに進みます。文書を索引化できなかった場合は、次の文書に進みます。
- 失敗が1件でもあると、最後にクロールを失敗とし、以前のクロールの文書は削除しません。クローラージョブ自体の状態は ``ok`` のままなので、「システム情報」→「障害URL」とクローラーのログを確認してください。
- GitHubのレート制限を受けた場合は、制限が解除されるまで待ちます。待ち時間の合計が ``max_rate_limit_wait`` を超える場合は失敗します。
- ファイルは1件につき1回のリクエストが必要です。大規模な環境でレート制限により失敗する場合は、``max_rate_limit_wait`` を増やすか、``repositories`` 、 ``content`` 、 ``file_suffixes`` で対象を絞ってください。
- Issueが無効なリポジトリと、空のリポジトリは、失敗にはなりません。

制限事項
========

- 増分クロールはありません。リポジトリのコメントは、そのリポジトリをクロールする間メモリに保持します。
- Discussions、Wiki、添付ファイル、ファイルの履歴、デフォルトブランチ以外のブランチは索引化しません。
- プルリクエストのレビュー本体に書かれた要約コメントは索引化しません（行へのレビューコメントは索引化します）。
- シンボリックリンク、サブモジュール、テキストではないファイル（NUL文字を含むもの）は索引化しません。ファイルはUTF-8として読み込みます。

トラブルシューティング
======================

クロールが開始時に失敗する
--------------------------

1. ``token`` 、または ``app_id`` 、 ``private_key`` 、 ``installation_id`` の3つが指定されているか確認します
2. ``private_key`` が暗号化されていないPEMで、改行が ``\n`` になっているか確認します
3. ``role=github.roles`` を指定した場合は、``user_name`` が指定されているか確認します

リポジトリが失敗する
--------------------

1. 認証情報がそのリポジトリを参照でき、必要な権限を持つか確認します
2. リポジトリ名が変更されていないか確認します。コネクタはHTTPリダイレクトに従わないため、現在の名前を指定してください
3. ``user_name=saml`` の場合は、OrganizationのSAMLの設定が認証情報から参照できるか確認します

検索結果に表示されない
----------------------

1. スクリプトが ``role=github.roles`` の場合は、|Fess| のユーザー名が ``user_name`` で指定した名前（大文字小文字を含む）と一致するか確認します
2. コラボレーターが名前を持たないために除外されていないか、ログを確認します
3. ``role=`` の行がない場合は、「権限」フィールドが空になっていないか確認します

参考情報
========

- :doc:`ds-overview` - データストアコネクタ概要
- :doc:`ds-git` - Gitコネクタ
- :doc:`../../admin/dataconfig-guide` - データストア設定ガイド
- :doc:`../../admin/failureurl-guide` - 障害URL
- :doc:`../../admin/plugin-guide` - プラグイン管理ガイド
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
