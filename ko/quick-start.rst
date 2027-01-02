================
빠른 구축 가이드
================

시작하기
========

|Fess|\ 는 웹사이트와 파일 서버를 대상으로 크롤(순회)하고, 수집한 콘텐츠를 횡단 검색할 수 있는 오픈소스 전문 검색 서버입니다.

여기에서의 설명은 빠르게 |Fess|\ 를 경험해보고 싶은 분을 위한 것으로, |Fess|\ 를 이용하기 위한 최소한의 절차를 설명합니다.

어떤 방법을 사용할까요?
========================

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Docker (권장)
     - ZIP 패키지
   * - 사전 준비
     - Docker와 Docker Compose
     - Java 21 (OpenSearch는 ``fess-setup`` 명령으로 설치)
   * - 시작의 간편함
     - ◎ 명령 몇 줄만으로 가능
     - △ Java 설치 후 몇 가지 설정 명령 실행
   * - 이런 분에게
     - 먼저 시도해보고 싶은 분
     - Docker를 사용할 수 없는 환경의 분

어느 방법이든 |Fess|\ 와 OpenSearch를 실행하며, 시험해 보려면 최소 4 GB의 메모리와 10 GB의 여유 디스크 공간이 필요합니다
(Docker Desktop을 사용하는 경우에는 Docker에 할당된 메모리를 말합니다). 프로덕션 환경에서는 8 GB 이상의 메모리를 권장합니다.
:doc:`시스템 요구사항 <15.10/install/prerequisites>`\ 을 참조하세요.

Docker로 빠른 시작 (권장)
=========================

소요 시간 목표: **초회 5〜10분 정도** (Docker 이미지 다운로드 시간 포함)

Docker는 |Fess|\ 를 가장 빠르고 안정적으로 실행하는 방법을 제공합니다.
모든 의존성이 포함되어 있으므로 별도로 설치할 것이 없습니다.

**명령 하나로 시작하기**

설치 스크립트는 |Fess|\ 와 OpenSearch를 시작하고, 검색해 볼 수 있도록 |Fess| 문서를 최대 50페이지까지 색인한 뒤 URL과 관리자 비밀번호를 출력합니다.

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh |
        FESS_SAMPLE_URL=https://fess.codelibs.org/ko/stable/admin/index.html bash -s -- --sample

Docker Compose 2.24.4 이상이 필요합니다. 실행하기 전에 스크립트를 확인하는 방법과 옵션은 `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__\ 을 참조하세요. 단계별로 시작하려면 아래 절차를 따르세요.

**Step 1: Docker Compose 파일 다운로드**

.. code-block:: bash

    mkdir fess-docker && cd fess-docker
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

**Step 2: 컨테이너 시작**

Linux에서는 OpenSearch를 위해 ``vm.max_map_count`` 값이 262144 이상이어야 합니다. ``sysctl vm.max_map_count``\ 로 현재 값을 확인하고, 더 작으면 컨테이너를 시작하기 전에 늘리십시오::

    $ sudo sysctl -w vm.max_map_count=262144

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**Step 3: 시작 확인**

서비스가 초기화될 때까지 몇 분 정도 기다린 후 브라우저에서 접속합니다:

- **검색 화면:** http://localhost:8080/
- **관리 화면:** http://localhost:8080/admin
- **기본 관리자 계정:** admin / admin

.. warning::

   첫 로그인 시 새 관리자 비밀번호(8자 이상)를 설정하라는 화면이 표시됩니다.

**Step 4: 중지**

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

고급 Docker 설정(커스텀 설정, 외부 OpenSearch, Kubernetes)에 대해서는
:doc:`Docker 설치 가이드 <15.10/install/install-docker>` 를 참조하세요.

----

ZIP 패키지로 시작
==================

소요 시간 목표: **초회 20〜30분 정도** (Java 설치 및 OpenSearch 다운로드 시간 포함)

Docker를 사용하지 않는 경우 ZIP 패키지에서 직접 |Fess|\ 를 실행할 수 있습니다.
|Fess|\ 에는 검색 엔진이 포함되어 있지 않으므로, ZIP 패키지에 포함된 ``fess-setup`` 명령으로
OpenSearch를 다운로드하고 |Fess|\ 에 필요한 플러그인을 설치합니다.

.. note::

   아래 절차는 |Fess|\ 를 시험해 보기 위한 간단한 실행 방법입니다. OpenSearch는 인증 없이 동작하며 서비스로 등록하지 않습니다.
   ZIP 패키지 자체는 프로덕션 환경에서도 사용할 수 있습니다. 프로덕션 환경을 구축할 때는
   :doc:`Windows 설치 <15.10/install/install-windows>` 또는
   :doc:`Linux 설치 <15.10/install/install-linux>` (Linux에서는 RPM/DEB 패키지를 권장)와
   :doc:`보안 설정 <15.10/install/security>`\ 을 참조하세요.

사전 준비
---------

시작하기 전에 Java 21을 설치해두세요. Java 21은 `Eclipse Temurin <https://adoptium.net/temurin>`__ 을 권장합니다.
Windows 에서는 환경 변수 ``JAVA_HOME`` 도 설정하세요. 설정하지 않으면 ``bin\fess.bat`` 가 오류로 종료됩니다.
OpenSearch는 미리 설치할 필요가 없습니다. Step 2에서 설치합니다.

.. note::

   OpenSearch는 Linux와 Windows용 공식 빌드만 공개하고 있습니다. macOS에서는
   ``fess-setup install opensearch`` 가 오류로 종료되므로 Docker를 이용하거나,
   Homebrew로 OpenSearch를 설치하는 방법은 :doc:`15.10/install/install-linux` 를 참조하세요.

Step 1: 다운로드 및 압축 해제
-----------------------------

`GitHub 릴리스 사이트 <https://github.com/codelibs/fess/releases>`__ 에서 최신 |Fess|\ 의 ZIP 패키지를 다운로드하고
압축을 해제한 후 해당 디렉터리로 이동합니다:

.. code-block:: bash

    unzip fess-x.y.z.zip
    cd fess-x.y.z

Step 2: OpenSearch 설치
-----------------------

``fess-setup`` 은 ``root`` 가 아닌 일반 사용자로 실행하세요. OpenSearch는 ``root`` 로는 시작되지 않습니다.

.. code-block:: bash

    # Linux
    bin/fess-setup install opensearch

    # Windows
    bin\fess-setup.bat install opensearch

이 명령은 이 |Fess|\ 가 지원하는 버전의 OpenSearch를 |Fess| 디렉터리 아래의 ``opensearch/`` 에 다운로드하고,
|Fess|\ 에 필요한 플러그인 4개를 설치하며, |Fess|\ 에 필요한 설정을 ``config/opensearch.yml`` 에 추가합니다.
``bin/fess`` 는 이 OpenSearch를 자동으로 찾으므로, OpenSearch가 같은 호스트에서 실행되는 한
설정 파일을 편집할 필요가 없습니다.

.. warning::

   이 명령은 ``plugins.security.disabled: true`` 를 설정하므로 OpenSearch는 인증 없이 요청을 받아들입니다.
   기본적으로 루프백 주소에서만 수신하지만 네트워크에 공개하지 마세요.
   프로덕션 환경의 설정은 :doc:`15.10/install/security` 를 참조하세요.

모든 명령(Node.js 및 플러그인 설치, ``check``)에 대해서는 :doc:`15.10/install/fess-setup` 를 참조하세요.

Step 3: OpenSearch와 |Fess| 시작
--------------------------------

먼저 OpenSearch를 시작한 후 |Fess|\ 를 시작합니다:

.. code-block:: bash

    # Linux
    opensearch/opensearch-3.10.1/bin/opensearch -d
    bin/fess

.. code-block:: bat

    :: Windows (각각 별도의 명령 프롬프트에서 실행)
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

약 30초 후 다음 주소에 접속할 수 있습니다:

- http://localhost:8080/ (검색)
- http://localhost:8080/admin (관리 화면 - 로그인: admin/admin)

설치를 확인하려면 ``bin/fess-setup check`` (Windows에서는 ``bin\fess-setup.bat check``)를 실행하세요.
OpenSearch에 접속할 수 있는지, |Fess|\ 에 필요한 플러그인이 있는지를 보고합니다.

.. warning::

   첫 로그인 시 새 관리자 비밀번호(8자 이상)를 설정하라는 화면이 표시됩니다.

|Fess| 정지 (ZIP)
-----------------

Ctrl-C나 kill 명령 등으로 fess 프로세스를 정지합니다.
이어서 OpenSearch도 같은 방법으로 정지합니다 (프로세스를 ``kill`` 하거나, 포그라운드에서 실행 중이면 ``Ctrl+C``).

----

크롤 설정과 검색
================

**1. 크롤 설정 작성**

1. 관리 화면(http://localhost:8080/admin)에 로그인합니다
2. 왼쪽 메뉴의 **크롤러** > **웹** 을 클릭합니다
3. **새로 만들기** 버튼을 클릭합니다
4. 다음 정보를 입력하세요:

   - **이름**: 크롤 설정 이름(예: 회사 웹사이트)
   - **URL**: 크롤 대상 URL(예: https://fess.codelibs.org/ko/)
   - **크롤링할 URL**: ``https://fess.codelibs.org/ko/.*`` (이 사이트 밖으로 나가지 않도록 합니다)
   - **최대 접근 횟수**: 10 (처음에는 작은 값을 권장)
   - **간격**: 10000 (밀리초, 기본값 ``10000`` ms를 권장)

5. **작성** 을 클릭하여 저장합니다

입력란은 탭으로 나뉘어 있습니다. **이름**\ 과 **URL**\ 은 **기본**, **크롤링할 URL**\ 은 **포함 및 제외**, **최대 접근 횟수**\ 와 **간격**\ 은 **크롤 설정** 탭에 있습니다.

.. warning::

   최대 접근 횟수를 너무 크게 설정하면 대상 사이트에 과도한 부하를 줄 수 있습니다.
   동작 확인 시에는 반드시 작은 값(10~100 정도)부터 시작하세요.
   자신이 관리하지 않는 사이트를 크롤할 경우 robots.txt 설정에 따라 주세요.

**2. 크롤 실행**

1. **시스템** > **스케줄러** 를 클릭합니다
2. **Default Crawler** 를 찾습니다
3. **지금 시작** 버튼을 클릭합니다
4. **시스템 정보** > **크롤링 정보** 에서 진행 상황을 확인합니다

정기 실행의 경우 **Default Crawler** 를 선택하여 스케줄을 설정합니다.
시작 시간이 오전 10:35이면 ``35 10 * * *`` 를 입력합니다 (형식: ``분 시 일 월 요일``).

**3. 검색**

크롤이 완료되면 **크롤링 정보**\ 에서 세션을 열고 **인덱스 크기 (웹/파일)**\ 를 확인하십시오.

http://localhost:8080/ 에 접속하여 예를 들어 ``Fess``\ 를 검색하면 검색 결과가 표시됩니다.

----

다음 단계
=========

첫 검색이 동작하면, 직접 보유한 데이터와 사용자로 |Fess|\ 를 사용해 보세요.
Docker를 사용하는 경우, 아래에서 언급하는 데이터 저장소, AI, MCP 플러그인은 ``compose.yaml``\ 의 ``FESS_PLUGINS``\ 에 나열하여 추가합니다.
모두 한 줄에 공백으로 구분하여 적으십시오. 관리 콘솔에서 설치한 플러그인은 컨테이너를 다시 생성하면 사라집니다.
``compose-openai.yaml``\ 처럼 ``FESS_PLUGINS``\ 를 설정하는 파일을 함께 사용하는 경우에는, 그 파일의 줄이 ``compose.yaml``\ 의 줄을 대체하므로 모든 플러그인을 그 파일에 나열하십시오.
싱글 사인온 플러그인은 이미 이미지에 포함되어 있습니다.
ZIP, RPM, DEB 패키지를 사용하는 경우에는 **시스템** → **플러그인**\ 에서 플러그인을 추가합니다(추가한 뒤 |Fess|\ 를 재시작하십시오).
플러그인은 사용 중인 |Fess| 버전에 맞는 버전을 사용하십시오.

자체 파일 서버를 권한에 맞춰 검색하기
-------------------------------------

|Fess|\ 는 SMB를 통해 Windows 파일 공유와 NAS 장비를 크롤링하고, 각 파일의 접근 제어 목록(ACL)을 읽습니다.
:doc:`articles/file-server-search`\ 를 참조하세요.

.. warning::

   새 크롤링 설정의 **권한**\ 에는 ``{role}guest``\ 가 들어 있으므로, 로그인하지 않은 사용자도
   ACL로 제한된 파일을 포함하여 크롤링한 모든 문서를 찾을 수 있습니다.
   파일 권한에 따라 검색 결과를 제한하려면 **권한**\ 에서 ``{role}guest``\ 를 삭제하고 크롤링을 다시 실행하거나,
   **시스템** → **일반**\ 에서 **로그인 필요**\ 를 켜서 누구도 로그인하지 않고는 검색할 수 없게 하십시오.

사용자가 읽을 수 있도록 허용된 파일을 찾으려면, |Fess|\ 가 Active Directory 또는 LDAP 연동을 통해
사용자의 그룹도 알아야 합니다. :doc:`articles/guide-05`\ 를 참조하세요.
Docker를 사용하는 경우, **로그인 필요**\ 를 포함하여 **일반** 페이지에 저장한 설정은 |Fess| 컨테이너를
다시 생성하면 사라집니다. :doc:`articles/guide-15`\ 를 참조하세요.
**로그인 필요**\ 를 계속 켜 두려면 ``fess01``\ 의 ``environment`` 아래에 ``FESS_SYSTEM_LOGIN_REQUIRED=true``\ 를 추가하십시오.

데이터 소스 연결하기
--------------------

데이터 저장소 플러그인은 Microsoft 365, SharePoint, Google Workspace, Slack, Confluence와 Jira,
Box, Dropbox, Notion, Salesforce, 데이터베이스 등에서 콘텐츠를 가져옵니다.
:doc:`articles/datastore-basics`\ 부터 시작하고, 플러그인별 내용은 :doc:`커넥터 레퍼런스 <15.10/config/datastore/index>`\ 를
참조하세요. 기본 설정에서는 가져온 문서를 로그인하지 않고도 검색할 수 있습니다.

싱글 사인온 설정하기
--------------------

플러그인을 사용하면 사용자가 Microsoft Entra ID, OpenID Connect, SAML 또는 SPNEGO(Windows 통합 인증)로 로그인할 수 있습니다.
:doc:`articles/guide-15`\ 를 참조하세요.

AI 검색 모드 사용해 보기 (Experimental)
---------------------------------------

AI 검색 모드에서는 사용자가 질문을 하면, 근거가 된 문서의 링크와 함께 답변을 받습니다.
LLM은 직접 선택합니다. Ollama로 직접 실행하는 모델이나 클라우드 서비스를 사용할 수 있습니다.
질문과 검색된 문서의 내용은 해당 LLM으로 전송됩니다.
이 모드는 기본적으로 비활성화되어 있으며, Experimental(실험적) 기능이므로 호환되지 않게 변경되거나 삭제될 수 있습니다.
:doc:`articles/guide-19`\ 를 참조하세요.

AI 에이전트에서 |Fess| 사용하기 (MCP)
-------------------------------------

``fess-webapp-mcp`` 플러그인을 사용하면 |Fess|\ 가 Model Context Protocol(MCP) 서버가 됩니다.
Claude Code와 같은 AI 에이전트가 색인된 문서를 검색하고 읽을 수 있습니다.
검색 결과는 검색 화면과 마찬가지로 역할에 따라 필터링되며, |Fess|\ 에 LLM을 설정할 필요가 없습니다.

위의 Docker 구성에서는 ``compose.yaml``\ 의 ``fess01``\ 의 ``environment`` 아래에 다음 줄을 추가합니다
(이미 ``FESS_PLUGINS`` 줄이 있으면 그 줄에 플러그인을 추가하십시오).

.. code-block:: yaml

    - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"

``up -d`` 명령을 다시 실행하고 |Fess|\ 가 시작될 때까지 기다립니다.
이 과정에서 |Fess| 컨테이너가 다시 생성되어 **일반** 페이지에 저장한 설정이 초기화됩니다.
**로그인 필요**\ 를 켜 두었다면 :doc:`articles/guide-15`\ 의 설명에 따라 복원하거나,
위의 줄 옆에 ``FESS_SYSTEM_LOGIN_REQUIRED=true``\ 를 추가하십시오.
**로그인 필요**\ 가 켜져 있는 동안 ``/mcp``\ 는 액세스 토큰 인증으로 전환하기 전까지 모든 요청을 거부합니다(:doc:`articles/guide-20`).

그런 다음 에이전트에 엔드포인트를 등록합니다. Claude Code의 경우는 다음과 같습니다.

.. code-block:: bash

    claude mcp add --transport http fess http://localhost:8080/mcp

.. warning::

   기본적으로 ``/mcp``\ 는 인증을 요구하지 않습니다. 접속할 수 있는 사람은 누구나 로그인하지 않은 사용자가
   볼 수 있는 모든 내용을 검색하고 읽을 수 있습니다. Compose 파일은 8080 포트를 모든 인터페이스에 공개하므로,
   이 절차는 다른 사람이 접속할 수 없는 컴퓨터에서만 사용하고, |Fess|\ 를 공유하기 전에 액세스 토큰을 필수로 설정하십시오.

:doc:`articles/guide-20`\ 에서 인증, 권한, 그 밖의 AI 에이전트를 다룹니다.

더 알아보기
-----------

- :doc:`문서 목록 <documentation>` - 종합 참조 가이드
- :doc:`실천 가이드 <guide>` - 유스케이스와 실천 가이드 시리즈
- :doc:`설치 가이드 <15.10/install/index>` - 프로덕션 배포 옵션
- :doc:`관리 가이드 <15.10/admin/index>` - 설정 및 관리
- :doc:`API 참조 <15.10/api/index>` - 검색을 애플리케이션에 통합
- `디스커션 포럼 <https://discuss.codelibs.org/c/fessen/>`__ - 질문 및 정보 공유
- `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - 버그 보고, 기능 요청
