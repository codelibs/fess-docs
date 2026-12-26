==========================================
Windows 통합 인증을 통한 SSO 설정
==========================================

개요
====

|Fess| 는 Windows 통합 인증(SPNEGO/Kerberos)을 사용한 싱글 사인온(SSO) 인증을 지원합니다.
Windows 통합 인증을 사용하면 Active Directory 도메인에 가입한 Windows에 로그인한 사용자는 추가 로그인 조작 없이 |Fess| 에 접근할 수 있습니다.

.. note::
   Windows 통합 인증 지원은 ``fess-sso-spnego`` 플러그인에서 제공됩니다. 배포물에 포함되어
   있지 않으므로 관리 화면의 "시스템 > 플러그인" 페이지 또는
   ``bin/fess-setup install plugin fess-sso-spnego`` 로 설치하십시오.
   설치하기 전에는 ``sso.type=spnego`` 설정만으로는 ``/sso/`` 요청이 로그인 페이지로
   리다이렉트될 뿐입니다.

Windows 통합 인증의 동작 방식
------------------------------

Windows 통합 인증에서는 |Fess| 가 SPNEGO(Simple and Protected GSSAPI Negotiation Mechanism) 프로토콜을 사용하여 Kerberos 인증을 수행합니다.

1. 사용자가 Windows 도메인에 로그인
2. 사용자가 |Fess| 에 접근
3. |Fess| 가 SPNEGO 챌린지를 송신
4. 브라우저가 Kerberos 티켓을 획득하여 서버에 송신
5. |Fess| 가 티켓을 검증하고 사용자명을 가져옴
6. LDAP를 사용하여 사용자의 그룹 정보를 가져옴
7. 사용자가 로그인 상태가 되고 그룹 정보가 역할 기반 검색에 적용됨

역할 기반 검색과의 연계에 대해서는 :doc:`security-role` 을 참조하십시오.

.. note::
   Kerberos 티켓은 로그인에만 사용됩니다. |Fess| 의 로그인 세션은 티켓이 만료되어도 종료되지 않으며, 사용자가 로그아웃하거나 세션 타임아웃에 도달할 때까지 유지됩니다. SAML은 다르며, IdP 세션과 함께 종료됩니다(:doc:`sso-saml` 참조).

전제 조건
=========

Windows 통합 인증을 설정하기 전에 다음 전제 조건을 확인하십시오:

- |Fess| 15.11 이상이 설치되어 있을 것
- Active Directory(AD) 서버가 사용 가능할 것
- |Fess| 서버가 AD 도메인에서 접근 가능할 것
- AD에서 서비스 프린시펄 이름(SPN)을 설정할 권한이 있을 것
- LDAP로 사용자 정보를 가져오기 위한 계정이 있을 것

Active Directory 측 설정
=========================

서비스 프린시펄 이름(SPN) 등록
--------------------------------

|Fess| 용 SPN을 Active Directory에 등록해야 합니다.
AD 도메인에 가입한 Windows에서 명령 프롬프트를 열고 ``setspn`` 명령을 실행합니다.

::

    setspn -S HTTP/<Fess 서버의 호스트명> <AD 접속용 사용자>

예:

::

    setspn -S HTTP/fess-server.example.local svc_fess

등록을 확인하려면:

::

    setspn -L <AD 접속용 사용자>

.. note::
   SPN 등록 후 |Fess| 서버에서 실행한 경우에는 한 번 Windows에서 로그아웃하고 다시 로그인하십시오.

기본 설정
=========

SSO 활성화
-----------

Windows 통합 인증을 활성화하려면 ``app/WEB-INF/conf/system.properties`` 에 다음 설정을 추가합니다:

::

    sso.type=spnego

Kerberos 설정 파일
-------------------

``app/WEB-INF/classes/krb5.conf`` 를 생성하고 Kerberos 설정을 작성합니다.

::

    [libdefaults]
        default_realm = EXAMPLE.LOCAL
        default_tkt_enctypes = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96 aes256-cts-hmac-sha384-192 aes128-cts-hmac-sha256-128
        default_tgs_enctypes = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96 aes256-cts-hmac-sha384-192 aes128-cts-hmac-sha256-128
        permitted_enctypes   = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96 aes256-cts-hmac-sha384-192 aes128-cts-hmac-sha256-128

    [realms]
        EXAMPLE.LOCAL = {
            kdc = AD-SERVER.EXAMPLE.LOCAL
            default_domain = EXAMPLE.LOCAL
        }

    [domain_realm]
        example.local = EXAMPLE.LOCAL
        .example.local = EXAMPLE.LOCAL

.. note::
   ``EXAMPLE.LOCAL`` 은 사용 중인 AD 도메인 이름(대문자)으로, ``AD-SERVER.EXAMPLE.LOCAL`` 은 AD 서버의 호스트명으로 교체하십시오.

.. warning::
   ``permitted_enctypes`` 에 없는 암호화 방식으로 암호화된 서비스 티켓은 Kerberos 수신 측에서
   ``encryption type not in permitted_enctypes list`` 로 거부됩니다.
   Active Directory는 일반적으로 AES256 서비스 티켓을 발급하므로 AES256을 반드시 포함해야 합니다.

.. note::
   Java 17 이상에서는 RC4( ``rc4-hmac`` ), 3DES, DES가 기본적으로 비활성화되어 있어 나열해도
   사용되지 않습니다. 위 예에서는 AES만 지정했습니다.
   ``aes256-cts-hmac-sha384-192`` 와 ``aes128-cts-hmac-sha256-128`` 은 Windows Server 2025가 지원하는
   AES-SHA2(RFC 8009) 암호화 방식입니다.
   RC4 키만 가진 서비스 계정은 Kerberos 인증에 사용할 수 없으므로, 비밀번호를 재설정하여
   AES 키가 생성되도록 하십시오.

로그인 설정 파일
-----------------

``app/WEB-INF/classes/auth_login.conf`` 를 생성하고 JAAS 로그인 설정을 작성합니다.

::

    spnego-client {
        com.sun.security.auth.module.Krb5LoginModule required;
    };

    spnego-server {
        com.sun.security.auth.module.Krb5LoginModule required
        storeKey=true
        isInitiator=false;
    };

.. note::
   ``krb5.conf`` 와 ``auth_login.conf`` 는 ``spnego.krb5.conf`` / ``spnego.login.conf`` 로 기본 파일명이 설정되어 있지만, 파일 자체는 반드시 생성해 두어야 합니다.
   SPNEGO는 첫 로그인 시 초기화되므로 이 파일들이 없어도 |Fess| 자체는 시작되지만 SSO 로그인이 실패합니다.

필수 설정
----------

``app/WEB-INF/conf/system.properties`` 에 다음 설정을 추가합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``spnego.preauth.username``
     - AD 접속용 사용자명
     - (keytab을 사용하지 않는 경우 필수)
   * - ``spnego.preauth.password``
     - AD 접속용 비밀번호
     - (keytab을 사용하지 않는 경우 필수)
   * - ``spnego.krb5.conf``
     - Kerberos 설정 파일 경로
     - ``krb5.conf``
   * - ``spnego.login.conf``
     - 로그인 설정 파일 경로
     - ``auth_login.conf``

.. note::
   ``spnego.preauth.username`` 과 ``spnego.preauth.password`` 를 모두 비워 두면 서버 로그인 모듈이
   keytab을 사용합니다.
   AD 서비스 계정의 비밀번호를 |Fess| 설정 파일에 저장하고 싶지 않은 경우, keytab을 만들고
   ``auth_login.conf`` 의 ``spnego-server`` 를 다음과 같이 설정하십시오.

   ::

       spnego-server {
           com.sun.security.auth.module.Krb5LoginModule required
           useKeyTab=true
           keyTab="/var/lib/fess/fess.keytab"
           principal="HTTP/fess-server.example.local@EXAMPLE.LOCAL"
           storeKey=true
           isInitiator=false;
       };

옵션 설정
----------

필요에 따라 다음 설정을 추가할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``spnego.login.client.module``
     - 클라이언트 모듈명
     - ``spnego-client``
   * - ``spnego.login.server.module``
     - 서버 모듈명
     - ``spnego-server``
   * - ``spnego.allow.basic``
     - Basic 인증 허용
     - ``true``
   * - ``spnego.allow.unsecure.basic``
     - 비보안 Basic 인증 허용
     - ``false``
   * - ``spnego.prompt.ntlm``
     - NTLM 토큰 수신 시 Basic 인증으로 폴백
     - ``true``
   * - ``spnego.allow.localhost``
     - localhost에서의 접근 허용
     - ``false``
   * - ``spnego.allow.delegation``
     - 위임 허용
     - ``false``
   * - ``spnego.allowed.realms``
     - 서버 영역에 더해 허용할 Kerberos 영역(쉼표 구분)
     - (없음)
   * - ``spnego.logger.level``
     - SPNEGO 라이브러리 내부 로그 레벨( ``1`` =FINEST, ``2`` =FINER, ``3`` =FINE, ``4`` =CONFIG, ``6`` =WARNING, ``7`` =SEVERE. 이 외의 값( ``0``, ``5`` 포함)은 INFO로 처리)
     - (자동)

.. warning::
   ``spnego.allow.unsecure.basic=true`` 는 Base64로 인코딩된 인증 정보를 암호화되지 않은 연결로 송신할 가능성이 있습니다.
   프로덕션 환경에서는 ``false`` 로 설정하고 HTTPS를 사용할 것을 강력히 권장합니다.

.. note::
   ``spnego.allow.unsecure.basic=false`` (기본값)인 경우 Basic 인증은
   ``HttpServletRequest#isSecure()`` 가 ``true`` 를 반환하는 요청에만 제공됩니다.
   리버스 프록시에서 TLS를 종료하고 |Fess| 로 HTTP로 전달하는 구성에서는 이 값이 ``false`` 이므로,
   Kerberos 티켓을 받지 못해 NTLM으로 폴백한 클라이언트는 로그인할 수 없습니다.
   ``tomcat_config.properties`` 에서 ``tomcat.secure=true`` 를 설정하여 요청이 HTTPS로 도착했음을
   |Fess| 에 알려 주십시오. 이 파일은 ZIP 버전에서는 ``lib/classes/`` , DEB/RPM 버전에서는
   ``/etc/fess/`` 에 있으며, 변경 후에는 |Fess| 를 재시작해야 합니다.

.. warning::
   |Fess| 15.8에서는 클라이언트 프린시펄의 영역이 서버의 영역과 다르면 로그인이 기본적으로 거부됩니다.
   AD 도메인 트리의 하위 도메인이나 신뢰 관계를 맺은 포리스트의 사용자가 로그인하는 구성에서는
   ``spnego.allowed.realms`` 에 해당 영역을 쉼표로 구분하여 나열하십시오.
   나열하지 않으면 15.7까지 로그인할 수 있었던 사용자가 ``Kerberos realm is not allowed`` 로
   거부됩니다.

.. warning::
   |Fess| 는 프린시펄의 ``@`` 앞부분을 사용자 이름으로 사용하므로 사용자 이름에 영역은 포함되지
   않습니다. ``spnego.allowed.realms`` 에 영역을 추가하면, 여러 영역에 같은 계정 이름을 가진
   사용자(예: ``alice@CORP.EXAMPLE.COM`` 과 ``alice@PARTNER.EXAMPLE.COM`` )는 동일한 |Fess|
   사용자로 취급되어 해당 사용자의 그룹, 역할, 문서 권한을 공유합니다.
   나열하는 모든 영역에서 계정 이름이 한 사람만 식별하는 경우에만 영역을 추가하십시오.

.. note::
   허용 목록은 Basic 인증 폴백에도 적용됩니다. 사용자가 ``user@REALM`` 형식으로 입력한 경우
   해당 영역이 ``spnego.allowed.realms`` 와 대조되어, 허용되지 않으면 로그인이 거부됩니다.
   단순한 계정 이름이나 ``DOMAIN\user`` 형식은 영역을 지정하지 않으므로 ``krb5.conf`` 의
   기본 영역에서 인증됩니다. Basic 인증은 사용자가 입력한 영역에 대해 직접 인증하므로 허용
   목록은 최소한으로 유지하고, 이를 보안 경계로 사용하는 경우에는 ``spnego.allow.basic`` 을
   ``false`` 로 설정하는 것을 검토하십시오.

.. note::
   ``spnego.prompt.ntlm=true`` (기본값)인 경우, ``spnego.allow.basic`` 도 ``true`` 이어야 합니다.
   ``spnego.allow.basic=false`` 로 설정하는 경우에는 ``spnego.prompt.ntlm=false`` 도 함께 설정하십시오.
   이 조건을 충족하지 않으면 SPNEGO 초기화 시 오류가 발생합니다.

.. note::
   ``spnego.logger.level`` 은 SPNEGO 라이브러리 내부의 로거( ``java.util.logging`` 의 ``Spnego`` 라는 이름의 로거)의 로그 레벨을 제어합니다.
   미설정 시에는 |Fess| 의 로그 레벨에 따라 자동으로 결정됩니다.

.. note::
   ``system.properties`` 에 없는 ``spnego.*`` 키는 ``-Dfess.system.<key>`` 옵션과 환경 변수 ``FESS_SYSTEM_<KEY>``
   에서도 읽습니다( ``spnego.preauth.password`` 는 ``FESS_SYSTEM_SPNEGO_PREAUTH_PASSWORD`` ). 비밀번호는 환경 변수로
   지정하십시오. 옵션은 프로세스 목록에 표시됩니다. ``system.properties`` 에 저장된 값이 우선합니다.

.. note::
   Basic 인증 로그인은 서버 프린시펄의 서비스 티켓으로 확인합니다. Active Directory에서는 해당 프린시펄의 계정에 서비스
   프린시펄 이름이 필요하며, 다른 영역의 사용자는 서버의 영역에 도달하는 신뢰 관계가 필요합니다. 이 이유로 거부된
   로그인은 비밀번호가 틀린 경우와 마찬가지로 401을 반환하며, 이유는 ``logs/server_0.log`` (ZIP 버전)에
   ``Basic Auth refused: ...`` 로 기록됩니다.

Basic 인증 실패 횟수 제한
-------------------------

Basic 인증으로의 폴백은 로그인하지 않아도 누구나 접근할 수 있는 ``/sso/`` 에서 입력된 비밀번호를 디렉터리로 보내 확인합니다. 그래서 |Fess| 15.11은 횟수를 제한합니다.
제한값과 잠금 시간은 로그인 폼 및 ``/api/v2/auth/login`` 과 같은 값이며(:doc:`rate-limiting` 참조), 클라이언트 IP 주소별 카운터는 이들과 공유되므로 엔드포인트를 번갈아 사용해도 같은 주소에서의 시도 횟수는 늘어나지 않습니다.
설정은 ``fess_config.properties`` 에 있습니다(괄호 안은 기본값).

- ``theme.api.login.rate.limit.per.ip.per.minute`` (``10``): 클라이언트 IP 주소당 분당 Basic 인증 요청 수. Basic ``Authorization`` 헤더가 있는 요청은 한 건마다 허용 횟수를 1회 소비하며, 로그인에 성공하면 그 횟수는 반환됩니다.
- ``theme.api.login.rate.limit.per.user.per.minute`` (``5``): 클라이언트 IP 주소와 계정의 조합당 분당 비밀번호 거부 횟수. 이 횟수만큼 거부되면 그 IP 주소에서 그 계정으로 오는 Basic 인증 요청은 거부됩니다. 로그인에 성공하면 횟수가 지워집니다.
- ``theme.api.login.lockout.seconds`` (``900``): 어느 한 제한을 넘었을 때 해당 클라이언트 IP 주소 또는 IP 주소와 계정의 조합을 거부하는 시간(초).

잠금 중인 Basic 인증 요청은 비밀번호를 확인하기 전에 거부되므로 올바른 비밀번호로도 로그인할 수 없습니다.
브라우저에는 SSO 로그인 오류와 함께 로그인 페이지가 표시되며, 잠금이 시작될 때 ``fess.log`` 에 경고가 기록됩니다.

계정은 대소문자, ``@REALM`` 접미사, ``DOMAIN\`` 접두사를 무시한 이름으로 집계됩니다. ``alice``, ``ALICE``, ``alice@EXAMPLE.COM``, ``EXAMPLE\alice`` 는 같은 계정으로 집계되므로 이름을 다르게 적어도 시도 횟수는 늘어나지 않습니다.
집계는 IP 주소별로도 나뉘므로 다른 IP 주소에서 특정 사용자를 잠글 수는 없습니다.
100자를 넘는 사용자 이름은 거부됩니다.
KDC에 접속할 수 없어 실패한 로그인도 비밀번호 거부로 집계됩니다.
Basic 헤더가 없는 요청(Negotiate 교환 등)은 집계되지 않습니다.

``rate.limit.trusted.proxies`` 에 주소가 포함되지 않은 리버스 프록시 뒤에서는 모든 클라이언트가 하나의 IP 주소로 집계되므로, 실패가 반복되면 모든 사용자가 잠길 수 있습니다(:doc:`rate-limiting` 참조).

LDAP 설정
=========

Windows 통합 인증으로 로그인한 사용자의 그룹 정보를 가져오기 위해 LDAP 설정이 필요합니다.
|Fess| 관리 화면의 "시스템"→"일반"에서 LDAP를 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 항목
     - 설정 예
   * - LDAP URL
     - ``ldap://AD-SERVER.example.local:389``
   * - 베이스 DN
     - ``dc=example,dc=local``
   * - 바인드 DN
     - ``svc_fess@example.local``
   * - 비밀번호
     - AD 접속용 사용자의 비밀번호
   * - 사용자 DN
     - ``%s@example.local``
   * - 계정 필터
     - ``(&(objectClass=user)(sAMAccountName=%s))``
   * - memberOf 속성
     - ``memberOf``

.. note::
   |Fess| 는 사용자의 ``memberOf`` 속성을 한 단계만 읽으므로 중첩된 그룹(다른 그룹의 멤버인 그룹)은
   기본적으로 전개되지 않습니다. AD의 중첩 그룹을 반영하려면 관리 화면 "시스템" → "일반"의
   "그룹 필터"( ``ldap.group.filter`` )에 ``(member:1.2.840.113556.1.4.1941:=%s)`` 를 설정하십시오.
   이 전개는 로그인 후 비동기로 실행되므로 감사 로그의 로그인 항목에는 전개 이전의 그룹만 기록됩니다.

브라우저 설정
=============

Windows 통합 인증을 사용하려면 클라이언트 측의 브라우저 설정이 필요합니다.

Internet Explorer / Microsoft Edge
------------------------------------

1. 인터넷 옵션 열기
2. "보안" 탭 선택
3. "로컬 인트라넷" 영역의 "사이트" 클릭
4. "고급"을 클릭하고 |Fess|\ 의 URL 추가
5. "로컬 인트라넷" 영역의 "사용자 지정 수준" 클릭
6. "사용자 인증"→"로그온"→"인트라넷 영역에서만 자동으로 로그온" 선택
7. "고급" 탭에서 "Windows 통합 인증 사용" 체크

Google Chrome
--------------

Chrome은 일반적으로 Windows의 인터넷 옵션 설정을 사용합니다.
추가 설정이 필요한 경우 그룹 정책 또는 레지스트리에서 ``AuthServerAllowlist`` 를 설정합니다.

Mozilla Firefox
----------------

1. 주소창에 ``about:config`` 입력
2. ``network.negotiate-auth.trusted-uris`` 검색
3. |Fess| 서버의 URL 또는 도메인 설정(예: ``https://fess-server.example.local``)

설정 예
=======

최소 구성(검증용)
------------------

다음은 검증 환경에서의 최소 구성 예입니다.

``app/WEB-INF/conf/system.properties``:

::

    # SSO 활성화
    sso.type=spnego

    # SPNEGO 설정
    spnego.preauth.username=svc_fess
    spnego.preauth.password=your-password

``app/WEB-INF/classes/krb5.conf``:

::

    [libdefaults]
        default_realm = EXAMPLE.LOCAL
        default_tkt_enctypes = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96 aes256-cts-hmac-sha384-192 aes128-cts-hmac-sha256-128
        default_tgs_enctypes = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96 aes256-cts-hmac-sha384-192 aes128-cts-hmac-sha256-128
        permitted_enctypes   = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96 aes256-cts-hmac-sha384-192 aes128-cts-hmac-sha256-128

    [realms]
        EXAMPLE.LOCAL = {
            kdc = AD-SERVER.EXAMPLE.LOCAL
            default_domain = EXAMPLE.LOCAL
        }

    [domain_realm]
        example.local = EXAMPLE.LOCAL
        .example.local = EXAMPLE.LOCAL

``app/WEB-INF/classes/auth_login.conf``:

::

    spnego-client {
        com.sun.security.auth.module.Krb5LoginModule required;
    };

    spnego-server {
        com.sun.security.auth.module.Krb5LoginModule required
        storeKey=true
        isInitiator=false;
    };

권장 구성(프로덕션용)
-----------------------

다음은 프로덕션 환경에서의 권장 구성 예입니다.

``app/WEB-INF/conf/system.properties``:

::

    # SSO 활성화
    sso.type=spnego

    # SPNEGO 설정
    spnego.preauth.username=svc_fess
    spnego.preauth.password=your-secure-password
    spnego.krb5.conf=krb5.conf
    spnego.login.conf=auth_login.conf

    # 보안 설정(프로덕션 환경)
    spnego.allow.basic=false
    spnego.allow.unsecure.basic=false
    spnego.prompt.ntlm=false
    spnego.allow.localhost=false

.. note::
   ``spnego.allow.basic=false`` 로 설정하는 경우에는 ``spnego.prompt.ntlm=false`` 도 반드시 설정하십시오.
   ``spnego.prompt.ntlm`` 은 기본값이 ``true`` 이므로, 이 설정을 생략하면 초기화 시 오류가 발생합니다.

문제 해결
=========

자주 발생하는 문제와 해결 방법
--------------------------------

인증 다이얼로그가 표시되는 경우
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- 브라우저 설정에서 |Fess| 서버가 인트라넷 영역에 추가되어 있는지 확인
- "Windows 통합 인증 사용"이 활성화되어 있는지 확인
- SPN이 올바르게 등록되어 있는지 확인( ``setspn -L <사용자명>`` )

인증 오류가 발생하는 경우
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- ``krb5.conf`` 의 도메인 이름(대문자)과 AD 서버명이 올바른지 확인
- ``spnego.preauth.username`` 과 ``spnego.preauth.password`` 가 올바른지 확인
- AD 서버로의 네트워크 연결 확인

그룹 정보를 가져올 수 없는 경우
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- LDAP 설정이 올바른지 확인
- 바인드 DN과 비밀번호가 올바른지 확인
- 사용자가 AD에서 그룹에 속해 있는지 확인

로그인이 HTTP 400을 반환한다
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

소속 그룹이 많은 사용자는 Kerberos 티켓(PAC)이 커져 ``Authorization`` 헤더가 Tomcat의 기본 상한
(8KB)을 초과하여 400이 반환될 수 있습니다.
이때 요청은 |Fess| 에 도달하지 않으므로 로그에 아무것도 기록되지 않습니다.
``tomcat_config.properties`` 에서 상한을 늘리십시오.

::

    tomcat.maxHttpHeaderSize=65536

서비스 계정 비밀번호 변경 후 인증되지 않는다
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

서버 자격 증명은 첫 로그인 시 획득되며, ``spnego.*`` 설정이 바뀌지 않는 한 프로세스가 종료될 때까지 캐시됩니다.
AD에서 서비스 계정의 비밀번호를 변경했거나 keytab을 교체한 경우에는 |Fess| 를 재시작하십시오.
반면 ``spnego.*`` 설정은 관리 화면에서 저장하든 ``system.properties`` 를 직접 편집하든 재시작 없이 반영됩니다.
|Fess| 는 로그인할 때마다 설정을 비교하고, 변경이 있으면 다음 로그인에서 새 값으로 SPNEGO를 다시 구성합니다.
다시 구성하는 동안 진행 중이던 핸드셰이크는 한 번 실패할 수 있으며, 이때 브라우저가 다시 시도합니다.
비교되는 것은 설정뿐이므로, 설정을 바꾸지 않고 keytab을 교체하거나 ``krb5.conf`` 또는 로그인 설정 파일의 내용만 편집한 경우에는 위에서 설명한 대로 재시작이 필요합니다.

디버그 설정
-----------

문제를 조사하기 위해 SPNEGO 관련 상세 로그를 출력할 수 있습니다.

SPNEGO 라이브러리 내부의 상세 로그를 출력하려면 ``app/WEB-INF/conf/system.properties`` 에 다음을 추가합니다.
``spnego.logger.level=1`` 은 가장 상세한 로그(FINEST)를 출력합니다.

::

    spnego.logger.level=1

|Fess| 측의 SPNEGO 연계 처리( ``org.codelibs.fess.sso.spnego`` 패키지)의 상세 로그를 출력하려면 ``app/WEB-INF/classes/log4j2.xml`` 에 다음 로거를 추가합니다.

::

    <Logger name="org.codelibs.fess.sso.spnego" level="DEBUG"/>

.. note::
   SPNEGO 라이브러리 자체의 로그는 ``java.util.logging`` 으로 출력되므로 ``log4j2.xml`` 이 아닌 ``spnego.logger.level`` 로 제어합니다.
   |Fess| 측의 연계 처리 로그는 ``log4j2.xml`` 의 로거로 제어합니다.

참고 정보
=========

- :doc:`security-role` - 역할 기반 검색 설정
- :doc:`sso-saml` - SAML 인증을 통한 SSO 설정
- :doc:`sso-oidc` - OpenID Connect 인증을 통한 SSO 설정
- :doc:`sso-entraid` - Microsoft Entra ID를 통한 SSO 설정
