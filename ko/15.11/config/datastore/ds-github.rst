==================================
GitHub 커넥터
==================================

개요
====

GitHub 커넥터는 GitHub 리포지토리의 이슈, 풀 리퀘스트, 텍스트 파일을 가져와서 |Fess| 인덱스에 등록하는 기능을 제공합니다. GitHub의 API를 사용하며, 개인 액세스 토큰 또는 GitHub App으로 인증합니다. 각 문서는 해당 리포지토리를 볼 수 있는 사용자만 검색할 수 있도록 제한할 수 있습니다(아래 "권한" 참조).

이 기능을 사용하려면 ``fess-ds-github`` 플러그인이 필요합니다.

.. note::

   이 플러그인은 새로 만들어진 것이며 실험적(Experimental) 단계입니다. 앞으로 파라미터나 동작이 변경될 수 있습니다. 문제 보고와 기능 요청은 리포지토리의 `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__\ 에 남겨 주십시오.

지원 콘텐츠
===========

- 이슈(댓글 포함)
- 풀 리퀘스트(댓글과 리뷰 댓글 포함)
- 기본 브랜치의 텍스트 파일(확장자는 ``file_suffixes``\ 로 지정)

크롤링은 매번 전체 크롤링입니다.

Git 커넥터와의 구분
-------------------

:doc:`ds-git`\ 도 리포지토리를 읽습니다. 두 커넥터가 겹치는 것은 기본 브랜치의 텍스트 파일뿐입니다.

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - 항목
     - Git 커넥터
     - GitHub 커넥터
   * - 대상
     - 임의의 Git 리포지토리의 파일(추출기를 통해 바이너리 형식도 대상)
     - GitHub의 이슈, 풀 리퀘스트, 댓글, 텍스트 파일
   * - 읽기 방식
     - 리포지토리를 clone하여 이전 크롤링 이후의 변경 사항을 읽음
     - GitHub의 API를 호출하여 매번 전부 읽음
   * - 권한
     - 데이터 스토어 설정에서 지정
     - 리포지토리를 볼 수 있는 사용자로부터 가져올 수 있음

소스 코드나 GitHub 이외의 Git 서버에는 Git 커넥터를, 이슈나 풀 리퀘스트, 리포지토리별 권한 제어에는 GitHub 커넥터를 사용합니다. 같은 리포지토리에 둘 다 사용하는 경우 GitHub 커넥터에 ``content=issues,pulls``\ 를 지정하면 파일이 중복으로 색인되지 않습니다.

전제조건
========

1. |Fess| 15.11 이상이 필요합니다
2. 플러그인 설치가 필요합니다
3. GitHub의 인증 정보(GitHub App 설치 또는 개인 액세스 토큰)가 필요합니다

플러그인 설치
-------------

관리 화면의 "시스템" → "플러그인"에서 설치하거나, ``bin/fess-setup install plugin fess-ds-github`` 을 실행한 후 |Fess| 를 재시작합니다. 자세한 내용은 :doc:`../../admin/plugin-guide` 을 참조하십시오.

GitHub 측 설정
--------------

다음 중 한 가지 방법으로 인증합니다. ``token``\ 을 지정한 경우에는 ``token``\ 이 사용되며 GitHub App의 파라미터는 사용되지 않습니다.

**GitHub App**

1. GitHub App을 만들고, 리포지토리 권한으로 Metadata, Contents, Issues, Pull requests의 읽기를 부여합니다. ``user_name``\ 에 ``saml`` 또는 ``verified_email``\ 을 사용하는 경우에는 Organization 멤버의 읽기도 부여합니다.
2. App을 대상 조직 또는 계정에 설치합니다.
3. App ID(또는 클라이언트 ID), 설치 ID, 비밀 키를 ``app_id``, ``installation_id``, ``private_key``\ 에 지정합니다. 비밀 키는 암호화되지 않은 PEM(PKCS#1 또는 PKCS#8)이며, 줄바꿈을 ``\n``\ 으로 바꾸어 한 줄로 지정합니다.

**개인 액세스 토큰**

토큰을 ``token``\ 에 지정합니다. ``github.roles``\ 를 사용하는 경우, GitHub는 리포지토리에 대해 충분한 권한을 가진 인증 정보에만 협력자 목록을 반환하므로 토큰에는 리포지토리에 대한 push 권한이 필요합니다. 토큰이 push 권한이 없는 리포지토리도 참조할 수 있는 경우에는 ``repositories``\ 에 push 권한이 있는 리포지토리를 나열하십시오.

``token``\ 과 ``private_key``\ 는 저장 시 암호화되며 스크립트에는 전달되지 않습니다.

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
     - Company GitHub
   * - 핸들러 이름
     - GitHubDataStore
   * - 권한
     - (``role=github.roles``\ 를 사용하는 경우에는 비워 둡니다. "권한" 참조)
   * - 유효
     - 켬

파라미터 설정
-------------

GitHub App으로 인증하는 예:

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

개인 액세스 토큰으로 인증하는 예:

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

파라미터 목록
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``token``
     - 조건부
     - 개인 액세스 토큰. GitHub App을 사용하지 않는 경우에는 필수입니다
   * - ``app_id``
     - 조건부
     - GitHub App의 App ID 또는 클라이언트 ID. ``token``\ 이 없는 경우에는 필수입니다
   * - ``private_key``
     - 조건부
     - GitHub App의 비밀 키(줄바꿈을 ``\n``\ 으로 바꾼 한 줄짜리 PEM). ``token``\ 이 없는 경우에는 필수입니다
   * - ``installation_id``
     - 조건부
     - GitHub App의 설치 ID. ``token``\ 이 없는 경우에는 필수입니다
   * - ``api_url``
     - 아니오
     - API의 기본 URL. GitHub Enterprise Server에서는 ``https://호스트명/api/v3``\ 를 지정합니다(기본값: ``https://api.github.com``)
   * - ``repositories``
     - 아니오
     - 크롤링 대상 ``owner/name``\ 의 쉼표 구분 목록. 비어 있는 경우, GitHub App에서는 설치 대상의 모든 리포지토리가, 토큰에서는 그 토큰으로 볼 수 있는 모든 리포지토리가 대상입니다
   * - ``include_archived``
     - 아니오
     - 목록에서 가져온 리포지토리 중 보관(archive)된 것도 크롤링합니다(기본값: ``false``). ``repositories``\ 에 지정한 리포지토리는 항상 크롤링합니다
   * - ``content``
     - 아니오
     - ``issues``, ``pulls``, ``files``\ 의 쉼표 구분 목록(기본값: ``issues,pulls,files``)
   * - ``file_suffixes``
     - 아니오
     - 색인할 파일 확장자의 쉼표 구분 목록(대소문자 구분 없음. 기본값: ``.md,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - 아니오
     - 이 바이트 수를 초과하는 파일은 건너뜁니다(기본값: ``10485760``)
   * - ``user_name``
     - 조건부
     - |Fess| 의 사용자 이름에 대응하는 이름의 종류. ``login``, ``verified_email``, ``saml`` 중 하나. 스크립트가 ``github.roles``\ 를 사용하는 경우에는 필수입니다
   * - ``default_permissions``
     - 아니오
     - ``github.roles``\ 에 추가할 권한의 쉼표 구분 목록(``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - 아니오
     - 퍼블릭 리포지토리의 ``github.roles``\ 에 추가할 권한의 쉼표 구분 목록
   * - ``max_retry_count``
     - 아니오
     - 연결 실패와 HTTP 5xx의 재시도 횟수(기본값: ``3``)
   * - ``max_rate_limit_wait``
     - 아니오
     - 한 번의 크롤링에서 속도 제한 해제를 기다리는 시간 합계의 상한(초, 기본값: ``14400``)
   * - ``connection_timeout``
     - 아니오
     - 연결 타임아웃(밀리초, 기본값: ``10000``)
   * - ``read_timeout``
     - 아니오
     - 읽기 타임아웃(밀리초, 기본값: ``30000``)

.. note::

   ``content``, ``repositories``, ``user_name``, 숫자 값, 권한 지정이 잘못된 경우 크롤링은 실패합니다.

스크립트 설정
-------------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

사용 가능한 필드
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 필드
     - 대상
     - 설명
   * - ``github.type``
     - 전체
     - ``issue``, ``pull_request``, ``file`` 중 하나
   * - ``github.repository``
     - 전체
     - ``owner/name``
   * - ``github.url``
     - 전체
     - GitHub상의 페이지 URL(파일은 기본 브랜치의 ``/blob/`` URL)
   * - ``github.title``
     - 전체
     - 이슈와 풀 리퀘스트는 제목, 파일은 경로
   * - ``github.content``
     - 전체
     - 이슈와 풀 리퀘스트는 본문과 댓글(풀 리퀘스트는 리뷰 댓글도 포함), 파일은 내용
   * - ``github.number``, ``github.author``, ``github.labels``, ``github.state``
     - 이슈, 풀 리퀘스트
     - 번호, 작성자의 로그인 이름, 라벨 이름 목록, 상태
   * - ``github.created``, ``github.updated``
     - 이슈, 풀 리퀘스트
     - 작성 일시와 업데이트 일시. 파일에는 값이 없습니다
   * - ``github.path``
     - 파일
     - 리포지토리 내 경로
   * - ``github.roles``
     - 전체
     - 검색 역할("권한" 참조). 스크립트에서 참조하는 경우에만 설정됩니다

권한
====

"권한" 필드와 스크립트의 관계
-----------------------------

- 스크립트에 ``role=`` 줄이 없는 경우, 문서의 역할은 데이터 스토어 설정의 "권한" 필드 값뿐입니다. 협력자는 가져오지 않고, ``user_name``\ 은 필요 없으며, ``default_permissions``\ 와 ``public_permissions``\ 는 효과가 없습니다. 프라이빗 리포지토리의 콘텐츠도 "권한" 필드에 지정한 사용자가 검색할 수 있습니다.
- ``role=github.roles``\ 를 지정한 경우, 문서의 역할은 ``github.roles``\ 의 값으로 대체됩니다. 커넥터는 "권한" 필드의 값을 ``github.roles``\ 에 포함하므로 "권한" 필드의 값도 계속 적용됩니다.
- 역할이 하나도 없는 문서는 검색되지 않습니다.

``github.roles``\ 에는 다음이 포함됩니다:

- 리포지토리를 읽을 수 있는 협력자(팀을 통한 접근, Organization의 기본 권한, 소유자로서의 접근 포함)
- ``default_permissions``\ 의 값
- 데이터 스토어 설정의 "권한" 필드 값
- 퍼블릭 리포지토리의 경우에는 ``public_permissions``\ 의 값

팀이나 그룹의 역할은 없습니다.

.. warning::

   ``github.roles``\ 를 사용하는 경우에는 "권한" 필드에서 ``{role}guest``\ 를 삭제하십시오. 새로 만들기 화면은 이 필드에 ``{role}guest``\ (로그인하지 않은 익명 검색 사용자에게 부여되는 역할)를 미리 입력해 둡니다. 그대로 두면 ``github.roles``\ 에 추가되어 프라이빗 콘텐츠도 로그인 없이 검색할 수 있게 됩니다. "권한" 필드 또는 ``default_permissions``\ 에 게스트 역할이 있는 경우 커넥터는 크롤링마다 경고를 로그에 출력합니다.

사용자 이름의 대응
------------------

``user_name``\ 은 GitHub 사용자의 어떤 이름이 |Fess| 의 사용자 이름과 일치하는지를 지정합니다.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - 사용하는 이름
     - 주의
   * - ``saml``
     - Organization 내 SAML 아이덴티티의 NameID
     - Organization에서 SAML 싱글 사인온을 사용하고 있어야 합니다
   * - ``verified_email``
     - Organization이 확인한 도메인의 메일 주소
     - Organization의 멤버만 대상입니다. 외부 협력자에게는 역할이 부여되지 않습니다
   * - ``login``
     - GitHub의 로그인 이름
     - 로그인 이름이 디렉터리에서 발급되는 환경(Enterprise Managed Users, GitHub Enterprise Server)에서만 사용하십시오. 그 외에는 로그인 이름을 본인이 고를 수 있으므로 |Fess| 의 다른 사람의 이름과 일치할 수 있습니다

``saml``\ 과 ``verified_email``\ 은 Organization이 소유한 리포지토리가 대상입니다.

이름은 GitHub가 반환하는 그대로 사용합니다. |Fess| 는 역할을 대소문자를 구분하여 대조하므로, |Fess| 의 사용자 이름과 대소문자까지 일치해야 합니다. 이름이 없는 협력자와 역할로 만들 수 없는 이름(게스트 사용자 이름 등)의 협력자는 제외하고 로그에 출력합니다.

퍼블릭 리포지토리
-----------------

퍼블릭 리포지토리에만 부여하고 싶은 권한은 ``default_permissions``\ 가 아니라 ``public_permissions``\ 에 지정합니다. ``internal`` 리포지토리는 프라이빗과 동일하게 취급합니다.

``{role}guest``\ 가 적용되는 것은 익명 검색뿐이며, 로그인한 |Fess| 사용자는 게스트 역할을 갖지 않습니다. 로그인한 사용자에게도 퍼블릭 리포지토리를 표시하려면 모두가 가진 권한을 ``public_permissions``\ 에 추가합니다(예: ``{role}guest,{group}staff``).

삭제된 콘텐츠와 취소된 접근 권한
================================

스크립트가 ``github.roles``\ 를 사용하는 경우, 데이터 스토어 설정에서 지정하지 않았다면 ``keep_expires_docs=false``\ 가 됩니다. 크롤링이 성공하면 그 크롤링에서 읽지 않은 문서는 삭제됩니다. 접근 권한이 취소된 사용자의 역할을 가진 이전 문서도 삭제됩니다.

``github.roles``\ 를 사용하지 않는 경우에는 |Fess| 의 기본 동작이 되며, GitHub에서 삭제한 콘텐츠는 문서의 유효 기간(일반 설정의 "이전 문서 삭제", 기본값 3일)이 지날 때까지 검색할 수 있는 상태로 남습니다.

.. warning::

   크롤링이 실패하는 동안에는 이전 문서가 삭제되지 않고 유효 기간이 지날 때까지 검색할 수 있는 상태로 남습니다. 취소된 접근 권한을 가진 문서도 마찬가지입니다. "시스템 정보" → "장애 URL"을 모니터링하십시오.

오류 처리
=========

- 리포지토리의 목록 가져오기, 권한 가져오기, 파일 가져오기 등에 실패하면 그 리포지토리의 처리를 중단하고 다음 리포지토리로 넘어갑니다. 문서를 색인할 수 없었던 경우에는 다음 문서로 넘어갑니다.
- 실패가 한 건이라도 있으면 마지막에 크롤링을 실패로 처리하며, 이전 크롤링의 문서는 삭제하지 않습니다. 크롤러 작업 자체의 상태는 ``ok`` 그대로이므로 "시스템 정보" → "장애 URL"과 크롤러 로그를 확인하십시오.
- GitHub의 속도 제한을 받은 경우에는 제한이 해제될 때까지 기다립니다. 대기 시간의 합계가 ``max_rate_limit_wait``\ 를 초과하면 실패합니다.
- 파일은 한 건마다 한 번의 요청이 필요합니다. 대규모 환경에서 속도 제한 때문에 실패하는 경우에는 ``max_rate_limit_wait``\ 를 늘리거나 ``repositories``, ``content``, ``file_suffixes``\ 로 대상을 좁히십시오.
- 이슈가 비활성화된 리포지토리와 빈 리포지토리는 실패가 되지 않습니다.

제한 사항
=========

- 증분 크롤링은 없습니다. 리포지토리의 댓글은 그 리포지토리를 크롤링하는 동안 메모리에 보관합니다.
- Discussions, Wiki, 첨부 파일, 파일 이력, 기본 브랜치 이외의 브랜치는 색인하지 않습니다.
- 풀 리퀘스트의 리뷰 본문에 작성된 요약 댓글은 색인하지 않습니다(행에 대한 리뷰 댓글은 색인합니다).
- 심볼릭 링크, 서브모듈, 텍스트가 아닌 파일(NUL 문자를 포함하는 것)은 색인하지 않습니다. 파일은 UTF-8로 읽습니다.

문제 해결
=========

크롤링이 시작할 때 실패함
-------------------------

1. ``token``, 또는 ``app_id``, ``private_key``, ``installation_id`` 세 가지가 지정되어 있는지 확인합니다
2. ``private_key``\ 가 암호화되지 않은 PEM이고 줄바꿈이 ``\n``\ 으로 되어 있는지 확인합니다
3. ``role=github.roles``\ 를 지정한 경우에는 ``user_name``\ 이 지정되어 있는지 확인합니다

리포지토리가 실패함
-------------------

1. 인증 정보가 그 리포지토리를 볼 수 있고 필요한 권한을 갖고 있는지 확인합니다
2. 리포지토리 이름이 변경되지 않았는지 확인합니다. 커넥터는 HTTP 리디렉션을 따르지 않으므로 현재 이름을 지정하십시오
3. ``user_name=saml``\ 인 경우에는 Organization의 SAML 설정을 인증 정보로 볼 수 있는지 확인합니다

검색 결과에 표시되지 않음
-------------------------

1. 스크립트가 ``role=github.roles``\ 인 경우에는 |Fess| 의 사용자 이름이 ``user_name``\ 으로 지정한 이름(대소문자 포함)과 일치하는지 확인합니다
2. 협력자가 이름이 없어서 제외되지 않았는지 로그를 확인합니다
3. ``role=`` 줄이 없는 경우에는 "권한" 필드가 비어 있지 않은지 확인합니다

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-git` - Git 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- :doc:`../../admin/failureurl-guide` - 장애 URL
- :doc:`../../admin/plugin-guide` - 플러그인 관리 가이드
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
