==================================
ServiceNow 커넥터
==================================

개요
====

ServiceNow 커넥터는 ServiceNow 지식 베이스의 게시된 문서를 가져와서 |Fess| 인덱스에 등록하는 기능을 제공합니다. OAuth 클라이언트 자격 증명 토큰으로 Table API를 읽습니다. 각 문서는 ServiceNow의 사용자 조건(user criteria)에 따라 읽을 수 있는 사용자로 제한할 수 있습니다(아래 "권한" 참조).

이 기능을 사용하려면 ``fess-ds-servicenow`` 플러그인이 필요합니다.

.. note::

   이 플러그인은 새로 만들어진 것이며 실험적(Experimental) 단계입니다. 앞으로 파라미터나 동작이 변경될 수 있습니다. 문제 보고와 기능 요청은 리포지토리의 `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__\ 에 남겨 주십시오.

.. warning::

   사용자 정의 접근 제어(ACL), 비즈니스 규칙, IP 또는 SSO 제한, 사용자 조건의 사용자 정의 필드로 사용자 조건보다 더 좁게 지식을 제한하는 환경에서는 이 커넥터를 사용하지 마십시오. 이러한 설정은 API로 알 수 없으므로, ServiceNow에서 문서를 읽을 수 없는 사람이 검색할 수 있게 될 수 있습니다. 도메인이 분리된 인스턴스도 연동 사용자가 모든 도메인을 볼 수 있는 경우가 아니면 마찬가지입니다.

지원 콘텐츠
===========

게시되었고 활성 상태이며 활성 지식 베이스에 속하고 "Valid to" 날짜가 오늘(UTC) 이후인 문서마다 하나의 문서를 만듭니다. 이 날짜가 없는 문서는 ServiceNow가 검색에서 숨기므로 색인하지 않습니다.

첨부 파일, 댓글, 문서 템플릿의 필드, 지식 블록은 색인하지 않습니다.

크롤링은 매번 전체 크롤링입니다.

전제조건
========

1. |Fess| 15.11 이상이 필요합니다
2. 플러그인 설치가 필요합니다
3. ServiceNow의 OAuth 클라이언트와 연동 사용자가 필요합니다

플러그인 설치
-------------

관리 화면의 "시스템" → "플러그인"에서 설치하거나 ``bin/fess-setup install plugin fess-ds-servicenow``\ 를 실행한 후 |Fess|\ 를 다시 시작합니다. 자세한 내용은 :doc:`../../admin/plugin-guide`\ 를 참조하십시오.

ServiceNow 측 설정
------------------

1. 시스템 속성 ``glide.oauth.inbound.client.credential.grant_type.enabled``\ 를 ``true``\ 로 설정합니다.
2. 외부 클라이언트용 OAuth API 엔드포인트(Application Registry)를 만들고 "OAuth Application User"에 아래의 연동 사용자를 지정합니다. 클라이언트 ID와 클라이언트 시크릿을 기록해 둡니다.
3. REST API Auth Scopes를 사용하는 경우에는 Table API를 포함하는 스코프를 클라이언트에 부여합니다.

연동 사용자
~~~~~~~~~~~

전용 사용자를 만들고, 다음 테이블과 그 필드에 대한 **읽기** 권한만 부여하는 사용자 정의 역할을 지정합니다.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - 테이블
     - 필요한 경우
   * - ``kb_knowledge_base``, ``kb_knowledge``
     - 항상 필요
   * - ``kb_uc_can_read_mtom``, ``kb_uc_cannot_read_mtom``, ``kb_uc_cannot_contribute_mtom``, ``user_criteria``
     - ``servicenow.roles``\ 를 사용하는 경우
   * - ``sys_user``, ``sys_user_group``, ``sys_user_grmember``, ``sys_user_role``, ``sys_user_has_role``
     - ``servicenow.roles``\ 를 사용하는 경우
   * - ``sys_properties``\ (``glide.knowman.block_access_with_no_user_criteria``)
     - ``servicenow.roles``\ 를 사용하는 경우. 읽을 수 없으면 "Can Read" 조건이 없는 지식 베이스는 비공개로 처리합니다
   * - ``m2m_kb_knowledge_to_block``
     - ``servicenow.roles``\ 를 사용하고 지식 블록이 활성화된 경우

연동 사용자는 크롤링하는 지식 베이스의 모든 게시 문서를 읽을 수 있어야 합니다. 예를 들어 해당 "Can Read"의 멤버로 지정합니다. (``knowledge_admin``\ 으로도 읽을 수 있지만 쓰기 권한까지 부여됩니다.)

.. warning::

   연동 사용자는 이 테이블의 모든 행을 볼 수 있어야 합니다. 레코드나 필드의 누락을 감지하면 크롤링이 실패하지만, ServiceNow가 쿼리 전에 걸러내는 행(before query 비즈니스 규칙, 도메인 분리, 데이터 필터링)은 감지할 수 없으며, "Cannot Read" 행이나 그룹 멤버십이 숨겨지면 접근 범위가 넓어집니다.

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
     - Company ServiceNow
   * - 핸들러 이름
     - ServiceNowDataStore
   * - 권한
     - (``role=servicenow.roles``\ 를 사용하는 경우 비워 둡니다. "권한" 참조)
   * - 유효
     - 켬

파라미터 설정
-------------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

파라미터 목록
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``url``
     - 예
     - 인스턴스의 URL(``http`` 또는 ``https``). 문서 URL의 기준이 되기도 합니다
   * - ``client_id``
     - 예
     - OAuth 클라이언트의 클라이언트 ID
   * - ``client_secret``
     - 예
     - 클라이언트 시크릿. 저장 시 암호화되며 스크립트에는 전달되지 않습니다
   * - ``knowledge_bases``
     - 아니오
     - 지식 베이스 ``sys_id``\ 의 쉼표 구분 목록. 비어 있으면 모든 활성 지식 베이스를 크롤링합니다
   * - ``user_name``
     - 조건부
     - |Fess| 사용자 이름에 대응하는 ServiceNow 필드: ``user_name`` 또는 ``email``. 스크립트가 ``servicenow.roles``\ 를 사용하는 경우 필수입니다
   * - ``default_permissions``
     - 아니오
     - ``servicenow.roles``\ 에 추가할 권한의 쉼표 구분 목록(``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - 아니오
     - ServiceNow에서 모두에게 공개된 문서에 부여할 권한의 쉼표 구분 목록(``{role}guest`` 등)
   * - ``max_retry_count``
     - 아니오
     - HTTP 429, 5xx, 연결 실패의 재시도 횟수(기본값: ``3``)
   * - ``connection_timeout``
     - 아니오
     - 연결 타임아웃(밀리초, 기본값: ``10000``)
   * - ``read_timeout``
     - 아니오
     - 읽기 타임아웃(밀리초, 기본값: ``30000``)

.. note::

   ``url``, ``client_id``, ``client_secret``, ``knowledge_bases``, ``user_name``, 숫자 값, 권한 지정이 올바르지 않으면 크롤링이 실패합니다.

스크립트 설정
-------------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

사용 가능한 필드
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 필드
     - 설명
   * - ``servicenow.url``
     - ServiceNow상의 문서 URL(``kb_view.do``)
   * - ``servicenow.title``
     - 간단한 설명(short description)
   * - ``servicenow.content``
     - HTML 본문의 텍스트, 또는 작성된 그대로의 Wiki 텍스트
   * - ``servicenow.number``
     - 문서 번호
   * - ``servicenow.knowledge_base``
     - 지식 베이스의 제목
   * - ``servicenow.language``
     - 문서의 언어
   * - ``servicenow.created``, ``servicenow.updated``, ``servicenow.valid_to``
     - 날짜
   * - ``servicenow.roles``
     - 검색 역할("권한" 참조). 스크립트에서 참조하는 경우에만 설정됩니다

권한
====

"권한" 필드와 스크립트의 관계
-----------------------------

커넥터는 문서를 볼 수 있는 사람을 ``servicenow.roles``\ 로 제공하며, 이를 사용할지는 스크립트에서 결정합니다.

- ``role=servicenow.roles``\ 를 지정하면 문서의 역할은 ``servicenow.roles``\ 의 값으로 바뀝니다. 커넥터는 "권한" 필드의 값을 ``servicenow.roles``\ 에 포함하므로 "권한" 필드의 값도 계속 적용됩니다.
- ``servicenow.roles``\ 를 참조하는 스크립트 값이 없으면 문서의 역할은 "권한" 필드의 값뿐입니다. 사용자 조건은 읽지 않으며, ServiceNow에서 열람을 제한한 문서를 포함하여 게시된 모든 문서를 색인합니다.

``servicenow.roles``\ 에는 다음이 포함됩니다:

- 문서를 읽을 수 있는 사용자(후술)
- ``default_permissions``\ 의 값
- 데이터 스토어 설정의 "권한" 필드 값
- ``public_permissions``\ 의 값(모두에게 공개된 문서에만)

그룹의 역할은 없습니다. 그룹과 ServiceNow 역할은 사용자로 전개합니다. 읽을 수 있는 사용자, ``default_permissions``, ``public_permissions`` 중 어느 것도 없는 문서는 "권한" 필드에 값이 있어도 색인하지 않습니다.

.. warning::

   ``servicenow.roles``\ 를 사용하는 경우에는 "권한" 필드에서 ``{role}guest``\ 를 삭제하십시오. 새로 만들기 화면은 이 필드에 ``{role}guest``\ (로그인하지 않은 익명 검색 사용자에게 부여되는 역할)를 미리 입력합니다. 그대로 두면 ``servicenow.roles``\ 에 추가되어, 열람이 제한된 문서를 누구나 검색할 수 있게 됩니다. "권한" 필드 또는 ``default_permissions``\ 에 게스트 역할이 있으면 커넥터는 크롤링할 때마다 로그에 경고를 출력합니다.

읽을 수 있는 사용자
-------------------

읽을 수 있는 사용자는 활성 상태이며 잠기지 않은 사용자 중에서, 지식 베이스와 문서의 "Can Read" 조건(각각 설정된 경우)에 포함되고, 어느 쪽의 "Cannot Read" 조건에도, 지식 베이스의 "Cannot Contribute" 조건에도 포함되지 않는 사용자입니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 조건 목록
     - 평가하는 내용
   * - Can Read
     - 사용자, 그룹(활성 그룹의 직접 멤버), 역할(권한 상승이 필요한 특권 역할 제외). 비활성 조건은 아무것도 허용하지 않습니다
   * - Cannot Read, Cannot Contribute
     - 사용자, 그룹(하위 그룹 포함). 비활성 조건과 그룹도 적용합니다

"Can Read" 조건이 없는 지식 베이스는 ``glide.knowman.block_access_with_no_user_criteria``\ 가 ``false``\ 인 경우에만 모두에게 공개됩니다. 그 지식 베이스에서 "Can Read" 조건이 없는 문서는 모두에게 공개된 문서이며 ``public_permissions``\ 가 부여됩니다. ``public_permissions``\ 를 지정하는 것은 거기에 포함되는 모든 사람이 해당 문서를 읽어도 된다고 사용자가 선언하는 것입니다. 지정하지 않으면 ``default_permissions``\ 로만 검색되거나 색인되지 않습니다.

``{role}guest``\ 는 익명 검색에만 적용되며, 로그인한 |Fess| 사용자는 게스트 역할을 갖지 않습니다. 공개 문서를 로그인한 사용자에게도 보여 주려면 모두가 가진 권한을 추가하십시오(예: ``{role}guest,{group}staff``).

제외되는 항목
-------------

ServiceNow 밖에서 평가할 수 없는 것은 크롤러 로그에 경고를 출력하고 제외하며, 크롤링은 성공합니다. 다음의 경우 지식 베이스 또는 문서를 건너뜁니다:

- 조건에 회사, 위치, 부서의 지정이 있음, 스크립트 또는 고급(advanced) 조건임, 조건 지정이 없음, 또는 "Match All"에 여러 종류의 지정이 있음
- "Can Read" 조건이 "Match All"이고 하나의 지정에 여러 값이 있음("Cannot Read"와 "Cannot Contribute" 조건에서는 각 값이 거부합니다)
- "Cannot Read" 또는 "Cannot Contribute" 조건에 역할 지정이 있음
- global 이외의 도메인에 속함

문서는 다음의 경우에도 건너뜁니다:

- "Roles" 필드가 입력되어 있음
- 지식 블록이 있거나 있었음
- 모두에게 공개되어 있지만 일부 사용자를 거부하는 조건이 있음

지식 베이스의 기여자, 소유자, 관리자(manager), 지식 관리자, 소유 그룹 및 시스템 관리자는 추가하지 않습니다. 이들에게는 ``default_permissions``\ 를 사용하십시오.

사용자 이름의 대응
------------------

``user_name``\ 은 ServiceNow 사용자의 어떤 필드가 |Fess| 사용자 이름에 대응하는지를 지정합니다. 값이 |Fess| 로그인 이름과 같고 사용자가 직접 수정할 수 없는 필드를 선택하십시오.

이름의 대소문자는 유지합니다. 대소문자를 무시하면 같아지는 이름을 여러 계정이 가진 경우에는 그 계정 모두가 읽을 수 있을 때만 역할을 부여합니다. ``guest``\ 라는 이름과 백슬래시를 포함한 이름에는 역할을 부여하지 않습니다.

.. note::

   첫 크롤링 후에, 문서 열람이 거부된 사용자와 허용된 사용자로 각각 검색하여 결과를 ServiceNow와 비교하십시오.

삭제된 콘텐츠와 취소된 접근 권한
================================

스크립트가 ``servicenow.roles``\ 를 사용하는 경우 데이터 스토어 설정에서 지정하지 않으면 ``keep_expires_docs=false``\ 가 적용됩니다. 크롤링이 성공하면 해당 크롤링에서 읽지 않은 문서는 삭제됩니다. 접근 권한이 취소된 사용자의 역할을 가진 이전 문서도 삭제됩니다. 멤버십 변경은 다음에 성공한 크롤링에서 반영됩니다.

``servicenow.roles``\ 를 사용하지 않는 경우에는 |Fess|\ 의 기본 동작이 적용되며, ServiceNow에서 제거한 내용은 문서가 만료될 때까지(일반 설정의 "이전 문서 삭제", 기본값 3일) 검색할 수 있는 상태로 남습니다.

.. warning::

   크롤링이 실패하는 동안에는 이전 문서와 그 역할이 삭제되지 않고 만료될 때까지 검색할 수 있는 상태로 남습니다. "시스템 정보" → "장애 URL"을 모니터링하십시오.

오류 처리
=========

- 지식 베이스, 목록, 페이지, 필드, 참조되는 레코드(그룹 멤버십의 사용자 등)를 읽을 수 없음을 감지하거나 문서를 색인할 수 없으면 크롤링을 실패로 처리하며, 이전 크롤링의 문서는 삭제하지 않습니다. 크롤러 작업 자체의 상태는 ``ok``\ 로 남으므로 "시스템 정보" → "장애 URL"과 크롤러 로그를 확인하십시오.
- HTTP 429와 5xx, 연결 실패는 ``max_retry_count``\ 회까지 재시도합니다. ``Retry-After`` 헤더가 있으면 그 시간(최대 600초)만큼 기다립니다.

제한 사항
=========

- 증분 크롤링은 없습니다.
- 읽을 수 있는 사용자가 많으면 해당하는 모든 문서의 역할 목록이 길어집니다.
- 테이블을 읽는 동안 레코드가 추가되거나 삭제되면 해당 크롤링이 실패할 수 있습니다.

문제 해결
=========

크롤링이 실패함
---------------

1. ``client_id``\ 와 ``client_secret``, 그리고 클라이언트 자격 증명 방식이 활성화되어 있는지 확인합니다
2. 연동 사용자가 위의 테이블과 필드 및 모든 게시 문서를 읽을 수 있는지 확인합니다
3. ``knowledge_bases``\ 에 활성 지식 베이스의 ``sys_id``\ 를 지정했는지 확인합니다
4. ``url``\ 이 리디렉션되지 않는 최종 URL인지 확인합니다. 커넥터는 HTTP 리디렉션을 따르지 않습니다

검색 결과에 표시되지 않음
-------------------------

1. 크롤러 로그에서 건너뛴 지식 베이스와 문서를 확인합니다
2. 문서가 게시되어 있고 활성 상태이며 "Valid to" 날짜가 오늘 이후인지 확인합니다
3. 스크립트에 ``role=servicenow.roles``\ 가 있는 경우 |Fess| 사용자 이름이 ``user_name``\ 으로 지정한 필드의 값(대소문자 포함)과 일치하는지 확인합니다. 모두에게 공개된 문서에는 ``public_permissions``\ 가 필요합니다
4. ``role=`` 줄이 없는 경우에는 "권한" 필드가 비어 있지 않은지 확인합니다

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- :doc:`../../admin/failureurl-guide` - 장애 URL
- :doc:`../../admin/plugin-guide` - 플러그인 관리 가이드
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
