==================
인증·세션 API
==================

개요
====

v2 API 는 세션 기반 인증을 채택하고 있습니다.
로그인은 ``POST /auth/login`` 으로 수행하며, 성공하면 세션이 확립되고 CSRF 토큰이 발급됩니다.

상태를 변경하는 요청 ( ``POST`` ) 에는 ``X-Fess-CSRF-Token`` 헤더가 필요합니다.
CSRF 토큰을 가져오는 방법 및 교체 메커니즘, 공통 응답 엔벨로프 및 오류 모델에 대해서는 :doc:`api-overview` 를 참조하십시오.

이 페이지에서는 다음 4개의 엔드포인트를 설명합니다.

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: 엔드포인트 목록
   :header-rows: 1
   :widths: 25 15 60

   * - 엔드포인트
     - 메서드
     - 설명
   * - ``/auth/me``
     - GET
     - 현재 인증된 사용자를 조회합니다.
   * - ``/auth/login``
     - POST
     - 사용자 이름과 비밀번호로 로그인합니다.
   * - ``/auth/logout``
     - POST
     - 로그아웃합니다 (멱등).
   * - ``/auth/password``
     - POST
     - 현재 사용자의 비밀번호를 변경합니다.

.. _api-auth-userpayload:

공통 사용자 정보 (UserPayload)
==============================

``GET /auth/me`` 및 ``POST /auth/login`` 응답에 포함되는 사용자 정보는 공통 ``UserPayload`` 구조로 반환됩니다.
모든 배열 필드는 non-null 이며, 값이 없는 경우 빈 배열이 반환됩니다.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: UserPayload
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 타입
     - 설명
   * - ``user_id``
     - string
     - 사용자 ID. (필수)
   * - ``username``
     - string
     - SPA 계정 메뉴용 표시 사용자 이름. 현재는 ``user_id`` 와 동일한 값이지만, 향후 백엔드가 독립적으로 제공될 가능성이 있습니다. (필수)
   * - ``name``
     - string
     - SPA 계정 메뉴용 표시 이름. 현재는 ``user_id`` 와 동일한 값입니다. (필수)
   * - ``roles``
     - string[]
     - 사용자 역할 배열. (필수)
   * - ``groups``
     - string[]
     - 사용자 그룹 배열. (필수)
   * - ``permissions``
     - string[]
     - 사용자 권한 배열. (필수)
   * - ``editable``
     - boolean
     - 사용자 정보를 편집할 수 있는지 여부. (필수)
   * - ``admin``
     - boolean
     - 사용자가 설정된 ``authentication.admin.roles`` 중 하나를 가질 때 ``true`` 가 됩니다. SPA 의 "Administration" 항목 표시를 제어합니다. (필수)
   * - ``permission_state``
     - string
     - 사용자의 그룹·역할 권한이 어디까지 확정되었는지 (``RESOLVED``, ``PENDING``, ``FAILED`` 중 하나). ``PENDING`` (확정 중) 과 ``FAILED`` (실패 또는 일부만 확정) 는 사용자가 본래보다 적은 권한만 가지고 있어, 검색에서 본래 보여야 할 문서가 빠질 수 있음을 나타냅니다. (필수)

인증 상태 가져오기
==================

요청
----

==================  ====================================================
HTTP 메서드          GET
엔드포인트           ``/api/v2/auth/me``
==================  ====================================================

현재 인증된 사용자를 조회합니다.
익명 호출에 대해서는 오류가 되지 않으며, ``authenticated: false`` 를 반환합니다.
인증된 경우 ``user`` 가 :ref:`UserPayload <api-auth-userpayload>` 를 가집니다.

응답
----

성공 시 (HTTP 200) 에는 다음과 같은 공통 엔벨로프 형식의 응답이 반환됩니다 (인증된 예).

.. code-block:: json

    {
      "response": {
        "status": 0,
        "authenticated": true,
        "user": {
          "user_id": "taro",
          "username": "taro",
          "name": "taro",
          "roles": ["admin"],
          "groups": [],
          "permissions": ["1taro"],
          "editable": true,
          "admin": true,
          "permission_state": "RESOLVED"
        }
      }
    }

``response`` 의 각 요소에 대해서는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: 응답 정보
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 타입
     - 설명
   * - ``authenticated``
     - boolean
     - 인증되었는지 여부. (필수)
   * - ``user``
     - object
     - :ref:`UserPayload <api-auth-userpayload>` . ``authenticated`` 가 ``true`` 인 경우에만 존재합니다.

오류 응답
---------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답
   :header-rows: 1
   :widths: 25 75

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 디코딩할 수 없는 요청 파라미터 (예: ``?q=%ff``)가 지정된 경우. ``error.code`` 는 ``invalid_request`` 입니다.
   * - 405 Method Not Allowed
     - 지원되지 않는 HTTP 메서드가 지정된 경우.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.

로그인
======

요청
----

==================  ====================================================
HTTP 메서드          POST
엔드포인트           ``/api/v2/auth/login``
==================  ====================================================

사용자 이름과 비밀번호로 로그인합니다.
로그인 성공 시에는 서블릿의 세션 ID 가 교체되고, 새 CSRF 토큰이 발급됩니다. 또한 같은 호출자 IP 와 사용자 이름의 조합으로 그때까지 실패한 시도의 기록 (사용자 단위 버킷) 이 초기화됩니다. IP 단위 버킷은 같은 IP 에서 다른 사용자를 대상으로 한 시도도 세고 있으므로 초기화되지 않으며, 이 시도가 소비한 1회분만 반환됩니다.

속도 제한은 호출자 IP 단위와 사용자 단위의 두 종류로 적용됩니다. IP 단위의 상한을 초과한 경우 ``429 Too Many Requests`` 를 반환하고 ``Retry-After`` 헤더 (초) 가 부여됩니다. 사용자 단위의 상한을 초과한 경우 카운터 상태가 외부에서 추측되지 않도록, 자격증명이 올바르지 않은 경우와 동일한 ``401 Unauthorized`` 가 ( ``Retry-After`` 헤더 없이) 반환됩니다.

이미 인증된 세션이라도 검증을 생략하지 않고, 전달된 자격증명은 항상 검증됩니다.

``return_to`` 는 ``^/[A-Za-z0-9_\-/.?&=%:@+~#*!,;]*$`` 에 일치하는 상대 경로여야 합니다.
또한 프로토콜 상대 (선두 ``//`` ) 경로나 ASCII 제어 문자를 포함하는 경로는 거부되어, 에코되는 응답에서 오류 없이 제거됩니다.

.. note::

   이 엔드포인트는 **CSRF 검증 대상이 아닙니다** (로그인 전에 토큰이 존재하지 않으므로).

.. note::

   다른 상태 변경 엔드포인트와 달리, 이 엔드포인트는 과도한 요청 본문이나 비지원 ``Content-Type`` 을 ``400 invalid_request`` 로 통합합니다 (다른 엔드포인트는 ``413`` / ``415`` 를 반환합니다).

.. note::

   로그인 및 비밀번호 변경의 속도 제한은 다음 프로퍼티로 설정할 수 있습니다 (괄호 안은 기본값).

   - ``theme.api.login.rate.limit.per.ip.per.minute`` (``10``): IP 주소 단위의 분당 최대 시도 횟수. ``/auth/login`` 과 로그인 폼의 ``POST /login/login`` 양쪽에 적용되며, 두 엔드포인트는 같은 버킷을 공유합니다.
   - ``theme.api.login.rate.limit.per.user.per.minute`` (``5``): 사용자 단위의 분당 최대 시도 횟수. ``/auth/login`` 과 ``POST /login/login`` (호출자 IP 와 사용자 이름의 조합마다 같은 버킷을 공유), 그리고 ``/auth/password`` 에 적용됩니다. 로그인에서는 사용자 이름의 대소문자를 구분하지 않고 셉니다( ``alice`` 와 ``Alice`` 는 같은 버킷을 공유합니다).
   - ``theme.api.login.lockout.seconds`` (``900``): 상한 초과 후의 잠금 시간 (초). ``Retry-After`` 헤더의 값으로 반환됩니다.

   로그인 폼 (``POST /login/login``) 은 ``/auth/login`` 과 같은 버킷과 잠금을 공유하므로, 폼에서의 실패도 ``/auth/login`` 의 상한에 포함되며 그 반대도 마찬가지입니다. 폼에서 상한을 초과한 경우에는 ``429`` 가 아니라 일반적인 로그인 오류로 처리됩니다.

   ``rate.limit.trusted.proxies`` (기본값 ``127.0.0.1,::1``) 에 포함되지 않은 리버스 프록시 뒤에서는 모든 클라이언트가 하나의 IP 주소 (프록시의 주소) 로 취급됩니다. 그 때문에 로그인 실패가 계속되면 잠금 시간 동안 모든 사용자가 로그인할 수 없게 될 수 있습니다. 프록시의 주소를 ``rate.limit.trusted.proxies`` 에 추가하여 ``X-Forwarded-For`` 에서 실제 클라이언트 IP 가 사용되도록 하십시오.

요청 본문 (LoginRequest)
~~~~~~~~~~~~~~~~~~~~~~~~

Content-Type 은 ``application/json`` (문자 인코딩 UTF-8) 입니다. 요청 본문의 최대 크기는 4 KiB 입니다.

.. tabularcolumns:: |p{3cm}|p{2cm}|p{2cm}|p{7cm}|
.. list-table:: LoginRequest
   :header-rows: 1
   :widths: 20 12 12 56

   * - 필드
     - 타입
     - 필수
     - 설명
   * - ``username``
     - string
     - 예
     - 사용자 이름. ``minLength`` 는 1입니다.
   * - ``password``
     - string
     - 예
     - 비밀번호. ``minLength`` 는 1입니다.
   * - ``return_to``
     - string
     - 아니오
     - 로그인 후 리다이렉트 대상. 위 패턴에 일치하는 상대 경로여야 합니다.

요청 예:

.. code-block:: json

    {
      "username": "taro",
      "password": "secret",
      "return_to": "/search"
    }

응답
----

성공 시 (HTTP 200, LoginResponse) 에는 다음과 같은 공통 엔벨로프 형식의 응답이 반환됩니다.

.. code-block:: json

    {
      "response": {
        "status": 0,
        "user": {
          "user_id": "taro",
          "username": "taro",
          "name": "taro",
          "roles": ["admin"],
          "groups": [],
          "permissions": ["1taro"],
          "editable": true,
          "admin": true,
          "permission_state": "RESOLVED"
        },
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f",
        "return_to": "/search"
      }
    }

``response`` 의 각 요소에 대해서는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: 응답 정보
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 타입
     - 설명
   * - ``user``
     - object
     - :ref:`UserPayload <api-auth-userpayload>` .
   * - ``csrf_token``
     - string
     - 새 세션에 연결된 새 CSRF 토큰. (필수)
   * - ``return_to``
     - string
     - 요청 값이 허용 목록을 통과한 경우에만 에코됩니다.
   * - ``password_change_required``
     - boolean
     - 로그인에 사용한 비밀번호가 ``password.invalid.admin.passwords`` 에 포함된 경우에만 ``true`` 로 반환합니다. 로컬 사용자의 세션은 비밀번호를 변경할 때까지 다른 작업을 할 수 없습니다( :ref:`api-password-change-required` 을 참조).

오류 응답
---------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답
   :header-rows: 1
   :widths: 25 75

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 요청이 잘못된 경우 (과도한 요청 본문이나 비지원 ``Content-Type`` 포함).
   * - 401 Unauthorized
     - 자격증명이 올바르지 않은 경우.
   * - 403 Forbidden
     - 요청이 크로스 사이트로 차단된 경우 (``Origin`` 또는 ``Referer`` 헤더가 허용되지 않는 오리진을 나타냄). 상태를 변경하는 모든 요청이 거치는 기본 검사이며, 로그인에 필요하지 않은 CSRF 토큰과는 별개입니다.
   * - 405 Method Not Allowed
     - 지원되지 않는 HTTP 메서드가 지정된 경우.
   * - 429 Too Many Requests
     - 속도 제한을 초과한 경우. ``Retry-After`` 헤더에 대기해야 할 초 단위 시간이 표시됩니다.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.
   * - 503 Service Unavailable
     - 검색 엔진이 요청을 처리하지 못한 경우 (연결할 수 없거나 처리 능력 부족으로 요청을 거부한 경우). ``error.code`` 는 ``service_unavailable`` 이며, 기다려야 할 초 수 (``5`` ) 를 나타내는 ``Retry-After`` 헤더가 붙습니다. 요청 자체에는 문제가 없으므로 잠시 후 다시 시도하십시오.

로그아웃
========

요청
----

==================  ====================================================
HTTP 메서드          POST
엔드포인트           ``/api/v2/auth/logout``
==================  ====================================================

로그아웃합니다. 이 작업은 멱등이며, 활성 세션이 없어도 no-op 으로 오류가 되지 않습니다. 항상 ``ok: true`` 를 반환합니다.

``X-Fess-CSRF-Token`` 헤더가 필요합니다.

응답
----

성공 시 (HTTP 200, OkResponse) 에는 다음과 같은 공통 엔벨로프 형식의 응답이 반환됩니다.

.. code-block:: json

    {
      "response": {
        "status": 0,
        "ok": true
      }
    }

``response`` 의 각 요소에 대해서는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: 응답 정보
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 타입
     - 설명
   * - ``ok``
     - boolean
     - 항상 ``true`` 입니다. (필수)

오류 응답
---------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답
   :header-rows: 1
   :widths: 25 75

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 디코딩할 수 없는 요청 파라미터 (예: ``?q=%ff``)가 지정된 경우. ``error.code`` 는 ``invalid_request`` 입니다.
   * - 403 Forbidden
     - CSRF 토큰이 누락·만료된 경우.
   * - 405 Method Not Allowed
     - POST 이외의 메서드가 지정된 경우. ``Allow: POST`` 헤더가 부여됩니다.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.

비밀번호 변경
=============

요청
----

==================  ====================================================
HTTP 메서드          POST
엔드포인트           ``/api/v2/auth/password``
==================  ====================================================

현재 사용자의 비밀번호를 변경합니다.
``current_password`` 를 검증하고, ``new_password`` 에 설정된 비밀번호 정책을 적용하며, 현재 세션을 무효화하고, ``re_login_required: true`` 로 SPA 가 로그인 페이지로 리다이렉트하도록 유도합니다.

세션이 서버 측에서 파기되므로 ``csrf_token`` 은 반환되지 않습니다. SPA 는 재인증 후 새 토큰을 가져와야 합니다.

``X-Fess-CSRF-Token`` 헤더가 필요합니다.

이 엔드포인트에는 사용자 단위의 속도 제한이 적용되며, 상한을 초과한 경우 ``429 Too Many Requests`` 와 함께 ``Retry-After`` 헤더가 반환됩니다 (설정은 로그인과 공유됩니다).

같은 로컬 사용자의 같은 ``current_password`` 를 가진 요청 두 개가 동시에 도착하면, 비밀번호를 변경하는 것은 먼저 처리된 하나뿐입니다. 나중에 처리된 요청은 ``409`` ( ``conflict`` )를 반환하고 비밀번호를 변경하지 않습니다. 이것은 저장된 로컬 사용자의 비밀번호와의 비교입니다. 디렉터리(LDAP)로 로그인하는 사용자는 현재 비밀번호를 로컬 해시와 비교하지 않고 비밀번호가 디렉터리에서 변경되므로, 동시에 도착한 요청 두 개가 둘 다 성공할 수 있습니다.

요청 본문 (PasswordChangeRequest)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Content-Type 은 ``application/json`` (문자 인코딩 UTF-8) 입니다. 요청 본문의 최대 크기는 4 KiB 입니다.

.. tabularcolumns:: |p{3.5cm}|p{2cm}|p{2cm}|p{6.5cm}|
.. list-table:: PasswordChangeRequest
   :header-rows: 1
   :widths: 22 12 12 54

   * - 필드
     - 타입
     - 필수
     - 설명
   * - ``current_password``
     - string
     - 예
     - 현재 비밀번호. ``minLength`` 는 1입니다.
   * - ``new_password``
     - string
     - 예
     - 새 비밀번호. 설정된 비밀번호 정책 (기본값은 최소 8자) 을 충족해야 합니다. ``minLength`` 는 1입니다.
   * - ``confirm_password``
     - string
     - 예
     - 확인용 비밀번호. ``new_password`` 와 일치해야 합니다. ``minLength`` 는 1입니다.

응답
----

성공 시 (HTTP 200) 에는 다음과 같은 공통 엔벨로프 형식의 응답이 반환됩니다.

.. code-block:: json

    {
      "response": {
        "status": 0,
        "ok": true,
        "re_login_required": true
      }
    }

``response`` 의 각 요소에 대해서는 다음과 같습니다.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: 응답 정보
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 타입
     - 설명
   * - ``ok``
     - boolean
     - 항상 ``true`` 입니다. (필수)
   * - ``re_login_required``
     - boolean
     - 항상 ``true`` 입니다. 현재 세션은 서버 측에서 무효화되었습니다. SPA 는 로그인 페이지로 리다이렉트하여 새 세션과 CSRF 토큰을 가져와야 합니다. (필수)

오류 응답
---------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답
   :header-rows: 1
   :widths: 25 75

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 요청이 잘못된 경우.
   * - 401 Unauthorized
     - 인증이 필요하거나 ``current_password`` 가 올바르지 않은 경우.
   * - 403 Forbidden
     - CSRF 토큰이 누락·만료된 경우.
   * - 405 Method Not Allowed
     - 지원되지 않는 HTTP 메서드가 지정된 경우.
   * - 409 Conflict
     - ``current_password`` 를 검증한 뒤에 다른 요청이 로컬 사용자의 비밀번호를 변경하여(예: 같은 ``current_password`` 의 요청 두 개를 동시에 보낸 경우) 아무것도 변경되지 않은 경우. ``error.code`` 는 ``conflict`` 입니다. 현재 비밀번호를 확인하고 다시 시도하십시오.
   * - 413 Payload Too Large
     - 요청 본문이 크기 제한을 초과한 경우.
   * - 415 Unsupported Media Type
     - 지원되지 않는 ``Content-Type`` 인 경우.
   * - 429 Too Many Requests
     - 속도 제한을 초과한 경우.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.
   * - 503 Service Unavailable
     - 검색 엔진이 요청을 처리하지 못한 경우 (연결할 수 없거나 처리 능력 부족으로 요청을 거부한 경우). ``error.code`` 는 ``service_unavailable`` 이며, 기다려야 할 초 수 (``5`` ) 를 나타내는 ``Retry-After`` 헤더가 붙습니다. 요청 자체에는 문제가 없으므로 잠시 후 다시 시도하십시오. 설정 인덱스나 사용자 인덱스를 재구축하는 동안 요청한 변경도 이 코드로 거부됩니다(``error.details.reason`` 은 ``rebuild_in_progress`` ). 이러한 재구축은 ``Retry-After`` 의 초 수보다 오래 걸릴 수 있습니다.
