====================
업그레이드 절차
====================

이 페이지에서는 |Fess| 를 이전 버전에서 최신 버전으로 업그레이드하는 절차에 대해 설명합니다.

.. warning::

   **업그레이드 전 중요한 주의사항**

   - 업그레이드 전에 반드시 백업을 생성하십시오
   - 테스트 환경에서 사전에 업그레이드를 검증할 것을 강력히 권장합니다
   - 업그레이드 중에는 서비스가 중지되므로 적절한 유지보수 시간을 설정하십시오
   - 버전에 따라 설정 파일 형식이 변경된 경우가 있습니다

대응 버전
============

이 업그레이드 절차는 다음 버전 간의 업그레이드에 대응합니다:

- |Fess| 14.x → |Fess| 15.11
- |Fess| 15.x → |Fess| 15.11

.. important::

   |Fess| 14.x는 OpenSearch 2.x 계열, |Fess| 15.11은 OpenSearch 3.10.1에 대응합니다.
   |Fess| 용 OpenSearch 플러그인은 OpenSearch 버전과 완전히 일치해야 하므로,
   14.x에서 업그레이드하는 경우 OpenSearch의 메이저 버전 업그레이드도 필수입니다.
   :ref:`upgrade-opensearch` 를 참조하십시오.

.. note::

   더 오래된 버전(13.x 이전)에서 업그레이드하는 경우 단계적 업그레이드가 필요할 수 있습니다.
   자세한 내용은 릴리스 노트를 확인하십시오.

업그레이드 전 준비
====================

버전 호환성 확인
--------------------

업그레이드 대상 버전과 현재 버전의 호환성을 확인하십시오.

- `릴리스 노트 <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - |Fess| 15.11의 동작 환경(Java, OpenSearch 버전)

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

   관리 화면에 로그인하여 "시스템 정보"→"백업"을 클릭합니다.

   백업 페이지에는 다음 설정 데이터가 항목별로 목록 표시됩니다.
   각 행을 클릭하여 다운로드합니다(단일 ZIP 파일이 아니라 항목별 개별 파일입니다.
   일괄 다운로드 기능은 없으므로 필요한 항목을 하나씩 다운로드합니다).

   - ``fess_basic_config.bulk`` - 설정 인덱스(크롤링 설정, 스케줄러, 라벨,
     키 매치, 역할, 웹/파일 인증 등 19개 인덱스)
   - ``fess_config.bulk`` - 위 19개 인덱스에 더해 크롤링 정보, 장애 URL, 작업 로그,
     썸네일 큐 등 실행 시 데이터를 포함하는 25개 인덱스(15.8까지. 15.9에서는 사용자 태그를
     보관하는 ``tag_type`` 인덱스가 추가되어 26개. 15.10에서는 ``session`` 인덱스가 추가되어 ``fess_config`` 별칭에는 27개가 됩니다. 15.11은 이 인덱스를 별칭 밖에 만들므로 26개입니다.
     파일에는 세션 레코드가 포함되지 않습니다. :ref:`세션용 fess_config.session 인덱스 <upgrade-1510-session-index>` 참조)
   - ``fess_user.bulk`` - 사용자, 역할, 그룹
   - ``system.properties`` - 일반 설정을 포함하는 시스템 설정
   - ``fess.json`` - 인덱스 설정(샤드 수, ``index.knn`` 등)
   - ``doc.json`` - 문서 매핑(필드 정의)

   .. note::

      ``fess_config.bulk`` 는 ``fess_basic_config.bulk`` 를 포함합니다. 업그레이드 전
      설정 백업으로는 ``fess_basic_config.bulk``, ``fess_user.bulk``,
      ``system.properties`` 3개면 충분합니다. 다만 백업 원본이 15.9 이상이고 사용자 태그를 사용하는 경우에는, 사용자 태그를 보관하는 ``tag_type`` 인덱스가 ``fess_basic_config.bulk`` 에 포함되지 않으므로 ``fess_config.bulk`` 도 다운로드하십시오( :doc:`../admin/tagtype-guide` 참조).

   .. note::

      검색 로그나 클릭 로그 등의 로그 데이터(``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson``. 15.9에서는 ``chat_log.ndjson`` 도 표시됩니다)도
      같은 페이지에서 다운로드할 수 있습니다.
      설정만 백업하는 경우에는 불필요합니다. 또한 이 ``*.ndjson`` 파일들은
      백업 페이지에서 업로드하여 복원할 수 없습니다
      ("롤백 절차" 참조).

2. **설정 파일 백업**

   ZIP 버전::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   Windows ZIP 버전에서는 ``app\WEB-INF\conf\system.properties``, ``app\WEB-INF\classes\fess_config.properties``, ``bin\fess.in.bat`` 을 복사합니다(``bin\service.bat`` 를 편집한 경우에는 함께 복사합니다).

   RPM 버전::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   DEB 버전::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess`` (RPM 버전)와 ``/etc/default/fess`` (DEB 버전)는
      ``FESS_PORT``, ``FESS_HEAP_SIZE``, ``SEARCH_ENGINE_HTTP_URL``,
      ``FESS_DICTIONARY_PATH`` 등을 지정하는 환경 변수 파일입니다.
      ZIP 버전에서 이에 해당하는 설정은 ``bin/fess.in.sh`` (Windows에서는 ``bin\fess.in.bat``)에 있습니다.

3. **커스터마이징한 설정 파일**

   커스터마이징한 설정 파일이 있는 경우 해당 파일도 백업합니다::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/
       $ cp /path/to/fess/lib/classes/tomcat_config.properties /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` 은 |Fess| 본체(Web) 프로세스의 로그 설정입니다.
      크롤러 등의 자식 프로세스는 별도의 파일
      (``app/WEB-INF/env/crawler/resources/log4j2.xml`` 등 ``crawler``, ``suggest``,
      ``thumbnail``, ``chunk`` 총 4개)을 사용하므로, 이를 변경한 경우에는
      함께 백업하십시오.

   RPM/DEB 버전::

       $ sudo cp /etc/fess/tomcat_config.properties /etc/fess/logging.properties /backup/
       $ sudo cp /usr/share/fess/app/WEB-INF/classes/log4j2.xml /backup/log4j2.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/crawler/resources/log4j2.xml /backup/log4j2-crawler.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/suggest/resources/log4j2.xml /backup/log4j2-suggest.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/thumbnail/resources/log4j2.xml /backup/log4j2-thumbnail.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/chunk/resources/log4j2.xml /backup/log4j2-chunk.xml

   패키지 업그레이드는 이 ``log4j2.xml`` 파일들을 사본을 남기지 않고 교체합니다.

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

RPM/DEB 버전에서는 복원에 필요한 사전 디렉터리(``configsync.config_path``)도 ``sudo cp -a /etc/opensearch/dictionary /backup/`` 명령 등으로 저장하십시오. ``configsync.config_path`` 가 다른 디렉터리를 가리키면 그 디렉터리를 복사하십시오.

방법 2: 디렉터리별 백업
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

OpenSearch를 중지한 후 데이터 디렉터리를 백업합니다.

RPM/DEB 버전::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch /etc/opensearch/dictionary
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

세 번째 명령은 아카이브를 확인합니다. ``var/lib/opensearch/nodes/`` 로 시작하는 경로가 출력되지 않으면 아카이브를 다시 만드십시오.

패키지 버전의 OpenSearch는 데이터를 ``/var/lib/opensearch`` 바로 아래에 저장하므로, 이 가이드가 이전에 안내한 명령(``/var/lib/opensearch/data``)으로 만든 아카이브에는 인덱스 데이터가 들어 있지 않습니다. ``path.data`` 나 ``configsync.config_path`` 가 다른 경우에는 해당 경로로 바꾸십시오. ``/etc/opensearch/dictionary`` 가 없는 경우(예: 15.7 이전 가이드에 따라 설치한 경우)에는 명령에서 제외하십시오.

ZIP 버전에서는 OpenSearch 디렉터리( ``bin/fess-setup`` 으로 설치한 경우에는 |Fess| 의 ``opensearch/`` 아래)의 ``data`` 와 사전 디렉터리( ``configsync.config_path``. ``bin/fess-setup`` 으로 설치한 경우에는 ``config/dictionary`` )를 저장합니다.

ZIP 버전(Linux / macOS)::

    $ kill <opensearch_pid>
    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz -C /path/to/opensearch data config/dictionary
    $ /path/to/opensearch/bin/opensearch -d

Windows ZIP 버전에서는 OpenSearch를 중지한 후 다음과 같이 복사합니다::

    C:\> robocopy C:\path\to\opensearch\data C:\backup\opensearch-data-<YYYYMMDD> /E
    C:\> robocopy C:\path\to\opensearch\config\dictionary C:\backup\opensearch-dictionary-<YYYYMMDD> /E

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
   생성되므로, 마치 백업이 정상적으로 생성된 것처럼 보일 수 있습니다.

.. note::

   |Fess| 본체(``fess01``) 컨테이너에는 전용 볼륨이 없으므로 백업 대상은
   위 2개뿐입니다. 다만 관리 화면에서 변경한 일반 설정이나 관리 화면에서 설치한
   플러그인은 컨테이너 내부에만 저장되며, 컨테이너를 재생성하면 유실됩니다.
   이러한 항목은 Compose 파일의 ``FESS_JAVA_OPTS`` 나 ``FESS_PLUGINS`` 로 지정하여 영속화하십시오.

단계 2: 현재 버전 중지
================================

.. _upgrade-dictionary-paths:

**OpenSearch를 중지하기 전에: 사전 파일이 설정 디렉터리 밖에 있는 경우**

TAR.GZ/ZIP 버전 또는 RPM/DEB 버전을 사용하며, 15.7까지의 설치 절차대로 ``configsync.config_path`` 가 OpenSearch 설정 디렉터리 밖( ``/var/lib/opensearch/data/config/`` 또는 OpenSearch의 ``data/config/`` )을 가리키는 경우에만 실시하십시오. Docker 버전은 사전 파일을 설정 디렉터리에 두므로 해당하지 않습니다.

기존 인덱스의 설정에는 각 사전 파일의 경로가 저장되어 있습니다. OpenSearch 3.8.0 이상은 경로가 설정 디렉터리 밖에 있는 인덱스를 열 수 없으며, 인덱스는 ``Resource path must be inside config directory`` 오류와 함께 red 상태로 남습니다. 새 OpenSearch에서는 경로 변경도 거부되므로, 이전 OpenSearch가 실행 중일 때 경로를 변경합니다.

1. 아래 명령으로 |Fess| 를 중지하고, OpenSearch는 실행한 상태로 둡니다.

2. 사전 파일을 OpenSearch 설정 디렉터리 아래의 ``dictionary/`` 로 복사합니다. RPM/DEB 버전의 경우::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   ZIP 버전의 경우::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. 이전 디렉터리를 사용하는 인덱스를 나열합니다. ``OLD`` 에는 이전 디렉터리, 즉 인덱스를 생성할 당시의 ``FESS_DICTIONARY_PATH`` 값을 끝의 슬래시까지 지정합니다. Windows에서는 이 값이 ``bin\fess.in.bat`` 의 ``-Dfess.dictionary.path`` 줄에 있습니다. ``NEW`` 는 OpenSearch 설정 디렉터리를 기준으로 한 상대 경로입니다. 명령에는 bash 또는 zsh 셸과 ``curl``, ``jq`` 가 필요합니다::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. 경로를 변경합니다. 인덱스마다 닫고, 갱신하고, 다시 열며, 각 요청은 ``"acknowledged":true`` 를 반환합니다::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   항목 3의 명령을 다시 실행하여 아무것도 출력되지 않는지 확인합니다. 설정 변경 요청이 거부되면 인덱스는 이전 경로 그대로 다시 열립니다. 원인을 해결하고 항목 4를 다시 실행하십시오. ``GET /_cat/indices`` 에서 인덱스가 ``close`` 로 표시되면 ``POST /<index>/_open`` 을 보내십시오.

5. OpenSearch를 중지하고 업그레이드를 계속합니다. 이전 설정으로는 사전 변경이 이전 디렉터리에 기록되고 이 인덱스들은 더 이상 그것을 읽지 않으므로, 새 |Fess| 가 실행될 때까지 사전을 변경하지 마십시오. ZIP 버전에서는 새 OpenSearch를 설치한 후, 이전 OpenSearch의 ``config/dictionary/`` 를 새 OpenSearch의 같은 위치로 복사합니다. 데이터를 복원하지 않고 이전 OpenSearch로 되돌리는 경우, 인덱스가 이제 새 디렉터리의 파일을 읽으므로 ``configsync.config_path`` 와 ``FESS_DICTIONARY_PATH`` 를 새 디렉터리로 설정하십시오.

**이미 OpenSearch 3.8.0 이상을 실행했고 이 인덱스들이 red인 경우**

그 상태에서는 경로를 변경할 수 없습니다. 단계 1(방법 1)에서 만든 스냅샷에서 새 경로를 지정하여 복원합니다. |Fess| 는 중지한 상태로 두고, 먼저 사전 디렉터리를 이동하십시오(단계 4의 항목 3). 파일이 설정 디렉터리 아래의 ``dictionary/`` 에 있고, ``configsync.config_path`` 가 그곳을 가리키며, 그 변경 후에 OpenSearch를 다시 시작한 상태여야 합니다. 스냅샷 리포지토리 ``fess_backup`` 이 등록되어 있어야 합니다. ``OLD`` 에는 새 디렉터리가 아니라 이전 디렉터리를 지정한 상태로 위 항목 3의 명령을 실행한 다음 아래를 실행합니다::

    $ while read -r index; do
        curl -s "http://localhost:9200/_snapshot/fess_backup/snapshot_1" \
          | jq -e --arg index "$index" '.snapshots[0] | .state == "SUCCESS" and ((.indices | index($index)) != null)' > /dev/null \
          || { echo "$index: not in the snapshot"; continue; }
        curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
          | jq -c --arg old "$OLD" --arg new "$NEW" --arg index "$index" \
            'select($old != "" and $new != "") | {indices: $index, include_global_state: false, index_settings: (.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old)))} | select(.index_settings != {})' > restore.tmp
        [ -s restore.tmp ] || { echo "$index: skipped"; continue; }
        mv restore.tmp "restore-$index.json"
        curl -X DELETE "http://localhost:9200/$index"
        curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-$index.json"
      done < indices.txt

이 명령은 인덱스마다 요청을 ``restore-<index>.json`` 에 저장하고, 인덱스를 삭제한 뒤 스냅샷에서 복원합니다. 스냅샷에 없는 인덱스는 삭제하지 않습니다. 스냅샷 이후에 등록한 문서는 복원되지 않으므로 다시 크롤하십시오. 이러한 스냅샷이 없으면 이 가이드의 롤백 절차로 이전 버전으로 되돌린 다음 위 절차를 실시하십시오.

각 복원의 응답이 ``"failed":0`` 이고, 이후 ``GET /_cluster/health`` 가 ``red`` 가 아닌지 확인합니다. 그렇지 않으면 ``dictionary/`` 에 사전 파일이 없는 것과 같은 원인을 해결하고, 저장해 둔 요청으로 해당 인덱스를 다시 복원합니다::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**현재 버전 중지**

|Fess|\ 와 OpenSearch를 중지합니다.

ZIP 버전에는 Linux / macOS용 중지 스크립트가 포함되어 있지 않습니다. ``bin/fess`` 를 ``-p`` 옵션과 함께
실행한 경우에는 PID 파일을 사용하여 중지합니다::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

``-p`` 를 지정하지 않고 실행한 경우에는 프로세스 ID를 확인하여 ``kill`` 합니다
(``-d`` 만으로는 PID 파일이 생성되지 않습니다).

Windows ZIP 버전에서는 ``fess.bat`` 를 실행 중인 콘솔에서 ``Ctrl+C`` 를 누릅니다. |Fess|\ 를 Windows 서비스로 등록한 경우에는 ``bin\service.bat stop`` 을 실행합니다. OpenSearch도 중지합니다.

RPM/DEB 버전 (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker 버전::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   단계 3을 시작하기 전에 |Fess| 가 중지되어 있는지 확인하십시오. 실행 중인 |Fess| 의 패키지나
   파일을 교체하지 마십시오. 실행 중인 15.8 |Fess| 의 DEB 패키지를 15.9의 것으로 교체했더니
   |Fess| 를 재시작할 때까지 검색 화면이 ``404`` 를 반환했습니다. 패키지 버전에서는
   ``systemctl status fess.service`` 로 확인할 수 있습니다.

단계 3: 새 버전 설치
======================================

설치 방법에 따라 절차가 다릅니다.

ZIP 버전
---------------

1. 새 버전을 다운로드하여 압축을 해제합니다::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip

   .. note::

      |Fess| 의 아카이브 버전은 ZIP 형식으로만 배포됩니다(``fess-15.11.0.tar.gz`` 는
      제공되지 않습니다).

2. 이전 버전의 설정을 복사합니다::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.11.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/

   .. warning::

      ``fess_config.properties`` 와 ``fess.in.sh`` 를 그대로 복사하면 15.9에서 기본값이 바뀐 값을
      포함해 이전 버전의 값이 그대로 이어집니다. 예를 들어 업그레이드 후에 만든 작업의 기본값이
      Groovy가 됩니다. 마지막 두 명령을 실행하기 전에 각 파일을 ``fess-15.11.0`` 의 파일과 비교하고,
      직접 변경한 값만 옮기십시오. 확인할 항목은 :ref:`upgrade-159-carried-over-config` (15.8부터), :ref:`upgrade-1510-carried-over-config` (15.9부터) 및 :ref:`upgrade-1511-carried-over-config` (15.10부터) 를
      참조하십시오.

   Windows ZIP 버전에서는 ``cp`` 대신 ``copy`` 를 사용합니다. 또한 ``bin/fess.in.sh`` 가 아니라 ``bin\fess.in.bat`` 을 새 파일과 비교하여 직접 변경한 값만 옮기십시오(``service.bat`` 를 편집한 경우도 마찬가지입니다). 3번 항목의 디렉터리는 ``robocopy <원본> <대상> /E`` 로 복사합니다.

3. 커스터마이징한 경우에는 다음도 복사합니다::

       # Tomcat 설정(SAML에 필요한 tomcat.sameSiteCookies=none 도 여기에 있습니다)
       $ cp /path/to/old-fess/lib/classes/tomcat_config.properties /path/to/fess-15.11.0/lib/classes/
       # 설치된 플러그인
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.11.0/app/WEB-INF/plugin/
       # 직접 업로드한 테마(테마마다 하나의 디렉터리. bootstrap은 제외)
       $ cp -r /path/to/old-fess/app/themes/<your-theme> /path/to/fess-15.11.0/app/themes/

   .. warning::

      이전 설치의 ``tomcat_config.properties`` 를 복사하지 않으면 ``tomcat.sameSiteCookies`` 가
      아무런 알림 없이 기본값 ``lax`` 로 돌아가 SAML 로그인이 동작하지 않게 됩니다
      ( :ref:`upgrade-159-saml` 참조). 15.11에 기본 제공되는 파일이 15.8.0 및 15.9.0의 파일과 다른 점은
      주석 행(주석 처리된 ``tomcat.sessionTimeout`` , ``tomcat.sessionCookieName`` ,
      ``tomcat.sessionCookieSecure`` , ``tomcat.sessionTrackingModes`` , ``tomcat.compression`` ,
      ``tomcat.compression.mime`` 행 포함)뿐이므로, 이전 파일을 그대로 복사할 수 있습니다.

   .. warning::

      ``log4j2.xml`` 을 15.11의 파일 위에 복사하지 마십시오. 15.11의 파일은 ``RequestLoggingFilter``
      로거를 ``warn`` 으로 고정하고 있으며, 15.8의 파일을 복사하면 이 설정이 사라집니다. 로그 레벨을
      DEBUG로 하면 요청 헤더( ``Authorization`` 포함)와 요청 파라미터(로그인 폼에 입력한 비밀번호
      포함)가 로그에 기록됩니다. 두 파일을 ``diff`` 로 비교하여 직접 변경한 내용만 15.11의 파일에
      다시 적용하십시오.

   .. warning::

      ``app/themes/`` 디렉터리 전체를 복사하지 마십시오. 이 디렉터리에는 이전 |Fess| 에 번들된 테마
      ``bootstrap`` 도 들어 있지만, 15.11의 번들 테마는 ``standard`` 입니다. 직접 만든 테마의
      디렉터리만 복사하십시오. ``standard`` 라는 이름의 테마는 번들 테마를 덮어쓰지 않도록 먼저
      이름을 바꾸십시오( :ref:`upgrade-1511-bundled-theme-name` 참조). |Fess| 프로젝트가 공개하는
      테마는 대신 ``bin/fess-setup install theme <name>`` 으로 15.11용 빌드를 설치하십시오
      ( :doc:`fess-setup` 참조).

   .. warning::

      관리 화면의 "디자인"에서 편집한 JSP(``app/WEB-INF/view/``)는 복사하지 마십시오. 15.11의 검색
      화면은 테마이며 이 JSP들을 사용하지 않습니다. 변경 내용을 옮길 위치는
      :ref:`upgrade-159-static-theme` 을 참조하십시오.

   .. note::

      ``app/WEB-INF/plugin/`` 에서 복사한 플러그인은 이전 버전용으로 빌드된 것입니다. 복사한 뒤
      ``fess-15.11.0`` 에서 ``bin/fess-setup upgrade plugins`` 를 실행하여 각 플러그인을 15.11 용으로
      빌드된 버전으로 교체하십시오( :ref:`upgrade-plugin-versions` 참조).

4. 설정 차이를 확인하고 필요에 따라 조정합니다

5. Windows 서비스를 등록한 경우에는 새 버전으로 다시 등록합니다. 서비스에는 등록할 때의 디렉터리가 기록되므로, 다시 등록하지 않으면 이전 버전이 계속 시작됩니다.
   이전 디렉터리에서 ``bin\service.bat remove`` 를 실행합니다. 새 버전은 사전 디렉터리 등의 설정을 마친 후 단계 5에서 등록합니다(서비스는 등록할 때의 설정을 사용합니다).

6. ``bin/fess-setup install opensearch`` 로 설치한 OpenSearch는 인덱스 데이터와 함께 이전 디렉터리의 ``opensearch/`` 에 있습니다. 이전 디렉터리를 삭제하지 마십시오.
   15.10에서 업그레이드하면서 해당 OpenSearch 3.10.1을 계속 사용하려면 환경 변수 ``FESS_DICTIONARY_PATH=dictionary/`` 를 설정합니다(새 |Fess| 의 시작 스크립트는 자체 디렉터리의 ``opensearch/`` 만 확인합니다). Windows에서는 대신 새 ``bin\fess.in.bat`` 의 ``-Dfess.dictionary.path`` 행에서 ``REM`` 을 제거하고 값을 ``dictionary/`` 로 설정합니다. 15.9 이하에서 업그레이드하는 경우에는 단계 4에 따라 OpenSearch를 업그레이드합니다.

RPM/DEB 버전
------------

새 버전 패키지를 설치::

    # RPM
    $ sudo rpm -Uvh fess-15.11.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.11.0.deb

.. note::

   RPM 버전에서는 ``/etc/fess/*`` 의 설정 파일이 ``%config(noreplace)`` 로 등록되어 있으므로
   업그레이드 시에도 유지됩니다(새 기본 파일은 ``.rpmnew`` 로 함께 배치됩니다).
   새로운 설정 옵션이 추가된 경우에는 수동으로 조정이 필요합니다. 변경한
   ``/etc/fess/fess_config.properties`` 는 ZIP 버전 절차에서 복사한 파일과 마찬가지로 15.11에서도
   이전 값이 그대로 사용됩니다. :ref:`upgrade-159-carried-over-config` , :ref:`upgrade-1510-carried-over-config` 및 :ref:`upgrade-1511-carried-over-config` 을 참조하십시오.

.. warning::

   DEB 버전에서는 ``/etc/fess`` 아래의 파일(``fess_config.properties`` 와
   ``tomcat_config.properties`` 등)이 ``/etc/default/fess``, ``/etc/init.d/fess``,
   ``/usr/lib/systemd/system/fess.service`` 와 마찬가지로 conffile로 등록되어 있습니다.
   15.8에서 처음 업그레이드할 때 ``dpkg`` 는 이를 다음과 같이 처리합니다.

   - 편집하지 않은 파일은 확인 없이 15.11의 파일로 교체됩니다.
   - 편집한 파일에 대해서는 ``dpkg`` 가 확인을 요청합니다. 자신의 파일을 유지하면(기본 응답 또는
     ``--force-confold``) 15.11의 파일이 ``<파일 이름>.dpkg-dist`` 로 함께 배치됩니다. 새 파일을
     설치하면(``Y`` 또는 ``--force-confnew``) 자신의 파일이 ``<파일 이름>.dpkg-old`` 로 저장됩니다.
   - 응답할 사람이 없으면 ``dpkg -i`` 와 ``apt-get install -y`` 는 첫 번째 확인에서 멈춥니다.
     무인으로 업그레이드하려면 ``--force-confold`` 를 지정하십시오(``--force-confdef`` 로도 확인이
     나오지 않습니다). 예를 들면 ``sudo dpkg --force-confold -i fess-15.11.0.deb`` 나
     ``sudo apt-get install -y -o Dpkg::Options::=--force-confold ./fess-15.11.0.deb`` 입니다.

   어느 경우든 먼저 ``/etc/fess`` 를 백업하십시오(단계 1). 유지한 파일은 여전히 15.8의 값이므로
   그대로 사용하지 말고 ``.dpkg-dist`` 파일과 비교하십시오( :ref:`upgrade-159-carried-over-config`
   참조). 또한 ``/etc/fess/system.properties`` 는 패키지에 포함되지 않는 실행 시 생성 파일이므로
   덮어써지지 않습니다.

Docker 버전
-----------

1. 새 버전의 Compose 파일 가져오기::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

2. 새 이미지 가져오기::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

단계 4: OpenSearch 업그레이드
====================================

|Fess| 15.11은 OpenSearch 3.10.1에 대응합니다. 연결 대상 OpenSearch가 이보다 오래된 경우
다음 절차에 따라 업그레이드하십시오.

.. note::

   이 절차는 ZIP 버전 및 RPM/DEB 버전에서 OpenSearch를 수동으로 운용하는 경우의 절차입니다.
   Docker 버전에서는 단계 3에서 새 이미지를 가져오면 OpenSearch와 플러그인도
   함께 업데이트되므로 이 단계는 불필요합니다. 단, Compose 파일이 15.11 태그(단계 3과 같은 ``v15.11.0``)의 것인 경우에 한합니다.
   Compose 파일이 아직 15.9 태그인 경우 이미지는 |Fess| 15.9.0과 OpenSearch 3.9.0
   그대로입니다. 서로 다른 릴리스의 |Fess| 와 OpenSearch 조합은 지원 대상이 아니므로,
   두 이미지 태그를 함께 변경하거나 15.11의 파일을 사용하십시오.
   볼륨 이름은 바뀌지 않으므로 OpenSearch 3.9.0의 볼륨은 마이그레이션 절차 없이 3.10.1에서 시작됩니다.
   이 마이그레이션은 한 방향으로만 진행됩니다. 이전 상태로 되돌리려면 "롤백 절차"를 참조하십시오.

.. important::

   |Fess| 15.11은 청크 벡터 검색(시맨틱 검색) 사용 여부와 관계없이 검색 인덱스 설정에
   ``index.knn`` 을, 매핑에 ``content_chunk_vector`` (``knn_vector`` 타입)를 항상
   포함합니다. 따라서 연결 대상 OpenSearch에는 **k-NN 플러그인이 필수** 입니다.

   - 표준 배포판 OpenSearch 및 Docker 버전의 이미지에는 동봉되어 있습니다.
   - **minimal 배포판에는 포함되어 있지 않으므로 인덱스를 새로 생성하지 못해** |Fess| **가
     시작되지 않습니다.**
   - 인덱스 설정에는 ``knn.derived_source.enabled`` 도 항상 전송됩니다. 이를 인식하지 못하는
     오래된 OpenSearch에서는 k-NN 플러그인 유무와 관계없이 인덱스 생성에 실패합니다.

   자세한 내용은 :doc:`../config/search-semantic` 의 "전제 조건"을 참조하십시오.

.. warning::

   OpenSearch의 메이저 버전 업그레이드는 신중하게 수행하십시오.
   인덱스 호환성에 문제가 발생할 수 있습니다.
   |Fess| 14.x는 OpenSearch 2.x 계열이므로, 14.x에서의 업그레이드는 반드시 이 경우에 해당합니다.

   OpenSearch 3.10.1에서 생성한 스냅샷은 OpenSearch 3.9.x 이하로 복원할 수 없으며,
   3.10.1 노드가 연 적이 있는 데이터 디렉터리에서는 OpenSearch 3.9.x가 시작되지 않습니다.
   롤백에 대비하여 업그레이드 전에 생성한 스냅샷을 보관해 두십시오("롤백 절차" 참조).

   |Fess| 15.11은 실행 중인 OpenSearch 3.x의 버전을 확인하지 않습니다. 15.10에서는 변경하지 않은 OpenSearch 3.9.0에서도
   시작되어 검색할 수 있는 것이 확인되었지만, 이 조합은 지원 대상이 아닙니다. 또한 ``bin/fess-setup check`` 가
   경고하는 것은 클러스터의 노드끼리 OpenSearch 버전이 다른 경우뿐입니다. OpenSearch용 |Fess| 플러그인은 실행되는
   OpenSearch의 버전(|Fess| 15.11에서는 3.10.1)용으로 빌드된 것이어야 합니다.

1. 새 버전의 OpenSearch 설치

   ZIP 버전에서는 OpenSearch 홈이 이전 홈과 같은 절대 경로가 되도록 해야 합니다. 데이터를 옮기기 전에
   아래의 :ref:`ZIP 버전: OpenSearch 홈을 이전 버전과 같은 경로에 두기 <upgrade-opensearch-zip-path>` 를 참조하십시오. RPM/DEB
   패키지는 사전 디렉터리를 ``/etc/opensearch/dictionary`` 에 두며 업그레이드 전후로 같은 경로이므로
   특별한 조치가 필요하지 않습니다. ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` 는 패키지를 새로 설치할 때만
   필요하며, OpenSearch RPM/DEB 패키지의 업그레이드에는 필요하지 않습니다.

2. 플러그인 재설치. OpenSearch 디렉터리에 이전 버전의 플러그인 4개가 이미 있는 경우에는 먼저 삭제하십시오
   (``bin/fess-setup install opensearch`` 도 플러그인 4개를 설치합니다)::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-fess
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-extension
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove minhash
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove configsync

   그런 다음 새 버전의 플러그인을 설치합니다::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   .. note::

      이러한 플러그인의 버전은 사용하는 OpenSearch의 버전과 일치시켜야 합니다.
      |Fess| 15.11은 OpenSearch 3.10.1에 대응합니다. 버전이 일치하지 않으면
      플러그인 설치에 실패합니다.

      |Fess| 용 플러그인 4개는 maven.codelibs.org에 공개되어 있으므로 URL로 지정합니다. ``opensearch-plugin install`` 의 ``groupId:artifactId:version`` 형식은 Maven Central만 참조합니다.

   .. warning::

      플러그인 디렉터리가 이미 있으면 ``opensearch-plugin install`` 은 ``plugin directory [...] already exists`` 로 실패하고 이전 플러그인을 그대로 남깁니다. 그러면 OpenSearch 3.10.1은 ``Plugin [...] was built for OpenSearch version 3.9.0 but version 3.10.1 is running`` 이라는 메시지와 함께 시작되지 않습니다. ``bin/fess-setup install opensearch-plugins`` 는 요청한 버전으로 이미 설치된 플러그인은 그대로 두고, 다른 버전의 플러그인에 대해서는 플러그인 이름, 설치된 버전과 요청한 버전, 실행할 ``opensearch-plugin remove`` 명령을 표시하고 종료 코드 ``1`` 로 끝납니다. 새 플러그인을 설치하기 전에 위와 같이 이전 플러그인을 삭제하십시오.

      ``opensearch-plugin install`` 은 추가 권한을 요청하는 플러그인에 대해 확인(``Continue with installation?``)을
      요구합니다. 응답할 수 없는 환경에서는 그러한 플러그인이 설치되지 않습니다.
      입력이 ``/dev/null`` 인 경우(터미널 없는 ``sudo`` 도 마찬가지)에는 몇 초 후 ``IllegalStateException: unable to read from standard input`` 을 출력하고 코드 ``1`` 로 종료하며, 입력이 열려 있지만 아무 응답도 오지 않는 경우에는 계속 기다리며 끝나지 않습니다.
      ``y`` 로 응답하거나 ``--batch`` (``-b``) 를 지정하여 확인을 건너뛰십시오.

3. 사전 디렉터리를 OpenSearch 설정 디렉터리 아래로 이동

   OpenSearch 3.8.0 이상에서는 사전 파일이 OpenSearch 설정 디렉터리 밖에 있으면 인덱스 생성을 거부합니다.
   이전 절차대로 ``configsync.config_path`` 에 ``/var/lib/opensearch/data/config/`` (ZIP 버전에서는 ``/path/to/opensearch/data/config/``) 등 설정 디렉터리 밖을 지정한 경우,
   |Fess| 는 인덱스를 생성할 수 없어 시작되지 않습니다.
   RPM/DEB 버전에서는 다음과 같이 사전 파일을 ``/etc/opensearch/dictionary/`` 로 복사합니다::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   그런 다음 ``/etc/opensearch/opensearch.yml`` 의 ``configsync.config_path`` 와 |Fess| 의 ``FESS_DICTIONARY_PATH`` (RPM 버전은 ``/etc/sysconfig/fess``, DEB 버전은 ``/etc/default/fess``)를 모두 ``/etc/opensearch/dictionary/`` 로 변경합니다.
   ZIP 버전에서는 OpenSearch의 ``config/dictionary/`` 를 사용합니다. 자세한 내용은 :doc:`install-linux` 를 참조하십시오.

   기존 인덱스에는 이전 경로가 남습니다. 단계 2 전에 변경하십시오( :ref:`기존 인덱스의 사전 경로 <upgrade-dictionary-paths>` 참조).

4. OpenSearch 시작::

       $ sudo systemctl start opensearch.service

.. _upgrade-opensearch-zip-path:

**ZIP 버전: OpenSearch 홈을 이전 버전과 같은 경로에 두기**

.. warning::

   기존 인덱스의 분석 설정(``*_path`` 설정)에는 사전 파일의 절대 경로가 들어 있습니다. 예를 들어
   ``/path/to/fess-15.9.0/opensearch/opensearch-3.9.0/config/dictionary/ja/mapping.txt`` 입니다.
   OpenSearch는 그 경로가 자신의 설정 디렉터리 안에 있을 때만 이러한 인덱스를 엽니다.
   ``bin/fess-setup install opensearch`` 처럼 OpenSearch 3.10.1을 다른 디렉터리에 설치하고
   (``opensearch-3.9.0`` 옆에 ``opensearch-3.10.1`` 이 만들어집니다) ``data/`` 와 사전 파일을
   직접 옮기면, 문서 인덱스와, 마찬가지로 15.9.0의 절대 경로 ``*_path`` 설정을 가진 ``fess_suggest_analyzer`` 는
   할당되지 않은 상태로 남고(할당 설명에 ``Resource path must be inside config directory`` 가 표시됩니다) 클러스터는 red가 됩니다. 한 번 시작한 홈에 ``data/`` 를
   복사한 경우에도 마찬가지입니다.
   15.9.0에서 만든 스냅샷을 OpenSearch 홈이 다른 경로에 있는 새 15.11 환경에 복원한 경우에도 마찬가지로, 복원된 문서 인덱스는 ``Resource path must be inside config directory`` 로 red가 됩니다.
   그러한 스냅샷은 이전과 같은 경로에 있는 엔진에 복원하십시오. 다음 절차는 새 엔진을 인덱스가 만들어졌을 때의 경로에 둡니다.

   1. OpenSearch를 중지한 상태(단계 2)에서 OpenSearch 3.10.1과 플러그인을 다른 디렉터리에 설치하고
      (예: ``fess-15.11.0`` 에서 ``bin/fess-setup install opensearch``), 시작하지 마십시오. 이전 홈의
      ``data/`` 와 ``config/dictionary/`` 를 그곳으로 복사합니다::

          $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
          $ NEW=/path/to/fess-15.11.0/opensearch/opensearch-3.10.1
          $ mkdir -p $NEW/data $NEW/config/dictionary
          $ cp -a $OLD/data/. $NEW/data/
          $ cp -a $OLD/config/dictionary/. $NEW/config/dictionary/

   2. 이전 홈을 ``opensearch/`` 디렉터리 밖으로 옮기고(업그레이드가 끝날 때까지 보관하십시오.
      ``opensearch/`` 아래에 OpenSearch 디렉터리가 두 개 있으면 ``bin/fess.in.sh`` 에서
      ``FESS_DICTIONARY_PATH`` 가 설정되지 않습니다), 새 홈을 이전 경로에 둡니다. 디렉터리 이름은
      이전 버전 번호 그대로입니다::

          $ mv $OLD /path/to/opensearch-3.9.0-orig
          $ mv $NEW $OLD

   3. 옮긴 홈의 ``config/opensearch.yml`` 에서 ``configsync.config_path`` 를 이전 절대 경로
      (변수가 아니라 ``$OLD/config/dictionary`` 의 전체 경로)로 되돌립니다. |Fess| 의 ``FESS_DICTIONARY_PATH`` 에는
      이전 절대 경로 대신 OpenSearch 설정 디렉터리를 기준으로 하는 상대 경로 ``FESS_DICTIONARY_PATH=dictionary/``
      (끝의 슬래시 포함)를 설정하십시오. 이전 절대 경로 그대로이면 단계 7의 "재인덱싱"으로 다시 만드는 인덱스에도
      절대 경로 ``*_path`` 설정이 기록됩니다. ``dictionary/`` 이면 새 인덱스에는 상대 경로가 기록되며, 이전 인덱스와 함께
      green이 되고 검색할 수 있습니다. 15.11의 ``bin/fess-setup install opensearch`` 로 새로 설치한 경우에도
      ``dictionary/`` 가 설정됩니다. 환경 변수 또는 ``bin/fess.in.sh`` 로 명시적으로 설정하십시오.
      ``bin/fess.in.sh`` 는 |Fess| 디렉터리의 ``opensearch/`` 아래에 있는 OpenSearch에 대해서만
      스스로 설정하기 때문입니다. 단계 3(ZIP 버전의 절차 2)에서 15.9.0의 ``bin/fess.in.sh`` 를 복사하고 아무것도 설정하지 않으면
      이 배치에서는 ``FESS_DICTIONARY_PATH`` 가 설정되지 않으며, 단계 7의 "재인덱싱"은 ``Failed to create index`` 를
      기록하고 아무것도 만들지 않습니다.

      Windows에서는 새 |Fess| 의 ``bin\fess.in.bat`` 에 있는 ``-Dfess.dictionary.path`` 행의 ``REM`` 을 제거하고 값을 ``dictionary/`` 로 설정합니다. ``fess.bat`` 와 이후에 등록하는 Windows 서비스 모두에 적용됩니다.

      단계 7의 "재인덱싱"은 ``fess_suggest_analyzer`` 를 다시 만들지 않으므로 15.9.0의 절대 경로 ``*_path`` 설정이 남습니다.
      상대 경로로 다시 만들려면 |Fess| 를 중지하고 ``fess_suggest_analyzer`` 를 삭제한 뒤 ``FESS_DICTIONARY_PATH=dictionary/`` 로
      |Fess| 를 시작하십시오. |Fess| 는 시작할 때 상대 경로로 이를 다시 만들며, 다음에 "Suggest Indexer" 작업이 실행된 후부터
      추천이 동작합니다.

   4. ``$OLD`` 에서 OpenSearch를 시작하고, 실패한 샤드의 할당을 다시 시도하도록 요청한 뒤(이전에
      다른 경로에서 OpenSearch를 시작하여 클러스터가 red인 경우에 필요합니다) 상태를 확인합니다::

          $ curl -X POST "http://localhost:9200/_cluster/reroute?retry_failed=true"
          $ curl "http://localhost:9200/_cluster/health"

단계 5: 새 버전 시작
================================

ZIP 버전에서 OpenSearch가 실행 중이 아니면, 먼저 OpenSearch 디렉터리에서 ``bin/opensearch -d`` (Windows에서는 ``bin\opensearch.bat``)로 시작합니다.

ZIP 버전::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess -d -p /path/to/fess-15.11.0/fess.pid

.. note::

   ``-p`` 를 지정하면 PID 파일이 생성되며, 다음 중지 시
   ``kill $(cat /path/to/fess-15.11.0/fess.pid)`` 로 중지할 수 있습니다.

ZIP 버전(Windows)::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

|Fess|\ 를 Windows 서비스로 실행하려면 대신 ``FESS_START_TYPE`` 등의 환경 변수를 설정한 다음, 새 디렉터리에서 ``bin\service.bat install`` 과 ``bin\service.bat start`` 를 실행합니다.

RPM/DEB 버전::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker 버전::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

단계 6: 동작 확인
==================

1. **로그 확인**

   오류가 없는지 확인합니다.

   ZIP 버전::

       $ tail -f /path/to/fess/logs/fess.log

   RPM/DEB 버전::

       $ sudo tail -f /var/log/fess/fess.log

   Docker 버전::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      같은 로그 디렉터리에 크롤링 처리의 ``fess-crawler.log``, 인증 및 관리 작업의
      ``audit.log``, 검색 요청의 ``searchlog.log`` 도 출력됩니다.

2. **웹 인터페이스 액세스**

   브라우저에서 http://localhost:8080/ 에 액세스합니다.

3. **관리 화면 로그인**

   http://localhost:8080/admin 에 액세스하여 관리자 계정으로 로그인합니다.

4. **버전 확인**

   관리 화면에서 "시스템 정보"→"설정 정보"를 클릭하여 "시스템 속성"에 표시되는
   ``fess.version`` 이 새 버전으로 되어 있는지 확인합니다.

5. **검색 동작 확인**

   검색 화면에서 검색을 실행하여 정상적으로 결과가 반환되는지 확인합니다.

단계 7: 인덱스 재작성(권장)
====================================

메이저 버전 업그레이드의 경우 인덱스를 재작성할 것을 권장합니다.

.. note::

   아래 단계는 크롤링을 다시 실행하는 것으로, 인덱스 매핑(필드 정의)은 업데이트되지 않습니다.
   청크 벡터 검색(시맨틱 검색)을 새로 활성화하는 경우 등 매핑 업데이트를 수반하는
   재인덱싱이 필요한 경우에는 관리 화면의 "시스템 정보"→"유지보수"에서 "재인덱싱"을 별도로
   실행하십시오. 자세한 내용은 :ref:`semantic-search-migration`\ (:doc:`../config/search-semantic`)\ 을
   참조하십시오.

   15.8 이전에 생성한 문서 인덱스를 계속 사용하는 경우에는 :ref:`upgrade-reindex-new-fields` 도 참조하십시오.

.. warning::

   15.8이 받아들인 사전 항목 중에는 OpenSearch 3.9.0 이상(15.11이 사용하는 3.10.1 포함)이 거부하는 것이 있습니다. 같은 ``mapping`` 항목을 두 번
   저장한 경우나 공백이 포함된 ``kuromoji`` 토큰이 그 예입니다. 이러한 항목이 있으면
   "재인덱싱"은 새 문서 인덱스를 생성하지 않으며, ``fess.log`` 에는 ``Failed to create index`` 라고만
   출력되고 이전 인덱스가 계속 검색을 제공합니다. "시스템"→"사전"에서 사전을 다운로드하여
   중복되거나 잘못된 행을 삭제한 뒤 다시 업로드하고 "재인덱싱"을 다시 실행하십시오. 15.11이 더 이상
   저장하지 않는 항목은 :ref:`upgrade-159-api-requests` 을 참조하십시오.

1. 기존 크롤링 일정 확인
2. "시스템"→"스케줄러"에서 "Default Crawler" 실행
3. 크롤링이 완료될 때까지 대기
4. 검색 결과 확인

.. warning::

   재인덱싱에서는 새로운 매핑으로 인덱스가 다시 생성되므로, k-NN 플러그인이
   없는 OpenSearch에서는 실패합니다. 단계 4의 주의사항을 확인하십시오.

15.10에서 15.11로 업그레이드
==============================

이 섹션의 변경 사항은 15.11로의 모든 업그레이드에 해당합니다. 15.9 이하에서 업그레이드하는 경우에는 이어지는 섹션도 읽으십시오.

.. _upgrade-1511-plugins:

플러그인도 |Fess|\ 와 함께 교체하기
-----------------------------------------

|Fess| 의 ZIP, RPM, DEB 배포본에는 플러그인 JAR이 포함되어 있지 않으므로 업그레이드해도 ``app/WEB-INF/plugin`` 의 JAR은 교체되지 않습니다. 15.10용 ``fess-webapp-v1-api`` (``/api/v1``), ``fess-webapp-classic-api`` (``/json``), ``fess-webapp-mcp`` (``/mcp`` 의 ``search`` 도구)를 남겨 둔 채로도 |Fess| 15.11은 시작되지만, 이들의 검색은 ``AbstractMethodError`` 로 실패합니다. ``/api/v1`` 과 ``/json`` 은 ``500`` 을 반환하며 오류는 ``logs/server_0.log`` 에 출력됩니다. 15.10용 ``fess-ds-git`` 을 남겨 두면 크롤링 작업은 성공하지만 추가·변경된 파일은 색인되지 않고( ``NoSuchMethodError`` ), 이름을 바꾼 파일은 색인에서 삭제되며, 저장되는 커밋 ID는 그대로 앞으로 진행합니다. 다음 크롤링 전에 이 플러그인을 교체하십시오. 15.11용 JAR로 수행하는 첫 번째 크롤링은 모든 파일을 다시 색인하므로 누락된 파일도 색인됩니다. 15.10용 ``fess-storage-gcs`` 를 남겨 두면 ``endpoint`` 를 설정한 ``gcs://`` 크롤링은 아무것도 색인하지 않고 ``NoSuchMethodError`` 를 장애 URL로 기록하지만, 작업은 정상 종료됩니다.

업그레이드한 후 ``bin/fess-setup upgrade plugins`` 를 실행하십시오(Docker에서는 ``FESS_PLUGINS`` 에 지정한 버전을 변경합니다. :ref:`upgrade-plugin-versions` 참조). ``SearchRequestParams`` 를 상속하는 자체 플러그인은 다시 빌드하십시오. ``bin/fess-setup check`` 는 다른 릴리스용으로 빌드된 JAR을 보고합니다.

.. _upgrade-1511-rank-fusion-mode:

벡터 검색을 계속하려면 ``rank.fusion.mode`` 를 설정하기
-------------------------------------------------------

15.11에서는 ``content_chunker.search.enabled`` (시스템 프로퍼티)와 ``rank.fusion.engine.enabled``
( ``fess_config.properties`` )가 제거되었으며 둘 다 무시됩니다. 대신 ``fess_config.properties`` 의
``rank.fusion.mode`` 로 설정합니다. 기본값은 ``keyword`` 이므로, **시맨틱 검색을 활성화했던 환경은 이
모드를 설정하기 전까지 키워드 검색만 수행합니다**. 반영하려면 재시작이 필요합니다. Docker에서는
``-Dfess.config.rank.fusion.mode=hybrid`` 를 ``FESS_JAVA_OPTS`` 에 추가합니다.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 15.10의 ``content_chunker.search.enabled``
     - 15.10의 ``rank.fusion.engine.enabled``
     - 15.11의 ``rank.fusion.mode``
   * - ``false`` (기본값)
     - 모든 값
     - ``keyword`` (기본값)
   * - ``true``
     - ``false`` (기본값)
     - ``hybrid`` (권장). 순위를 그대로 유지하려면 ``legacy``
   * - ``true``
     - ``true``
     - ``hybrid``

제거된 설정이 ``true`` 로 남아 있는 경우와 지원 중단 예정인 ``rank.fusion.mode=legacy`` 를 설정한 경우에는
시작 시 경고 로그를 출력합니다. 값에 대한 설명은 :ref:`rank-fusion-mode` 를 참조하십시오.

.. _upgrade-1511-bundled-theme-name:

번들 검색 테마의 이름이 ``standard`` 로 변경
--------------------------------------------

번들 검색 테마의 이름이 ``bootstrap`` 에서 ``standard`` 로 바뀌었습니다. 테마는 ``app/themes/standard/`` 에 있으며, ``GET /api/v2/ui/config`` 는 ``theme.name`` 으로 ``standard`` 를, ``theme.display_name`` 과 ``site_name`` 으로 ``Fess Standard`` 를 반환합니다. ``theme.default=bootstrap`` , 가상 호스트 키 ``bootstrap`` , ``/themes/bootstrap/`` 아래의 URL은 계속 동작하며 ``standard`` 테마를 선택합니다. ``bootstrap`` 이라는 이름은 예약되어 있으므로, 이 이름의 테마는 업로드하거나 설치할 수 없습니다. 설치 디렉터리에 남아 있는 ``themes/bootstrap/`` 디렉터리는 ``standard`` 테마가 있는 동안에는 로드되지 않으며 삭제해도 됩니다( ``theme.yml`` 이 남아 있으면 ``fess.log`` 에 경고가 출력됩니다). 업그레이드하기 전에 다음 사항을 확인하십시오.

- 번들 테마의 파일을 직접 수정했거나, 컨테이너에서 직접 준비한 디렉터리나 파일을 ``themes/bootstrap/`` 에 마운트한 경우, 그 변경은 더 이상 사용되지 않습니다. 테마를 다른 이름으로 복사하거나, 변경 사항을 ``themes/standard/`` 에 적용하십시오. RPM 또는 DEB 업그레이드는 패키지에 포함되어 있던 파일을 변경 여부와 관계없이 삭제하므로, 업그레이드하기 전에 복사해 두십시오.
- ``standard`` 라는 이름의 자체 테마가 있다면, 먼저 백업하고 이름을 바꾸십시오. 번들 테마가 그 디렉터리를 사용하며, RPM 또는 DEB 업그레이드는 같은 이름의 파일을 덮어씁니다.
- ``standard`` 를 가상 호스트 키로 사용하는 경우, ``theme.default`` 가 다른 테마를 지정하고 있어도 그 호스트에는 번들 테마가 표시됩니다. 이 키는 해당 호스트에서 검색하고 표시하는 내용도 결정하므로, 키 이름을 바꾸는 경우에는 그 키를 지정한 크롤 설정, 라벨, 태그, 키 매치, 관련 콘텐츠, 관련 쿼리에서도 변경하고 다시 크롤하십시오.
- ``app/themes`` 가 이전 릴리스의 파일을 유지하는 볼륨이라면, 그곳에는 ``standard`` 테마가 없으므로 15.10의 ``bootstrap`` 테마가 계속 사용됩니다. 15.11 배포본의 ``themes/standard/`` 를 볼륨에 복사하십시오.
- 15.10 노드와 15.11 노드가 하나의 로드 밸런서 뒤에서 함께 실행되는 동안, 15.11 노드가 보낸 페이지의 파일이 15.10 노드에 요청되면 15.10 노드에는 ``/themes/standard/`` 가 없으므로 페이지가 빈 화면으로 남습니다. 각 클라이언트를 한 노드에 고정하거나(스티키 세션), 모든 노드를 함께 업그레이드하십시오.

.. _upgrade-1511-themes:

테마 다시 설치하기
------------------

`fess-themes <https://github.com/codelibs/fess-themes>`__ 의 테마처럼 직접 설치한 테마는 |Fess| 를 업그레이드해도 갱신되지 않습니다(배포본에 포함되는 것은 기본 제공 테마 ``standard`` 뿐입니다). 설치한 테마는 각각 15.11용 빌드를 다시 설치하십시오( ``bin/fess-setup install theme <name>`` , 또는 "시스템"→"테마"→"설치"에서 목록의 최신 버전). 15.10용 테마를 그대로 두면 다음과 같이 동작합니다.

- 검색 결과 접기를 사용하는 경우, 묶인 나머지 문서로 가는 링크가 표시되지 않습니다. ``query.collapse.inner.hits.name`` 이 ``similar_docs`` 로 남아 있으면 링크는 표시되지만 검색이 좁혀지지 않습니다( :ref:`upgrade-1511-result-collapsing` 참조).
- 비밀번호를 변경해야 하는 세션을 처리하지 않습니다. 새 비밀번호 입력 화면을 닫거나 페이지를 다시 불러오면, 로그인된 것처럼 보이는 상태에서 검색이 실패합니다( :ref:`upgrade-1511-password-change` 참조).
- 봇 챌린지를 사용하는 경우, 홈 화면에서의 첫 검색이 오류가 됩니다( :doc:`../config/bot-challenge` 참조).

.. _upgrade-1511-theme-yml:

``theme.yml`` 의 항목에는 값을 하나만 지정할 수 있음
----------------------------------------------------

``theme.yml`` 의 ``author`` 등의 항목에 목록이나 매핑을 지정한 테마, 또는 YAML 별칭(alias)으로 목록이나 매핑을 재사용한 테마는 더 이상 로드되지 않습니다. ``fess.log`` 에 ``Skipping malformed theme`` 가 출력되며, 로드되지 않은 테마가 기본 테마였다면 ``standard`` 테마가 사용됩니다. 이러한 ``theme.yml`` 이 들어 있는 ZIP 파일은 "테마" 화면에서 설치되지 않습니다. 해당 항목을 하나의 값으로 바꾸십시오. 목록이 될 수 있는 것은 ``supportedLocales`` 뿐입니다.

.. _upgrade-1511-plugin-catalog:

플러그인 카탈로그에는 로컬 파일을 지정할 수 없음
------------------------------------------------

YAML 형식의 플러그인 카탈로그( ``plugin.repositories`` 중 ``.yaml`` 로 끝나는 항목)에서는 각 아티팩트의 ``url`` 이 ``http://`` 또는 ``https://`` 로 시작해야 합니다. 15.10까지는 그 밖의 값을 |Fess| 서버에 있는 파일의 경로로 읽었습니다. 15.11은 이러한 URL을 거부하지만, 플러그인 화면과 ``POST /api/admin/plugin`` 은 성공으로 응답하며 ``fess.log`` 에 ``Failed to install`` 경고만 출력됩니다. ``bin/fess-setup`` 은 이 카탈로그를 사용하지 않으며, ``--repository`` 에 ``file:`` URL을 지정하는 방법은 이전과 같이 사용할 수 있습니다.

JAR 파일을 HTTP 또는 HTTPS로 제공하거나, 플러그인 설치 화면의 "로컬" 탭 "Jar 파일"에서 JAR 파일을 업로드하십시오. 업로드는 이전과 같이 사용할 수 있습니다(이전 버전의 플러그인은 설치된 플러그인 목록에서 삭제하십시오).

.. _upgrade-1511-crawl-protocols:

크롤링은 설정 유형에 해당하는 프로토콜만 따라감
-----------------------------------------------

15.10까지는 ``crawler.web.protocols`` (기본값 ``http,https`` )와 ``crawler.file.protocols`` (기본값 ``file,smb,smb1,ftp`` )가 시작 URL과 시작 경로에만 적용되었습니다. 그래서 웹 크롤링은 ``file:`` , ``smb:`` , ``smb1:`` , ``ftp:`` 로의 링크나 리디렉션도 따라갈 수 있었습니다. 15.11에서는 웹 크롤링은 ``crawler.web.protocols`` 의 프로토콜만, 파일 크롤링은 ``crawler.file.protocols`` 의 프로토콜만 따라갑니다(두 경우 모두 플러그인이 추가하는 프로토콜을 포함합니다). 그 밖의 프로토콜의 링크는 건너뛰며, DEBUG 레벨 로그에만 기록됩니다. 데이터 스토어 크롤링은 영향을 받지 않습니다. 다음 사항을 확인하십시오.

- 웹 사이트의 링크를 통해 파일을 색인하고 있었다면 해당 파일에 대한 파일 크롤링 설정을 만드십시오.
- ``crawler.web.protocols`` 에 프로토콜을 추가하면 웹 크롤링 설정의 시작 URL에도 그 프로토콜을 지정할 수 있게 됩니다.
- ``crawler.file.protocols`` 에서 ``file`` 을 삭제한 경우, 로컬 경로( ``file:`` URL로 크롤링됩니다)는 이제 건너뜁니다.

.. _upgrade-1511-playwright-auth:

Playwright 크롤러는 웹 인증 정보를 지정한 서버에만 보냄
-------------------------------------------------------

15.10까지 Playwright 크롤러는 첫 번째 BASIC, DIGEST 또는 NTLM 웹 인증의 사용자 이름과 비밀번호를
요구하는 모든 서버에 보냈습니다. 15.11의 ``fess-crawler-playwright`` 플러그인에서는 각 웹 인증이
호스트 이름과 포트로 지정한 서버에만 전달되며, 등록한 모든 웹 인증이 사용됩니다.
다른 호스트나 포트에도 로그인해야 하는 경우에는 해당 웹 인증을 추가하십시오.
자세한 내용은 :doc:`../admin/webauth-guide` 를 참조하십시오.

.. _upgrade-1511-ftps:

FTPS는 서버 인증서를 확인하고 데이터를 TLS로 전송함
---------------------------------------------------

대상은 ``client.isImplicit`` 를 지정한 ``ftp://`` 경로의 파일 크롤링입니다. 일반 FTP는 변경되지 않습니다.
15.10까지는 기본적으로 인증서의 유효 기간만 확인했고, 목록과 파일은
암호화하지 않고 전송했습니다. 15.11은 JVM의 트러스트 스토어로 인증서 체인을 검증하고, 인증서에 경로의 호스트 이름이
있어야 하며, 데이터 연결을 보호합니다(``PROT P``). 자체 서명 인증서처럼 이 확인을 통과하지 못하는 서버나
데이터 연결에서 TLS 세션 재사용을 요구하는 서버는 설정을 바꾸지 않으면 크롤링할 수 없습니다.
:doc:`../admin/fileconfig-guide` 의 "설정 파라미터"를 참조하십시오.

.. _upgrade-1511-playwright-headers:

Playwright 크롤러는 요청 헤더를 크롤링 대상 사이트에만 보냄
-----------------------------------------------------------

Chromium(기본값)과 15.11의 ``fess-crawler-playwright`` 플러그인에서는 웹 크롤링의 요청 헤더
(:doc:`../admin/reqheader-guide`)가 스킴, 호스트, 포트가 크롤링 중인 URL과 같은 요청에만 추가됩니다.
포트 80의 ``http`` URL은 같은 호스트의 포트 443 ``https`` 에도 추가됩니다. 15.10까지는 다른 서버의
이미지, 스크립트, 프레임을 포함한 모든 요청에 브라우저가 헤더를 보냈습니다.

- 하위 도메인을 포함해 다른 호스트로의 리디렉션에는 추가되지 않습니다. ``example.com`` 이 ``www.example.com`` 으로
  리디렉션하는 경우에는 ``www`` URL을 크롤링하십시오.
- 크롤링 대상 사이트 밖의 리디렉션 대상의 robots.txt는 헤더 없이 가져오며, 거기에서 401 또는 403이 반환되면
  크롤링이 끝날 때까지 해당 오리진의 모든 URL이 허용됩니다.
- 페이지가 여는 창과 WebSocket 연결에는 추가되지 않으며, 헤더가 설정된 동안 서비스 워커는 우회됩니다.

크롤러가 직접 가져오는 URL에는 호스트와 관계없이 계속 추가됩니다. Firefox와 WebKit은 이전처럼 모든 요청에 헤더를
보내며, 이제 경고를 로그에 기록합니다.

.. _upgrade-1511-crawl-limits:

큰 파일과 zip 폭탄 의심 문서도 색인
-----------------------------------

15.10은 최대 콘텐츠 길이를 초과하는 파일이나 페이지와, Tika 추출기가 zip 폭탄으로 판단한 문서를 장애 URL로 기록하고 색인하지 않았습니다. 15.11은 이들을 각각의 권한을 붙여 색인합니다. 상한을 초과하는 파일이나 페이지는 콘텐츠 없이 색인하므로 이름으로 검색할 수 있고, zip 폭탄 의심 문서는 텍스트의 처음 1,000,000자로 색인합니다(그 범위에 텍스트가 없으면 콘텐츠 없이 색인). 크롤러 로그에는 경고(전자는 ``The content is over the maximum length`` , 후자는 ``The extracted text is truncated because of a suspected zip bomb`` , 텍스트를 남기지 않는 경우는 ``Could not extract a text`` )를 출력합니다. 상한을 초과하는 사이트맵은 계속 실패입니다. 크기 상한의 변경은 데이터 스토어 크롤링에 영향을 주지 않습니다. 아래의 더 엄격해진 zip 폭탄 판정은 데이터 스토어 크롤링에도 적용되며, 데이터 스토어 크롤링도 같은 방식으로 텍스트의 앞부분을 남깁니다. ``crawler.ignore.zip.bomb.exception=false`` 또는 ``crawler.ignore.content.exception=false`` 인 경우에는 zip 폭탄 의심 문서를 플러그인이 추출 실패를 처리하는 방식대로 처리합니다.

- 웹 크롤링과 파일 크롤링에서 이전처럼 장애 URL로 기록하려면 ``fess_config.properties`` 에 ``crawler.ignore.max.content.length.exception=false`` 또는 ``crawler.ignore.zip.bomb.exception=false`` 를 설정하십시오.
- zip 폭탄 판정은 더 엄격해졌습니다. 15.10은 10,000,000자를 넘는 텍스트가 파일 크기의 100배도 넘는 경우에만 zip 폭탄으로 판단했지만, 15.11은 2배를 넘으면 그렇게 판단하므로 큰 일반 아카이브나 Office 문서가 텍스트의 앞부분만으로 색인될 수 있습니다. 15.10처럼 텍스트 전체를 가져오려면 ``crawler.document.tika.max.compression.ratio=100`` 을 설정하십시오(크롤러 힙이 더 필요합니다).
- 이제 이 상한은 ``fess_config.properties`` 에서 설정할 수 있습니다( :doc:`../config/crawler-basic` 참조). ``app/WEB-INF/classes`` 의 ``crawler/contentlength.xml`` , ``crawler_opensearch+dataService.xml`` , ``crawler/extractor+tikaExtractor.xml`` 에 자체 복사본을 두고 있다면 15.11의 파일을 가져와 이 키로 값을 설정하십시오. 15.10용으로 만든 복사본은 이 키를 읽지 않습니다.
- 일반 화면의 "장애 수 임계값"에 도달한 URL은 계속 건너뜁니다. 해당 파일을 다시 크롤링하려면 그 장애 URL을 삭제하십시오.
- 색인된 문서는 파일이 변경될 때까지 다시 읽지 않습니다. 상한을 변경한 뒤에는 일반 화면의 "최종 갱신 일시 확인"을 비활성화하고 한 번 크롤링하십시오.

.. _upgrade-1511-password-change:

초기 비밀번호로 로그인하면 비밀번호 변경만 가능
-----------------------------------------------

15.10까지는 ``password.invalid.admin.passwords`` 에 포함된 비밀번호(기본값은 ``admin`` 사용자의 ``admin`` )로 로그인하면 비밀번호 변경을 요구받았지만, 로그인은 이미 완료되어 있어 변경하지 않아도 관리 화면과 ``/api/v2`` 를 사용할 수 있었습니다. 15.11에서는 로컬 사용자가 로그인 화면 또는 ``POST /api/v2/auth/login`` 에서 그러한 비밀번호로 연 세션은 비밀번호를 변경할 때까지 비밀번호 변경만 할 수 있습니다. 관리 화면 등의 화면은 비밀번호 변경 화면으로 이동하고, ``/api/v2`` 는 ``403 password_change_required`` 를 반환합니다(계속 사용할 수 있는 엔드포인트는 :ref:`api-password-change-required` 을 참조). 플러그인이 제공하는 Web API( ``/api/v1`` , ``/json`` , ``/suggest`` , ``/mcp`` 등)도 이러한 세션에는 ``403 password_change_required`` 를 반환합니다. Admin API 호출처럼 액세스 토큰만 사용하는 세션 없는 요청은 영향을 받지 않습니다. LDAP 및 SSO 사용자는 대상이 아닙니다. ``password.invalid.admin.passwords`` 를 비우면 이 확인은 비활성화됩니다.

초기 비밀번호로 로그인한 세션을 사용하는 스크립트는 먼저 비밀번호를 변경하십시오. 새로 구축하는 경우에는 ``admin`` 사용자가 생성되는 최초 시작 전에 ``bin/fess-setup init`` 을 실행하거나 ``index.user.initial_password`` (환경 변수 ``FESS_CONFIG_INDEX_USER_INITIAL_PASSWORD`` 로도 지정 가능)를 설정할 수도 있습니다.

``admin`` 사용자의 비밀번호가 목록에 포함된 상태이면 |Fess| 는 시작할 때 ``fess.log`` 에 경고를 출력합니다. ``admin`` 으로 로그인하여 새 비밀번호를 설정하거나, 다른 관리자 계정으로 "사용자" 화면에서 변경하십시오.

업그레이드 전에 연 로그인 세션은 그러한 비밀번호로 연 것이라도 제한되지 않습니다. 15.10과 15.11 노드가 함께 동작하는 동안에는 15.10 노드는 이 제한을 적용하지 않으며, 15.10 노드가 저장한 세션은 더 이상 제한되지 않습니다. 해당 계정의 비밀번호는 업그레이드 후에 변경하십시오.

.. _upgrade-1511-classic-login:

classic API 플러그인이 login.required를 따름
--------------------------------------------

``login.required`` 가 활성화되어 있는 동안 classic API 플러그인( ``fess-webapp-classic-api`` )의 ``/json`` 과 ``/suggest`` 는 ``/api/v1`` 및 ``/api/v2`` 와 마찬가지로 로그인하지 않은 호출에 ``401`` 을 반환합니다(ping은 계속 응답합니다). 검색, 스크롤, 라벨, 인기 검색어, 추천은 유효한 액세스 토큰이 있으면 사용할 수 있고, 즐겨찾기는 로그인한 사용자만 사용할 수 있습니다. 이 동작을 사용하려면 플러그인을 15.11 버전으로 업데이트하십시오.

.. _upgrade-1511-result-collapsing:

검색 결과 접기: 호스트 추가와 이름 변경
----------------------------------------------

일반 화면의 "중복 결과 접기"( ``result.collapsed`` )는 더 이상 켜기/끄기 설정이 아니라 ``none`` , ``minhash`` (유사한 콘텐츠, 이전의 "켜기"), ``host`` 중 하나를 선택하는 설정입니다. 저장되어 있는 ``true`` 와 ``on`` 은 ``minhash`` , ``false`` 는 ``none`` 으로 읽히므로 변경할 필요가 없습니다. ``host`` 는 플러그인이 필요 없으므로 ``search_engine.type`` 이 ``vanilla`` 또는 ``aws`` 여도 선택할 수 있습니다( ``minhash`` 는 사용할 수 없습니다). ``host`` 에서는 ``record_count`` , 페이지 수, 검색 로그의 히트 수가 문서가 아니라 호스트의 수가 됩니다. 관리 API( ``/api/admin/general`` 의 ``result_collapsed`` )는 ``true`` / ``false`` 가 아니라 유형 이름을 반환합니다(입력은 두 형식 모두 허용됩니다).

자체 클라이언트나 테마가 있으면 다음 이름을 변경하십시오. 이전 이름은 읽지 않습니다. 번들된 테마는 새 이름을 사용합니다.

.. list-table::
   :header-rows: 1

   * - 15.10까지
     - 15.11
   * - 응답의 ``similar_docs_count``
     - ``collapsed_docs_count``
   * - 응답의 ``similar_docs_hash``
     - ``collapsed_docs_group``
   * - 검색 파라미터 ``sdh``
     - ``collapse_group``

응답 키의 접두사인 ``query.collapse.inner.hits.name`` 의 기본값은 ``similar_docs`` 에서 ``collapsed_docs`` 로 바뀌었습니다. ``fess_config.properties`` 에 설정한 값은 그대로 사용되며 키도 해당 접두사를 유지합니다. 번들된 테마는 ``collapsed_docs_*`` 만 읽으므로 ``query.collapse.inner.hits.name=similar_docs`` 가 남아 있으면 ``collapsed_docs`` 로 변경하십시오.

15.11에서 접기 설정을 변경하면 값은 ``minhash`` 와 같은 유형 이름으로 저장됩니다. 15.10은 이러한 이름을 끄기로 읽으므로 15.10으로 되돌리면 접기가 비활성화됩니다.

.. _upgrade-1511-long-address:

너무 긴 검색 URL 에는 414 로 응답
---------------------------------

15.11 에 포함된 Tomcat 은 ``tomcat.maxHttpHeaderSize`` (기본값 8 KB)보다 긴 요청 라인에 ``414 URI Too Long`` 으로 응답합니다. 15.10 에서는 ``400 Bad Request`` 였습니다. ``400`` 을 전제로 한 모니터링이나 클라이언트는 수정하십시오. 너무 긴 요청 헤더에는 지금까지처럼 ``400`` 으로 응답합니다.

.. _upgrade-1511-carried-over-config:

15.10에서 이어받은 설정
-----------------------

15.10에서 이어받은 ``fess_config.properties`` (ZIP 절차에서 복사한 파일, 또는 RPM/DEB 업그레이드에서 유지되는 수정된 ``/etc/fess/fess_config.properties`` )에는 15.11에서 추가된 다음 키가 없습니다.

- ``api.summary.rate.limit.per.user.per.minute`` , ``api.summary.stream.keepalive.interval.ms``
- ``api.suggest.max.languages`` , ``api.suggest.max.terms``
- ``crawler.data.max.bytes`` , ``crawler.document.max.content.length`` , ``crawler.document.max.content.length.mimetypes`` , ``crawler.document.tika.max.compression.ratio`` , ``crawler.document.tika.max.text.bytes`` , ``crawler.document.tika.max.uncompression.size`` , ``crawler.ignore.max.content.length.exception`` , ``crawler.ignore.zip.bomb.exception`` ( :ref:`upgrade-1511-crawl-limits` 참조)
- ``bot.challenge.enabled`` , ``bot.challenge.exempt.ips`` , ``bot.challenge.exempt.user.agents`` , ``bot.challenge.paths`` , ``bot.challenge.pow.difficulty.bits`` , ``bot.challenge.secret`` , ``bot.challenge.ttl.seconds`` ( :doc:`../config/bot-challenge` 참조)
- ``rag.summary.cache.max.entries`` , ``rag.summary.cache.ttl.seconds`` , ``rag.summary.circuit.breaker.seconds`` , ``rag.summary.context.max.chars`` , ``rag.summary.context.max.documents`` , ``rag.summary.enabled`` , ``rag.summary.log.enabled`` , ``rag.summary.max.tokens`` , ``rag.summary.rate.limit.notice.enabled`` ( :ref:`rag-summary` 참조)
- ``theme.api.login.rate.limit.idle.window.seconds`` , ``theme.api.login.rate.limit.sweep.interval.seconds``
- ``rank.fusion.mode`` ( :ref:`upgrade-1511-rank-fusion-mode` 참조)
- ``rate.limit.ipv6.prefix.length``
- ``search_engine.http.connection_timeout`` , ``search_engine.http.socket_timeout``
- ``thumbnail.html.image.max.pixels`` ( :doc:`../config/crawler-thumbnail` 참조)

15.11은 각 키에 대해 기본 제공 값을 사용하고, 그 키를 처음 읽을 때 키마다 한 번씩 경고를 출력합니다. 경고는 그 키를 읽는 프로세스의 로그에 기록됩니다. 웹 애플리케이션은 ``fess.log``, 크롤링은 ``fess-crawler.log`` 등입니다. 동작에는 문제가 없습니다. 경고를 없애려면 15.11의 파일에서 키를 추가하십시오.

또한 ``query.collapse.inner.hits.name`` 의 기본 제공 값이 바뀌었습니다. 이어받은 파일에는 ``similar_docs`` 가 남으므로 ``collapsed_docs`` 로 변경하십시오( :ref:`upgrade-1511-result-collapsing` 참조).

``index.export.exclude.fields`` 의 기본 제공 값도 바뀌었습니다. 이어받은 파일을 사용하면 Index Export 작업이 기록하는 파일에 청크 벡터가 포함되므로, 값에 ``content_chunk_vector`` 를 추가하십시오.

``app.encrypt.property.pattern`` 의 기본 제공 값도 바뀌었습니다. 이제 ``(?i)`` 로 시작하므로 파라미터 이름을 대소문자 구분 없이 일치시킵니다. 이어받은 파일에는 이전 값이 남으므로 ``client.proxyPassword`` 나 ``client.secretKey`` 같은 파라미터는 여전히 암호화되지 않고 저장됩니다. ``app.encrypt.property.pattern=(?i).*password|.*passphrase|.*key|.*token|.*secret`` 을 설정하고 |Fess| 를 재시작한 다음, 15.10에서 저장한 값을 암호화하도록 해당 파라미터가 있는 크롤링 설정과 인증 설정을 다시 저장하십시오.

.. _upgrade-1511-ai-summary:

AI 요약(Experimental)
---------------------

AI 요약은 15.11의 새로운 Experimental 기능으로 기본적으로 비활성화되어 있습니다. ``POST /api/v2/search/summary`` 가 검색 상위 히트의 짧은 요약을 반환합니다. 요약을 화면에 표시할 수 있는 것은 이를 지원하는 테마뿐입니다. 번들 ``standard`` 테마는 지원하지 않으며, `fess-themes <https://github.com/codelibs/fess-themes>`__ 저장소의 ``helpdesk`` 테마(15.11.6 이상)는 지원합니다. 사용하려면 ``rag.summary.enabled=true`` 와 LLM 플러그인( ``rag.llm.name`` )이 필요하며 ``rag.chat.enabled`` 는 필요하지 않습니다. 비활성화되어 있는 동안 이 엔드포인트는 ``400`` ``invalid_request`` 를 반환하고, ``GET /api/v2/ui/config`` 의 ``features.ai_summary_enabled`` 는 ``false`` 입니다. 활성화하면 시작할 때 ``fess.log`` 에 경고를 출력합니다. 자세한 내용은 :ref:`rag-summary` 및 :doc:`../api/api-summary` 를 참조하십시오.

AI 요약은 AI 검색 모드(채팅)와는 별도의 기능입니다. LLM 호출에는 LLM 플러그인의 ``searchsummary`` 프롬프트 타입 설정( ``rag.llm.<name>.searchsummary.*`` )이 사용되며, 채팅의 ``summary`` 프롬프트 타입은 사용되지 않습니다. 따라서 ``searchsummary`` 의 기본값을 제공하는 15.11의 LLM 플러그인을 사용하십시오. ``rag.chat.permissions`` 와 ``rag.chat.labels`` 는 적용되지 않습니다. 이용 내역은 ``rag.summary.log.enabled=false`` 로 하지 않는 한 기록되며, 검색 로그 화면의 "AI 요약" 탭에 표시됩니다.

AI 요약이 속도 제한에 걸리면(LLM에 의한 것이든 ``api.summary.rate.limit.per.user.per.minute`` 에 의한 것이든), ``GET /api/v2/ui/config`` 의 ``features.ai_summary_rate_limit_notice`` 가 테마에 요약을 숨기기만 하지 말고 사용할 수 없음을 표시하도록 요청합니다. ``helpdesk`` 테마는 그렇게 표시합니다. 요약을 계속 숨기려면 ``rag.summary.rate.limit.notice.enabled=false`` 로 설정하십시오. :doc:`../api/api-uiconfig` 를 참조하십시오.

.. _upgrade-1511-deny-labels:

``(deny)`` 로 라벨과 태그가 표시되지 않음
-----------------------------------------

15.10까지 라벨 목록과 사용자 태그는 권한의 ``(deny)`` 항목을 무시했습니다. 15.11에서는 거부된 사용자, 그룹, 역할에는 해당 라벨이 표시되지 않으며, 다른 사용자가 소유한 태그도 표시되지 않습니다(소유자에게는 계속 표시됩니다). 공유 역할(기본값은 ``{role}guest`` )을 거부하면 소유자를 제외한 모든 사용자에게 태그가 표시되지 않습니다. 디렉터리 사용자의 그룹이 확인되지 않는 동안에는 ``(deny)`` 항목이 하나라도 있는 라벨이나 태그는 표시되지 않습니다. 그래도 표시해야 하는 라벨이나 태그라면 권한에서 ``(deny)`` 항목을 삭제하십시오.

.. _upgrade-1511-chat-errors:

채팅 API의 LLM 오류 상태 코드
-----------------------------

``POST /api/v2/chat`` 은 LLM의 실패에 전용 상태 코드를 반환합니다. 15.10까지는 이러한 실패가 모두 ``500`` ``internal_error`` 였습니다. 15.11은 LLM이 속도 제한 중이거나, 접속할 수 없거나, 너무 느리거나, 인증 정보를 거부하거나, 모델이 없거나, 사용할 수 없으면 ``503`` ``service_unavailable`` 을 반환하며, ``error.details.error_code`` 에 LLM의 오류 코드가 담깁니다. ``500`` 만 실패로 처리하던 클라이언트는 ``503`` 도 처리해야 합니다. :doc:`../api/api-chat` 를 참조하십시오.

.. _upgrade-1511-too-long-search-parameters:

너무 긴 ``collapse_group`` 과 ``track_total_hits`` 는 잘못된 요청
-----------------------------------------------------------------

``GET /api/v2/search`` 는 ``api.param.max.length`` 보다 긴 ``collapse_group`` 과 100자를 넘는 ``track_total_hits`` 에 ``400`` ``invalid_request`` 를 반환합니다. :doc:`../api/api-search` 를 참조하십시오.

.. _upgrade-1511-badword-length:

제외 단어는 120자까지
---------------------

제외 단어 화면과 관리 API는 이보다 긴 단어를 거부하며, CSV 업로드는 그 단어를 건너뛰고 경고를 기록합니다.

15.9에서 15.11로 업그레이드
=============================

이 섹션의 변경 사항은 15.9 이하에서 15.11로 업그레이드하는 경우에 해당합니다. 15.8 이전 버전에서 업그레이드하는 경우에는 이어지는 "15.8에서 15.11로 업그레이드"도 읽으십시오.

.. _upgrade-1510-client-ip:

로그에 기록되는 클라이언트 IP 주소
----------------------------------

15.9까지는 감사 로그의 ``ip`` 와 검색 로그의 ``clientIp`` 에 요청의 ``X-Forwarded-For`` 헤더 값이 요청의 출처와 관계없이 그대로 기록되었습니다. 주소가 여러 개이면 전체가 기록되었고, 클라이언트가 임의의 값을 보낼 수도 있었습니다.
15.11은 속도 제한( :doc:`../config/rate-limiting` )과 같은 규칙으로 주소를 결정합니다. 요청의 출처가 ``rate.limit.trusted.proxies`` (기본값 ``127.0.0.1,::1``)에 포함된 경우에만 ``X-Forwarded-For`` (여러 줄로 나뉘어 있으면 모든 줄)와 ``X-Real-IP`` 를 사용하며, ``X-Forwarded-For`` 는 오른쪽부터 읽어 신뢰하는 프록시가 아닌 첫 번째 주소를 기록합니다. 포함되지 않은 경우에는 출처의 주소를 기록합니다. 이 규칙은 ``rate.limit.enabled`` 가 ``false`` 여도 적용됩니다.

``rate.limit.trusted.proxies`` 에 포함되지 않은 리버스 프록시 뒤에서는 모든 요청이 프록시의 주소로 기록됩니다. 원래 클라이언트의 주소를 기록하려면 프록시의 주소를 ``rate.limit.trusted.proxies`` 에 추가하십시오.

``rate.limit.trusted.proxies`` 에 포함되지 않은 주소에서 온 요청에 ``X-Forwarded-For`` 또는 ``X-Real-IP`` 가 있으면, 15.11은 출처의 주소와 ``rate.limit.trusted.proxies`` 를 알리는 경고를 ``fess.log`` 에 출력합니다. 경고는 요청마다가 아니라 시작 후 한 번만 출력되므로 처음 확인된 주소만 표시되며, 헤더의 값은 포함되지 않습니다. 헤더는 여전히 무시되므로 로그 외에는 달라지는 것이 없습니다. 로그인 폼도 같은 제한을 사용하므로(아래의 "로그인 폼의 횟수 제한" 참조), 이러한 프록시 뒤의 모든 클라이언트는 하나의 주소로 계산되고, 로그인 실패가 제한에 도달하면 이들 모두의 로그인이 거부됩니다. 이 경고가 보이면 프록시의 주소를 ``rate.limit.trusted.proxies`` 에 추가하십시오.

.. _upgrade-1510-cipher-key:

``app.cipher.key`` 확인
-----------------------

``app.cipher.key`` 가 비어 있으면 15.11은 시작을 중단하고, 키 이름 ``app.cipher.key`` 가 포함된 오류를 ``fess.log`` 에 출력합니다. 16, 24 또는 32자의 키를 설정하거나, 처음 시작하기 전에 ``bin/fess-setup init`` 을 실행하십시오.
``fess_config.properties`` 에 기본 제공되는 값(``___change__me___``) 그대로이면 시작은 계속되며 시작할 때 ``fess.log`` 에 경고를 출력합니다. 크롤러 등 작업 프로세스는 출력하지 않습니다.
이 키는 크롤링 설정과 데이터 스토어 설정에 저장되는 비밀번호 등을 암호화하는 데 사용되며, 기본 제공 값은 공개되어 있습니다. |Fess| 는 키를 자동으로 변경하지 않습니다. 변경하면 이전 키로 암호화된 값은 복호화할 수 없게 되므로, 운용을 시작하기 전에 설정하십시오.

키의 길이가 올바르지 않은 경우에도 15.11은 시작을 중단합니다. ``app.cipher.algorithm`` 이 ``aes`` (기본 제공 값. ``blowfish``, ``des``, ``rsa`` 이외의 값도 AES가 됩니다)인 경우 키는 16, 24 또는 32바이트여야 합니다. 오류에는 ``app.cipher.key`` 와 키의 길이(바이트 수)가 표시됩니다. 15.9까지는 이러한 키로도 시작되었고, 이후 암호화와 복호화가 ``Invalid AES key length`` 등의 오류로 실패했습니다. 이 이유로 시작되지 않는 경우에는 다음과 같이 하십시오.

- 유효한 길이의 키에서 변경한 경우에는 그 키를 다시 설정하십시오. ``{cipher}`` 로 시작하는 저장된 값을 다시 읽을 수 있습니다.
- 그러한 키가 없는 경우(분실했거나 유효한 길이의 키로 실행한 적이 없는 경우)에는 16, 24 또는 32자의 ASCII 문자로 된 새 키를 설정하고, 암호화되는 값을 다시 입력하십시오( :ref:`upgrade-159-carried-over-config` 의 ``app.cipher.key`` 설명 참조).
- 이전 값을 잘라 내거나 문자를 덧붙이지 마십시오. 다른 키가 되며, 이전 키로 저장한 값을 읽을 수 없습니다.

.. _upgrade-1510-carried-over-config:

15.9에서 이어받은 설정 파일
---------------------------

단계 3의 ZIP 버전 절차에서는 이전 설치의 ``fess_config.properties`` 를 복사합니다. RPM/DEB 버전 업그레이드에서는 변경한 ``/etc/fess/fess_config.properties`` 가 그대로 남습니다. 어느 경우든 15.11은 15.9의 값으로 동작하며, 15.11에서 기본 제공 값이 바뀐 키도 예외가 아닙니다. 다음 ``fess_config.properties`` 키는 15.11의 값이 15.9.0과 다릅니다.

.. list-table::
   :header-rows: 1

   * - 키
     - 15.9.0
     - 15.11
     - 15.9의 값이 남은 경우의 영향
   * - ``crawler.failure.url.status.codes``
     - ``404,403,410,401``
     - ``404,403,410,401,5xx``
     - HTTP 500 등 5xx 상태를 반환한 페이지가 장애 URL로 기록되지 않습니다(아래의 "장애 URL: HTTP 5xx와 zip 폭탄 의심" 참조). ``5xx`` 를 추가하십시오. 15.8.0의 파일에는 ``404,403,410`` 이 들어 있습니다.
   * - ``crawler.metadata.content.excludes``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,X-FESS.*``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length``
     - 없음. 15.11은 목록에 있는지 여부와 관계없이 ``tk:`` , ``X-TIKA:`` , ``zip:`` 으로 시작하는 이름을 제거하고 ``Content-Length`` 를 콘텐츠에 추가하지 않습니다(아래의 "메타데이터 이름" 및 "``Content-Length`` 가 콘텐츠에 추가되지 않는다" 참조).
   * - ``crawler.document.html.pruned.tags``
     - ``noscript,script,style,header,footer,aside,nav,a[rel=nofollow]``
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
     - 15.11의 값에서는 ``<template>`` 요소의 내용이 HTML 페이지의 색인 대상 텍스트에 포함되지 않습니다. 15.9의 값을 유지하면 이전처럼 색인됩니다. 새 동작을 적용하려면 ``template`` 을 추가하십시오. 이미 색인된 문서는 다시 크롤링할 때만 바뀝니다.
   * - ``query.collapse.inner.hits.name``
     - ``similar_docs``
     - ``collapsed_docs``
     - 응답 키가 ``similar_docs_*`` 로 유지됩니다. 번들된 테마는 ``collapsed_docs_*`` 만 읽으므로 접힌 문서 수가 표시되지 않습니다. ``collapsed_docs`` 로 변경하십시오.
   * - ``online.help.name.sereq``
     - ``sereq``
     - ``esreq``
     - "OpenSearch에 요청" 화면(``/admin/sereq/``)의 도움말 아이콘이 존재하지 않는 ``sereq-guide.html`` 을 엽니다. 이 화면의 가이드 이름인 ``esreq`` 를 사용하십시오.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*passphrase|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - ``client.proxyPassword`` 나 ``client.secretKey`` 같은 파라미터가 암호화되지 않고 저장됩니다. 15.11의 값을 설정하고 해당 파라미터가 있는 설정을 다시 저장하십시오.
   * - ``index.export.exclude.fields``
     - ``cache,tag``
     - ``cache,tag,content_chunk_vector``
     - Index Export 작업이 기록하는 파일에 청크 벡터(``content_chunk_vector``)가 포함됩니다. 값에 ``content_chunk_vector`` 를 추가하십시오.

``fess_config.properties`` 에는 15.9 이후에 다음 키도 추가되었습니다. 15.10에서 추가된 키는 ``api.search.similar`` , ``api.search.similar.rate.limit.per.minute`` , ``authentication.local.username.policy`` , ``crawler.document.ocr.pdf.max.size`` , ``crawler.metadata.content.image.includes`` , ``crawler.progress.interval`` , ``job.stop.processes.on.shutdown`` , ``passkey.enabled`` , ``passkey.origins`` , ``passkey.rp.id`` , ``passkey.rp.name`` , ``password.changed.check.interval`` , ``query.boost.fuzzy.cjk.enabled`` , ``query.boost.fuzzy.digit.enabled`` , ``search.result.link.schemes`` , ``thumbnail.fetch.other.host.enabled`` 입니다. 15.11에서 추가된 키는 :ref:`upgrade-1511-carried-over-config` 에 정리되어 있습니다. 15.9에서 이어받은 파일에는 이 키들이 모두 없으므로 15.11은 각 키에 대해 기본 제공 값을 사용하고, 그 키를 처음 읽을 때 키마다 한 번씩 경고를 출력합니다. 경고는 그 키를 읽는 프로세스의 로그에 기록됩니다. 웹 애플리케이션은 ``fess.log``, 크롤링은 ``fess-crawler.log`` 등입니다. 설정에서 사용되지 않는 키(예: 패스키가 비활성일 때의 ``passkey.rp.id`` , ``passkey.origins`` , ``passkey.rp.name`` )는 경고를 출력하지 않습니다. 동작에는 문제가 없습니다. 경고를 없애려면 15.11 파일의 키를 추가하십시오.

.. _upgrade-1510-failure-url:

장애 URL: HTTP 5xx와 zip 폭탄 의심
----------------------------------

15.9까지는 ``crawler.failure.url.status.codes`` 의 기본값이 ``404,403,410,401`` 이었으므로 HTTP 500을 반환한 페이지는 색인되지도, 장애 URL로 기록되지도 않았습니다. 15.10은 500부터 599까지의 모든 상태를 나타내는 ``5xx`` 를 추가했으므로 이러한 URL은 "시스템 정보" → "장애 URL"에 표시됩니다(:doc:`../admin/failureurl-guide` 과 :doc:`../config/crawler-advanced` 참조). 503은 크롤러가 재시도를 포기한 후에 기록됩니다.

15.9에서 이어받은 ``fess_config.properties`` 에는 이전 목록이 남아 있어, HTTP 500을 반환하는 페이지는 계속 기록되지 않습니다. 목록에 ``5xx`` 를 추가하거나 15.11의 파일과 비교한 다음 |Fess|\ 를 다시 시작하십시오. 직접 설정한 목록은 업그레이드로 바뀌지 않으므로, 이러한 페이지를 기록하려면 그 목록에도 ``5xx`` 를 추가하십시오. 15.9 이전 버전은 목록의 각 항목을 숫자로 읽기 때문에 ``5xx`` 를 읽지 못합니다. 롤백하기 전에 제거하십시오(:ref:`롤백 절차 <upgrade-1510-rollback-5xx>` 의 경고 참조).

15.10은 Tika 추출기가 zip 폭탄으로 의심하여 거부한 문서도 장애 URL로 기록하고 색인하지 않도록 했습니다. 15.11은 그렇지 않습니다. 기본 설정에서는 이러한 문서를 텍스트의 처음 1,000,000자로 색인하고(그 범위에 텍스트가 없으면 콘텐츠 없이 색인) 장애 URL로 기록하지 않으며 크롤러 로그에 경고를 출력합니다. ``crawler.ignore.zip.bomb.exception=false`` 또는 ``crawler.ignore.content.exception=false`` 인 경우에는 장애 URL로 기록되며 색인되지 않습니다. 추출한 텍스트가 ``crawler.document.tika.max.uncompression.size`` (10,000,000자)보다 길고 파일 바이트 크기의 ``crawler.document.tika.max.compression.ratio`` (2)배보다도 긴 문서를 zip 폭탄으로 의심합니다. 이 두 상한은 이제 ``crawler/extractor+tikaExtractor.xml`` 의 프로퍼티가 아니라 ``fess_config.properties`` 의 키입니다. :ref:`upgrade-1511-crawl-limits` 를 참조하십시오.

.. _upgrade-1510-robots-txt:

robots.txt의 Request-rate와 Visit-time
----------------------------------------

15.9까지는 robots.txt의 ``Request-rate`` 행과 ``Visit-time`` 행이 무시되었습니다. 15.11은 robots.txt 처리가 활성화되어 있을 때(``crawler.ignore.robots.txt`` 가 기본값인 ``false`` 일 때) 이를 준수합니다. ``Request-rate`` 를 선언한 사이트에는 이제 속도 조절이 적용됩니다. |Fess|\ 는 그 속도가 나타내는 간격(최대 60초)만큼 그 오리진의 다음 URL까지 대기하므로, 그 사이트의 크롤링에 시간이 더 걸릴 수 있습니다. ``Visit-time`` 을 선언한 사이트는 그 시간대(UTC) 안에서만 크롤링됩니다. 시간대 밖에서 큐에서 꺼낸 그 오리진의 URL은 건너뛰며, 같은 크롤링 중에 재시도하지 않고 장애 URL로도 기록하지 않습니다. 시간대 안에서 한 번도 실행되지 않는 크롤링 작업은 그 사이트의 문서를 갱신하지 않으며, 기본 "이전 문서 삭제" 설정(``day.for.cleanup``, 3일)에서는 그 문서에 마지막으로 도달한 크롤링으로부터 약 3일 뒤에 만료됩니다. 크롤링 작업은 시간대 안에서 실행되도록 스케줄하십시오. ``Request-rate`` 또는 ``Visit-time`` 만 비활성화하는 설정은 없으며, ``crawler.ignore.robots.txt=true`` 는 robots.txt 처리 전체를 비활성화합니다. 자세한 내용은 :doc:`../config/rate-limiting` 을 참조하십시오.

.. _upgrade-1510-removed-pages-robots:

삭제된 페이지와 robots 지시문
-----------------------------

- 다시 크롤링할 때 ``410 Gone`` 을 반환하는 페이지는 ``404`` 를 반환하는 페이지와 마찬가지로 색인에서 삭제됩니다. 15.9까지는 그 문서가 만료될 때까지("이전 문서 삭제") 색인에 남았고, URL은 장애 URL로 기록되었습니다.
- 최종 갱신 일시가 없는 문서(사이트가 ``Last-Modified`` 헤더를 보내지 않는 경우)는 다시 크롤링할 때 그 페이지가 ``404`` 나 ``410`` 을 반환하면 색인에서 삭제됩니다. 15.9까지는 이러한 문서가 만료될 때까지 검색되었습니다. HEAD 요청으로 판단할 수 없는 경우(예: 서버가 HEAD에 ``405`` 를 반환하는 경우)에도 이제 같은 처리가 적용됩니다.
- 문서를 삭제한 ``404`` 나 ``410`` 은 장애 URL로 기록되지 않습니다. 색인에 문서가 없는 URL의 ``404`` 나 ``410`` 은 계속 기록됩니다.

이 세 가지 변경은 "최종 갱신 일시 확인"이 활성화된 동안(기본값, :doc:`../admin/general-guide` 참조) HTTP/HTTPS URL에 적용됩니다.

- PDF나 Office 파일 등 HTML이 아닌 문서는 ``X-Robots-Tag`` 응답 헤더에 ``noindex`` 또는 ``none`` 이 있으면 색인되지 않습니다. 15.9까지는 HTML 페이지만 확인했습니다. 이전에 색인된 문서는 크롤링으로 삭제되지 않으므로 관리 화면의 "검색"에서 삭제하십시오.
- robots 메타 태그와 ``X-Robots-Tag`` 헤더는 지시문 단위로 읽습니다. 15.9까지는 값에서 ``none``, ``noindex``, ``nofollow`` 를 문자열로 찾았기 때문에, ``max-image-preview:none`` 이 있는 페이지는 색인되지 않고 링크도 따라가지 않았으며, ``googlebot: noindex`` 같은 다른 크롤러용 규칙이 |Fess| 에도 적용되었습니다. 이제 둘 다 무시됩니다.

``crawler.ignore.robots.tags=true`` 또는 크롤링 설정의 "설정 파라미터"에 지정한 ``config.ignore.robots.tags=true`` 는 HTML과 마찬가지로 두 가지 robots 변경을 모두 끕니다. 값을 읽는 방법은 :doc:`../config/crawler-basic` 을 참조하십시오.

.. _upgrade-1510-user-agent:

일반 화면이 저장한 사용자 에이전트
----------------------------------

크롤러의 기본 사용자 에이전트에는 |Fess|\ 의 버전이 포함됩니다(``Mozilla/5.0 (compatible; Fess/<version>; +http://fess.codelibs.org/bot.html)``). 15.8 또는 15.9에서 관리 화면의 "시스템" → "일반"을 저장했다면, "사용자 에이전트" 필드에 표시된 문자열이 ``crawling.user.agent`` 로 ``system.properties`` 에 저장되어 있으며, 저장된 값이 기본값보다 우선합니다. 따라서 업그레이드 후에도 크롤러는 15.11이 아니라 저장될 때의 버전을 계속 알립니다.

새 기본값을 사용하려면 ``system.properties`` (ZIP 버전은 ``app/WEB-INF/conf/`` , RPM/DEB 버전은 ``/etc/fess/`` )에서 ``crawling.user.agent`` 줄을 삭제하거나, 일반 화면의 "사용자 에이전트" 필드를 비우고 저장하십시오(빈 필드는 키를 삭제합니다). 필드를 비우지 않고 화면을 저장하면 이전 값이 다시 기록됩니다. 이는 ``system.properties`` 를 15.11로 이어받는 모든 경우(ZIP 버전, RPM/DEB 버전, 파일을 유지하고 있는 Docker 버전)에 해당합니다.

.. _upgrade-1510-link-schemes:

검색 결과 링크의 스킴
---------------------

15.11은 검색 결과 링크와 ``/go/`` 리다이렉트가 사용할 수 있는 스킴을 ``fess_config.properties`` 의 ``search.result.link.schemes`` 로 정합니다. 기본값은 15.9까지 번들된 검색 화면(``bootstrap`` 테마)이 고정 목록으로 허용하던 스킴과 같습니다.

::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

URL의 스킴이 목록에 없는 검색 결과는 링크가 되지 않습니다. "표시" 경로 매핑을 적용한 후의 URL 스킴이 목록에 없는 문서에 대해 ``/go/`` 는 ``404`` 를 반환합니다(``fess.log`` 에 경고가 출력됩니다). 15.9까지 ``/go/`` 는 "표시" 경로 매핑이 만든 독자적인 스킴(``hammerspoon://`` 등)으로도 리다이렉트했습니다. 그러한 스킴을 사용한다면 콜론 없이 ``search.result.link.schemes`` 에 추가하십시오. ``javascript``, ``data``, ``vbscript`` 는 추가하지 마십시오. 값이 비어 있으면 어떤 스킴도 허용하지 않습니다. 형식과 동작은 :ref:`search-result-link-schemes` 을 참조하십시오.

.. _upgrade-1510-session-index:

세션용 ``fess_config.session`` 인덱스
-------------------------------------

15.10은 HTTP 세션을 검색 엔진에 보관하여 여러 |Fess| 노드가 공유할 수 있게 하는 기능을 추가했습니다. 기본적으로 꺼져 있으며, 노드의 환경 변수 ``FESS_SESSION_STORE`` 가 ``opensearch`` 일 때만 켜집니다. 설정하지 않으면 모든 노드가 이전처럼 세션을 메모리에 보관합니다(:doc:`../config/session-store` 참조).

이 기능이 꺼져 있어도 |Fess| 는 시작할 때 ``fess_config.session`` 인덱스가 없으면 만듭니다. 15.11은 이 인덱스를 ``fess_config`` 별칭에 포함하지 않고 만들므로 별칭의 인덱스 수는 15.9와 같은 26개입니다. 15.10이 만든 인덱스는 별칭에 남아 있으며, 이 경우에는 27개입니다. 어느 경우든 이 인덱스는 백업 내보내기에서 제외되므로, 세션이 저장되어 있어도 ``fess_config.bulk`` 에는 세션 레코드가 포함되지 않습니다.

.. _upgrade-1510-passkey:

패스키용 ``fess_user.passkey`` 인덱스
-------------------------------------

15.10은 패스키(WebAuthn)를 사용한 로컬 사용자의 로그인을 추가합니다. 기본적으로 꺼져 있습니다. 설정은 :doc:`../config/security-passkey` 을 참조하십시오.

기능이 꺼져 있어도 |Fess| 는 시작할 때 새 인덱스 ``fess_user.passkey`` 를 만듭니다. 사용자의 삭제, 생성, 이름 변경과 관리 화면의 사용자 상세 페이지가 이 인덱스를 사용하기 때문입니다. |Fess| 에 인덱스 생성을 허용하지 않은 환경에서는 업그레이드 전에 ``fess_indices/fess_user.passkey.json`` 과 ``fess_indices/fess_user.passkey/passkey.json`` 으로 ``fess_user.passkey`` 를 직접 만드십시오(접두사는 ``index.user.index`` 이며 기본값은 ``fess_user`` ). 이 인덱스는 ``fess_user`` 별칭에 포함되지 않으므로 패스키는 ``fess_user.bulk`` 백업에 들어 있지 않습니다. 복원한 후에는 사용자가 패스키를 다시 등록합니다.

.. _upgrade-1510-libraries:

관리 화면과 테마의 라이브러리
-----------------------------

15.11의 관리 화면은 Bootstrap, AdminLTE, jQuery, Popper, moment.js, 날짜·시간 선택기, 폼 검증 라이브러리를 더 이상 포함하지 않습니다. 자체 ``css/admin/admin.css`` 와 ``js/admin/admin.js`` (순수 JavaScript), Font Awesome 7 Free를 사용하며, 운영체제의 다크 또는 라이트 설정을 따릅니다. 데이터와 설정은 바뀌지 않습니다. 제거된 라이브러리에 의존하는 관리 화면 페이지, 테마 조정, 스크립트를 추가했다면 수정하십시오. 관리 화면의 페이지에서는 ``$`` , ``jQuery`` , ``moment`` , ``.modal()`` , ``.tooltip()`` , ``.daterangepicker()`` , ``.timepicker()`` 가 정의되어 있지 않습니다. Bootstrap의 ``data-toggle`` (``modal`` , ``collapse`` , ``tab`` ), ``data-target`` , ``data-dismiss="modal"`` 은 계속 사용할 수 있습니다. 툴팁은 브라우저의 ``title`` 표시가 되며, ``admin.css`` 가 정의하지 않은 Bootstrap 클래스는 효과가 없습니다. "검색 로그" 화면의 기간은 브라우저의 날짜·시간 입력 2개로 지정합니다. 서버로 전송되는 값은 바뀌지 않습니다.

검색 테마는 Bootstrap, Popper, Font Awesome을 웹 애플리케이션의 루트에서 받지 않게 되었습니다. ``css/bootstrap.min.css`` , ``css/font-awesome.min.css`` , ``css/fonts/`` , ``js/bootstrap.min.js`` , ``js/popper.min.js`` 는 삭제되었으며 ``404`` 를 반환합니다. 번들 테마 ``standard`` 는 ``themes/standard/assets/vendor/`` 아래에 자체 사본(Bootstrap 5.3.9, Popper 2.11.8, Font Awesome Free 7.3.1)을 가지며, 아이콘을 표시하는 ``fess-themes`` 저장소의 테마도 마찬가지입니다. Font Awesome 7은 버전 5와 6의 아이콘 이름을 이어받고, ``v4-shims.min.css`` 를 읽어 들이면 예전의 ``-o`` 이름(``fa fa-star-o`` )도 표시합니다. 글꼴은 ``woff2`` 만 포함됩니다.

삭제된 파일을 계속 링크하는 테마는 스타일, 스크립트, 아이콘을 잃습니다. 15.9에서 직접 만들었거나 업로드한 테마를 업그레이드 절차에 따라 15.11로 복사한 경우도 마찬가지입니다( :doc:`../dev/theme-development` 참조).

- |Fess| 프로젝트가 공개하는 테마는 Font Awesome 7을 포함한 15.11용 빌드를 설치하십시오( ``bin/fess-setup install theme <name>`` , 또는 "시스템"→"테마"→"설치"에서 목록의 최신 버전).
- 직접 만든 테마는 라이브러리를 테마 안(예: ``assets/vendor/`` )에 복사하고 ``index.html`` 에서 ``{{themePath}}/assets/vendor/...`` 로 링크하십시오.

.. _upgrade-1510-suggest-candidates:

문서에서 생성되는 추천 후보
---------------------------

15.10은 일본어 문서의 인접한 명사의 연속(복합어. ``新型コロナ`` , ``健康診断`` 등)을 추천 후보에 추가하고, 의미 없는 조각(촉음과 장음 기호로만 이루어진 단어, 문자나 숫자를 포함하지 않는 단어, ``なかっ`` 같은 형용사의 활용형, 언어가 ``ja`` 이거나 설정되지 않은 문서의 1자 ASCII 영문자·숫자·히라가나·가타카나)을 더 이상 후보로 만들지 않습니다. 자세한 내용은 :doc:`../admin/suggest-guide` 를 참조하십시오.

업그레이드 시 필요한 작업은 없습니다. 15.9가 만든 추천 인덱스는 "Suggest Indexer" 작업이 다음에 실행될 때까지 그대로 사용됩니다(기본적으로 매일 12:00에 실행되며, [시스템 > 스케줄러]에서 지금 바로 시작할 수도 있습니다). 작업은 새 후보로 새 인덱스를 만들고 그 인덱스로 전환합니다. 제외 단어와 추가 단어는 이전과 마찬가지로 각 설정에서 새 인덱스에 등록되므로 그대로 유지됩니다. 추천 데이터를 삭제할 필요는 없습니다.

15.9와 같은 후보로 되돌리려면 ``FESS_JAVA_OPTS`` 에 다음 세 가지 옵션을 추가하고 |Fess| 를 재시작한 후 "Suggest Indexer" 작업을 실행하십시오.

::

    -Dfess.suggest.compound.enabled=false -Dfess.suggest.fragment.filter.enabled=false -Dfess.suggest.fragment.inflection.enabled=false

``fess.suggest.fragment.inflection.enabled`` 는 ``fess.suggest.fragment.filter.enabled`` 와 독립적이므로, 이 옵션도 지정하지 않으면 형용사의 활용형은 계속 제외됩니다. 이 옵션들은 검색 로그에서 후보를 추가하는 웹 애플리케이션과 "Suggest Indexer" 작업의 프로세스 모두에서 사용되며, |Fess| 는 웹 애플리케이션의 ``-Dfess.suggest.*`` 옵션을 작업 프로세스에도 전달합니다.

그 밖의 동작 변경
-----------------

- 관리 화면의 "검색"과 "크롤링 정보"의 "모두 삭제"에는 편집 역할(``admin-searchlist``, ``admin-crawlinginfo``)이 필요합니다. 15.9까지는 화면에 버튼이 표시되지 않을 뿐, 열람 역할(``-view`` 가 붙은 역할)만 가진 사용자의 요청도 받아들였습니다.
- 매핑 사전 항목은 변환 후 값(``output``)이 필수입니다. 15.9까지는 생략해도 관리 화면과 관리 API가 받아들이고 아무것도 저장하지 않았습니다.
- 검색에서 큰따옴표로 묶은 한 단어(``"less"`` 등)는 그 단어에만 일치합니다. 15.9까지는 ``query.boost.fuzzy.min.length`` (기본값 ``4``) 이상 길이의 단어에 퍼지 일치 조건이 추가되어 ``fess`` 를 포함한 문서도 ``"less"`` 에 일치했습니다. 따옴표가 없는 단어와 필드를 지정한 단어(``content:"less"`` 등)는 바뀌지 않습니다.
- 검색에서 ``fields.<name>`` 파라미터의 값(예: ``fields.label=a"b``)은 하나의 값으로 쿼리에 들어가며, 값 안의 ``\`` 와 ``"`` 는 |Fess| 가 이스케이프합니다. 클라이언트가 직접 따옴표를 이스케이프한 경우(``fields.label=a\"b``) 15.9까지는 쿼리 파서가 백슬래시를 제거하여 따옴표가 복원되었지만, 15.11에서는 백슬래시도 값의 문자로 유지되므로 이스케이프하지 않은 값을 그대로 보내십시오. ``x" OR label:"other`` 와 같은 값은 하나의 값으로 취급되며 조건을 추가할 수 없습니다. 검색 쿼리 ``q`` 에서 짝이 없는 ``"`` (예: ``5" pipe``)는 더 이상 오류 페이지로 끝나지 않고, 따옴표를 이스케이프하여 검색을 다시 시도합니다. ``ex_q`` 는 쿼리 구문이므로 이스케이프되지 않습니다.
- 로그인한 사용자는 요청에 포함된 ``userCode`` 파라미터나 쿠키가 아니라 세션으로 식별됩니다(즐겨찾기 API 등). 익명 요청은 종전대로 요청에 포함된 ``userCode`` 파라미터나 쿠키를 사용하지만, 로그인한 사용자의 코드는 무시되고 클라이언트에는 고유한 ID가 부여됩니다.
- ``suggest.popular.word.cache.expire`` 는 ``fess_config.properties`` 와 :doc:`../config/properties` 의 설명대로 초 단위로 읽습니다. 15.9까지는 값이 분 단위로 사용되어 기본값 ``60`` 에서 인기 검색어가 60분 동안 캐시되었지만, 15.11에서는 60초입니다. 이전처럼 오래 캐시하려면 초 단위로 더 큰 값(60분이면 ``3600``)을 설정하십시오. 캐시는 추천 작업이 실행될 때마다 비워지기도 합니다.
- 문서 ID로 문서를 가져올 때도 검색과 마찬가지로 가상 호스트 필터가 적용됩니다. 15.9까지는 ``/api/v2/cache/{docId}``, ``/go/`` 리다이렉트, 썸네일, 즐겨찾기 엔드포인트 등 문서 ID로 가져오는 처리에 역할 필터만 적용되어, 역할이 일치하면 다른 가상 호스트의 문서에도 응답했습니다. 15.11에서는 그러한 문서가 없는 것으로 처리됩니다. 검색과 마찬가지로, 요청에서 가상 호스트가 결정되면 가상 호스트 값이 없는 문서는 반환되지 않습니다. 가상 호스트가 결정되지 않는 요청(기본 호스트)에서는 동작이 달라지지 않습니다.
- 추천 작업은 더 이상 검색에서 숨겨지는 문서에서 단어를 가져오지 않습니다. ``role`` 값이 없는 문서와 거부 엔트리가 있는 문서(``role.search.denied.prefix`` (기본값 ``D``) 뒤에 사용자, 그룹, 역할의 접두사가 이어지는 값. 기본적으로 ``D1``, ``D2``, ``DR``)는 건너뜁니다. 15.9까지는 이러한 문서의 단어가 모든 사용자에게 제안되었습니다. 허용 엔트리와 거부 엔트리를 모두 가진 문서는, 추천 요청으로는 특정 사용자만 거부하는 조건을 표현할 수 없으므로 문서 전체를 건너뜁니다. 이미 이러한 문서에서 만들어진 추천 단어 엔트리는 오래된 추천 단어 데이터를 지우는 통상의 처리로 만료됩니다.
- 로그인 횟수 제한은 사용자 이름의 대소문자를 구분하지 않습니다. 15.9까지는 ``Admin`` 과 ``admin`` 이 서로 다른 사용자 이름으로 집계되어, 철자를 바꿔 가며 실패해도 같은 계정에 대한 실패 한도(5회)에 도달하지 않았습니다. 15.11은 로그인 폼(``/login/``)과 ``/api/v2/auth/login`` 모두에서 대소문자가 다른 철자를 같은 계정으로 집계합니다.
- 이전 비밀번호 없이 ``POST /login/changePassword`` 를 호출하면 15.9까지는 HTTP 500을 반환했습니다. 15.11은 검증 오류를 반환하며 비밀번호는 바뀌지 않습니다.
- 관리 화면 폼에 대한 POST에 ``crudMode`` 가 없으면(스크립트에서의 호출 등) 15.9는 HTTP 500을 반환했습니다(15.8 이전에서는 500이 되지 않습니다). 15.11은 검증 오류를 반환합니다.
- 플러그인 삭제는 플러그인 디렉터리 바로 아래의 파일만 대상으로 합니다. 이름이나 버전에 ``../`` 가 들어 있어도 디렉터리 밖의 파일은 삭제되지 않으며 ``fess.log`` 에 경고가 출력됩니다. 15.9까지는 이런 이름으로 디렉터리 밖의 파일을 삭제할 수 있었습니다. 삭제는 백그라운드에서 수행되므로 ``DELETE /api/admin/plugin`` 은 삭제 성공 여부와 관계없이 ``status`` 가 ``0`` 인 응답을 반환합니다. 결과는 ``fess.log`` 에서 확인하십시오.
- 로컬 사용자의 비밀번호가 변경되거나, 사용자의 역할 또는 그룹이 변경되거나, 사용자가 삭제되면 해당 사용자의 다른 로그인 세션은 다음 확인 시 종료됩니다(아래 참조). 15.9까지는 다른 세션이 열린 채로 남았고, 종료되는 것은 변경을 수행한 세션뿐이었습니다(``/api/v2`` 로 비밀번호를 변경한 경우에 한함). 역할이나 그룹의 변경과 사용자 삭제로는 어떤 세션도 종료되지 않았습니다. 사용자 본인이 변경한 경우와 관리자가 변경한 경우(사용자 관리 화면과 Admin API) 모두 대상입니다. 각 세션이 변경 여부를 ``password.changed.check.interval`` 초(기본값 ``60``, :doc:`security` 참조)에 한 번 이하로 사용자 인덱스에서 확인하므로, 다른 세션은 그 시간 이내에 종료됩니다. LDAP와 SSO 사용자는 대상이 아닙니다. 업그레이드 전에 시작된 세션(세션을 영속화하거나 복제하는 구성에서만 해당하며, 기본 구성에서는 재시작하면 세션이 남지 않습니다)은 해당 HTTP 세션이 만들어진 뒤에 비밀번호가 변경되면 종료됩니다. 업그레이드 전에 변경된 비밀번호에는 변경 시각이 기록되어 있지 않으므로 그 세션은 열린 채로 남습니다. 사용자 인덱스에는 시작 시 ``password_changed_at`` 필드가 추가되므로 재인덱싱은 필요하지 않습니다.
- LDAP 로그인은 입력한 사용자 이름의 앞뒤 공백을 제거한 후에 처리합니다. 15.9까지는 입력한 그대로의 이름(예: 앞에 공백이 있는 이름)이 세션의 사용자 ID, 감사 로그, 로그인 횟수 제한에 사용되어 같은 계정의 다른 표기로 취급되었습니다. 또한 ``ldap.max.username.length`` 에 의한 잘라내기는 15.9까지 바인드에만 적용되었고, 사용자 이름, 역할 검색, 권한 이름, 세션에는 잘라내기 전의 이름이 사용되었습니다. 15.11은 이 모두에 잘라낸 이름을 사용합니다(:doc:`../config/ldap-integration` 참조).
- UTF-8로 72바이트를 넘는 비밀번호는 설정하거나 변경할 때 거부됩니다(사용자 관리 화면, 로그인 폼의 강제 비밀번호 변경, ``/api/v2/auth/password`` , Admin API). ``password.max.length`` (기본값 ``100`` )가 허용하는 길이와 관계없이 적용됩니다. BCrypt는 앞의 72바이트만 읽으므로, 15.9까지는 그보다 긴 비밀번호도 받아들여진 뒤 앞의 72바이트만으로 검증되었습니다. 즉 뒷부분이 무엇이든 로그인할 수 있었습니다. ASCII가 아닌 문자는 한 글자가 여러 바이트를 차지합니다(일본어, 중국어, 한국어 문자 대부분은 3바이트). 거부 메시지는 "비밀번호는 72바이트 이하여야 합니다."(``errors.password_too_long`` )이며, ``/api/v2/auth/password`` 는 ``reason`` 으로 이 키를 ``max_bytes`` 와 함께 반환합니다. 기존 계정은 영향을 받지 않습니다. 로그인할 때는 길이를 확인하지 않으므로 업그레이드 전에 설정한 72바이트를 넘는 비밀번호도 계속 로그인할 수 있습니다. 다만 앞의 72바이트만으로 검증되므로 변경하십시오.
- 15.11의 ``audit.log`` 레코드는 15.9와 세 가지가 다릅니다(:doc:`security` 참조). ``ACCESS`` 레코드에 ``method`` (HTTP 메서드)와 ``id`` (``id`` 요청 파라미터. 있는 경우만)가 추가되었습니다. 새 액션 ``UPDATE_PASSWORD`` 는 비밀번호 변경을 조작한 사용자(``user``)와 비밀번호가 변경된 사용자(``target``)와 함께 기록합니다. 액세스 토큰 확인에서 거부된 Admin API 요청은 이제 ``ACCESS_DENIED`` 로 기록됩니다. ``audit.log`` 를 분석하는 프로그램이 있다면 이 변경에 대응하는지 확인하십시오.
- 다른 사이트에 있는 ``/logout/`` 링크는 더 이상 세션을 종료하지 않습니다. 그 링크를 따라간 브라우저는 요청 헤더 ``Sec-Fetch-Site`` ( ``cross-site`` , 같은 사이트의 다른 호스트 이름이면 ``same-site`` )로 이를 알리며, |Fess| 는 세션을 종료하지 않고 로그아웃 기록도 남기지 않은 채 로그인 페이지로의 리다이렉트를 반환합니다. 주소 직접 입력, 북마크, |Fess| 내부 링크, 검색 화면과 관리 화면의 로그아웃은 바뀌지 않습니다. 따라서 자사 포털 등에 둔 |Fess| 로그아웃 링크는 동작하지 않게 됩니다. 로그아웃은 |Fess| 화면에서 하십시오. 브라우저가 이 헤더를 보내는 것은 HTTPS 주소와 ``localhost`` 뿐이므로, 다른 호스트에서 HTTP로 제공하는 |Fess| 의 동작은 바뀌지 않습니다.
- 오래된 사용자 편집은 거부됩니다. 사용자 관리 화면의 편집 폼은 저장된 사용자의 버전을 가지고 있으며, ``PUT /api/admin/user/setting`` 본문의 ``version_no`` 도 마찬가지입니다. 사용자를 읽은 뒤에 변경된 경우(다른 관리자, 사용자 본인, 또는 사용자가 가지고 있던 역할이나 그룹의 삭제 등) 아무것도 쓰지 않으며, 화면에는 "다른 사용자가 사용자 정보를 변경했습니다. 다시 불러온 후 다시 시도하십시오."가 표시되고, Admin API는 ``status`` ``1`` 로 HTTP 400과 같은 메시지를 반환합니다. 15.9까지는 폼과 API의 어떤 ``version_no`` 든 변경 위에 그대로 저장되었습니다. 사용자 목록은 각 사용자의 실제 ``version_no`` 를 반환하므로, ``GET /api/admin/user/settings`` 나 ``GET /api/admin/user/setting/{id}`` 에서 읽은 값을 그대로 보낼 수 있습니다. 거부된 뒤에는 사용자를 다시 읽으십시오. |Fess| 자신이 사용자를 쓸 때도 버전이 바뀌므로(비밀번호 해시를 다시 만드는 로그인, 패스키 삭제 시 다른 세션을 종료하는 처리, 비밀번호 변경), 사용자를 읽은 뒤 그런 쓰기를 넘어 기다린 클라이언트도 거부됩니다( :doc:`../api/admin/api-admin-user` ).
- 같은 로컬 사용자의 같은 ``current_password`` 를 가진 ``POST /api/v2/auth/password`` 요청 두 개가 동시에 도착해도 더 이상 둘 다 성공하지 않습니다. 비밀번호는 저장된 것이 검증된 ``current_password`` 그대로인 동안에만 쓰이므로, 나중에 처리된 요청은 ``409`` ( ``conflict`` )를 반환하고 아무것도 변경하지 않습니다. 클라이언트는 현재 비밀번호를 확인하고 다시 시도해야 합니다. 15.9까지는 둘 다 ``200`` 을 반환했고 마지막 쓰기가 남았습니다( :doc:`../api/api-auth` ). 이것은 로컬 사용자에게만 해당합니다. 디렉터리(LDAP)로 로그인하는 사용자의 비밀번호는 디렉터리에서 변경되고, 현재 비밀번호는 로컬 해시와 비교되지 않으므로, 동시에 도착한 요청이 둘 다 성공할 수 있습니다.
- 비밀번호 해시 알고리즘이 컴포넌트가 되었습니다. 저장된 ``{id}hash`` 값의 ID와 ``app.password.algorithm`` 의 ID는 DI 컴포넌트 ``<id>PasswordEncoder`` 로 해석됩니다( |Fess| 가 ``bcryptPasswordEncoder`` 를 등록합니다). 따라서 플러그인이 자체 길이 제한을 가진 다른 알고리즘을 제공할 수 있습니다( :ref:`webapp-plugin-password-encoder` 참조). ``app.password.algorithm`` 이 ``bcrypt`` 인 동안에는 아무것도 바뀌지 않습니다. 컴포넌트가 없는 ID를 지정한 경우(예: 플러그인 jar를 삭제한 뒤), |Fess| 는 시작되고 다른 ID의 해시를 가진 사용자는 계속 로그인하지만, 그 ID의 해시를 가진 사용자는 로그인할 수 없고 비밀번호 설정은 ``app.password.algorithm`` 을 지목하는 오류로 실패합니다. ``index.user.initial_password`` 가 알고리즘이 받아들이는 길이(BCrypt는 72바이트)를 넘는 새 설치는 시작되지 않습니다. 사용자 인덱스를 만들기 전에 속성 이름을 지목하는 메시지와 함께 중단됩니다. ``admin`` 사용자가 이미 있는 설치에서는 경고만 기록합니다.
- 새 설정 ``authentication.local.username.policy`` (기본값 ``preserved`` )가 있습니다. |Fess| 는 15.9까지와 같이 로컬 사용자의 이름을 입력된 그대로 비교하므로 ``Alice`` 와 ``alice`` 는 두 명의 사용자입니다. ``mapped`` 로 하면, 사용자 관리 화면 또는 Admin API에서 로컬 사용자를 만들거나 이름을 바꿀 때, 문자 폭, 대소문자, 유니코드 합성의 차이를 무시했을 때 이름이 다른 사용자의 이름과 같아지거나 ``authentication.admin.users`` 항목의 다른 표기가 되면 거부됩니다. 로그인, 사용자 ID, 저장되는 이름, 권한, 색인된 문서는 바뀌지 않습니다. 자세한 내용과 제한은 :ref:`local-username-policy` 을 참조하십시오.
- 1 KB 이상의 스크립트, 스타일, SVG 파일은 기본적으로 gzip으로 압축되어 전송됩니다. 15.9는 아무것도 압축하지 않았습니다. 페이지와 JSON은 압축되지 않습니다. ``tomcat_config.properties`` 의 ``tomcat.compression`` (``on`` 또는 ``off``)과 ``tomcat.compression.mime`` (목록에 추가할 타입, 쉼표로 구분)으로 제어합니다. 15.9에서 이어받은 ``tomcat_config.properties`` 에는 두 키가 모두 없으므로 압축이 켜집니다. |Fess| 앞단의 리버스 프록시가 응답을 직접 압축하는 경우에는 ``tomcat.compression=off`` 로 설정하십시오.
- 번들된 ``standard`` 테마의 파일은 ``Cache-Control: no-cache`` 와 ``ETag`` 로 전송되며, 브라우저는 ``If-None-Match`` 로 다시 요청하고 파일이 바뀌지 않았으면 ``304`` 를 받습니다. 15.9까지는 ``max-age=86400`` 이 붙어 있어 갱신된 파일을 브라우저가 최대 24시간 동안 유지했습니다.
- 설정은 ``-D`` 옵션 대신 환경 변수로도 지정할 수 있습니다. ``fess_config.properties`` 의 키에는 ``FESS_CONFIG_<KEY>`` , ``system.properties`` 의 키에는 ``FESS_SYSTEM_<KEY>`` 를 사용합니다(키를 대문자로 하고 영문자와 숫자 이외의 문자는 모두 ``_`` 로 바꿉니다. ``search_engine.password`` 는 ``FESS_CONFIG_SEARCH_ENGINE_PASSWORD`` 입니다). 값이 있는 ``-D`` 옵션이 환경 변수보다 우선하고, 환경 변수가 ``fess_config.properties`` 보다 우선합니다. ``system.properties`` 에 이미 있는 키는 덮어쓰지 않습니다. 환경 변수는 ``-D`` 옵션과 달리 ``ps`` 나 ``docker top`` 에 표시되지 않으며, 시스템 정보에서는 값이 마스킹됩니다. 15.9.0에서는 일반 화면을 저장하면 기본값 그대로인 값까지 포함하여 일반의 설정이 ``system.properties`` 에 기록되었고, 거기에 저장된 키는 ``FESS_SYSTEM_<KEY>`` 보다 우선합니다. 따라서 업그레이드 후에는 15.9.0에서 일반 화면 저장으로 저장된 키에 대해 ``FESS_SYSTEM_*`` 환경 변수가 효과가 없으며, 그 줄을 ``system.properties`` 에서 삭제할 때까지 그대로입니다. 15.11은 일반 화면을 저장할 때 ``system.properties`` 에 아직 없는 키에 대해 ``-Dfess.system.<key>`` 또는 ``FESS_SYSTEM_<KEY>`` 에서 온 값 그대로인 필드는 기록하지 않습니다. 화면에서 값을 바꾸면 그 값이 저장되고 이후로는 그 값이 우선합니다.
- 비밀(비밀번호, API 키, 시크릿 키)을 ``-Dfess.config.<key>`` 또는 ``-Dfess.system.<key>`` 옵션으로 지정하면, 15.11은 시작할 때 해당 키와 대신 사용할 환경 변수를 알리는 경고를 ``fess.log`` 에 출력합니다. 값은 출력하지 않습니다.
- 환경 변수 ``FESS_SESSION_STORE=opensearch`` 는 HTTP 세션을 검색 엔진에 보관하여 여러 노드가 공유하게 합니다. 기본값은 꺼짐입니다(:ref:`세션용 fess_config.session 인덱스 <upgrade-1510-session-index>` 와 :doc:`../config/session-store` 참조).
- 그 밖의 관리 API 19개(예: ``webconfig``, ``fileconfig``, ``dataconfig``, ``role``, ``group``, ``labeltype``, ``pathmap``, ``scheduler``. ``tagtype``, ``general``, ``theme``, ``dict`` 는 제외)의 ``PUT /api/admin/<name>/setting`` 도 위의 사용자 API와 마찬가지로 오래된 ``version_no`` 를 HTTP 400과 ``status`` ``1`` 로 거부합니다. 15.9까지는 값을 비교하지 않았고 목록은 ``-1`` 을 반환했으므로, 상수 ``version_no`` 를 보내는 스크립트는 이제 실패합니다. ``GET /api/admin/<name>/setting/{id}`` 에서 읽은 값을 보내고, 거부된 후에는 설정을 다시 읽으십시오. 같은 설정에 대한 동시 업데이트도 거부됩니다. 같은 ``version_no`` 로 5개의 ``PUT`` 요청을 동시에 보내면 1개만 반영되고 나머지 4개는 HTTP 400과 ``status`` ``1`` 을 받습니다. 현재 ``version_no`` 로 업데이트를 다시 보내십시오.
- ``permissions`` 없이 ``POST /api/admin/webconfig/setting``, ``/api/admin/fileconfig/setting``, ``/api/admin/dataconfig/setting`` 을 호출하면 ``{role}guest`` 가 저장됩니다. 15.9까지는 권한이 저장되지 않았습니다. ``permissions`` 없는 ``PUT`` 은 저장된 값을 유지하며, 15.9에서는 필드가 비어 있게 되었습니다.
- 로그인 폼, 비밀번호 변경 폼, 사용자 관리 화면의 비밀번호 필드는 비밀번호 앞뒤의 공백을 더 이상 제거하지 않습니다. 15.9까지는 제거했으나 ``/api/v2/auth/login`` 과 Admin API는 제거하지 않았으므로, API로 설정한 앞뒤 공백이 있는 비밀번호로는 폼에서 로그인할 수 없었습니다. 이제 모든 입구에서 비밀번호를 입력된 그대로 받습니다. 15.9에서 비밀번호를 저장할 때 공백이 제거된 사용자는 공백 없이 입력해야 합니다.
- 컴파일되지 않는 정규 표현식은 저장할 때 거부됩니다. 대상은 웹 및 파일 크롤링 설정의 포함/제외 패턴, 라벨 유형의 경로, 경로 매핑의 정규 표현식입니다. 이전에 저장된 값은 그대로 남지만, 수정하기 전에는 변경 없이 다시 저장할 수 없습니다. 15.9에서는 잘못된 정규 표현식의 경로 매핑이 저장되어 있으면 모든 검색의 결과가 0건이 됩니다(``fess.log`` 에 ``PathMapping`` 의 ``PatternSyntaxException`` 이 표시됩니다). 15.11은 그러한 경로 매핑을 건너뜁니다. 검색은 결과를 반환하고 다른 경로 매핑은 그대로 적용되며, ``fess.log`` 에는 ``The regex of the path mapping "(" is not valid, so the mapping is skipped`` 와 같은 경고가 1회 기록됩니다. 그 경로 매핑을 수정하거나 삭제하십시오.
- 검색 화면의 라벨 메뉴, 관리 화면 폼의 라벨 선택지, 크롤링한 문서의 라벨 부여에 모든 라벨 유형이 사용됩니다. 15.9까지는 앞쪽 ``page.labeltype.max.fetch.size`` (1,000)개의 라벨 유형만 읽었으므로, 그 이후의 라벨 유형은 메뉴와 폼에 표시되지 않았고 그 라벨이 붙어야 할 문서에도 라벨이 붙지 않았습니다. 이제 이 설정은 관리 화면의 라벨 유형 목록의 페이지 크기에만 사용됩니다. 라벨 유형이 1,000개를 넘으면 ``/api/v2/ui/config`` 의 응답이 커집니다(라벨 유형 1개당 약 45바이트).
- 전각 문자로 쓴 권한 항목( ``（deny）{user}name`` 이나 ``(deny)｛user｝name`` 등 일본어 키보드로 입력한 것)은 관리 화면의 권한 필드와 Admin API에서 거부되며, ``(deny){user}name`` 처럼 반각으로 쓰도록 요청하는 메시지가 표시됩니다. 15.9까지는 아무와도 일치하지 않는 값으로 저장되거나 제거되었으므로, 문서를 숨기기 위한 deny가 효과가 없었습니다. 표식 뒤의 이름은 변경되지 않으므로, 일본어나 전각 문자로 된 역할 이름은 계속 사용할 수 있습니다.
- ``(allow)`` · ``(deny)`` 접두사나 이름이 시작되는 위치에 보이지 않는 문자(폭 없는 공백, 바이트 순서 표시, 제어 문자)가 있는 권한 항목( ``(deny)<U+200B>{user}name`` 등)은 그 문자를 삭제하도록 요청하는 메시지와 함께 거부됩니다. 이런 문자는 대개 텍스트를 붙여 넣을 때 함께 들어옵니다. 15.9까지는 아무와도 일치하지 않는 값으로 저장되거나 제거되었습니다. 이름의 중간이나 끝에 있는 이런 문자는 거부되지 않습니다. 줄바꿈 없는 공백(no-break space, U+00A0), 숫자 공백(figure space, U+2007), 좁은 줄바꿈 없는 공백(U+202F)은 공백으로 취급되며, 항목의 앞뒤에 있는 것은 제거됩니다(15.9까지는 붙은 채로 저장되어 그 항목은 아무와도 일치하지 않았습니다). ``(allow)`` · ``(deny)`` 접두사 바로 뒤나 이름의 시작에 이런 문자가 있는 항목( ``(deny)<U+00A0>{user}name`` 등)은 ASCII 공백과 마찬가지로 거부되며, 15.9가 이 형태로 저장한 값은 수정할 때까지 그대로 남습니다. Admin API로 크롤링 설정을 ``POST`` 할 때 ``permissions`` 가 이런 공백뿐이면, 빈 값과 마찬가지로 ``{role}guest`` 가 설정됩니다.
- 이미 로그인한 사용자가 ``/login/`` 을 열면 로그인했을 때와 같은 페이지로 리다이렉트됩니다. 관리자는 대시보드, 관리 역할을 가진 사용자는 그 역할로 열 수 있는 첫 관리 화면, 그 밖의 사용자는 검색 화면입니다. 로그인하지 않은 방문자에게는 이전과 같이 로그인 폼이 표시됩니다. 다른 계정으로 로그인하려면 먼저 로그아웃하십시오. 다른 사이트에 있는 ``/logout/`` 링크(위 참조)는 세션을 유지하므로 역시 이 페이지로 이동합니다.
- ``$2b$`` (Python의 bcrypt 등 많은 시스템)나 ``$2y$`` (PHP, ``htpasswd -B`` )로 시작하는 저장된 ``{bcrypt}`` 해시도 ``$2a$`` 와 같이 검증됩니다. 15.9까지는 이러한 사용자의 로그인이 항상 실패했습니다. 새 해시는 계속 ``$2a$`` 로 기록됩니다.
- 검색 엔진에 접속할 수 없는 동안 관리 화면은 ``503`` 을 반환하며(15.9까지는 500), 로그인 폼에는 오류 페이지 대신 검색 엔진을 사용할 수 없다는 안내가 표시됩니다. 검색 엔진을 사용할 수 없는 동안에는 ``/go/`` (검색 결과의 링크)도 ``503`` 을 반환합니다(15.9까지는 ``404``). 이러한 ``503`` 응답에는 ``Retry-After: 5`` 가 붙습니다. 검색 엔진과의 연결이 재설정(reset)된 경우에도 사용할 수 없는 것으로 처리되어 ``500`` 이 아니라 ``503`` 을 반환합니다.
- |Fess| 인덱스가 쓰기를 거부하는 동안(쓰기 차단이 걸려 있는 동안) ``GET /api/v2/health`` 의 ``engine.status`` 는 ``YELLOW`` 이며, 15.9까지는 ``GREEN`` 이었습니다. |Fess| 에 속하지 않는 인덱스의 쓰기 차단은 무시됩니다.
- 15.11의 SAML 플러그인(``fess-sso-saml``)은 java-saml 대신 saml4j를 사용합니다. 이전 라이브러리에는 있었지만 새 라이브러리가 사용하지 않는 ``saml.*`` 속성(``saml.security.digest_algorithm``, ``saml.sp.contact`` 등)은 무시되며, 이를 알리는 경고가 ``fess.log`` 에 한 번 출력됩니다. 15.11의 OpenID Connect 플러그인(``fess-sso-oidc``)은 기본적으로 PKCE(S256)를 사용합니다. 이를 거부하는 OpenID 공급자에는 ``system.properties`` 에 ``oic.pkce=false`` 를 설정하십시오(:doc:`../config/sso-oidc` 참조).
- ``entraid.use.ds=true`` (기본값)인 경우, 15.11의 Entra ID 플러그인(``fess-sso-entraid``)은 로그인한 사용자 이름의 로컬 부분(``name@domain`` 의 ``name``)을 테넌트의 멤버 계정(Microsoft Graph의 ``userType`` 이 ``Member``)인 경우에만 사용자 수준 권한으로 추가합니다. 15.9까지는 게스트 계정에도 추가했습니다. 게스트가 이 권한으로만 찾을 수 있던 문서는 더 이상 그 게스트의 검색 결과에 나타나지 않습니다. 사용자 이름 전체와 개체 ID는 계속 권한이 됩니다. 로그인 직후 Microsoft Graph가 응답하기 전까지는 멤버에게도 이 권한이 아직 없습니다. ``entraid.use.ds`` 설정과 관계없이, 응답을 받기 전에 멤버인지 여부의 조회가 실패하면 검색 화면에 그룹·역할 권한을 모두 불러오지 못했다는 메시지가 표시됩니다(:doc:`../config/sso-entraid` 참조).
- 15.11의 Entra ID 플러그인(``fess-sso-entraid``)은 Entra ID가 사용자의 토큰 갱신을 거부하면 다음 요청에서 로그인 세션을 종료합니다. 새로 고침 토큰이 해지되었거나, 계정이 비활성화되었거나, 비밀번호가 재설정되었거나, 로그인이 차단되었거나, 조건부 액세스나 로그인 빈도 정책 등 정책상의 이유로 Entra ID가 다시 로그인을 요구하는 경우입니다. 검색 화면, ``/api/v2``, 관리 화면 모두 마찬가지이며, 사용자는 Entra ID를 통해 다시 로그인합니다. 15.9까지는 로그인 시의 그룹을 가진 채로 세션이 계속되었습니다. 갱신은 액세스 토큰의 만료가 가까워졌을 때 시도됩니다. ``FESS_SESSION_STORE=opensearch`` 를 사용하는 경우, 로그인을 처리한 노드가 아닌 다른 노드에서 사용된 세션은 그 노드에서는 종료되지 않습니다(:doc:`../config/sso-entraid` 참조).
- 15.11의 OpenID Connect 플러그인(``fess-sso-oidc``)과 SAML 플러그인(``fess-sso-saml``)은 ``system.properties`` 에 없는 ``oic.*`` 키와 ``saml.*`` 키를 ``-Dfess.system.<key>`` 옵션과 환경 변수 ``FESS_SYSTEM_<KEY>`` 에서 읽습니다. 15.9까지 플러그인은 이들 키 대부분에 대해 그러한 값을 무시했습니다. 업그레이드하기 전에 서버의 JVM 옵션과 환경 변수에 사용할 의도가 없는 ``oic.*`` , ``saml.*`` 값이 없는지 확인하십시오. 특히 ``oic.pkce`` , ``oic.jwks.uri`` , ``saml.idp.x509cert*`` , ``saml.security.*`` 에 주의하십시오. 어떤 ``saml.*`` 키도 아닌 옵션이 있으면 이제 모든 SAML 로그인이 실패하며, ``-Dfess.system.oic.token.server.url=`` 처럼 값이 빈 옵션은 환경 변수가 설정되어 있지 않으면 기본값을 빈 값으로 바꿉니다. ``system.properties`` 에 저장된 값은 계속 우선합니다. 자세한 내용은 :doc:`../config/sso-oidc` 과 :doc:`../config/sso-saml` 을 참조하십시오.
- 15.11의 SPNEGO 플러그인(``fess-sso-spnego``)은 ``system.properties`` 에 없는 ``spnego.*`` 키를 ``-Dfess.system.<key>`` 옵션과 환경 변수 ``FESS_SYSTEM_<KEY>`` 에서도 읽습니다. 15.9까지 플러그인은 이러한 값을 무시했습니다. 업그레이드하기 전에 서버의 JVM 옵션과 환경 변수에 의도하지 않은 ``spnego.*`` 값(특히 ``spnego.allow.localhost`` 와 ``spnego.allow.unsecure.basic`` )이 없는지 확인하십시오. ``system.properties`` 에 저장된 값이 계속 우선합니다. 자세한 내용은 :doc:`../config/sso-spnego` 을 참조하십시오.
- 15.11의 SPNEGO 플러그인(``fess-sso-spnego``)에서는 Basic 인증 로그인에 서버 주체의 서비스 티켓도 필요합니다. Active Directory에서는 서버 주체의 계정에 서비스 프린시펄 이름이 필요하며, 다른 영역의 사용자는 서버의 영역에 도달하는 신뢰 관계가 필요합니다. 이 이유로 거부된 로그인은 비밀번호가 틀린 경우와 마찬가지로 401을 반환하며, 이유는 ``logs/server_0.log`` (ZIP 버전)에 ``Basic Auth refused: ...`` 로 기록됩니다. 자세한 내용은 :doc:`../config/sso-spnego` 을 참조하십시오.
- 관리 API 호출은 더 이상 HTTP 세션을 만들지 않습니다. 유효하거나 유효하지 않은 액세스 토큰을 붙인 호출(HTTP 401로 거부되는 호출 포함)에서는 ``JSESSIONID`` 쿠키가 설정되지 않습니다. 15.9까지는 이러한 호출마다 세션이 만들어졌습니다. ``/api/v2/auth/login`` 을 통한 로그인은 이전과 같이 세션을 만듭니다.
- 요청에 ``Accept-Language`` 헤더가 없으면, 서버의 기본 로케일이 다른 언어이더라도 API 거부 메시지는 영어입니다. 오류 코드는 바뀌지 않습니다. 15.9까지는 메시지가 서버의 기본 로케일을 따랐습니다. 다른 언어의 메시지를 받으려면 ``Accept-Language`` 를 보내십시오.
- ``Accept-Language`` 가 ``zh-Hans`` 인 요청은 간체 중국어를, ``Accept-Language`` 가 ``zh-Hant`` , ``zh-HK`` , ``zh-MO`` 인 요청은 번체 중국어를 받습니다. 15.9까지는 영어로 대체되었습니다.
- ISO-8859-1을 선언한 HTML 페이지는 ``windows-1252`` 로 디코딩되므로, 0x80-0x9F 범위의 문자(둥근 따옴표, 유로 기호 등)가 제거되지 않고 색인됩니다. 업그레이드 전에 크롤링한 문서는 다시 크롤링할 때까지 이전 텍스트를 유지합니다.
- 웹 인증과 파일 인증 화면은 저장된 비밀번호를 표시하지 않습니다. 비밀번호 필드는 비어 있으며, 비어 있는 채로 저장하면 저장된 비밀번호가 유지됩니다. ``webauth`` ·``fileauth`` 관리 API의 ``PUT`` 은 저장된 비밀번호를 복호화할 수 없는 경우 비밀번호가 없으면 HTTP 400으로 거부됩니다.
- 사용자 관리 화면의 사용자 폼에 있는 역할 선택지에는 모든 역할이 표시됩니다. 15.9까지는 처음 1,000개의 역할만 표시되었습니다.
- 액세스 토큰의 관리 화면은 토큰 값 대신 고정 길이의 마스크를 표시합니다. 값은 읽지 말고 페이지에서 복사하십시오.
- |Fess| 를 종료하면 이제 실행 중인 작업의 프로세스(크롤러, Suggest Indexer, 썸네일 생성기, 청크 벡터 인덱서, Python 작업)도 중지됩니다. 15.9까지는 중지되지 않아, 예를 들어 |Fess| 프로세스에 ``SIGTERM`` 을 보낸 뒤에도 실행 중인 크롤러가 크롤링을 계속했습니다. 이렇게 중단된 작업은 완료되지 않으므로 다시 실행하십시오. 프로세스를 계속 실행하려면 ``fess_config.properties`` 에서 ``job.stop.processes.on.shutdown=false`` 를 설정하십시오. 다만 DEB/RPM 패키지의 systemd 유닛이나 컨테이너 중지처럼 |Fess| 를 중지하는 쪽이 그 프로세스도 종료하는 경우에는 이 설정으로도 계속 실행할 수 없습니다.

.. _upgrade-1510-experimental:

Experimental(실험적) 기능
---------------------------

15.10부터 일부 기능을 Experimental로 표시합니다( :doc:`../config/experimental-features` 참조). 대상은 패스키(WebAuthn) 로그인, OpenSearch 세션 저장소, 유사 문서 API, 사용자 태그, 검색 엔진 측에서의 Rank Fusion, 시맨틱 검색, 콘텐츠 청킹, AI 검색 모드입니다.

사용자 태그, 검색 엔진 측에서의 Rank Fusion, 시맨틱 검색, 콘텐츠 청킹, AI 검색 모드는 이전 버전부터 제공해 온 기능이지만, Experimental 지정 자체로 동작이나 설정이 바뀌지는 않습니다. 활성화한 Experimental 기능은 시작할 때 ``fess.log`` 에 경고를 출력합니다.

15.11부터 검색 엔진 측에서의 Rank Fusion은 Experimental이 아니며, 시맨틱 검색의 설정도 바뀌었습니다( :ref:`upgrade-1511-rank-fusion-mode` 참조).

.. _upgrade-1510-new-api:

15.10에서 추가된 API
--------------------

15.10은 다음 API를 추가했습니다. OpenAPI 변경은 추가뿐이므로 기존 클라이언트는 변경 없이 동작합니다.

- ``GET /api/v2/documents/{docId}/similar``: 내용이 같은 문서를 나열합니다(:doc:`../api/api-similar`). 호출은 ``api.search.similar.rate.limit.per.minute`` (기본값 ``30``)로 제한됩니다. ``api.search.similar=true`` 를 설정한 경우에 사용할 수 있습니다(기본값은 비활성). 활성화 여부는 ``GET /api/v2/ui/config`` 의 ``features.similar_documents`` 로 확인할 수 있습니다.
- ``GET /api/v2/ui/config`` 의 ``theme_settings``: 관리 화면 "시스템" → "일반"의 "테마 설정" 내용입니다(:doc:`../api/api-uiconfig`).
- ``GET /api/admin/crawlinginfo/progress``: 실행 중인 크롤링 설정별 진행 상황입니다(:doc:`../api/admin/api-admin-crawlinginfo`).
- ``/api/admin/failureurl`` 의 ``mime_type``, ``http_status_code``, ``content_length``: 실패한 URL의 응답 정보입니다(:doc:`../api/admin/api-admin-failureurl`).
- ``/api/v2/auth/passkey``: 패스키(WebAuthn)로 로그인하고 패스키를 등록, 나열, 삭제합니다. 기본적으로 꺼져 있으며, 꺼져 있는 동안 모든 엔드포인트가 ``404`` 를 반환합니다(:doc:`../config/security-passkey`).
- ``GET /api/v2/ui/config`` 의 ``result_link_schemes`` 와 ``features.passkey_enabled``: 검색 결과가 링크할 수 있는 스킴과 패스키 사용 가능 여부입니다(:doc:`../api/api-uiconfig`).

.. _upgrade-1510-implicit-fuzzy:

암묵적 퍼지 검색이 분석된 단어에 적용됨
---------------------------------------

``~`` 를 붙이지 않은 일반 검색어에는 ``query.boost.fuzzy.min.length`` (기본값 ``4``) 이상 길이이면 작은 가중치의 암묵적 퍼지 일치 조건이 추가됩니다(:doc:`../user/search-fuzzy` 의 참고 사항 참조). 15.9까지는 이 조건에 입력한 문자열이 그대로 사용되어, 분석된 형태(소문자화 등)로 저장된 인덱스의 단어와 비교되었습니다. 그래서 대문자를 포함한 단어나 어간 처리된 단어는 실제보다 멀리 떨어진 단어로 계산되어 퍼지 일치가 거의 성립하지 않았습니다.

15.11은 입력한 문자열을 검색용 애널라이저로 분석한 뒤 비교합니다. 15.9까지는 일치하지 않던 철자 차이도 일치합니다. 한편 주문 번호, 모델 번호, 티켓 ID와 같이 숫자를 포함한 검색어(예: ``ZQFZ15``, ``zqfz15``)에는 암묵적 퍼지 일치 조건이 더 이상 추가되지 않습니다. 숫자를 포함한 단어는 대개 식별자이며, 퍼지 일치를 적용하면 철자가 비슷한 다른 식별자(``ZQFZ14`` 등)에도 일치하기 때문입니다. 15.9에서는 소문자와 숫자만으로 입력한 식별자(``zqfz15`` 등)가 비슷한 식별자에 일치했지만 15.11에서는 자기 자신에만 일치합니다. 숫자 없이 문자로만 이루어진 식별자(예: ``ABCD`` 에 대한 ``ABCE``)는 여전히 철자가 비슷한 식별자에 일치할 수 있습니다. 검색어 자체를 포함한 문서가 보통 더 위에 표시되지만, 비슷한 식별자만 포함한 문서도 결과에 추가됩니다.

문자로만 이루어진 식별자에서 이를 피하려면 다음 중 하나를 수행합니다.

- 단어를 큰따옴표로 묶습니다(``"ABCD"``). 큰따옴표로 묶은 한 단어는 구문으로 취급되어 그 단어에만 일치합니다(위의 "그 밖의 동작 변경" 참조).
- 모든 검색에서 암묵적 퍼지 일치 조건을 없애려면 ``fess_config.properties`` 에 ``query.boost.fuzzy.min.length=-1`` 을 설정하고 |Fess| 를 재시작합니다.

숫자를 포함한 검색어에도 암묵적 퍼지 일치 조건을 추가하려면(식별자가 다시 철자가 비슷한 식별자에 일치합니다) ``query.boost.fuzzy.digit.enabled`` 를 ``true`` (기본값 ``false``)로 설정합니다. 이 경우 위의 방법이 이러한 식별자에도 필요합니다.

한자, 히라가나, 가타카나, 한글을 포함한 검색어에는 기본적으로 암묵적 퍼지 일치 조건이 추가되지 않습니다. 기본 제공되는 ``standard_analyzer`` 가 이러한 검색어를 2글자씩 분할하며, ``AUTO`` 퍼지에서는 2글자에 편집을 허용하지 않기 때문입니다. 15.9의 조건도 이러한 검색어의 오타에는 일치하지 않았으므로 검색 결과는 보통 달라지지 않습니다. ``title`` 과 ``content`` 에 2글자씩 분할하지 않는 애널라이저(예: 형태소 분석기)를 사용한다면, ``query.boost.fuzzy.cjk.enabled`` 를 ``true`` (기본값 ``false``)로 설정하여 이러한 검색어에도 조건을 적용할 수 있습니다.

.. _upgrade-1510-tika:

Apache Tika 4와 ``tika.xml``
----------------------------

15.9.0은 Apache Tika 3.3.2를, 15.11은 Apache Tika 4.3.0을 사용합니다.
Tika 4에는 XML 설정 파일이 없으므로 |Fess| 15.11은 Tika 파서를 코드에서 구성하며 ``tika.xml``\ 을 읽지 않습니다.
15.11의 ZIP 버전, RPM/DEB 버전, Docker 이미지에는 이 파일이 포함되어 있지 않습니다.

``tika.xml``\ 에 작성한 ``parser-exclude`` 등의 설정은 더 이상 적용되지 않으며, 그곳에서 제외했던 파서도 다시 동작합니다.
이전 버전의 ``tika.xml``\ 이 설정 디렉터리에 남아 있으면 |Fess|\ 는 이 파일을 무시하고 시작할 때 ``fess.log``\ 에 경고를 출력합니다. 업그레이드 후에도 파일이 남아 있으면 삭제하십시오.

- ZIP 버전: 15.9 이전의 ZIP 버전에서는 ``app/WEB-INF/classes/tika.xml``\ 에 있습니다. 15.11의 시작 시 경고는 ``app/WEB-INF/classes``\ 와 ``app/WEB-INF/conf``\ 를 모두 확인합니다. 파일은 직접 삭제하십시오
- RPM/DEB 버전: 파일은 ``/etc/fess/tika.xml`` 이며, 편집하지 않았다면 업그레이드가 삭제합니다. 편집했다면 업그레이드가 사용자의 사본을 ``/etc/fess/tika.xml.rpmsave`` (RPM) 또는 ``/etc/fess/tika.xml.dpkg-bak`` (DEB)으로 남깁니다. |Fess|\ 는 이 사본을 읽지 않으며 경고도 출력하지 않습니다. 더 이상 필요 없으면 삭제하십시오. 이전 패키지로 롤백하면 이전 ``tika.xml`` 이 다시 설치됩니다.

.. _upgrade-1510-tika-metadata:

메타데이터 이름
---------------

Tika 4에서 많은 메타데이터 이름이 변경되었습니다. 예를 들면 다음과 같습니다: ``pdf:charsPerPage`` → ``pdf:chars-per-page``, ``access_permission:*`` → ``access-permission:*``, ``Message:*`` → ``message:*``.
Tika의 ``LegacyKeyMigrationFilter`` 가 인식하는 이름은 |Fess|\ 가 Tika 3의 이름으로 되돌리므로, 해당 이름을 사용하는 ``crawler.metadata.name.mapping`` 항목은 그대로 동작합니다.
이 필터가 변환하지 않는 이름은 Tika 4의 이름 그대로 전달됩니다. 예를 들어 Excel 파일의 ``protected`` 이름은 이제 ``msoffice:excel:protected-worksheet`` 입니다. ``crawler.metadata.name.mapping``\ 에서 이러한 이름을 사용하고 있다면 Tika 4의 이름으로 변경하십시오.

Tika 4에서 새로 추가된 메타데이터는 다른 메타데이터와 똑같이 처리되어, 이름이 ``crawler.metadata.content.excludes``\ 와 일치하지 않는 한 콘텐츠에 추가됩니다.

예외는 Tika가 내부 관리용으로 사용하는 이름, 즉 ``tk:``, ``X-TIKA:``, ``zip:`` 중 하나로 시작하는 이름입니다(Tika 3의 ``X-TIKA:Parsed-By``\ 는 이제 ``tk:parsed-by``\ 입니다). |Fess|\ 는 이러한 이름을 문서에 전달하기 전에 제거합니다. 이 이름들은 Tika 3의 이름으로 복원되지 않으며, ``crawler.metadata.content.excludes``\ 에 지정되어 있는지와 관계없이 콘텐츠에도 추가되지 않습니다. ``crawler.metadata.name.mapping``\ 에서 ``X-TIKA:*`` 또는 ``tk:*`` 이름을 매핑하고 있거나 스크립트에서 사용하고 있다면 더 이상 해당 값을 얻을 수 없습니다.

이미지의 메타데이터와 콘텐츠
----------------------------

15.9까지는 이미지 파일(PNG, JPEG, TIFF, GIF, BMP 등)의 메타데이터가 모두 콘텐츠에 추가되었기 때문에, 이미지의 콘텐츠는 픽셀, 컬러 프로파일, 카메라 설정에 관한 값의 나열이었습니다.
15.11에서는 MIME 타입이 ``image/*``\ 인 문서의 콘텐츠에 이름이 ``crawler.metadata.content.image.includes``\ 와 일치하는 메타데이터만 추가합니다. 기본적으로는 EXIF, XMP, IPTC의 제목, 설명, 작성자, 키워드, 코멘트, 저작권, 지명과 Windows 탐색기 속성, PNG의 텍스트 청크가 대상입니다.
나머지 메타데이터도 추출은 되므로 ``crawler.metadata.name.mapping``\ 이나 스크립트에서 사용할 수 있습니다. 이 목록과 일치하는 이름에도 ``crawler.metadata.content.excludes``\ 가 적용됩니다.

업그레이드 전에 인덱싱한 이미지의 콘텐츠는 그 이미지를 다시 크롤링할 때까지 바뀌지 않습니다. "최종 갱신 일시 확인"( :doc:`../admin/general-guide` )이 활성화되어 있으면(기본값) 다시 크롤링해도 변경되지 않은 이미지는 건너뛰므로 콘텐츠는 그대로입니다. 갱신하려면 "최종 갱신 일시 확인"을 한 번만 비활성화하고 크롤링하거나, 해당 문서를 색인에서 삭제한 후 다시 크롤링하십시오.

크롤링 설정의 Tesseract 및 PDF 프로퍼티 파일
--------------------------------------------

크롤링 설정에서 ``config.tika.tesseract.config`` 또는 ``config.tika.pdf.config``\ 를 지정한 경우, Tika 4에서 일부 프로퍼티의 이름이 바뀌거나 삭제되었으므로 프로퍼티 파일을 확인하십시오.
적용할 수 없는 키마다 |Fess|\ 는 ``fess-crawler.log``\ 에 경고를 출력하고 해당 키를 무시합니다.

- Tesseract 파일: ``timeoutSeconds`` → ``timeoutMillis``. |Fess|\ 는 ``timeoutSeconds`` 키를 ``timeoutMillis`` 키로 변환하지만(값을 1000배), 앞으로는 ``timeoutMillis`` 키에 밀리초 단위로 작성하십시오. ``crawler.document.ocr.timeout`` 값은 계속 초 단위입니다.
- PDF 파일: ``ocrStrategy``, ``ocrDPI``, ``ocrImageType``, ``ocrImageFormatName``, ``ocrImageQuality``, ``ocrRenderingStrategy``, ``accessChecker``, ``renderer`` 등의 프로퍼티가 Tika 4의 ``PDFParserConfig``\ 에서 삭제되었습니다. |Fess|\ 는 이러한 키를 무시하고 ``fess-crawler.log``\ 에 경고를 출력합니다. 이때 PDF의 OCR은 Tika 4의 기본 동작(자동)을 따릅니다. 즉 ``tesseract``\ 를 사용할 수 있고 |Fess|\ 에서 OCR이 활성화되어 있으면 텍스트가 적은 페이지에 대해 OCR이 실행됩니다.
- ``tesseract``\ 의 위치는 더 이상 ``tika.xml``\ 에서 설정할 수 없으며, Tesseract 파일의 ``tesseractPath``, ``tessdataPath``, ``imageMagickPath`` 키도 효과가 없습니다. ``tesseract`` 명령(ImageMagick을 사용하는 경우에는 ImageMagick도)은 크롤러 프로세스의 ``PATH``\ 에서 찾을 수 있어야 합니다.

문자 인코딩 감지
----------------

Tika 4가 텍스트 파일에 대해 보고하는 문자 인코딩 이름은 15.9와 다를 수 있습니다. 예를 들어 Shift_JIS는 ``windows-31j``\ 로, ISO-8859-1은 ``windows-1252``\ 로, EUC-JP는 ``x-eucJP-Open``\ 으로 보고됩니다.

``Content-Length`` 가 콘텐츠에 추가되지 않는다
----------------------------------------------

15.8.0과 15.9.0은 문서의 콘텐츠에 ``Content-Length`` 메타데이터의 값을 추가했습니다. 일반 텍스트 파일에서는 그 값이 ``0`` 이었기 때문에 인덱스에 저장된 콘텐츠의 끝에 공백과 ``0`` 이 붙었습니다.
15.11은 ``crawler.metadata.content.excludes`` 에 포함되어 있는지와 관계없이 ``Content-Length`` 를 콘텐츠에 추가하지 않습니다. 값 자체는 계속 추출되므로 ``crawler.metadata.name.mapping`` 과 스크립트에서 사용할 수 있습니다.
업그레이드 전에 인덱싱한 문서의 콘텐츠는 그 문서를 다시 크롤링할 때까지 바뀌지 않습니다. 이미지의 경우와 마찬가지로(위의 "이미지의 메타데이터와 콘텐츠" 참조) 다시 크롤링해도 변경되지 않은 문서는 건너뛰므로, "최종 갱신 일시 확인"을 한 번만 비활성화하고 크롤링하거나 문서를 삭제한 후 다시 크롤링하십시오.

로그인 폼의 횟수 제한
---------------------

15.9에서는 ``theme.api.login.rate.limit.*`` 의 횟수 제한이 ``/api/v2/auth/login`` 에만 적용되었고, 로그인 페이지(``/login/``)의 로그인 폼에는 적용되지 않았습니다.
15.11에서는 로그인 폼도 같은 제한과 같은 카운터를 사용합니다. 같은 IP 주소에서 실패한 로그인이 분당 10회에 이르거나 같은 IP 주소에서 같은 사용자 이름의 비밀번호가 5회 거부되면, ``theme.api.login.lockout.seconds``\ (기본값 900초) 동안 그 IP 주소 또는 그 IP 주소와 사용자 이름의 조합에서의 로그인이 거부됩니다.
횟수를 셀 때 사용자 이름은 대소문자를 구분하지 않으므로, 같은 IP 주소에서의 ``alice`` 와 ``Alice`` 는 하나의 횟수로 계산됩니다. 인증과 로그에 사용되는 사용자 이름은 입력된 그대로입니다.
거부되는 동안에는 올바른 비밀번호로도 로그인할 수 없으며, 화면에는 비밀번호가 틀렸을 때와 같은 메시지가 표시됩니다. 로그인에 성공하면 그 시도가 사용한 횟수는 되돌아갑니다.
비밀번호를 잘못 보낼 수 있는 스크립트나 많은 사용자가 하나의 IP 주소를 공유하는 환경에서는 이 제한을 고려하십시오.

리버스 프록시가 ``X-Forwarded-For`` 를 별도의 헤더 행으로 추가하는 경우(예: HAProxy의 ``option forwardfor``), 15.11은 모든 행을 읽어 오른쪽부터 신뢰하는 프록시가 아닌 첫 번째 주소를 클라이언트 IP로 사용합니다(:doc:`../config/rate-limiting` 참조). 15.9까지는 클라이언트가 보낸 첫 번째 행만 읽었기 때문에 클라이언트가 횟수 제한에 사용되는 주소를 고를 수 있었습니다.

크롤링 설정의 권한 필드에 쓰는 (deny)
---------------------------------------

크롤링 설정이나 비슷한 설정의 권한 필드에 ``(deny) {user}name`` 처럼 ``(deny)`` 뒤에 공백을 넣어 쓰면, 15.9에서는 거부로 저장되지 않고 공백이 포함된 문자열이 그대로 저장되었습니다. 또한 그 설정을 편집 화면에서 열어 업데이트하면 허용(``{user}name``)으로 바뀌었습니다.
15.11에서는 이런 항목을 변환해서 저장하지 않습니다. 관리 화면과 관리 API는 ``(deny)`` 또는 ``(allow)`` 뒤, 또는 ``{user}``, ``{group}``, ``{role}`` 앞에 공백이 있는 권한 항목을 거부하고 권한 필드에 오류를 표시합니다. 공백 없이 ``(deny){user}name`` 또는 ``(allow){user}name`` 형태로 쓰십시오. ``{user}``, ``{group}``, ``{role}`` 중 어느 것도 없는 ``(deny)`` 행은 저장되지 않습니다.

15.9 이전에 저장한 설정은 자동으로 고쳐지지 않으며, 관리 화면에는 저장된 그대로 앞에 공백이 붙은 형태로 표시됩니다. 그대로 저장하면 위의 오류로 거부됩니다. ``(deny)`` 를 사용하는 크롤링 설정의 권한 필드를 확인하고, 해당하는 행을 ``(deny){user}name`` (또는 ``(allow){user}name``) 형태로 다시 입력해 저장한 다음 다시 크롤링하십시오.

감사 로그의 제어 문자
---------------------

LTSV 형식에서는 필드 값에 포함된 모든 제어 문자와 유니코드 줄 구분자(NEL, LS, PS)가 공백으로 바뀝니다(탭은 밑줄). 입력된 사용자 이름으로 두 번째 레코드를 시작할 수 없습니다. 15.9가 바꾸던 것은 CR과 LF뿐이었습니다.

ACL에서 읽는 파일의 역할
------------------------

ACL이 있는 파일 시스템(예: NTFS)의 로컬 파일(``file:`` URL)을 크롤링하고 ``file.role.from.file`` 이 기본값 ``true`` 인 경우, 15.9는 파일의 모든 ACL 엔트리를 엔트리의 종류와 권한에 상관없이 그 문서를 읽을 수 있는 역할로 만들었습니다. 그 때문에 읽기가 거부된 사용자나 쓰기만 허용된 사용자도 인덱싱된 문서의 열람자가 되었습니다.

15.11은 각 엔트리의 종류와 권한을 확인합니다.

- 데이터 읽기(``READ_DATA``)를 포함하는 ALLOW 엔트리는 종전처럼 해당 사용자나 그룹에 역할을 부여합니다.
- ``READ_DATA`` 를 포함하는 DENY 엔트리는 거부 역할, 즉 역할 앞에 ``role.search.denied.prefix`` (기본값 ``D``)를 붙인 역할을 부여합니다. SMB 크롤링이 사용하는 접두사와 같습니다. 검색에서는 해당 사용자나 그룹에게 문서가 표시되지 않습니다.
- AUDIT와 ALARM 엔트리, 그리고 ``READ_DATA`` 를 포함하지 않는 엔트리는 무시됩니다.

POSIX 권한을 사용하는 파일 시스템에서 15.10까지는 파일의 소유자와 그룹에게 읽기 권한이 있는지와 관계없이 역할을 부여했습니다. 15.11은 소유자 읽기 권한이 있을 때만 소유자에게, 그룹 읽기 권한이 있을 때만 그룹에게 역할을 부여합니다. 기타 사용자(others)의 권한은 이전과 같이 역할이 되지 않습니다.

문서는 다시 크롤링될 때까지 인덱싱될 때의 역할을 유지합니다. 이미 있는 문서에 새 규칙을 적용하려면 파일 크롤링을 다시 실행하십시오. 역할이 바뀌는 파일은 차분 크롤링에서도 다시 가져오므로 "최종 갱신 일시 확인"은 활성화한 상태로 두어도 됩니다.

LDAP의 역할 OU와 중첩 그룹
--------------------------

|Fess| 가 LDAP / Active Directory 사용자의 권한을 확인할 때(:doc:`../config/ldap-integration` 참조), 그룹 엔트리의 DN에 따라 그 엔트리가 역할(권한 접두사 ``role.search.role.prefix``, 기본값 ``R``)인지 그룹(``role.search.group.prefix``, 기본값 ``2``)인지가 결정됩니다. 15.9까지는 DN의 어느 위치에든 ``ou=role`` 이라는 텍스트가 있으면 역할로 취급했으므로, ``OU=Roles-Requests`` 나 ``OU=RoleOwners`` 아래의 엔트리도 역할이었습니다.

15.11은 DN을 해석하여, ``ou`` 구성 요소 중 하나가 정확히 ``Role`` 또는 ``Roles`` 인 경우(대소문자 구분 없음)에만 엔트리를 역할로 취급합니다. 그 밖의 엔트리는 모두 그룹이며, DN을 해석할 수 없는 엔트리도 그룹입니다.

따라서 ``OU=Roles-Requests`` 와 같은 OU 아래의 엔트리는 역할이 아니라 그룹의 권한 이름(``Rname`` 이 아니라 ``2name``)을 갖게 되고, 이전 이름이 권한에 들어 있는 문서는 이들 그룹의 사용자에게 더 이상 일치하지 않습니다. 이러한 OU에 의존하고 있었다면, 엔트리를 ``OU=Role`` 또는 ``OU=Roles`` 로 옮기거나, 이전 이름을 사용하는 권한 설정을 갱신한 뒤 다시 크롤링(또는 재인덱싱)하십시오.

``ldap.group.filter`` 를 설정한 경우(기본값은 비어 있음), |Fess| 는 이 필터로 사용자의 그룹을 포함하는 그룹(중첩 그룹)을 검색합니다. 15.9까지는 사용자 그룹의 DN을 이스케이프하지 않고 이 필터에 넣었습니다. ``CN=Sales\, EMEA,...`` 의 쉼표처럼 이스케이프된 문자가 있는 DN은 일치하지 않아 그러한 그룹의 중첩 그룹이 오류 없이 누락되었고, LDAP 필터에서 특별한 의미를 갖는 문자가 포함된 DN은 필터를 바꿔 버렸습니다. 15.11은 DN을 이스케이프합니다(RFC 4515). 이러한 그룹의 중첩 그룹도 이제 검색되며, 해당 사용자는 그 그룹의 권한도 갖게 됩니다.

cipher를 설정하지 않았을 때의 요청 역할
---------------------------------------

``fess.xml`` 의 ``roleQueryHelper`` 컴포넌트에 ``parameterKey``, ``headerKey``, ``cookieKey`` 를 설정하면 |Fess| 는 요청의 파라미터, 헤더, 쿠키에서 사용자의 역할을 읽을 수 있습니다. 값은 ``encryptedParameterValue``, ``encryptedHeaderValue``, ``encryptedCookieValue`` 를 ``false`` 로 하지 않는 한 암호화되어 있다고 간주합니다(세 가지 모두 기본값은 ``true``).

15.9까지는 암호화되어 있어야 하는 값도 ``cipher`` 가 설정되어 있지 않으면 평문으로 읽었으므로, 어떤 클라이언트든 역할 목록을 보낼 수 있었습니다. 15.11은 그러한 값을 무시하고, 시작 후 한 번만 ``fess.log`` 에 경고를 출력합니다. 플래그가 ``false`` 인 값은 종전처럼 그대로 읽으며, ``cipher`` 가 설정되어 있으면 종전처럼 복호화합니다.

``roleQueryHelper`` 에 키를 설정했는데 ``cipher`` 를 설정하지 않았다면, ``cipher`` 를 설정하고 암호화한 값을 보내거나, 암호화하지 않고 보내는 값의 플래그를 ``false`` 로 하십시오. 기본 제공 ``fess.xml`` 에서는 이 설정들이 주석 처리되어 있으므로 기본 구성은 영향을 받지 않습니다.

플러그인 개발자를 위한 변경 사항
--------------------------------

다음 변경 사항은 ``fess-crawler``\ 의 클래스를 사용하는 플러그인에 영향을 줍니다. 이러한 플러그인은 15.11용으로 다시 빌드하십시오(:ref:`upgrade-plugin-versions` 참조).

- ``ExtractData`` 는 더 이상 Tika의 인터페이스(``TikaCoreProperties``, ``HttpHeaders`` 등)를 구현하지 않습니다. 문자열 상수 ``CONTENT_TYPE`` 과 ``CONTENT_ENCODING`` 은 ``ExtractData`` 가 직접 선언합니다. ``RESOURCE_NAME_KEY`` 는 이전과 같이 ``"resourceName"`` 입니다.
- ``TikaExtractor.setTikaConfig`` 와 ``fess.xml`` 의 ``tikaConfig`` 컴포넌트가 삭제되었습니다.
- 로그 레벨이 ``debug`` 일 때 ``CrawlJob`` 은 크롤러에 ``-Dorg.apache.tika.service.error.warn=true`` 를 전달하지 않습니다. Tika 4가 이 값을 읽지 않기 때문입니다.

15.11의 ``WEB-INF/lib`` 에는 15.9에 포함되어 있던 다음 라이브러리도 더 이상 들어 있지 않습니다. 이 라이브러리들은 Tika 3의 모듈이 가져오던 것이며, 15.11이 사용하는 Tika 4의 모듈은 이에 의존하지 않습니다. 15.11의 WAR에 있는 어떤 클래스도 이 라이브러리를 참조하지 않습니다.

- 더 이상 들어 있지 않은 라이브러리는 JAXB(``jakarta.xml.bind-api``, ``jaxb-core``, ``jaxb-runtime``, ``txw2``, ``istack-commons-runtime``)와 ``jempbox``, ``xmpbox``, ``juniversalchardet`` 입니다. ``jakarta.activation-api`` 와 ``angus-activation`` 은 그대로 포함됩니다.
- 플러그인이 이 라이브러리의 클래스를 사용한다면 라이브러리를 플러그인의 JAR에 포함시키십시오(예: Maven Shade Plugin 사용). 플러그인은 WAR가 제공하는 클래스에는 의존할 수 있지만 다른 플러그인의 클래스에는 의존할 수 없으며, 15.11의 WAR는 더 이상 이 클래스를 제공하지 않습니다. ``WEB-INF/lib`` 의 클래스가 ``WEB-INF/plugin`` 의 클래스보다 먼저 해석되므로, WAR에 없는 라이브러리를 포함해도 중복되지 않습니다.
- 플러그인이 영향을 받는지는 필요한 클래스가 15.11의 ``WEB-INF/lib`` JAR에 있는지로 확인할 수 있습니다. 제거된 클래스를 사용하는 처리는 실행 시 예를 들어 ``NoClassDefFoundError`` 로 실패하며, 이 클래스를 사용하지 않는 처리는 영향을 받지 않습니다.

``PasswordHashHelper`` 를 확장하는 플러그인이나 커스터마이즈는 변경해야 합니다. public 상수 ``BCRYPT_PREFIX`` 와 ``BCRYPT_MAX_PASSWORD_BYTES`` , protected 멤버 ``getEncoders`` , ``ID_BCRYPT`` , ``parseBcryptCost`` , ``resolveBcryptCost`` , ``getDummyBcryptHash`` 를 삭제했습니다. BCrypt 고유의 처리는 ``BcryptPasswordEncoder`` ( ``MAX_PASSWORD_BYTES`` 를 가집니다)로 옮겨졌고, 내부 ``PasswordEncoder`` 인터페이스는 public 인터페이스 ``org.codelibs.fess.crypto.password.PasswordEncoder`` 가 되었습니다( :ref:`webapp-plugin-password-encoder` 참조).

15.9용으로 빌드된 플러그인
--------------------------

15.9.0용으로 빌드된 플러그인은 다시 빌드하지 않아도 15.10의 war에서 설치, 시작, 크롤링이 가능한 것을 확인했습니다. 다만 이는 확인한 결과일 뿐 호환성을 보장하는 것은 아니며, ``fess-crawler`` 의 클래스를 사용하는 플러그인은 "플러그인 개발자를 위한 변경 사항"에 설명한 대로 다시 빌드해야 합니다.

그래도 플러그인은 15.11 버전으로 교체하십시오(:ref:`upgrade-plugin-versions` 참조). ``bin/fess-setup check`` 는 15.9.0 플러그인의 jar를 "다른 릴리스용으로 빌드됨"으로 FAIL 보고하고 ``upgrade plugins`` 를 안내합니다.

특히 ``fess-storage-s3`` 와 ``fess-storage-gcs`` 의 15.9.0 jar를 남겨 두지 마십시오. 15.9.0의 이 플러그인들은 스토리지 목록 조회에 실패해도 오류를 반환하지 않습니다. 그래서 스토리지에 접속할 수 없거나, 인증이 올바르지 않거나, 버킷이 존재하지 않는 경우에도 관리 API의 ``/api/admin/storage/list`` 는 성공을 나타내는 빈 목록 ``{"items":[],"status":0}`` 을 반환합니다. 15.11의 플러그인은 실패를 예외로 던지고, 15.11은 이를 오류 응답으로 바꿉니다. 오래된 jar가 남아 있으면 15.11의 이 개선은 적용되지 않습니다.

15.8에서 15.11로 업그레이드
===========================

15.8에서 업그레이드하는 경우 다음 변경 사항은 하위 호환되지 않습니다. 15.7 이전에서 업그레이드하는
경우에도 이 변경 사항이 모두 적용됩니다. "내장 OpenSearch 폐지"부터 "기존 문서 인덱스에 새 필드와
가나 정규화 반영"까지의 각 절(내장 OpenSearch, 스크립트 엔진, S3와 SSO 플러그인, Index Exporter
작업 등)과 이 페이지 끝의 "기능별 마이그레이션 작업"을 모두 읽으십시오.

내장 OpenSearch 폐지
--------------------

15.8까지는 ``SEARCH_ENGINE_HTTP_URL`` 을 설정하지 않고 ``bin/fess`` 를 실행하면 |Fess| 가 자체
JVM 안에서 OpenSearch 노드를 시작했습니다. 15.11에서는 이 구성이 없어지고 검색 엔진은 항상 별도의
서버가 됩니다.

``bin/fess.in.sh`` 는 기본적으로 ``SEARCH_ENGINE_HTTP_URL=http://localhost:9200`` 을 설정합니다.
접속할 OpenSearch가 없으면 |Fess| 는 시작되지 않습니다. ``bin/fess-setup install opensearch``
로 설치할 수 있습니다(Linux와 Windows만 지원. macOS용 OpenSearch 공식 배포판은 없으므로
Homebrew 또는 Docker를 사용하십시오).

또한 ``FESS_DICTIONARY_PATH`` 를 해당 OpenSearch의 ``opensearch.yml`` 에 있는 ``configsync.config_path``
와 일치시켜야 합니다. 설정되지 않았거나 일치하지 않으면 |Fess| 는 인덱스를 생성할 수 없습니다. 15.11의
``bin/fess.in.sh`` (Windows에서는 ``bin\fess.in.bat`` )는 |Fess| 디렉터리의 ``opensearch/`` 에
``bin/fess-setup install opensearch`` 로 설치한 OpenSearch가 하나만 있을 때 이를 자동으로 설정합니다.
그 밖의 OpenSearch를 사용하는 경우에는 :doc:`install-linux` 또는 :doc:`install-windows` 에 따라
설정하십시오.

다음도 함께 폐지되었습니다.

- ``es/`` 디렉터리( ``es/modules`` , ``es/plugins`` , ``es/data`` )
- ``-Dfess.es.dir`` 와 ``SEARCH_ENGINE_HOME``
- ``bin/module.xml`` 과 ``bin/plugin.xml``
- 이전 ``elasticsearch.*`` 설정 키에 대한 대체 처리

또한 OpenSearch 3 이전 버전에 접속한 경우 15.8까지는 오류 로그를 남기고 계속 실행했지만 15.11에서는
시작에 실패합니다. 해당 버전에는 전체 문서를 순회하는 처리가 사용하는 ``_shard_doc``
정렬이 구현되어 있지 않아, HTTP를 통해서는 실패하지 않고 응답이 돌아오지 않기 때문입니다.

.. warning::

   내장 OpenSearch로 운영한 경우 인덱스 데이터는 이어받을 수 없습니다. 외부 OpenSearch 서버를
   새로 구축하고 관리 화면의 "백업"에서 설정을 옮긴 뒤 다시 크롤링하십시오. 백업에 포함되는
   것은 크롤링 설정, 사용자, 로그이며 **크롤링한 문서는 포함되지 않습니다**.

.. note::

   15.8의 백업을 새 15.11 서버에 복원할 때 알아 둘 점이 두 가지 있습니다.

   - 작업은 서버에 있는 것보다 새로운 경우에만 복원됩니다. 따라서 15.8에서 편집하지 않은 기본 제공 작업은
     15.11의 JavaScript 버전을 그대로 유지합니다. 15.8에서 편집하거나 만든 작업은 저장된 스크립트 엔진
     (기본 제공 작업이면 ``groovy``)으로 복원되며, ``fess-script-groovy`` 플러그인이 없으면
     ``groovy is not found`` 로 실패합니다. 플러그인을 설치하거나 해당 작업을 JavaScript로 전환하십시오.
     둘 다 :ref:`upgrade-159-script-engine` 에 설명되어 있습니다.
   - 웹 인증, 크롤링 설정, 데이터 스토어 설정의 파라미터에 저장된 비밀번호와 시크릿은
     ``app.cipher.key`` 로 암호화되어 있습니다. 새 서버의 ``fess_config.properties`` 에 이전
     설치의 값을 설정하십시오( :ref:`upgrade-159-carried-over-config` 참조). 그렇지 않으면
     복호화할 수 없습니다.

Playwright 크롤러를 플러그인으로 이동
-------------------------------------

Playwright 크롤러와 그것이 사용하는 Node.js 실행 파일은 더 이상 배포물에 포함되지
않습니다. ``fess-15.8.0.zip`` (457.1 MiB)에서는 Node.js 실행 파일을 담은 Playwright 드라이버
번들이 204.3 MiB를 차지했습니다.

크롤링 설정의 설정 파라미터에서 ``client.crawlerClients=playwright:http://.*`` 와 같이
Playwright 클라이언트를 지정한 경우에는 플러그인과 Node.js를 모두 설치하십시오.
플러그인은 관리 화면의 "시스템 > 플러그인" 페이지에서도 설치할 수 있습니다.
``bin/fess.in.sh`` 가 Node.js 설치 위치를 찾아 ``PLAYWRIGHT_NODEJS_PATH`` 를 설정합니다.

::

    $ bin/fess-setup install plugin fess-crawler-playwright
    $ bin/fess-setup install nodejs

플러그인이 없어도 이러한 설정은 크롤링되지만 일반 HTTP 클라이언트가 사용되므로, JavaScript로
생성되는 텍스트는 인덱싱되지 않습니다. 크롤링 작업은 정상적으로 종료되며 장애 URL도 기록되지
않습니다. 크롤링할 때마다 ``fess-crawler.log`` 에는 크롤링 설정마다 1건씩, 플러그인 이름과 위의
두 명령을 알려 주는 경고가 기록됩니다.

Playwright로 HTML 페이지의 썸네일을 생성하는 ``fess-thumbnail-playwright`` 플러그인도 Node.js
에서 동작합니다. 이 플러그인을 사용하는 경우에도 ``bin/fess-setup install nodejs`` 로 Node.js를
설치하십시오. 설치한 Node.js는 두 플러그인이 함께 사용합니다.

Playwright 크롤러도 ``fess-thumbnail-playwright`` 플러그인도 사용하지 않는 경우에는 대응이 필요
없습니다.

Google Cloud Storage를 플러그인으로 이동
-----------------------------------------

Google Cloud Storage의 SDK는 더 이상 배포물에 포함되지 않으며, ``gcs://`` 크롤링과
``gcs`` 스토리지 타입은 ``fess-storage-gcs`` 플러그인에서 제공됩니다. 관리 화면의
"시스템 > 플러그인" 페이지 또는 아래 명령으로 설치하십시오.

::

    $ bin/fess-setup install plugin fess-storage-gcs

``crawler.file.protocols`` 의 기본값에서도 ``gcs`` 가 빠져 ``file,smb,smb1,ftp`` 가
되었습니다. 플러그인을 설치하면 다시 추가됩니다. 설치 전에는 경로가 ``gcs:`` 로 시작하는
파일 크롤링 설정에 대해 경고가 기록될 뿐이며 아무것도 가져오지 않습니다. 업그레이드한
기존 설치는 자체 ``crawler.file.protocols`` 를 그대로 유지하므로 경로는 계속 허용되지만
처리할 크롤러 클라이언트가 없고, 새로 설치한 경우에는 ``gcs:`` 가 설정된 프로토콜이
아니므로 관리 화면이 경로 저장을 거부하고 이전에 저장된 경로는 로컬 파일 경로로
처리됩니다. 스토리지 화면도 경고를 기록하고 설치해야 하는 플러그인 이름이 포함된 오류를
표시합니다. 이전에는 빈 파일 목록만 표시했습니다.

Google Cloud Storage를 사용하지 않는 경우에는 대응이 필요 없습니다. Amazon S3와
S3 호환 스토리지도 같은 방식으로 플러그인으로 이동했습니다. 다음 절을 참조하십시오.

Amazon S3를 플러그인으로 이동
------------------------------

AWS SDK는 더 이상 배포물에 포함되지 않으며, ``s3://`` 크롤링과 ``s3`` 및 ``s3_compat``
스토리지 타입은 ``fess-storage-s3`` 플러그인에서 제공됩니다. 관리 화면의
"시스템 > 플러그인" 페이지 또는 아래 명령으로 설치하십시오.

::

    $ bin/fess-setup install plugin fess-storage-s3

``crawler.file.protocols`` 의 기본값에서도 ``s3`` 가 빠져 ``file,smb,smb1,ftp`` 가
되었습니다. 플러그인을 설치하면 다시 추가됩니다. ``storage.type`` 의 기본값은 여전히
``auto`` 이며 엔드포인트가 설정되지 않으면 S3로 해석되므로, ``s3`` 를 직접 지정하지
않았더라도 플러그인을 설치할 때까지 관리 화면의 스토리지는 동작하지 않습니다.
``storage.*`` 설정값은 ``WEB-INF/conf/system.properties`` 에 있으므로 그대로 남고, 기존
``crawler.file.protocols`` 도 업그레이드로 교체되지 않습니다.

Amazon S3와 S3 호환 스토리지를 사용하지 않는 경우에는 대응이 필요 없습니다.

SSO 인증을 플러그인으로 이동
----------------------------

네 가지 SSO 인증은 모두 더 이상 배포물에 포함되지 않으며, ``sso.type`` 의 값별로 전용
플러그인에서 제공됩니다. 플러그인에는 필요한 인증 라이브러리도 포함됩니다. 대응하는
플러그인은 ``saml`` 에는 ``fess-sso-saml``, ``spnego`` 에는 ``fess-sso-spnego``,
``entraid`` (이전 이름 ``aad`` 포함)에는 ``fess-sso-entraid``, ``oic`` 에는
``fess-sso-oidc`` 입니다. 마지막 조합에 유의하십시오. 플러그인 이름은 ``fess-sso-oidc``
이지만 ``sso.type`` 의 값은 그대로 ``oic`` 이며, 둘이 달라지는 곳은 이 한 곳뿐입니다.
사용하는 것을 관리 화면의 "시스템 > 플러그인" 페이지 또는 아래 명령으로 설치하십시오.

::

    $ bin/fess-setup install plugin fess-sso-saml

``sso.type`` 과 ``saml.*``, ``spnego.*``, ``entraid.*``, ``aad.*``, ``oic.*`` 각 키는
``WEB-INF/conf/system.properties`` 에 있으므로 설정값은 그대로 남습니다. 관리 화면
"시스템"→"일반"도 네 가지 모두를 선택 항목으로 표시하고 설정란도 그대로 남습니다.
플러그인에서 JSP를 제공할 수 없기 때문이며, 이 화면은 플러그인이 없다는 것을 알리지
않습니다.

플러그인을 설치하기 전에는 ``/sso/`` 요청이 SSO 로그인 실패를 알리는 로그인 페이지로
리다이렉트되며 SSO로 로그인할 수 없습니다. 15.11에서는 찾은 컴포넌트 이름과 제공하는
플러그인 이름이 포함된 경고가 ``fess.log`` 에 기록됩니다. 15.8까지는 어느 로그 레벨에서도
아무것도 출력되지 않았습니다.

``oic`` 플러그인은 15.8의 인증 기능보다 검증이 엄격합니다. ``oic.token.server.url`` 은
HTTPS여야 하며(``http`` 는 ``localhost``, ``127.x.x.x``, ``::1`` 에서만 사용할 수 있습니다),
ID Token의 ``aud`` 와 ``exp`` 클레임을 검증합니다. 새 키 ``oic.issuer`` 를 설정한 경우에는
``iss`` 도 검증합니다. 자세한 내용은 :doc:`../config/sso-oidc` 을 참조하십시오.

15.8에서는 ``oic.token.server.url`` 에 호스트 제한 없이 ``http`` URL을 지정할 수 있었습니다. 15.11에서는 Docker Compose의 서비스 이름(``http://keycloak:8080/...`` 등)이나 사내 호스트 이름에 대한 ``http`` 는 같은 머신을 가리키더라도 거부됩니다. 거부되면 로그인에 실패하고 ``fess.log`` 에 ``Failed to process the OpenID Connect callback: oic.token.server.url must be https`` 로 시작하는 경고가 출력됩니다. 업데이트하기 전에 토큰 엔드포인트를 HTTPS URL로 변경하십시오.

``oic.issuer`` 에 OP의 Discovery 문서에 있는 ``issuer`` 값을 설정하는 것도 권장합니다. 설정하지 않으면 ``iss`` 는 검증되지 않으며, 시작 후 첫 로그인 때 경고가 출력됩니다. ``oic.issuer`` 를 설정해도 HTTPS 규칙은 완화되지 않습니다.

15.11에서는 ID Token의 ``nonce`` 도 검증합니다. 인증 요청마다 ``nonce`` 를 전송하며, ID Token에 같은 값의 ``nonce`` 클레임이 없으면 로그인을 거부합니다. OpenID Connect Core는 OP가 ``nonce`` 를 그대로 반환하도록 요구하지만, 반환하지 않는 OP로는 로그인할 수 없게 되며 이 검증을 끄는 설정은 없습니다. 업데이트하기 전에 사용 중인 OP가 ``nonce`` 클레임을 반환하는지 확인하십시오. 또한 플러그인을 업데이트하기 전에 시작한 로그인은 한 번 실패하므로 다시 로그인하십시오.

SSO를 사용하지 않는 경우, 즉 ``sso.type`` 이 ``none`` 이거나 설정되지 않은 경우에는
대응이 필요 없습니다.

.. _upgrade-159-script-engine:

내장 스크립트 엔진이 Groovy에서 JavaScript로 변경
-------------------------------------------------

15.8까지는 내장 스크립트 엔진이 Groovy였고 ``job.default.script`` 의 기본값도 ``groovy`` 였습니다.
15.11에서는 내장 엔진이 JavaScript이며 기본값은 ``javascript`` 입니다. Groovy는 더 이상 기본으로
내장되지 않고 ``fess-script-groovy`` 플러그인이 제공합니다. ``scriptType`` 에 ``groovy`` 를
지정하려면 이 플러그인을 설치해야 합니다.

업그레이드는 각 설정에 저장된 스크립트 엔진을 바꾸지 않으며, 15.9 이전에 저장되어 엔진이 기록되지
않은 설정은 ``groovy`` 로 취급됩니다. 플러그인이 없으면 다음이 동작하지 않게 됩니다.

- ``groovy`` 로 저장된 스케줄 작업.
  **15.8이 직접 등록한 작업도 여기에 해당합니다.** Default Crawler, Suggest Indexer,
  Config Reloader, Log Aggregator, Doc Purger 등 기본 제공 작업은 모두 ``groovy`` 로 저장되어
  있으며, 15.11은 시작할 때 아직 존재하지 않는 기본 제공 작업만 추가하므로 이 작업들은 바뀌지
  않습니다. 각 작업은 스케줄에 따라 실행될 때마다 실패하고, Default Crawler에 의한 크롤링도
  이루어지지 않습니다. 기본 제공 작업 대부분은 "로깅"이 꺼져 있어 실패가 작업 로그에는 남지
  않고 ``fess.log`` 에 ``Failed to execute job`` 경고로만 기록됩니다.
- "설정 파라미터"에 필드 스크립트( ``field.script.<필드 이름>`` )를 작성한 웹 크롤링 설정과
  파일 크롤링 설정. 해당 설정의 문서는 모두 ``ScriptEngineException`` 으로 실패하여 장애 URL로
  기록되지만, 크롤링 작업 자체는 정상적으로 종료됩니다.
- "스크립트"를 설정한 데이터 스토어 설정. 파라미터 이름 자체가 아닌 값은 평가할 수 없습니다.
  :doc:`../config/datastore/ds-overview` 를 참조하십시오.
- 문서 부스트 규칙. 해당 규칙은 아무것도 부스트하지 않습니다.
- "치환"이 ``groovy:`` 로 시작하는 경로 매핑. 해당 매핑은 적용되지 않으며 URL은 바뀌지
  않습니다.

처음 시작한 후 ``fess.log`` 에서
``Settings use the script engine groovy, which is not registered`` 로 시작하는 경고를
확인하십시오. |Fess| 는 시작할 때 위의 설정을 한 번 확인하고, 어느 플러그인도 제공하지 않는
엔진을 사용하는 설정의 수를 종류별로 출력합니다. 15.8에서 이어받은 ``fess_config.properties``
에 ``job.default.script=groovy`` 가 남아 있으면 그것도 표시되며, 이 경우 업그레이드 후에 만든
작업도 Groovy를 사용합니다( :ref:`upgrade-159-carried-over-config` 참조). 다음 중 하나로
대응하십시오.

- 플러그인을 설치하고 |Fess| 를 재시작합니다. 저장된 Groovy 스크립트는 그대로 동작하며 경고도
  더 이상 기록되지 않습니다. 플러그인은 관리 화면 "시스템"→"플러그인"에서도 설치할 수
  있습니다.

  ::

      $ bin/fess-setup install plugin fess-script-groovy

- 각 설정을 JavaScript로 전환합니다. Groovy만 허용하는 구문을 먼저 다시 작성한 뒤
  JavaScript를 선택합니다.

  - 스케줄 작업: 관리 화면 "시스템"→"스케줄러"에서 "실행 방법"을 ``javascript`` 로
    바꿉니다. 기본 제공 작업의 스크립트는 다음 두 가지를 제외하면 그대로 유효한 JavaScript
    입니다. Thumbnail Purger는 Groovy의 ``long`` 리터럴 ``1000L`` 을 사용하는데 JavaScript
    에서는 구문 오류가 됩니다( ``1000`` 으로 작성합니다). Index Exporter에는
    :ref:`upgrade-159-index-exporter` 의 변경이 필요합니다. JavaScript의 배열 리터럴은 Java의
    ``String[]`` 로 자동 변환되므로 Groovy 형식의 ``as String[]`` 은 필요하지 않습니다.

    ::

        return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

  - 웹 크롤링 설정과 파일 크롤링 설정: "설정 파라미터"에 ``config.script.type=javascript``
    를 추가합니다.
  - 데이터 스토어 설정: "파라미터"에 ``script_type=javascript`` 를 추가합니다.
  - 문서 부스트 규칙: "스크립트 종류"를 ``javascript`` 로 바꿉니다.
  - 경로 매핑: "치환"을 ``groovy:`` 대신 ``javascript:`` 로 시작합니다.
  - ``job.default.script``: 15.8에서 이어받은 ``fess_config.properties`` 에서 ``javascript``
    로 설정합니다.

``crawler.default.script`` 삭제
-------------------------------

``crawler.default.script`` 는 ``fess_config.properties`` 에서 삭제되었습니다. 설정에 남겨 두어도
효과가 없으므로 제거하십시오.

크롤링 프로토콜 ``storage`` 삭제
--------------------------------

``crawler.file.protocols`` 에서 ``storage`` 는 더 이상 사용할 수 없으며, 기본 제공 값은
``file,smb,smb1,ftp`` 입니다. 대신 ``s3`` 를 사용하고, 경로가 ``storage:`` 로 시작하는
파일 크롤링 설정은 ``s3:`` 경로로 변경하십시오. ``s3`` 에는 ``fess-storage-s3`` 플러그인이
필요합니다.

.. _upgrade-159-index-exporter:

Index Exporter 작업이 삭제된 패키지를 참조
------------------------------------------

15.11에는 ``org.opensearch`` 클래스가 더 이상 포함되지 않으며, 작업 스크립트에서 사용하는 쿼리
빌더는 ``org.codelibs.fesen.opensearch`` 아래로 옮겨졌습니다. 15.8이 Index Exporter 작업에
저장한 스크립트는 ``org.opensearch.index.query.QueryBuilders`` 를 참조하며 업그레이드로도
교체되지 않으므로, ``fess-script-groovy`` 를 설치해도 이 작업은 실패합니다. 이 작업은
비활성화되고 스케줄이 없는 상태로 제공되므로 실행하는 경우에만 영향이 있습니다. 관리 화면
"시스템"→"스케줄러"에서 작업을 열고 스크립트의 패키지를 15.11의 것으로 변경하십시오.

::

    return new org.codelibs.fess.job.IndexExportJob().query(org.codelibs.fesen.opensearch.index.query.QueryBuilders.matchAllQuery()).execute()

직접 작성한 스크립트에서 ``org.opensearch.index.query`` 를 참조하는 경우에도 같은 방식으로
변경하십시오. 쿼리 예는 :doc:`../config/admin-index-export` 을 참조하십시오.

.. _upgrade-159-carried-over-config:

15.8에서 이어받은 설정 파일
----------------------------

단계 3의 ZIP 버전 절차에서는 이전 설치의 ``fess_config.properties`` 와 ``bin/fess.in.sh`` 를
복사합니다. RPM 버전 업그레이드에서는 변경한 ``/etc/fess/fess_config.properties`` 가 그대로
남습니다(15.11의 파일은 ``fess_config.properties.rpmnew`` 로 함께 배치됩니다). DEB 버전 업그레이드도
확인에서 자신의 파일을 유지한 경우에는 마찬가지입니다(15.11의 파일은
``fess_config.properties.dpkg-dist`` 로 함께 배치됩니다). 어느 경우든 15.11은 15.8의 값으로
동작하며, 15.11에서 기본 제공 값이 바뀐 키도 예외가 아닙니다. 적어도 다음 키를 확인하십시오.

.. list-table::
   :header-rows: 1

   * - 키
     - 15.8.0
     - 15.11
     - 15.8의 값이 남은 경우의 영향
   * - ``job.default.script``
     - ``groovy``
     - ``javascript``
     - 관리 화면 "시스템"→"스케줄러"에서 만드는 작업의 기본값이 ``groovy`` 가 되며,
       ``fess-script-groovy`` 플러그인이 없으면 실패합니다.
   * - ``job.template.script``
     - ``as String[]`` 를 포함한 Groovy 형식
     - JavaScript 형식
     - 크롤링 설정에서 만든 작업의 스크립트가 Groovy 형식이 됩니다.
   * - ``crawler.file.protocols``
     - ``file,smb,smb1,ftp,storage,s3,gcs``
     - ``file,smb,smb1,ftp``
     - ``s3:`` 나 ``gcs:`` 로 시작하는 경로가 플러그인이 없어도 허용되며, 크롤링할 때 경고를
       남기고 처리되지 않습니다. ``storage`` 는 더 이상 지원되지 않습니다.
   * - ``search_engine.http.url``
     - ``http://localhost:9201``
     - ``http://localhost:9200``
     - ``SEARCH_ENGINE_HTTP_URL`` 이 설정되지 않은 경우에 사용됩니다. 15.8에서 복사한
       ``bin/fess.in.sh`` 에서 설정하지 않았다면 여기에 해당하며, |Fess| 는 15.11에서 폐지된
       내장 OpenSearch의 포트인 9201에서 OpenSearch를 찾습니다.
   * - ``jvm.crawler.options``, ``jvm.thumbnail.options``
     - ``-Djcifs.smb.client.*``, ``-Djcifs.smb1.smb.client.*``
     - ``-Djcifs.client.*``
     - SMB 타임아웃이 jcifs의 기본값 그대로 남습니다. :ref:`upgrade-159-jcifs` 을 참조하십시오.
   * - ``response.headers``
     - ``text/html=Content-Security-Policy: reflected-xss block`` 행이 있음
     - 해당 행 삭제됨
     - 로그인 화면, 관리 화면 등 |Fess| 가 직접 렌더링하는 페이지의 응답에 브라우저가 인식하지
       못하는 ``Content-Security-Policy: reflected-xss block`` 헤더가 붙고, 브라우저 콘솔에
       ``Unrecognized Content-Security-Policy directive 'reflected-xss'`` 가 출력됩니다. 이 헤더는
       아무것도 제한하지 않습니다. 아래 설명대로 해당 행을 제거하십시오.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - 이름이 ``passphrase`` 로 끝나는 파라미터(예: 데이터 스토어 설정의 ``ssh.passphrase``)가
       평문으로 저장됩니다. 이전 패턴은 대소문자를 구분하므로 ``client.proxyPassword`` 나 ``client.secretKey`` 같은 파라미터도 마찬가지입니다. 이미 저장된 값은 15.11의 패턴으로 설정을 다시 저장할 때까지 평문 그대로입니다.
   * - ``index.backup.log.targets``
     - ``click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - ``chat_log.ndjson,click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - "시스템 정보"→"백업" 페이지에 ``chat_log.ndjson`` 이 표시되지 않습니다.
   * - ``index.export.exclude.fields``
     - ``cache``
     - ``cache,tag,content_chunk_vector``
     - 사용자 태그를 보관하는 ``tag`` 필드와 청크 벡터를 보관하는 ``content_chunk_vector`` 필드가
       Index Export 작업이 기록하는 파일에서 제외되지 않습니다.
   * - ``crawler.default.script``, ``theme.allowed.archive.extensions``,
       ``theme.assets.cache.max.age``, ``theme.assets.precompressed``,
       ``rag.chat.message.max.length``, ``supported.uploaded.js.extentions``,
       ``supported.uploaded.css.extentions``, ``supported.uploaded.media.extentions``,
       ``supported.uploaded.files``, ``online.help.name.design``
     - 있음
     - 삭제됨
     - 효과가 없습니다. 제거하십시오.

15.0부터 15.8까지 ``response.headers`` 의 기본 제공 값에는
``text/html=Content-Security-Policy: reflected-xss block`` 행이 있습니다. ``reflected-xss`` 는
Content-Security-Policy 초기 초안에 있던 디렉티브로 현재 브라우저는 인식하지 않으므로, 이 헤더는
아무것도 제한하지 않고 콘솔에 오류만 출력합니다. 15.11은 기본 제공 값에서 이 행을 삭제했습니다
(``X-XSS-Protection`` 과 ``X-Frame-Options`` 행은 그대로입니다). 15.8에서 이어받은
``response.headers`` 에는 이 행이 남으므로, ``fess_config.properties`` 의 ``response.headers`` 에서 다음
행만 제거하십시오. 각 행 끝의 ``\n\`` 는 값이 다음 줄로 이어짐을 나타내므로, 행 전체를 삭제하면
나머지 행은 그대로 사용할 수 있습니다::

    text/html=Content-Security-Policy: reflected-xss block\n\

``response.headers`` 를 ``-Dfess.config.response.headers`` 로 지정하고 있다면, 그 값에서 같은 항목을
제거하십시오.

15.8에서 복사한 ``bin/fess.in.sh`` 에는 15.11의 파일에 있는 다음 두 가지도 없습니다. 15.11은
``SEARCH_ENGINE_HTTP_URL`` 에 ``http://localhost:9200`` 을 설정하지만, 15.8의 파일은 직접
설정하지 않는 한 설정되지 않은 상태로 둡니다. 또한 ``bin/fess-setup install nodejs`` 로 설치한
Node.js를 찾지 않으므로, ``PLAYWRIGHT_NODEJS_PATH`` 를 직접 설정하지 않는 한 Playwright
플러그인은 Node.js를 찾을 수 없습니다.

어느 파일이든 통째로 복사하지 말고, 15.11에 포함된 파일을 바탕으로 변경한 값을 다시
적용하십시오. 변경한 값은 ``diff`` 로 확인할 수 있습니다::

    $ diff /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/fess_config.properties
    $ diff /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/fess.in.sh

RPM 버전에서는 같은 방식으로 ``/etc/fess/fess_config.properties`` 와
``/etc/fess/fess_config.properties.rpmnew`` 를, DEB 버전 업그레이드에서는
``/etc/fess/fess_config.properties.dpkg-dist`` 를 비교하십시오. 편집하지 않은
``fess_config.properties`` 는 DEB 버전 업그레이드에서 15.11의 파일로 교체되므로(단계 3 참조)
15.11의 값에서 시작합니다.

``app.cipher.key`` 는 15.11에서 바뀌지 않았더라도 반드시 이어받아야 하는 값입니다. 웹 인증,
크롤링 설정, 데이터 스토어 설정의 파라미터에 저장된 비밀번호와 시크릿을 암호화하는 키이기
때문입니다. 업그레이드하거나 복원하는 대상 설치는 데이터를 저장한 설치와 같은 ``app.cipher.key`` 를
사용해야 합니다. 백업과 함께 키도 이어받으십시오.

기본 제공 ``fess_config.properties`` 를 사용했거나 다른 키를 사용하는 서버에 백업을 복원한 경우처럼
설치가 다른 키로 동작하면 저장된 값을 복호화할 수 없으며, ``fess-crawler.log`` 에
``CipherFailureException`` 이 기록되고 그러한 설정은 크롤링되지 않습니다.

복호화할 수 없는 값을 가진 설정만 건너뛰며, 같은 크롤링의 대상이 되어 있는 다른 설정은 색인됩니다.
웹·파일 크롤링 설정을 건너뛴 경우에는 다른 설정을 크롤링한 후 크롤링 작업이 실패합니다.
데이터 스토어 설정을 건너뛰어도 작업은 실패하지 않습니다. 두 경우 모두 작업 로그에 건너뛴 설정의 이름과 ID가 기록됩니다.
``CipherFailureException`` 의 메시지에는
그 설정의 종류·이름·ID와 복호화하지 못한 파라미터의 키가 표시되며, ``app.cipher.key`` 가 저장했을 때의 키와
다를 가능성이 있다는 내용도 적혀 있습니다(암호화된 값과 키 자체는 출력되지 않습니다). ``app.cipher.key`` 를 원래 값으로 되돌리십시오.

의도적으로 ``app.cipher.key`` 를 변경하는 경우에는 변경한 후에 저장된 비밀 값을 다시 입력하십시오. 암호화된 값을 가진
웹·파일 크롤링 설정, 웹 인증·파일 인증, 데이터 스토어 설정을 각각 편집 화면에서 열고, ``{cipher}`` 로 시작하는 파라미터 값을
모두 평문 값으로 바꿉니다. 하나라도 남아 있으면 저장이 실패하고 "데이터를 업데이트하지 못했습니다."와
``Failed to decrypt a parameter: key=...`` 로 그 키가 표시됩니다. 웹 인증과 파일 인증에서는 비밀번호도 다시 입력하십시오.
화면에는 비밀번호 필드가 비어 있고 "저장된 비밀번호를 현재 app.cipher.key로 복호화할 수 없습니다. 비밀번호를 다시 입력하십시오."가
표시됩니다. 일반 화면의 LDAP 관리자 비밀번호(Bind DN 비밀번호)도 다시 입력하십시오. 이 값은 ``system.properties`` 에
``{cipher}`` 값으로 암호화되어 저장됩니다. 저장에 실패한 후에는 오류 화면에서 다시 제출하지 말고 편집 화면을 다시 여십시오. 저장하면 |Fess| 가 새 키로
값을 암호화하며, 다음 크롤링에서 이를 복호화합니다. 로그인한 사용자의 사용자 코드는 사용자 ID를 ``app.cipher.key`` 로
암호화한 것이므로, 변경 후에는 로그인한 사용자에게 새 사용자 코드가 붙습니다. 이전 사용자 코드로 기록된 데이터(즐겨찾기,
검색 로그 등)는 새 사용자 코드와 연결되지 않습니다.

설정은 삭제하고 다시 만들지 말고 그 자리에서 편집하십시오. 다시 만든 크롤링 설정에는 새 ID가 붙지만, 그 웹 인증·파일 인증과
요청 헤더, 그 ID를 지정한 스케줄 작업, 색인된 문서(그 ``config_id``)는 이전 ID를 참조합니다. 웹 크롤링 설정을 삭제하면 그 인증과
요청 헤더도 삭제됩니다.

.. note::

   |Fess| 15.9는 웹 인증과 파일 인증의 ``password`` 도 ``app.cipher.key`` 로 암호화하여 저장하므로, 백업의
   ``fess_basic_config.bulk`` 와 ``fess_config.bulk`` 에는 암호화된 값이 포함됩니다. 이러한 백업은 동일한
   ``app.cipher.key`` 를 사용하는 설치에 복원하십시오. 키가 다르면 원래 키를 설정할 때까지 이 인증 정보를 사용하는
   크롤링이 오류로 실패합니다. 15.9 이전에 만든 백업에는 평문으로 들어 있으며 그대로 사용할 수 있습니다(:doc:`../admin/backup-guide` 참조).

.. _upgrade-159-jcifs:

SMB 타임아웃은 jcifs 3의 속성 이름을 사용
------------------------------------------

|Fess| 가 SMB 파일 서버를 크롤링할 때 사용하는 jcifs는 버전 3에서 속성 이름을 변경했습니다.
``jcifs.smb.client.*`` 는 ``jcifs.client.*`` 가 되었고, SMB1용의 ``jcifs.smb1.smb.client.*``
도 같은 속성으로 통합되었습니다. 15.8까지의 ``jvm.crawler.options`` 와
``jvm.thumbnail.options`` 는 이전 이름을 전달했고 jcifs는 이를 읽지 않으므로, SMB 크롤링은
jcifs의 기본값으로 동작했습니다. 15.11은 새 이름을 전달합니다.

::

    -Djcifs.client.responseTimeout=30000
    -Djcifs.client.soTimeout=35000
    -Djcifs.client.connTimeout=60000
    -Djcifs.client.sessionTimeout=60000

따라서 연결 타임아웃과 세션 타임아웃이 처음으로 적용되어 jcifs의 기본값인 35초에서 60초로
늘어납니다. 응답하지 않는 SMB 서버에 대해 크롤링은 최대 60초 동안 기다리게 됩니다. 응답
타임아웃과 소켓 타임아웃은 jcifs의 기본값과 같으므로 바뀌지 않습니다.

이 타임아웃들을 변경했다면 두 옵션 모두에서 이름을 바꾸십시오. 이전 이름으로는 15.8에서도
효과가 없었습니다. 15.8에서 이어받은 ``fess_config.properties`` 에는 이전 이름이 남아 jcifs의
기본값이 그대로 사용됩니다.

효과가 없던 네 가지 속성 삭제
-----------------------------

다음 키는 ``fess_config.properties`` 에서 삭제되었습니다. |Fess| 는 이 파일에서 이 키들을 읽지
않았으므로, 이 이름으로 남겨 둔 값은 이전과 마찬가지로 효과가 없습니다.

- ``theme.allowed.archive.extensions``
- ``theme.assets.cache.max.age``
- ``theme.assets.precompressed``
- ``rag.chat.message.max.length``

``rag.chat.message.max.length`` 가 정하는 상한은 계속 유효하지만 시스템 속성으로 읽힙니다.
:doc:`../config/rag-chat` 에 설명된 대로 ``app/WEB-INF/conf/system.properties`` 또는
``-Dfess.system.rag.chat.message.max.length`` 로 설정하십시오.

.. _upgrade-159-static-theme:

검색 화면이 테마로 변경됨
------------------------------

다른 테마를 선택하지 않는 한, 검색 화면은 |Fess| 에 기본 제공되는 테마 ``standard`` 로 제공됩니다.
이는 ``/``, ``/search``, ``/advance``, ``/help``, ``/profile``, ``/cache``, ``/chat`` 및 오류
페이지에 적용됩니다. 15.8까지는 기본 테마를 설정하지 않으면 이 페이지들은 JSP 였습니다.

이 전환은 업그레이드 시에도 일어납니다. 기본 테마를 한 번도 설정하지 않은 15.8 환경에는
``system.properties`` 에 ``theme.default`` 가 없으므로, 업그레이드 후에는 테마가 표시됩니다.
설정에 아무것도 기록되지 않으며 로그도 출력되지 않습니다. JSP 검색 화면으로 되돌리는 설정은
없습니다. 15.8에서 기본 테마를 설정했다면 그 설정은 유지됩니다. 해당 테마의 15.11용 빌드를
설치하십시오( ``bin/fess-setup install theme <name>`` ). 설치되지 않은 테마를 지정한 기본값은
``fess.log`` 에 경고를 남기고 ``standard`` 로 대체되기 때문입니다.

관리 화면의 "페이지 디자인"이나 JAR 테마 플러그인으로 검색 화면의 JSP, CSS, 이미지를 변경했다면
그 변경은 더 이상 표시되지 않습니다. 테마에서 변경하십시오. :ref:`theme-customize-bundled` 에
설명된 대로 기본 제공 테마를 복사하여 그 복사본을 변경하거나, 관리 화면의 "시스템" > "테마" 또는
``bin/fess-setup install theme <name>`` 으로 공개된 테마를 설치합니다. 가상 호스트별 외관은 이제
가상 호스트 이름을 딴 테마로 제공됩니다. :doc:`../config/security-virtual-host` 를
참조하십시오.

다음 2가지도 없어졌습니다.

- 가상 호스트별 로그인 화면. 15.8까지는 "시스템" > "일반"을 저장하면 로그인 화면을 포함한
  JSP가 ``WEB-INF/view/<가상 호스트 이름>/`` 에 복사되어, 가상 호스트별로 편집할 수 있었습니다.
  15.11은 이 복사본을 만들지 않습니다. 로그인 화면( ``/login/`` )은 여전히 JSP이지만, 모든 가상
  호스트에서 공통인 ``WEB-INF/view/admin/login/`` 의 것이 표시됩니다. 이전에 복사된 JSP는
  사용되지 않습니다.
- JAR 테마 플러그인( ``fess-theme-*`` ). 설치해도 종류 ``jar`` 의 범용 JAR로 놓일 뿐이며,
  화면은 바뀌지 않습니다. 남아 있는 JAR은 "시스템" > "플러그인" 페이지, 또는
  ``bin/fess-setup remove plugin <name>`` 으로 삭제할 수 있습니다( :doc:`../dev/theme-development` 참조).

15.8에서 JSP 검색 결과에 독자적인 필드를 표시하고 있었다면, ``query.additional.response.fields``
에 더해 ``query.additional.api.response.fields`` 에도 같은 필드를 추가하십시오. 테마는
검색 결과를 ``/api/v2/search`` 에서 가져옵니다. ``query.additional.response.fields`` 는 검색 엔진에서
가져오는 필드를 추가할 뿐이며, 이 API가 응답에 포함하는 것은 ``query.additional.api.response.fields``
에 나열된 필드뿐입니다( :doc:`../config/search-advanced` 참조). 그 필드를 표시하도록 테마도
변경하십시오.

클라이언트에서 보이는 변화
~~~~~~~~~~~~~~~~~~~~~~~~~~

오류는 이제 요청한 URL에서 실제 HTTP 상태와 함께 그 자리에서 표시됩니다. 브라우저( ``Accept``
헤더에 ``text/html`` 을 포함하는 요청)는 테마의 오류 페이지를 받고, 그 외의 클라이언트는 한 줄의
``text/plain`` 본문(예: ``404`` 의 경우 ``Not Found.`` )을 받습니다. 15.8까지는 대부분의 오류가
``/error/...`` 페이지로의 ``302`` 리다이렉트로 응답했고, 그 페이지 자체는 ``200`` 을 반환했습니다.
모니터링, 헬스 체크, 그리고 ``Location`` 헤더를 따라가거나 ``/error/`` URL을 기대하는
클라이언트를 점검하십시오.

.. list-table::
   :header-rows: 1

   * - 요청
     - 15.8까지
     - 15.11
   * - 파라미터가 없거나 존재하지 않는 문서에 대한 ``/go/``
     - ``200``, 또는 ``/error/`` 로의 ``302``
     - ``400`` 또는 ``404``
   * - 파라미터가 없거나, 알 수 없는 문서이거나, 썸네일이 없는 ``/thumbnail/``
     - ``200`` 또는 ``302``
     - ``400`` 또는 ``404``
   * - 설정된 SSO 유형이 처리하지 않는 경우의 ``/sso/metadata`` 와 ``/sso/logout``
     - ``/error/badrequest/`` 로의 ``302``
     - ``400``
   * - ``/api/v1/*``, ``/json`` 및 알 수 없는 모든 URL
     - ``/error/notfound/`` 로의 ``302``
     - ``404``
   * - 관리 API를 포함하여 포착되지 않은 예외
     - ``/error/systemerror/`` 로의 ``302``
     - 본문이 ``System Error.`` 인 ``500`` (JSON 아님)
   * - ``/error/notfound/``, ``/error/badrequest/``, ``/error/systemerror/`` 자체
     - ``200``
     - ``404``, ``400``, ``500``

``login.required=true`` 인 경우, 검색 페이지는 더 이상 익명 사용자를 리다이렉트하지 않습니다. 테마와
함께 ``200`` 을 반환하고 테마가 사용자에게 로그인을 요청하며, 대신 그 뒤의 데이터가 거부됩니다.
``/health``, ``/auth/*``, ``/ui/config`` 이외의 모든 ``/api/v2/`` 엔드포인트는 ``/api/v2/search``
를 포함하여 사용자가 로그인할 때까지 ``401`` 을 반환합니다. ``/go/``, ``/thumbnail/``, ``/osdd`` 는
여전히 로그인으로 리다이렉트합니다. ``/`` 에 대한 익명 요청이 리다이렉트될 것을 기대하는 점검은
대신 ``/api/v2/search`` 가 ``401`` 을 반환하는지 확인해야 합니다.

검색 화면은 ``/api/v2/search`` 를 통해 검색하므로, 검색은 ``/search`` 가 요청될 때가 아니라 이
API가 호출될 때 검색 로그에 기록됩니다. JavaScript를 실행하지 않는 클라이언트는 결과가 없는 페이지를
받습니다.

검색 화면의 HTML에는 ``X-Frame-Options: DENY`` 와 ``frame-ancestors 'none'`` 을 포함하는 ``Content-Security-Policy`` 가
붙으므로, 다른 페이지의 프레임에 표시되지 않습니다. 15.8의 JSP 검색 화면은 ``response.headers`` 의 기본값에 따라
``X-Frame-Options: SAMEORIGIN`` 을 보냈고, 같은 오리진 페이지의 ``iframe`` 에 표시할 수 있었습니다. 검색 화면을 같은 오리진의 ``iframe`` 에
포함하고 있었다면 ``fess_config.properties`` 의 ``theme.index.frame.ancestors`` (기본값 ``'none'`` )를 ``'self'`` 로
설정하십시오. 다른 오리진에서 포함하려면 그 오리진을 지정하십시오 (:doc:`../dev/theme-development` 참조).

관리 화면의 "페이지 디자인" 삭제
----------------------------------

관리 화면의 [시스템 > 페이지 디자인]을 삭제했습니다. 검색 화면의 JSP, CSS, 이미지를 관리 화면에서
편집할 수 없습니다. 검색 화면의 모양은 테마로 변경하십시오 (:ref:`theme-customize-bundled`
참조).

다음 키도 ``fess_config.properties`` 에서 삭제되었습니다. 이 이름으로 남겨 둔 값은 사용되지 않습니다.

- ``supported.uploaded.js.extentions``
- ``supported.uploaded.css.extentions``
- ``supported.uploaded.media.extentions``
- ``supported.uploaded.files``
- ``online.help.name.design``

``admin-design`` 과 ``admin-design-view`` 역할은 더 이상 아무 권한도 부여하지 않습니다. 이 역할만 가진
사용자는 로그인하면 관리 화면이 아니라 검색 화면으로 이동합니다.

``api.access.token.required`` 삭제
----------------------------------

``api.access.token.required`` 는 ``fess_config.properties`` 에서 삭제되었습니다. 15.8에서 이어받은
``fess_config.properties`` 에 남아 있는 경우를 포함하여, 이 이름의 값은 효과가 없습니다. ``true`` 로
설정하면 로그인하지 않은 사용자의 API 요청을 모두 거부했습니다. 이제 검색 화면은 ``/api/v2/search`` 로
검색하므로, 이 설정은 익명 사용자에게 결과가 없는 검색 화면을 보여 주게 됩니다.

``true`` 로 설정했던 환경에서는 이제 익명 사용자의 API 요청에도 검색 화면과 마찬가지로 게스트 역할로
응답합니다. 익명 사용자가 검색하지 못하게 하려면 ``login.required=true`` 를 설정하십시오. 액세스 토큰의
동작은 변경되지 않았습니다. 등록된 액세스 토큰이 있는 요청에는 해당 토큰의 권한이 부여되고, 등록되지
않았거나 만료된 토큰이 있는 요청은 거부됩니다.

.. _upgrade-159-api-requests:

API가 거부하게 된 요청
-----------------------

15.8에서는 받아들여졌던 다음 요청을 15.11은 거부합니다. 15.8용으로 만든 클라이언트와 스크립트가 이러한 요청을 보내고 있지 않은지 확인하십시오. 관리 API는 거부를 HTTP
``400`` 으로 응답하며, 본문의 ``status`` 는 ``1`` 입니다.

.. list-table::
   :header-rows: 1

   * - 요청
     - 15.8까지
     - 15.11
   * - ``facet.field`` 또는 ``facet.query`` 와 함께 ``/api/v2/search`` 에 ``0`` 이하의 ``facet.size`` 를 지정하거나, 정수가 아닌 ``facet.size`` 또는 ``facet.minDocCount`` 를 지정
     - ``200``. 다만 ``record_count`` 가 ``0`` 이고 ``partial`` 이 ``true`` 인 빈 결과
     - ``400`` (``invalid_request``). ``facet.size`` 는 ``1`` 이상이어야 합니다
   * - ``track_total_hits=false`` 지정. ``query.track.total.hits`` 를 ``false`` 로 설정한 경우에는 모든 검색이 대상입니다
     - ``200``. 다만 검색 결과가 0건
     - 검색이 거부됩니다 (``/api/v2/search`` 는 ``400`` 과 ``invalid_request``). ``true`` 와 양의 정수는 종전과 같습니다
   * - 관리 API로 ``mapping`` 또는 ``kuromoji`` 사전에, 이미 있는 항목과 중복되는 항목을 등록하거나 갱신
     - 저장됩니다. 이후 사전을 읽어 들일 때 실패하여 검색을 할 수 없게 될 수 있습니다
     - ``400``
   * - 관리 API로 ``kuromoji`` 사전에, ``token`` 에 공백이 포함된 항목이나 ``segmentation`` 과 ``reading`` 의 공백으로 구분한 단어 수가 다른 항목을 등록하거나 갱신
     - 저장됩니다. 위와 마찬가지로 사전을 읽어 들일 때 실패합니다
     - ``400``
   * - ``DELETE /api/admin/searchlist/doc/{doc_id}`` 에서 아무것도 삭제되지 않은 경우 (존재하지 않는 ``doc_id`` , 또는 문서 목록이 반환하는 ``_id`` 처럼 ``doc_id`` 가 아닌 값)
     - ``200`` (``status`` 는 ``0``). 문서는 삭제되지 않습니다
     - ``400``
   * - 관리 API 사용자의 ``roles`` 또는 ``groups`` 에 역할 이름이나 그룹 이름을 지정
     - 저장되지만 지정한 이름은 역할로 동작하지 않습니다. 이름에 따라서는 그 사용자를 읽지 못합니다
     - ``400``. 역할이나 그룹의 ID (``GET /api/admin/role/settings`` 와 ``GET /api/admin/group/settings`` 의 ``id`` )를 지정하십시오
   * - 관리 API로 사용자에게 비밀번호 정책(``password.min.length`` 의 기본값 ``8`` 등)에 어긋나는 비밀번호를 설정, 생성 시 비밀번호를 생략, 또는 ``password`` 와 일치하지 않는 ``confirm_password`` 를 전송
     - 저장되며, 그 비밀번호로 로그인할 수 있습니다
     - ``400``
   * - ``GET /api/admin/log/file/{id}`` 에 로그 파일로 허용되지 않는 이름(``.log`` 또는 ``.log.gz`` 로 끝나지 않는 이름 등)이나 로그 디렉터리에 없는 파일을 지정
     - 허용되지 않는 이름은 ``200`` 으로 빈 응답
     - ``400``
   * - 관리 API로 ``mapping`` 사전에 ``output`` 을 생략한 항목을 등록·갱신
     - ``200`` (``id`` 는 ``0``). 아무것도 저장되지 않습니다
     - ``400``
   * - 스토리지에 접근할 수 없을 때의 ``GET /api/admin/storage/list`` (스토리지 클라이언트 플러그인이 설치되어 있지 않은 경우 포함)
     - ``200`` (``status`` 는 ``0``). 빈 목록
     - ``400``. ``message`` 에 원인이 담기며, 플러그인이 없는 경우에는 설치할 플러그인이 표시됩니다
   * - 로그인 폼(``POST /login/login``)에서 같은 IP 주소로부터, 또는 같은 IP 주소에서 같은 사용자에 대해 짧은 시간에 로그인 실패를 반복
     - 제한 없음
     - IP 단위 또는 IP와 사용자의 조합 단위 상한(``theme.api.login.rate.limit.per.ip.per.minute``, ``theme.api.login.rate.limit.per.user.per.minute``)을 초과하면, 해당 IP 주소(사용자 단위 상한의 경우 해당 IP 주소로부터의 해당 사용자)로부터의 로그인은 올바른 자격증명이라도 ``theme.api.login.lockout.seconds`` 초 동안 거부됩니다. 응답은 자격증명이 잘못되었을 때와 같은 로그인 오류입니다. 상한과 잠금은 ``/api/v2/auth/login`` 과 공유됩니다(:doc:`../api/api-auth` 참조). 주소가 ``rate.limit.trusted.proxies`` 에 없는 리버스 프록시 뒤에서는 모든 클라이언트가 하나의 주소로 집계되어, 실패가 반복되면 모든 사용자가 로그인할 수 없게 됩니다. 프록시 주소를 ``rate.limit.trusted.proxies`` 에 추가하십시오(신뢰되지 않은 피어에서 ``X-Forwarded-For`` 가 도착하면 ``fess.log`` 에 경고가 한 번 출력됩니다).

``/api/v2/documents/all`` 의 각 행에서 ``score`` 가 없어졌습니다. 15.8까지는 각 문서에 검색 점수가 붙었지만, 15.11은 전체 결과를 point in
time과 ``search_after`` 로 가져오므로 점수가 붙지 않습니다. 구 API 플러그인의 ``/json?type=scroll`` 과 ``/api/v1/documents/all`` 도
마찬가지입니다. ``score`` 를 읽는 스크립트는 값이 없는 경우를 처리할 수 있어야 합니다.

관리 API의 파일 업로드(사전 6종, ``badword``, ``elevateword``, ``storage``)는 ``POST`` 로 받습니다. 15.8의 문서는 ``PUT`` 을
안내했지만, ``multipart/form-data`` 의 ``PUT`` 으로는 파일이 전달되지 않아 15.8에서도 15.11에서도 파일이 필요하다는 검증 오류가 됩니다. ``PUT``
엔드포인트는 남아 있지만, 업로드에는 ``POST`` 를 사용하십시오.

다음 변경은 요청 거부는 아니지만, API나 관리 화면을 사용하는 스크립트와 클라이언트에 영향을 줄 수 있습니다.

- 관리 API의 ``webauth`` ·``fileauth`` 조회(``/api/admin/webauth/settings`` ·``/api/admin/webauth/setting/{id}`` 와 ``fileauth`` 의 같은 엔드포인트)는 저장된 비밀번호를 더 이상 반환하지 않습니다. ``PUT`` 에서 비밀번호를 생략하거나 비워 두면 저장된 비밀번호가 유지됩니다. 비어 있지 않은 비밀번호를 보내면 교체됩니다.
- 로그인한 사용자는 요청에 포함된 ``userCode`` 파라미터나 쿠키가 아니라 세션으로 식별됩니다(즐겨찾기 API 등). 익명 요청은 종전대로 요청에 포함된 ``userCode`` 파라미터나 쿠키를 사용하지만, 로그인한 사용자의 코드는 무시되고 클라이언트에는 고유한 ID가 부여됩니다.
- 관리 화면의 "검색"과 "크롤링 정보"의 "모두 삭제"에는 편집 역할(``admin-searchlist`` ·``admin-crawlinginfo``)이 필요합니다. 조회 역할(``-view`` 가 붙은 역할)만 가진 사용자의 요청은 거부됩니다.
- ``fess.xml`` 의 ``roleQueryHelper`` 에서 ``parameterKey`` ·``headerKey`` ·``cookieKey`` 를 활성화했지만 ``cipher`` 를 설정하지 않았고, 값 암호화 플래그(``encryptedParameterValue`` ·``encryptedHeaderValue`` ·``encryptedCookieValue``)가 기본값 ``true`` 그대로인 경우, 15.8은 값을 암호화되지 않은 역할 정보로 읽었습니다. 15.11은 그 값을 무시하고 경고를 한 번 로그에 출력합니다. 값을 암호화하여 사용한다면 ``cipher`` 를 설정하고, 암호화되지 않은 값을 받을 의도라면 플래그를 ``false`` 로 설정하십시오.
- ``Content-Type`` 에 JVM이 인식하지 못하는 문자 인코딩(``charset=nope`` 등)을 지정한 요청은 문자 인코딩 지정이 없는 것으로 처리됩니다. 이전에는 ``/api/v2/search`` 가 ``500`` (``internal_error``)을 반환했습니다.
- ``kuromoji`` ·``mapping`` ·``stemmeroverride`` ·``synonym`` 사전을 업로드·다운로드하는 관리 API가 실패했을 때의 메시지에 해당 사전 종류가 표시됩니다. 15.8에서는 어느 사전이든 "protwords 파일"이라고 표시되었습니다.

``search_engine.type`` 의 ``cloud`` 는 사용 중단 예정
-----------------------------------------------------

15.9에서는 CodeLibs 플러그인이 없는 순정 OpenSearch용으로 ``search_engine.type`` 의 값 ``vanilla`` 가 추가되었습니다( :doc:`../config/search-engine-type` 참조). ``cloud`` 는 ``vanilla`` 의 사용 중단 예정 별칭이 되었습니다. 계속 동작하지만 시작할 때 경고를 로그에 출력합니다. 15.11로 운영하게 되면 ``vanilla`` 로 변경하십시오. ``aws`` 는 이전과 같이 동작합니다.

* ``vanilla`` 는 15.9 이상에서 사용할 수 있습니다. 15.8 이전의 |Fess| 는 이 값을 인식하지 못합니다. 15.8로 되돌릴 가능성이 있는 동안에는 ``cloud`` 를 그대로 두십시오.
* ``aws`` 와 ``cloud`` 의 인덱스 정의는 ``fess_indices/_vanilla/`` 에서 읽어 들입니다. 기본 제공되던 ``fess_indices/_aws/`` 와 ``fess_indices/_cloud/`` 는 없어졌으며, 직접 추가한 ``fess_indices/_aws/`` 또는 ``fess_indices/_cloud/`` 는 더 이상 읽지 않으므로 변경 내용을 ``fess_indices/_vanilla/`` 로 옮기십시오. 이미 만들어진 인덱스는 변경되지 않습니다.
* 15.8이 검색 엔진에 저장한 추천 설정은 자동으로 마이그레이션됩니다. 별도의 조치는 필요하지 않습니다.

CSV 데이터 스토어가 인용 부호로 감싼 필드를 해석
------------------------------------------------

15.11의 ``fess-ds-csv`` 플러그인은 기본적으로 인용 부호를 해석합니다. ``"Yamada, Taro"`` 와 같은
필드는 하나의 열이 되며, 15.8.0의 플러그인은 이를 쉼표 위치에서 분할했습니다.
``bin/fess-setup upgrade plugins`` 실행 후에는 인용 부호로 감싼 필드가 있는 CSV 파일을 읽는
데이터 스토어 설정을 확인하십시오. 15.8의 동작을 유지하려면 "파라미터"에
``quote_disabled=true`` 를 추가하십시오. 짝이 맞지 않는 인용 부호의 동작도 포함하여
:doc:`../config/datastore/ds-csv` 를 참조하십시오.

.. _upgrade-reindex-new-fields:

기존 문서 인덱스에 새 필드와 가나 정규화 반영
---------------------------------------------

15.11는 시작할 때 설정·로그·사용자 인덱스에 새 필드를 추가합니다. 문서 인덱스에 추가하는 것은
사용자 태그를 보관하는 ``tag`` 필드(``keyword``)뿐이며, 매핑의 나머지 부분과 분석 설정은 변경하지
않습니다. 15.8 이전에 생성한 문서 인덱스를 그대로 사용하면 다음 15.11 변경 사항이 적용되지
않습니다.

- **파일의 소유자와 최종 수정자** (``owner``, ``last_modifier``): 파일 시스템·SMB·FTP 크롤링에서 새로
  색인되는 필드입니다. 기존 문서 인덱스에는 정의가 없으므로 처음 크롤링한 값에 따라 ``text`` 형으로
  자동 매핑되어, ``owner:alice`` 와 같은 검색이나 ``facet.field=owner`` 가 의도대로 동작하지 않습니다.
- **ETag** (``etag``): 크롤링한 페이지의 ETag를 저장하는 필드로, 15.11은 이를
  ``If-None-Match`` 로 다시 보내 변경되지 않은 페이지를 다시 가져오지 않습니다. 기존 문서
  인덱스에는 이 필드의 정의도 없으므로, 기본 제공되는 색인하지 않는 ``keyword`` 가 아니라
  ``text`` 형으로 자동 매핑됩니다. 이 매핑으로도 조건부 요청은 동작합니다.
- **가나 표기 차이와 장음 기호 대신 쓰인 대시의 정규화** (예: ``サ―バ－`` 를 ``サーバー`` 와 같은
  단어로 취급): 규칙이 문서 인덱스의 분석 설정과 사전 ``mapping.txt`` 에 있으므로 기존 인덱스에는
  반영되지 않습니다.

두 가지를 모두 반영하려면 관리 화면의 "시스템 정보"→"유지보수"에서 "에일리어스 갱신"과
"사전 초기화"를 활성화하고 "재인덱싱"을 실행합니다. 재인덱싱은 기존 문서를 새 인덱스로 복사하므로
다시 크롤링할 필요가 없습니다.

.. warning::

   "사전 초기화"는 기본 제공 사전 파일로 OpenSearch 측 사전을 덮어씁니다. 관리 화면의 "사전"에서
   동의어 등을 편집한 경우에는 미리 다운로드해 두고, 재인덱싱 후에 다시 반영하십시오. 다운로드한
   파일에서 중복되거나 잘못된 항목을 삭제하고(단계 7 참조) 업로드한 다음, "시스템 정보"→"유지보수"의
   "문서 인덱스 다시 로드"에서 [다시 로드]를 클릭하십시오. 그렇게 하기 전까지는 문서 인덱스의
   분석기가 기본 제공 사전을 계속 사용하므로, 복원한 동의어는 아무리 기다려도 일치하지 않습니다.
   색인 시에 적용되는 사전은 문서를 다시 크롤링해야 합니다. :ref:`dict-apply-changes` 를
   참조하십시오.

.. note::

   15.8 이전에 색인된 파일에는 소유자와 최종 수정자 값이 없습니다. 증분 크롤링에서는 변경되지 않은
   파일을 다시 가져오지 않으므로, 값을 추가하려면 "시스템"→"일반"의 "최종 갱신 일시 확인"을
   일시적으로 비활성화하고 크롤링하십시오.


기능별 마이그레이션 작업
========================

15.7 이전 버전에서 15.11로 업그레이드하는 경우, 사용 중인 기능에 따라 다음 작업이 필요합니다.

시맨틱 검색을 사용하고 있었던 경우
----------------------------------

15.7 이전에 시맨틱 검색을 제공하던 ``fess-webapp-semantic-search`` 플러그인은
15.8에서 코어로 통합되어 불필요해졌습니다(사용 중단). 플러그인 제거, ``-Dfess.semantic_search.*``
및 ``-Drank.fusion.searchers=default,semantic`` 의 제거, 기존 인제스트 파이프라인 분리가
필요합니다. 절차는 :ref:`semantic-search-migration` (:doc:`../config/search-semantic`)을
참조하십시오.

AI 검색 모드(RAG 채팅)를 사용하고 있었던 경우
---------------------------------------------

15.6부터 AI 검색 모드(RAG 채팅) 기능은 ``fess-llm-ollama``, ``fess-llm-openai``,
``fess-llm-gemini`` 등의 플러그인으로 분리되었습니다. 사용 중인 프로바이더에 대응하는
플러그인을 관리 화면 "시스템"→"플러그인"에서 설치하십시오. 15.9에서는 Amazon Bedrock용
``fess-llm-bedrock`` 도 추가되었습니다.

SPNEGO(Windows 통합 인증)를 사용하고 있었던 경우
------------------------------------------------

15.8부터 클라이언트 주체의 Kerberos 영역이 서버의 영역과 다르면 SPNEGO 로그인이 거부됩니다.
AD 도메인 트리의 하위 도메인이나 신뢰 관계를 맺은 포리스트의 사용자가 로그인하는 구성에서는
관리 화면 "시스템"→"일반" 또는 ``app/WEB-INF/conf/system.properties`` 의
``spnego.allowed.realms`` 에 해당 영역을 쉼표로 구분하여 나열하십시오. 나열하지 않으면
15.7까지 로그인할 수 있었던 사용자가 ``Kerberos realm is not allowed`` 로 거부됩니다.
자세한 내용은 :doc:`../config/sso-spnego` 을 참조하십시오.

또한 15.8에서는 ``spnego.allow.unsecure.basic`` 과 ``spnego.allow.localhost`` 의 코드상 기본값이
``true`` 에서 ``false`` 로 변경되었습니다. 이 키들이 ``app/WEB-INF/conf/system.properties`` 에
없는 환경에서는 업그레이드와 함께 더 엄격한 동작이 적용됩니다. 특히
``spnego.allow.unsecure.basic=false`` 인 경우 SPNEGO 라이브러리는 ``HttpServletRequest#isSecure()``
가 ``true`` 를 반환하는 요청에만 Basic 인증을 제공하므로, 리버스 프록시에서 TLS를 종료하고 HTTP로
전달하는 구성에서는 지금까지 Basic 인증으로 대체하던 클라이언트가 로그인할 수 없게 됩니다.
이 경우 ``tomcat_config.properties`` 에서 ``tomcat.secure=true`` 를 설정하십시오.
자세한 내용은 :doc:`../config/sso-spnego` 을 참조하십시오.

.. warning::

   코드상의 기본값은 키가 없는 경우에만 적용되며, 관리 화면 "시스템"→"일반"은 저장할 때마다
   모든 ``spnego.*`` 키를 기록합니다. 따라서 15.7에서 이 화면으로 한 번이라도 갱신한 환경에는
   ``spnego.allow.unsecure.basic=true`` 와 ``spnego.allow.localhost=true`` 가 저장된 채로 남아
   있으며, 15.11로 업그레이드해도 설정은 강화되지 않습니다. 느슨한 동작이 조용히 유지되고, 15.11은
   SPNEGO 초기화 시 ``fess.log`` 에 경고를 기록할 뿐입니다. 관리 화면 "시스템"→"일반" 또는
   ``system.properties`` 에서 두 가지를 모두 명시적으로 비활성화하십시오. 특히
   ``spnego.allow.localhost=true`` 는 위험합니다. SPNEGO 라이브러리가 동일 호스트에서 온 요청을
   Kerberos 검증 없이 서버의 OS 사용자로 인증하므로, 동일 호스트에 리버스 프록시를 두는 구성에서는
   안전하지 않습니다.

.. _upgrade-159-saml:

SAML 인증(SSO)을 사용하고 있었던 경우
-------------------------------------

15.8부터 |Fess| 는 전송한 AuthnRequest의 ID와 SAML 응답을 대응시켜 검증하므로
IdP-Initiated(미요청·unsolicited) SSO는 동작하지 않습니다. IdP 포털(Okta 대시보드나
Microsoft Entra ID의 "내 앱" 등)에 배치한 타일에서 시작한 로그인은 대응시킬 AuthnRequest가
없어 거부됩니다. 15.7까지는 |Fess| 가 대응시키지 못한 응답을 IdP로 되돌려 보내고, IdP가 즉시
SP-Initiated 어서션을 반환했기 때문에 동작했습니다. IdP 측에 타일을 배치하는 경우에는 링크
대상을 |Fess| 의 ``/sso/`` 로 지정하여 SP-Initiated 로그인이 되도록 하십시오.

또한 IdP는 어서션을 크로스 사이트 POST로 반환하므로 ``tomcat_config.properties`` 의
``tomcat.sameSiteCookies`` 를 ``none`` 으로 설정해야 합니다. 기본 제공 값 ``lax`` 그대로는
세션 쿠키가 이 요청에 전송되지 않아 SAML 로그인을 완료할 수 없습니다. 이 파일은 ZIP 패키지에서는
``lib/classes/`` , DEB/RPM 패키지에서는 ``/etc/fess/`` 에 있으며, 변경 후에는 |Fess| 를
재시작해야 합니다. 브라우저는 ``Secure`` 속성이 함께 있는 쿠키에 대해서만 ``none`` 을
허용하므로 |Fess| 를 HTTPS로 제공해야 합니다. 15.7까지는 같은 설정 오류가 명확한 오류가 아니라
IdP로의 무한 리다이렉트 루프로 나타났으므로, 동작하는 것처럼 보였던 사이트에서도 설정을
확인하십시오. 15.11에서는 루프에 빠지지 않고 한 번에 실패합니다.
자세한 내용은 :doc:`../config/sso-saml` 을 참조하십시오.

Microsoft Entra ID(Azure AD)를 사용하고 있었던 경우
---------------------------------------------------

15.8부터 인가 엔드포인트에 요청하는 응답 모드의 기본값이 ``form_post`` 에서 ``query`` 로
변경되었습니다. 15.7까지는 콜백이 크로스 사이트 POST로 반환되므로, |Fess| 의 기본값인
``tomcat.sameSiteCookies = lax`` 에서는 세션 쿠키가 전송되지 않아 ``none`` 으로 변경해야
했습니다. 이 회피책만을 위해 ``none`` 을 설정했다면 기본값으로 되돌릴 수 있습니다. 기존과 같이
``form_post`` 를 사용하려면 ``entraid.response.mode=form_post`` 를 지정하고
``tomcat.sameSiteCookies = none`` 을 유지하십시오. 브라우저는 ``Secure`` 속성이 함께 있는 쿠키에
대해서만 ``none`` 을 허용하므로, 이 경우에도 |Fess| 를 HTTPS로 제공해야 합니다.

또한 15.8부터 |Fess| 는 로그인이 완료된 후 백그라운드에서 사용자의 그룹·역할 소속을 해결하며,
로그인이 Microsoft Graph의 응답을 기다리다 멈추는 일은 없어졌습니다. 해결이 완료될 때까지, 또는
해결이 완전히 성공하지 못한 경우 사용자가 보유하는 것은 사용자 본인의 사용자 수준 권한과
``entraid.default.groups`` 및 ``entraid.default.roles`` 에 설정한 그룹·역할뿐입니다. 둘 다
설정하지 않은 경우(기본 제공 설정값), 이 시간대의 검색은 한 건도 결과가 나오지 않습니다.
기본 제공 설정값 그대로 만든 크롤링 설정으로 크롤링한 문서에는 ``{role}guest`` 가 부여되지만,
로그인한 사용자는 이 역할을 갖고 있지 않기 때문입니다. 해결이 진행되는 동안에는 검색 화면에
그 사실을 알리는 메시지가 표시되며, 완전히 성공하지 못한 경우에는 별도의 메시지가 표시됩니다
(직접 소속 조회와 중첩 그룹 탐색이 모두 성공하지 않는 한 해결은 실패로 처리됩니다).
액세스 토큰이 갱신될 때마다 해결이 다시 실행되고, 그 후 성공하면 메시지는 사라지므로, 토큰 유효 기간을 넘겨 이어지는 세션에서는 실패가 최종적인
것이 되지는 않습니다. 바로 다시 시도하려면 일단 로그아웃한 후 다시 로그인하십시오.
자세한 내용은 :doc:`../config/sso-entraid` 을 참조하십시오.

백그라운드에서 해결하기 때문에 생기는 영향으로, 해결이 완료될 때까지는 해결된
역할을 아직 알 수 없습니다. 그래서 관리자는 관리 대시보드가 아니라 검색 화면으로 리다이렉트되며,
그 사이에 관리 화면을 열어도 검색 화면으로 되돌아옵니다. 이 시간대는 최대 약 1초의 스케줄링
지연에 더해 Microsoft Graph 호출 자체(직접 소속 조회 1회, 여기에 중첩 그룹을 따라가기 위해
직접 소속 그룹마다 1회씩 순차 실행. 캐시가 없는 경우)가 걸리므로, 사용자가 소속된 그룹 수에
따라 길어집니다. 이 시간대에 접근이 허용되는 일은 없고 거부될 뿐이며,
이 시간대를 없애기 위한 설정은 필요하지 않습니다. 인가는 같은 세션의 요청마다
다시 평가되므로, 해결이 완료된 후에 다시 열면 다시 로그인하지 않아도 관리 화면에 정상적으로
접근할 수 있습니다.

.. warning::

   이 시간대를 줄이기 위해 |Fess| 의 관리자 역할을 ``entraid.default.roles`` 에 설정해서는
   안 됩니다. 이 속성은 단일 전역 설정으로, |Fess| 는 로그인 시 모든 Entra ID 사용자에게 이를
   적용하고 이후의 해결 때마다 다시 적용하므로, 테넌트의 모든 사용자에게 영구적인 |Fess|
   관리자 권한을 부여하게 됩니다.

LDAP / Active Directory 연동을 사용하던 경우
---------------------------------------------

15.8부터 그룹과 역할의 권한 이름은 엔트리의 DN을 텍스트로 잘라낸 값이 아니라 RDN으로 해석한 값이
됩니다. DN 안에서 이스케이프되는 문자(일반적으로 쉼표)를 CN에 포함하는 그룹은 15.7까지와 다른
권한 이름을 갖게 됩니다.

.. list-table::
   :header-rows: 1

   * - 그룹 엔트리의 DN
     - 15.7까지의 권한 이름
     - 15.11의 권한 이름
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

15.7까지는 쉼표 앞부분이 일치하는 여러 그룹이 같은 권한 이름으로 합쳐졌기 때문에,
``Sales, EMEA``\ 와 ``Sales, APAC``\ 의 소속자는 서로의 문서와 ``Sales`` 그룹의 문서를 읽을 수
있었습니다. 15.11에서는 각각 다른 권한 이름이 되어 이러한 그룹 간 접근은 발생하지 않습니다.

그 대신 **기존 권한 이름으로 색인된 문서는 해당 그룹의 사용자에게 보이지 않게 됩니다**\ .
크롤링 설정의 "권한"에 기존 권한 이름을 설정했다면 새로운 권한 이름으로 변경한 뒤 다시 크롤링
(또는 재인덱싱)하십시오. CN에 쉼표 등을 포함하는 그룹을 사용하지 않는다면 권한 이름은 바뀌지 않습니다.

``ldap.role.search.user.enabled`` 의 동작 변경
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

15.7까지는 ``ldap.role.search.user.enabled=false`` 를 설정해도 사용자 이름에서 유도한 권한
(``role.search.user.prefix`` + 사용자 이름)이 부여되었습니다. 15.8부터는 이 설정이 실제로
반영되어 ``false`` 인 경우 부여되지 않습니다.

``false`` 로 설정한 환경에서는 업그레이드 후 사용자가 자신의 권한을 잃게 되므로, 개별 사용자에게
설정한 권한을 가진 문서를 검색할 수 없게 됩니다. 기존 동작을 유지하려면 기본값인 ``true`` 로
되돌리십시오.

/api/v2 설정 키를 변경했던 경우
------------------------------------------------

15.8.0부터 네 개의 설정 키에서 ``api.v2.`` 접두사가 없어졌습니다. 값과 기본값, 동작은 그대로이지만
**하위 호환을 위한 별칭은 제공되지 않습니다**. 예전 이름 그대로 남겨 둔 설정은 경고 없이 무시되며,
기본 제공 값이 사용됩니다.

.. list-table::
   :header-rows: 1

   * - 15.7까지
     - 15.8.0 이후
     - 기본값
   * - ``api.v2.chat.stream.keepalive.interval.ms``
     - ``api.chat.stream.keepalive.interval.ms``
     - ``15000``
   * - ``api.v2.param.max.length``
     - ``api.param.max.length``
     - ``1000``
   * - ``api.v2.param.max.array.size``
     - ``api.param.max.array.size``
     - ``100``
   * - ``api.v2.click.max.rt``
     - ``api.click.max.timestamp``
     - ``9999999999999``

``fess_config.properties`` 또는 ``-Dfess.config.<키>`` JVM 인수로 이 키들을 설정했다면 새 이름으로
변경하십시오. 영향을 받는 것은 명시적으로 설정한 경우뿐이며, 변경한 적이 없는 환경에서는 대응이
필요하지 않습니다.

첫 번째 키는 ``POST /api/v2/chat/stream`` 이 모델의 응답을 기다리는 동안 keep-alive 프레임을 보내는
간격을 정하므로, 설정이 사라진 것은 AI 검색 모드에서 드러납니다. 마지막 키는 정확성을 위해서도
이름이 바뀌었습니다. 클릭 로그가 가질 수 있는 ``rt`` 값의 상한이며, 응답 시간이 아니라
타임스탬프를 가리킵니다.


.. _upgrade-plugin-versions:

플러그인 버전 갱신
------------------------

``app/WEB-INF/plugin/`` 에 설치된 플러그인은 |Fess| 버전에 대응하는
것으로 교체해야 합니다. ``bin/fess-setup upgrade plugins`` 는 설치된 모든 플러그인에 대해 이
|Fess| 용으로 빌드된 버전을 설치하고 이전 버전을 삭제합니다. 그 후 |Fess| 를 재시작하십시오.
``bin/fess-setup check`` 는 OpenSearch와 그 플러그인, 설치된 |Fess| 플러그인의 상태를 보고하며,
문제가 있으면 종료 코드 1로 종료합니다. ``bin/fess.in.sh``, ``/etc/sysconfig/fess``,
``/etc/default/fess`` 는 읽지 않으므로, OpenSearch가 ``http://localhost:9200`` 에 없는 경우에는
``--url`` 을 지정하거나 실행하는 셸에서 ``SEARCH_ENGINE_HTTP_URL`` 을 설정하십시오. 그렇지 않으면
엔진에 연결할 수 없다고 보고합니다.

::

    $ bin/fess-setup upgrade plugins
    $ bin/fess-setup check

``upgrade plugins`` 의 대상은 이미 설치된 플러그인뿐입니다. ``fess-script-groovy`` 등 15.9에서
배포물에서 빠진 부분을 보완하는 플러그인은 앞의 각 절에 설명된 대로
``bin/fess-setup install plugin`` 으로 설치하십시오.

Docker 버전에서 ``FESS_PLUGINS`` 를 지정하는 경우에는
``fess-ds-wikipedia:15.11.0`` 처럼 버전 부분을 갱신하십시오.

롤백 절차
==============

업그레이드에 실패한 경우 다음 절차로 롤백할 수 있습니다.

단계 1: 새 버전 중지
------------------------------

RPM/DEB 버전::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

ZIP 버전(Linux / macOS)::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

Windows ZIP 버전에서는 ``fess.bat`` 와 OpenSearch를 실행 중인 콘솔에서 ``Ctrl+C`` 를 누릅니다. 새 버전을 Windows 서비스로 등록한 경우에는 새 디렉터리에서 ``bin\service.bat stop`` 과 ``bin\service.bat remove`` 를 실행합니다.

단계 2: 이전 버전 복원
----------------------------

백업에서 설정 파일과 데이터를 복원합니다.

ZIP 버전에서는 업그레이드 전의 디렉터리를 그대로 사용합니다. 설정 파일은 새 디렉터리에 복사했을 뿐이므로 이전 디렉터리의 파일을 그대로 사용할 수 있습니다(OpenSearch는 단계 3을 참조하십시오).
이전 디렉터리를 삭제한 경우에는 이전 버전의 ZIP을 같은 경로에 다시 압축 해제하고, 단계 1에서 백업한 설정 파일을 되돌려 놓습니다. 플러그인이나 테마를 추가한 경우에는 이전 버전용을 다시 설치합니다.
Windows 서비스를 사용하는 경우에는 이전 디렉터리에서 ``bin\service.bat install`` 을 실행하여 다시 등록합니다.

RPM/DEB 버전의 경우::

    $ sudo rpm -Uvh --oldpackage --nodeps fess-<old-version>.rpm

또는::

    $ sudo dpkg -i fess-<old-version>.deb

.. note::

   RPM에서는 ``--nodeps`` 가 필요합니다. 15.8.0 패키지는 ``fess`` 와 ``opensearch`` 사용자 및
   그룹을 필수로 하므로, 지정하지 않으면 ``rpm`` 은 ``Failed dependencies: group(fess) is needed by fess-15.8.0``
   으로 다운그레이드를 거부합니다.

.. warning::

   15.8.0의 DEB 패키지는 ``/etc/fess/*`` 를 conffile로 등록하지 않으므로, ``dpkg -i`` 는 편집한
   ``/etc/fess/fess_config.properties`` 등을 사본을 남기지 않고 덮어씁니다. 단계 1에서 만든
   백업에서 복원하십시오.

RPM/DEB 버전에서는 이전 패키지를 다시 설치해도 ``/usr/share/fess/app/WEB-INF/plugin`` 의 15.11용 플러그인 JAR이 남으며, 이전 |Fess| 는 이 JAR로는 동작하지 않습니다(예를 들어 ``/api/v1`` 은 ``500`` 을 반환합니다). 15.9 또는 15.10으로 되돌리는 경우에는 |Fess| 를 시작하기 전에 ``sudo /usr/share/fess/bin/fess-setup upgrade plugins`` 를 실행하면 해당 릴리스용 버전으로 돌아갑니다. 이 명령은 이전 버전용 릴리스가 없는 플러그인에서 중단되고 그 뒤의 플러그인은 15.11로 남으므로, 그러한 플러그인의 JAR은 먼저 삭제하십시오. 그보다 오래된 릴리스에는 ``fess-setup`` 이 없으므로 15.11용 JAR을 삭제하고 플러그인을 다시 설치하십시오.

.. _upgrade-1510-rollback-5xx:

.. warning::

   **이전 버전을 시작하기 전에 장애 URL 상태 코드 목록에서 5xx를 제거하십시오.**
   15.11은 ``crawler.failure.url.status.codes`` 를 ``404,403,410,401,5xx`` 로 제공합니다. |Fess| 15.9.0 이하 버전은
   이 목록의 각 항목을 숫자로 읽기 때문에, ``5xx`` 가 들어 있는 ``fess_config.properties`` 에서는 크롤링하는 페이지마다
   ``NumberFormatException`` 이 발생하고, 정상적으로 가져온 페이지를 포함한 모든 페이지가 장애 URL로 기록됩니다
   (로그에 ``NumberFormatException`` 이 출력됩니다). 이전 버전이 사용하는 ``fess_config.properties``
   (RPM/DEB는 ``/etc/fess/fess_config.properties`` , ZIP은 ``app/WEB-INF/classes/fess_config.properties`` )를 열어
   ``5xx`` 를 제거하여 ``crawler.failure.url.status.codes=404,403,410,401`` (15.9의 값) 행으로 만드십시오.
   ``-Dfess.config.crawler.failure.url.status.codes`` JVM 인수를 지정했다면 거기에서도 제거하십시오.
   이 작업은 |Fess|\ 를 시작하기 전에 하십시오. 변경은 다시 시작해야 반영됩니다. 업그레이드 전에 만든 백업에서
   복원한 파일에는 15.9의 값이 들어 있으므로 변경할 필요가 없습니다.

.. _upgrade-1510-rollback-opensearch:

단계 3: 데이터 복원
----------------------

.. warning::

   **업그레이드 전에 사전 디렉터리가 OpenSearch 설정 디렉터리 밖에 있었다면, 3.8.0 이상이 아니라 이전에 사용하던 버전의 OpenSearch로 되돌리십시오.** 15.7 이전 가이드에서는 ``configsync.config_path`` 를 데이터 디렉터리 아래에 두었으므로, 그 가이드대로 설치한 환경이 해당하며, 이때는 이 절차에 나오는 다른 OpenSearch 버전보다 이 내용을 우선합니다. OpenSearch 3.8.0 이상은 설정 디렉터리 밖의 파일을 거부하므로, 그 버전에서 복원하면 사전을 사용하는 인덱스는 red 상태로 남습니다(``Resource path must be inside config directory``).

   업그레이드 전의 OpenSearch를 데이터 디렉터리와 함께 그대로 보관해 두었다면 다시 시작하면 되며 복원은 필요 없습니다. 그렇지 않으면 이전 OpenSearch(해당 버전의 플러그인 포함)에 빈 데이터 디렉터리를 사용하고 ``configsync.config_path`` 를 이전 값으로 설정하십시오. 데이터 디렉터리를 비우면 사전 파일도 삭제되며 사전 없이 복원한 인덱스는 red 상태로 남으므로, 복원하기 전에 업그레이드에서 옮겨 간 위치에서 사전 파일을 다시 복사하십시오. 업그레이드 후에 사전을 변경했다면 대신 업그레이드 전에 만든 백업에서 파일을 가져오십시오. RPM/DEB 버전::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   ZIP 버전에서는 새 OpenSearch의 ``config/dictionary/`` 를 복사하십시오. 그런 다음 아래 절차대로 복원하십시오.

.. warning::

   **15.10.x에서 업그레이드한 경우에는 OpenSearch 3.10.1을 그대로 유지하십시오.** 15.10도 OpenSearch 3.10.1을 사용하므로
   OpenSearch는 교체하지 말고, 업그레이드 전에 만든 백업을 아래 설명대로 복원하십시오.

   **15.9 이하에서 업그레이드한 경우에는 OpenSearch도 3.9.x로 되돌리십시오. OpenSearch 3.10.1의 데이터는 되돌릴 수 없습니다.**
   OpenSearch 3.9.0은 3.10.1 노드가 연 적이 있는 데이터 디렉터리에서 시작되지 않으며
   (``IndexFormatTooNewException`` 으로 종료됩니다), 3.10.1에서 생성한 스냅샷은 3.9.x로 복원할 수 없습니다
   (``the snapshot was created with OpenSearch version [3.10.1] which is higher than the version of
   this node``). 업그레이드 전의 상태로 되돌리려면 다음과 같이 하십시오.

   1. OpenSearch 3.10.1을 중지합니다.
   2. 이전 |Fess| 가 사용하던 버전의 OpenSearch 3.9.x(15.9.0에서는 3.9.0)와 같은 버전용으로 빌드된
      플러그인 4개를 **빈 데이터 디렉터리** 로 설치합니다(:ref:`단계 4: OpenSearch 업그레이드 <upgrade-opensearch>` 의 URL에서
      ``3.10.1`` 을 ``3.9.0`` 으로 바꿉니다. 다른 버전의 플러그인은 먼저 삭제하십시오).
      3.10.1의 데이터는 복사하지 마십시오. 사전 디렉터리와 ``configsync.config_path`` 는 이전과 같은
      절대 경로로 유지하십시오.
   3. OpenSearch 3.9.x를 시작하고, 플러그인이 시작할 때 만든 인덱스(``configsync``)의 삭제를 포함하여
      아래 설명대로 업그레이드 전에 생성한 스냅샷을 복원합니다("단계 1: 데이터 백업" 참조).

   OpenSearch 3.10.1을 그대로 둔 환경에서 |Fess| 15.9.0을 실행해도, 스냅샷을 복원한 후에는 시작되어
   검색할 수 있는 것이 확인되었지만 지원 대상 조합은 아닙니다.

   15.9 이하에서 업그레이드한 경우에는 Docker 버전에서도 마찬가지입니다. OpenSearch 3.10.1이 기록한 볼륨은 3.9.0에서 재사용할 수 없습니다.
   빈 볼륨에서 새 3.9.0 노드를 시작하여 스냅샷을 복원하거나, 아래와 같이 업그레이드 전에 만든
   볼륨 아카이브를 복원하십시오.

.. note::

   ZIP 버전에서 단계 4의 "ZIP 버전: OpenSearch 홈을 이전 버전과 같은 경로에 두기" 절차에 따라 이전 홈을 옮겨 둔 경우에는, 그 홈을 원래 경로로 되돌리면 업그레이드 전의 OpenSearch와 데이터로 돌아갑니다(이 경우에는 스냅샷을 복원할 필요가 없습니다).
   OpenSearch 3.10.1을 중지한 후 다음과 같이 실행합니다::

       $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
       $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
       $ mv $OLD /path/to/opensearch-3.10.1
       $ mv /path/to/opensearch-3.9.0-orig $OLD

스냅샷에서 복원합니다. OpenSearch는 실행 중이어야 하고 |Fess| 는 중지되어 있어야 합니다.

1. OpenSearch를 시작합니다::

       $ sudo systemctl start opensearch.service

   ZIP 버전에서는 OpenSearch 디렉터리의 ``bin/opensearch -d`` (Windows에서는 ``bin\opensearch.bat`` )로 시작합니다.

   삭제하기 전에 스냅샷이 있고 ``state`` 가 ``SUCCESS`` 인지 확인하십시오. 리포지토리가 등록되지 않은 OpenSearch(데이터 디렉터리가 빈 경우 등)에서는 먼저 등록하십시오("단계 1: 데이터 백업" 참조)::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. 스냅샷은 존재하는 인덱스 위에 복원할 수 없으므로, 업그레이드 후에(예를 들어 재인덱싱으로)
   생성된 것과 OpenSearch 플러그인이 생성하는 ``configsync`` 인덱스를 포함하여 |Fess|\ 의 인덱스를
   모두 먼저 삭제합니다. 스냅샷에 포함된 인덱스만 삭제하면 재인덱싱으로 만들어진 인덱스가 남아
   ``fess.search`` 가 두 개의 인덱스를 가리키게 되어 15.8.0이 시작되지 않습니다::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   두 번째 명령은 첫 번째 명령이 표시한 인덱스마다 실행합니다.

3. 복원할 인덱스를 지정하여 스냅샷을 복원합니다::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   단계 1의 방법으로 만든 스냅샷에는 ``.plugins-ml-config`` 나 ``.opensearch-sap-log-types-config`` 등 OpenSearch 플러그인의 시스템 인덱스를 포함하여 클러스터의 모든 인덱스가 들어 있습니다. 이러한 인덱스는 실행 중인 클러스터에서 열려 있으므로, ``indices`` 설정 없이 복원하면 ``cannot restore index [<index>] because an open index with same name already exists`` 로 거부됩니다. ``indices`` 를 지정하면 |Fess|\ 의 인덱스와 ``configsync`` 인덱스만 복원됩니다.

.. note::

   사전 디렉터리(``configsync.config_path``, 사전 파일 포함)는 이전과 같이 존재해야 합니다.
   이를 잃어버린 머신에서는 복원은 완료되지만 사전을 사용하는 인덱스가 red로 남습니다.

또는 백업에서 디렉터리를 복원합니다(단계 1에서 생성한 아카이브의 이름을 지정합니다). 먼저 아카이브를 확인하고, 다음 명령에서 ``var/lib/opensearch/nodes/`` 로 시작하는 경로가 출력되는 경우에만 계속하십시오(경로가 다르면 바꾸십시오)::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

그런 다음 복원합니다::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

아래의 ``old-opensearch`` 는 백업을 만든 버전의 OpenSearch입니다. 이전 홈을 옮겨 둔 경우에는 위의 참고 절차에 따라 되돌리고, 이 디렉터리 복원은 하지 않습니다.

ZIP 버전(Linux / macOS)에서는 OpenSearch를 중지한 후 다음과 같이 복원합니다::

    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ rm -rf /path/to/old-opensearch/data /path/to/old-opensearch/config/dictionary
    $ tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /path/to/old-opensearch

Windows ZIP 버전에서는 OpenSearch를 중지한 후 다음과 같이 복원합니다::

    C:\> robocopy C:\backup\opensearch-data-<YYYYMMDD> C:\path\to\old-opensearch\data /MIR
    C:\> robocopy C:\backup\opensearch-dictionary-<YYYYMMDD> C:\path\to\old-opensearch\config\dictionary /MIR

Docker 버전에서는 이전 버전의 Compose 파일로 되돌린 후 볼륨의 내용을 복원합니다::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   관리 화면에서 다운로드한 설정 데이터는 |Fess| 시작 후 "시스템 정보"→"백업"
   페이지의 업로드 기능으로 다시 임포트하여 복원할 수 있습니다. 업로드할 수 있는 것은
   ``*.bulk``, ``system`` 으로 시작하는 ``*.properties``, ``gsa`` 로 시작하는 ``*.xml``,
   ``fess`` 로 시작하는 ``*.json``, ``doc`` 으로 시작하는 ``*.json`` 뿐이며, 한 번의 조작에 파일 1개입니다.
   검색 로그 등의 ``*.ndjson`` 파일은 받아들여지지 않으며 오류가 됩니다.

.. warning::

   ``fess.json`` 과 ``doc.json`` 의 업로드는 |Fess| 에 기본 제공되는 인덱스 정의
   파일 자체를 덮어씁니다. 업그레이드 후에 이전 버전의 ``fess.json`` 이나
   ``doc.json`` 을 업로드하면 새 버전의 인덱스 설정·매핑이 유실됩니다.
   롤백 목적 이외에는 업로드하지 마십시오.

.. note::

   업로드된 ``system.properties`` 는 메모리에만 로드되며 파일로는
   기록되지 않습니다. 따라서 ``system.properties`` 의 내용은 |Fess| 를 재시작하면 유실됩니다.
   확실히 복원하려면 백업한 파일을 정해진 위치(ZIP 버전은
   ``app/WEB-INF/conf/``, RPM/DEB 버전은 ``/etc/fess/``)에 직접 배치한 후 시작하십시오.

.. note::

   임포트는 비동기로 실행되며, 화면에는 시작되었다는 내용만 표시됩니다.
   실제로 성공했는지는 ``fess.log`` 를 확인하십시오.

.. warning::

   15.11은 사용자를 만들 때와 사용자의 비밀번호를 변경할 때 사용자 문서(인덱스 ``fess_user`` )에 숫자 필드 ``password_changed_at`` (비밀번호를 변경한 시각)를 기록합니다. 공개된 15.9.0을 포함한 15.9 이하는 이 필드를 읽을 수 없으므로, 15.11에서 만들었거나 비밀번호를 변경한 사용자가 남아 있는 인덱스에서 이들 버전을 시작하면 해당 사용자의 로그인과 Admin API의 사용자 목록이 HTTP 500( ``ClassCastException`` )이 됩니다. 단계 3에서 업그레이드 전의 스냅샷을 복원한 경우에는 이러한 사용자가 포함되지 않습니다. 그렇지 않은 경우에는 15.11에서 만들거나 변경한 사용자를 삭제하고 다시 만들거나, 롤백 전에 사용자 인덱스에서 ``password_changed_at`` 를 제거하십시오.

단계 4: 서비스 시작 및 확인
----------------------------

RPM/DEB 버전::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

ZIP 버전(Linux / macOS)에서는 OpenSearch를 시작한 후 이전 디렉터리의 |Fess| 를 시작합니다::

    $ /path/to/old-opensearch/bin/opensearch -d
    $ /path/to/old-fess/bin/fess -d

Windows ZIP 버전에서는 OpenSearch의 ``bin\opensearch.bat`` 를 실행한 후 이전 디렉터리의 ``bin\fess.bat`` 를 실행합니다(Windows 서비스인 경우에는 ``bin\service.bat start`` ).

동작을 확인하고 정상적으로 복구되었는지 확인합니다.

자주 묻는 질문
==============

Q: 다운타임 없이 업그레이드할 수 있습니까?
--------------------------------------------

A: |Fess|\ 의 업그레이드에는 서비스 중지가 필요합니다. 다운타임을 최소화하려면 다음을 고려하십시오:

- 사전에 테스트 환경에서 절차를 확인
- 백업을 사전에 생성
- 유지보수 시간을 충분히 확보

Q: OpenSearch도 업그레이드해야 합니까?
-------------------------------------------------

A: |Fess| 버전마다 대응하는 OpenSearch 버전이 정해져 있습니다.
|Fess| 15.11은 OpenSearch 3.10.1을 지원합니다. 시작할 때 실행 중인 OpenSearch 3.x의 버전을
확인하지는 않지만, 3.9.0 등 그 밖의 버전은 지원 대상이 아닙니다.
``opensearch-analysis-fess`` 등의 |Fess| 용 OpenSearch 플러그인은 OpenSearch 버전과
완전히 일치해야 하므로, OpenSearch를 업그레이드하는 경우
대응하는 버전(3.10.1)의 플러그인으로 업데이트하십시오.

또한 |Fess| 15.11은 k-NN 플러그인을 필수로 하며, 인덱스 설정에 ``knn.derived_source.enabled``
를 항상 전송합니다. 오래된 OpenSearch를 그대로 사용하면 새 인덱스 생성에 실패하므로
사실상 OpenSearch의 업그레이드가 필요합니다. 자세한 내용은 단계 4를 참조하십시오.

Q: 인덱스를 재작성해야 합니까?
------------------------------------------

A: |Fess| 의 마이너 버전 업그레이드(15.x → 15.11)에서 청크 벡터 검색을 이용하지 않는 경우는
일반적으로 불필요합니다. 기존 인덱스를 그대로 이용할 수 있으며, ``content_chunker.enabled`` 등은
기본값이 비활성화이므로 동작은 변하지 않습니다.

다음의 경우에는 재작성·재인덱싱이 필요합니다.

- **새로 청크 벡터 검색(시맨틱 검색)을 활성화하는 경우**: 기존 인덱스에는
  새 매핑이 반영되지 않으므로 재인덱싱이 필수입니다. 자세한 내용은
  :ref:`semantic-search-migration` (:doc:`../config/search-semantic`)을 참조하십시오.
- **14.x에서 업그레이드하는 경우**: OpenSearch가 2.x에서 3.x로 메이저 버전이
  업그레이드되므로 인덱스 재작성을 권장합니다.
- **15.8 이전에 생성한 문서 인덱스에서 소유자 검색이나 가나 정규화를 사용하는 경우**: 재인덱싱이
  필요합니다. 자세한 내용은 :ref:`upgrade-reindex-new-fields` 을 참조하십시오.

.. warning::

   인덱스를 새로 생성하는 작업(재인덱싱 포함)은 k-NN 플러그인이 없는
   OpenSearch에서는 실패합니다. 단계 4의 주의사항을 확인하십시오.

Q: 업그레이드 후 검색 결과가 표시되지 않습니다
----------------------------------------------

A: 다음을 확인하십시오:

1. OpenSearch가 시작되어 있는지 확인
2. 인덱스가 존재하는지 확인(``curl http://localhost:9200/_cat/indices``)
3. 크롤링 재실행

다음 단계
==========

업그레이드가 완료되면:

- :doc:`run` - 시작 및 초기 설정 확인
- :doc:`security` - 보안 설정 검토
- :doc:`../config/search-semantic` - 청크 벡터 검색(시맨틱 검색) 설정 및 마이그레이션 절차
- 릴리스 노트에서 새 기능 확인
