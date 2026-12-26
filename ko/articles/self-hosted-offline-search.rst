==========================================
인터넷 접속 없이 사용하는 셀프 호스팅 검색
==========================================

들어가며
========

이 페이지는 데이터를 사내에 두어야 하거나, 인터넷에 접속할 수 없는 네트워크에서 검색 서버를 운영해야 하는 분을 위한 것입니다.
Apache License 2.0으로 공개된 오픈 소스 엔터프라이즈 검색 서버 |Fess|\ 를 사용할 때 자체 서버에서 무엇이 실행되는지, 무엇에 네트워크 접속이 필요한지, 그리고 그것을 어떻게 미리 준비하는지를 설명합니다.

내용은 |Fess| 15.10과 Docker를 기준으로 합니다.
외부로 나가는 경로가 없는 ``internal``\ 로 지정한 Docker 네트워크의 컨테이너에서 절차를 실행했습니다.
그 네트워크에서 |Fess|\ 와 OpenSearch는 빈 볼륨으로 시작되었고, |Fess|\ 는 마운트한 디렉터리의 파일을 크롤링했으며, 검색이 동작했고, AI 검색 모드는 로컬 Ollama를 사용하여 질문에 답했습니다.

이 페이지는 소프트웨어가 어떻게 동작하는지를 설명합니다. 보안 평가가 아니며, 법령이나 표준의 준수를 보증하지 않습니다.

자체 서버에서 실행되는 것
=========================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - 구성 요소
     - 역할
   * - |Fess|
     - 검색 화면, 관리 콘솔, API, 크롤러
   * - OpenSearch
     - 인덱스, 설정, 사용자, 로그를 저장
   * - Ollama(선택 사항)
     - AI 검색 모드의 언어 모델을 실행

검색에는 LLM이 필요 없습니다
============================

크롤링과 검색은 대규모 언어 모델(LLM) 없이 동작합니다.
AI 검색 모드와 시맨틱 검색은 기본적으로 비활성화되어 있습니다.

둘 중 하나를 활성화하는 경우에는 모델을 어디에서 실행할지 선택합니다.
Ollama를 사용하면 자체 서버에서 실행됩니다.
OpenAI, Gemini, Amazon Bedrock과 같은 클라우드 서비스를 사용하면 질문과 문서 내용이 해당 서비스로 전송됩니다.

네트워크 접속이 필요한 것
=========================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - 항목
     - 인터넷 접속이 없는 경우
     - 미리 해 둘 일
   * - 컨테이너 이미지
     - 가져올(pull) 수 없습니다
     - ``docker save``\ 로 저장하고 ``docker load``\ 로 불러옵니다
   * - ``FESS_PLUGINS``\ 에 나열한 플러그인
     - 컨테이너를 시작할 때마다 다운로드를 시도합니다. 로그에 ``ERROR`` 줄을 남기고 실패하며, |Fess|\ 는 플러그인 **없이** 시작됩니다
     - 플러그인이 포함된 이미지를 빌드하고 ``FESS_PLUGINS``\ 는 설정하지 않습니다
   * - Ollama의 모델
     - ``ollama pull``\ 이 실패합니다
     - 인터넷에 접속된 컴퓨터에서 다운로드하고 모델 디렉터리를 복사합니다
   * - **시스템** → **플러그인**\ 의 플러그인 목록
     - 설치 화면에 "사용 가능한 플러그인을 찾을 수 없습니다."가 표시됩니다
     - 플러그인을 이미지에 추가합니다. 그 화면에서 업로드한 JAR 파일은 컨테이너를 다시 생성하면 사라집니다
   * - **시스템** → **테마**\ 의 테마 목록
     - 화면에 설치할 수 있는 테마를 찾을 수 없다고 표시됩니다
     - 테마의 ZIP 파일을 업로드합니다. 컨테이너를 다시 생성하면 사라집니다
   * - Ollama가 ``ollama.com``\ 에 보내는 요청
     - 로그에 경고를 남기고 실패합니다. 그래도 AI 검색 모드는 답변했습니다
     - ``OLLAMA_NO_CLOUD=1``\ 을 설정합니다. Ollama의 클라우드 기능이 꺼집니다
   * - docker-fess의 선택 사항인 Tesseract(OCR) 및 Playwright 이미지
     - 이미지를 빌드할 때 패키지를 다운로드합니다
     - 인터넷에 접속된 컴퓨터에서 빌드합니다
   * - 관리 콘솔의 도움말 링크
     - ``fess.codelibs.org``\ 를 가리킵니다
     - 필요한 문서의 사본을 보관해 둡니다

Groovy 스크립트, S3 및 GCS 스토리지, 싱글 사인온용 플러그인은 이미 |Fess| 이미지에 포함되어 있습니다.
데이터 저장소 플러그인과 LLM 플러그인을 비롯한 그 밖의 플러그인은 포함되어 있지 않습니다.

테스트에서 검색 화면, 채팅 화면, 로그인 화면의 HTML, JavaScript, CSS는 다른 서버에서 어떤 파일도 불러오지 않았습니다.

물론 설정하는 내용에 따라 네트워크가 필요할 수 있습니다. 웹 사이트나 클라우드 서비스를 크롤링하려면 해당 사이트나 서비스에 접속할 수 있어야 하고, 외부 ID 공급자를 사용하는 싱글 사인온은 해당 공급자에 접속할 수 있어야 합니다.

인터넷에 접속된 컴퓨터에서 준비하기
===================================

이미지는 그것을 실행할 컴퓨터의 CPU 아키텍처용이어야 합니다.
두 컴퓨터의 아키텍처가 다르면 ``docker pull``\ 과 ``docker build``\ 에 ``--platform linux/amd64``\ 와 같이 플랫폼을 지정하십시오.

1. Compose 파일 받기
--------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose-opensearch3.yaml

``compose-opensearch3.yaml``\ 에서 OpenSearch의 포트를 변경하여 서버 자체에서만 접근할 수 있게 합니다(아래 "포트와 인증" 참조).

.. code-block:: yaml

    ports:
      - "127.0.0.1:9200:9200"

2. 플러그인을 포함한 이미지 빌드하기
------------------------------------

다음 예에서는 Ollama 플러그인을 추가합니다. ``fess-ds-db:15.10.0``\ 과 같은 데이터 저장소 플러그인도 같은 방식으로 나열합니다.

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. 오버레이 파일 추가하기
-------------------------

다음 내용을 ``compose-offline.yaml``\ 로 저장합니다. 이 파일은 빌드한 이미지를 사용하고, Ollama를 추가하며, :doc:`Experimental(실험적) 기능 <guide-19>`\ 인 AI 검색 모드를 활성화합니다.
AI 검색 모드가 필요 없으면 ``fess01`` 아래의 ``image`` 줄만 남깁니다.

.. code-block:: yaml

    services:
      fess01:
        image: fess-offline:15.10.0
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434 -Dfess.config.rag.llm.ollama.model=gemma3:1b"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        environment:
          - "OLLAMA_NO_CLOUD=1"
        volumes:
          - ./ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped

``gemma3:1b``\ 는 구성이 동작하는지 확인하는 데 사용한 작은 모델입니다. 답변 품질에 대해서는 알려 주는 바가 거의 없으므로, 하드웨어와 언어에 맞는 모델을 선택하십시오(:doc:`guide-19`).
GPU가 없으면 답변에 시간이 더 걸립니다.

4. 이미지와 모델 다운로드하기
-----------------------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

테스트에서 ``images.tar``\ 는 약 5 GB, 모델이 들어 있는 디렉터리는 약 800 MB였습니다.

``images.tar``, Compose 파일, ``ollama-data``\ 가 들어 있는 ``fess-offline`` 디렉터리를 대상 컴퓨터에 복사합니다.

대상 컴퓨터에서 시작하기
========================

Linux에서는 :doc:`guide-02`\ 의 설명에 따라 OpenSearch를 위한 ``vm.max_map_count``\ 를 설정합니다.
그런 다음 복사한 디렉터리에서 실행합니다.

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

해당 컴퓨터에서 ``http://localhost:8080/admin/``\ 을 열고 :doc:`guide-02`\ 에 따라 로그인하여 크롤링을 설정합니다.

Docker를 사용하지 않는 경우, ``fess-setup``\ 으로 플러그인을 설치하는 방법은 `인터넷에 연결할 수 없는 환경 <https://fess.codelibs.org/ko/stable/install/fess-setup.html>`__\ 을 참조하십시오. 이 페이지를 작성하면서 Docker를 사용하지 않는 구성은 테스트하지 않았습니다.

브라우저가 접속해야 하는 서버의 외부 통신을 차단하기 위해 네트워크에 ``internal: true``\ 를 사용하지 마십시오. 테스트에서 Docker는 이러한 네트워크에만 연결된 컨테이너의 포트를 공개하지 않았습니다.
대신 네트워크 방화벽이나 호스트 방화벽으로 외부 통신을 제어하십시오.

포트와 인증
===========

다른 사람이 서버에 접속할 수 있게 하기 전에 다음 사항을 확인하십시오.

- **8080 포트**\ (|Fess|)는 호스트의 모든 인터페이스에 공개됩니다. Compose 구성은 암호화되지 않은 HTTP로 서비스합니다
- **9200 포트**\ (OpenSearch)는 ``v15.10.0`` 태그의 Compose 파일에서 모든 인터페이스에 공개되며, 그 파일에서는 OpenSearch 보안 플러그인이 비활성화되어 있습니다. 이 포트에 접속할 수 있는 사람은 누구나 로그인하지 않고 데이터를 읽고, 변경하고, 삭제할 수 있습니다. docker-fess의 ``main`` 브랜치에 있는 파일은 ``127.0.0.1``\ 에 바인딩합니다
- **검색에는** 기본적으로 **로그인이 필요 없습니다**. 새 크롤링 설정의 **권한**\ 에는 ``{role}guest``\ 가 들어 있으므로, 8080 포트에 접속할 수 있는 사람은 누구나 크롤링한 내용을 찾을 수 있습니다. **시스템** → **일반**\ 에서 **로그인 필요**\ 를 켜거나 권한을 변경하십시오. **로그인 필요**\ 를 켜면 일반 로그인 사용자는 ``guest`` 역할을 가지지 않으므로, 해당 사용자가 가진 역할을 문서에 부여하십시오(:doc:`guide-05`)
- **관리자**\ 는 처음에 ``admin``, 비밀번호 ``admin``\ 입니다. 첫 로그인 시 |Fess|\ 가 새 비밀번호 설정을 요구합니다
- 저장된 비밀번호를 암호화하는 **암호화 키**\ 의 기본값은 공개되어 있습니다. 자격 증명을 등록하기 전에 직접 키를 설정하십시오(`보안 <https://fess.codelibs.org/ko/stable/install/security.html>`__). Docker에서는 ``fess01``\ 의 ``environment`` 아래에 ``FESS_CONFIG_APP_CIPHER_KEY``\ (16, 24 또는 32자)를 추가하고, 그 이후에도 같은 값을 유지하십시오. 저장된 비밀번호는 다른 키로는 복호화할 수 없습니다
- **Ollama**\ 는 이 구성에서 인증이 없습니다. 위의 오버레이는 Ollama의 포트를 공개하지 않습니다. docker-fess의 ``compose-ollama.yaml``\ 은 11434 포트를 모든 인터페이스에 공개합니다

.. warning::

   **로그인 필요**\ 를 포함하여 **시스템** → **일반**\ 에 저장한 설정은, 예를 들어 Compose 파일을 변경한 뒤 |Fess| 컨테이너를 다시 생성하면 사라집니다.
   미리 **시스템 정보** → **백업**\ 에서 ``system.properties``\ 를 다운로드해 두었다가 나중에 업로드한 다음, **시스템** → **일반**\ 에서 **갱신**\ 을 클릭하여 저장하십시오(:doc:`guide-15`).
   **로그인 필요**\ 만 유지하려면 대신 ``fess01``\ 의 ``environment`` 아래에 ``FESS_SYSTEM_LOGIN_REQUIRED=true``\ 를 추가할 수 있습니다.
   크롤링 설정이나 관리자 비밀번호처럼 OpenSearch에 저장된 데이터는 OpenSearch의 볼륨에 유지됩니다.

참고 자료
=========

- |Fess|\ 가 크롤링할 수 있는 대상: :doc:`connectors`
- 파일 서버 전문 검색 도입: :doc:`file-server-search`
- AI 검색 모드: :doc:`guide-19`
- |Fess| 운영: :doc:`guide-10`
