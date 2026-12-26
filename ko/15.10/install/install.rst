====================
설치 방법 선택
====================

이 페이지에서는 |Fess| 의 설치 방법 개요에 대해 설명합니다.
사용자의 환경에 맞는 적절한 설치 방법을 선택하시기 바랍니다.

.. note::

   |Fess| 는 검색 엔진을 포함하지 않습니다. 아래의 어떤 설치 방법을 사용하더라도
   OpenSearch 서버가 별도로 필요합니다.

전제 조건 확인
==============

설치를 시작하기 전에 시스템 요구사항을 확인하시기 바랍니다.

자세한 내용은 :doc:`prerequisites` 를 참조하십시오.

설치 방법 비교
====================

|Fess| 는 다음과 같은 방법으로 설치할 수 있습니다. 사용 환경 및 용도에 따라 선택하십시오.

.. list-table::
   :header-rows: 1
   :widths: 15 25 30 30

   * - 방법
     - 대상 OS
     - 권장 용도
     - 상세 문서
   * - Docker
     - Linux, Windows, macOS
     - 개발·평가 환경, 신속한 설정
     - :doc:`install-docker`
   * - ZIP
     - Linux, macOS
     - 커스터마이징이 필요한 환경
     - :doc:`install-linux`
   * - RPM
     - RHEL, CentOS, Fedora
     - 운영 환경(RPM 기반)
     - :doc:`install-linux`
   * - DEB
     - Debian, Ubuntu
     - 운영 환경(DEB 기반)
     - :doc:`install-linux`
   * - ZIP
     - Windows
     - Windows 환경의 개발·운영
     - :doc:`install-windows`

각 설치 방법의 특징
======================

Docker 버전
-----------

**장점:**

- 가장 신속하게 설정 가능
- 의존성 관리 불필요
- 개발 환경 구축에 최적
- 컨테이너 시작·중지가 용이

**단점:**

- Docker 지식 필요

**권장 환경:** 개발 환경, 평가 환경, POC, 운영 환경

상세: :doc:`install-docker`

Linux 패키지 버전 (ZIP/RPM/DEB)
----------------------------------

**장점:**

- 네이티브 환경에서의 높은 성능
- 시스템 서비스로 관리 가능(RPM/DEB)
- 세밀한 커스터마이징 가능

**단점:**

- Java 설치와 OpenSearch 구성이 별도로 필요(ZIP 버전은 Linux / Windows에서 ``bin/fess-setup install opensearch`` 를 사용할 수 있음)
- 설정에 시간이 소요됨

**권장 환경:** 운영 환경 (시스템 서비스로 관리할 수 있는 RPM/DEB 권장), 커스터마이징이 필요한 환경

상세: :doc:`install-linux`

Windows 버전 (ZIP)
------------------

**장점:**

- Windows 네이티브 환경에서 작동
- 설치 프로그램 불필요

**단점:**

- Java 설치와 OpenSearch 구성이 별도로 필요(ZIP 버전은 Linux / Windows에서 ``bin/fess-setup install opensearch`` 를 사용할 수 있음)
- 설정에 시간이 소요됨

**권장 환경:** Windows 환경의 개발·평가, Windows Server 운영

상세: :doc:`install-windows`

설치의 기본 절차
========================

모든 설치 방법에서 기본 절차는 동일합니다.

1. **시스템 요구사항 확인**

   :doc:`prerequisites` 를 참조하여 시스템 요구사항을 충족하는지 확인합니다.

2. **소프트웨어 다운로드**

   `다운로드 사이트 <https://fess.codelibs.org/ko/downloads.html>`__ 에서 |Fess| 를 다운로드합니다.

   Docker 버전의 경우 Docker Compose 파일을 가져옵니다.

3. **OpenSearch 설정**

   Docker 버전 이외의 경우 OpenSearch를 별도로 설정해야 합니다.

   - OpenSearch 3.10.1 설치
   - 필수 플러그인 설치
   - 설정 파일 편집

4. |Fess| **설정**

   - |Fess| 설치
   - 설정 파일 편집(OpenSearch 연결 정보 등)

5. **시작 및 확인**

   - 서비스 시작
   - 브라우저에서 액세스하여 동작 확인

   자세한 내용은 :doc:`run` 을 참조하십시오.

필요한 구성요소
==================

|Fess| 를 실행하려면 다음 구성요소가 필요합니다.

|Fess| 본체
-----------

전문 검색 시스템의 본체입니다. 웹 인터페이스, 크롤러, 인덱서 등의 기능을 제공합니다.

OpenSearch
----------

검색 엔진으로 OpenSearch를 사용합니다.

- **지원 버전**: OpenSearch 3.10.1
- **필수 플러그인**:

  - opensearch-analysis-fess
  - opensearch-analysis-extension
  - opensearch-minhash
  - opensearch-configsync
  - analysis-nori
  - analysis-smartcn

.. note::

   ``analysis-nori`` 와 ``analysis-smartcn`` 은 OpenSearch 의 공식 플러그인으로, ``opensearch-analysis-fess`` 가 한국어·중국어의 언어별 분석에 사용합니다. 이들이 없으면 ``opensearch-analysis-fess`` 의 한국어와 중국어 토크나이저는 단어를 출력하지 않으며(빈 토크나이저를 반환합니다), 한국어·중국어의 언어별 분석에서 단어를 얻을 수 없습니다. 일본어는 영향을 받지 않습니다. |Fess| 의 Docker 버전이 사용하는 OpenSearch 이미지(``ghcr.io/codelibs/fess-opensearch``)에는 3.10.1 부터 이 2개가 포함되어 있습니다. Docker 이외의 환경(ZIP 버전, RPM / DEB 버전)과 3.10.1 이전의 이미지에서는 OpenSearch 디렉터리에서 ``bin/opensearch-plugin install analysis-nori`` 와 ``bin/opensearch-plugin install analysis-smartcn`` 을 실행하여 설치하십시오. ``bin/fess-setup install opensearch`` 가 설치하는 플러그인은 |Fess| 용 4개뿐입니다.

.. important::

   OpenSearch 버전과 플러그인 버전을 일치시켜야 합니다.
   버전 불일치는 시작 오류 또는 예기치 않은 동작의 원인이 됩니다.

``bin/fess-setup install opensearch`` 는 Linux 와 Windows 에서 |Fess| 용 4개의 플러그인(``analysis-nori`` 와 ``analysis-smartcn`` 제외)을 포함하여 OpenSearch 를 준비합니다. 자세한 내용은 OpenSearch 를 다른 방법으로 설치해야 하는 macOS 의 경우를 포함하여 :doc:`install-linux` 를, 모든 명령에 대해서는 :doc:`fess-setup` 을 참조하십시오.

.. note::

   매니지드 서비스 등 이러한 플러그인을 설치할 수 없는 OpenSearch 를 사용하는 경우에는 ``search_engine.type`` 에 ``vanilla`` 를 지정합니다(|Fess| 15.9 이상). 이 경우 사전 관리 등 일부 기능은 사용할 수 없습니다. 자세한 내용은 :doc:`../config/search-engine-type` 을 참조하십시오.

Java (Docker 버전 제외)
-----------------------

ZIP/RPM/DEB 버전의 경우 Java 21이 필요합니다.

- 권장: `Eclipse Temurin <https://adoptium.net/temurin>`__
- OpenJDK 21도 사용 가능

.. note::

   Docker 버전의 경우 Java는 Docker 이미지에 포함되어 있으므로 별도로 설치할 필요가 없습니다.

다음 단계
==========

시스템 요구사항을 확인하고 적절한 설치 방법을 선택하십시오.

1. :doc:`prerequisites` - 시스템 요구사항 확인
2. 설치 방법 선택:

   - :doc:`install-docker` - Docker 설치
   - :doc:`install-linux` - Linux 설치
   - :doc:`install-windows` - Windows 설치

3. :doc:`run` - |Fess| 시작 및 초기 설정
4. :doc:`security` - 보안 설정(운영 환경의 경우)

자주 묻는 질문
==============

Q: OpenSearch는 필수입니까?
---------------------------

A: 예, 필수입니다. |Fess| 는 검색 엔진으로 OpenSearch를 사용합니다.
Docker 버전의 경우 자동으로 설정됩니다. ZIP 버전에서는 Linux와 Windows에서 ``bin/fess-setup install opensearch`` 로 설정할 수 있습니다. 그 외의 경우에는 수동으로 설치하십시오.

Q: 이전 버전에서 업그레이드할 수 있습니까?
----------------------------------------------

A: 예, 가능합니다. 자세한 내용은 :doc:`upgrade` 를 참조하십시오.

Q: 여러 서버로 구성할 수 있습니까?
----------------------------------

A: 예, 가능합니다. |Fess|\ 와 OpenSearch를 별도의 서버에서 실행할 수 있습니다.
또한 OpenSearch를 클러스터 구성으로 만들어 고가용성과 성능 향상을 도모할 수 있습니다.

다운로드
==========

|Fess| 및 관련 구성요소는 다음에서 다운로드할 수 있습니다:

- |Fess|: `다운로드 사이트 <https://fess.codelibs.org/ko/downloads.html>`__
- **OpenSearch**: `Download OpenSearch <https://opensearch.org/downloads.html>`__
- **Java (Adoptium)**: `Adoptium <https://adoptium.net/>`__
- **Docker**: `Get Docker <https://docs.docker.com/get-docker/>`__

버전 정보
============

이 문서는 다음 버전을 대상으로 합니다:

- |Fess|: 15.10.0
- **OpenSearch**: 3.10.1
- **Java**: 21
- **Docker**: 20.10 이상
- **Docker Compose**: 2.0 이상

이전 버전의 문서에 대해서는 각 버전의 문서를 참조하십시오.
