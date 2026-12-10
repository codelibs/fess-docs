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
   table.cmp th, table.cmp td { vertical-align: top; padding: 0.5rem 0.6rem; border-bottom: 1px solid rgba(128,128,128,0.25); word-break: break-word; }
   table.cmp td p, table.cmp th p { margin: 0 0 0.25rem; }
   table.cmp td p:last-child { margin-bottom: 0; }
   table.cmp th:nth-child(1), table.cmp td:nth-child(1) { width: 11rem; min-width: 11rem; max-width: 11rem; box-sizing: border-box; }
   table.cmp th:nth-child(2), table.cmp td:nth-child(2) { width: 13rem; min-width: 13rem; max-width: 13rem; box-sizing: border-box; }
   table.cmp th:nth-child(n+3), table.cmp td:nth-child(n+3) { width: 11rem; min-width: 11rem; max-width: 11rem; box-sizing: border-box; }
   table.cmp th:nth-child(1), table.cmp td:nth-child(1),
   table.cmp th:nth-child(2), table.cmp td:nth-child(2) { position: sticky; z-index: 2; background: #fff; }
   table.cmp th:nth-child(1), table.cmp td:nth-child(1) { left: 0; font-weight: 600; }
   table.cmp th:nth-child(2), table.cmp td:nth-child(2) { left: 11rem; border-right: 2px solid rgba(128,128,128,0.45); }
   table.cmp tbody tr:nth-child(even) > td:nth-child(1), table.cmp tbody tr:nth-child(even) > td:nth-child(2) { background: #f6f8f7; }
   table.cmp thead th { background: #eef3f1; }
   table.cmp thead th:nth-child(1), table.cmp thead th:nth-child(2) { z-index: 3; }
   html.dark-mode table.cmp th:nth-child(1), html.dark-mode table.cmp td:nth-child(1),
   html.dark-mode table.cmp th:nth-child(2), html.dark-mode table.cmp td:nth-child(2) { background: #1c2027; }
   html.dark-mode table.cmp tbody tr:nth-child(even) > td:nth-child(1), html.dark-mode table.cmp tbody tr:nth-child(even) > td:nth-child(2) { background: #20252d; }
   html.dark-mode table.cmp thead th { background: #262c35; }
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
     table.cmp th, table.cmp td { padding: 0.4rem 0.4rem; }
     table.cmp th:nth-child(1), table.cmp td:nth-child(1) { width: 6.2rem; min-width: 6.2rem; max-width: 6.2rem; }
     table.cmp th:nth-child(2), table.cmp td:nth-child(2) { width: 7rem; min-width: 7rem; max-width: 7rem; left: 6.2rem; }
     table.cmp th:nth-child(n+3), table.cmp td:nth-child(n+3) { width: 8rem; min-width: 8rem; max-width: 8rem; }
     .m-o, .m-s, .m-n, .m-p { font-size: 1.15rem; }
   }
   </style>

はじめに
========

社内のファイルサーバーやグループウェア、業務システムを横断して検索したいとき、国産のエンタープライズ検索製品も候補になります。
本記事では、Fess と、国産の代表的な 3 製品（Neuron エンタープライズサーチ、QuickSolution、CBES）が、公式サイトでどの機能を案内しているかを一覧にしました。
Fess の列は、Fess 本体、プラグイン、公式の Docker イメージ（``docker-*``）で提供する機能に、N2 Search（N2SM 社が提供する商用製品）の機能を加えたものです。

.. note::

   この表は、各製品の公式サイトに書かれている内容だけをもとにしています。
   Fess 以外の製品は、公式サイトに書かれていない機能があっても「－」と表示します。
   非公開の資料や、問い合わせて初めてわかる機能が別にある場合があります。
   各製品の機能や提供条件は、各ベンダーにお問い合わせください。本記事は、内容の正確性や完全性を保証するものではありません。

表の読み方
==========

.. list-table::
   :header-rows: 1
   :widths: 14 86

   * - 表示
     - 意味
   * - :m-o:`○`
     - 追加の条件なしで使えます。Fess 以外の製品は公式サイトの記載、Fess は 15.10 の公式ドキュメントと公開ソースコードで確認できた内容です。Fess の場合は、プラグインや ``docker-*`` を使う機能を含みます
   * - :m-s:`○(*)`
     - 使えますが、条件があります。条件はマークの下に書いています（有償オプション、対象や OS の限定など）
   * - :m-n:`－`
     - 公式サイトに記載がありません。「できない」という意味ではありません
   * - :m-p:`－(*)`
     - Fess の公式資料には書かれていませんが、データストアの開発などで実現できるものです。他の製品でも、個別のカスタマイズや個別対応で実現できる場合があります。

Fess の列の「提供:」は、その機能の提供元です。何も書いていない機能は、Fess 本体で使えます。
「提供: N2 Search（商用）」と書いた機能は、商用製品の N2 Search の機能で、オープンソースの Fess だけでは使えません。
これらの機能の記載は N2SM 社の公式サイトに基づいています。「提供: N2SM（商用）」と書いた機能のうち、個別対応と書いたものは、N2SM 社が個別の案件で対応する内容です。

比較の対象と注意点
==================

- **Neuron エンタープライズサーチ**\ （ブレインズテクノロジー）、\ **QuickSolution**\ （住友電工情報システム）、\ **CBES**\ （ジャストシステム）を対象にしました。出典は記事の末尾にあります。
- CBES は、公式サイトに機能の詳細がほとんど載っていません（特長、ラインナップ、動作環境、導入事例、サポートの案内が中心です）。CBES の列に「－」が多いのは、機能がないからではなく、記載がないためです。
- 製品名の表記、機能名、料金、提供状況は、各社が随時変更します。最新の情報は各社の公式資料で確認してください。
- 本記事は、Fess を提供する CodeLibs プロジェクトの立場で作成しています。Fess の列には、N2SM 社の商用製品 N2 Search の機能を含みます。N2SM 社は、Fess を N2 Search として販売し、Fess の導入支援を行っている会社です。
- 価格は掲載していません。
- Fess の機能は 15.10 の時点のものです。

Fess について
=============

Fess は、Apache License 2.0 で提供するオープンソースの全文検索システムです。
利用者数やサーバー台数によるライセンスの制限はなく、Linux・Windows・Docker で動かせます。
Web、ファイルサーバー、データベース、SaaS など多くのデータソースに接続でき、シングルサインオンは SAML・OpenID Connect・Kerberos・Microsoft Entra ID に対応します。
生成 AI を使った回答や、外部の AI エージェントから検索する MCP も提供しています。

機能の比較
==========

以下、はじめに国産の 3 製品との機能をカテゴリー別に示し、そのあとに、オープンソースの検索基盤と、その他の商用製品との構成の比較を示します。表は横にスクロールできます。機能名と Fess の列は固定されます。

データソース・クロール
========================

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Neuron ES

          2026 年 8 月時点
        - QuickSolution

          2026 年 8 月時点
        - CBES

          2026 年 12 月時点・公式サイトの記載が少ない
      * - Web サイト（HTTP/HTTPS）のクロール
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          Webコンテンツ
        - :m-s:`○(*)`

          Basic 版はオプション
      * - Windows 共有フォルダー（SMB）のクロール
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - FTP サーバーのクロール
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - ローカル・NAS のファイルシステム
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - SharePoint Server（オンプレミス）
        - :m-o:`○`

          :prov:`fess-ds-sharepoint`
        - :m-o:`○`
        - :m-s:`○(*)`

          オプション・Windows 版のみ
        - :m-s:`○(*)`

          オプション
      * - SharePoint Online・OneDrive・Teams
        - :m-o:`○`

          :prov:`fess-ds-microsoft365`
        - :m-s:`○(*)`

          有償オプション
        - :m-s:`○(*)`

          オプション・Windows 版のみ
        - :m-s:`○(*)`

          オプション（OneDrive・Teams は記載なし）
      * - Box
        - :m-o:`○`

          :prov:`fess-ds-box`
        - :m-s:`○(*)`

          有償オプション
        - :m-s:`○(*)`

          オプション・Windows 版のみ
        - :m-s:`○(*)`

          オプション
      * - Dropbox
        - :m-o:`○`

          :prov:`fess-ds-dropbox`
        - :m-s:`○(*)`

          有償オプション
        - :m-n:`－`
        - :m-n:`－`
      * - Google ドライブ
        - :m-o:`○`

          :prov:`fess-ds-gsuite`
        - :m-s:`○(*)`

          有償オプション
        - :m-s:`○(*)`

          共有ドライブのみ・オプション
        - :m-n:`－`
      * - Amazon S3 など S3 互換ストレージ
        - :m-o:`○`

          :prov:`fess-storage-s3`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - Google Cloud Storage
        - :m-o:`○`

          :prov:`fess-storage-gcs`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - リレーショナルデータベース（JDBC）
        - :m-o:`○`

          :prov:`fess-ds-db`
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          オプション
      * - CSV・JSON など構造化ファイル
        - :m-o:`○`

          :prov:`fess-ds-csv / fess-ds-json`
        - :m-s:`○(*)`

          CSV のみ明記
        - :m-o:`○`

          CSV・XML
        - :m-n:`－`
      * - Confluence・Jira
        - :m-o:`○`

          :prov:`fess-ds-atlassian`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - Slack
        - :m-o:`○`

          :prov:`fess-ds-slack`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - Notion
        - :m-o:`○`

          :prov:`fess-ds-notion`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - Backlog
        - :m-o:`○`

          :prov:`fess-ds-backlog`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - Salesforce
        - :m-o:`○`

          :prov:`fess-ds-salesforce`
        - :m-s:`○(*)`

          JDBC 経由の事例のみ
        - :m-s:`○(*)`

          JDBC ドライバ経由の例
        - :m-n:`－`
      * - Git リポジトリ・ソースコード
        - :m-o:`○`

          :prov:`fess-ds-git（docker-codesearch）`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - サイボウズ Garoon
        - :m-p:`－(*)`

          データストアを作成して対応可能

          :prov:`fess-ds-* の開発`
        - :m-s:`○(*)`

          ファイル管理・掲示板のみ
        - :m-s:`○(*)`

          ファイル管理のみ・オプション
        - :m-n:`－`
      * - desknet's NEO
        - :m-p:`－(*)`

          データストアを作成して対応可能

          :prov:`fess-ds-* の開発`
        - :m-s:`○(*)`

          文書管理のみ
        - :m-s:`○(*)`

          CSV・RDB に書き出して検索
        - :m-n:`－`
      * - IBM Notes/Domino
        - :m-p:`－(*)`

          データストアを作成して対応可能

          :prov:`fess-ds-* の開発`
        - :m-s:`○(*)`

          有償オプション
        - :m-s:`○(*)`

          オプション
        - :m-s:`○(*)`

          オプション
      * - kintone
        - :m-p:`－(*)`

          データストアを作成して対応可能

          :prov:`fess-ds-* の開発`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - その他の国産業務システム（ArcSuite・楽々 等）
        - :m-s:`○(*)`

          商用の個別開発・個別対応で対応可能（要相談）

          :prov:`N2SM（商用）`
        - :m-n:`－`
        - :m-s:`○(*)`

          オプション
        - :m-n:`－`
      * - 外部プログラムから API で文書を登録
        - :m-o:`○`

          :prov:`本体（管理 API）`
        - :m-n:`－`
        - :m-o:`○`

          API でリアルタイム更新
        - :m-n:`－`
      * - 差分クロール（更新分のみ取り込み）
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - クロールのスケジュール実行
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          定期更新
        - :m-n:`－`
      * - 対象・除外の正規表現指定
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
      * - 認証が必要なサイトのクロール
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - 大規模ファイルサーバーの更新情報を使った高速な差分更新
        - :m-s:`○(*)`

          商用の高速インデクシングオプション

          :prov:`N2 Search（商用）`
        - :m-n:`－`
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-n:`－`

文書の解析
============

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Neuron ES

          2026 年 8 月時点
        - QuickSolution

          2026 年 8 月時点
        - CBES

          2026 年 12 月時点・公式サイトの記載が少ない
      * - 圧縮ファイルの中身の検索
        - :m-o:`○`
        - :m-n:`－`

          ファイル名のみと明記
        - :m-o:`○`

          LZH・ZIP・RAR
        - :m-n:`－`
      * - 一太郎文書
        - :m-s:`○(*)`

          N2 Search（商用）で対応

          :prov:`N2 Search（商用）`
        - :m-s:`○(*)`

          有償オプション
        - :m-o:`○`
        - :m-n:`－`
      * - DocuWorks 文書
        - :m-s:`○(*)`

          N2 Search（商用）で対応

          :prov:`N2 Search（商用）`
        - :m-s:`○(*)`

          Viewer Light が必要
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-n:`－`
      * - CAD 図面
        - :m-s:`○(*)`

          N2 Search（商用）で対応

          :prov:`N2 Search（商用）`
        - :m-s:`○(*)`

          有償・DWG のみ
        - :m-o:`○`

          AutoCAD・IGES
        - :m-n:`－`
      * - OCR（画像・スキャン PDF）
        - :m-o:`○`

          :prov:`本体（docker-fess に導入例）`
        - :m-s:`○(*)`

          手書きは対象外
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-n:`－`
      * - パスワード付き PDF の読み取り
        - :m-o:`○`

          パスワードをクロール設定で指定
        - :m-n:`－`

          解析不可と明記
        - :m-n:`－`
        - :m-n:`－`
      * - 暗号化ツール・IRM/DRM で暗号化されたファイルの読み取り
        - :m-s:`○(*)`

          商用で個別対応可能（要相談）

          :prov:`N2SM（商用）`
        - :m-s:`○(*)`

          IRM（Infocage）のみ
        - :m-s:`○(*)`

          NTT BS の暗号化製品のみ・オプション
        - :m-n:`－`
      * - 画像・音声・動画の内容検索
        - :m-s:`○(*)`

          CLIP サーバーが必要

          :prov:`fess-webapp-multimodal（docker-multimodalsearch）`
        - :m-n:`－`

          メタデータのみと明記
        - :m-s:`○(*)`

          外部のキャプション生成サービスと併用
        - :m-n:`－`

検索機能
==========

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Neuron ES

          2026 年 8 月時点
        - QuickSolution

          2026 年 8 月時点
        - CBES

          2026 年 12 月時点・公式サイトの記載が少ない
      * - 日本語の形態素解析・N-gram 検索
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          NL-Vgram
      * - フィールド指定・範囲検索
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          属性との組み合わせのみ
      * - あいまい検索
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - 近傍検索（語の距離指定）
        - :m-o:`○`
        - :m-n:`－`
        - :m-o:`○`
        - :m-n:`－`
      * - 同義語辞書
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - ユーザー辞書・専門用語辞書
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          単語重み付け辞書
        - :m-s:`○(*)`

          オプション辞書
      * - 表記ゆれ・異表記の吸収
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - 「もしかして」（候補提示）
        - :m-s:`○(*)`

          関連クエリの手動登録（自動では出ない）

          :prov:`本体（関連クエリ）`
        - :m-n:`－`
        - :m-o:`○`
        - :m-n:`－`
      * - キーワードサジェスト
        - :m-o:`○`

          :prov:`本体（fess-suggest）`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - ファセット・絞り込み
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - サムネイル表示
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-s:`○(*)`

          オプション
      * - 文書ビューア・プレビュー
        - :m-o:`○`

          :prov:`fess-themes（docker-filesearch）`
        - :m-o:`○`

          PDF 化して表示
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-s:`○(*)`

          オプション
      * - 検索履歴・検索条件の保存
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - お気に入り・いいね
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - ユーザーが付けるタグ
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          共有タグ
        - :m-n:`－`
      * - 特定の語で特定の文書を上位に出す
        - :m-o:`○`
        - :m-n:`－`
        - :m-o:`○`
        - :m-n:`－`
      * - 関連キーワード・関連検索語
        - :m-o:`○`
        - :m-n:`－`
        - :m-o:`○`
        - :m-n:`－`
      * - 重複・類似文書のまとめ表示
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - セマンティック（ベクトル）検索
        - :m-o:`○`

          :prov:`本体（docker-semanticsearch）`
        - :m-s:`○(*)`

          詳細は非公開
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-n:`－`
      * - ハイブリッド検索
        - :m-o:`○`

          :prov:`本体（docker-semanticsearch）`
        - :m-n:`－`
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-n:`－`
      * - 多言語の検索
        - :m-o:`○`
        - :m-s:`○(*)`

          日本語・英語のみ
        - :m-o:`○`

          英・中・韓
        - :m-n:`－`
      * - 検索結果の CSV 等のエクスポート
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          類似文書の一覧のみ
        - :m-n:`－`
      * - アクセスできるフォルダーを辿るナビ
        - :m-s:`○(*)`

          filesearch テーマ

          :prov:`fess-themes（docker-filesearch）`
        - :m-n:`－`
        - :m-o:`○`

          フォルダーツリー
        - :m-o:`○`

          フォルダーナビ
      * - 検索結果からファイルを開く
        - :m-o:`○`
        - :m-s:`○(*)`

          アプリの導入が必要
        - :m-s:`○(*)`

          元のフォルダーを参照
        - :m-n:`－`
      * - スマートフォン・タブレットでの利用
        - :m-o:`○`
        - :m-s:`○(*)`

          有償オプション
        - :m-o:`○`
        - :m-o:`○`
      * - 検索画面のカスタマイズ
        - :m-o:`○`

          :prov:`本体（テーマ）`
        - :m-s:`○(*)`

          有償オプション
        - :m-o:`○`
        - :m-n:`－`

セキュリティ
==============

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Neuron ES

          2026 年 8 月時点
        - QuickSolution

          2026 年 8 月時点
        - CBES

          2026 年 12 月時点・公式サイトの記載が少ない
      * - アクセス権（ACL）を検索結果に反映
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          Windows 版のみ
        - :m-n:`－`
      * - ロール・グループ・ユーザー単位の閲覧制御
        - :m-o:`○`
        - :m-s:`○(*)`

          既存の権限を継承
        - :m-o:`○`
        - :m-n:`－`
      * - Active Directory・LDAP 連携
        - :m-o:`○`
        - :m-o:`○`

          AD
        - :m-s:`○(*)`

          AD・LDAP（Windows 版のみ）
        - :m-o:`○`

          AD
      * - SSO（SAML）
        - :m-o:`○`

          :prov:`fess-sso-saml（docker-fess に同梱）`
        - :m-n:`－`
        - :m-o:`○`
        - :m-n:`－`
      * - SSO（OpenID Connect）
        - :m-o:`○`

          :prov:`fess-sso-oidc（同上）`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - SSO（Kerberos・Windows 統合認証）
        - :m-o:`○`

          :prov:`fess-sso-spnego（同上）`
        - :m-o:`○`
        - :m-s:`○(*)`

          AD 連携・Windows 版のみ
        - :m-n:`－`
      * - Microsoft Entra ID 連携
        - :m-o:`○`

          :prov:`fess-sso-entraid（同上）`
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
      * - 秘密度ラベルの考慮
        - :m-s:`○(*)`

          OneDrive のみ

          :prov:`fess-ds-microsoft365`
        - :m-n:`－`
        - :m-s:`○(*)`

          SharePoint Online のみ・オプション
        - :m-n:`－`

生成 AI
============

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Neuron ES

          2026 年 8 月時点
        - QuickSolution

          2026 年 8 月時点
        - CBES

          2026 年 12 月時点・公式サイトの記載が少ない
      * - AI チャット（RAG）
        - :m-o:`○`

          :prov:`本体 + fess-llm-*`
        - :m-s:`○(*)`

          有償オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - 回答の根拠文書の表示
        - :m-o:`○`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - 回答に閲覧権限が反映される
        - :m-o:`○`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - OpenAI／Azure OpenAI への接続
        - :m-o:`○`

          :prov:`fess-llm-openai`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - Google Gemini への接続
        - :m-o:`○`

          :prov:`fess-llm-gemini`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - Amazon Bedrock（Claude 等）への接続
        - :m-o:`○`

          :prov:`fess-llm-bedrock`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - ローカル LLM の利用
        - :m-o:`○`

          :prov:`fess-llm-ollama`
        - :m-s:`○(*)`

          GPU サーバーは別途
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - MCP（外部 AI エージェントから検索）
        - :m-o:`○`

          :prov:`fess-webapp-mcp`
        - :m-s:`○(*)`

          有償オプション
        - :m-s:`○(*)`

          MCP サーバ（オプション）
        - :m-n:`－`
      * - 検索結果・文書の要約
        - :m-s:`○(*)`

          AI 検索モードの固定された流れの中で利用

          :prov:`本体 + fess-llm-*`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - 特定の 1 文書を指定した質問
        - :m-s:`○(*)`

          AI 検索モードの機能として利用

          :prov:`本体 + fess-llm-*`
        - :m-n:`－`
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`
      * - 検索エージェント（反復検索・聞き返し）
        - :m-s:`○(*)`

          AI 検索モードの固定された流れの中で利用

          :prov:`本体 + fess-llm-*`
        - :m-s:`○(*)`

          聞き返しは未記載
        - :m-s:`○(*)`

          生成 AI オプション
        - :m-n:`－`

管理・運用・提供形態
======================

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Neuron ES

          2026 年 8 月時点
        - QuickSolution

          2026 年 8 月時点
        - CBES

          2026 年 12 月時点・公式サイトの記載が少ない
      * - Web 管理画面
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
      * - 検索ログの分析（人気語・0 件・クリック）
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - 検索ログの集計結果をレポート・ファイルに出力できる
        - :m-o:`○`
        - :m-n:`－`

          画面での確認のみ記載
        - :m-o:`○`

          レポート出力
        - :m-n:`－`
      * - 管理用 API
        - :m-o:`○`

          :prov:`本体（fessctl）`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - 検索 API（REST）
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          REST・Java API
        - :m-n:`－`
      * - 設定のバックアップ・エクスポート
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - クロールのジョブ状況・ログの確認
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
      * - 複数台構成・スケールアウト
        - :m-o:`○`

          :prov:`OpenSearch クラスタ`
        - :m-o:`○`
        - :m-o:`○`

          分散検索
        - :m-s:`○(*)`

          追加ライセンス
      * - 数千万件以上の大規模導入の記載
        - :m-o:`○`

          6,000 万文書・20TB の導入事例（N2 Search）

          :prov:`N2 Search（商用）の事例`
        - :m-o:`○`

          数億文書
        - :m-o:`○`

          1 台で約 1 億ファイル
        - :m-o:`○`

          5,000 万ファイルの導入事例
      * - 閉域環境での利用
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
      * - Windows サーバーへの導入
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - Linux サーバーへの導入
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          機能の一部は Windows 版のみ
        - :m-o:`○`
      * - Docker・コンテナでの提供
        - :m-o:`○`

          :prov:`docker-fess`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - 利用者数の制限がない
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`

          サーバーライセンス
        - :m-n:`－`

          導入事例に記載
      * - 管理画面・検索画面の多言語表示
        - :m-o:`○`

          :prov:`本体（16 言語）`
        - :m-s:`○(*)`

          日本語・英語のみ
        - :m-s:`○(*)`

          中国語画面はオプション
        - :m-n:`－`
      * - プラグイン・ソースコードによる拡張
        - :m-o:`○`
        - :m-s:`○(*)`

          外部コマンド（有償）
        - :m-s:`○(*)`

          権限継承プラグイン
        - :m-n:`－`
      * - 開発元・ベンダーによる有償サポート
        - :m-o:`○`

          N2SM の保守・商用サポート

          :prov:`N2SM（商用）`
        - :m-o:`○`

          チケット制サポート
        - :m-o:`○`

          保守サービス
        - :m-o:`○`

          保守契約・オンラインサポート
      * - 休眠・重複ファイルのレポート（ファイルサーバーの整理）
        - :m-o:`○`

          管理画面のドキュメントレポート（CSV 出力）
        - :m-n:`－`

          別製品（NSR）の機能
        - :m-o:`○`

          休眠ファイルの検出・類似文書の CSV 出力
        - :m-n:`－`


構成の比較：オープンソースの検索基盤
======================================

Elasticsearch、Apache Solr、Apache Nutch は検索エンジンまたはクローラーで、Fess のように管理画面や検索画面までを含む製品ではありません。「別コンポーネント」「自作」と書いた項目は、別の部品を組み合わせて実現する前提です。各プロジェクトの公式ドキュメントで確認した内容です。

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - Elasticsearch（Elastic）

          2026 年 12 月時点
        - Apache Solr

          2026 年 12 月時点
        - Apache Nutch

          2026 年 12 月時点
      * - Web サイトのクロール
        - :m-o:`○`
        - :m-s:`○(*)`

          別コンポーネントの Open Crawler。画面なし
        - :m-s:`○(*)`

          post ツールの簡易なクロールのみ
        - :m-o:`○`

          クローラーのみ
      * - ファイルサーバー（SMB など）のクロール
        - :m-o:`○`
        - :m-s:`○(*)`

          ネットワークドライブのコネクタ（別コンポーネント）
        - :m-n:`－`
        - :m-s:`○(*)`

          file: は可。SMB の記載なし
      * - データベース・SaaS などのコネクタ
        - :m-o:`○`

          :prov:`fess-ds-*`
        - :m-s:`○(*)`

          別コンポーネントのコネクタ。階層により有償
        - :m-n:`－`

          データ取り込み機能は本体から分離
        - :m-n:`－`
      * - 管理画面（クロール設定・運用）
        - :m-o:`○`
        - :m-s:`○(*)`

          Kibana で設定。Web クローラーは画面なし
        - :m-n:`－`
        - :m-n:`－`
      * - エンドユーザー向けの検索画面
        - :m-o:`○`
        - :m-n:`－`

          部品（Search UI）で自作
        - :m-n:`－`
        - :m-n:`－`
      * - 文書ごとのアクセス権の反映
        - :m-o:`○`
        - :m-s:`○(*)`

          文書レベルのセキュリティは有償の階層
        - :m-n:`－`
        - :m-n:`－`
      * - 日本語の形態素解析・N-gram
        - :m-o:`○`
        - :m-s:`○(*)`

          kuromoji プラグインの導入が必要
        - :m-o:`○`

          Kuromoji
        - :m-n:`－`
      * - 同義語辞書
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - サジェスト（入力補完）
        - :m-o:`○`
        - :m-o:`○`

          API で提供。画面は自作
        - :m-o:`○`

          設定が必要
        - :m-n:`－`
      * - シングルサインオン
        - :m-o:`○`

          :prov:`fess-sso-*`
        - :m-s:`○(*)`

          有償の階層
        - :m-s:`○(*)`

          OpenID Connect は JWT 認証で対応。SAML の記載なし
        - :m-n:`－`
      * - 生成 AI を使った回答（RAG）
        - :m-o:`○`

          :prov:`AI 検索モード`
        - :m-s:`○(*)`

          最上位の Enterprise プランのみ
        - :m-n:`－`
        - :m-n:`－`
      * - オンプレミスでの利用
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
      * - 管理用 API
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - Docker などコンテナでの提供
        - :m-o:`○`

          :prov:`docker-fess`
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          Docker Hub に latest のみ
      * - 提供形態
        - オープンソース（Apache License 2.0）。商用版は N2 Search
        - Elastic License 2.0 など。有償のサブスクリプションあり
        - Apache License 2.0
        - Apache License 2.0

構成の比較：その他の商用製品
==============================

国産のファイルサーバー向け製品と、クラウドの検索サービスを加えました。表の読み方は、前の表と同じです。各社の公式サイトの記載をもとにしています。

.. container:: cmp-wrap

   .. list-table::
      :class: cmp
      :header-rows: 1
      :widths: auto

      * - 機能
        - Fess（N2 Search を含む）
        - FileBlog（鉄飛テクノロジー）

          2026 年 12 月時点
        - 活文 企業内検索基盤（日立ソリューションズ）

          2026 年 12 月時点
        - Azure AI Search（Microsoft。現在の名称は Foundry IQ）

          2026 年 12 月時点
        - Agent Search（Google Cloud。旧 Vertex AI Search）

          2026 年 12 月時点
        - A-trek（クワンタム・テクノロジー）

          2026 年 12 月時点
      * - Web サイトのクロール
        - :m-o:`○`
        - :m-n:`－`

          イントラサイトは対象外と明記
        - :m-o:`○`
        - :m-n:`－`
        - :m-s:`○(*)`

          公開サイトのみ
        - :m-o:`○`
      * - ファイルサーバー（SMB など）のクロール
        - :m-o:`○`
        - :m-s:`○(*)`

          Windows（NTFS）が中心
        - :m-s:`○(*)`

          ファイルサーバーは対象。プロトコルの記載なし
        - :m-s:`○(*)`

          Azure Files のみ（プレビュー）
        - :m-n:`－`
        - :m-s:`○(*)`

          Windows ファイル共有
      * - データベース・SaaS などのコネクタ
        - :m-o:`○`

          :prov:`fess-ds-*`
        - :m-s:`○(*)`

          SharePoint Online のみ有償。DB は対象外
        - :m-s:`○(*)`

          DB・SharePoint・Box（一部はオプション）
        - :m-s:`○(*)`

          Azure 内のデータが中心
        - :m-s:`○(*)`

          Google Cloud・Google Workspace が中心
        - :m-n:`－`
      * - 管理画面（クロール設定・運用）
        - :m-o:`○`
        - :m-o:`○`
        - :m-s:`○(*)`

          検索結果や属性を画面で設定
        - :m-o:`○`

          Azure ポータル
        - :m-o:`○`
        - :m-o:`○`
      * - エンドユーザー向けの検索画面
        - :m-o:`○`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
        - :m-s:`○(*)`

          埋め込みウィジェット
        - :m-o:`○`
      * - 文書ごとのアクセス権の反映
        - :m-o:`○`
        - :m-s:`○(*)`

          Windows のファイルサーバー（NTFS・AD）
        - :m-o:`○`
        - :m-s:`○(*)`

          対象のデータソースが限定
        - :m-s:`○(*)`

          プレビュー。対象のデータソースが限定
        - :m-n:`－`
      * - 日本語の形態素解析・N-gram
        - :m-o:`○`
        - :m-n:`－`
        - :m-s:`○(*)`

          kuromoji が必須ソフト
        - :m-o:`○`
        - :m-n:`－`
        - :m-s:`○(*)`

          N-gram のみ記載
      * - 同義語辞書
        - :m-o:`○`
        - :m-s:`○(*)`

          辞書ファイルを登録
        - :m-n:`－`
        - :m-o:`○`
        - :m-s:`○(*)`

          Web サイトは高度なインデックスが条件
        - :m-o:`○`
      * - サジェスト（入力補完）
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
        - :m-s:`○(*)`

          suggester の定義が必要
        - :m-o:`○`
        - :m-n:`－`
      * - シングルサインオン
        - :m-o:`○`

          :prov:`fess-sso-*`
        - :m-s:`○(*)`

          Windows 統合認証・SAML（AD ユーザー）
        - :m-s:`○(*)`

          SAML（リリース履歴の記載）
        - :m-s:`○(*)`

          Entra ID 認証。ログイン画面は自作
        - :m-s:`○(*)`

          Google ID または外部 IdP と連携
        - :m-n:`－`
      * - 生成 AI を使った回答（RAG）
        - :m-o:`○`

          :prov:`AI 検索モード`
        - :m-s:`○(*)`

          有償オプション。一部のエディションは不可
        - :m-s:`○(*)`

          対話型 AI 検索（オプション）
        - :m-s:`○(*)`

          LLM の利用が別途必要
        - :m-s:`○(*)`

          高度な機能は別設定
        - :m-n:`－`
      * - オンプレミスでの利用
        - :m-o:`○`
        - :m-o:`○`

          Windows Server
        - :m-s:`○(*)`

          Windows Server・RHEL に導入
        - :m-n:`－`
        - :m-n:`－`
        - :m-o:`○`

          Linux
      * - 管理用 API
        - :m-o:`○`
        - :m-n:`－`
        - :m-n:`－`
        - :m-o:`○`
        - :m-o:`○`
        - :m-n:`－`
      * - Docker などコンテナでの提供
        - :m-o:`○`

          :prov:`docker-fess`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
        - :m-n:`－`
      * - 提供形態
        - オープンソース（Apache License 2.0）。商用版は N2 Search
        - 商用
        - 商用
        - クラウドサービス（商用）
        - クラウドサービス（商用）
        - ライセンスの種別の記載なし

注釈
====

#. 比較の観点は、ファイルサーバーやグループウェアを横断して検索する用途で一般に確認される機能から選びました。どの製品にも同じ観点と同じ基準を当てています。
#. 各製品の欄は、公式サイトや公式ドキュメントに書かれている内容だけをもとにしています。非公開の資料、契約条件、実機での検証は含みません。実際に導入するときは、自社の環境で評価してください。
#. 「－」は、確認した公式の資料に記載がないことを示します。機能がないことや、できないことを意味しません。
#. 記載内容は、確認時点のものです。製品は更新されるため、最新の内容は各ベンダーの公式の資料で確認するか、各ベンダーにお問い合わせください。
#. 製品名や会社名は、対象の製品を示すためだけに使っています。公式サイトの文章や画像は転載せず、要点を言い換えています。
#. Fess の機能の多くは、プラグインや Docker イメージとして提供されます。導入には、必要なプラグインやイメージの選択が要ります。
#. 製品やサービスの名称は変更されることがあります。Azure AI Search は現在 Foundry IQ、Google Cloud の Vertex AI Search は Agent Search として案内されています。
#. 「構成の比較」の表で、Elasticsearch の有償の階層に関する記載は、公式の Subscriptions のページに基づいています。階層の名称や内容は変更されることがあります。
#. Fess の AI 検索モード、セマンティック検索、ハイブリッド検索、ユーザータグ、画像・音声・動画の検索などは、Experimental として提供しています。

導入支援・商用サポート
======================

Fess はオープンソースとして無償で使えます。
導入の支援や、商用のサポート、ライセンス販売の N2 Search を必要とする場合は、N2SM 社に相談できます。
表の「提供: N2 Search（商用）」「提供: N2SM（商用）」と書いた機能も、N2SM 社が提供しています。

- `N2SM 社のサイト <https://www.n2sm.net/>`__
- `N2 Search <https://www.n2sm.net/products/n2search.html>`__

情報源と確認日
==============

各製品の公式サイトで公開されている情報をもとにしています。確認時点は、Neuron ES と QuickSolution が 2026 年 8 月、それ以外の製品が 2026 年 12 月です。
QuickSolution は公式サイトに接続できなかったため、Internet Archive に保存されたページ（2026 年 8 月 14 日保存分を含む）で確認しています。
Fess は、15.10 の公式ドキュメントと公開ソースコードで確認しています。

- Neuron エンタープライズサーチ: https://www.brains-tech.co.jp/neuron/ とその配下の機能・サポートのページ
- QuickSolution: https://www.sei-info.co.jp/quicksolution/ とその配下の機能・仕様・オプション・生成 AI・FAQ のページ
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
本記事は、比較対象の他社とは関係のない立場で、公開されている情報をもとに作成したものです。

内容の訂正について
==================

記載内容に誤りや古い情報がある場合は、\ `fess-docs の Issue <https://github.com/codelibs/fess-docs/issues>`__\ でお知らせください。確認のうえ、速やかに訂正します。

次に読む記事
============

- Fess と他の検索ソリューションの違いを知りたい: :doc:`comparison`
- ファイルサーバーのアクセス権を検索結果に反映したい: :doc:`file-server-search`
- データベースや SaaS のデータを検索したい: :doc:`datastore-basics`
- 生成 AI に社内文書から回答させたい: :doc:`guide-19`
