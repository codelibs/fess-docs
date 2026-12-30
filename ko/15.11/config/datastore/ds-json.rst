==================================
JSON 커넥터
==================================

개요
====

JSON 커넥터는 로컬 파일 시스템 상의 JSON 파일 또는 HTTP로 가져온 JSON에서
데이터를 읽어 들여 |Fess| 인덱스에 등록하는 기능을 제공합니다.

이 기능을 사용하려면 ``fess-ds-json`` 플러그인이 필요합니다.

다음 3가지 형식을 지원하며, 기본적으로 파일 내용으로부터 자동으로 판별됩니다.

- JSON Lines 형식(1행에 1개의 JSON 오브젝트)
- JSON 오브젝트의 배열(여러 행에 걸쳐 정렬된 것, 1행으로 정리된 것 모두 가능)
- 단일 JSON 오브젝트

레코드는 1건씩 읽어 들이므로, 큰 배열이라도 파일 전체가 메모리에
유지되는 일은 없습니다.

.. note::

   HTTP를 통한 가져오기( ``urls`` 파라미터)와 레코드로부터의 권한 설정은
   15.11 이후의 ``fess-ds-json`` 에서 사용할 수 있습니다.

전제 조건
=========

1. 플러그인 설치가 필요합니다
2. JSON 파일 또는 API에 대한 액세스 권한이 필요합니다
3. JSON 구조를 이해하고 있어야 합니다

플러그인 설치
-------------

방법 1: 관리 화면에서 설치

1. "시스템" → "플러그인" 열기
2. JAR 파일 업로드
3. |Fess| 재시작

방법 2: JAR 파일 직접 배치

::

    # CodeLibs 저장소에서 다운로드
    wget https://maven.codelibs.org/org/codelibs/fess/fess-ds-json/X.X.X/fess-ds-json-X.X.X.jar

    # 배치
    cp fess-ds-json-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # 또는
    cp fess-ds-json-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

.. note::

   15.8.0 이후 버전의 JAR는 `CodeLibs 저장소 <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-json/>`_
   에서 배포하고 있습니다. 15.7.0 이전 버전은
   `Maven Central <https://repo1.maven.org/maven2/org/codelibs/fess/fess-ds-json/>`_ 에 있습니다.

설정 방법
=========

관리 화면에서 "크롤러" → "데이터 저장소" → "새로 만들기"에서 설정합니다.

기본 설정
---------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 항목
     - 설정 예
   * - 이름
     - Products JSON
   * - 핸들러 이름
     - JsonDataStore
   * - 활성화
     - 켬

파라미터 설정
-------------

로컬 파일:

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

복수 파일:

::

    files=/var/data/data1.json,/var/data/data2.json
    file_encoding=UTF-8

디렉터리 지정:

::

    directories=/var/data/json_dir/
    file_encoding=UTF-8

파라미터 목록
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - 파라미터
     - 기본값
     - 설명
   * - ``files``
     -
     - 처리할 JSON 파일의 경로(복수 지정 가능: 쉼표 구분). 지정한 순서대로 처리됩니다.
   * - ``directories``
     -
     - JSON 파일이 포함된 디렉터리의 경로(복수 지정 가능: 쉼표 구분).
   * - ``recursive``
     - ``false``
     - ``directories`` 를 하위 디렉터리까지 탐색할지 여부.
   * - ``max_depth``
     - ``10``
     - ``recursive=true`` 일 때, 각 디렉터리의 몇 계층 아래까지 내려갈지. ``0`` 을 지정하면 ``recursive=false`` 와 동일하게 동작합니다.
   * - ``include_pattern``
     -
     - 파일의 절대 경로가 완전히 일치해야 하는 정규 표현식.
   * - ``exclude_pattern``
     -
     - 파일의 절대 경로가 일치해서는 안 되는 정규 표현식.
   * - ``file_suffixes``
     - ``.json,.jsonl``
     - 대상으로 할 파일의 접미사(복수 지정 가능: 쉼표 구분). 대소문자를 구분하지 않습니다.
   * - ``file_encoding``
     - ``UTF-8``
     - 파일의 문자 인코딩.
   * - ``format``
     - ``auto``
     - 문서의 형식. ``auto`` , ``jsonl`` , ``json`` 중 하나.
   * - ``root_path``
     -
     - 레코드를 읽어 들일 위치를 지정하는 JSON Pointer(예: ``/data/items`` ).

.. note::

   파라미터 이름은 스네이크 케이스로 기재했지만, 캐멀 케이스 표기
   ( ``file_encoding`` 에 대한 ``fileEncoding`` 등)도 동일하게 사용할 수 있습니다.

.. note::

   ``files`` , ``directories`` , ``urls`` 중 적어도 하나를 지정하십시오.
   모두 비어 있으면 오류가 발생합니다.
   이들은 배타적이지 않으며, 여러 개를 지정한 경우 모두 처리됩니다.
   같은 파일이 ``files`` 와 ``directories`` 양쪽에서 도달하는 경우에도 읽어 들이는 것은 1회뿐입니다.

파일 탐색 순서
~~~~~~~~~~~~~~

- ``files`` 로 지정한 파일은 지정한 순서대로 처리됩니다.
- ``directories`` 아래에서 발견된 파일은 수정 일시가 오래된 순서로 처리됩니다.
- ``files`` 로 지정한 파일은 ``directories`` 아래의 파일보다 먼저 처리됩니다.

``file_suffixes`` 에 의한 필터링은 ``files`` 로 직접 지정한 파일에도 적용됩니다.
접미사가 일치하지 않는 파일은 로그에 이유가 출력된 후 건너뜁니다.

``files`` 나 ``directories`` 를 끝까지 읽어 들이지 못하면 크롤링은 실패합니다. 존재하지 않는 경로,
``files`` 에 지정된 디렉터리, ``directories`` 에 지정된 파일, 목록을 가져올 수 없는 디렉터리, 읽을 수 없는
파일, 파싱할 수 없는 파일이나 레코드가 이에 해당합니다. 각각 장애 URL에 기록하고 나머지는 계속 읽어
들입니다. 이전 크롤링에서 등록한 문서는 남습니다. 빈 디렉터리는 실패가 아닙니다.

``format``
----------

``auto`` 는 문서의 앞부분을 읽어 그 문법으로부터 형식을 판별합니다. 3가지 형식 중 어느
것이든, 올바르게 작성된 파일이라면 이 방법으로 판별할 수 있습니다.

``format=jsonl`` 을 명시하는 것은, JSON Lines 형식의 파일이면서 앞부분 근처의 행이
손상되어 있을 가능성이 있는 경우입니다(배너 행, 진행 로그, 전송이 도중에 끊긴 레코드 등).
자동 판별은 그런 행을 건너뛰어 판단해야 하기 때문입니다.

이 설정은 잘못된 레코드의 영향 범위도 결정합니다.

- **JSON Lines 형식**: 각 행이 독립적으로 파싱되므로, 잘못된 행의 비용은 그 행뿐입니다.
  실패는 ``<파일의 절대 경로>@<행 번호>`` 라는 키로 장애 URL에 기록되며,
  다음 행부터 그대로 처리가 계속됩니다.
- **그 외 형식**: 토큰 스트림으로 읽어 들이기 때문에, 하나의 실패가 후속 레코드까지
  끌어들이는 경우가 있습니다. 오브젝트 도중에 끊긴 문서는 복구할 수 없으며,
  일정 횟수 연속으로 실패하면 해당 파일은 경고를 출력하고 중단됩니다.

``root_path``
-------------

중첩된 배열을 가리키는 JSON Pointer를 지정하면, 그 요소가 레코드로 등록됩니다.

::

    root_path=/data/items

.. code-block:: json

    { "meta": { "count": 2 }, "data": { "items": [ { "id": "1" }, { "id": "2" } ] } }

- 배열을 가리킨 경우, 그 요소마다 1개의 레코드가 됩니다.
- 오브젝트를 가리킨 경우, 그 오브젝트가 1개의 레코드가 됩니다.
- 어디에도 일치하지 않는 경우, 오류가 되지 않고 레코드가 0건이 됩니다.
- JSON Pointer의 이스케이프( ``~1`` 이 ``/`` , ``~0`` 이 ``~`` )를 사용할 수 있습니다.

``root_path`` 는 ``format`` 보다 우선됩니다. JSON Pointer로 도달한 문서는 행 단위로
읽어 들이지 않기 때문이며, ``format=jsonl`` 과 동시에 지정한 경우에는 이를 알리는 경고가
로그에 출력됩니다.

.. warning::

   ``root_path`` 는 ``/`` 로 시작해야 합니다. ``data/items`` 처럼 앞의 ``/`` 를
   빠뜨리면, JSON Pointer로 해석할 수 없어 데이터 설정 전체가 오류가 됩니다.
   이때 장애 URL은 파라미터 이름이 아니라 데이터 설정으로 기록되므로,
   어느 파라미터가 원인인지는 로그의
   ``JSON Pointer expression must start with '/'`` 를 통해 판단하십시오.

.. note::

   ``root_path`` 를 지정하지 않고, 레코드가 여러 행에 걸쳐 정렬된 문서
   (메타 정보와 배열을 포함하는 이른바 래퍼 형식)를 읽어 들이면, 행 단위 파싱이
   시도되기 때문에 의도한 레코드를 가져오지 못하고 실패가 기록됩니다.
   그러한 문서에서는 ``root_path`` 를 지정하십시오.

URL에서 가져오기( ``urls`` )
----------------------------

REST API처럼 JSON을 반환하는 URL을 지정하면, 응답을 읽어 들여 등록합니다.

::

    urls=https://api.example.com/v1/articles
    auth_type=bearer
    bearer.token=xxxxxxxx
    paging.type=cursor
    paging.next_pointer=/meta/next_cursor
    root_path=/data

각 URL은 ``GET`` 으로 가져옵니다. 여러 URL은 쉼표로 구분합니다(쿼리 안의 쉼표는 구분자가 되지 않습니다).
``format`` , ``root_path`` , ``file_encoding`` 은 응답에도 적용됩니다.

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - 파라미터
     - 기본값
     - 설명
   * - ``urls``
     -
     - ``http`` / ``https`` URL(복수 지정 가능: 쉼표 구분). URL에 사용자 이름은 지정할 수 없습니다.
   * - ``auth_type``
     - ``none``
     - ``none`` , ``bearer`` , ``basic`` , ``api_key`` 중 하나.
   * - ``bearer.token``
     -
     - ``bearer`` 에서 사용하는 토큰.
   * - ``basic.username`` , ``basic.password``
     -
     - ``basic`` 에서 사용하는 사용자 이름과 비밀번호.
   * - ``api_key.header`` , ``api_key.token``
     -
     - ``api_key`` 에서 사용하는 요청 헤더 이름과 그 헤더로 보내는 키.
   * - ``header.<이름>``
     -
     - 추가할 요청 헤더.
   * - ``paging.type``
     - ``none``
     - ``none`` , ``page`` , ``offset`` , ``cursor`` , ``link`` 중 하나.
   * - ``paging.page_param`` , ``paging.start``
     - ``page`` , ``1``
     - ``page`` 방식의 쿼리 파라미터 이름과 첫 페이지 번호.
   * - ``paging.offset_param`` , ``paging.limit_param`` , ``paging.limit``
     - ``offset`` , ``limit`` , ``100``
     - ``offset`` 방식의 쿼리 파라미터 이름과 1페이지당 건수.
   * - ``paging.cursor_param``
     - ``cursor``
     - ``cursor`` 방식에서 커서를 전달하는 쿼리 파라미터 이름.
   * - ``paging.next_pointer``
     -
     - 다음 커서( ``cursor`` 방식에서는 필수) 또는 다음 URL( ``link`` 방식)을 가리키는 JSON Pointer. ``link`` 방식에서 생략하면 ``rel="next"`` 의 ``Link`` 헤더를 사용합니다.
   * - ``paging.max_pages``
     - ``10000``
     - 페이지 수가 이 값을 초과하면 실패가 됩니다.
   * - ``max_retry_count``
     - ``3``
     - ``429`` 또는 ``5xx`` 응답을 재시도하는 횟수. ``Retry-After`` 에 따라 대기합니다(최대 60초).
   * - ``connection_timeout`` , ``read_timeout``
     - ``10000`` , ``30000``
     - 타임아웃(밀리초).

- ``page`` 와 ``offset`` 은 레코드가 없는 응답에서 종료합니다.
- ``cursor`` 와 ``link`` 는 다음 값이 없어지면 종료합니다.
- 스킴, 호스트, 포트가 다른 다음 페이지의 URL은 요청하지 않습니다. 리다이렉트도 따라가지 않습니다.
- ``urls`` 의 모든 URL에 동일한 인증 정보와 ``header.*`` 가 전송됩니다.
  전송해도 되는 서버만 지정하십시오.
- 자격 증명은 ``bearer.token`` , ``basic.password`` , ``api_key.token`` 에 지정하십시오. 이 이름의 파라미터는
  |Fess| 가 암호화합니다. ``urls`` , ``header.*`` , ``auth_type`` , ``basic.*`` , ``bearer.*`` , ``api_key.*`` 는
  스크립트에서 참조할 수 없습니다.
- 증분 가져오기, OAuth, ``POST`` 에는 대응하지 않습니다. 프록시 설정도 없습니다.

가져오기에 실패한 경우
~~~~~~~~~~~~~~~~~~~~~~

다음의 경우에는 해당 데이터 설정의 크롤링이 실패합니다.

- 응답 상태가 ``2xx`` 가 아님
- 응답이 비어 있거나 파싱할 수 없음
- ``root_path`` 가 어디에도 일치하지 않음
- ``paging.max_pages`` 를 초과함

이유는 URL의 쿼리를 제외한 형태로 장애 URL에 기록됩니다. 다른 URL의 읽기는 계속합니다.
|Fess| 15.11 이후에서는 이전 크롤링까지 등록한 문서가 남습니다.
그 이전 버전에서는 이번에 읽어 들이지 않은 문서가 삭제됩니다.

.. note::

   ``page`` 나 ``offset`` 방식에서, 마지막 페이지 다음에 ``404`` 를 반환하는 API나
   ``root_path`` 의 키 자체를 반환하지 않게 되는 API는 이 이유로 크롤링이 실패합니다.

레코드의 권한 사용하기
----------------------

레코드가 사용자나 그룹의 이름을 가지고 있는 경우에는 이를 문서의 권한으로 사용할 수 있습니다.
파일과 URL 모두에서 사용할 수 있습니다.

::

    role.user_pointer=/acl/users
    role.group_pointer=/acl/groups
    default_permissions={role}admin

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 파라미터
     - 설명
   * - ``role.user_pointer`` , ``role.group_pointer``
     - 각 레코드 안( ``root_path`` 의 하위)의 이름 또는 이름 배열을 가리키는 JSON Pointer.
   * - ``default_permissions``
     - ``{role}admin`` 과 같은 권한(쉼표 구분). ``json.roles`` 에 추가합니다. 위의 파라미터 중 하나를 지정한 경우에만 사용됩니다.

플러그인은 권한을 직접 설정하지 않고 ``json.roles`` 로 스크립트에 전달합니다.
적용하려면 스크립트에 다음 줄을 지정합니다.

::

    role=json.roles

``json.roles`` 에는 다음이 담깁니다.

- Pointer가 가리키는 레코드 안의 사용자 이름과 그룹 이름
- ``default_permissions``
- 데이터 설정의 **권한** 항목

.. warning::

   **권한** 항목에서 ``{role}guest`` 를 삭제하십시오. 새 데이터 설정에는 기본으로 입력되어 있으며,
   항목의 다른 값과 마찬가지로 ``json.roles`` 에 추가되므로, 삭제하기 전까지는 로그인하지 않고도 모든 문서를 검색할 수 있습니다.

``json.roles`` 를 참조하는 스크립트 값이 없으면 문서의 권한은 **권한** 항목뿐이며,
Pointer와 ``default_permissions`` 는 효과가 없습니다.

이름은 |Fess| 가 사용자나 그룹을 식별하는 이름과 일치시키십시오.
오브젝트나 백슬래시를 포함하는 이름은 경고를 출력하고 건너뜁니다.
이름이 없는 레코드에는 ``default_permissions`` 와 **권한** 항목의 권한만 설정되며, 둘 다 비어 있는 경우
해당 문서는 검색 결과에 표시되지 않습니다. ``default_permissions`` 에 ``{role}guest`` 를 지정하면
로그인하지 않고도 모든 문서를 검색할 수 있게 됩니다.

.. warning::

   권한을 변경해도 이전 버전의 문서가 항상 바로 삭제되는 것은 아닙니다. 권한은 문서 ID의 일부이므로,
   변경된 레코드는 새로운 문서로 등록되고, 이전 문서는 유효 기간(클린업 기간,
   기본값은 3일)이 만료될 때까지 이전 권한으로 검색할 수 있습니다. ``json.roles`` 를 처음 사용하기 전에
   등록한 문서(일반적으로 ``{role}guest`` 를 가집니다)도 마찬가지입니다.

   스크립트가 ``json.roles`` 를 사용하고 데이터 설정이 ``urls`` 만 읽어 들이는 경우에는,
   데이터 설정에 지정하지 않았다면 ``keep_expires_docs=false`` 가 설정됩니다.
   따라서 정상 종료한 크롤링은 이번에 다시 등록하지 않은 문서를 삭제합니다
   (스크립트에서 실패한 레코드의 문서도 포함됩니다).

   ``files`` 나 ``directories`` 를 사용하는 경우에는 설정되지 않습니다. ``keep_expires_docs=false`` 를
   직접 지정하면 동일하게 동작합니다.

스크립트 설정
-------------

각 필드의 값은 JSON 오브젝트의 각 필드 값을 참조하여 구성합니다.
JSON 오브젝트 최상위 레벨의 필드는 스크립트 내에서 **접두사 없는 변수**\ 로 직접 참조할 수 있습니다( ``data.`` 와 같은 접두사는 붙지 않습니다).

단순한 JSON 오브젝트:

::

    url="https://shop.example.com/product/" + id
    title=name
    content=description
    digest=description
    host="shop.example.com"
    site="shop.example.com"

중첩된 오브젝트는 맵, 중첩된 배열은 리스트로 참조할 수 있습니다:

::

    url="https://example.com/product/" + id
    title=product.name
    content=product.description
    price=product.pricing.amount
    first_tag=tags[0]

사용 가능한 필드
~~~~~~~~~~~~~~~~

- ``<필드명>`` - JSON 오브젝트 최상위 레벨의 필드를 이름으로 직접 참조합니다
- ``<부모>.<자식>`` - 중첩된 오브젝트의 필드
- ``<배열>[<인덱스>]`` - 배열 요소
- ``<배열>.<메서드>`` - 전달되는 ``java.util.List`` 의 메서드( ``size()`` 등).
  ``join()`` , ``map()`` 등의 JavaScript 배열 메서드는 사용할 수 **없습니다**
  ("배열 결합" 참조)

.. note::

   필드의 값이 ``null`` 인 경우, 그 필드는 문서에 등록되지 않습니다.

.. note::

   |Fess| 15.9부터 내장 스크립트 엔진이 JavaScript로 변경되었습니다.
   Groovy는 ``fess-script-groovy`` 플러그인으로 제공됩니다.
   사용할 엔진은 데이터 스토어의 파라미터 ``script_type`` 으로 지정합니다
   ( ``script_type=javascript`` 등). 생략한 경우에는 ``groovy`` 가 사용됩니다.
   위 예시와 같은 단순한 참조나 문자열 연결은 두 엔진 모두 동일하게 동작하지만,
   그 외의 표기법은 엔진에 따라 다릅니다.

주의 사항
=========

``app.encrypt.property.pattern`` 에 일치하는 이름의 파라미터(기본값에서는 ``password`` ,
``passphrase`` , ``key`` , ``token`` , ``secret`` 으로 끝나는 것, 대소문자 구분 없음)는 스크립트에서는 ``null`` 로
참조됩니다. 데이터 스토어의 파라미터에 기재한 자격 증명이 인덱스
필드로 복사되는 것을 방지하기 위해서입니다.

같은 이름의 필드가 레코드 쪽에 있는 경우, 다른 파라미터와 마찬가지로 레코드 쪽의 값이
우선됩니다.

.. note::

   일치 판정은 파라미터 이름에 대한 대소문자를 구분하는 완전 일치입니다.
   ``access_token`` 은 대상이 되지만, 캐멀 케이스인 ``accessToken`` 은
   대상이 되지 않습니다. 자격 증명을 파라미터에 기재하는 경우에는 스네이크 케이스로
   기재하십시오.

잘못된 파라미터와 오류
======================

``format`` , ``include_pattern`` , ``exclude_pattern`` 에 사용할 수 없는 값을 지정한 경우나,
``urls`` , 인증, ``paging.*`` , ``role.*`` , ``default_permissions`` 설정에 오류가 있는 경우에는
데이터를 읽어 들이기 전에 크롤링이 실패하며, 장애 URL(예: ``JsonDataStore:format`` )이 기록됩니다.
``urls`` , 인증, ``paging.*`` 의 오류는 ``JsonDataStore:urls`` 로,
``role.*`` 과 ``default_permissions`` 의 오류는 ``JsonDataStore:role`` 로 기록됩니다.

``max_depth`` 에 숫자가 아닌 값을 지정한 경우에는 로그에 기록된 후 기본값이 사용됩니다.

.. note::

   데이터 스토어의 크롤링은 대상을 1건도 가져오지 못한 경우에도 작업으로서는
   정상 종료합니다. 가져온 건수가 예상과 다른 경우에는 인덱스 건수, 장애 URL,
   그리고 ``fess-crawler.log`` 를 확인하십시오.

사용 예
=======

제품 카탈로그
-------------

파라미터:

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

스크립트:

::

    url="https://shop.example.com/product/" + product_id
    title=name
    content=description
    digest=category
    host="shop.example.com"
    site="shop.example.com"

API 응답을 저장한 파일
-----------------------

파라미터:

::

    files=/var/data/response.json
    root_path=/data/items

스크립트:

::

    url="https://example.com/item/" + id
    title=title
    content=body
    host="example.com"
    site="example.com"

디렉터리를 재귀적으로 처리하기
-------------------------------

파라미터:

::

    directories=/var/data/exports
    recursive=true
    max_depth=3
    include_pattern=.*\.jsonl
    file_encoding=UTF-8

스크립트 고급 사용 예
=====================

조건부 처리
-----------

각 필드는 독립된 식으로 평가됩니다. 조건부 값에는 삼항 연산자를 사용합니다:

::

    url=status == "published" ? "https://example.com/product/" + id : null
    title=status == "published" ? name : null
    content=status == "published" ? description : null
    price=status == "published" ? price : null

배열 결합
---------

::

    url="https://example.com/article/" + id
    title=title
    content=content
    tags=tags != null ? java.lang.String.join(", ", tags) : ""
    categories=categories != null ? Java.from(categories).map(c => c.name).join(", ") : ""

.. note::

   JSON 배열은 스크립트에 ``java.util.List`` 로, 중첩된 JSON 오브젝트는 ``java.util.Map`` 으로
   전달됩니다. JavaScript의 배열이나 오브젝트가 아니므로 JavaScript 배열 메서드는 존재하지 않으며,
   ``tags.join(", ")`` 는 ``TypeError: tags.join is not a function`` 으로 실패하고 해당 필드는
   등록되지 않습니다. 문자열 리스트를 연결할 때는 ``java.lang.String.join()`` 을 사용하고,
   ``map()`` 등의 배열 메서드가 필요할 때는 ``Java.from()`` 으로 JavaScript 배열로 변환하십시오.
   인덱스 접근( ``categories[0]`` )과 중첩 오브젝트의 프로퍼티 접근( ``.name`` )은 Java 상호
   운용성으로 제공되므로 기재된 대로 동작합니다.

기본값 설정
-----------

::

    url="https://example.com/item/" + id
    title=title || "제목 없음"
    content=description || summary || "설명 없음"
    price=price || 0

날짜 포맷
---------

::

    url="https://example.com/post/" + id
    title=title
    content=body
    created=created_at
    last_modified=updated_at

숫자 처리
---------

::

    url="https://example.com/product/" + id
    title=name
    content=description
    price=parseFloat(price)
    stock=parseInt(stock_quantity, 10)

``parseFloat`` 와 ``parseInt`` 는 모두 부동소수점 수를 반환하므로 OpenSearch는 이로부터 ``float``
유형의 필드를 만듭니다. 첫 크롤 전에 ``price`` ( ``double`` 유형)와 ``stock`` ( ``long`` 유형)을
인덱스 매핑에 정의하십시오. 절차는 :ref:`search-custom-field-facet-sort-range` 를 참조하십시오.

문제 해결
=========

파일을 찾을 수 없음
--------------------

**증상**: 로그에 ``... does not exist.`` , ``... is not a file.`` ,
``... is skipped because its suffix is not one of ...`` 가 출력됨

**확인 사항**:

1. 파일 경로가 올바른지 확인
2. 파일이 존재하는지 확인
3. 파일의 접미사가 ``file_suffixes`` (기본값은 ``.json`` 또는 ``.jsonl`` )에
   일치하는지 확인
4. |Fess| 실행 사용자에게 읽기 권한이 있는지 확인

JSON 파싱 오류
---------------

**증상**: 로그에 ``Failed to parse ...`` 나 ``Failed to read ...`` 가 출력되거나,
장애 URL이 기록됨

**확인 사항**:

1. 파일이 올바른 JSON인지 검증

   ::

       # JSON Lines 형식의 경우, 각 행이 유효한 JSON 오브젝트인지 검증
       cat data.jsonl | jq -c .

       # 배열이나 단일 오브젝트의 경우
       jq . data.json

2. 문자 인코딩이 올바른지 확인
3. 파일이 도중에 잘리지 않았는지 확인
4. 주석이 포함되어 있지 않은지 확인(JSON 표준에서는 주석 불가)

데이터를 가져올 수 없음
------------------------

**증상**: 크롤링은 성공하지만 건수가 0

**확인 사항**:

1. ``root_path`` 를 지정하고 있는 경우, 그 JSON Pointer가 문서의 구조와
   일치하는지 확인(일치하지 않는 경우 오류가 되지 않고 0건이 됩니다)
2. ``include_pattern`` , ``exclude_pattern`` , ``file_suffixes`` 로 대상이
   모두 제외되지 않았는지 확인. 이 경우에는 로그에 ``No sources to process`` 가
   출력됩니다
3. 스크립트 설정이 올바른지 확인(필드 참조가 ``data.`` 접두사 없이 되어 있는지)
4. 필드 이름이 올바른지 확인(대소문자 포함)
5. ``url`` 이 구성되어 있는지 확인. ``url`` 이 비어 있는 경우 레코드마다 실패로
   처리됩니다

문자 깨짐 발생
---------------

**증상**: 등록된 문서의 문자가 깨져 있음

``file_encoding`` 에 실제로 존재하지만 잘못된 인코딩을 지정한 경우, 오류가 되지 않고
문자가 깨진 채로 등록됩니다. 파일의 실제 인코딩을 확인하십시오.
존재하지 않는 인코딩 이름을 지정한 경우에는 파일마다 장애 URL이 기록됩니다.

대형 JSON 파일
---------------

**증상**: 메모리 부족 또는 타임아웃

레코드는 1건씩 읽어 들이므로, 파일 전체의 크기가 직접 메모리 사용량에
영향을 미치지는 않습니다. 다만, 하나의 레코드가 극단적으로 큰 경우나,
인덱스 등록 부하가 높은 경우에는 문제가 발생할 수 있습니다.

**해결 방법**:

1. JSON 파일을 여러 개로 분할
2. |Fess| 의 힙 크기 증가

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-csv` - CSV 커넥터
- :doc:`ds-database` - 데이터베이스 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `JSON (JavaScript Object Notation) <https://www.json.org/>`_
- `JSON Lines <https://jsonlines.org/>`_
- `JSON Pointer (RFC 6901) <https://datatracker.ietf.org/doc/html/rfc6901>`_
- `jq - JSON processor <https://stedolan.github.io/jq/>`_
