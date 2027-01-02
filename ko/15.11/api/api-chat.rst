==========================
Chat API
==========================

.. note::

   이 기능은 Experimental(실험적) 기능입니다. 향후 호환되지 않게 변경되거나 제거될 수 있습니다( :doc:`../config/experimental-features` 참조). 문제가 있으면 포럼 등을 통해 알려 주십시오.

개요
====

Chat API 는 |Fess| 의 AI 검색 모드 (RAG 채팅) 기능에 프로그램에서 접근하기 위한 v2 API 입니다.
검색 결과를 기반으로 한 LLM 의 답변 (컴플리션) 을 가져올 수 있습니다.

이 API 는 다음 3개의 엔드포인트를 제공합니다.

.. tabularcolumns:: |p{6cm}|p{9cm}|
.. list-table::
   :header-rows: 1

   * - 엔드포인트
     - 설명
   * - ``POST /chat``
     - 일괄 (비스트리밍) RAG 채팅 컴플리션.
   * - ``POST /chat/stream``
     - 스트리밍 RAG 채팅 컴플리션 (Server-Sent Events).
   * - ``DELETE /chat/sessions/{session_id}``
     - 채팅 세션의 대화 기록 삭제.

베이스 URL 및 공통 응답 엔벨로프·오류 코드에 대해서는 :doc:`api-overview` 를 참조하십시오.

::

    http://<Server Name>/api/v2/

로컬 환경 예:

::

    http://localhost:8080/api/v2

전제 조건
=========

Chat API 를 사용하려면 다음 설정이 필요합니다.

1. AI 검색 모드 (RAG 채팅) 기능이 활성화되어 있을 것 ( ``rag.chat.enabled=true`` )
2. LLM 프로바이더가 설정되어 있을 것

기능이 비활성화 ( ``rag.chat.enabled=false`` ) 된 경우 요청은 ``invalid_request`` 오류가 됩니다.

자세한 설정 방법은 :doc:`../config/rag-chat` 및 :doc:`../config/llm-overview` 를 참조하십시오.

인증과 CSRF
===========

Chat API 의 모든 엔드포인트는 상태를 변경하는 요청 ( ``POST`` / ``DELETE`` ) 이므로 ``X-Fess-CSRF-Token`` 헤더가 필요합니다.
CSRF 토큰을 가져오는 방법 및 인증·세션의 자세한 내용은 :doc:`api-overview` 를 참조하십시오.

속도 제한
=========

``POST /chat`` , ``POST /chat/stream`` 및 ``DELETE /chat/sessions/{session_id}`` 에는 사용자별 속도 제한이 적용됩니다.

- 기본값: 1분당 30 요청 (사용자별)
- 설정 키: ``api.chat.rate.limit.per.user.per.minute`` ( ``system.properties`` )
- 값을 ``0`` 이하로 설정하면 속도 제한이 비활성화됩니다.

속도 제한을 초과한 경우 ``rate_limited`` 오류 (HTTP 429) 가 반환됩니다. ``Retry-After`` 헤더에는 고정값 ``60`` (초) 로 설정됩니다.
이 속도 제한은 ``POST /chat`` , ``POST /chat/stream`` , ``DELETE /chat/sessions/{session_id}`` 에서 공유됩니다.

.. note::

   로그인한 사용자는 사용자 이름별로, 게스트(익명 호출자)는 클라이언트 IP 주소별로 셉니다. ``rate.limit.ipv6.prefix.length`` (기본값 ``64`` ) 프리픽스가 같은 IPv6 주소는 함께 셉니다. 로그인 세션 없이 액세스 토큰을 사용하는 호출도 IP 주소별로 셉니다. 같은 NAT 뒤에 있는 게스트나 ``rate.limit.trusted.proxies`` 에 없는 리버스 프록시를 거치는 게스트는 하나로 합쳐서 셉니다( :doc:`../config/rate-limiting` ).

동시 실행 수 제한
-----------------

``POST /chat`` 과 ``POST /chat/stream`` 에는 호출자(위의 속도 제한과 같은 단위)별로 동시에 실행할 수 있는 요청 수의 상한도 있습니다. 두 엔드포인트가 이 상한을 공유하며, |Fess| 노드별로 셉니다.

- 기본값: 3
- 설정 키: ``api.chat.max.concurrent.requests.per.user`` ( ``system.properties`` )
- 값을 ``0`` 이하로 설정하면 이 제한이 비활성화됩니다.

상한을 초과한 요청은 LLM 을 호출하지 않고 ``rate_limited`` 오류 (HTTP 429) 가 됩니다. ``error.details.reason`` 은 ``concurrent_limit`` , ``Retry-After`` 헤더는 ``5`` (초) 입니다. 실행 중인 요청이 끝나면 그만큼 자리가 생깁니다.

POST /chat
==========

동기식 채팅 컴플리션을 수행합니다.
세션은 ``session_id`` 로 식별합니다. ``session_id`` 를 생략한 경우 서버가 세션을 생성하고 응답의 ``session_id`` 로 반환합니다.

``fields.label`` 이나 ``extra_queries`` 에 전달된 잘못된 값은 해결된 요청에서 조용히 제거되며, 응답 엔벨로프에는 노출되지 않습니다.

엔드포인트
----------

::

    POST /api/v2/chat

요청 본문
---------

``Content-Type: application/json`` 의 JSON 본문입니다.

요청 본문의 크기 제한은 32 KiB 입니다. 이를 초과하면 ``payload_too_large`` 오류 (HTTP 413) 가 됩니다.

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: ChatRequest
   :header-rows: 1

   * - 필드
     - 타입
     - 필수
     - 설명
   * - ``message``
     - string
     - 예
     - 사용자의 메시지 (질문). 최대 문자 수는 ``rag.chat.message.max.length`` (기본값 4000) 로 제한됩니다. 초과한 경우 ``invalid_request`` 오류 (HTTP 400) 가 됩니다.
   * - ``session_id``
     - string
     - 아니오
     - 세션 ID. 생략 시 서버가 생성하여 응답으로 반환합니다.
   * - ``fields``
     - object
     - 아니오
     - 검색 단계용 선택적 필터 필드.
   * - ``fields.label``
     - string / string 배열
     - 아니오
     - 허용 목록에 있는 라벨로 검색을 제한합니다.
   * - ``extra_queries``
     - string / string 배열
     - 아니오
     - 허용 목록에 있는 패싯 쿼리 식.

요청 예:

.. code-block:: json

    {
      "message": "Fess란 무엇입니까?",
      "session_id": "abc123def456",
      "fields": {
        "label": "news"
      },
      "extra_queries": "label:faq"
    }

응답
----

**성공 시 (HTTP 200, ChatResponse)**

응답은 공통 엔벨로프 ``response`` 에 저장됩니다. ``session_id`` 는 항상 존재합니다.

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: response 요소
   :header-rows: 1

   * - 필드
     - 타입
     - 설명
   * - ``session_id``
     - string
     - 세션 ID.
   * - ``content``
     - string (nullable)
     - 생성된 메시지 텍스트. 항상 존재하지만, 모델이 내용을 생성하지 않은 경우 ``null`` 이 될 수 있습니다.
   * - ``sources``
     - array
     - 참조 문서 배열. 각 요소는 ChatSource.

**ChatSource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: ChatSource 요소
   :header-rows: 1

   * - 필드
     - 타입
     - 설명
   * - ``rank``
     - integer
     - 검색 결과 내의 순위 (1부터 시작).
   * - ``title``
     - string (nullable)
     - 문서 제목.
   * - ``url``
     - string (nullable)
     - 문서 URL.
   * - ``doc_id``
     - string (nullable)
     - 문서 ID.
   * - ``snippet``
     - string (nullable)
     - 스니펫.
   * - ``url_link``
     - string (nullable)
     - 표시용 URL 링크.
   * - ``go_url``
     - string (nullable)
     - 리다이렉트용 URL.

응답 예:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123def456",
        "content": "Fess는 전문 검색 서버입니다. 주요 특징으로는...",
        "sources": [
          {
            "rank": 1,
            "title": "Fess 개요",
            "url": "https://fess.codelibs.org/ko/overview.html",
            "doc_id": "abcdef0123456789",
            "snippet": "Fess는...",
            "url_link": "https://fess.codelibs.org/ko/overview.html",
            "go_url": "/go/?docId=abcdef0123456789"
          }
        ]
      }
    }

HTTP 상태 코드
--------------

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - 코드
     - 설명
   * - 200
     - 요청 성공.
   * - 400
     - 요청이 잘못됨 ( ``message`` 누락, ``message`` 최대 길이 초과, ``rag.chat.enabled=false`` 등).
   * - 401
     - 인증이 필요하거나 인증 정보가 올바르지 않습니다( ``auth_required`` ). "로그인 필요"가 활성화되어 있을 때의 익명 호출자, ``rag.chat.permissions`` 에서 허용되지 않은 익명 호출자, 또는 형식이 올바르지 않거나 등록되지 않았거나 만료된 액세스 토큰을 보낸 경우입니다.
   * - 403
     - CSRF 토큰 누락·만료, 또는 로그인한 사용자가 ``rag.chat.permissions`` 에서 허용되지 않은 경우 등. 비밀번호를 먼저 변경해야 하는 로그인 세션도 403 이 되며, ``error.code`` 는 ``password_change_required`` 입니다( :ref:`api-password-change-required` 을 참조).
   * - 405
     - HTTP 메서드가 허용되지 않습니다.
   * - 413
     - 요청 본문이 크기 제한 (32 KiB) 을 초과했습니다.
   * - 415
     - ``Content-Type`` 이 ``application/json`` 이 아니거나, 누락되어 있거나, ``charset`` 이 UTF-8 이 아닙니다.
   * - 429
     - 속도 제한 또는 동시 실행 수 상한을 초과했습니다.
   * - 500
     - 서버 내부 오류. LLM 이 실패한 경우 ``error.details.error_code`` 는 ``context_length_exceeded`` , ``invalid_response`` , ``unknown`` 중 하나입니다.
   * - 503
     - LLM 을 사용할 수 없습니다 ( ``service_unavailable`` ). ``error.details.error_code`` 는 ``rate_limit`` , ``service_unavailable`` , ``connection_error`` , ``timeout`` , ``auth_error`` , ``model_not_found`` 중 하나입니다.

       검색 엔진이 검색을 받아들일 수 없거나 ``index.search.timeout`` 이내에 검색에 응답하지 않는 경우에도 503이 반환됩니다. 이 응답은 ``error.code`` 가 ``service_unavailable`` 이며, 기다려야 할 초 수 (``5`` ) 를 나타내는 ``Retry-After`` 헤더가 붙고 ``error.details`` 는 없습니다.

LLM 이 실패하면 ``error.details.error_code`` 에 LLM 의 오류 코드가 담깁니다. ``POST /chat/stream`` 의 ``error`` 이벤트와 같은 코드입니다. LLM 의 속도 제한은 429 가 아니라 503 이 되며, 이러한 503 응답에는 ``Retry-After`` 헤더가 없습니다. LLM 이 원인이 아닌 500 에는 ``details`` 가 없습니다. ``message`` 에는 실패 내용이 포함되지 않습니다.

cURL 예
-------

.. code-block:: bash

    # CSRF 토큰(response.csrf_token)과 세션 쿠키를 받아 토큰을 <token> 에 지정합니다
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"Fess란 무엇입니까?","session_id":"abc123def456"}'

POST /chat/stream
=================

스트리밍 형식으로 채팅 컴플리션을 수행합니다.
요청 본문은 ``POST /chat`` 과 동일합니다 (ChatRequest).

성공 응답은 ``text/event-stream`` 형식 (Server-Sent Events) 의 이름 있는 이벤트입니다.
각 이벤트는 ``event: <이름>`` 과 ``data: <JSON>`` 으로 구성됩니다.

스트림 전 유효성 검사 실패는 여전히 JSON 엔벨로프를 반환합니다 ( ``POST /chat`` 과 동일한 오류 코드).
``fields.label`` 이나 ``extra_queries`` 에 전달된 잘못된 값은 조용히 제거되며, 응답 엔벨로프나 SSE 이벤트에도 노출되지 않습니다.

엔드포인트
----------

::

    POST /api/v2/chat/stream

SSE 이벤트
----------

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table::
   :header-rows: 1

   * - 이벤트
     - 설명 (페이로드)
   * - ``phase``
     - 파이프라인 페이즈 전환 ( ``{ phase, status, message?, keywords?, hit_count?, ... }`` ). ``message`` 와 ``keywords`` 는 onPhaseStart 에서 출력됩니다. 추가 임의 필드 (예: ``hit_count`` ) 는 onPhaseComplete 의 페이로드에서 전달됩니다.
   * - ``chunk``
     - 생성 텍스트 단편 ( ``{ content }`` ).
   * - ``sources``
     - 검색된 소스 ( ``{ sources: [ChatSource] }`` ).
   * - ``retry``
     - 일시적 실패의 백오프 ( ``{ phase, operation, attempt, max_attempts, sleep_ms, cause? }`` ).
   * - ``waiting``
     - 장시간 페이즈의 진행 상황 ( ``{ phase, reason, elapsed_ms, timeout_ms }`` ).
   * - ``fallback``
     - 쿼리 재작성·전략 폴백 ( ``{ phase, reason, original_query?, new_query? }`` ).
   * - ``warning``
     - 복구 가능한 경고 ( ``{ phase, code, detail? }`` ).
   * - ``done``
     - 스트림 종료 ( ``{ session_id, html_content? }`` ).
   * - ``error``
     - 스트림 도중 발생하는 최종 실패 ( ``{ phase?, message, error_code }`` ). ``message`` 필드는 ``error_code`` 와 동일한 문자열을 가집니다. 클라이언트는 ``error_code`` 를 기반으로 현지화해야 합니다.

SSE 스트림 예:

::

    event: phase
    data: {"phase":"search","status":"start","message":"Searching documents...","keywords":"Fess 설치"}

    event: chunk
    data: {"content":"Fess는"}

    event: sources
    data: {"sources":[{"rank":1,"title":"설치 가이드","url":"https://fess.codelibs.org/ko/stable/install/index.html"}]}

    event: done
    data: {"session_id":"abc123def456"}

HTTP 상태 코드
--------------

스트림 전 유효성 검사에서 실패한 경우 다음 오류 코드가 JSON 엔벨로프로 반환됩니다.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - 코드
     - 설명
   * - 200
     - SSE 스트림 시작 (성공).
   * - 400
     - 요청이 잘못됨 ( ``message`` 누락, ``rag.chat.enabled=false`` 등).
   * - 401
     - 인증이 필요하거나 인증 정보가 올바르지 않습니다( ``auth_required`` ). "로그인 필요"가 활성화되어 있을 때의 익명 호출자, ``rag.chat.permissions`` 에서 허용되지 않은 익명 호출자, 또는 형식이 올바르지 않거나 등록되지 않았거나 만료된 액세스 토큰을 보낸 경우입니다.
   * - 403
     - CSRF 토큰 누락·만료, 또는 로그인한 사용자가 ``rag.chat.permissions`` 에서 허용되지 않은 경우 등. 비밀번호를 먼저 변경해야 하는 로그인 세션도 403 이 되며, ``error.code`` 는 ``password_change_required`` 입니다( :ref:`api-password-change-required` 을 참조).
   * - 405
     - HTTP 메서드가 허용되지 않습니다.
   * - 413
     - 요청 본문이 크기 제한 (32 KiB) 을 초과했습니다.
   * - 415
     - ``Content-Type`` 이 ``application/json`` 이 아니거나, 누락되어 있거나, ``charset`` 이 UTF-8 이 아닙니다.
   * - 429
     - 속도 제한 또는 동시 실행 수 상한을 초과했습니다.
   * - 500
     - 서버 내부 오류.

cURL 예
-------

.. code-block:: bash

    # CSRF 토큰(response.csrf_token)과 세션 쿠키를 받아 토큰을 <token> 에 지정합니다
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat/stream" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"message":"Fess의 특징을 알려 주세요"}'

DELETE /chat/sessions/{session_id}
==================================

지정한 채팅 세션의 대화 기록을 삭제합니다.
세션은 경로의 ``session_id`` 로 식별합니다.

성공 시에는 ``cleared: true`` 가 반환됩니다. 일치하는 활성 세션이 없는 경우 ``not_found`` 오류 (HTTP 404) 가 됩니다.

엔드포인트
----------

::

    DELETE /api/v2/chat/sessions/{session_id}

경로 파라미터
-------------

.. tabularcolumns:: |p{3cm}|p{2cm}|p{10cm}|
.. list-table::
   :header-rows: 1

   * - 파라미터
     - 타입
     - 설명
   * - ``session_id``
     - string
     - 삭제 대상 세션 ID. minLength 1, maxLength 100, 패턴 ``^[A-Za-z0-9._-]+$`` .

응답
----

**성공 시 (HTTP 200, ChatClearResponse)**

응답은 공통 엔벨로프 ``response`` 에 저장됩니다. ``session_id`` 와 ``cleared`` 는 항상 존재합니다.

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: response 요소
   :header-rows: 1

   * - 필드
     - 타입
     - 설명
   * - ``session_id``
     - string
     - 세션 ID.
   * - ``cleared``
     - boolean
     - 항상 ``true`` (세션이 발견되어 삭제된 경우).

응답 예:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123def456",
        "cleared": true
      }
    }

HTTP 상태 코드
--------------

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - 코드
     - 설명
   * - 200
     - 세션을 삭제했습니다.
   * - 400
     - 요청이 잘못되었습니다 ( ``session_id`` 가 패턴 ``^[A-Za-z0-9._-]+$`` 또는 길이 제한 (1~100자) 에 일치하지 않거나, ``rag.chat.enabled=false`` 등).
   * - 401
     - 인증이 필요하거나 인증 정보가 올바르지 않습니다( ``auth_required`` ). "로그인 필요"가 활성화되어 있을 때의 익명 호출자, ``rag.chat.permissions`` 에서 허용되지 않은 익명 호출자, 또는 형식이 올바르지 않거나 등록되지 않았거나 만료된 액세스 토큰을 보낸 경우입니다.
   * - 403
     - CSRF 토큰 누락·만료, 또는 로그인한 사용자가 ``rag.chat.permissions`` 에서 허용되지 않은 경우 등. 비밀번호를 먼저 변경해야 하는 로그인 세션도 403 이 되며, ``error.code`` 는 ``password_change_required`` 입니다( :ref:`api-password-change-required` 을 참조).
   * - 404
     - 일치하는 활성 세션을 찾을 수 없습니다.
   * - 405
     - HTTP 메서드가 허용되지 않습니다.
   * - 429
     - 속도 제한을 초과했습니다.
   * - 500
     - 서버 내부 오류.

cURL 예
-------

.. code-block:: bash

    # CSRF 토큰(response.csrf_token)과 세션 쿠키를 받아 토큰을 <token> 에 지정합니다
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X DELETE "http://localhost:8080/api/v2/chat/sessions/abc123def456" \
         -b cookies.txt \
         -H "X-Fess-CSRF-Token: <token>"

보안
====

Chat API 를 사용할 때의 보안상 주의사항:

1. **인증**: v2 API 는 세션 기반 인증을 채택하고 있습니다. 자세한 내용은 :doc:`api-overview` 를 참조하십시오.
2. **CSRF**: 상태 변경 요청에는 ``X-Fess-CSRF-Token`` 헤더가 필요합니다.
3. **속도 제한**: DoS 공격을 방지하기 위해 사용자별 속도 제한 (기본 30/분) 이 적용됩니다. 설정 키는 ``api.chat.rate.limit.per.user.per.minute`` 입니다.

참고 정보
=========

- :doc:`../config/rag-chat` - AI 검색 모드 기능 설정
- :doc:`../config/llm-overview` - LLM 통합 개요
- :doc:`../user/chat-search` - 최종 사용자용 채팅 검색 가이드
- :doc:`api-overview` - API 개요
