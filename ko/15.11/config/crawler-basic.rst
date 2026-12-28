==================================================
크롤러 설정: 웹, 파일 서버, 데이터베이스 크롤링
==================================================

개요
====

|Fess| 의 크롤러는 웹사이트나 파일 시스템 등에서 자동으로 콘텐츠를 수집하여 검색 인덱스에 등록하는 기능입니다.
웹 크롤러를 통한 웹사이트 검색, 파일 크롤러를 통한 파일 서버 검색, 데이터 스토어 크롤러를 통한 데이터베이스 등 다양한 데이터 소스 검색까지, 하나의 |Fess| 로 모든 소스를 아우르는 전문 검색을 구축할 수 있습니다.
본 가이드에서는 크롤러의 기본 개념과 설정 방법에 대해 설명합니다.

데이터베이스 등 기타 데이터 소스 크롤링에 대해서는 :doc:`datastore/ds-database` 과 :doc:`datastore/ds-overview` 를 참조하십시오. 크롤링한 콘텐츠 전반의 관련도를 하이브리드(키워드 + 시맨틱) 검색으로 향상시키려면 :doc:`rank-fusion` 를 참조하십시오.

크롤러의 기본 개념
====================

크롤러란
--------------

크롤러(Crawler)는 지정된 URL이나 파일 경로를 시작점으로 하여 링크를 따라가며 자동으로 콘텐츠를 수집하는 프로그램입니다.

|Fess| 의 크롤러는 다음과 같은 특징이 있습니다:

- **멀티 프로토콜 지원**: HTTP/HTTPS, 파일 시스템, SMB, FTP 등
- **스케줄 실행**: 정기적인 자동 크롤링
- **증분 크롤링**: 변경된 콘텐츠만 업데이트
- **병렬 처리**: 여러 URL 동시 크롤링
- **로봇 규약 준수**: robots.txt 준수

크롤러의 종류
----------------

|Fess| 에서는 대상에 따라 다음과 같은 크롤러 유형이 있습니다.

.. list-table:: 크롤러 유형
   :header-rows: 1
   :widths: 20 40 40

   * - 유형
     - 대상
     - 용도
   * - **웹 크롤러**
     - 웹사이트(HTTP/HTTPS)
     - 공개 웹사이트, 인트라넷 웹사이트
   * - **파일 크롤러**
     - 파일 시스템, SMB, FTP
     - 파일 서버, 공유 폴더
   * - **데이터 스토어 크롤러**
     - 데이터베이스
     - RDB, CSV, JSON 등의 데이터 소스

크롤링 설정 생성
==================

기본 크롤링 설정 추가
--------------------------

1. **관리 화면 접속**

   브라우저에서 ``http://localhost:8080/admin`` 에 접속하여 관리자로 로그인합니다.

2. **크롤러 설정 화면 열기**

   왼쪽 메뉴에서 "크롤러"→"웹" 또는 "파일 시스템"을 선택합니다.

3. **새 설정 생성**

   "새로 만들기" 버튼을 클릭합니다.

4. **기본 정보 입력**

   - **이름**: 크롤링 설정 식별명(예: 사내 위키)
   - **URL**: 크롤링 시작 URL(예: ``https://wiki.example.com/``)
   - **간격**: 각 URL에 대한 접근 간격(밀리초)(예: 10000)
   - **스레드 수**: 병렬 크롤링 수(예: 5)
   - **깊이**: 링크를 따라갈 계층 깊이(예: 3)

5. **저장**

   "작성" 버튼을 클릭하여 설정을 저장합니다.

웹 크롤러 설정 예제
---------------------

사내 인트라넷 사이트 크롤링
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    이름: 사내 포털
    URL: http://intranet.example.com/
    크롤링 간격: 1일 1회
    스레드 수: 10
    깊이: 공란(무제한)
    최대 접근 횟수: 10000

공개 웹사이트 크롤링
~~~~~~~~~~~~~~~~~~~~~~~

::

    이름: 제품 사이트
    URL: https://www.example.com/products/
    크롤링 간격: 1주일에 1회
    스레드 수: 5
    깊이: 5
    최대 접근 횟수: 1000

파일 크롤러 설정 예제
--------------------------

로컬 파일 시스템
~~~~~~~~~~~~~~~~~~~~~~~~

::

    이름: 문서 폴더
    URL: file:///home/share/documents/
    크롤링 간격: 1일 1회
    스레드 수: 3
    깊이: 공란(무제한)

SMB/CIFS(Windows 파일 공유)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    이름: 파일 서버
    URL: smb://fileserver.example.com/share/
    크롤링 간격: 1일 1회
    스레드 수: 5
    깊이: 공란(무제한)

.. note::
   SMB3 암호화를 요구하는 서버에 대해서는 :ref:`crawler-smb-encryption` 을 참조하십시오.

인증 정보 설정
--------------

인증이 필요한 사이트나 파일 서버에 접근하는 경우 인증 정보를 설정합니다.

1. 관리 화면에서 "크롤러"→"웹 인증"(파일 서버의 경우는 "파일 인증") 선택
2. "새로 만들기" 클릭
3. 인증 정보 입력:

   ::

       호스트명: wiki.example.com
       포트: 443
       스키마: Basic
       사용자명: crawler_user
       비밀번호: ********

   .. note::
      "스키마"는 Basic / Digest / NTLM / Form 중에서 선택합니다.
      또한 "웹 설정"(파일 인증의 경우는 "파일 크롤링 설정")에서
      대상 크롤링 설정을 반드시 선택하십시오. 인증 정보는 크롤링 설정에
      연결하여 사용됩니다.

4. "작성" 클릭

크롤링 실행
==============

수동 실행
---------

설정한 크롤링을 즉시 실행하는 경우는 "스케줄러" 메뉴에서 크롤링용 작업을 시작합니다.

1. "스케줄러" 메뉴 열기
2. "Default Crawler" 작업 선택
3. "지금 시작" 버튼 클릭
4. 작업 실행 상태 확인

.. note::
   크롤링 설정(웹 / 파일 시스템)의 목록 화면에는 개별 "시작" 버튼이 없습니다.
   크롤링은 스케줄러의 작업 단위로 실행됩니다.
   "Default Crawler" 작업은 활성화된 모든 크롤링 설정을 대상으로 실행됩니다.

.. note::
   한 번의 작업 실행 중에 웹과 파일 시스템의 크롤링 설정은 하나씩 5초 간격으로 시작됩니다.
   데이터 스토어의 크롤링 설정도 이와는 별도로 같은 방식으로 시작됩니다.
   동시에 실행할 수 있는 설정 수는 [시스템 > 일반]의 "동시 크롤러 설정"(기본값: 5)에서 지정하며,
   웹과 파일 시스템을 합친 것과 데이터 스토어에 각각 적용됩니다.
   그 수에 도달해 있는 동안에는 실행 중인 설정이 끝나기를 기다렸다가 다음 설정을 시작합니다.
   설정이 많으면 모든 설정이 실행되기까지 시간이 걸립니다.

.. note::
   한 번의 작업 실행이 불러오는 크롤링 설정은 웹, 파일 시스템, 데이터 스토어 각각에서
   정렬 순서(보통 이름순)의 처음부터 최대 100건입니다
   (``page.web.config.max.fetch.size`` , ``page.file.config.max.fetch.size`` ,
   ``page.data.config.max.fetch.size`` 의 기본값).
   이 값들은 페이지당 건수가 아니라 불러오는 설정 총수의 상한입니다.
   설정 수가 상한에 도달하면 상한을 넘는 설정은 크롤링되지 않으며, 크롤러 로그 ``fess-crawler.log`` 에 WARN이 한 줄 출력됩니다(크롤러 프로세스마다 키별로 한 번). 불러온 설정 수가 상한과 같아진 시점에 출력되므로, 설정이 정확히 100건일 때도 출력됩니다. 출력 예: ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.``
   100건을 넘는 설정을 만드는 경우에는 ``fess_config.properties`` 에서 이 값들을 늘리십시오
   (변경 후에는 |Fess| 를 재시작해야 합니다).

스케줄 실행
----------------

정기적으로 크롤링을 실행하는 경우:

1. "스케줄러" 메뉴 열기
2. "Default Crawler" 작업 선택
3. 스케줄 표현식 설정(Cron 형식)

   ::

       # 매일 오전 2시에 실행
       0 2 * * *

       # 매시간 0분에 실행
       0 * * * *

       # 월요일부터 금요일까지 오후 6시에 실행
       0 18 * * 1-5

4. "갱신" 클릭

.. note::
   |Fess| 의 스케줄러는 cron4j 형식의 스케줄 표현식을 사용합니다.
   필드는 "분 시 일 월 요일"의 5개이며, Quartz와 같은 초 필드나
   ``?`` 는 사용하지 않습니다. 요일은 ``0`` (일요일) ~ ``6`` (토요일)로 지정합니다.

크롤링 상태 확인
------------------

실행 중인 크롤링 상태 확인:

1. "스케줄러" 메뉴 열기
2. 실행 중인 작업 확인
3. 로그에서 세부 정보 확인:

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      위 경로는 RPM/DEB 패키지 설치 시의 경로입니다. ZIP 배포의 경우 ``logs/`` 디렉터리에 로그가 위치합니다.

기본 설정 항목
================

크롤링 대상 제한
------------------

URL 패턴에 의한 제한
~~~~~~~~~~~~~~~~~~~~~

특정 URL 패턴만 크롤링 대상으로 하거나 제외할 수 있습니다.

**포함할 URL 패턴(정규 표현식):**

::

    # /docs/ 하위만 크롤링
    https://example\.com/docs/.*

**제외할 URL 패턴(정규 표현식):**

::

    # 특정 디렉터리 제외
    .*/admin/.*
    .*/private/.*

    # 특정 파일 확장자 제외
    .*\.(jpg|png|gif|css|js)$

깊이 제한
~~~~~~~~~~

링크를 따라갈 계층 깊이 제한:

- **0**: 시작 URL만
- **1**: 시작 URL과 거기서 링크된 페이지
- **공란(미설정)**: 무제한(모든 링크 따라가기)

.. note::
   관리 화면의 "깊이" 필드에는 ``0`` 이상의 정수만 입력할 수 있습니다.
   무제한으로 하려면 필드를 공란으로 두십시오
   (내부적으로는 ``-1`` 로 처리되며, 무제한을 의미합니다).

최대 접근 횟수
~~~~~~~~~~~~~~

크롤링할 페이지 수의 상한:

::

    최대 접근 횟수: 1000

1000페이지까지 크롤링한 후 중지합니다. 필드를 공란으로 두면 무제한(상한 없음)이 됩니다.

병렬 크롤링 수(스레드 수)
--------------------------

동시에 크롤링할 URL 수를 지정합니다.

.. list-table:: 권장 스레드 수
   :header-rows: 1
   :widths: 40 30 30

   * - 환경
     - 권장값
     - 설명
   * - 소규모 사이트(~1만 페이지)
     - 3~5
     - 대상 서버 부하 억제
   * - 중규모 사이트(1만~10만 페이지)
     - 5~10
     - 균형 잡힌 설정
   * - 대규모 사이트(10만 페이지 이상)
     - 10~20
     - 고속 크롤링 필요
   * - 파일 서버
     - 3~5
     - 파일 I/O 부하 고려

.. warning::
   스레드 수를 너무 많이 늘리면 크롤링 대상 서버에 과도한 부하를 줍니다.
   적절한 값을 설정하십시오.

.. note::
   신규 생성 시 기본 스레드 수는 웹 크롤러가 ``1``, 파일 크롤러가 ``5`` 입니다.
   또한 요청 간격(간격)의 기본값은 웹 크롤러가 ``10000`` 밀리초, 파일 크롤러가 ``1000`` 밀리초입니다.

   각 스레드는 URL을 하나 처리할 때마다 간격만큼 대기합니다. 따라서 웹 크롤러의 기본값(스레드 1개,
   10000밀리초)에서는 1시간에 처리할 수 있는 URL이 많아야 약 360건입니다. 수천 페이지 이상의
   사이트를 크롤링하는 경우에는 대상 서버의 부하를 고려하여 스레드 수를 늘리거나 간격을
   줄이십시오.

크롤링 간격
------------

크롤링을 실행할 빈도를 지정합니다.

::

    # 시간 지정
    크롤링 간격: 3600000  # 밀리초(1시간)

    # 또는 스케줄러에서 설정
    0 2 * * *  # 매일 오전 2시

크롤링 순서
------------

크롤링 설정의 설정 파라미터에 ``config.crawl.order``\ 를 지정하면 큐에서 URL을 꺼내는 순서를 변경할 수
있습니다. 값에는 다음 컴포넌트 이름을 지정합니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 값
     - 가져오는 순서
   * - ``sequentialUrlQueueOrder``
     - 가중치 내림차순, 그 다음 발견 순서 (기본값)
   * - ``randomUrlQueueOrder``
     - 무작위 (시드는 세션별로 고정)
   * - ``depthFirstUrlQueueOrder``
     - 가장 깊은 URL 먼저
   * - ``newestFirstUrlQueueOrder``
     - 가장 최근에 발견된 URL 먼저
   * - ``weightFirstUrlQueueOrder``
     - 가중치 내림차순만 (동점은 검색 엔진에 맡김)

기본적으로 가중치는 균일하므로, 사용자 지정 ``UrlQueueWeigher``\ 를 설치하지 않는 한 모든 항목이
동점이 되어 ``sequentialUrlQueueOrder``\ 는 사실상 발견 순서로 동작합니다.
``sequentialUrlQueueOrder``\ 는 가중치를 첫 번째 정렬 키로 사용하므로, weigher를 설치하면
``config.crawl.order``\ 를 설정하지 않아도 가져오는 순서가 바뀝니다.
``weightFirstUrlQueueOrder``\ 와의 차이는 동점 항목의 처리뿐이며, 가중치가 부여된 대량의 큐에서
가중치만으로 다음 대상을 정하고 싶을 때 선택합니다.

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder``\ 는 엄밀한 깊이 우선 탐색이 아닙니다. 크롤러는 URL을 일괄로 가져와
모두 처리한 후 다음 일괄을 가져오므로, 처리 중에 발견된 더 깊은 URL은 다음 일괄로 넘어갑니다.
전체 큐가 한 일괄에 들어갈 정도의 크롤링에서는 어떤 순서를 지정하더라도 계층별로 가져옵니다.

확인할 수 없는 컴포넌트 이름을 지정하면 경고를 로그에 출력하고 기본 순서로 동작합니다.

.. note::
   이전 버전의 ``config.crawl.order=sequential`` 및 ``config.crawl.order=random`` 값도 그대로 사용할 수 있습니다.

URL 대소문자 구분 안 함
-------------------------

``/Docs/Index.html``\ 과 ``/docs/index.html``\ 처럼 대소문자만 다른 URL에 같은 페이지를 반환하는 서버가 있습니다. 기본적으로 |Fess|\ 는 이를 서로 다른 URL로 취급하여 각각 별도의 문서로 색인합니다.

15.11부터 웹 크롤링 설정 또는 파일 크롤링 설정의 "설정 파라미터"에 다음을 지정하면 이를 하나의 URL로 취급합니다.

::

    config.url.ignore.case=true

기본값은 ``false``\ 입니다. ``true``\ 로 하면 |Fess|\ 는 크롤링 큐에 넣는 모든 URL(시작 URL(경로), 페이지 내 링크, 디렉터리의 하위 항목, 리다이렉트 대상)의 스킴, 호스트, 경로를 소문자로 변환합니다. 대소문자만 다른 URL은 하나의 URL로 합쳐지고 하나의 문서가 됩니다. 사용자 정보, 쿼리 문자열, 프래그먼트는 변환하지 않습니다. 또한 이 크롤링 설정에서는 robots.txt의 ``Allow:``\ 와 ``Disallow:``\ 도 대소문자를 구분하지 않고 비교합니다.

.. warning::
   Windows 파일 공유나 IIS처럼 URL의 대소문자를 구분하지 않는 서버에만 사용하십시오. 대소문자를 구분하는 서버에서는 소문자로 변환한 URL이 존재하지 않아 가져오지 못할 수 있습니다.

다음 사항에 주의하십시오.

- URL 필터(대상 URL/제외 URL), 경로 매핑, 라벨의 정규 표현식, ``url`` 필드에는 소문자로 변환한 URL이 전달됩니다. 패턴은 소문자로 작성하십시오.
- 퍼센트 인코딩된 비 ASCII 문자는 변환하지 않습니다. ``s3:``\ 와 ``gcs:`` URL은 오브젝트 키가 대소문자를 구분하므로 변환하지 않습니다.
- 대소문자가 섞인 URL로 이미 색인된 문서는 변환되지 않습니다. 관리 화면의 검색 화면(시스템 정보 > 검색)에서 삭제한 후 다시 크롤링하십시오.
- 데이터 스토어 크롤링은 대상이 아닙니다. 데이터 스토어 크롤링의 ``url``\ 을 변환하려면 데이터 스토어 설정의 스크립트를 사용하십시오.

파일 크기 설정
====================

크롤링할 파일 크기의 상한을 설정할 수 있습니다.

가져올 파일 크기 상한
----------------------------

크롤러 설정의 "설정 파라미터"에 다음을 추가:

::

    client.maxContentLength=10485760

10MB까지의 파일은 콘텐츠를 가져옵니다. 기본값은 제한 없음이지만 다음 절의 상한도 적용됩니다.

.. note::
   큰 파일을 크롤링하는 경우 메모리 설정도 조정하십시오.
   자세한 내용은 :doc:`setup-memory` 을 참조하십시오.

인덱싱할 파일 크기 상한
------------------------------------

파일 종류별로 인덱싱할 크기의 상한을 설정할 수 있습니다.

**기본값:**

- HTML 파일: 2.5MB
- 기타 파일: 10MB

변경하려면 ``fess_config.properties`` 에 다음 키를 설정합니다. 두 키 모두 기본값은 비어 있으며, 이 경우 ``app/WEB-INF/classes/crawler/contentlength.xml`` 의 값이 사용되므로 해당 파일을 편집할 필요가 없습니다.

- ``crawler.document.max.content.length`` : 파일 또는 페이지의 최대 크기(바이트, 비어 있으면 10485760). ``text/html`` (2621440)처럼 자체 항목이 있는 MIME 타입은 그 항목을 유지합니다.
- ``crawler.document.max.content.length.mimetypes`` : MIME 타입별 최대 크기(바이트)이며, 한 줄에 ``mimetype=bytes`` 를 하나씩 지정합니다. ``contentlength.xml`` 의 항목보다 우선합니다.

**사용자 지정 예제 (전체 20MB, HTML 5MB, PDF 50MB):**

::

    crawler.document.max.content.length=20971520
    crawler.document.max.content.length.mimetypes=\
    text/html=5242880\n\
    application/pdf=52428800

.. note::
   이 두 키를 읽는 것은 ``org.codelibs.fess.crawler.helper.FessContentLengthHelper`` 클래스이며, |Fess| 의 ``contentlength.xml`` 은 ``contentLengthHelper`` 에 이 클래스를 지정합니다. ``ContentLengthHelper`` 를 지정한 자체 복사본을 사용하는 경우 이 키는 무시됩니다.

.. warning::
   처리할 파일 크기를 늘리는 경우 크롤러의 메모리 설정도 늘리십시오.

.. note::
   문서에서 추출한 텍스트가 약 37MB를 초과하면(매우 큰 Excel 파일 등) 기본 상한에 따라 텍스트가 잘리거나 문서가 건너뛰어집니다.
   상한을 올리는 방법은 `매우 큰 추출 텍스트의 상한 올리기`_ 를 참조하십시오. 이 설정은 ``opensearch.yml`` 이 아니라 OpenSearch의 JVM 시스템 프로퍼티입니다.

최대 크기를 초과하는 파일
-------------------------

웹 크롤링과 파일 크롤링은 최대 크기를 초과하는 파일이나 페이지를 콘텐츠 없이 해당 권한을 붙여 색인하므로, 이름으로 검색할 수 있습니다. 크롤러 로그에 경고( ``The content is over the maximum length`` )를 출력하며 장애 URL로는 기록하지 않습니다. 이러한 파일을 장애 URL로 기록하고 색인하지 않으려면 ``fess_config.properties`` 에 다음 키를 설정합니다:

::

    crawler.ignore.max.content.length.exception=false

- 최대 크기를 초과하는 사이트맵은 어느 값이든 실패입니다. 데이터 스토어 크롤링은 이 키를 사용하지 않습니다.
- 콘텐츠 없이 색인된 문서는 파일이 변경될 때까지 다시 읽지 않습니다. 상한을 올린 뒤에는 일반 화면의 "최종 갱신 일시 확인"을 비활성화하고 한 번 크롤링하십시오.

매우 큰 추출 텍스트의 상한 올리기
=================================

개요
----

OpenSearch는 JSON 문서 안의 50,000,000자를 초과하는 문자열을 읽을 수 없습니다.
크롤러는 문서에서 추출한 텍스트를 base64 문자열(UTF-8 텍스트의 4/3배 크기)로 크롤링 데이터 인덱스에 저장하므로,
추출 텍스트가 약 37MB 이상이 되면(매우 큰 Excel 파일 등) 이 상한에 도달합니다.
멀티바이트 텍스트는 UTF-8에서 한 글자가 3바이트이므로 더 적은 글자 수로 상한에 도달합니다.

기본적으로 |Fess| 는 다음과 같이 상한 범위 안에서 동작합니다:

- Tika 추출기(Office 문서, 아카이브, 텍스트)는 추출 텍스트를 UTF-8 기준 36,000,000바이트에서 자릅니다( ``crawler.document.tika.max.text.bytes`` ). 그 지점까지의 텍스트는 인덱싱되고 경고가 로그에 기록됩니다.
- 웹 크롤링과 파일 크롤링은 37,000,000바이트를 초과하는 크롤링 데이터를 저장하지 않습니다( ``crawler.data.max.bytes`` ). 경고가 로그에 기록되고 해당 문서는 인덱싱되지 않습니다.
- OpenSearch가 읽을 수 없는 크롤링 데이터가 이미 저장되어 있으면 인덱스 갱신 처리가 경고를 기록하고 삭제하므로, 문서 한 건 때문에 크롤링이 멈추지 않습니다.

상한 올리기
-----------

더 큰 텍스트를 인덱싱하려면 다음 네 가지 설정을 함께 올립니다. 예시는 상한을 100MB(104857600)로 설정합니다.

1. **OpenSearch**: OpenSearch의 ``config/jvm.options`` (또는 환경 변수 ``OPENSEARCH_JAVA_OPTS`` . 컨테이너의 경우 compose 파일 등)에 다음 줄을 추가하고 모든 OpenSearch 노드를 재시작합니다. 이것은 JVM 시스템 프로퍼티이며 ``opensearch.yml`` 에 적으면 ``unknown setting`` 오류로 OpenSearch가 시작되지 않습니다.

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **크롤러 프로세스**: 크롤러도 데이터를 다시 읽으므로 ``fess_config.properties`` 의 ``jvm.crawler.options`` 에 같은 옵션을 추가합니다(:doc:`setup-memory` 참조). 값의 다른 기본 옵션은 유지하고 ``-Xmx`` 도 함께 올리십시오.

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``crawler.data.max.bytes``: ``fess_config.properties`` 에 설정합니다.

   ::

       crawler.data.max.bytes=74000000

4. ``crawler.document.tika.max.text.bytes``: 마찬가지로 ``fess_config.properties`` 에 설정합니다. 예를 들어 매우 큰 Excel 파일은 zip 폭탄(텍스트가 10,000,000자를 넘고 파일 바이트 크기의 2배도 넘는 경우, :doc:`crawler-advanced` 참조)으로 판단되어 텍스트의 처음 1,000,000자만 인덱싱될 수 있으므로, ``crawler.document.tika.max.compression.ratio`` (기본값: ``2``)도 함께 올리십시오.

   ::

       crawler.document.tika.max.text.bytes=72000000
       crawler.document.tika.max.compression.ratio=100

설정값 정하는 방법
------------------

base64에서는 n바이트가 4 * ceil(n / 3) 문자가 되므로 다음 대소 관계를 유지하십시오:

``crawler.document.tika.max.text.bytes`` < ``crawler.data.max.bytes`` <= ( ``opensearch.xcontent.string.length.max`` 값) * 3/4

100MB 예시에서는 104857600 * 3/4 = 78,643,200이므로 ``crawler.data.max.bytes`` 를 74,000,000, ``crawler.document.tika.max.text.bytes`` 를 72,000,000으로 하면 메타데이터를 위한 여유가 남습니다.
``opensearch.xcontent.string.length.max`` 의 값은 2,147,483,647까지의 정수입니다.

.. warning::
   OpenSearch는 이러한 문서를 파싱할 때마다 상한 크기의 문자열을 메모리에 보관하며 크롤러도 마찬가지이므로, OpenSearch와 크롤러의 힙도 함께 늘리십시오.
   문서를 인덱싱할 때도 같은 상한이 적용되므로 인덱싱되는 추출 텍스트도 그 범위에 들어와야 합니다.
   크롤링 대상 파일 크기의 상한은 별도의 설정입니다( `인덱싱할 파일 크기 상한`_ 참조).

단어 길이 제한
==============

개요
----

영숫자만으로 이루어진 긴 문자열이나 연속된 기호는 인덱스 크기 증가나 성능 저하를 유발합니다.
따라서 |Fess| 에서는 기본적으로 다음과 같은 제한을 두고 있습니다:

- **연속된 영숫자**: 20자까지
- **연속된 기호**: 10자까지

설정 방법
---------

``fess_config.properties`` 를 편집합니다.

**기본 설정:**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**예: 제한을 완화하는 경우**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   상한을 넘는 반각 영숫자의 연속은 처음부터 상한 글자 수까지만 인덱스에 등록됩니다.
   따라서 기본값 ``20`` 에서는 예를 들어 34자 단어를 전체로 지정하여 검색해도 일치하지 않을 수 있습니다.
   긴 영숫자 문자열을 전체로 검색해야 하는 경우(예: 일련 번호, 토큰, 긴 복합어, 긴 클래스 이름 등)
   이 값을 크게 설정하고 다시 크롤링하십시오. 단, 인덱스 크기가 증가합니다.

프록시 설정
==============

개요
----

인트라넷 내부에서 외부 사이트를 크롤링하는 경우 방화벽에 의해 차단될 수 있습니다.
이 경우 프록시 서버를 통해 크롤링합니다.

설정 방법
---------

관리 화면의 크롤링 설정에서 "설정 파라미터"에 다음을 추가합니다.

**기본 프록시 설정:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**인증이 필요한 프록시:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**SOCKS5 프록시 (15.10 이후):**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- ``client.socksProxyHost``\ 와 ``client.socksProxyPort``\ 를 모두 지정하십시오. 둘 중 하나만 지정하면 크롤러는 프록시를 사용하지 않고 직접 연결합니다.
- SOCKS 프록시는 인증 없이 사용합니다.
- 사이트의 호스트 이름은 크롤러가 직접 이름 해석을 하고 프록시에는 IP 주소를 전달합니다. 따라서 프록시 쪽에서만 이름 해석이 가능한 호스트 이름은 연결에 실패합니다.
- 기본 HTTP 클라이언트(HttpClient 5)에 적용됩니다. 15.9 이전 버전은 이 키를 무시하고 직접 연결합니다.

**특정 호스트를 프록시에서 제외:**

프록시에서 제외할 호스트는 크롤링 설정의 설정 파라미터가 아닌 JVM 시스템 프로퍼티로 설정합니다.
Linux / macOS에서는 ``fess.in.sh`` 등에서 환경 변수 ``FESS_NON_PROXY_HOSTS`` 를 설정하십시오.

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

Windows에서는 다음 줄을 ``bin\fess.in.bat`` 끝에 추가하십시오. 값에 ``|`` 가 포함되어 있으므로 따옴표로 묶습니다.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|127.0.0.1|*.example.com"

|Fess| 를 Windows 서비스로 실행하는 경우에는 변경 후 ``bin\service.bat remove`` 와 ``bin\service.bat install`` 을 실행하여 다시 등록합니다.

모든 크롤링 설정에 공통인 프록시 설정
--------------------------------------

개별 크롤링 설정에서 프록시를 지정하지 않은 경우에 적용되는 크롤러 공통 프록시를
``fess_config.properties`` 에서 설정할 수 있습니다.

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

이 설정은 크롤러가 대상으로 하는 모든 크롤링 설정에 적용됩니다
(크롤링 설정 측에서 ``client.proxyHost`` / ``client.proxyPort`` 를 지정한 경우는
해당 크롤링 설정의 값이 우선됩니다).

시스템 전체(JVM) 프록시 설정
------------------------------

크롤러뿐만 아니라 SSO나 LLM 연동 등 |Fess| 의 모든 HTTP 통신을 프록시 경유로
하려면 ``fess.in.sh`` (Linux/Mac) 또는 ``fess.in.bat`` (Windows) 에서
환경 변수를 설정합니다. 이 값들은 JVM 시스템 프로퍼티
(``-Dhttp.proxyHost`` 등)로 변환됩니다.

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

Windows 에서는 ``export`` 대신 ``set`` 을 사용합니다. 시작 스크립트에 작성하는 경우에는 프록시를 설정하는 부분보다 앞에 추가하십시오.

.. code-block:: bat

    set FESS_PROXY_HOST=proxy.example.com
    set FESS_PROXY_PORT=8080

Windows에서 프록시에서 제외할 호스트를 지정하는 방법은 위의 "특정 호스트를 프록시에서 제외"를 참조하십시오.

.. note::
   ``FESS_PROXY_HOST`` / ``FESS_PROXY_PORT`` 는 HTTP와 HTTPS 양쪽에 적용됩니다.
   셸의 ``http_proxy`` / ``https_proxy`` / ``no_proxy`` 환경 변수는 JVM에서
   참조되지 않으므로, 이들을 설정해도 효과가 없습니다.

robots.txt 설정
=================

개요
----

robots.txt는 크롤러에 대해 크롤링 가부를 지시하는 파일입니다.
|Fess| 는 기본적으로 robots.txt를 준수합니다.
``Allow:`` 와 ``Disallow:`` 규칙 외에 ``Crawl-delay`` 행도 준수하며, 15.10부터는 ``Request-rate`` 행과 ``Visit-time`` 행도 준수합니다(:doc:`rate-limiting` 참조).

설정 방법
---------

robots.txt를 무시하는 경우 ``fess_config.properties`` 를 편집합니다.

::

    crawler.ignore.robots.txt=true

이 프로퍼티의 기본값은 ``false`` 이며, |Fess| 는 robots.txt를 준수합니다.
``true`` 로 설정하면 robots.txt를 무시합니다.

.. warning::
   외부 사이트를 크롤링하는 경우 robots.txt를 준수하십시오.
   무시하면 서버에 과도한 부하를 주거나 이용 약관을 위반할 수 있습니다.

robots 메타 태그와 X-Robots-Tag 헤더
------------------------------------

|Fess| 는 HTML 페이지의 robots 메타 태그( ``<meta name="robots" content="noindex">`` )나 ``X-Robots-Tag`` 응답 헤더로 지정된 robots 지시문도 따릅니다.

- ``noindex`` : 문서를 색인하지 않습니다.
- ``nofollow`` : 페이지의 링크를 따라가지 않습니다.
- ``none`` : ``noindex`` 와 ``nofollow`` 를 모두 지정한 것과 같습니다.

HTML 페이지에서는 메타 태그와 헤더를 모두 읽습니다. PDF나 Office 파일 등 HTML이 아닌 문서에는 메타 태그가 없으므로, 15.10부터는 ``X-Robots-Tag`` 헤더에 ``noindex`` 또는 ``none`` 이 있으면 색인하지 않습니다.

값은 지시문 단위로 읽습니다.

- 지시문은 ``noindex, nofollow`` 처럼 쉼표로 구분합니다. 각 지시문은 대소문자와 앞뒤 공백을 구분하지 않고 전체로 비교합니다. 따라서 ``max-image-preview:none`` 이나 ``unavailable_after: ...`` 처럼 값을 갖는 지시문은 ``none`` 이나 ``noindex`` 로 간주되지 않습니다.
- ``googlebot: noindex`` 처럼 이름과 콜론으로 시작하는 값은 특정 크롤러를 위한 규칙으로 간주되어 값 전체가 무시됩니다. |Fess| 의 이름을 붙인 규칙도 읽지 않으므로, 지시문은 이름을 붙이지 말고 쓰십시오.
- HTML 페이지에서는 공백만으로 구분한 지시문( ``noindex nofollow`` )도 읽습니다.

페이지가 색인하지 않도록 요청하기 전에 색인된 문서는 크롤링으로 삭제되지 않습니다. 검색 결과에서 없애려면 검색 목록(관리 화면)에서 삭제하십시오.

robots 메타 태그와 ``X-Robots-Tag`` 헤더를 무시하려면 ``fess_config.properties`` 에 다음 프로퍼티를 설정합니다(기본값은 ``false`` ).

::

    crawler.ignore.robots.tags=true

특정 크롤링 설정에서만 무시하려면 그 설정의 "설정 파라미터"에 ``config.ignore.robots.tags=true`` 를 추가합니다. 이 값이 프로퍼티보다 우선하므로, 프로퍼티가 ``true`` 여도 ``config.ignore.robots.tags=false`` 를 지정한 크롤링 설정에서는 지시문을 따릅니다.

User-Agent 설정
=================

크롤러의 User-Agent를 변경할 수 있습니다.

웹 크롤러의 경우
----------------

웹 크롤러에는 전용 "사용자 에이전트" 필드가 있습니다.
크롤링 설정 편집 화면에서 "사용자 에이전트" 필드에 값을 입력하십시오.

::

    사용자 에이전트: MyCompanyCrawler/1.0

.. note::
   웹 크롤링 설정에서는 "설정 파라미터"에 ``client.userAgent`` 를 지정해도
   전용 "사용자 에이전트" 필드의 값으로 덮어써집니다.
   웹 크롤러에서는 반드시 전용 필드를 사용하십시오.

파일 크롤러 등의 경우
----------------------

전용 사용자 에이전트 필드가 없는 크롤러에서는
크롤링 설정의 "설정 파라미터"에 추가하여 지정합니다.

::

    client.userAgent=MyCompanyCrawler/1.0

인코딩 설정
====================

크롤링 데이터 인코딩
--------------------------------

``fess_config.properties`` 에서 설정:

::

    crawler.crawling.data.encoding=UTF-8

파일명 인코딩
----------------------------

파일 시스템의 파일명 인코딩:

::

    crawler.document.file.name.encoding=

문서 문자 코드 판정
----------------------

**HTML(웹 크롤링):**

페이지의 ``<meta>`` 에 문자 코드( ``charset`` ) 지정이 있으면 그것을 사용합니다. ``<meta>`` 는 페이지 앞부분 2048바이트(기본값)에서 찾습니다.
``<meta>`` 지정이 없을 때는 HTTP ``Content-Type`` 의 ``charset`` 을 단서로 삼아 앞부분 바이트열로 문자 코드를 판정합니다.
``Content-Type`` 의 ``charset`` 은 바이트열과 어긋날 때는 채택되지 않습니다.

``<meta>`` 지정은 BOM보다 우선합니다. UTF-8 BOM이 있는 페이지에 Shift_JIS ``<meta>`` 가 쓰여 있는 경우처럼
둘이 어긋나 있으면 ``<meta>`` 의 문자 코드로 읽기 때문에 문자가 깨집니다. ``<meta>`` 를 실제 문자 코드에 맞추십시오.

**Markdown:**

Markdown( ``.md`` )은 문자 코드를 판정하지 않습니다. BOM(UTF-8, UTF-16, UTF-32)이 있으면 그에 따르고, 없으면 ``markdownExtractor`` 의
``encoding`` (기본값은 ``UTF-8`` )으로 읽습니다. 그래서 Shift_JIS나 EUC-JP 등 UTF-8 이외의 Markdown은 ``encoding`` 을 설정하지 않으면 문자가 깨집니다
(같은 내용의 ``.txt`` 파일은 판정되어 읽을 수 있습니다). ``encoding`` 은 ``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml`` 을
다음 내용으로 생성하여 설정합니다.

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
            "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
            <include path="crawler/container.xml" />
            <component name="markdownExtractor"
                    class="org.codelibs.fess.crawler.extractor.impl.MarkdownExtractor">
                    <property name="encoding">Shift_JIS</property>
            </component>
    </components>

``encoding`` 은 모든 Markdown에 같은 값이 사용됩니다. 문자 코드가 다른 Markdown이 섞여 있는 경우에는 UTF-8로 통일하십시오.

크롤링 문제 해결
================================

크롤링이 시작되지 않음
----------------------

**확인 사항:**

1. 스케줄러가 활성화되어 있는지 확인

   - "스케줄러" 메뉴에서 "Default Crawler" 작업이 활성화되어 있는지 확인

2. 크롤링 설정이 활성화되어 있는지 확인

   - 크롤링 설정 목록에서 대상 설정이 활성화되어 있는지 확인

3. 로그 확인

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

크롤링이 중간에 중지됨
------------------------

**가능한 원인:**

1. **메모리 부족**

   - ``fess-crawler.log`` 에 ``OutOfMemoryError`` 가 없는지 확인
   - 크롤러 메모리 늘리기(자세한 내용은 :doc:`setup-memory`)

2. **네트워크 오류**

   - 타임아웃은 크롤링 설정의 "설정 파라미터"에서 조정합니다.

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` 은 접속 확립 타임아웃, ``client.soTimeout`` 은
     데이터 수신 타임아웃이며, 모두 단위는 밀리초입니다.

3. **크롤링 대상 오류**

   - 404 오류가 빈번하게 발생하지 않는지 확인
   - 로그에서 오류 세부 정보 확인

특정 페이지가 크롤링되지 않음
------------------------------

**확인 사항:**

1. **URL 패턴 확인**

   - 제외 URL 패턴에 해당하지 않는지 확인

2. **robots.txt 확인**

   - 대상 사이트의 ``/robots.txt`` 확인

3. **인증 확인**

   - 인증이 필요한 페이지의 경우 인증 설정 확인

4. **깊이 제한**

   - 링크 계층이 깊이 제한을 초과하지 않는지 확인

5. **최대 접근 횟수**

   - 최대 접근 횟수에 도달하지 않았는지 확인

크롤링이 느림
--------------

**대책:**

1. **스레드 수 늘리기**

   - 병렬 크롤링 수 늘리기(단, 대상 서버 부하 주의)

2. **불필요한 URL 제외**

   - 이미지나 CSS 파일 등을 제외 URL 패턴에 추가

3. **타임아웃 설정 조정**

   - 응답이 느린 사이트의 경우 타임아웃을 짧게 설정

4. **크롤러 메모리 늘리기**

   - 자세한 내용은 :doc:`setup-memory`

모범 사례
==================

크롤링 설정 권장 사항
----------------------

1. **적절한 스레드 수 설정**

   대상 서버에 과도한 부하를 주지 않도록 적절한 스레드 수를 설정합니다.

2. **URL 패턴 최적화**

   불필요한 파일(이미지, CSS, JavaScript 등)을 제외하여
   크롤링 시간을 단축하고 인덱스 품질을 향상시킵니다.

3. **깊이 제한 설정**

   사이트 구조에 맞게 적절한 깊이를 설정합니다.
   깊이 필드를 공란(무제한)으로 두는 것은 사이트 전체를 크롤링하는 경우에만 하십시오.

4. **최대 접근 횟수 설정**

   예상치 못하게 많은 페이지를 크롤링하지 않도록 상한을 설정합니다.

5. **크롤링 간격 조정**

   업데이트 빈도에 맞게 적절한 간격을 설정합니다.

   - 자주 업데이트되는 사이트: 1시간~수 시간마다
   - 업데이트가 적은 사이트: 1일~1주일마다

스케줄 설정 권장 사항
--------------------------

1. **야간 실행**

   서버 부하가 낮은 시간대(예: 새벽 2시)에 실행합니다.

2. **중복 실행 방지**

   이전 크롤링이 완료된 후 다음 크롤링을 시작하도록 설정합니다.

3. **오류 시 알림**

   크롤링 실패 시 이메일 알림을 설정합니다.

참고 정보
=========

- :doc:`crawler-advanced` - 크롤러 고급 설정
- :doc:`crawler-thumbnail` - 썸네일 설정
- :doc:`setup-memory` - 메모리 설정
- :doc:`admin-logging` - 로그 설정
- :doc:`datastore/ds-overview` - 데이터 스토어 크롤링 개요(데이터베이스 등 기타 데이터 소스)
- :doc:`datastore/ds-database` - 데이터베이스 크롤링 설정
- :doc:`rank-fusion` - 하이브리드 검색과 Rank Fusion
- :doc:`../admin/webconfig-guide`
- :doc:`../admin/fileconfig-guide`
- :doc:`../admin/dataconfig-guide`
- :doc:`datastore/index`
- :doc:`search-basic`
