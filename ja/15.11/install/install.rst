======================
インストール方法の選択
======================

このページでは、 |Fess| のインストール方法の概要について説明します。
ご利用の環境に応じて、適切なインストール方法を選択してください。

.. note::

   |Fess| は検索エンジンを同梱していません。以下のいずれのインストール方法でも、
   OpenSearch サーバーが別途必要です。

前提条件の確認
==============

インストールを開始する前に、システム要件を確認してください。

詳細は :doc:`prerequisites` を参照してください。

インストール方法の比較
======================

|Fess| は、以下の方法でインストールできます。ご利用の環境と用途に応じて選択してください。

.. list-table::
   :header-rows: 1
   :widths: 15 25 30 30

   * - 方法
     - 対象 OS
     - 推奨用途
     - 詳細ドキュメント
   * - Docker
     - Linux, Windows, macOS
     - 開発・評価環境、迅速なセットアップ
     - :doc:`install-docker`
   * - ZIP
     - Linux, macOS
     - カスタマイズが必要な環境
     - :doc:`install-linux`
   * - RPM
     - RHEL, CentOS, Fedora
     - 本番環境（RPM ベース）
     - :doc:`install-linux`
   * - DEB
     - Debian, Ubuntu
     - 本番環境（DEB ベース）
     - :doc:`install-linux`
   * - ZIP
     - Windows
     - Windows 環境での開発・本番
     - :doc:`install-windows`

各インストール方法の特徴
========================

Docker 版
---------

**メリット:**

- 最も迅速にセットアップ可能
- 依存関係の管理が不要
- 開発環境の構築に最適
- コンテナの起動・停止が容易

**デメリット:**

- Docker の知識が必要

**推奨環境:** 開発環境、評価環境、POC、本番環境

詳細: :doc:`install-docker`

Linux パッケージ版 (ZIP/RPM/DEB)
---------------------------------

**メリット:**

- ネイティブ環境での高いパフォーマンス
- システムサービスとして管理可能（RPM/DEB）
- 細かいカスタマイズが可能

**デメリット:**

- Java のインストールと、OpenSearch の別途セットアップが必要（ZIP 版の Linux / Windows では ``bin/fess-setup install opensearch`` を利用可能）
- 設定の手間がかかる

**推奨環境:** 本番環境（システムサービスとして管理できる RPM/DEB を推奨）、カスタマイズが必要な環境

詳細: :doc:`install-linux`

Windows 版 (ZIP)
----------------

**メリット:**

- Windows ネイティブ環境で動作
- インストーラー不要

**デメリット:**

- Java のインストールと、OpenSearch の別途セットアップが必要（ZIP 版の Linux / Windows では ``bin/fess-setup install opensearch`` を利用可能）
- 設定の手間がかかる

**推奨環境:** Windows 環境での開発・評価、Windows Server での本番運用

詳細: :doc:`install-windows`

インストールの基本的な流れ
==========================

すべてのインストール方法で、基本的な流れは同じです。

1. **システム要件の確認**

   :doc:`prerequisites` を参照して、システム要件を満たしていることを確認します。

2. **ソフトウェアのダウンロード**

   `ダウンロードサイト <https://fess.codelibs.org/ja/downloads.html>`__ から |Fess| をダウンロードします。

   Docker 版の場合は、Docker Compose ファイルを取得します。

3. **OpenSearch のセットアップ**

   Docker 版以外の場合、OpenSearch を個別にセットアップする必要があります。

   - OpenSearch 3.10.1 のインストール
   - 必須プラグインのインストール
   - 設定ファイルの編集

4. |Fess| **のセットアップ**

   - |Fess| のインストール
   - 設定ファイルの編集（OpenSearch への接続情報など）

5. **起動と確認**

   - サービスの起動
   - ブラウザーでアクセスして動作確認

   詳細は :doc:`run` を参照してください。

必要なコンポーネント
====================

|Fess| を実行するには、以下のコンポーネントが必要です。

|Fess| 本体
-----------

全文検索システムの本体です。Web インターフェース、クローラー、インデクサーなどの機能を提供します。

OpenSearch
----------

検索エンジンとして OpenSearch を使用します。

- **対応バージョン**: OpenSearch 3.10.1
- **必須プラグイン**:

  - opensearch-analysis-fess
  - opensearch-analysis-extension
  - opensearch-minhash
  - opensearch-configsync
  - analysis-nori
  - analysis-smartcn

.. note::

   ``analysis-nori`` と ``analysis-smartcn`` は OpenSearch の公式プラグインで、 ``opensearch-analysis-fess`` が韓国語・中国語の言語別解析に使います。これらがないと、 ``opensearch-analysis-fess`` の韓国語と中国語のトークナイザーは語を出力せず（空のトークナイザーを返します）、韓国語・中国語の言語別解析で語が得られません。日本語は影響を受けません。 |Fess| の Docker 版が使う OpenSearch のイメージ（ ``ghcr.io/codelibs/fess-opensearch`` ）は、3.10.1 以降にこの 2 つが含まれています。Docker 以外の環境（ZIP 版、RPM / DEB 版）と、3.10.1 より前のイメージでは、OpenSearch のディレクトリで ``bin/opensearch-plugin install analysis-nori`` と ``bin/opensearch-plugin install analysis-smartcn`` を実行して導入してください。 ``bin/fess-setup install opensearch`` が導入するプラグインは、 |Fess| 用の 4 つだけです。

.. important::

   OpenSearch のバージョンとプラグインのバージョンは一致させる必要があります。
   バージョンの不一致は、起動エラーや予期しない動作の原因となります。

``bin/fess-setup install opensearch`` は、Linux と Windows で、 |Fess| 用の 4 つのプラグイン（ ``analysis-nori`` と ``analysis-smartcn`` を除く）を含めて OpenSearch を用意します。詳細は、OpenSearch を別の方法で導入する必要がある macOS の場合も含めて :doc:`install-linux` を、すべてのコマンドについては :doc:`fess-setup` を参照してください。

.. note::

   マネージドサービスなど、これらのプラグインを導入できない OpenSearch を使う場合は、 ``search_engine.type`` に ``vanilla`` を指定します（ |Fess| 15.9 以降）。辞書管理などの一部の機能は使えなくなります。詳しくは :doc:`../config/search-engine-type` を参照してください。

Java (Docker 版以外)
--------------------

ZIP/RPM/DEB 版の場合、Java 21 が必要です。

- 推奨: `Eclipse Temurin <https://adoptium.net/temurin>`__
- OpenJDK 21 も使用可能

.. note::

   Docker 版の場合、Java は Docker イメージに含まれているため、別途インストールする必要はありません。

次のステップ
============

システム要件を確認し、適切なインストール方法を選択してください。

1. :doc:`prerequisites` - システム要件の確認
2. インストール方法の選択:

   - :doc:`install-docker` - Docker でのインストール
   - :doc:`install-linux` - Linux へのインストール
   - :doc:`install-windows` - Windows へのインストール

3. :doc:`run` - |Fess| の起動と初回セットアップ
4. :doc:`security` - セキュリティ設定（本番環境の場合）

よくある質問
============

Q: OpenSearch は必須ですか？
----------------------------

A: はい、必須です。\ |Fess| は検索エンジンとして OpenSearch を使用します。
Docker 版の場合は自動的にセットアップされます。ZIP 版は、Linux と Windows で ``bin/fess-setup install opensearch`` を使えます。それ以外の場合は手動でインストールします。

Q: 以前のバージョンからアップグレードできますか？
-------------------------------------------------

A: はい、可能です。詳細は :doc:`upgrade` を参照してください。

Q: 複数のサーバーで構成できますか？
-----------------------------------

A: はい、可能です。|Fess| と OpenSearch を別々のサーバーで実行することができます。
また、OpenSearch をクラスター構成にすることで、高可用性とパフォーマンスの向上が可能です。

ダウンロード
============

|Fess| および関連コンポーネントは、以下からダウンロードできます：

- |Fess|: `ダウンロードサイト <https://fess.codelibs.org/ja/downloads.html>`__
- **OpenSearch**: `Download OpenSearch <https://opensearch.org/downloads.html>`__
- **Java (Adoptium)**: `Adoptium <https://adoptium.net/>`__
- **Docker**: `Get Docker <https://docs.docker.com/get-docker/>`__

バージョン情報
==============

このドキュメントは、以下のバージョンを対象としています：

- |Fess|: 15.11.0
- **OpenSearch**: 3.10.1
- **Java**: 21
- **Docker**: 20.10 以降
- **Docker Compose**: 2.0 以降

以前のバージョンのドキュメントについては、各バージョンのドキュメントを参照してください。
