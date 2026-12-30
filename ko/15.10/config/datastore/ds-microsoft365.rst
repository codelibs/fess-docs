==================================
Microsoft 365 커넥터
==================================

개요
====

Microsoft 365 커넥터는 Microsoft 365 서비스(OneDrive, OneNote, Teams, SharePoint)에서 데이터를 가져와
|Fess| 인덱스에 등록하는 기능을 제공합니다.

이 기능을 사용하려면 ``fess-ds-microsoft365`` 플러그인이 필요합니다.

지원 서비스
============

- **OneDrive**: 사용자 드라이브, 그룹 드라이브, 공유 문서
- **OneNote**: 노트북(사이트, 사용자, 그룹)
- **Teams**: 채널, 메시지, 채팅
- **SharePoint Document Libraries**: 문서 라이브러리 메타데이터
- **SharePoint Lists**: 목록과 목록 항목
- **SharePoint Pages**: 사이트 페이지, 뉴스 기사

전제 조건
=========

1. 플러그인 설치가 필요합니다
2. Azure AD 애플리케이션 등록이 필요합니다
3. Microsoft Graph API 권한 설정과 관리자 동의가 필요합니다
4. Java 21, |Fess| 15.2.0 이상

플러그인 설치
------------------------

방법 1: JAR 파일 직접 배치

::

    # CodeLibs 저장소에서 다운로드 (15.8.0 이후는 Maven Central 에 없음)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # 배치
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # 또는
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

방법 2: 소스에서 빌드

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

설치 후 |Fess|\ 를 재시작하세요.

설정 방법
=========

관리 화면에서 "크롤러" → "데이터 스토어" → "새로 만들기"에서 설정합니다.

기본 설정
---------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 항목
     - 설정 예
   * - 이름
     - Microsoft 365 OneDrive
   * - 핸들러 이름
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore
   * - 활성화
     - 켬

.. warning::

   "새로 만들기" 화면은 "권한" 필드에 ``{role}guest`` 를 미리 입력합니다. OneDrive, OneNote, Teams, SharePoint 문서 라이브러리, SharePoint 목록, SharePoint 페이지 데이터 스토어는 "권한" 필드의 값을 모든 문서의 역할(``file.roles`` , ``message.roles`` 등)에 추가합니다. 그대로 두면 개인 OneDrive의 파일과 Teams 채팅 메시지를 포함한 모든 문서를 로그인하지 않은 사용자를 비롯한 누구나 검색할 수 있게 됩니다. Microsoft 365의 권한을 적용하려면 "권한" 필드에서 ``{role}guest`` 를 삭제하고 다시 크롤링하십시오. SharePoint 목록과 페이지, OneNote 사이트 노트북에는 Microsoft 365의 권한이 부여되지 않으므로, 열람자를 ``default_permissions`` 나 "권한" 필드에 지정하지 않으면 아무도 검색할 수 없습니다.

파라미터 설정(공통)
-------------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

공통 파라미터 목록
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``tenant``
     - 예
     - Azure AD 테넌트 ID
   * - ``client_id``
     - 예
     - 앱 등록 클라이언트 ID
   * - ``client_secret``
     - 예( ``username`` 과 ``password`` 를 지정하면 불필요)
     - 앱 등록 클라이언트 시크릿
   * - ``username``
     - 아니오
     - 위임 인증의 사용자 이름. ``OneNoteDataStore`` 에 필수(아래 "데이터 스토어별 필요 권한" 참조)
   * - ``password``
     - 아니오
     - 위임 인증의 비밀번호. 항상 ``username`` 과 함께 지정
   * - ``number_of_threads``
     - 아니오
     - 병렬 처리 스레드 수(기본값: 1)
   * - ``ignore_error``
     - 아니오
     - 오류 시에도 처리 계속(기본값: false)
   * - ``max_content_length``
     - 아니오
     - 가져올 콘텐츠의 최대 크기(기본값: -1, 무제한)
   * - ``cache_size``
     - 아니오
     - 사용자·그룹 정보의 캐시 크기(기본값: 10000)
   * - ``proxy_host``
     - 아니오
     - HTTP 프록시 호스트
   * - ``proxy_port``
     - 아니오
     - HTTP 프록시 포트
   * - ``proxy_username``
     - 아니오
     - 프록시 인증 사용자명
   * - ``proxy_password``
     - 아니오
     - 프록시 인증 비밀번호

Azure AD 애플리케이션 등록
==========================

1. Azure Portal에서 애플리케이션 등록
---------------------------------------

https://portal.azure.com 에서 Azure Active Directory를 열기:

1. "앱 등록" → "새 등록" 클릭
2. 애플리케이션 이름 입력
3. 지원되는 계정 유형 선택
4. "등록" 클릭

2. 클라이언트 시크릿 생성
--------------------------

"인증서 및 비밀"에서:

1. "새 클라이언트 시크릿" 클릭
2. 설명과 유효기간 설정
3. 시크릿 값 복사(나중에 확인할 수 없으므로 주의)

3. API 권한 추가
----------------

"API 권한"에서:

1. "권한 추가" 클릭
2. "Microsoft Graph" 선택
3. "애플리케이션 권한" 선택(OneNote는 "위임된 권한". 아래 OneNoteDataStore 참조)
4. 필요한 권한 추가(아래 참조)
5. "관리자 동의 부여" 클릭

데이터 스토어별 필요 권한
============================

OneDriveDataStore
-----------------

필수 권한:

- ``Files.Read.All``

조건부 권한:

- ``User.Read.All`` - user_drive_crawler=true인 경우
- ``Group.Read.All`` - group_drive_crawler=true인 경우
- ``Sites.Read.All`` - shared_documents_drive_crawler=true인 경우

OneNoteDataStore
----------------

.. note::

   Microsoft가 2025년 3월 31일에 Microsoft Graph OneNote API의 앱 전용 액세스를 폐지했으므로, ``OneNoteDataStore`` 는 사용자로 로그인해야 합니다. OneNote용 데이터 스토어 설정의 파라미터에만 ``username`` 과 ``password`` 를 지정하십시오(여기에는 ``client_secret`` 이 필요 없습니다). 둘 중 하나만 지정하면 오류가 됩니다. 앱 등록에서 "퍼블릭 클라이언트 흐름 허용"을 켜고, 아래 권한을 **위임된 권한** 으로 부여한 뒤 관리자 동의를 하십시오. 이 계정에는 다단계 인증이나 이 로그인을 차단하는 조건부 액세스 정책이 적용되어서는 안 됩니다(Microsoft가 사용 중단 예정으로 지정한 리소스 소유자 암호 자격 증명 흐름을 사용합니다). 크롤링은 이 계정이 볼 수 있는 범위에만 미칩니다. 읽을 수 있는 사이트의 전자 필기장, 멤버로 속한 그룹의 전자 필기장이 대상이며, 개인 전자 필기장은 소유자가 이 계정에 공유한 것만 해당합니다.

필수 권한:

- ``Notes.Read.All``

조건부 권한:

- ``User.Read.All`` - user_note_crawler=true인 경우
- ``Group.Read.All`` - group_note_crawler=true인 경우
- ``Sites.Read.All`` - site_note_crawler=true인 경우

TeamsDataStore
--------------

필수 권한:

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

조건부 권한:

- ``Chat.Read.All`` - chat_id를 지정하는 경우
- ``Files.Read.All`` - append_attachment=true인 경우

SharePointDocLibDataStore
-------------------------

필수 권한:

- ``Files.Read.All``
- ``Sites.Read.All``

또는 ``Sites.Selected`` (site_id 지정 시, 사이트마다 설정 필요)

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

필수 권한:

- ``Sites.Read.All``

또는 ``Sites.Selected`` (site_id 지정 시, 사이트마다 설정 필요)

스크립트 설정
=============

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

사용 가능한 필드:

- ``file.name`` - 파일명
- ``file.description`` - 파일 설명
- ``file.contents`` - 텍스트 콘텐츠
- ``file.mimetype`` - MIME 타입
- ``file.filetype`` - 파일 타입
- ``file.created`` - 생성 일시
- ``file.last_modified`` - 최종 수정 일시
- ``file.size`` - 파일 크기
- ``file.web_url`` - 브라우저에서 열 URL
- ``file.url`` - 파일 URL
- ``file.id`` - 드라이브 항목 ID
- ``file.ctag`` - 변경 태그(cTag)
- ``file.etag`` - 엔티티 태그(eTag)
- ``file.webdav_url`` - WebDAV URL
- ``file.parent_id`` - 상위 폴더 ID
- ``file.parent_name`` - 상위 폴더 이름
- ``file.parent_path`` - 상위 폴더 경로
- ``file.roles`` - 액세스 권한

.. note::

   위 항목 외에도 ``file.createdby_user`` , ``file.last_modifiedby_user`` , ``file.image`` ,
   ``file.video`` , ``file.special_folder`` 등의 Microsoft Graph 메타데이터 필드를 사용할 수 있습니다.

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

사용 가능한 필드:

- ``notebook.name`` - 노트북 이름
- ``notebook.contents`` - 섹션과 페이지의 통합 콘텐츠. 섹션 그룹 안의 페이지는 인덱싱되지 않습니다
- ``notebook.size`` - 콘텐츠 크기(문자 수)
- ``notebook.created`` - 생성 일시
- ``notebook.last_modified`` - 최종 수정 일시
- ``notebook.web_url`` - 브라우저에서 열 URL
- ``notebook.roles`` - 액세스 권한

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

사용 가능한 필드:

- ``message.title`` - 메시지 제목
- ``message.content`` - 메시지 콘텐츠
- ``message.body`` - 메시지 본문(HTML 포함 원시 데이터)
- ``message.subject`` - 메시지 제목(subject)
- ``message.summary`` - 메시지 요약
- ``message.importance`` - 중요도
- ``message.from`` - 발신자 정보
- ``message.created_date_time`` - 생성 일시
- ``message.last_modified_date_time`` - 최종 수정 일시
- ``message.last_edited_date_time`` - 최종 편집 일시
- ``message.deleted_date_time`` - 삭제 일시
- ``message.web_url`` - 브라우저에서 열 URL
- ``message.id`` - 메시지 ID
- ``message.etag`` - 엔티티 태그
- ``message.locale`` - 로케일
- ``message.chat_id`` - 채팅 ID
- ``message.reply_to_id`` - 답장 대상 메시지 ID
- ``message.channel_identity`` - 채널 식별 정보(팀 ID·채널 ID)
- ``message.mentions`` - 멘션 정보
- ``message.attachments`` - 첨부 파일 정보
- ``message.replies`` - 답장 메시지
- ``message.hosted_contents`` - 인라인 콘텐츠(이미지 등)
- ``message.roles`` - 액세스 권한

최상위 레벨 필드(채널 메시지의 경우에만 설정됩니다):

- ``team`` - 팀(Microsoft Graph의 ``Group`` 오브젝트)
- ``channel`` - 채널(Microsoft Graph의 ``Channel`` 오브젝트)
- ``parent`` - 상위 메시지(답장 메시지인 경우에 설정)

.. note::

   플러그인 15.10.1 이상에서는 공유된 기록이 인덱싱 대상의 첫 메시지까지 거슬러 올라가는 멤버에게만 채팅의 역할을 부여합니다. 기록의 일부만 공유받은 멤버는 해당 채팅을 검색할 수 없습니다. 업데이트 후 바로 반영하려면 다시 크롤링하십시오.

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

사용 가능한 필드:

- ``doclib.name`` - 문서 라이브러리 이름
- ``doclib.description`` - 라이브러리 설명
- ``doclib.content`` - 검색용 통합 콘텐츠
- ``doclib.created`` - 생성 일시
- ``doclib.modified`` - 최종 수정 일시
- ``doclib.url`` - SharePoint URL
- ``doclib.web_url`` - 브라우저에서 열 URL
- ``doclib.id`` - 문서 라이브러리 ID
- ``doclib.type`` - 문서 타입
- ``doclib.site_name`` - 사이트 이름
- ``doclib.site_url`` - 사이트 URL
- ``doclib.roles`` - 액세스 권한

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

사용 가능한 필드:

- ``item.title`` - 목록 항목 제목
- ``item.content`` - 텍스트 콘텐츠
- ``item.created`` - 생성 일시
- ``item.modified`` - 최종 수정 일시
- ``item.url`` - SharePoint URL
- ``item.web_url`` - 브라우저에서 열 URL
- ``item.id`` - 목록 항목 ID
- ``item.content_type`` - 콘텐츠 타입
- ``item.fields`` - 모든 필드의 맵
- ``item.roles`` - 액세스 권한

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

사용 가능한 필드:

- ``page.title`` - 페이지 제목
- ``page.content`` - 페이지 콘텐츠
- ``page.created`` - 생성 일시
- ``page.modified`` - 최종 수정 일시
- ``page.url`` - SharePoint URL
- ``page.web_url`` - 브라우저에서 열 URL
- ``page.id`` - 페이지 ID
- ``page.description`` - 페이지 설명
- ``page.author`` - 작성자
- ``page.type`` - 페이지 타입(news/article/page)
- ``page.site_name`` - 사이트 이름
- ``page.site_url`` - 사이트 URL
- ``page.promotion_state`` - 프로모션 상태
- ``page.roles`` - 액세스 권한

.. note::

   플러그인 15.10.1 이상에서는 게시되지 않은 페이지(초안 및 체크아웃된 페이지. 게시되지 않은 변경이 있는 게시된 페이지 포함)를 인덱싱하지 않습니다. 이전에 등록한 문서는 유효 기간까지 남습니다. ``keep_expires_docs=false`` 를 지정하면 다음에 성공한 크롤링에서 삭제됩니다.

데이터 스토어별 추가 파라미터
==============================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Microsoft 365 그룹 드라이브(``group_drive_crawler``)의 모든 파일에는 파일 자체 권한의 역할에 더해 그룹의 역할이 부여됩니다. 따라서 그룹의 일부 멤버에게만 공유한 파일이나 폴더도 그룹의 모든 멤버가 검색할 수 있습니다. 이러한 파일을 인덱싱하지 않으려면 ``exclude_pattern`` 으로 제외하십시오. 이는 파일의 URL(``file.url`` , 퍼센트 인코딩된 형식) 전체와 일치해야 하는 정규 표현식입니다(예: ``exclude_pattern=.*/Confidential/.*`` ). 이 패턴은 해당 데이터 스토어 설정이 크롤링하는 모든 드라이브에 적용됩니다.

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
-----------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

사용 예
=======

OneDrive 전체 드라이브 크롤링
------------------------------

파라미터:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

스크립트:

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

특정 팀의 Teams 메시지 크롤링
------------------------------

파라미터:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

스크립트:

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

SharePoint 목록 크롤링
-----------------------

파라미터:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

스크립트:

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

문제 해결
=========

인증 오류
---------

**증상**: ``Authentication failed`` 또는 ``Insufficient privileges``

**확인 사항**:

1. 테넌트 ID, 클라이언트 ID, 클라이언트 시크릿이 올바른지 확인
2. Azure Portal에서 필요한 API 권한이 부여되었는지 확인
3. 관리자 동의가 부여되었는지 확인
4. 클라이언트 시크릿 유효기간 확인

API 속도 제한 오류
------------------

**증상**: ``429 Too Many Requests``

**해결 방법**:

1. ``number_of_threads``\ 를 줄임(1 또는 2로 설정)
2. 크롤링 간격을 늘림
3. ``ignore_error=true``\ 를 설정하여 계속 처리

데이터를 가져올 수 없음
------------------------

**증상**: 크롤링은 성공하지만 문서가 0개

**확인 사항**:

1. 대상 데이터가 존재하는지 확인
2. API 권한이 올바르게 설정되었는지 확인
3. 사용자/그룹 드라이브 크롤러 설정 확인
4. 로그에서 오류 메시지 확인

SharePoint 사이트 ID 확인 방법
------------------------------

PowerShell로 확인:

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

또는 Microsoft Graph API로:

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

대량 데이터 크롤링
------------------

**해결 방법**:

1. 여러 데이터 스토어로 분할(사이트 단위, 드라이브 단위 등)
2. 스케줄 설정으로 부하 분산
3. ``number_of_threads``\ 를 조정하여 병렬 처리
4. 특정 폴더/사이트만 크롤링

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-gsuite` - Google Workspace 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
