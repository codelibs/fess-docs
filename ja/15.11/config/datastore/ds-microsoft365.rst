==================================
Microsoft 365コネクタ
==================================

概要
====

Microsoft 365コネクタは、Microsoft 365サービス（OneDrive、OneNote、Teams、SharePoint、Outlookメール）からデータを取得して
|Fess| のインデックスに登録する機能を提供します。

この機能には ``fess-ds-microsoft365`` プラグインが必要です。

.. note::

   このコネクタが対象とするSharePointはSharePoint Online（Microsoft 365）です。オンプレミス版の
   SharePoint Server（2013、2016、2019、Subscription Edition）をクロールする場合は、
   :doc:`ds-sharepoint` を使用してください。

対応サービス
============

- **OneDrive**: ユーザードライブ、グループドライブ、共有ドキュメント
- **OneNote**: ノートブック（サイト、ユーザー、グループ）
- **Teams**: チャネル、メッセージ、チャット
- **SharePoint Document Libraries**: ドキュメントライブラリメタデータ
- **SharePoint Lists**: リストとリストアイテム
- **SharePoint Pages**: サイトページ、ニュース記事
- **Outlookメール** （Experimental）: 指定したメールボックスのメッセージ本文（後述の「Outlookメール（Experimental）」を参照）

前提条件
========

1. プラグインのインストールが必要です
2. Azure ADアプリケーション登録が必要です
3. Microsoft Graph API権限の設定と管理者同意が必要です
4. Java 21、|Fess| 15.2.0以上

プラグインのインストール
------------------------

方法1: JARファイルを直接配置

::

    # CodeLibsリポジトリからダウンロード（15.8.0 以降は Maven Central にありません）
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # 配置
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # または
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

方法2: ソースからビルド

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

インストール後、|Fess| を再起動してください。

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
     - Microsoft 365 OneDrive
   * - ハンドラ名
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - 有効
     - オン

.. warning::

   「新規作成」画面は「権限」欄に ``{role}guest`` を初期入力します。OneDrive、OneNote、Teams、SharePoint ドキュメントライブラリ、SharePoint リスト、SharePoint ページの各データストアは、「権限」欄の値をすべての文書のロール（ ``file.roles`` や ``message.roles`` など）に追加します。そのままにすると、個人の OneDrive のファイルや Teams のチャットメッセージを含むすべての文書が、ログインしていないユーザーを含む誰でも検索できるようになります。Microsoft 365 側の権限を適用する場合は、「権限」欄から ``{role}guest`` を削除して、クロールし直してください。SharePoint のリストとページ、OneNote のサイトノートブックには Microsoft 365 の権限が付かないため、閲覧者を ``default_permissions`` または「権限」欄に指定しないと、誰も検索できません。Outlookメールのデータストアは、ゲストロールがあるとエラーで停止します（「Outlookメール（Experimental）」を参照）。

パラメーター設定（共通）
------------------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

共通パラメーター一覧
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - パラメーター
     - 必須
     - 説明
   * - ``tenant``
     - はい
     - Azure ADテナントID
   * - ``client_id``
     - はい
     - アプリ登録のクライアントID
   * - ``client_secret``
     - はい（ ``username`` と ``password`` を指定する場合は不要）
     - アプリ登録のクライアントシークレット
   * - ``username``
     - いいえ
     - 委任認証のユーザー名。 ``OneNoteDataStore`` で必須（後述の「データストア別の必要な権限」を参照）
   * - ``password``
     - いいえ
     - 委任認証のパスワード。 ``username`` と必ず一緒に指定
   * - ``number_of_threads``
     - いいえ
     - 並列処理スレッド数（デフォルト: 1）
   * - ``ignore_error``
     - いいえ
     - エラー時も処理を継続（デフォルト: false）
   * - ``max_content_length``
     - いいえ
     - 取得コンテンツの最大サイズ（デフォルト: -1、無制限）
   * - ``cache_size``
     - いいえ
     - ユーザー・グループ情報のキャッシュサイズ（デフォルト: 10000）
   * - ``proxy_host``
     - いいえ
     - HTTPプロキシホスト
   * - ``proxy_port``
     - いいえ
     - HTTPプロキシポート
   * - ``proxy_username``
     - いいえ
     - プロキシ認証ユーザー名
   * - ``proxy_password``
     - いいえ
     - プロキシ認証パスワード

Azure ADアプリケーション登録
============================

1. Azure Portalでアプリケーションを登録
---------------------------------------

https://portal.azure.com でAzure Active Directoryを開く:

1. 「アプリの登録」→「新規登録」をクリック
2. アプリケーション名を入力
3. サポートされているアカウントの種類を選択
4. 「登録」をクリック

2. クライアントシークレットの作成
---------------------------------

「証明書とシークレット」で:

1. 「新しいクライアントシークレット」をクリック
2. 説明と有効期限を設定
3. シークレット値をコピー（後で確認できないので注意）

3. API権限の追加
----------------

「APIのアクセス許可」で:

1. 「アクセス許可の追加」をクリック
2. 「Microsoft Graph」を選択
3. 「アプリケーションの許可」を選択（OneNoteは「委任されたアクセス許可」。後述のOneNoteDataStoreを参照）
4. 必要な権限を追加（下記参照）
5. 「管理者の同意を与えます」をクリック

データストア別の必要な権限
==========================

OneDriveDataStore
-----------------

必須権限:

- ``Files.Read.All``

条件付き権限:

- ``User.Read.All`` - user_drive_crawler=true の場合
- ``Group.Read.All`` - group_drive_crawler=true の場合
- ``Sites.Read.All`` - shared_documents_drive_crawler=true の場合

OneNoteDataStore
----------------

.. note::

   Microsoftは2025年3月31日にMicrosoft GraphのOneNote APIのアプリ専用アクセスを廃止したため、 ``OneNoteDataStore`` はユーザーとしてサインインする必要があります。OneNote用のデータストア設定のパラメーターにだけ ``username`` と ``password`` を指定してください（そこでは ``client_secret`` は不要です）。片方だけの指定はエラーになります。アプリ登録で「パブリック クライアント フローを許可する」を有効にし、以下の権限を **委任されたアクセス許可** として付与して管理者の同意を与えてください。このアカウントは、多要素認証や、このサインインをブロックする条件付きアクセス ポリシーの対象にできません（Microsoftが非推奨としているリソース所有者パスワード資格情報フローを使います）。クロールできるのはこのアカウントが閲覧できる範囲だけです。読み取れるサイトのノートブック、メンバーになっているグループのノートブック、個人のノートブックは所有者がこのアカウントに共有したものに限られます。

必須権限:

- ``Notes.Read.All``

条件付き権限:

- ``User.Read.All`` - user_note_crawler=true の場合
- ``Group.Read.All`` - group_note_crawler=true の場合
- ``Sites.Read.All`` - site_note_crawler=true の場合

TeamsDataStore
--------------

必須権限:

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

条件付き権限:

- ``Chat.Read.All`` - chat_id を指定する場合
- ``Files.Read.All`` - append_attachment=true の場合

SharePointDocLibDataStore
-------------------------

必須権限:

- ``Files.Read.All``
- ``Sites.Read.All``

または ``Sites.Selected`` （site_id 指定時、サイト毎に設定必要）

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

必須権限:

- ``Sites.Read.All``

または ``Sites.Selected`` （site_id 指定時、サイト毎に設定必要）

OutlookDataStore
----------------

必須権限:

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read`` は、クロールするメールボックスに限定できます。Microsoft Entra IDで同意する代わりに、対象のメールボックスを含む管理スコープを指定して、Exchange OnlineのRBACロール ``Application Mail.Read`` をアプリケーションに割り当てます（`アプリケーションのロールベースのアクセス制御 <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__ を参照）。Entra IDでの ``Mail.Read`` の同意は併用しないでください。2つの付与は加算されるため、アプリケーションがすべてのメールボックスを読めるようになります。``Mail.ReadBasic`` ではメッセージ本文を取得できません。

スクリプト設定
==============

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

利用可能なフィールド:

- ``file.name`` - ファイル名
- ``file.description`` - ファイルの説明
- ``file.contents`` - テキストコンテンツ
- ``file.mimetype`` - MIMEタイプ
- ``file.filetype`` - ファイルタイプ
- ``file.created`` - 作成日時
- ``file.last_modified`` - 最終更新日時
- ``file.size`` - ファイルサイズ
- ``file.web_url`` - ブラウザで開くURL
- ``file.url`` - ファイルURL
- ``file.id`` - ドライブアイテムID
- ``file.ctag`` - 変更タグ（cTag）
- ``file.etag`` - エンティティタグ（eTag）
- ``file.webdav_url`` - WebDAV URL
- ``file.parent_id`` - 親フォルダのID
- ``file.parent_name`` - 親フォルダ名
- ``file.parent_path`` - 親フォルダのパス
- ``file.roles`` - アクセス権限

.. note::

   上記以外にも ``file.createdby_user`` 、 ``file.last_modifiedby_user`` 、 ``file.image`` 、
   ``file.video`` 、 ``file.special_folder`` などのMicrosoft Graphのメタデータフィールドが利用可能です。

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

利用可能なフィールド:

- ``notebook.name`` - ノートブック名
- ``notebook.contents`` - セクションとページの統合コンテンツ（セクション グループ内のものを含む）
- ``notebook.size`` - コンテンツサイズ（文字数）
- ``notebook.created`` - 作成日時
- ``notebook.last_modified`` - 最終更新日時
- ``notebook.web_url`` - ブラウザで開くURL
- ``notebook.roles`` - アクセス権限

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

利用可能なフィールド:

- ``message.title`` - メッセージタイトル
- ``message.content`` - メッセージコンテンツ
- ``message.body`` - メッセージ本文（HTMLを含む生データ）
- ``message.subject`` - メッセージ件名
- ``message.summary`` - メッセージの要約
- ``message.importance`` - 重要度
- ``message.from`` - 送信者情報
- ``message.created_date_time`` - 作成日時
- ``message.last_modified_date_time`` - 最終更新日時
- ``message.last_edited_date_time`` - 最終編集日時
- ``message.deleted_date_time`` - 削除日時
- ``message.web_url`` - ブラウザで開くURL
- ``message.id`` - メッセージID
- ``message.etag`` - エンティティタグ
- ``message.locale`` - ロケール
- ``message.chat_id`` - チャットID
- ``message.reply_to_id`` - 返信元メッセージID
- ``message.channel_identity`` - チャネル識別情報（チームID・チャネルID）
- ``message.mentions`` - メンション情報
- ``message.attachments`` - 添付ファイル情報
- ``message.replies`` - 返信メッセージ
- ``message.hosted_contents`` - インラインコンテンツ（画像など）
- ``message.roles`` - アクセス権限

トップレベルフィールド（チャネルメッセージの場合のみ設定されます）:

- ``team`` - チーム（Microsoft Graphの ``Group`` オブジェクト）
- ``channel`` - チャネル（Microsoft Graphの ``Channel`` オブジェクト）
- ``parent`` - 親メッセージ（返信メッセージの場合に設定）

メンバーと権限:

- 共有チャネルの権限は、共有先のチームのメンバーや他テナントのメンバーを含むすべてのメンバー（``allMembers``）から付けます。
- チャットは1つの文書として索引するため、メンバーにロールが付くのは、共有された履歴（``visibleHistoryStartDateTime``）が文書の最初のメッセージ（システムイベントを除く）まで届く場合だけです。履歴の一部だけを共有されて追加されたメンバーは、そのチャットを検索できません。

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

利用可能なフィールド:

- ``doclib.name`` - ドキュメントライブラリ名
- ``doclib.description`` - ライブラリの説明
- ``doclib.content`` - 検索用統合コンテンツ
- ``doclib.created`` - 作成日時
- ``doclib.modified`` - 最終更新日時
- ``doclib.url`` - SharePoint URL
- ``doclib.web_url`` - ブラウザで開くURL
- ``doclib.id`` - ドキュメントライブラリID
- ``doclib.type`` - ドキュメントタイプ
- ``doclib.site_name`` - サイト名
- ``doclib.site_url`` - サイトURL
- ``doclib.roles`` - アクセス権限

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

利用可能なフィールド:

- ``item.title`` - リストアイテムのタイトル
- ``item.content`` - テキストコンテンツ
- ``item.created`` - 作成日時
- ``item.modified`` - 最終更新日時
- ``item.url`` - SharePoint URL
- ``item.web_url`` - ブラウザで開くURL
- ``item.id`` - リストアイテムID
- ``item.content_type`` - コンテンツタイプ
- ``item.fields`` - すべてのフィールドのマップ
- ``item.roles`` - アクセス権限

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

利用可能なフィールド:

- ``page.title`` - ページタイトル
- ``page.content`` - ページコンテンツ
- ``page.created`` - 作成日時
- ``page.modified`` - 最終更新日時
- ``page.url`` - SharePoint URL
- ``page.web_url`` - ブラウザで開くURL
- ``page.id`` - ページID
- ``page.description`` - ページの説明
- ``page.author`` - 作成者
- ``page.type`` - ページタイプ（news/article/page）
- ``page.site_name`` - サイト名
- ``page.site_url`` - サイトURL
- ``page.promotion_state`` - プロモーション状態
- ``page.roles`` - アクセス権限

公開されていないページ: ``publishingState.level`` が ``published`` のページと、Graphがレベルを返さないページだけを索引します。
チェックアウトされたページ（下書き、または未公開の変更がある公開済みページ）は、Graphが最新版を返し、公開版を読む手段がないためスキップします。
以前のクロールで索引した文書は、有効期限が切れるまで残ります。パラメーターに ``keep_expires_docs=false`` を指定すると、次にクロールが成功した後に削除されます。

Outlookメール
-------------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

利用可能なフィールド:

- ``mail.title`` - 件名
- ``mail.content`` - 本文（テキスト）
- ``mail.from`` - 差出人（``名前 <アドレス>`` 形式）
- ``mail.to`` - 宛先（カンマ区切り）
- ``mail.cc`` - Cc（カンマ区切り。Bccは読み取りません）
- ``mail.mailbox`` - メールボックスのユーザープリンシパル名
- ``mail.id`` - メッセージID
- ``mail.web_url`` - Outlook on the webでメッセージを開くリンク
- ``mail.roles`` - アクセス権限
- ``mail.received_date_time`` - 受信日時
- ``mail.sent_date_time`` - 送信日時
- ``mail.created_date_time`` - 作成日時
- ``mail.last_modified_date_time`` - 最終更新日時

データストア別の追加パラメーター
================================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Microsoft 365 グループのドライブ（ ``group_drive_crawler`` ）のファイルには、ファイル自体の権限によるロールに加えて、すべてグループのロールが付きます。そのため、グループの一部のメンバーだけに共有したファイルやフォルダも、グループの全メンバーが検索できます。インデックスしたくないファイルは ``exclude_pattern`` で除外してください。これはファイルの URL（ ``file.url`` 、パーセントエンコードされた形式）全体に一致させる正規表現です（例: ``exclude_pattern=.*/Confidential/.*`` ）。このパターンは、そのデータストア設定でクロールするすべてのドライブに適用されます。

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
-----------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

Outlookメール
-------------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - パラメーター
     - 必須
     - 説明
   * - ``mailboxes``
     - はい
     - クロールするメールボックスのカンマ区切りリスト（ユーザープリンシパル名またはオブジェクトID）。すべてのメールボックスを対象にする指定はありません
   * - ``default_permissions``
     - いいえ
     - このデータストア設定のすべてのメッセージに追加する権限。ここで指定した人は、設定内のすべてのメールボックスを読めます

``tenant`` 、 ``client_id`` 、 ``client_secret`` も必須です。``username`` と ``password`` は指定できません。プロキシのパラメーターは適用されます。``number_of_threads`` 、 ``ignore_error`` 、 ``include_pattern`` 、 ``exclude_pattern`` は使用しません。メールボックスは1つずつ読み取ります。

Outlookメール（Experimental）
=============================

``OutlookDataStore`` は、``mailboxes`` で指定したメールボックスのメッセージ本文を、メッセージとメールボックスの組ごとに1文書として索引化します。``fess-ds-microsoft365`` プラグイン15.11以降に含まれます。

.. note::

   このデータストアは新しく、実験的（Experimental）な位置づけです。今後、パラメーターや動作が変わる可能性があります。問題の報告や機能の要望は、リポジトリの `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__ にお寄せください。

メッセージを閲覧できるユーザー
------------------------------

各メッセージは、次のロールで索引化します:

- そのメールボックスのアカウント（オブジェクトIDとユーザープリンシパル名。Active Directoryの短い名前など、別の名前で |Fess| にログインするユーザーは一致しません）
- ``default_permissions``
- データストア設定の「権限」フィールド

代理人、メンバー、フォルダーの共有は、Microsoft 365から読み取りません。スクリプトの ``role=mail.roles`` は残してください。ない場合、文書のロールは「権限」フィールドだけになり、ロールが1つもないメッセージがあるとクロールは失敗します。

.. warning::

   新規作成画面が「権限」フィールドに初期入力する ``{role}guest`` を削除してください。「権限」または ``default_permissions`` にゲストロールがあると、クロールは何も読み取る前にエラーで停止します。

- **個人のメールボックス**: 「権限」と ``default_permissions`` を空にすると、本人だけがメッセージを検索できます。
- **共有メールボックス**: 専用のデータストア設定を作成し、閲覧できる人を「権限」で指定します。共有メールボックス自身のアカウントにも、他のメールボックスと同様にロールが付きます。Microsoftが共有メールボックスに推奨しているように、そのアカウントのサインインをブロックしていれば、そのロールを持つ人はいません。
- 「権限」や ``default_permissions`` で指定した人は、設定内のすべてのメールボックスを読めるため、個人と共有のメールボックスを1つの設定に混在させないでください。

読み取る範囲
------------

各メールボックスのすべてのメールフォルダーを読み取ります。下書きと、迷惑メールおよび削除済みアイテムの直下にあるメッセージは除きます。この2つのフォルダーのサブフォルダーにあるメッセージは索引化します。同じメッセージが2つのメールボックスにある場合は、それぞれの閲覧者を持つ2つの文書になります。

Outlookメールの制限事項
-----------------------

- 日付による絞り込みと増分クロールはありません。毎回すべてのメッセージを読み取って索引化し、変更や削除は次の実行で反映されます。
- メールボックスまたはメッセージの失敗があるクロールはエラーで終了し、障害URLを記録して、古い文書を削除しません。失敗が続く間は、削除したメール、対象から外したメールボックス、取り消した閲覧者が、クロールが成功するか文書の有効期限が切れるまで、検索できる状態で残ります。該当の指定を修正するか、削除してください。
- 閲覧者は、最後に成功したクロール時点のものです。後で別の人に割り当てられたユーザープリンシパル名は、それまで古い文書に一致します。
- メールボックスの一覧取得中にメッセージが移動または削除されると、別のメッセージが次の実行まで取得されない場合があります。
- 索引化するのはメッセージ本文だけで、添付ファイルは対象外です。暗号化や権利保護されたメールは、読み取れる本文がない場合があります。
- 予定表、連絡先、Microsoft 365グループのメールボックス、アーカイブメールボックスはクロールしません。
- 指定しなければ ``keep_expires_docs`` は ``false`` になり、古いロールを持つ文書は次に成功したクロールで削除されます。

使用例
======

OneDrive全ドライブのクロール
----------------------------

パラメーター:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

スクリプト:

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

特定チームのTeamsメッセージをクロール
--------------------------------------

パラメーター:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

スクリプト:

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

SharePointリストのクロール
--------------------------

パラメーター:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

スクリプト:

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

トラブルシューティング
======================

認証エラー
----------

**症状**: ``Authentication failed`` または ``Insufficient privileges``

**確認事項**:

1. テナントID、クライアントID、クライアントシークレットが正しいか確認
2. Azure Portalで必要なAPI権限が付与されているか確認
3. 管理者の同意が与えられているか確認
4. クライアントシークレットの有効期限を確認

APIレート制限エラー
-------------------

**症状**: ``429 Too Many Requests``

**解決方法**:

1. ``number_of_threads`` を減らす（1または2に設定）
2. クロール間隔を長くする
3. ``ignore_error=true`` を設定して継続処理

データが取得できない
--------------------

**症状**: クロールは成功するがドキュメントが0件

**確認事項**:

1. 対象のデータが存在するか確認
2. API権限が正しく設定されているか確認
3. ユーザー/グループドライブクローラーの設定を確認
4. ログでエラーメッセージを確認

SharePointサイトIDの確認方法
----------------------------

PowerShellで確認:

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

または、Microsoft Graph APIで:

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

大量データのクロール
--------------------

**解決方法**:

1. 複数のデータストアに分割（サイト単位、ドライブ単位など）
2. スケジュール設定で負荷分散
3. ``number_of_threads`` を調整して並列処理
4. 特定のフォルダ/サイトのみをクロール

参考情報
========

- :doc:`ds-overview` - データストアコネクタ概要
- :doc:`ds-sharepoint` - SharePoint Serverコネクタ（オンプレミス版）
- :doc:`ds-gsuite` - Google Workspaceコネクタ
- :doc:`../../admin/dataconfig-guide` - データストア設定ガイド
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
