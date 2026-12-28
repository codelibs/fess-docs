====================
업그레이드 절차
====================

이 페이지에서는 |Fess| 를 이전 버전에서 최신 버전으로 업그레이드하는 절차에 대해 설명합니다.

.. warning::

   **업그레이드 전 중요한 주의사항**

   - 업그레이드 전에 반드시 백업을 취득하십시오
   - 테스트 환경에서 사전에 업그레이드를 검증할 것을 강력히 권장합니다
   - 업그레이드 중에는 서비스가 중지되므로 적절한 유지보수 시간을 설정하십시오
   - 버전에 따라 설정 파일 형식이 변경된 경우가 있습니다

대응 버전
============

이 업그레이드 절차는 다음 버전 간의 업그레이드에 대응합니다:

- |Fess| 14.x → |Fess| 15.7
- |Fess| 15.x → |Fess| 15.7

.. note::

   더 오래된 버전(13.x 이전)에서 업그레이드하는 경우 단계적 업그레이드가 필요할 수 있습니다.
   자세한 내용은 릴리스 노트를 확인하십시오.

업그레이드 전 준비
====================

버전 호환성 확인
--------------------

업그레이드 대상 버전과 현재 버전의 호환성을 확인하십시오.

- `릴리스 노트 <https://github.com/codelibs/fess/releases>`__
- `업그레이드 가이드 <https://fess.codelibs.org/ko/>`__

다운타임 계획
----------------

업그레이드 작업에는 시스템 중지가 필요합니다. 다음을 고려하여 다운타임을 계획하십시오:

- 백업 시간: 10분 ~ 수 시간(데이터 양에 따라)
- 업그레이드 시간: 10 ~ 30분
- 동작 확인 시간: 30분 ~ 1시간
- 예비 시간: 30분

**권장 유지보수 시간**: 총 2 ~ 4시간

단계 1: 데이터 백업
==============================

업그레이드 전에 모든 데이터를 백업하십시오.

설정 데이터 백업
----------------------

1. **관리 화면에서 백업**

   관리 화면에 로그인하여 「시스템 정보」→「백업」을 클릭합니다.

   백업 페이지에는 다음 설정 데이터가 항목별로 목록 표시됩니다.
   각 링크를 클릭하여 다운로드합니다(단일 ZIP 파일이 아닌 항목별 개별 파일입니다).

   - ``fess_basic_config.bulk`` - 기본 설정(전반 설정)
   - ``fess_config.bulk`` - 크롤 설정, 스케줄러, 레이블, 키 매치 등의 구성 정보
   - ``fess_user.bulk`` - 사용자, 역할, 그룹
   - ``system.properties`` - 시스템 설정
   - ``fess.json`` / ``doc.json`` - 인덱스 설정(매핑)

   .. note::

      검색 로그나 클릭 로그 등의 로그 데이터(``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson``)도 같은 페이지에서 다운로드할 수 있습니다.
      설정만 백업하는 경우에는 불필요합니다.

2. **설정 파일 백업**

   TAR.GZ/ZIP 버전::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/

   RPM/DEB 버전::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/

3. **커스터마이징한 설정 파일**

   커스터마이징한 설정 파일이 있는 경우 해당 파일도 백업합니다::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/

인덱스 데이터 백업
------------------------------

OpenSearch의 인덱스 데이터를 백업합니다.

방법 1: 스냅샷 기능 사용(권장)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

OpenSearch의 스냅샷 기능을 사용하여 인덱스를 백업합니다.

.. note::

   파일 시스템 리포지토리(``fs``)를 등록하려면 사전에 OpenSearch의 ``opensearch.yml`` 의
   ``path.repo`` 에 백업 대상 디렉터리를 지정하고 OpenSearch를 재시작해 두어야 합니다.

1. 리포지토리 설정::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. 스냅샷 생성::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. 스냅샷 확인::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

방법 2: 디렉터리별 백업
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

OpenSearch를 중지한 후 데이터 디렉터리를 백업합니다.

RPM/DEB 버전::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

세 번째 명령은 아카이브를 확인합니다. ``var/lib/opensearch/nodes/`` 로 시작하는 경로가 출력되지 않으면 아카이브를 다시 만드십시오.

패키지 버전의 OpenSearch는 데이터를 ``/var/lib/opensearch`` 바로 아래에 저장하므로, 이 가이드가 이전에 안내한 명령(``/var/lib/opensearch/data``)으로 만든 아카이브에는 인덱스 데이터가 들어 있지 않습니다. ``path.data`` 가 다른 경우에는 해당 경로로 바꾸십시오. ``configsync.config_path`` 가 ``/var/lib/opensearch`` 밖에 있는 경우에는 해당 디렉터리도 명령에 추가하십시오.

Docker 버전 백업
---------------------

OpenSearch의 데이터는 Docker 볼륨에 저장됩니다. ``compose-opensearch3.yaml`` 에는
인덱스 데이터용 ``search01_data`` 와 사전 파일용 ``search01_dictionary`` 의
2개 볼륨이 정의되어 있습니다.

.. note::

   실제 볼륨 이름에는 Compose 프로젝트 이름(기본값은 Compose 파일을 배치한
   디렉터리 이름)이 접두사로 부여됩니다. 정확한 이름은 다음 명령으로 확인하십시오::

       $ docker volume ls

컨테이너를 중지한 후 볼륨을 백업합니다. ``docker run`` 의 ``-v`` 에는
접두사를 포함한 실제 볼륨 이름을 지정합니다::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   ``-v`` 에 접두사 없이 ``search01_data`` 를 지정하면 Docker는 기존 볼륨을 참조하지 않고
   같은 이름의 빈 볼륨을 새로 생성합니다. 명령은 오류 없이 실행되고 내용이 빈 아카이브가
   생성되므로, 마치 백업이 정상적으로 취득된 것처럼 보일 수 있습니다.

단계 2: 현재 버전 중지
================================

|Fess|\ 와 OpenSearch를 중지합니다.

TAR.GZ/ZIP 버전::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

RPM/DEB 버전 (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker 버전::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

단계 3: 새 버전 설치
======================================

설치 방법에 따라 절차가 다릅니다.

TAR.GZ/ZIP 버전
---------------

1. 새 버전 다운로드 및 압축 해제::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.7.0/fess-15.7.0.tar.gz
       $ tar -xzf fess-15.7.0.tar.gz

2. 이전 버전 설정 복사::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.7.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.7.0/bin/

3. 설정 차이를 확인하고 필요에 따라 조정합니다

RPM/DEB 버전
------------

새 버전 패키지를 설치::

    # RPM
    $ sudo rpm -Uvh fess-15.7.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.7.0.deb

.. note::

   설정 파일(``/etc/fess/*``)은 자동으로 유지됩니다.
   단, 새로운 설정 옵션이 추가된 경우 수동으로 조정이 필요합니다.

Docker 버전
-----------

1. 새 버전의 Compose 파일 가져오기::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.7.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.7.0/compose/compose-opensearch3.yaml

2. 새 이미지 가져오기::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

단계 4: OpenSearch 업그레이드(필요한 경우)
=================================================

OpenSearch도 업그레이드하는 경우 다음 절차를 따르십시오.

.. note::

   이 절차는 TAR.GZ/ZIP 버전 및 RPM/DEB 버전에서 OpenSearch를 수동으로 운용하는 경우의 절차입니다.
   Docker 버전에서는 단계 3에서 새 이미지를 가져오면 OpenSearch와 플러그인도
   함께 업데이트되므로 이 단계는 불필요합니다.

.. warning::

   OpenSearch의 메이저 버전 업그레이드는 신중하게 수행하십시오.
   인덱스 호환성에 문제가 발생할 수 있습니다.

1. 새 버전의 OpenSearch 설치

2. 플러그인 재설치::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-analysis-fess:3.7.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-analysis-extension:3.7.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-minhash:3.7.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-configsync:3.7.0

   .. note::

      이러한 플러그인의 버전은 사용하는 OpenSearch의 버전과 일치시켜야 합니다.
      |Fess| 15.7은 OpenSearch 3.7.0에 대응합니다. 버전이 일치하지 않으면
      플러그인 설치에 실패합니다.

3. OpenSearch 시작::

       $ sudo systemctl start opensearch.service

단계 5: 새 버전 시작
================================

TAR.GZ/ZIP 버전::

    $ cd /path/to/fess-15.7.0
    $ ./bin/fess -d

RPM/DEB 버전::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker 버전::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

단계 6: 동작 확인
==================

1. **로그 확인**

   오류가 없는지 확인합니다::

       $ tail -f /path/to/fess/logs/fess.log

2. **웹 인터페이스 액세스**

   브라우저에서 http://localhost:8080/ 에 액세스합니다.

3. **관리 화면 로그인**

   http://localhost:8080/admin 에 액세스하여 관리자 계정으로 로그인합니다.

4. **버전 확인**

   관리 화면에서 「시스템 정보」→「설정 정보」를 클릭하여 「시스템 속성」에 표시되는
   ``fess.version`` 이 새 버전으로 되어 있는지 확인합니다.

5. **검색 동작 확인**

   검색 화면에서 검색을 실행하여 정상적으로 결과가 반환되는지 확인합니다.

단계 7: 인덱스 재작성(권장)
====================================

메이저 버전 업그레이드의 경우 인덱스를 재작성할 것을 권장합니다.

1. 기존 크롤 일정 확인
2. 「시스템」→「스케줄러」에서 "Default Crawler" 실행
3. 크롤이 완료될 때까지 대기
4. 검색 결과 확인

롤백 절차
==============

업그레이드에 실패한 경우 다음 절차로 롤백할 수 있습니다.

단계 1: 새 버전 중지
------------------------------

::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

단계 2: 이전 버전 복원
----------------------------

백업에서 설정 파일과 데이터를 복원합니다.

RPM/DEB 버전의 경우::

    $ sudo rpm -Uvh --oldpackage fess-<old-version>.rpm

또는::

    $ sudo dpkg -i fess-<old-version>.deb

단계 3: 데이터 복원
----------------------

스냅샷에서 복원합니다. OpenSearch 는 실행 중이어야 하고 |Fess| 는 중지되어 있어야 합니다.

1. OpenSearch 를 시작합니다::

       $ sudo systemctl start opensearch.service

   TAR.GZ/ZIP 버전에서는 OpenSearch 디렉터리의 ``bin/opensearch -d`` (Windows에서는 ``bin\opensearch.bat`` )로 시작합니다.

   삭제하기 전에 스냅샷이 있고 ``state`` 가 ``SUCCESS`` 인지 확인하십시오. 리포지토리가 등록되지 않은 OpenSearch(데이터 디렉터리가 빈 경우 등)에서는 먼저 등록하십시오("단계 1: 데이터 백업" 참조)::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. 스냅샷은 존재하는 인덱스 위에 복원할 수 없으므로, 업그레이드 후에(예를 들어 재인덱싱으로)
   생성된 것과 OpenSearch 플러그인이 생성하는 ``configsync`` 인덱스를 포함하여 |Fess| 의 인덱스를
   모두 먼저 삭제합니다. 스냅샷에 포함된 인덱스만 삭제하면 재인덱싱으로 만들어진 인덱스가 남아
   ``fess.search`` 가 두 개의 인덱스를 가리키게 되어 이전 버전의 |Fess| 가 시작되지 않습니다::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   두 번째 명령은 첫 번째 명령이 표시한 인덱스마다 실행합니다.

3. 복원할 인덱스를 지정하여 스냅샷을 복원합니다::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   단계 1의 방법으로 만든 스냅샷에는 ``.plugins-ml-config`` 나 ``.opensearch-sap-log-types-config`` 등 OpenSearch 플러그인의 시스템 인덱스를 포함하여 클러스터의 모든 인덱스가 들어 있습니다. 이러한 인덱스는 실행 중인 클러스터에서 열려 있으므로, ``indices`` 설정 없이 복원하면 ``cannot restore index [<index>] because an open index with same name already exists`` 로 거부됩니다. ``indices`` 를 지정하면 |Fess|\ 의 인덱스와 ``configsync`` 인덱스만 복원됩니다.

또는 백업에서 디렉터리를 복원합니다(단계 1에서 생성한 아카이브의 이름을 지정합니다). 먼저 아카이브를 확인하고, 다음 명령에서 ``var/lib/opensearch/nodes/`` 로 시작하는 경로가 출력되는 경우에만 계속하십시오(경로가 다르면 바꾸십시오)::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

그런 다음 복원합니다::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

Docker 버전에서는 이전 버전의 Compose 파일로 되돌린 후 볼륨의 내용을 복원합니다::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   관리 화면에서 다운로드한 설정 데이터(``*.bulk`` 파일)는 |Fess| 시작 후
   「시스템 정보」→「백업」페이지의 업로드 기능으로 다시 임포트하여 복원할 수 있습니다.

단계 4: 서비스 시작 및 확인
----------------------------

::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

동작을 확인하고 정상적으로 복구되었는지 확인합니다.

자주 묻는 질문
==============

Q: 다운타임 없이 업그레이드할 수 있습니까?
--------------------------------------------

A: |Fess|\ 의 업그레이드에는 서비스 중지가 필요합니다. 다운타임을 최소화하려면 다음을 고려하십시오:

- 사전에 테스트 환경에서 절차를 확인
- 백업을 사전에 취득
- 유지보수 시간을 충분히 확보

Q: OpenSearch도 업그레이드해야 합니까?
-------------------------------------------------

A: |Fess| 버전마다 대응하는 OpenSearch의 버전이 정해져 있습니다.
|Fess| 15.7은 OpenSearch 3.7.0에 대응합니다.
``opensearch-analysis-fess`` 등의 |Fess|\ 용 OpenSearch 플러그인은 OpenSearch의 버전과
완전히 일치해야 하므로 OpenSearch를 업그레이드하는 경우
대응하는 버전(3.7.0)의 플러그인으로 업데이트하십시오.

Q: 인덱스를 재작성해야 합니까?
------------------------------------------

A: 마이너 버전 업그레이드의 경우 일반적으로 불필요하지만 메이저 버전 업그레이드의 경우 재작성을 권장합니다.

Q: 업그레이드 후 검색 결과가 표시되지 않습니다
----------------------------------------------

A: 다음을 확인하십시오:

1. OpenSearch가 시작되어 있는지 확인
2. 인덱스가 존재하는지 확인(``curl http://localhost:9200/_cat/indices``)
3. 크롤 재실행

다음 단계
==========

업그레이드가 완료되면:

- :doc:`run` - 시작 및 초기 설정 확인
- :doc:`security` - 보안 설정 검토
- 릴리스 노트에서 새 기능 확인
