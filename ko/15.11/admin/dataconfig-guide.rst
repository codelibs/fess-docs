====================
데이터 스토어 크롤링
====================

개요
====

데이터 스토어 크롤링은 웹사이트나 파일이 아닌 관계형 데이터베이스(MySQL, PostgreSQL, Oracle 등)나 CSV 파일을 비롯한 다양한 데이터 소스를 |Fess| 의 인덱스에 등록하여 전문 검색할 수 있도록 하는 기능입니다. 지원하는 데이터 소스는 데이터 스토어 커넥터 플러그인을 통해 확장할 수 있습니다.

|Fess| 에서는 데이터베이스나 CSV 등의 데이터 소스를 크롤링 대상으로 지정할 수 있습니다.
여기서는 이를 위해 필요한 데이터 스토어 설정에 대해 설명합니다.

.. note::

   ``DatabaseDataStore`` 는 데이터베이스 커넥터 플러그인( ``fess-ds-db`` ), ``CsvDataStore`` / ``CsvListDataStore`` 는 CSV 커넥터 플러그인( ``fess-ds-csv`` )을 통해 제공됩니다. 사용 가능한 커넥터 목록은 :doc:`../config/datastore/ds-overview` 를 참조하십시오.

관리 방법
=========

표시 방법
---------

아래 그림의 데이터 스토어 설정 목록 페이지를 열려면 왼쪽 메뉴의 [크롤러 > 데이터 저장소]를 클릭합니다.

|image0|

편집하려면 설정 이름을 클릭합니다.

설정 생성
---------

데이터 스토어 설정 페이지를 열려면 새로 만들기 버튼을 클릭합니다.

|image1|

설정 항목
---------

이름
::::

크롤링 설정 이름을 지정합니다.

핸들러 이름
:::::::::::

데이터 스토어를 처리하는 핸들러 이름입니다.

* DatabaseDataStore: 데이터베이스를 크롤링합니다
* CsvDataStore: CSV/TSV 파일을 대상으로 크롤링합니다
* CsvListDataStore: 인덱싱 대상 파일 경로를 기술한 CSV 파일을 크롤링합니다

핸들러 이름 드롭다운에 표시되는 것은 설치된 데이터 스토어 커넥터 플러그인(``fess-ds-*``)이 제공하는 핸들러뿐입니다.
플러그인을 설치하지 않은 경우 선택할 수 있는 핸들러가 없습니다.
위 이외의 핸들러는 :doc:`../config/datastore/ds-overview` 에 나열된 각 커넥터 페이지를 참조하십시오.
또한 이전 버전의 문서에 있는 ``EsDataStore`` (``fess-ds-elasticsearch`` 플러그인)는 15.6.0 이후 공개되지 않았으며 15.11에서는 사용할 수 없습니다.

파라미터
:::::::::

데이터 스토어에 관한 파라미터를 지정합니다.

``script_type`` 파라미터로 아래 스크립트를 평가할 스크립트 엔진을 지정합니다.
새로 만들 때는 ``script_type=javascript`` 가 미리 입력되어 있습니다.
``script_type`` 을 지정하지 않으면 스크립트는 Groovy로 평가됩니다.

스크립트
::::::::

데이터 스토어에서 가져온 값을 어떤 필드에 설정할지 등을 지정합니다.
식은 위의 ``script_type`` 파라미터로 지정한 스크립트 엔진의 구문으로 작성합니다
(기본값은 JavaScript입니다).

.. warning::

   JavaScript에서는 각 행을 끝에 세미콜론을 붙이지 않은 식으로 작성하십시오. 문 블록으로만
   해석할 수 있는 행(끝에 세미콜론이 있는 것, ``let`` / ``const`` 선언 등)은 명시적인
   ``return`` 을 포함하지 않는 한 ``null`` 로 평가되며, ``null`` 로 평가된 매핑은 해당 필드를
   설정하지 않습니다. 오류도 로그도 출력되지 않으며, 필드가 조용히 비는 것 외에는 아무런 증상도
   없습니다. :ref:`javascript-statement-null` ( :doc:`../config/scripting-javascript` )을
   참조하십시오.

부스트 값
:::::::::

이 설정으로 크롤링할 때 문서의 부스트 값을 지정합니다.

권한
:::::::::::

이 설정의 권한을 지정합니다.
권한 지정 방법은 예를 들어, developer 그룹에 속한 사용자에게 검색 결과를 표시하려면 {group}developer로 지정합니다.
사용자 단위 지정은 {user}사용자명, 역할 단위 지정은 {role}역할명, 그룹 단위 지정은 {group}그룹명으로 지정합니다.
``(deny)`` 를 항목 앞에 붙여 ``(deny){role}역할명`` 과 같이 지정하면 접근이 거부됩니다. 15.10부터는 다음과 같은 항목은 저장할 때 오류가 됩니다. ``(allow)`` / ``(deny)`` 바로 뒤, 또는 ``{user}``, ``{group}``, ``{role}`` 앞의 줄 시작 부분에 있는 공백(전각 공백, 줄바꿈 없는 공백 포함), ``(deny)`` 나 ``{role}`` 등을 전각 문자로 입력한 것, 항목의 시작 부분이나 ``(allow)`` / ``(deny)`` 바로 뒤에 있는 보이지 않는 문자(폭 없는 공백이나 바이트 순서 표시 등)입니다. 이전 버전에서 저장한 값이 이러한 형태인 경우 다시 입력하십시오. 자세한 내용은 :doc:`../config/security-role` 을 참조하십시오.

가상 호스트
:::::::::::

가상 호스트의 호스트명을 한 줄에 하나씩 지정합니다.
자세한 내용은 :doc:`설정 가이드의 가상 호스트 <../config/security-virtual-host>` 를 참조하십시오.

상태
::::

이 크롤링 설정을 사용할지 여부를 지정합니다.

설명
::::

설명을 입력할 수 있습니다.

설정 삭제
---------

목록 페이지의 설정 이름을 클릭하고 삭제 버튼을 클릭하면 확인 대화상자가 표시됩니다.
삭제 버튼을 누르면 설정이 삭제됩니다.

.. note::

   설정을 삭제해도 그 설정이 이미 인덱스에 등록한 문서는 삭제되지 않습니다. 문서는 만료될 때까지 검색할 수 있습니다. 문서는 마지막으로 그 문서를 등록·갱신한 크롤링의 시작 시각으로부터 :doc:`general-guide` 의 "이전 문서 삭제"(``day.for.cleanup``, 기본값 ``3``)에 지정한 일수가 지나면 만료되며, 이후 Doc Purger 작업이 인덱스에서 삭제합니다. ``-1`` 인 경우, 만료 시각 없이 등록된 문서는 이 방법으로는 삭제되지 않습니다.

   문서를 즉시 삭제하려면 직접 인덱스에서 삭제하십시오. 검색 화면(:doc:`searchlist-guide`)에서 그 설정의 문서를 검색하고(예: ``url:`` 이나 ``host:`` 로 좁히기), 검색된 문서를 확인한 다음 "이 쿼리로 모두 삭제" 버튼을 클릭합니다. ``DELETE /api/admin/searchlist/query`` 로도 같은 작업을 할 수 있습니다(:doc:`../api/admin/api-admin-searchlist` 참조).

예
==

DatabaseDataStore
-----------------

데이터베이스 크롤링에 대해 설명합니다.

예를 들어, 다음과 같은 테이블이 MySQL의 testdb라는 데이터베이스에 있고,
사용자 이름 hoge, 비밀번호 fuga로 접속할 수 있다고 가정하고 설명합니다.

::

    CREATE TABLE doc (
        id BIGINT NOT NULL AUTO_INCREMENT,
        title VARCHAR(100) NOT NULL,
        content VARCHAR(255) NOT NULL,
        latitude VARCHAR(20),
        longitude VARCHAR(20),
        versionNo INTEGER NOT NULL,
        PRIMARY KEY (id)
    );

여기서는 다음과 같은 데이터를 입력해 둡니다.

::

    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('타이틀 1', '콘텐츠 1 입니다.', '37.77493', ' -122.419416', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('타이틀 2', '콘텐츠 2 입니다.', '34.701909', '135.494977', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('타이틀 3', '콘텐츠 3 입니다.', '-33.868901', '151.207091', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('타이틀 4', '콘텐츠 4 입니다.', '51.500152', '-0.113736', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('타이틀 5', '콘텐츠 5 입니다.', '35.681137', '139.766084', 1);

파라미터
::::::::::::

파라미터 설정 예는 다음과 같습니다.

::

    driver=com.mysql.cj.jdbc.Driver
    url=jdbc:mysql://localhost:3306/testdb?useUnicode=true&characterEncoding=UTF-8
    username=hoge
    password=fuga
    sql=select * from doc

파라미터는 "키=값" 형식입니다. 키에 대한 설명은 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - driver
     - 드라이버 클래스 이름
   * - url
     - URL
   * - username
     - DB에 접속할 때의 사용자 이름
   * - password
     - DB에 접속할 때의 비밀번호
   * - sql
     - 크롤링 대상을 얻기 위한 SQL 문

표: DB용 설정 파라미터 예


스크립트
::::::::

스크립트 설정 예는 다음과 같습니다.

::

    url="http://SERVERNAME/" + id
    host="SERVERNAME"
    site="SERVERNAME"
    title=title
    content=content
    cache=content
    digest=content
    anchor=
    content_length=content.length()
    last_modified=new java.util.Date()
    location=latitude + "," + longitude
    latitude=latitude
    longitude=longitude

파라미터는 "키=값" 형식입니다. 키에 대한 설명은 다음과 같습니다.

값 측은 ``script_type`` 파라미터로 지정한 스크립트 엔진의 구문으로 작성합니다.
문자열은 큰따옴표로 묶으십시오. 데이터베이스의 열 이름으로 액세스하면 그 값이 됩니다.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - url
     - URL(사용 중인 환경에 맞춰 데이터에 액세스 가능한 URL을 설정하십시오)
   * - host
     - 호스트 이름
   * - site
     - 사이트 경로
   * - title
     - 제목
   * - content
     - 문서의 콘텐츠(인덱스 대상 문자열)
   * - cache
     - 문서의 캐시(인덱스 대상이 아님)
   * - digest
     - 검색 결과에 표시되는 다이제스트 부분
   * - anchor
     - 문서에 포함된 링크(일반적으로 지정할 필요가 없음)
   * - content_length
     - 문서의 길이
   * - last_modified
     - 문서의 최종 수정 날짜

표: 스크립트 설정 내용


드라이버
::::::::

데이터베이스에 접속할 때는 드라이버가 필요합니다. app/WEB-INF/lib에 jar 파일을 배치하십시오.

CsvDataStore
------------

CSV 파일을 대상으로 한 크롤링에 대해 설명합니다.

예를 들어, /home/taro/csv 디렉터리에 test.csv 파일을 다음과 같은 내용으로 생성해 둡니다.
파일 인코딩은 Shift_JIS로 설정합니다.

::

    1,타이틀 1,테스트1입니다.
    2,타이틀 2,테스트2입니다.
    3,타이틀 3,테스트3입니다.
    4,타이틀 4,테스트4입니다.
    5,타이틀 5,테스트5입니다.
    6,타이틀 6,테스트6입니다.
    7,타이틀 7,테스트7입니다.
    8,타이틀 8,테스트8입니다.
    9,타이틀 9,테스트9입니다.


파라미터
:::::::::

파라미터 설정 예는 다음과 같습니다.

::

    directories=/home/taro/csv
    fileEncoding=Shift_JIS

파라미터는 "키=값" 형식입니다. 키에 대한 설명은 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - CSV 파일이 포함된 디렉터리 (.csv 또는 .tsv)
   * - files
     - CSV 파일 (직접 지정하는 경우)
   * - fileEncoding
     - CSV 파일의 인코딩
   * - separatorCharacter
     - 구분 문자


표: CSV 파일용 설정 파라미터 예


스크립트
::::::::

스크립트 설정 예는 다음과 같습니다.

::

    url="http://SERVERNAME/" + cell1
    host="SERVERNAME"
    site="SERVERNAME"
    title=cell2
    content=cell3
    cache=cell3
    digest=cell3
    anchor=
    content_length=cell3.length()
    last_modified=new java.util.Date()

파라미터는 "키=값" 형식입니다.
키는 데이터베이스 크롤링의 경우와 동일합니다.
CSV 파일 내의 데이터는 cell[숫자]로 보유하고 있습니다(숫자는 1부터 시작).
CSV 파일의 셀에 데이터가 존재하지 않는 경우 null이 될 수 있습니다.

CsvListDataStore
----------------

대량의 파일을 크롤링할 때 사용합니다.
업데이트된 파일의 경로를 기록한 CSV 파일을 배치하고, 지정된 경로만 크롤링하여 크롤링 실행 시간을 단축할 수 있습니다.

경로를 기술할 때의 형식은 다음과 같습니다.

::

    [액션]<구분 문자>[경로]

액션에는 다음 중 하나를 지정합니다.

* create: 파일이 생성됨
* modify: 파일이 업데이트됨
* delete: 파일이 삭제됨

예를 들어, /home/taro/csv 디렉터리에 test.csv 파일을 다음과 같은 내용으로 생성해 둡니다.
파일 인코딩은 Shift_JIS로 설정합니다.

경로는 파일 크롤링에서 크롤링할 경로를 지정할 때와 동일한 표기법으로 경로를 기술합니다.
다음과 같이 "``file:/[경로]``" 또는 "``smb://[경로]``"로 지정합니다.

::

    modify,smb://servername/data/testfile1.txt
    modify,smb://servername/data/testfile2.txt
    modify,smb://servername/data/testfile3.txt
    modify,smb://servername/data/testfile4.txt
    modify,smb://servername/data/testfile5.txt
    modify,smb://servername/data/testfile6.txt
    modify,smb://servername/data/testfile7.txt
    modify,smb://servername/data/testfile8.txt
    modify,smb://servername/data/testfile9.txt
    modify,smb://servername/data/testfile10.txt


파라미터
:::::::::

파라미터 설정 예는 다음과 같습니다.

::

    directories=/home/taro/csv
    fileEncoding=Shift_JIS

파라미터는 "키=값" 형식입니다. 키에 대한 설명은 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - CSV 파일이 포함된 디렉터리 (.csv 또는 .tsv)
   * - fileEncoding
     - CSV 파일의 인코딩
   * - separatorCharacter
     - 구분 문자


표: CSV 파일용 설정 파라미터 예


스크립트
::::::::

스크립트 설정 예는 다음과 같습니다.

::

    event_type=cell1
    url=cell2

파라미터는 "키=값" 형식입니다.
키는 데이터베이스 크롤링의 경우와 동일합니다.

크롤링 대상에 인증이 필요한 경우 다음도 설정해야 합니다.

::

    crawler.file.auth=example
    crawler.file.auth.example.scheme=SAMBA
    crawler.file.auth.example.username=username
    crawler.file.auth.example.password=password

관련 항목
============

- :doc:`../config/datastore/index`
- :doc:`../config/datastore/ds-database`
- :doc:`../config/datastore/ds-overview`
- :doc:`../config/crawler-basic`

.. |image0| image:: ../../../resources/images/ko/15.11/admin/dataconfig-1.png
.. |image1| image:: ../../../resources/images/ko/15.11/admin/dataconfig-2.png
