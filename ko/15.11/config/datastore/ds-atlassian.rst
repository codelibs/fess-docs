==================================
Atlassian 커넥터
==================================

개요
====

Atlassian 커넥터는 Atlassian 제품(Jira, Confluence)에서 데이터를 가져와
|Fess| 의 인덱스에 등록하는 기능을 제공합니다.

이 기능에는 ``fess-ds-atlassian`` 플러그인이 필요합니다.

지원 제품
=========

- Jira (Cloud / Server / Data Center)
- Confluence (Cloud / Server / Data Center)

전제 조건
=========

1. 플러그인 설치가 필요합니다
2. Atlassian 제품에 대한 적절한 인증 정보가 필요합니다
3. Cloud 버전의 경우 OAuth 2.0, Server 버전의 경우 OAuth 1.0a 또는 Basic 인증을 사용할 수 있습니다

플러그인 설치
------------------------

관리 화면의 "시스템" → "플러그인"에서 설치합니다:

1. `CodeLibs 저장소 <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ 에서 ``fess-ds-atlassian-X.X.X.jar`` 다운로드 (15.8.0 이후는 Maven Central에 없습니다)
2. 플러그인 관리 화면에서 업로드하여 설치
3. |Fess| 재시작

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
     - Company Jira/Confluence
   * - 핸들러 이름
     - JiraDataStore 또는 ConfluenceDataStore
   * - 유효
     - 켜기

파라미터 설정
----------------

Cloud 버전(OAuth 2.0) 예:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Server 버전(Basic 인증) 예:

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Server 버전(OAuth 1.0a) 예:

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

파라미터 목록
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``home``
     - 예
     - Atlassian 인스턴스의 URL
   * - ``deployment``
     - 아니오
     - Atlassian Cloud는 ``cloud``, Data Center 또는 Server는 ``datacenter`` (``data_center``, ``dc`` 도 지정 가능). 생략하면 호스트명이 ``.atlassian.net`` 으로 끝나는 URL은 Cloud, 그 외는 Data Center로 간주합니다
   * - ``is_cloud``
     - 아니오
     - 더 이상 사용되지 않음(``deployment`` 를 사용하십시오). Cloud는 ``true``, Data Center / Server는 ``false``. 현재도 동작하며 사용하면 로그에 경고가 출력되지만, 둘 다 지정하면 ``deployment`` 가 우선합니다. 16.0에서 제거될 예정입니다
   * - ``auth_type``
     - 예
     - 인증 유형: ``oauth``, ``oauth2``, ``basic``, ``pat``
   * - ``oauth.consumer_key``
     - OAuth 1.0a의 경우
     - 컨슈머 키 (보통 ``OauthKey``)
   * - ``oauth.private_key``
     - OAuth 1.0a의 경우
     - RSA 비밀키 (PEM 형식)
   * - ``oauth.secret``
     - OAuth 1.0a의 경우
     - 검증 코드
   * - ``oauth.access_token``
     - OAuth 1.0a의 경우
     - 액세스 토큰
   * - ``oauth2.client_id``
     - OAuth 2.0의 경우
     - 클라이언트 ID
   * - ``oauth2.client_secret``
     - OAuth 2.0의 경우
     - 클라이언트 시크릿
   * - ``oauth2.access_token``
     - OAuth 2.0의 경우
     - 액세스 토큰
   * - ``oauth2.refresh_token``
     - 아니오
     - 리프레시 토큰 (OAuth 2.0)
   * - ``oauth2.token_url``
     - 아니오
     - 토큰 URL (OAuth 2.0, 기본값: ``https://auth.atlassian.com/oauth/token``)
   * - ``oauth2.grant_type``
     - 아니오
     - OAuth 2.0 그랜트 유형: ``authorization_code`` (기본값) 또는 ``client_credentials``. ``client_credentials`` 에서는 ``oauth2.client_id`` 와 ``oauth2.client_secret`` 만 필수이며, 가져온 토큰은 데이터 스토어 설정에 다시 저장되지 않습니다
   * - ``basic.username``
     - Basic 인증의 경우
     - 사용자명
   * - ``basic.password``
     - Basic 인증의 경우
     - 비밀번호
   * - ``pat.token``
     - PAT 인증의 경우
     - 개인 액세스 토큰 (``auth_type=pat``, Data Center만)
   * - ``user_name``
     - 권한 동기화 시
     - |Fess| 사용자를 나타내는 값. Cloud는 ``email`` 또는 ``account_id``, Data Center는 ``username`` 또는 ``email``. "권한 동기화(Experimental)" 참조
   * - ``default_permissions``
     - 아니오
     - 권한 동기화에서 모든 문서에 추가하는 권한(예: ``{role}admin``)
   * - ``public_permissions``
     - 아니오
     - Jira 권한 동기화에서 익명 사용자를 포함해 누구나 볼 수 있는 이슈의 문서에 추가하는 권한(예: ``{role}guest``)
   * - ``max_permissions``
     - 아니오
     - Cloud 권한 동기화에서 보안 수준이 있는 이슈나 열람 제한이 있는 콘텐츠에 붙는 사용자와 그룹의 상한(기본값: ``1000``)
   * - ``jira.jql``
     - 아니오
     - JQL (Jira만, 고급 검색 조건). 지정하지 않으면 모든 이슈(``created is not empty``)가 대상이 됩니다
   * - ``jira.max_results``
     - 아니오
     - Jira API 요청당 최대 가져오기 건수 (기본값: ``50``, Jira만)
   * - ``confluence.limit``
     - 아니오
     - Confluence API 요청당 최대 가져오기 건수 (기본값: ``25``, Confluence만)
   * - ``issue.jql``
     - 아니오
     - 더 이상 사용되지 않음(``jira.jql`` 을 사용하십시오). 현재도 동작하며 로그에 경고가 출력되지만, 둘 다 지정하면 새 이름이 우선합니다. 16.0에서 제거될 예정입니다
   * - ``issue_max_results``
     - 아니오
     - 더 이상 사용되지 않음(``jira.max_results`` 를 사용하십시오). 처리 방식은 위와 같습니다
   * - ``content_limit``
     - 아니오
     - 더 이상 사용되지 않음(``confluence.limit`` 을 사용하십시오). 처리 방식은 위와 같습니다
   * - ``ignore_error``
     - 아니오
     - 오류 시 처리를 계속할지 여부 (기본값: ``true``)
   * - ``include_pattern``
     - 아니오
     - URL 포함 패턴 (정규식)
   * - ``exclude_pattern``
     - 아니오
     - URL 제외 패턴 (정규식)
   * - ``number_of_threads``
     - 아니오
     - 병렬 처리 스레드 수 (기본값: ``1``)
   * - ``proxy_host``
     - 아니오
     - HTTP 프록시 호스트명
   * - ``proxy_port``
     - 아니오
     - HTTP 프록시 포트 번호
   * - ``connection_timeout``
     - 아니오
     - HTTP 연결 타임아웃 (밀리초, 기본값: ``20000``)
   * - ``read_timeout``
     - 아니오
     - HTTP 읽기 타임아웃 (밀리초, 기본값: ``60000``)
   * - ``read_interval``
     - 아니오
     - API 요청 사이의 최소 간격 (밀리초, 기본값: ``0``). 이 간격은 모든 스레드가 공유하므로 ``number_of_threads`` 가 ``1`` 보다 커도 유지됩니다

스크립트 설정
--------------

Jira의 경우
~~~~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

사용 가능한 필드:

- ``issue.view_url`` - 이슈의 URL
- ``issue.summary`` - 이슈 요약
- ``issue.description`` - 이슈 설명
- ``issue.comments`` - 이슈 코멘트
- ``issue.last_modified`` - 최종 갱신 일시
- ``issue.roles`` - 이슈를 읽을 수 있는 사용자의 역할("권한 동기화(Experimental)" 참조)

Confluence의 경우
~~~~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

사용 가능한 필드:

- ``content.view_url`` - 페이지 URL
- ``content.title`` - 페이지 제목
- ``content.body`` - 페이지 본문
- ``content.comments`` - 페이지 코멘트
- ``content.last_modified`` - 최종 갱신 일시
- ``content.roles`` - 콘텐츠를 읽을 수 있는 사용자의 역할(Cloud 전용. "권한 동기화(Experimental)" 참조)

.. note::
   Confluence 커넥터는 일반 페이지(page)와 블로그 게시물(blogpost) 모두를 가져옵니다.

권한 동기화(Experimental)
=========================

``JiraDataStore`` 는 이슈의 권한을, ``ConfluenceDataStore`` 는 페이지와 블로그 게시물의 열람 권한을 문서에 부여할 수 있습니다.
스크립트에서 ``issue.roles`` 또는 ``content.roles`` 를 참조하면 활성화됩니다. 활성화하는 파라미터는 없습니다.
참조하지 않으면 동작은 바뀌지 않습니다.
Confluence 권한 동기화는 Cloud에서만 동작합니다. Data Center에서 스크립트가 ``content.roles`` 를 사용하면 크롤링이 실패합니다.

파라미터:

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

스크립트(Jira의 경우. Confluence의 경우 ``role=content.roles``):

::

    role=issue.roles

``public_permissions`` 는 Jira에서만 사용합니다.

.. warning::

   데이터 스토어 설정의 "권한" 필드에서 ``{role}guest`` 를 삭제하십시오. 새 설정에는 이 값이 미리 입력되어 있으며,
   남겨 두면 모든 이슈와 콘텐츠가 로그인하지 않은 사용자의 검색에도 표시됩니다.

``default_permissions`` 와 "권한" 필드의 값은 원본 권한에 더해집니다.
그룹 이름은 Atlassian의 이름을 그대로 사용하므로, |Fess| 사용자에게 같은 이름의 그룹이 필요합니다(LDAP이나 SSO 등에서 가져옵니다).
Atlassian Cloud는 메일 주소를 숨기는 경우가 많습니다. ``user_name=email`` 이면 주소를 읽을 수 없는 사용자는 제외하고 로그에 기록합니다.
``account_id`` 는 메일 주소에 의존하지 않습니다.

권한은 크롤링 시점의 것이므로, 변경을 반영하려면 정기적으로 크롤링하십시오.
스크립트에서 역할을 참조하면, 파라미터를 지정하지 않는 한 ``keep_expires_docs=false`` 가 되며, 크롤링이 성공하면
그 크롤링에서 읽지 못한 문서를 삭제합니다.

Jira 권한
---------

``issue.roles`` 에는 프로젝트의 권한 스킴에서 **프로젝트 찾아보기** (Browse Projects) 권한을 가진 대상이 들어갑니다.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 권한 대상
     - 문서에 추가되는 것
   * - 그룹
     - 해당 그룹
   * - 사용자, 프로젝트 리드, 보고자, 현재 담당자
     - 해당 사용자
   * - 프로젝트 역할
     - 프로젝트에서 그 역할에 속한 사용자와 그룹
   * - 애플리케이션 액세스
     - 애플리케이션의 그룹("로그인한 모든 사용자"는 모든 애플리케이션의 그룹)
   * - 누구나(anyone)
     - ``public_permissions``
   * - 사용자 정의 필드, 서비스 프로젝트 고객(포털)
     - 없음

Cloud에서 보안 수준이 있는 이슈는 프로젝트를 찾아볼 수 있으면서 보안 수준에 포함된 사용자가 읽을 수 있습니다.
문서에는 양쪽에서 지정한 그룹과, 그룹을 구성원으로 전개했을 때 양쪽에 모두 있는 사용자가 붙습니다.
``public_permissions`` 는 누구나 양쪽을 모두 충족하는 경우에만 추가합니다.
양쪽에 있는 그룹의 구성원은 사용자로도 나열되므로, 큰 그룹은 ``max_permissions`` 를 초과할 수 있습니다.
``max_permissions`` 를 초과하거나 크롤링 사용자에게 보안 수준이 보이지 않는 이슈는 권한을 읽을 수 없는 이슈로 취급합니다.

다음은 색인하지 않으며, 이전 크롤링에서 색인했다면 삭제합니다.

- Data Center의 보안 수준이 있는 이슈
- 팀 관리형(next-gen) 프로젝트의 이슈(권한을 읽을 수 없음). 프로젝트마다 한 번 로그에 기록합니다
- ``default_permissions`` 와 "권한" 필드가 비어 있을 때, 아무도 읽을 수 없는 이슈

Jira가 프로젝트나 이슈의 권한 조회를 거부하거나(403, 404 등) 예상치 못한 응답을 반환하면, 그 문서에는 ``default_permissions`` 만 붙고, 비어 있으면 색인하지 않습니다.
일시적인 실패(네트워크 오류, 재시도 후의 401, 408, 429, 5xx)와 이슈, 그룹 구성원, 보안 수준 구성원 목록이 중간에 잘린 경우에는 크롤링이 실패하며, 이 때문에 문서가 삭제되지는 않습니다.
그룹이나 역할로 제한된 댓글과 서비스 프로젝트의 내부 댓글은 ``issue.comments`` 에 포함하지 않습니다.
Data Center에서는 서비스 프로젝트의 댓글은 공개로 표시된 경우에만 포함합니다.

크롤링 사용자에게는 **Jira 관리** (Administer Jira) 전역 권한과 이슈를 볼 수 있는 권한이 필요합니다.
OAuth 2.0에서는 ``read:jira-work``, ``read:jira-user``, ``manage:jira-configuration`` 스코프가 필요합니다.
권한 API가 거부되거나 보안 수준의 구성원을 읽을 수 없으면, 아무것도 저장하지 않고 크롤링이 실패합니다.

Confluence 권한(Cloud)
----------------------

콘텐츠는 그 스페이스를 볼 수 있고, 적용되는 모든 열람 제한에 지정된 사용자가 읽을 수 있습니다.
열람 제한은 콘텐츠 자체의 것과, 페이지의 경우 상위의 모든 페이지, 폴더, 화이트보드, 데이터베이스의 것입니다. 블로그 게시물은 아무것도 상속하지 않습니다.
열람 제한에는 볼 수 있는 사용자와 편집할 수 있는 사용자가 지정됩니다. 편집 제한만으로는 볼 수 있는 사용자가 좁혀지지 않습니다.
제한하는 계층이 하나이면 그 계층의 사용자와 그룹이 붙습니다.
여러 개이면 모든 계층에서 지정한 그룹과, 그룹을 구성원으로 전개했을 때 모든 계층에 있는 사용자가 붙습니다.

- 스페이스 보기 권한이 있는 사용자와 그룹만 읽습니다. 스페이스 역할이나 사용자 분류(모든 라이선스 사용자, 익명 사용자) 등 그 밖의 대상에 준 권한은 반영되지 않으므로, 익명 액세스는 감지할 수 없고 ``public_permissions`` 는 사용하지 않습니다.
- 읽을 수 없는 계층이 있거나(임베드(Smart Link) 아래 등), 제한된 콘텐츠의 사용자와 그룹이 ``max_permissions`` 를 초과하면 ``default_permissions`` 만 붙습니다.
- 역할이 없는 콘텐츠는 색인하지 않으며, 이전 크롤링에서 색인했다면 삭제합니다.
- 콘텐츠, 제한, 상위 콘텐츠, 스페이스 권한, 그룹 구성원 목록이 중간에 잘리거나 권한 읽기가 일시적으로 실패하면(네트워크 오류, 재시도 후의 401, 408, 429, 5xx) 크롤링이 실패하며, 이 때문에 문서가 삭제되지는 않습니다.
- 본문과 댓글은 렌더링된 페이지가 아니라 저장 형식에서 만들므로, *Include Page* 나 *Excerpt Include* 같은 매크로가 다른 콘텐츠에서 가져오는 텍스트는 색인하지 않습니다.
- 댓글은 개별적으로 제한할 수 없으므로 모두 포함합니다.

크롤링 사용자는 색인할 스페이스와 콘텐츠를 볼 수 있어야 합니다.
OAuth 2.0에서는 콘텐츠 검색 스코프에 더해 ``read:space:confluence``, ``read:page:confluence``,
``read:content.metadata:confluence``, ``read:folder:confluence``, ``read:whiteboard:confluence``, ``read:database:confluence``,
``read:confluence-groups``, ``read:confluence-user`` 가 필요합니다.
권한을 전혀 읽을 수 없으면, 아무것도 저장하지 않고 크롤링이 실패합니다.

OAuth 2.0 인증 설정
===================

Cloud 버전의 경우(권장)
-----------------------

1. Atlassian Developer Console에서 애플리케이션 생성
2. OAuth 2.0 인증 정보 발급
3. 필요한 스코프 설정:

   - Jira: ``read:jira-work``, ``read:jira-user``
   - Confluence: ``search:confluence``, ``read:confluence-content.all``, ``read:confluence-user``
   - 권한 동기화를 사용하려면 추가 스코프가 필요합니다("권한 동기화(Experimental)" 참조)

4. 액세스 토큰 및 리프레시 토큰 발급

OAuth 1.0a 인증 설정
====================

Server 버전의 경우
------------------

1. Jira 또는 Confluence에서 Application Link 생성
2. RSA 키 쌍 생성:

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. 공개키를 Application Link에 등록
4. 비밀키를 파라미터에 설정

Basic 인증 설정
===============

Server 버전의 간단한 설정
-------------------------

.. warning::
   Basic 인증은 보안상 권장되지 않습니다. 가능한 한 OAuth 인증을 사용하십시오.

Basic 인증을 사용할 경우:

1. 관리자 권한을 가진 사용자 계정 준비
2. 사용자명과 비밀번호를 파라미터에 설정
3. HTTPS를 사용하여 보안 연결 확보

JQL을 통한 고급 검색
====================

Jira 이슈를 JQL로 필터링
--------------------------

특정 조건에 맞는 이슈만 크롤링:

::

    # 특정 프로젝트만
    jira.jql=project = "MYPROJECT"

    # 특정 상태 제외
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # 기간 지정
    jira.jql=updated >= -30d

    # 복수 조건 조합
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

JQL에 대한 자세한 내용은 `Atlassian JQL 문서 <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_ 를 참조하십시오.

사용 예
=======

Jira Cloud 크롤링
--------------------

파라미터:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

스크립트:

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n코멘트:\n" + issue.comments
    last_modified=issue.last_modified

Confluence Server 크롤링
---------------------------

파라미터:

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

스크립트:

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n코멘트:\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

문제 해결
======================

인증 오류
----------

**증상**: ``401 Unauthorized`` 또는 ``403 Forbidden``

**확인 사항**:

1. 인증 정보가 올바른지 확인
2. Cloud 버전의 경우, 적절한 스코프가 설정되어 있는지 확인
3. Server 버전의 경우, 사용자에게 적절한 권한이 있는지 확인
4. OAuth 2.0의 경우, 토큰 유효 기간 확인

연결 오류
----------

**증상**: ``Connection refused`` 또는 연결 타임아웃

**확인 사항**:

1. ``home`` URL이 올바른지 확인
2. 방화벽 설정 확인
3. Atlassian 인스턴스가 가동 중인지 확인
4. ``deployment`` 파라미터가 올바르게 설정되어 있는지 (생략한 경우 ``home`` 의 호스트명이 환경과 일치하는지) 확인

데이터를 가져올 수 없음
-----------------------

**증상**: 크롤링은 성공하지만 문서가 0건

**확인 사항**:

1. JQL로 너무 많이 필터링하지 않았는지 확인
2. 사용자에게 읽기 권한이 있는 프로젝트/스페이스인지 확인
3. 스크립트 설정이 올바른지 확인
4. 로그에서 오류가 발생하지 않았는지 확인

OAuth 2.0 토큰 갱신
-----------------------

**증상**: 얼마 후 인증 오류 발생

**해결 방법**:

OAuth 2.0의 액세스 토큰은 유효 기간이 있습니다. 리프레시 토큰을 설정하면 자동 갱신이 가능합니다:

::

    oauth2.refresh_token=your_refresh_token

토큰이 갱신되면 새로운 액세스 토큰과 리프레시 토큰이 자동으로 데이터 스토어 설정의 파라미터에 저장되므로, 이후 크롤링에서는 갱신된 토큰이 사용됩니다 (수동 갱신 불필요).

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-database` - 데이터베이스 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `Atlassian Developer <https://developer.atlassian.com/>`_
