==================================
Microsoft 365 커넥터
==================================

개요
====

Microsoft 365 커넥터는 Microsoft 365 서비스(OneDrive, OneNote, Teams, SharePoint, Outlook 메일)에서 데이터를 가져와
|Fess| 인덱스에 등록하는 기능을 제공합니다.

이 기능을 사용하려면 ``fess-ds-microsoft365`` 플러그인이 필요합니다.

.. note::

   이 커넥터가 대상으로 하는 SharePoint는 SharePoint Online(Microsoft 365)입니다. 온프레미스 SharePoint
   Server(2013, 2016, 2019, Subscription Edition)를 크롤링하려면
   :doc:`ds-sharepoint` 를 사용하십시오.

지원 서비스
============

- **OneDrive**: 사용자 드라이브, 그룹 드라이브, 공유 문서
- **OneNote**: 노트북(사이트, 사용자, 그룹)
- **Teams**: 채널, 메시지, 채팅
- **SharePoint Document Libraries**: 문서 라이브러리 메타데이터
- **SharePoint Lists**: 목록과 목록 항목
- **SharePoint Pages**: 사이트 페이지, 뉴스 기사
- **Outlook 메일**\ (Experimental): 지정한 사서함의 메시지 본문(아래 "Outlook 메일(Experimental)" 참조)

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

    # CodeLibs 저장소에서 다운로드 (15.8.0 이후는 Maven Central에 없음)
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

설치 후 |Fess|\ 를 재시작하십시오.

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
     - Microsoft 365 OneDrive
   * - 핸들러 이름
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - 활성화
     - 켬

.. warning::

   "새로 만들기" 화면은 "권한" 필드에 ``{role}guest`` 를 미리 입력합니다. OneDrive, OneNote, Teams, SharePoint 문서 라이브러리, SharePoint 목록, SharePoint 페이지 데이터 스토어는 "권한" 필드의 값을 모든 문서의 역할(``file.roles`` , ``message.roles`` 등)에 추가합니다. 그대로 두면 개인 OneDrive의 파일과 Teams 채팅 메시지를 포함한 모든 문서를 로그인하지 않은 사용자를 비롯한 누구나 검색할 수 있게 됩니다. Microsoft 365의 권한을 적용하려면 "권한" 필드에서 ``{role}guest`` 를 삭제하고 다시 크롤링하십시오. SharePoint 목록과 페이지, OneNote 사이트 노트북에는 Microsoft 365의 권한이 부여되지 않으므로, 열람자를 ``default_permissions`` 나 "권한" 필드에 지정하지 않으면 아무도 검색할 수 없습니다. Outlook 메일 데이터 스토어는 게스트 역할이 있으면 오류로 중단됩니다("Outlook 메일(Experimental)" 참조).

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

OutlookDataStore
----------------

필수 권한:

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read``\ 는 크롤링하는 사서함으로 제한할 수 있습니다. Microsoft Entra ID에서 동의하는 대신, 해당 사서함을 포함하는 관리 범위를 지정하여 Exchange Online RBAC 역할 ``Application Mail.Read``\ 를 애플리케이션에 할당합니다(`애플리케이션의 역할 기반 액세스 제어 <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__ 참조). Entra ID에서 ``Mail.Read`` 동의를 함께 사용하지 마십시오. 두 권한은 합산되므로 애플리케이션이 모든 사서함을 읽을 수 있게 됩니다. ``Mail.ReadBasic``\ 은 메시지 본문을 반환하지 않습니다.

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
- ``notebook.contents`` - 섹션과 페이지의 통합 콘텐츠(섹션 그룹 안의 것 포함)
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

구성원과 권한:

- 공유 채널의 역할은 공유된 팀의 구성원과 다른 테넌트의 구성원을 포함한 모든 구성원(``allMembers``)에서 부여합니다.
- 채팅은 하나의 문서로 색인하므로, 공유된 기록(``visibleHistoryStartDateTime``)이 첫 메시지(시스템 이벤트 제외)까지 미치는 구성원에게만 역할이 부여됩니다. 기록의 일부만 공유받아 추가된 구성원은 그 채팅을 검색할 수 없습니다.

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

게시되지 않은 페이지: ``publishingState.level`` 이 ``published`` 인 페이지와 Graph가 수준을 알려주지 않는 페이지만 색인합니다.
체크아웃된 페이지(초안 또는 게시되지 않은 변경이 있는 게시 페이지)는 Graph가 최신 버전을 반환하고 게시 버전을 읽을 방법이 없으므로 건너뜁니다.
이전 크롤링에서 색인한 문서는 만료될 때까지 남습니다. 매개변수에 ``keep_expires_docs=false`` 를 지정하면 다음에 크롤링이 성공한 후 삭제됩니다.

Outlook 메일
------------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

사용 가능한 필드:

- ``mail.title`` - 제목
- ``mail.content`` - 본문(텍스트)
- ``mail.from`` - 보낸 사람(``이름 <주소>`` 형식)
- ``mail.to`` - 받는 사람(쉼표 구분)
- ``mail.cc`` - 참조(Cc, 쉼표 구분. Bcc는 읽지 않습니다)
- ``mail.mailbox`` - 사서함의 사용자 계정 이름(UPN)
- ``mail.id`` - 메시지 ID
- ``mail.web_url`` - 웹용 Outlook에서 메시지를 여는 링크
- ``mail.roles`` - 액세스 권한
- ``mail.received_date_time`` - 받은 일시
- ``mail.sent_date_time`` - 보낸 일시
- ``mail.created_date_time`` - 생성 일시
- ``mail.last_modified_date_time`` - 최종 수정 일시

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

Outlook 메일
------------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``mailboxes``
     - 예
     - 크롤링할 사서함의 쉼표 구분 목록(사용자 계정 이름 또는 개체 ID). 모든 사서함을 대상으로 하는 설정은 없습니다
   * - ``default_permissions``
     - 아니오
     - 이 데이터 스토어 설정의 모든 메시지에 추가하는 권한. 여기에 지정한 사람은 설정의 모든 사서함을 읽을 수 있습니다

``tenant``, ``client_id``, ``client_secret``\ 도 필수입니다. ``username``\ 과 ``password``\ 는 지정할 수 없습니다. 프록시 파라미터는 적용됩니다. ``number_of_threads``, ``ignore_error``, ``include_pattern``, ``exclude_pattern``\ 은 사용하지 않으며, 사서함은 하나씩 읽습니다.

Outlook 메일(Experimental)
==========================

``OutlookDataStore``\ 는 ``mailboxes``\ 에 지정한 사서함의 메시지 본문을 메시지와 사서함별로 하나의 문서로 색인합니다. ``fess-ds-microsoft365`` 플러그인 15.11 이상에 포함됩니다.

.. note::

   이 데이터 스토어는 새로 만들어진 것이며 실험적(Experimental) 단계입니다. 앞으로 파라미터나 동작이 변경될 수 있습니다. 문제 보고와 기능 요청은 리포지토리의 `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__\ 에 남겨 주십시오.

메시지를 읽을 수 있는 사용자
----------------------------

각 메시지는 다음의 역할로 색인합니다:

- 해당 사서함의 계정(개체 ID와 사용자 계정 이름. Active Directory의 짧은 이름처럼 다른 이름으로 |Fess|\ 에 로그인하는 사용자는 일치하지 않습니다)
- ``default_permissions``
- 데이터 스토어 설정의 "권한" 필드

대리인, 멤버, 폴더 공유는 Microsoft 365에서 읽지 않습니다. 스크립트의 ``role=mail.roles``\ 는 유지하십시오. 없으면 문서의 역할은 "권한" 필드뿐이며, 역할이 하나도 없이 색인될 메시지가 있으면 크롤링이 실패합니다.

.. warning::

   새로 만들기 화면이 "권한" 필드에 미리 입력하는 ``{role}guest``\ 를 삭제하십시오. "권한" 또는 ``default_permissions``\ 에 게스트 역할이 있으면 크롤링은 아무것도 읽기 전에 오류로 중단됩니다.

- **개인 사서함**: "권한"과 ``default_permissions``\ 를 비워 두면 소유자만 메시지를 검색할 수 있습니다.
- **공유 사서함**: 전용 데이터 스토어 설정을 만들고 읽을 사람을 "권한"에 지정합니다. 공유 사서함 자체의 계정에도 다른 사서함과 마찬가지로 역할이 부여됩니다. Microsoft가 공유 사서함에 권장하는 대로 해당 계정의 로그인을 차단했다면 그 역할을 가진 사람은 없습니다.
- "권한"이나 ``default_permissions``\ 에 지정한 사람은 설정의 모든 사서함을 읽을 수 있으므로, 개인 사서함과 공유 사서함을 하나의 설정에 섞지 마십시오.

읽는 범위
---------

각 사서함의 모든 메일 폴더를 읽습니다. 임시 보관함과, 정크 메일 및 지운 편지함 바로 아래의 메시지는 제외합니다. 이 두 폴더의 하위 폴더에 있는 메시지는 색인합니다. 같은 메시지가 두 사서함에 있으면 각각의 열람자를 가진 두 개의 문서가 됩니다.

Outlook 메일의 제한 사항
------------------------

- 날짜 제한과 증분 크롤링은 없습니다. 실행할 때마다 모든 메시지를 읽어 색인하며, 변경과 삭제는 다음 실행에 반영됩니다.
- 사서함이나 메시지가 실패한 크롤링은 오류로 끝나고, 장애 URL을 기록하며, 이전 문서를 삭제하지 않습니다. 실패가 계속되는 동안에는 삭제한 메일, 제외한 사서함, 제거한 열람자가 크롤링이 성공하거나 문서가 만료될 때까지 검색할 수 있는 상태로 남습니다. 해당 항목을 수정하거나 제거하십시오.
- 열람자는 마지막으로 성공한 크롤링 시점의 것입니다. 나중에 다른 사람에게 부여된 사용자 계정 이름은 그때까지 이전 문서와 일치합니다.
- 사서함 목록을 가져오는 동안 메시지가 이동되거나 삭제되면 다른 메시지가 다음 실행까지 누락될 수 있습니다.
- 메시지 본문만 색인하며 첨부 파일은 색인하지 않습니다. 암호화되었거나 권한이 보호된 메일은 읽을 수 있는 본문이 없을 수 있습니다.
- 일정, 연락처, Microsoft 365 그룹 사서함, 보관 사서함은 크롤링하지 않습니다.
- 지정하지 않으면 ``keep_expires_docs``\ 는 ``false``\ 이며, 오래된 역할을 가진 문서는 다음에 성공한 크롤링에서 삭제됩니다.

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
- :doc:`ds-sharepoint` - SharePoint Server 커넥터(온프레미스 버전)
- :doc:`ds-gsuite` - Google Workspace 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
