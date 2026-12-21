.. _theme-tutorial:

====================================
직접 테마 만들기
====================================

개요
====

|Fess| 의 검색 화면은 ``/api/v2/*`` API 를 이용하는 테마로 표시됩니다. 직접 테마를 만드는 방법은 두 가지입니다.

- 번들된 테마 ``bootstrap`` 을 복사하여 변경합니다. 외관이나 문구만 바꾼다면 가장 쉬운 방법입니다( :ref:`theme-customize-bundled` 참조).
- 처음부터 작성합니다. 이 페이지에서는 최소한의 테마를 예로 설명합니다.

어느 경우든 `테마에서 처리해야 하는 것`_ 을 확인하십시오. 이전 |Fess| 용으로 만든 테마를 사용하는 경우에는 `15.10 이전용으로 만든 테마를 사용하는 경우`_ 도 확인하십시오. 디렉터리 구성, ``theme.yml`` 의 항목, 패키징과 공개에 대해서는 :doc:`theme-development` 를 참조하십시오.

최소한의 테마
=============

다음 3개의 파일로 검색, 페이지 이동, 묶인 결과 표시, 로그인과 로그아웃, 비밀번호 변경, 봇 챌린지를 처리하는 테마가 됩니다.

::

    minimal/
    ├── theme.yml
    ├── index.html
    └── assets/
        └── app.js

``theme.yml``:

.. code-block:: yaml

    apiVersion: fess.codelibs.org/v1
    kind: StaticTheme
    name: minimal
    displayName: "Minimal Theme"
    version: "15.11.0"
    minFessVersion: "15.11"

``index.html``:

.. code-block:: html

    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Minimal Theme</title>
      <script type="module" src="{{themePath}}/assets/app.js"></script>
    </head>
    <body>
      <form id="search-form" action="search">
        <input id="q" name="q" type="search" required>
        <button>Search</button>
      </form>
      <button id="login-button" type="button" hidden>Log in</button>
      <button id="logout-button" type="button" hidden>Log out</button>
      <p id="message" role="alert"></p>

      <form id="login-form" hidden>
        <input name="username" autocomplete="username" placeholder="User name" required>
        <input name="password" type="password" autocomplete="current-password" placeholder="Password" required>
        <button>Log in</button>
      </form>

      <form id="password-form" hidden>
        <input name="current_password" type="password" autocomplete="current-password" placeholder="Current password" required>
        <input name="new_password" type="password" autocomplete="new-password" placeholder="New password" required>
        <input name="confirm_password" type="password" autocomplete="new-password" placeholder="Confirm new password" required>
        <button>Change password</button>
      </form>

      <p id="count"></p>
      <ol id="results"></ol>
      <p><a id="prev" hidden>Previous</a> <a id="next" hidden>Next</a></p>
    </body>
    </html>

``assets/app.js``:

.. code-block:: javascript

    const $ = id => document.getElementById(id);
    const pageParams = new URLSearchParams(location.search);
    let csrfToken = "";

    // Calls /api/v2. The path is relative to the <base href> that Fess adds to index.html.
    async function api(path, body) {
      const options = { headers: { Accept: "application/json" } };
      if (body) {
        options.method = "POST";
        options.headers["Content-Type"] = "application/json";
        options.headers["X-Fess-CSRF-Token"] = csrfToken;
        options.body = JSON.stringify(body);
      }
      const response = await fetch("api/v2/" + path, options);
      const json = await response.json().catch(() => ({}));
      if (json.error === "challenge_required") {
        passChallenge(json.challenge_url);
        throw new Error(json.message);
      }
      const result = json.response;
      if (!result || result.status !== 0) {
        const error = (result && result.error) || {};
        if (error.code === "password_change_required") showForm("password-form");
        // With details, auth_required means that a typed password was wrong.
        if (error.code === "auth_required" && !error.details) showForm("login-form");
        throw new Error(error.message || "HTTP " + response.status);
      }
      return result;
    }

    // The bot challenge runs when the browser opens the search page. Reload at most
    // once in 10 seconds, so that a browser that refuses the cookie does not loop.
    function passChallenge(challengeUrl) {
      const last = Number(sessionStorage.getItem("challengeAt") || 0);
      if (Date.now() - last < 10000) return;
      sessionStorage.setItem("challengeAt", String(Date.now()));
      if (location.pathname.endsWith("/search")) location.reload();
      else location.assign(challengeUrl);
    }

    function showForm(id) {
      $("login-form").hidden = id !== "login-form";
      $("password-form").hidden = id !== "password-form";
    }

    function showError(error) {
      $("message").textContent = error.message;
    }

    // The URL of this search with some parameters changed.
    function pageUrl(changes) {
      const params = new URLSearchParams(pageParams);
      for (const [name, value] of Object.entries(changes)) params.set(name, value);
      return "search?" + params;
    }

    async function search() {
      if (!pageParams.get("q")) return;
      $("q").value = pageParams.get("q");
      const result = await api("search?" + pageParams);
      // partial with no hits means that the search engine could not run the search.
      $("count").textContent = result.partial && result.data.length === 0
        ? "The search could not be completed."
        : result.record_count + " results";
      result.data.forEach(addResult, result);
      const start = result.start_record_number - 1;
      if (result.prev_page) {
        $("prev").href = pageUrl({ start: Math.max(0, start - result.page_size) });
        $("prev").hidden = false;
      }
      if (result.next_page) {
        $("next").href = pageUrl({ start: start + result.page_size });
        $("next").hidden = false;
      }
    }

    function addResult(doc, order) {
      const item = $("results").appendChild(document.createElement("li"));
      const link = item.appendChild(document.createElement("a"));
      // go/ records the click and redirects to the document.
      link.href = "go/?" + new URLSearchParams(
        { rt: this.requested_time, docId: doc.doc_id, queryId: this.query_id, order });
      // Fess has escaped content_title and content_description; title and digest are plain text.
      if (doc.content_title) link.innerHTML = doc.content_title;
      else link.textContent = doc.title || doc.url;
      const text = item.appendChild(document.createElement("p"));
      if (doc.content_description) text.innerHTML = doc.content_description;
      else text.textContent = doc.digest || "";
      // One hit can stand for a group of collapsed documents.
      if (doc.collapsed_docs_count > 1 && doc.collapsed_docs_group) {
        const more = item.appendChild(document.createElement("a"));
        more.href = pageUrl({ collapse_group: doc.collapsed_docs_group, start: 0 });
        more.textContent = "Show all " + doc.collapsed_docs_count;
      }
    }

    $("login-button").onclick = () => showForm("login-form");

    $("logout-button").onclick = async () => {
      await api("auth/logout", {}).catch(showError);
      location.reload();
    };

    $("login-form").onsubmit = async event => {
      event.preventDefault();
      try {
        const result = await api("auth/login", Object.fromEntries(new FormData(event.target)));
        csrfToken = result.csrf_token;
        if (result.password_change_required && result.user.editable) showForm("password-form");
        else location.reload();
      } catch (error) {
        showError(error);
      }
    };

    $("password-form").onsubmit = async event => {
      event.preventDefault();
      try {
        await api("auth/password", Object.fromEntries(new FormData(event.target)));
        // The session has ended. Log in again with the new password.
        event.target.reset();
        $("logout-button").hidden = true;
        showForm("login-form");
        $("message").textContent = "The password was changed. Log in again.";
      } catch (error) {
        showError(error);
      }
    };

    async function main() {
      // An error page of Fess is this page with the status in a meta element.
      const errorCode = document.querySelector('meta[name="x-fess-error-code"]');
      if (errorCode) $("message").textContent = "Error " + errorCode.content;

      const config = await api("ui/config");
      csrfToken = config.csrf_token;
      const me = await api("auth/me");
      $("logout-button").hidden = !me.authenticated;
      $("login-button").hidden = me.authenticated || !config.features.login_link;
      if (config.login_required && !me.authenticated) showForm("login-form");
      else await search();
    }

    main().catch(showError);

만들 때의 요점은 다음과 같습니다.

- |Fess| 는 ``<head>`` 바로 뒤에 ``<base href>`` 를 삽입합니다. API 와 페이지의 URL 은 ``api/v2/...`` 나 ``search`` 처럼 상대 경로로 작성하면 컨텍스트 경로가 달라도 동작합니다. ``href="#..."`` 링크는 표시 중인 페이지가 아니라 ``<base href>`` 를 기준으로 해석되므로 주의하십시오.
- ``index.html`` 에서 테마의 파일을 참조할 때는 ``{{themePath}}/...`` 로 작성합니다.
- ``index.html`` 에는 ``Content-Security-Policy`` 헤더가 붙으므로 인라인 스크립트는 실행되지 않습니다. 스크립트는 파일로 작성하십시오. 외부 CDN 의 스크립트, 스타일시트, 글꼴도 읽어 들이지 않습니다.
- ``/`` , ``/search`` 등 검색 화면의 각 경로에는 같은 ``index.html`` 이 반환됩니다. 이 예제는 폼을 ``search`` 로 ``GET`` 전송하고, URL 의 ``q`` 를 읽어 검색합니다.
- 예제는 화면의 문구를 영어로 직접 작성했으며 스타일이 없습니다. 실제 테마에서는 필요에 따라 다국어 지원과 스타일을 추가하십시오.

테마를 시험하려면 디렉터리의 내용을 ZIP 으로 묶어 관리 화면의 [시스템 > 테마] 에서 업로드하고 기본 테마로 설정합니다( :doc:`../admin/theme-guide` 참조).

::

    $ cd minimal && zip -r ../minimal.zip .

테마에서 처리해야 하는 것
=========================

API 의 자세한 내용은 :doc:`../api/api-overview` 와 각 API 의 페이지를 참조하십시오.

응답 읽기
---------

v2 API 의 JSON 은 ``{"response": {"status": 0, ...}}`` 형태로 반환됩니다. ``status`` 가 ``0`` 이 아니면 ``error.code`` 로 처리를 나눕니다. ``message`` 의 문구로 판단하지 마십시오. 봇 챌린지나 속도 제한의 응답, 리버스 프록시 등이 반환하는 오류 페이지는 이 형태가 아닙니다. ``response`` 가 없는 응답도 오류로 처리하십시오.

CSRF 토큰
---------

``POST`` , ``PUT`` , ``DELETE`` 요청에는 ``X-Fess-CSRF-Token`` 헤더가 필요합니다(로그인은 제외). 값은 ``GET /api/v2/ui/config`` 의 ``csrf_token`` 또는 로그인 응답의 ``csrf_token`` 을 사용합니다. 로그인, 로그아웃, 비밀번호 변경 때마다 바뀝니다. 세션이 끝난 뒤의 상태를 변경하는 요청은 ``401`` 이 아니라 ``403 forbidden`` 이 되므로 ``GET /api/v2/auth/me`` 로 로그인 상태를 확인하십시오.

로그인
------

- ``GET /api/v2/ui/config`` 의 ``login_required`` 가 ``true`` 이면 로그인하지 않은 사용자에게 로그인 폼을 표시합니다.
- 검색 등의 API 가 ``401 auth_required`` 를 반환했을 때도 로그인을 요청합니다. 입력한 비밀번호가 틀린 경우에도 ``auth_required`` 가 됩니다.
- ``features.login_link`` 가 ``false`` 가 아니면 로그인 링크를 표시합니다. SSO 가 활성화된 환경에서는 값이 문자열 ``sso/`` 이므로, 로그인 폼을 여는 대신 그곳으로 이동합니다.
- ``features.sso_enabled`` 가 ``true`` 인 환경에서 로그인이 필요해지면 번들 테마도 ``sso/`` 로 이동합니다. 위의 예제는 SSO 를 지원하지 않습니다.

비밀번호 변경
-------------

로컬 사용자가 ``password.invalid.admin.passwords`` 에 포함된 비밀번호(기본값은 ``admin`` )로 로그인하면, 로그인 응답에 ``password_change_required: true`` 가 포함되고, 그 세션은 비밀번호를 변경할 때까지 검색 등에 ``403 password_change_required`` 를 받습니다( :ref:`api-password-change-required` 참조). 테마는 다음과 같이 처리합니다.

- 현재 비밀번호, 새 비밀번호, 확인용 비밀번호를 입력하는 폼을 표시하고 ``POST /api/v2/auth/password`` 를 호출합니다( :doc:`../api/api-auth` 참조).
- 변경에 성공하면 세션이 무효가 되므로 새 비밀번호로 다시 로그인하게 합니다.
- 페이지를 새로 고친 경우에도 대비하여, 로그인 응답뿐 아니라 API 의 ``password_change_required`` 오류에서도 폼을 표시합니다.

LDAP 사용자는 응답에 ``password_change_required`` 가 붙을 뿐 제한되지 않습니다.

봇 챌린지
---------

봇 챌린지(Experimental, 기본값은 비활성화. :doc:`../config/bot-challenge` 참조)를 활성화하면, 통행증이 없는 브라우저에는 검색 페이지 대신 챌린지 페이지가 표시됩니다. 테마에서 필요한 것은 API 응답에 대한 처리입니다. 대상 API(기본값은 검색, 채팅, 관련 쿼리, 관련 콘텐츠, ``/api/v2/documents`` 이하)는 통행증이 없거나 만료되면 HTTP 403 으로 다음 본문을 반환합니다. ``response`` 는 없습니다.

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

이 응답을 받았을 때 검색 페이지를 표시 중이면 페이지를 새로 고치고, 그렇지 않으면 ``challenge_url`` 로 이동합니다. Cookie 를 받지 않는 브라우저에서 반복되지 않도록 간격을 두십시오.

검색 결과 표시
--------------

- ``content_title`` 과 ``content_description`` 은 |Fess| 가 이스케이프한 뒤 강조 표시 태그를 추가한 HTML 입니다. ``title`` 이나 ``digest`` 등 다른 필드는 이스케이프되어 있지 않으므로 텍스트로 표시하십시오( ``textContent`` 등).
- 결과 링크를 ``go/`` 로 하면 클릭이 기록됩니다. 파라미터는 예제의 ``addResult`` 를 참조하십시오.
- ``partial`` 이 ``true`` 이고 결과가 0건이면, 해당 없음이 아니라 검색을 실행하지 못했음을 나타냅니다( :doc:`../api/api-search` 참조).

묶인 결과
---------

검색 결과를 묶도록 설정한 경우, 히트는 ``collapsed_docs_count`` (묶인 건수)와 ``collapsed_docs_group`` (묶음을 나타내는 값)을 가집니다. ``collapsed_docs_group`` 의 값을 ``collapse_group`` 파라미터에 지정하여 검색하면 그 묶음의 문서가 목록으로 표시됩니다. 무엇으로 묶는지는 ``features.collapse_type`` 으로 알 수 있습니다( :doc:`../api/api-uiconfig` 참조).

애널리틱스
----------

"일반" 페이지에서 Google Analytics 4 또는 Google Tag Manager 의 ID 를 설정하는 동안( :doc:`../admin/general-guide` 참조), |Fess| 는 테마의 엔트리 파일에 ``js/analytics.js`` 를 추가합니다. 이 스크립트는 테마가 검색 후 ``document`` 에서 ``fess:search:after`` 를 발생시키면 ``search`` 이벤트를 전송하고( ``detail`` 로 검색 응답이 전달됩니다), ``go/`` 결과 링크를 클릭하면 ``select_content`` 이벤트를 전송합니다. ``fess:search:after`` 를 발생시키고 결과를 ``go/`` 로 링크하는 테마에는 별도의 분석 코드가 필요 없습니다. 두 ID 가 모두 비어 있는 동안에는 아무것도 전송되지 않습니다.

오류 페이지
-----------

오류 화면도 테마가 표시합니다. 이때 ``index.html`` 에는 ``<meta name="x-fess-error-code">`` 가 삽입되며, 값은 HTTP 상태 코드에 따라 ``400`` , ``403`` , ``404`` , ``429`` , ``500`` , ``503`` 중 하나입니다.

15.10 이전용으로 만든 테마를 사용하는 경우
==========================================

15.11 에서는 테마가 이용하는 API 가 다음과 같이 바뀌었습니다. 15.9 이전용으로 만든 테마는 웹 애플리케이션의 루트에서 더 이상 제공되지 않는 라이브러리에 대해서도 :doc:`../install/upgrade` 에서 확인하십시오. 번들 테마를 복사해 만든 테마는 15.11 의 번들 테마에서 다시 복사하여 변경 사항을 다시 적용하십시오.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 바뀐 점
     - 테마에서 필요한 처리
   * - 히트의 ``similar_docs_count`` , ``similar_docs_hash`` 가 ``collapsed_docs_count`` , ``collapsed_docs_group`` 이 되었고, 검색 파라미터 ``sdh`` 가 ``collapse_group`` 이 되었습니다. 이전 이름은 읽지 않습니다.
     - 이름을 바꿉니다. 바꾸지 않으면 묶인 결과를 여는 링크가 표시되지 않거나, 묶음으로 좁혀지지 않습니다.
   * - 변경이 필요한 비밀번호로 로그인한 세션은 비밀번호를 변경할 때까지 사용할 수 없습니다.
     - `비밀번호 변경`_ 처리를 추가합니다. 없으면 해당 사용자는 검색할 수 없습니다.
   * - 봇 챌린지가 추가되었습니다(기본값은 비활성화).
     - 활성화하는 경우에는 `봇 챌린지`_ 처리를 추가합니다.
   * - ``POST /api/v2/chat`` 은 LLM 의 실패에 ``500`` 이 아니라 ``503 service_unavailable`` 을 반환할 수 있습니다.
     - 채팅 기능이 있는 테마는 ``503`` 도 오류로 처리합니다( :doc:`../api/api-chat` 참조).
   * - 너무 긴 ``collapse_group`` 과 ``track_total_hits`` 는 ``400 invalid_request`` 가 됩니다.
     - 응답으로 받은 값을 그대로 보내는 테마는 처리할 필요가 없습니다.
   * - Google Analytics 4 와 Google Tag Manager 용 이벤트가 추가되었습니다(ID 를 설정하지 않는 동안에는 아무것도 전송되지 않습니다).
     - 이벤트가 필요하면 검색 후 ``fess:search:after`` 를 발생시키고 결과를 ``go/`` 로 링크하십시오( `애널리틱스`_ 참조).
   * - ``author`` 처럼 값을 하나만 가지는 항목에 목록이나 매핑을 지정한 ``theme.yml`` 은 더 이상 로드되지 않습니다.
     - 그러한 항목에는 값을 하나만 지정하십시오( :doc:`../install/upgrade` 참조).

AI 요약( :doc:`../api/api-summary` 참조)은 15.11 에서 추가된 선택 기능입니다. 처리하지 않아도 테마는 동작합니다. 업그레이드 전체 절차와 변경 사항은 :doc:`../install/upgrade` 를 참조하십시오.
