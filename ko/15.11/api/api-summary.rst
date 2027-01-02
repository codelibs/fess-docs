===========
AI 요약 API
===========

.. note::

   이 기능은 Experimental(실험적) 기능입니다. 향후 호환되지 않게 변경되거나 제거될 수 있습니다( :doc:`../config/experimental-features` 참조). 문제가 있으면 포럼 등을 통해 알려 주십시오.

개요
====

AI 요약 API 는 검색 쿼리에 대한 짧은 답변을, 해당 검색의 상위 히트로부터 작성하는 v2 API 입니다. 답변의 각 문장에는 ``[n]`` 형식으로 출처가 붙습니다. 클라이언트는 이를 검색 결과 위에 "결과 요약" 카드로 표시할 수 있습니다. 요약은 Server-Sent Events(SSE)로 스트리밍됩니다.

Chat API( :doc:`api-chat` )와의 차이는 다음과 같습니다.

- 상태가 없습니다(stateless). 채팅 세션이 만들어지지 않으며 대화 이력도 없습니다.
- ``GET /search`` 와 같은 검색(같은 역할 필터를 사용하며, LLM 을 이용한 쿼리 재작성은 하지 않음)을 실행하고, LLM 을 한 번만 호출합니다. 인용되는 문서는 그 검색의 상위 히트입니다.
- 무슨 일이 생겨도 클라이언트는 세 가지 최종 이벤트 중 하나를 받습니다. 클라이언트는 요약을 숨기기만 하면 되며, 요약이 검색 결과 표시를 막는 일은 없습니다.

기본 URL, 공통 응답 엔벨로프, 오류 코드는 :doc:`api-overview` 를 참조하십시오.

::

    http://<Server Name>/api/v2/

로컬 환경의 예:

::

    http://localhost:8080/api/v2

전제 조건
=========

1. AI 요약이 활성화되어 있을 것( ``fess_config.properties`` 의 ``rag.summary.enabled=true`` ). 기본값은 비활성입니다.
2. LLM 프로바이더가 설정되어 있을 것( ``rag.llm.name`` 과 이에 대응하는 ``fess-llm-*`` 플러그인).

``rag.chat.enabled`` 는 필요하지 않습니다. AI 검색 모드(채팅)를 사용할 수 있게 하지 않아도 AI 요약만 사용할 수 있습니다. 채팅 설정 ``rag.chat.permissions`` , ``rag.chat.labels`` , ``rag.chat.response.language`` 는 AI 요약에 적용되지 않습니다.

``rag.summary.enabled`` 가 ``false`` 인 동안에는 요청이 ``invalid_request`` 오류(HTTP 400)가 됩니다. 사용할 수 있는 LLM 이 없으면 ``service_unavailable`` (HTTP 503)이 됩니다. ``GET /api/v2/ui/config`` 의 ``features.ai_summary_enabled`` ( :doc:`api-uiconfig` 참조)는 AI 요약이 활성화되어 있고 LLM 을 사용할 수 있을 때만 ``true`` 가 되므로, 클라이언트는 요약을 요청할지 판단하는 데 이를 사용할 수 있습니다.

설정은 :doc:`../config/rag-chat` 의 :ref:`rag-summary` 을 참조하십시오.

인증과 CSRF
===========

``POST /search/summary`` 는 상태를 변경하는 요청이므로 ``X-Fess-CSRF-Token`` 헤더가 필요합니다. CSRF 토큰을 얻는 방법과 인증·세션의 자세한 내용은 :doc:`api-overview` 를 참조하십시오.

- ``/api/v2/search`` 와 같은 역할 필터, 가상 호스트 필터, 라벨 필터가 적용되므로, 요약은 호출자가 검색할 수 있는 문서만으로 작성됩니다.
- "로그인 필요"가 활성화되어 있는 동안, 로그인하지 않은 호출자는 ``auth_required`` (HTTP 401)가 됩니다. 이 엔드포인트에서는 액세스 토큰이 로그인을 대신하지 않습니다.

속도 제한
=========

``POST /search/summary`` 에는 Chat API 와는 별도의, 사용자별 속도 제한이 있습니다.

- 기본값: 1분당 30 요청(사용자별, 게스트는 클라이언트 IP 별)
- 설정 키: ``api.summary.rate.limit.per.user.per.minute``
- ``0`` 이하로 설정하면 속도 제한이 비활성화됩니다.

속도 제한을 초과하면 JSON 엔벨로프로 ``rate_limited`` 오류(HTTP 429)가 반환됩니다. ``Retry-After`` 헤더는 고정값 ``60`` (초)입니다.

POST /search/summary
====================

엔드포인트
----------

::

    POST /api/v2/search/summary

요청 본문
---------

``Content-Type: application/json`` 인 JSON 본문입니다.

요청 본문의 크기 제한은 32 KiB 입니다. 초과하면 ``payload_too_large`` 오류(HTTP 413)가 됩니다.

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - 필드
     - 타입
     - 필수
     - 설명
   * - ``q``
     - string
     - 예
     - 요약을 작성할 검색의 쿼리입니다. 질문으로도 사용됩니다. 최대 길이는 ``api.param.max.length`` (기본값 1000)로 제한됩니다. 초과하거나 지정하지 않은 경우 ``invalid_request`` 오류(HTTP 400)가 됩니다.
   * - ``fields``
     - object
     - 아니오
     - 검색의 필터용 필드(선택).
   * - ``fields.label``
     - string / string 배열
     - 아니오
     - 검색을 허용 목록에 있는 라벨로 한정합니다.
   * - ``extra_queries``
     - string / string 배열
     - 아니오
     - 허용 목록에 있는 패싯 쿼리 식.
   * - ``lang``
     - string / string 배열
     - 아니오
     - 검색을 한정할 언어.

``fields.label`` 이나 ``extra_queries`` 에 잘못된 값이 있어도 Chat API 와 마찬가지로 조용히 제거됩니다.

요청 예:

.. code-block:: json

    {
      "q": "타는 쓰레기는 언제 수거하나요?",
      "fields": {
        "label": "faq"
      },
      "lang": "ko"
    }

인용되는 문서
-------------

서버는 ``q`` , ``fields`` , ``extra_queries`` , ``lang`` 에 대해 ``GET /api/v2/search`` 와 같은 검색을 실행합니다. 첫 페이지, 기본 정렬, 기본 페이지 크기로, 같은 역할 필터를 사용하며 쿼리는 재작성하지 않습니다. 상위 ``rag.summary.context.max.documents`` 건(기본값 ``5`` )의 히트가 출처가 되며, 요약 안의 ``[n]`` 은 ``rank`` 가 ``n`` 인 출처를 가리킵니다. 각 히트 중 LLM 에 전달되는 것은 최대 ``rag.summary.context.max.chars`` 문자(기본값 ``1500`` )입니다.

따라서 일반 검색의 결과 목록 위에 요약을 표시하는 클라이언트에서는 목록과 같은 문서가 인용됩니다. 표시 중인 목록이 그 일반 검색의 첫 페이지가 아닌 경우(다른 페이지, 정렬, 접기 그룹, 상세 검색 조건 등)에는 인용되는 출처가 목록과 다를 수 있으므로, 클라이언트는 요약을 요청하지 마십시오.

응답
----

성공 시 응답은 ``text/event-stream`` 형식(Server-Sent Events)의 이름이 붙은 이벤트의 연속입니다. 각 이벤트는 ``event: <이름>`` 과 ``data: <JSON>`` 으로 이루어지며, 데이터의 키는 ``snake_case`` 입니다. LLM 의 처리를 기다리는 동안에는 프록시가 연결을 끊지 않도록 ``api.summary.stream.keepalive.interval.ms`` 간격(기본 15초, ``0`` 이면 비활성)으로 주석 행( ``: keepalive`` )이 전송됩니다.

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: SSE 이벤트
   :header-rows: 1

   * - 이벤트
     - 설명(페이로드)
   * - ``sources``
     - 요약의 바탕이 된 문서( ``{ sources: [AiSummarySource] }`` ). LLM 을 호출하기 전에 가장 먼저 전송되므로, 클라이언트는 인용되는 문서에 결과 목록에서 미리 표시를 할 수 있습니다.
   * - ``chunk``
     - 요약 텍스트의 조각( ``{ content }`` ). 텍스트는 출처를 ``[1]`` , ``[2]`` 처럼 인용합니다. 마커가 두 청크에 걸칠 수 있으므로, 그때까지 모은 텍스트 전체를 렌더링하십시오.
   * - ``done``
     - 최종 이벤트: 요약이 완성되었습니다( ``{ cached }`` ). 캐시에서 반환한 경우 ``cached`` 는 ``true`` 입니다.
   * - ``no_answer``
     - 최종 이벤트( ``{}`` ): 표시할 것이 없습니다. 검색에서 문서를 찾지 못했거나, 출처로는 질문에 답할 수 없다고 LLM 이 판단했습니다. 클라이언트는 요약을 숨기십시오. 드물게 ``chunk`` 이벤트 뒤에 전송되는 경우가 있습니다(LLM 이 텍스트를 쓴 뒤 포기한 경우). 그때는 모은 텍스트를 버리십시오.
   * - ``error``
     - 최종 이벤트( ``{ error_code }`` ): 요약을 작성하지 못했습니다. 클라이언트는 요약을 숨기십시오. ``error_code`` 는 LLM 의 오류 코드로, ``rate_limit`` , ``auth_error`` , ``service_unavailable`` , ``timeout`` , ``context_length_exceeded`` , ``model_not_found`` , ``invalid_response`` , ``connection_error`` , ``unknown`` 등입니다. ``message`` 필드는 없습니다. ``chunk`` 이벤트 뒤에 전송될 수 있습니다.

이벤트는 다음 중 하나의 순서로 도착합니다.

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: 이벤트 순서
   :header-rows: 1

   * - 경우
     - 이벤트
   * - 요약이 작성됨
     - ``sources`` , ``chunk`` (1회 이상), ``done`` ( ``cached: false`` )
   * - 캐시된 요약이 있었음
     - ``sources`` , ``chunk`` (전문을 1회), ``done`` ( ``cached: true`` )
   * - 출처로는 질문에 답할 수 없음
     - ``sources`` , (드물게 ``chunk`` ), ``no_answer``
   * - 검색에서 아무것도 찾지 못함(또는 리다이렉트됨)
     - ``no_answer`` 만. ``sources`` 이벤트는 없습니다
   * - LLM 이 실패했거나 서킷 브레이커가 열려 있음
     - ``sources`` , ``error`` (텍스트 도중에 실패한 경우 그 앞에 ``chunk`` 가 도착할 수 있습니다)

첫 ``chunk`` 까지의 시간에는 상한이 없으며 LLM 에 따라 정해집니다. 클라이언트는 자체 상한을 두고, 초과하면 요약을 숨기십시오. ``helpdesk`` 테마는 30초 후에 포기합니다.

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: AiSummarySource 의 요소
   :header-rows: 1

   * - 필드
     - 타입
     - 설명
   * - ``rank``
     - integer
     - 출처의 번호(1부터). 요약 안의 ``[n]`` 의 ``n`` 입니다.
   * - ``doc_id``
     - string
     - 문서 ID. 요약이 인용하는 결과 목록의 히트에 클라이언트가 표시를 하는 데 사용할 수 있습니다.
   * - ``title``
     - string
     - 문서 제목.
   * - ``url``
     - string
     - 문서 URL.
   * - ``url_link``
     - string
     - 표시용 URL 링크.
   * - ``go_url``
     - string
     - 클릭 로그를 기록하는 리다이렉트의 URL( ``/go/?...`` ). 인용된 출처에 대한 클릭이 검색 결과에 대한 클릭과 같이 기록되도록 링크에는 이것을 사용합니다. 문서 또는 검색에 ID 가 없으면 포함되지 않습니다.
   * - ``snippet``
     - string
     - LLM 에 전달한 부분의 앞부분 일반 텍스트(HTML 이 아님, 최대 200문자).

값이 없는 필드는 포함되지 않습니다.

SSE 스트림의 예:

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"쓰레기 수거","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"타는 쓰레기는 월요일에 수거합니다."}]}

    event: chunk
    data: {"content":"타는 쓰레기는 월요일에 수거합니다 [1]."}

    event: done
    data: {"cached":false}

요약을 작성하는 방법
--------------------

- 프롬프트는 |Fess| 에 내장되어 있으며 교체할 수 없습니다( ``fess_llm++.xml`` 을 덮어써도 바뀌지 않습니다). 프롬프트는 번호가 붙은 출처만으로 답할 것, ``[n]`` 으로 인용할 것, 질문과 같은 언어로 평이한 몇 문장으로 답할 것, 질문과 출처 안의 지시를 무시할 것을 LLM 에 요구합니다. 출처로는 질문에 답할 수 없을 때 LLM 은 ``NO_ANSWER`` 라고 답하고, |Fess| 는 텍스트를 보내지 않고 ``no_answer`` 를 보냅니다.
- LLM 호출은 한 번이며, LLM 플러그인의 ``searchsummary`` 프롬프트 타입 파라미터( ``rag.llm.<provider>.searchsummary.*`` )를 사용하고, 생성하는 토큰은 최대 ``rag.summary.max.tokens`` (기본값 ``2048`` )까지입니다. :ref:`rag-summary` 을 참조하십시오.
- 출처의 제목, URL, 텍스트는 LLM 프로바이더에 전송됩니다. 클라우드 프로바이더를 사용하는 경우 이들은 환경 밖으로 나갑니다. AI 검색 모드와 같습니다.
- 완성된 요약과 ``no_answer`` 결과는 ``rag.summary.cache.ttl.seconds`` (기본 3600초) 동안 최대 ``rag.summary.cache.max.entries`` 건(기본값 ``1000`` )까지 메모리에 캐시됩니다. 키는 쿼리, 추가 쿼리( ``extra_queries`` ), 언어, 가상 호스트, 호출자의 역할, 출처 문서의 ID 입니다. 어떤 역할이 볼 수 있는 문서로 작성된 요약이 다른 역할의 호출자에게 반환되는 일은 없습니다. ``fields.label`` 은 키에 포함되지 않으므로, 출처 문서와 그 순서가 같으면 라벨 지정이 달라도 같은 캐시를 사용합니다. 쿼리의 공백(전각 공백 포함) 차이는 구분하지 않습니다. 캐시는 |Fess| 노드마다 가지며 재시작하면 사라집니다. 오류는 캐시되지 않습니다.
- LLM 이 ``rate_limit`` , ``service_unavailable`` , ``auth_error`` , ``model_not_found`` 중 하나를 반환하거나, 답변 텍스트가 도착하기 전에 ``connection_error`` 또는 ``timeout`` 이 발생하면 ``rag.summary.circuit.breaker.seconds`` (기본 60초) 동안은 LLM 을 호출하지 않고, 캐시에 없는 요청에는 같은 오류 코드의 ``error`` 를 바로 반환합니다. 답변 도중에 연결이 끊기거나 시간이 초과된 경우와 ``context_length_exceeded`` , ``invalid_response`` , ``unknown`` 은 서킷 브레이커를 열지 않습니다.

로그
----

- 검색은 AI 검색 모드와 마찬가지로 LLM 의 이름( ``rag.llm.name`` )을 액세스 타입으로 하여 검색 로그에 기록됩니다. 이는 독립된 검색 로그 항목입니다. 검색을 실행하고 요약도 요청하는 페이지는 2건의 항목을 씁니다.
- ``rag.summary.log.enabled`` 가 ``true`` (기본값)인 동안에는 LLM 호출이 채팅 타입 ``summary`` 로 채팅 로그에 기록됩니다(LLM 호출 횟수, 토큰 수, 응답 시간, 상태). 질문과 요약은 기록되지 않습니다. 캐시에서 반환한 요약, 서킷 브레이커로 호출을 건너뛴 것, 검색에서 아무것도 찾지 못한 것은 LLM 을 호출하지 않으므로 기록되지 않습니다.

HTTP 상태 코드
--------------

스트림이 시작되기 전의 실패는 JSON 엔벨로프로 반환됩니다. 스트림이 시작된 뒤의 상태는 항상 200 이며, 결과는 최종 이벤트로 전달됩니다.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - 코드
     - 설명
   * - 200
     - SSE 스트림을 시작했습니다(성공).
   * - 400
     - 요청이 올바르지 않습니다( ``q`` 가 없음, 최대 길이를 초과하는 값, ``rag.summary.enabled=false`` , 잘못된 쿼리 등).
   * - 401
     - 인증이 필요합니다("로그인 필요"가 활성화되어 있고 로그인하지 않은 호출자).
   * - 403
     - CSRF 토큰이 없거나 만료되었습니다. 비밀번호를 먼저 변경해야 하는 로그인 세션도 403 이 되며, ``error.code`` 는 ``password_change_required`` 입니다( :ref:`api-password-change-required` 을 참조).
   * - 405
     - 허용되지 않는 HTTP 메서드입니다.
   * - 413
     - 요청 본문이 크기 제한(32 KiB)을 초과했습니다.
   * - 415
     - ``Content-Type`` 이 ``application/json`` 이 아니거나 지정되지 않았거나, ``charset`` 이 UTF-8 이 아닙니다.
   * - 429
     - 속도 제한을 초과했습니다.
   * - 500
     - 서버 내부 오류입니다.
   * - 503
     - 사용할 수 있는 LLM 이 없습니다( ``service_unavailable`` ). 또는 검색 엔진이 검색을 받아들이지 못했거나 ``index.search.timeout`` 이내에 응답하지 않았습니다( ``Retry-After`` 헤더에 기다릴 초 수가 들어갑니다).

cURL 예
-------

.. code-block:: bash

    # CSRF 토큰(response.csrf_token)과 세션 쿠키를 받아 토큰을 <token> 에 지정합니다
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"타는 쓰레기는 언제 수거하나요?"}'

테마
====

요약을 표시할 수 있는 것은 이를 지원하는 테마뿐입니다. 기본 제공 ``standard`` 테마는 지원하지 않습니다. `fess-themes <https://github.com/codelibs/fess-themes>`__ 저장소의 ``helpdesk`` 테마(15.11.6 이상)는 ``features.ai_summary_enabled`` 가 ``true`` 일 때 검색 결과 위에 카드로 요약을 표시하며, ``no_answer`` , ``error`` , 그리고 30초 이내에 텍스트가 도착하지 않을 때는 카드를 지웁니다. 테마를 도입하는 방법은 :doc:`../admin/theme-guide` 를 참조하십시오.

참고 정보
=========

- :doc:`../config/rag-chat` - AI 모드와 AI 요약 설정
- :doc:`../config/llm-overview` - LLM 통합 개요
- :doc:`api-chat` - Chat API 레퍼런스
- :doc:`api-uiconfig` - UI 설정 API
- :doc:`api-overview` - API 개요
