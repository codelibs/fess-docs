==================================
Dropboxコネクタ
==================================

概要
====

Dropboxコネクタは、Dropboxのクラウドストレージからファイルを取得して
|Fess| のインデックスに登録する機能を提供します。

この機能には ``fess-ds-dropbox`` プラグインが必要です。

対応サービス
============

- Dropbox（ファイルストレージ）
- Dropbox Paper（ドキュメント）

前提条件
========

1. プラグインのインストールが必要です
2. Dropbox開発者アカウントとアプリケーションの作成が必要です
3. アクセストークンまたはリフレッシュトークンの取得が必要です（リフレッシュトークンはプラグイン15.10.2以降）

プラグインのインストール
------------------------

管理画面の「システム」→「プラグイン」からインストールします:

1. `CodeLibsリポジトリ <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-dropbox/>`__ から ``fess-ds-dropbox-X.X.X.jar`` をダウンロード（15.8.0以降はMaven Centralにありません）
2. プラグイン管理画面からアップロードしてインストール
3. |Fess| を再起動

または、詳細は :doc:`../../admin/plugin-guide` を参照してください。

.. note::

   プラグイン15.10.2以前に含まれるDropbox SDKは、Dropbox APIとのTLSハンドシェイクに失敗し（ ``SSLHandshakeException`` ）、クロールできません。プラグイン15.10.3以降を使用してください。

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
     - Company Dropbox
   * - ハンドラ名
     - DropboxDataStore または DropboxPaperDataStore
   * - 有効
     - オン

パラメーター設定
----------------

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

パラメーター一覧
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - パラメーター
     - 必須
     - 説明
   * - ``access_token``
     - ``refresh_token`` を使わない場合
     - Dropboxのアクセストークン（App Consoleで生成）。約4時間で失効するため、定期的なクロールには、プラグイン15.10.2以降の ``refresh_token`` を使用してください。 ``refresh_token`` を指定した場合は使われません
   * - ``refresh_token``
     - いいえ
     - プラグイン15.10.2以降。Dropboxのリフレッシュトークン。必要なときにアクセストークンを自動で取得します（「リフレッシュトークンによる認証」を参照）
   * - ``app_key``
     - ``refresh_token`` 指定時
     - プラグイン15.10.2以降。Dropboxアプリのアプリキー
   * - ``app_secret``
     - ``refresh_token`` 指定時
     - プラグイン15.10.2以降。Dropboxアプリのアプリシークレット
   * - ``basic_plan``
     - いいえ
     - 個人アカウントの場合は ``true``、チームアカウントの場合は ``false``\ （デフォルト: ``false``）
   * - ``use_team_folder_members``
     - いいえ
     - プラグイン15.10.1以降。チームフォルダのファイルに、そのフォルダに直接またはグループ経由で参加しているメンバーのロールだけを付与します。 ``false`` を指定すると全チームメンバーのロールを付与します（デフォルト: ``true``）。「チームフォルダのメンバー」を参照してください
   * - ``proxy_host``
     - いいえ
     - Dropbox への接続に使う HTTP プロキシのホスト名。未設定の場合は Dropbox へ直接接続します。 JVM のプロキシ設定（ ``-Dhttps.proxyHost`` など）は Dropbox SDK が使わないため、プロキシ経由でしか外部に接続できない環境ではこのパラメーターを設定してください。Dropbox と Dropbox Paper の両方のデータストアに適用されます。プロキシ認証用のパラメーターはありません
   * - ``proxy_port``
     - ``proxy_host`` 指定時のみ
     - HTTP プロキシのポート番号。 ``proxy_host`` を指定したときに、これが未指定か数値でない場合、データストアはエラーになります
   * - ``max_size``
     - いいえ
     - インデックス対象の最大ファイルサイズ（バイト）（デフォルト: ``10000000``）
   * - ``number_of_threads``
     - いいえ
     - クロールに使用するスレッド数（デフォルト: ``1``）
   * - ``ignore_folder``
     - いいえ
     - フォルダメタデータをスキップするかどうか（デフォルト: ``true``）
   * - ``ignore_error``
     - いいえ
     - コンテンツ抽出時のエラーを無視するかどうか（デフォルト: ``true``）
   * - ``supported_mimetypes``
     - いいえ
     - 許可するMIMEタイプの正規表現パターン（カンマ区切り）（デフォルト: ``.*``）
   * - ``include_pattern``
     - いいえ
     - クロール対象に含めるURLパターン
   * - ``exclude_pattern``
     - いいえ
     - クロール対象から除外するURLパターン
   * - ``default_permissions``
     - いいえ
     - インデックスされたドキュメントのデフォルト権限（カンマ区切り）
   * - ``max_cached_content_size``
     - いいえ
     - メモリにキャッシュするコンテンツの最大サイズ（バイト）。これを超えるコンテンツは一時ファイルに書き出されます（デフォルト: ``1048576``）

スクリプト設定
--------------

Dropboxファイルの場合
~~~~~~~~~~~~~~~~~~~~~

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

利用可能なフィールド:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - フィールド
     - 説明
   * - ``file.url``
     - ファイルのプレビューリンク
   * - ``file.contents``
     - ファイルのテキストコンテンツ
   * - ``file.mimetype``
     - ファイルのMIMEタイプ
   * - ``file.filetype``
     - ファイルタイプ
   * - ``file.name``
     - ファイル名
   * - ``file.path_display``
     - ファイルのパス
   * - ``file.size``
     - ファイルサイズ（バイト）
   * - ``file.client_modified``
     - クライアント側での最終更新日時
   * - ``file.server_modified``
     - サーバー側での最終更新日時
   * - ``file.roles``
     - ファイルのアクセス権限
   * - ``file.id``
     - DropboxファイルID
   * - ``file.path_lower``
     - 小文字のファイルパス
   * - ``file.parent_shared_folder_id``
     - 親共有フォルダID
   * - ``file.content_hash``
     - コンテンツハッシュ
   * - ``file.rev``
     - ファイルリビジョン

Dropbox Paperの場合
~~~~~~~~~~~~~~~~~~~

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

利用可能なフィールド:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - フィールド
     - 説明
   * - ``paper.url``
     - Paperドキュメントのプレビューリンク
   * - ``paper.contents``
     - Paperドキュメントのテキストコンテンツ
   * - ``paper.mimetype``
     - MIMEタイプ
   * - ``paper.filetype``
     - ファイルタイプ
   * - ``paper.title``
     - Paperドキュメントのタイトル
   * - ``paper.owner``
     - Paperドキュメントの所有者
   * - ``paper.roles``
     - ドキュメントのアクセス権限
   * - ``paper.revision``
     - Paperドキュメントのリビジョン

Dropbox認証の設定
=================

アカウント種別とアクセストークン
--------------------------------

このコネクタは ``basic_plan`` パラメーターによって2つの動作モードを切り替えます。
作成すべきアプリとアクセストークンの種類が異なるため、最初に確認してください。

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - モード
     - ``basic_plan``
     - 説明
   * - チームアカウント（デフォルト）
     - ``false``
     - Dropbox Business（チーム）アカウント向けです。チーム管理者の権限を持つアクセストークンが必要で、チームメンバーのファイルとチームフォルダを横断的にクロールします。
   * - 個人アカウント
     - ``true``
     - 個人（非チーム）アカウント向けです。通常のスコープ付きアクセストークンを使用し、そのアカウント内のファイルを直接クロールします。

.. note::
   デフォルト（``basic_plan=false``）ではチーム管理用のAPI（チームメンバー一覧、メンバー単位のファイルアクセス、チームフォルダ）を使用するため、
   Dropbox Businessアカウントとチーム管理者権限を持つトークンが必須です。個人アカウントを利用する場合は必ず ``basic_plan=true`` を設定してください。

アクセストークンの取得手順
--------------------------

1. Dropbox App Consoleでアプリを作成
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

https://www.dropbox.com/developers/apps にアクセス:

1. 「Create app」をクリック
2. APIタイプで「Scoped access」を選択
3. アクセスタイプを選択（チームアカウントを横断的にクロールする場合は「Full Dropbox」を推奨）
4. アプリ名を入力して作成

2. 権限の設定
~~~~~~~~~~~~~

「Permissions」タブで必要な権限を選択:

**ファイル・Paperのクロールに必要な権限**:

- ``files.metadata.read`` - ファイルのメタデータ読み取り
- ``files.content.read`` - ファイルおよびPaperドキュメントのコンテンツ読み取り
- ``sharing.read`` - 共有情報の読み取り

**チームアカウント**\ （``basic_plan=false``）\ **で追加で必要な権限**:

- ``members.read`` - チームメンバー一覧の読み取り
- ``groups.read`` - グループのメンバーの読み取り（メンバーにグループを含むチームフォルダ）
- チームデータ／チームスペースへのアクセス権限（メンバー単位のファイルおよびチームフォルダのクロールに必要）

.. note::
   チームアカウントモードでは、チーム管理者として各メンバーやチームフォルダにアクセスします。
   Permissionsタブで上記のチーム関連権限を有効にし、チーム管理者のトークンを生成してください。

3. アクセストークンの生成
~~~~~~~~~~~~~~~~~~~~~~~~~

「Settings」タブで:

1. 「Generated access token」セクションまでスクロール
2. 「Generate」ボタンをクリック
3. 生成されたトークンをコピー（このトークンは一度しか表示されません）

App Consoleで生成するトークンは短期間のトークンで、約4時間で失効します。定期的なクロールには、リフレッシュトークン（プラグイン15.10.2以降。「リフレッシュトークンによる認証」を参照）を使用してください。以前に長期トークンとして発行されたトークンは引き続き使用できます。

.. warning::
   アクセストークンは安全に保管してください。このトークンがあれば
   Dropboxアカウントにアクセスできます。

4. トークンの設定
~~~~~~~~~~~~~~~~~

取得したトークンをパラメーターに設定:

::

    access_token=sl.your-dropbox-token-here

リフレッシュトークンによる認証
------------------------------

.. note::
   リフレッシュトークン認証は新しい機能のため、パラメーターや挙動は変わる可能性があります。期待どおりに動かない場合は `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__ に報告してください。

``refresh_token`` 、 ``app_key`` 、 ``app_secret`` の3つを指定すると、データストアがアクセストークンを自動で取得します。3つは必ず一緒に指定してください。これらはスクリプトから参照できません。

::

    refresh_token=<REFRESH_TOKEN>
    app_key=<APP_KEY>
    app_secret=<APP_SECRET>

リフレッシュトークンは次の手順で取得します（Dropboxの `OAuth Guide <https://developers.dropbox.com/oauth-guide>`__ も参照してください）。

1. `App Console <https://www.dropbox.com/developers/apps>`__ でアプリを開き、「Permissions」タブでクロールに必要な権限を選択して、アプリキーとアプリシークレットを控えます。
2. アプリキーを指定した次のURLをブラウザで開き、アクセスを許可します。 ``token_access_type=offline`` を指定することでリフレッシュトークンが発行されます。許可すると認可コードが表示されます。

   ::

       https://www.dropbox.com/oauth2/authorize?client_id=<APP_KEY>&response_type=code&token_access_type=offline

3. 認可コード（1回だけ使用できます）をトークンに交換します。

   ::

       curl https://api.dropboxapi.com/oauth2/token \
           -d grant_type=authorization_code \
           -d code=<AUTHORIZATION_CODE> \
           -d client_id=<APP_KEY> \
           -d client_secret=<APP_SECRET>

4. 応答の ``refresh_token`` の値を、パラメーターの ``refresh_token`` に指定します。

アプリの権限を変更した場合は、リフレッシュトークンを取得し直してください。

プラグイン15.10.2以降の機能です。更新する場合、3つのうち一部だけを指定した設定はエラーになります。たとえば ``access_token`` と ``app_key`` または ``app_secret`` だけを指定した設定は、これまではこれらが無視されていましたが、エラーになります。

個人アカウントの設定
====================

個人アカウントでの利用
----------------------

個人アカウント（チームアカウントではない）の場合、
``basic_plan`` パラメーターを ``true`` に設定してください:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=true

``false``\ （デフォルト）の場合はチームアカウントとして動作し、チームメンバーやチームフォルダのファイルをクロールします。
``true`` の場合は個人アカウントとして動作し、アカウント内のファイルを直接クロールします。

使用例
======

Dropboxファイル全体のクロール
------------------------------

パラメーター:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

スクリプト:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Dropbox Paperドキュメントのクロール
-----------------------------------

パラメーター:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

スクリプト:

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

権限付きクロール
----------------

パラメーター:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    default_permissions={role}admin

スクリプト（Dropboxファイル）:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

スクリプト（Dropbox Paper）:

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

特定のファイルタイプのみクロール
--------------------------------

特定のMIMEタイプのみをインデックス対象にするには、``supported_mimetypes`` パラメーターに
許可するMIMEタイプの正規表現をカンマ区切りで指定します。

.. note::
   データストアのスクリプトは1行ごとに ``フィールド名=式`` の独立した式として評価されます。
   そのため、複数行にまたがる ``if`` ブロックで複数のフィールドをまとめて代入することはできません。
   MIMEタイプによる絞り込みは、スクリプトではなく ``supported_mimetypes`` パラメーターで行ってください。

パラメーター（PDFとWordファイルのみ）:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    supported_mimetypes=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

スクリプト:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified
    role=file.roles

トラブルシューティング
======================

認証エラー
----------

**症状**: ``Invalid access token`` または ``401 Unauthorized``

**確認事項**:

1. アクセストークンが正しくコピーされているか確認
2. トークンの有効期限が切れていないか確認（アクセストークンは約4時間で失効します。定期的なクロールには、プラグイン15.10.2以降の ``refresh_token`` を使用してください）
3. Dropbox App Consoleで必要な権限が付与されているか確認
4. アプリが無効化されていないか確認

ファイルが取得できない
----------------------

**症状**: クロールは成功するがファイルが0件

**確認事項**:

1. アプリの「Access type」が適切か確認:

   - 「Full Dropbox」: Dropbox全体にアクセス可能
   - 「App folder」: 特定フォルダのみアクセス可能

2. 必要な権限が付与されているか確認:

   - ``files.metadata.read``
   - ``files.content.read``
   - ``sharing.read``

3. Dropboxアカウントにファイルが存在するか確認

APIレート制限エラー
-------------------

**症状**: ``429 Too Many Requests`` エラー

**解決方法**:

1. ``number_of_threads`` を小さくして同時リクエスト数を減らす
2. データストアをフォルダ単位などで複数に分割し、スケジュールをずらして実行する

.. note::
   ``basic_plan`` はアカウントの種別（チーム／個人）を切り替えるパラメーターであり、
   レート制限の調整には影響しません。アカウントに合わせて正しく設定してください。

Paperドキュメントが取得できない
-------------------------------

**症状**: Paperドキュメントがクロールされない

**確認事項**:

1. ハンドラ名が ``DropboxPaperDataStore`` になっているか確認
2. 権限に ``files.content.read`` が含まれているか確認
3. Paperドキュメントが実際に存在するか確認

大量のファイルがある場合
------------------------

**症状**: クロールに時間がかかる、またはタイムアウトする

**解決方法**:

1. データストアを複数に分割（フォルダ単位など）
2. スケジュール設定で負荷を分散
3. Basicプランの場合、APIレート制限に注意

権限とアクセス制御
==================

Dropboxのアクセス権限を反映
---------------------------

スクリプトで ``role=file.roles`` （Paperは ``role=paper.roles``）を指定すると、クロール時に求めたロールをドキュメントに付与できます:

パラメーター:

::

    access_token=sl.your-dropbox-token-here
    default_permissions={role}dropbox-users

スクリプト:

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified

``file.roles`` と ``paper.roles`` には、チームアカウント（``basic_plan=false``）の場合、ファイルを
取得した先のチームメンバー（チームフォルダのファイルは既定ではそのフォルダのメンバー）のメールアドレスに
対応するロールと、``default_permissions`` の値が含まれます。``basic_plan=true`` の場合は
``default_permissions`` の値だけで、指定がなければドキュメントは誰の検索結果にも表示されません。
チームフォルダのメンバーを除き、Dropboxの共有設定は反映されません。

チームフォルダのメンバー
------------------------

既定では、チームフォルダのファイルには、そのフォルダに直接またはグループ経由で参加しているメンバーのロールだけが付与されます。 ``use_team_folder_members=false`` を指定すると、全チームメンバーのロールになります（チームアカウントの ``DropboxDataStore`` のみ）。

- プラグイン15.10.1以降の機能です。15.10.0では、チームフォルダのファイルは全チームメンバーが検索できます。
- プラグイン15.10.3以降は、アーカイブ済みまたはアーカイブ処理中のチームフォルダをクロールしません。以前に登録した文書は有効期限まで残ります。
- フォルダとグループのメンバーを取得するため、 ``sharing.read`` と ``groups.read`` の権限が必要です。権限がないとクロールは失敗します。権限を追加しても発行済みのトークンには反映されないため、新しいトークンを取得してください。
- スクリプトに ``role=file.roles`` が必要です。指定がないと、メンバーのロールも ``default_permissions`` もドキュメントに付与されません。
- メンバーを取得できないチームフォルダはインデックスされず、クロールは失敗します。前回までに登録した文書は有効期限まで残ります。ただし、有効期限がない（全般設定の「以前のドキュメントを削除」が ``-1`` の）場合や ``keep_expires_docs=false`` を指定した場合は、クロールが失敗しても |Fess| 15.10が削除します。
- チームフォルダ自体に参加しているチームメンバーがいない場合（内側のフォルダにだけメンバーを追加している場合など）、そのファイルにはメンバーのロールが付かず、 ``default_permissions`` の権限でのみ検索できます。ログに警告が出力されます。
- メンバーはチームフォルダ自体から取得します。内側のフォルダのメンバーは使われないため、内側のフォルダにだけ追加されたメンバーには、チームフォルダの文書のロールが付きません。独自のメンバーを持つ内側のフォルダにも、チームフォルダのメンバーが適用されます。
- 15.10.0から更新しても、ロールが変わった文書は古い文書を置き換えないため、全チームメンバーが検索できる文書は有効期限（デフォルト設定では約3日）まで残ります。それまで検索されては困る場合は削除してください。

参考情報
========

- :doc:`ds-overview` - データストアコネクタ概要
- :doc:`ds-box` - Boxコネクタ
- :doc:`ds-gsuite` - Google Workspaceコネクタ
- :doc:`../../admin/dataconfig-guide` - データストア設定ガイド
- `Dropbox Developers <https://www.dropbox.com/developers>`_
- `Dropbox API Documentation <https://www.dropbox.com/developers/documentation>`_
