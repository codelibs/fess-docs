=======================================
Docker で始める AI 検索クイックスタート
=======================================

.. note::

   この機能は Experimental です。今後、非互換な変更や削除を行う可能性があります（ :doc:`experimental-features` ）。お気づきの点があれば、フォーラムなどでお知らせください。

概要
====

本ページは、Docker Compose で動かしている |Fess| で AI 検索モード（RAG）を有効にするための最短の手順です。
`docker-fess <https://github.com/codelibs/docker-fess>`__ が提供している、Ollama、OpenAI、Google Gemini 向けのオーバーレイ Compose ファイルを使います。
AI 検索モードは既定で無効です（ ``rag.chat.enabled=false`` ）。オーバーレイファイルがこれを有効にします。

ここには、始めるために必要なことだけを載せています。
各設定の詳細は :doc:`llm-overview` 、 :doc:`llm-ollama` 、 :doc:`llm-openai` 、 :doc:`llm-gemini` を参照してください。
Docker を使わずに導入する場合は :doc:`llm-overview` を、アクセス制御については :doc:`rag-chat` を参照してください。

事前に必要なもの
================

- Docker Compose で起動した |Fess| と、1 回以上完了したクロール（ :doc:`../install/install-docker` ）
- OpenAI の API キー、Gemini の API キー、または Ollama を動かせるホストのいずれか（同梱の Ollama 用ファイルは NVIDIA GPU を前提にしています）
- ``maven.codelibs.org`` に接続できるネットワーク（コンテナの起動時にプラグインをダウンロードします）

手順 1: オーバーレイファイルを選ぶ
==================================

オーバーレイファイルは、 ``fess01`` に ``fess-llm-*`` プラグインを 1 つ追加し、その LLM への接続を設定します。

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - オーバーレイファイル
     - プラグイン（ ``FESS_PLUGINS`` ）
     - ``rag.llm.name``
     - 用意するもの
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai`` （ファイルが設定）
     - 環境変数 ``OPENAI_API_KEY`` 。 ``OPENAI_MODEL`` は省略できます
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini`` （ファイルが設定）
     - 環境変数 ``GEMINI_API_KEY`` 。 ``GEMINI_MODEL`` は省略できます
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama`` （既定値。ファイルは設定しません）
     - ``ollama01`` コンテナに取得したモデル（手順 2）

Amazon Bedrock と Anthropic Claude 用のオーバーレイファイルはありません。 :doc:`llm-bedrock` または :doc:`llm-claude` を参照してください。

どのファイルも、 ``FESS_JAVA_OPTS`` に ``-Dfess.config.rag.chat.enabled=true`` を設定します。
OpenAI と Gemini の API キーは、環境変数 ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` と ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` で渡します（|Fess| 15.10 以降）。プロセス一覧にキーが表れません。
Ollama では、 ``fess01`` コンテナ内の ``localhost`` はコンテナ自身を指すため、ファイルが ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434`` を設定します。

プラグインの入手先
------------------

プラグイン名はそのままアーティファクト名で、 ``FESS_PLUGINS`` には ``<アーティファクト名>:<バージョン>`` （例: ``fess-llm-openai:15.11.0`` ）を指定します。
コンテナの起動時に、docker-fess のエントリポイントが
``https://maven.codelibs.org/release/org/codelibs/fess/<アーティファクト名>/<バージョン>/<アーティファクト名>-<バージョン>.jar``
をダウンロードし、SHA-1 チェックサムを確認して、 |Fess| の起動前にインストールします。
バージョンは |Fess| のマイナーバージョンに合わせてください。

Docker を使わない場合は、システム > プラグイン画面に、 ``plugin.repositories`` のリポジトリ（既定では ``maven.codelibs.org`` 、Maven Central、 ``https://fess.codelibs.org/plugin/artifacts.yaml`` ）にあるプラグインが一覧されます。
名前が ``fess-llm`` で始まるプラグインは LLM プラグインとして扱われます。

手順 2: 起動する
================

OpenAI の例です（Gemini は ``compose-gemini.yaml`` と ``GEMINI_API_KEY`` を使い、同じ手順です）。

::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama の例です。

::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` はモデルを設定しないため、 |Fess| は既定の ``gemma4:e4b`` を使います。
Ollama クライアントは、設定したモデルが Ollama の一覧（ ``/api/tags`` ）にあるときだけ利用可能と判断し、既定では 60 秒ごとに確認します（ ``rag.llm.ollama.availability.check.interval`` ）。
そのため、モデルの取得が終わってから 1 分ほどで AI 検索モードが使えるようになります。
別のモデルを使う場合は、そのモデルを取得し、 ``FESS_JAVA_OPTS`` に ``-Dfess.config.rag.llm.ollama.model=<モデル名>`` を追加してください。
ファイルの ``ollama01`` は NVIDIA GPU を 1 つ要求します。GPU がない環境については :doc:`../install/install-docker` を参照してください。

``ps`` 、 ``logs`` 、 ``down`` などの以降のコマンドにも、同じ 3 つのファイルを指定してください。

手順 3: 動作を確認する
======================

1. ``http://localhost:8080/`` を開きます。ナビゲーションバーに［AI 検索］が表示され、チャット画面（ ``/chat`` ）が開きます
2. クロールした文書で答えられる質問をします。回答は、根拠にした文書とともに表示されます

画面を使わずに確認するには、 ``GET /api/v2/ui/config`` の ``response.features.rag_chat_enabled`` を見ます。そのユーザーがチャットを使えるとき ``true`` になります。

プラグインがインストールされたかは、コンテナのログで確認できます。

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` と出ていれば、プラグインはインストールされています。
``[LLM] LlmClient not found`` が出続ける場合は、 ``rag.llm.name`` がインストールしたプラグインと一致していません。
``rag.llm.name`` の既定値は ``ollama`` なので、他のプロバイダーでは ``rag.llm.name`` の設定が必要です（OpenAI と Gemini のオーバーレイファイルは設定済みです）。

OpenAI 互換のサーバーを使う
===========================

``fess-llm-openai`` プラグインは、OpenAI 以外の、OpenAI 互換の API を提供するサーバーにも接続できます。
``rag.llm.openai.api.url`` に、そのサーバーのベース URL を指定します。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 設定
     - 内容
   * - ``rag.llm.openai.api.url``
     - ベース URL。既定値は ``https://api.openai.com/v1`` です。サーバーが必要とするなら ``/v1`` などのバージョンのパスまで含めます。プラグインはパスをそのまま後ろに付けるため、末尾に ``/`` は付けません
   * - ``rag.llm.openai.api.key``
     - 空にできません。空だとプラグインは利用不可と判断します。値は ``Authorization: Bearer <キー>`` として送られます
   * - ``rag.llm.openai.model``
     - サーバーが受け付けるモデル名。既定値は OpenAI のモデル名なので、必ず指定します
   * - ``rag.llm.name``
     - ``openai``

AI 検索モードでは、プラグインは ``rag.llm.openai.api.url`` の下の次の 2 つのパスを呼び出します。

- 利用可否の確認に ``GET /models`` 。サーバーは ``2xx`` で応答する必要があります
- 回答の生成に ``POST /chat/completions`` （ストリーミングあり・なしの両方）

URL に ``user:password@host`` の形で認証情報を含めることはできません。
プラグインはそのような URL を拒否し、エラーをログに出力します。
キーは ``rag.llm.openai.api.key`` で渡してください。認証付きのプロキシを経由する場合は ``http.proxy.*`` を設定します。

ストリーミングのリクエストにある ``stream_options`` をサーバーが拒否する場合は、 ``rag.llm.openai.stream.include.usage=false`` を設定します（ :doc:`llm-openai` を参照）。

Docker Compose では、オーバーレイファイルが設定した ``FESS_JAVA_OPTS`` や ``FESS_PLUGINS`` などの変数は、同じ変数を設定する後のファイルで置き換えられ、結合されません。
必要なオプションをすべて含めた次のファイルを用意してください（ここでは ``compose-compatible.yaml`` という名前にします）。
API キーは空でない文字列にします。
サーバーがキーを確認しない場合は任意の値で足りますが、値の設定は必要です。

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

``compose-openai.yaml`` の代わりに、このファイルを指定します。

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

サーバーが Docker と同じホストで動いている場合、URL の ``localhost`` はホストではなく ``fess01`` コンテナを指します。

無効にする
==========

AI 検索モードは、 ``rag.chat.enabled=true`` でなければ無効なので、オーバーレイファイルを指定せずに起動すれば無効のままです。
システム > 全般の画面で変更した設定が、コンテナを作り直したときにどうなるかは、 :doc:`../install/install-docker` を参照してください。

次に読むもの
============

- :doc:`llm-overview` - プロバイダー、プラグインの導入、共通の設定
- :doc:`rag-chat` - AI 検索モードの仕組みと、チャットのアクセス制御
- :doc:`llm-ollama` 、 :doc:`llm-openai` 、 :doc:`llm-gemini` 、 :doc:`llm-bedrock` 、 :doc:`llm-claude` - 各プロバイダーの設定
- :doc:`experimental-features` - Experimental の意味と、他の Experimental 機能
- :doc:`../install/install-docker` - Docker Compose での導入
