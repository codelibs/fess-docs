============================
Glean のセルフホスト型の代替
============================

はじめに
========

このページは、自分たちでホストして運用できる Glean の代替を探している方に向けたものです。
|Fess| は Apache License 2.0 のオープンソースのエンタープライズ検索サーバーです。
Glean の公式ページに書かれている内容、同じ用途に使える |Fess| の機能、|Fess| が提供しないものを示します。

|Fess| に関する記述はバージョン 15.10 のものです。
Glean に関する情報は、2026年12月に「参考資料」のページで確認しました。
ベンダーのページは変更されることがあるため、判断する前にもう一度確認してください。
このページは製品の順位づけをするものではありません。Glean はその権利者の商標であり、|Fess| プロジェクトは Glean と提携関係にありません。

Glean の公式ページに書かれていること
====================================

次の表は、Glean の公式ページに書かれている内容だけをまとめたものです。

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - 観点
     - Glean の公式ページの記載
   * - 提供形態
     - 2つの形態があります。「Glean Hosted」では Glean が GCP 上でサービスを運用します。「Customer Hosted」では利用者の GCP または AWS の環境で動作し、その場合も Glean がマネージドサービスとして運用します
   * - コネクタ
     - 標準のコネクタが 275 以上あり、カスタムコネクタや MCP サーバーなどでもデータソースを追加できます
   * - 権限
     - コネクタは各データソースから権限を取得し、検索結果は接続先アプリケーションの権限設定に従います
   * - LLM
     - OpenAI、Google、Anthropic、Amazon などのモデルを、自社のキーまたは Glean のキーで利用します。利用できるモデルは提供形態によって異なります

|Fess| との違い
===============

- |Fess| は、OpenSearch とあわせて自分たちで導入して運用するソフトウェアです。自社のサーバーやクラウドアカウントで、Docker、Linux（ZIP・RPM・DEB）、Windows（ZIP）に導入できます
- ソースコードは公開されており、ライセンス費用はかかりません。費用はサーバーと運用の工数です
- インデックスは自分たちで運用する OpenSearch に置きます。LLM や埋め込みに外部のサービスを使う場合は、質問や文書の本文がそのサービスに送られます

構成要素の対応
==============

次の表は役割の対応を示すもので、機能が同等であることを示すものではありません。

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - 必要なこと
     - |Fess| の場合
     - 参照先
   * - Web サイトとファイルサーバー
     - ウェブクロールとファイルクロール（HTTP/HTTPS、``file``、``smb``、``smb1``、``ftp``）。ストレージプラグインを使うと ``s3://`` と ``gcs://`` も対象になります
     - :doc:`file-server-search`
   * - SaaS とデータベース
     - データストアプラグイン（``fess-ds-*``）。一覧は下の表を参照してください
     - :doc:`datastore-basics`
   * - 権限に応じた検索結果
     - ロール・グループ・ユーザー単位で、LDAP と SSO（OpenID Connect、SAML、SPNEGO、Microsoft Entra ID）に対応します
     - :doc:`guide-05`、:doc:`guide-15`
   * - 検索結果にもとづく回答生成
     - AI 検索モード（RAG）。LLM は Ollama、OpenAI、Gemini、Amazon Bedrock から選びます。Experimental の機能で、既定では無効です
     - :doc:`guide-19`
   * - AI エージェントからの検索
     - MCP サーバープラグイン（``fess-webapp-mcp``）で、AI エージェントが |Fess| を検索できます
     - :doc:`guide-20`
   * - 検索画面と API
     - テーマによる検索画面と ``/api/v2``
     - :doc:`guide-11`

15.10 向けに公開されているデータストアプラグインは次のとおりです。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 分類
     - プラグイン（対象）
   * - クラウドストレージ
     - ``fess-ds-box``\ （Box）、``fess-ds-dropbox``\ （Dropbox）、``fess-ds-gsuite``\ （Google ドライブ）、``fess-ds-microsoft365``\ （OneDrive、SharePoint Online、Teams など）
   * - コラボレーション
     - ``fess-ds-atlassian``\ （Confluence、Jira）、``fess-ds-slack``\ （Slack）、``fess-ds-notion``\ （Notion）、``fess-ds-backlog``\ （Backlog）、``fess-ds-sharepoint``\ （オンプレミスの SharePoint Server）
   * - 開発・業務システム
     - ``fess-ds-git``\ （Git リポジトリ）、``fess-ds-salesforce``\ （Salesforce）
   * - データ
     - ``fess-ds-db``\ （JDBC で接続できるデータベース）、``fess-ds-csv``\ （CSV）、``fess-ds-json``\ （JSON）、``fess-ds-wikipedia``\ （Wikipedia のダンプ）

|Fess| が提供しないもの
=======================

代替として |Fess| を選ぶ前に、次の点を確認してください。

- **同じ範囲のコネクタ。** 上の一覧は、Glean が示している数よりずっと少数です。一覧にないデータソースは、データストアプラグインを自作するか（:doc:`guide-17`）、管理 API で文書を登録します
- **エージェントの作成機能。** |Fess| が提供するのは検索と AI 検索モードです。業務の流れをエージェントとして作成して実行する機能はありません
- **データソースへの直接問い合わせ。** |Fess| は自分で作成したインデックスを検索するため、変更は次のクロールの後に反映されます
- **プロジェクトが運用を代行するサービス。** |Fess| と OpenSearch は自分たちで運用します。商用サポートは `各種サポートサービス <https://fess.codelibs.org/ja/support-services.html>`__ で案内しています
- **すべてのデータソースでの権限の自動反映。** 権限の取り込み方はデータストアプラグインによって異なり、取り込まないプラグインもあります。新しい設定のパーミッション欄には ``{role}guest`` があらかじめ入っているので見直し、文書を見てはいけないユーザーで確認してください

|Fess| が候補になる場合
=======================

次に当てはまる場合、|Fess| は候補になります。

- 検索システムを自分たちで運用し、インデックスを自社の環境に置きたい
- データが主に Web サイトやファイルサーバー、またはデータストアプラグインで対応できる場所にある
- 必要なのは検索そのもので、回答生成は追加の機能でよい

多くの SaaS コネクタやエージェント機能を開発なしで使いたく、運用もベンダーに任せたい場合は、マネージドの製品が向いています。

自分のデータで試す
==================

:doc:`guide-02` の手順で Docker を使って |Fess| を起動し、データの一部をクロールして、次の点を確認してください。

- 想定した文書がインデックスに登録されたか
- 利用者がよく検索する語で、目的の文書が上位に表示されるか
- 権限のないユーザーが、制限した文書を検索できないか

ほかの種類の検索ソリューションとの違いは :doc:`comparison` を参照してください。

参考資料
========

- `Glean の提供形態（英語） <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `Glean のコネクタの概要（英語） <https://docs.glean.com/connectors/about>`__
- `Glean のコネクタ一覧（英語） <https://www.glean.com/platform/connectors>`__
- `Glean で使う LLM（英語） <https://docs.glean.com/administration/llms>`__
- `データストアコネクタの概要 <https://fess.codelibs.org/ja/stable/config/datastore/ds-overview.html>`__
- `ロールベース検索の設定 <https://fess.codelibs.org/ja/stable/config/security-role.html>`__
- `Experimental 機能 <https://fess.codelibs.org/ja/stable/config/experimental-features.html>`__
