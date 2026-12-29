==================================
Salesforce 커넥터
==================================

.. note::

   ``auth_type=oauth_client_credentials`` 는 Experimental 입니다. 실제 Salesforce 조직에서 확인하지 않았습니다( :doc:`../experimental-features` ).

개요
====

Salesforce 커넥터는 Salesforce의 오브젝트(표준 오브젝트, 사용자 정의 오브젝트)에서 데이터를 가져와서
|Fess| 인덱스에 등록하는 기능을 제공합니다.

이 기능을 사용하려면 ``fess-ds-salesforce`` 플러그인이 필요합니다.

지원 오브젝트
================

- **표준 오브젝트**: 미리 정의된 표준 오브젝트(Account, Contact, Lead, Opportunity, Case, Solution 등). 대상 표준 오브젝트는 고정되어 있으며, 크롤링 실행 시 모두 가져옵니다.
- **사용자 정의 오브젝트**: ``custom`` 파라미터로 지정한 사용자 정의 오브젝트 (API 이름이 ``__c`` 로 끝나는 오브젝트).

.. note::

   표준 오브젝트는 항상 전체 크롤링됩니다(크롤링할 표준 오브젝트를 개별적으로 선택할 수 없습니다).
   불필요한 오브젝트를 제외하려면 ``include_pattern`` / ``exclude_pattern`` 을 사용한 URL 필터링을 이용하십시오.

표준 오브젝트 목록
------------------

크롤링 대상 표준 오브젝트는 다음과 같습니다.
"오브젝트명"은 필드 매핑(``<오브젝트명>.title`` 등)에서 사용하는 식별자이며,
``object.type`` 은 스크립트에서 참조할 수 있는 오브젝트 종류 값입니다.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - 오브젝트명
     - ``object.type``
     - 설명
   * - ``ACCOUNT``
     - ``Account``
     - Account
   * - ``CONTACT``
     - ``Contact``
     - Contact
   * - ``LEAD``
     - ``Lead``
     - Lead
   * - ``OPPORTUNITY``
     - ``Opportunity``
     - Opportunity
   * - ``CASE``
     - ``Case``
     - Case
   * - ``SOLUTION``
     - ``Solution``
     - Solution
   * - ``CONTRACT``
     - ``Contract``
     - Contract
   * - ``ORDER``
     - ``Order``
     - Order
   * - ``CAMPAIGN``
     - ``Campaign``
     - Campaign
   * - ``PRODUCT2``
     - ``Product2``
     - Product
   * - ``PRICEBOOK2``
     - ``Pricebook2``
     - Price Book
   * - ``ASSET``
     - ``Asset``
     - Asset
   * - ``ASSET_RELATIONSHIP``
     - ``AssetRelationship``
     - Asset Relationship
   * - ``TASK``
     - ``Task``
     - Task
   * - ``USER``
     - ``User``
     - User
   * - ``COLLABORATION_GROUP``
     - ``CollaborationGroup``
     - Chatter Group
   * - ``IDEA``
     - ``Idea``
     - Idea
   * - ``RECOMMENDATION``
     - ``Recommendation``
     - Recommendation
   * - ``QUICK_TEXT``
     - ``QuickText``
     - Quick Text
   * - ``MACRO``
     - ``Macro``
     - Macro
   * - ``LIST_EMAIL``
     - ``ListEmail``
     - List Email
   * - ``IMAGE``
     - ``Image``
     - Image
   * - ``DAND_B_COMPANY``
     - ``DandBCompany``
     - D&B Company

전제조건
========

1. 플러그인 설치가 필요합니다
2. Salesforce 외부 클라이언트 앱(External Client App) 또는 Connected App 생성이 필요합니다
3. OAuth 인증 설정이 필요합니다
4. 오브젝트에 대한 읽기 액세스 권한이 필요합니다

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
     - Salesforce CRM
   * - 핸들러 이름
     - SalesforceDataStore
   * - 활성화
     - 켬

파라미터 설정
----------------

OAuth Token 인증(권장):

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true
    custom=FessObj,CustomProduct
    FessObj.title=Name
    FessObj.contents=Name,Description__c
    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c

OAuth Client Credentials 인증:

::

    base_url=https://MyDomainName.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9...
    client_secret=...
    number_of_threads=1
    ignore_error=true

OAuth Password 인증(Salesforce에서 폐지 예정):

.. warning::

   Salesforce는 2027년 2월 20일에 Connected App의 OAuth 2.0 사용자명-비밀번호 플로를 폐지하며, 외부 클라이언트 앱은 이 플로를 지원하지 않습니다.
   ``oauth_client_credentials`` 또는 ``oauth_token``\ 으로 전환하십시오.

::

    base_url=https://login.salesforce.com
    auth_type=oauth_password
    username=admin@example.com
    password=YourPassword
    client_id=3MVG9...
    client_secret=1234567890ABCDEF
    security_token=AbCdEfGhIjKlMnOpQrSt
    number_of_threads=1
    ignore_error=true

파라미터 목록
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 파라미터
     - 필수
     - 설명
   * - ``base_url``
     - oauth_client_credentials인 경우
     - Salesforce URL(기본값: ``https://login.salesforce.com``, Sandbox: ``https://test.salesforce.com``). ``oauth_client_credentials``\ 에서는 조직의 내 도메인(My Domain) URL을 지정합니다. 이 두 URL은 사용할 수 없습니다
   * - ``auth_type``
     - 예
     - 인증 타입(``oauth_client_credentials``, ``oauth_token`` 또는 ``oauth_password``)
   * - ``username``
     - oauth_token, oauth_password인 경우
     - Salesforce 사용자명
   * - ``password``
     - oauth_password인 경우
     - Salesforce 비밀번호
   * - ``client_id``
     - 예
     - 외부 클라이언트 앱 또는 Connected App의 Consumer Key
   * - ``private_key``
     - oauth_token인 경우
     - 비밀 키(PEM 형식, 줄바꿈은 ``\n``)
   * - ``client_secret``
     - oauth_client_credentials, oauth_password인 경우
     - 외부 클라이언트 앱 또는 Connected App의 Consumer Secret
   * - ``security_token``
     - oauth_password인 경우
     - 사용자의 보안 토큰
   * - ``number_of_threads``
     - 아니오
     - 병렬 처리 스레드 수(기본값: 1)
   * - ``ignore_error``
     - 아니오
     - 배치나 배치 상태 조회가 실패했을 때의 동작(기본값: true). ``true`` 이면 해당 오브젝트를 건너뛰고 장애 URL(``SalesforceDataStore:<오브젝트명>``)을 기록한 뒤 계속하며, ``false`` 이면 즉시 중단합니다. 어느 경우든 크롤링은 실패하며, 이전 크롤링에서 등록한 문서는 오래된 문서로 삭제되지 않습니다(유효 기간이 있는 문서는 만료됩니다). Salesforce가 ``NotProcessed`` 로 표시한 배치도 실패로 처리합니다
   * - ``custom``
     - 아니오
     - 사용자 정의 오브젝트명(쉼표 구분)
   * - ``include_pattern``
     - 아니오
     - URL 필터 포함 패턴 (정규식)
   * - ``exclude_pattern``
     - 아니오
     - URL 필터 제외 패턴 (정규식)
   * - ``refresh_token_interval``
     - 아니오
     - ``oauth_client_credentials``\ 와 ``oauth_token``\ 의 토큰 갱신 간격(초, 기본값: 3540). Salesforce에 설정한 세션 타임아웃보다 짧게 지정하십시오
   * - ``proxy_host``
     - 아니오
     - HTTP 프록시 호스트명
   * - ``proxy_port``
     - proxy_host가 설정된 경우
     - HTTP 프록시 포트 번호
   * - ``connection_timeout``
     - 아니오
     - Salesforce에 대한 각 요청의 연결 타임아웃(밀리초, 기본값: 20000, 0: 타임아웃 없음)
   * - ``read_timeout``
     - 아니오
     - Salesforce에 대한 각 요청의 읽기 타임아웃(밀리초, 기본값: 0(타임아웃 없음)). 요청이 타임아웃되면 해당 오브젝트를 건너뛰거나 크롤링이 중단됩니다. 어느 경우든 크롤링은 실패하며, 이전 크롤링에서 등록한 문서는 오래된 문서로 삭제되지 않습니다
   * - ``<오브젝트>.title``
     - 아니오
     - 제목에 사용할 필드명
   * - ``<오브젝트>.contents``
     - 아니오
     - 콘텐츠에 사용할 필드명(쉼표 구분)
   * - ``<오브젝트>.descriptions``
     - 아니오
     - 설명에 사용할 필드명(쉼표 구분)
   * - ``<오브젝트>.thumbnail``
     - 아니오
     - 썸네일에 사용할 필드명

스크립트 설정
--------------

::

    title="[" + object.type + "] " + object.title
    digest=object.description
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

사용 가능한 필드
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 필드
     - 설명
   * - ``object.type``
     - 오브젝트 타입(예: Case, User, Solution)
   * - ``object.title``
     - 오브젝트 이름
   * - ``object.description``
     - 오브젝트 설명
   * - ``object.content``
     - 오브젝트 텍스트 콘텐츠
   * - ``object.id``
     - 오브젝트 ID
   * - ``object.content_length``
     - 콘텐츠 길이
   * - ``object.created``
     - 생성 일시
   * - ``object.last_modified``
     - 최종 수정 일시
   * - ``object.url``
     - 오브젝트 URL
   * - ``object.thumbnail``
     - 썸네일 URL

이 밖에 데이터 스토어 파라미터도 스크립트에서 참조할 수 있습니다. 단, ``password``, ``security_token``, ``client_secret``, ``private_key`` 는 참조할 수 없습니다.

Salesforce Connected App 설정
====================================

1. Connected App 생성
-----------------------------

Salesforce Setup에서:

1. "앱 관리자" 열기
2. "새 Connected App" 클릭
3. 기본 정보 입력:

   - Connected App 이름: |Fess| Crawler
   - API 이름: Fess_Crawler
   - 연락처 이메일: your-email@example.com

4. "API 활성화(OAuth 설정 활성화)" 체크

.. note::

   Spring '26부터 Salesforce는 새 Connected App 생성을 제한하며 외부 클라이언트 앱을 권장합니다. 기존 Connected App은 계속 사용할 수 있습니다.

2. OAuth Token 인증 설정(권장)
--------------------------------

OAuth 설정에서:

1. "디지털 서명 사용" 체크
2. 인증서 업로드(후술 절차로 생성)
3. 선택한 OAuth 범위:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

4. "저장" 클릭
5. Consumer Key 복사

인증서 생성:

::

    # 비밀 키 생성
    openssl genrsa -out private_key.pem 2048

    # 인증서 생성
    openssl req -new -x509 -key private_key.pem -out certificate.crt -days 365

    # 비밀 키 확인
    cat private_key.pem

인증서(certificate.crt)를 Salesforce에 업로드하고,
비밀 키(private_key.pem) 내용을 파라미터에 설정합니다.

3. OAuth Client Credentials 인증 설정
-------------------------------------

외부 클라이언트 앱 또는 Connected App에서:

1. OAuth 범위 "Manage user data via APIs (api)" 추가
2. 클라이언트 자격 증명 플로(Client Credentials Flow) 활성화
3. 실행 사용자("Run As") 설정. 크롤링은 이 사용자로 Salesforce를 조회하므로 인덱싱할 오브젝트에 대한 액세스 권한을 부여하십시오
4. Consumer Key와 Consumer Secret 복사

``base_url``\ 에는 조직의 내 도메인(My Domain) URL을 지정합니다(Setup의 "My Domain"에서 확인). 이 플로에서는 ``https://login.salesforce.com``\ 과 ``https://test.salesforce.com``\ 을 사용할 수 없습니다.

4. OAuth Password 인증 설정
---------------------------

OAuth 설정에서:

1. 콜백 URL: ``https://localhost`` (사용하지 않지만 필수)
2. 선택한 OAuth 범위:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

3. "저장" 클릭
4. Consumer Key와 Consumer Secret 복사

보안 토큰 가져오기:

1. Salesforce에서 개인 설정 열기
2. "내 보안 토큰 재설정" 클릭
3. 이메일로 전송된 토큰 복사

5. Connected App 승인
-----------------------------

"관리" → "Connected App 관리"에서:

1. 생성한 Connected App 선택
2. "편집" 클릭
3. "허용된 사용자"를 "관리자가 승인한 사용자만 사전 승인"으로 변경
4. 프로필 또는 권한 세트 할당

사용자 정의 오브젝트 설정
==========================

사용자 정의 오브젝트 크롤링
------------------------------

파라미터에서 ``custom``\ 에 사용자 정의 오브젝트명 지정:

::

    custom=FessObj,CustomProduct,ProjectTask

각 오브젝트의 필드 매핑:

::

    FessObj.title=Name
    FessObj.contents=Name,Description__c,Notes__c

    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c,Specifications__c

    ProjectTask.title=Task_Name__c
    ProjectTask.contents=Task_Name__c,Task_Description__c

필드 매핑 규칙
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- ``<오브젝트명>.title`` - 제목에 사용할 필드(단일 필드)
- ``<오브젝트명>.contents`` - 콘텐츠에 사용할 필드(쉼표 구분으로 복수 지정 가능)
- ``<오브젝트명>.descriptions`` - 설명에 사용할 필드(쉼표 구분으로 복수 지정 가능)
- ``<오브젝트명>.thumbnail`` - 썸네일에 사용할 필드

필드 이름은 대소문자를 구분하지 않습니다. 값이 ``null`` 이거나 레코드에 없는 필드(``Owner.Name`` 같은 관계 필드 등)는 비어 있게 됩니다.

.. note::

   표준 오브젝트의 필드 매핑에서는 오브젝트명에 대문자 스네이크 케이스
   (`표준 오브젝트 목록`_ 의 "오브젝트명" 열 값)를 사용합니다
   (예: ``ACCOUNT.title=Name``, ``DAND_B_COMPANY.title=Name``).
   사용자 정의 오브젝트의 경우 API 이름을 그대로 사용합니다(예: ``Product__c.title=Name``).

사용 예
=======

표준 오브젝트 크롤링
--------------------------

파라미터:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true

스크립트:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    digest=object.description
    created=object.created
    timestamp=object.last_modified
    url=object.url

사용자 정의 오브젝트 크롤링
------------------------------

파라미터:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=2
    ignore_error=true
    custom=Product__c,Contract__c
    Product__c.title=Name
    Product__c.contents=Name,Description__c,Category__c
    Contract__c.title=Contract_Name__c
    Contract__c.contents=Contract_Name__c,Terms__c,Notes__c

스크립트:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Sandbox 환경 크롤링
---------------------

파라미터:

::

    base_url=https://MyDomainName--SandboxName.sandbox.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    client_secret=1234567890ABCDEF1234567890ABCDEF
    number_of_threads=1
    ignore_error=true

스크립트:

::

    title="[SANDBOX] [" + object.type + "] " + object.title
    content=object.content
    timestamp=object.last_modified
    url=object.url

문제 해결
======================

인증 오류
----------

**증상**: ``Authentication failed`` 또는 ``invalid_grant``

**확인 사항**:

1. OAuth Token 인증인 경우:

   - Consumer Key가 올바른지 확인
   - 비밀 키가 올바르게 복사되었는지 확인(줄바꿈이 ``\n``\ 으로 되어 있는지)
   - 인증서가 Salesforce에 업로드되어 있는지 확인
   - 사용자명이 올바른지 확인

2. OAuth Password 인증인 경우:

   - Consumer Key와 Consumer Secret이 올바른지 확인
   - 보안 토큰이 올바른지 확인
   - 비밀번호와 보안 토큰을 연결하지 않았는지 확인(별도로 설정)

3. OAuth Client Credentials 인증인 경우:

   - ``base_url``\ 이 조직의 내 도메인(My Domain) URL인지 확인
   - 클라이언트 자격 증명 플로가 활성화되어 있고 "Run As" 사용자가 설정되어 있는지 확인
   - Consumer Key와 Consumer Secret이 올바른지 확인

4. 공통:

   - base_url이 올바른지 확인(프로덕션 환경인지 Sandbox 환경인지)
   - Connected App이 승인되었는지 확인

오브젝트를 가져올 수 없음
--------------------------

**증상**: 크롤링은 성공하지만 오브젝트가 0개

**확인 사항**:

1. 사용자에게 오브젝트에 대한 읽기 권한이 있는지 확인
2. 사용자 정의 오브젝트인 경우 오브젝트명이 올바른지 확인(API 이름)
3. 필드 매핑이 올바른지 확인
4. 로그에서 오류 메시지 확인

사용자 정의 오브젝트 이름
--------------------------

사용자 정의 오브젝트의 API 이름 확인:

1. Salesforce Setup에서 "오브젝트 관리자" 열기
2. 사용자 정의 오브젝트 선택
3. "API 이름" 복사(보통 ``__c``\ 로 끝남)

예:

- 표시 레이블: Product
- API 이름: Product__c (이것을 사용)

필드명 확인
------------------

사용자 정의 필드의 API 이름 확인:

1. 오브젝트의 "필드 및 관계" 열기
2. 사용자 정의 필드 선택
3. "필드명" 복사(보통 ``__c``\ 로 끝남)

예:

- 필드 표시 레이블: Product Description
- 필드명: Product_Description__c (이것을 사용)

API 속도 제한
-------------

**증상**: ``REQUEST_LIMIT_EXCEEDED``

**해결 방법**:

1. ``number_of_threads``\ 를 줄임(1로 설정)
2. 크롤링 간격을 늘림
3. Salesforce API 사용량 확인
4. 필요 시 API 제한 추가 구매

대량의 데이터가 있는 경우
-------------------------

**증상**: 크롤링에 시간이 오래 걸리거나 타임아웃됨

**해결 방법**:

1. 오브젝트를 여러 데이터 스토어로 분할
2. ``number_of_threads`` 조정(2~4 정도)
3. 크롤링 스케줄 분산
4. 필요한 필드만 매핑

비밀 키 형식 오류
--------------------------

**증상**: ``Invalid private key format``

**해결 방법**:

비밀 키 줄바꿈이 올바르게 ``\n``\ 으로 되어 있는지 확인:

::

    # 올바른 형식
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n

    # 잘못된 형식(실제 줄바꿈이 포함되어 있음)
    private_key=-----BEGIN PRIVATE KEY-----
    MIIEvgIBADANBgkqhkiG9w0BAQE...
    -----END PRIVATE KEY-----

참고 정보
=========

- :doc:`ds-overview` - 데이터 스토어 커넥터 개요
- :doc:`ds-database` - 데이터베이스 커넥터
- :doc:`../../admin/dataconfig-guide` - 데이터 스토어 설정 가이드
- `Salesforce REST API <https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/>`_
- `Salesforce OAuth 2.0 JWT Bearer Flow <https://help.salesforce.com/s/articleView?id=sf.remoteaccess_oauth_jwt_flow.htm>`_
- `Salesforce OAuth 2.0 Client Credentials Flow <https://help.salesforce.com/s/articleView?id=xcloud.remoteaccess_oauth_client_credentials_flow.htm&type=5>`_
- `Salesforce Connected Apps <https://help.salesforce.com/s/articleView?id=sf.connected_app_overview.htm>`_
