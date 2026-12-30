========================
크롤러 고급 설정
========================

개요
====

본 가이드에서는 |Fess| 크롤러의 고급 설정에 대해 설명합니다.
기본적인 크롤러 설정에 대해서는 :doc:`crawler-basic` 을 참조하십시오.

.. warning::
   본 페이지의 설정은 시스템 전체에 영향을 미칠 수 있습니다.
   설정을 변경할 때는 충분히 테스트를 수행한 후 운영 환경에 적용하십시오.

일반 설정
=========

설정 파일 위치
------------------

크롤러의 상세 설정은 다음 파일에서 수행합니다.

- **메인 설정**: ``/etc/fess/fess_config.properties`` (또는 ``app/WEB-INF/classes/fess_config.properties``)
- **콘텐츠 길이 설정**: ``app/WEB-INF/classes/crawler/contentlength.xml``
- **컴포넌트 설정**: ``app/WEB-INF/classes/crawler/container.xml``

.. _config-env-override:

설정 덮어쓰기(JVM 옵션과 환경 변수)
-----------------------------------

``fess_config.properties`` 의 설정은 파일을 편집하지 않고도 시작할 때 JVM 옵션이나 환경 변수로 덮어쓸 수 있습니다. ``system.properties`` 의 설정도 같은 방법으로 지정할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - 대상
     - JVM 옵션
     - 환경 변수
   * - ``fess_config.properties`` 의 키
     - ``-Dfess.config.<key>=value``
     - ``FESS_CONFIG_<KEY>``
   * - ``system.properties`` 의 키
     - ``-Dfess.system.<key>=value``
     - ``FESS_SYSTEM_<KEY>``
   * - ``tomcat_config.properties`` 의 키 ``tomcat.<name>``
     - ``-Dfess.tomcat.<name>=value``
     - ``FESS_TOMCAT_<NAME>``

환경 변수의 이름은 접두사(``FESS_CONFIG_`` 또는 ``FESS_SYSTEM_``)에 키를 대문자로 바꾼 것을 붙이고, 영문자와 숫자 이외의 문자는 모두 ``_`` 로 바꾼 것입니다. 예를 들어 ``http.proxy.password`` 는 ``FESS_CONFIG_HTTP_PROXY_PASSWORD``, ``rag.llm.gemini.api.key`` 는 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY``, ``rag.llm.name`` 은 ``FESS_SYSTEM_RAG_LLM_NAME`` 이 됩니다.

- ``fess_config.properties`` 의 키는 ``-D`` 옵션, 환경 변수, ``fess_config.properties``, |Fess| 에 포함된 기본값 순으로 읽습니다.
- ``system.properties`` 의 키는 ``system.properties`` 에 값이 있으면(관리 화면의 "시스템 > 일반"에서 설정한 값 포함) 그 값을 사용합니다. ``-D`` 옵션과 환경 변수는 ``system.properties`` 에 값이 없을 때만 적용되며, ``-D`` 옵션이 우선합니다.
- ``tomcat_config.properties`` 의 키는 ``-D`` 옵션, 환경 변수, 파일 순으로 읽습니다. ``tomcat.sessionTimeout`` 의 환경 변수는 ``FESS_TOMCAT_SESSIONTIMEOUT`` 입니다. 이 옵션은 |Fess| 가 시작하는 프로세스의 명령줄에는 전달되지 않습니다.
- 비어 있는 환경 변수는 설정되지 않은 것으로 취급합니다. 값이 빈 ``-D`` 옵션은 설정된 환경 변수를 가리지 않습니다.
- 환경 변수는 크롤러 등 |Fess| 가 시작하는 자식 프로세스에도 상속됩니다.
- ``-D`` 옵션이 적용되지 않는 설정은 환경 변수도 적용되지 않습니다.

비밀번호나 API 키와 같은 비밀 정보는 환경 변수로 전달하십시오. ``-D`` 옵션은 ``ps`` 나 ``docker top`` 에 표시되는 명령줄의 일부이며, |Fess| 가 시작하는 크롤러, 추천, 썸네일, 청크 프로세스의 명령줄에도 반복되어 나타납니다. 비밀 정보를 ``-Dfess.config.*`` 또는 ``-Dfess.system.*`` 옵션으로 전달하면 |Fess| 는 시작할 때 ``fess.log`` 에 경고를 출력합니다. 경고에는 키와 환경 변수의 이름이 포함되고 값은 포함되지 않습니다. 경고 대상은 관리 화면의 "시스템 정보"에서 값이 마스킹되는 비밀 정보 키(예: ``search_engine.password``, ``app.cipher.key``, ``rag.llm.*.api.key``)이며, 값이 빈 옵션은 대상이 아닙니다. SSO 클라이언트 ID(``*.client.id``)는 로그인 리다이렉트의 URL로 전송되며 비밀 정보가 아니므로 경고하지 않습니다. ``FESS_CONFIG_*`` 와 ``FESS_SYSTEM_*`` 변수의 값은 관리 화면의 "시스템 정보"에서 마스킹됩니다.

변수를 설정하는 위치는 |Fess| 를 시작하는 방법에 따라 다릅니다.

- Docker: ``compose.yaml`` 의 ``environment:`` 또는 ``docker run -e`` 로 전달합니다. ``docker inspect`` 는 Docker 소켓을 사용할 수 있는 모든 사용자에게 값을 보여 줍니다.
- RPM / DEB 패키지(systemd): ``/etc/sysconfig/fess`` (DEB는 ``/etc/default/fess``)는 systemd의 ``EnvironmentFile`` 로 읽히므로 ``export`` 없이 ``FESS_CONFIG_<KEY>=value`` 행을 추가합니다. SysV init 스크립트는 정해진 변수 목록만 |Fess| 에 전달하므로, 이 경우에는 ``export FESS_CONFIG_<KEY>=value`` 라고 작성합니다. 파일은 ``root`` 만 읽을 수 있도록 하십시오.

기본 스크립트
--------------------

|Fess| 15.9에서 ``crawler.default.script`` 속성이 제거되었으므로 문서 부스트의 각 규칙은 :doc:`../admin/boostdoc-guide` 화면에서 스크립트 유형을 개별적으로 선택합니다.

HTTP 스레드 풀
------------------

HTTP 크롤러의 스레드 풀 설정입니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.http.thread_pool.size``
     - HTTP 스레드 풀 크기
     - ``0``

::

    # 0일 경우 자동 설정
    crawler.http.thread_pool.size=0

문서 처리 설정
====================

기본 설정
---------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.max.site.length``
     - 사이트 이름 필드의 최대 문자 수
     - ``100``
   * - ``crawler.document.site.encoding``
     - 문서 사이트의 인코딩
     - ``UTF-8``
   * - ``crawler.document.unknown.hostname``
     - 알 수 없는 호스트명의 대체 값
     - ``unknown``
   * - ``crawler.document.use.site.encoding.on.english``
     - 영어 문서에서 사이트 인코딩 사용
     - ``false``
   * - ``crawler.document.append.data``
     - 문서에 데이터 추가
     - ``true``
   * - ``crawler.document.append.filename``
     - 파일명을 문서에 추가
     - ``false``

설정 예
~~~~~~~

::

    crawler.document.max.site.length=100
    crawler.document.site.encoding=UTF-8
    crawler.document.unknown.hostname=unknown
    crawler.document.use.site.encoding.on.english=false
    crawler.document.append.data=true
    crawler.document.append.filename=false

단어 처리 설정
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.max.alphanum.term.size``
     - 영숫자 단어의 최대 길이
     - ``20``
   * - ``crawler.document.max.symbol.term.size``
     - 기호 단어의 최대 길이
     - ``10``
   * - ``crawler.document.duplicate.term.removed``
     - 중복 단어 제거
     - ``false``

설정 예
~~~~~~~

::

    # 영숫자 최대 길이를 50자로 변경
    crawler.document.max.alphanum.term.size=50

    # 기호 최대 길이를 20자로 변경
    crawler.document.max.symbol.term.size=20

    # 중복 단어 제거
    crawler.document.duplicate.term.removed=true

.. note::
   ``max.alphanum.term.size`` 를 크게 하면 긴 ID, 토큰, URL 등을
   완전한 형태로 인덱싱할 수 있지만 인덱스 크기가 증가합니다.

문자 처리 설정
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.space.chars``
     - 공백 문자 정의
     - ``u0009u000A...``
   * - ``crawler.document.fullstop.chars``
     - 마침표 문자 정의
     - ``u002eu06d4...``

설정 예
~~~~~~~

::

    # 기본값(유니코드 문자 포함)
    crawler.document.space.chars=u0009u000Au000Bu000Cu000Du001Cu001Du001Eu001Fu0020u00A0u1680u180Eu2000u2001u2002u2003u2004u2005u2006u2007u2008u2009u200Au200Bu200Cu202Fu205Fu3000uFEFFuFFFDu00B6

    crawler.document.fullstop.chars=u002eu06d4u2e3cu3002

프로토콜 설정
==============

지원 프로토콜
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.web.protocols``
     - 웹 크롤링 프로토콜
     - ``http,https``
   * - ``crawler.file.protocols``
     - 파일 크롤링 프로토콜
     - ``file,smb,smb1,ftp``
   * - ``crawler.crawling.data.encoding``
     - 크롤링 데이터 인코딩
     - ``UTF-8``

웹 크롤링은 ``crawler.web.protocols`` 의 프로토콜만, 파일 크롤링은 ``crawler.file.protocols`` 의 프로토콜만 따라갑니다(두 경우 모두 플러그인이 추가하는 프로토콜을 포함합니다). 이 제한은 시작 URL과 시작 경로뿐 아니라, 문서 안의 링크, 사이트맵의 URL, 리디렉션 대상처럼 크롤링 중에 발견되어 크롤러가 큐에 추가하는 URL에도 적용됩니다. 크롤링 중에 발견된 그 밖의 프로토콜의 URL은 건너뛰며, DEBUG 레벨 로그에만 기록됩니다. 데이터 스토어 크롤링은 대상이 아닙니다.

설정 예
~~~~~~~

::

    crawler.web.protocols=http,https
    crawler.file.protocols=file,smb,smb1,ftp
    crawler.crawling.data.encoding=UTF-8

환경 변수 파라미터
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.data.env.param.key.pattern``
     - 환경 변수 파라미터 키 패턴
     - ``^FESS_ENV_.*``

::

    # FESS_ENV_로 시작하는 환경 변수를 크롤링 설정에서 사용 가능
    crawler.data.env.param.key.pattern=^FESS_ENV_.*

데이터 시리얼라이저
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.data.serializer``
     - 크롤링 데이터의 직렬화 방식
     - ``kryo``

::

    crawler.data.serializer=kryo

robots.txt 설정
===============

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.ignore.robots.txt``
     - robots.txt 무시
     - ``false``
   * - ``crawler.ignore.robots.tags``
     - robots 메타 태그 무시
     - ``false``
   * - ``crawler.ignore.content.exception``
     - 콘텐츠 예외 무시
     - ``true``
   * - ``crawler.ignore.zip.bomb.exception``
     - zip 폭탄 의심 문서를 텍스트의 앞부분으로 색인
     - ``true``
   * - ``crawler.ignore.max.content.length.exception``
     - 최대 크기를 초과하는 파일이나 페이지를 콘텐츠 없이 색인
     - ``true``

설정 예
-------

::

    # robots.txt 무시(권장하지 않음)
    crawler.ignore.robots.txt=false

    # robots 메타 태그(X-Robots-Tag 포함)를 무시
    crawler.ignore.robots.tags=false

    # 콘텐츠 예외 무시
    crawler.ignore.content.exception=true

.. note::
   Tika 추출기가 zip 폭탄으로 판단한 문서는 텍스트의 처음 1,000,000자로 색인되고(그 범위에 텍스트가 없으면 콘텐츠 없이 색인) 크롤러 로그에 경고가 출력됩니다. ``crawler.ignore.zip.bomb.exception=false`` 또는 ``crawler.ignore.content.exception=false`` 인 경우에는 장애 URL로 기록되며 색인되지 않습니다. 텍스트가 ``crawler.document.tika.max.uncompression.size`` (기본값: ``10000000``)자보다 길고 파일 바이트 크기의 ``crawler.document.tika.max.compression.ratio`` (기본값: ``2``)배보다도 긴 문서를 zip 폭탄으로 판단합니다.

   최대 크기를 초과하는 파일이나 페이지도 콘텐츠 없이 색인됩니다. ``crawler.ignore.max.content.length.exception=false`` 인 경우에는 장애 URL로 기록되며 색인되지 않습니다( :doc:`crawler-basic` 참조).

.. warning::
   ``crawler.ignore.robots.txt=true`` 로 설정하면 사이트의 이용 약관을
   위반할 수 있습니다. 외부 사이트를 크롤링할 때는 주의하십시오.

오류 처리 설정
==============

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.failure.url.status.codes``
     - 실패로 간주할 HTTP 상태 코드(쉼표로 구분)
     - ``404,403,410,401,5xx``

``5xx`` 와 같이 클래스로 지정하면 500~599의 모든 상태 코드를 의미합니다.

설정 예
-------

::

    # 5xx(500~599)를 장애 URL로 처리하지 않으려면 5xx를 제외
    crawler.failure.url.status.codes=404,403,410,401

시스템 모니터링 설정
====================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.system.monitor.interval``
     - 시스템 모니터링 간격(초)
     - ``60``

::

    # 30초마다 시스템 모니터링
    crawler.system.monitor.interval=30

핫 스레드 설정
------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.hotthread.ignore_idle_threads``
     - 유휴 스레드 무시
     - ``true``
   * - ``crawler.hotthread.interval``
     - 스냅샷 간격
     - ``500ms``
   * - ``crawler.hotthread.snapshots``
     - 스냅샷 수
     - ``10``
   * - ``crawler.hotthread.threads``
     - 모니터링 스레드 수
     - ``3``
   * - ``crawler.hotthread.timeout``
     - 타임아웃
     - ``30s``
   * - ``crawler.hotthread.type``
     - 모니터링 유형
     - ``cpu``

설정 예
~~~~~~~

::

    crawler.hotthread.ignore_idle_threads=true
    crawler.hotthread.interval=500ms
    crawler.hotthread.snapshots=10
    crawler.hotthread.threads=3
    crawler.hotthread.timeout=30s
    crawler.hotthread.type=cpu

메타데이터 설정
===============

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.metadata.content.excludes``
     - 제외할 메타데이터
     - ``resourceName,X-Parsed-By...``
   * - ``crawler.metadata.content.image.includes``
     - 이미지의 콘텐츠에 추가할 메타데이터
     - ``dc:title,dc:description...``
   * - ``crawler.metadata.name.mapping``
     - 메타데이터 이름 매핑
     - ``title=title:string...``

설정 예
-------

::

    # 제외할 메타데이터
    crawler.metadata.content.excludes=resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length

    # 이미지(image/*)의 콘텐츠에 추가할 메타데이터
    crawler.metadata.content.image.includes=dc:title,dc:description,dc:creator,dc:subject,dc:rights,w:Comments,Exif IFD0:Image Description,Exif IFD0:Artist,Exif IFD0:Copyright,Exif IFD0:Windows XP .*,Exif SubIFD:User Comment,Object Name,Headline,Caption/Abstract,By-line,By-line Title,Credit,Source,Copyright Notice,Sub-location,City,Province/State,Country/Primary Location Name,Special Instructions,tEXt tEXtEntry,iTXt iTXtEntry,zTXt zTXtEntry

    # 메타데이터 이름 매핑
    crawler.metadata.name.mapping=\
        title=title:string\n\
        Title=title:string\n\
        dc:title=title:string

``tk:``, ``X-TIKA:``, ``zip:`` 중 하나로 시작하는 메타데이터 이름은 ``crawler.metadata.content.excludes``\ 에 지정되어 있는지와 관계없이 문서에 전달되기 전에 |Fess|\ 가 제거합니다. 따라서 ``crawler.metadata.name.mapping``\ 이나 스크립트에서 사용할 수 없습니다. Tika 4에서는 이 밖에도 많은 메타데이터 이름이 변경되었습니다. ``crawler.metadata.name.mapping``\ 에 미치는 영향은 다음을 참조하십시오: :ref:`upgrade-1510-tika-metadata`

MIME 타입이 ``image/*``\ 인 문서에서는 이름이 ``crawler.metadata.content.image.includes``\ 와 일치하는 메타데이터만 콘텐츠에 추가합니다. 이미지의 나머지 메타데이터(크기, 컬러 프로파일, 카메라 설정 등)는 검색에 도움이 되지 않기 때문입니다. 기본적으로는 EXIF, XMP, IPTC의 제목, 설명, 작성자, 키워드, 코멘트, 저작권, 지명과 Windows 탐색기 속성, PNG의 텍스트 청크가 대상입니다. 나머지 메타데이터도 추출은 되므로 ``crawler.metadata.name.mapping``\ 이나 스크립트에서 사용할 수 있습니다. 이 목록과 일치하는 이름에도 ``crawler.metadata.content.excludes``\ 가 적용됩니다.

HTML 크롤러 설정
===================

XPath 설정
----------

HTML 요소를 추출하기 위한 XPath 설정입니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.html.content.xpath``
     - 콘텐츠 XPath
     - ``//BODY``
   * - ``crawler.document.html.lang.xpath``
     - 언어 XPath
     - ``//HTML/@lang``
   * - ``crawler.document.html.digest.xpath``
     - 다이제스트 XPath
     - ``//META[@name='description']/@content``
   * - ``crawler.document.html.canonical.xpath``
     - 표준 URL XPath
     - ``//LINK[@rel='canonical'][1]/@href``

설정 예
~~~~~~~

::

    # 기본 설정
    crawler.document.html.content.xpath=//BODY
    crawler.document.html.lang.xpath=//HTML/@lang
    crawler.document.html.digest.xpath=//META[@name='description']/@content
    crawler.document.html.canonical.xpath=//LINK[@rel='canonical'][1]/@href

사용자 정의 XPath 예
~~~~~~~~~~~~~~~~~~~~

::

    # 특정 div 요소만 콘텐츠로 추출
    crawler.document.html.content.xpath=//DIV[@id='main-content']

    # meta keywords도 다이제스트에 포함
    crawler.document.html.digest.xpath=//META[@name='description']/@content|//META[@name='keywords']/@content

이들은 시스템 전체 설정이며, 모든 웹 크롤링 설정에 적용됩니다.

.. note::

   변경 사항은 다음에 크롤링되어 인덱스에 등록되는 문서부터 반영됩니다.
   시스템 설정의 "최종 갱신 일시 확인"(차분 크롤링)이 활성화된 경우, 이전 크롤링 이후 갱신되지 않은
   ( ``Last-Modified`` 가 인덱스의 최종 갱신 일시보다 새롭지 않은) 문서는 재크롤링에서도 다시 가져오지 않으므로,
   이전 XPath로 추출한 내용 그대로 남습니다. 이미 크롤링된 문서에 반영하려면
   대상 문서를 인덱스에서 삭제한 후 다시 크롤링하는 등 인덱스를 다시 작성하십시오.

크롤링 설정별로 XPath를 바꾸려면 웹 크롤링 설정의 "설정 파라미터"에 다음과 같이 지정합니다.
지정한 크롤링 설정에서는 ``crawler.document.html.*.xpath`` 값보다 우선합니다.
언어와 다이제스트도 각각 ``field.xpath.default.lang`` , ``field.xpath.default.digest`` 로 지정할 수 있습니다.

::

    field.xpath.default.content=//DIV[@id='main-content']

HTML 태그 처리
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.html.pruned.tags``
     - 제거할 HTML 태그
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
   * - ``crawler.document.html.max.digest.length``
     - 다이제스트 최대 길이
     - ``120``
   * - ``crawler.document.html.default.lang``
     - 기본 언어
     - (빈 값)

설정 예
~~~~~~~

::

    # 제거할 태그 추가
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form

    # 다이제스트 길이를 200자로
    crawler.document.html.max.digest.length=200

    # 기본 언어를 한국어로
    crawler.document.html.default.lang=ko

URL 패턴 필터
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.html.default.include.index.patterns``
     - 인덱스에 포함할 URL 패턴
     - (빈 값)
   * - ``crawler.document.html.default.exclude.index.patterns``
     - 인덱스에서 제외할 URL 패턴
     - ``(?i).*(css|js|jpeg...)``
   * - ``crawler.document.html.default.include.search.patterns``
     - 검색 결과에 포함할 URL 패턴
     - (빈 값)
   * - ``crawler.document.html.default.exclude.search.patterns``
     - 검색 결과에서 제외할 URL 패턴
     - (빈 값)

설정 예
~~~~~~~

::

    # 기본 제외 패턴
    crawler.document.html.default.exclude.index.patterns=(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)

    # 특정 경로만 인덱싱
    crawler.document.html.default.include.index.patterns=https://example\\.com/docs/.*

파일 크롤러 설정
======================

기본 설정
---------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.file.name.encoding``
     - 파일명 인코딩
     - (빈 값)
   * - ``crawler.document.file.no.title.label``
     - 제목 없는 파일의 라벨
     - ``No title.``
   * - ``crawler.document.file.ignore.empty.content``
     - 빈 콘텐츠 무시
     - ``false``
   * - ``crawler.document.file.max.title.length``
     - 제목 최대 길이
     - ``100``
   * - ``crawler.document.file.max.digest.length``
     - 다이제스트 최대 길이
     - ``200``

설정 예
~~~~~~~

::

    # Windows-31J 파일명 처리
    crawler.document.file.name.encoding=Windows-31J

    # 제목 없는 파일의 라벨
    crawler.document.file.no.title.label=제목 없음

    # 빈 파일 무시
    crawler.document.file.ignore.empty.content=true

    # 제목과 다이제스트 길이
    crawler.document.file.max.title.length=200
    crawler.document.file.max.digest.length=500

콘텐츠 처리
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.file.append.meta.content``
     - 메타데이터를 콘텐츠에 추가
     - ``true``
   * - ``crawler.document.file.append.body.content``
     - 본문을 콘텐츠에 추가
     - ``true``
   * - ``crawler.document.file.default.lang``
     - 기본 언어
     - (빈 값)

설정 예
~~~~~~~

::

    crawler.document.file.append.meta.content=true
    crawler.document.file.append.body.content=true
    crawler.document.file.default.lang=ko

파일 URL 패턴 필터
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.file.default.include.index.patterns``
     - 인덱스에 포함할 패턴
     - (빈 값)
   * - ``crawler.document.file.default.exclude.index.patterns``
     - 인덱스에서 제외할 패턴
     - (빈 값)
   * - ``crawler.document.file.default.include.search.patterns``
     - 검색 결과에 포함할 패턴
     - (빈 값)
   * - ``crawler.document.file.default.exclude.search.patterns``
     - 검색 결과에서 제외할 패턴
     - (빈 값)

설정 예
~~~~~~~

::

    # 특정 확장자만 인덱싱
    crawler.document.file.default.include.index.patterns=.*\\.(pdf|docx|xlsx|pptx)$

    # temp 폴더 제외
    crawler.document.file.default.exclude.index.patterns=.*/temp/.*

MIME 타입 감지 오버라이드
----------------------------

기본적으로 |Fess| 는 Apache Tika를 사용하여 콘텐츠 기반 MIME 타입 감지를 수행합니다.
일부 경우 콘텐츠 기반 감지가 잘못된 결과를 반환할 수 있습니다.
예를 들어, ``REM`` 주석으로 시작하는 Oracle SQL 파일은 ``REM`` 키워드가
배치 파일의 매직 패턴과 일치하기 때문에 ``application/x-bat`` 으로
잘못 감지될 수 있습니다.

``crawler.document.mimetype.extension.overrides`` 속성을 사용하면
파일 확장자를 기반으로 MIME 타입 감지를 오버라이드하여
특정 파일 유형에 대한 콘텐츠 기반 감지를 우회할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.mimetype.extension.overrides``
     - 확장자에서 MIME 타입으로의 오버라이드 매핑 (한 줄에 하나, 형식: ``.ext=mime/type``)
     - (빈 값)

설정 예
~~~~~~~~

::

    # SQL 파일의 MIME 타입 감지 오버라이드
    crawler.document.mimetype.extension.overrides=\
    .sql=text/x-sql\n\
    .plsql=text/x-plsql\n\
    .pls=text/x-plsql

각 줄은 ``.확장자=MIME타입`` 형식으로 작성합니다.
여러 매핑은 ``\n`` (줄바꿈)으로 구분합니다.
확장자 매칭은 대소문자를 구분하지 않습니다 (``.SQL`` 과 ``.sql`` 은 동일하게 처리).

.. note::
   파일 확장자가 이 맵의 항목과 일치하면 설정된 MIME 타입이
   콘텐츠 기반 감지를 수행하지 않고 즉시 반환됩니다.
   맵에 없는 확장자의 파일은 일반 Tika 감지가 계속 사용됩니다.

캐시 설정
==============

문서 캐시
----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``crawler.document.cache.enabled``
     - 문서 캐시 활성화
     - ``true``
   * - ``crawler.document.cache.max.size``
     - 캐시 최대 크기(바이트)
     - ``2621440`` (2.5MB)
   * - ``crawler.document.cache.supported.mimetypes``
     - 캐시 대상 MIME 타입
     - ``text/html``
   * - ``crawler.document.cache.html.mimetypes``
     - HTML로 처리할 MIME 타입
     - ``text/html``

설정 예
~~~~~~~

::

    # 문서 캐시 활성화
    crawler.document.cache.enabled=true

    # 캐시 크기를 5MB로
    crawler.document.cache.max.size=5242880

    # 캐시 대상 MIME 타입
    crawler.document.cache.supported.mimetypes=text/html,application/xhtml+xml

    # HTML로 처리할 MIME 타입
    crawler.document.cache.html.mimetypes=text/html,application/xhtml+xml

.. note::
   캐시를 활성화하면 검색 결과에 캐시 링크가 표시되어
   사용자는 크롤링 시점의 콘텐츠를 참조할 수 있습니다.

JVM 옵션
==============

크롤러 프로세스의 JVM 옵션을 설정할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``jvm.crawler.options``
     - 크롤러 JVM 옵션
     - ``-Xms128m``, ``-Xmx512m`` 등

기본값 설정
--------------

::

    jvm.crawler.options=\
    -Djava.awt.headless=true\n\
    ...
    -Xms128m\n\
    -Xmx512m\n\
    -XX:MaxMetaspaceSize=128m\n\
    ...
    -XX:-HeapDumpOnOutOfMemoryError\n\
    ...
    -XX:+UseG1GC\n\
    ...
    -XX:MaxGCPauseMillis=60000\n\
    ...

.. note::
   위의 내용은 주요 옵션만 발췌한 것입니다. 실제 기본값에는 jcifs SMB 타임아웃, Netty 설정, Log4j 설정, 상세 G1GC 설정, PDFBox 설정 등 약 40개의 옵션이 포함되어 있습니다.
   전체 기본값은 ``fess_config.properties`` 를 참조하십시오.
   사용자 지정 시 필요한 옵션만 변경하고 나머지 기본값은 유지하십시오.

.. note::
   한 줄에 옵션을 하나씩 쓰고 각 줄의 끝을 ``\n\`` 으로 합니다. ``\n`` 이 구분자이고 줄 끝의 ``\`` 는 값을 다음 줄로 이어 가기 위한 기호입니다. ``...`` 는 생략한 줄을 나타냅니다.
   |Fess|\ 는 값을 ``\n`` 으로 나누어 각 요소를 하나의 JVM 인수로 전달합니다. ``-Xms128m -Xmx512m`` 처럼 공백으로 구분하면 전체가 하나의 인수가 되어 JVM이 시작되지 않고 크롤링이 실행되지 않습니다.
   이 값을 설정하면 기본 옵션이 모두 대체되므로 ``fess_config.properties`` 의 기본값은 그대로 두고 변경할 줄만 수정하십시오.

주요 옵션 설명
----------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 옵션
     - 설명
   * - ``-Xms128m``
     - 초기 힙 크기(128MB)
   * - ``-Xmx512m``
     - 최대 힙 크기(512MB)
   * - ``-XX:MaxMetaspaceSize=128m``
     - Metaspace 최대 크기(128MB)
   * - ``-XX:+UseG1GC``
     - G1 가비지 컬렉터 사용
   * - ``-XX:MaxGCPauseMillis=60000``
     - GC 중지 시간 목표값(60초)
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - OutOfMemory 시 힙 덤프 비활성화

사용자 정의 설정 예
-------------------

다음 예는 기본값 중 수정할 줄만 보여 줍니다. 나머지 줄은 그대로 두십시오.

**큰 파일을 크롤링하는 경우:**

::

    -Xms256m\n\
    -Xmx2g\n\
    -XX:MaxMetaspaceSize=256m\n\

**디버그 시:**

::

    -XX:+HeapDumpOnOutOfMemoryError\n\
    -XX:HeapDumpPath=/tmp/crawler_dump.hprof\n\

기본값의 ``-XX:-HeapDumpOnOutOfMemoryError`` 줄을 이 두 줄로 바꿉니다.

자세한 내용은 :doc:`setup-memory` 을 참조하십시오.

.. _crawler-smb-encryption:

SMB 클라이언트 설정
-------------------

크롤러의 SMB 클라이언트( ``smb://`` )는 ``jcifs.*`` 설정을 크롤러 프로세스의 JVM 시스템 프로퍼티에서만 읽습니다. 기본값이 SMB 타임아웃을 설정하는 것과 같이 ``jvm.crawler.options`` 에 ``-D`` 옵션으로 설정하십시오. 파일 크롤링 설정의 "설정 파라미터"에 쓴 ``jcifs.*`` 줄은 SMB 클라이언트에 전달되지 않습니다.

**SMB3 암호화를 요구하는 서버의 경우:**

기본 설정에서는 클라이언트가 암호화를 제안하지 않으므로, 서버 전체가 암호화를 요구하거나(예: ``server smb encrypt = required`` 를 설정한 Samba) 공유 자체가 요구하는 경우 그 공유는 크롤링할 수 없습니다. 크롤링은 ``SmbAuthException: Access is denied.`` 로 실패하고 해당 공유의 내용은 색인되지 않습니다. ``jvm.crawler.options`` 의 값에 다음 줄을 추가하고, 다른 줄은 그대로 두십시오.

::

    -Djcifs.client.encryptionEnabled=true\n\

그러면 클라이언트가 암호화를 제안합니다. 서버가 암호화를 요청하는 세션과 공유는 암호화하며(암호화를 선호하기만 하는 서버, 즉 ``server smb encrypt = desired`` 를 설정한 Samba도 포함), 그 밖의 서버는 이전과 같이 암호화 없이 읽습니다. 이 옵션은 모든 파일 크롤링 설정에 적용됩니다.

이 옵션을 지정하면 ``server smb encrypt = desired`` 인 서버에 계정 없이(파일 인증 없이) 접근할 수 없게 됩니다. 옵션이 없으면 이 방식으로 읽을 수 있는 게스트 공유가 ``Encryption is required but no session key is available`` 로 실패합니다. 이러한 서버에는 계정을 지정한 파일 인증을 설정하십시오.

모든 SMB 연결을 처음부터 암호화하려면 대신 다음 줄을 사용하십시오.

::

    -Djcifs.client.encryptionRequired=true\n\

이 경우 암호화할 수 없는 연결은 평문으로 전환하지 않고 실패합니다. SMB3 암호화를 지원하지 않는 서버나 프로토콜 버전, 그리고 익명 세션이 이에 해당합니다.

썸네일 작업은 ``jvm.thumbnail.options`` 로 시작되는 별도의 프로세스에서 파일을 읽습니다. 이러한 공유의 파일에 대해 썸네일을 생성한다면 ``jvm.crawler.options`` 에 추가한 줄을 이 옵션에도 추가하십시오.

검색 결과에서 다운로드하는 파일은 |Fess| 서버 자체의 프로세스가 읽습니다. 암호화를 요구하는 공유의 파일에 대해서는 선택한 옵션을 ``\n\`` 없이 ``FESS_JAVA_OPTS`` 에도 추가하십시오. ``bin/fess.in.sh`` (Windows에서는 ``bin\fess.in.bat`` )에 지정하거나, Docker의 경우 컨테이너의 환경 변수 ``FESS_JAVA_OPTS`` 에 지정합니다.

``smb1://`` 은 암호화가 없는 SMB1을 사용합니다.

성능 튜닝
==========================

크롤링 속도 최적화
--------------------

**1. 스레드 수 조정**

병렬 크롤링 수를 늘려 크롤링 속도를 향상시킬 수 있습니다.

::

    # 관리 화면의 크롤링 설정에서 스레드 수 조정
    스레드 수: 10

단, 대상 서버의 부하에 주의하십시오.

**2. 타임아웃 조정**

응답이 느린 사이트의 경우 타임아웃을 조정합니다.

::

    # 크롤링 설정의 "설정 파라미터"에 추가
    client.connectionTimeout=10000
    client.soTimeout=30000

**3. 불필요한 콘텐츠 제외**

이미지, CSS, JavaScript 파일 등을 제외하여 크롤링 속도를 향상시킵니다.

::

    # 제외 URL 패턴
    .*\.(jpg|jpeg|png|gif|css|js|ico)$

**4. 재시도 설정**

HTTP 크롤링의 재시도 횟수(기본값 5회)와 재시도 간격(기본값 500ms)은 내장된 고정값이며, 크롤링 설정의 "설정 파라미터"에서 변경할 수 없습니다.
응답하지 않는 URL에서의 대기 시간을 줄이려면 위에서 설명한 타임아웃 조정 또는 불필요한 URL 제외를 수행하십시오.

메모리 사용량 최적화
--------------------

**1. 힙 크기 조정**

기본값의 ``-Xms128m`` 및 ``-Xmx512m`` 줄을 다음과 같이 수정합니다.

::

    -Xms256m\n\
    -Xmx1g\n\

**2. 캐시 크기 조정**

::

    # 1MB
    crawler.document.cache.max.size=1048576

**3. 큰 파일의 콘텐츠 생략**

::

    # 크롤링 설정의 "설정 파라미터"에 추가
    client.maxContentLength=10485760

더 큰 파일은 콘텐츠 없이 이름으로 색인됩니다( :doc:`crawler-basic` 참조).

자세한 내용은 :doc:`setup-memory` 을 참조하십시오.

인덱스 품질 향상
----------------------

**1. XPath 최적화**

불필요한 요소(네비게이션, 광고 등)를 제외합니다.

::

    crawler.document.html.content.xpath=//DIV[@id='main-content']
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form,iframe

**2. 다이제스트 최적화**

::

    crawler.document.html.max.digest.length=200

**3. 메타데이터 매핑**

::

    crawler.metadata.name.mapping=\
        title=title:string\n\
        description=digest:string\n\
        keywords=label:string

문제 해결
======================

메모리 부족
-----------

**증상:**

- ``OutOfMemoryError`` 가 ``fess-crawler.log`` 에 기록됨
- 크롤링이 중간에 중지됨

**대책:**

1. 크롤러의 힙 크기를 늘림 (``jvm.crawler.options`` 기본값의 ``-Xms`` 및 ``-Xmx`` 줄을 수정합니다)

   ::

       -Xms256m\n\
       -Xmx2g\n\

2. 병렬 스레드 수를 줄임

3. 큰 파일을 제외함

자세한 내용은 :doc:`setup-memory` 을 참조하십시오.

크롤링이 느림
--------------

**증상:**

- 크롤링에 시간이 너무 오래 걸림
- 타임아웃이 빈번하게 발생함

**대책:**

1. 스레드 수를 늘림(대상 서버의 부하에 주의)

2. 타임아웃을 조정함

   ::

       client.connectionTimeout=5000
       client.soTimeout=10000

3. 불필요한 URL을 제외함

특정 콘텐츠를 추출할 수 없음
------------------------------

**증상:**

- 페이지의 텍스트가 올바르게 추출되지 않음
- 중요한 정보가 검색 결과에 포함되지 않음

**대책:**

1. XPath를 확인 및 조정함

   ::

       crawler.document.html.content.xpath=//DIV[@class='content']

2. 제거 태그를 확인함

   ::

       crawler.document.html.pruned.tags=script,style

3. JavaScript로 동적으로 생성되는 콘텐츠의 경우 다른 방법(API 크롤링 등)을 검토

문자 깨짐 발생
------------------

**증상:**

- 검색 결과에서 문자가 깨짐
- 특정 언어가 올바르게 표시되지 않음

**대책:**

1. 인코딩 설정을 확인함

   ::

       crawler.document.site.encoding=UTF-8
       crawler.crawling.data.encoding=UTF-8

2. 파일명 인코딩을 설정함

   ::

       crawler.document.file.name.encoding=Windows-31J

3. 로그에서 인코딩 오류를 확인함

   ::

       grep -i "encoding" /var/log/fess/fess-crawler.log

모범 사례
==================

1. **테스트 환경에서 검증**

   운영 환경에 적용하기 전에 테스트 환경에서 충분히 검증하십시오.

2. **단계적 조정**

   설정을 한 번에 크게 변경하지 말고 단계적으로 조정하여 효과를 확인하십시오.

3. **로그 모니터링**

   설정 변경 후에는 로그를 모니터링하여 오류나 성능 문제가 없는지 확인하십시오.

   ::

       tail -f /var/log/fess/fess-crawler.log

4. **백업**

   설정 파일을 변경하기 전에 반드시 백업을 수행하십시오.

   ::

       cp /etc/fess/fess_config.properties /etc/fess/fess_config.properties.bak

5. **문서화**

   변경한 설정과 그 이유를 문서화하십시오.

S3/GCS 크롤러 설정
====================

S3 크롤러
------------

.. note::
   Amazon S3 및 S3 호환 스토리지 지원은 ``fess-storage-s3`` 플러그인에서 제공됩니다. 배포물에
   포함되어 있지 않으므로 관리 화면의 "시스템 > 플러그인" 페이지 또는
   ``bin/fess-setup install plugin fess-storage-s3`` 로 설치하십시오.

S3 및 S3 호환 스토리지(shelfgate 등)를 크롤링하기 위한 설정입니다.
파일 크롤링 설정의 "설정 파라미터"에 다음을 기술합니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 파라미터
     - 설명
     - 기본값
   * - ``client.endpoint``
     - S3 엔드포인트 URL
     - (필수)
   * - ``client.accessKey``
     - 액세스 키
     - (필수)
   * - ``client.secretKey``
     - 시크릿 키
     - (필수)
   * - ``client.region``
     - AWS 리전
     - ``us-east-1``
   * - ``client.maxContentLength``
     - 가져올 오브젝트의 최대 크기(바이트). 초과한 오브젝트는 콘텐츠 없이 색인( ``crawler.ignore.max.content.length.exception`` 참조)
     - (무제한)
   * - ``client.maxCachedContentSize``
     - 메모리에 캐시할 최대 크기(바이트). 초과분은 임시 파일을 사용
     - ``1048576`` (1MB)
   * - ``client.accessTimeout``
     - 액세스 타임아웃(초). 설정하지 않으면 비활성화
     - (무제한)

설정 예
~~~~~~~

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=AKIAIOSFODNN7EXAMPLE
    client.secretKey=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client.region=ap-northeast-1

GCS 크롤러
-------------

.. note::
   Google Cloud Storage 지원은 ``fess-storage-gcs`` 플러그인에서 제공됩니다. 배포물에 포함되어
   있지 않으므로 관리 화면의 "시스템 > 플러그인" 페이지 또는
   ``bin/fess-setup install plugin fess-storage-gcs`` 로 설치하십시오.

Google Cloud Storage를 크롤링하기 위한 설정입니다.
파일 크롤링 설정의 "설정 파라미터"에 다음을 기술합니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 파라미터
     - 설명
     - 기본값
   * - ``client.projectId``
     - Google Cloud 프로젝트 ID
     - (필수)
   * - ``client.credentialsFile``
     - 서비스 계정 JSON 파일 경로
     - (선택)
   * - ``client.endpoint``
     - 사용자 지정 엔드포인트
     - (선택)
   * - ``client.maxContentLength``
     - 가져올 오브젝트의 최대 크기(바이트). 초과한 오브젝트는 콘텐츠 없이 색인( ``crawler.ignore.max.content.length.exception`` 참조)
     - (무제한)
   * - ``client.maxCachedContentSize``
     - 메모리에 캐시할 최대 크기(바이트). 초과분은 임시 파일을 사용
     - ``1048576`` (1MB)
   * - ``client.accessTimeout``
     - 액세스 타임아웃(초). 설정하지 않으면 비활성화
     - (무제한)

설정 예
~~~~~~~

::

    client.projectId=my-gcp-project
    client.credentialsFile=/etc/fess/gcs-credentials.json

.. note::
   ``credentialsFile`` 을 생략하면 환경 변수 ``GOOGLE_APPLICATION_CREDENTIALS`` 가 사용됩니다.

동적 콘텐츠 크롤링 (Playwright)
===============================

JavaScript로 렌더링되는 페이지(SPA 등)는 일반적인 HTTP 크롤러로는
렌더링 전의 HTML만 가져올 수 있기 때문에 본문이 인덱싱되지 않습니다.
Playwright 크롤러를 사용하면 헤드리스 브라우저에서 페이지를 렌더링한 후
콘텐츠를 가져올 수 있습니다.

활성화
------

웹 크롤링 설정의 "설정 파라미터"에 다음을 기술합니다.

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*

``playwright:`` 에 이어지는 부분은 Playwright로 가져올 URL의 정규 표현식입니다.
위의 예에서는 모든 HTTP/HTTPS URL을 Playwright로 가져옵니다.
특정 사이트만 Playwright로 가져오려면 다음과 같이 지정합니다.

::

    client.crawlerClients=playwright:https://example\.com/app/.*

.. note::
   Playwright의 브라우저 본체는 |Fess| 패키지에 포함되어 있지 않습니다.
   최초 크롤링 시에 다운로드되므로, 외부 네트워크에 연결할 수 없는
   환경에서는 크롤러를 실행하는 OS 사용자로 미리 설치해 두십시오.

   ::

       npx playwright install --with-deps

.. note::
   15.9부터 Playwright가 사용하는 Node.js 실행 파일도 |Fess| 패키지에 포함되지
   않습니다. 아래 명령으로 설치하십시오. ``bin/fess.in.sh`` 가 설치 위치를 찾아
   크롤러 프로세스에 ``PLAYWRIGHT_NODEJS_PATH`` 를 전달합니다.

   ::

       $ bin/fess-setup install nodejs

   다른 위치의 Node.js를 사용하려면 ``bin/fess.in.sh`` 에서
   ``PLAYWRIGHT_NODEJS_PATH`` 에 실행 파일의 전체 경로를 설정하십시오.
   Playwright는 ``PATH`` 를 참조하지 않습니다.

설정 파라미터
-------------

다음 파라미터는 크롤링 설정의 "설정 파라미터"에 ``client.`` 를 붙여
기술합니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 파라미터
     - 설명
     - 기본값
   * - ``client.renderedState``
     - 콘텐츠를 가져오기 전에 대기할 로드 상태. ``LOAD``, ``DOMCONTENTLOADED``, ``NETWORKIDLE`` 중 하나를 대문자로 지정
     - ``NETWORKIDLE``
   * - ``client.renderedStateTimeout``
     - ``renderedState`` 를 대기하는 상한(밀리초). 0 이하이면 Playwright의 기본값(30000)
     - ``0``
   * - ``client.navigationTimeout``
     - 페이지 이동의 상한(밀리초). 0 이하이면 Playwright의 기본값(30000)
     - (미설정)
   * - ``client.contentWaitDuration``
     - ``renderedState`` 에 도달한 후 콘텐츠를 가져올 때까지의 추가 대기 시간(밀리초)
     - ``0``
   * - ``client.sharedClient``
     - Playwright 워커(브라우저)를 모든 클라이언트에서 공유
     - ``false``
   * - ``client.blockedResourceTypes``
     - 브라우저가 가져오지 않을 리소스 종류(쉼표로 구분)
     - (빈 값)
   * - ``client.ignoreHttpsErrors``
     - HTTPS 인증서 검증 오류를 무시
     - ``false``
   * - ``client.proxyBypass``
     - 프록시를 경유하지 않을 호스트(쉼표로 구분)
     - (빈 값)

.. note::
   ``location.replace(...)`` 또는 ``<meta http-equiv="refresh" content="0;url=...">`` 로 스스로 다른 페이지로 이동하는 페이지는 리다이렉트와 동일하게 처리됩니다. 이동 대상은 크롤링 설정의 URL 필터로 판정되어 이동 대상의 URL로 색인되며, 크롤링 범위 밖의 대상은 실패 URL로 만들지 않고 건너뜁니다. ``client.renderedState`` 에 도달한 뒤에 동작하는 리다이렉트(예: ``NETWORKIDLE`` 에서 몇 초 뒤에 동작하는 타이머)는 리다이렉트 이전의 내용이 색인됩니다. 이 경우 ``client.contentWaitDuration`` 으로 대기 시간을 늘릴 수 있습니다.

설정 예
~~~~~~~

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*
    client.renderedState=NETWORKIDLE
    client.renderedStateTimeout=20000
    client.navigationTimeout=60000
    client.contentWaitDuration=1000
    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

.. note::
   사용자 에이전트와 요청 헤더는 크롤링 설정의
   "사용자 에이전트" 및 요청 헤더 설정이 그대로 사용됩니다.
   ``client.proxyHost``, ``client.proxyPort``, ``client.maxContentLength`` 등의
   공통 파라미터도 브라우저에 적용됩니다.
   웹 인증은 일부 다르게 처리됩니다. :doc:`../admin/webauth-guide` 를 참조하십시오.

.. note::
   하나의 Playwright 클라이언트는 하나의 브라우저 페이지를 사용하며,
   요청은 직렬로 처리됩니다. 크롤링 설정의 스레드 수를 늘려도
   Playwright로 가져오는 속도가 그만큼 빨라지지는 않습니다.

DI 정의에서만 설정할 수 있는 항목
---------------------------------

다음 항목은 "설정 파라미터"에서는 변경할 수 없습니다. 변경하려면
``app/WEB-INF/classes/crawler/client+playwrightClient.xml`` 을 생성하고,
``playwrightClient`` 컴포넌트를 재정의합니다.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 속성
     - 설명
     - 기본값
   * - ``browserName``
     - 사용할 브라우저. ``chromium``, ``firefox``, ``webkit``
     - ``chromium``
   * - ``launchOptions``
     - 브라우저 시작 옵션(``BrowserType.LaunchOptions``)
     - ``headless=true``
   * - ``newContextOptions``
     - 브라우저 컨텍스트 옵션(``Browser.NewContextOptions``)
     - (없음)
   * - ``downloadTimeout``
     - 파일 다운로드를 대기하는 상한(초)
     - ``15``
   * - ``closeTimeout``
     - 브라우저 종료 처리를 대기하는 상한(초)
     - ``15``

설정 예
~~~~~~~

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
        "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
        <include path="crawler/container.xml" />
        <component name="playwrightClient"
            class="org.codelibs.fess.crawler.client.http.PlaywrightClient"
            instance="prototype">
            <property name="downloadTimeout">60</property>
            <property name="closeTimeout">30</property>
            <property name="launchOptions">
                <component
                    class="com.microsoft.playwright.BrowserType$LaunchOptions"
                    instance="prototype">
                    <property name="headless">true</property>
                </component>
            </property>
        </component>
    </components>

.. note::
   ``playwrightClient`` 를 재정의하면 플러그인이 가지고 있는
   ``crawler/client++.xml`` 의 컴포넌트 정의는 완전히 대체됩니다.
   기술하지 않은 속성은 기본값으로 돌아가므로, 위의 예와 같이 필요한
   속성을 모두 기술하십시오. 또한 ``crawler/client++.xml`` 을
   그대로 복사하여 배치하면 같은 컴포넌트가 이중으로 등록되어
   시작에 실패합니다.

.. warning::
   ``downloadTimeout`` 과 ``closeTimeout`` 의 단위는 초입니다.
   ``navigationTimeout``, ``renderedStateTimeout``, ``contentWaitDuration`` 은
   밀리초이므로 혼동하지 않도록 주의하십시오.

불필요한 리소스 차단
--------------------

``client.blockedResourceTypes`` 에는 브라우저가 가져오지 않을 리소스 종류를
쉼표로 구분하여 지정합니다. 지정할 수 있는 것은 Playwright의 리소스 종류
(``stylesheet``, ``image``, ``media``, ``font``, ``script``,
``texttrack``, ``xhr``, ``fetch``, ``eventsource``, ``websocket``,
``manifest``, ``other``, ``ping``, ``cspreport``, ``beacon``)입니다.
기본적으로는 아무것도 차단하지 않습니다.

``image``, ``media``, ``font``, ``ping``, ``beacon``, ``cspreport`` 는
안전하게 지정할 수 있는 조합입니다. 뒤의 3개는 비콘 계열의 트래커 통신이며,
페이지 측에서 다시 읽어들이는 일은 없습니다.

::

    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

크롤링이 읽지 않는 종류만 지정하십시오. 페이지 표시에만 필요한 리소스(이미지, 글꼴 등)를
가져오는 횟수를 줄임으로써 크롤링 소요 시간과 전송량을 줄일 수 있습니다.

.. warning::
   ``document`` 는 지정하지 마십시오. 페이지 본체를 가져오는 요청이 차단되어
   크롤링을 진행할 수 없기 때문에, 경고를 출력하고 무시됩니다.

.. note::
   목록에 없는 종류를 지정한 경우에도 경고가 출력됩니다. ``images`` 와 같은
   복수형 오타는 어떤 요청에도 일치하지 않기 때문에 아무것도 차단하지 않습니다.
   또한 위의 목록은 3개의 브라우저 엔진이 보고하는 종류의 합집합이므로,
   사용하는 브라우저에 따라서는 보고되지 않는 종류가 있습니다. ``texttrack`` 은
   Chromium만 보고하며, WebKit은 ``media`` 와 ``manifest`` 를 보고하지 않습니다.
   보고되지 않는 종류를 지정해도 단순히 아무것도 차단하지 않을 뿐입니다.

.. note::
   ``script`` 나 ``xhr`` 를 차단하면 JavaScript에 의한 렌더링이 수행되지 않아
   Playwright를 사용하는 의미가 없어집니다. 서버 사이드 렌더링만을
   대상으로 하는 크롤링에서는 유효하지만, 일반적으로는 위의 안전하게 지정할 수
   있는 종류 중에서 선택하십시오.

15.8에서의 변경 사항
--------------------

15.7 이전에서 업그레이드하는 경우, Playwright 크롤러의 동작이
다음과 같이 변경되었습니다.

- **사용자 에이전트**: 크롤링 설정의 "사용자 에이전트"가
  실제로 브라우저에서 전송되도록 변경되었습니다. 15.7 이전에서는 브라우저 기본값인
  ``HeadlessChrome/...`` 이 전송되었습니다. 사용자 에이전트에 따라
  응답을 다르게 하는 사이트에서는 가져오는 내용이 달라질 수 있습니다.

- **요청 헤더**: 크롤링 설정의 요청 헤더가 브라우저에
  반영되도록 변경되었습니다. 같은 이름의 헤더가 여러 개 있는 경우에는
  쉼표로 구분된 하나의 값으로 통합됩니다.

- **리다이렉트를 경유한 다운로드**: 기록되는 URL이 리다이렉트 대상
  (실제로 파일을 반환한 URL)이 되었습니다. 리다이렉트 대상이 크롤링 대상 외의
  URL인 경우에는 대상 외로 제외됩니다.

- ``renderedState`` **대기**: 대기가 타임아웃되어도 실패로 간주되지 않고,
  그 시점에 읽어들인 내용이 그대로 사용되도록 되었습니다.
  ``NETWORKIDLE`` 에 도달하지 않는 페이지도 인덱싱할 수 있습니다.

- **타임아웃 지정**: 페이지 전체의 읽기 시간을 제한하는
  ``client.navigationTimeout`` 과 ``client.renderedStateTimeout`` 이
  추가되었습니다. ``client.connectionTimeout`` 과 ``client.soTimeout`` 은
  소켓 단위의 타임아웃이며, 브라우저에는 적용되지 않습니다.

참고 정보
=========

- :doc:`crawler-basic` - 크롤러 기본 설정
- :doc:`crawler-thumbnail` - 썸네일 설정
- :doc:`setup-memory` - 메모리 설정
- :doc:`admin-logging` - 로그 설정
- :doc:`search-advanced` - 고급 검색 설정
