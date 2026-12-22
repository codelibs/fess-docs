.. _theme-tutorial:

====================================
自作テーマの作り方
====================================

概要
====

|Fess| の検索画面は、 ``/api/v2/*`` API を利用するテーマで表示されます。独自のテーマは、次のどちらかの方法で作ります。

- 同梱のテーマ ``bootstrap`` を複製して変更します。見た目や文言を変えるだけなら、この方法が最も簡単です（ :ref:`theme-customize-bundled` を参照）。
- 一から作ります。このページでは、最小のテーマを例に説明します。

どちらの場合も、 `テーマで対応すること`_ を確認してください。以前の |Fess| 向けに作ったテーマを使う場合は、 `15.10 以前向けのテーマを使う場合`_ も確認してください。ディレクトリ構成、 ``theme.yml`` の項目、パッケージングと公開については :doc:`theme-development` を参照してください。

最小のテーマ
============

次の 3 つのファイルで、検索、ページ送り、まとめた結果の表示、ログインとログアウト、パスワードの変更、ボットチャレンジに対応したテーマになります。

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

作るときのポイントは次のとおりです。

- |Fess| は ``<head>`` の直後に ``<base href>`` を挿入します。API やページの URL は ``api/v2/...`` や ``search`` のように相対パスで書くと、コンテキストパスが違っても動作します。 ``href="#..."`` のリンクは、表示中のページではなく ``<base href>`` を基準にするので注意してください。
- ``index.html`` からテーマのファイルを参照するときは ``{{themePath}}/...`` と書きます。
- ``index.html`` には ``Content-Security-Policy`` ヘッダーが付くため、インラインのスクリプトは実行されません。スクリプトはファイルにしてください。外部の CDN のスクリプト、スタイルシート、フォントも読み込まれません。
- ``/`` 、 ``/search`` などの検索画面の各パスには、同じ ``index.html`` が返ります。このサンプルは、フォームを ``search`` に ``GET`` で送信し、URL の ``q`` を読んで検索します。
- サンプルは画面の文言を英語で直接書き、装飾をしていません。実際のテーマでは、必要に応じて多言語対応とスタイルを追加してください。

テーマを試すには、ディレクトリの中身を ZIP にまとめ、管理画面の [システム > テーマ] でアップロードして、デフォルトテーマに設定します（ :doc:`../admin/theme-guide` を参照）。

::

    $ cd minimal && zip -r ../minimal.zip .

テーマで対応すること
====================

API の詳細は :doc:`../api/api-overview` と各 API のページを参照してください。

応答の読み方
------------

v2 API の JSON は ``{"response": {"status": 0, ...}}`` の形で返ります。 ``status`` が ``0`` 以外の場合は、 ``error.code`` で処理を分けます。 ``message`` の文言で判定しないでください。ボットチャレンジやレート制限の応答、リバースプロキシなどが返すエラーページは、この形ではありません。 ``response`` がない応答もエラーとして扱ってください。

CSRF トークン
-------------

``POST`` 、 ``PUT`` 、 ``DELETE`` のリクエストには、 ``X-Fess-CSRF-Token`` ヘッダーが必要です（ログインは除きます）。値は ``GET /api/v2/ui/config`` の ``csrf_token`` か、ログインの応答の ``csrf_token`` を使います。ログイン、ログアウト、パスワード変更のたびに変わります。セッションが切れたあとの状態を変更するリクエストは ``401`` ではなく ``403 forbidden`` になるため、 ``GET /api/v2/auth/me`` でログイン状態を確認してください。

ログイン
--------

- ``GET /api/v2/ui/config`` の ``login_required`` が ``true`` のときは、ログインしていないユーザーにログインフォームを表示します。
- 検索などの API が ``401 auth_required`` を返したときも、ログインを求めます。入力したパスワードが誤っているときも ``auth_required`` になります。
- ``features.login_link`` が ``false`` でないときは、ログインの操作を表示します。SSO が有効な環境では値が文字列の ``sso/`` になるので、ログインフォームを開く代わりにそこへ移動します。
- ``features.sso_enabled`` が ``true`` の環境でログインが必要になったときも、同梱のテーマは ``sso/`` に移動します。上のサンプルは SSO に対応していません。

パスワードの変更
----------------

ローカルユーザーが ``password.invalid.admin.passwords`` に含まれるパスワード（既定では ``admin`` ）でログインすると、ログインの応答に ``password_change_required: true`` が含まれ、そのセッションはパスワードを変更するまで検索などに ``403 password_change_required`` を返します（ :ref:`api-password-change-required` を参照）。テーマは次のように対応します。

- 現在のパスワード、新しいパスワード、確認用のパスワードを入力するフォームを表示し、 ``POST /api/v2/auth/password`` を呼びます（ :doc:`../api/api-auth` を参照）。
- 変更に成功するとセッションは無効になるため、新しいパスワードでログインし直してもらいます。
- ページを再読み込みした場合にも備え、ログインの応答だけでなく、API の ``password_change_required`` エラーでもフォームを表示します。

LDAP のユーザーは、応答に ``password_change_required`` が付くだけで、制限されません。

ボットチャレンジ
----------------

ボットチャレンジ（ Experimental、既定では無効。 :doc:`../config/bot-challenge` を参照）を有効にすると、通行証のないブラウザーには、検索ページの代わりにチャレンジのページが表示されます。テーマ側で必要なのは API の応答への対応です。対象の API（既定では検索、チャット、関連クエリ、関連コンテンツ、 ``/api/v2/documents`` 以下）は、通行証がないか期限が切れていると、HTTP 403 で次の本文を返します。 ``response`` はありません。

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

この応答を受けたら、検索ページを表示したままならページを再読み込みし、そうでなければ ``challenge_url`` へ移動します。Cookie を受け付けないブラウザーで繰り返さないように、間隔をあけてください。

検索結果の表示
--------------

- ``content_title`` と ``content_description`` は、 |Fess| がエスケープして強調表示のタグを加えた HTML です。 ``title`` や ``digest`` などのほかのフィールドはエスケープされていないので、テキストとして表示してください（ ``textContent`` など）。
- 結果のリンクを ``go/`` にすると、クリックが記録されます。パラメーターはサンプルの ``addResult`` を参照してください。
- ``partial`` が ``true`` で結果が 0 件の場合は、該当なしではなく、検索を実行できなかったことを表します（ :doc:`../api/api-search` を参照）。

まとめた結果
------------

検索結果をまとめる設定のとき、ヒットは ``collapsed_docs_count`` （まとめた件数）と ``collapsed_docs_group`` （まとまりを表す値）を持ちます。 ``collapsed_docs_group`` の値を ``collapse_group`` パラメーターに指定して検索すると、そのまとまりのドキュメントが一覧になります。何でまとめているかは ``features.collapse_type`` でわかります（ :doc:`../api/api-uiconfig` を参照）。

アナリティクス
--------------

「全般」ページで Google Analytics 4 または Google Tag Manager の ID を設定している間、 |Fess| はテーマのエントリファイルに ``js/analytics.js`` を追加します。テーマが検索のあとに ``document`` で ``fess:search:after`` を発行すると（ ``detail`` に検索の応答を渡します）、 ``search`` イベントを送信し、 ``go/`` の結果リンクがクリックされると ``select_content`` イベントを送信します（ :doc:`../admin/general-guide` を参照）。 ``fess:search:after`` を発行し、結果を ``go/`` 経由でリンクするテーマは、独自の計測コードを書く必要がありません。2 つの ID がどちらも空の間は、何も送信されません。

エラーページ
------------

エラーの画面もテーマが表示します。このとき ``index.html`` には ``<meta name="x-fess-error-code">`` が挿入され、値は HTTP ステータスコードに応じた ``400`` 、 ``403`` 、 ``404`` 、 ``429`` 、 ``500`` 、 ``503`` のいずれかです。

15.10 以前向けのテーマを使う場合
==================================

15.11 では、テーマが利用する API が次のように変わりました。15.9 以前向けに作ったテーマは、Web アプリケーションのルートから配信されなくなったライブラリの扱いも :doc:`../install/upgrade` で確認してください。同梱のテーマを複製して作ったテーマは、15.11 の同梱テーマから複製し直して変更を再適用してください。

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 変わった点
     - テーマで必要な対応
   * - ヒットの ``similar_docs_count`` 、 ``similar_docs_hash`` が ``collapsed_docs_count`` 、 ``collapsed_docs_group`` になり、検索パラメーター ``sdh`` が ``collapse_group`` になりました。古い名前は読み取られません。
     - 名前を置き換えます。置き換えないと、まとめた結果を開くリンクが表示されないか、まとまりに絞り込まれません。
   * - 変更が必要なパスワードでログインしたセッションは、パスワードを変更するまで使えません。
     - `パスワードの変更`_ の対応を追加します。対応がないと、そのユーザーは検索できません。
   * - ボットチャレンジが追加されました（既定では無効）。
     - 有効にする場合は `ボットチャレンジ`_ の対応を追加します。
   * - ``POST /api/v2/chat`` は、LLM の失敗に ``500`` ではなく ``503 service_unavailable`` を返すことがあります。
     - チャット機能を持つテーマは、 ``503`` もエラーとして扱います（ :doc:`../api/api-chat` を参照）。
   * - 長すぎる ``collapse_group`` と ``track_total_hits`` は ``400 invalid_request`` になります。
     - 応答で受け取った値をそのまま送るテーマは、対応は不要です。
   * - Google Analytics 4 と Google Tag Manager のイベントが追加されました（ID を設定しない間は何も送信されません）。
     - イベントが必要なら、検索のあとに ``fess:search:after`` を発行し、結果を ``go/`` 経由でリンクします（ `アナリティクス`_ を参照）。
   * - ``author`` のように 1 つの値だけを持つ項目にリストやマッピングを指定した ``theme.yml`` は、読み込まれなくなりました。
     - その項目を 1 つの値にします（ :doc:`../install/upgrade` を参照）。

AI要約（ :doc:`../api/api-summary` を参照）は、15.11 で追加された任意の機能です。対応しなくても、テーマは動作します。アップグレード全体の手順と変更点は :doc:`../install/upgrade` を参照してください。
