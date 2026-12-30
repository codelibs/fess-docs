=====================================================
エンタープライズ検索製品との機能比較
=====================================================

.. role:: m-o
.. role:: m-s
.. role:: m-n
.. role:: m-p
.. role:: prov

.. raw:: html

   <style>
   .cmp-wrap { margin: 1rem 0 1.5rem; max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
   table.cmp { border-collapse: separate; border-spacing: 0; width: auto; max-width: none; font-size: 0.9rem; line-height: 1.45; }
   table.cmp th, table.cmp td { vertical-align: top; padding: 0.5rem 0.6rem; border-bottom: 1px solid rgba(128,128,128,0.25); word-break: break-word; text-align: left; box-sizing: border-box; width: 11rem; min-width: 11rem; max-width: 11rem; }
   table.cmp thead th { background: #eef3f1; font-weight: 600; }
   table.cmp .dt { font-weight: 400; font-size: 0.8rem; opacity: 0.85; margin-top: 0.2rem; }
   table.cmp tbody th[scope=row], table.cmp thead th:first-child { position: sticky; left: 0; z-index: 2; background: #fff !important; font-weight: 600; }
   table.cmp thead th:first-child { z-index: 3; background: #eef3f1 !important; }
   table.cmp th:nth-child(2), table.cmp td:nth-child(2) { position: sticky; left: 11rem; z-index: 2; background: #fff !important; width: 13rem; min-width: 13rem; max-width: 13rem; border-right: 2px solid rgba(128,128,128,0.45); }
   table.cmp thead th:nth-child(2) { z-index: 3; background: #eef3f1 !important; }
   table.cmp tr.grp th { position: static; width: auto; min-width: 0; max-width: none; background: #dfe9e5; font-size: 1rem; padding: 0.4rem 0.6rem; border-right: 0; }
   table.cmp tr.grp .gt { position: sticky; left: 0.6rem; display: inline-block; }
   table.cmp .nt { margin-top: 0.25rem; }
   table.cmp .prov { display: block; margin-top: 0.25rem; }
   html.dark-mode table.cmp tbody th[scope=row], html.dark-mode table.cmp td:nth-child(2), html.dark-mode table.cmp tbody th:nth-child(2) { background: #1c2027 !important; }
   html.dark-mode table.cmp thead th, html.dark-mode table.cmp thead th:first-child, html.dark-mode table.cmp thead th:nth-child(2) { background: #262c35 !important; }
   html.dark-mode table.cmp tr.grp th { background: #2a313b; }
   .m-o, .m-s, .m-n, .m-p { display: inline-block; font-weight: 700; font-size: 1.3rem; line-height: 1.2; }
   .m-o { color: #0b7a4b; }
   .m-s { color: #8a5a00; }
   .m-n, .m-p { color: #6b7280; }
   html.dark-mode .m-o { color: #5fd6a2; }
   html.dark-mode .m-s { color: #f0c36a; }
   html.dark-mode .m-n, html.dark-mode .m-p { color: #9aa3af; }
   .prov { display: inline-block; font-size: 0.8rem; opacity: 0.85; }
   .prov::before { content: "提供: "; }
   @media (max-width: 575px) {
     table.cmp { font-size: 0.8rem; }
     table.cmp th, table.cmp td { padding: 0.4rem 0.4rem; width: 8rem; min-width: 8rem; max-width: 8rem; }
     table.cmp tbody th[scope=row], table.cmp thead th:first-child { width: 6.2rem; min-width: 6.2rem; max-width: 6.2rem; }
     table.cmp th:nth-child(2), table.cmp td:nth-child(2) { left: 6.2rem; width: 7rem; min-width: 7rem; max-width: 7rem; }
     table.cmp tr.grp th { width: auto; min-width: 0; max-width: none; }
     .m-o, .m-s, .m-n, .m-p { font-size: 1.15rem; }
   }
   </style>

はじめに
========

社内のファイルサーバーやグループウェア、業務システムを横断して検索したいとき、候補になる検索製品やサービスは、多くあります。
本記事では、Fess と 11 の検索製品・サービスが、公式の資料でどの機能を案内しているかを、1 つの表にまとめました。
Fess の列は、Fess 本体、プラグイン、公式の Docker イメージ（``docker-*``）で提供する機能に、N2 Search（株式会社エヌツーエスエム（以下「N2SM 社」）が提供する商用製品）の機能を加えたものです。

.. note::

   この表は、各製品の公式の資料など公開情報をもとに、できるだけ正確な情報を集めてまとめています。
   ただし、不正確な点や、最新ではない点があるかもしれません。
   公開情報から参照できない場合は「－」と表記します。非公開の資料や、問い合わせて初めてわかる機能が別にある場合があります。
   正確な情報は各開発元にお問い合わせください。本記事は、内容の正確性や完全性を保証するものではありません。

表の読み方
==========

.. list-table::
   :header-rows: 1
   :widths: 14 86

   * - 表示
     - 意味
   * - :m-o:`○`
     - 使えます。有償のオプションや商用版を含みます。Fess は、15.10 のドキュメントやソースコードで確認した内容で、プラグインや ``docker-*`` を使う機能を含みます
   * - :m-s:`○(*)`
     - 使えますが、条件があります。対象や OS の限定、別のソフトウェアや別の製品が必要、などです。条件はマークの下に書いています
   * - :m-n:`－`
     - 公開情報から参照できません。「できない」という意味ではありません
   * - :m-p:`－(*)`
     - Fess の列だけにあります。データストアの開発などで実現できる機能です

Fess の列の「提供:」は、その機能の提供元です。何も書いていない機能は、Fess 本体で使えます。
「提供: N2 Search（商用）」「提供: N2SM 社（商用）」と書いた機能は、N2SM 社が案内している商用製品や商用サポートの内容です。

比較の対象と注意点
==================

- **比較対象:** Neuron エンタープライズサーチ（ブレインズテクノロジー）、QuickSolution（住友電工情報システム）、CBES（ジャストシステム）、FileBlog（鉄飛テクノロジー）、活文 企業内検索基盤（日立ソリューションズ）、A-trek（クワンタム・テクノロジー）、Azure AI Search（Microsoft。現在の名称は Foundry IQ）、Agent Search（Google Cloud。旧称は Vertex AI Search）、Elasticsearch（Elastic）、Apache Solr、Apache Nutch
- Elasticsearch、Apache Solr、Apache Nutch は検索エンジンやクローラーで、管理画面や検索画面、コネクタまでを含む製品ではないため、「－」や「○(*)」が多くなります。
- 出典は記事の末尾にあります。製品名の表記、機能名、提供状況は、各社が随時変更します。最新の情報は各社の公式の資料で確認してください。
- 本記事は、Fess を提供する CodeLibs プロジェクトの立場で作成しています。Fess の列には、N2 Search の機能を含みます。N2SM 社は、Fess を N2 Search として販売し、Fess の導入支援を行っている会社です。
- Fess の機能は 15.10 の時点のものです。

Fess について
=============

Fess は、Apache License 2.0 で提供するオープンソースの全文検索システムです。
利用者数やサーバー台数によるライセンスの制限はなく、Linux・Windows・Docker で動かせます。
Web、ファイルサーバー、データベース、SaaS など多くのデータソースに接続でき、シングルサインオンは SAML・OpenID Connect・Kerberos・Microsoft Entra ID に対応します。
生成 AI を使った回答や、外部の AI エージェントから検索する MCP も提供しています。

機能の比較
==========

表は横にスクロールできます。機能名と Fess の列は固定されます。


.. raw:: html

   <div class="cmp-wrap">
   <table class="cmp">
   <thead><tr><th scope="col">機能</th>
   <th scope="col">Fess（N2 Search を含む）<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">Neuron ES<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">QuickSolution<div class="dt">2026 年 8 月時点</div></th>
   <th scope="col">CBES<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">Elasticsearch<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">Apache Solr<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">Apache Nutch<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">FileBlog<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">活文 企業内検索基盤<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">Azure AI Search<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">Agent Search（Google Cloud）<div class="dt">2026 年 12 月時点</div></th>
   <th scope="col">A-trek<div class="dt">2026 年 12 月時点</div></th>
   </tr></thead><tbody>
   <tr class="grp"><th colspan="13"><span class="gt">データソース・クロール</span></th></tr>
   <tr><th scope="row">Web サイト（HTTP/HTTPS）のクロール</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">Webコンテンツ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Open Crawler）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">post ツールの簡易 Web クロール（深さ指定）。本番想定外</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">Windows 共有フォルダー（SMB）のクロール</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">SMB 非対応。OS でマウントした共有を file: で取得</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Azure Files（SMB共有）のみ・プレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">FTP サーバーのクロール</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">ローカル・NAS のファイルシステム</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">SMB 経由のネットワークドライブのみ</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">post ツールの files モードで再帰取り込み。簡易ツール</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows NTFSが公式対象。NASは動作実績あり・制約あり</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">SharePoint Server（オンプレミス）</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-sharepoint</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">ベータ版（SLA 対象外）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Logic Apps経由・2016/2019のみ・ゲートウェイ要</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">SharePoint Online・OneDrive・Teams</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-microsoft365</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">SharePoint Online・Teams チャネルのファイルが対象</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">SharePoint Online が対象</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Teams はテクニカルプレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">SharePoint Onlineのみ。Teams・OneDriveは初期設定で対象外</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">SharePoint Online のみ。OneDrive・Teams は記載なし</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">SPOは対応。OneDriveはLogic Apps経由・Teams記載なし</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Box</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-box</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">テクニカルプレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Dropbox</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-dropbox</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Google ドライブ</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-gsuite</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">共有ドライブのみ・Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Amazon S3 など S3 互換ストレージ</th>
   <td><span class="m-o">○</span><div class="prov">fess-storage-s3</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Amazon S3 のみ（S3 互換は非対応）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Google Cloud Storage</th>
   <td><span class="m-o">○</span><div class="prov">fess-storage-gcs</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">リレーショナルデータベース（JDBC）</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-db</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Logstash）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">お客さま固有のデータベース。JDBC の明記なし・SI/カスタマイズ対応</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Azure SQL等が対象。MySQLはプレビュー</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Cloud SQL・AlloyDB・Spanner・BigQuery 等の Google 側のみ</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">CSV・JSON など構造化ファイル</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-csv / fess-ds-json</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">CSV のみ明記</div></td>
   <td><span class="m-o">○</span><div class="nt">CSV・XML</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Confluence・Jira</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-atlassian</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Slack</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-slack</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">テクニカルプレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Notion</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-notion</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Backlog</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-backlog</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Salesforce</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-salesforce</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">JDBC 経由の事例のみ</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">JDBC ドライバ経由の例</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（Gemini Enterprise）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Git リポジトリ・ソースコード</th>
   <td><span class="m-o">○</span><div class="prov">fess-ds-git（docker-codesearch）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">GitHub のみ・md/rst ファイルのみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">CMエディションのGitリポジトリ（既存含む）の検索のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Gemini Enterprise 側。GitHub・GitLab</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">サイボウズ Garoon</th>
   <td><span class="m-p">－(*)</span><div class="nt">データストアを作成して対応可能</div><div class="prov">fess-ds-* の開発</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">ファイル管理・掲示板が対象</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">ファイル管理が対象・Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">desknet&#x27;s NEO</th>
   <td><span class="m-p">－(*)</span><div class="nt">データストアを作成して対応可能</div><div class="prov">fess-ds-* の開発</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">文書管理のみ</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">CSV・RDB に書き出して検索</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">IBM Notes/Domino</th>
   <td><span class="m-p">－(*)</span><div class="nt">データストアを作成して対応可能</div><div class="prov">fess-ds-* の開発</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">kintone</th>
   <td><span class="m-p">－(*)</span><div class="nt">データストアを作成して対応可能</div><div class="prov">fess-ds-* の開発</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">その他の国産業務システム（ArcSuite・楽々 等）</th>
   <td><span class="m-o">○</span><div class="nt">カスタマイズで対応（要相談）</div><div class="prov">N2SM 社（商用）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">外部プログラムから API で文書を登録</th>
   <td><span class="m-o">○</span><div class="prov">本体（管理 API）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span><div class="nt">API でリアルタイム更新</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">差分クロール（更新分のみ取り込み）</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（クローラー・コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">クロールのスケジュール実行</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">定期更新</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（クローラー・コネクタ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">再取得間隔の設定のみ。実行は外部から起動</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">ウェブは自動更新。定期同期は Gemini Enterprise 側</div></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">対象・除外の正規表現指定</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Open Crawler）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">拡張子・フォルダー指定のみ（正規表現ではない）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">ワイルドカードの URL パターンで指定</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">認証が必要なサイトのクロール</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Basic 認証・ヘッダー指定のみ（フォーム認証は不可）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">大規模ファイルサーバーの更新情報を使った高速な差分更新</th>
   <td><span class="m-o">○</span><div class="nt">高速インデクシングオプション</div><div class="prov">N2 Search（商用）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr class="grp"><th colspan="13"><span class="gt">文書の解析</span></th></tr>
   <tr><th scope="row">圧縮ファイルの中身の検索</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span><div class="nt">ファイル名のみと明記</div></td>
   <td><span class="m-o">○</span><div class="nt">LZH・ZIP・RAR</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">ZIPのみ・設定で有効化（第1階層名のみが標準）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">一太郎文書</th>
   <td><span class="m-o">○</span><div class="prov">N2 Search（商用）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">DocuWorks 文書</th>
   <td><span class="m-o">○</span><div class="prov">N2 Search（商用）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Viewer Light が必要</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">バインダー（XBD）は Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">DocuWorks本体またはViewer Lightが別途必要</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">CAD 図面</th>
   <td><span class="m-o">○</span><div class="prov">N2 Search（商用）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">DWG のみ</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Linux 版はテキストフィルタのオプションが必要</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">OCR（画像・スキャン PDF）</th>
   <td><span class="m-o">○</span><div class="nt">既定は無効。tesseract が必要</div><div class="prov">本体（docker-fess に導入例）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">手書きは対象外</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用（OCRスキル）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">パスワード付き PDF の読み取り</th>
   <td><span class="m-o">○</span><div class="nt">パスワードをクロール設定で指定</div></td>
   <td><span class="m-n">－</span><div class="nt">標準では不可。要望によりカスタマイズで対応と記載</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">暗号化ツール・IRM/DRM で暗号化されたファイルの読み取り</th>
   <td><span class="m-o">○</span><div class="nt">カスタマイズで対応（要相談）</div><div class="prov">N2SM 社（商用）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">対応する暗号化製品は IRM（InfoCage）・Microsoft Purview</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">対応する暗号化製品は NTT ビジネスソリューションズの製品・DataClasys など。Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">RMS/AIP向けは別ソリューション。他は個別開発</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Purview秘密度ラベル保護のみ・プレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">画像の内容検索</th>
   <td><span class="m-s">○(*)</span><div class="nt">画像（GIF・JPEG・PNG）のみ。CLIP サーバーが必要。Experimental</div><div class="prov">fess-webapp-multimodal（docker-multimodalsearch）</div></td>
   <td><span class="m-n">－</span><div class="nt">メタデータのみと明記</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">外部のキャプション生成サービスと併用</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">プレビュー（9.5 以降・要埋め込みモデル）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用・一部プレビュー</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">ウェブサイト検索の画像検索が対象</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr class="grp"><th colspan="13"><span class="gt">検索機能</span></th></tr>
   <tr><th scope="row">日本語の形態素解析・N-gram 検索</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">NL-Vgram</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">フィールド指定・範囲検索</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">属性とキーワード検索の組み合わせが対象</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">メタデータ・構造化データが対象</div></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">あいまい検索</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">近傍検索（語の距離指定）</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">同義語辞書</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">ユーザー辞書・専門用語辞書</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">単語重み付け辞書</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">表記ゆれ・異表記の吸収</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">自然言語処理で表記ゆれを吸収（特長ページの図中の記載）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">全角半角はcjk_width、他は文字置換を自作</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">「もしかして」（候補提示）</th>
   <td><span class="m-s">○(*)</span><div class="nt">関連クエリの手動登録（自動では出ない）</div><div class="prov">本体（関連クエリ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">自動スペル訂正の記載のみ</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">キーワードサジェスト</th>
   <td><span class="m-o">○</span><div class="prov">本体（fess-suggest）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">ファセット・絞り込み</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">サムネイル表示</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">構造化データで画像 URL を表示（プレビュー）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">文書ビューア・プレビュー</th>
   <td><span class="m-o">○</span><div class="prov">fess-themes（docker-filesearch）</div></td>
   <td><span class="m-o">○</span><div class="nt">PDF 化して表示</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">検索履歴・検索条件の保存</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">検索クエリの保存（CB デスクトップ）。検索履歴の記載なし</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Kibana の保存クエリ（管理者向け）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">ユーザーごとの検索履歴表示のみ。条件の保存は記載なし</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">セッションで会話履歴を保持（API）</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">お気に入り</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">お気に入り（文書・フォルダーのショートカット）。いいねの記載なし</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">ユーザーが付けるタグ</th>
   <td><span class="m-o">○</span><div class="nt">Experimental。既定は無効</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">共有タグ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">特定の語で特定の文書を上位に出す</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">関連キーワード・関連検索語</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">関連質問の提示のみ（生成回答の追加機能）</div></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">重複・類似文書のまとめ表示</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">フィールド値が同じ文書のグループ化のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">重複文書の削除のみ。まとめ表示ではない</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">セマンティック（ベクトル）検索</th>
   <td><span class="m-o">○</span><div class="nt">Experimental。設定で有効化</div><div class="prov">本体（docker-semanticsearch）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">AIチャットオプション内。指定フォルダのコレクションのみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">ハイブリッド検索</th>
   <td><span class="m-o">○</span><div class="nt">Experimental。設定で有効化</div><div class="prov">本体（docker-semanticsearch）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">多言語の検索</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">日本語・英語のみ</div></td>
   <td><span class="m-o">○</span><div class="nt">英・中・韓</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">検索結果の CSV 等のエクスポート</th>
   <td><span class="m-o">○</span><div class="nt">既定は無効（設定で有効化）。最大 1,000 件</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">類似文書の一覧のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">アクセスできるフォルダーを辿るナビ</th>
   <td><span class="m-o">○</span><div class="prov">fess-themes（docker-filesearch）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span><div class="nt">フォルダーツリー</div></td>
   <td><span class="m-o">○</span><div class="nt">フォルダーナビ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">検索結果からファイルを開く</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">アプリの導入が必要</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">元のフォルダーを参照</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">SharePoint Online で結果画面から直接参照。ビューアもあり</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">スマートフォン・タブレットでの利用</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">iPad・iPhone のみ（iOS 26.2 以降・Safari）。Android は記載なし</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">検索画面のカスタマイズ</th>
   <td><span class="m-o">○</span><div class="prov">本体（テーマ）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Search UI）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr class="grp"><th colspan="13"><span class="gt">セキュリティ</span></th></tr>
   <tr><th scope="row">アクセス権（ACL）を検索結果に反映</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span><div class="nt">ファイルのアクセス権を継承し、閲覧できる範囲だけを表示（導入事例の図中の記載）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">ロール・グループ・ユーザー単位の閲覧制御</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">既存の権限を継承</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">既存のアクセス権を継承</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">API・コレクション単位のロール制御（文書単位ではない）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Active Directory・LDAP 連携</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">AD</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-o">○</span><div class="nt">AD</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">SSO（SAML）</th>
   <td><span class="m-o">○</span><div class="prov">fess-sso-saml（docker-fess に同梱。slim 版を除く）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">SSO（OpenID Connect）</th>
   <td><span class="m-o">○</span><div class="prov">fess-sso-oidc（同上）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">SSO（Kerberos・Windows 統合認証）</th>
   <td><span class="m-o">○</span><div class="prov">fess-sso-spnego（同上）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">AD 連携・Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Microsoft Entra ID 連携</th>
   <td><span class="m-o">○</span><div class="prov">fess-sso-entraid（同上）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">SAML経由。ADとのフェデレーションが前提</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">秘密度ラベルの考慮</th>
   <td><span class="m-s">○(*)</span><div class="nt">OneDrive のみ</div><div class="prov">fess-ds-microsoft365</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">ファイルサーバー・SharePoint Online が対象。Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Purviewラベル・プレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr class="grp"><th colspan="13"><span class="gt">生成 AI</span></th></tr>
   <tr><th scope="row">AI チャット（RAG）</th>
   <td><span class="m-o">○</span><div class="nt">Experimental。設定で有効化</div><div class="prov">本体 + fess-llm-*</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana・Agent Builder）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用（Azure OpenAI）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">回答の根拠文書の表示</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">回答に閲覧権限が反映される</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">OpenAI／Azure OpenAI への接続</th>
   <td><span class="m-o">○</span><div class="prov">fess-llm-openai</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana・Agent Builder）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">文書加工・ベクトル化用のみ。チャット用途ではない</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用（Azure OpenAIのみ）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">AIクローラー用途・チャットではない</div></td>
   </tr>
   <tr><th scope="row">Google Gemini への接続</th>
   <td><span class="m-o">○</span><div class="prov">fess-llm-gemini</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana・Agent Builder）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">文書加工用のみ（Gemini）。チャット用途ではない</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Amazon Bedrock（Claude 等）への接続</th>
   <td><span class="m-o">○</span><div class="nt">プラグインは Experimental</div><div class="prov">fess-llm-bedrock</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana・Agent Builder）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">ローカル LLM の利用</th>
   <td><span class="m-o">○</span><div class="prov">fess-llm-ollama</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">GPU サーバーは別途必要</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana・Agent Builder）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">文書加工用のみ（Ollama）。チャット用途ではない</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">LLM実行用のLinuxサーバーが別途必要</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">MCP（外部 AI エージェントから検索）</th>
   <td><span class="m-o">○</span><div class="prov">fess-webapp-mcp</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Agent Builder）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Preview。MCP サーバーの検索ツール</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">検索結果・文書の要約</th>
   <td><span class="m-s">○(*)</span><div class="nt">AI 検索モードの固定された流れの中で利用</div><div class="prov">本体 + fess-llm-*</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">インデックス時に外部 LLM で要約を生成。検索時ではない</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用（回答合成）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">AIオプション・事前生成の要約</div></td>
   </tr>
   <tr><th scope="row">特定の 1 文書を指定した質問</th>
   <td><span class="m-s">○(*)</span><div class="nt">AI 検索モードの機能として利用</div><div class="prov">本体 + fess-llm-*</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">フィルターで対象文書を限定する方式</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">検索エージェント（反復検索・聞き返し）</th>
   <td><span class="m-s">○(*)</span><div class="nt">AI 検索モードの固定された流れの中で利用</div><div class="prov">本体 + fess-llm-*</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">反復検索が対象</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">聞き返しは Ver.14.1 から。Windows 版のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">聞き返しはプレビュー</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">回答の自己評価と再検索、複数条件の検索は記載あり。聞き返しは記載なし</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用（LLMで計画）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">複数ステップの検索は記載あり。聞き返しは記載なし</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr class="grp"><th colspan="13"><span class="gt">管理・運用・提供形態</span></th></tr>
   <tr><th scope="row">Web 管理画面</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">検索ログの分析（人気語・0 件・クリック）</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">「検索ログの統計分析機能」の記載のみ。個別の項目の記載なし</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">検索語・閲覧・DLのランキングのみ（CM）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">診断ログをLog Analyticsで集計・クリックは記載なし</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">0 件率・クリック率中心。人気語の記載なし</div></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">検索ログの集計結果をレポート・ファイルに出力できる</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span><div class="nt">画面での確認のみ記載</div></td>
   <td><span class="m-o">○</span><div class="nt">レポート出力</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">アクセスログのCSV変換のみ。集計は利用者側</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">他のAzureサービスと併用（Azure Monitor）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">管理用 API</th>
   <td><span class="m-o">○</span><div class="nt">コマンドラインツールは fessctl（別途提供）</div><div class="prov">本体（管理 API）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">検索 API（REST）</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">REST・Java API</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">設定のバックアップ・エクスポート</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">定義の取得とサンプルツールのみ・公式の複製機能なし</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">クロールのジョブ状況・ログの確認</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">インデックス更新の状況と開始・終了の通知</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別コンポーネント（Kibana）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">画面なし。readdb 等のコマンドで状況確認</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">サーバーの操作ログの可視化のみ。ジョブ状況は記載なし</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">ウェブの再クロール状況を API で確認</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">複数台構成・スケールアウト</th>
   <td><span class="m-o">○</span><div class="prov">OpenSearch クラスタ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">分散検索</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">数千万件以上の大規模導入の記載</th>
   <td><span class="m-o">○</span><div class="nt">6,000 万文書・20TB の導入事例（N2 Search）</div><div class="prov">N2 Search（商用）の事例</div></td>
   <td><span class="m-o">○</span><div class="nt">数億文書規模に対応と記載。ライセンス区分は最大 1 億文書</div></td>
   <td><span class="m-o">○</span><div class="nt">1 台で約 1 億ファイル</div></td>
   <td><span class="m-o">○</span><div class="nt">5,000 万ファイルの導入事例</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">閉域環境での利用</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">AzureのPrivate Link等。オンプレ単独は不可</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">VPC-SC あり。クラウド前提</div></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Windows サーバーへの導入</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">Cygwin 環境が必要</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">Linux サーバーへの導入</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">機能の一部は Windows 版のみ</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   </tr>
   <tr><th scope="row">Docker・コンテナでの提供</th>
   <td><span class="m-o">○</span><div class="prov">docker-fess</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">利用者数の制限がない</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">サーバーライセンス</div></td>
   <td><span class="m-o">○</span><div class="nt">導入事例に「ID 無制限」と記載</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">管理画面・検索画面の多言語表示</th>
   <td><span class="m-o">○</span><div class="prov">本体（16 言語）</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">日本語・英語のみ</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">中国語画面あり</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">管理画面（Kibana）のみ</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">日英のみ。管理画面は一部英語未対応</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">プラグイン・ソースコードによる拡張</th>
   <td><span class="m-o">○</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">外部コマンドによる拡張</div></td>
   <td><span class="m-s">○(*)</span><div class="nt">権限継承プラグイン</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">カスタムクローラー組込のみ</div></td>
   </tr>
   <tr><th scope="row">開発元・ベンダーによる有償サポート</th>
   <td><span class="m-o">○</span><div class="nt">N2SM 社の保守・商用サポート</div><div class="prov">N2SM 社（商用）</div></td>
   <td><span class="m-o">○</span><div class="nt">チケット制サポート</div></td>
   <td><span class="m-o">○</span><div class="nt">保守サービス</div></td>
   <td><span class="m-o">○</span><div class="nt">保守契約・オンラインサポート</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   <tr><th scope="row">休眠・重複ファイルのレポート（ファイルサーバーの整理）</th>
   <td><span class="m-o">○</span><div class="nt">管理画面のドキュメントレポート（CSV 出力）</div></td>
   <td><span class="m-o">○</span></td>
   <td><span class="m-o">○</span><div class="nt">休眠ファイルの検出・類似文書の CSV 出力</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-s">○(*)</span><div class="nt">別製品（File Server Optimizer）</div></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   <td><span class="m-n">－</span></td>
   </tr>
   </tbody></table></div>

注釈
====

#. 比較の観点は、ファイルサーバーやグループウェアを横断して検索する用途で一般に確認される機能から選びました。どの製品にも同じ観点と同じ基準を当てています。
#. 各製品の欄は、公開されている公式の資料の内容をもとにしています。非公開の資料、契約条件、実機での検証は含みません。実際に導入するときは、自社の環境で評価してください。
#. 「－」は、公開情報から参照できないことを示します。機能がないことや、できないことを意味しません。正確な情報は各開発元にお問い合わせください。
#. 記載内容は、確認時点のものです。製品は更新されるため、最新の内容は各ベンダーの公式の資料で確認するか、各ベンダーにお問い合わせください。
#. 製品名や会社名は、対象の製品を示すためだけに使っています。公式サイトの文章や画像は転載せず、要点を言い換えています。
#. Fess の機能の多くは、プラグインや Docker イメージとして提供されます。導入には、必要なプラグインやイメージの選択が要ります。
#. 「○」には、有償のオプションや上位のプランで提供される機能を含みます。別のコンポーネントや別の製品が必要な場合は「○(*)」です。
#. Fess の AI 検索モード、セマンティック検索、ハイブリッド検索、ユーザータグ、画像の検索などは、Experimental として提供しています。

導入支援・商用サポート
======================

Fess はオープンソースとして無償で使えます。
導入の支援や、商用のサポート、ライセンス販売の N2 Search を必要とする場合は、N2SM 社に相談できます。
表の「提供: N2 Search（商用）」「提供: N2SM 社（商用）」と書いた機能も、N2SM 社が提供しています。

- `N2SM 社のサイト <https://www.n2sm.net/>`__
- `N2 Search <https://www.n2sm.net/campaign/n2search/?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=ja-article-comparison>`__
- `エンタープライズサーチの比較・選び方と費用 <https://www.n2sm.net/campaign/n2search-compare/?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=ja-article-comparison>`__

情報源と確認日
==============

各製品の公式サイトなど、公開されている情報をもとにしています。確認時点は、各列の見出しに記載しています。
Fess は、15.10 の公式ドキュメントと公開ソースコードで確認しています。

- Neuron エンタープライズサーチ: https://www.brains-tech.co.jp/neuron/ とその配下の機能・価格・FAQ・事例・コラムのページ、およびニュース
- QuickSolution: https://www.sei-info.co.jp/quicksolution/ とその配下の機能・仕様・オプション・生成 AI・FAQ・ニュース（Ver.14.1 の発表）のページ
- CBES: https://www.justsystems.com/jp/products/cbes/ の特長・ラインナップ・動作環境・導入事例・サポートのページ
- N2 Search: https://www.n2sm.net/products/n2search.html とその配下の機能・導入事例のページ
- Elasticsearch: https://www.elastic.co/subscriptions と公式ドキュメント
- Apache Solr: https://solr.apache.org/guide/solr/latest/ の Reference Guide
- Apache Nutch: https://nutch.apache.org/ と公式 wiki
- FileBlog: https://www.teppi.com/fileblog/product とその配下のページ
- 活文 企業内検索基盤: https://www.hitachi-solutions.co.jp/katsubun/esp/ とその配下のページ
- Azure AI Search（Foundry IQ）: https://learn.microsoft.com/ja-jp/azure/search/ 配下のページ
- Agent Search: https://docs.cloud.google.com/generative-ai-app-builder/docs/ 配下のページ
- A-trek: https://www.quantech.co.jp/product/atrek.html

商標について
============

記載した会社名、製品名は、各社の商標または登録商標です。
本記事は、比較対象の各社とは関係のない立場で、公開されている情報をもとに作成したものです。

内容の訂正について
==================

記載内容に誤りや古い情報がある場合は、\ `fess-docs の Issue <https://github.com/codelibs/fess-docs/issues>`__\ でお知らせください。確認のうえ、速やかに訂正します。

次に読む記事
============

- Fess と他の検索ソリューションの違いを知りたい: :doc:`comparison`
- ファイルサーバーのアクセス権を検索結果に反映したい: :doc:`file-server-search`
- データベースや SaaS のデータを検索したい: :doc:`datastore-basics`
- 生成 AI に社内文書から回答させたい: :doc:`guide-19`
