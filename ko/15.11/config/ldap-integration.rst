==================================
LDAP 통합 가이드
==================================

개요
====

|Fess| 는 LDAP(Lightweight Directory Access Protocol) 서버와의 통합을 지원하여
엔터프라이즈 환경의 인증과 사용자 관리를 구현할 수 있습니다.

LDAP 통합으로 다음이 가능해집니다:

- Active Directory나 OpenLDAP를 통한 사용자 인증(로그인)
- 그룹·역할 기반 접근 제어
- 관리 화면에서 LDAP 사용자/역할/그룹 관리(옵션)

지원 LDAP 서버
==============

|Fess| 는 다음 LDAP 서버와의 통합을 지원합니다:

- Microsoft Active Directory
- OpenLDAP
- 389 Directory Server
- Apache Directory Server
- 기타 LDAP v3 호환 서버

전제 조건
=========

- LDAP 서버로의 네트워크 접근
- LDAP 검색용 서비스 계정(바인드 DN)
- LDAP 구조(베이스 DN, 속성명 등)에 대한 이해

설정 방법 개요
==============

|Fess| 의 LDAP 설정은 용도에 따라 두 곳에서 관리됩니다.

연결·인증 설정(관리 화면 / ``system.properties``)
   LDAP 서버 연결 및 로그인 인증에 관한 설정입니다.
   관리 화면의 **"시스템 > 일반"** 페이지의 "LDAP" 섹션에서 설정할 수 있으며,
   ``app/WEB-INF/conf/system.properties`` 에 저장됩니다.

LDAP 관리 기능·동작 설정(``fess_config.properties``)
   관리 화면에서 LDAP 사용자/역할/그룹을 관리하는 기능이나,
   역할 해석 등의 동작에 관한 설정입니다. 이 설정들은
   ``app/WEB-INF/classes/fess_config.properties`` 에 정의되어 있으며,
   값을 변경하려면 이 파일을 편집합니다.

.. note::

   로그인 인증만 사용하는 경우에는 "연결·인증 설정"만으로 동작합니다.
   "LDAP 관리 기능"(``ldap.admin.enabled``)은 관리 화면에서 LDAP 측의
   사용자/역할/그룹을 생성·수정·삭제하는 경우에만 필요합니다.

연결·인증 설정
==============

이 설정들은 관리 화면 "시스템 > 일반"의 LDAP 섹션에서 설정할 수 있으며,
``app/WEB-INF/conf/system.properties`` 에 저장됩니다. 직접 파일을 편집하는 것도 가능합니다.

.. list-table:: 연결·인증 프로퍼티
   :header-rows: 1
   :widths: 30 15 55

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``ldap.provider.url``
     - (없음)
     - LDAP 서버 URL. 예: ``ldap://ldap.example.com:389``. LDAPS의 경우 ``ldaps://ldap.example.com:636``. 공백으로 구분하여 여러 개를 지정하면 페일오버가 됩니다.
   * - ``ldap.base.dn``
     - (없음)
     - LDAP 검색의 베이스 DN. 예: ``dc=example,dc=com``
   * - ``ldap.security.principal``
     - (없음)
     - 사용자 인증(바인드)에 사용하는 DN 템플릿. ``%s`` 가 사용자 이름으로 치환됩니다. 예: ``uid=%s,ou=People,dc=example,dc=com``
   * - ``ldap.security.authentication``
     - ``simple``
     - LDAP 인증 방식(JNDI의 ``java.naming.security.authentication``). 일반적으로 ``simple`` 을 사용합니다.
   * - ``ldap.initial.context.factory``
     - ``com.sun.jndi.ldap.LdapCtxFactory``
     - JNDI 초기 컨텍스트 팩토리 클래스. 일반적으로 변경이 불필요합니다.
   * - ``ldap.admin.security.principal``
     - (없음)
     - LDAP 검색용 서비스 계정의 바인드 DN. 예: ``cn=fess,ou=services,dc=example,dc=com``
   * - ``ldap.admin.security.credentials``
     - (없음)
     - 위 서비스 계정의 비밀번호.
   * - ``ldap.account.filter``
     - (없음)
     - 사용자의 역할 해석 시, 사용자 엔트리를 검색하기 위한 필터. ``%s`` 가 사용자 이름으로 치환됩니다. 예: ``uid=%s``
   * - ``ldap.group.filter``
     - (빈 값)
     - 그룹 해석 시 사용하는 검색 필터. ``%s`` 가 사용자의 DN 등으로 치환됩니다. 예: ``(member=%s)``
   * - ``ldap.memberof.attribute``
     - ``memberOf``
     - 그룹 멤버십을 나타내는 속성명. Active Directory나 이 속성을 가진 서버에서 역할을 해석할 때 사용합니다.

설정 예(``system.properties`` 를 직접 편집하는 경우):

::

    # LDAP 서버 URL
    ldap.provider.url=ldap://ldap.example.com:389

    # 베이스 DN
    ldap.base.dn=dc=example,dc=com

    # 사용자 인증용 바인드 DN 템플릿(%s에 사용자 이름이 삽입됨)
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # 검색용 서비스 계정의 바인드 DN과 비밀번호
    ldap.admin.security.principal=cn=fess,ou=services,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # 역할 해석용 필터
    ldap.account.filter=uid=%s
    ldap.group.filter=(member=%s)

.. note::

   ``%s`` 플레이스홀더는 Java의 ``String.format()`` 으로 처리됩니다.
   ``ldap.security.principal``, ``ldap.account.filter``, ``ldap.group.filter`` 및
   각 관리용 필터는 모두 ``%s`` 형식을 사용합니다(``{0}`` 형식이 아닙니다).
   또한 필터에 전달되는 사용자 이름은 LDAP 인젝션 대책으로
   |Fess| 내부에서 자동으로 이스케이프됩니다.

LDAP 관리 기능·동작 설정
========================

다음 프로퍼티들은 ``app/WEB-INF/classes/fess_config.properties`` 에 정의되어 있습니다.
값을 변경하려면 이 파일을 편집합니다.

관리 기능 활성화
----------------

.. list-table:: 관리 기능 프로퍼티
   :header-rows: 1
   :widths: 35 15 50

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``ldap.admin.enabled``
     - ``false``
     - 관리 화면에서 LDAP의 사용자/역할/그룹을 생성·수정·삭제하는 기능을 활성화합니다. **로그인 인증에는 불필요**\ 하며, 활성화하지 않아도 LDAP를 통한 로그인은 동작합니다.
   * - ``ldap.admin.sync.password``
     - ``true``
     - 관리 화면에서 사용자를 수정했을 때, |Fess| 측의 비밀번호를 LDAP와 동기화합니다.
   * - ``ldap.auth.validation``
     - ``true``
     - 로그인 시 LDAP 인증 검증을 수행합니다.

사용자/역할/그룹 관리용 필터와 베이스 DN
------------------------------------------

``ldap.admin.enabled=true`` 인 경우, 관리 화면에서 LDAP 엔트리를 조작하기 위해 사용합니다.

.. list-table:: 관리용 필터/베이스 DN
   :header-rows: 1
   :widths: 38 47 15

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``ldap.admin.user.filter``
     - 사용자 검색 필터(``%s`` 가 사용자 이름으로 치환)
     - ``uid=%s``
   * - ``ldap.admin.user.base.dn``
     - 사용자 검색 베이스 DN
     - ``ou=People,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.user.object.classes``
     - 사용자 생성 시의 objectClass
     - ``organizationalPerson,top,person,inetOrgPerson``
   * - ``ldap.admin.role.filter``
     - 역할 검색 필터
     - ``cn=%s``
   * - ``ldap.admin.role.base.dn``
     - 역할 검색 베이스 DN
     - ``ou=Role,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.role.object.classes``
     - 역할 생성 시의 objectClass
     - ``groupOfNames``
   * - ``ldap.admin.group.filter``
     - 그룹 검색 필터
     - ``cn=%s``
   * - ``ldap.admin.group.base.dn``
     - 그룹 검색 베이스 DN
     - ``ou=Group,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.group.object.classes``
     - 그룹 생성 시의 objectClass
     - ``groupOfNames``

역할 해석과 동작 제어
----------------------

로그인 후의 역할/그룹 해석 동작을 제어합니다.

.. list-table:: 동작 제어 프로퍼티
   :header-rows: 1
   :widths: 40 15 45

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``ldap.role.search.user.enabled``
     - ``true``
     - 사용자 이름에 기반한 역할을 부여합니다.
   * - ``ldap.role.search.group.enabled``
     - ``true``
     - 그룹에 기반한 역할을 부여합니다.
   * - ``ldap.role.search.role.enabled``
     - ``true``
     - 역할에 기반한 역할을 부여합니다.
   * - ``ldap.allow.empty.permission``
     - ``true``
     - 그룹/역할이 없는 사용자의 로그인을 허용합니다.
   * - ``ldap.ignore.netbios.name``
     - ``true``
     - 그룹명 등에서 NetBIOS 이름(``DOMAIN\`` 형식의 접두사)을 제거합니다.
   * - ``ldap.group.name.with.underscores``
     - ``false``
     - 그룹명에 언더스코어를 허용합니다.
   * - ``ldap.lowercase.permission.name``
     - ``false``
     - 퍼미션 이름을 소문자로 변환합니다.
   * - ``ldap.samaccountname.group``
     - ``false``
     - 그룹 이름(CN)의 권한에 더해 각 그룹의 ``sAMAccountName`` 속성 이름으로도 권한을 부여합니다(Active Directory용). 관리용 계정(``ldap.admin.security.principal``)에는 그룹의 ``sAMAccountName`` 을 읽을 권한이 필요합니다. 디렉터리가 그룹의 항목이나 속성을 반환하지 않으면 해당 이름 없이 확인이 완료되며, 그 이름으로 지정한 거부(deny)는 적용되지 않습니다.
   * - ``ldap.max.username.length``
     - ``-1``
     - 입력한 사용자 이름이 이 값보다 길면 앞에서부터 이 글자 수까지만 남기고 잘라냅니다(이전 Active Directory의 20자 로그온 이름용). 바인드, 사용자 이름, 역할 검색, 권한 이름, 세션 모두 잘라낸 이름을 사용하며, 길이를 이유로 로그인이 거부되지는 않습니다. 음수 값(기본값 ``-1``)은 잘라내지 않습니다.

.. note::
   LDAP 사용자 이름과 비밀번호로 로그인할 때는 입력한 사용자 이름 앞뒤의 공백이 제거됩니다(이름 중간의 공백은 유지됩니다). 잘라내기는 그 후에 수행되며, 잘라낸 이름 끝에 남은 공백도 제거됩니다.

LDAP의 역할 OU와 중첩 그룹
--------------------------

그룹 엔트리가 역할(권한 접두사 ``role.search.role.prefix``, 기본값 ``R``)이 되는지 그룹(``role.search.group.prefix``, 기본값 ``2``)이 되는지는 해당 엔트리의 DN으로 결정됩니다. 15.9 이후의 변경 사항은 :doc:`../install/upgrade` 를 참조하십시오.

15.11은 DN을 해석하여, ``ou`` 구성 요소 중 하나가 정확히 ``Role`` 또는 ``Roles`` 인 경우(대소문자 구분 없음)에만 엔트리를 역할로 취급합니다. 그 밖의 엔트리는 모두 그룹이며, DN을 해석할 수 없는 엔트리도 그룹입니다.

``ldap.group.filter`` 를 설정한 경우(기본값은 비어 있음), |Fess| 는 이 필터로 사용자의 그룹을 포함하는 그룹(중첩 그룹)을 검색합니다. 15.9까지는 사용자 그룹의 DN을 이스케이프하지 않고 이 필터에 넣었습니다. ``CN=Sales\, EMEA,...`` 의 쉼표처럼 이스케이프된 문자가 있는 DN은 일치하지 않아 그러한 그룹의 중첩 그룹이 오류 없이 누락되었고, LDAP 필터에서 특별한 의미를 갖는 문자가 포함된 DN은 필터를 바꿔 버렸습니다. 15.11은 DN을 이스케이프합니다(RFC 4515). 이러한 그룹의 중첩 그룹도 이제 검색되며, 해당 사용자는 그 그룹의 권한도 갖게 됩니다.

예약된 관리자 사용자 이름
-------------------------

``authentication.admin.users`` 에 나열한 이름은 |Fess| 가 자체적으로 예약합니다. SSO에서는 차단 목록으로
동작하여, 일치하는 이름에 대해 ``SpnegoAuthenticator`` 는 자격 증명을 해석하지 않으며 폼 로그인도 그 이름을
LDAP로 보내지 않습니다.

디렉터리는 계정 이름의 대소문자를 구분하지 않습니다. Active Directory는 어떤 표기에도 티켓을 발급하므로,
완전 일치로 비교하면 같은 계정이 표기만 바꾸어 로그인할 수 있습니다. ``authentication.admin.users.ignore.case``
가 비교 방식을 결정합니다.

.. list-table:: 예약된 이름의 비교
   :header-rows: 1
   :widths: 40 15 45

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``authentication.admin.users``
     - ``admin``
     - 예약할 관리자 사용자 이름. 쉼표로 구분합니다.
   * - ``authentication.admin.users.ignore.case``
     - ``auto``
     - 예약된 이름의 비교 방식. ``auto`` 는 ``ldap.provider.url`` 이 설정된 경우에만 대소문자를 무시하고, 설정되지 않았으면 완전 일치로 비교합니다. ``true`` 와 ``false`` 는 명시적으로 고정합니다.

.. note::
   ``ldap.provider.url`` 이 설정된 구성에서 ``auto`` 는 대소문자를 무시합니다. 이때 예약된 이름과 대소문자만 다른 디렉터리 계정은 더 이상 로그인할 수 없으며, 관리 화면에서 디렉터리로 동기화되지도 않습니다. 이전처럼 완전 일치로 비교하려면 ``authentication.admin.users.ignore.case=false`` 를 설정하십시오.

.. _local-username-policy:

로컬 사용자 이름 정책
---------------------

|Fess| 는 로컬 사용자(사용자 관리 화면의 사용자이며 LDAP나 SSO 사용자는 아닙니다)의 이름을 입력된 그대로 비교합니다. ``Alice`` , ``alice`` , ``ＡＬＩＣＥ`` (전각 영문자)는 서로 다른 세 사용자이며 각각 자신의 로그인을 가집니다. ``authentication.local.username.policy`` 는 로컬 사용자를 만들거나 이름을 바꿀 때, 다른 사용자의 이름과 대소문자, 문자 폭, 유니코드 합성 방식만 다른 이름도 거부할지를 정합니다.

.. list-table:: 로컬 사용자 이름 정책
   :header-rows: 1
   :widths: 40 15 45

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``authentication.local.username.policy``
     - ``preserved``
     - ``preserved`` 는 15.9와 같이 이름을 입력된 그대로 비교합니다. ``mapped`` 는 새 이름이나 변경된 이름이 매핑(아래 참조)한 결과로 다른 사용자의 이름과 같아지면 거부합니다. 값은 대소문자를 구분하지 않고 비교합니다. 알 수 없는 값은 ``preserved`` 로 취급되며 경고가 한 번 기록됩니다.

``mapped`` 일 때, 사용자 관리 화면 또는 Admin API( ``/api/admin/user/setting`` 의 ``POST`` 와 ``PUT`` )에서 사용자를 만들거나 이름을 바꾸는 것은 다음 두 경우에 거부됩니다.

- 매핑한 이름이 다른 사용자의 매핑한 이름과 같은 경우. 매핑은 RFC 8265의 ``UsernameCaseMapped`` 와 같습니다. 전각 형태와 반각 형태(반각 가타카나 등), 그리고 전각 공백을 분해 매핑으로 바꾸고, 루트 로케일로 소문자로 만든 뒤, 유니코드 정규화 형식 C로 만듭니다(NFKC가 아닙니다). ``Alice`` , ``alice`` , ``ＡＬＩＣＥ`` 는 매핑하면 같은 이름이 됩니다.
- 이름이 ``authentication.admin.users`` 항목의 다른 표기인 경우(위 참조). ``admin`` 은 항목 그대로이므로 다시 만들 수 있지만, ``Admin`` , ``ADMIN`` , 전각 표기는 거부됩니다.

이미 그 이름으로 저장되어 있는 사용자를 같은 이름 그대로 저장하는 경우는 거부되지 않으므로, 지금 충돌하고 있는 사용자도 편집할 수 있습니다. ``mapped`` 로 |Fess| 를 시작하면, 매핑하면 같아지는 저장된 이름을 최대 20묶음, 공백이나 제어 문자를 포함하는 저장된 이름을 최대 20개 ``fess.log`` 에 하나의 경고로 기록합니다. 아무것도 변경하지 않습니다. 이 사용자들은 계속 로그인할 수 있고 편집할 수 있습니다.

.. note::

   정책은 이름을 받아들일지 여부만 정합니다. 사용자를 입력된 이름 그대로 찾는 로그인, 사용자 ID, 저장되는 이름은 바뀌지 않습니다. 이름으로 만들어지는 권한 문자열(역할 필터, 크롤링 설정의 권한, 문서 안의 ``{user}Alice`` 와 ``{user}alice`` )과 이미 색인된 문서도 바뀌지 않습니다. RFC 8265의 문자 규칙도 적용하지 않으므로 공백, 기호, 제어 문자를 포함하는 이름도 받아들여집니다.

   백업 복원, 첫 시작 때의 초기 ``admin`` 사용자 생성, 사용자 인덱스에 대한 직접 쓰기에서는 이 확인이 이루어지지 않습니다. 두 관리자가 ``Alice`` 와 ``alice`` 를 동시에 만들면 둘 다 성공할 수 있습니다. 매핑한 이름이 저장되지 않기 때문입니다. 로그인과 권한에서 이름을 통일하려면 저장된 사용자, 역할, 색인된 문서를 마이그레이션해야 하므로 이 설정에는 포함되지 않습니다.

속성 매핑
---------

LDAP 속성과 |Fess| 의 사용자 속성 간의 대응은 ``ldap.attr.*`` 프로퍼티로 정의되어 있습니다.
일반적으로 변경이 불필요하지만, 스키마가 다를 경우에 조정할 수 있습니다. 대표적인 예:

::

    ldap.attr.surname=sn
    ldap.attr.givenName=givenName
    ldap.attr.mail=mail
    ldap.attr.displayName=displayName
    ldap.attr.telephoneNumber=telephoneNumber

.. note::

   ``ldap.attr.state`` 는 ``st``, ``ldap.attr.city`` 는 ``l`` 에 매핑되는 등,
   프로퍼티명과 LDAP 속성명이 일치하지 않는 것도 있습니다.
   전체 목록은 ``fess_config.properties`` 의 ``ldap.attr.`` 로 시작하는 행을 참조하십시오.

Active Directory 설정
=====================

Microsoft Active Directory용 설정 예입니다(``system.properties`` 또는 관리 화면).

::

    ldap.provider.url=ldap://ad.example.com:389
    ldap.base.dn=dc=example,dc=com

    # 사용자 인증용 바인드 DN 템플릿(UPN 형식)
    ldap.security.principal=%s@example.com

    # 검색용 서비스 계정
    ldap.admin.security.principal=cn=fess,cn=Users,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # 계정 필터
    ldap.account.filter=sAMAccountName=%s

    # memberOf 속성 사용
    ldap.memberof.attribute=memberOf

    # 그룹 필터
    ldap.group.filter=(member=%s)

중첩 그룹(네스트 그룹)을 해석하는 경우에는 Active Directory 고유의
``LDAP_MATCHING_RULE_IN_CHAIN`` 을 사용할 수 있습니다.

::

    ldap.group.filter=(member:1.2.840.113556.1.4.1941:=%s)

OpenLDAP 설정
=============

OpenLDAP용 설정 예입니다.

::

    ldap.provider.url=ldap://openldap.example.com:389
    ldap.base.dn=dc=example,dc=com

    # 사용자 인증용 바인드 DN 템플릿
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # 검색용 서비스 계정
    ldap.admin.security.principal=cn=admin,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # 계정 필터
    ldap.account.filter=uid=%s

    # 그룹 필터(posixGroup의 경우)
    ldap.group.filter=(memberUid=%s)

.. note::

   표준 OpenLDAP는 ``memberOf`` 속성을 가지지 않으므로,
   ``ldap.group.filter`` 를 사용하여 그룹을 해석합니다.
   ``memberof`` 오버레이를 활성화한 경우에는 ``ldap.memberof.attribute`` 도 이용할 수 있습니다.

보안 설정
=========

LDAPS(SSL/TLS)
--------------

암호화된 연결 사용:

::

    # LDAPS 사용
    ldap.provider.url=ldaps://ldap.example.com:636

자체 서명 인증서인 경우, Java truststore에 인증서를 가져옵니다.

::

    keytool -import -alias ldap-server -keystore $JAVA_HOME/lib/security/cacerts \
            -file ldap-server.crt

비밀번호 보호
-------------

``ldap.admin.security.credentials`` 는 ``system.properties`` 에 저장됩니다.
관리 화면에서 설정한 인증 정보는 내부적으로 암호화되어 저장됩니다.
파일의 접근 권한을 적절히 제한하십시오.

LDAP 관리 기능( ``ldap.admin.enabled`` )으로 사용자를 생성·갱신하거나 비밀번호를 변경할 때, |Fess| 는 비밀번호를 해시하지 않고 ``userPassword`` 속성에 기록합니다. 비밀번호 해시와 비밀번호 정책은 디렉터리 서버에서 설정하십시오. 예를 들어 OpenLDAP ppolicy 오버레이의 ``ppolicy_hash_cleartext`` 지시자를 지정하면, 추가 및 변경 요청에 포함된 평문 비밀번호가 해시된 후 저장됩니다. 연결을 보호하려면 ``ldaps://`` 를 사용하십시오(위의 "LDAPS(SSL/TLS)" 참조).

페일오버
========

여러 LDAP 서버로 페일오버하는 경우, ``ldap.provider.url`` 에
공백으로 구분하여 여러 URL을 지정합니다.

::

    ldap.provider.url=ldap://ldap1.example.com:389 ldap://ldap2.example.com:389

문제 해결
=========

연결 오류
---------

**증상**: LDAP 연결에 실패함

**확인 사항**:

1. LDAP 서버가 실행 중인지
2. 방화벽에서 포트가 열려 있는지(389 또는 636)
3. ``ldap.provider.url`` 이 올바른지(``ldap://`` 또는 ``ldaps://``)
4. ``ldap.admin.security.principal`` 과 비밀번호가 올바른지

인증 오류
---------

**증상**: 사용자 인증에 실패함

**확인 사항**:

1. ``ldap.security.principal`` 의 템플릿이 올바른지(``%s`` 가 포함되어 있는지)
2. 사용자가 지정한 베이스 DN 내에 존재하는지
3. ``ldap.account.filter`` 가 올바른지

그룹/역할을 가져올 수 없음
---------------------------

**증상**: 사용자의 그룹이나 역할을 가져올 수 없음

**확인 사항**:

1. ``ldap.group.filter`` 가 올바른지
2. ``ldap.memberof.attribute`` 가 올바른지(Active Directory의 경우)
3. 그룹이 검색 베이스 DN 내에 존재하는지
4. ``ldap.role.search.*.enabled`` 가 활성화되어 있는지

관리 화면에서 사용자 관리를 할 수 없음
--------------------------------------

**증상**: 관리 화면에서 LDAP 사용자를 생성·편집·삭제할 수 없음

**확인 사항**:

1. ``ldap.admin.enabled`` 가 ``true`` 로 설정되어 있는지
2. ``ldap.admin.user.base.dn`` 등의 관리용 베이스 DN이 올바른지
3. ``ldap.admin.security.principal`` 의 서비스 계정에 쓰기 권한이 있는지

디버그 설정
-----------

상세 로그를 출력하려면, ``app/WEB-INF/classes/log4j2.xml`` 에 로거를 추가합니다.

::

    <Logger name="org.codelibs.fess.ldap" level="DEBUG"/>

참고 정보
=========

- :doc:`security-role` - 역할 기반 접근 제어
- :doc:`sso-spnego` - SPNEGO(Kerberos) 인증
- :doc:`../admin/user-guide` - 사용자 관리 가이드
