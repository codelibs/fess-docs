==========================
AI 검색 모드 기능 설정
==========================

.. note::

   이 기능은 Experimental(실험적) 기능입니다. 향후 호환되지 않게 변경되거나 제거될 수 있습니다( :doc:`experimental-features` 참조). 문제가 있으면 포럼 등을 통해 알려 주십시오.

개요
====

AI 검색 모드(RAG: Retrieval-Augmented Generation)는 |Fess|\ 의 검색 결과를 LLM(대규모 언어 모델)으로 확장하여
대화 형식으로 정보를 제공하는 기능입니다. 사용자는 자연어로 질문하고 검색 결과를 기반으로 한
상세한 응답을 얻을 수 있습니다.

|Fess| 15.6에서는 LLM 기능이 ``fess-llm-*`` 플러그인으로 분리되었습니다.
코어 설정 및 LLM 프로바이더 고유의 설정은 ``fess_config.properties`` 에서 수행하고,
LLM 프로바이더 선택(``rag.llm.name``)만 ``system.properties`` 또는 관리 화면에서 수행합니다.

검색 파이프라인
================

AI 검색 모드는 전용 벡터 인덱스가 아닌 |Fess|\ 의 표준 검색 파이프라인(Rank Fusion)을 통해
소스 문서를 가져옵니다. 역할·라벨에 따른 |Fess|\ 의 일반적인 접근 제어도 그대로 적용됩니다.
기본값으로 키워드(BM25) 검색이 사용되며, LLM 자체가 문서의 검색·순위 결정·임베딩
(embedding)을 수행하지 않습니다.

요청 종류에 따라 실행되는 파이프라인이 약간 다릅니다.

- ``POST /api/v2/chat/stream`` (웹 UI에서 사용)은 **의도 검출 → 검색 → LLM에 의한 관련도 평가 → 내용 가져오기 → 응답 생성** 의 전체 흐름을 실행합니다(스트리밍).
- ``POST /api/v2/chat`` (비스트리밍)은 **의도 검출 → 검색 → 응답 생성** 의 축소된 흐름을 실행합니다(관련도 평가 및 독립된 내용 가져오기 단계는 없습니다).

스트리밍 흐름에서는 추가 LLM 호출을 통해 **검색 결과를 평가한 뒤**, 관련성이 있다고 판단된 문서만 응답 생성 전 단계까지 남깁니다.

AI 검색 모드의 구조
===================

AI 검색 모드는 다음과 같은 다단계 흐름으로 동작합니다.

1. **의도 분석 단계**: 사용자의 질문을 분석하고 검색에 최적화된 키워드 추출
2. **검색 단계**: 추출한 키워드로 |Fess| 검색 엔진을 사용하여 문서 검색
3. **쿼리 재생성 폴백**: 검색 결과가 없는 경우 LLM이 쿼리를 재생성하여 재검색
4. **평가 단계**: 검색 결과의 관련성을 평가하고 가장 적합한 문서 선택
5. **생성 단계**: 선택한 문서를 기반으로 LLM이 응답 생성
6. **출력 단계**: 응답과 출처 정보를 사용자에게 반환(Markdown 렌더링 지원)

이 흐름을 통해 단순한 키워드 검색보다 문맥을 이해한 고품질 응답이 가능해집니다.
검색 쿼리가 적절하지 않은 경우에도 쿼리 재생성을 통해 응답의 포괄성이 향상됩니다.

기본 설정
=========

AI 검색 모드 기능의 설정은 코어 설정과 프로바이더 설정의 두 가지로 나뉩니다.

코어 설정 (fess_config.properties)
----------------------------------

AI 검색 모드 기능을 활성화하기 위한 기본 설정입니다.
``app/WEB-INF/classes/fess_config.properties`` 에 설정합니다.

::

    # AI 검색 모드 기능 활성화
    rag.chat.enabled=true

프로바이더 설정 (system.properties / 관리 화면)
-------------------------------------------------

LLM 프로바이더 선택은 관리 화면 또는 시스템 프로퍼티에서 수행합니다.

**관리 화면에서 설정하는 경우**:

관리 화면 > 시스템 > 일반 설정 화면에서 사용할 LLM 프로바이더를 선택합니다.

**system.properties에서 설정하는 경우**:

::

    # LLM 프로바이더 선택(ollama, openai, gemini, bedrock, claude)
    rag.llm.name=ollama

LLM 프로바이더의 상세 설정은 다음을 참조하십시오:

- :doc:`llm-ollama` - Ollama 설정
- :doc:`llm-openai` - OpenAI 설정
- :doc:`llm-gemini` - Google Gemini 설정
- :doc:`llm-bedrock` - Amazon Bedrock 설정
- :doc:`llm-claude` - Anthropic Claude 설정

설정 경로 빠른 참조
===================

|Fess| 15.11에서는 설정이 두 가지 계열로 분리되어 있습니다: FessConfig 계열
( ``fess_config.properties`` )과 SystemProperty 계열( ``system.properties``,
OpenSearch에 영속화). 두 계열의 설정 경로가 다르므로 혼동하지 마십시오.

.. list-table::
   :header-rows: 1
   :widths: 35 18 32 15

   * - 프로퍼티
     - 계열
     - Docker / JVM 옵션 전달 방법
     - 관리 화면
   * - ``rag.chat.enabled``
     - FessConfig
     - ``-Dfess.config.rag.chat.enabled=true``
     - 없음
   * - ``rag.summary.enabled``
     - FessConfig
     - ``-Dfess.config.rag.summary.enabled=true``
     - 없음
   * - ``rag.llm.name``
     - SystemProperty
     - ``-Dfess.system.rag.llm.name=gemini`` (초기 기본값으로만 작용)
     - 있음 (일반 설정)
   * - ``rag.llm.gemini.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.gemini.api.key=...``
     - 없음
   * - ``rag.llm.gemini.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.gemini.model=...``
     - 없음
   * - ``rag.llm.openai.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.openai.api.key=...``
     - 없음
   * - ``rag.llm.openai.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.openai.model=...``
     - 없음
   * - ``rag.llm.ollama.api.url``
     - FessConfig
     - ``-Dfess.config.rag.llm.ollama.api.url=...``
     - 없음
   * - ``rag.llm.bedrock.region``
     - FessConfig
     - ``-Dfess.config.rag.llm.bedrock.region=...``
     - 없음
   * - ``rag.llm.bedrock.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.bedrock.model=...``
     - 없음
   * - ``rag.llm.claude.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.claude.api.key=...``
     - 없음
   * - ``rag.llm.claude.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.claude.model=...``
     - 없음

.. note::

   API 키(``rag.llm.*.api.key``)는 ``-D`` 옵션이 아니라 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 와 같은 환경 변수로 전달하십시오(:ref:`config-env-override` 참조). 위 표의 ``-Dfess.config.rag.llm.gemini.api.key=...`` 와 같은 옵션으로 전달하면 값이 프로세스 목록에 표시되고 시작할 때 경고가 출력됩니다.

.. note::

   ``rag.llm.type`` 은 |Fess| 15.5 이전의 옛 프로퍼티 이름입니다.
   15.6 이후에는 ``rag.llm.name`` 으로 변경되었으며, ``rag.llm.type`` 에 작성된 값은
   읽히지 않습니다.

코어 설정 목록
==============

``fess_config.properties`` 에서 설정 가능한 코어 설정 목록입니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``rag.chat.enabled``
     - AI 검색 모드 기능 활성화
     - ``false``
   * - ``rag.chat.context.max.documents``
     - 컨텍스트에 포함할 최대 문서 수
     - ``5``
   * - ``rag.chat.session.timeout.minutes``
     - 세션 타임아웃 시간(분)
     - ``30``
   * - ``rag.chat.session.max.size``
     - 동시에 유지할 수 있는 세션의 최대 수
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - 대화 이력에 유지할 최대 메시지 수
     - ``30``
   * - ``rag.chat.content.fields``
     - 문서에서 가져올 필드
     - ``title,url,content,doc_id,content_title,content_description``
   * - ``rag.chat.message.max.length``
     - 사용자 메시지의 최대 문자 수. 이 값은 System Property에서 읽습니다. System Properties 또는 ``-Dfess.system.rag.chat.message.max.length`` 로 설정합니다.
     - ``4000``
   * - ``rag.chat.highlight.fragment.size``
     - 검색 하이라이트의 프래그먼트 크기
     - ``500``
   * - ``rag.chat.highlight.number.of.fragments``
     - 검색 하이라이트의 프래그먼트 수
     - ``3``
   * - ``rag.chat.content.fulltext.max.length``
     - 이 값을 초과하는 ``content_length`` 의 문서는 응답 컨텍스트에서 본문 전체가 아닌 하이라이트 발췌를 사용하는 임계값
     - ``3000``
   * - ``rag.chat.answer.highlight.fragment.size``
     - 대형 문서에서 응답 컨텍스트용으로 발췌할 때의 하이라이트 프래그먼트 크기
     - ``1000``
   * - ``rag.chat.answer.highlight.number.of.fragments``
     - 대형 문서에서 응답 컨텍스트용으로 발췌할 때의 하이라이트 프래그먼트 수
     - ``5``
   * - ``rag.chat.history.assistant.content``
     - 어시스턴트 이력에 포함할 콘텐츠 종류( ``full`` / ``smart_summary`` / ``source_titles`` / ``source_titles_and_urls`` / ``truncated`` / ``none`` )
     - ``smart_summary``
   * - ``rag.chat.history.titles.max.count``
     - ``smart_summary`` 모드에서 턴별로 유지할 참조 문서 타이틀의 최대 수
     - ``5``

생성 파라미터
================

|Fess| 15.11에서는 생성 파라미터(최대 토큰 수, temperature 등)를 프로바이더별,
프롬프트 타입별로 설정합니다. 이 설정들은 코어 설정이 아닌 각 ``fess-llm-*``
플러그인의 설정으로 관리됩니다.

상세 내용은 각 프로바이더 문서를 참조하십시오:

- :doc:`llm-ollama` - Ollama 생성 파라미터 설정
- :doc:`llm-openai` - OpenAI 생성 파라미터 설정
- :doc:`llm-gemini` - Google Gemini 생성 파라미터 설정
- :doc:`llm-bedrock` - Amazon Bedrock 생성 파라미터 설정
- :doc:`llm-claude` - Anthropic Claude 생성 파라미터 설정

컨텍스트 설정
================

검색 결과에서 LLM에 전달하는 컨텍스트 설정입니다.

코어 설정
---------

다음 설정은 ``fess_config.properties`` 에서 수행합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``rag.chat.context.max.documents``
     - 컨텍스트에 포함할 최대 문서 수
     - ``5``
   * - ``rag.chat.content.fields``
     - 문서에서 가져올 필드
     - ``title,url,content,doc_id,content_title,content_description``

프로바이더 고유 설정
-----------------------

다음 설정은 프로바이더별로 ``fess_config.properties`` 에서 수행합니다.

- ``rag.llm.{provider}.{promptType}.context.max.chars`` - 컨텍스트의 최대 문자 수
- ``rag.llm.{provider}.chat.evaluation.max.relevant.docs`` - 평가 단계에서 선택할 최대 관련 문서 수

``{provider}`` 에는 ``ollama``, ``openai``, ``gemini``, ``bedrock``, ``claude`` 등의 프로바이더명이 들어갑니다.
``{promptType}`` 에는 ``intent``, ``evaluation``, ``answer``, ``summary``, ``faq``, ``queryregeneration``,
``unclear``, ``noresults``, ``docnotfound``, ``direct`` 등의 프롬프트 타입이 들어갑니다.
지원되는 프롬프트 타입 목록은 각 플러그인의 ``*LlmClient`` 구현에 정의되어 있습니다.

상세 내용은 각 프로바이더 문서를 참조하십시오.

콘텐츠 필드
--------------------

``rag.chat.content.fields`` 로 지정할 수 있는 필드:

- ``title`` - 문서의 제목
- ``url`` - 문서의 URL
- ``content`` - 문서의 본문
- ``doc_id`` - 문서 ID
- ``content_title`` - 콘텐츠의 제목
- ``content_description`` - 콘텐츠의 설명

시스템 프롬프트
==================

|Fess| 15.11에서는 시스템 프롬프트가 프로퍼티 파일이 아닌 각 ``fess-llm-*``
플러그인의 DI XML(``fess_llm++.xml``)에서 정의됩니다.

프롬프트 커스터마이즈
-------------------------

시스템 프롬프트를 커스터마이즈하려면 플러그인의 컴포넌트를 재정의합니다.

1. 사용 중인 플러그인의 JAR 파일에서 ``fess_llm++.xml`` 을 가져옴
2. 필요한 변경을 가한 컴포넌트 정의 전체를 ``app/WEB-INF/classes/`` 에 ``fess_llm+<컴포넌트명>.xml`` (예: ``fess_llm+openaiLlmClient.xml``)로 생성
3. ``fess_llm++.xml`` 자체의 복사본을 ``app/WEB-INF/classes/`` 에 두지 않음. 컴포넌트가 이중으로 등록되어 |Fess|\ 가 시작되지 않습니다

자세한 내용은 :doc:`llm-overview` 를 참조하십시오.

각 프롬프트 타입(의도 분석, 평가, 생성)별로 서로 다른 시스템 프롬프트가
정의되어 있어 용도에 따른 최적화가 이루어집니다.

상세 내용은 각 프로바이더 문서를 참조하십시오:

- :doc:`llm-ollama` - Ollama 프롬프트 설정
- :doc:`llm-openai` - OpenAI 프롬프트 설정
- :doc:`llm-gemini` - Google Gemini 프롬프트 설정
- :doc:`llm-bedrock` - Amazon Bedrock 프롬프트 설정
- :doc:`llm-claude` - Anthropic Claude 프롬프트 설정

세션 관리
==============

채팅 세션 관리에 관한 설정입니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``rag.chat.session.timeout.minutes``
     - 세션 타임아웃 시간(분)
     - ``30``
   * - ``rag.chat.session.max.size``
     - 동시에 유지할 수 있는 세션의 최대 수
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - 대화 이력에 유지할 최대 메시지 수
     - ``30``

세션 동작
----------------

- 사용자가 새 채팅을 시작하면 새 세션이 생성됩니다
- 세션에는 대화 이력이 저장되어 문맥을 유지한 대화가 가능합니다
- 타임아웃 시간이 경과하면 세션이 자동으로 삭제됩니다
- 대화 이력이 최대 메시지 수를 초과하면 오래된 메시지부터 삭제됩니다
- 세션(대화 이력)은 각 |Fess| 노드의 메모리에 보관됩니다. |Fess| 를 재시작하면 사라지며, 이전 ``session_id`` 를 지정한 채팅은 새 세션이 됩니다
- 채팅 세션은 노드 간에 공유되지 않습니다( ``FESS_SESSION_STORE=opensearch`` 의 대상이 아닙니다). 여러 노드를 사용하는 경우 로드 밸런서에 스티키 세션을 설정하십시오

동시 실행 제어
==============

LLM으로의 요청 동시 실행 수는 프로바이더별로 ``fess_config.properties`` 에서 제어합니다.

::

    # 프로바이더별 최대 동시 요청 수 (기본값: 5)
    rag.llm.ollama.max.concurrent.requests=5
    rag.llm.openai.max.concurrent.requests=5
    rag.llm.gemini.max.concurrent.requests=5

    # 동시 실행 퍼밋 획득 대기 타임아웃(밀리초, 기본값: 30000)
    rag.llm.ollama.concurrency.wait.timeout=30000

동시 실행 제어 고려 사항
------------------------

- LLM 프로바이더 측의 속도 제한도 고려하여 설정하십시오
- 고부하 환경에서는 더 작은 값을 설정하는 것을 권장합니다
- 동시 실행 수의 상한에 도달한 경우 요청은 큐에 들어가 순차적으로 처리됩니다
- 퍼밋 획득 대기가 ``concurrency.wait.timeout`` 을 초과한 경우 타임아웃 오류가 발생합니다

호출자별 제한
-------------

위의 설정은 LLM 으로 보내는 요청의 제한입니다. 이와 별도로 Chat API 에는 호출자별(로그인 사용자는 사용자별, 게스트는 클라이언트 IP별) 제한이 있습니다. 다음 설정은 ``system.properties`` 에서 합니다.

.. list-table::
   :header-rows: 1
   :widths: 45 40 15

   * - 속성
     - 설명
     - 기본값
   * - ``api.chat.rate.limit.per.user.per.minute``
     - 1분당 요청 수의 상한. ``0`` 이하이면 비활성화
     - ``30``
   * - ``api.chat.max.concurrent.requests.per.user``
     - 동시에 실행할 수 있는 요청 수의 상한. ``0`` 이하이면 비활성화
     - ``3``

자세한 내용은 :doc:`../api/api-chat` 을 참조하십시오.

대화 이력 모드
==============

``rag.chat.history.assistant.content`` 으로 어시스턴트 응답의 대화 이력 저장 방식을 설정할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 모드
     - 설명
   * - ``smart_summary``
     - (기본값) 어시스턴트 응답 본문은 이력에서 생략하고, 턴별로 과거 검색 쿼리와 참조 문서 타이틀(최대 ``rag.chat.history.titles.max.count`` 건)만 보존
   * - ``full``
     - 응답 전체를 그대로 보존
   * - ``source_titles``
     - 소스 타이틀만 보존
   * - ``source_titles_and_urls``
     - 소스 타이틀과 URL을 보존
   * - ``truncated``
     - 응답을 최대 문자 수로 잘라서 보존
   * - ``none``
     - 이력을 보존하지 않음

.. note::

   ``smart_summary`` 모드에서는 긴 응답의 본문을 그대로 보존하지 않고 검색 쿼리와 참조 타이틀로 대체함으로써 문맥을 효율적으로 보존하면서 토큰 사용량을 줄입니다.
   사용자와 어시스턴트의 메시지 쌍이 턴 단위로 그룹화되어 문자 수 예산 내에서 최적으로 패킹됩니다.
   이력의 최대 문자 수와 요약의 최대 문자 수는 각 ``fess-llm-*`` 플러그인의 ``LlmClient`` 구현에서 제어됩니다.

쿼리 재생성
============

검색 결과가 없거나 관련 결과가 없는 경우, LLM이 자동으로 쿼리를 재생성하여 재검색합니다.

- 검색 결과 0건인 경우: 이유 ``no_results`` 로 쿼리 재생성 실행
- 관련 문서를 찾지 못한 경우: 이유 ``no_relevant_results`` 로 쿼리 재생성 실행
- 재생성에 실패한 경우 원래 쿼리로 폴백

이 기능은 기본적으로 활성화되어 있으며, 동기 및 스트리밍 RAG 흐름 모두에 통합되어 있습니다.
쿼리 재생성 프롬프트는 각 ``fess-llm-*`` 플러그인에서 정의됩니다.

Markdown 렌더링
================

AI 검색 모드의 응답은 Markdown 형식으로 렌더링됩니다.

- LLM의 응답이 Markdown으로 파싱되어 HTML로 변환됩니다
- 변환된 HTML은 안전한 태그와 속성만 허용하도록 새니타이징됩니다
- 제목, 리스트, 코드 블록, 테이블, 링크 등의 Markdown 구문을 지원
- 클라이언트 측에서는 ``marked.js`` 와 ``DOMPurify`` 를 사용하고, 서버 측에서는 OWASP 새니타이저를 사용

API 사용
=========

AI 검색 모드 기능은 REST API(v2 API)를 통해 이용할 수 있습니다.
베이스 URL은 ``http://<서버 이름>/api/v2/`` 입니다.

Chat API는 다음 3개의 엔드포인트를 제공합니다.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 엔드포인트
     - 설명
   * - ``POST /api/v2/chat``
     - 일괄(비스트리밍) RAG 채팅 컴플리션
   * - ``POST /api/v2/chat/stream``
     - 스트리밍 RAG 채팅 컴플리션(Server-Sent Events)
   * - ``DELETE /api/v2/chat/sessions/{session_id}``
     - 채팅 세션의 대화 기록 삭제

요청은 ``Content-Type: application/json`` 의 JSON 본문으로 송신합니다.
상태를 변경하는 요청( ``POST`` / ``DELETE`` )에는 CSRF 토큰( ``X-Fess-CSRF-Token`` 헤더)이 필요합니다.
응답은 공통 엔벨로프 ``response`` 에 저장됩니다.

.. note::

   |Fess| 15.5 이전에 제공되었던 ``/api/v1/chat`` 계열의 폼 파라미터 형식 엔드포인트는 폐지되었습니다.
   15.11에서는 ``/api/v2/`` 하위의 JSON 기반 API를 사용하십시오.

비스트리밍 API
-------------------

엔드포인트: ``POST /api/v2/chat``

요청 본문(JSON):

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 필수
     - 설명
   * - ``message``
     - 예
     - 사용자의 메시지
   * - ``session_id``
     - 아니오
     - 세션 ID(대화를 계속하는 경우). 생략 시 서버가 생성하여 응답으로 반환합니다
   * - ``fields``
     - 아니오
     - 가져오기 단계용 임의 필터 필드(object)
   * - ``fields.label``
     - 아니오
     - 라벨에 의한 검색 필터
   * - ``extra_queries``
     - 아니오
     - 패싯 필터용 추가 쿼리 식

요청 예:

.. code-block:: bash

    # CSRF 토큰(response.csrf_token)과 세션 쿠키를 받아 토큰을 <token> 에 지정합니다
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"Fess 설치 방법을 알려 주세요"}'

응답 예:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123",
        "content": "Fess를 설치하려면...",
        "sources": [
          {
            "rank": 1,
            "title": "설치 가이드",
            "url": "https://...",
            "doc_id": "...",
            "snippet": "..."
          }
        ]
      }
    }

스트리밍 API
-----------------

엔드포인트: ``POST /api/v2/chat/stream``

요청 본문은 ``POST /api/v2/chat`` 과 동일(JSON)입니다.
응답은 Server-Sent Events(SSE) 형식으로 스트리밍됩니다.

요청 예:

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

SSE 이벤트:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 이벤트
     - 설명(페이로드)
   * - ``phase``
     - 처리 단계의 시작/완료( ``intent``, ``search``, ``evaluate``, ``fetch``, ``answer`` ). ``{ phase, status, message?, keywords?, hit_count?, ... }``
   * - ``chunk``
     - 생성된 텍스트 단편( ``{ content }`` )
   * - ``retry``
     - LLM 요청이 재시도될 때 통지( ``{ phase, operation, attempt, max_attempts, sleep_ms, cause? }`` )
   * - ``waiting``
     - 동시 실행 퍼밋 획득 대기 등 장시간 단계의 진행 상황( ``{ phase, reason, elapsed_ms, timeout_ms }`` )
   * - ``fallback``
     - 검색 결과 0건 등으로 쿼리가 재생성되었을 때 통지( ``{ phase, reason, original_query?, new_query? }`` , 이유는 ``no_results`` 또는 ``no_relevant_results`` )
   * - ``warning``
     - 복구 가능한 경고 발생 시 통지( ``{ phase, code, detail? }`` . 추론 모델의 토큰 고갈 등)
   * - ``sources``
     - 참조 문서 정보( ``{ sources: [...] }`` )
   * - ``done``
     - 처리 완료( ``{ session_id, html_content? }`` ). ``html_content`` 에는 Markdown 렌더링된 HTML 문자열이 포함됨
   * - ``error``
     - 종단 스트림 중도 실패( ``{ phase?, message, error_code }`` ). 타임아웃, 컨텍스트 길이 초과, 모델 미발견, 잘못된 응답, 연결 오류 등

세션 삭제
------------------

엔드포인트: ``DELETE /api/v2/chat/sessions/{session_id}``

지정한 세션의 대화 기록을 삭제합니다. 성공 시 ``cleared: true`` 가 반환됩니다.

자세한 API 문서(인증, CSRF, 속도 제한, HTTP 상태 코드)는 :doc:`../api/api-chat` 를 참조하십시오.

웹 인터페이스
===================

|Fess|\ 의 웹 인터페이스에서는 검색 화면에서 AI 검색 모드 기능을 이용할 수 있습니다.

채팅 시작
--------------

1. |Fess|\ 의 검색 화면에 접속
2. 채팅 아이콘 클릭
3. 채팅 패널이 표시됨

채팅 사용
--------------

1. 텍스트 상자에 질문 입력
2. 전송 버튼 클릭 또는 Enter 키 누름
3. AI 어시스턴트의 응답이 표시됨
4. 응답에는 참조 문서로의 링크가 포함됨

대화 계속
----------

- 같은 채팅 세션 내에서 대화를 계속할 수 있습니다
- 이전 질문의 문맥을 고려한 응답을 얻을 수 있습니다
- "새 채팅"을 클릭하면 세션이 초기화됩니다

.. _rag-summary:

AI 요약
=======

.. note::

   AI 요약은 AI 검색 모드와 마찬가지로 Experimental(실험적) 기능입니다( :doc:`experimental-features` 참조).

AI 요약은 검색의 상위 히트로부터 짧은 답변을 작성하고 ``[1]`` 과 같은 출처를 붙입니다. 테마는 이를 검색 결과 위에 표시할 수 있습니다. 채팅과는 별도의 기능으로, 세션을 만들지 않고 LLM 호출은 한 번이며 ``rag.chat.enabled`` 도 필요하지 않습니다. ``POST /api/v2/search/summary`` 로 사용합니다( :doc:`../api/api-summary` 참조). 테마가 이를 지원해야 합니다. 번들 ``bootstrap`` 테마는 지원하지 않으며, `fess-themes <https://github.com/codelibs/fess-themes>`__ 저장소의 ``helpdesk`` 테마(15.11.6 이상)는 지원합니다.

AI 요약 활성화
--------------

1. LLM 프로바이더의 ``fess-llm-*`` 플러그인을 설치하고 ``rag.llm.name`` 으로 선택합니다( :doc:`llm-overview` 참조).
2. ``app/WEB-INF/classes/fess_config.properties`` 에 다음을 설정하고 |Fess|\ 를 재시작합니다(Docker에서는 ``FESS_JAVA_OPTS`` 에 ``-Dfess.config.rag.summary.enabled=true`` 를 넣거나 환경 변수 ``FESS_CONFIG_RAG_SUMMARY_ENABLED=true`` 를 설정합니다).

   ::

       rag.summary.enabled=true

3. 이를 지원하는 테마를 사용하고, ``GET /api/v2/ui/config`` 의 ``features.ai_summary_enabled`` 이 ``true`` 인지 확인합니다.

``rag.summary.enabled`` 은 FessConfig 계열의 프로퍼티이며 관리 화면에서는 설정할 수 없습니다. 활성화되어 있는 동안 |Fess|\ 는 시작 시 ``fess.log`` 에 경고를 출력합니다( :doc:`experimental-features` 참조). LLM 가용성 체크도 ``rag.chat.enabled`` 이 ``false`` 여도 실행됩니다. 또한 LLM 플러그인이 설치되어 있으면, 활성화되어 있는 동안에는 관리 화면 "시스템 > 일반"의 LLM 섹션에서 LLM 프로바이더와 로그 레벨을 설정할 수 있습니다.

AI 요약 설정
------------

다음 설정은 ``fess_config.properties`` 에서 합니다.

.. list-table::
   :header-rows: 1
   :widths: 40 45 15

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``rag.summary.enabled``
     - AI 요약( ``POST /api/v2/search/summary`` )을 활성화합니다. ``rag.llm.name`` 으로 LLM을 설정해 두어야 합니다. ``rag.chat.enabled`` 은 필요하지 않습니다.
     - ``false``
   * - ``rag.summary.context.max.documents``
     - 요약의 바탕이 되고 ``[1]`` , ``[2]`` ... 로 인용되는 검색 상위 히트의 건수.
     - ``5``
   * - ``rag.summary.context.max.chars``
     - 각 히트 중 LLM에 전달하는 최대 문자 수.
     - ``1500``
   * - ``rag.summary.log.enabled``
     - AI 요약의 사용 내역을 채팅 로그에 기록합니다. ``rag.chat.log.enabled`` 은 채팅만 대상으로 합니다.
     - ``true``
   * - ``rag.summary.circuit.breaker.seconds``
     - LLM이 ``rate_limit`` , ``service_unavailable`` , ``auth_error`` , ``model_not_found`` 중 하나를 반환한 뒤, 또는 답변 텍스트가 도착하기 전에 ``connection_error`` 나 ``timeout`` 이 발생한 뒤 LLM을 호출하지 않는 초 수. 이 동안 캐시에 없는 요청에는 ``error`` 이벤트를 바로 반환합니다. ``0`` 이하이면 서킷 브레이커를 비활성화합니다.
     - ``60``
   * - ``rag.summary.rate.limit.notice.enabled``
     - AI 요약이 속도 제한에 걸렸을 때(LLM에 의한 것이든 ``api.summary.rate.limit.per.user.per.minute`` 에 의한 것이든), 요약을 숨기기만 하지 않고 사용할 수 없음을 테마가 표시하도록 합니다. ``GET /api/v2/ui/config`` 의 ``features.ai_summary_rate_limit_notice`` 로 반환됩니다.
     - ``true``
   * - ``rag.summary.cache.max.entries``
     - |Fess| 노드마다 캐시하는 요약의 최대 건수. 초과하면 가장 오래 사용되지 않은 것부터 삭제됩니다. ``0`` 이하이면 캐시를 비활성화합니다.
     - ``1000``
   * - ``rag.summary.cache.ttl.seconds``
     - 캐시한 요약을 반환하는 초 수. ``0`` 이하이면 캐시를 비활성화합니다.
     - ``3600``
   * - ``rag.summary.max.tokens``
     - 요약 1건에서 LLM이 생성해도 되는 토큰 수의 상한. 아래의 ``searchsummary`` 프롬프트 타입 설정을 적용한 뒤에 적용됩니다. ``0`` 이하이면 LLM 플러그인이 ``searchsummary`` 프롬프트 타입에 설정한 값이 그대로 유지됩니다.
     - ``2048``
   * - ``api.summary.rate.limit.per.user.per.minute``
     - 사용자별(게스트는 클라이언트 IP별) 1분당 요약 요청 수의 상한. ``0`` 이하이면 제한을 비활성화합니다.
     - ``30``
   * - ``api.summary.stream.keepalive.interval.ms``
     - 요약을 스트리밍하는 동안 보내는 SSE keep-alive 주석의 간격(밀리초). ``0`` 이하이면 비활성화합니다. 채팅의 ``api.chat.stream.keepalive.interval.ms`` 와는 별도의 설정입니다.
     - ``15000``

프롬프트 타입 설정
------------------

AI 요약의 프롬프트는 |Fess|\ 에 내장되어 있습니다. 플러그인의 ``fess_llm++.xml`` 에서는 읽지 않으므로 그 파일을 덮어써도 바뀌지 않습니다. LLM에 대한 요청에는 LLM 플러그인의 ``searchsummary`` 프롬프트 타입 파라미터가 사용됩니다. 이 프롬프트 타입은 AI 요약 전용이며, 채팅(AI 검색 모드)의 ``summary`` 프롬프트 타입과는 별도로 조정합니다. AI 요약에는 다음 키가 적용됩니다.

- ``rag.llm.{provider}.searchsummary.temperature``
- ``rag.llm.{provider}.searchsummary.max.tokens``
- ``rag.llm.{provider}.searchsummary.thinking.budget``
- ``searchsummary`` 프롬프트 타입의 프로바이더 고유 키( ``rag.llm.ollama.searchsummary.thinking.level`` , ``rag.llm.openai.searchsummary.reasoning.effort`` , ``rag.llm.bedrock.searchsummary.additional.model.request.fields`` 등)

``{provider}`` 는 프로바이더 이름으로 바꿉니다. 값과 기본값은 각 프로바이더의 페이지( :doc:`llm-ollama` , :doc:`llm-openai` , :doc:`llm-gemini` , :doc:`llm-bedrock` , :doc:`llm-claude` )를 참조하십시오. 15.11의 LLM 플러그인은 ``searchsummary`` 에 ``summary`` 와 같은 생성 파라미터(temperature, max.tokens 등) 기본값을 제공합니다. openai 플러그인은 추가로 ``searchsummary`` 의 ``reasoning.effort`` 를 ``low`` 로 설정합니다. ``rag.llm.{provider}.searchsummary.context.max.chars`` 는 AI 요약에서 사용되지 않으며, ``rag.summary.context.max.chars`` 가 사용됩니다. 프로바이더의 동시 실행 수 제한( ``rag.llm.{provider}.max.concurrent.requests`` )은 채팅과 공유됩니다.

주의 사항
---------

- 사용자가 검색할 수 있는 상위 히트의 제목, URL, 텍스트가 LLM 프로바이더에 전송됩니다. 클라우드 프로바이더를 사용하는 경우 이들은 환경 밖으로 나갑니다.
- 요약은 검색의 히트만으로, 검색과 같은 역할 필터로 작성됩니다. ``rag.chat.permissions`` , ``rag.chat.labels`` , ``rag.chat.response.language`` 등 채팅 설정은 적용되지 않으며, 요약은 질문과 같은 언어로 작성됩니다.
- LLM 호출별 사용 상황은 ``rag.summary.log.enabled`` 이 ``true`` (기본값)인 동안 채팅 로그(채팅 타입 ``summary`` )에 기록되며, 검색 로그 화면의 "AI 요약" 탭에 표시됩니다. 질문과 요약은 기록되지 않습니다. 검색은 LLM 이름을 액세스 타입으로 하여 검색 로그에 기록됩니다.
- API, 이벤트, 캐시는 :doc:`../api/api-summary` 를 참조하십시오.

문제 해결
======================

검색 화면에 AI 검색 모드 버튼이 표시되지 않음
---------------------------------------------

**증상**: 검색 결과 화면 헤더에 AI 모드 버튼이 표시되지 않고, ``/chat`` 에 접근하면
최상위 페이지로 리다이렉트됩니다.

**체크리스트**: 다음 항목을 위에서부터 순서대로 확인하십시오.

1. ``rag.chat.enabled=true`` 가 설정되어 있는가

   - Docker: ``FESS_JAVA_OPTS`` 에 ``-Dfess.config.rag.chat.enabled=true`` 가 포함되어 있는가
   - 패키지 설치: ``app/WEB-INF/classes/fess_config.properties`` 에 기재되어 있는가

2. 해당 ``fess-llm-*`` 플러그인이 설치되어 있는가

   - Docker: ``FESS_PLUGINS=fess-llm-gemini:15.11.0`` (또는 ``fess-llm-openai`` / ``fess-llm-ollama`` / ``fess-llm-bedrock`` / ``fess-llm-claude`` )가 지정되어 있는가
   - 패키지 설치: JAR 파일이 ``app/WEB-INF/plugin/`` 에 배치되어 있는가
   - 시작 로그에 ``Installing fess-llm-XXX-15.11.0.jar`` 가 출력되고 있는가

3. ``rag.llm.name`` 의 값이 설치된 플러그인과 일치하는가

   - 기본값은 ``ollama`` 입니다. Gemini 플러그인만 설치한 경우에는 명시적으로 ``gemini`` (또는 ``openai`` )로 변경해야 합니다
   - 설정 방법 (a): 관리 화면 > 시스템 > 일반의 LLM 섹션에서 ``rag.llm.name`` 을 편집하고 저장
   - 설정 방법 (b): 시작 시 ``FESS_JAVA_OPTS`` 에 ``-Dfess.system.rag.llm.name=gemini`` 를 포함 (OpenSearch에 값이 아직 저장되지 않은 첫 시작 시에만 기본값으로 적용됨)

4. 시작 로그에 ``[LLM] LlmClient not found. componentName=ollamaLlmClient`` 과 같은 WARN이 계속 출력되는가

   - ``rag.llm.name`` 이 그대로 ``ollama`` 인 채 Ollama 플러그인이 설치되지 않은 경우의 전형적 증상입니다
   - ``rag.llm.name`` 을 실제로 사용하는 프로바이더 이름으로 변경하면 해결됩니다
   - 마찬가지로 ``componentName=geminiLlmClient`` 의 WARN이 출력되는 경우는 ``rag.llm.name=gemini`` 로 설정했는데 ``fess-llm-gemini`` 플러그인이 도입되지 않았음을 의미합니다

5. 프로바이더 고유 API 키가 올바르게 설정되어 있는가

   - ``rag.llm.gemini.api.key`` / ``rag.llm.openai.api.key`` 등이 비어 있으면 ``checkAvailabilityNow`` 가 ``false`` 를 반환하므로 AI 모드를 이용할 수 없습니다
   - Gemini 를 ``rag.llm.gemini.auth.type=adc`` 로 사용하는 경우 API 키가 필요하지 않습니다( :ref:`gemini-vertex-adc` )
   - ``log4j2.xml`` 에서 ``org.codelibs.fess.llm.gemini`` 를 ``DEBUG`` 로 설정하면 ``[LLM:GEMINI] Gemini is not available. apiKey is blank`` 과 같은 로그로 확인할 수 있습니다
   - ``bedrock`` 의 경우 ``rag.llm.bedrock.api.key`` 또는 AWS 인증 정보 중 하나를 사용할 수 있어야 합니다. ``org.codelibs.fess.llm.bedrock`` 을 ``DEBUG`` 로 설정하면 인증 정보를 확인하지 못한 이유가 출력됩니다

6. LLM 프로바이더로의 네트워크 연결이 가능한가

   - 클라우드 API(Gemini / OpenAI / Bedrock / Claude)의 경우 컨테이너에서 외부로 도달할 수 있어야 합니다
   - 프록시 경유가 필요한 경우, ``fess_config.properties`` 의 ``http.proxy.host`` / ``http.proxy.port`` (필요에 따라 ``http.proxy.username`` / ``http.proxy.password`` )를 설정하십시오. Docker 환경에서는 ``FESS_JAVA_OPTS`` 에 ``-Dfess.config.http.proxy.host=... -Dfess.config.http.proxy.port=...`` 를 추가합니다( |Fess| 15.6.1 이후, LLM 클라이언트는 |Fess| 공통의 프록시 설정을 참조합니다)

.. note::

   관리 화면 "일반 설정"에는 ``rag.chat.enabled`` 의 체크박스가 없습니다(사양).
   이 값은 FessConfig 계열 프로퍼티이므로 ``fess_config.properties`` 또는
   ``-Dfess.config.rag.chat.enabled=true`` 경유로만 설정할 수 있습니다.

AI 검색 모드가 활성화되지 않음
------------------------------

**확인 사항**:

1. ``rag.chat.enabled=true`` 가 설정되어 있는지
2. ``rag.llm.name`` 으로 LLM 프로바이더가 올바르게 설정되어 있는지
3. 해당 ``fess-llm-*`` 플러그인이 설치되어 있는지
4. LLM 프로바이더에 연결이 가능한지

응답 품질이 낮음
----------------

**개선 방법**:

1. 더 고성능의 LLM 모델 사용
2. ``rag.chat.context.max.documents`` 증가
3. DI XML에서 시스템 프롬프트 커스터마이즈
4. 프로바이더 고유의 temperature 설정 조정(각 ``fess-llm-*`` 플러그인 문서 참조)

응답이 느림
----------------

**개선 방법**:

1. 더 빠른 LLM 모델 사용(예: Gemini Flash)
2. 프로바이더 고유의 max.tokens 설정 감소(각 ``fess-llm-*`` 플러그인 문서 참조)
3. ``rag.chat.context.max.documents`` 감소

세션이 유지되지 않음
------------------------

**확인 사항**:

1. 클라이언트 측에서 sessionId가 올바르게 전송되고 있는지
2. ``rag.chat.session.timeout.minutes`` 설정
3. 세션 스토리지의 용량

디버그 설정
------------

문제를 조사할 때는 로그 레벨을 조정하여 상세 로그를 출력할 수 있습니다.

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm" level="DEBUG"/>
    <Logger name="org.codelibs.fess.api.v2.handlers" level="DEBUG"/>
    <Logger name="org.codelibs.fess.chat" level="DEBUG"/>

주요 로그 메시지에는 ``[RAG]`` 프리픽스가 부여되며,
단계별로 ``[RAG:INTENT]``, ``[RAG:EVAL]``, ``[RAG:ANSWER]`` 등의 서브 프리픽스가 사용됩니다.
INFO 레벨에서는 채팅 완료 로그(소요 시간, 소스 수)가 출력되고, DEBUG 레벨에서는 토큰 사용량,
동시 실행 제어, 이력 패킹의 상세 정보가 출력됩니다.

검색 로그와 액세스 타입
------------------------

AI 검색 모드를 통한 검색은 검색 로그의 액세스 타입으로 LLM 프로바이더명(예: ``ollama``, ``openai``, ``gemini``, ``bedrock``, ``claude``)이
기록됩니다. 이를 통해 일반 웹 검색이나 API 검색과 AI 검색 모드 경유 검색을 구분하여 분석할 수 있습니다.

참고 정보
=========

- :doc:`llm-overview` - LLM 통합 개요
- :doc:`llm-ollama` - Ollama 설정
- :doc:`llm-openai` - OpenAI 설정
- :doc:`llm-gemini` - Google Gemini 설정
- :doc:`llm-bedrock` - Amazon Bedrock 설정
- :doc:`llm-claude` - Anthropic Claude 설정
- :doc:`../api/api-chat` - Chat API 레퍼런스
- :doc:`../api/api-summary` - AI 요약 API 레퍼런스
- :doc:`../user/chat-search` - 최종 사용자용 채팅 검색 가이드
