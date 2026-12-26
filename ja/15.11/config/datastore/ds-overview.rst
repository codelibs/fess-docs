==================================
データストアコネクタの概要
==================================

概要
====

|Fess| のデータストアコネクタは、Webサイトやファイルシステム以外のデータソースから
コンテンツを取得してインデックス化する機能を提供します。

データストアコネクタを使用することで、以下のようなソースからデータを検索可能にできます:

- クラウドストレージ（Box、Dropbox、Google Drive、OneDrive）
- コラボレーションツール（Confluence、Jira、Slack、Notion、Backlog）
- データベース（MySQL、PostgreSQL、Oracle等）
- その他のシステム（Git、Salesforce、Wikipediaダンプ等）

利用可能なコネクタ
==================

|Fess| は多様なデータソースに対応するコネクタを提供しています。
多くのコネクタはプラグインとして提供されており、必要に応じてインストールできます。

各コネクタの権限の反映、増分クロール、削除の扱いは :doc:`ds-support-matrix` にまとめています。

クラウドストレージ
------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - コネクタ
     - プラグイン
     - 説明
   * - :doc:`ds-box`
     - fess-ds-box
     - Box.comのファイルとフォルダをクロール
   * - :doc:`ds-dropbox`
     - fess-ds-dropbox
     - Dropboxのファイルとフォルダをクロール
   * - :doc:`ds-gsuite`
     - fess-ds-gsuite
     - Google Driveをクロール
   * - :doc:`ds-microsoft365`
     - fess-ds-microsoft365
     - OneDrive、SharePoint、Outlookメールなどをクロール

コラボレーションツール
----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - コネクタ
     - プラグイン
     - 説明
   * - :doc:`ds-atlassian`
     - fess-ds-atlassian
     - Confluence、Jiraをクロール
   * - :doc:`ds-slack`
     - fess-ds-slack
     - Slackのメッセージとファイルをクロール
   * - :doc:`ds-sharepoint`
     - fess-ds-sharepoint
     - オンプレミス版 SharePoint Server をクロール
   * - :doc:`ds-notion`
     - fess-ds-notion
     - Notionのページとデータベースをクロール
   * - :doc:`ds-backlog`
     - fess-ds-backlog
     - Backlogの課題、Wikiページ、ドキュメント、ファイルをクロール
   * - :doc:`ds-kintone`
     - fess-ds-kintone
     - kintoneのレコードをクロール

開発・運用ツール
----------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - コネクタ
     - プラグイン
     - 説明
   * - :doc:`ds-git`
     - fess-ds-git
     - Gitリポジトリのソースコードをクロール
   * - :doc:`ds-github`
     - fess-ds-github
     - GitHubのIssue、プルリクエスト、テキストファイルをクロール
   * - :doc:`ds-gitlab`
     - fess-ds-gitlab
     - GitLabのIssue、マージリクエスト、ファイル、Wikiをクロール
   * - :doc:`ds-redmine`
     - fess-ds-redmine
     - RedmineのチケットとWikiページをクロール
   * - :doc:`ds-salesforce`
     - fess-ds-salesforce
     - Salesforceのオブジェクトをクロール
   * - :doc:`ds-servicenow`
     - fess-ds-servicenow
     - ServiceNowのナレッジ記事をクロール

データベース・ファイル
----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - コネクタ
     - プラグイン
     - 説明
   * - :doc:`ds-database`
     - fess-ds-db
     - JDBC対応データベースからデータを取得
   * - :doc:`ds-csv`
     - fess-ds-csv
     - CSVファイルからデータを取得
   * - :doc:`ds-json`
     - fess-ds-json
     - JSONファイルからデータを取得
   * - :doc:`ds-wikipedia`
     - fess-ds-wikipedia
     - Wikipedia（MediaWiki）のダンプファイルのページをクロール

コネクタのインストール
======================

プラグインのインストール
------------------------

データストアコネクタのプラグインは、管理画面からインストールできます。

管理画面から
~~~~~~~~~~~~

1. 管理画面にログイン
2. 「システム」→「プラグイン」に移動
3. 「インストール」ボタンをクリック
4. 「リモート」タブからインストールするプラグインを選択（または「ローカル」タブでJARファイルをアップロード）
5. 「インストール」をクリック
6. |Fess| を再起動


データストア設定の基本
======================

データストアコネクタの設定は、管理画面の「クローラー」→「データストア」で行います。

共通設定項目
------------

すべてのデータストアコネクタに共通する設定項目:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 項目
     - 説明
   * - 名前
     - 設定の識別名
   * - 説明
     - 設定の説明文
   * - ハンドラ名
     - 使用するコネクタのハンドラ名（例: ``CsvDataStore``）
   * - パラメーター
     - コネクタ固有の設定パラメーター（key=value形式）
   * - スクリプト
     - インデックスフィールドのマッピングスクリプト
   * - ブースト
     - 検索結果の優先度
   * - 権限
     - このデータストアから取得したドキュメントのアクセス権限
   * - 仮想ホスト
     - この設定を適用する仮想ホスト
   * - 表示順序
     - 設定一覧での表示順序
   * - 有効
     - この設定を有効にするかどうか

パラメーター設定
----------------

パラメーターは改行区切りの ``key=value`` 形式で指定します:

::

    api.key=xxxxxxxxxxxxx
    folder.id=0
    max.depth=3

スクリプト設定
--------------

スクリプトでは、取得したデータを |Fess| のインデックスフィールドにマッピングします。
各行の左辺が |Fess| のインデックスフィールド、右辺がコネクタから取得したフィールドです。

以下はCSVコネクタ（ヘッダー行に ``link`` 、 ``subject`` 、 ``body`` の列がある場合）の例です:

::

    url=link
    title=subject
    content=body

.. note::

   スクリプトで参照できるフィールド名はコネクタごとに異なります。
   Box/Dropbox/Google Drive/OneDriveでは ``file.*`` 、Slackでは ``message.*`` 、
   Jiraでは ``issue.*`` のように、取得したオブジェクトをプレフィックス付きで参照します。
   一方、CSV・JSON・データベースの各コネクタはプレフィックスを使用せず、フィールド名を直接参照します:

   - CSV: ヘッダー行の列名（ ``has_header_line=true`` の場合）、または ``cell1`` 、 ``cell2`` ...（1始まりの列インデックス）。加えて ``csvfile`` 、 ``csvfilename`` が利用できます。
   - JSON: JSONオブジェクトのフィールド名
   - データベース: SELECT結果の列名（エイリアス）

   各コネクタの詳細は個別のドキュメントを参照してください。

認証設定
========

多くのデータストアコネクタは、OAuth 2.0、APIキー、サービスアカウントなどによる認証が必要です。

認証パラメーターはコネクタごとに異なります。
各コネクタの認証設定については、個別のドキュメントを参照してください。

共通パラメーター
================

すべてのデータストアコネクタで使用できる共通パラメーター:

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - パラメーター
     - デフォルト
     - 説明
   * - ``readInterval``
     - ``0``
     - 各レコードの処理間の待機時間（ミリ秒）。大量データ処理時にサーバー負荷を軽減するために使用します。
   * - ``script_type``
     - ``javascript``
     - インデックスフィールドのマッピングに使用するスクリプトエンジンの種類。JavaScriptが |Fess| に
       組み込まれているスクリプトエンジンであり、データストア設定の新規作成画面では
       ``script_type=javascript`` があらかじめ入力されます。 ``groovy`` は
       ``fess-script-groovy`` プラグインにより引き続き利用できます。 ``script_type`` が記録されて
       いない設定はGroovyとして扱われるため、15.9より前に作成された設定はそのまま動作し続けます。
       詳細は :doc:`../scripting-overview` を参照してください。

トラブルシューティング
======================

コネクタが表示されない
----------------------

1. プラグインが正しくインストールされているか確認
2. |Fess| を再起動
3. ログでエラーがないか確認

認証エラー
----------

1. 認証情報が正しいか確認
2. トークンの有効期限を確認
3. 必要な権限が付与されているか確認
4. サービス側でAPIアクセスが許可されているか確認

データが取得できない
--------------------

1. パラメーターの形式が正しいか確認
2. 対象のフォルダ/ファイルに対するアクセス権を確認
3. フィルター設定を確認
4. ログで詳細なエラーメッセージを確認

デバッグ設定
------------

問題を調査する際は、ログレベルを調整します。データストアのクロールはクローラープロセスで
実行されるため、クローラー用のログ設定ファイルを編集します:

``app/WEB-INF/env/crawler/resources/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.ds" level="DEBUG"/>

参考情報
========

- :doc:`../../admin/dataconfig-guide` - データストア設定ガイド
- :doc:`../../admin/plugin-guide` - プラグイン管理ガイド
- :doc:`../../api/admin/api-admin-dataconfig` - データストア設定API
