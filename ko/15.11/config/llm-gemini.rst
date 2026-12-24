=====================================
Google Gemini 설정 (AI 검색 / RAG)
=====================================

개요
====

이 페이지에서는 |Fess|\ 가 Google Gemini를 **AI 검색 모드(RAG: Retrieval-Augmented Generation)** — 검색 인덱스를 기반으로 자연어 질문에 출처를 인용하여 답변하는 기능 — 에 사용할 수 있도록 ``fess-llm-gemini`` 플러그인을 설정하는 방법을 설명합니다. |Fess|\ 는 Google AI API(Generative Language API)를 호출하여 Gemini 모델로 크롤링한 문서에 대해 RAG를 수행합니다. ADC 인증을 사용하면 대신 Vertex AI를 호출합니다( :ref:`gemini-vertex-adc` ).

Google Gemini는 Google이 제공하는 최첨단 대규모 언어 모델(LLM)입니다.
|Fess|\ 에서는 Google AI API(Generative Language API)를 사용하여 Gemini 모델을 통한 AI 검색 모드 기능을 구현할 수 있습니다.

Gemini를 사용하면 Google의 최신 AI 기술을 활용한 고품질 응답 생성이 가능합니다.

주요 특징
---------

- **멀티모달 지원**: 텍스트뿐만 아니라 이미지도 처리 가능
- **긴 컨텍스트**: 대량의 문서를 한 번에 처리할 수 있는 긴 컨텍스트 윈도우
- **비용 효율**: Flash 모델은 빠르고 저렴
- **Google 통합**: Google Cloud 서비스와의 연계 용이

지원 모델
---------

Gemini에서 이용 가능한 주요 모델:

- ``gemini-3.5-flash-lite`` - 경량·저비용의 고속 모델(기본값)
- ``gemini-3-flash-preview`` - 표준 Flash 모델
- ``gemini-3.1-pro`` / ``gemini-3-pro`` - 고추론 모델
- ``gemini-2.5-flash`` - 안정 버전의 고속 모델
- ``gemini-2.5-pro`` - 안정 버전의 고추론 모델

.. note::
   이용 가능한 모델의 최신 정보는 `Google AI for Developers <https://ai.google.dev/models/gemini>`__\ 에서 확인할 수 있습니다.

전제 조건
=========

Gemini를 사용하기 전에 다음을 준비하십시오.

1. **Google 계정**: Google 계정 필요
2. **Google AI Studio 액세스**: `https://aistudio.google.com/ <https://aistudio.google.com/>`__\ 에 액세스
3. **API 키**: Google AI Studio에서 API 키 생성

API 키를 사용하지 않고 ADC로 인증하여 Vertex AI를 이용할 수도 있습니다( :ref:`gemini-vertex-adc` ).

API 키 발급
-----------

1. `Google AI Studio <https://aistudio.google.com/>`__\ 에 액세스
2. "Get API key" 클릭
3. "Create API key" 선택
4. 프로젝트 선택 또는 새로 생성
5. 생성된 API 키를 안전하게 저장

.. warning::
   API 키는 기밀 정보입니다. 다음 사항에 주의하십시오:

   - 버전 관리 시스템에 커밋하지 않기
   - 로그에 출력하지 않기
   - 환경 변수나 안전한 설정 파일에서 관리

플러그인 설치
=============

Gemini 연계 기능은 ``fess-llm-gemini`` 플러그인으로 제공됩니다.
Gemini를 사용하려면 플러그인 설치가 필요합니다.

1. `fess-llm-gemini-15.11.0.jar` 를 다운로드합니다
2. |Fess| 의 ``app/WEB-INF/plugin/`` 디렉터리에 배치합니다
3. |Fess| 를 재시작합니다

::

    # 플러그인 배치 예
    cp fess-llm-gemini-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

.. note::
   플러그인 버전은 |Fess| 버전과 맞춰 주십시오.

기본 설정
=========

LLM 프로바이더 선택(``rag.llm.name``)은 관리 화면 또는 ``system.properties``\ 에서 수행하고, AI 검색 모드 기능 활성화 및 Gemini 고유 설정은 ``fess_config.properties``\ 에서 수행합니다.

fess_config.properties 설정
----------------------------

``app/WEB-INF/classes/fess_config.properties``\ 에 AI 검색 모드 기능 활성화 설정을 추가합니다.

::

    # AI 검색 모드 기능을 활성화한다
    rag.chat.enabled=true

LLM 프로바이더 설정
-------------------

LLM 프로바이더 이름(``rag.llm.name``)은 관리 화면(관리 화면 > 시스템 > 일반)에서 설정하거나 ``system.properties``\ 에 설정합니다. Gemini 고유의 설정은 ``fess_config.properties``\ 에 기술합니다.

최소 구성
~~~~~~~~~

``system.properties``\ (관리 화면 > 시스템 > 일반에서도 설정 가능):

::

    # LLM 프로바이더를 Gemini로 설정
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    # AI 검색 모드 기능을 활성화한다
    rag.chat.enabled=true

    # Gemini API 키
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # 사용할 모델
    rag.llm.gemini.model=gemini-3.5-flash-lite

권장 구성(프로덕션 환경)
~~~~~~~~~~~~~~~~~~~~~~~~

``system.properties``\ (관리 화면 > 시스템 > 일반에서도 설정 가능):

::

    # LLM 프로바이더를 Gemini로 설정
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    # AI 검색 모드 기능을 활성화한다
    rag.chat.enabled=true

    # Gemini API 키
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # 모델 설정(고속 모델 사용)
    rag.llm.gemini.model=gemini-3-flash-preview

    # API 엔드포인트(일반적으로 변경 불필요)
    rag.llm.gemini.api.url=https://generativelanguage.googleapis.com/v1beta

    # 타임아웃 설정
    rag.llm.gemini.timeout=60000

설정 항목
=========

Gemini 클라이언트에서 사용 가능한 모든 설정 항목입니다. ``rag.llm.name`` 이외는 모두 ``fess_config.properties``\ 에 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``rag.llm.gemini.api.key``
     - Google AI API 키(Gemini API를 사용하려면 설정이 필요합니다)
     - ``""``
   * - ``rag.llm.gemini.model``
     - 사용할 모델명
     - ``gemini-3.5-flash-lite``
   * - ``rag.llm.gemini.api.url``
     - API의 기본 URL( ``auth.type=api_key`` 인 경우)
     - ``https://generativelanguage.googleapis.com/v1beta``
   * - ``rag.llm.gemini.auth.type``
     - 인증 방식: ``api_key`` (Gemini API) 또는 ``adc`` (Vertex AI)
     - ``api_key``
   * - ``rag.llm.gemini.vertex.project``
     - ``adc`` 인 경우의 Google Cloud 프로젝트
     - ``""``
   * - ``rag.llm.gemini.vertex.location``
     - ``adc`` 인 경우의 Vertex AI 위치
     - ``global``
   * - ``rag.llm.gemini.vertex.api.url``
     - ``adc`` 인 경우의 기본 URL(API 버전 포함). 비어 있으면 위치에 따라 결정됩니다
     - ``""``
   * - ``rag.llm.gemini.adc.credentials.file``
     - ``adc`` 인 경우의 인증 정보 파일 경로
     - ``""``
   * - ``rag.llm.gemini.timeout``
     - 요청 타임아웃 시간(밀리초)
     - ``60000``
   * - ``rag.llm.gemini.availability.check.interval``
     - 가용성 체크 간격(초)
     - ``60``
   * - ``rag.llm.gemini.max.concurrent.requests``
     - 최대 동시 요청 수
     - ``5``
   * - ``rag.llm.gemini.chat.evaluation.max.relevant.docs``
     - 평가 시 최대 관련 문서 수
     - ``3``
   * - ``rag.llm.gemini.chat.evaluation.description.max.chars``
     - 평가 시 문서 설명 최대 문자 수
     - ``500``
   * - ``rag.llm.gemini.concurrency.wait.timeout``
     - 동시 요청 대기 타임아웃(밀리초)
     - ``30000``
   * - ``rag.llm.gemini.history.max.chars``
     - 채팅 이력의 최대 문자 수
     - ``10000``
   * - ``rag.llm.gemini.intent.history.max.messages``
     - 의도 판정 시 이력 최대 메시지 수
     - ``10``
   * - ``rag.llm.gemini.intent.history.max.chars``
     - 의도 판정 시 이력 최대 문자 수
     - ``5000``
   * - ``rag.llm.gemini.history.assistant.max.chars``
     - 어시스턴트 이력의 최대 문자 수
     - ``1000``
   * - ``rag.llm.gemini.history.assistant.summary.max.chars``
     - 어시스턴트 요약 이력의 최대 문자 수
     - ``1000``
   * - ``rag.llm.gemini.retry.max``
     - HTTP 재시도의 최대 시도 횟수(``429`` 및 ``5xx`` 계열 오류 시)
     - ``10``
   * - ``rag.llm.gemini.retry.base.delay.ms``
     - 지수 백오프의 기준 지연 시간(밀리초)
     - ``2000``
   * - ``rag.llm.gemini.retry.max.delay.ms``
     - 한 번의 재시도 대기 시간의 상한(밀리초). 0 이하이거나 숫자가 아닌 값은 기본값으로 처리됩니다
     - ``60000``

인증 방식
=========

인증 방식은 ``rag.llm.gemini.auth.type`` 으로 선택합니다. ``api_key`` (기본값)는 API 키로 Gemini API를 호출하고, ``adc`` 는 Application Default Credentials로 Vertex AI를 호출합니다( :ref:`gemini-vertex-adc` ). 그 밖의 값은 경고를 출력하고 ``api_key`` 로 처리합니다.

API 키는 ``x-goog-api-key`` HTTP 요청 헤더로 전송됩니다(Google 권장 방식).
기존처럼 ``?key=...`` 쿼리 파라미터로 URL에 부여하지 않으므로, API 키가 액세스 로그에 남지 않습니다.

재시도 동작
===========

Gemini API로의 요청은 다음 HTTP 상태 코드에 대해 자동으로 재시도됩니다:

- ``429`` Resource Exhausted(쿼터 초과·레이트 제한)
- ``500`` Internal Server Error
- ``503`` Service Unavailable
- ``504`` Gateway Timeout

재시도 시에는 지수 백오프(기준값 ``rag.llm.gemini.retry.base.delay.ms`` 밀리초, 최대 ``rag.llm.gemini.retry.max`` 회, ±20%의 지터 포함)로 대기합니다.
한 번의 대기 시간은 ``rag.llm.gemini.retry.max.delay.ms`` (기본값 ``60000`` 밀리초 = 60초)를 넘지 않습니다. Gemini 클라이언트는 ``Retry-After`` 헤더를 참조하지 않습니다.
스트리밍 요청에서는 초기 연결만 재시도 대상이며, 응답 본문 수신이 시작된 이후 발생한 오류는 즉시 전파됩니다.

.. note::
   기본 설정(최대 10회, 기준 2초, 대기 1회당 최대 60초)에서 한 번의 모델 호출이 대기하는 시간은 9회의 재시도분 ``2 + 4 + 8 + 16 + 32 + 4 × 60 = 302초(약 5분)`` 입니다(지터 제외). 15.10.0까지는 대기 시간에 상한이 없어 같은 설정에서 ``1022초(약 17분)`` 였습니다. 이는 대기 시간만이며, 각 시도에는 추가로 최대 ``rag.llm.gemini.timeout`` 만큼의 시간이 걸립니다. AI 검색 모드에서 질문 1회는 의도 분석, 평가, 응답 생성 등 여러 모델 호출을 순서대로 수행하며, 각 호출에 대기 시간이 각각 적용됩니다. 레이턴시를 더 엄격하게 제어하려면 ``rag.llm.gemini.retry.max`` 또는 ``rag.llm.gemini.retry.max.delay.ms`` 를 작게 설정하십시오.

프롬프트 타입별 설정
====================

|Fess|\ 에서는 프롬프트 종류별로 LLM 파라미터를 세밀하게 설정할 수 있습니다.
프롬프트 타입별 설정은 ``fess_config.properties``\ 에 기술합니다.

설정 형식
---------

::

    rag.llm.gemini.{promptType}.temperature
    rag.llm.gemini.{promptType}.max.tokens
    rag.llm.gemini.{promptType}.thinking.budget
    rag.llm.gemini.{promptType}.context.max.chars

이용 가능한 프롬프트 타입
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 프롬프트 타입
     - 설명
   * - ``intent``
     - 사용자의 의도를 판정하는 프롬프트
   * - ``evaluation``
     - 문서의 관련성을 평가하는 프롬프트
   * - ``unclear``
     - 질문이 불명확한 경우의 프롬프트
   * - ``noresults``
     - 검색 결과가 없을 경우의 프롬프트
   * - ``docnotfound``
     - 문서를 찾을 수 없을 경우의 프롬프트
   * - ``answer``
     - 응답 생성 프롬프트
   * - ``summary``
     - 요약 생성 프롬프트
   * - ``searchsummary``
     - AI 요약( :ref:`rag-summary` 참조)
   * - ``faq``
     - FAQ 생성 프롬프트
   * - ``direct``
     - 직접 응답 프롬프트
   * - ``queryregeneration``
     - 쿼리 재생성 프롬프트

프롬프트 타입별 기본값
----------------------

각 프롬프트 타입의 기본값은 다음과 같습니다. 설정되지 않은 경우 이 값이 사용됩니다.

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20

   * - 프롬프트 타입
     - temperature
     - max.tokens
     - thinking.budget
   * - ``intent``
     - ``0.1``
     - ``512``
     - ``0``
   * - ``evaluation``
     - ``0.1``
     - ``256``
     - ``0``
   * - ``unclear``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``noresults``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``docnotfound``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``direct``
     - ``0.7``
     - ``2048``
     - ``0``
   * - ``faq``
     - ``0.7``
     - ``2048``
     - ``0``
   * - ``answer``
     - ``0.5``
     - ``8192``
     - ``0``
   * - ``summary``
     - ``0.3``
     - ``4096``
     - ``0``
   * - ``searchsummary``
     - ``0.3``
     - ``4096``
     - ``0``
   * - ``queryregeneration``
     - ``0.3``
     - ``256``
     - ``0``

설정 예
-------

::

    # 응답 생성의 temperature 설정
    rag.llm.gemini.answer.temperature=0.7

    # 요약 생성의 최대 토큰 수
    rag.llm.gemini.summary.max.tokens=2048

    # 응답 생성의 컨텍스트 최대 문자 수
    rag.llm.gemini.answer.context.max.chars=16000

    # 요약 생성의 컨텍스트 최대 문자 수
    rag.llm.gemini.summary.context.max.chars=16000

    # FAQ 생성의 컨텍스트 최대 문자 수
    rag.llm.gemini.faq.context.max.chars=10000

.. note::
   ``context.max.chars``\ 의 기본값은 프롬프트 타입에 따라 다릅니다.
   ``answer``\ 와 ``summary``\ 는 16000, ``faq``\ 는 10000, 기타 프롬프트 타입은 10000입니다.

사고 모델 지원
==============

Gemini에서는 사고 모델(Thinking Model)을 지원합니다.
사고 모델을 사용하면 모델이 응답을 생성하기 전에 내부적인 추론 프로세스를 실행하여 더 정확한 응답을 생성할 수 있습니다.

사고 버짓은 프롬프트 타입별로 ``fess_config.properties``\ 에서 설정합니다. |Fess|\ 는 요청 시 ``rag.llm.gemini.{promptType}.thinking.budget``\ 의 정수 값(토큰 수)을 해석된 모델 세대에 따라 적절한 API 필드로 자동 변환합니다.

::

    # 응답 생성 시 사고 버짓 설정
    rag.llm.gemini.answer.thinking.budget=1024

    # 요약 생성 시 사고 버짓 설정
    rag.llm.gemini.summary.thinking.budget=1024

모델 세대별 매핑
----------------

- **Gemini 2.x** (예: ``gemini-2.5-flash``): 설정한 정수 값을 그대로 ``thinkingConfig.thinkingBudget``\ 으로 전송합니다. ``0``\ 을 지정하면 사고가 완전히 비활성화됩니다.
- **Gemini 3.x** (예: ``gemini-3.1-flash-lite-preview``): 정수 값을 ``thinkingConfig.thinkingLevel``\ 의 열거 값(``MINIMAL`` / ``LOW`` / ``MEDIUM`` / ``HIGH``)으로 버킷화하여 전송합니다.

Gemini 3.x의 버킷 매핑은 다음과 같습니다:

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - 버짓 값
     - thinkingLevel
     - 비고
   * - ``<=0``
     - ``MINIMAL`` 또는 ``LOW``
     - Flash / Flash-Lite 모델에서는 ``MINIMAL``, ``MINIMAL``\ 을 지원하지 않는 Pro 계열 모델(``gemini-3-pro`` / ``gemini-3.1-pro``)에서는 ``LOW``
   * - ``<=4096``
     - ``MEDIUM``
     -
   * - ``>4096``
     - ``HIGH``
     -

.. note::
   Gemini 3.x는 어떤 버킷에서도 일정한 사고 토큰을 반드시 소비합니다(``thinkingLevel=MINIMAL``\ 에서도 수백 토큰을 소비할 수 있습니다).
   이 때문에, |Fess|\ 는 Gemini 3.x 모델 사용 시 기본 ``maxOutputTokens``\ 에 대해 자동으로 추가 헤드룸(1024 토큰)을 더하여 ``finishReason=MAX_TOKENS``\ 에 의한 응답 절단을 방지합니다.
   Gemini 2.x에서는 ``thinkingBudget=0``\ 으로 사고 자체가 비활성화되므로 헤드룸의 추가는 수행하지 않습니다.

.. note::
   사고 버짓을 크게 설정하면 응답 시간이 길어질 수 있습니다.
   용도에 따라 적절한 값을 설정하십시오.

JVM 옵션 설정
=============

보안상의 이유로, API 키는 설정 파일이 아닌 환경 변수 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY``\ 로 설정하는 것을 권장합니다. ``-Dfess.config.rag.llm.gemini.api.key`` JVM 옵션으로 전달하면 값이 프로세스 목록(``ps`` 와 ``docker top``)에 표시되고 시작할 때 경고가 출력됩니다. 환경 변수 이름 규칙은 :ref:`config-env-override` 를 참조하십시오.

Docker 환경
-----------

|Fess| 공식의 `docker-fess <https://github.com/codelibs/docker-fess>`__\ 에는 Gemini용 오버레이 ``compose-gemini.yaml``\ 이 동봉되어 있습니다. 최소 절차는 다음과 같습니다.

::

    export GEMINI_API_KEY="AIzaSy..."
    docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-gemini.yaml up -d

``compose-gemini.yaml``\ 을 바탕으로 API 키를 환경 변수로 전달하도록 고친 예(동등한 구성을 직접 작성할 때의 참고):

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-gemini:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.gemini.model=${GEMINI_MODEL:-gemini-3.1-flash-lite-preview} -Dfess.system.rag.llm.name=gemini"
          - "FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=${GEMINI_API_KEY:-}"

요점:

- ``FESS_PLUGINS=fess-llm-gemini:15.11.0``\ 으로 ``run.sh``\ 가 플러그인 JAR을 자동으로 가져와 ``app/WEB-INF/plugin/``\ 에 배치합니다
- ``-Dfess.config.rag.chat.enabled=true``\ 로 AI 검색 모드를 활성화
- 환경 변수 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY``\ 로 API 키, ``-Dfess.config.rag.llm.gemini.model=...``\ 로 모델 지정
- ``-Dfess.system.rag.llm.name=gemini``\ 는 OpenSearch에 값이 아직 기록되지 않은 첫 시작 시에만 기본값으로 적용됩니다. 시작 후에는 관리 화면 "시스템 > 일반"의 LLM 섹션에서도 변경할 수 있습니다

프록시 경유로 인터넷에 접속하는 경우, |Fess|\ 의 ``http.proxy.*`` 설정을 ``FESS_JAVA_OPTS`` 경유로 지정하십시오(후술하는 "HTTP 프록시 경유 사용" 참조).

systemd 환경
------------

``/etc/sysconfig/fess``\ (또는 ``/etc/default/fess``)에 추가합니다. API 키 행은 ``export`` 없이 작성합니다(SysV init 스크립트로 시작하는 경우 등의 주의 사항은 :ref:`config-env-override` 를 참조하십시오).

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=gemini"
    FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=AIzaSy...

HTTP 프록시 경유 사용
=====================

Gemini 클라이언트는 |Fess| 전체의 HTTP 프록시 설정을 공유합니다. ``fess_config.properties``\ 에서 다음 프로퍼티를 지정하십시오.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``http.proxy.host``
     - 프록시 호스트 이름(빈 문자열이면 프록시를 사용하지 않음)
     - ``""``
   * - ``http.proxy.port``
     - 프록시 포트 번호
     - ``8080``
   * - ``http.proxy.username``
     - 프록시 인증의 사용자 이름(선택 사항. 지정하면 Basic 인증이 활성화됨)
     - ``""``
   * - ``http.proxy.password``
     - 프록시 인증의 비밀번호
     - ``""``

Docker 환경에서는 ``FESS_JAVA_OPTS``\ 에 다음과 같이 지정합니다::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

.. note::
   이 설정은 크롤러 등 |Fess| 전체의 HTTP 액세스에도 영향을 미칩니다.
   기존의 Java 시스템 프로퍼티(``-Dhttps.proxyHost`` 등)는 Gemini 클라이언트에서는 참조되지 않습니다.

.. _gemini-vertex-adc:

ADC 인증으로 Vertex AI 사용
===========================

조직 정책상 API 키를 만들 수 없는 경우 등에는 ``rag.llm.gemini.auth.type=adc`` 를 설정하면 Application Default Credentials(ADC)로 인증하여 Vertex AI의 Gemini를 호출할 수 있습니다. 프롬프트, 사고 설정, 스트리밍은 API 키를 사용할 때와 같습니다.

.. note::
   이 기능은 Google 문서에 따라 구현되었지만, 실제 Google Cloud 서비스에서는 동작을 확인하지 않았습니다.

``system.properties``:

::

    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    rag.chat.enabled=true
    rag.llm.gemini.auth.type=adc
    rag.llm.gemini.vertex.project=my-project
    rag.llm.gemini.vertex.location=global
    rag.llm.gemini.model=gemini-3.5-flash-lite

인증 정보
---------

인증 정보는 다음 순서로 찾으며, 처음 발견한 것을 사용합니다.

1. ``rag.llm.gemini.adc.credentials.file`` 에 지정한 파일
2. 환경 변수 ``GOOGLE_APPLICATION_CREDENTIALS`` 에 지정한 파일
3. ``gcloud auth application-default login`` 이 만드는 파일( |Fess| 를 실행하는 OS 사용자의 것)
4. 메타데이터 서버(Compute Engine, GKE, Cloud Run에 연결한 서비스 계정)

``service_account`` 와 ``authorized_user`` 파일을 지원합니다. ``external_account`` (Workload Identity Federation)와 ``impersonated_service_account`` 는 지원하지 않습니다. 지정한 파일이 없거나 사용할 수 없으면 다음 후보로 넘어가지 않고 오류가 됩니다. Docker에서는 파일을 읽기 전용으로 마운트하고, 컨테이너 안의 경로를 ``GOOGLE_APPLICATION_CREDENTIALS`` 에 지정합니다.

프로젝트는 ``rag.llm.gemini.vertex.project`` , 환경 변수 ``GOOGLE_CLOUD_PROJECT`` , 인증 정보의 프로젝트 순으로 결정됩니다. 위치는 ``rag.llm.gemini.vertex.location`` , 환경 변수 ``GOOGLE_CLOUD_LOCATION`` 순으로 참조하며, 둘 다 없으면 ``global`` 입니다.

Google Cloud 측 준비
--------------------

- 대상 프로젝트에서 Vertex AI API( ``aiplatform.googleapis.com`` )를 활성화합니다
- 인증에 사용하는 계정에 Vertex AI 사용자( ``roles/aiplatform.user`` ) 역할을 부여합니다
- 인증 정보 파일에 ``quota_project_id`` 가 있으면 해당 프로젝트의 ``serviceusage.services.use`` 권한도 필요합니다

동작
----

- 엔드포인트 호스트는 위치가 ``global`` 이면 ``aiplatform.googleapis.com`` , ``us`` 와 ``eu`` 이면 ``aiplatform.<location>.rep.googleapis.com`` , 그 밖에는 ``<location>-aiplatform.googleapis.com`` 입니다. 사용할 모델이 해당 위치에서 제공되는지 확인하십시오
- 가용성 확인은 Vertex AI나 토큰 발급처를 호출하지 않고, 인증 정보의 출처, 프로젝트, 위치가 갖추어졌는지 확인합니다(인증 정보 파일이 없으면 메타데이터 서버에 문의합니다). 잘못된 인증 정보나 권한 부족은 첫 요청에서 ``auth_error`` 가 됩니다
- 콘텐츠 청크 임베딩에는 ``auth.type`` 이 적용되지 않으며 API 키가 필요합니다

모델 선택 가이드
================

사용 목적에 맞는 모델 선택 지침입니다.

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - 모델
     - 속도
     - 품질
     - 용도
   * - ``gemini-3.5-flash-lite``
     - 고속
     - 높음
     - 경량·저비용(기본값, ``thinkingLevel=MINIMAL`` 지원)
   * - ``gemini-3-flash-preview``
     - 고속
     - 최고
     - 일반적인 용도(``thinkingLevel=MINIMAL`` 지원)
   * - ``gemini-3.1-pro`` / ``gemini-3-pro``
     - 중속
     - 최고
     - 복잡한 추론(``MINIMAL`` 미지원·최소 ``LOW``)
   * - ``gemini-2.5-flash``
     - 고속
     - 높음
     - 안정 버전, 비용 중시
   * - ``gemini-2.5-pro``
     - 중속
     - 높음
     - 안정 버전, 긴 컨텍스트

컨텍스트 윈도우
---------------

Gemini 모델은 매우 긴 컨텍스트 윈도우를 지원합니다:

- **Gemini 3 Flash / 2.5 Flash**: 최대 100만 토큰
- **Gemini 3.1 Pro / 2.5 Pro**: 최대 100만 토큰(3.1 Pro) / 200만 토큰(2.5 Pro)

이 특징을 활용하여 더 많은 검색 결과를 컨텍스트에 포함할 수 있습니다.

::

    # 더 많은 문서를 컨텍스트에 포함(fess_config.properties에 설정)
    rag.llm.gemini.answer.context.max.chars=20000

비용 기준
---------

Google AI API는 사용량에 따라 요금이 부과됩니다(무료 할당량 있음).

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - 모델
     - 입력(100만 문자)
     - 출력(100만 문자)
   * - Gemini 3 Flash Preview
     - $0.50
     - $3.00
   * - Gemini 3.1 Pro Preview
     - $2.00
     - $12.00
   * - Gemini 2.5 Flash
     - $0.075
     - $0.30
   * - Gemini 2.5 Pro
     - $1.25
     - $5.00

.. note::
   최신 가격 및 무료 할당량 정보는 `Google AI Pricing <https://ai.google.dev/pricing>`__\ 에서 확인하십시오.

동시 요청 제어
==============

|Fess|\ 에서는 Gemini로의 동시 요청 수를 제어할 수 있습니다.
``fess_config.properties``\ 에서 다음 프로퍼티를 설정하십시오.

::

    # 최대 동시 요청 수(기본값: 5)
    rag.llm.gemini.max.concurrent.requests=5

이 설정을 통해 Google AI API로의 과도한 요청을 방지하고 레이트 제한 오류를 회피할 수 있습니다.

무료 할당량 제한(참고)
----------------------

Google AI API에는 무료 할당량이 있지만 다음 제한이 있습니다:

- 요청/분: 15 RPM
- 토큰/분: 100만 TPM
- 요청/일: 1,500 RPD

무료 할당량을 사용하는 경우 ``rag.llm.gemini.max.concurrent.requests``\ 를 낮게 설정하는 것을 권장합니다.

문제 해결
=========

인증 오류
---------

**증상**: API 키 관련 오류 발생

**확인 사항**:

1. API 키가 올바르게 설정되었는지 확인
2. API 키가 Google AI Studio에서 유효한지 확인
3. API 키에 필요한 권한이 있는지 확인
4. API가 프로젝트에서 활성화되어 있는지 확인
5. ``auth.type=adc`` 인 경우 인증 정보, IAM 역할, ``vertex.project`` 를 확인(로그에 ``[LLM:GEMINI] Could not obtain a Google access token.`` 이 출력됩니다)

레이트 제한 오류
----------------

**증상**: "429 Resource has been exhausted" 오류 발생

**해결 방법**:

1. ``fess_config.properties``\ 에서 동시 요청 수를 줄이기::

    rag.llm.gemini.max.concurrent.requests=3

2. 몇 분 후 재시도
3. 필요 시 쿼터 증가 요청

리전 제한
---------

**증상**: 서비스를 사용할 수 없다는 오류

**확인 사항**:

Google AI API는 일부 지역에서만 사용 가능합니다. 지원되는 지역에 대해서는
Google 문서를 확인하십시오.

타임아웃
--------

**증상**: 요청이 타임아웃됨

**해결 방법**:

1. 타임아웃 시간 연장::

    rag.llm.gemini.timeout=120000

2. Flash 모델(더 빠름) 사용 검토

디버그 설정
-----------

문제를 조사할 때는 |Fess|\ 의 로그 레벨을 조정하여 Gemini 관련 상세 로그를 출력할 수 있습니다.

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.gemini" level="DEBUG"/>

보안 관련 주의사항
==================

Google AI API를 사용할 때는 다음 보안 사항에 주의하십시오.

1. **데이터 프라이버시**: 검색 결과의 내용이 Google 서버로 전송됩니다
2. **API 키 관리**: 키 유출은 부정 사용으로 이어집니다
3. **규정 준수**: 기밀 데이터를 포함하는 경우 조직의 정책 확인
4. **이용 약관**: Google 이용 약관 및 Acceptable Use Policy 준수

참고 정보
=========

- `Google AI for Developers <https://ai.google.dev/>`__
- `Google AI Studio <https://aistudio.google.com/>`__
- `Gemini API Documentation <https://ai.google.dev/docs>`__
- `Google AI Pricing <https://ai.google.dev/pricing>`__
- :doc:`llm-overview` - LLM 통합 개요
- :doc:`rag-chat` - AI 검색 모드 기능 상세
- :doc:`rank-fusion` - 하이브리드 검색: 키워드 검색과 시맨틱(벡터) 검색 결합
- :doc:`../user/chat-search` - AI 검색 모드 사용법(최종 사용자 가이드)
