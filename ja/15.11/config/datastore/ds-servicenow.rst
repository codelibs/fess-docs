==================================
ServiceNowコネクタ
==================================

概要
====

ServiceNowコネクタは、ServiceNowのナレッジベースの公開記事を取得して |Fess| のインデックスに登録する機能を提供します。OAuthのクライアントクレデンシャルで取得したトークンを使い、Table APIを読み取ります。各文書は、ServiceNowのユーザー条件（user criteria）に従って閲覧できるユーザーに制限できます（後述の「権限」を参照）。

この機能には ``fess-ds-servicenow`` プラグインが必要です。

.. note::

   このプラグインは新しく、実験的（Experimental）な位置づけです。今後、パラメーターや動作が変わる可能性があります。問題の報告や機能の要望は、リポジトリの `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__ にお寄せください。

.. warning::

   独自のアクセス制御（ACL）、ビジネスルール、IPやSSOの制限、ユーザー条件の独自フィールドによって、ユーザー条件よりも狭くナレッジを制限している環境では、このコネクタを使用しないでください。これらはAPIから分からないため、ServiceNowで記事を読めない人が文書を検索できてしまう可能性があります。ドメイン分離されたインスタンスも、連携ユーザーがすべてのドメインを参照できる場合を除き、同様です。

対応コンテンツ
==============

公開済みで、有効で、有効なナレッジベースに属し、「Valid to」の日付が今日（UTC）以降の記事ごとに、1つの文書を作成します。この日付がない記事は、ServiceNowが検索から除外するため、索引化しません。

添付ファイル、コメント、記事テンプレートのフィールド、ナレッジブロックは索引化しません。

クロールは毎回フルクロールです。

前提条件
========

1. |Fess| 15.11以降が必要です
2. プラグインのインストールが必要です
3. ServiceNowのOAuthクライアントと連携ユーザーが必要です

プラグインのインストール
------------------------

管理画面の「システム」→「プラグイン」からインストールするか、``bin/fess-setup install plugin fess-ds-servicenow`` を実行して |Fess| を再起動します。詳細は :doc:`../../admin/plugin-guide` を参照してください。

ServiceNow側の設定
------------------

1. システムプロパティ ``glide.oauth.inbound.client.credential.grant_type.enabled`` を ``true`` にします。
2. 外部クライアント用のOAuth APIエンドポイント（Application Registry）を作成し、その「OAuth Application User」に次の連携ユーザーを指定します。クライアントIDとクライアントシークレットを控えます。
3. REST API Auth Scopesを使っている場合は、Table APIを含むスコープをクライアントに付与します。

連携ユーザー
~~~~~~~~~~~~

専用のユーザーを作成し、次のテーブルとそのフィールドの **読み取り** だけを許可する独自ロールを付与します。

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - テーブル
     - 必要な場合
   * - ``kb_knowledge_base`` 、 ``kb_knowledge``
     - 常に必要
   * - ``kb_uc_can_read_mtom`` 、 ``kb_uc_cannot_read_mtom`` 、 ``kb_uc_cannot_contribute_mtom`` 、 ``user_criteria``
     - ``servicenow.roles`` を使う場合
   * - ``sys_user`` 、 ``sys_user_group`` 、 ``sys_user_grmember`` 、 ``sys_user_role`` 、 ``sys_user_has_role``
     - ``servicenow.roles`` を使う場合
   * - ``sys_properties`` （``glide.knowman.block_access_with_no_user_criteria``）
     - ``servicenow.roles`` を使う場合。読み取れないと、「Can Read」の条件がないナレッジベースは非公開として扱います
   * - ``m2m_kb_knowledge_to_block``
     - ``servicenow.roles`` を使い、ナレッジブロックが有効な場合

連携ユーザーは、クロール対象のナレッジベースのすべての公開記事を読める必要があります。たとえば、それらの「Can Read」のメンバーにします（``knowledge_admin`` でも読めますが、書き込み権限も付与されます）。

.. warning::

   連携ユーザーは、これらのテーブルのすべての行を参照できる必要があります。レコードやフィールドの欠落に気付いた場合はクロールが失敗しますが、ServiceNowがクエリの前に除外する行（before queryのビジネスルール、ドメイン分離、データフィルタリング）には気付けません。「Cannot Read」の行やグループのメンバー情報が隠れると、閲覧できる範囲が広がってしまいます。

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
     - Company ServiceNow
   * - ハンドラ名
     - ServiceNowDataStore
   * - 権限
     - （ ``role=servicenow.roles`` を使う場合は空にします。「権限」を参照）
   * - 有効
     - オン

パラメーター設定
----------------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

パラメーター一覧
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - パラメーター
     - 必須
     - 説明
   * - ``url``
     - はい
     - インスタンスのURL（``http`` または ``https``）。文書のURLのベースにもなります
   * - ``client_id``
     - はい
     - OAuthクライアントのクライアントID
   * - ``client_secret``
     - はい
     - クライアントシークレット。保存時に暗号化され、スクリプトには渡されません
   * - ``knowledge_bases``
     - いいえ
     - ナレッジベースの ``sys_id`` のカンマ区切りリスト。空の場合は、有効なすべてのナレッジベースが対象です
   * - ``user_name``
     - 条件付き
     - |Fess| のユーザー名に対応するServiceNowのフィールド。``user_name`` または ``email`` 。スクリプトが ``servicenow.roles`` を使う場合は必須です
   * - ``default_permissions``
     - いいえ
     - ``servicenow.roles`` に追加する権限のカンマ区切りリスト（``{user}name`` 、 ``{group}name`` 、 ``{role}name``）
   * - ``public_permissions``
     - いいえ
     - ServiceNowで全員に公開されている記事に付与する権限のカンマ区切りリスト（``{role}guest`` など）
   * - ``max_retry_count``
     - いいえ
     - HTTP 429、5xx、接続失敗のリトライ回数（デフォルト: ``3``）
   * - ``connection_timeout``
     - いいえ
     - 接続タイムアウト（ミリ秒、デフォルト: ``10000``）
   * - ``read_timeout``
     - いいえ
     - 読み取りタイムアウト（ミリ秒、デフォルト: ``30000``）

.. note::

   ``url`` 、 ``client_id`` 、 ``client_secret`` 、 ``knowledge_bases`` 、 ``user_name`` 、数値、権限の指定が不正な場合、クロールは失敗します。

スクリプト設定
--------------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

利用可能なフィールド
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - フィールド
     - 説明
   * - ``servicenow.url``
     - ServiceNow上の記事のURL（``kb_view.do``）
   * - ``servicenow.title``
     - 簡単な説明（short description）
   * - ``servicenow.content``
     - HTML本文のテキスト、またはWikiの本文をそのまま
   * - ``servicenow.number``
     - 記事番号
   * - ``servicenow.knowledge_base``
     - ナレッジベースのタイトル
   * - ``servicenow.language``
     - 記事の言語
   * - ``servicenow.created`` 、 ``servicenow.updated`` 、 ``servicenow.valid_to``
     - 日付
   * - ``servicenow.roles``
     - 検索ロール（「権限」を参照）。スクリプトで参照する場合のみ設定されます

権限
====

「権限」フィールドとスクリプトの関係
------------------------------------

コネクタは文書を閲覧できる人を ``servicenow.roles`` として提供し、それを使うかどうかはスクリプトで決めます。

- ``role=servicenow.roles`` を指定した場合、文書のロールは ``servicenow.roles`` の値に置き換わります。コネクタは「権限」フィールドの値を ``servicenow.roles`` に含めるため、「権限」フィールドの値も引き続き適用されます。
- ``servicenow.roles`` を参照するスクリプトの値がない場合、文書のロールは「権限」フィールドの値だけになります。ユーザー条件は読み取らず、ServiceNowで閲覧を制限している記事も含めて、すべての公開記事を索引化します。

``servicenow.roles`` には次のものが含まれます:

- 記事を閲覧できるユーザー（後述）
- ``default_permissions`` の値
- データストア設定の「権限」フィールドの値
- ``public_permissions`` の値（全員に公開されている記事のみ）

グループのロールはありません。グループとServiceNowのロールは、ユーザーに展開します。閲覧できるユーザー、``default_permissions`` 、 ``public_permissions`` のいずれもない記事は、「権限」フィールドに値があっても索引化しません。

.. warning::

   ``servicenow.roles`` を使う場合は、「権限」フィールドから ``{role}guest`` を削除してください。新規作成画面は、このフィールドに ``{role}guest`` （ログインしていない匿名の検索ユーザーに与えられるロール）を初期入力します。そのままにすると ``servicenow.roles`` に加えられ、閲覧を制限している記事を誰でも検索できるようになります。「権限」フィールドまたは ``default_permissions`` にゲストロールがある場合、コネクタはクロールごとに警告をログに出力します。

閲覧できるユーザー
------------------

閲覧できるのは、有効でロックされていないユーザーのうち、ナレッジベースと記事の「Can Read」の条件（それぞれ設定されている場合）に含まれ、どちらの「Cannot Read」の条件にも、ナレッジベースの「Cannot Contribute」の条件にも含まれないユーザーです。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 条件の一覧
     - 評価する内容
   * - Can Read
     - ユーザー、グループ（有効なグループの直接のメンバー）、ロール（昇格が必要な特権ロールを除く）。無効な条件は何も許可しません
   * - Cannot Read、Cannot Contribute
     - ユーザー、グループ（子グループを含む）。無効な条件やグループも適用します

「Can Read」の条件がないナレッジベースは、``glide.knowman.block_access_with_no_user_criteria`` が ``false`` の場合にだけ全員に公開されます。そのうち「Can Read」の条件がない記事は全員に公開された記事となり、``public_permissions`` が付与されます。``public_permissions`` の指定は、そこに含まれる全員がそれらの記事を読んでよいと利用者が宣言するものです。指定しない場合は、``default_permissions`` でのみ検索できるか、索引化されません。

``{role}guest`` は匿名の検索にだけ適用され、ログインした |Fess| のユーザーはゲストロールを持ちません。公開記事をログインしたユーザーにも表示するには、全員が持つ権限を追加します（例: ``{role}guest,{group}staff``）。

除外されるもの
--------------

ServiceNowの外では評価できないものは、クローラーのログに警告を出力して除外し、クロールは成功します。次の場合、ナレッジベースまたは記事をスキップします:

- 条件に会社、ロケーション、部門の指定がある、スクリプトまたは詳細（advanced）の条件である、条件の指定がない、または「Match All」で複数種類の指定がある
- 「Can Read」の条件が「Match All」で、1つの指定に複数の値がある（「Cannot Read」と「Cannot Contribute」の条件では、それぞれの値が拒否します）
- 「Cannot Read」または「Cannot Contribute」の条件にロールの指定がある
- global以外のドメインに属する

記事は、次の場合にもスキップします:

- 「Roles」フィールドが入力されている
- ナレッジブロックがある、または過去にあった
- 全員に公開されているが、一部のユーザーを拒否する条件がある

ナレッジベースのコントリビューター、所有者、マネージャー、ナレッジ管理者、所有グループ、および管理者は追加しません。これらのユーザーには ``default_permissions`` を使用してください。

ユーザー名の対応
----------------

``user_name`` は、ServiceNowユーザーのどのフィールドが |Fess| のユーザー名に対応するかを指定します。値が |Fess| のログイン名と一致し、ユーザーが自分で編集できないフィールドを選んでください。

名前の大文字小文字は保持します。大文字小文字を無視すると同じになる名前を複数のアカウントが持つ場合は、それらすべてのアカウントが閲覧できるときにだけロールを付与します。``guest`` という名前と、バックスラッシュを含む名前には、ロールを付与しません。

.. note::

   最初のクロール後に、記事の閲覧を拒否されているユーザーと許可されているユーザーでそれぞれ検索し、結果をServiceNowと比較してください。

削除された内容と取り消されたアクセス権
======================================

スクリプトが ``servicenow.roles`` を使う場合、データストア設定で指定していなければ ``keep_expires_docs=false`` になります。クロールが成功すると、そのクロールで読み取られなかった文書は削除されます。アクセス権を取り消されたユーザーのロールを持つ古い文書も削除されます。メンバー構成の変更は、次に成功したクロールで反映されます。

``servicenow.roles`` を使わない場合は |Fess| の既定の動作になり、ServiceNowから削除した内容は、文書の有効期限（全般設定の「以前のドキュメントを削除」、既定は3日）が切れるまで検索できる状態で残ります。

.. warning::

   クロールが失敗している間は、古い文書とそのロールは削除されず、有効期限が切れるまで検索できる状態で残ります。「システム情報」→「障害URL」を監視してください。

エラー処理
==========

- ナレッジベース、一覧、ページ、フィールド、参照されているレコード（グループのメンバー情報のユーザーなど）を読み取れないことに気付いた場合や、文書を索引化できない場合は、クロールを失敗とし、以前のクロールの文書は削除しません。クローラージョブ自体の状態は ``ok`` のままなので、「システム情報」→「障害URL」とクローラーのログを確認してください。
- HTTP 429と5xx、接続失敗は ``max_retry_count`` 回までリトライします。``Retry-After`` ヘッダーがある場合は、その時間（最大600秒）だけ待ちます。

制限事項
========

- 増分クロールはありません。
- 閲覧できるユーザーが多いと、該当するすべての文書のロールの一覧が長くなります。
- テーブルの読み取り中にレコードが追加または削除されると、そのクロールが失敗する場合があります。

トラブルシューティング
======================

クロールが失敗する
------------------

1. ``client_id`` と ``client_secret`` 、およびクライアントクレデンシャルグラントが有効であることを確認します
2. 連携ユーザーが、上記のテーブルとフィールド、およびすべての公開記事を読めるか確認します
3. ``knowledge_bases`` に、有効なナレッジベースの ``sys_id`` を指定しているか確認します
4. ``url`` がリダイレクトされない最終的なURLか確認します。コネクタはHTTPリダイレクトに従いません

検索結果に表示されない
----------------------

1. クローラーのログで、スキップされたナレッジベースと記事を確認します
2. 記事が公開済みで有効であり、「Valid to」の日付が今日以降であることを確認します
3. スクリプトが ``role=servicenow.roles`` の場合は、|Fess| のユーザー名が ``user_name`` で指定したフィールドの値（大文字小文字を含む）と一致するか確認します。全員に公開されている記事には ``public_permissions`` が必要です
4. ``role=`` の行がない場合は、「権限」フィールドが空になっていないか確認します

参考情報
========

- :doc:`ds-overview` - データストアコネクタ概要
- :doc:`../../admin/dataconfig-guide` - データストア設定ガイド
- :doc:`../../admin/failureurl-guide` - 障害URL
- :doc:`../../admin/plugin-guide` - プラグイン管理ガイド
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
