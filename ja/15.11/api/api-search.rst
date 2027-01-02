========
検索API
========

このドキュメントでは、 |Fess| の v2 検索 API について説明します。
共通のレスポンスエンベロープ・エラーモデル・CSRF については :doc:`api-overview` を参照してください。

ベースURLは ``http://<Server Name>/api/v2/`` です（ローカル環境の例: ``http://localhost:8080/api/v2`` ）。

``q`` パラメーターには、通常の検索画面と同じ検索構文（AND/OR/NOT 検索、フィールド指定、ワイルドカード、あいまい検索など）を利用できます。検索構文の詳細は :doc:`../user/index` を参照してください。

ドキュメントの検索
==================

リクエスト
----------

==================  ====================================================
HTTPメソッド         GET
エンドポイント        ``/api/v2/search``
==================  ====================================================

クエリにマッチするドキュメントを検索し、共通エンベロープで結果を返します。
ペイロード内のフィールド名はすべて ``snake_case`` です。

リクエストパラメーター
----------------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: リクエストパラメーター

   * - ``q``
     - 検索語（URLエンコード）。最大文字数は ``api.param.max.length`` （既定値 1000）で制限されます。超過した場合は ``invalid_request`` エラー（HTTP 400）になります。この制限は検索エンジンの制限とは別のものです。
   * - ``start``
     - 0始まりの開始位置（integer, ``>=0`` , 既定値 ``0`` ）。
   * - ``offset``
     - ``start`` が ``rank.fusion.window_size`` （既定 ``200`` ）以降になるページを要求するときに、前のページのレスポンスの ``offset`` をそのまま送ります（integer, ``>=0`` , 既定値 ``0`` ）。|Fess| 側でランク融合する場合（ ``rank.fusion.mode=legacy`` 、プラグインがサーチャーを追加した ``keyword`` 、または検索エンジンが融合できない検索）は、先頭のページは融合した結果、後のページはキーワードの結果になります。 ``offset`` は、融合した上位の結果のうちキーワード結果の範囲に含まれない件数で、 ``start`` をその分だけ戻して、後のページが融合した結果と隙間も重複もなく続くようにします。検索エンジン側で融合する場合は、すべてのページが融合され、 ``offset`` は ``0`` です。省略すると ``0`` です。
   * - ``num``
     - ページサイズ（integer, ``>=1`` , 既定値 ``10`` ）。 ``<= 0`` は ``invalid_request`` になります。設定された最大値を超える値は無言でクランプされます。クランプされたかどうかは、リクエストの ``num`` とレスポンスの ``page_size`` を比較することで検出できます。
   * - ``sort``
     - ソート（例: ``score`` ）。
   * - ``lang``
     - 検索言語。繰り返し指定可能（配列）。例: ``en`` 。
   * - ``ex_q``
     - 追加のクエリ式。繰り返し指定可能。
   * - ``collapse_group``
     - 折り畳みグループのドキュメントを一覧します。ヒットの ``collapsed_docs_group`` を指定します。このとき検索結果は折り畳まれません。結果を折り畳んでいない間は内容の署名で絞り込みます（CodeLibs のプラグインが必要で、プラグインがない場合は無視されます）。
   * - ``fields.label``
     - ラベル名でフィルターします。繰り返し指定可能。これは汎用的な ``fields.<name>`` ファミリーの最も一般的なケースで、任意の ``fields.<name>`` クエリパラメーターは、ドキュメントフィールド ``<name>`` が指定値に一致する結果に絞り込みます。
   * - ``as.*``
     - 高度な検索条件。任意の ``as.<name>`` （例: ``as.q`` , ``as.filetype`` ）が高度な検索条件ビルダーに渡されます。name ごとに繰り返し指定可能です。
   * - ``track_total_hits``
     - 検索エンジンに転送され、正確なヒット数カウントを制御します（例: ``true`` または整数しきい値）。 ``record_count_relation`` が ``EQUAL_TO`` か ``GREATER_THAN_OR_EQUAL_TO`` かに影響します。 ``false`` は指定できず、 ``invalid_request`` になります。
   * - ``facet.field``
     - ファセットフィールド。繰り返し指定可能（配列）。
   * - ``facet.query``
     - ファセットクエリ。繰り返し指定可能（配列）。
   * - ``facet.size``
     - 返すファセット語の最大数（integer, ``>=1`` ）。 ``facet.field`` または ``facet.query`` と一緒に指定したとき、 ``0`` 以下の値と整数でない値は ``invalid_request`` （HTTP 400）になります。 ``query.facet.fields.size.max`` （既定値 ``1000`` ）を超える値は無言でクランプされます。
   * - ``facet.minDocCount``
     - ファセット語が含まれる最小ドキュメント数（integer）。 ``facet.field`` または ``facet.query`` と一緒に指定したとき、整数でない値は ``invalid_request`` になります。
   * - ``facet.sort``
     - ファセットのソート。
   * - ``facet.missing``
     - 値を持たないドキュメントに対するファセットの扱い。
   * - ``geo.location.point``
     - 地理座標の中心点（例: ``35.0,139.0`` ）。
   * - ``geo.location.distance``
     - 中心点からの距離（例: ``10km`` ）。

表: リクエストパラメーター

レスポンス
----------

成功時（200）は、共通エンベロープの ``response`` 直下に以下のフィールドが返ります。

::

    {
      "response": {
        "status": 0,
        "q": "Fess",
        "query_id": "f8b1c2d3e4a5",
        "exec_time": 0.012,
        "query_time": 8,
        "page_size": 20,
        "page_number": 1,
        "record_count": 42,
        "record_count_relation": "EQUAL_TO",
        "page_count": 3,
        "offset": 0,
        "highlight_params": "&hq=Fess",
        "next_page": true,
        "prev_page": false,
        "start_record_number": 1,
        "end_record_number": 20,
        "page_numbers": ["1", "2", "3"],
        "partial": false,
        "timed_out": false,
        "shard_failed": false,
        "search_query": "title:Fess OR content:Fess",
        "requested_time": 1717142400000,
        "related_query": ["enterprise search"],
        "related_contents": [],
        "data": [
          {
            "doc_id": "a1b2c3d4e5f6",
            "url": "https://example.com/",
            "title": "Example",
            "content_description": "An example document about Fess.",
            "score": 1.2345
          }
        ],
        "facet_field": [
          {
            "name": "label",
            "result": [
              { "value": "news", "count": 12 }
            ]
          }
        ],
        "facet_query": [
          { "value": "filetype:html", "count": 30 }
        ],
        "permission_state": "RESOLVED"
      }
    }

各フィールドについては以下の通りです。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: レスポンスフィールド

   * - ``q``
     - 検索語（nullable）。
   * - ``query_id``
     - クエリの識別子。
   * - ``exec_time``
     - 実行時間（double, 秒）。
   * - ``query_time``
     - 検索エンジンのクエリ時間（int64, ミリ秒）。
   * - ``page_size``
     - ページサイズ。
   * - ``page_number``
     - 現在のページ番号。
   * - ``record_count``
     - ヒット件数（int64）。正確に数えるのは ``query.track.total.hits`` （デフォルト: ``10000`` ）件までで、ヒット数がそれを超える場合は、この値が上限の件数になり、 ``record_count_relation`` は ``GREATER_THAN_OR_EQUAL_TO`` になります。リクエストの ``track_total_hits`` で上限を変更できます。
   * - ``record_count_relation``
     - ``EQUAL_TO`` のときは正確なカウント、 ``GREATER_THAN_OR_EQUAL_TO`` のときは下限のみ判明していることを示します。
   * - ``page_count``
     - 総ページ数。
   * - ``offset``
     - 後のページを要求するときに送るリクエストパラメーター ``offset`` の値（integer, ``>=0`` ）。リクエストの ``offset`` を参照してください。|Fess| が結果を融合していないときは ``0`` です。
   * - ``highlight_params``
     - ハイライト用のクエリパラメーター文字列。
   * - ``next_page``
     - 次ページの有無（bool）。
   * - ``prev_page``
     - 前ページの有無（bool）。
   * - ``start_record_number``
     - このページの開始レコード番号。
   * - ``end_record_number``
     - このページの終了レコード番号。
   * - ``page_numbers``
     - ページャーに表示するページ番号の配列（文字列）。
   * - ``partial``
     - 結果が部分的である可能性があるかどうか（bool）。 ``timed_out`` または ``shard_failed`` が ``true`` のときは常に ``true`` になります。どちらも ``false`` でも、検索を実行できなかった場合や、ハイブリッド検索でセマンティック検索を実行できなかった場合（埋め込みプロバイダに接続できないなど。キーワード検索の結果だけが返ります）などに ``true`` になることがあります。
   * - ``timed_out``
     - 検索時のタイムアウト値 ``query.timeout`` を超えて検索エンジンが結果の収集を打ち切ったか、ハイブリッド検索でセマンティック検索が ``rank.fusion.timeout`` までに応答せず除外されたかどうか（bool）。
   * - ``shard_failed``
     - 1つ以上のシャードで検索が失敗したかどうか（bool）。
   * - ``search_query``
     - 実際に実行された検索クエリ。
   * - ``requested_time``
     - リクエスト時刻（int64, epoch ミリ秒）。
   * - ``related_query``
     - 関連クエリの配列（文字列）。
   * - ``related_contents``
     - 関連コンテンツの配列（文字列）。
   * - ``data``
     - 検索結果の配列。1ドキュメントにつき1要素。 ``QueryFieldConfig#isApiResponseField`` が許可するフィールドのみが含まれ、null や空キーは除外されます。
   * - ``facet_field``
     - ファセットフィールドが要求された場合のみ存在する配列。各要素は ``{name, result:[{value, count}]}`` 。
   * - ``facet_query``
     - ファセットクエリが要求された場合のみ存在する配列。各要素は ``{value, count}`` 。
   * - ``permission_state``
     - 検索したユーザーのグループ・ロールの権限がどこまで解決されているか（ ``RESOLVED`` ・ ``PENDING`` ・ ``FAILED`` ）。 ``PENDING`` （解決中）と ``FAILED`` （失敗、または一部のみ解決）は、ユーザーが本来より少ない権限しか持たず、検索結果に本来見えるはずの文書が含まれない可能性があることを示します。ゲストは ``RESOLVED`` です。

表: レスポンスフィールド

.. note::

   プラグインが検索を別の場所へ振り替えた場合（DuckDuckGo 形式の ``!g`` など）は、検索を実行せず、 ``q`` と ``redirect_url`` だけを含む成功レスポンスが返ります。クライアントは ``redirect_url`` へ遷移してください。

.. note::

   ``partial`` が ``true`` で、 ``record_count`` が ``0`` 、 ``data`` が空の結果は、該当するドキュメントがないことを意味しません。検索エンジンが検索を実行できないとき（停止している、接続できないなど）、 |Fess| はHTTPステータス200でこの形の応答を返します。同梱テーマの検索画面は、これをエラーではなく不完全な検索として表示します。クライアントは、ヒット0件を「検索結果なし」として扱う前に ``partial`` を確認し、検索エンジンが利用できるかどうかは :doc:`api-health` で確認してください。利用できない間は ``/api/v2/health`` が503を返します。検索エンジンが容量不足で検索を拒否した場合、インデックスが閉じられている場合、検索エンジンが ``index.search.timeout`` 以内に検索に応答しなかった場合は、この応答ではなく、下表の503が返ります。

エラーレスポンス
----------------

エラーモデルの詳細は :doc:`api-overview` を参照してください。このエンドポイントが返す HTTP ステータスは以下の通りです。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - リクエストが不正な場合（不正なクエリ、 ``num`` が ``0`` 以下、不正な ``facet.*`` パラメーター、 ``track_total_hits=false`` など）。
   * - 401 Unauthorized
     - 認証が必要な場合（ログイン必須設定が有効で匿名の呼び出し元、または未登録・期限切れのアクセストークンを付けた場合）。
   * - 403 Forbidden
     - パスワードの変更が必要なログインセッションの場合。 ``error.code`` は ``password_change_required`` です（ :ref:`api-password-change-required` を参照）。
   * - 405 Method Not Allowed
     - HTTP メソッドが許可されていない場合。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。
   * - 503 Service Unavailable
     - 検索エンジンが処理能力の不足でこの検索を拒否した場合（検索エンジンが 429 または 503 を返したとき）、または ``index.search.timeout`` （デフォルト: ``3m`` ）以内に応答しなかった場合。 ``error.code`` は ``service_unavailable`` で、待つべき秒数（ ``5`` ）を示す ``Retry-After`` ヘッダーが付きます。クエリに問題はないため、しばらく待って再試行してください。

表: エラーレスポンス

全ドキュメントの取得（スクロール検索・NDJSON）
==============================================

リクエスト
----------

==================  ====================================================
HTTPメソッド         GET
エンドポイント        ``/api/v2/documents/all``
==================  ====================================================

クエリにマッチするすべてのドキュメントを NDJSON （ ``application/x-ndjson`` ）でストリーム配信します。
各行は ``{"data":{...}}`` オブジェクトで、 ``QueryFieldConfig#isApiResponseField`` が許可するフィールドを含みます。ただし、 ``GET /search`` と異なり、検索スコア ``score`` は含まれません。

ストリームの途中で失敗した場合（検索に ``index.search.timeout`` 以内に応答がない場合を含む）は、ステータスは ``200`` のまま、最終行に次の行を出力してフラッシュします。

::

    {"error":{"code":"internal_error","message":"stream error"}}

このため、クライアントは最後の行の最初のキーを確認し、正常完了（ ``data`` ）かサーバー異常（ ``error`` ）かを区別しなければなりません。

クエリは ``q`` 、 ``sort`` 、 ``lang`` 、 ``ex_q`` 、 ``fields.*`` 、 ``as.*`` から組み立てます。 ``num`` は検索エンジンから 1 回に読み出す件数で、ストリーム全体の件数の上限ではありません。結果は折り畳まれず、 ``collapse_group`` 、 ``start`` 、 ``offset`` 、 ``track_total_hits`` 、 ``facet.*`` 、 ``geo.*`` は無視されます。
スクロール検索は、デフォルトでは無効（ ``api.search.scroll=false`` ）です。無効な場合は ``invalid_request`` （400）を返します。有効にするには ``fess_config.properties`` で ``api.search.scroll=true`` を設定します（ :doc:`../config/search-scroll` を参照）。

リクエストパラメーター
----------------------

仕様に明示されているパラメーターは以下の通りです。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: リクエストパラメーター

   * - ``q``
     - 検索語。
   * - ``sort``
     - ソート。
   * - ``num``
     - ページ（スクロールバッチ）のサイズ（integer, ``>=1`` ）。 ``<= 0`` は ``invalid_request`` になります。
   * - ``lang``
     - 検索言語。繰り返し指定可能（配列）。
   * - ``ex_q``
     - 追加のクエリ式。繰り返し指定可能（配列）。
   * - ``fields.label``
     - ラベル名でフィルター。繰り返し指定可能（配列）。汎用的な ``fields.<name>`` ファミリーの一部です（ ``GET /search`` を参照）。

表: リクエストパラメーター

レスポンス
----------

成功時（200）の Content-Type は ``application/x-ndjson`` で、以下のように1行1ドキュメントで返ります。

::

    {"data":{"url":"https://example.com/","title":"Example"}}
    {"data":{"url":"https://example.org/","title":"Example Org"}}

エラーレスポンス
----------------

エラーモデルの詳細は :doc:`api-overview` を参照してください。このエンドポイントが返す HTTP ステータスは以下の通りです。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - 不正なクエリ、 ``num <= 0`` 、または ``api.search.scroll=false`` でスクロール検索が無効な場合。
   * - 401 Unauthorized
     - 認証が必要な場合（ログイン必須設定が有効で匿名の呼び出し元、または未登録・期限切れのアクセストークンを付けた場合）。
   * - 403 Forbidden
     - パスワードの変更が必要なログインセッションの場合。 ``error.code`` は ``password_change_required`` です（ :ref:`api-password-change-required` を参照）。
   * - 405 Method Not Allowed
     - HTTP メソッドが許可されていない場合。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。
   * - 503 Service Unavailable
     - 検索エンジンがリクエストを処理できなかった場合（到達できない、処理能力の不足で拒否された、または最初のドキュメントを送る前に、検索に ``index.search.timeout`` 以内に応答しなかった場合）。 ``error.code`` は ``service_unavailable`` で、待つべき秒数（ ``5`` ）を示す ``Retry-After`` ヘッダーが付きます。リクエストに問題はないため、しばらく待って再試行してください。

表: エラーレスポンス

関連項目
========

- :doc:`../user/search-field`
- :doc:`../user/special-char`
- :doc:`../user/search-wildcard`
- :doc:`api-similar` - 類似ドキュメント API
