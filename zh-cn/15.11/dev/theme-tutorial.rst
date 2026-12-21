.. _theme-tutorial:

====================================
制作自己的主题
====================================

概述
====

|Fess| 的搜索界面由使用 ``/api/v2/*`` API 的主题显示。制作自己的主题有以下两种方法。

- 复制内置主题 ``bootstrap`` 并修改副本。如果只修改外观或文字，这是最简单的方法（参见 :ref:`theme-customize-bundled`\ ）。
- 从零编写。本页以一个最小主题为例进行说明。

无论哪种方法，都请确认 `主题需要处理的事项`_\ 。如果使用为旧版 |Fess| 制作的主题，还请确认 `使用为 15.10 及更早版本制作的主题`_\ 。目录结构、\ ``theme.yml`` 的字段、打包和发布请参见 :doc:`theme-development`\ 。

最小主题
========

以下 3 个文件构成一个支持搜索、翻页、折叠结果、登录和注销、修改密码以及机器人挑战的主题。

::

    minimal/
    ├── theme.yml
    ├── index.html
    └── assets/
        └── app.js

``theme.yml``\ ：

.. code-block:: yaml

    apiVersion: fess.codelibs.org/v1
    kind: StaticTheme
    name: minimal
    displayName: "Minimal Theme"
    version: "15.11.0"
    minFessVersion: "15.11"

``index.html``\ ：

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

``assets/app.js``\ ：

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

制作时的要点如下。

- |Fess| 会在 ``<head>`` 之后插入 ``<base href>``\ 。API 和页面的 URL 请使用 ``api/v2/...``\ 、\ ``search`` 这样的相对路径，这样在任何上下文路径下都能工作。请注意，``href="#..."`` 链接以 ``<base href>`` 为基准解析，而不是以当前页面为基准。
- 在 ``index.html`` 中引用主题文件时，写作 ``{{themePath}}/...``\ 。
- ``index.html`` 带有 ``Content-Security-Policy`` 响应头，因此内联脚本不会执行。请将脚本写在文件中。外部 CDN 上的脚本、样式表和字体也不会加载。
- ``/``\ 、\ ``/search`` 等搜索界面的各个路径返回同一个 ``index.html``\ 。本示例将表单以 ``GET`` 提交到 ``search``\ ，并读取 URL 中的 ``q`` 进行搜索。
- 示例中的界面文字直接用英语编写，且没有样式。实际的主题请按需添加多语言支持和样式。

要试用该主题，请将目录内容打包为 ZIP，在管理界面的 [系统 > 主题] 中上传，并设置为默认主题（参见 :doc:`../admin/theme-guide`\ ）。

::

    $ cd minimal && zip -r ../minimal.zip .

主题需要处理的事项
==================

API 的详细信息请参见 :doc:`../api/api-overview` 以及各 API 的页面。

读取响应
--------

v2 API 的 JSON 以 ``{"response": {"status": 0, ...}}`` 的形式返回。当 ``status`` 不为 ``0`` 时，请根据 ``error.code`` 决定处理方式，不要根据 ``message`` 的文字判断。机器人挑战和速率限制的响应，以及反向代理等返回的错误页面并不是这种形式。没有 ``response`` 的响应也请作为错误处理。

CSRF 令牌
---------

``POST``\ 、\ ``PUT``\ 、\ ``DELETE`` 请求需要 ``X-Fess-CSRF-Token`` 请求头（登录除外）。其值使用 ``GET /api/v2/ui/config`` 的 ``csrf_token`` 或登录响应中的 ``csrf_token``\ 。每次登录、注销、修改密码后都会改变。会话结束后修改状态的请求返回的是 ``403 forbidden`` 而不是 ``401``\ ，请用 ``GET /api/v2/auth/me`` 确认登录状态。

登录
----

- 当 ``GET /api/v2/ui/config`` 的 ``login_required`` 为 ``true`` 时，向未登录的用户显示登录表单。
- 当搜索等 API 返回 ``401 auth_required`` 时，也要求登录。输入的密码错误时同样返回 ``auth_required``\ 。
- 只要 ``features.login_link`` 不为 ``false``\ ，就显示登录操作。在启用 SSO 的环境中，该值为字符串 ``sso/``\ ，此时应跳转到那里，而不是打开登录表单。
- 在 ``features.sso_enabled`` 为 ``true`` 的环境中需要登录时，内置主题也会跳转到 ``sso/``\ 。上面的示例不支持 SSO。

修改密码
--------

当本地用户使用包含在 ``password.invalid.admin.passwords`` 中的密码（默认为 ``admin``\ ）登录时，登录响应中会包含 ``password_change_required: true``\ ，并且在修改密码之前，该会话在搜索等 API 上会收到 ``403 password_change_required``\ （参见 :ref:`api-password-change-required`\ ）。主题按如下方式处理。

- 显示输入当前密码、新密码和确认密码的表单，并调用 ``POST /api/v2/auth/password``\ （参见 :doc:`../api/api-auth`\ ）。
- 修改成功后会话失效，请让用户使用新密码重新登录。
- 考虑到用户可能重新加载页面，不仅在登录响应时，在 API 返回 ``password_change_required`` 错误时也要显示该表单。

LDAP 用户只是在响应中带有 ``password_change_required``\ ，不会受到限制。

机器人挑战
----------

启用机器人挑战（Experimental，默认禁用。参见 :doc:`../config/bot-challenge`\ ）后，没有通行证的浏览器看到的是挑战页面而不是搜索页面。主题需要做的是处理 API 的响应。目标 API（默认为搜索、聊天、相关查询、相关内容以及 ``/api/v2/documents`` 之下的接口）在没有通行证或通行证过期时，以 HTTP 403 返回以下内容，其中没有 ``response``\ 。

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

收到该响应时，如果当前仍是搜索页面则重新加载页面，否则跳转到 ``challenge_url``\ 。请在两次尝试之间留出间隔，以免拒绝 Cookie 的浏览器陷入循环。

显示搜索结果
------------

- ``content_title`` 和 ``content_description`` 是经 |Fess| 转义后添加了高亮标签的 HTML。\ ``title``\ 、\ ``digest`` 等其他字段未经转义，请作为文本显示（例如使用 ``textContent``\ ）。
- 结果链接经由 ``go/`` 时会记录点击。参数请参见示例中的 ``addResult``\ 。
- 当 ``partial`` 为 ``true`` 且结果为 0 条时，表示的不是没有匹配，而是搜索未能执行（参见 :doc:`../api/api-search`\ ）。

折叠结果
--------

当设置为折叠搜索结果时，命中项带有 ``collapsed_docs_count``\ （它所代表的文档数）和 ``collapsed_docs_group``\ （表示该组的值）。将 ``collapsed_docs_group`` 的值指定给 ``collapse_group`` 参数进行搜索，会列出该组的文档。按什么折叠可通过 ``features.collapse_type`` 得知（参见 :doc:`../api/api-uiconfig`\ ）。

数据分析
--------

在“通用”页面设置了 Google Analytics 4 或 Google Tag Manager 的 ID 期间（参见 :doc:`../admin/general-guide`\ ），|Fess| 会将 ``js/analytics.js`` 添加到主题的入口文件中。当主题在搜索后于 ``document`` 上派发 ``fess:search:after``\ （将搜索的响应作为 ``detail``\ ）时，它会发送 ``search`` 事件；点击经由 ``go/`` 的结果链接时，会发送 ``select_content`` 事件。派发 ``fess:search:after`` 并通过 ``go/`` 链接结果的主题无需自行编写分析代码。两个 ID 都为空期间，不会发送任何内容。

错误页面
--------

错误界面也由主题显示。此时 ``index.html`` 中会插入 ``<meta name="x-fess-error-code">``\ ，其值根据 HTTP 状态码为 ``400``\ 、\ ``403``\ 、\ ``404``\ 、\ ``429``\ 、\ ``500``\ 、\ ``503`` 之一。

使用为 15.10 及更早版本制作的主题
=================================

15.11 中主题使用的 API 发生了以下变化。如果主题是为 15.9 及更早版本制作的，还请在 :doc:`../install/upgrade` 中确认不再从 Web 应用根目录提供的库。如果您的主题是修改后的内置主题副本，请重新复制 15.11 的内置主题，并在其上重新应用您的修改。

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 变化
     - 主题需要做的处理
   * - 命中项的 ``similar_docs_count``\ 、\ ``similar_docs_hash`` 变为 ``collapsed_docs_count``\ 、\ ``collapsed_docs_group``\ ，搜索参数 ``sdh`` 变为 ``collapse_group``\ 。旧名称不再读取。
     - 替换名称。否则打开折叠结果的链接不会显示，或者搜索不会限定到该组。
   * - 使用必须修改的密码登录的会话，在修改密码之前无法使用。
     - 添加 `修改密码`_ 的处理。没有该处理时，这样的用户无法搜索。
   * - 新增了机器人挑战（默认禁用）。
     - 启用时添加 `机器人挑战`_ 的处理。
   * - ``POST /api/v2/chat`` 对 LLM 的故障可能返回 ``503 service_unavailable`` 而不是 ``500``\ 。
     - 带聊天功能的主题应将 ``503`` 也作为错误处理（参见 :doc:`../api/api-chat`\ ）。
   * - 过长的 ``collapse_group`` 和 ``track_total_hits`` 返回 ``400 invalid_request``\ 。
     - 原样发送响应中所得值的主题无需处理。
   * - 新增了 Google Analytics 4 和 Google Tag Manager 的事件（未设置 ID 期间不会发送任何内容）。
     - 如果需要这些事件，请在搜索后派发 ``fess:search:after``\ ，并通过 ``go/`` 链接结果（参见 `数据分析`_\ ）。
   * - 为 ``author`` 等只保存一个值的字段指定了列表或映射的 ``theme.yml`` 不再被加载。
     - 将这类字段改为单个值（参见 :doc:`../install/upgrade`\ ）。

AI 摘要（参见 :doc:`../api/api-summary`\ ）是 15.11 新增的可选功能，不支持它，主题也能正常工作。升级的完整步骤和变更请参见 :doc:`../install/upgrade`\ 。
