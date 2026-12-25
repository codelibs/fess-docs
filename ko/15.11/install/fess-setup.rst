====================
fess-setup 명령
====================

``bin/fess-setup`` (Windows 에서는 ``bin\fess-setup.bat`` )은 |Fess| 의 ZIP, RPM, DEB 패키지에 포함되어 있습니다(아래의 경로 예는 ZIP 패키지의 경우입니다). |Fess| 에 필요하지만 배포물에 포함되지 않은 것, 즉 |Fess| 가 필요로 하는 플러그인을 넣은 OpenSearch, Playwright 플러그인이 사용하는 Node.js, |Fess| 플러그인, 테마를 설치합니다. 설치 상태를 진단할 수도 있습니다. ``admin`` 사용자의 초기 비밀번호와 암호화 키도 설정합니다(``init``). 암호화 키를 변경할 때 저장된 값을 새 키로 옮길 수도 있습니다( ``rekey`` ).

|Fess| 디렉터리에서 실행합니다. 인수 없이 실행하면 명령 목록을 표시합니다.

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   RPM / DEB 패키지에서는 ``/usr/share/fess/bin`` 의 ``fess``, ``fess-setup``, ``fess.in.sh``, ``generate-thumbnail`` 은 ``fess`` 사용자 소유이며, ``fess`` 사용자가 수정할 수 있습니다. 관리자가 ``sudo`` 로 ``fess-setup`` 을 실행하면 ``fess`` 사용자가 수정할 수 있는 스크립트를 ``root`` 로 실행하게 됩니다. 실행하기 전에 스크립트가 변경되지 않았는지 확인하십시오.

종료 코드
==========

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - 코드
     - 의미
   * - ``0``
     - 명령이 성공했습니다.
   * - ``1``
     - 명령이 실패했습니다. 예를 들어 다운로드에 실패한 경우, 지정한 버전이 존재하지 않는 경우, 이 플랫폼용 OpenSearch 배포판이 없는 경우, ``check`` 가 문제를 발견한 경우입니다.
   * - ``2``
     - 명령줄이 잘못되었습니다. 알 수 없는 명령을 지정했거나 플러그인 이름 등의 인수가 부족한 경우입니다.

OpenSearch 와 Node.js 설치
============================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

이 |Fess| 가 지원하는 버전의 OpenSearch 를 |Fess| 디렉터리의 ``opensearch/`` 에 다운로드하고, |Fess| 가 필요로 하는 4개의 플러그인( ``opensearch-analysis-fess`` , ``opensearch-analysis-extension`` , ``opensearch-minhash`` , ``opensearch-configsync`` )을 설치한 다음, 해당 OpenSearch 의 ``config/opensearch.yml`` 에 다음 설정을 추가합니다.

- ``configsync.config_path`` (값은 해당 OpenSearch 의 ``config/dictionary`` 디렉터리)
- ``plugins.security.disabled: true``

또한 |Fess| 가 사용하지 않는 번들 플러그인 ``opensearch-security-analytics`` 와 ``opensearch-performance-analyzer`` 를 제거합니다. Docker 이미지의 OpenSearch 와 같은 구성입니다. 배포본에 포함되지 않은 플러그인은 건너뜁니다.

``opensearch.yml`` 에 이미 있는 설정은 다시 추가하지 않으며, ``plugins.security.*`` 설정이 하나라도 있으면 ``plugins.security.disabled: true`` 를 추가하지 않습니다. OpenSearch 디렉터리가 이미 있으면 다운로드를 건너뛰므로, 기존 설치에 대해 다시 실행하면 부족한 설정만 추가됩니다.

명령은 추가한 설정을 표시한 다음, ``bin/fess.in.sh`` 가 이 OpenSearch 를 자동으로 찾을 수 있는지 표시합니다. |Fess| 디렉터리의 ``opensearch/`` 아래에서 ``config/dictionary`` 디렉터리를 가진 OpenSearch 가 이것 하나뿐이면 찾을 수 있습니다. 이때 ``bin/fess.in.sh`` (Windows 에서는 ``bin\fess.in.bat`` )가 ``FESS_DICTIONARY_PATH`` 를 ``dictionary/`` 로 설정합니다. OpenSearch 는 이 상대 경로를 자신의 설정 디렉터리를 기준으로 해석하므로, 이는 해당 OpenSearch 의 ``config/dictionary`` 디렉터리를 가리킵니다. 같은 호스트에서 실행하는 OpenSearch 라면 그 밖의 설정은 필요하지 않습니다. 찾을 수 없으면 설정해야 할 ``SEARCH_ENGINE_HTTP_URL`` 과 ``FESS_DICTIONARY_PATH`` 값을 표시합니다. 설정 방법은 :doc:`install-linux` 또는 :doc:`install-windows` 를 참조하십시오. 상대 경로로 두면 OpenSearch 디렉터리가 이동하더라도(예: 인접한 디렉터리로 업그레이드) |Fess| 가 만든 인덱스를 계속 사용할 수 있습니다. 절대 경로 ``FESS_DICTIONARY_PATH`` 를 설정할 수도 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 옵션
     - 설명
   * - ``--dest <dir>``
     - OpenSearch 를 압축 해제할 디렉터리를 |Fess| 디렉터리의 ``opensearch/`` 대신 지정합니다. ``bin/fess.in.sh`` 는 이 디렉터리 밖에 있는 OpenSearch 를 찾지 않습니다.
   * - ``--version <version>``
     - 설치할 OpenSearch 버전입니다. 플러그인도 같은 버전으로 설치됩니다.
   * - ``--keep-bundled-plugins``
     - 번들 플러그인( ``opensearch-security-analytics`` , ``opensearch-performance-analyzer`` )을 제거하지 않고 배포본 그대로 둡니다.

OpenSearch 공식 배포판은 Linux 용과 Windows 용뿐입니다. macOS 등 그 밖의 플랫폼에서는 아무것도 다운로드하지 않고 종료 코드 ``1`` 로 종료하며, Homebrew 로 OpenSearch 를 설치하고 ``install opensearch-plugins`` 로 플러그인을 넣는 방법 또는 Docker 를 사용하는 방법을 안내합니다.

.. warning::

   ``plugins.security.disabled: true`` 를 설정한 OpenSearch 는 인증 없이 요청을 받아들입니다. OpenSearch 는 ``network.host`` 를 설정하지 않는 한 루프백 주소에서만 수신 대기합니다. 그 밖의 주소에서 수신 대기하기 전에 대신 보안 플러그인을 설정하십시오. 자세한 내용은 :doc:`security` 을 참조하십시오.

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

이미 있는 OpenSearch 에 |Fess| 가 필요로 하는 4개의 플러그인을 설치합니다. 해당 OpenSearch 의 ``bin/opensearch-plugin install`` 을 4번 실행하는 대신 사용할 수 있습니다. ``--opensearch-home`` 에는 OpenSearch 설치 디렉터리를 지정합니다(필수). ``--version`` 은 플러그인 버전이며, OpenSearch 버전과 일치시켜야 합니다.

요청한 버전으로 이미 설치된 플러그인은 그대로 둡니다. 다른 버전의 플러그인이 설치되어 있으면(예: 이전 릴리스의 플러그인이 남아 있는 OpenSearch 디렉터리), 명령은 나머지 플러그인도 시도한 뒤 해당 플러그인마다 설치된 버전과 요청한 버전, ``opensearch-plugin remove`` 명령을 표시하고 종료 코드 ``1`` 로 끝납니다. 그 플러그인을 삭제한 후 명령을 다시 실행하십시오( :doc:`upgrade` 참조).

이 명령은 ``opensearch.yml`` 을 변경하지 않습니다. ``configsync.config_path`` 등의 설정은 :doc:`install-linux` 또는 :doc:`install-windows` 에 따라 직접 추가하십시오.

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

Playwright 플러그인(Playwright 크롤러용 ``fess-crawler-playwright`` 와 썸네일 생성용 ``fess-thumbnail-playwright`` )이 필요로 하는 Node.js 를 |Fess| 디렉터리의 ``nodejs/`` 에 다운로드합니다. ``bin/fess.in.sh`` (Windows 에서는 ``bin\fess.in.bat`` )가 이를 찾아 ``PLAYWRIGHT_NODEJS_PATH`` 를 설정합니다. ``--dest`` 로 |Fess| 디렉터리 밖에 압축 해제한 경우에는 대신 ``bin/fess.in.sh`` 에 추가할 ``PLAYWRIGHT_NODEJS_PATH`` 줄을 표시합니다. ``--version`` 으로 다른 버전의 Node.js 를 지정할 수 있습니다. Playwright 크롤러에 대해서는 :doc:`../config/crawler-advanced` 을 참조하십시오.

Windows 서비스에는 ``fess.in.bat`` 에서 설정하는 환경 변수가 전달되지 않으므로, 서비스에서 사용하려면 ``PLAYWRIGHT_NODEJS_PATH`` 를 시스템 환경 변수로 설정하십시오.

초기 설정
=========

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

``fess_config.properties`` 에서 기본값이 공개되어 있는 두 값을 설정합니다. ``admin`` 사용자의 초기 비밀번호( ``index.user.initial_password`` , 기본 제공 값은 ``admin`` )와 암호화 키( ``app.cipher.key`` , 기본 제공 값은 ``___change__me___`` )입니다. |Fess| 를 처음 시작하기 전에 한 번만 실행하십시오. 파일에 없는 키는 ``fess-setup`` 이 추가했음을 나타내는 주석과 함께 파일 끝에 추가됩니다.

초기 비밀번호는 |Fess| 가 처음 시작할 때 사용자 인덱스를 만들면서 읽습니다. 이후에는 ``admin`` 계정이 인덱스에 저장되어 있으므로, 나중에 ``init`` 을 실행해도 ``admin`` 사용자의 비밀번호는 바뀌지 않습니다.

암호화 키는 |Fess| 가 크롤링 설정과 데이터 스토어 설정에 저장하는 비밀번호를 암호화하는 데 사용되며, 어떤 키로 저장한 값은 다른 키로는 읽을 수 없습니다. 따라서 ``init`` 은 암호화 키가 기본 제공 값 그대로이거나 비어 있는 동안에만 키를 바꿉니다. 이 때문에 두 번째 실행은 어느 값도 바꾸지 않고 실패합니다. ``--force`` 를 지정하면 바꿉니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 옵션
     - 설명
   * - ``--admin-password <password>``
     - 초기 비밀번호입니다. 생략하면 영문자와 숫자 16자의 비밀번호를 무작위로 생성하고, ``Password of the admin user:`` 뒤에 한 번만 표시합니다. 비밀번호는 파일에도 평문으로 기록됩니다. 명령줄에 지정한 비밀번호는 같은 머신의 다른 사용자에게 보입니다. ``admin`` , 빈 값, 앞뒤에 공백이 있는 값, 제어 문자가 포함된 값은 지정할 수 없습니다. ``app.password.algorithm`` 이 ``bcrypt`` (기본값)이거나 설정되어 있지 않으면, UTF-8로 72바이트를 넘는 값도 지정할 수 없습니다.
   * - ``--cipher-key <key>``
     - 암호화 키입니다. 생략하면 영문자와 숫자 32자의 키를 무작위로 생성합니다. 지정하는 키는 공백이 없는 인쇄 가능한 ASCII 문자 16자, 24자 또는 32자(AES 키 길이)여야 하며, 기본 제공 값이어서는 안 됩니다. 키는 보관하십시오. 어떤 키로 |Fess| 가 저장한 값은 다른 키로는 읽을 수 없습니다.
   * - ``--config <file>``
     - 변경할 ``fess_config.properties`` 입니다. 기본값은 |Fess| 디렉터리의 ``app/WEB-INF/classes/fess_config.properties`` 입니다. 이 파일이 없으면(RPM / DEB 패키지 등) ``/etc/fess/fess_config.properties`` 입니다.
   * - ``--force``
     - 기본 제공 값이 아니게 된 암호화 키를 바꿉니다. 이전 키로 |Fess| 가 저장한 값은 ``rekey`` 로 변환하기 전까지 읽을 수 없습니다.

``init`` 은 값이 받아들여지지 않는 경우(위의 옵션 참조), ``--config`` 로 지정한 파일이 없는 경우, 암호화 키가 이미 변경되었는데 ``--force`` 를 지정하지 않은 경우, 파일의 ``app.cipher.algorithm`` 이 ``aes`` 가 아닌 값으로 설정된 경우( ``init`` 은 ``aes`` 용 키만 설정합니다)에는 아무것도 변경하지 않고 종료 코드 ``1`` 로 종료합니다. 알 수 없는 옵션이나 값이 없는 옵션은 종료 코드 ``2`` 로 종료합니다.

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

``app.cipher.key`` 를 변경하면 이전 키로 저장한 값은 읽을 수 없게 됩니다. ``rekey`` 는 그 값을 현재 사용하는 키로 다시 암호화합니다. 변환 대상은 다음과 같습니다.

- 웹 / 파일 인증, 크롤링 설정, 데이터 스토어 설정에 저장된 비밀번호와 ``{cipher}`` 값
- ``system.properties`` 의 ``{cipher}`` 값(LDAP 관리자 비밀번호 등)
- 로그인 사용자의 즐겨찾기(사용자 코드는 암호화 키로 만들어집니다)

검색 로그, 클릭 로그, 채팅 로그는 다시 쓰지 않으므로, 분석에서는 키 변경 전후의 같은 사용자가 서로 다른 사용자로 집계됩니다.

절차는 다음과 같습니다.

#. 검색 엔진의 데이터와 ``system.properties`` 를 백업합니다.
#. |Fess| 를 중지합니다. 검색 엔진은 계속 실행해 둡니다.
#. ``fess_config.properties`` 의 ``app.cipher.key`` 또는 환경 변수 ``FESS_CONFIG_APP_CIPHER_KEY`` 에 새 키(ASCII 문자 16자, 24자 또는 32자)를 설정합니다.
#. ``bin/fess-setup rekey`` 로 변환 대상을 확인합니다. 아무것도 쓰지 않습니다.
#. ``bin/fess-setup rekey --apply`` 로 변환합니다.
#. |Fess| 를 시작합니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 옵션
     - 설명
   * - ``--apply``
     - 변환을 실행합니다. 지정하지 않으면 대상만 표시합니다.
   * - ``--old-key <key>``
     - 값을 저장할 때 사용한 키입니다. 기본값은 배포본의 값 ``___change__me___`` 입니다. 명령줄에 지정한 키는 같은 컴퓨터의 다른 사용자에게도 보입니다.
   * - ``--config <file>``
     - 읽어 들일 ``fess_config.properties`` 입니다. 기본값은 ``init`` 와 같습니다.
   * - ``--system-properties <file>``
     - 변환할 ``system.properties`` 입니다. 기본값은 ``FESS_CONF_PATH`` 가 설정되어 있으면 그 디렉터리, 그렇지 않으면 ZIP 패키지는 ``app/WEB-INF/conf`` , RPM / DEB 패키지는 ``/etc/fess`` 의 파일입니다.
   * - ``--url <engine url>``
     - 검색 엔진의 URL입니다. 생략하면 환경 변수 ``SEARCH_ENGINE_HTTP_URL`` , 그다음 ``search_engine.http.url`` 을 사용합니다.

키와 검색 엔진 연결 설정은 ``fess_config.properties`` 와 명령을 실행하는 셸의 ``FESS_CONFIG_*`` 환경 변수에서 읽습니다. ``/etc/sysconfig/fess`` , ``/etc/default/fess`` , ``bin/fess.in.sh`` 는 읽지 않으므로 거기에 설정한 값은 먼저 export하십시오. ``system.properties`` 는 서버마다 있는 파일이므로, 비밀번호를 저장한 모든 서버에서 실행하십시오. ``sudo`` 는 export한 환경 변수를 전달하지 않을 수 있으므로, 명령이 출력하는 파일과 URL을 확인하십시오.

Docker에서는 |Fess| 서비스의 환경 변수에 ``FESS_CONFIG_APP_CIPHER_KEY`` 를 추가하고, |Fess| 를 중지한 상태에서 새 컨테이너로 실행합니다. 이미지와 마찬가지로 ``/opt/fess`` 에 ``fess_config.properties`` 나 ``system.properties`` 가 있으면 그것을 읽습니다.

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

volume에 두지 않은 ``system.properties`` 는 새 컨테이너에서 볼 수 없고 컨테이너를 다시 만들면 사라지므로, LDAP 관리자 비밀번호는 나중에 다시 입력하십시오.

두 키 모두로 읽을 수 없는 값은 변경하지 않고 목록으로 표시하며, 종료 코드 ``1`` 로 종료합니다. 다시 실행해도 변환된 값은 바뀌지 않습니다. 검색 엔진에 |Fess| 의 설정 인덱스가 없으면 아무것도 변경하지 않습니다. 변경 전에 만든 백업이나 설정 내보내기에는 이전 키의 값이 들어 있으므로, 복원한 경우에는 다시 실행하십시오.

플러그인 관리
================

다음 명령은 |Fess| 설치의 플러그인 디렉터리 ``app/WEB-INF/plugin`` 을 대상으로 합니다. 플러그인을 설치, 업그레이드, 삭제한 후에는 |Fess| 를 재시작하십시오. 플러그인은 관리 화면의 "시스템 > 플러그인" 페이지에서도 관리할 수 있습니다. :doc:`../admin/plugin-guide` 을 참조하십시오.

``install plugin`` , ``list plugins`` , ``list installed`` , ``upgrade plugins`` , ``remove plugin`` , ``check`` 에는 ``--dest <dir>`` 을 지정할 수 있습니다. ``app/WEB-INF/plugin`` 대신 사용할 플러그인 디렉터리를 지정하며, 플러그인 jar 가 놓이는 디렉터리 자체를 가리킵니다(그 상위 디렉터리가 아닙니다). 상대 경로는 |Fess| 디렉터리가 아니라 명령을 실행한 현재 디렉터리를 기준으로 합니다. ``install opensearch`` 와 ``install nodejs`` 의 ``--dest`` 는 아카이브를 압축 해제할 디렉터리를 가리킵니다.

``install plugin`` , ``list plugins`` , ``upgrade plugins`` 에는 ``--repository <url>`` 을 지정할 수 있습니다. 지정하면 버전 목록, jar, 체크섬을 모두 그 하나의 Maven 저장소(사내 미러 등)에서 가져오며, 기본 릴리스 저장소, 스냅샷 저장소, GitHub 은 사용하지 않습니다.

``--repository`` 에는 ``file:///`` 로 시작하는 URL 도 지정할 수 있습니다. 인터넷에 연결할 수 없는 서버에서는 Maven 저장소의 사본을 서버에 두고 그 디렉터리를 지정합니다. 지정하는 것은 각 플러그인의 디렉터리( ``<name>/maven-metadata.xml`` 등)를 포함하는 디렉터리로, 기본 저장소의 ``https://maven.codelibs.org/release/org/codelibs/fess/`` 에 해당하는 위치입니다. 버전 확인과 체크섬 검증은 HTTP 저장소와 같은 방식으로 이루어집니다.

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

``http`` , ``https`` , ``file`` 이외의 스킴이나 스킴이 없는 URL 은 한 줄의 오류로 거부됩니다.

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

``fess-script-groovy`` 나 ``fess-ds-git`` 등 |Fess| 플러그인을 하나 이상 설치합니다. 버전을 붙이지 않은 이름에는 이 |Fess| 용으로 빌드된 최신 버전이 설치됩니다. ``<name>:<version>`` 으로 해당 플러그인의 버전을 고정할 수 있으며, ``--version`` 은 자체 버전이 없는 모든 이름에 사용됩니다. 새 버전의 설치가 완료된 후에 같은 플러그인의 이전 버전이 삭제됩니다.

jar 는 플러그인의 GitHub 릴리스에서 가져오며, 릴리스에 해당 파일이 없으면 Maven 저장소에서 가져옵니다. 어느 경우든 Maven 저장소가 공개하는 SHA-1 체크섬으로 검증합니다. |Fess| 의 개발 빌드에서는 같은 계열의 스냅샷 빌드도 설치 대상이 되며, 스냅샷이 우선됩니다.

사용 예는 :doc:`../admin/plugin-guide` 을 참조하십시오.

설치할 수 있는 것은 |Fess| 가 읽어 들이는 종류의 플러그인(이름이 ``fess-ds-`` , ``fess-ingest-`` , ``fess-script-`` , ``fess-webapp-`` , ``fess-thumbnail-`` , ``fess-crawler-`` , ``fess-llm-`` , ``fess-storage-`` , ``fess-sso-`` 로 시작하는 것)뿐입니다. ``list plugins`` 에 표시되는 것과 같습니다. 그 밖의 이름( ``fess-theme-*`` , ``fess`` , ``fess-crawler`` 등의 라이브러리)을 지정하면 아무것도 다운로드하지 않고 한 줄의 오류를 표시한 후 종료 코드 2로 종료합니다. 여러 이름 중 하나라도 해당하면 아무것도 설치하지 않습니다. 테마는 ``install theme`` 으로 설치하십시오.

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

이 |Fess| 용으로 공개된 플러그인 목록을 표시하고, 설치된 플러그인에는 ``(installed: <version>)`` 을 붙입니다. 설치되어 있지만 저장소에 공개되지 않은 플러그인(로컬에서 빌드한 jar 등)은 따로 표시합니다. |Fess| 의 개발 빌드에서는 스냅샷 저장소도 참조합니다.

저장소에 공개되어 있어도 이 |Fess| 계열용 빌드가 없는 플러그인에는 ``(no build for <line>)`` (예: ``(no build for 15.11)`` )이 붙습니다. ``install plugin`` 은 이러한 플러그인을 설치하지 않습니다. 플러그인의 공개 버전을 읽을 수 없는 경우에는 아무것도 붙지 않습니다.

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

설치된 플러그인과 그 버전을 저장소에 조회하지 않고 표시합니다.

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

설치된 모든 플러그인을 이 |Fess| 에 맞는 버전으로 다시 설치합니다. 이미 그 버전인 플러그인은 그대로 둡니다. ``app/WEB-INF/plugin`` 의 플러그인은 특정 |Fess| 릴리스용으로 빌드되므로, |Fess| 를 업그레이드한 후에 이 명령을 실행하십시오.

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

지정한 플러그인의 설치된 jar 를 삭제합니다. 설치되지 않은 이름은 그 사실을 표시할 뿐이며, 종료 코드에는 영향을 주지 않습니다.

.. _fess-setup-offline:

인터넷에 연결할 수 없는 환경
----------------------------

``install plugin`` , ``list plugins`` , ``upgrade plugins`` 는 플러그인을 인터넷상의 저장소에서 가져옵니다. 관리 화면의 "시스템 > 플러그인" 설치 화면도 설치할 수 있는 플러그인 목록을 저장소( ``plugin.repositories`` )에서 가져오므로, 외부에 연결할 수 없는 환경에서는 목록을 표시할 수 없습니다.

이러한 환경에서는 플러그인 jar 를 직접 가져와 설치합니다.

1. 인터넷에 연결할 수 있는 환경에서 |Fess| ZIP 패키지와 필요한 플러그인 jar 를 다운로드합니다. jar 는 ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar`` 에서 가져올 수 있습니다. 이 |Fess| 에 맞는 버전( |Fess| 15.11 이라면 15.11.x)을 선택하십시오.
2. 대상 환경에서 ZIP 을 압축 해제하고, jar 를 ``app/WEB-INF/plugin/`` 에 둡니다. |Fess| 시작 후에 관리 화면 플러그인 설치 화면의 "로컬" 탭에서 업로드할 수도 있습니다( :doc:`../admin/plugin-guide` 참조).
3. |Fess| 를 시작합니다. 실행 중에 jar 를 둔 경우에는 재시작하십시오.

플러그인 jar 를 하나씩 가져오는 대신, Maven 저장소의 필요한 부분( ``org/codelibs/fess/<name>/`` 디렉터리)을 복사해 가져온 후 ``--repository file:///...`` 를 지정하여 ``install plugin`` 으로 설치할 수도 있습니다. 이 경우에도 체크섬이 검증됩니다.

테마 관리
=========

이 명령들은 |Fess| 설치 디렉터리의 ``app/themes`` 를 대상으로 합니다. 테마를 설치하거나 삭제한 뒤에는 |Fess| 를 재시작하거나 [시스템 > 테마] 페이지에서 [다시 로드] 를 클릭하십시오. 테마는 같은 페이지에서 업로드할 수도 있습니다. :doc:`../admin/theme-guide` 를 참조하십시오.

``install theme`` , ``list themes`` , ``remove theme`` 에도 같은 방식으로 ``--dest <dir>`` 을 지정할 수 있으며, ``app/themes`` 대신 사용할 테마 디렉터리를 지정합니다.

테마의 버전은 그 테마가 대상으로 하는 |Fess| 계열을 나타냅니다. 즉 ``15.11.0`` 은 |Fess| 15.11 용 테마입니다. 따라서 버전 없이 이름만 지정하면 플러그인과 마찬가지로 이 |Fess| 용으로 만들어진 테마가 선택됩니다.

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

``docuforge`` 나 ``voicebox`` 같은 테마를 설치합니다. 버전이 없는 이름은 이 |Fess| 용으로 만들어진 최신 버전을 설치합니다. ``<name>:<version>`` 은 그 테마의 버전을 고정하고, ``--version`` 은 자체 버전이 없는 모든 이름에 적용됩니다.

아카이브는 Maven 저장소가 공개한 SHA-1 체크섬과 대조된 뒤 ``app/themes/<name>`` 에 압축 해제됩니다. 같은 이름으로 이미 설치된 테마는 관리 화면에서 교체한 경우와 같은 기간 동안 백업으로 보관됩니다(기본 7일, ``theme.upload.attic.retention.days`` ).

다운로드, 압축 해제, 매니페스트 검사는 모두 이미 설치된 것에 손대기 전에 이루어집니다. 따라서 설치에 실패해도 기존 테마는 그대로 남습니다. ``theme.yml`` 이 다른 테마 이름을 가리키는 아카이브는 거부됩니다.

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

이 |Fess| 용으로 공개된 테마를 표시하고, 설치된 것에는 ``(installed: <version>)`` 을 붙입니다. 설치되어 있으나 저장소 목록에 없는 테마는 따로 표시됩니다.

이 목록은 저장소의 디렉터리 색인에서 읽습니다. 색인은 주기적으로 생성되므로 읽지 못할 때가 있습니다. 그런 경우에는 시도한 URL 을 알린 뒤 설치된 테마는 계속 표시합니다. 색인에 있든 없든 이름을 지정하면 테마를 설치할 수 있습니다.

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

지정한 테마를 ``app/themes`` 에서 삭제합니다. 각각은 보관 기간 동안 백업으로 남습니다. 설치되어 있지 않은 이름은 보고되지만 종료 코드는 달라지지 않습니다.

삭제한 테마가 기본 테마였던 경우, 다른 테마를 선택할 때까지 |Fess| 는 내장된 ``bootstrap`` 테마로 대체합니다.

설치 상태 확인
================

list
----

::

    $ bin/fess-setup list

``install`` 이 다운로드하는 구성 요소( ``opensearch`` 와 ``nodejs`` )를 각각의 버전과 함께 표시합니다.

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

설치 상태를 진단하고, 확인 항목마다 ``OK`` , ``WARN`` , ``FAIL`` 중 하나를 붙여 한 줄씩 표시합니다.

- 검색 엔진: 접속할 수 있는지, 버전(노드 간에 버전이 다르면 경고), |Fess| 가 필요로 하는 4개의 플러그인이 설치되어 있는지, ``configsync`` 가 응답하는지
- |Fess| : 플러그인 디렉터리가 존재하고 쓰기 가능한지, 설치된 각 플러그인(다른 |Fess| 릴리스용이거나 두 버전이 설치되어 있으면 실패), |Fess| 디렉터리의 ``nodejs/`` 에 Node.js 가 설치되어 있는지

검색 엔진의 버전이 ``install opensearch-plugins`` 가 ``--version`` 없이 설치하는 플러그인의 버전과 다른 경우에도 버전 항목은 경고가 됩니다. 그 엔진에 플러그인을 설치하려면 ``--version <엔진 버전>`` 을 지정하십시오.

``search_engine.type`` 이 ``vanilla`` 또는 ``aws`` 인 경우에는 4개의 플러그인과 ``configsync`` 대신 ``analysis-kuromoji`` , ``analysis-nori`` , ``analysis-smartcn`` , k-NN 플러그인이 설치되어 있는지 확인하며, 검색 엔진의 버전과 플러그인의 버전은 비교하지 않습니다. 종류는 Docker 이미지에서는 환경 변수 ``SEARCH_ENGINE_TYPE`` , 그다음 ``FESS_CONFIG_SEARCH_ENGINE_TYPE`` , 그것도 없으면 ``fess_config.properties`` 에서 읽습니다. ``FESS_JAVA_OPTS`` 에 추가한 ``-Dfess.config.search_engine.type`` 은 읽지 않으므로, ``check`` 를 사용하려면 ``fess_config.properties`` 에 지정하십시오( :doc:`../config/search-engine-type` 참조).
``aws`` 인 경우 누락된 플러그인은 실패가 아니라 경고가 됩니다. ``fess_config.properties`` 를 읽을 수 없으면 경고를 표시하고 ``default`` 로 확인합니다.

검색 엔진 URL 은 ``--url`` , 지정하지 않으면 환경 변수 ``SEARCH_ENGINE_HTTP_URL`` , 그것도 없으면 ``fess_config.properties`` 의 ``search_engine.http.url`` (기본값 ``http://localhost:9200`` )입니다. 접속에는 ``search_engine.username`` 과 ``search_engine.password`` 를 사용하고, ``search_engine.http.ssl.certificate_authorities`` 의 인증서를 신뢰합니다( ``rekey`` 와 마찬가지로 ``FESS_CONFIG_*`` 환경 변수로도 지정할 수 있습니다). ``bin/fess-setup`` 은 ``bin/fess.in.sh`` 를 읽지 않으므로, OpenSearch 가 다른 곳에 있으면 ``--url`` 을 지정하십시오. Node.js 가 없는 것은 보고만 되지만, ``--playwright`` 를 지정하면 실패로 처리됩니다.
``bin/fess`` 로 시작한 |Fess| 는 ``search_engine.http.url`` 보다 ``bin/fess.in.sh`` 의 ``SEARCH_ENGINE_HTTP_URL`` 을 우선하므로, ``Engine`` 줄의 URL 을 확인하십시오.

실패한 항목이 없으면 경고가 있더라도 종료 코드 ``0`` 으로 종료하고, 실패한 항목이 있으면 종료 코드 ``1`` 로 종료합니다.
