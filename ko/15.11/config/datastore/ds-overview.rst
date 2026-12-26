==================================
데이터 스토어 커넥터 개요
==================================

개요
====

|Fess| 의 데이터 스토어 커넥터는 웹사이트나 파일 시스템 이외의 데이터 소스에서
콘텐츠를 가져와 인덱싱하는 기능을 제공합니다.

데이터 스토어 커넥터를 사용하여 다음과 같은 소스에서 데이터를 검색 가능하게 만들 수 있습니다:

- 클라우드 스토리지 (Box, Dropbox, Google Drive, OneDrive)
- 협업 도구 (Confluence, Jira, Slack, Notion, Backlog)
- 데이터베이스 (MySQL, PostgreSQL, Oracle 등)
- 기타 시스템 (Git, Salesforce, Wikipedia 덤프 등)

사용 가능한 커넥터
==================

|Fess| 는 다양한 데이터 소스에 대응하는 커넥터를 제공합니다.
많은 커넥터는 플러그인으로 제공되며, 필요에 따라 설치할 수 있습니다.

각 커넥터의 권한 반영, 증분 크롤링, 삭제 처리는 :doc:`ds-support-matrix` 에 정리되어 있습니다.

클라우드 스토리지
------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 커넥터
     - 플러그인
     - 설명
   * - :doc:`ds-box`
     - fess-ds-box
     - Box.com의 파일 및 폴더를 크롤링
   * - :doc:`ds-dropbox`
     - fess-ds-dropbox
     - Dropbox의 파일 및 폴더를 크롤링
   * - :doc:`ds-gsuite`
     - fess-ds-gsuite
     - Google Drive를 크롤링
   * - :doc:`ds-microsoft365`
     - fess-ds-microsoft365
     - OneDrive, SharePoint, Outlook 메일 등을 크롤링

협업 도구
----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 커넥터
     - 플러그인
     - 설명
   * - :doc:`ds-atlassian`
     - fess-ds-atlassian
     - Confluence, Jira를 크롤링
   * - :doc:`ds-slack`
     - fess-ds-slack
     - Slack의 메시지 및 파일을 크롤링
   * - :doc:`ds-sharepoint`
     - fess-ds-sharepoint
     - 온프레미스 SharePoint Server 사이트를 크롤링
   * - :doc:`ds-notion`
     - fess-ds-notion
     - Notion의 페이지 및 데이터베이스를 크롤링
   * - :doc:`ds-backlog`
     - fess-ds-backlog
     - Backlog의 이슈, Wiki 페이지, 문서, 파일을 크롤링
   * - :doc:`ds-kintone`
     - fess-ds-kintone
     - kintone의 레코드를 크롤링

개발·운영 도구
----------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 커넥터
     - 플러그인
     - 설명
   * - :doc:`ds-git`
     - fess-ds-git
     - Git 리포지토리의 소스 코드를 크롤링
   * - :doc:`ds-github`
     - fess-ds-github
     - GitHub의 이슈, 풀 리퀘스트, 텍스트 파일을 크롤링
   * - :doc:`ds-gitlab`
     - fess-ds-gitlab
     - GitLab의 이슈, 머지 리퀘스트, 파일, Wiki를 크롤링
   * - :doc:`ds-redmine`
     - fess-ds-redmine
     - Redmine의 일감과 Wiki 페이지를 크롤링
   * - :doc:`ds-salesforce`
     - fess-ds-salesforce
     - Salesforce 오브젝트를 크롤링
   * - :doc:`ds-servicenow`
     - fess-ds-servicenow
     - ServiceNow의 지식 문서를 크롤링

데이터베이스·파일
----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 커넥터
     - 플러그인
     - 설명
   * - :doc:`ds-database`
     - fess-ds-db
     - JDBC 호환 데이터베이스에서 데이터를 가져옴
   * - :doc:`ds-csv`
     - fess-ds-csv
     - CSV 파일에서 데이터를 가져옴
   * - :doc:`ds-json`
     - fess-ds-json
     - JSON 파일에서 데이터를 가져옴
   * - :doc:`ds-wikipedia`
     - fess-ds-wikipedia
     - Wikipedia(MediaWiki) 덤프 파일의 페이지를 크롤링

커넥터 설치
======================

플러그인 설치
------------------------

데이터 스토어 커넥터 플러그인은 관리 화면에서 설치할 수 있습니다.

관리 화면에서
~~~~~~~~~~~~~~

1. 관리 화면에 로그인
2. "시스템" → "플러그인"으로 이동
3. "설치" 버튼 클릭
4. "원격" 탭에서 설치할 플러그인 선택 (또는 "로컬" 탭에서 JAR 파일 업로드)
5. "설치" 클릭
6. |Fess| 재시작


데이터 스토어 설정 기본
=======================

데이터 스토어 커넥터 설정은 관리 화면의 "크롤러" → "데이터 저장소"에서 수행합니다.

공통 설정 항목
--------------

모든 데이터 스토어 커넥터에 공통되는 설정 항목:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 항목
     - 설명
   * - 이름
     - 설정의 식별명
   * - 설명
     - 설정에 대한 설명문
   * - 핸들러 이름
     - 사용할 커넥터의 핸들러 이름 (예: ``CsvDataStore``)
   * - 파라미터
     - 커넥터 고유의 설정 파라미터 (key=value 형식)
   * - 스크립트
     - 인덱스 필드 매핑 스크립트
   * - 부스트
     - 검색 결과 우선순위
   * - 권한
     - 이 설정으로 크롤링된 문서의 접근 권한
   * - 가상 호스트
     - 이 설정을 적용할 가상 호스트
   * - 표시 순서
     - 설정 목록에서의 표시 순서
   * - 사용
     - 이 설정을 활성화할지 여부

파라미터 설정
----------------

파라미터는 개행 구분의 ``key=value`` 형식으로 지정합니다:

::

    api.key=xxxxxxxxxxxxx
    folder.id=0
    max.depth=3

스크립트 설정
--------------

스크립트에서는 가져온 데이터를 |Fess| 의 인덱스 필드에 매핑합니다.
각 행의 왼쪽이 |Fess| 의 인덱스 필드, 오른쪽이 커넥터에서 가져온 필드입니다.

다음은 CSV 커넥터 (헤더 행에 ``link``, ``subject``, ``body`` 열이 있는 경우)의 예입니다:

::

    url=link
    title=subject
    content=body

.. note::

   스크립트에서 참조할 수 있는 필드 이름은 커넥터마다 다릅니다.
   Box/Dropbox/Google Drive/OneDrive에서는 ``file.*``, Slack에서는 ``message.*``,
   Jira에서는 ``issue.*`` 와 같이 가져온 오브젝트를 프리픽스를 붙여 참조합니다.
   한편, CSV·JSON·데이터베이스 커넥터는 프리픽스를 사용하지 않고 필드 이름을 직접 참조합니다:

   - CSV: 헤더 행의 열 이름 (``has_header_line=true`` 인 경우), 또는 ``cell1``, ``cell2`` ... (1 시작 열 인덱스). 추가로 ``csvfile``, ``csvfilename`` 을 사용할 수 있습니다.
   - JSON: JSON 오브젝트의 필드 이름
   - 데이터베이스: SELECT 결과의 열 이름 (별칭)

   각 커넥터의 자세한 내용은 개별 문서를 참조하십시오.

인증 설정
=========

많은 데이터 스토어 커넥터는 OAuth 2.0, API 키, 서비스 계정 등을 통한 인증이 필요합니다.

인증 파라미터는 커넥터마다 다릅니다.
각 커넥터의 문서에서 필요한 인증 설정을 확인하십시오.

공통 파라미터
==============

모든 데이터 스토어 커넥터에 공통되는 파라미터:

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - 파라미터
     - 기본값
     - 설명
   * - ``readInterval``
     - ``0``
     - 레코드 처리 사이의 대기 시간 (밀리초). 대량 데이터 처리 시 서버 부하를 줄이기 위해 사용합니다.
   * - ``script_type``
     - ``javascript``
     - 인덱스 필드 매핑에 사용하는 스크립트 엔진 종류. JavaScript가 |Fess| 에 내장된 스크립트
       엔진이며, 데이터 스토어 설정의 신규 작성 화면에는 ``script_type=javascript`` 가 미리
       입력됩니다. ``groovy`` 는 ``fess-script-groovy`` 플러그인을 통해 계속 사용할 수 있습니다.
       ``script_type`` 이 기록되어 있지 않은 설정은 Groovy로 취급되므로, 15.9 이전에 작성된
       설정은 그대로 동작합니다. 자세한 내용은 :doc:`../scripting-overview` 를 참조하십시오.

문제 해결
======================

커넥터가 표시되지 않음
----------------------

1. 플러그인이 올바르게 설치되었는지 확인
2. |Fess| 재시작
3. 로그에서 오류가 없는지 확인

인증 오류
----------

1. 인증 정보가 올바른지 확인
2. 토큰 유효 기간 확인
3. 필요한 권한이 부여되었는지 확인
4. 서비스 측에서 API 액세스가 허용되었는지 확인

데이터를 가져올 수 없음
-----------------------

1. 파라미터 형식이 올바른지 확인
2. 대상 폴더/파일에 대한 액세스 권한 확인
3. 필터 설정 확인
4. 로그에서 자세한 오류 메시지 확인

디버그 설정
------------

문제를 조사할 때는 로그 레벨을 조정합니다. 데이터 스토어 크롤링은 크롤러 프로세스에서
실행되므로, 크롤러용 로그 설정 파일을 편집합니다:

``app/WEB-INF/env/crawler/resources/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.ds" level="DEBUG"/>

참고 정보
=========

- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- :doc:`../../admin/plugin-guide` - 플러그인 관리 가이드
- :doc:`../../api/admin/api-admin-dataconfig` - 데이터 스토어 설정 API
