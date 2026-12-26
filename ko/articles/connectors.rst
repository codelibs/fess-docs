==============================================
|Fess|\ 가 크롤링할 수 있는 대상: 커넥터 목록
==============================================

들어가며
========

이 페이지에서는 Apache License 2.0으로 공개된 오픈 소스 엔터프라이즈 검색 서버 |Fess|\ 가 검색 대상으로 삼을 수 있는 소스를 정리합니다.
소스별로 무엇을 가져오는지, 그리고 소스의 권한이 함께 전달되는지를 보여 줍니다.
내용은 |Fess| 15.10을 기준으로 하며, 여기에 나열한 플러그인은 버전 15.10.0으로 공개되어 있습니다.

|Fess|\ 는 두 가지 방법으로 콘텐츠를 수집합니다.

- **크롤링**: |Fess|\ 가 웹 사이트의 링크를 따라가고, 파일 서버와 오브젝트 스토리지의 디렉터리를 탐색합니다
- **데이터 저장소 플러그인**\ (``fess-ds-*``): 플러그인이 API, 데이터베이스 또는 파일을 통해 서비스의 레코드나 파일을 읽습니다

크롤링하기 전에 권한 확인하기
=============================

웹, 파일 시스템, 데이터 저장소 중 어느 것이든 새 크롤링 설정의 **권한** 항목에는 ``{role}guest``\ 가 들어 있습니다.
로그인하지 않은 사용자는 이 역할을 가지고 있으므로, 그대로 두면 **소스에서 접근이 제한된 문서를 포함하여** 이 설정이 등록하는 모든 문서를 로그인하지 않은 사용자가 찾을 수 있습니다.

누가 무엇을 볼 수 있는지 제한하려면 첫 크롤링 전에 다음 중 하나를 수행합니다.

- **권한**\ 에서 ``{role}guest``\ 를 삭제하고, 문서를 볼 수 있어야 하는 그룹이나 역할을 입력하거나, 소스의 권한으로 지정되도록 합니다
- **시스템** → **일반**\ 에서 **로그인 필요**\ 를 켜서 누구도 로그인하지 않고는 검색할 수 없게 합니다. 로그인한 사용자는 ``guest`` 역할이 따로 할당되지 않는 한 이 역할을 가지지 않으므로, 문서의 다른 역할 중 자신이 가진 것이 있는 문서만 볼 수 있습니다. 따라서 역할이 ``guest``\ 뿐인 문서는 이 사용자에게 보이지 않습니다

소스의 권한을 가져오는 것은 작업의 절반일 뿐입니다. 검색하는 사용자는 LDAP, Active Directory 또는 싱글 사인온을 통해 |Fess|\ 에서도 같은 사용자 이름이나 그룹 이름을 가지고 있어야 합니다.
권한은 문서를 크롤링할 때 인덱스에 기록되므로, 소스에서 변경한 내용은 해당 문서를 다시 크롤링하기 전까지 검색에 반영되지 않습니다.
``guest`` 역할은 기본 제공 ``admin`` 사용자에게도 부여되므로, 다른 사용자로 확인하십시오.

웹 사이트, 파일 시스템, 오브젝트 스토리지
=========================================

이러한 소스는 **크롤러** → **웹** 또는 **크롤러** → **파일 시스템**\ 에서 크롤링합니다.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 소스
     - 가져오는 내용
     - 소스의 권한
   * - `웹 사이트(HTTP, HTTPS) <https://fess.codelibs.org/ko/stable/admin/webconfig-guide.html>`__
     - 링크를 따라 도달하는 페이지와 파일
     - 아니요. 크롤링 설정의 **권한**\ 만 적용됩니다
   * - `Windows 파일 공유와 NAS(SMB) <https://fess.codelibs.org/ko/stable/admin/fileconfig-guide.html>`__
     - ``smb://`` 및 ``smb1://`` 경로의 파일
     - 예, 기본적으로 가져옵니다: 각 파일의 접근 제어 목록(ACL). 공유 권한은 읽지 않습니다
   * - `로컬 디렉터리와 마운트한 디렉터리 <https://fess.codelibs.org/ko/stable/admin/fileconfig-guide.html>`__
     - |Fess| 서버의 ``file:`` 경로에 있는 파일
     - 예, 기본적으로 가져옵니다: Windows에서는 ACL. Linux에서는 파일의 소유자와 그룹만이며, 그룹에 읽기 권한이 없어도 적용됩니다. 마운트한 NAS의 것을 포함하여 POSIX ACL은 읽지 않습니다
   * - `FTP 서버 <https://fess.codelibs.org/ko/stable/admin/fileconfig-guide.html>`__
     - ``ftp://`` 경로의 파일
     - 예, 기본적으로 가져옵니다: 서버가 반환하는 소유자와 그룹. 그룹에 읽기 권한이 없어도 적용됩니다
   * - `Amazon S3 및 S3 호환 스토리지 <https://fess.codelibs.org/ko/stable/admin/fileconfig-guide.html>`__
     - ``s3://`` 경로의 객체(\ ``fess-storage-s3`` 플러그인 사용)
     - 아니요
   * - `Google Cloud Storage <https://fess.codelibs.org/ko/stable/admin/fileconfig-guide.html>`__
     - ``gcs://`` 경로의 객체(\ ``fess-storage-gcs`` 플러그인 사용)
     - 아니요

두 스토리지 플러그인은 Docker 이미지에 포함되어 있습니다. ZIP, RPM, DEB 패키지를 사용하는 경우에는 먼저 설치하십시오.
파일 서버에 대한 자세한 내용은 :doc:`file-server-search`\ 를 참조하십시오.
JavaScript로 콘텐츠를 생성하는 페이지에는 `Playwright 크롤러 플러그인 <https://fess.codelibs.org/ko/stable/config/crawler-advanced.html>`__\ 이 필요합니다.

데이터 저장소 플러그인
======================

ZIP, RPM, DEB 패키지를 사용하는 경우 데이터 저장소 플러그인은 **시스템** → **플러그인**\ 에서 추가합니다(추가한 뒤 |Fess|\ 를 재시작하십시오).
Docker를 사용하는 경우에는 관리 콘솔에서 설치한 플러그인이 컨테이너를 다시 생성하면 사라지므로, ``FESS_PLUGINS``\ 에 나열합니다(예: ``fess-ds-slack:15.10.0``).
그런 다음 **크롤러** → **데이터 저장소**\ 에서 설정을 생성합니다.

마지막 열의 **예**\ 는 플러그인이 소스에서 권한을 읽는다는 뜻입니다.
별도의 설명이 없는 한, 데이터 저장소 설정의 스크립트에서 해당 열에 표시한 대로 ``role``\ 에 매핑해야만 권한이 문서에 전달됩니다.

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - 소스와 플러그인
     - 가져오는 내용
     - 소스의 권한
   * - `Box <https://fess.codelibs.org/ko/stable/config/datastore/ds-box.html>`__ (``fess-ds-box``)
     - 엔터프라이즈에 속한 사용자의 파일
     - 예: 파일과 폴더의 공동 작업(collaboration). ``role=file.roles``\ 를 매핑합니다
   * - `Dropbox <https://fess.codelibs.org/ko/stable/config/datastore/ds-dropbox.html>`__ (``fess-ds-dropbox``)
     - 파일과 Dropbox Paper 문서
     - 팀 계정의 경우 부분적으로 지원: 멤버의 파일에는 해당 멤버가 부여됩니다. 팀 폴더의 파일에는 폴더의 구성원 정보를 읽지 않으므로 **팀의 모든 멤버**\ 가 부여됩니다. 개별 파일의 공유 설정은 읽지 않습니다. ``role=file.roles`` 또는 ``role=paper.roles``\ 를 매핑합니다
   * - `Google Drive <https://fess.codelibs.org/ko/stable/config/datastore/ds-gsuite.html>`__ (``fess-ds-gsuite``)
     - Google Drive의 파일
     - 예: Drive의 공유 설정. 링크만을 통한 공유는 접근 권한을 부여하지 않습니다. 공유 드라이브에서는 폴더 권한을 읽지 않으므로, 접근이 제한된 폴더의 파일도 공유 드라이브의 모든 멤버에게 보이는 것으로 처리됩니다. ``role=file.roles``\ 를 매핑합니다
   * - `OneDrive <https://fess.codelibs.org/ko/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - OneDrive 및 기타 Microsoft 365 드라이브의 파일
     - 예: 각 파일에 접근할 수 있는 사용자와 그룹, 그리고 사용자 OneDrive의 소유자. Microsoft 365 그룹 드라이브의 모든 파일에는, 파일이 더 적은 사람에게 제한되어 있더라도 그룹 전체가 함께 부여됩니다. ``role=file.roles``\ 를 매핑합니다
   * - `Microsoft Teams <https://fess.codelibs.org/ko/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - 채널 메시지, 그리고 ``chat_id``\ 로 지정한 채팅의 메시지
     - 예: 채널 또는 채팅 멤버. ``role=message.roles``\ 를 매핑합니다
   * - `OneNote <https://fess.codelibs.org/ko/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - 사용자, 그룹, 사이트의 전자 필기장
     - 부분적으로 지원: 사용자 또는 그룹 전자 필기장의 소유자. 사이트 전자 필기장: 아니요. ``role=notebook.roles``\ 를 매핑합니다
   * - `SharePoint Online <https://fess.codelibs.org/ko/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - 목록 항목과 페이지. 문서 라이브러리는 각각 한 건으로 등록합니다(라이브러리 안의 파일은 OneDrive 데이터 저장소가 가져옵니다)
     - 목록과 페이지: 아니요. 문서 라이브러리 항목: 라이브러리 루트의 권한(\ ``role=doclib.roles`` 사용)
   * - `SharePoint Server <https://fess.codelibs.org/ko/stable/config/datastore/ds-sharepoint.html>`__ (``fess-ds-sharepoint``)
     - 온프레미스 서버의 문서 라이브러리 파일, 목록 항목, 첨부 파일
     - 예, 스크립트 항목 없이 적용됩니다: SharePoint 사용자와 그룹
   * - `Confluence와 Jira <https://fess.codelibs.org/ko/stable/config/datastore/ds-atlassian.html>`__ (``fess-ds-atlassian``)
     - Confluence 콘텐츠와 Jira 이슈(Cloud, Server, Data Center)
     - 아니요
   * - `Slack <https://fess.codelibs.org/ko/stable/config/datastore/ds-slack.html>`__ (``fess-ds-slack``)
     - 채널 메시지와, 선택적으로 파일. 다이렉트 메시지는 가져오지 않습니다
     - 예, 활성화한 경우: 비공개 채널의 멤버. ``include_private=true``\ 와 ``permission_sync=true``\ 를 설정하고 ``role=message.roles``\ 를 매핑합니다. ``permission_sync``\ 가 없으면 비공개 채널 메시지에는 설정의 **권한**\ 만 부여됩니다
   * - `Notion <https://fess.codelibs.org/ko/stable/config/datastore/ds-notion.html>`__ (``fess-ds-notion``)
     - 통합(integration)에 공유된 페이지와 데이터베이스 행
     - 아니요: Notion API가 권한을 제공하지 않습니다
   * - `Backlog <https://fess.codelibs.org/ko/stable/config/datastore/ds-backlog.html>`__ (``fess-ds-backlog``)
     - 이슈, Wiki 페이지, 문서(Documents), 파일
     - 예: 프로젝트 멤버. ``role=backlog.roles``\ 를 매핑합니다
   * - `Git 리포지토리 <https://fess.codelibs.org/ko/stable/config/datastore/ds-git.html>`__ (``fess-ds-git``)
     - 리포지토리의 파일
     - 아니요
   * - `Salesforce <https://fess.codelibs.org/ko/stable/config/datastore/ds-salesforce.html>`__ (``fess-ds-salesforce``)
     - 표준 객체와 사용자 정의 객체
     - 아니요
   * - `데이터베이스 <https://fess.codelibs.org/ko/stable/config/datastore/ds-database.html>`__ (``fess-ds-db``)
     - JDBC를 통해 실행한 SQL 쿼리가 반환하는 행
     - 자동으로는 아니요: 스크립트에서 열의 값으로 ``role``\ 을 설정할 수 있습니다
   * - `CSV 파일 <https://fess.codelibs.org/ko/stable/config/datastore/ds-csv.html>`__ (``fess-ds-csv``)
     - CSV 파일의 행
     - 자동으로는 아니요: 스크립트에서 열의 값으로 ``role``\ 을 설정할 수 있습니다
   * - `JSON 파일 <https://fess.codelibs.org/ko/stable/config/datastore/ds-json.html>`__ (``fess-ds-json``)
     - 서버에 있는 JSON 및 JSON Lines 파일의 레코드
     - 자동으로는 아니요: 스크립트에서 필드의 값으로 ``role``\ 을 설정할 수 있습니다
   * - `Wikipedia <https://fess.codelibs.org/ko/stable/config/datastore/ds-wikipedia.html>`__ (``fess-ds-wikipedia``)
     - Wikipedia 및 기타 MediaWiki 사이트의 덤프에 있는 페이지
     - 아니요

설정의 **권한**\ 은 보통 소스에서 가져온 역할에 추가된다는 점에 유의하십시오. 따라서 거기에 ``{role}guest``\ 를 남겨 두면 해당 문서가 로그인하지 않은 사용자에게 보입니다.
Google Drive, Dropbox, 데이터베이스, CSV 파일, JSON 파일은 ``role``\ 을 매핑한 경우 다르게 동작합니다. 스크립트의 값이 **권한** 항목을 대체합니다.
데이터베이스, CSV 파일, JSON 파일의 경우 값은 단순한 이름이 아니라 ``1alice``\ (사용자), ``2sales``\ (그룹), ``Rguest``\ 와 같은 역할 문자열이어야 합니다.
플러그인마다 사용자 이름의 형식이나 공유 링크의 처리 방식 등 고유한 조건이 있습니다. 해당 설정 페이지를 읽고, 문서를 보아서는 안 되는 사용자로 확인하십시오.

소스가 목록에 없는 경우
=======================

데이터 저장소 플러그인을 직접 작성하거나(:doc:`guide-17`), API를 통해 문서를 등록할 수 있습니다(:doc:`guide-11`).

다음 단계
=========

- 데이터 저장소의 설정 항목, 스크립트, 라벨, 스케줄이 동작하는 방식: :doc:`datastore-basics`
- 사용자와 그룹별로 결과 제한하기: :doc:`guide-05`
- 인터넷 접속이 없는 곳에서 |Fess| 실행하기: :doc:`self-hosted-offline-search`
