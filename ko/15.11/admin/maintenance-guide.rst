=========
유지보수
=========

개요
====

유지보수 페이지는 시스템의 데이터 조작을 실행할 때 사용합니다.

|image0|

작업 방법
=========

.. note::

   진단을 제외한 이 페이지의 작업은 어느 인스턴스에서든 스케줄러 작업이 실행 중이면 시작되지 않으며, 실행 중인 스케줄러 작업의 이름이 표시됩니다. 해당 작업이 끝날 때까지 기다리거나 중지한 후 다시 시도하십시오. ``Thumbnail Generator`` 처럼 1분마다 실행되는 스케줄러 작업도 실행되는 동안에는 대상이 되므로, 그 이름이 표시되면 몇 초 후에 다시 시도하십시오. 중지하거나 다시 시작한 인스턴스에서 실행 중이던 스케줄러 작업은 최대 ``coordinator.heartbeat.ttl`` (기본값 3분) 동안 실행 중으로 간주됩니다.

재인덱싱
------------

기존 fess 인덱스에서 새 인덱스를 재생성할 수 있습니다.
인덱스의 매핑을 변경하고 싶은 경우 등에 실행합니다.

.. note::

   재인덱싱이 실행되는 동안에는 문서를 기록하는 스케줄러 작업이 실패합니다. 대상은 크롤 작업(``Default Crawler`` 등), ``Content Chunk Vector Indexer``, ``Tag Updater``, ``Label Updater``, 그리고 스코어 부스터를 설정한 경우의 ``Score Updater`` 입니다. 재인덱싱이 끝난 후 다시 실행하거나 다음 예약 실행을 기다리십시오.


설정 항목
---------

에일리어스 갱신
:::::::::::::::

활성화하면 재인덱싱이 완료된 후 기존 인덱스에 할당된 fess.search와 fess.update 별칭을 새 인덱스로 변경할 수 있습니다.


사전 초기화
:::::::::::

활성화하면 사전 설정을 초기화할 수 있습니다.

``search_engine.type`` 이 ``vanilla`` 또는 ``aws`` 이면 이 항목은 표시되지 않습니다.


샤드 수
::::::::

OpenSearch의 샤드 수(index.number_of_shards)를 지정할 수 있습니다.


최대 복제본 수
::::::::::::::

OpenSearch의 최대 복제본 수(index.auto_expand_replicas)를 지정할 수 있습니다.


설정 인덱스 재구축
--------------------------

설정 인덱스(fess_config, fess_user, fess_log)를 최신 매핑으로 재구축할 수 있습니다.
이 작업은 백그라운드에서 실행됩니다. 실행하기 전에 설정의 백업 등을 수행하십시오.

fess_config 또는 fess_user 를 재구축하는 동안에는 설정과 사용자의 변경을 받지 않습니다. 관리 화면과 관리 API 를 통한 변경은 거부되며(관리 API 는 HTTP 503 을 반환), 스케줄러 작업의 중지와 유지보수 작업은 예외입니다. v2 API 를 통한 비밀번호, 패스키, 즐겨찾기, 태그의 변경도 503 이 됩니다. 로그인 화면에서 요구되는 비밀번호 변경도 거부됩니다. 이 동안에는 스케줄러 작업이 시작되지 않습니다. 검색, 채팅, 비밀번호 로그인은 계속 사용할 수 있지만, 패스키 로그인은 실패할 수 있습니다. 재구축이 끝난 후에 다시 변경하십시오.


대상 인덱스
::::::::::::

재구축할 인덱스를 선택합니다. fess_config, fess_user, fess_log에서 선택할 수 있습니다.


기본 데이터 불러오기
::::::::::::::::::::

활성화하면 재구축 시 기본 데이터를 불러옵니다. 기존 문서는 덮어쓰지 않습니다.


재구축에 실패한 경우
::::::::::::::::::::

재구축은 원래 인덱스를 ``<인덱스 이름>.backup.<일시>`` 라는 이름의 인덱스에 복사한 다음 원래 인덱스를 다시 만들고 문서를 되돌려 씁니다. 되돌린 문서 수가 일치하지 않거나 인덱스를 다시 만들 수 없는 경우에는 백업이 삭제되지 않고 남으며, ``fess.log`` 에 다음과 같은 메시지가 출력됩니다. 다음 절차는 이처럼 로그에 백업 이름(``Keeping backup:``)이 출력된 경우에 수행합니다.

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

프로세스가 강제 종료되는 등으로 재구축이 중단되면, 이러한 메시지 없이 백업이 남을 수 있습니다. 이때는 백업이 문서가 모두 들어 있는 유일한 사본일 수 있습니다. 인덱스 이름과 백업 이름을 1단계의 목록에서 확인하고 같은 절차를 수행하십시오. 1단계의 목록에 백업이 하나도 없으면 되돌려 쓸 것이 없습니다. 같은 대상 인덱스를 선택하여 재구축을 다시 실행하십시오.

.. warning::

   복구가 끝날 때까지 재구축을 다시 실행하지 마십시오. 문서가 빠진 인덱스가 재구축의 원본이 되므로, 재구축이 성공해도 빠진 문서는 돌아오지 않습니다. 이미 다시 실행하여 같은 인덱스의 백업이 여러 개인 경우에는, 처음 실패했을 때의 백업과 로그 메시지를 사용합니다.

   로그가 ``Failed to recreate index`` 이거나 재구축이 중단되었고, ``fess_user.user`` 가 목록에 없거나 백업보다 나중에 생성된 경우, 또는 3단계에서 ``fess_user.user`` 를 다시 만드는 경우에는 문서를 되돌려 쓸 때까지 외부 접속을 차단하십시오. |Fess|\ 를 시작할 때, 또는 다시 시작하지 않아도 |Fess|\ 가 실행하는 작업에 의해 기본 데이터와 함께 인덱스가 생성되어, ``admin`` 사용자가 초기 비밀번호로 로그인할 수 있게 될 수 있습니다.

사용자 정보를 되돌리지 못한 경우에는 관리 화면에 로그인하지 못할 수 있으므로, 다음 절차는 OpenSearch에 직접 접속하여 수행합니다. ``http://localhost:9200`` 은 실제 접속 주소로 바꾸고, 인증이 필요한 경우에는 curl의 ``-u`` 옵션 등을 지정하십시오. 인덱스 이름과 백업 이름은 로그에 출력된 이름을 사용합니다.

재구축의 복사는 OpenSearch에서 실행되므로 |Fess|\ 가 중지된 뒤에도 계속될 수 있습니다. 1단계를 수행하기 전에 실행 중인 복사가 없을 때까지, 즉 다음 요청의 응답에서 ``nodes`` 가 비어 있을 때까지 기다리십시오. 그 전에 비교한 문서 수는 판단을 그르칠 수 있으며, 복사가 아직 쓰고 있는 인덱스를 삭제하면 매핑이 자동 생성된 상태로 다시 만들어질 수 있습니다.

.. code-block:: bash

    curl "http://localhost:9200/_tasks?actions=*reindex&pretty"

1. 인덱스의 문서 수와 생성 일시를 확인합니다.

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. 목록에서 인덱스와 그 백업의 생성 일시와 문서 수를 비교합니다. 다음 중 하나에 해당하면 인덱스에 문서가 모두 있습니다. 3단계와 4단계는 수행하지 말고 5단계로 진행합니다.

   - 로그가 ``Failed to recreate index`` 이거나 이 백업에 대한 ``Keeping backup:`` 메시지가 로그에 없고(재구축이 중단된 경우 등), 인덱스의 생성 일시가 백업보다 이전입니다. 원래 인덱스가 삭제되지 않고 남아 있는 것입니다.
   - 로그가 ``Document count mismatch`` 이고 인덱스가 목록에 있습니다. 되돌리기는 완료된 상태입니다.
   - 이 백업에 대한 ``Keeping backup:`` 메시지가 로그에 없고, 인덱스의 생성 일시가 백업보다 이후이며, 문서 수가 백업 이상이고, 기본 데이터만이 아니라 설정이나 사용자 등 재구축 이전에 직접 만든 데이터가 들어 있습니다. 되돌리기는 완료된 상태입니다. 기본 데이터만으로도 백업과 문서 수가 같을 수 있으므로(``fess_user.user`` 의 기본 데이터는 ``admin`` 사용자뿐입니다), 문서 수만으로는 판단할 수 없습니다.

   어느 것에도 해당하지 않거나 판단하기 어려우면 3단계로 진행합니다.

3. 인덱스가 목록에 없으면 |Fess|\ 를 다시 시작합니다. 시작할 때 올바른 매핑과 기본 데이터를 가진 인덱스가 만들어집니다. 인덱스가 있으면 매핑을 확인합니다.

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   매핑이 비어 있거나 백업에서 ``keyword`` 인 항목이 ``text`` 인 경우에는 |Fess|\ 를 중지하고 해당 인덱스를 삭제한 다음 다시 시작합니다. 삭제하면 재구축 이후에 해당 인덱스에 기록된 내용이 사라지므로, 필요하면 먼저 다른 이름의 인덱스에 복사하십시오. 매핑이 올바르면 문서가 빠져 있어도 인덱스를 남겨 두십시오. 4단계에서 추가할 수 있습니다.

   인덱스가 없는 상태에서 4단계를 실행하지 마십시오. 매핑이 자동으로 생성되어 |Fess|\ 가 올바르게 동작하지 않습니다.

4. 백업에서 문서를 되돌려 쓰고, 응답의 ``failures`` 가 비어 있는지 확인합니다. |Fess|\ 가 시작할 때 다시 만든 인덱스처럼 기본 데이터만 들어 있는 인덱스는 되돌려지지 않은 것이므로 아래의 첫 번째 요청을 사용합니다. 직접 만든 데이터가 있지만 문서 수가 백업보다 적은 인덱스이거나 판단하기 어려운 경우에는 문서가 빠져 있을 수 있으므로 두 번째 요청을 사용합니다.

   첫 번째 요청은 ID가 같은 문서를 백업의 내용으로 덮어쓰며, 재구축 이후에 삭제한 문서는 다시 생깁니다. 기본 데이터 중 백업에 없는 것(삭제했던 ``admin`` 사용자 등)은 되돌려 쓴 후에도 남습니다. 필요에 따라 다시 설정하십시오. 백업을 만든 이후에 인덱스를 변경했다면 먼저 다른 이름의 인덱스에 복사하는 등의 방법으로 보관하거나 두 번째 요청을 사용하십시오.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   두 번째 요청은 누락된 문서만 추가합니다. 인덱스에 이미 있는 문서는 그대로 유지됩니다. |Fess|\ 가 시작할 때 불러오는 기본 데이터(``admin`` 사용자, ``admin`` 과 ``guest`` 역할, 기본 스케줄 작업)도 마찬가지입니다. 이들에 대한 변경 사항은 백업에만 남으므로, 백업을 삭제하기 전에 비교하십시오. 삭제한 문서는 이 경우에도 다시 생깁니다.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"conflicts":"proceed","source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user","op_type":"create"}}'

   ``fess_config.scheduled_job``\ 을 되돌려 쓴 경우에는 그 후 모든 인스턴스의 |Fess|\ 를 다시 시작합니다. 스케줄러 작업이 인덱스에서 빠져 있는 동안 실행 시각이 되면 그 작업의 등록이 해제됩니다. 인덱스에 되돌려 쓰는 것만으로는 스케줄대로 실행되지 않습니다.

5. 문서 수를 확인하고 로그인과 설정 내용에 문제가 없으면 백업을 삭제합니다. 인덱스의 문서 수가 백업보다 적고 직접 삭제한 것이 아니라면 백업을 남겨 두십시오.

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

   재구축이 중단되었던 경우에는 목록의 모든 백업을 처리한 후, 같은 대상 인덱스를 선택하여 재구축을 다시 실행하십시오(예를 들어 ``fess_config`` 만 재구축해서는 ``fess_user`` 인덱스의 쓰기 차단이 해제되지 않습니다). 사용자 인덱스가 쓰기를 거부하는 상태로 남아 사용자, 역할, 그룹 저장이 실패할 수 있습니다. 재구축을 실행하면 해결됩니다. |Fess|\ 가 중지된 후 최대 ``coordinator.heartbeat.ttl`` (기본값 3분) 동안은 재구축이 실행 중으로 간주되어 요청이 거부될 수 있습니다. 이 경우 잠시 후 다시 시도하십시오.

문서 인덱스 다시 로드
---------------------

인덱스 설정을 반영하기 위해 문서 인덱스를 다시 로드할 수 있습니다.
사전 변경을 검색에 반영할 때도 사용합니다. 저장된 사전을 OpenSearch 의 파일에 기록한 다음
``fess.update`` 별칭이 가리키는 인덱스를 close 하고 open 합니다. close 하는 동안에는 그 인덱스를
검색할 수 없습니다. 자세한 내용은 :ref:`dict-apply-changes` 를 참조하십시오.

``search_engine.type`` 이 ``vanilla`` 또는 ``aws`` 이면 이 기능은 표시되지 않습니다.


Crawler 인덱스
----------------

fess_crawler 인덱스(크롤링 정보)를 삭제할 수 있습니다.
크롤러 실행 중에는 실행하지 마십시오.


진단
----

진단용 zip 파일을 다운로드할 수 있습니다. zip 의 ``log<yyyyMMddHHmm>/`` 디렉터리 아래에 다음 파일이 들어 있습니다.

- 로그 디렉터리의 ``*.log`` 와 ``*.log.gz`` (``fess.log`` , ``fess-crawler.log`` , ``audit.log`` , ``searchlog.log`` 등)
- ``system.properties`` (시스템 설정)와 ``fess_config.properties`` (애플리케이션 설정)
- ``fess_basic_config.bulk`` (크롤링 설정, 인증 설정, 라벨 등 설정 인덱스의 내용. 관리 API의 액세스 토큰은 포함되지 않습니다)
- ``es_cat_*.txt`` 와 ``es_*.json`` (OpenSearch ``_cat`` API의 출력과 클러스터, 노드, 태스크 등의 상태)

이 zip의 ``fess_basic_config.bulk`` 는 업로드해도 복원되지 않으므로, 설정을 옮길 때는 :doc:`backup-guide` 에서 다운로드한 파일을 사용하십시오.

``system.properties`` 와 ``fess_config.properties`` 에서는 시스템 정보 화면과 같은 규칙으로 비밀 값을 ``XXXXXXXX`` 로 바꿉니다. 스토리지 비밀 키, Webhook URL(Slack, Google Chat), SSO 클라이언트 시크릿, LLM 및 임베딩 API 키, 애플리케이션 암호화 키(``app.cipher.key``) 등이 대상입니다. 키는 남으므로 어떤 설정이 있는지는 알 수 있습니다.

.. note::

   로그 파일은 마스킹되지 않습니다. ``fess_basic_config.bulk`` 에서는 다음 값을 ``XXXXXXXX`` 로 바꿉니다. 요청 헤더의 값, 웹 인증 및 파일 인증의 비밀번호, 매개변수와 데이터 스토어 스크립트에서 ``name=value`` 형식인 행의 값(다른 형식의 행은 행 전체), 스케줄 작업의 스크립트, 경로 매핑의 치환에 지정한 스크립트(엔진 이름 뒤), 크롤 설정·경로 매핑·라벨의 URL과 경로에 포함된 쿼리 매개변수의 값입니다. 이 URL과 경로의 사용자 정보( ``user:password@`` )는 삭제합니다. 액세스 토큰은 출력되지 않습니다. 그 밖의 내용은 저장된 그대로 출력됩니다. zip을 외부로 보내기 전에 내용을 확인하십시오.

.. |image0| image:: ../../../resources/images/ko/15.11/admin/maintenance-1.png
