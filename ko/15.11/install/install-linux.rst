======================
Linux 설치 (상세 절차)
======================

이 페이지에서는 Linux 환경에 |Fess| 를 설치하는 절차를 설명합니다.
ZIP, RPM, DEB 각 패키지 형식을 다룹니다.

.. note::

   |Fess| 는 검색 엔진을 포함하지 않습니다. OpenSearch 서버가 별도로 필요하며,
   아래 절차에서 구축합니다.

전제 조건
=========

- :doc:`prerequisites` 에 설명된 시스템 요구사항을 충족할 것
- Java 21이 설치되어 있을 것
- OpenSearch 3.10.1을 사용할 수 있는 상태로 준비할 것(또는 신규 설치)

설치 방법 선택
==============

Linux 환경에서는 다음 설치 방법 중에서 선택할 수 있습니다:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - 방식
     - 권장 환경
     - 특징
   * - ZIP
     - 패키지 관리자를 사용하지 않고 원하는 디렉터리에서 |Fess|\ 를 실행하는 환경
     - 임의의 디렉터리에 압축 해제 가능(systemd 유닛은 포함되지 않음)
   * - RPM
     - RHEL, CentOS, Fedora 계열
     - systemd를 통한 서비스 관리 가능
   * - DEB
     - Debian, Ubuntu 계열
     - systemd를 통한 서비스 관리 가능

OpenSearch 실행을 위한 시스템 설정
==================================

OpenSearch를 Linux에서 안정적으로 동작시키려면 다음 커널 파라미터 및 리소스 제한을 설정합니다.
이는 주로 TAR.GZ 버전(OpenSearch를 수동으로 설치하는 경우)에서 필요합니다.
RPM / DEB 버전에서는 OpenSearch 및 |Fess| 패키지가 systemd를 통해 파일 디스크립터 수 등을 설정하지만, ``vm.max_map_count`` 는 호스트 측 커널 설정이므로 어느 방식이든 확인하십시오.

가상 메모리 최대 맵 수
----------------------

OpenSearch는 다수의 메모리 맵을 사용하므로 ``vm.max_map_count`` 를 ``262144`` 이상으로 설정합니다.

일시적으로 설정하는 경우::

    $ sudo sysctl -w vm.max_map_count=262144

영구적으로 설정하는 경우::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

파일 디스크립터 수
------------------

OpenSearch를 수동으로 실행하는 경우(TAR.GZ 버전)에는 OpenSearch를 실행하는 사용자의 파일 디스크립터 수 상한을 ``65535`` 이상으로 설정합니다.

``/etc/security/limits.conf`` 에 다음을 추가합니다(``opensearch`` 는 OpenSearch를 실행하는 사용자 이름으로 바꿔 주십시오)::

    opensearch  -  nofile  65535

.. note::

   RPM / DEB 버전에서는 systemd 서비스 정의에서 파일 디스크립터 수 상한이 설정되므로 이 설정은 필요하지 않습니다.

ZIP 버전 설치
================

단계 1: OpenSearch 설치
-----------------------

.. important::

   OpenSearch 는 ``root`` 로는 시작할 수 없으므로 일반 사용자로 설치하고 실행하십시오. 아래의 ``bin/fess-setup`` 도 같은 사용자로 실행하여, 압축 해제되는 파일의 소유자가 그 사용자가 되도록 하십시오. ``root`` 로 시작하려다 이미 거부된 경우에는 :doc:`run` 을 참조하십시오.

.. tip::

   |Fess| 에 포함된 ``bin/fess-setup`` 으로 아래 절차 1~3을 한 번에 실행할 수 있습니다. OpenSearch 를 |Fess| 디렉터리의 ``opensearch/`` 에 다운로드하여 압축 해제하고, 필요한 플러그인을 설치한 다음, 해당 ``config/opensearch.yml`` 에 ``configsync.config_path`` 와 ``plugins.security.disabled: true`` 를 추가합니다. 먼저 단계 2 에 설명된 대로 |Fess| 의 ZIP 을 압축 해제해 두십시오.

   ::

       $ cd /path/to/fess-15.11.0
       $ bin/fess-setup install opensearch

   이 방법으로 설치한 OpenSearch 는 ``bin/fess.in.sh`` 가 찾아서 ``FESS_DICTIONARY_PATH`` 를 자동으로 설정하므로, OpenSearch 를 같은 호스트에서 실행하는 한 단계 2 의 "|Fess| 설정"은 변경할 필요가 없습니다. 명령은 추가한 설정과, ``bin/fess.in.sh`` 가 이 설치를 찾을 수 있는지를 표시합니다. OpenSearch 가 ``localhost`` 이외의 주소에서 수신 대기하기 전에 절차 3의 경고를 확인하십시오.

   절차를 하나씩 확인하려는 경우나 기존 OpenSearch 를 사용하는 경우에는 아래를 따르십시오.
   기존 OpenSearch 에 플러그인만 설치하려면
   ``bin/fess-setup install opensearch-plugins --opensearch-home /path/to/opensearch`` 를 사용합니다.
   모든 명령에 대해서는 :doc:`fess-setup` 을 참조하십시오.

.. note::

   OpenSearch 는 macOS 용 공식 배포판이 없으므로, macOS 에서는 ``bin/fess-setup install opensearch`` 가 오류로 종료됩니다. Homebrew 로 OpenSearch 를 설치하고 ``bin/fess-setup install opensearch-plugins`` 로 플러그인을 넣거나, 대신 :doc:`install-docker` 를 사용하십시오::

       $ brew install opensearch
       $ bin/fess-setup install opensearch-plugins --opensearch-home $(brew --prefix opensearch)

   그런 다음 절차 3과 같이 OpenSearch 를 설정하고, 단계 2 의 "|Fess| 설정"에 따라 ``FESS_DICTIONARY_PATH`` 를 설정하십시오.

1. OpenSearch 다운로드

   `Download OpenSearch <https://opensearch.org/downloads.html>`__ 에서 TAR.GZ 버전을 다운로드합니다.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.tar.gz
       $ tar -xzf opensearch-3.10.1-linux-x64.tar.gz
       $ cd opensearch-3.10.1

   arm64(aarch64) 머신에서는 위 파일명의 ``linux-x64`` 를 ``linux-arm64`` 로 바꾸십시오(예: ``opensearch-3.10.1-linux-arm64.tar.gz``).

   .. note::

      이 예제에서는 OpenSearch 3.10.1을 사용하고 있습니다.
      |Fess| 15.11은 OpenSearch 3.10.1을 지원합니다.

2. OpenSearch 플러그인 설치

   |Fess| 가 필요로 하는 플러그인을 설치합니다.

   ::

       $ cd /path/to/opensearch-3.10.1
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   터미널이 연결되어 있지 않은 환경(스크립트, 컨테이너 빌드, 자동화 도구 등)에서는 추가 권한을 요청하는 플러그인에 대한 ``opensearch-plugin install`` 의 확인(``Continue with installation?``)에 응답할 수 없어 그러한 플러그인이 설치되지 않습니다. 입력이 ``/dev/null`` 인 경우(터미널 없는 ``sudo`` 도 마찬가지)에는 몇 초 후 ``IllegalStateException: unable to read from standard input`` 을 출력하고 코드 ``1`` 로 종료하며, 입력이 열려 있지만 아무 응답도 오지 않는 경우에는 계속 기다리며 끝나지 않습니다. 명령에 ``--batch`` (``-b``) 를 붙이면 확인을 건너뜁니다.

   .. important::

      플러그인 버전은 OpenSearch 버전과 일치시켜야 합니다.
      위의 예제에서는 모두 3.10.1을 지정하고 있습니다.

      |Fess| 용 플러그인 4개는 maven.codelibs.org 에 공개되어 있으므로 URL로 지정합니다. ``opensearch-plugin install`` 의 ``groupId:artifactId:version`` 형식은 Maven Central만 참조합니다.

3. OpenSearch 설정

   ``config/opensearch.yml`` 에 다음 설정을 추가합니다.

   ::

       # 설정 동기화용 경로(절대 경로로 지정)
       configsync.config_path: /path/to/opensearch-3.10.1/config/dictionary/

       # 보안 플러그인 비활성화(개발 환경 전용)
       plugins.security.disabled: true

   .. important::

      ``configsync.config_path`` 에는 OpenSearch 설정 디렉터리(이 예에서는 ``/path/to/opensearch-3.10.1/config/``) 아래의 디렉터리를 지정하십시오.
      OpenSearch 3.8.0 이상에서는 사전 파일이 설정 디렉터리 밖에 있으면 인덱스 생성을 거부합니다.
      ``/path/to/opensearch-3.10.1/data/config/`` 등 설정 디렉터리 밖을 지정하면 |Fess| 는 인덱스를 생성할 수 없어 시작되지 않습니다.

   .. warning::

      **보안 관련 중요 주의사항**

      ``plugins.security.disabled: true`` 는 개발 환경이나 테스트 환경에서만 사용하십시오.
      운영 환경에서는 OpenSearch의 보안 플러그인을 활성화하고 적절한 인증·인가 설정을 수행하십시오.
      OpenSearch 2.12 이후 버전에서 보안 플러그인을 활성화하는 경우, 최초 시작 시 관리자 비밀번호(환경 변수 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``)를 설정해야 합니다.
      자세한 내용은 :doc:`security` 을 참조하십시오.

   .. tip::

      클러스터 이름 및 네트워크 설정 등 기타 설정은 환경에 맞게 조정하십시오.
      설정 예::

          cluster.name: fess-cluster
          node.name: fess-node-1
          network.host: 0.0.0.0
          discovery.type: single-node

   .. tip::

      OpenSearch의 힙 크기는 ``config/jvm.options`` 의 ``-Xms`` / ``-Xmx`` 로 설정합니다.
      사용 가능한 물리 메모리의 절반 이하이면서 32GB 미만을 기준으로, ``-Xms`` 와 ``-Xmx`` 에 동일한 값을 지정할 것을 권장합니다.

단계 2: |Fess| 설치
-------------------

1. |Fess| 다운로드 및 압축 해제

   `다운로드 사이트 <https://fess.codelibs.org/ko/downloads.html>`__ 에서 ZIP 버전을 다운로드합니다.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip
       $ cd fess-15.11.0

   .. note::

      경로에 공백 문자가 포함되지 않은 디렉터리를 선택하십시오(macOS에서도 마찬가지입니다). 경로에 공백 문자가 포함되어 있어도 ``bin/fess`` 는 시작되지만, ``bin/fess`` 의 인수( ``-p`` , ``-D`` 등)로 지정하거나 ``FESS_JAVA_OPTS`` 에 직접 작성한 값은 공백 문자에서 분리됩니다.

2. |Fess| 설정

   OpenSearch 연결 정보는 ``bin/fess.in.sh`` 에 있습니다. ``bin/fess-setup install opensearch`` 로 |Fess| 디렉터리의 ``opensearch/`` 에 설치하고 같은 호스트에서 실행하는 OpenSearch 라면 이 파일을 변경할 필요가 없습니다. ``SEARCH_ENGINE_HTTP_URL`` 의 기본값은 ``http://localhost:9200`` 이며, ``FESS_DICTIONARY_PATH`` 에는 ``dictionary/`` 가 설정됩니다. OpenSearch 는 이 상대 경로를 자신의 설정 디렉터리를 기준으로 해석하므로, 이는 해당 OpenSearch 의 ``config/dictionary`` 디렉터리를 가리킵니다. |Fess| 는 생성하는 각 인덱스의 애널라이저 설정에 이 값을 기록하므로, 상대 경로이면 OpenSearch 디렉터리가 이동하더라도(예: 인접한 디렉터리로 업그레이드) 인덱스를 계속 사용할 수 있습니다. 아래에 설명하는 대로 절대 경로를 설정할 수도 있습니다.

   .. note::

      절대 경로의 ``FESS_DICTIONARY_PATH`` 로 생성된 인덱스(예: |Fess| 15.9.0 에서 생성한 인덱스)는 그 절대 경로를 그대로 유지합니다. 상대 경로가 되는 것은 그 이후에 생성한 인덱스뿐입니다.

   다음 중 하나에 해당하는 경우에는 ``bin/fess.in.sh`` 를 편집합니다.

   - OpenSearch 를 위의 절차 1~3이나 Homebrew 등 다른 방법으로 설치한 경우, 또는 ``--dest`` 로 |Fess| 디렉터리 밖에 설치한 경우
   - |Fess| 디렉터리의 ``opensearch/`` 에 ``bin/fess-setup`` 으로 설치한 OpenSearch 가 두 개 이상 있는 경우(예: 두 버전). ``bin/fess.in.sh`` 는 어느 것을 사용하는지 판단할 수 없으므로 경고를 표시하고 ``FESS_DICTIONARY_PATH`` 를 설정하지 않습니다
   - OpenSearch 를 다른 호스트나 포트에서 실행하는 경우

   ::

       $ vi bin/fess.in.sh

   파일 앞부분에 있는 ``FESS_DICTIONARY_PATH`` 줄의 주석(``#``)을 해제하여 경로를 설정하고, 필요에 따라 ``SEARCH_ENGINE_HTTP_URL`` 줄의 URL 을 변경합니다.

   변경 전(기본 상태, 주석 줄은 생략)::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       #FESS_DICTIONARY_PATH=/var/lib/opensearch/config/

   변경 후::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       FESS_DICTIONARY_PATH=/path/to/opensearch-3.10.1/config/dictionary/

   .. note::

      - ``FESS_DICTIONARY_PATH`` 에는 OpenSearch의 ``opensearch.yml`` 에서 지정한 ``configsync.config_path`` 와 동일한 경로를 설정하십시오. 설정하지 않으면 |Fess| 는 인덱스를 생성할 수 없어 시작되지 않습니다.
      - ``configsync.config_path`` 가 해당 OpenSearch 의 ``config/dictionary`` 디렉터리( ``bin/fess-setup`` 이 설정하는 값)라면, 절대 경로 대신 ``FESS_DICTIONARY_PATH=dictionary/`` 를 지정할 수 있습니다.
      - OpenSearch를 다른 호스트에서 실행하는 경우 ``SEARCH_ENGINE_HTTP_URL`` 줄의 URL 을 그 호스트로 변경하십시오. 예: ``SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://192.168.1.100:9200}``. 이때 ``FESS_DICTIONARY_PATH`` 에는 그 서버의 ``configsync.config_path`` 를 설정합니다.
      - 파일을 편집하는 대신 |Fess| 를 시작하는 환경에서 두 변수를 export 할 수도 있습니다. export 한 ``SEARCH_ENGINE_HTTP_URL`` 은 파일의 URL 보다 우선하며, export 한 ``FESS_DICTIONARY_PATH`` 는 파일의 해당 줄이 주석 상태로 남아 있으면 사용됩니다.
      - 새로 ``SEARCH_ENGINE_HTTP_URL=...`` 줄을 추가하지 말고 기존 줄을 편집하십시오.

   .. tip::

      |Fess| 의 힙 크기를 변경하려면 ``bin/fess.in.sh`` 의 ``FESS_MIN_MEM`` (기본값: ``256m``) 과 ``FESS_MAX_MEM`` (기본값: ``2g``) 을 편집하거나 환경 변수 ``FESS_HEAP_SIZE`` 를 설정합니다.

3. 설치 확인

   설정 파일이 올바르게 편집되었는지 확인합니다::

       $ grep "SEARCH_ENGINE_HTTP_URL" bin/fess.in.sh
       $ grep "FESS_DICTIONARY_PATH" bin/fess.in.sh

   OpenSearch 를 시작한 후에는 ``bin/fess-setup check`` 로 OpenSearch 에 접속할 수 있는지, |Fess| 가 필요로 하는 플러그인이 설치되어 있는지, ``configsync`` 가 응답하는지 확인할 수 있습니다. 실패한 항목이 없으면 종료 코드 ``0`` 으로 종료합니다. OpenSearch 가 ``http://localhost:9200`` 에 있지 않은 경우에는 ``--url`` 을 지정하십시오.

단계 3: 시작
------------

시작 절차는 :doc:`run` 을 참조하십시오.

RPM 버전 설치
=============

RPM 버전은 Red Hat Enterprise Linux, CentOS, Fedora 등 RPM 기반 Linux 배포판에서 사용합니다.

단계 1: OpenSearch 설치
-----------------------

1. OpenSearch RPM 다운로드 및 설치

   `Download OpenSearch <https://opensearch.org/downloads.html>`__ 에서 RPM 패키지를 다운로드하여 설치합니다.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.rpm
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> rpm -ivh opensearch-3.10.1-linux-x64.rpm

   arm64(aarch64) 머신에서는 위 파일명의 ``linux-x64`` 를 ``linux-arm64`` 로 바꾸십시오(예: ``opensearch-3.10.1-linux-arm64.rpm``).

   .. note::

      OpenSearch 2.12 이후 버전에서는 패키지를 설치할 때 데모용 보안 설정도 함께 생성되므로 OpenSearch 관리자 비밀번호(|Fess| 의 ``admin`` 계정과는 별개입니다)가 필요합니다. 위와 같이 환경 변수 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` 로 지정하십시오. 지정하지 않으면 패키지의 설정 처리가 실패합니다. rpm 은 ``%post scriptlet failed`` 를 출력하지만 종료 코드는 0 이며 패키지는 설치된 상태로 남습니다. 이 경우 ``sudo rpm -e opensearch`` 로 패키지를 제거한 뒤 환경 변수를 지정하여 다시 설치하십시오.

      ``<password>`` 는 강력한 비밀번호로 바꾸십시오. 8~100자이며 대문자, 소문자, 숫자, 특수 문자를 각각 1자 이상 포함해야 하고, OpenSearch 의 강도 검사(``zxcvbn``)에서 ``strong`` 이상으로 평가되어야 합니다. 셸이 해석하는 문자가 포함된 경우에는 작은따옴표로 감싸십시오. 저장소에서 설치하는 경우에도 마찬가지입니다.

      이 지정은 패키지 설치에만 필요합니다. 아래 항목 3 의 ``plugins.security.disabled: true`` 는 개발 환경용으로 보안 플러그인을 비활성화하는 설정 그대로입니다. 운영 환경의 보안 설정은 :doc:`security` 을 참조하십시오.

   또는 저장소를 추가하여 설치할 수도 있습니다.
   자세한 내용은 `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/rpm/>`__ 를 참조하십시오.

2. OpenSearch 플러그인 설치

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   터미널이 연결되어 있지 않은 환경(스크립트, 컨테이너 빌드, 자동화 도구 등)에서는 추가 권한을 요청하는 플러그인에 대한 ``opensearch-plugin install`` 의 확인(``Continue with installation?``)에 응답할 수 없어 그러한 플러그인이 설치되지 않습니다. 입력이 ``/dev/null`` 인 경우(터미널 없는 ``sudo`` 도 마찬가지)에는 몇 초 후 ``IllegalStateException: unable to read from standard input`` 을 출력하고 코드 ``1`` 로 종료하며, 입력이 열려 있지만 아무 응답도 오지 않는 경우에는 계속 기다리며 끝나지 않습니다. 명령에 ``--batch`` (``-b``) 를 붙이면 확인을 건너뜁니다.

3. OpenSearch 설정

   ``/etc/opensearch/opensearch.yml`` 에 다음 설정을 추가합니다.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   추가할 설정::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   사전 파일용 디렉터리를 생성합니다::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      ``configsync.config_path`` 에는 OpenSearch 설정 디렉터리 ``/etc/opensearch/`` 아래의 디렉터리를 지정하십시오.
      OpenSearch 3.8.0 이상에서는 사전 파일이 설정 디렉터리 밖에 있으면 인덱스 생성을 거부합니다.
      ``/var/lib/opensearch/data/config/`` 등 설정 디렉터리 밖을 지정하면 |Fess| 는 인덱스를 생성할 수 없어 시작되지 않습니다.

   .. warning::

      운영 환경에서는 ``plugins.security.disabled: true`` 를 사용하지 마십시오.
      :doc:`security` 을 참조하여 적절한 보안 설정을 수행하십시오.

단계 2: |Fess| 설치
-------------------

1. |Fess| RPM 설치

   `다운로드 사이트 <https://fess.codelibs.org/ko/downloads.html>`__ 에서 RPM 패키지를 다운로드하여 설치합니다.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.rpm
       $ sudo rpm -ivh fess-15.11.0.rpm

2. |Fess| 설정

   RPM 버전에서는 환경 변수 설정 파일 ``/etc/sysconfig/fess`` 를 편집합니다.
   이 파일은 패키지 업그레이드 시에도 유지됩니다(``/usr/share/fess/bin/fess.in.sh`` 는 업그레이드 시 덮어써지므로 직접 편집하지 마십시오).

   ::

       $ sudo vi /etc/sysconfig/fess

   OpenSearch 연결 정보를 설정합니다. ``FESS_DICTIONARY_PATH`` 의 기본값 ``/var/lib/opensearch/config/`` 는 절차 3의 ``configsync.config_path`` 와 다르므로 다음과 같이 변경합니다. ``SEARCH_ENGINE_HTTP_URL`` 은 필요에 따라 변경하십시오::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      ``FESS_DICTIONARY_PATH`` 는 ``opensearch.yml`` 의 ``configsync.config_path`` 와 동일한 경로를 지정하십시오.

3. 서비스 등록 및 활성화

   systemd를 사용하여 서비스를 활성화합니다(RHEL 8 이상, CentOS 8 이상에서는 systemd가 표준입니다)::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      |Fess| 서비스는 OpenSearch 서비스에 의존하므로 OpenSearch를 먼저 시작해야 합니다.

   .. note::

      systemd를 사용하지 않는 기존 환경에서는 ``chkconfig`` 로 |Fess| 를 등록할 수 있습니다::

          $ sudo /sbin/chkconfig --add fess

단계 3: 시작
------------

시작 절차는 :doc:`run` 을 참조하십시오.

DEB 버전 설치
=============

DEB 버전은 Debian, Ubuntu 등 DEB 기반 Linux 배포판에서 사용합니다.

단계 1: OpenSearch 설치
-----------------------

1. OpenSearch DEB 다운로드 및 설치

   `Download OpenSearch <https://opensearch.org/downloads.html>`__ 에서 DEB 패키지를 다운로드하여 설치합니다.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.deb
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> dpkg -i opensearch-3.10.1-linux-x64.deb

   arm64(aarch64) 머신에서는 위 파일명의 ``linux-x64`` 를 ``linux-arm64`` 로 바꾸십시오(예: ``opensearch-3.10.1-linux-arm64.deb``).

   .. note::

      OpenSearch 2.12 이후 버전에서는 패키지를 설치할 때 데모용 보안 설정도 함께 생성되므로 OpenSearch 관리자 비밀번호(|Fess| 의 ``admin`` 계정과는 별개입니다)가 필요합니다. 위와 같이 환경 변수 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` 로 지정하십시오. 지정하지 않으면 설치가 실패합니다(dpkg 가 ``error processing package opensearch`` 를 출력합니다).

      ``<password>`` 는 강력한 비밀번호로 바꾸십시오. 8~100자이며 대문자, 소문자, 숫자, 특수 문자를 각각 1자 이상 포함해야 하고, OpenSearch 의 강도 검사(``zxcvbn``)에서 ``strong`` 이상으로 평가되어야 합니다. 셸이 해석하는 문자가 포함된 경우에는 작은따옴표로 감싸십시오. 저장소에서 설치하는 경우에도 마찬가지입니다.

      이 지정은 패키지 설치에만 필요합니다. 아래 항목 3 의 ``plugins.security.disabled: true`` 는 개발 환경용으로 보안 플러그인을 비활성화하는 설정 그대로입니다. 운영 환경의 보안 설정은 :doc:`security` 을 참조하십시오.

   또는 저장소를 추가하여 설치할 수도 있습니다.
   자세한 내용은 `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/>`__ 를 참조하십시오.

2. OpenSearch 플러그인 설치

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   터미널이 연결되어 있지 않은 환경(스크립트, 컨테이너 빌드, 자동화 도구 등)에서는 추가 권한을 요청하는 플러그인에 대한 ``opensearch-plugin install`` 의 확인(``Continue with installation?``)에 응답할 수 없어 그러한 플러그인이 설치되지 않습니다. 입력이 ``/dev/null`` 인 경우(터미널 없는 ``sudo`` 도 마찬가지)에는 몇 초 후 ``IllegalStateException: unable to read from standard input`` 을 출력하고 코드 ``1`` 로 종료하며, 입력이 열려 있지만 아무 응답도 오지 않는 경우에는 계속 기다리며 끝나지 않습니다. 명령에 ``--batch`` (``-b``) 를 붙이면 확인을 건너뜁니다.

3. OpenSearch 설정

   ``/etc/opensearch/opensearch.yml`` 에 다음 설정을 추가합니다.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   추가할 설정::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   사전 파일용 디렉터리를 생성합니다::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      ``configsync.config_path`` 에는 OpenSearch 설정 디렉터리 ``/etc/opensearch/`` 아래의 디렉터리를 지정하십시오.
      OpenSearch 3.8.0 이상에서는 사전 파일이 설정 디렉터리 밖에 있으면 인덱스 생성을 거부합니다.
      ``/var/lib/opensearch/data/config/`` 등 설정 디렉터리 밖을 지정하면 |Fess| 는 인덱스를 생성할 수 없어 시작되지 않습니다.

   .. warning::

      운영 환경에서는 ``plugins.security.disabled: true`` 를 사용하지 마십시오.
      :doc:`security` 을 참조하여 적절한 보안 설정을 수행하십시오.

단계 2: |Fess| 설치
-------------------

1. |Fess| DEB 설치

   `다운로드 사이트 <https://fess.codelibs.org/ko/downloads.html>`__ 에서 DEB 패키지를 다운로드하여 설치합니다.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.deb
       $ sudo dpkg -i fess-15.11.0.deb

2. |Fess| 설정

   DEB 버전에서는 환경 변수 설정 파일 ``/etc/default/fess`` 를 편집합니다.
   이 파일은 패키지 업그레이드 시에도 유지됩니다(``/usr/share/fess/bin/fess.in.sh`` 는 업그레이드 시 덮어써지므로 직접 편집하지 마십시오).

   ::

       $ sudo vi /etc/default/fess

   OpenSearch 연결 정보를 설정합니다. ``FESS_DICTIONARY_PATH`` 의 기본값 ``/var/lib/opensearch/config/`` 는 절차 3의 ``configsync.config_path`` 와 다르므로 다음과 같이 변경합니다. ``SEARCH_ENGINE_HTTP_URL`` 은 필요에 따라 변경하십시오::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      ``FESS_DICTIONARY_PATH`` 는 ``opensearch.yml`` 의 ``configsync.config_path`` 와 동일한 경로를 지정하십시오.

3. 서비스 등록 및 활성화

   systemd를 사용하여 서비스를 활성화합니다::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      |Fess| 서비스는 OpenSearch 서비스에 의존하므로 OpenSearch를 먼저 시작해야 합니다.

단계 3: 시작
------------

시작 절차는 :doc:`run` 을 참조하십시오.

설치 후 확인
============

설치가 완료되면 다음을 확인하십시오:

1. **설정 파일 확인**

   - OpenSearch 설정 파일(opensearch.yml)
   - |Fess| 설정 파일

     - ZIP 버전: ``bin/fess.in.sh``
     - RPM 버전: ``/etc/sysconfig/fess``
     - DEB 버전: ``/etc/default/fess``

2. **디렉터리 권한**

   설정에서 지정한 디렉터리(``configsync.config_path`` / ``FESS_DICTIONARY_PATH``)가 존재하며 적절한 권한이 설정되어 있는지 확인합니다.

   ZIP 버전의 경우::

       $ ls -ld /path/to/opensearch-3.10.1/config/dictionary/

   RPM/DEB 버전의 경우::

       $ sudo ls -ld /etc/opensearch/dictionary/

3. **커널 파라미터 확인**

   ::

       $ sysctl vm.max_map_count

   값이 ``262144`` 이상인지 확인합니다.

4. **Java 버전 확인**

   ::

       $ java -version

   Java 21이 설치되어 있는지 확인합니다.

다음 단계
=========

설치가 완료되면 다음 문서를 참조하십시오:

- :doc:`run` - |Fess| 시작 및 초기 설정
- :doc:`security` - 운영 환경의 보안 설정
- :doc:`troubleshooting` - 문제 해결

자주 묻는 질문
==============

Q: OpenSearch 버전은 다른 버전에서도 작동합니까?
------------------------------------------------

A: |Fess| 는 특정 버전의 OpenSearch에 의존합니다.
플러그인 호환성을 보장하기 위해 권장 버전(3.10.1)을 사용할 것을 강력히 권장합니다.
다른 버전을 사용하는 경우 플러그인 버전도 적절히 조정해야 합니다.

Q: 여러 |Fess| 인스턴스에서 동일한 OpenSearch를 공유할 수 있습니까?
-------------------------------------------------------------------

A: 가능하지만 권장하지 않습니다. 각 |Fess| 인스턴스에는 전용 OpenSearch 클러스터를 준비할 것을 권장합니다.
여러 |Fess| 인스턴스에서 OpenSearch를 공유하는 경우 인덱스 이름 충돌에 주의하십시오.

Q: OpenSearch를 클러스터 구성으로 만드는 방법은?
------------------------------------------------

A: OpenSearch 공식 문서 `Cluster formation <https://opensearch.org/docs/latest/tuning-your-cluster/cluster/>`__ 을 참조하십시오.
클러스터 구성으로 만드는 경우 ``discovery.type: single-node`` 설정을 제거하고 적절한 클러스터 설정을 추가해야 합니다.
