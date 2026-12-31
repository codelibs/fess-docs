==========================
Maintenance API
==========================

개요
====

Maintenance API는 관리 화면의 :doc:`../../admin/maintenance-guide` 페이지에 있는 작업을 액세스 토큰으로 실행하는 API입니다. 재색인 시작, 문서 인덱스 리로드, 크롤러 인덱스 삭제, 설정 인덱스 재구축, 진단 정보 다운로드, 작업의 실행 상태 조회를 수행할 수 있습니다.

인증
====

본 API에 접근하려면 액세스 토큰을 통한 인증이 필요합니다. 요청 헤더에 액세스 토큰을 지정하십시오.

::

    Authorization: Bearer <액세스 토큰>

액세스 토큰에는 Admin API 권한(기본값: ``Radmin-api``)이 부여되어 있어야 합니다. 액세스 토큰 발급 방법 및 권한에 대한 자세한 내용은 :doc:`api-admin-overview` 를 참조하십시오.

기본 URL
========

::

    /api/admin/maintenance

엔드포인트 목록
===============

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - 메서드
     - 경로
     - 설명
   * - GET
     - /
     - 실행 상태 조회
   * - PUT
     - /reindex
     - 재색인 시작
   * - PUT
     - /reload
     - 문서 인덱스 리로드
   * - DELETE
     - /crawler
     - 크롤러 인덱스 삭제
   * - PUT
     - /rebuild
     - 설정 인덱스 재구축
   * - GET
     - /diagnostic
     - 진단 정보 다운로드

재색인, 리로드, 삭제, 재구축은 비동기로 실행됩니다. ``status`` 가 ``0`` 인 응답은 작업이 접수되었음을 나타내며, 완료나 성공을 나타내지 않습니다. 같은 작업이 실행 중이면 요청이 거부됩니다.

.. note::

   이 작업들은 어느 인스턴스에서든 스케줄러 작업이 실행 중인 경우에도 시작되지 않으며, HTTP 상태 ``400`` 이 반환됩니다. ``message`` 에는 실행 중인 스케줄러 작업의 이름이 포함됩니다. ``Thumbnail Generator`` 처럼 1분마다 실행되는 스케줄러 작업도 실행되는 동안에는 대상이 되므로, 거부되면 몇 초 후에 다시 시도하십시오. 중지하거나 다시 시작한 인스턴스에서 실행 중이던 스케줄러 작업은 최대 ``coordinator.heartbeat.ttl`` (기본값 180000밀리초, 즉 3분) 동안 실행 중으로 간주됩니다.

실행 상태 조회
==============

요청
----

::

    GET /api/admin/maintenance

응답
----

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "operations": [
          {"name": "reindex", "running": false},
          {"name": "reload_doc_index", "running": true, "hostname": "fess-node1", "created_time": 1796431977058},
          {"name": "clear_crawler_index", "running": false},
          {"name": "reindex_config", "running": false}
        ]
      }
    }

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 필드
     - 설명
   * - ``operations[].name``
     - 작업 이름: ``reindex``\ (재색인, ``/reindex``), ``reload_doc_index``\ (리로드, ``/reload``), ``clear_crawler_index``\ (크롤러 인덱스 삭제, ``/crawler``), ``reindex_config``\ (설정 인덱스 재구축, ``/rebuild``)
   * - ``operations[].running``
     - 실행 중이면 ``true``
   * - ``operations[].hostname``
     - 작업을 실행하는 호스트 이름(실행 중인 경우에만)
   * - ``operations[].created_time``
     - 작업을 시작한 시각(에포크 밀리초, 실행 중인 경우에만)

.. note::

   ``running`` 을 확인할 때는 다음 사항에 주의하십시오.

   - ``false`` 는 성공을 의미하지 않습니다. 작업이 실패한 경우에도 ``false`` 가 됩니다. 실패는 서버 로그에 기록됩니다.
   - 재색인의 실행 중 상태는 ``replace_aliases`` 가 ``false`` 인 경우에도 복사가 끝날 때까지 연장됩니다. 실행하던 인스턴스가 중지되면 최대 ``coordinator.heartbeat.ttl`` (기본값 180000밀리초, 즉 3분) 후에 만료됩니다. 다만 복사 태스크의 상태를 읽을 수 없는 경우(검색 엔진 사용자에게 ``cluster:monitor/task/get`` 권한이 없는 경우 등)에는 복사 중이어도 실행 중 상태가 해제되어 ``false`` 가 됩니다.
   - 설정 인덱스 재구축(``reindex_config``)의 실행 중 상태는 재구축이 끝날 때까지 연장됩니다. 실행하던 인스턴스가 중지되면 최대 ``coordinator.heartbeat.ttl`` 후에 만료됩니다. 재구축이 응답하지 않게 되면 해당 인스턴스를 다시 시작할 때까지 상태가 유지됩니다. 이 경우 재구축을 다시 실행하기 전에 :doc:`../../admin/maintenance-guide` 의 설명에 따라 백업 인덱스가 남아 있지 않은지 확인하십시오.
   - ``reload_doc_index`` 와 ``clear_crawler_index`` 의 실행 중 상태는 ``coordinator.operation.ttl`` (기본값 7200000밀리초, 즉 2시간)이 지나면 만료되며 연장되지 않습니다. 더 오래 걸리는 작업은 실행 중이어도 ``false`` 가 되고, 같은 작업이 다시 접수됩니다.
   - 검색 엔진에서 상태를 읽을 수 없는 경우에도 ``false`` 가 됩니다.

재색인 시작
===========

현재 문서 인덱스의 문서를 새 인덱스로 복사합니다. 모든 항목은 생략할 수 있으며 본문 없이도 실행할 수 있습니다.

요청
----

::

    PUT /api/admin/maintenance/reindex

.. code-block:: json

    {
      "replace_aliases": true,
      "reset_dictionaries": false,
      "number_of_shards_for_doc": "5",
      "auto_expand_replicas_for_doc": "0-1"
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 20 35

   * - 필드
     - 타입
     - 기본값
     - 설명
   * - ``replace_aliases``
     - boolean
     - ``true``
     - 복사가 끝난 후 ``fess.search`` 및 ``fess.update`` 별칭을 새 인덱스로 변경
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - 사전 설정을 초기화. CodeLibs 플러그인이 없는 검색 엔진에서는 효과가 없음
   * - ``number_of_shards_for_doc``
     - string
     - ``index.number_of_shards`` 설정값
     - 새 인덱스의 샤드 수(10자 이내). 빈 문자열이면 기본값
   * - ``auto_expand_replicas_for_doc``
     - string
     - ``index.auto_expand_replicas`` 설정값
     - 새 인덱스의 ``index.auto_expand_replicas`` (10자 이내). 빈 문자열이면 기본값

새 인덱스를 생성할 수 없는 경우(샤드 수가 올바르지 않은 경우 등)에는 HTTP 상태 ``400`` 이 반환됩니다.

응답
----

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

문서 인덱스 리로드
==================

저장된 사전을 검색 엔진의 파일에 기록한 다음, ``fess.update`` 별칭이 가리키는 인덱스를 close 한 후 open 합니다. close 되어 있는 동안에는 해당 인덱스를 검색할 수 없습니다. 요청 본문은 없습니다.

요청
----

::

    PUT /api/admin/maintenance/reload

.. note::

   CodeLibs 플러그인이 없는 검색 엔진(``search_engine.type`` 이 ``vanilla``, ``aws``, ``cloud``)에서는 사용할 수 없으며 HTTP 상태 ``404`` 가 반환됩니다.

크롤러 인덱스 삭제
==================

크롤러 인덱스(``fess_crawler.queue``, ``fess_crawler.data``, ``fess_crawler.filter``)를 삭제합니다. 요청 본문은 없습니다.

요청
----

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   크롤러 실행 중에는 실행하지 마십시오.

설정 인덱스 재구축
==================

설정 계열 인덱스를 최신 매핑으로 다시 생성합니다. 저장된 데이터는 유지됩니다.

설정 인덱스 또는 사용자 인덱스(``rebuild_config_index`` 또는 ``rebuild_user_index``)를 재구축하는 동안에는 Admin API 의 변경 요청(``POST``, ``PUT``, ``DELETE``)을 HTTP ``503`` 으로 거부합니다(이 페이지의 작업과 ``PUT /api/admin/scheduler/{id}/stop`` 은 제외). 관리 화면에서의 변경과 v2 API 의 비밀번호, 패스키, 즐겨찾기, 태그 변경도 거부됩니다. 이 동안에는 스케줄러 작업이 시작되지 않습니다. 로그 인덱스만 재구축하는 경우에는 변경이 거부되지 않습니다.

요청
----

::

    PUT /api/admin/maintenance/rebuild

.. code-block:: json

    {
      "rebuild_config_index": true,
      "rebuild_user_index": false,
      "rebuild_log_index": false,
      "load_bulk_data": false
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 40

   * - 필드
     - 타입
     - 기본값
     - 설명
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - 설정 인덱스(``fess_config``)를 재구축
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - 사용자 인덱스(``fess_user``)를 재구축
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - 로그 인덱스(``fess_log``)를 재구축
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - 재구축 시 기본 데이터를 로드. 기존 데이터는 덮어쓰지 않습니다

``rebuild_config_index``, ``rebuild_user_index``, ``rebuild_log_index`` 중 하나 이상에 ``true`` 를 지정하십시오. 관리 화면과 달리 기본으로 선택된 대상은 없습니다.

.. warning::

   실행하기 전에 설정을 백업하십시오.

   ``rebuild_config_index`` 는 액세스 토큰을 보관하는 인덱스(``fess_config.access_token``)도 삭제한 후 다시 생성합니다. 그동안에는 API 인증이 실패할 수 있습니다. 데이터가 적은 환경의 시험에서는 약 1초 간격으로 보낸 요청이 실패하지 않았습니다. 실행 상태를 보관하는 인덱스(``fess_config.coordinator``)는 다시 생성하지 않습니다.

진단 정보 다운로드
==================

관리 화면의 "로그 다운로드"와 같은 진단용 zip 파일을 가져옵니다. 포함되는 파일은 :doc:`../../admin/maintenance-guide` 를 참조하십시오.

요청
----

::

    GET /api/admin/maintenance/diagnostic

응답
----

``log<yyyyMMddHHmm>.zip`` 이라는 이름의 ``application/octet-stream`` 파일이 반환됩니다. Admin API의 액세스 토큰은 포함되지 않으며, 설정 파일의 비밀 값은 ``XXXXXXXX`` 로 대체됩니다.

.. warning::

   로그 파일은 마스킹되지 않습니다. ``fess_basic_config.bulk`` 에서는 다음 값을 ``XXXXXXXX`` 로 바꿉니다. 요청 헤더의 값, 웹 인증 및 파일 인증의 비밀번호, 매개변수와 데이터 스토어 스크립트에서 ``name=value`` 형식인 행의 값(다른 형식의 행은 행 전체), 스케줄 작업의 스크립트, 경로 매핑의 치환에 지정한 스크립트(엔진 이름 뒤), 크롤 설정·경로 매핑·라벨의 URL과 경로에 포함된 쿼리 매개변수의 값입니다. 이 URL과 경로의 사용자 정보( ``user:password@`` )는 삭제합니다. 액세스 토큰은 출력되지 않습니다. 그 밖의 내용은 저장된 그대로 출력됩니다. zip 파일을 외부로 보내기 전에 내용을 확인하십시오.

오류 응답
=========

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - HTTP 상태
     - ``status``
     - 원인
   * - 400
     - 1
     - 같은 작업이 실행 중
   * - 400
     - 1
     - 스케줄러 작업이 실행 중
   * - 400
     - 1
     - 재색인 대상 인덱스를 생성할 수 없음
   * - 400
     - 1
     - 재구축 대상이 지정되지 않음
   * - 400
     - 1
     - 항목 값이 올바르지 않음(10자를 초과하는 문자열 등)
   * - 401
     - 3
     - 액세스 토큰이 없거나 유효하지 않거나 권한이 부족함
   * - 404
     - 9
     - CodeLibs 플러그인이 없는 검색 엔진에서의 리로드

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "fess-node1에서 작업이 이미 실행 중입니다."
      }
    }

boolean 항목에 ``true``, ``false`` 이외의 문자열을 지정해도 오류가 되지 않으며 ``false`` 로 처리됩니다.

``status`` 값과 HTTP 상태 코드에 대한 자세한 내용은 :doc:`api-admin-overview` 를 참조하십시오.

사용 예
=======

실행 상태 조회
--------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

재색인 시작
-----------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

문서 인덱스 리로드
------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

크롤러 인덱스 삭제
------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

설정 인덱스 재구축
------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

진단 정보 다운로드
------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

참고 정보
=========

- :doc:`api-admin-overview` - Admin API 개요
- :doc:`api-admin-backup` - 백업 API
- :doc:`../../admin/maintenance-guide` - 유지보수 관리 가이드
