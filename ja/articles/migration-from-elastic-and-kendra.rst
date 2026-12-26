======================================================
Elastic Enterprise Search・Kendra から |Fess| への移行
======================================================

はじめに
========

サイト検索や社内検索に Elastic Enterprise Search（App Search、Workplace Search、マネージドのウェブクローラー）や Amazon Kendra を使っている場合、どちらのベンダーも、これらの製品の提供状況の変更を公表しています。
本ページは、その検索をどこへ移すかを判断する必要があり、|Fess| が引き継げるものと作り直す必要があるものを知りたい方に向けて書いています。
ベンダーが公表している日付を出典のリンクとともに示し、それぞれの製品の構成要素に対応する |Fess| の機能を整理して、移行作業の順序を説明します。

|Fess| については、バージョン 15.10 の内容です。
ベンダーの情報は、「ベンダーが公表している内容」に挙げたページで 2026 年 12 月に確認しました。
ベンダーのページは変更されることがあるため、判断する前に改めて確認してください。
本ページは製品の優劣を比べるものではなく、|Fess| でできることと、作り直すものだけを扱います。

ベンダーが公表している内容
==========================

次の表は、各ベンダー自身のページに書かれている内容だけをまとめたものです。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 製品
     - ベンダーのページの記載
   * - Elastic Enterprise Search
     - 対象は Enterprise Search 8.x で、App Search、Workplace Search、マネージドのクローラー（App Search Web Crawler と Elastic Web Crawler）、マネージドコネクターを含みます。終了の通知日は 2025 年 4 月 15 日です。8.x は 2027 年 1 月 15 日までメンテナンスされ、2027 年 7 月 15 日までサポートされます。Elastic は、公式のサポート期間を超える延長サポートは提供できないと述べています。Elastic は Elasticsearch（Elastic Cloud Serverless またはホスト型の 9.0）を推奨し、マネージドのクローラーについては、セルフマネージドの Open Crawler への移行を案内しています
   * - Amazon Kendra
     - AWS は Amazon Kendra を 2026 年 6 月 30 日付でメンテナンスモードにし、2026 年 7 月 30 日以降は新規のお客様に提供していません。メンテナンスモードの間も、サービスは完全にサポートされ、既存のお客様にはバグ修正とセキュリティ更新が提供されますが、新機能の開発は行われません。AWS は Amazon Bedrock Managed Knowledge Base を推奨しています。可用性変更のページにも、「End of Support Notice」の見出しの下に新規のお客様への提供終了の告知を載せている製品ページにも、サポート終了日の記載はありません

出典（2026 年 12 月に確認）:

- `Enterprise Search FAQ（Elastic） <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change（AWS ドキュメント） <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra（AWS） <https://aws.amazon.com/kendra/>`__

|Fess| は移行先の候補の 1 つです。
ベンダーが推奨している移行先も、引き続き選べます。
自分たちで運用でき、ソースコードが公開されている検索を使いたい場合に、|Fess| が候補になります。

|Fess| へ移すと何が変わるか
===========================

- |Fess| は Apache License 2.0 のオープンソースソフトウェアで、OpenSearch とあわせて自分たちで運用します。|Fess| はインデックスを OpenSearch に保存し、検索エンジンとして Elasticsearch は使いません
- |Fess| は、既存の Elasticsearch のインデックス、App Search のエンジン、Kendra のインデックスを取り込みません。元のデータをクロールするか、API でドキュメントを登録して、インデックスを作り直します
- 設定と API が異なります。クロールの設定、権限の設定、検索 API を呼び出すクライアントのコードを、|Fess| 向けに書き直す必要があります
- 機能は 1 対 1 には対応しません。後述のとおり、自分たちのドキュメントとクエリで |Fess| を動かし、結果を比べてください

構成要素の対応
==============

次の表は、ベンダーのページに出てくる構成要素と、それに対して使う |Fess| の機能を並べたものです。
役割の対応を示すもので、機能が同等であることを示すものではありません。

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - Elastic Enterprise Search・Kendra
     - |Fess|
     - 参照先
   * - ウェブクローラー（App Search Web Crawler、Elastic Web Crawler、Open Crawler）
     - ［クローラー］ > ［ウェブ］ のウェブクロール設定。開始 URL、対象とする URL と除外する URL のパターン、ウェブ認証（BASIC、DIGEST、NTLM、フォーム）
     - :doc:`guide-04`
   * - ファイルや共有フォルダー、データソースとしての Amazon S3
     - ［クローラー］ > ［ファイルシステム］ のファイルクロール設定。 ``file:`` 、 ``smb:`` 、 ``smb1:`` 、 ``ftp:`` のパスに対応し、 ``fess-storage-s3`` と ``fess-storage-gcs`` のプラグインで ``s3://`` と ``gcs://`` も使えます
     - :doc:`file-server-search`
   * - マネージドコネクター、Kendra のデータソースコネクター
     - データストアプラグイン（ ``fess-ds-*`` ）。一覧は次の節を参照してください
     - :doc:`datastore-basics`
   * - Kendra のインデックス、App Search のエンジンとドキュメント
     - |Fess| が OpenSearch に作って管理するインデックス。エンジンごとにインデックスを設計する必要はありません。ラベルで情報源ごとに絞り込めるようにし、ロールで見える範囲を制御します。1 つの |Fess| で複数の組織に提供する方法は、仮想ホストの記事を参照してください
     - :doc:`guide-13`
   * - API で送るドキュメント（たとえば Kendra の ``BatchPutDocument`` ）
     - 管理 API の ``PUT /api/admin/documents/bulk``
     - :doc:`guide-11`
   * - 検索 API（Kendra の Query・Retrieve、App Search の検索）
     - JSON を返す ``GET /api/v2/search`` 。リクエストのパラメーターとレスポンスのフィールドが異なるため、クライアントのコードの変更が必要です
     - :doc:`guide-11`
   * - ファセット
     - ``/api/v2/search`` の ``facet.field`` と ``facet.query`` パラメーター
     - `検索 API <https://fess.codelibs.org/ja/stable/api/api-search.html>`__
   * - クエリのサジェスト
     - ``GET /api/v2/suggest-words`` 。候補は、クロールした文書、検索語、管理者が登録した語から作られます
     - `サジェスト API <https://fess.codelibs.org/ja/stable/api/api-suggest.html>`__
   * - 同義語（Kendra のシソーラス）
     - ［システム］ > ［辞書］ の同義語辞書。データは |Fess| の形式で入力し直す必要があります
     - `同義語辞書 <https://fess.codelibs.org/ja/stable/admin/synonym-guide.html>`__
   * - ユーザーやグループによるアクセス制御
     - クロール設定とドキュメントに付けるロール、グループ、ユーザー。LDAP とシングルサインオン
     - :doc:`guide-05` 、 :doc:`guide-15`
   * - 検索結果をもとにした回答の生成
     - AI 検索モード（Experimental、既定で無効）。後述の「AI 検索機能」を参照してください
     - :doc:`guide-19`

|Fess| が収集できるデータソース
-------------------------------

ウェブクロールとファイルクロールのほかに、15.10 では次のデータストアプラグインが公開されています。
使っているデータソースがこの一覧にない場合は、データストアプラグインを自作する（ :doc:`guide-17` ）か、管理 API でドキュメントを登録できます。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 分類
     - プラグイン（対象）
   * - クラウドストレージ
     - ``fess-ds-box`` （Box）、 ``fess-ds-dropbox`` （Dropbox）、 ``fess-ds-gsuite`` （Google Drive）、 ``fess-ds-microsoft365`` （OneDrive、SharePoint Online、Teams など）
   * - コラボレーション
     - ``fess-ds-atlassian`` （Confluence、Jira）、 ``fess-ds-slack`` （Slack）、 ``fess-ds-notion`` （Notion）、 ``fess-ds-backlog`` （Backlog）、 ``fess-ds-sharepoint`` （オンプレミスの SharePoint Server）
   * - 開発・業務システム
     - ``fess-ds-git`` （Git リポジトリ）、 ``fess-ds-salesforce`` （Salesforce）
   * - データ
     - ``fess-ds-db`` （JDBC で接続できるデータベース）、 ``fess-ds-csv`` （CSV）、 ``fess-ds-json`` （JSON）、 ``fess-ds-wikipedia`` （Wikipedia のダンプ）

今使っているコネクターと、この一覧を見比べてください。
使っているコネクターのすべてに、ここで同等のものがあるとは考えず、必要なプラグインのページで、何を収集するかを確認してください。

アクセス制御
============

|Fess| は、ロールで検索結果を絞り込めます。
ドキュメントには、クロール設定の「権限」欄や、ドキュメントを登録するデータから、 ``{role}名前`` 、 ``{group}名前`` 、 ``{user}名前`` のような権限が付きます。検索では、検索したユーザーの権限に合うドキュメントだけが返ります（ログインしていない訪問者はゲストとして扱われます）。
ロール、グループ、ユーザーは、|Fess| 自身、LDAP（Active Directory を含む）、または OpenID Connect、SAML、SPNEGO（Kerberos）、Microsoft Entra ID によるシングルサインオンから取得できます。
SMB やローカルのファイルをクロールするときは、ファイルのアクセス権もロールとして取り込めます（ :doc:`file-server-search` を参照）。取り込まれる内容はファイルシステムによって異なります。

データソースから権限をどのように取得するかはデータストアプラグインによって異なり、権限をまったく取り込まないプラグインもあります。
管理画面で新しい設定を作ると、「権限」欄には ``{role}guest`` が最初から入っています。多くのコネクターとファイルクロールでは、取り込んだ権限はこの値を置き換えず、これに加わります。そのため、まずこの欄を確認してください。
使うプラグインのドキュメントを確認し、頼る前に、見えてはいけないユーザーとしてログインした場合と、ログインしない場合の両方で確認してください。

検索画面とクライアント
======================

|Fess| には、テーマで描画される検索画面があり、そのまま使うことも、見た目を変えることもできます。
自分たちのアプリケーションやサイトの検索ページを残す場合は、そこから ``/api/v2/search`` と関連する ``/api/v2`` のエンドポイントを呼び出します。
``/api/v1`` と従来の JSON API は、 ``fess-webapp-v1-api`` と ``fess-webapp-classic-api`` のプラグインを入れた場合だけ使えます。

AI 検索機能
===========

AI 検索モード（RAG）とセマンティック検索は Experimental の機能で、既定では無効です。
今後のリリースで、非互換な変更や削除が行われる可能性があります（ `Experimental 機能 <https://fess.codelibs.org/ja/stable/config/experimental-features.html>`__ を参照）。
AI 検索モードには、 ``fess-llm-ollama`` 、 ``fess-llm-openai`` 、 ``fess-llm-gemini`` 、 ``fess-llm-bedrock`` のいずれかのプラグインが必要で、質問と見つかった文書の内容は、選んだ LLM に送られます。
AI 検索モードは :doc:`guide-19` を、セマンティック検索は :doc:`guide-18` を参照してください。

作業の順序
==========

1. **今使っているものを書き出す。** データソース、誰がどの文書を見られるか、検索 API を呼び出しているページとアプリケーション、調整してきた語（同義語、サジェスト）を書き出します
2. |Fess| **を動かし、データの一部をクロールする。** :doc:`guide-02` に沿って進めます
3. **収集を作り直す。** 情報源ごとに、ウェブ、ファイル、データストアの設定を作り、スケジュールを設定します。自社のシステムから出るドキュメントは、管理 API で登録します
4. **権限を作り直す。** 各設定に権限を付け、異なるロールのユーザーでログインして、見える範囲を確認します
5. **クライアントを移す。** 古い検索 API を呼び出しているアプリケーションやページを、 ``/api/v2/search`` を呼び出すように変えるか、|Fess| の検索画面に切り替えます
6. **比較する。** 利用者がよく入力するクエリを両方のシステムで実行し、結果を確認します。ヒットしなかった検索を見つけて、同義語やキーマッチで直す方法は :doc:`guide-08` にあります
7. **切り替えて、旧システムを止める。** 入口を |Fess| に切り替え、納得できるまで旧システムを残し、その後に止めます。Elastic Enterprise Search では、前述のサポート終了日より前に済むように計画してください

移行を決める前に、次の点を確認してください。

- 使っているデータソースが、|Fess| のクロールとデータストアプラグインで扱えるか、またはプラグインか API で扱えるようにできるか
- |Fess| と OpenSearch を自分たちで運用できるか（ :doc:`guide-10` と :doc:`guide-14` ）
- 頼っている権限の仕組みを、|Fess| で再現できるか

他の種類の検索ソリューションとの比較は :doc:`comparison` を参照してください。

参考資料
========

- `Enterprise Search FAQ（Elastic） <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change（AWS ドキュメント） <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `データストアコネクター概要 <https://fess.codelibs.org/ja/stable/config/datastore/ds-overview.html>`__
- `ロールベース検索の設定 <https://fess.codelibs.org/ja/stable/config/security-role.html>`__
- `API 概要 <https://fess.codelibs.org/ja/stable/api/api-overview.html>`__
- `ドキュメント API <https://fess.codelibs.org/ja/stable/api/admin/api-admin-documents.html>`__
- `検索エンジンタイプ <https://fess.codelibs.org/ja/stable/config/search-engine-type.html>`__
