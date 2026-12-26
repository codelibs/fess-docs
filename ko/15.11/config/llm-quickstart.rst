===========================================
Docker로 시작하는 AI 검색 빠른 시작
===========================================

.. note::

   이 기능은 Experimental(실험적) 기능입니다. 향후 호환되지 않게 변경되거나 제거될 수 있습니다( :doc:`experimental-features` 참조). 문제가 있으면 포럼 등을 통해 알려 주세요.

개요
====

이 페이지는 Docker Compose로 실행 중인 |Fess| 에서 AI 검색 모드(RAG)를 켜는 가장 짧은 절차입니다.
`docker-fess <https://github.com/codelibs/docker-fess>`__ 가 Ollama, OpenAI, Google Gemini용으로 제공하는 오버레이 Compose 파일을 사용합니다.
AI 검색 모드는 기본적으로 비활성화되어 있습니다(``rag.chat.enabled=false``). 오버레이 파일이 이를 활성화합니다.

이 페이지에는 시작하는 데 필요한 내용만 실었습니다.
각 설정의 자세한 내용은 :doc:`llm-overview`, :doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini` 를 참조하세요.
Docker를 사용하지 않고 도입하는 경우는 :doc:`llm-overview` 를 참조하세요.
접근 제어에 대해서는 :doc:`rag-chat` 을 참조하세요.

사전 준비
=========

- Docker Compose로 시작한 |Fess| 와, 한 번 이상 완료된 크롤링(:doc:`../install/install-docker`)
- OpenAI API 키, Gemini API 키, 또는 Ollama를 실행할 수 있는 호스트 중 하나(동봉된 Ollama용 파일은 NVIDIA GPU를 전제로 합니다)
- ``maven.codelibs.org`` 에 접속할 수 있는 네트워크(컨테이너가 시작될 때 이곳에서 플러그인을 다운로드합니다)

단계 1: 오버레이 파일 선택
==========================

각 오버레이 파일은 ``fess01`` 에 ``fess-llm-*`` 플러그인을 하나 추가하고, 해당 LLM에 대한 연결을 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - 오버레이 파일
     - 플러그인(``FESS_PLUGINS``)
     - ``rag.llm.name``
     - 준비할 것
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai`` (파일이 설정함)
     - 환경 변수 ``OPENAI_API_KEY``. ``OPENAI_MODEL`` 은 선택 사항입니다
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini`` (파일이 설정함)
     - 환경 변수 ``GEMINI_API_KEY``. ``GEMINI_MODEL`` 은 선택 사항입니다
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama`` (기본값이며 파일은 설정하지 않음)
     - ``ollama01`` 컨테이너에 받아 둔 모델(단계 2)

Amazon Bedrock과 Anthropic Claude용 오버레이 파일은 없습니다. :doc:`llm-bedrock` 또는 :doc:`llm-claude` 를 참조하세요.

모든 오버레이 파일은 ``FESS_JAVA_OPTS`` 에 ``-Dfess.config.rag.chat.enabled=true`` 도 설정합니다.
OpenAI와 Gemini에서는 API 키를 환경 변수 ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` 또는 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 로 전달하므로(|Fess| 15.10 이상), 키가 프로세스 목록에 나타나지 않습니다.
Ollama에서는 ``fess01`` 컨테이너 안의 ``localhost`` 가 컨테이너 자기 자신이므로, 파일이 ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434`` 를 설정합니다.

플러그인을 가져오는 곳
----------------------

플러그인 이름은 아티팩트 이름이며, ``FESS_PLUGINS`` 에는 ``<아티팩트 이름>:<버전>`` 을 지정합니다. 예: ``fess-llm-openai:15.11.0``.
컨테이너가 시작되면 docker-fess의 엔트리포인트가
``https://maven.codelibs.org/release/org/codelibs/fess/<아티팩트 이름>/<버전>/<아티팩트 이름>-<버전>.jar``
을 다운로드하고, SHA-1 체크섬을 확인한 뒤, |Fess| 가 시작되기 전에 설치합니다.
|Fess| 와 같은 마이너 버전을 사용하세요.

Docker를 사용하지 않는 경우, [시스템] > [플러그인] 화면에 ``plugin.repositories`` 의 리포지토리(기본값은 ``maven.codelibs.org``, Maven Central, ``https://fess.codelibs.org/plugin/artifacts.yaml``)에서 찾은 플러그인이 표시됩니다.
이름이 ``fess-llm`` 으로 시작하는 플러그인은 LLM 플러그인으로 취급됩니다.

단계 2: 시작
============

OpenAI 예시입니다(Gemini는 ``compose-gemini.yaml`` 과 ``GEMINI_API_KEY`` 를 사용하며 절차는 같습니다).

::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama 예시입니다.

::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` 은 모델을 설정하지 않으므로 |Fess| 는 기본값인 ``gemma4:e4b`` 를 사용합니다.
Ollama 클라이언트는 설정한 모델이 Ollama가 반환하는 목록(``/api/tags``)에 있을 때만 사용 가능하다고 판단하며, 기본적으로 60초마다 확인합니다(``rag.llm.ollama.availability.check.interval``).
따라서 모델 받기(pull)가 끝나고 1분 정도 지나면 AI 검색 모드를 사용할 수 있게 됩니다.
다른 모델을 사용하려면 그 모델을 받은 뒤 ``FESS_JAVA_OPTS`` 에 ``-Dfess.config.rag.llm.ollama.model=<모델 이름>`` 을 추가하세요.
파일의 ``ollama01`` 서비스는 NVIDIA GPU를 하나 요청합니다. GPU가 없는 환경에 대해서는 :doc:`../install/install-docker` 를 참조하세요.

``ps``, ``logs``, ``down`` 같은 이후의 명령에도 같은 3개의 파일을 지정하세요.

단계 3: 확인
============

1. ``http://localhost:8080/`` 을 엽니다. 탐색 바에 [AI 검색]이 표시되며, 이를 누르면 채팅 페이지(``/chat``)가 열립니다
2. 크롤링한 문서로 답할 수 있는 질문을 합니다. 답변은 근거가 된 문서와 함께 표시됩니다

화면을 사용하지 않고 확인하려면 ``GET /api/v2/ui/config`` 가 반환하는 ``response.features.rag_chat_enabled`` 를 확인합니다. 해당 사용자가 채팅을 사용할 수 있으면 ``true`` 입니다.

플러그인이 설치되었는지 확인하려면 컨테이너 로그를 검색합니다.

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` 가 출력되면 플러그인이 설치된 것입니다.
``[LLM] LlmClient not found`` 가 계속 나타나면 ``rag.llm.name`` 이 설치한 플러그인과 일치하지 않는 것입니다.
``rag.llm.name`` 의 기본값은 ``ollama`` 이므로 다른 프로바이더에서는 ``rag.llm.name`` 을 설정해야 합니다(OpenAI와 Gemini 오버레이 파일은 이를 설정합니다).

OpenAI 호환 서버 사용하기
=========================

``fess-llm-openai`` 플러그인은 OpenAI가 아닌, OpenAI 호환 API를 제공하는 서버와도 통신할 수 있습니다.
``rag.llm.openai.api.url`` 이 그 서버의 기본 URL을 가리키도록 설정하세요.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 설정
     - 의미
   * - ``rag.llm.openai.api.url``
     - 기본 URL. 기본값은 ``https://api.openai.com/v1`` 입니다. 서버가 버전 경로(``/v1`` 등)를 요구하면 포함하고, 플러그인이 경로를 그대로 이어 붙이므로 URL을 ``/`` 로 끝내지 마세요
   * - ``rag.llm.openai.api.key``
     - 비어 있으면 안 됩니다. 비어 있으면 플러그인이 사용할 수 없다고 보고합니다. 값은 ``Authorization: Bearer <key>`` 로 전송됩니다
   * - ``rag.llm.openai.model``
     - 서버가 기대하는 모델 이름. 기본값이 OpenAI의 모델 이름이므로 명시적으로 설정하세요
   * - ``rag.llm.name``
     - ``openai``

AI 검색 모드에서 플러그인은 ``rag.llm.openai.api.url`` 아래의 다음 두 경로를 호출합니다.

- 가용성 확인을 위한 ``GET /models``. 서버는 ``2xx`` 상태로 응답해야 합니다
- 스트리밍 여부와 관계없이 답변을 위한 ``POST /chat/completions``

URL에 ``user:password@host`` 형식의 인증 정보를 포함해서는 안 됩니다.
플러그인은 이러한 URL을 거부하고 오류를 로그에 남깁니다.
키는 ``rag.llm.openai.api.key`` 로 전달하세요. 인증이 필요한 프록시를 경유하는 경우에는 ``http.proxy.*`` 를 설정하세요.

서버가 스트리밍 요청의 ``stream_options`` 필드를 거부하는 경우 ``rag.llm.openai.stream.include.usage=false`` 를 설정하세요( :doc:`llm-openai` 참조).

Docker Compose에서는 오버레이 파일이 설정한 ``FESS_JAVA_OPTS`` 나 ``FESS_PLUGINS`` 같은 변수가, 같은 변수를 설정하는 이후의 파일에 의해 병합되지 않고 대체됩니다.
모든 옵션을 담은 다음 내용을 파일(여기서는 ``compose-compatible.yaml``)로 저장하세요.
API 키는 비어 있지 않은 문자열이어야 합니다.
서버가 키를 확인하지 않는 경우에도 임의의 자리 표시자 값이면 충분하지만, 값은 설정되어 있어야 합니다.

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

``compose-openai.yaml`` 대신 이 파일을 지정합니다.

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

서버가 Docker와 같은 호스트에서 실행되는 경우, URL의 ``localhost`` 는 호스트가 아니라 ``fess01`` 컨테이너를 가리킵니다.

비활성화하기
============

AI 검색 모드는 ``rag.chat.enabled=true`` 가 아니면 꺼져 있으므로, 오버레이 파일 없이 시작하면 꺼진 상태로 유지됩니다.
컨테이너를 다시 만들 때 [시스템] > [일반] 화면에서 변경한 설정이 어떻게 되는지는 :doc:`../install/install-docker` 를 참조하세요.

다음에 읽을 내용
================

- :doc:`llm-overview` - 프로바이더, 플러그인 도입, 공통 설정
- :doc:`rag-chat` - AI 검색 모드의 동작 방식과 채팅의 접근 제어
- :doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini`, :doc:`llm-bedrock`, :doc:`llm-claude` - 프로바이더별 설정
- :doc:`experimental-features` - Experimental의 의미와 그 밖의 Experimental 기능
- :doc:`../install/install-docker` - Docker Compose로 설치하기
