========
검색 API
========

이 문서에서는 |Fess| 의 v2 검색 API 에 대해 설명합니다.
공통 응답 엔벨로프·오류 모델·CSRF 에 대해서는 :doc:`api-overview` 를 참조하십시오.

베이스 URL은 ``http://<Server Name>/api/v2/`` 입니다 (로컬 환경 예: ``http://localhost:8080/api/v2`` ).

``q`` 파라미터에는 일반 검색 화면과 동일한 검색 구문(AND/OR/NOT 검색, 필드 지정, 와일드카드, 유사 검색 등)을 사용할 수 있습니다. 검색 구문에 대한 자세한 내용은 :doc:`../user/index` 를 참조하십시오.

문서 검색
=========

요청
----

==================  ====================================================
HTTP 메서드          GET
엔드포인트           ``/api/v2/search``
==================  ====================================================

쿼리에 일치하는 문서를 검색하고 공통 엔벨로프로 결과를 반환합니다.
페이로드 내의 필드 이름은 모두 ``snake_case`` 입니다.

요청 파라미터
-------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 요청 파라미터

   * - ``q``
     - 검색어 (URL 인코딩). 최대 문자 수는 ``api.param.max.length`` (기본값 1000) 로 제한됩니다. 초과한 경우 ``invalid_request`` 오류 (HTTP 400) 가 됩니다. 이 제한은 검색 엔진의 제한과는 별개입니다.
   * - ``start``
     - 시작 위치 (0부터 시작, integer, ``>=0`` , 기본값 ``0`` ).
   * - ``offset``
     - ``start`` 가 ``rank.fusion.window_size`` (기본값 ``200`` ) 이후가 되는 페이지를 요청할 때 이전 페이지 응답의 ``offset`` 을 그대로 보냅니다 (integer, ``>=0`` , 기본값 ``0`` ). |Fess| 측에서 랭크 융합을 하는 경우(``rank.fusion.mode=legacy``, 플러그인이 검색기를 추가한 ``keyword``, 또는 검색 엔진이 융합할 수 없는 검색)에는 앞쪽 페이지는 융합된 결과이고 뒤쪽 페이지는 키워드 결과입니다. ``offset`` 은 융합된 상위 결과 중 키워드 결과의 범위에 포함되지 않는 개수이며, ``start`` 를 그만큼 되돌려 뒤쪽 페이지가 융합된 결과와 빈틈이나 중복 없이 이어지게 합니다. 검색 엔진 측에서 융합하는 경우에는 모든 페이지가 융합되며 ``offset`` 은 ``0`` 입니다. 생략하면 ``0`` 입니다.
   * - ``num``
     - 페이지 크기 (integer, ``>=1`` , 기본값 ``10`` ). ``<= 0`` 은 ``invalid_request`` 가 됩니다. 설정된 최대값을 초과하는 값은 조용히 클램프됩니다. 클램프 여부는 요청의 ``num`` 과 응답의 ``page_size`` 를 비교하여 감지할 수 있습니다.
   * - ``sort``
     - 정렬 (예: ``score`` ).
   * - ``lang``
     - 검색 언어. 반복 지정 가능 (배열). 예: ``en`` .
   * - ``ex_q``
     - 추가 쿼리 식. 반복 지정 가능.
   * - ``collapse_group``
     - 접기 그룹의 문서를 나열합니다. 검색 결과 항목의 ``collapsed_docs_group`` 을 지정합니다. 이때 검색 결과는 접히지 않습니다. 결과를 접지 않는 동안에는 내용 서명으로 좁혀 검색합니다(CodeLibs 플러그인이 필요하며, 플러그인이 없으면 무시됩니다).
   * - ``fields.label``
     - 라벨 이름으로 필터링합니다. 반복 지정 가능. 이는 범용적인 ``fields.<name>`` 패밀리의 가장 일반적인 경우로, 임의의 ``fields.<name>`` 쿼리 파라미터는 문서 필드 ``<name>`` 이 지정값과 일치하는 결과로 좁혀 줍니다.
   * - ``as.*``
     - 고급 검색 조건. 임의의 ``as.<name>`` (예: ``as.q`` , ``as.filetype`` ) 이 고급 검색 조건 빌더에 전달됩니다. name 별로 반복 지정 가능합니다.
   * - ``track_total_hits``
     - 검색 엔진에 전달되어 정확한 히트 수 계산을 제어합니다 (예: ``true`` 또는 정수 임계값). ``record_count_relation`` 이 ``EQUAL_TO`` 인지 ``GREATER_THAN_OR_EQUAL_TO`` 인지에 영향을 줍니다. ``false`` 는 지정할 수 없으며 ``invalid_request`` 가 됩니다.
   * - ``facet.field``
     - 패싯 필드. 반복 지정 가능 (배열).
   * - ``facet.query``
     - 패싯 쿼리. 반복 지정 가능 (배열).
   * - ``facet.size``
     - 반환할 패싯 단어의 최대 수 (integer, ``>=1`` ). ``facet.field`` 또는 ``facet.query`` 와 함께 지정했을 때 ``0`` 이하의 값과 정수가 아닌 값은 ``invalid_request`` (HTTP 400) 가 됩니다. ``query.facet.fields.size.max`` (기본값 ``1000`` ) 를 초과하는 값은 조용히 상한으로 제한됩니다.
   * - ``facet.minDocCount``
     - 패싯 단어가 포함된 최소 문서 수 (integer). ``facet.field`` 또는 ``facet.query`` 와 함께 지정했을 때 정수가 아닌 값은 ``invalid_request`` 가 됩니다.
   * - ``facet.sort``
     - 패싯 정렬.
   * - ``facet.missing``
     - 값이 없는 문서에 대한 패싯 처리 방식.
   * - ``geo.location.point``
     - 지리 좌표 중심점 (예: ``35.0,139.0`` ).
   * - ``geo.location.distance``
     - 중심점으로부터의 거리 (예: ``10km`` ).

표: 요청 파라미터

응답
----

성공 시 (200) 에는 공통 엔벨로프의 ``response`` 바로 아래에 다음 필드가 반환됩니다.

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

각 필드에 대해서는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 응답 필드

   * - ``q``
     - 검색어 (nullable).
   * - ``query_id``
     - 쿼리 식별자.
   * - ``exec_time``
     - 실행 시간 (double, 초).
   * - ``query_time``
     - 검색 엔진의 쿼리 시간 (int64, 밀리초).
   * - ``page_size``
     - 페이지 크기.
   * - ``page_number``
     - 현재 페이지 번호.
   * - ``record_count``
     - 히트 건수 (int64). 정확하게 세는 것은 ``query.track.total.hits`` (기본값: ``10000`` ) 건까지이며, 히트 수가 그보다 많으면 이 값은 상한 건수가 되고 ``record_count_relation`` 은 ``GREATER_THAN_OR_EQUAL_TO`` 가 됩니다. 요청의 ``track_total_hits`` 로 상한을 변경할 수 있습니다.
   * - ``record_count_relation``
     - ``EQUAL_TO`` 일 때는 정확한 카운트, ``GREATER_THAN_OR_EQUAL_TO`` 일 때는 하한만 확인된 것을 나타냅니다.
   * - ``page_count``
     - 총 페이지 수.
   * - ``offset``
     - 이후 페이지를 요청할 때 보내는 요청 파라미터 ``offset`` 의 값 (integer, ``>=0`` ). 요청 파라미터의 ``offset`` 을 참조하십시오. |Fess|\ 가 결과를 융합하지 않는 경우에는 ``0`` 입니다.
   * - ``highlight_params``
     - 하이라이트용 쿼리 파라미터 문자열.
   * - ``next_page``
     - 다음 페이지 존재 여부 (bool).
   * - ``prev_page``
     - 이전 페이지 존재 여부 (bool).
   * - ``start_record_number``
     - 이 페이지의 시작 레코드 번호.
   * - ``end_record_number``
     - 이 페이지의 종료 레코드 번호.
   * - ``page_numbers``
     - 페이지네이션에 표시할 페이지 번호 배열 (문자열).
   * - ``partial``
     - 결과가 부분적일 수 있는지 여부 (bool). ``timed_out`` 또는 ``shard_failed`` 가 ``true`` 이면 항상 ``true`` 입니다. 둘 다 ``false`` 여도 검색을 실행할 수 없었던 경우나, 하이브리드 검색에서 시맨틱 검색을 실행할 수 없었던 경우(임베딩 프로바이더에 연결할 수 없는 경우 등. 키워드 검색 결과만 반환됩니다) 등에는 ``true`` 가 될 수 있습니다.
   * - ``timed_out``
     - 검색 시 타임아웃 값 ``query.timeout`` 을 초과하여 검색 엔진이 결과 수집을 중단했거나, 하이브리드 검색에서 시맨틱 검색이 ``rank.fusion.timeout`` 까지 응답하지 않아 제외되었는지 여부 (bool).
   * - ``shard_failed``
     - 하나 이상의 샤드에서 검색이 실패했는지 여부 (bool).
   * - ``search_query``
     - 실제로 실행된 검색 쿼리.
   * - ``requested_time``
     - 요청 시각 (int64, epoch 밀리초).
   * - ``related_query``
     - 관련 쿼리 배열 (문자열).
   * - ``related_contents``
     - 관련 콘텐츠 배열 (문자열).
   * - ``data``
     - 검색 결과 배열. 1 문서당 1 요소. ``QueryFieldConfig#isApiResponseField`` 가 허용하는 필드만 포함되며, null 이나 빈 키는 제외됩니다.
   * - ``facet_field``
     - 패싯 필드가 요청된 경우에만 존재하는 배열. 각 요소는 ``{name, result:[{value, count}]}`` .
   * - ``facet_query``
     - 패싯 쿼리가 요청된 경우에만 존재하는 배열. 각 요소는 ``{value, count}`` .
   * - ``permission_state``
     - 검색한 사용자의 그룹·역할 권한이 어디까지 확정되었는지 (``RESOLVED``, ``PENDING``, ``FAILED`` 중 하나). ``PENDING`` (확정 중) 과 ``FAILED`` (실패 또는 일부만 확정) 는 사용자가 본래보다 적은 권한만 가지고 있어, 검색 결과에 본래 보여야 할 문서가 빠질 수 있음을 나타냅니다. 게스트는 ``RESOLVED`` 입니다.

표: 응답 필드

.. note::

   플러그인이 검색을 실행하는 대신 다른 곳으로 보내는 경우 (예: DuckDuckGo 형식의 ``!g`` 같은 뱅), 성공 응답에는 ``q`` 와 ``redirect_url`` 만 포함됩니다. 클라이언트는 ``redirect_url`` 로 이동해야 합니다.

.. note::

   ``partial`` 이 ``true`` 이고 ``record_count`` 가 ``0`` 이며 ``data`` 가 비어 있는 결과는 일치하는 문서가 없다는 뜻이 아닙니다. 검색 엔진이 검색을 실행할 수 없을 때(중지되었거나 연결할 수 없는 경우 등) |Fess| 는 HTTP 상태 200으로 이러한 형태의 응답을 반환합니다. 기본 제공 테마의 검색 화면은 이를 오류가 아니라 불완전한 검색으로 표시합니다. 클라이언트가 히트 0건을 "검색 결과 없음"으로 처리하기 전에 ``partial`` 을 확인하고, 검색 엔진을 사용할 수 있는지는 :doc:`api-health` 로 확인하십시오. 사용할 수 없는 동안에는 ``/api/v2/health`` 가 503을 반환합니다. 검색 엔진이 용량 부족으로 검색을 거부했거나, 인덱스가 닫혀 있거나, 검색 엔진이 ``index.search.timeout`` 이내에 검색에 응답하지 않은 경우에는 이 응답이 아니라 아래 표의 503이 반환됩니다.

오류 응답
---------

오류 모델의 자세한 내용은 :doc:`api-overview` 를 참조하십시오. 이 엔드포인트가 반환하는 HTTP 상태는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 요청이 잘못된 경우 (잘못된 쿼리, ``0`` 이하의 ``num``, 잘못된 ``facet.*`` 파라미터, ``track_total_hits=false`` 등).
   * - 401 Unauthorized
     - 인증이 필요한 경우 ("로그인 필요" 설정이 활성화되어 있고 익명 호출자이거나, 등록되지 않았거나 만료된 액세스 토큰이 포함된 요청).
   * - 403 Forbidden
     - 비밀번호를 먼저 변경해야 하는 로그인 세션인 경우. ``error.code`` 는 ``password_change_required`` 입니다( :ref:`api-password-change-required` 을 참조).
   * - 405 Method Not Allowed
     - HTTP 메서드가 허용되지 않는 경우.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.
   * - 503 Service Unavailable
     - 검색 엔진이 처리 능력 부족으로 검색을 거부한 경우 (검색 엔진이 429 또는 503 을 반환했을 때), 또는 ``index.search.timeout`` (기본값: ``3m`` ) 이내에 응답하지 않은 경우. ``error.code`` 는 ``service_unavailable`` 이며, 기다려야 할 초 수 (``5`` ) 를 나타내는 ``Retry-After`` 헤더가 붙습니다. 쿼리 자체에는 문제가 없으므로 잠시 후 다시 시도하십시오.

표: 오류 응답

전체 문서 가져오기 (스크롤 검색·NDJSON)
=======================================

요청
----

==================  ====================================================
HTTP 메서드          GET
엔드포인트           ``/api/v2/documents/all``
==================  ====================================================

쿼리에 일치하는 모든 문서를 NDJSON ( ``application/x-ndjson`` ) 으로 스트리밍 전송합니다.
각 행은 ``{"data":{...}}`` 객체로, ``QueryFieldConfig#isApiResponseField`` 가 허용하는 필드를 포함합니다. ``GET /search`` 와 달리 검색 점수 ``score`` 는 포함되지 않습니다.

스트림 도중에 실패한 경우(검색에 ``index.search.timeout`` 이내에 응답이 없는 경우 포함)에는 상태는 ``200`` 그대로이며, 마지막 행에 다음 행을 출력하고 플러시합니다.

::

    {"error":{"code":"internal_error","message":"stream error"}}

이 때문에 클라이언트는 마지막 행의 첫 번째 키를 확인하여 정상 완료 ( ``data`` ) 인지 서버 이상 ( ``error`` ) 인지 구별해야 합니다.

쿼리는 ``q`` , ``sort`` , ``lang`` , ``ex_q`` , ``fields.*`` , ``as.*`` 로 구성됩니다. ``num`` 은 검색 엔진에서 한 번에 읽어 오는 건수이며, 스트림 전체 건수의 상한이 아닙니다. 결과는 접히지 않으며 ``collapse_group`` , ``start`` , ``offset`` , ``track_total_hits`` , ``facet.*`` , ``geo.*`` 는 무시됩니다.
스크롤 검색은 기본적으로 비활성화되어 있습니다(``api.search.scroll=false`` ). 비활성화된 경우에는 ``invalid_request`` (400) 를 반환합니다. 활성화하려면 ``fess_config.properties`` 에서 ``api.search.scroll=true`` 를 설정합니다( :doc:`../config/search-scroll` 참조).

요청 파라미터
-------------

사양에 명시된 파라미터는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 요청 파라미터

   * - ``q``
     - 검색어.
   * - ``sort``
     - 정렬.
   * - ``num``
     - 페이지 (스크롤 배치) 크기 (integer, ``>=1`` ). ``<= 0`` 은 ``invalid_request`` 가 됩니다.
   * - ``lang``
     - 검색 언어. 반복 지정 가능 (배열).
   * - ``ex_q``
     - 추가 쿼리 식. 반복 지정 가능 (배열).
   * - ``fields.label``
     - 라벨 이름으로 필터링. 반복 지정 가능 (배열). 범용적인 ``fields.<name>`` 패밀리의 일부입니다 ( ``GET /search`` 참조).

표: 요청 파라미터

응답
----

성공 시 (200) 의 Content-Type 은 ``application/x-ndjson`` 으로, 다음과 같이 1행 1문서로 반환됩니다.

::

    {"data":{"url":"https://example.com/","title":"Example"}}
    {"data":{"url":"https://example.org/","title":"Example Org"}}

오류 응답
---------

오류 모델의 자세한 내용은 :doc:`api-overview` 를 참조하십시오. 이 엔드포인트가 반환하는 HTTP 상태는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 잘못된 쿼리, ``num <= 0`` , 또는 ``api.search.scroll=false`` 로 스크롤 검색이 비활성화된 경우.
   * - 401 Unauthorized
     - 인증이 필요한 경우 ("로그인 필요" 설정이 활성화되어 있고 익명 호출자이거나, 등록되지 않았거나 만료된 액세스 토큰이 포함된 요청).
   * - 403 Forbidden
     - 비밀번호를 먼저 변경해야 하는 로그인 세션인 경우. ``error.code`` 는 ``password_change_required`` 입니다( :ref:`api-password-change-required` 을 참조).
   * - 405 Method Not Allowed
     - HTTP 메서드가 허용되지 않는 경우.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.
   * - 503 Service Unavailable
     - 검색 엔진이 요청을 처리하지 못한 경우 (연결할 수 없거나, 처리 능력 부족으로 요청을 거부했거나, 첫 번째 문서를 보내기 전에 검색에 ``index.search.timeout`` 이내에 응답하지 않은 경우). ``error.code`` 는 ``service_unavailable`` 이며, 기다려야 할 초 수 (``5`` ) 를 나타내는 ``Retry-After`` 헤더가 붙습니다. 요청 자체에는 문제가 없으므로 잠시 후 다시 시도하십시오.

표: 오류 응답

관련 항목
=========

- :doc:`../user/search-field` - 필드 지정 검색
- :doc:`../user/special-char` - 특수 문자
- :doc:`../user/search-wildcard` - 와일드카드 검색
- :doc:`api-similar` - 유사 문서 API
