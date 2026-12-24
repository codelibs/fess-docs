=====================================
OpenID Connect를 통한 SSO 설정
=====================================

개요
====

|Fess| 는 OpenID Connect(OIDC)를 이용한 싱글 사인온(SSO) 인증을 지원합니다.
OpenID Connect는 OAuth 2.0을 기반으로 한 인증 프로토콜로, ID Token(JWT)을 사용하여 사용자 인증을 수행합니다.
OpenID Connect 인증을 사용하면 OIDC 프로바이더(OP)에서 인증된 사용자 정보를 |Fess| 에 연동할 수 있습니다.

.. note::
   OpenID Connect 인증 지원은 ``fess-sso-oidc`` 플러그인에서 제공됩니다. 배포물에 포함되어
   있지 않으므로 관리 화면의 "시스템 > 플러그인" 페이지 또는
   ``bin/fess-setup install plugin fess-sso-oidc`` 로 설치하십시오. 플러그인 이름은
   ``fess-sso-oidc`` 이지만 ``sso.type`` 의 값은 그대로 ``oic`` 입니다.
   설치하기 전에는 ``sso.type=oic`` 설정만으로는 ``/sso/`` 요청이 로그인 페이지로
   리다이렉트될 뿐입니다.

OpenID Connect 인증 동작 방식
------------------------------

OpenID Connect 인증에서는 |Fess| 가 Relying Party(RP)로 동작하며, 외부 OpenID 프로바이더(OP)와 연계하여 인증을 수행합니다.

1. 사용자가 |Fess| 의 SSO 엔드포인트(``/sso/``)에 접근
2. |Fess| 가 OP의 인가 엔드포인트로 리다이렉트
3. 사용자가 OP에서 인증 수행
4. OP가 인가 코드를 |Fess| 에 리다이렉트
5. |Fess| 가 인가 코드를 사용하여 토큰 엔드포인트에서 ID Token 획득
6. |Fess| 가 ID Token(JWT)의 클레임을 검증한 뒤 사용자 정보를 가져오고 사용자를 로그인

.. note::
   |Fess| 는 인가 코드 플로우(Authorization Code Flow)를 사용합니다. ID Token은 브라우저를 경유하지 않고, |Fess| 와 OP 간의 백채널(서버 간 통신)을 통해 토큰 엔드포인트에서 직접 가져옵니다.
   |Fess| 는 ID Token을 디코딩하여 클레임(``email`` 이나 ``groups`` 등)을 추출하고 사용자 정보를 구성하지만, JWT 서명의 암호적 검증은 수행하지 않습니다. 토큰은 토큰 엔드포인트에서 TLS를 통해 직접 수신하므로 OpenID Connect Core는 이를 허용하며, 따라서 토큰 엔드포인트 URL(``oic.token.server.url``)은 HTTPS여야 합니다. ``http`` 는 ``localhost``, ``127.x.x.x``, ``::1`` 에서만 허용됩니다.
   |Fess| 는 클레임을 다음과 같이 검증합니다. ``aud`` 에 ``oic.client.id`` 가 포함되어 있어야 하고(``azp`` 가 있으면 ``oic.client.id`` 와 일치해야 합니다), ``exp`` 가 존재하며 만료되지 않았어야 합니다(최대 300초의 시각 차이는 허용합니다). ``oic.issuer`` 를 설정한 경우에는 ``iss`` 가 이 값과 일치해야 합니다. ``oic.issuer`` 를 설정하지 않으면 ``iss`` 는 검증하지 않으며, 시작 후 첫 로그인 시 경고를 로그에 출력합니다. ``nonce`` 는 인가 요청마다 전송하며, ID Token의 ``nonce`` 클레임이 전송한 값과 일치해야 합니다. 클레임이 없거나 값이 다르면 로그인을 거부합니다. ``nonce`` 를 반환하지 않는 OP는 사용할 수 없으며, 이 검증을 끄는 설정은 없습니다. PKCE(S256)는 기본적으로 사용합니다. 인가 요청에 ``code_challenge`` 를 포함하고, 토큰 요청에서 ``code_verifier`` 를 전송합니다. PKCE를 거부하는 OP에 대해서만 ``system.properties`` 에 ``oic.pkce=false`` 를 설정하십시오(관리 화면에는 이 항목이 없습니다. 로그인할 때마다 읽어 들이므로 재시작은 필요하지 않습니다). ``iat`` 와 ``nbf`` 는 검증하지 않습니다.

역할 기반 검색과의 연동에 대해서는 :doc:`security-role` 을 참조하십시오.

.. note::
   |Fess| 의 로그인 세션은 OP가 발급한 토큰이 만료되어도 종료되지 않습니다. |Fess| 는 ID Token의 ``exp`` 를 사용자가 로그인할 때만 확인하며, 토큰의 유효 기간은 세션에 사용하지 않습니다. ``oic.jwks.uri`` 를 설정하지 않은 경우 로그인은 사용자가 로그아웃하거나 세션 타임아웃에 도달할 때까지 유지됩니다. OP에서 로그아웃할 때 |Fess| 의 세션도 종료하려면 `백채널 로그아웃`_ 을 설정하십시오. SAML은 다르며, IdP 세션과 함께 종료됩니다(:doc:`sso-saml` 참조).

.. note::
   여러 노드를 실행하는 경우에는 노드 간에 HTTP 세션을 공유하는 환경 변수 ``FESS_SESSION_STORE=opensearch`` 를 설정하면, 한 노드에서 시작한 로그인을 다른 노드에서 완료할 수 있습니다. 활성화하기 전에 모든 노드의 플러그인을 15.11로 업데이트하십시오. 15.9.0 플러그인은 로그인 상태를 공유하지 않으며, 다른 노드로 돌아온 사용자는 로그인하지 않은 상태로 남습니다. 세션을 공유하는지 여부와 관계없이 로드 밸런서에 스티키 세션을 설정하십시오.

   ``FESS_SESSION_STORE=opensearch`` 를 설정한 경우 SSO 플러그인(``fess-sso-saml``, ``fess-sso-oidc``, ``fess-sso-entraid``)을 추가하거나 제거하면 저장된 세션의 형식 버전이 바뀝니다. 그러면 저장된 모든 세션이 무효가 되어 모든 사용자가 다시 로그인해야 합니다. 이 플러그인은 모든 노드에서 동일하게 추가하거나 제거하십시오. 이 플러그인의 조합이 다른 노드와 다른 노드는 다른 노드가 저장한 세션을 읽을 수 없고, 다른 노드도 그 노드의 세션을 읽을 수 없습니다. 스토리지, 스크립트, SPNEGO 등 다른 플러그인은 형식을 바꾸지 않습니다.

전제 조건
=========

OpenID Connect 인증을 설정하기 전에 다음 전제 조건을 확인하십시오.

- |Fess| 15.11 이상이 설치되어 있을 것
- OpenID Connect를 지원하는 프로바이더(OP)를 사용할 수 있을 것
- |Fess| 가 HTTPS로 접근 가능할 것(운영 환경에서는 필수)
- OP 측에서 |Fess| 를 클라이언트(RP)로 등록할 수 있는 권한이 있을 것

지원 프로바이더 예:

- Microsoft Entra ID(Azure AD)
- Google Workspace / Google Cloud Identity
- Okta
- Keycloak
- Auth0
- 기타 OpenID Connect 지원 프로바이더

기본 설정
=========

SSO 기능 활성화
---------------

OpenID Connect 인증을 활성화하려면 ``app/WEB-INF/conf/system.properties`` 에 다음 설정을 추가합니다.

::

    sso.type=oic

.. note::
   ``sso.type`` 및 이후에 설명하는 ``oic.*`` 의 각 설정(``oic.issuer``, ``oic.jwks.uri``, ``oic.email.verified.required`` 제외)은 관리 화면의 "시스템 > 일반" 페이지에서도 설정·변경할 수 있습니다.
   관리 화면에서 변경한 설정은 ``system.properties`` 에 저장되며, 재시작 후에도 유지됩니다.
   ``oic.issuer``, ``oic.jwks.uri``, ``oic.email.verified.required`` 는 관리 화면에 항목이 없습니다. ``system.properties`` 에 기술하거나 아래에 설명하는 방법으로 지정하십시오.

.. note::
   ``system.properties`` 에 없는 ``oic.*`` 키는 ``-Dfess.system.<key>`` 옵션과 환경 변수 ``FESS_SYSTEM_<KEY>``
   에서도 읽습니다( ``oic.client.secret`` 은 ``FESS_SYSTEM_OIC_CLIENT_SECRET`` ). ``system.properties`` 에 저장된 값이
   가장 우선하고, 그다음이 값이 있는 옵션, 그다음이 환경 변수입니다. 클라이언트 시크릿은 환경 변수로 지정하십시오.
   옵션은 프로세스 목록에 표시됩니다. 자세한 내용은 :ref:`config-env-override` 를 참조하십시오.

프로바이더 설정
---------------

OP에서 얻은 정보를 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``oic.auth.server.url``
     - 인가 엔드포인트 URL
     - ``https://accounts.google.com/o/oauth2/auth``
   * - ``oic.token.server.url``
     - 토큰 엔드포인트 URL
     - ``https://accounts.google.com/o/oauth2/token``
   * - ``oic.issuer``
     - 발행자(issuer)의 식별자(선택 사항). 설정하면 ID Token의 ``iss`` 클레임이 이 값과 정확히 일치해야 합니다(끝의 슬래시도 구별됩니다)
     - (빈 문자열: ``iss`` 는 검증하지 않음)
   * - ``oic.jwks.uri``
     - OP의 ``jwks_uri`` (선택 사항). 설정하면 백채널 로그아웃이 활성화됩니다( `백채널 로그아웃`_ 참조)
     - (빈 문자열: 백채널 로그아웃을 사용하지 않음)

.. note::
   이 URL들과 발행자는 OP의 Discovery 엔드포인트(``/.well-known/openid-configuration``)에서 확인할 수 있으며, 발행자는 그 안의 ``issuer`` 값입니다.
   토큰 엔드포인트 URL(``oic.token.server.url``)은 HTTPS여야 합니다. ``http`` 는 호스트가 ``localhost`` (대소문자 구분 없음), ``127.x.x.x`` 형식의 IPv4 주소, ``::1`` 중 하나인 경우에만 허용됩니다. 호스트는 적힌 그대로 문자열로 비교하며 이름 해석은 하지 않습니다. 따라서 Docker Compose의 서비스 이름(``http://keycloak:8080/...`` 등)이나 사내 호스트 이름은 같은 머신을 가리키더라도 ``http`` 로는 거부됩니다.

   이 확인은 토큰 엔드포인트에만 적용되며 인가 엔드포인트(``oic.auth.server.url``)에는 적용되지 않습니다. 확인은 로그인 시에 수행되며 시작 시에는 수행되지 않습니다. ``oic.issuer`` 를 설정해도 이 규칙은 완화되지 않으며, ``iss`` 클레임 검증이 활성화될 뿐입니다.

클라이언트 설정
---------------

OP 측에서 등록한 클라이언트 정보를 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``oic.client.id``
     - 클라이언트 ID
     - (빈 문자열)
   * - ``oic.client.secret``
     - 클라이언트 시크릿
     - (빈 문자열)
   * - ``oic.scope``
     - 요청할 스코프
     - (빈 문자열)

.. note::
   스코프에는 최소한 ``openid`` 를 포함해야 합니다.
   사용자의 이메일 주소를 가져오는 경우 ``openid email`` 을 지정합니다.

리다이렉트 URL 설정
-------------------

인증 후 콜백 URL을 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``oic.redirect.url``
     - 리다이렉트 URL(콜백 URL)
     - ``{oic.base.url}/sso/``
   * - ``oic.base.url``
     - |Fess| 의 베이스 URL
     - ``http://localhost:8080``

.. note::
   ``oic.redirect.url`` 을 생략한 경우 ``oic.base.url`` 에서 자동으로 구성됩니다.
   운영 환경에서는 ``oic.base.url`` 에 HTTPS URL을 설정하십시오.

.. warning::
   생략이란 키 자체가 존재하지 않는 것을 말합니다. 관리 화면의 "시스템 > 일반" 페이지에서 ``oic.redirect.url`` 을 비워 둔 채 저장하면 키가 삭제되므로 ``{oic.base.url}/sso/`` 가 사용됩니다.
   반면 ``system.properties`` 에 ``oic.redirect.url=`` (값만 비어 있음)이라고 직접 적은 경우에는 생략이 아니라 빈 값으로 취급되어, 인가 요청에 값이 없는 ``redirect_uri`` 가 붙습니다.
   이는 OP에 등록한 리다이렉트 URI와 일치하지 않으므로 OP가 거부하여 로그인할 수 없습니다.
   값을 지정하거나 해당 줄을 삭제하십시오.
   환경 변수를 설정하지 않은 상태에서 값이 빈 ``-Dfess.system.oic.redirect.url=`` 옵션을 지정한 경우도 마찬가지입니다.

사용자 속성 설정
----------------

OIDC로 인증된 사용자에게 할당할 기본 그룹·역할을 설정합니다.
사용자 ID·그룹·역할은 각각 다음과 같이 결정됩니다.

- **사용자 ID**: ID Token(JWT)의 ``email`` 클레임에서 가져옵니다. 이 때문에 스코프에는 실질적으로 ``email`` 을 포함해야 합니다(``email`` 클레임을 가져올 수 없는 경우 로그인이 올바르게 이루어지지 않습니다).
- **그룹**: ID Token의 ``groups`` 클레임에서 가져옵니다. ``groups`` 클레임이 존재하지 않는 경우 ``oic.default.groups`` 의 값이 사용됩니다. ``groups`` 클레임이 빈 배열로 전달된 경우에는 존재하는 것으로 간주되므로 ``oic.default.groups`` 가 사용되지 않으며, 그룹이 없는 것으로 처리됩니다.
- **역할**: 항상 ``oic.default.roles`` 의 값이 사용됩니다(ID Token의 클레임에서 역할을 가져오는 구조는 없습니다).

.. note::
   |Fess| 는 ``groups`` 클레임의 값을 그대로 사용하며, 디렉터리 조회나 중첩 그룹(상위 그룹)의
   확장은 수행하지 않습니다. 상위 그룹이 포함되는지 여부는 OP 측의 클레임 설정에 따라서만
   결정됩니다. Microsoft Graph API로 상위 그룹을 해결하는 :doc:`sso-entraid` 의 동작과는 다릅니다.
   클레임의 값은 그대로 검색 권한이 됩니다. OP 측에서 그룹의 전체 경로를 출력하도록 설정한 경우
   ``/상위그룹/하위그룹`` 과 같은 값이 그대로 권한 이름이 되며, 그룹 이름만 부여한 문서와는 일치하지 않습니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``oic.default.groups``
     - 기본 그룹(쉼표로 구분)
     - (빈 문자열)
   * - ``oic.default.roles``
     - 기본 역할(쉼표로 구분)
     - (빈 문자열)
   * - ``oic.email.verified.required``
     - ``true`` 로 설정하면 ID Token의 ``email_verified`` 클레임이 true가 아닌 로그인을 거부합니다. 로그인할 때마다 읽으므로 재시작할 필요가 없습니다
     - ``false``

.. note::
   |Fess| 는 기본적으로 ``email`` 클레임의 주소가 OP에서 확인되었는지 검사하지 않습니다.
   OP 측에서 사용자가 자신의 주소를 등록하거나 변경할 수 있는 경우 ``oic.email.verified.required=true`` 를 설정하십시오.
   설정하면 ``email_verified`` 클레임이 false이거나 없는 로그인은 거부됩니다. 대상 사용자에 대해 OP가 이 클레임을 true로 보내는지 먼저 확인하십시오.
   예를 들어 Keycloak은 관리자가 "Email verified"를 켜지 않고 만든 사용자에 대해 ``false`` 를 보냅니다.

.. note::
   역할 기반 검색을 사용하는 경우 사용자에게 적절한 그룹 또는 역할을 할당해야 합니다.
   자세한 내용은 :doc:`security-role` 을 참조하십시오.

OP 측 설정
==========

OP 측에서 |Fess| 를 클라이언트(RP)로 등록할 때 다음 정보를 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 설정 항목
     - 설정값
   * - 애플리케이션 종류
     - 웹 애플리케이션
   * - 리다이렉트 URI / 콜백 URL
     - ``https://<Fess 호스트>/sso/``
   * - 허용 스코프
     - ``openid`` 및 필요한 스코프(``email``, ``profile`` 등)

OP에서 얻는 정보
----------------

OP의 설정 화면 또는 Discovery 엔드포인트에서 다음 정보를 확인하여 |Fess| 의 설정에 사용합니다.

- **인가 엔드포인트(Authorization Endpoint)**: 사용자 인증을 시작하는 URL
- **토큰 엔드포인트(Token Endpoint)**: 토큰을 가져오는 URL
- **발행자(Issuer)**: 선택 사항. Discovery 문서의 ``issuer`` 값이며 ``oic.issuer`` 에 사용합니다
- **클라이언트 ID**: OP에서 발급된 클라이언트 식별자
- **클라이언트 시크릿**: 클라이언트 인증에 사용하는 비밀 키

.. note::
   많은 OP에서 Discovery 엔드포인트(``https://<OP>/.well-known/openid-configuration``)를 통해
   인가 엔드포인트와 토큰 엔드포인트 URL을 확인할 수 있습니다.

백채널 로그아웃
===============

`OpenID Connect Back-Channel Logout 1.0 <https://openid.net/specs/openid-connect-backchannel-1_0.html>`__ 을 사용하면 OP에서 로그인이 종료되었을 때 OP가 서버 간 통신으로 |Fess| 에 알리고, |Fess| 는 해당 로그인의 세션을 종료합니다.
이 기능을 사용하지 않으면 |Fess| 의 세션은 OP에서 로그아웃한 후에도 유지됩니다.

활성화
------

``app/WEB-INF/conf/system.properties`` 에 OP의 ``jwks_uri`` 를 설정합니다. 설정하면 백채널 로그아웃이 활성화되며, 그 밖에 전환할 설정은 없습니다.

::

    oic.jwks.uri=https://op.example.com/jwks

- ``oic.jwks.uri`` 는 관리 화면에 항목이 없습니다.
- 로그아웃 토큰 검증에 사용하므로 ``oic.issuer`` 와 ``oic.client.id`` 도 설정해야 합니다. 둘 중 하나라도 비어 있으면 모든 로그아웃 요청이 거부됩니다.
- ``oic.jwks.uri`` 는 HTTPS여야 합니다. 토큰 엔드포인트와 마찬가지로 ``http`` 는 호스트가 ``localhost``, ``127.x.x.x``, ``::1`` 인 경우에만 허용됩니다. 이 확인은 로그아웃 요청을 받아 키를 가져올 때 수행되며, 조건을 충족하지 않으면 요청이 거부됩니다.
- ``jwks_uri`` 와 ``issuer`` 는 OP의 Discovery 엔드포인트(``/.well-known/openid-configuration``)에서 확인할 수 있습니다. OP가 이 기능을 지원하는지는 같은 문서의 ``backchannel_logout_supported`` 로 확인할 수 있습니다.

OP에 등록
---------

- OP의 클라이언트 설정에서 ``https://<Fess 호스트>/sso/logout`` 을 백채널 로그아웃 URL로 등록합니다.
- OP에 설정이 있는 경우(``backchannel_logout_session_required``)에는 로그아웃 토큰에 세션 ID(``sid``)를 포함하도록 하십시오. ``sid`` 가 있으면 사용자의 모든 세션이 아니라 해당하는 하나의 세션만 종료됩니다. 로그인 시 발급된 ID Token에도 같은 ``sid`` 가 포함되어 있어야 합니다.

동작
----

- OP는 ``/sso/logout`` 에 ``logout_token`` 파라미터를 POST합니다. |Fess| 는 로그아웃을 기록한 경우 ``200`` 을, 그렇지 않은 경우 ``400`` 을 반환하며, 두 응답 모두 ``Cache-Control: no-store`` 가 붙습니다.
- 로그아웃 토큰은 서명(``jwks_uri`` 문서의 키에 의한 RS256, RS384, RS512, ES256, ES384, ES512), ``iss`` (``oic.issuer``), ``aud`` (``oic.client.id``), ``iat`` 와 ``exp`` (ID Token과 같이 최대 300초의 시각 차이를 허용하며, 1시간보다 전에 발급된 토큰은 거부합니다), ``jti``, ``events``, ``nonce`` 가 없음, ``sid`` 또는 ``sub`` 가 있음을 검증합니다. 검증에 실패한 토큰과 이미 받아들인 토큰(같은 ``jti``)은 ``400`` 으로 거부되며 세션은 종료되지 않습니다. ``oic.jwks.uri`` 를 설정하지 않은 경우에도 모든 로그아웃 요청이 ``400`` 으로 거부됩니다.
- ``sid`` 를 포함한 토큰에서는 그 ``sid`` 를 가진 로그인의 세션만 종료됩니다. ``sub`` 만 포함한 토큰에서는 해당 사용자의 세션 중 |Fess| 가 요청을 받기 전에 시작된 세션이 모두 종료됩니다. ID Token에 ``sid`` 가 없었던 로그인은 ``sid`` 를 포함한 토큰으로는 종료되지 않습니다.
- 세션은 다음에 그 세션으로 요청이 있을 때 종료되며, 그 요청은 로그인하지 않은 상태로 처리됩니다. OP에는 로그아웃이 전송되지 않고 |Fess| 의 세션만 종료됩니다. 감사 로그에는 ``reason`` 이 ``idp_session_ended`` 인 ``SESSION_END`` 가 기록됩니다(:doc:`../install/security` 참조).
- 로그아웃은 검색 엔진의 코디네이터 인덱스(``fess_config.coordinator``)에 기록되고 모든 노드가 이를 참조합니다. 따라서 여러 노드를 운영하는 경우에도 ``FESS_SESSION_STORE=opensearch`` 로 HTTP 세션을 공유하는지 여부와 관계없이 동작합니다. 요청을 받은 노드에서는 다음 요청 시 바로 세션이 종료됩니다. 다른 노드는 최대 30초마다 기록을 확인하므로, 요청 후 최대 30초 동안 세션이 유지될 수 있습니다.
- 코디네이터 인덱스를 읽을 수 없으면 세션은 종료되지 않습니다(경고를 한 번 로그에 출력합니다). ``sub`` 만 포함한 토큰에서는 로그인 시각과 다른 노드가 요청을 받은 시각을 비교할 수 있으므로 노드의 시계를 동기화하십시오.
- 거부한 요청은 종류별로 첫 번째 요청을 경고로 로그에 출력하고, 이후 요청은 DEBUG 레벨로 출력합니다. 토큰, ``sid``, ``sub`` 는 로그에 출력하지 않습니다.
- 암호화된 로그아웃 토큰(JWE)과 프런트 채널 로그아웃은 지원하지 않습니다.

설정 예
=======

최소 구성(검증 환경용)
------------------------

다음은 검증 환경에서 동작을 확인하기 위한 최소한의 설정 예입니다.

::

    # SSO 활성화
    sso.type=oic

    # 프로바이더 설정(OP에서 얻은 값을 설정)
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # 클라이언트 설정
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email

    # 리다이렉트 URL(검증 환경)
    oic.redirect.url=http://localhost:8080/sso/

권장 구성(운영 환경용)
------------------------

다음은 운영 환경에서 사용할 때의 권장 설정 예입니다.

::

    # SSO 활성화
    sso.type=oic

    # 프로바이더 설정
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # 발행자(Discovery 문서의 "issuer" 값)
    oic.issuer=https://op.example.com

    # 클라이언트 설정
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email profile

    # 베이스 URL(운영 환경에서는 HTTPS 사용)
    oic.base.url=https://fess.example.com

문제 해결
==========

자주 발생하는 문제와 해결 방법
------------------------------

인증 후 |Fess| 로 돌아올 수 없음
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- OP 측의 리다이렉트 URI가 올바르게 설정되어 있는지 확인하십시오
- ``oic.redirect.url`` 또는 ``oic.base.url`` 의 값이 OP 측 설정과 일치하는지 확인하십시오
- 프로토콜(HTTP/HTTPS)이 일치하는지 확인하십시오

인증 오류가 발생함
~~~~~~~~~~~~~~~~~~

- 클라이언트 ID와 클라이언트 시크릿이 올바르게 설정되어 있는지 확인하십시오
- 스코프에 ``openid`` 가 포함되어 있는지 확인하십시오
- 인가 엔드포인트 URL과 토큰 엔드포인트 URL이 올바른지 확인하십시오
- 로그인에 실패하면 ``fess.log`` 에 ``Failed to process the OpenID Connect callback:`` 로 시작하는 경고가 이유와 함께 출력됩니다
- ``The ID token was not issued for this client``: ID Token의 ``aud`` 가 ``oic.client.id`` 가 아닙니다. 클라이언트 ID를 확인하십시오
- ``The ID token has expired``: |Fess| 호스트와 OP의 시계가 300초를 넘게 어긋나 있습니다. 시각을 동기화(NTP)하십시오
- ``The ID token was not issued by the configured issuer``: ``oic.issuer`` 가 메시지에 표시된 ``iss`` 와 다릅니다. Discovery 문서의 ``issuer`` 값을 정확히 복사하십시오
- ``oic.token.server.url must be https``: HTTPS 토큰 엔드포인트 URL을 사용하십시오(``http`` 는 ``localhost``, ``127.x.x.x``, ``::1`` 에서만 사용할 수 있으며, Docker Compose의 서비스 이름이나 사내 호스트 이름에 대한 ``http`` 도 거부됩니다)
- ``The email_verified claim of the ID token is absent or not true``: ``oic.email.verified.required`` 가 ``true`` 이지만 OP가 ``email_verified`` 를 true로 보내지 않았습니다. OP 측에서 사용자의 주소를 확인된 상태로 만들거나, OP가 이 클레임을 보내는지 확인하십시오

사용자 정보를 가져올 수 없음
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- 스코프에 필요한 권한(``email``, ``profile`` 등)이 포함되어 있는지 확인하십시오
- OP 측에서 클라이언트에 필요한 스코프가 허용되어 있는지 확인하십시오
- Microsoft Entra ID에서는 소스 속성을 변경하지 않는 한 ``groups`` 클레임의 값이 그룹의 ``ObjectId`` (GUID)이므로
  그룹 이름과 일치하지 않습니다
- 사용자가 200개를 초과하는 그룹에 소속된 경우 Microsoft Entra ID는 ``groups`` 클레임 자체를 보내지 않으며
  (중첩 그룹도 이 상한에 포함됩니다), 이때 |Fess| 는 ``oic.default.groups`` 로 폴백합니다

디버그 설정
-----------

문제를 조사할 때 |Fess| 의 로그 레벨을 조정하면 OpenID Connect 관련 상세 로그를 출력할 수 있습니다.

``app/WEB-INF/classes/log4j2.xml`` 에서 다음 로거를 추가하여 로그 레벨을 변경할 수 있습니다.

::

    <Logger name="org.codelibs.fess.sso.oic" level="DEBUG"/>

.. warning::
   이 로거를 DEBUG로 설정하면 ID Token의 클레임(``email`` 이나 ``groups`` 등)이 로그 파일에 출력됩니다.
   조사가 끝나면 로그 레벨을 원래대로 되돌리고, 출력된 로그를 다룰 때 주의하십시오.

참고 정보
=========

- :doc:`security-role` - 역할 기반 검색 설정에 대하여
- :doc:`sso-saml` - SAML 인증을 통한 SSO 설정에 대하여
- :doc:`sso-entraid` - Microsoft Entra ID 전용 SSO 설정에 대하여(Entra ID를 사용하는 경우, 범용 OpenID Connect 설정 대신 전용 설정을 사용할 수도 있습니다)
