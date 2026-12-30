=======================================
|Fess| がクロールできるもの: 接続先一覧
=======================================

はじめに
========

このページは、Apache License 2.0 のオープンソースのエンタープライズ検索サーバー |Fess| が検索対象にできるデータソースの一覧です。
データソースごとに、何が取り込まれるか、そしてデータソースの権限も一緒に引き継がれるかを示します。
内容は |Fess| 15.10 に基づいており、ここに挙げるプラグインはバージョン 15.10.0 として公開されています。

|Fess| がコンテンツを収集する方法は 2 つあります。

- **クロール**: Web サイトではリンクをたどり、ファイルサーバーやオブジェクトストレージではディレクトリを順にたどります
- **データストアプラグイン** （\ ``fess-ds-*``\ ）: プラグインが、API、データベース、ファイルを通じて、サービスからレコードやファイルを読み出します

クロールの前に権限を確認する
============================

新しく作ったクロール設定は、ウェブ、ファイルシステム、データストアのどれであっても、**パーミッション**\ に ``{role}guest`` が入っています。
ログインしていないユーザーはこのロールを持つため、そのままでは、\ **データソース側で閲覧が制限されている文書も含めて**\ 、その設定で登録したすべての文書が検索できてしまいます。

見える人を制限するには、最初のクロールの前に次のどちらかを行ってください。

- **パーミッション**\ から ``{role}guest`` を削除し、文書を閲覧させるグループやロールを入力するか、データソースの権限によって付与されるようにします
- **システム** → **全般** の **ログインが必要** を有効にして、ログインしないと誰も検索できないようにします。ログインしたユーザーは、``guest`` ロールを割り当てられていない限りこのロールを持たないため、自分が持つほかのロールが付いた文書だけが見えます。ロールが ``guest`` だけの文書は、そのユーザーには表示されなくなります

データソースの権限を取り込むだけでは、作業の半分にすぎません。検索するユーザーが、LDAP、Active Directory、シングルサインオンを通じて、|Fess| でも同じユーザー名やグループ名を持っている必要があります。
権限は文書をクロールしたときにインデックスに書き込まれるため、データソース側で権限を変更しても、その文書が再びクロールされるまで検索には反映されません。
``guest`` ロールは組み込みの ``admin`` ユーザーにも付与されるため、確認はほかのユーザーで行ってください。

Web サイト、ファイルシステム、オブジェクトストレージ
====================================================

これらのデータソースは、**クローラー** → **ウェブ** または **クローラー** → **ファイルシステム** からクロールします。

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - データソース
     - 取り込まれるもの
     - データソースの権限
   * - `Web サイト（HTTP、HTTPS） <https://fess.codelibs.org/ja/stable/admin/webconfig-guide.html>`__
     - リンクをたどって到達したページとファイル
     - なし。クロール設定の **パーミッション** だけが適用されます
   * - `Windows ファイル共有と NAS（SMB） <https://fess.codelibs.org/ja/stable/admin/fileconfig-guide.html>`__
     - ``smb://`` と ``smb1://`` のパスにあるファイル
     - あり（既定で有効）: 各ファイルのアクセス制御リスト（ACL）。共有のアクセス許可は読み取りません
   * - `ローカルおよびマウントしたディレクトリ <https://fess.codelibs.org/ja/stable/admin/fileconfig-guide.html>`__
     - |Fess| サーバー上の ``file:`` のパスにあるファイル
     - あり（既定で有効）: Windows では ACL。Linux では、ファイルの所有者とグループだけで、グループに読み取り権限がない場合も含みます。POSIX ACL は、マウントした NAS のものも含めて読み取りません
   * - `FTP サーバー <https://fess.codelibs.org/ja/stable/admin/fileconfig-guide.html>`__
     - ``ftp://`` のパスにあるファイル
     - あり（既定で有効）: サーバーが返す所有者とグループ。グループに読み取り権限がない場合も含みます
   * - `Amazon S3 と S3 互換ストレージ <https://fess.codelibs.org/ja/stable/admin/fileconfig-guide.html>`__
     - ``fess-storage-s3`` プラグインを使った、``s3://`` のパスにあるオブジェクト
     - なし
   * - `Google Cloud Storage <https://fess.codelibs.org/ja/stable/admin/fileconfig-guide.html>`__
     - ``fess-storage-gcs`` プラグインを使った、``gcs://`` のパスにあるオブジェクト
     - なし

2 つのストレージプラグインは、Docker イメージには同梱されています。ZIP、RPM、DEB のパッケージでは、先にインストールしてください。
ファイルサーバーについて詳しくは :doc:`file-server-search` を参照してください。
JavaScript で内容を組み立てるページには、`Playwright クローラープラグイン <https://fess.codelibs.org/ja/stable/config/crawler-advanced.html>`__ が必要です。

データストアプラグイン
======================

ZIP、RPM、DEB のパッケージでは、データストアプラグインは **システム** → **プラグイン** から追加します（追加後に |Fess| を再起動してください）。
Docker では、``fess-ds-slack:15.10.0`` のように ``FESS_PLUGINS`` に列挙してください。管理画面からインストールしたプラグインは、コンテナを作り直すと失われるためです。
その後、**クローラー** → **データストア** で設定を作成します。

最後の列の **あり** は、プラグインがデータソースから権限を読み取ることを表します。
特に記載がない限り、読み取った権限が文書に反映されるのは、その列に示すようにデータストア設定のスクリプトで ``role`` に指定した場合だけです。

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - データソースとプラグイン
     - 取り込まれるもの
     - データソースの権限
   * - `Box <https://fess.codelibs.org/ja/stable/config/datastore/ds-box.html>`__ （\ ``fess-ds-box``\ ）
     - エンタープライズ内のユーザーのファイル
     - あり: ファイルとフォルダーのコラボレーション。``role=file.roles`` を指定します
   * - `Dropbox <https://fess.codelibs.org/ja/stable/config/datastore/ds-dropbox.html>`__ （\ ``fess-ds-dropbox``\ ）
     - ファイルと Dropbox Paper のドキュメント
     - 一部あり（チームアカウントの場合）: メンバーのファイルには、そのメンバーが付きます。チームフォルダーのファイルには、フォルダーのメンバー構成を読み取らないため、\ **チームの全メンバー**\ が付きます。個々のファイルの共有設定は読み取りません。``role=file.roles`` または ``role=paper.roles`` を指定します
   * - `Google ドライブ <https://fess.codelibs.org/ja/stable/config/datastore/ds-gsuite.html>`__ （\ ``fess-ds-gsuite``\ ）
     - Google ドライブのファイル
     - あり: ドライブの共有設定。リンクによる共有だけではアクセス権は付きません。共有ドライブではフォルダーの権限を読み取らないため、アクセスを制限したフォルダー内のファイルも、共有ドライブの全メンバーに見えるものとして扱われます。``role=file.roles`` を指定します
   * - `OneDrive <https://fess.codelibs.org/ja/stable/config/datastore/ds-microsoft365.html>`__ （\ ``fess-ds-microsoft365``\ ）
     - OneDrive やそのほかの Microsoft 365 のドライブにあるファイル
     - あり: 各ファイルへのアクセス権を持つユーザーとグループに加え、ユーザーの OneDrive ではその所有者。Microsoft 365 グループのドライブにあるファイルには、より少ない人に制限されたファイルであっても、すべてグループ全体も付きます。``role=file.roles`` を指定します
   * - `Microsoft Teams <https://fess.codelibs.org/ja/stable/config/datastore/ds-microsoft365.html>`__ （\ ``fess-ds-microsoft365``\ ）
     - チャネルのメッセージと、``chat_id`` で指定したチャットのメッセージ
     - あり: チャネルまたはチャットのメンバー。``role=message.roles`` を指定します
   * - `OneNote <https://fess.codelibs.org/ja/stable/config/datastore/ds-microsoft365.html>`__ （\ ``fess-ds-microsoft365``\ ）
     - ユーザー、グループ、サイトのノートブック
     - 一部あり: ユーザーまたはグループのノートブックの所有者。サイトのノートブックはなし。``role=notebook.roles`` を指定します
   * - `SharePoint Online <https://fess.codelibs.org/ja/stable/config/datastore/ds-microsoft365.html>`__ （\ ``fess-ds-microsoft365``\ ）
     - リストアイテムとページ。ドキュメントライブラリは、ライブラリごとに 1 件（ライブラリ内のファイルは OneDrive のデータストアで取り込みます）
     - リストとページ: なし。ドキュメントライブラリの項目: ライブラリのルートの権限。``role=doclib.roles`` で指定します
   * - `SharePoint Server <https://fess.codelibs.org/ja/stable/config/datastore/ds-sharepoint.html>`__ （\ ``fess-ds-sharepoint``\ ）
     - オンプレミスのサーバーの、ドキュメントライブラリのファイル、リストアイテム、添付ファイル
     - あり（スクリプトの指定なしで反映されます）: SharePoint のユーザーとグループ
   * - `Confluence と Jira <https://fess.codelibs.org/ja/stable/config/datastore/ds-atlassian.html>`__ （\ ``fess-ds-atlassian``\ ）
     - Confluence のコンテンツと Jira の課題（Cloud、Server、Data Center）
     - なし
   * - `Slack <https://fess.codelibs.org/ja/stable/config/datastore/ds-slack.html>`__ （\ ``fess-ds-slack``\ ）
     - チャンネルのメッセージと、指定した場合はファイル。ダイレクトメッセージは対象外
     - あり（有効にした場合）: プライベートチャンネルのメンバー。``include_private=true`` と ``permission_sync=true`` を設定し、``role=message.roles`` を指定します。``permission_sync`` を指定しない場合、プライベートチャンネルのメッセージには、設定の **パーミッション** だけが付きます
   * - `Notion <https://fess.codelibs.org/ja/stable/config/datastore/ds-notion.html>`__ （\ ``fess-ds-notion``\ ）
     - インテグレーションに共有されたページとデータベースの行
     - なし: Notion API は権限を公開していません
   * - `Backlog <https://fess.codelibs.org/ja/stable/config/datastore/ds-backlog.html>`__ （\ ``fess-ds-backlog``\ ）
     - 課題、Wiki ページ、ドキュメント、ファイル
     - あり: プロジェクトのメンバー。``role=backlog.roles`` を指定します
   * - `Git リポジトリ <https://fess.codelibs.org/ja/stable/config/datastore/ds-git.html>`__ （\ ``fess-ds-git``\ ）
     - リポジトリ内のファイル
     - なし
   * - `Salesforce <https://fess.codelibs.org/ja/stable/config/datastore/ds-salesforce.html>`__ （\ ``fess-ds-salesforce``\ ）
     - 標準オブジェクトとカスタムオブジェクト
     - なし
   * - `データベース <https://fess.codelibs.org/ja/stable/config/datastore/ds-database.html>`__ （\ ``fess-ds-db``\ ）
     - JDBC 経由で実行した SQL クエリが返す行
     - 自動では反映されません: スクリプトで列の値を ``role`` に指定できます
   * - `CSV ファイル <https://fess.codelibs.org/ja/stable/config/datastore/ds-csv.html>`__ （\ ``fess-ds-csv``\ ）
     - CSV ファイルの行
     - 自動では反映されません: スクリプトで列の値を ``role`` に指定できます
   * - `JSON ファイル <https://fess.codelibs.org/ja/stable/config/datastore/ds-json.html>`__ （\ ``fess-ds-json``\ ）
     - サーバー上の JSON ファイルと JSON Lines ファイルのレコード
     - 自動では反映されません: スクリプトでフィールドの値を ``role`` に指定できます
   * - `Wikipedia <https://fess.codelibs.org/ja/stable/config/datastore/ds-wikipedia.html>`__ （\ ``fess-ds-wikipedia``\ ）
     - Wikipedia やそのほかの MediaWiki サイトのダンプに含まれるページ
     - なし

通常、設定の **パーミッション** はデータソースから取得したロールに追加されます。そのため、``{role}guest`` を残したままにすると、それらの文書はログインしていないユーザーにも見えるようになります。
Google ドライブ、Dropbox、データベース、CSV ファイル、JSON ファイルは、``role`` を指定した場合の扱いが異なり、スクリプトの値が **パーミッション** 欄を置き換えます。
データベース、CSV ファイル、JSON ファイルでは、値は単なる名前ではなく、``1alice``\ （ユーザー）、``2sales``\ （グループ）、``Rguest`` のようなロール文字列である必要があります。
ユーザー名の形式や共有リンクの扱いなど、プラグインごとに固有の条件があります。各プラグインの設定ページを読み、文書を見てはいけないユーザーで確認してください。

データソースが一覧にない場合
============================

データストアプラグインを自作するか（:doc:`guide-17`）、API で文書を登録します（:doc:`guide-11`）。

導入支援・商用サポート
======================

導入の支援や商用のサポートが必要な場合は、N2SM 社に相談できます。
SaaS の文書をまとめて検索する商用版は、\ `N2 Search の SharePoint・Box・Google ドライブ横断検索 <https://www.n2sm.net/campaign/n2search-saas/?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=ja-article-connectors>`__ で案内しています。

次に読むもの
============

- データストアの設定、スクリプト、ラベル、スケジュールの仕組み: :doc:`datastore-basics`
- ユーザーやグループによる検索結果の制限: :doc:`guide-05`
- インターネットに接続できない環境で |Fess| を動かす: :doc:`self-hosted-offline-search`
