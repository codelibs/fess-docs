========================================================
セマンティック検索（コンテンツチャンク＋ベクトル検索）
========================================================

.. note::

   コンテンツチャンク機能とセマンティック検索は Experimental です。今後、非互換な変更や削除を行う可能性があります（ :doc:`experimental-features` ）。お気づきの点があれば、フォーラムなどでお知らせください。

概要
====

|Fess| 15.8 では、ドキュメント本文をチャンク（断片）に分割し、各チャンクの埋め込みベクトルを
生成・格納する **コンテンツチャンク機能** がコアに統合されました。生成したベクトルは以下の2つの
用途で利用されます。

- **セマンティック検索**: キーワード（BM25）検索とベクトル検索を Rank Fusion で統合した
  ハイブリッド検索。キーワードが一致しなくても意味的に近いドキュメントがヒットします。
- **AI検索モード（RAG）**: 回答生成時に、質問と意味的に近いチャンクだけをLLMのコンテキストとして
  選択し、回答品質とトークン効率を向上させます。

本機能はすべてデフォルトで無効です。有効にしない場合、|Fess| は従来どおりキーワード検索のみで
動作します。15.7 以前から |Fess| をアップグレードする場合や、``fess-webapp-semantic-search``
プラグインを利用していた場合は、:ref:`semantic-search-migration` を参照してください。

処理の流れ
----------

1. クローラーが通常どおりドキュメントをインデックスに登録します（この時点ではチャンクなし）。
2. スケジューラジョブ **Content Chunk Vector Indexer** が未処理ドキュメントを検出し、
   本文（``content`` フィールド）をチャンクに分割して埋め込みベクトルを生成し、
   ``content_chunk_vector`` フィールドに格納します。このとき ``content`` フィールド自体も
   チャンクの配列に書き換えられます（``content_length`` は元の値のままです）。
3. 処理結果は ``content_chunk_status`` フィールドに記録されます（後述）。
4. ``rank.fusion.mode`` が ``keyword`` 以外の場合（推奨は ``hybrid`` 。 :ref:`rank-fusion-mode` を参照）、
   検索時にセマンティックサーチャーが Rank Fusion に参加します。

前提条件
========

- **OpenSearch（k-NN プラグイン入り）**: |Fess| 15.11 では、コンテンツチャンク機能を有効にしているか
  どうかにかかわらず、検索インデックス（``fess.search``）のマッピングに ``content_chunk_vector``
  フィールド（``nested`` 型。その ``vector`` サブフィールドが ANN 用の ``knn_vector`` 型）が
  常に含まれ、インデックス設定にも ``index.knn: true`` が常に含まれます。そのため OpenSearch に
  k-NN プラグインが入っていないと、インデックスの新規作成自体が失敗し、|Fess| は起動できません。

  .. list-table::
     :header-rows: 1
     :widths: 35 65

     * - 構成
       - k-NN プラグインの対応状況
     * - Docker（``ghcr.io/codelibs/fess-opensearch``）、RPM/DEB 版（常に別途インストールした外部
         OpenSearch に接続します）、または外部 OpenSearch（標準配布）
       - ``faiss`` を含めてフルサポートされます。
     * - 外部 OpenSearch の **minimal 配布**
       - **非対応です**。k-NN プラグインを含まないため、インデックスの新規作成に失敗します。

  ``content_chunker.search.knn.engine`` は、上記いずれの構成でも ``nmslib`` を値として受け付けま
  せん。``content_chunk_vector`` は ``nested`` フィールドであり、k-NN プラグインが nested
  フィールドに対応するエンジンは ``lucene`` / ``faiss`` のみだからです（``nmslib`` は
  OpenSearch 3.0 以降で非推奨・利用制限もされています）。設定すると警告ログとともに ``lucene``
  にフォールバックします。ANN 関連の他の設定値については後述の「設定リファレンス」を参照して
  ください。

- **外部クラスタの OpenSearch バージョン**: 同梱の ``fess.search`` インデックス設定は、
  ``fess_indices/fess.json``\ （および ``vanilla`` 、 ``aws`` 、非推奨の ``cloud`` が使う ``fess_indices/_vanilla/fess.json`` ）で ``index.knn`` と
  ``knn.derived_source.enabled`` を常に送信します。後者は k-NN プラグインの比較的新しい設定で、
  これを認識できない古い OpenSearch では、k-NN プラグインの有無にかかわらずインデックスの作成に
  失敗します。|Fess| 15.11 が対応する OpenSearch のバージョンについては
  :doc:`../install/prerequisites` を参照してください。

- **埋め込みプロバイダ**: 以下のいずれかを使用します。

.. list-table::
   :header-rows: 1
   :widths: 20 25 55

   * - 設定値
     - 提供元
     - 説明
   * - ``opensearch``
     - |Fess| 本体（内蔵）
     - OpenSearch ML Commons にデプロイした埋め込みモデルを使用します。追加プラグイン不要。デフォルト設定値。
   * - ``ollama``
     - ``fess-llm-ollama`` プラグイン
     - Ollama の埋め込みモデル（``nomic-embed-text`` 等）を使用します。
   * - ``openai``
     - ``fess-llm-openai`` プラグイン
     - OpenAI の埋め込みAPIを使用します。
   * - ``gemini``
     - ``fess-llm-gemini`` プラグイン
     - Google Gemini の埋め込みAPIを使用します。
   * - ``bedrock``
     - ``fess-llm-bedrock`` プラグイン
     - Amazon Bedrock 経由で Amazon Titan Text Embeddings V2 または Cohere Embed を使用します。
   * - ``none``
     - |Fess| 本体（内蔵）
     - チャンク分割のみ実行し、ベクトルは生成しません（chunk-onlyモード）。

設定リファレンス
================

``content_chunker.*`` の設定はすべて「システムプロパティ（``system.properties``）」に統一されて
います。``app/WEB-INF/conf/system.properties``\ （RPM/DEB 版は ``/etc/fess/system.properties``、
Docker 版は ``/opt/fess/system.properties``）に設定するか、起動オプション
``-Dfess.system.<キー名>`` で初期値を指定します。値は実行時に再読み込みされるため、ほとんどの
設定は変更後すぐに反映されます。セマンティック検索を使うかどうかはここではなく、
``fess_config.properties`` の ``rank.fusion.mode`` で設定し、**変更の反映には再起動が必要** です
（ :ref:`rank-fusion-mode` を参照）。

.. note::

   ``content_chunker.*`` の設定は ``system.properties`` チャネルからのみ読み込まれます。
   ``fess_config.properties`` や ``-Dfess.config.<キー名>`` に記述しても無視されるため、必ず
   ``system.properties`` に設定してください。なお 管理画面 > システム情報 > 設定情報 は現在値の
   **閲覧専用** の画面で、この画面から ``content_chunker.*`` を設定することはできません。

system.properties の設定
------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 15 45

   * - プロパティ
     - デフォルト
     - 説明
   * - ``content_chunker.enabled``
     - ``false``
     - コンテンツチャンク機能全体のマスタースイッチ
   * - ``content_chunker.chunker.name``
     - ``length``
     - チャンク分割方式
   * - ``content_chunker.length.chunk_size``
     - ``800``
     - 1チャンクの目標文字数。境界考慮分割が有効（既定）の場合、これは上限ではなく目標値です。
       チャンクは ``boundary.lookback_percent`` の分だけ短くなることがあり、
       ``max(lookahead, 32)`` 文字だけ長くなることがあります（既定では640〜840文字）。
       埋め込みモデルのトークン上限に対してこのマージンを見込んでください
   * - ``content_chunker.length.overlap``
     - ``0``
     - チャンク間で重複させる文字数。再開位置も境界にスナップされ、スナップは位置を前方向にしか
       動かさないため、実効的な重複はこの値以上・この値の2倍以下になります
   * - ``content_chunker.length.boundary.enabled``
     - ``true``
     - ``chunk_size`` 文字ちょうどで切るのではなく、各切れ目を適切なテキスト境界へ移動します。
       候補はティア分けされ、存在する最上位ティアの中で最も近いものが選ばれます。改行・文末が
       最優先、次に節区切り・空白、最後に書字系の変化です。``false`` にすると従来の固定長分割に
       戻ります
   * - ``content_chunker.length.boundary.lookback_percent``
     - ``20``
     - 切れ目の理想位置より前方を境界探索する範囲（``chunk_size`` に対する百分率、0〜50）
   * - ``content_chunker.length.boundary.lookahead_percent``
     - ``5``
     - 切れ目の理想位置より後方を文末・改行について探索する範囲（``chunk_size`` に対する
       百分率、0〜25）。前方に候補が見つからなかった場合にのみ使われます
   * - ``content_chunker.max_chunks_per_document``
     - ``1000``
     - 1ドキュメントあたりの最大チャンク数。超過したドキュメントは ``skipped`` になり、
       埋め込みも作成されません。境界考慮分割はチャンクを短くするため、固定長分割より
       およそ3〜25%多くのチャンクが生成されます。非常に大きなドキュメントを扱う場合は
       この値を大きくしてください
   * - ``content_chunker.embedding.name``
     - ``opensearch``
     - 埋め込みプロバイダ（``opensearch`` / ``ollama`` / ``openai`` / ``gemini`` / ``bedrock`` / ``none``）
   * - ``content_chunker.embedding.dimension``
     - ``768``
     - 埋め込みベクトルの次元数。マッピング作成時にこの値が使われるため、使用する埋め込みモデルの
       次元数に **必ず** 合わせて設定してください。この値には読み取り経路が2つあり、挙動が
       異なります。インデックスのマッピング作成時は、未設定の場合は **警告なしで** ``768`` が
       使われ、空・非数値・0 以下・``16000``\ （k-NN プラグイン自体の上限）超の場合は警告とともに
       ``768`` が使われます。一方、埋め込み処理の実行時にはフォールバックがなく、未設定・非数値・
       0 以下はいずれもエラーになります。``16000`` を超える値は実行時には拒否されないため、
       マッピングだけが ``768`` で作成されて次元不一致になります。マッピングの次元数はインデックスの
       作成後に変更できません。未設定のまま作成してしまった場合の復旧は、後述の
       「次元数を設定せずにインデックスを作成した場合」を参照してください
   * - ``content_chunker.job.concurrency``
     - ``2``
     - インデクサジョブの並列数
   * - ``content_chunker.job.bulk_size``
     - ``20``
     - 1回の取得・書き込み単位
   * - ``content_chunker.job.max_documents_per_run``
     - ``-1``\ （無制限）
     - 1回のジョブ実行で処理する最大ドキュメント数。``0`` 以下の値はすべて無制限として扱われます
   * - ``content_chunker.job.retry_failed``
     - ``false``
     - ``true`` にすると、前回の実行で ``content_chunk_status=fail`` になったドキュメントも次回
       実行時の処理対象に含めます。自動リトライや試行回数の記録はなく、原因を修正した後に
       一時的に有効化して再試行する運用を想定しています
   * - ``content_chunker.chat.top_k``
     - ``3``
     - AI検索モードの回答生成時に選択するチャンク数
   * - ``content_chunker.search.min_score``
     - （未設定）
     - 検索結果に含める最小コサイン類似度（0〜1）。未設定の場合は足切りなし。``ann`` モードでは
       ``search.knn.space_type`` が ``cosinesimil`` 以外の場合、コサイン基準の足切りを定義できない
       ため、警告とともにスキップされます
   * - ``content_chunker.search.knn.method``
     - ``hnsw``
     - ANNインデックスのメソッド。現時点で受け付けられる値は ``hnsw`` のみで、それ以外の値は
       警告とともに ``hnsw`` にフォールバックします（マッピングに反映。変更にはインデックスの
       再作成が必要）
   * - ``content_chunker.search.knn.engine``
     - ``lucene``
     - ANNエンジン。受け付けられる値は ``lucene`` または ``faiss`` のみです（前提条件を参照）。
       それ以外の値は警告とともに ``lucene`` にフォールバックします（マッピングに反映。変更には
       インデックスの再作成が必要）
   * - ``content_chunker.search.knn.space_type``
     - ``cosinesimil``
     - 距離空間。受け付けられる値は ``cosinesimil``、``innerproduct``、``l2`` のみで、それ以外の
       値は警告とともに ``cosinesimil`` にフォールバックします（マッピングに反映。変更には
       インデックスの再作成が必要）
   * - ``content_chunker.search.knn.k``
     - ``100``
     - ANNクエリでシャードごとに取得する近傍数。|Fess| 側で融合する場合は
       ``rank.fusion.window_size`` ÷ サーチャー数（既定では 200 ÷ 2 = 100）が下限になるため、
       それより小さい値には効果がありません。検索エンジン側で融合する場合は、この値がそのまま
       使われます
   * - ``content_chunker.search.knn.param.ef_search``
     - （未設定）
     - ANNクエリの ``ef_search`` パラメーター

.. note::

   ``content_chunker.length.boundary.enabled=true``\ （デフォルト）の場合、
   ``content_chunker.length.chunk_size`` は上限ではなく目標値になります。各分割位置は、
   探索ウィンドウ内に存在する最上位ティアの候補のうち最も近いものへ移動します。改行・文末は、
   どれだけ手前にあっても節区切りや空白より優先され、それらは書字系の変わり目より優先されます。
   移動するのは分割位置だけで文字が失われることはないため、ドキュメントのチャンクを連結すれば
   元の内容と完全に一致します。前方探索によって、``chunk_size`` を最大
   ``content_chunker.length.boundary.lookahead_percent`` 分だけ超える場合があります。これとは
   別に、書記素クラスター（結合文字、異体字セレクター、ゼロ幅接合子で連結された絵文字
   シーケンスなど）の途中で分割されそうになった場合には、最大32文字の超過が発生することが
   あります。こちらは ``lookahead_percent`` の影響を受けず、``0`` に設定していても発生します。
   2種類の超過が同じ分割位置で同時に発生することはないため、標準設定でのチャンク長は
   640〜840文字の範囲に収まります。平均的にチャンクが短くなる分、ドキュメントから生成される
   チャンク数は固定長分割よりおよそ3〜25%増えます
   （``content_chunker.max_chunks_per_document`` を参照）。
   ``content_chunker.length.boundary.enabled`` を ``false`` にするか、2つの百分率をどちらも
   ``0`` にすると、従来の固定長分割とまったく同じ結果になります。これらの設定変更が影響するのは
   以降にチャンク化されるドキュメントだけです。すでにチャンク配列として保存されている
   ドキュメントは、再クロールされるまで元の境界を保持します。

.. note::

   ``content_chunker.length.chunk_size`` は文字数で指定しますが、埋め込みモデルが一度に受け取れる
   のはトークン数の上限までです。|Fess| は埋め込み対象のテキストを切り詰めないため、上限を超えた
   部分はベクトルに反映されないことがあります。``chunk_size`` は、使用するモデルの入力上限から
   選んでください。例えば ``paraphrase-multilingual-MiniLM-L12-v2``\ （最大128トークン）で実測した
   ところ、ベクトルに反映された範囲は英語でおよそ440文字、日本語でおよそ210文字でした
   （テキストによって変わります）。このモデルでは、既定の ``chunk_size=800`` のチャンクの
   後ろの部分はベクトルに反映されません。

.. note::

   HNSW の ``m`` と ``ef_construction`` パラメーターは ``doc.json`` に固定値
   （``m=16`` / ``ef_construction=100``）として組み込まれており、設定では変更できません。

opensearch プロバイダの接続設定
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

内蔵の ``opensearch`` プロバイダ（OpenSearch ML Commons）を使う場合の接続設定です。
上記と同じ ``system.properties`` に設定します。

.. list-table::
   :header-rows: 1
   :widths: 50 20 30

   * - プロパティ
     - デフォルト
     - 説明
   * - ``content_chunker.embedding.opensearch.model.id``
     - （必須）
     - ML Commons にデプロイ済みのモデルID
   * - ``content_chunker.embedding.opensearch.api.url``
     - 検索エンジンのアドレス
     - ML Commons API の接続先。未設定時は |Fess| が使用している検索エンジン（``http://localhost:9200`` 等）
   * - ``content_chunker.embedding.opensearch.username`` / ``password``
     - 検索エンジンの認証情報
     - 未設定時は検索エンジン接続用の認証情報にフォールバックします。ただしこれは ``api.url``
       が未設定の間（＝接続先が |Fess| 自身が使用している検索エンジンと同じ場合）に限られ、
       ``api.url`` を設定するとフォールバックされません
   * - ``content_chunker.embedding.opensearch.timeout``
     - ``60000``
     - リクエストタイムアウト（ミリ秒）
   * - ``content_chunker.embedding.opensearch.connect.timeout``
     - ``5000``
     - 接続タイムアウト（ミリ秒）
   * - ``content_chunker.embedding.opensearch.retry.max``
     - ``3``
     - 一時的エラー（429/5xx等）に対する最大試行回数（初回を含む）。リトライ回数ではありません。
       ``3`` なら最大3回リクエストし、その間の待機は2回です。``1`` 以下は再試行しません
   * - ``content_chunker.embedding.opensearch.retry.base.delay.ms``
     - ``2000``
     - リトライの基準待機時間（ミリ秒）
   * - ``content_chunker.embedding.opensearch.availability.check.interval``
     - ``60``
     - プロバイダ可用性チェックの間隔（秒）
   * - ``content_chunker.embedding.opensearch.document.prefix`` / ``query.prefix``
     - （空）
     - 埋め込み前にドキュメント/クエリテキストへ付与するプレフィックス

.. warning::

   ``system.properties`` の内容は 管理画面 > システム情報 > 設定情報 の「アプリのプロパティ」で
   閲覧できます。``content_chunker.embedding.opensearch.password`` はこの画面では ``XXXXXXXX``
   にマスクされますが、``username`` はそのまま表示されます。また、``-Dfess.system.<キー名>`` で
   指定した値は ``ps`` などのプロセス一覧に表示されるため、認証情報は起動オプションではなく
   ``system.properties`` に記述するか、環境変数 ``FESS_SYSTEM_<キー名>`` で渡してください
   （ :ref:`config-env-override` を参照）。

その他のプロバイダ（ollama / openai / gemini / bedrock）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``ollama`` プロバイダ（``fess-llm-ollama`` プラグイン）は、
``content_chunker.embedding.ollama.`` プレフィックスで同様の設定を行います
（``api.url`` デフォルト ``http://localhost:11434``、``model`` デフォルト ``embeddinggemma``、
``document.prefix`` / ``query.prefix`` デフォルトはそれぞれ ``title: none | text:`` /
``task: search result | query:``）。``nomic-embed-text`` 系のモデルを使用する場合は、
``document.prefix`` / ``query.prefix`` に ``search_document:`` / ``search_query:`` を明示的に
設定してください。これらのプレフィックスは埋め込み対象のテキストへそのまま連結される
（前後の空白はトリムされない）ため、上記のデフォルト値も ``search_document:`` /
``search_query:`` も、いずれも **末尾に半角スペースを1つ含みます**。自分で設定する場合は、
区切りの半角スペースを忘れないでください。
``openai`` / ``gemini`` プロバイダも同様に、それぞれ ``content_chunker.embedding.openai.`` /
``content_chunker.embedding.gemini.`` プレフィックスで設定します。設定キーの詳細は各プラグインの
ドキュメントを参照してください。 ``bedrock`` プロバイダは ``content_chunker.embedding.bedrock.``
プレフィックスで設定し、 ``content_chunker.embedding.dimension`` にはモデルが出力できる次元数を
指定します。詳細は :doc:`llm-bedrock` を参照してください。

セットアップ手順（opensearch プロバイダの例）
=============================================

ここでは、内蔵の ``opensearch`` プロバイダ（ML Commons）を使用した設定例を示します。

1. 埋め込みモデルのデプロイ
---------------------------

OpenSearch の ML Commons に埋め込みモデルを登録・デプロイします。
単一ノード構成では、事前に以下の設定が必要です。

.. code-block:: bash

    curl -XPUT "http://localhost:9200/_cluster/settings" \
         -H "Content-Type: application/json" -d '
    {"persistent": {"plugins.ml_commons.only_run_on_ml_node": false}}'

モデルの登録とデプロイ（例: 384次元の文埋め込みモデル）:

.. code-block:: bash

    # モデルの登録（レスポンスのtask_idからmodel_idを取得）
    curl -XPOST "http://localhost:9200/_plugins/_ml/models/_register" \
         -H "Content-Type: application/json" -d '
    {
      "name": "huggingface/sentence-transformers/all-MiniLM-L6-v2",
      "version": "1.0.2",
      "model_format": "TORCH_SCRIPT"
    }'

    # タスクの完了確認と model_id の取得（state が COMPLETED になると model_id が返ります）
    curl "http://localhost:9200/_plugins/_ml/tasks/<task_id>"

    # デプロイ
    curl -XPOST "http://localhost:9200/_plugins/_ml/models/<model_id>/_deploy"

    # 状態確認: model_state が DEPLOYED であること
    curl "http://localhost:9200/_plugins/_ml/models/<model_id>"

.. note::

   モデルは ``REGISTERED`` のままでは使用できません。必ずデプロイして
   ``model_state`` が ``DEPLOYED`` になったことを確認してください。

2. |Fess| の設定
----------------

``app/WEB-INF/conf/system.properties``\ （RPM/DEB 版は ``/etc/fess/system.properties``、
Docker 版は ``/opt/fess/system.properties``。以下はすべて同じファイルに記述します）::

    content_chunker.enabled=true
    content_chunker.embedding.name=opensearch
    content_chunker.embedding.dimension=384
    content_chunker.embedding.opensearch.model.id=<model_id>

セマンティック検索も利用する場合は、 ``system.properties`` ではなく ``fess_config.properties`` に
以下を追加します::

    rank.fusion.mode=hybrid

Docker の場合は ``-Dfess.config.rank.fusion.mode=hybrid`` を ``FESS_JAVA_OPTS`` に追加します。

設定後、|Fess| を再起動します。

3. インデックスの再作成（既存の環境で有効化する場合）
-----------------------------------------------------

``content_chunk_vector`` フィールドのマッピング（設定した次元数・ANNメソッド設定を含む）は、
``fess.search`` インデックスが **新規作成される時点で** 適用されます。

- **新規インストールの場合**: |Fess| を初めて起動する前に、上記の設定を
  ``system.properties`` に反映しておけば、最初のインデックス作成時に正しいマッピングが
  自動的に適用されるため、このステップは不要です。
- **既にインデックスが存在する場合**\ （一度でも |Fess| を起動したことがある場合）: 稼働中の
  インデックスへは反映されません。既存のマッピングへの後付けもできないため、以下の手順で
  インデックスを再作成してください。

  管理画面 > システム情報 > メンテナンス を開き、「再インデクシング」の「エイリアスの更新」を
  有効にした状態で実行してください。

  再作成されたインデックスに、インデックス設定の ``index.knn: true`` と、設定した次元数・ANN
  メソッド設定を持つ ``content_chunk_vector`` マッピングが含まれていることを確認できます
  （``index.knn`` はインデックス設定、ANN メソッド設定はマッピングと、適用先が異なります）。

.. warning::

   「再インデクシング」はバックグラウンドの非同期処理として実行され、管理画面には完了を示す
   通知は表示されません。``_cat/indices`` はインデックスが存在すること（health・件数など）を
   示すだけで、エイリアスがどちらのインデックスを指しているかは分かりません。以下の
   インデクサジョブの手順に進む前に、``_cat/aliases`` で ``fess.search`` と ``fess.update``
   の両方が新しいインデックスを指していることを確認してください。|Fess| のログは失敗時にのみ
   警告を出力するため、ログが静かであることは成功の証拠にはならず、既知の失敗が起きていない
   ことを示すに過ぎません。旧インデックス（それまで ``fess.search`` エイリアスが指していた
   実体インデックスで、``fess.<timestamp>`` という名前を持ちます）は自動削除されないため、
   不要になった時点で手動で削除してください。新旧両方のインデックスが存在する間は、
   インデックス用のディスク使用量がおおむね通常の2倍になります。

4. インデクサジョブの有効化
---------------------------

チャンク分割と埋め込み生成は、スケジューラジョブ **Content Chunk Vector Indexer**
（ID: ``content-chunk-vector-indexer``、デフォルト無効、スケジュール ``0 13 * * *``）が行います。

管理画面 > システム > スケジューラ で本ジョブを有効化し、「今すぐ開始」で実行します。
以後は、クロールの完了とは無関係に、設定したスケジュール（既定は毎日 13:00）で未処理ドキュメントが
処理されます。本ジョブはクロールジョブと連鎖していないため、クロール直後に処理したい場合は、
スケジュールをクロールジョブの想定完了時刻より後に設定してください。

.. note::

   複数ノード構成では、本ジョブの実行対象をいずれか1ノードに固定することを推奨します。
   全ノードで同時実行しても整合性は保たれますが、同じドキュメントを各ノードが重複して
   埋め込み処理するため、プロバイダへの負荷・コストがノード数分増加します。

   固定するには、以下の2つの設定が両方とも必要です（片方だけでは固定されません）。

   1. **実行させたいノード側**\ の ``app/WEB-INF/classes/fess_config.properties``
      （RPM/DEB 版は ``/etc/fess/fess_config.properties``。または
      ``-Dfess.config.scheduler.target.name=<任意の識別名>``）に
      ``scheduler.target.name=<任意の識別名>`` を設定し、そのノードを再起動します
      （既定は空で、他のノードは既定のままにしておきます）。
   2. 管理画面 > システム > スケジューラ で Content Chunk Vector Indexer ジョブを開き、
      「対象」フィールドを ``all`` から、手順1で設定した識別名に変更して保存します。

   「対象」フィールドの意味は :doc:`../admin/scheduler-guide` を参照してください。
   ``scheduler.target.name`` を設定しても、「対象」フィールドを ``all`` のままにしておくと
   **固定されません**。``all`` は常に一致する特別な値として扱われるため、手順1だけ・
   手順2だけでは固定できず、必ず両方を行ってください。

.. warning::

   ピン留めした後は、「今すぐ開始」も **手順1で識別名を設定したノードの管理画面から** 実行して
   ください。対象外のノードで「今すぐ開始」を押すと、画面には「ジョブ … を開始しました。」と
   表示されるにもかかわらず、「対象」の不一致によりジョブは実行されません（そのノードのログに
   ``Ignoring job`` が INFO で出力されるだけです）。

5. 処理状態の確認
-----------------

処理結果は各ドキュメントの ``content_chunk_status`` フィールドで確認できます。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 値
     - 意味
   * - （フィールドなし）
     - 未処理（次回のジョブ実行で処理対象）。再クロールされたドキュメントもこの状態に戻ります
   * - ``done``
     - チャンク分割とベクトル生成が完了
   * - ``chunked``
     - チャンク分割のみ完了（chunk-onlyモード）。``embedding.name=none`` の場合のほか、
       ``embedding.name`` に指定したプロバイダのプラグインが導入されていない場合もこの状態に
       なります
   * - ``skipped``
     - 処理をスキップ。本文が空（空白のみを含む）のドキュメント、チャンクが1つも生成されなかった
       ドキュメント、``max_chunks_per_document`` を超えたドキュメントが該当します。
       ``content_chunker.chunker.name`` に存在しない名前を指定した場合も、チャンカーが見つからず
       チャンクが生成されないため、すべてのドキュメントがこの状態になります。終端状態で、
       ジョブを再実行しても再処理されません
   * - ``fail``
     - 処理に失敗（ログを確認してください）。終端状態で、既定ではジョブを再実行しても再処理
       されません。再処理するには ``content_chunker.job.retry_failed`` を ``true`` にします

状態の分布は検索エンジンに直接問い合わせて確認できます::

    curl -XPOST "http://localhost:9200/fess.search/_search" \
         -H "Content-Type: application/json" -d '
    {"size": 0, "aggs": {"status": {"terms": {"field": "content_chunk_status", "missing": "pending"}}}}'

``missing`` オプションにより、``content_chunk_status`` を持たない（＝未処理の）ドキュメントは
``pending`` というキーのバケットに集計されます。

チャンクジョブの状況は、この ``content_chunk_status`` の件数分布で判断してください。ジョブを実行する
たびに ``pending`` が減って ``done``\ （chunk-only モードでは ``chunked``）が増えていれば順調です。
``fail`` が現れた場合は、|Fess| のログで原因を確認してください。``skipped`` は本文が空のドキュメント
などでは正常ですが、ほぼ全件が ``skipped`` になっている場合は ``content_chunker.chunker.name`` の
誤りを疑ってください（チャンカーが見つからない場合は ``Chunker not found`` というWARNログが出力
されます）。

.. warning::

   ``skipped`` と ``fail`` は、設定を直しただけでは元に戻りません。``skipped`` はジョブの再実行では
   選ばれず（再クロールされたドキュメントは未処理に戻ります）、``fail`` は
   ``content_chunker.job.retry_failed`` を ``true`` にした場合にだけ再び処理対象になります。
   たとえば ``content_chunker.chunker.name`` を誤ったままジョブを実行して全件が ``skipped`` に
   なった場合は、名前を直したうえで ``content_chunk_status`` を削除してから、ジョブを再実行して
   ください（``skipped`` のドキュメントは ``content`` が書き換えられていないため、そのまま
   再処理できます）::

       curl -XPOST "http://localhost:9200/fess.search/_update_by_query" \
            -H "Content-Type: application/json" -d '
       {
         "query": {"term": {"content_chunk_status": "skipped"}},
         "script": {"source": "ctx._source.remove(\"content_chunk_status\")"}
       }'

セマンティック検索の動作
========================

``rank.fusion.mode`` を ``keyword`` 以外に設定すると、セマンティックサーチャーが
Rank Fusion に登録され、キーワード検索結果とベクトル検索結果が統合されます
（Rank Fusion の仕組みは :doc:`rank-fusion` を参照）。 ``hybrid`` （推奨）では OpenSearch が融合を行い
（ :ref:`rank-fusion-engine` を参照）、 ``legacy`` （非推奨）では |Fess| が行います。
なお、検索時には ``content_chunker.enabled`` も参照されます。``content_chunker.enabled=false``
または ``content_chunker.embedding.name=none`` の場合、サーチャーが登録済みでもセマンティック
検索は実行されません（この判定はリクエストごとに行われるため、再起動は不要です）。

.. warning::

   セマンティックサーチャーの登録は起動時に行われるため、 ``rank.fusion.mode`` の
   **変更には再起動が必要** です。

exact モードと ann モード
-------------------------

検索方式はインデックスの状態から自動選択されます。

.. list-table::
   :header-rows: 1
   :widths: 12 44 44

   * - モード
     - 条件
     - 特徴
   * - ``ann``
     - ``index.knn`` と ANN メソッド設定を持つインデックス
     - HNSW による近似近傍検索。大規模インデックス向け
   * - ``exact``
     - 上記以外（``index.knn`` または ANN メソッド設定のいずれかを欠くインデックス。インデックス
       状態の判定に失敗した場合を含む）
     - 全ベクトルとの厳密なコサイン類似度計算。小〜中規模向け

|Fess| 15.11 で新規作成される ``fess.search`` インデックスは、``rank.fusion.mode`` の
値にかかわらず常に ``index.knn`` と ANN メソッド設定を持つため、通常は常に ``ann`` モードが
使われます。``exact`` モードは、この仕組みが導入される前に作成された古いインデックスに対する
フォールバックです。既存インデックスに後から k-NN 設定を追加することはできないため、
``exact`` モードのインデックスを ``ann`` モードへ切り替えるには、インデックスの再作成が必要です
（:ref:`semantic-search-migration` を参照）。なお、この判定結果は 60 秒間キャッシュされるため、
インデックスを再作成した直後は反映まで最大 60 秒かかります。

スコアの足切り
--------------

``content_chunker.search.min_score`` にコサイン類似度（0〜1）を設定すると、最も類似度の高い
チャンクでもその値に達しないドキュメントが、セマンティック検索結果から除外されます
（ドキュメントのスコアは最良チャンクのスコアになるため、足切りはドキュメント単位で働きます）。
語彙が一致しないクエリでヒット件数が増えすぎる場合の調整に使用します::

    content_chunker.search.min_score=0.4

設定値は ``exact`` / ``ann`` のどちらのモードでもコサイン類似度として解釈されます
（内部でモードごとのスコアスケールへ変換されます）。

.. note::

   この足切りが適用されるのは、``content_chunker.search.knn.space_type`` が
   ``cosinesimil``\ （デフォルト）の場合のみです。``innerproduct`` / ``l2`` を指定した ``ann``
   モードのインデックスでは、コサイン類似度を定義できないため、足切りはスキップされ、
   該当する検索ごとに警告ログが出力されます。

制限事項
--------

- クエリに含まれるフィールド指定の条件（``label:``\ 、``site:``\ 、``filetype:``\ 、
  ``timestamp`` / ``last_modified`` の範囲指定など）は、埋め込みの対象から切り離され、ベクトル
  検索にフィルタとして適用されます。判定はクエリの組み立て **後** の文字列に対して行われるため、
  ラベルの指定、ファセットによる絞り込み、詳細検索のファイル種別・サイト・日時の指定など、内部的
  にこうした条件が付加される操作（``ex_q`` や ``fields.*`` パラメーターによるものを含む）でも
  セマンティック検索は実行され、キーワード検索と同じ条件で絞り込まれます。
- 次のクエリでは **セマンティック検索はスキップ** され、キーワード検索のみが実行されます。

  - ソート条件の指定（``sort:`` 疑似フィールド、または ``sort`` パラメーター。後者も内部的に
    ``sort:...`` として付加されます）
  - フィールドを指定しない語に対するフレーズ（``"..."``）や範囲指定（詳細検索のフレーズ指定も
    含みます）、および ``?`` や ``*`` だけからなる語（``miso soup ?`` の単独の ``?`` など）。
    ワイルドカード（``*`` ``?``）、前方一致、あいまい検索（``~``）でも、文字や数字を含む語は
    スキップされず、入力された文字のまま埋め込まれます。そのため「〜とは?」のように半角疑問符で
    終わる自然文でもセマンティック検索は実行されます。
  - 語の除外（``-語``\ 、``NOT 語``\ 。詳細検索の除外語を含む）や語のブースト（``語^2``）
  - 語と条件を ``OR`` で結んだクエリなど、条件をフィルタとして切り離せないクエリ
  - ``allintitle:`` / ``allinurl:``
  - 条件だけで、埋め込みの対象となる語を含まないクエリ
  - 構文解析できないクエリ

- 位置情報検索（ジオフィルタ）や類似ドキュメント検索と併用した場合もスキップされます。
- 深いページの扱いは、融合を行う場所によって異なります。

  - |Fess| 側で融合する場合（ ``rank.fusion.mode=legacy`` 、または検索エンジンが融合できない検索）は、
    境界は ``rank.fusion.window_size``\ （デフォルト ``200``）で決まり、既定では検索結果の 101 件目以降が
    キーワード検索のみの結果になります。
  - 検索エンジン側で融合する場合（ ``hybrid`` または ``fusion`` ）は、すべてのページが融合されますが、
    ページングは ``rank.fusion.pagination_depth``\ （デフォルト ``1000`` 、 ``fusion`` モードでは
    最大 1023）件で打ち切られ、それより後のページは要求できません。

  詳細は :doc:`rank-fusion` を参照してください。
- 埋め込みプロバイダに接続できない場合や検索エラーが発生した場合は、自動的にキーワード検索のみの
  結果になります（検索自体がエラーになることはありません）。このとき検索結果は部分的な結果として
  扱われ、検索APIの応答の ``partial`` が ``true`` になります（:doc:`rank-fusion` を参照）。
- ロール・仮想ホストによるアクセス制御は、セマンティック検索結果にも適用されます。

AI検索モードとの連携
====================

AI検索モード（:doc:`rag-chat`、``rag.chat.enabled=true``）が有効な場合、
``content_chunk_status`` が ``done`` のドキュメントについては、回答生成時に各チャンクとの
類似度を計算し、最も関連する上位 ``content_chunker.chat.top_k`` 件（デフォルト: ``3``）の
チャンクのみをLLMのコンテキストとして使用します。

このとき埋め込みの対象になるのは、利用者の発話そのものではなく、**意図判定フェーズでLLMが生成
した検索クエリ** です（再検索が発生した場合は再生成後のクエリになります）。ドキュメントの要約を
求めた場合のように検索クエリが生成されない場合は、チャンク選択は行われません。

これにより、長いドキュメントでも関連部分だけがLLMに渡され、回答精度の向上とトークン使用量の
削減が期待できます。``content_chunk_status`` が ``chunked``\ （チャンクはあるがベクトルがない
状態）のドキュメントでは、類似度計算の代わりにキーワード（ハイライト）一致によるチャンク選択が
行われます。``skipped`` / ``fail`` および未処理のドキュメントは、従来どおり本文（または
ハイライト抜粋）が使用されます。

この動作は ``rank.fusion.mode`` とは独立していますが、``content_chunker.enabled``
が有効である必要があります。なお、選択されたチャンクを連結したテキストも
``rag.chat.content.fulltext.max.length``\ （デフォルト ``3000``）で切り詰められるため、
``content_chunker.chat.top_k`` や ``content_chunker.length.chunk_size`` を大きくしても、
LLMに渡る文字数はこの上限を超えません。

.. _semantic-search-migration:

15.7 以前からアップグレードする場合の移行
=========================================

15.7 以前から |Fess| をアップグレードする場合、現在の利用状況に応じて以下の
4 パターンのいずれかに該当します。該当するパターンの手順に従ってください。

新規インストールの場合
----------------------

追加の作業は不要です。ベクトル検索を使う場合は、|Fess| を初めて起動する前に、本ページの
「設定リファレンス」に従って ``system.properties`` を設定しておくだけで、最初の
インデックス作成時に正しいマッピングが自動的に適用されます（具体的な手順は
「セットアップ手順」を参照してください）。

.. note::

   既に一度でも |Fess| を起動したことがある（インデックスが作成済みの）場合は、
   このパターンではなく次の「既存ユーザー」のいずれかに従ってください。

既存ユーザーで、ベクトル検索を利用しない場合
--------------------------------------------

作業は不要です。デフォルトで ``content_chunker.enabled`` は ``false`` 、 ``rank.fusion.mode`` は
``keyword`` のため、アップグレード後も検索結果や既存インデックスの
挙動は変わりません。新設のスケジューラジョブ **Content Chunk Vector Indexer** は起動時に
自動登録されますが、デフォルトで無効なため実行されず、セマンティックサーチャーも
Rank Fusion に登録されません（このジョブは起動のたびに登録されるため、管理画面から削除しても
次回起動時に無効状態で再作成されます）。

.. note::

   ベクトル検索を利用しない場合でも、|Fess| 15.8 以降でインデックスを **新規作成**\ （再インデ
   クシングを含む）すると、``content_chunk_vector``\ （``knn_vector`` 型）を含むマッピングと
   ``index.knn: true`` が適用されます。OpenSearch に k-NN プラグインが入っていない構成では、
   その時点でインデックスの作成に失敗します。詳細は本ページの「前提条件」を参照してください。

既存ユーザーで、ベクトル検索を利用したい場合
--------------------------------------------

稼働中のインデックスには新しいマッピングが自動的には反映されないため、以下の手順が
必要です。

1. 本ページの「設定リファレンス」に従い、``system.properties`` に設定を投入します
   （opensearch プロバイダを使う場合の具体的な手順は「セットアップ手順」を参照）。
2. |Fess| を再起動します。
3. 管理画面 > システム情報 > メンテナンス の「再インデクシング」を、「エイリアスの更新」を
   有効にした状態で実行します。処理はバックグラウンドで非同期に進み、完了通知は表示されません。
   ``_cat/indices`` はインデックスの存在を示すだけでエイリアスの向き先は分からないため、次の
   手順に進む前に ``_cat/aliases`` で ``fess.search``/``fess.update`` が新しいインデックスを
   指していることを確認してください（|Fess| のログは失敗時のみ警告を出すため、静かなことは
   成功の証拠にはなりません）。旧インデックスは自動削除されないため、不要になったら手動で
   削除してください（新旧両方のインデックスが存在する間、ディスク使用量はおおむね通常の
   2倍になります）。
4. 上記のエイリアス切り替えの完了を確認した後、管理画面 > システム > スケジューラ で
   Content Chunk Vector Indexer ジョブを有効化し、実行します（クロールのやり直しは不要です。
   ジョブは既存インデックスの ``_source`` から ``content`` を読み出してチャンク化・埋め込みを
   行います）。

.. note::

   手順1で ``rank.fusion.mode=hybrid`` まで投入すると、手順2の再起動から手順4の完了までの間、
   検索のたびにクエリの埋め込みだけが実行され、結果には反映されない状態になります。
   ``openai`` / ``gemini`` / ``bedrock`` など従量課金のプロバイダを使用する場合は、
   ``rank.fusion.mode=hybrid`` の投入と再起動を手順4の完了後に行ってください。

fess-webapp-semantic-search プラグインを利用していた場合
--------------------------------------------------------

|Fess| 15.7 以前でセマンティック検索を提供していた ``fess-webapp-semantic-search``
プラグインは、15.8 でコアに統合されたため **不要になりました（非推奨）**。上記
「既存ユーザーで、ベクトル検索を利用したい場合」の手順に加えて、以下の対応も
必要です。

1. **プラグインの削除**: ``app/WEB-INF/plugin/`` から ``fess-webapp-semantic-search-*.jar`` を
   削除します（Docker の場合は ``FESS_PLUGINS`` から除外します）。

2. **旧設定の削除**: 起動オプションから ``-Dfess.semantic_search.*`` の設定をすべて削除します。
   また、旧プラグイン用に ``-Drank.fusion.searchers=default,semantic`` を指定していた場合は
   削除します。指定したままだと、新しいセマンティックサーチャー（``semantic_chunk``）が
   Rank Fusion から除外され、起動時に警告ログが出力されます。

3. **旧 ingest pipeline のデタッチ**: 旧プラグインは、``-Dfess.semantic_search.pipeline`` を
   設定していた場合、インデックスの作成時に ``default_pipeline``\ （ニューラル検索用の ingest
   pipeline）をインデックス設定へ埋め込みます。**プラグインを削除しても pipeline はインデックス
   側に残り、動作し続ける** ため、「既存ユーザーで、ベクトル検索を利用したい場合」の再インデク
   シングを行う **前に** 解除してください。再インデクシング後の新しいインデックスにはこの設定が
   付かないため、後から実行しても意味がありません。``_cat/aliases`` で ``fess.search`` が指す
   ``fess.<timestamp>`` を確認し、エイリアスではなく実体のインデックス名を指定します::

       curl -XPUT "http://localhost:9200/fess.<timestamp>/_settings" \
            -H "Content-Type: application/json" -d '
       {"index": {"default_pipeline": "_none"}}'

   インデックス設定を解除しても、ingest pipeline 自体は検索エンジン側に残ります。今後使用しない
   場合は削除してください::

       curl -XDELETE "http://localhost:9200/_ingest/pipeline/<pipeline名>"

4. **新設定の追加**: 本ページの設定リファレンスに従い、``content_chunker.*`` の設定を
   ``system.properties`` に行います。ML Commons のモデルを引き続き使用する場合は
   ``content_chunker.embedding.name=opensearch`` を指定し、既存の ``model_id`` を
   ``content_chunker.embedding.opensearch.model.id`` に設定します。

5. **インデックスの再作成とジョブ実行**: 旧プラグインが格納していたベクトルフィールド
   （既定の構成では ``content_vector``）と、新しいコア機能が使う ``content_chunk_vector``
   フィールドは別物のため、旧ベクトルを新機能で利用することはできません。一方で、再インデク
   シングは ``_source`` をそのままコピーするため、旧ベクトルは新しいインデックスにも複製され、
   動的マッピングでディスクを消費し続けます。再インデクシングの **前に** 除去しておくことを
   推奨します（フィールド名を変更していた場合は読み替えてください）::

       curl -XPOST "http://localhost:9200/fess.search/_update_by_query" \
            -H "Content-Type: application/json" -d '
       {
         "query": {"exists": {"field": "content_vector"}},
         "script": {"source": "ctx._source.remove(\"content_vector\")"}
       }'

   その後、管理画面 > システム情報 > メンテナンス で「再インデクシング」を実行し、
   Content Chunk Vector Indexer ジョブを有効化・実行してベクトルを生成し直してください。

注意事項
========

埋め込みモデル（次元数）の変更
------------------------------

埋め込みモデルを次元数の異なるモデルへ変更する場合は、以下の順序で行います。

1. 既存の古いベクトルを削除します。次元数の異なる古いベクトルが残ったまま再インデクシングすると、
   新しいマッピングがそれらを受け付けられないためコピーは失敗し、新インデックスは不完全な状態に
   なります。この場合、|Fess| は ``fess.log`` に ``Failed to reindex`` の警告を出力し、エイリアスを
   切り替えないため、検索は旧インデックスを使い続けます。管理画面にはエラーが表示されません::

       curl -XPOST "http://localhost:9200/fess.search/_update_by_query" \
            -H "Content-Type: application/json" -d '
       {
         "query": {"exists": {"field": "content_chunk_status"}},
         "script": {"source": "ctx._source.remove(\"content_chunk_vector\"); ctx._source.remove(\"content_chunk_status\")"}
       }'

   .. note::

      対象には ``fess.update``\ （再インデクシングの読み出し元となる更新用エイリアス）を指定して
      も構いません。また、この操作では ``content`` フィールドはチャンクの配列のまま残ります。
      次回のジョブ実行時に連結し直して再分割されるため、``content_chunker.length.overlap`` に
      0 以外を設定している場合は、重複部分が二重に含まれた状態で再分割されます。気になる場合は
      該当ドキュメントを再クロールしてください。

2. ``content_chunker.embedding.dimension`` と各プロバイダのモデル設定を変更します。
3. 「セットアップ手順」の「3. インデックスの再作成（既存の環境で有効化する場合）」に従って
   インデックスを再作成し、インデクサジョブを再実行します。

同じ次元数の別モデルへの変更
----------------------------

``content_chunker.embedding.opensearch.model.id`` など埋め込みモデルの設定を、次元数が同じ別の
モデルに変更しても、|Fess| はエラーも警告も出さずに受け付けます。検査されるのは次元数だけで、
ベクトルを作成したモデルはインデックスに記録されないためです。この状態では、保存済みのベクトルは
旧モデル、検索時のクエリベクトルは新モデルで作られ、両者は別のベクトル空間にあるため、検索結果の
関連性が崩れます。また、コサイン類似度の値の分布はモデルごとに異なるため、旧モデルに合わせて調整した
``content_chunker.search.min_score`` が新モデルでは厳しすぎて、ほとんどの結果が足切りされることが
あります。

モデルを切り替えるときは、新しいモデルを設定したうえで、上記「埋め込みモデル（次元数）の変更」の
手順1と同じ ``_update_by_query`` で ``content_chunk_vector`` と ``content_chunk_status`` を削除し、
インデクサジョブを再実行してすべてのドキュメントのベクトルを作り直してください（次元数が同じなので
インデックスの再作成は不要です）。``content_chunker.search.min_score`` を設定している場合は、
新しいモデルで見直してください。

次元数を設定せずにインデックスを作成した場合
--------------------------------------------

``content_chunker.embedding.dimension`` が未設定のまま ``fess.search`` インデックスを作成すると、
``content_chunk_vector`` のマッピングは警告なしで ``768`` 次元になり、作成後は変更できません。
この状態でインデクサジョブを実行すると、埋め込み処理の実行時には次元数を読み取れずエラーに
なるため、ドキュメントは ``fail`` になります。

- 使用するモデルの次元数が ``768`` の場合は、``content_chunker.embedding.dimension=768`` を設定
  します。マッピングと一致するため、インデックスの再作成は不要です。
- ``768`` 以外の場合は、正しい次元数を設定します。マッピング（``768``）と設定値が食い違っている
  間、インデクサジョブは ERROR ログを出力して実行をスキップします。上記「埋め込みモデル
  （次元数）の変更」の手順3と同じ方法でインデックスを再作成してください。

どちらの場合も、すでに ``fail`` になったドキュメントは自動では再処理されません。インデックスを
再作成する場合は、「埋め込みモデル（次元数）の変更」の手順1の ``_update_by_query`` が
``content_chunk_status`` も削除します。再作成しない場合は、``content_chunker.job.retry_failed`` を
一時的に ``true`` にしてジョブを再実行してください。

ディスク使用量
--------------

チャンクベクトルは検索用のインデックス構造に加えて ``_source`` にも保持されるため、
ドキュメントあたり「チャンク数 × 次元数」に比例したディスク容量を追加で消費します。
容量が問題になる場合は ``content_chunker.length.chunk_size`` や
``content_chunker.max_chunks_per_document`` で調整してください。

chunk-only モード
-----------------

``content_chunker.embedding.name=none`` を設定すると、埋め込みベクトルを生成せずに
チャンク分割のみを行います（``content_chunk_status`` は ``chunked``）。
埋め込みプロバイダの準備前にチャンク分割だけを先行して実行しておき、後からプロバイダを設定して
ジョブを再実行すると、格納済みのチャンクに対してベクトルだけが追加生成されます
（再分割は行われません）。

大規模コーパスでのメモリ設定
----------------------------

インデクサジョブの子JVMは、``fess_config.properties`` の ``jvm.chunk.options``
（デフォルトは ``-Xms128m -Xmx1g`` を含む JVM オプション）で起動されます。
``content_chunker.job.max_documents_per_run`` の既定値が無制限のため、1回の実行で保留中の
全ドキュメントIDをメモリ上に保持します。ドキュメントIDは SHA-512 ダイジェスト（128文字）で、
1件あたりおおむね 200 バイトをヒープに保持します。チャンク処理自体にも 200〜250MB 程度を使う
ため、**100〜200万件を超えるコーパス** では ``jvm.chunk.options`` の ``-Xmx`` を引き上げるか、
``content_chunker.job.max_documents_per_run`` に有限値を設定して分割実行してください。
``jvm.chunk.options`` は ``app/WEB-INF/classes/fess_config.properties``\ （RPM/DEB 版は
``/etc/fess/fess_config.properties``）で上書きします（JVMオプションの考え方は
:doc:`setup-memory` を参照してください）。

同じく既定値が無制限になったことで、``openai`` 、 ``gemini`` 、 ``bedrock`` など従量課金制の埋め込みプロバイダを
使用している場合はコスト面の影響もあります。初回のインデクサジョブ実行で既存コーパス全体の
埋め込みが一度に生成され、その分の利用料金も一度に発生します。費用を複数回の実行に分散させたい
場合は、``content_chunker.job.max_documents_per_run`` に有限の値を設定してください。

参考情報
========

- :doc:`rank-fusion` - Rank Fusion（ハイブリッド検索）の設定
- :doc:`rag-chat` - AI検索モード機能の設定
- :doc:`llm-overview` - LLM統合の概要
- :doc:`llm-ollama` - Ollamaの設定
- :doc:`setup-memory` - JVMメモリ設定
- :doc:`../install/upgrade` - アップグレード手順
