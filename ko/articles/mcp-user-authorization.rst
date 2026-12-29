==================================================
MCP의 사용자 인증 설정하기(fess_oauth 모드)
==================================================

들어가며
========

``fess-webapp-mcp`` 플러그인의 ``fess_oauth`` 모드에서는 |Fess|\ 가 OAuth 2.1의 인가 서버로 동작합니다.
MCP 클라이언트의 사용자는 |Fess|\ 에 로그인하여 접속을 승인하고, 클라이언트는 그 사용자의 권한으로 검색합니다.

이 글에서는 ``fess_oauth`` 모드의 요구 사항, 설정 항목, 공개하는 경로, 승인 관리 방법을 설명합니다.
플러그인 설치 방법과 ``/mcp``\ 가 제공하는 도구는 :doc:`guide-20`\ 을 참조하십시오.

인증 모드 선택하기
==================

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - 검색에 사용하는 권한
     - 용도
   * - ``none`` (기본값)
     - 게스트
     - 인증 없음. 로컬 환경에서의 동작 확인
   * - ``fess_token``
     - 액세스 토큰에 설정한 것
     - 배치 작업이나 사용자를 구분하지 않는 에이전트
   * - ``oauth``
     - 외부 인가 서버가 발급한 JWT로부터 결정되는 것
     - 기존 인가 서버를 사용하는 환경
   * - ``fess_oauth``
     - 로그인한 사용자의 것
     - 사용자별로 검색 범위를 나누는 환경. 외부 인가 서버는 필요 없음

요구 사항
=========

- |Fess| 15.10과 ``fess-webapp-mcp`` 15.10.1 이상
- 사용자 계정(|Fess|\ 의 사용자, LDAP 또는 설정을 마친 SSO)
- ``https``\ 의 공개 URL. ``http``\ 를 사용할 수 있는 것은 ``localhost``, ``127.0.0.1``, ``[::1]``\ 뿐입니다

.. warning::

   ``fess-webapp-mcp`` 15.10.0은 ``fess_oauth``\ 를 지원하지 않습니다.
   15.10.0인 상태에서 ``mcp.auth.mode=fess_oauth``\ 를 설정하면 ``/mcp``\ 는 인증 없이 동작합니다.
   여러 노드로 구성한 경우에는 모든 노드의 플러그인을 업데이트한 다음 설정하십시오.

활성화하기
==========

``system.properties``\ 에 다음 2줄을 추가합니다.
파일 위치는 ZIP 버전이 ``app/WEB-INF/conf/system.properties``, RPM/DEB 버전이 ``/etc/fess/system.properties``\ 입니다.

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

``mcp.oauth.server.issuer``\ 에는 사용자가 접속하는 |Fess|\ 의 URL을 지정합니다.
컨텍스트 경로가 있는 경우에는 그것도 포함합니다.
변경 사항은 몇 초 안에 반영되며, 재시작은 필요 없습니다.

Docker 버전에서는 ``compose.yaml``\ 의 ``fess01``\ 에 환경 변수로 지정하고, 컨테이너를 다시 만듭니다.

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

설정 확인하기
-------------

인가 서버의 메타데이터를 가져옵니다.
HTTP 200이 반환되고, ``issuer``\ 가 설정한 URL과 일치하는지 확인합니다.

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

다음으로 인증 정보를 붙이지 않고 ``/mcp``\ 를 호출합니다.
HTTP 401이 반환되면 인증이 적용된 것입니다.

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

웹 서비스에서의 접속 허용하기
=============================

기본 설정에서 등록할 수 있는 것은 인가 결과를 사용자의 컴퓨터에서 받는 클라이언트(Claude Code 등)뿐입니다.
claude.ai 같은 웹 서비스를 사용하는 경우에는 그 서비스의 리디렉션 URI를 등록합니다.

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 서비스
     - 리디렉션 URI
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT(Experimental)
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

여러 URI는 쉼표로 구분합니다.
``https``\ 의 URL을 완전한 형태로 지정합니다. 와일드카드는 사용할 수 없습니다.

.. warning::

   허용한 서비스에는 사용자의 검색 결과와 문서 본문이 전송됩니다.
   전송해도 되는 문서의 범위를 정한 다음 등록하십시오.

클라이언트에 등록하기
=====================

어느 클라이언트에도 ``https://fess.example.com/mcp``\ 를 등록합니다.
클라이언트는 동적 클라이언트 등록(RFC 7591)으로 자동 등록되므로, 클라이언트 ID와 시크릿을 발급할 필요가 없습니다.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 클라이언트
     - 등록 방법
   * - Claude Code
     - ``claude mcp add --transport http fess https://fess.example.com/mcp``\ 를 실행하고, ``/mcp``\ 에서 인증합니다
   * - Claude(claude.ai)
     - 커스텀 커넥터로 추가합니다. 로그인 방법은 OAuth, OAuth 클라이언트는 자동 등록(DCR)입니다. Team 플랜과 Enterprise 플랜에서는 조직의 소유자가 추가합니다
   * - ChatGPT(Experimental)
     - OAuth를 사용하는 커스텀 MCP 서버로 추가합니다. Business, Enterprise, Edu 워크스페이스가 대상입니다

.. warning::

   사용자에게 본인이 시작한 연결만 승인하도록 안내하십시오.
   다른 사람이 보낸 링크를 승인하면 그 사람이 사용자의 권한으로 검색할 수 있게 될 수 있습니다.
   승인 화면에도 이 주의 사항이 표시됩니다.

리버스 프록시 구성하기
======================

|Fess| 설정
-----------

리버스 프록시 뒤에서 동작시키는 경우에는 ``fess_config.properties``\ 에서 다음 값을 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 키
     - 설정값
   * - ``rate.limit.trusted.proxies``
     - 프록시의 IP 주소를 기본값 ``127.0.0.1,::1``\ 에 추가합니다. 추가하지 않으면 IP 주소별로 세는 로그인(클라이언트 등록과 토큰 요청) 상한을 모든 사용자가 공유합니다
   * - ``session.cookie.secure``
     - ``true``

공개하는 경로
-------------

웹 서비스는 서비스 쪽 서버에서 |Fess|\ 에 접속합니다.
인터넷에 공개해야 하는 것은 다음 경로뿐입니다.

- ``/mcp``
- ``/mcp-oauth/register``, ``/mcp-oauth/token``, ``/mcp-oauth/revoke``, ``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``, ``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

로그인 화면과 승인 화면은 사용자의 브라우저가 열기 때문에, 사내 네트워크에만 공개하는 구성도 가능합니다.

경로는 완전 일치로 허용하십시오.
``/css/`` 같은 전방 일치 규칙을 추가하면 ``/css/..;/admin/`` 같은 경로로 제한이 우회될 우려가 있습니다.
전방 일치를 사용하는 경우에는 경로에 ``;``, ``%``, ``\``, ``//``, ``/..``\ 를 포함하는 요청을 거부합니다.

컨텍스트 경로를 사용하는 경우
-----------------------------

클라이언트는 메타데이터를 호스트 바로 아래에서 찾습니다.
|Fess|\ 를 ``https://fess.example.com/fess``\ 로 공개하고 있는 경우에는 다음 전달을 프록시에 설정합니다.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 요청
     - 전달 대상
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

승인 관리하기
=============

유효 기간
---------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 사용자
     - 승인 기간
     - 만료 전에 종료되는 조건
   * - |Fess|\ 의 사용자
     - 7일
     - 취소, 비밀번호·역할·그룹의 변경, 사용자 삭제
   * - LDAP, SSO 사용자
     - 8시간
     - 취소

액세스 토큰의 유효 기간은 1시간이며, 승인이 유효한 동안에는 클라이언트가 갱신합니다.
LDAP와 SSO 사용자에게는 로그인한 시점의 권한이 승인이 끝날 때까지 사용됩니다.
인증 기반에서 계정을 비활성화한 경우에도 승인을 취소하거나 기한이 만료될 때까지 검색할 수 있습니다.

취소
----

``https://fess.example.com/mcp-oauth/grants``\ 를 열면 승인 목록을 확인하고 취소할 수 있습니다.
사용자에게는 자신의 승인이, 관리자에게는 모든 사용자의 승인이 표시됩니다.

다음 작업으로는 승인이 취소되지 않습니다.

- |Fess|\ 에서 로그아웃
- ``mcp.auth.mode`` 변경
- ``mcp.oauth.server.allowed.redirect.uris``\ 에서 URI 삭제(새로운 승인만 중지됩니다)

클라이언트 쪽에서 접속을 삭제해도 |Fess|\ 의 승인이 남는 경우가 있습니다.
사용을 마치면 목록에서 취소되었는지 확인하십시오.

감사 로그
---------

승인과 취소는 감사 로그(``audit.log``)에 ``MCP_OAUTH_GRANT``, ``MCP_OAUTH_REVOKE``\ 로 기록됩니다.

설정 항목
=========

다음 항목은 ``system.properties``\ 에 지정합니다.

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - 키
     - 기본값
     - 내용
   * - ``mcp.oauth.server.issuer``
     - (비어 있음)
     - |Fess|\ 의 공개 URL. 필수입니다
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - (비어 있음)
     - 접속을 허용하는 웹 서비스의 리디렉션 URI
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - 액세스 토큰의 유효 기간(초)
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - |Fess| 사용자의 승인 유효 기간(초)
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - LDAP, SSO 사용자의 승인 유효 기간(초)

``mcp.oauth.issuer`` 등 ``server``\ 를 포함하지 않는 키는 ``oauth`` 모드의 설정입니다.

문제가 생겼을 때
================

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 증상
     - 원인과 대처
   * - ``/mcp``\ 가 인증 없이 응답함
     - 플러그인이 15.10.1보다 오래되었거나, ``mcp.auth.mode``\ 가 반영되지 않았습니다. 관리 화면의 [시스템] > [플러그인]에서 버전을 확인합니다
   * - ``/mcp``\ 가 HTTP 503을 반환함
     - ``mcp.oauth.server.issuer``\ 가 비어 있거나, "요구 사항"에 맞지 않는 ``http`` URL입니다. ``mcp.auth.mode`` 값이 잘못된 경우에도 발생합니다
   * - 클라이언트 등록이 ``invalid_redirect_uri``\ 로 실패함
     - 서비스의 리디렉션 URI가 ``mcp.oauth.server.allowed.redirect.uris``\ 에 없습니다
   * - 다른 사용자로 접속됨
     - 브라우저에 |Fess|\ 의 로그인이 남아 있습니다. ``/logout/``\ 을 연 다음 다시 접속합니다
   * - 특정 문서가 검색되지 않음
     - 사용자의 권한에 문서의 역할이 포함되어 있지 않습니다. 같은 사용자로 검색 화면에서 검색하여 결과를 비교합니다

체험 환경
=========

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__\ 는 ``fess_oauth`` 모드가 설정되어 있는 Docker Compose 환경입니다.
샘플 문서와 2명의 사용자가 포함되어 있습니다.
공개 URL이 없는 컴퓨터에서도 함께 제공되는 ``bin/tunnel.py``\ 로 임시 ``https`` URL을 만들어 claude.ai에서 접속할 수 있습니다.
절차와 제한 사항은 저장소의 README를 참조하십시오.

다음에 읽을 글
==============

- ``/mcp``\ 의 도구와 액세스 토큰을 이용한 접속: :doc:`guide-20`
- 문서의 권한 설계: :doc:`guide-05`
- LDAP와 SSO 설정: :doc:`guide-15`

참고 자료
=========

- `fess-webapp-mcp README(15.10.1) <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Claude의 커스텀 커넥터 <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
