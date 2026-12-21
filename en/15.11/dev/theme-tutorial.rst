.. _theme-tutorial:

====================================
Creating Your Own Theme
====================================

Overview
========

The |Fess| search screen is shown by a theme that uses the ``/api/v2/*`` API. You can make your own theme in either of two ways.

- Copy the bundled ``bootstrap`` theme and change the copy. This is the easiest way when you only change the look or the wording (see :ref:`theme-customize-bundled`).
- Write one from scratch. This page explains it with a minimal theme.

In both cases, check `What a Theme Has to Handle`_. If you use a theme made for an earlier |Fess|, also check `Using a Theme Made for 15.10 or Earlier`_. For the directory layout, the ``theme.yml`` fields, packaging and publishing, see :doc:`theme-development`.

A Minimal Theme
===============

The following three files make a theme that handles search, paging, collapsed results, logging in and out, password changes and the bot challenge.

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

Keep the following points in mind.

- |Fess| inserts ``<base href>`` right after ``<head>``. Write the URLs of the API and the pages as relative paths, such as ``api/v2/...`` and ``search``, so that they work under any context path. Note that a ``href="#..."`` link is resolved against ``<base href>``, not against the page on screen.
- Refer to the files of the theme from ``index.html`` as ``{{themePath}}/...``.
- ``index.html`` is served with a ``Content-Security-Policy`` header, so inline scripts do not run. Put scripts in files. Scripts, stylesheets and fonts on an external CDN are not loaded either.
- The same ``index.html`` is returned for each path of the search screen, such as ``/`` and ``/search``. This sample sends the form to ``search`` with ``GET`` and searches for the ``q`` of the URL.
- The sample has its wording written directly in English and no styling. In a real theme, add localization and styles as you need.

To try the theme, put the contents of the directory into a ZIP file, upload it in [System > Theme] of the admin console, and set it as the default theme (see :doc:`../admin/theme-guide`).

::

    $ cd minimal && zip -r ../minimal.zip .

What a Theme Has to Handle
==========================

For the details of the API, see :doc:`../api/api-overview` and the page of each API.

Reading a Response
------------------

The JSON of the v2 API has the form ``{"response": {"status": 0, ...}}``. When ``status`` is not ``0``, decide what to do by ``error.code``. Do not decide by the wording of ``message``. The responses of the bot challenge and of rate limiting, and error pages from a reverse proxy, do not have this form. Treat a response without ``response`` as an error too.

CSRF Token
----------

``POST``, ``PUT`` and ``DELETE`` requests need the ``X-Fess-CSRF-Token`` header (login does not). Use the ``csrf_token`` of ``GET /api/v2/ui/config`` or of the login response. It changes at every login, logout and password change. A state-changing request after the session has ended is answered ``403 forbidden``, not ``401``, so check the login state with ``GET /api/v2/auth/me``.

Login
-----

- When ``login_required`` of ``GET /api/v2/ui/config`` is ``true``, show a login form to a user who is not logged in.
- Also ask for a login when the search or another API answers ``401 auth_required``. A wrong password gets ``auth_required`` too.
- Show a way to log in unless ``features.login_link`` is ``false``. Where SSO is enabled, the value is the string ``sso/``: go there instead of opening a login form.
- Where ``features.sso_enabled`` is ``true``, the bundled theme also goes to ``sso/`` when a login is needed. The sample above does not support SSO.

Password Change
---------------

When a local user logs in with a password listed in ``password.invalid.admin.passwords`` (``admin`` by default), the login response contains ``password_change_required: true``, and the session is answered ``403 password_change_required`` by the search and other APIs until the password is changed (see :ref:`api-password-change-required`). A theme handles it as follows.

- Show a form for the current password, the new password and its confirmation, and call ``POST /api/v2/auth/password`` (see :doc:`../api/api-auth`).
- A successful change ends the session, so have the user log in again with the new password.
- The user may have reloaded the page: show the form not only for the login response but also for the ``password_change_required`` error of the API.

An LDAP user only gets ``password_change_required`` in the response and is not restricted.

Bot Challenge
-------------

When the bot challenge (experimental, off by default; see :doc:`../config/bot-challenge`) is enabled, a browser without a pass gets the challenge page instead of the search page. What a theme has to do is to handle the API response. The covered APIs (by default search, chat, related queries, related content and everything under ``/api/v2/documents``) answer HTTP 403 with the following body when there is no pass or the pass has expired. It has no ``response``.

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

On this response, reload the page if it is still the search page, and go to ``challenge_url`` otherwise. Leave some time between attempts, so that a browser that refuses cookies does not loop.

Showing the Results
-------------------

- ``content_title`` and ``content_description`` are HTML that |Fess| has escaped and then added highlight tags to. The other fields, such as ``title`` and ``digest``, are not escaped: show them as text (for example with ``textContent``).
- A result link that goes through ``go/`` records the click. See ``addResult`` in the sample for the parameters.
- When ``partial`` is ``true`` and there are no results, it does not mean that nothing matched but that the search could not be run (see :doc:`../api/api-search`).

Collapsed Results
-----------------

When the search results are collapsed, a hit has ``collapsed_docs_count`` (the number of documents it stands for) and ``collapsed_docs_group`` (the value that identifies the group). A search with the ``collapsed_docs_group`` value in the ``collapse_group`` parameter lists the documents of the group. ``features.collapse_type`` tells what the results are collapsed by (see :doc:`../api/api-uiconfig`).

Analytics
---------

While a Google Analytics 4 or Google Tag Manager ID is set on the "General Settings" page (see :doc:`../admin/general-guide`), |Fess| adds ``js/analytics.js`` to the entry file of the theme. It sends the ``search`` event when the theme dispatches ``fess:search:after`` on ``document`` after a search, with the response of the search as ``detail``, and the ``select_content`` event when a ``go/`` result link is clicked. A theme that dispatches ``fess:search:after`` and links its results through ``go/`` needs no analytics code of its own. Nothing is sent while both IDs are empty.

Error Pages
-----------

The theme also shows the error screens. ``index.html`` then gets a ``<meta name="x-fess-error-code">`` element, whose value is ``400``, ``403``, ``404``, ``429``, ``500`` or ``503``, according to the HTTP status.

Using a Theme Made for 15.10 or Earlier
=======================================

In 15.11, the API that themes use changed as follows. For a theme made for 15.9 or earlier, also check in :doc:`../install/upgrade` which libraries are no longer served from the root of the web application. If your theme is a changed copy of the bundled theme, copy the 15.11 bundled theme again and apply your changes to it.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Change
     - What the theme needs
   * - ``similar_docs_count`` and ``similar_docs_hash`` of a hit are now ``collapsed_docs_count`` and ``collapsed_docs_group``, and the search parameter ``sdh`` is now ``collapse_group``. The old names are not read.
     - Replace the names. Otherwise the link that opens collapsed results does not appear, or the search is not narrowed to the group.
   * - A session logged in with a password that has to be changed cannot be used until it is changed.
     - Add the handling of `Password Change`_. Without it, such a user cannot search.
   * - The bot challenge was added (off by default).
     - Add the handling of `Bot Challenge`_ if you enable it.
   * - ``POST /api/v2/chat`` may answer a failure of the LLM with ``503 service_unavailable`` instead of ``500``.
     - A theme with a chat feature treats ``503`` as an error too (see :doc:`../api/api-chat`).
   * - A too long ``collapse_group`` or ``track_total_hits`` gets ``400 invalid_request``.
     - Nothing to do for a theme that sends the values it received in responses.
   * - The events for Google Analytics 4 and Google Tag Manager were added (nothing is sent while no ID is set).
     - Dispatch ``fess:search:after`` after a search and link the results through ``go/`` (see `Analytics`_), if you want the events.
   * - A ``theme.yml`` that gives a list or a mapping to a field that holds one value, such as ``author``, is no longer loaded.
     - Give such a field a single value (see :doc:`../install/upgrade`).

The AI summary (see :doc:`../api/api-summary`) is an optional feature added in 15.11. A theme works without it. For the whole upgrade procedure and all changes, see :doc:`../install/upgrade`.
