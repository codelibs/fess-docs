==================================
OCR(이미지 내 문자 인식) 설정
==================================

개요
====

|Fess|\ 는 Apache Tika를 사용하여 문서에서 텍스트를 추출합니다.
Tika의 Tesseract OCR 파서는 |Fess|\ 에 포함되어 있으며, 이를 활성화하면 이미지나 스캔한 PDF에 포함된 문자를 인식하여 검색 대상으로 만들 수 있습니다.

OCR은 다음 두 조건이 모두 충족될 때 실행됩니다.

- |Fess| 크롤러 프로세스가 동작하는 호스트에 ``tesseract`` 명령이 설치되어 있음
- |Fess|\ 에서 OCR이 활성화되어 있음(모든 크롤링 설정에 대한 ``crawler.document.ocr.enabled`` 또는 하나의 크롤링 설정에 대한 지정. 아래 참조)

OCR은 기본적으로 비활성화되어 있습니다.
``tesseract``\ 가 설치되어 있지 않으면 |Fess|\ 는 OCR을 건너뜁니다. 오류는 발생하지 않습니다.

OCR 대상
========

OCR을 활성화하면 다음이 대상이 됩니다.

- 이미지 파일(PNG, JPEG, TIFF, GIF, BMP, WebP 등)
- Tika가 처리하는 문서에 포함된 이미지(Office 파일 등)
- 텍스트 레이어가 비어 있는 PDF(스캔한 PDF)

스캔한 PDF의 처리
-----------------

|Fess|\ 는 보통 PDFBox로 PDF에서 텍스트를 추출합니다.
OCR이 활성화되어 있고 PDFBox가 PDF에서 텍스트를 전혀 얻지 못한 경우, |Fess|\ 는 해당 PDF를 Tika로 다시 추출합니다.
이때 Tika가 페이지를 이미지로 변환하여 OCR을 실행합니다.

.. note::
   이미 텍스트를 포함하고 있는 PDF는 OCR 대상이 되지 않습니다.
   일부 페이지만 스캔 이미지인 PDF(혼합 PDF)는 대상 외입니다.

Tesseract 설치
==============

|Fess|\ 를 실행하는 호스트에 Tesseract를 설치합니다.
일본어 문자를 인식하려면 일본어 학습 데이터(traineddata)도 필요합니다.

``tesseract`` 명령(ImageMagick을 사용하는 경우에는 ImageMagick도)은 |Fess| 크롤러 프로세스의 ``PATH``\ 에서 찾을 수 있어야 합니다. |Fess| 15.11은 ``tika.xml``\ 을 읽지 않으므로 ``tesseract``\ 의 경로를 더 이상 ``tika.xml``\ 에서 설정할 수 없습니다.

Debian / Ubuntu::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-jpn

RHEL / Rocky Linux / AlmaLinux (EPEL을 활성화하십시오)::

    $ sudo dnf install tesseract tesseract-langpack-jpn

설치된 언어는 다음 명령으로 확인할 수 있습니다::

    $ tesseract --list-langs

OCR 활성화
==========

``fess_config.properties``\ 에 다음 프로퍼티를 설정합니다.

- ZIP 버전: ``app/WEB-INF/classes/fess_config.properties``
- RPM/DEB 버전: ``/etc/fess/fess_config.properties``

::

    # OCR을 활성화(기본값: false)
    crawler.document.ocr.enabled=true

    # Tesseract 언어(여러 개인 경우 +로 연결, 기본값: eng)
    crawler.document.ocr.language=jpn+eng

    # Tesseract 1회 실행의 타임아웃(초, 기본값: 120)
    crawler.document.ocr.timeout=120

    # OCR을 실행할 PDF의 최대 크기(바이트, 0은 무제한, 기본값: 0)
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - ``true``\ 로 설정하면 OCR이 활성화됩니다.
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Tesseract 언어입니다. 여러 언어는 ``+``\ 로 연결합니다(예: ``jpn+eng``). 해당 traineddata가 설치되어 있어야 합니다. 간체자 중국어는 ``chi_sim``, 번체자 중국어는 ``chi_tra``\ 입니다.
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Tesseract 1회 실행(이미지 1장 또는 PDF 1페이지)의 타임아웃입니다. 단위는 초입니다.
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - 이 크기(바이트)를 초과하는 PDF에는 OCR을 실행하지 않습니다. ``0``\ 은 무제한입니다. :ref:`ocr-pdf-max-size`\ 를 참조하십시오.

이 설정은 JVM 시스템 프로퍼티로도 지정할 수 있습니다.
예를 들어 ``FESS_JAVA_OPTS``\ 에 다음과 같이 지정합니다. Docker 환경에서 편리합니다.

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng

.. note::
   설정을 변경한 후에는 |Fess|\ 를 재시작하십시오.

.. _ocr-pdf-max-size:

큰 PDF의 OCR 건너뛰기
---------------------

큰 도면이나 지도를 스캔한 PDF는 OCR에 많은 시간과 메모리가 필요합니다.
``crawler.document.ocr.pdf.max.size``\ 를 지정하면 지정한 크기를 초과하는 PDF에는 OCR을 실행하지 않습니다.
예를 들어 10MB를 초과하는 PDF를 제외하려면 다음과 같이 지정합니다::

    crawler.document.ocr.pdf.max.size=10485760

크기를 초과한 PDF도 색인에 등록되며 파일 이름 등으로 검색할 수 있습니다. 텍스트가 없는 스캔 PDF의 본문은 비어 있습니다.
텍스트가 있는 PDF의 텍스트 추출은 달라지지 않습니다. OCR을 건너뛴 사실은 ``fess-crawler.log``\ 에 출력됩니다.

:doc:`색인할 파일 크기의 상한 <crawler-basic>`\ (기본값 10MB)을 초과하는 PDF는 이 프로퍼티와 관계없이 콘텐츠 없이 색인에 등록되며 OCR을 실행하지 않습니다( ``crawler.ignore.max.content.length.exception=false`` 이면 색인에 등록되지 않습니다).
10MB를 초과하는 PDF에 OCR을 실행하려면 ``fess_config.properties``\ 에서 상한을 높입니다. 예를 들어 PDF의 상한을 50MB로 하려면 다음과 같이 지정합니다::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- 파일 크기만 확인하며 페이지 수는 고려하지 않습니다. 크기를 초과하는 여러 페이지의 스캔 PDF에도 OCR을 실행하지 않습니다. 크기 이하의 PDF는 페이지 치수가 커도 OCR 대상입니다.
- 크롤링 설정에서 ``config.tika.tesseract.config``\ 를 지정한 경우에도 적용됩니다.
- 메일(EML)에 첨부된 PDF에도 적용됩니다. ZIP 파일 안의 PDF, 이미지 파일, 문서에 삽입된 이미지에는 적용되지 않습니다.

Docker에서 사용하는 경우
========================

Docker 환경에서 OCR을 사용하려면 |Fess| 이미지에 Tesseract를 추가합니다.
`docker-fess <https://github.com/codelibs/docker-fess>`__\ 의 ``compose/tesseract/Dockerfile``\ 을 사용하여 Tesseract를 추가한 이미지를 빌드합니다.

``compose/tesseract/Dockerfile`` 예::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

설치할 언어는 빌드 인수 ``TESSERACT_LANGS``\ 에 traineddata 이름을 공백으로 구분하여 지정합니다(기본값 ``eng jpn``). 예를 들어 간체자 중국어를 읽으려면 ``TESSERACT_LANGS``\ 를 ``eng chi_sim``, ``crawler.document.ocr.language``\ 를 ``eng+chi_sim``\ 으로 설정합니다.

``compose/compose.yaml``\ 에서 ``image:`` 행을 다음 ``build:`` 지정으로 바꾸고 ``FESS_JAVA_OPTS`` 행을 활성화합니다.

::

    services:
      fess01:
        # image: ghcr.io/codelibs/fess:15.11.0
        build:
          context: ./tesseract
          args:
            TESSERACT_LANGS: "${TESSERACT_LANGS:-eng jpn}"
        container_name: fess01
        environment:
          - "SEARCH_ENGINE_HTTP_URL=http://search01:9200"
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng"

변경 후에는 이미지를 다시 빌드하여 컨테이너를 시작합니다::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   ``-noble`` 등 Alpine이 아닌 베이스 이미지를 사용하는 경우, ``apk`` 대신 해당 배포판의 패키지 관리자로 Tesseract를 추가하십시오.
   Amazon Linux 2023의 표준 저장소에는 ``tesseract`` 패키지가 없으므로, OCR을 사용하려면 Alpine 또는 ``-noble`` 이미지를 사용하십시오.

자세한 내용은 :doc:`../install/install-docker`\ 를 참조하십시오.

크롤링 설정별 설정
==================

크롤링 설정의 "설정 파라미터"에 ``config.tika.tesseract.config``\ 를 지정하면, 해당 크롤링 설정에 한해 OCR 설정을 덮어쓸 수 있습니다.

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties``\ 는 클래스패스 상의 리소스 이름입니다. 파일 시스템 경로가 아닙니다.
파일은 크롤러의 클래스패스에 포함된 |Fess| 설정 디렉터리에 둡니다.

- ZIP 버전: ``app/WEB-INF/classes/``
- RPM/DEB 버전: ``/etc/fess/``

``tesseract.properties``\ 에는 Tika의 ``TesseractOCRConfig`` 프로퍼티를 작성합니다.
확실하게 반영되는 것은 ``language``, ``timeoutMillis`` 등의 단순한 키입니다.

::

    language=jpn
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` 값의 단위는 밀리초입니다(전역 설정 ``crawler.document.ocr.timeout`` 값의 단위는 초입니다).
Tika 3의 ``timeoutSeconds`` 키는 |Fess|\ 가 ``timeoutMillis`` 키로 변환하고(값을 1000배), ``fess-crawler.log``\ 에 경고를 출력합니다.
``TesseractOCRConfig``\ 에서 설정할 수 없는 키는 같은 로그에 경고를 출력한 뒤 무시됩니다.
``tesseractPath``, ``tessdataPath``, ``imageMagickPath`` 키는 이 파일에서는 효과가 없습니다.

이 파일은 전역 설정과 병합되지 않습니다. 파일에 쓰지 않은 프로퍼티는 ``crawler.document.ocr.*``\ 의 값이 아니라 Tika의 기본값이 됩니다. ``language``\ 의 기본값은 ``eng``, ``timeoutMillis``\ 의 기본값은 ``120000``, ``preserveInterwordSpacing``\ 의 기본값은 ``false``\ 입니다.
이 파일을 지정할 때는 항상 ``language``\ 를 쓰십시오.
일본어, 중국어, 한국어를 인식하는 경우에는 ``preserveInterwordSpacing=true``\ 도 쓰십시오. 전역 설정에서는 |Fess|\ 가 이 값을 ``true``\ 로 설정합니다. 쓰지 않으면 Tesseract가 글자 사이에 공백을 넣어(예: ``請 求 書``) ``請求書``\ 로 검색해도 문서가 검색되지 않습니다.

``config.tika.tesseract.config``\ 를 지정하면 해당 크롤링 설정의 OCR 실행 여부도 바뀝니다.

- ``crawler.document.ocr.enabled``\ 가 ``false``\ 여도 해당 크롤링 설정에서는 OCR이 실행됩니다. 이미지, 문서에 포함된 이미지, 스캔한 PDF가 대상입니다. ``tesseract`` 명령은 여전히 필요합니다.
- ``crawler.document.ocr.enabled``\ 가 ``true``\ 여도 해당 크롤링 설정에서 OCR을 실행하지 않으려면 파일에 ``skipOcr=true``\ 를 쓰십시오.

운영상의 주의
=============

- OCR은 CPU에 높은 부하를 주며 크롤링 처리 시간이 크게 늘어납니다. 크롤러 스레드 수를 줄이거나 OCR이 필요한 크롤링 설정에서만 활성화하는 등 부하를 고려하십시오.
- 웹 크롤링 설정에서는 신규 생성 시 기본값으로 이미지 URL(jpg, png, gif 등)이 크롤링 대상에서 제외됩니다. 웹 사이트의 이미지를 크롤링하려면 "크롤링에서 제외할 URL"에서 이를 삭제하십시오. 파일 크롤링에서는 이미지도 크롤링 대상이 됩니다.
- 크롤러의 크기 제한도 적용됩니다. 파일 종류별 인덱스 크기 상한(기본값 10MB)에 대해서는 :doc:`crawler-basic`\ 을 참조하십시오.
- OCR 정확도는 스캔한 이미지의 품질에 좌우됩니다. 손글씨는 일반적으로 인식되기 어렵습니다.
- 글자가 적은 페이지가 위아래가 뒤집혀 있으면 Tesseract가 방향을 판단하지 못할 수 있으므로, 페이지는 바른 방향으로 스캔하십시오.
- OCR을 활성화하기 전에 색인된 파일에는 그대로는 OCR이 적용되지 않습니다. 증분 크롤링(:doc:`../admin/general-guide`\ 의 "최종 갱신 일시 확인")이 활성화되어 있으면 갱신 일시가 바뀌지 않은 파일은 다시 크롤링해도 새로 가져오지 않기 때문입니다. 기존 파일에 OCR을 적용하려면 "최종 갱신 일시 확인"을 일시적으로 비활성화하고 크롤링하거나, 해당 문서를 색인에서 삭제한 후 다시 크롤링하십시오.

업그레이드 시 주의
==================

15.8 이전에 포함된 ``tika.xml``\ 은 ``org.apache.tika.parser.ocr.TesseractOCRParser``\ 를 제외하고 있었으므로, ``crawler.document.ocr.enabled=true``\ 를 지정해도 OCR은 비활성 상태였습니다.
15.9의 ``tika.xml``\ 은 이 파서를 제외하지 않았습니다.
15.11은 XML 설정 파일이 없는 Apache Tika 4를 사용합니다. |Fess|\ 는 ``tika.xml``\ 을 포함하지 않으며 읽지도 않습니다. OCR은 ``crawler.document.ocr.enabled``\ 로 활성화됩니다. 크롤링 설정의 Tesseract 프로퍼티 파일에서 ``skipOcr=true``\ 를 지정한 경우, ``tesseract`` 명령이 없는 경우, OCR 설정이 올바르지 않은 경우에도 OCR은 비활성 상태로 남습니다.

이전 버전에서 남은 ``tika.xml`` 파일과 크롤링 설정의 프로퍼티 파일에 대해서는 다음을 참조하십시오: :ref:`upgrade-1510-tika`

동작 확인
=========

1. 스캔한 이미지(문자가 포함된 이미지)를 둔 폴더를 파일 크롤링 대상으로 설정합니다.
2. 크롤링을 실행합니다.
3. 이미지에 포함된 단어로 검색하여 해당 이미지가 검색 결과에 표시되는지 확인합니다.

검색 결과에 표시되지 않으면 다음 사항을 확인하십시오.

- ``tesseract --list-langs``\ 에 사용하는 언어가 표시됨
- ``crawler.document.ocr.enabled``\ 가 ``true``\ 로 되어 있음
- 크롤링 시 ``fess-crawler.log``\ 에 ``OCR is enabled``\ 가 출력됨(``Tesseract OCR is not available`` 경고가 출력되면 |Fess|\ 에서 Tesseract를 사용할 수 없는 상태입니다)
