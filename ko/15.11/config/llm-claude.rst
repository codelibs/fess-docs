=====================================
Anthropic Claude 설정 (AI 검색 / RAG)
=====================================

개요
====

이 페이지에서는 |Fess| 가 Anthropic Claude를 **AI 검색 모드(RAG: Retrieval-Augmented Generation)** 와 :ref:`AI 요약 <rag-summary>` 에 사용할 수 있도록 ``fess-llm-claude`` 플러그인을 설정하는 방법을 설명합니다. 플러그인은 Anthropic의 Messages API를 호출합니다. 임베딩(시맨틱 검색) 기능은 제공하지 않습니다.

지원 모델
---------

사용할 모델은 ``rag.llm.claude.model`` 에 모델 ID로 지정합니다. 예:

- ``claude-haiku-5-5`` - 기본값
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   사용 가능한 모델은 Anthropic의 모델 목록에서 확인하십시오. 기본값이 아닌 모델은 :ref:`사고 설정 <claude-thinking>` 을 변경해야 할 수 있습니다.

전제 조건
=========

Claude를 사용하기 전에 다음을 준비하십시오.

1. **Anthropic 계정**: `Claude Developer Platform <https://platform.claude.com/>`__ 에서 계정을 생성
2. **API 키**: `Get your API key <https://platform.claude.com/docs/en/get-api-key>`__ 의 절차에 따라 키를 생성

.. warning::
   API 키는 기밀 정보입니다. 버전 관리 시스템에 커밋하지 말고 안전하게 관리하십시오.

플러그인 설치
=============

Claude 연동 기능은 플러그인으로 제공됩니다.

1. ``fess-llm-claude-15.11.0.jar`` 를 다운로드합니다
2. |Fess| 의 ``app/WEB-INF/plugin/`` 디렉터리에 JAR 파일을 배치합니다::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. |Fess| 를 재시작합니다

.. note::
   플러그인 버전은 |Fess| 본체 버전과 맞추십시오.

기본 설정
=========

``system.properties``\ (관리 화면 > 시스템 > 일반 에서도 설정 가능):

::

    # LLM 프로바이더를 Claude로 설정
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # AI 검색 모드 기능 활성화
    rag.chat.enabled=true

    # Claude API 키
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # 사용할 모델
    rag.llm.claude.model=claude-haiku-5-5

설정 항목
=========

``rag.llm.name`` 이외의 설정은 모두 ``fess_config.properties`` 에 지정합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 속성
     - 설명
     - 기본값
   * - ``rag.llm.claude.api.key``
     - Claude API 키(필수)
     - ``""``
   * - ``rag.llm.claude.api.url``
     - API 기본 URL( ``/v1/messages`` 등이 덧붙습니다)
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - 사용할 모델 ID
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - 요청 타임아웃(밀리초)
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - ``anthropic-version`` 헤더 값. ``2026-10-21`` 이후를 지정하면 API가 ``temperature`` 를 받지 않으므로 ``temperature`` 를 설정하지 마십시오
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - 최대 토큰 수가 지정되지 않은 요청에 사용하는 값
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - ``thinking.type`` 값( :ref:`claude-thinking` )
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - HTTP 요청의 최대 시도 횟수(첫 시도 포함)
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - 지수 백오프의 기준 지연 시간(밀리초)
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - 가용성 확인 간격(초)
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - 최대 동시 요청 수
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - 동시 요청 대기 타임아웃(밀리초)
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - 평가 시 최대 관련 문서 수
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - 평가 시 문서 설명의 최대 문자 수
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - 대화 이력의 최대 문자 수
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - 어시스턴트 메시지의 최대 문자 수
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - 어시스턴트 요약의 최대 문자 수
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - 의도 판정 시 최대 이력 메시지 수
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - 의도 판정 시 최대 이력 문자 수
     - ``5000``

프롬프트 타입별 설정
====================

프롬프트 타입별로 ``fess_config.properties`` 에서 다음 값을 설정할 수 있습니다.

- ``rag.llm.claude.{promptType}.temperature`` - 설정한 경우에만 전송합니다. 현재의 Claude 모델은 기본값이 아닌 값을 거부하므로 보통은 설정하지 마십시오
- ``rag.llm.claude.{promptType}.max.tokens`` - 최대 토큰 수
- ``rag.llm.claude.{promptType}.context.max.chars`` - 컨텍스트의 최대 문자 수(기본값: ``answer`` 와 ``summary`` 는 ``16000`` , 그 외는 ``10000`` )

``max.tokens`` 의 기본값은 다음과 같습니다.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - 프롬프트 타입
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

``searchsummary`` 는 :ref:`AI 요약 <rag-summary>` 에서 사용합니다. AI 요약의 최대 토큰 수는 |Fess| 본체의 ``rag.summary.max.tokens`` (기본값 ``2048`` )가 상한입니다.

.. _claude-thinking:

사고(thinking) 설정
===================

최신 Claude 모델은 기본적으로 사고를 수행하며, 사고 토큰은 최대 토큰 수에 포함됩니다. 플러그인은 기본적으로 ``thinking: {"type": "disabled"}`` 를 전송합니다. ``disabled`` 를 받지 않는 모델은 HTTP 400을 반환하므로 모델에 맞게 설정하십시오. 이 값은 모든 프롬프트 타입에 적용됩니다.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 모델
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` (기본값)
   * - ``claude-sonnet-5-5``
     - ``between_tools`` (사고를 끕니다. 이 모델에서만 지정할 수 있습니다)
   * - ``claude-sonnet-5-6`` , ``claude-opus-5-6`` , ``claude-opus-5-5`` , ``claude-fable-5-2`` 등 ``disabled`` 를 받지 않는 모델
     - ``adaptive`` 또는 빈 값( ``thinking`` 을 전송하지 않음)

사고가 수행되는 경우에는 답변이 중간에 끊기지 않도록 ``{promptType}.max.tokens`` (AI 요약은 ``rag.summary.max.tokens`` 도)를 늘리십시오. 사고 내용은 사용자에게 표시되지 않습니다.

재시도 동작
===========

``429`` , ``500`` , ``502`` , ``503`` , ``504`` , ``529`` 응답은 첫 시도를 포함해 ``rag.llm.claude.retry.max`` 회까지 지수 백오프(지터 포함)로 재시도합니다. ``Retry-After`` 헤더(초)가 있으면 그 값을 우선합니다(최대 60초). 연결 오류와 타임아웃은 재시도하지 않습니다. 스트리밍에서는 응답 본문 수신이 시작되기 전만 대상입니다.

JVM 옵션 설정
=============

API 키는 파일이 아니라 환경 변수 ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` 로 설정하는 것을 권장합니다. 환경 변수 이름을 만드는 방법은 :ref:`config-env-override` 를 참조하십시오.

Docker 환경
-----------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

Claude용 Compose 오버레이 파일은 없으므로 위의 설정을 ``compose.yaml`` 에 추가합니다. ``-Dfess.system.rag.llm.name=claude`` 는 아직 값이 저장되지 않은 첫 기동 시의 기본값입니다. 기동 후에는 관리 화면 "시스템 > 일반"에서도 변경할 수 있습니다.

systemd 환경
------------

``/etc/sysconfig/fess`` (또는 ``/etc/default/fess`` )에 추가합니다. API 키 행은 ``export`` 를 붙이지 않고 작성합니다.

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

HTTP 프록시 경유 사용
=====================

Claude 클라이언트는 |Fess| 전체의 HTTP 프록시 설정( ``http.proxy.host`` , ``http.proxy.port`` , ``http.proxy.username`` , ``http.proxy.password`` )을 사용합니다. Docker 환경에서는 ``FESS_JAVA_OPTS`` 에 다음과 같이 지정합니다::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

문제 해결
=========

AI 검색 모드를 사용할 수 없음
-----------------------------

다음을 확인하십시오.

1. ``fess-llm-claude`` 플러그인이 설치되어 있음
2. ``rag.llm.name=claude`` 가 설정되어 있음
3. ``rag.chat.enabled=true`` 가 설정되어 있음
4. ``rag.llm.claude.api.key`` 가 설정되어 있음

API 오류
--------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 오류(HTTP 상태)
     - 확인 사항
   * - ``auth_error`` (401, 403)
     - API 키가 올바르고 유효한지
   * - ``model_not_found`` (404)
     - ``rag.llm.claude.model`` 의 모델 ID
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` 이 모델에 맞는지, ``temperature`` 를 설정하지 않았는지
   * - ``rate_limit`` (429)
     - ``rag.llm.claude.max.concurrent.requests`` 를 줄임
   * - ``timeout``
     - ``rag.llm.claude.timeout`` 을 늘림

자세한 내용은 로그의 ``[LLM:CLAUDE] API error.`` 를 확인하십시오.

답변이 중간에 끊김
------------------

로그에 ``[LLM:CLAUDE] Stream finished abnormally`` 또는 ``Chat finished abnormally`` 와 ``stopReason=max_tokens`` 가 출력되면 해당 ``{promptType}.max.tokens`` 를 늘리십시오.

디버그 설정
-----------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

보안 관련 주의사항
==================

1. **데이터 프라이버시**: 질문, 대화 이력, 검색 결과의 내용이 Anthropic 서버로 전송됩니다
2. **API 키 관리**: 키가 유출되면 부정 사용으로 이어집니다
3. **컴플라이언스**: 기밀 데이터를 포함하는 경우 조직의 정책을 확인하십시오

참고 정보
=========

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - LLM 통합 개요
- :doc:`rag-chat` - AI 검색 모드 기능 상세
- :doc:`../user/chat-search` - AI 검색 모드 사용 방법
