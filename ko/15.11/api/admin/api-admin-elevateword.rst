==========================
ElevateWord API
==========================

개요
====

ElevateWord API는 |Fess| 의 엘리베이트 워드(추천 후보에 추가하는 단어)를 관리하기 위한 API입니다.
키워드의 추천 후보는 검색 쿼리나 색인된 콘텐츠에서 자동으로 생성되지만, 엘리베이트 워드를 추가할 수 있습니다.
엘리베이트 워드는 검색 결과의 순위를 변경하지 않습니다. 순위 조정에 대해서는 KeyMatch API와 BoostDoc API를 참조하십시오.

기본 URL
=========

::

    /api/admin/elevateword

엔드포인트 목록
==================

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - 메서드
     - 경로
     - 설명
   * - GET
     - /settings
     - 엘리베이트 워드 목록 조회
   * - GET
     - /setting/{id}
     - 엘리베이트 워드 조회
   * - POST
     - /setting
     - 엘리베이트 워드 만들기
   * - PUT
     - /setting
     - 엘리베이트 워드 업데이트
   * - DELETE
     - /setting/{id}
     - 엘리베이트 워드 삭제
   * - POST
     - /upload
     - 엘리베이트 워드 CSV 업로드
   * - GET
     - /download
     - 엘리베이트 워드 CSV 다운로드

엘리베이트 워드 목록 조회
=========================

요청
----------

::

    GET /api/admin/elevateword/settings

파라미터
~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - 파라미터
     - 타입
     - 필수
     - 설명
   * - ``size``
     - Integer
     - 아니오
     - 페이지당 건수 (기본값: 25. ``fess_config.properties`` 의 ``paging.page.size`` 로 변경 가능)
   * - ``page``
     - Integer
     - 아니오
     - 페이지 번호 (1부터 시작, 기본값: 1)
   * - ``id``
     - String
     - 아니오
     - 엘리베이트 워드 ID로 완전 일치 필터

이 파라미터들은 JSON 요청 본문(예: ``{"size": 50, "page": 1}`` )으로 지정합니다. URL 쿼리 문자열(예: ``?size=50`` )로 지정한 값은 무시되므로, 본문에 지정하지 않으면 항상 처음 25건이 반환됩니다.

응답
----------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "settings": [
          {
            "id": "elevate_id_1",
            "suggest_word": "fess",
            "reading": "",
            "permissions": "{role}guest",
            "boost": 100.0,
            "label_type_ids": []
          }
        ],
        "total": 5
      }
    }

엘리베이트 워드 조회
====================

요청
----------

::

    GET /api/admin/elevateword/setting/{id}

응답
----------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "elevate_id_1",
          "suggest_word": "fess",
          "reading": "",
          "permissions": "{role}guest",
          "boost": 100.0,
          "label_type_ids": []
        }
      }
    }

엘리베이트 워드 만들기
======================

요청
----------

::

    POST /api/admin/elevateword/setting
    Content-Type: application/json

요청 본문
~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest",
      "boost": 100.0,
      "label_type_ids": ["label1"]
    }

필드 설명
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 필수
     - 설명
   * - ``suggest_word``
     - 예
     - 엘리베이트 대상 키워드
   * - ``reading``
     - 아니오
     - 읽기
   * - ``permissions``
     - 아니오
     - 접근 권한 (한 줄에 한 건씩 줄바꿈으로 구분된 문자열. 폼 초기값: 검색의 기본 표시 권한)
   * - ``boost``
     - 예
     - 부스트 값 (폼 초기값: 100.0)
   * - ``label_type_ids``
     - 아니오
     - 대상 라벨 ID (문자열 배열)

응답
----------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_elevate_id",
        "created": true
      }
    }

엘리베이트 워드 업데이트
========================

요청
----------

::

    PUT /api/admin/elevateword/setting
    Content-Type: application/json

요청 본문
~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "id": "existing_elevate_id",
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest\n{role}user",
      "boost": 100.0,
      "label_type_ids": ["label1"],
      "version_no": 1
    }

.. note::

   업데이트 시에는 만들기에서 사용하는 필드 외에 다음 필드가 필수입니다.

   - ``id`` - 업데이트 대상 엘리베이트 워드의 ID
   - ``version_no`` - 낙관적 잠금을 위한 버전 번호. ``GET /setting/{id}`` 로 조회한 값을 지정합니다.

응답
----------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_elevate_id",
        "created": false
      }
    }

엘리베이트 워드 삭제
====================

요청
----------

::

    DELETE /api/admin/elevateword/setting/{id}

응답
----------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_elevate_id",
        "created": false
      }
    }

엘리베이트 워드 CSV 업로드
===============================

CSV 파일에서 엘리베이트 워드를 일괄 등록합니다. 파일은 ``multipart/form-data`` 로 전송합니다. 가져오기는 서버 측에서 비동기적으로 실행됩니다.

요청
----------

::

    POST /api/admin/elevateword/upload
    Content-Type: multipart/form-data

파라미터
~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``elevateWordFile``
     - 예
     - 업로드할 엘리베이트 워드 CSV 파일

응답
----------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

엘리베이트 워드 CSV 다운로드
===============================

등록된 엘리베이트 워드를 CSV 파일(``elevate.csv``)로 다운로드합니다. 응답은 ``application/octet-stream`` 스트림입니다.

요청
----------

::

    GET /api/admin/elevateword/download

사용 예
=======

제품명 엘리베이트
------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "Product X",
           "boost": 100.0,
           "permissions": "{role}guest"
         }'

특정 라벨로의 엘리베이트
------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "API reference",
           "boost": 100.0,
           "label_type_ids": ["technical_docs"],
           "permissions": "{role}guest"
         }'

CSV 파일 업로드
-------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/upload" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -F "elevateWordFile=@elevate.csv"

CSV 파일 다운로드
-------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/elevateword/download" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o elevate.csv

참고 정보
=========

- :doc:`api-admin-overview` - Admin API 개요
- :doc:`api-admin-keymatch` - 키 매치 API
- :doc:`api-admin-boostdoc` - 문서 부스트 API
- :doc:`../../admin/elevateword-guide` - 엘리베이트 워드 관리 가이드
