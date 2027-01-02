==================================
Git 커넥터
==================================

개요
====

Git 커넥터는 Git 리포지토리의 파일을 가져와서
|Fess| 인덱스에 등록하는 기능을 제공합니다.

이 기능을 사용하려면 ``fess-ds-git`` 플러그인이 필요합니다.

지원 리포지토리
===============

- GitHub(퍼블릭/프라이빗)
- GitLab(퍼블릭/프라이빗)
- Bitbucket(퍼블릭/프라이빗)
- 로컬 Git 리포지토리
- 기타 Git 호스팅 서비스

전제조건
========

1. 플러그인 설치가 필요합니다
2. 프라이빗 리포지토리의 경우 인증 정보가 필요합니다
3. 리포지토리에 대한 읽기 액세스 권한이 필요합니다

플러그인 설치
------------------------

관리 화면의 "시스템" → "플러그인"에서 설치합니다.

자세한 내용은 :doc:`../../admin/plugin-guide` 을 참조하십시오.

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
     - Project Git Repository
   * - 핸들러 이름
     - GitDataStore
   * - 유효
     - 켬

파라미터 설정
----------------

퍼블릭 리포지토리 예:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,
    prev_commit_id=

프라이빗 리포지토리 예(인증 있음):

::

    uri=https://github.com/company/private-repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN
    base_url=https://github.com/company/private-repo/blob/master/
    extractors=text/.*:textExtractor,application/xml:textExtractor,
    prev_commit_id=

파라미터 목록
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``uri``
     - 예
     - Git 리포지토리의 URI(clone용). URI에 인증 정보(사용자 이름, 비밀번호, 토큰)를 포함하지 말고 ``username``\ 과 ``password``\ 로 지정하십시오. ``uri``\ 는 암호화되지 않습니다
   * - ``base_url``
     - 아니오
     - 파일 표시용 기본 URL. 설정하지 않으면 URL이 비어 있고 삭제된 파일의 자동 삭제도 비활성화됩니다
   * - ``username``
     - 아니오
     - Git 인증 사용자 이름. ``password``\ 와 함께 사용합니다
   * - ``password``
     - 아니오
     - Git 인증 비밀번호 또는 토큰. ``username``\ 과 함께 사용합니다. 저장 시 암호화됩니다
   * - ``extractors``
     - 아니오
     - MIME 타입별 추출기 설정. 인덱싱 대상 파일을 제한하지는 않습니다
   * - ``default_extractor``
     - 아니오
     - ``extractors``\ 의 패턴과 일치하지 않을 때의 폴백 추출기 (기본값: ``tikaExtractor``)
   * - ``prev_commit_id``
     - 아니오
     - 이전 커밋 ID(증분 크롤링용). 크롤링 성공 후 자동으로 업데이트됩니다
   * - ``commit_id``
     - 아니오
     - 대상 커밋 ID (기본값: HEAD). 브랜치 또는 태그 지정 가능(태그의 경우 아래 "브랜치 지정"도 참조)
   * - ``ref_specs``
     - 아니오
     - Git ref 스펙 (기본값: ``+refs/heads/*:refs/heads/*``). 태그를 가져오려면 ``+refs/tags/*:refs/tags/*``\ 를 지정합니다(아래 "브랜치 지정" 참조)
   * - ``repository_path``
     - 아니오
     - 로컬 리포지토리 경로. 설정하지 않으면 임시 디렉터리가 생성되고 크롤링 후 삭제됩니다
   * - ``include_pattern``
     - 아니오
     - 파일 경로 포함 필터 (정규표현식)
   * - ``exclude_pattern``
     - 아니오
     - 파일 경로 제외 필터 (정규표현식)
   * - ``max_size``
     - 아니오
     - 인덱싱할 최대 파일 크기(바이트 단위, 기본값: ``10000000``)
   * - ``cache_threshold``
     - 아니오
     - 메모리와 디스크 버퍼링 전환 임계값(바이트 단위, 기본값: ``1000000``)
   * - ``readInterval``
     - 아니오
     - 파일 처리가 예기치 않은 오류로 실패한 뒤의 대기 시간(밀리초). 정상적으로 처리된 파일 사이에는 대기하지 않습니다(기본값: ``0``)

스크립트 설정
--------------

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    cache=""
    digest=author.toExternalString()
    anchor=
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

사용 가능한 필드
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 필드
     - 설명
   * - ``url``
     - 파일 URL
   * - ``path``
     - 리포지토리 내 파일 경로
   * - ``name``
     - 파일명
   * - ``content``
     - 파일 텍스트 콘텐츠
   * - ``contentLength``
     - 콘텐츠 길이
   * - ``timestamp``
     - 최종 수정 일시
   * - ``mimetype``
     - 파일 MIME 타입
   * - ``author``
     - 최종 커밋 작성자 정보 (PersonIdent)
   * - ``committer``
     - 커미터 정보 (PersonIdent). author와 다를 수 있습니다
   * - ``uri``
     - Git 리포지토리 URI

Git 리포지토리 인증
===================

GitHub Personal Access Token
-----------------------------

1. GitHub에서 Personal Access Token 생성
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

https://github.com/settings/tokens 에 접속:

1. "Generate new token" → "Generate new token (classic)" 클릭
2. 토큰명 입력(예: |Fess| Crawler)
3. 범위에서 "repo" 체크
4. "Generate token" 클릭
5. 생성된 토큰 복사

2. 사용자 이름과 비밀번호에 토큰 설정
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN

GitLab Private Token
--------------------

1. GitLab에서 Access Token 생성
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

GitLab의 User Settings → Access Tokens:

1. 토큰명 입력
2. 범위에서 "read_repository" 체크
3. "Create personal access token" 클릭
4. 생성된 토큰 복사

2. 사용자 이름과 비밀번호에 토큰 설정
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://gitlab.com/company/repo.git
    username=your_username
    password=YOUR_GITLAB_TOKEN

사용자 이름 및 비밀번호 인증
------------------------------

인증 정보를 ``uri``\ 에 포함하지 않고 ``username`` 및 ``password`` 파라미터로 지정합니다:

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN

``username``\ 과 ``password`` 모두 지정된 경우에만 인증 정보가 사용됩니다.

.. warning::
   ``uri``\ 에 인증 정보(``https://<토큰>@github.com/...`` 형식 등)를 포함하지 마십시오. ``uri``\ 는 암호화되지 않으며 관리 화면의 데이터 스토어 설정과 관리 API에 그대로 표시됩니다. ``password``\ 는 저장 시 암호화됩니다. URI에 인증 정보를 포함한 설정도 동작하지만, ``username``\ 과 ``password``\ 로 나누어 설정하십시오.

.. note::
   Git 커넥터는 HTTP/HTTPS 인증(사용자 이름 및 비밀번호, 또는 액세스 토큰)만 지원합니다. SSH 키 인증(``git@...`` 형식의 URI)은 지원되지 않습니다. HTTPS 형식의 URI를 사용하십시오.

추출기 설정
============

MIME 타입별 추출기
--------------------

``extractors`` 파라미터로 파일 타입별 추출기를 지정:

::

    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,application/json:textExtractor,

형식: ``<MIME 타입 정규표현식>:<추출기명>,``

기본 추출기
~~~~~~~~~~~~~~~~~~

- ``textExtractor`` - 텍스트 파일용
- ``tikaExtractor`` - 바이너리 파일용(PDF, Word 등)

텍스트 파일만 크롤링
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

텍스트 파일만 대상으로 하려면 ``include_pattern``\ (파일 경로 전체에 일치하는 정규표현식)으로 확장자를 지정하여 필터링합니다:

::

    include_pattern=.*\.(txt|md|rst|csv|html?|xml|json|ya?ml)

모든 파일 크롤링
~~~~~~~~~~~~~~~~~~~~~~~~~~

기본적으로 모든 파일이 크롤링됩니다. 다음 설정은 크롤링 대상을 바꾸지 않으며, 모든 파일을 Tika로 추출하게 할 뿐입니다:

::

    extractors=.*:tikaExtractor,

특정 파일 타입만
~~~~~~~~~~~~~~~~~~~~~~~~

특정 파일 타입만 대상으로 하려면 ``include_pattern``\ 으로 확장자를 지정하여 필터링합니다:

::

    # Markdown, YAML, JSON만
    include_pattern=.*\.(md|ya?ml|json)

증분 크롤링
============

이전 커밋 이후 변경 사항만 크롤링
------------------------------------

초기 크롤링 후 ``prev_commit_id``\ 에 이전 커밋 ID를 설정:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    prev_commit_id=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0

.. note::
   ``prev_commit_id``\ 는 크롤링 성공 후 자동으로 최신 커밋 ID로 업데이트됩니다.
   초기 크롤링 시 비워 두면 모든 파일이 처리되고, 이후 크롤링에서는 변경 사항만 처리됩니다.

삭제된 파일 처리
------------------------

``base_url``\ 이 설정된 경우, Git DiffEntry에서 감지된 삭제 파일(``ChangeType.DELETE``)은 자동으로 인덱스에서 제거됩니다.

파일이 이름 변경된 경우(``ChangeType.RENAME``), 이전 경로의 문서는 삭제되고 새 경로의 파일이 재인덱싱됩니다.

.. note::
   삭제된 파일의 자동 제거는 ``base_url``\ 이 설정된 경우에만 유효합니다. ``base_url``\ 이 설정되지 않은 경우 문서 URL이 비어 있으므로 삭제가 수행되지 않습니다.

문서를 삭제하지 못하면 장애 URL을 기록하고 ``prev_commit_id`` 를 갱신하지 않으므로, 다음 실행에서 같은 차분을 다시 처리합니다.

사용 예
=======

GitHub 퍼블릭 리포지토리
--------------------------

파라미터:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,

스크립트:

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    last_modified=timestamp
    mimetype=mimetype

GitHub 프라이빗 리포지토리
----------------------------

파라미터:

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN
    base_url=https://github.com/company/repo/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,

스크립트:

::

    url=url
    title=name
    content=content
    digest=author.toExternalString()
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

GitLab(셀프 호스팅)
----------------------

파라미터:

::

    uri=https://gitlab.company.com/team/project.git
    username=your_username
    password=glpat-abc123
    base_url=https://gitlab.company.com/team/project/-/blob/main/
    extractors=text/.*:textExtractor,
    prev_commit_id=

스크립트:

::

    url=url
    host="gitlab.company.com"
    site="gitlab.company.com/team/project/" + path
    title=name
    content=content
    last_modified=timestamp

문서만 크롤링(Markdown 파일)
--------------------------------------------

파라미터:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/markdown:textExtractor,text/plain:textExtractor,
    include_pattern=.*\.(md|txt)

스크립트:

::

    url=url
    title=name
    content=content
    last_modified=timestamp

특정 디렉터리만 크롤링
------------------------------

``include_pattern``\ 으로 필터링(파일 경로 전체에 일치하는 정규표현식):

::

    include_pattern=docs/.*|README.*

문제 해결
======================

인증 오류
----------

**증상**: ``Authentication failed`` 또는 ``Not authorized``

**확인 사항**:

1. Personal Access Token이 올바른지 확인
2. 토큰에 적절한 권한이 있는지 확인(``repo`` 범위)
3. URI 형식이 올바른지 확인:

   ::

       # 올바름
       uri=https://github.com/company/repo.git
       username=your_username
       password=YOUR_TOKEN

       # 잘못됨
       uri=https://github.com/company/repo.git?token=...

4. 토큰 유효기간 확인

리포지토리를 찾을 수 없음
-------------------------

**증상**: ``Repository not found``

**확인 사항**:

1. 리포지토리 URL이 올바른지 확인
2. 리포지토리가 존재하고 삭제되지 않았는지 확인
3. 인증 정보가 올바른지 확인
4. 리포지토리에 대한 액세스 권한이 있는지 확인

파일을 가져올 수 없음
----------------------

**증상**: 크롤링은 성공하지만 파일이 0개

**확인 사항**:

1. ``include_pattern`` / ``exclude_pattern``\ 에 의해 파일이 제외되지 않는지 확인
2. 리포지토리에 파일이 존재하는지 확인
3. 스크립트 설정이 올바른지 확인
4. 대상 브랜치에 파일이 존재하는지 확인
5. 증분 크롤링에서는 ``prev_commit_id`` 이후 변경 사항이 없으면 처리되는 파일이 0개입니다

특정 파일이 크롤링되지 않음
---------------------------

**증상**: 특정 파일이 크롤링되지 않음

**해결 방법**:

``extractors``\ 는 인덱싱 대상을 제한하지 않으므로 MIME 타입을 추가해도 파일이 늘어나지 않습니다. 다음을 확인하십시오:

- 파일 경로가 ``include_pattern``\ (지정한 경우)에 일치하고 ``exclude_pattern``\ 에는 일치하지 않는지 확인. 둘 다 리포지토리 내 경로 전체에 일치해야 하는 정규표현식입니다
- 파일 크기가 ``max_size``\ (기본값: ``10000000`` 바이트)를 초과하지 않는지 확인

대형 리포지토리
----------------

**증상**: 크롤링에 시간이 오래 걸리거나 메모리 부족

**해결 방법**:

1. ``exclude_pattern``\ 으로 불필요한 파일 제외
2. ``include_pattern``\ 으로 특정 디렉터리만 필터링
3. 증분 크롤링 사용(``prev_commit_id`` 설정)
4. 크롤링 간격 조정

브랜치 지정
--------------

기본 브랜치가 아닌 다른 브랜치를 크롤링하려면 ``commit_id`` 파라미터로 브랜치 이름이나 태그를 지정합니다:

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/develop/
    commit_id=develop

태그를 크롤링하려면 해당 태그를 가져와야 합니다. 기본 ``ref_specs``\ 로 태그를 가져오지 못하는 경우 ``ref_specs=+refs/tags/*:refs/tags/*``\ 를 지정하십시오(태그만 가져오며 브랜치는 가져오지 않습니다):

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/v1.0/
    commit_id=v1.0
    ref_specs=+refs/tags/*:refs/tags/*

URL 생성
=========

base_url 설정 패턴
----------------------

**GitHub**:

::

    base_url=https://github.com/user/repo/blob/master/

**GitLab**:

::

    base_url=https://gitlab.com/user/repo/-/blob/main/

**Bitbucket**:

::

    base_url=https://bitbucket.org/user/repo/src/master/

URL은 ``base_url``\ 과 파일 경로를 단순 연결하여 생성됩니다(구분자는 삽입되지 않습니다). 따라서 ``base_url``\ 은 반드시 끝에 ``/``\ 를 포함해야 합니다.

파일 경로에서는 ``%``, ``#``, ``?`` 만 퍼센트 인코딩됩니다(``%``\ 는 ``%25``, ``#``\ 는 ``%23``, ``?``\ 는 ``%3F``\ 가 됩니다). 이를 통해 이러한 문자를 포함한 파일 이름이 이스케이프 시퀀스, 프래그먼트, 쿼리로 해석되는 것을 방지합니다. 예를 들어 ``100%.txt``\ 는 ``100%25.txt``\ 가 됩니다. ``/``, 공백, 비ASCII 문자를 포함한 나머지 문자는 그대로 유지되며 ``base_url``\ 도 변경되지 않습니다. 인코딩은 한 번만 적용되므로 파일 이름에 이미 포함된 ``%23``\ 은 ``%2523``\ 이 됩니다. 삭제된 파일을 제거할 때도 동일한 URL이 사용됩니다. ``path`` 필드는 인코딩되지 않으므로 스크립트에서 조합한 URL(``"https://..." + path``)도 인코딩되지 않습니다.

스크립트에서 URL 생성
---------------------

::

    url=url
    title=name
    content=content

또는 커스텀 URL:

::

    url="https://github.com/mycompany/repo/blob/main/" + path
    title=name
    content=content

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-database` - 데이터베이스 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `GitHub Personal Access Tokens <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token>`_
- `GitLab Personal Access Tokens <https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html>`_
