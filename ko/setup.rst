================================================
Windows의 Docker Desktop에서 |Fess| 시험해 보기
================================================

이 페이지에 대하여
==================

이 페이지에서는 **Windows의 Docker Desktop**\ 에서 |Fess|\ 를 시험해 보는 방법을, Docker Desktop 설치부터 첫 로그인까지 설명합니다.
평가용 구성이며, 프로덕션 환경에서의 사용이나 부하 테스트를 위한 것이 아닙니다.

다른 플랫폼, 다른 패키지, 프로덕션 환경에 대해서는 설치 가이드를 참조하세요:

- :doc:`설치 가이드 <15.10/install/index>` — 모든 설치 방법 개요
- :doc:`Docker <15.10/install/install-docker>` — Docker 및 Docker Compose 상세
- :doc:`Linux <15.10/install/install-linux>` — ZIP, RPM, DEB 패키지
- :doc:`Windows <15.10/install/install-windows>` — Docker를 사용하지 않는 ZIP 패키지
- :doc:`시스템 요구 사항 <15.10/install/prerequisites>`

|Fess|\ 를 시험해 보려면 Docker에 최소 4 GB의 메모리를 할당하고, 10 GB 이상의 여유 디스크 공간을 확보하세요.

설정 개요
----------

다음 순서로 작업을 진행합니다:

1. Docker Desktop 설치
2. OS 설정 (vm.max_map_count 조정)
3. |Fess| 시작 파일 다운로드
4. |Fess| 시작 및 동작 확인

Docker Desktop 설치
============================

Docker Desktop이 설치되어 있지 않은 경우 다음 절차로 설치하세요.

다운로드
------------

`Docker Desktop <https://www.docker.com/products/docker-desktop/>`__ 에서 해당 OS의 설치 프로그램을 다운로드합니다.

설치 프로그램 실행
--------------------

다운로드한 설치 프로그램을 더블클릭하여 설치를 시작합니다.

"Install required Windows components for WSL 2" 또는
"Install required Enable Hyper-V Windows Features"가 선택되어 있는지 확인하고
OK 버튼을 클릭합니다.

|image0|

설치가 완료되면 "close" 버튼을 클릭하여 화면을 닫습니다.

|image1|

Docker Desktop 시작
---------------------

Windows 메뉴 내의 "Docker Desktop"을 클릭하여 시작합니다.

Docker Desktop 시작 후 이용 약관이 표시되므로 "I accept the terms"에 체크하고 "Accept" 버튼을 클릭합니다.

튜토리얼 시작 안내가 나오지만 여기서는 "Skip tutorial"을 클릭하여 건너뜁니다.
"Skip tutorial"을 클릭하면 Dashboard가 표시됩니다.

|image3|

설정
====

OpenSearch를 실행하려면 커널 설정 ``vm.max_map_count``\ 가 262144 이상이어야 합니다.
Docker Desktop의 WSL 2 백엔드를 사용하는 경우에는 명령 프롬프트를 열고 ``docker-desktop`` 배포판에서 값을 설정합니다:

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

Windows나 Docker Desktop을 다시 시작한 후 OpenSearch가 시작되지 않으면 이 값을 다시 확인하세요.
Linux 및 기타 환경에 대해서는 OpenSearch 문서의 `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__\ 를 참조하세요.

|Fess| 설정
====================

시작 파일 작성
------------------

적당한 폴더를 만들어 `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ 과 `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_ 을 다운로드합니다.

.. note::

   ``compose-opensearch3.yaml`` 은 OpenSearch 3.x를 사용하기 위한 추가 설정 파일입니다.
   ``compose.yaml`` 과 조합하여 사용합니다.

curl 명령으로 다음과 같이 취득할 수도 있습니다:

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

|Fess| 시작
------------

|Fess|\ 를 docker compose 명령으로 시작합니다.

명령 프롬프트를 열고 compose.yaml 파일이 있는 폴더로 이동하여 다음 명령을 실행합니다:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   시작에는 수 분이 걸릴 수 있습니다.
   다음 명령으로 로그를 확인할 수 있습니다:

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   ``Ctrl+C`` 로 로그 표시를 종료할 수 있습니다.


동작 확인
=========

.. note::

   시작이 완료되면 브라우저에서 다음 URL에 접속하여 동작을 확인하세요:

   - **검색 화면:** http://localhost:8080/
   - **관리 화면:** http://localhost:8080/admin/

기본 관리자 계정의 사용자명/비밀번호는 admin/admin입니다.

.. warning::

   처음 로그인하면 |Fess|\ 가 새 관리자 비밀번호(8자 이상)를 설정하도록 요구합니다.

사용자, 역할, 그룹은 |Fess| 자체에서 관리하며, 관리 화면 왼쪽 메뉴의 **사용자**\ 에서 다룹니다.
기본적으로 ``admin`` 역할을 가진 사용자가 관리자입니다(``authentication.admin.roles`` 설정).

무언가를 크롤하기 전까지는 검색 화면에서 검색되는 것이 없습니다.
첫 번째 웹사이트를 크롤하고 검색해 보려면, 빠른 구축 가이드의 :doc:`크롤 설정과 검색 <quick-start>`\ 으로 이어서 진행하세요.

기타
======

|Fess| 정지
------------

|Fess| 정지는 |Fess|\ 를 시작한 폴더에서 다음 명령을 실행합니다:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

컨테이너를 정지하고 삭제하는 경우:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   ``down`` 명령으로 볼륨도 삭제하는 경우 ``-v`` 옵션을 추가합니다.
   이 경우 모든 데이터가 삭제되므로 주의하세요.

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

관리자 비밀번호 변경
----------------------

첫 로그인 이후에 비밀번호를 다시 변경하려면 다음과 같이 합니다:

1. http://localhost:8080/admin/ 에 접속하여 로그인합니다.
2. 왼쪽 메뉴에서 **사용자** → **사용자**\ 를 선택합니다.
3. ``admin`` 사용자를 클릭한 다음 **편집**\ 을 클릭합니다.
4. **비밀번호**\ 와 **비밀번호(확인)**\ 에 새 비밀번호를 입력하고 **갱신**\ 을 클릭합니다.

다음 단계
=========

|Fess| 설정이 완료되었으면 다음 문서를 참조하여 |Fess|\ 를 활용하세요:

- :doc:`quick-start` — 첫 번째 사이트를 크롤한 다음, 직접 보유한 데이터로 시험해 보기
- :doc:`15.10/install/run` — |Fess| 시작·정지·설정 상세
- :doc:`15.10/admin/index` — 관리자 가이드 (크롤 설정, 사용자 관리 등)
- :doc:`15.10/user/index` — 사용자 가이드 (검색 사용법)

문제가 발생한 경우 :doc:`15.10/install/troubleshooting` 을 참조하세요.

.. |image0| image:: ../resources/images/ko/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/ko/install/dockerdesktop-2.png
.. |image3| image:: ../resources/images/ko/install/dockerdesktop-4.png
