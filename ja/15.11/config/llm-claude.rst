======================================
Anthropic Claudeの設定（AI検索 / RAG）
======================================

概要
====

このページでは、 |Fess| がAnthropic Claudeを **AI検索モード（RAG: Retrieval-Augmented Generation）** と :ref:`AI要約 <rag-summary>` で利用できるように ``fess-llm-claude`` プラグインを設定する方法を説明します。プラグインは Anthropic の Messages API を呼び出します。埋め込み（セマンティック検索）の機能は含みません。

対応モデル
----------

使用するモデルは ``rag.llm.claude.model`` にモデルIDで指定します。例:

- ``claude-haiku-5-5`` - デフォルト
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   利用可能なモデルは Anthropic のモデル一覧で確認してください。デフォルト以外のモデルでは、 :ref:`思考の設定 <claude-thinking>` の変更が必要になる場合があります。

前提条件
========

Claudeを使用する前に、以下を準備してください。

1. **Anthropicアカウント**: `Claude Developer Platform <https://platform.claude.com/>`__ でアカウントを作成
2. **APIキー**: `APIキーの取得 <https://platform.claude.com/docs/en/get-api-key>`__ の手順でキーを作成

.. warning::
   APIキーは機密情報です。バージョン管理システムにコミットせず、安全に管理してください。

プラグインのインストール
========================

Claude連携機能はプラグインとして提供されています。

1. ``fess-llm-claude-15.11.0.jar`` をダウンロードします
2. |Fess| の ``app/WEB-INF/plugin/`` ディレクトリにJARファイルを配置します::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. |Fess| を再起動します

.. note::
   プラグインのバージョンは |Fess| 本体のバージョンと合わせてください。

基本設定
========

``system.properties``\ （管理画面 > システム > 全般 でも設定可能）:

::

    # LLMプロバイダーをClaudeに設定
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # AI検索モード機能を有効にする
    rag.chat.enabled=true

    # Claude APIキー
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # 使用するモデル
    rag.llm.claude.model=claude-haiku-5-5

設定項目
========

``rag.llm.name`` 以外はすべて ``fess_config.properties`` に設定します。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - プロパティ
     - 説明
     - デフォルト
   * - ``rag.llm.claude.api.key``
     - Claude APIキー（必須）
     - ``""``
   * - ``rag.llm.claude.api.url``
     - APIのベースURL（ ``/v1/messages`` などが付加されます）
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - 使用するモデルID
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - リクエストのタイムアウト（ミリ秒）
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - ``anthropic-version`` ヘッダーの値。 ``2026-10-21`` 以降を指定すると API が ``temperature`` を受け付けないため、 ``temperature`` を設定しないでください
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - 最大トークン数が指定されていないリクエストで使う値
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - ``thinking.type`` の値（ :ref:`claude-thinking` ）
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - HTTPリクエストの最大試行回数（初回を含む）
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - 指数バックオフの基準遅延時間（ミリ秒）
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - 可用性チェック間隔（秒）
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - 最大同時リクエスト数
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - 同時リクエストの待機タイムアウト（ミリ秒）
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - 評価時の最大関連ドキュメント数
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - 評価時のドキュメント説明の最大文字数
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - 会話履歴の最大文字数
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - アシスタントメッセージの最大文字数
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - アシスタント要約の最大文字数
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - 意図判定時の最大履歴メッセージ数
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - 意図判定時の最大履歴文字数
     - ``5000``

プロンプトタイプ別設定
======================

プロンプトの種類ごとに、 ``fess_config.properties`` で次の値を設定できます。

- ``rag.llm.claude.{promptType}.temperature`` - 設定した場合のみ送信します。現在の Claude モデルはデフォルト以外の値を受け付けないため、通常は設定しないでください
- ``rag.llm.claude.{promptType}.max.tokens`` - 最大トークン数
- ``rag.llm.claude.{promptType}.context.max.chars`` - コンテキストの最大文字数（デフォルト: ``answer`` と ``summary`` は ``16000`` 、その他は ``10000`` ）

``max.tokens`` のデフォルト値は次のとおりです。

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - プロンプトタイプ
     - Max Tokens
   * - ``evaluation``, ``queryregeneration``
     - 256
   * - ``intent``, ``unclear``, ``noresults``, ``docnotfound``
     - 512
   * - ``direct``, ``faq``
     - 2048
   * - ``summary``, ``searchsummary``
     - 4096
   * - ``answer``
     - 8192

``searchsummary`` は :ref:`AI要約 <rag-summary>` で使います。AI要約の最大トークン数は、 |Fess| 本体の ``rag.summary.max.tokens`` （デフォルト ``2048`` ）が上限になります。

.. _claude-thinking:

思考（thinking）の設定
======================

新しい Claude モデルは標準で思考を行い、思考のトークンは最大トークン数に含まれます。プラグインは既定で ``thinking: {"type": "disabled"}`` を送信します。 ``disabled`` を受け付けないモデルは HTTP 400 を返すため、モデルに合わせて設定してください。この値はすべてのプロンプトタイプに適用されます。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - モデル
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` （デフォルト）
   * - ``claude-sonnet-5-5``
     - ``between_tools`` （思考をオフにします。このモデルのみ指定できます）
   * - ``claude-sonnet-5-6`` 、 ``claude-opus-5-6`` 、 ``claude-opus-5-5`` 、 ``claude-fable-5-2`` など ``disabled`` を受け付けないモデル
     - ``adaptive`` 、または空（ ``thinking`` を送信しない）

思考が行われる場合は、回答が途中で切れないように ``{promptType}.max.tokens`` （AI要約は ``rag.summary.max.tokens`` も）を大きくしてください。思考の内容はユーザーに表示されません。

リトライ動作
============

``429`` 、 ``500`` 、 ``502`` 、 ``503`` 、 ``504`` 、 ``529`` の応答は、 ``rag.llm.claude.retry.max`` 回（初回を含む）まで、指数バックオフ（ジッター付き）でリトライします。 ``Retry-After`` ヘッダー（秒）がある場合はその値を優先します（最大60秒）。接続エラーとタイムアウトはリトライしません。ストリーミングでは、応答本体の受信開始前のみが対象です。

JVMオプションでの設定
=====================

APIキーは、ファイルではなく環境変数 ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` で設定することを推奨します。環境変数の名前の付け方は :ref:`config-env-override` を参照してください。

Docker環境
----------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

Claude 用の Compose オーバーレイファイルはないため、上の設定を ``compose.yaml`` に追加します。 ``-Dfess.system.rag.llm.name=claude`` は、値がまだ保存されていない初回起動時のデフォルトです。起動後は管理画面「システム > 全般」でも変更できます。

systemd環境
-----------

``/etc/sysconfig/fess`` （または ``/etc/default/fess`` ）に追記します。API キーの行は、 ``export`` を付けずに書きます。

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

HTTPプロキシ経由の利用
======================

Claudeクライアントは |Fess| 全体のHTTPプロキシ設定（ ``http.proxy.host`` 、 ``http.proxy.port`` 、 ``http.proxy.username`` 、 ``http.proxy.password`` ）を使います。Docker環境では ``FESS_JAVA_OPTS`` に次のように指定します::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

トラブルシューティング
======================

AI検索モードが利用できない
--------------------------

以下を確認してください。

1. ``fess-llm-claude`` プラグインがインストールされている
2. ``rag.llm.name=claude`` が設定されている
3. ``rag.chat.enabled=true`` が設定されている
4. ``rag.llm.claude.api.key`` が設定されている

APIのエラー
-----------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - エラー（HTTPステータス）
     - 確認事項
   * - ``auth_error`` (401, 403)
     - APIキーが正しく、有効であること
   * - ``model_not_found`` (404)
     - ``rag.llm.claude.model`` のモデルID
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` がモデルに合っていること、 ``temperature`` を設定していないこと
   * - ``rate_limit`` (429)
     - ``rag.llm.claude.max.concurrent.requests`` を小さくする
   * - ``timeout``
     - ``rag.llm.claude.timeout`` を長くする

詳細はログの ``[LLM:CLAUDE] API error.`` を確認してください。

回答が途中で切れる
------------------

ログに ``[LLM:CLAUDE] Stream finished abnormally`` または ``Chat finished abnormally`` と ``stopReason=max_tokens`` が出力される場合は、該当する ``{promptType}.max.tokens`` を大きくしてください。

デバッグ設定
------------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

セキュリティに関する注意
========================

1. **データプライバシー**: 質問、会話履歴、検索結果の内容がAnthropicのサーバーに送信されます
2. **APIキーの管理**: キーの漏洩は不正利用につながります
3. **コンプライアンス**: 機密データを含む場合は、組織のポリシーを確認してください

参考情報
========

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - LLM統合の概要
- :doc:`rag-chat` - AI検索モード機能の詳細
- :doc:`../user/chat-search` - AI検索モードの使い方
