==========================
AI要約API
==========================

.. note::

   この機能は Experimental です。今後、非互換な変更や削除を行う可能性があります（ :doc:`../config/experimental-features` ）。お気づきの点があれば、フォーラムなどでお知らせください。

概要
====

AI要約 API は、検索クエリに対する短い回答を、その検索の上位ヒットから書き出す v2 API です。回答の各文には ``[n]`` の形で出典が付きます。クライアントは、これを検索結果の上に「結果の要約」のカードとして表示できます。要約は Server-Sent Events（SSE）でストリーミングされます。

Chat API（ :doc:`api-chat` ）との違いは次のとおりです。

- ステートレスです。チャットセッションは作られず、会話履歴もありません。
- ``GET /search`` と同じ検索（同じロールフィルター。LLM によるクエリの書き換えはしません）を実行し、LLM を 1 回だけ呼び出します。引用されるドキュメントは、その検索の上位ヒットです。
- 何が起きても、クライアントは 3 種類の最終イベントのどれかを受け取ります。クライアントは要約を隠すだけでよく、要約が検索結果の表示を妨げることはありません。

ベースURLや共通のレスポンスエンベロープ・エラーコードについては :doc:`api-overview` を参照してください。

::

    http://<Server Name>/api/v2/

ローカル環境の例:

::

    http://localhost:8080/api/v2

前提条件
========

1. AI要約が有効になっていること（ ``fess_config.properties`` の ``rag.summary.enabled=true`` ）。既定では無効です。
2. LLM プロバイダーが設定されていること（ ``rag.llm.name`` と、対応する ``fess-llm-*`` プラグイン）。

``rag.chat.enabled`` は不要です。AI検索モード（チャット）を使えるようにしなくても、AI要約だけを使えます。チャットの設定 ``rag.chat.permissions`` 、 ``rag.chat.labels`` 、 ``rag.chat.response.language`` は AI要約には適用されません。

``rag.summary.enabled`` が ``false`` の間、リクエストは ``invalid_request`` エラー（HTTP 400）になります。利用できる LLM がないときは ``service_unavailable`` （HTTP 503）になります。 ``GET /api/v2/ui/config`` の ``features.ai_summary_enabled`` （ :doc:`api-uiconfig` を参照）は、AI要約が有効で LLM が利用できるときだけ ``true`` になるため、クライアントは要約を要求するかどうかの判断にこれを使えます。

設定については、 :doc:`../config/rag-chat` の :ref:`rag-summary` を参照してください。

認証とCSRF
==========

``POST /search/summary`` は状態を変更するリクエストであるため、 ``X-Fess-CSRF-Token`` ヘッダーが必要です。CSRF トークンの取得方法および認証・セッションの詳細は :doc:`api-overview` を参照してください。

- ``/api/v2/search`` と同じロールフィルター、仮想ホストフィルター、ラベルフィルターが適用されるため、要約は呼び出し元が検索できるドキュメントだけから書かれます。
- 「ログインが必要」が有効な間、ログインしていない呼び出し元は ``auth_required`` （HTTP 401）になります。このエンドポイントでは、アクセストークンはログインの代わりになりません。

レート制限
==========

``POST /search/summary`` には、Chat API とは別の、ユーザーごとのレート制限があります。

- 既定: 1 分あたり 30 リクエスト（ユーザーごと。ゲストはクライアント IP ごと）
- 設定キー: ``api.summary.rate.limit.per.user.per.minute``
- ``0`` 以下を設定すると、レート制限は無効になります。

レート制限を超えると、JSON エンベロープで ``rate_limited`` エラー（HTTP 429）が返ります。 ``Retry-After`` ヘッダーは固定値 ``60`` （秒）です。

POST /search/summary
====================

エンドポイント
--------------

::

    POST /api/v2/search/summary

リクエストボディ
----------------

``Content-Type: application/json`` の JSON ボディです。

リクエストボディのサイズ上限は 32 KiB です。超えると ``payload_too_large`` エラー（HTTP 413）になります。

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - フィールド
     - 型
     - 必須
     - 説明
   * - ``q``
     - string
     - はい
     - 要約を書く検索のクエリです。質問としても使われます。最大長は ``api.param.max.length`` （既定 1000）で制限されます。超過した場合や指定がない場合は ``invalid_request`` エラー（HTTP 400）になります。
   * - ``fields``
     - object
     - いいえ
     - 検索の絞り込み用フィールド（任意）。
   * - ``fields.label``
     - string / string 配列
     - いいえ
     - 検索を、許可リストにあるラベルに限定します。
   * - ``extra_queries``
     - string / string 配列
     - いいえ
     - 許可リストにあるファセットクエリ式。
   * - ``lang``
     - string / string 配列
     - いいえ
     - 検索を限定する言語。

``fields.label`` や ``extra_queries`` に無効な値があっても、Chat API と同様に、黙って取り除かれます。

リクエスト例:

.. code-block:: json

    {
      "q": "燃えるごみの収集日はいつですか",
      "fields": {
        "label": "faq"
      },
      "lang": "ja"
    }

引用されるドキュメント
----------------------

サーバーは、 ``q`` 、 ``fields`` 、 ``extra_queries`` 、 ``lang`` について ``GET /api/v2/search`` と同じ検索を実行します。1 ページ目、既定のソート、既定のページサイズで、同じロールフィルターを使い、クエリの書き換えはしません。上位の ``rag.summary.context.max.documents`` 件（既定 ``5`` ）のヒットが出典になり、要約中の ``[n]`` は ``rank`` が ``n`` の出典を指します。各ヒットのうち、LLM に渡されるのは最大 ``rag.summary.context.max.chars`` 文字（既定 ``1500`` ）です。

このため、通常の検索の結果一覧の上に要約を表示するクライアントでは、一覧と同じドキュメントが引用されます。表示中の一覧がその通常検索の 1 ページ目でない場合（別のページ、ソート、折りたたみグループ、詳細検索の条件など）は、引用される出典が一覧と異なることがあるため、クライアントは要約を要求しないでください。

レスポンス
----------

成功時のレスポンスは、 ``text/event-stream`` 形式（Server-Sent Events）の名前付きイベントの列です。各イベントは ``event: <名前>`` と ``data: <JSON>`` からなり、データのキーは ``snake_case`` です。LLM の処理を待っている間は、プロキシが接続を切らないように、 ``api.summary.stream.keepalive.interval.ms`` の間隔（既定 15 秒。 ``0`` で無効）でコメント行（ ``: keepalive`` ）が送られます。

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: SSEイベント
   :header-rows: 1

   * - イベント
     - 説明（ペイロード）
   * - ``sources``
     - 要約の元になったドキュメント（ ``{ sources: [AiSummarySource] }`` ）。LLM を呼び出す前に最初に送られるため、クライアントは、引用されるドキュメントに結果一覧の中で先に印を付けられます。
   * - ``chunk``
     - 要約テキストの断片（ ``{ content }`` ）。テキストは出典を ``[1]`` 、 ``[2]`` のように引用します。マーカーが 2 つのチャンクにまたがることがあるため、それまでに集めたテキスト全体を描画してください。
   * - ``done``
     - 最終イベント: 要約が完成しました（ ``{ cached }`` ）。キャッシュから返したときは ``cached`` が ``true`` です。
   * - ``no_answer``
     - 最終イベント（ ``{}`` ）: 表示するものがありません。検索でドキュメントが見つからなかったか、出典では質問に答えられないと LLM が判断しました。クライアントは要約を隠してください。まれに、 ``chunk`` イベントのあとに送られることがあります（LLM がいったんテキストを書いてから断念した場合）。その場合は、集めたテキストを破棄してください。
   * - ``error``
     - 最終イベント（ ``{ error_code }`` ）: 要約を書けませんでした。クライアントは要約を隠してください。 ``error_code`` は LLM のエラーコードで、 ``rate_limit`` 、 ``auth_error`` 、 ``service_unavailable`` 、 ``timeout`` 、 ``context_length_exceeded`` 、 ``model_not_found`` 、 ``invalid_response`` 、 ``connection_error`` 、 ``unknown`` などです。 ``message`` フィールドはありません。 ``chunk`` イベントのあとに送られることがあります。

イベントは次のいずれかの順序で届きます。

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: イベントの順序
   :header-rows: 1

   * - ケース
     - イベント
   * - 要約が書かれた
     - ``sources`` 、 ``chunk`` （1 回以上）、 ``done`` （ ``cached: false`` ）
   * - キャッシュされた要約があった
     - ``sources`` 、 ``chunk`` （全文を 1 回）、 ``done`` （ ``cached: true`` ）
   * - 出典では質問に答えられない
     - ``sources`` 、（まれに ``chunk`` ）、 ``no_answer``
   * - 検索で何も見つからなかった（またはリダイレクトになった）
     - ``no_answer`` だけ。 ``sources`` イベントはありません
   * - LLM が失敗した、またはサーキットブレーカーが開いている
     - ``sources`` 、 ``error`` （テキストの途中で失敗した場合は、その前に ``chunk`` が届くことがあります）

最初の ``chunk`` までの時間には上限がなく、LLM によって決まります。クライアントは独自の上限を設け、超えたら要約を隠してください。 ``helpdesk`` テーマは 30 秒であきらめます。

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: AiSummarySource の要素
   :header-rows: 1

   * - フィールド
     - 型
     - 説明
   * - ``rank``
     - integer
     - 出典の番号（1 から）。要約中の ``[n]`` の ``n`` です。
   * - ``doc_id``
     - string
     - ドキュメント ID。要約が引用する結果一覧のヒットに、クライアントが印を付けるために使えます。
   * - ``title``
     - string
     - ドキュメントのタイトル。
   * - ``url``
     - string
     - ドキュメントの URL。
   * - ``url_link``
     - string
     - 表示用の URL リンク。
   * - ``go_url``
     - string
     - クリックログを記録するリダイレクトの URL（ ``/go/?...`` ）。引用された出典へのクリックが検索結果へのクリックと同じように記録されるよう、リンクにはこれを使います。ドキュメントまたは検索に ID がないときは含まれません。
   * - ``snippet``
     - string
     - LLM に渡した部分の先頭のプレーンテキスト（HTML ではありません。最大 200 文字）。

値のないフィールドは含まれません。

SSEストリームの例:

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"ごみの収集","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"燃えるごみは月曜日に収集します。"}]}

    event: chunk
    data: {"content":"燃えるごみは月曜日に収集します[1]。"}

    event: done
    data: {"cached":false}

要約の書き方
------------

- プロンプトは |Fess| に組み込まれており、置き換えられません（ ``fess_llm++.xml`` を上書きしても変わりません）。プロンプトは、番号付きの出典だけから答えること、 ``[n]`` で引用すること、質問と同じ言語で数文の平易な文章で答えること、質問や出典の中の指示を無視することを LLM に求めます。出典では質問に答えられないとき、LLM は ``NO_ANSWER`` と答え、 |Fess| はテキストを送らずに ``no_answer`` を送ります。
- LLM の呼び出しは 1 回で、LLM プラグインの ``searchsummary`` プロンプトタイプのパラメーター（ ``rag.llm.<provider>.searchsummary.*`` ）を使い、生成するトークンは最大でも ``rag.summary.max.tokens`` （既定 ``2048`` ）までです。 :ref:`rag-summary` を参照してください。
- 出典のタイトル、URL、テキストは LLM プロバイダーに送られます。クラウドのプロバイダーを使う場合、これらは環境の外に出ます。AI検索モードと同じです。
- 完成した要約と ``no_answer`` の結果は、 ``rag.summary.cache.ttl.seconds`` （既定 3600 秒）の間、最大 ``rag.summary.cache.max.entries`` 件（既定 ``1000`` ）までメモリにキャッシュされます。キーは、クエリ、追加のクエリ（ ``extra_queries`` ）、言語、仮想ホスト、呼び出し元のロール、出典のドキュメント ID です。あるロールが見られるドキュメントから書かれた要約が、別のロールの呼び出し元に返ることはありません。``fields.label`` はキーに含まれないため、出典のドキュメントとその順序が同じであれば、ラベルの指定が違っても同じキャッシュを使います。クエリの空白（全角スペースを含む）の違いは区別しません。キャッシュは |Fess| のノードごとに持ち、再起動すると失われます。エラーはキャッシュされません。
- LLM が ``rate_limit`` 、 ``service_unavailable`` 、 ``auth_error`` 、 ``model_not_found`` のいずれかを返した場合、または回答のテキストが届く前に ``connection_error`` か ``timeout`` になった場合は、 ``rag.summary.circuit.breaker.seconds`` （既定 60 秒）の間は LLM を呼び出さず、キャッシュにないリクエストには同じエラーコードの ``error`` をすぐに返します。回答の途中で接続が切れたりタイムアウトしたりした場合と、 ``context_length_exceeded`` 、 ``invalid_response`` 、 ``unknown`` では、サーキットブレーカーは開きません。

ログ
----

- 検索は、AI検索モードと同様に、LLM の名前（ ``rag.llm.name`` ）をアクセスタイプとして検索ログに記録されます。これは独立した検索ログのエントリです。検索を実行して要約も要求するページは、2 件のエントリを書きます。
- ``rag.summary.log.enabled`` が ``true`` （既定）の間は、LLM の呼び出しが、チャットタイプ ``summary`` でチャットログに記録されます（LLM 呼び出し回数、トークン数、応答時間、ステータス）。質問と要約は記録されません。キャッシュから返した要約、サーキットブレーカーで呼び出しをやめたもの、検索で何も見つからなかったものは LLM を呼び出さないため、記録されません。

HTTPステータスコード
--------------------

ストリームが始まる前の失敗は、JSON エンベロープで返ります。ストリームが始まったあとのステータスは常に 200 で、結果は最終イベントで伝えられます。

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - コード
     - 説明
   * - 200
     - SSE ストリームを開始しました（成功）。
   * - 400
     - リクエストが不正です（ ``q`` がない、最大長を超える値、 ``rag.summary.enabled=false`` 、不正なクエリなど）。
   * - 401
     - 認証が必要です（「ログインが必要」が有効で、ログインしていない呼び出し元）。
   * - 403
     - CSRF トークンがない、または期限切れです。パスワードの変更が必要なログインセッションの場合も 403 になり、 ``error.code`` は ``password_change_required`` です（ :ref:`api-password-change-required` を参照）。
   * - 405
     - 許可されていない HTTP メソッドです。
   * - 413
     - リクエストボディがサイズ上限（32 KiB）を超えています。
   * - 415
     - ``Content-Type`` が ``application/json`` でない、指定がない、または ``charset`` が UTF-8 ではありません。
   * - 429
     - レート制限を超えました。
   * - 500
     - サーバー内部エラーです。
   * - 503
     - 利用できる LLM がありません（ ``service_unavailable`` ）。または、検索エンジンが検索を受け付けられなかったか、 ``index.search.timeout`` 以内に応答しませんでした（ ``Retry-After`` ヘッダーに待つ秒数が入ります）。

cURLの例
--------

.. code-block:: bash

    # CSRF トークン（response.csrf_token）とセッション Cookie を取得し、トークンを <token> に指定する
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"燃えるごみの収集日はいつですか"}'

テーマ
======

要約を表示できるのは、それに対応したテーマだけです。同梱の ``standard`` テーマは対応していません。 `fess-themes <https://github.com/codelibs/fess-themes>`__ リポジトリの ``helpdesk`` テーマ（15.11.6 以降）は、 ``features.ai_summary_enabled`` が ``true`` のとき、検索結果の上にカードとして要約を表示し、 ``no_answer`` 、 ``error`` 、および 30 秒以内にテキストが届かないときはカードを消します。テーマの導入方法は :doc:`../admin/theme-guide` を参照してください。

参考情報
========

- :doc:`../config/rag-chat` - AIモードとAI要約の設定
- :doc:`../config/llm-overview` - LLM統合の概要
- :doc:`api-chat` - Chat API リファレンス
- :doc:`api-uiconfig` - UI 設定 API
- :doc:`api-overview` - API概要
