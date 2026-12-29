==============================================
コネクタの対応状況（権限・増分クロール・削除）
==============================================

|Fess| 15.11 のデータストアコネクタが、取得元の権限、増分クロール、削除をどのように扱うかの一覧です。
パラメーターや条件の詳細は、表のコネクタ名から各ページを参照してください。

パーミッションと role= の関係
=============================

- データストア設定の「パーミッション」欄に指定した権限が、その設定で索引する文書の権限になります。
  新規作成画面には ``{role}guest`` があらかじめ入力されています。これは、ログインしていない利用者の検索に文書を表示する権限です。
- 取得元の権限を反映するには、スクリプトに ``role=`` の行を指定します（例: ``role=file.roles`` ）。
  ``role=`` を指定すると、文書の権限は「パーミッション」欄の値ではなく、その行の値になります。
- 下の表の「パーミッション欄」が「合流」の場合は、コネクタが「パーミッション」欄の値を取得元の権限に加えます。
  取得元の権限だけで制限するときは、 ``{role}guest`` を削除してください。残すと、取得元で非公開の文書もログインしていない利用者の検索に表示されます。
- 「置換」の場合は、 ``role=`` を指定すると「パーミッション」欄の値は使われません。
- ``role=`` の行がなければ、「パーミッション」欄の値だけが使われます（変数が「自動」のコネクタを除きます）。
- ユーザー名やグループ名は、 |Fess| にログインした利用者の名前やグループと一致している必要があります。

取得元の権限の反映
==================

取得元の権限を文書に反映できるコネクタです。

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - コネクタ
     - 変数
     - 反映される権限
     - 反映されないもの
     - パーミッション欄
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - 所有者と、ファイルおよび上位フォルダのコラボレーター（承諾済みで、アップローダー以外）。 ``company_shared_link_role`` を指定すると会社内の共有リンクも反映
     - グループのメンバーへの展開、グループ名（グループはIDとログイン名で指定）、会社内以外の共有リンク
     - 合流
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - メンバーのファイルはそのメンバー。チームフォルダは既定でフォルダのメンバー（グループは展開）、 ``use_team_folder_members=false`` でチーム全員。 ``basic_plan`` は ``default_permissions`` のみ
     - 共有リンクと共有設定、チームフォルダ内のサブフォルダの制限、チーム外のユーザー
     - 置換
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - 所有者、ユーザー、グループ（メールアドレス）、ドメイン、検索で見つけられる一般公開（ゲスト）。権限がないファイルは ``default_permissions`` を使い、未指定なら索引しない。共有できるユーザーがクロール対象にいないマイドライブのファイルは、所有者とそのファイルを一覧したユーザーのみ
     - グループのメンバーへの展開、リンクを知っている人だけが開ける共有
     - 置換
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - ファイルごとのユーザーとグループ、ドライブの所有者（グループのドライブは全ファイルにそのグループ）、組織内リンク（グループ ``EVERYONE_IN_TENANT`` ）
     - SharePointのサイトグループ、匿名リンク、アプリへの付与
     - 合流
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - ノートブックを所有するユーザーまたはグループ。サイトのノートブックは ``default_permissions`` のみ
     - ノートブックやセクションの共有設定
     - 合流
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - チャネルのメンバー（共有チャネルは共有先チームのメンバーを含む）。 ``chat_id`` は、索引する履歴の最初から参照できるチャットのメンバー
     - 添付ファイル自体の権限（メッセージの権限を使う）
     - 合流
   * - :doc:`SharePointドキュメントライブラリ <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - ライブラリのルートのユーザーとグループ（索引するのはライブラリの情報）
     - SharePointのサイトグループ
     - 合流
   * - :doc:`SharePointリスト・ページ <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - ``default_permissions`` の指定のみ
     - サイト、リスト、アイテム、ページに設定された権限
     - 合流
   * - :doc:`Outlookメール <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - メールボックスの所有者
     - 代理人やフォルダの共有。ゲストの権限が指定されているとクロールを中止
     - 合流
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - 自動（ ``role=`` は不要）
     - リストアイテムやファイルごとのユーザーとグループ（SharePointグループは展開）。「アイテムの表示」を含むカスタム権限レベルも反映
     - アイテムを閲覧できない権限レベルだけの割り当て（制限付きアクセスなど）、Windows認証と ``membership`` 以外のクレーム
     - 合流
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       ``permission_sync=true`` が必要
     - プライベートチャンネルのメンバー（メールアドレス）。 ``include_private=true`` で対象になる
     - 公開チャンネルのメンバー（公開チャンネルは「パーミッション」欄と ``default_permissions`` のみ）、ユーザーグループ、メールアドレスのないメンバー
     - 合流
   * - :doc:`Confluence・Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental。ConfluenceはCloudのみ
     - Jiraはプロジェクトの参照権限（Cloudはセキュリティレベルも反映）、Confluence Cloudはスペースの閲覧権限と閲覧制限
     - ``issue.roles``・``content.roles`` を使わない場合のすべての権限、Confluence Data Centerの権限、スペースロールや匿名アクセス、Jiraのカスタムフィールドと顧客（ポータル）への付与。Data Centerのセキュリティレベルのある課題と、チーム管理対象プロジェクトの課題は索引しない
     - 合流
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - プロジェクトのメンバー（メールアドレスとユーザーID）
     - 課題やWikiページごとの制限、機能ごとの権限、メンバーでない管理者
     - 合流
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - アプリのアクセス権と非公開スペースのメンバー（グループと組織はユーザーに展開）
     - レコードのアクセス権（設定されたアプリは索引しない）、フィールドのアクセス権（対象フィールドは索引しない）、アプリグループの制限
     - 合流
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - ナレッジベースと記事のユーザー条件（ユーザー、グループ、ロール）
     - スクリプトや会社・場所・部署を使う条件、記事の ``roles`` 欄、ナレッジブロック（該当する記事は索引しない）、ACLとビジネスルール
     - 合流
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - リポジトリを参照できるコラボレーター（ユーザー単位）
     - チーム名や組織名のロール（チームや組織を通じた権限はユーザーに展開して反映）、SSOやIPアドレスの制限
     - 合流
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - プロジェクトのメンバー（ユーザー単位）。機密Issueと内部ノートは索引しない
     - グループ名のロール（グループを通じたメンバーはユーザーに展開して反映）、IPアドレス制限などGitLabがアクセスのたびに確認する制限
     - 合流
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - プロジェクトのメンバー（グループは展開）、チケットの表示範囲、プライベートチケット。プライベート注記は索引しない
     - ロールのトラッカー制限（制限のあるロールも全トラッカーを参照できる扱い）、非メンバーと匿名ユーザーのロール
     - 合流
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - ``role.user_pointer`` と ``role.group_pointer`` で指定した、レコード内のユーザー名とグループ名（テンプレートにはないので ``role=json.roles`` を追加）
     - 拒否の指定、グループのメンバーへの展開
     - 合流
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - 任意の列（ ``role=列名`` ）
     - 列の値をそのまま使う。値は ``1ユーザー名`` 、 ``2グループ名`` 、 ``Rロール名`` の形式（複数の場合はスクリプトで配列に分割）
     - 値の変換（空の値の文書は検索に表示されない）
     - 置換
   * - :doc:`データベース <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - 任意の列（ ``role=列名`` ）
     - 列の値をそのまま使う。値は ``1ユーザー名`` 、 ``2グループ名`` 、 ``Rロール名`` の形式（複数の場合はスクリプトで配列に分割）
     - 値の変換（空の値の文書は検索に表示されない）
     - 置換
   * - :doc:`CSVリスト <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - 自動（ ``role=`` は不要）
     - クロールしたファイルのACL（ファイル、SMB、FTP）
     - HTTPやS3のURLの権限（「パーミッション」欄のみ）、スクリプトの ``role=``
     - 合流

次のコネクタは取得元の権限を反映せず、文書の権限は「パーミッション」欄の値になります。公開してよい範囲を「パーミッション」欄で指定してください。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - コネクタ
     - 反映されないもの
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - ページの共有設定
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - リポジトリのアクセス権
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - 共有ルール、オブジェクトや項目の権限
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - なし（ダンプファイルに権限の情報はありません）

増分クロールと削除の反映
========================

表の「有効期限」と「クロール成功時」は、次の意味です。

- **有効期限**: 文書には有効期限（全般設定の「以前のドキュメントを削除」、既定は3日）が付き、再クロールのたびに更新されます。
  取得元で削除された文書や読めなくなった文書は更新されないため、有効期限が切れた後に削除されます。
- **クロール成功時**: コネクタが ``keep_expires_docs=false`` を設定し、クロールが成功すると、そのクロールで読み込まれなかった文書を削除します。

15.11 では、失敗または停止したクロールは、読み込まれなかった文書を削除しません。権限の変更は、文書を再クロールしたときに反映されます。

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - コネクタ
     - 増分クロール
     - 削除と権限取り消しの反映
     - Experimental
   * - :doc:`Confluence・Jira <ds-atlassian>`
     - なし（毎回全件）
     - スクリプトのいずれかの値で ``issue.roles`` または ``content.roles`` を参照する場合はクロール成功時、それ以外は有効期限
     - —
   * - :doc:`Box <ds-box>`、:doc:`Dropbox <ds-dropbox>`、:doc:`Microsoft 365（Outlook以外） <ds-microsoft365>`、:doc:`SharePoint Server <ds-sharepoint>`、:doc:`Slack <ds-slack>`、:doc:`Salesforce <ds-salesforce>`、:doc:`データベース <ds-database>`、:doc:`CSV <ds-csv>`、:doc:`Wikipedia <ds-wikipedia>`
     - なし（毎回全件）
     - 有効期限
     - —
   * - :doc:`Notion <ds-notion>`、:doc:`Backlog <ds-backlog>`
     - なし（毎回全件）
     - 有効期限
     - Experimental
   * - :doc:`Outlookメール <ds-microsoft365>`
     - なし（毎回全件）
     - クロール成功時
     - Experimental
   * - :doc:`kintone <ds-kintone>`、:doc:`ServiceNow <ds-servicenow>`、:doc:`GitHub <ds-github>`、:doc:`GitLab <ds-gitlab>`、:doc:`Redmine <ds-redmine>`
     - なし（毎回全件）
     - スクリプトで ``role=`` にコネクタの権限の変数を使う場合はクロール成功時、それ以外は有効期限
     - Experimental
   * - :doc:`JSON <ds-json>`
     - なし（毎回全件）
     - ``urls`` だけを取得元にして ``role=json.roles`` を使う場合はクロール成功時、それ以外は有効期限
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - ``incremental=true`` で対応
     - 増分クロールでは、削除やゴミ箱への移動を次のクロールで反映し、文書に有効期限は付きません。上位のフォルダなどの権限変更は定期的な全件走査（ ``full_walk_interval_hours`` 、既定23時間）で反映します。権限が解決できなくなったファイルや、ファイル自体の権限の取得をDriveが拒否したファイルは、クロールした時点で索引から削除します（全件クロールでも同じです）。共有ドライブを削除した場合は文書が残り、 ``incremental=false`` で一度実行すると削除されます。クロールするアカウントが共有ドライブの権限を取得できず、 ``default_permissions`` が未指定の場合も、文書が残ります。増分クロールを使わない場合は有効期限
     - —
   * - :doc:`Git <ds-git>`
     - 対応（前回のコミットとの差分）
     - 削除や名前変更されたファイルは次のクロールで削除します（ ``base_url`` の指定が必要）。文書に有効期限は付きません
     - —
   * - :doc:`CSVリスト <ds-csv>`
     - CSVの行（ ``create`` 、 ``modify`` 、 ``delete`` ）で指定したURLを処理
     - ``delete`` の行で削除します。 ``delete_processed_file=true`` （既定）では文書に有効期限は付かず、 ``time_to_live`` を指定するかスクリプトで ``expires`` を設定しない限り、 ``delete`` の行で削除するまで残ります。 ``delete_processed_file=false`` の場合は有効期限
     - —

「有効期限」のコネクタでも、パラメーターに ``keep_expires_docs=false`` を指定すると、クロール成功時に削除します。
ただし、一部の項目を読み込めなくてもクロールが成功するコネクタでは、読み込めなかった文書も削除されます。
クロールの間隔は、有効期限より短くしてください。

機能リクエスト
==============

反映されない権限への対応や増分クロールなど、必要な機能がある場合は、表の「Issues」から各リポジトリに機能リクエストを登録してください。
