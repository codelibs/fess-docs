==================================
Dropbox 커넥터
==================================

개요
====

Dropbox 커넥터는 Dropbox 클라우드 스토리지에서 파일을 가져와서
|Fess| 인덱스에 등록하는 기능을 제공합니다.

이 기능을 사용하려면 ``fess-ds-dropbox`` 플러그인이 필요합니다.

지원 서비스
============

- Dropbox (파일 스토리지)
- Dropbox Paper (문서)

전제 조건
=========

1. 플러그인 설치가 필요합니다
2. Dropbox 개발자 계정과 애플리케이션 생성이 필요합니다
3. 액세스 토큰 또는 리프레시 토큰 발급이 필요합니다(리프레시 토큰은 플러그인 15.10.2 이상)

플러그인 설치
-------------

관리 화면의 "시스템" → "플러그인"에서 설치합니다:

1. `CodeLibs 리포지토리 <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-dropbox/>`__ 에서 ``fess-ds-dropbox-X.X.X.jar`` 를 다운로드 (15.8.0 이후는 Maven Central에 없습니다)
2. 플러그인 관리 화면에서 업로드하여 설치
3. |Fess| 를 재시작

또는 자세한 내용은 :doc:`../../admin/plugin-guide` 를 참조하세요.

.. note::

   플러그인 15.10.2 이하에 포함된 Dropbox SDK는 Dropbox API와의 TLS 핸드셰이크에 실패하므로( ``SSLHandshakeException`` ) 크롤링할 수 없습니다. 플러그인 15.10.3 이상을 사용하십시오.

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
     - Company Dropbox
   * - 핸들러 이름
     - DropboxDataStore 또는 DropboxPaperDataStore
   * - 활성화
     - 켬

파라미터 설정
-------------

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

파라미터 목록
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``access_token``
     - ``refresh_token`` 을 사용하지 않는 경우
     - Dropbox 액세스 토큰 (App Console에서 생성). 약 4시간 후 만료되므로 정기 크롤링에는 플러그인 15.10.2 이상의 ``refresh_token`` 을 사용하십시오. ``refresh_token`` 을 지정하면 사용되지 않습니다
   * - ``refresh_token``
     - 아니오
     - 플러그인 15.10.2 이상. Dropbox 리프레시 토큰. 필요할 때 액세스 토큰을 자동으로 발급받습니다("리프레시 토큰 인증" 참조)
   * - ``app_key``
     - ``refresh_token`` 지정 시
     - 플러그인 15.10.2 이상. Dropbox 앱의 App key
   * - ``app_secret``
     - ``refresh_token`` 지정 시
     - 플러그인 15.10.2 이상. Dropbox 앱의 App secret
   * - ``basic_plan``
     - 아니오
     - 개인 계정인 경우 ``true``, 팀 계정인 경우 ``false`` (기본값: ``false``)
   * - ``use_team_folder_members``
     - 아니오
     - 플러그인 15.10.1 이상. 팀 폴더의 파일에는 해당 폴더에 직접 또는 그룹을 통해 참여하는 멤버의 역할만 부여합니다. ``false`` 를 지정하면 모든 팀 멤버의 역할을 부여합니다(기본값: ``true``). "팀 폴더 멤버"를 참조하십시오
   * - ``proxy_host``
     - 아니오
     - Dropbox에 연결할 때 거치는 HTTP 프록시의 호스트 이름. 설정하지 않으면 Dropbox에 직접 연결합니다. JVM의 프록시 설정(``-Dhttps.proxyHost`` 등)은 Dropbox SDK가 사용하지 않으므로, 프록시를 거쳐야만 외부에 연결할 수 있는 환경에서는 이 파라미터를 설정하십시오. Dropbox와 Dropbox Paper 데이터 스토어 모두에 적용됩니다. 프록시 인증용 파라미터는 없습니다
   * - ``proxy_port``
     - ``proxy_host`` 지정 시
     - HTTP 프록시의 포트 번호. ``proxy_host`` 를 지정했는데 이 값이 없거나 숫자가 아니면 데이터 스토어가 오류로 실패합니다
   * - ``max_size``
     - 아니오
     - 인덱싱 대상 최대 파일 크기 (바이트) (기본값: ``10000000``)
   * - ``number_of_threads``
     - 아니오
     - 크롤링에 사용할 스레드 수 (기본값: ``1``)
   * - ``ignore_folder``
     - 아니오
     - 폴더 메타데이터를 건너뛸지 여부 (기본값: ``true``)
   * - ``ignore_error``
     - 아니오
     - 콘텐츠 추출 중 오류를 무시할지 여부 (기본값: ``true``)
   * - ``supported_mimetypes``
     - 아니오
     - 허용할 MIME 타입의 정규식 패턴 (쉼표 구분) (기본값: ``.*``)
   * - ``include_pattern``
     - 아니오
     - 크롤링에 포함할 URL 패턴
   * - ``exclude_pattern``
     - 아니오
     - 크롤링에서 제외할 URL 패턴
   * - ``default_permissions``
     - 아니오
     - 인덱싱된 문서의 기본 권한 (쉼표 구분)
   * - ``max_cached_content_size``
     - 아니오
     - 메모리에 캐시할 콘텐츠 최대 크기 (바이트). 이 크기를 초과하는 콘텐츠는 임시 파일에 기록됩니다 (기본값: ``1048576``)

스크립트 설정
-------------

Dropbox 파일의 경우
~~~~~~~~~~~~~~~~~~~

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

사용 가능한 필드:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 필드
     - 설명
   * - ``file.url``
     - 파일 미리보기 링크
   * - ``file.contents``
     - 파일 텍스트 콘텐츠
   * - ``file.mimetype``
     - 파일 MIME 타입
   * - ``file.filetype``
     - 파일 타입
   * - ``file.name``
     - 파일명
   * - ``file.path_display``
     - 파일 경로
   * - ``file.size``
     - 파일 크기 (바이트)
   * - ``file.client_modified``
     - 클라이언트 측 최종 수정 일시
   * - ``file.server_modified``
     - 서버 측 최종 수정 일시
   * - ``file.roles``
     - 파일 액세스 권한
   * - ``file.id``
     - Dropbox 파일 ID
   * - ``file.path_lower``
     - 소문자 파일 경로
   * - ``file.parent_shared_folder_id``
     - 상위 공유 폴더 ID
   * - ``file.content_hash``
     - 콘텐츠 해시
   * - ``file.rev``
     - 파일 리비전

Dropbox Paper의 경우
~~~~~~~~~~~~~~~~~~~~

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

사용 가능한 필드:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 필드
     - 설명
   * - ``paper.url``
     - Paper 문서 미리보기 링크
   * - ``paper.contents``
     - Paper 문서 텍스트 콘텐츠
   * - ``paper.mimetype``
     - MIME 타입
   * - ``paper.filetype``
     - 파일 타입
   * - ``paper.title``
     - Paper 문서 제목
   * - ``paper.owner``
     - Paper 문서 소유자
   * - ``paper.roles``
     - 문서 액세스 권한
   * - ``paper.revision``
     - Paper 문서 리비전

Dropbox 인증 설정
=================

계정 종류와 액세스 토큰
-----------------------

이 커넥터는 ``basic_plan`` 파라미터에 따라 두 가지 동작 모드로 전환됩니다.
생성해야 할 앱과 액세스 토큰의 종류가 다르므로 먼저 확인하세요.

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - 모드
     - ``basic_plan``
     - 설명
   * - 팀 계정 (기본값)
     - ``false``
     - Dropbox Business (팀) 계정용입니다. 팀 관리자 권한을 가진 액세스 토큰이 필요하며, 팀 멤버의 파일과 팀 폴더를 전체적으로 크롤링합니다.
   * - 개인 계정
     - ``true``
     - 개인 (비팀) 계정용입니다. 일반 범위 지정 액세스 토큰을 사용하여 해당 계정 내 파일을 직접 크롤링합니다.

.. note::
   기본값 (``basic_plan=false``) 에서는 팀 관리용 API (팀 멤버 목록, 멤버 단위 파일 액세스, 팀 폴더) 를 사용하므로
   Dropbox Business 계정과 팀 관리자 권한을 가진 토큰이 필수입니다. 개인 계정을 사용하는 경우 반드시 ``basic_plan=true`` 를 설정하세요.

액세스 토큰 취득 절차
---------------------

1. Dropbox App Console에서 앱 생성
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

https://www.dropbox.com/developers/apps 에 접속:

1. "Create app"을 클릭
2. API 타입에서 "Scoped access"를 선택
3. 액세스 타입을 선택 (팀 계정을 전체적으로 크롤링하는 경우 "Full Dropbox" 권장)
4. 앱 이름을 입력하고 생성

2. 권한 설정
~~~~~~~~~~~~

"Permissions" 탭에서 필요한 권한을 선택:

**파일 및 Paper 크롤링에 필요한 권한**:

- ``files.metadata.read`` - 파일 메타데이터 읽기
- ``files.content.read`` - 파일 및 Paper 문서 콘텐츠 읽기
- ``sharing.read`` - 공유 정보 읽기

**팀 계정** (``basic_plan=false``) **에서 추가로 필요한 권한**:

- ``members.read`` - 팀 멤버 목록 읽기
- ``groups.read`` - 그룹 멤버 읽기 (멤버에 그룹이 포함된 팀 폴더)
- 팀 데이터/팀 스페이스 액세스 권한 (멤버 단위 파일 및 팀 폴더 크롤링에 필요)

.. note::
   팀 계정 모드에서는 팀 관리자로서 각 멤버와 팀 폴더에 액세스합니다.
   Permissions 탭에서 위의 팀 관련 권한을 활성화하고 팀 관리자 토큰을 생성하세요.

3. 액세스 토큰 생성
~~~~~~~~~~~~~~~~~~~

"Settings" 탭에서:

1. "Generated access token" 섹션까지 스크롤
2. "Generate" 버튼을 클릭
3. 생성된 토큰을 복사 (이 토큰은 한 번만 표시됩니다)

App Console에서 생성하는 토큰은 단기 토큰이며 약 4시간 후 만료됩니다. 정기 크롤링에는 리프레시 토큰(플러그인 15.10.2 이상, "리프레시 토큰 인증" 참조)을 사용하십시오. 이전에 장기 토큰으로 발급된 토큰은 계속 사용할 수 있습니다.

.. warning::
   액세스 토큰은 안전하게 보관하세요. 이 토큰이 있으면
   Dropbox 계정에 액세스할 수 있습니다.

4. 토큰 설정
~~~~~~~~~~~~

취득한 토큰을 파라미터에 설정:

::

    access_token=sl.your-dropbox-token-here

리프레시 토큰 인증
------------------

.. note::
   리프레시 토큰 인증은 새로운 기능이므로 파라미터와 동작이 변경될 수 있습니다. 예상대로 동작하지 않으면 `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__ 에 알려 주십시오.

``refresh_token`` , ``app_key`` , ``app_secret`` 을 지정하면 데이터 스토어가 액세스 토큰을 자동으로 발급받습니다. 세 가지는 반드시 함께 지정해야 합니다. 이 값들은 스크립트에서 참조할 수 없습니다.

::

    refresh_token=<REFRESH_TOKEN>
    app_key=<APP_KEY>
    app_secret=<APP_SECRET>

리프레시 토큰은 다음 절차로 발급받습니다(Dropbox의 `OAuth Guide <https://developers.dropbox.com/oauth-guide>`__ 도 참조하십시오).

1. `App Console <https://www.dropbox.com/developers/apps>`__ 에서 앱을 열고 "Permissions" 탭에서 크롤링에 필요한 권한을 선택한 다음, App key와 App secret을 기록해 둡니다.
2. App key를 지정한 다음 URL을 브라우저에서 열고 액세스를 허용합니다. ``token_access_type=offline`` 을 지정해야 리프레시 토큰이 발급됩니다. 허용하면 인가 코드가 표시됩니다.

   ::

       https://www.dropbox.com/oauth2/authorize?client_id=<APP_KEY>&response_type=code&token_access_type=offline

3. 인가 코드(한 번만 사용할 수 있음)를 토큰으로 교환합니다.

   ::

       curl https://api.dropboxapi.com/oauth2/token \
           -d grant_type=authorization_code \
           -d code=<AUTHORIZATION_CODE> \
           -d client_id=<APP_KEY> \
           -d client_secret=<APP_SECRET>

4. 응답의 ``refresh_token`` 값을 ``refresh_token`` 파라미터에 지정합니다.

앱의 권한을 변경한 경우에는 리프레시 토큰을 다시 발급받으십시오.

플러그인 15.10.2 이상에서 지원합니다. 업데이트하는 경우, 세 가지 중 일부만 지정한 설정은 오류가 됩니다. 예를 들어 ``access_token`` 과 함께 ``app_key`` 또는 ``app_secret`` 만 지정한 설정은 지금까지 해당 값이 무시되었지만, 이제는 오류가 됩니다.

개인 계정 설정
==============

개인 계정 사용
--------------

개인 계정 (팀 계정이 아닌 경우) 에서는
``basic_plan`` 파라미터를 ``true`` 로 설정하세요:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=true

``false`` (기본값) 인 경우 팀 계정으로 동작하여 팀 멤버와 팀 폴더의 파일을 크롤링합니다.
``true`` 인 경우 개인 계정으로 동작하여 계정 내 파일을 직접 크롤링합니다.

사용 예
=======

Dropbox 파일 전체 크롤링
------------------------

파라미터:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

스크립트:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Dropbox Paper 문서 크롤링
-------------------------

파라미터:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

스크립트:

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

권한 포함 크롤링
----------------

파라미터:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    default_permissions={role}admin

스크립트 (Dropbox 파일):

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

스크립트 (Dropbox Paper):

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

특정 파일 타입만 크롤링
-----------------------

특정 MIME 타입만을 인덱싱 대상으로 하려면 ``supported_mimetypes`` 파라미터에
허용할 MIME 타입의 정규식을 쉼표로 구분하여 지정합니다.

.. note::
   데이터 스토어 스크립트는 한 줄씩 ``필드명=식`` 의 독립된 식으로 평가됩니다.
   따라서 여러 줄에 걸친 ``if`` 블록으로 여러 필드를 한꺼번에 대입할 수 없습니다.
   MIME 타입에 따른 필터링은 스크립트가 아닌 ``supported_mimetypes`` 파라미터로 수행하세요.

파라미터 (PDF 및 Word 파일만):

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    supported_mimetypes=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

스크립트:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified
    role=file.roles

문제 해결
=========

인증 오류
---------

**증상**: ``Invalid access token`` 또는 ``401 Unauthorized``

**확인 사항**:

1. 액세스 토큰이 올바르게 복사되었는지 확인
2. 토큰 유효기간이 만료되지 않았는지 확인 (액세스 토큰은 약 4시간 후 만료됩니다. 정기 크롤링에는 플러그인 15.10.2 이상의 ``refresh_token`` 을 사용하십시오)
3. Dropbox App Console에서 필요한 권한이 부여되었는지 확인
4. 앱이 비활성화되지 않았는지 확인

파일을 가져올 수 없음
---------------------

**증상**: 크롤링은 성공하지만 파일이 0건

**확인 사항**:

1. 앱의 "Access type"이 적절한지 확인:

   - "Full Dropbox": Dropbox 전체에 액세스 가능
   - "App folder": 특정 폴더만 액세스 가능

2. 필요한 권한이 부여되었는지 확인:

   - ``files.metadata.read``
   - ``files.content.read``
   - ``sharing.read``

3. Dropbox 계정에 파일이 존재하는지 확인

API 속도 제한 오류
------------------

**증상**: ``429 Too Many Requests`` 오류

**해결 방법**:

1. ``number_of_threads`` 를 줄여 동시 요청 수를 감소
2. 데이터 스토어를 폴더 단위 등으로 여러 개로 분할하고 스케줄을 분산하여 실행

.. note::
   ``basic_plan`` 은 계정 종류 (팀/개인) 를 전환하는 파라미터이며
   속도 제한 조정에는 영향을 미치지 않습니다. 계정에 맞게 올바르게 설정하세요.

Paper 문서를 가져올 수 없음
---------------------------

**증상**: Paper 문서가 크롤링되지 않음

**확인 사항**:

1. 핸들러 이름이 ``DropboxPaperDataStore`` 인지 확인
2. 권한에 ``files.content.read`` 가 포함되어 있는지 확인
3. Paper 문서가 실제로 존재하는지 확인

대량의 파일이 있는 경우
-----------------------

**증상**: 크롤링에 시간이 오래 걸리거나 타임아웃됨

**해결 방법**:

1. 데이터 스토어를 여러 개로 분할 (폴더 단위 등)
2. 스케줄 설정으로 부하 분산
3. Basic 플랜인 경우 API 속도 제한에 주의

권한과 액세스 제어
==================

Dropbox 액세스 권한 반영
------------------------

스크립트에서 ``role=file.roles`` (Paper는 ``role=paper.roles``)를 지정하면 크롤링 시 구한 역할을 문서에 부여할 수 있습니다:

파라미터:

::

    access_token=sl.your-dropbox-token-here
    default_permissions={role}dropbox-users

스크립트:

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified

``file.roles`` 와 ``paper.roles`` 에는 팀 계정(``basic_plan=false``)의 경우, 파일을 가져온 팀 멤버
(팀 폴더의 파일은 기본적으로 해당 폴더의 멤버)의 이메일 주소에 해당하는 역할과 ``default_permissions``
값이 포함됩니다. ``basic_plan=true`` 인 경우에는 ``default_permissions`` 값뿐이며, 지정하지 않으면
문서는 누구의 검색 결과에도 표시되지 않습니다. 팀 폴더의 멤버를 제외하고 Dropbox의 공유 설정은 반영되지 않습니다.

팀 폴더 멤버
------------

기본적으로 팀 폴더의 파일에는 해당 폴더에 직접 또는 그룹을 통해 참여하는 멤버의 역할만 부여됩니다. ``use_team_folder_members=false`` 를 지정하면 모든 팀 멤버의 역할이 부여됩니다(팀 계정의 ``DropboxDataStore`` 만 해당).

- 플러그인 15.10.1 이상에서 지원합니다. 15.10.0에서는 모든 팀 멤버가 팀 폴더의 파일을 검색할 수 있습니다.
- 플러그인 15.10.3 이상에서는 보관되었거나 보관 중인 팀 폴더를 크롤링하지 않습니다. 이전에 등록한 문서는 유효 기간까지 남습니다.
- 폴더와 그룹의 멤버를 조회하려면 ``sharing.read`` 와 ``groups.read`` 권한이 필요합니다. 권한이 없으면 크롤링이 실패합니다. 토큰 발급 후에 앱에 추가한 권한은 그 토큰에 반영되지 않으므로 새 토큰을 발급받으십시오.
- 스크립트에 ``role=file.roles`` 가 필요합니다. 지정하지 않으면 멤버 역할도 ``default_permissions`` 도 문서에 부여되지 않습니다.
- 멤버를 조회할 수 없는 팀 폴더는 인덱싱되지 않으며 크롤링이 실패합니다. 이전 크롤링에서 등록한 문서는 유효 기간까지 남습니다. 다만 유효 기간이 없는 경우(일반 설정의 "이전 문서 삭제"가 ``-1``)나 ``keep_expires_docs=false`` 를 지정한 경우에는 크롤링이 실패해도 |Fess| 15.10이 삭제합니다.
- 팀 폴더 자체에 참여하는 팀 멤버가 없는 경우(내부 폴더에만 멤버를 추가한 경우 등) 해당 파일에는 멤버 역할이 부여되지 않으며 ``default_permissions`` 의 권한으로만 검색할 수 있습니다. 로그에 경고가 출력됩니다.
- 멤버는 팀 폴더 자체에서 가져옵니다. 내부 폴더의 멤버는 사용되지 않으므로, 내부 폴더에만 추가한 멤버에게는 팀 폴더 문서의 역할이 부여되지 않습니다. 자체 멤버를 가진 내부 폴더에도 팀 폴더의 멤버가 적용됩니다.
- 15.10.0에서 업데이트해도 역할이 바뀐 문서는 기존 문서를 대체하지 않으므로, 모든 팀 멤버가 검색할 수 있는 문서는 유효 기간(기본 설정에서는 약 3일)까지 남습니다. 그때까지 검색되면 안 되는 경우에는 삭제하십시오.

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-box` - Box 커넥터
- :doc:`ds-gsuite` - Google Workspace 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `Dropbox Developers <https://www.dropbox.com/developers>`_
- `Dropbox API Documentation <https://www.dropbox.com/developers/documentation>`_
