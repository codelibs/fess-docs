==========================================
インターネット接続なしのセルフホスト型検索
==========================================

はじめに
========

このページは、データを社外に出せない方や、インターネットに接続できないネットワークで検索サーバーを運用する必要がある方に向けたものです。
Apache License 2.0 のオープンソースのエンタープライズ検索サーバー |Fess| を使い、何が自分たちのサーバー上で動くのか、何にネットワーク接続が必要なのか、事前にどう準備するのかを示します。

内容は |Fess| 15.10 と Docker に基づいています。
外部への経路を持たない、``internal`` を指定した Docker ネットワーク上のコンテナで、手順を実行しました。
そのネットワーク上で、|Fess| と OpenSearch は空のボリュームから起動し、|Fess| はマウントしたディレクトリのファイルをクロールし、検索が動作し、AI 検索モードはローカルの Ollama を使って質問に回答しました。

このページはソフトウェアの動作を説明するものです。セキュリティの評価ではなく、法令や標準への準拠を保証するものでもありません。

自分たちのサーバーで動くもの
============================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - コンポーネント
     - 役割
   * - |Fess|
     - 検索画面、管理画面、API、クローラー
   * - OpenSearch
     - インデックス、設定、ユーザー、ログを保存します
   * - Ollama（任意）
     - AI 検索モード用の言語モデルを実行します

検索に LLM は不要
=================

クロールと検索は、大規模言語モデル（LLM）がなくても動作します。
AI 検索モードとセマンティック検索は、既定で無効です。

どちらかを有効にする場合は、モデルをどこで実行するかを選びます。
Ollama を使う場合、モデルは自分たちのサーバーで動きます。
OpenAI、Gemini、Amazon Bedrock などのクラウドサービスを使う場合、質問と文書の内容がそのサービスに送信されます。

ネットワーク接続が必要なもの
============================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - 対象
     - インターネット接続がない場合
     - 事前に準備すること
   * - コンテナイメージ
     - 取得できません
     - ``docker save`` で保存し、``docker load`` で読み込みます
   * - ``FESS_PLUGINS`` に列挙したプラグイン
     - コンテナを起動するたびにダウンロードを試みます。ログに ``ERROR`` の行を出して失敗し、|Fess| はそのプラグインが\ **ない状態で**\ 起動します
     - プラグインを含むイメージを作成し、``FESS_PLUGINS`` は設定しないでおきます
   * - Ollama のモデル
     - ``ollama pull`` が失敗します
     - 接続できるマシンでダウンロードし、モデルのディレクトリをコピーします
   * - **システム** → **プラグイン** のプラグイン一覧
     - インストール画面に「利用可能なプラグインが見つかりませんでした。」と表示されます
     - プラグインをイメージに追加します。この画面でアップロードした JAR ファイルは、コンテナを作り直すと失われます
   * - **システム** → **テーマ** のテーマ一覧
     - インストールできるテーマが見つからないと表示されます
     - テーマの ZIP ファイルをアップロードします。コンテナを作り直すと失われます
   * - ``ollama.com`` への Ollama のリクエスト
     - ログに警告を出して失敗します。AI 検索モードはそれでも回答しました
     - ``OLLAMA_NO_CLOUD=1`` を設定すると、Ollama のクラウド機能が無効になります
   * - docker-fess の任意の Tesseract（OCR）イメージと Playwright イメージ
     - ビルド時にパッケージをダウンロードします
     - 接続できるマシンでビルドします
   * - 管理画面のヘルプリンク
     - ``fess.codelibs.org`` を参照しています
     - 必要なドキュメントのコピーを手元に用意します

Groovy スクリプト、S3 と GCS のストレージ、シングルサインオンのプラグインは、|Fess| のイメージにすでに含まれています。
データストアプラグインや LLM プラグインを含む、そのほかのプラグインは含まれていません。

テストでは、検索画面、チャット画面、ログイン画面の HTML、JavaScript、CSS は、ほかのサーバーからファイルを読み込みませんでした。

当然ながら、設定する内容によってはネットワークが必要になります。Web サイトやクラウドサービスをクロールするには、そのサイトやサービスに到達できる必要があり、外部の ID プロバイダーを使うシングルサインオンでは、そのプロバイダーに到達できる必要があります。

接続できるマシンで準備する
==========================

イメージは、実行するマシンの CPU アーキテクチャに合ったものが必要です。
2 台のマシンのアーキテクチャが異なる場合は、``docker pull`` と ``docker build`` で、たとえば ``--platform linux/amd64`` のようにプラットフォームを指定します。

1. Compose ファイルを取得する
-----------------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose-opensearch3.yaml

``compose-opensearch3.yaml`` で、OpenSearch のポートがそのサーバー自身からしか到達できないように変更します（後述の「ポートと認証」を参照）。

.. code-block:: yaml

    ports:
      - "127.0.0.1:9200:9200"

2. プラグインを含むイメージを作成する
-------------------------------------

この例では Ollama プラグインを追加します。データストアプラグインも、``fess-ds-db:15.10.0`` のように同じ方法で列挙します。

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. オーバーレイファイルを追加する
---------------------------------

次の内容を ``compose-offline.yaml`` として保存します。これは作成したイメージを使い、Ollama を追加して、\ :doc:`Experimental の機能 <guide-19>`\ である AI 検索モードを有効にします。
AI 検索モードが不要な場合は、``fess01`` の下の ``image`` の行だけを残してください。

.. code-block:: yaml

    services:
      fess01:
        image: fess-offline:15.10.0
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434 -Dfess.config.rag.llm.ollama.model=gemma3:1b"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        environment:
          - "OLLAMA_NO_CLOUD=1"
        volumes:
          - ./ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped

``gemma3:1b`` は、構成が動作することの確認に使った小さなモデルです。回答の品質を示すものではないため、ハードウェアと言語に合ったモデルを選んでください（:doc:`guide-19`）。
GPU がない場合、回答に時間がかかります。

4. イメージとモデルをダウンロードする
-------------------------------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

テストでは、``images.tar`` は約 5 GB、モデルを含むディレクトリは約 800 MB でした。

``images.tar``\ 、Compose ファイル、``ollama-data`` を含む ``fess-offline`` ディレクトリを、対象のマシンにコピーします。

対象のマシンで起動する
======================

Linux では、:doc:`guide-02` の説明に従って、OpenSearch 用に ``vm.max_map_count`` を設定します。
続けて、コピーしたディレクトリで次を実行します。

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

そのマシンで ``http://localhost:8080/admin/`` を開き、:doc:`guide-02` に従ってログインし、クロールを設定します。

Docker を使わない場合に、``fess-setup`` でプラグインをインストールする方法は、`インターネットに接続できない環境 <https://fess.codelibs.org/ja/stable/install/fess-setup.html>`__ を参照してください。このページでは、Docker を使わない構成はテストしていません。

ブラウザーから到達する必要があるサーバーの外向きの通信を遮断するために、ネットワークに ``internal: true`` を指定しないでください。テストでは、そのようなネットワークだけに接続したコンテナのポートを、Docker は公開しませんでした。
外向きの通信は、ネットワークやホストのファイアウォールで制御してください。

ポートと認証
============

ほかの人がサーバーに到達できるようにする前に、次の点を確認してください。

- **ポート 8080** （|Fess|）は、ホストのすべてのインターフェースで公開されます。Compose の構成は、暗号化されていない HTTP で提供します
- **ポート 9200** （OpenSearch）は、``v15.10.0`` タグの Compose ファイルではすべてのインターフェースで公開され、OpenSearch のセキュリティプラグインは無効になっています。このポートに到達できる人は誰でも、ログインせずにデータの読み取り、変更、削除ができます。docker-fess の ``main`` ブランチのファイルでは、``127.0.0.1`` にバインドされています
- **検索にログインは不要**\ です（既定）。新しいクロール設定の **パーミッション** には ``{role}guest`` が入っているため、ポート 8080 に到達できる人は誰でも、クロールした内容を見つけられます。**システム** → **全般** の **ログインが必要** を有効にするか、パーミッションを変更してください。**ログインが必要** を有効にすると、通常のログインユーザーは ``guest`` ロールを持たないため、そのユーザーが持つロールを文書に付与してください（:doc:`guide-05`）
- **管理者**\ は、最初はユーザー名 ``admin``\ 、パスワード ``admin`` です。初回ログイン時に、|Fess| は新しいパスワードの設定を求めます
- 保存するパスワードを暗号化する\ **暗号鍵**\ の既定値は公開されています。認証情報を登録する前に、独自の値を設定してください（`セキュリティ <https://fess.codelibs.org/ja/stable/install/security.html>`__）。Docker では、``fess01`` の ``environment`` に ``FESS_CONFIG_APP_CIPHER_KEY``\ （16、24、32 文字のいずれか）を追加し、以降は同じ値を使い続けてください。別の鍵では、保存済みのパスワードを復号できません
- この構成の **Ollama** には認証がありません。上のオーバーレイは Ollama のポートを公開しません。docker-fess の ``compose-ollama.yaml`` は、ポート 11434 をすべてのインターフェースで公開します

.. warning::

   **ログインが必要** を含め、**システム** → **全般** で保存した設定は、たとえば Compose ファイルを変更した後など、|Fess| のコンテナを作り直すと失われます。
   事前に **システム情報** → **バックアップ** から ``system.properties`` をダウンロードし、作り直した後にアップロードしてから、**システム** → **全般** の **更新** をクリックして保存してください（:doc:`guide-15`）。
   **ログインが必要** だけを維持したい場合は、代わりに ``fess01`` の ``environment`` に ``FESS_SYSTEM_LOGIN_REQUIRED=true`` を追加することもできます。
   クロール設定や管理者パスワードなど、OpenSearch に保存されるデータは、OpenSearch のボリュームに保持されます。

関連する情報
============

- |Fess| がクロールできるもの: :doc:`connectors`
- ファイルサーバーの全文検索の導入: :doc:`file-server-search`
- AI 検索モード: :doc:`guide-19`
- |Fess| の運用: :doc:`guide-10`
