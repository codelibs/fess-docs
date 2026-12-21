.. _theme-tutorial:

====================================
Ein eigenes Theme erstellen
====================================

Übersicht
=========

Die Suchoberfläche von |Fess| wird von einem Theme dargestellt, das die ``/api/v2/*`` API nutzt. Ein eigenes Theme können Sie auf zwei Wegen erstellen.

- Kopieren Sie das mitgelieferte Theme ``bootstrap`` und ändern Sie die Kopie. Das ist der einfachste Weg, wenn Sie nur Aussehen oder Texte ändern (siehe :ref:`theme-customize-bundled`).
- Schreiben Sie eines von Grund auf. Diese Seite erklärt das anhand eines minimalen Themes.

Prüfen Sie in beiden Fällen `Was ein Theme behandeln muss`_. Wenn Sie ein Theme verwenden, das für ein früheres |Fess| erstellt wurde, prüfen Sie auch `Ein Theme für 15.10 oder früher verwenden`_. Zur Verzeichnisstruktur, zu den Feldern von ``theme.yml``, zum Paketieren und Veröffentlichen siehe :doc:`theme-development`.

Ein minimales Theme
===================

Die folgenden drei Dateien ergeben ein Theme, das Suche, Blättern, zusammengefasste Treffer, An- und Abmeldung, Passwortänderung und die Bot-Challenge behandelt.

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

Beachten Sie dabei Folgendes.

- |Fess| fügt direkt nach ``<head>`` ein ``<base href>`` ein. Schreiben Sie die URLs der API und der Seiten als relative Pfade wie ``api/v2/...`` und ``search``, dann funktionieren sie unter jedem Kontextpfad. Beachten Sie, dass ein Link ``href="#..."`` relativ zu ``<base href>`` aufgelöst wird und nicht zur angezeigten Seite.
- Verweisen Sie in ``index.html`` auf die Dateien des Themes mit ``{{themePath}}/...``.
- ``index.html`` wird mit einem ``Content-Security-Policy``-Header ausgeliefert, daher werden Inline-Skripte nicht ausgeführt. Legen Sie Skripte in Dateien ab. Skripte, Stylesheets und Schriftarten von einem externen CDN werden ebenfalls nicht geladen.
- Für jeden Pfad der Suchoberfläche, etwa ``/`` und ``/search``, wird dieselbe ``index.html`` zurückgegeben. Dieses Beispiel sendet das Formular mit ``GET`` an ``search`` und sucht nach dem ``q`` der URL.
- Die Texte des Beispiels stehen direkt auf Englisch im Code, und es hat kein Styling. Ergänzen Sie in einem echten Theme nach Bedarf Mehrsprachigkeit und Styles.

Um das Theme auszuprobieren, packen Sie den Inhalt des Verzeichnisses in eine ZIP-Datei, laden Sie sie in der Verwaltungsoberfläche unter [System > Theme] hoch und setzen Sie es als Standard-Theme (siehe :doc:`../admin/theme-guide`).

::

    $ cd minimal && zip -r ../minimal.zip .

Was ein Theme behandeln muss
============================

Einzelheiten zur API finden Sie unter :doc:`../api/api-overview` und auf der Seite der jeweiligen API.

Antworten auswerten
-------------------

Das JSON der v2 API hat die Form ``{"response": {"status": 0, ...}}``. Ist ``status`` nicht ``0``, entscheiden Sie anhand von ``error.code``, was zu tun ist. Entscheiden Sie nicht anhand des Wortlauts von ``message``. Die Antworten der Bot-Challenge und der Ratenbegrenzung sowie Fehlerseiten eines Reverse-Proxys haben diese Form nicht. Behandeln Sie auch eine Antwort ohne ``response`` als Fehler.

CSRF-Token
----------

``POST``-, ``PUT``- und ``DELETE``-Anfragen benötigen den Header ``X-Fess-CSRF-Token`` (die Anmeldung nicht). Verwenden Sie das ``csrf_token`` aus ``GET /api/v2/ui/config`` oder aus der Antwort der Anmeldung. Es ändert sich bei jeder Anmeldung, Abmeldung und Passwortänderung. Eine zustandsändernde Anfrage nach Ende der Sitzung wird mit ``403 forbidden`` beantwortet, nicht mit ``401``; prüfen Sie deshalb den Anmeldestatus mit ``GET /api/v2/auth/me``.

Anmeldung
---------

- Ist ``login_required`` von ``GET /api/v2/ui/config`` ``true``, zeigen Sie einem nicht angemeldeten Benutzer ein Anmeldeformular.
- Fordern Sie auch dann zur Anmeldung auf, wenn die Suche oder eine andere API mit ``401 auth_required`` antwortet. Ein falsches Passwort ergibt ebenfalls ``auth_required``.
- Bieten Sie eine Anmeldung an, sofern ``features.login_link`` nicht ``false`` ist. Ist SSO aktiviert, ist der Wert die Zeichenkette ``sso/``: Wechseln Sie dorthin, statt ein Anmeldeformular zu öffnen.
- Ist ``features.sso_enabled`` ``true``, wechselt das mitgelieferte Theme auch dann zu ``sso/``, wenn eine Anmeldung nötig wird. Das obige Beispiel unterstützt SSO nicht.

Passwortänderung
----------------

Meldet sich ein lokaler Benutzer mit einem Passwort an, das in ``password.invalid.admin.passwords`` aufgeführt ist (standardmäßig ``admin``), enthält die Antwort der Anmeldung ``password_change_required: true``, und die Suche und andere APIs antworten dieser Sitzung mit ``403 password_change_required``, bis das Passwort geändert ist (siehe :ref:`api-password-change-required`). Ein Theme behandelt das so.

- Zeigen Sie ein Formular für das aktuelle Passwort, das neue Passwort und dessen Bestätigung und rufen Sie ``POST /api/v2/auth/password`` auf (siehe :doc:`../api/api-auth`).
- Eine erfolgreiche Änderung beendet die Sitzung; lassen Sie den Benutzer sich mit dem neuen Passwort erneut anmelden.
- Der Benutzer kann die Seite neu geladen haben: Zeigen Sie das Formular nicht nur nach der Antwort der Anmeldung, sondern auch beim Fehler ``password_change_required`` der API.

Ein LDAP-Benutzer erhält nur ``password_change_required`` in der Antwort und wird nicht eingeschränkt.

Bot-Challenge
-------------

Ist die Bot-Challenge aktiviert (experimentell, standardmäßig aus; siehe :doc:`../config/bot-challenge`), erhält ein Browser ohne Pass statt der Suchseite die Challenge-Seite. Ein Theme muss die Antwort der API behandeln. Die betroffenen APIs (standardmäßig Suche, Chat, verwandte Suchanfragen, verwandte Inhalte und alles unter ``/api/v2/documents``) antworten ohne oder mit abgelaufenem Pass mit HTTP 403 und folgendem Inhalt. Er enthält kein ``response``.

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

Laden Sie bei dieser Antwort die Seite neu, wenn noch die Suchseite angezeigt wird, und wechseln Sie andernfalls zu ``challenge_url``. Lassen Sie zwischen den Versuchen etwas Zeit, damit ein Browser, der Cookies ablehnt, nicht in eine Schleife gerät.

Treffer anzeigen
----------------

- ``content_title`` und ``content_description`` sind HTML, das |Fess| maskiert und dann um Hervorhebungs-Tags ergänzt hat. Die anderen Felder wie ``title`` und ``digest`` sind nicht maskiert: Zeigen Sie sie als Text an (zum Beispiel mit ``textContent``).
- Ein Trefferlink über ``go/`` zeichnet den Klick auf. Die Parameter sehen Sie in ``addResult`` des Beispiels.
- Ist ``partial`` ``true`` und gibt es keine Treffer, bedeutet das nicht, dass nichts gefunden wurde, sondern dass die Suche nicht ausgeführt werden konnte (siehe :doc:`../api/api-search`).

Zusammengefasste Treffer
------------------------

Werden die Suchergebnisse zusammengefasst, hat ein Treffer ``collapsed_docs_count`` (die Anzahl der Dokumente, für die er steht) und ``collapsed_docs_group`` (den Wert, der die Gruppe bezeichnet). Eine Suche mit dem Wert von ``collapsed_docs_group`` im Parameter ``collapse_group`` listet die Dokumente der Gruppe auf. Wonach zusammengefasst wird, zeigt ``features.collapse_type`` (siehe :doc:`../api/api-uiconfig`).

Analytics
---------

Solange auf der Seite „Allgemein“ (siehe :doc:`../admin/general-guide`) eine Google-Analytics-4-Mess-ID oder eine Google-Tag-Manager-Container-ID gesetzt ist, ergänzt |Fess| ``js/analytics.js`` in der Einstiegsdatei des Themes. Das Skript sendet das Ereignis ``search``, wenn das Theme nach einer Suche ``fess:search:after`` auf ``document`` auslöst, mit der Antwort der Suche als ``detail``, und das Ereignis ``select_content``, wenn ein Ergebnislink über ``go/`` angeklickt wird. Ein Theme, das ``fess:search:after`` auslöst und seine Ergebnisse über ``go/`` verlinkt, benötigt keinen eigenen Analytics-Code. Solange beide IDs leer sind, wird nichts gesendet.

Fehlerseiten
------------

Auch die Fehleransichten zeigt das Theme. ``index.html`` erhält dann ein Element ``<meta name="x-fess-error-code">``, dessen Wert je nach HTTP-Status ``400``, ``403``, ``404``, ``429``, ``500`` oder ``503`` ist.

Ein Theme für 15.10 oder früher verwenden
=========================================

In 15.11 hat sich die von Themes genutzte API wie folgt geändert. Prüfen Sie bei einem Theme für 15.9 oder früher außerdem unter :doc:`../install/upgrade`, welche Bibliotheken nicht mehr aus dem Wurzelverzeichnis der Webanwendung ausgeliefert werden. Ist Ihr Theme eine geänderte Kopie des mitgelieferten Themes, kopieren Sie das mitgelieferte Theme von 15.11 erneut und übertragen Sie Ihre Änderungen darauf.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Änderung
     - Erforderlich im Theme
   * - ``similar_docs_count`` und ``similar_docs_hash`` eines Treffers heißen jetzt ``collapsed_docs_count`` und ``collapsed_docs_group``, und der Suchparameter ``sdh`` heißt jetzt ``collapse_group``. Die alten Namen werden nicht mehr gelesen.
     - Ersetzen Sie die Namen. Sonst erscheint der Link zum Öffnen zusammengefasster Treffer nicht, oder die Suche wird nicht auf die Gruppe eingeschränkt.
   * - Eine Sitzung, die mit einem zu ändernden Passwort angemeldet wurde, ist erst nach der Änderung nutzbar.
     - Ergänzen Sie die Behandlung der `Passwortänderung`_. Ohne sie kann ein solcher Benutzer nicht suchen.
   * - Die Bot-Challenge ist neu (standardmäßig aus).
     - Ergänzen Sie die Behandlung der `Bot-Challenge`_, wenn Sie sie aktivieren.
   * - ``POST /api/v2/chat`` kann einen Fehler des LLM mit ``503 service_unavailable`` statt ``500`` beantworten.
     - Ein Theme mit Chat-Funktion behandelt auch ``503`` als Fehler (siehe :doc:`../api/api-chat`).
   * - Ein zu langes ``collapse_group`` oder ``track_total_hits`` ergibt ``400 invalid_request``.
     - Nichts zu tun, wenn das Theme die in Antworten erhaltenen Werte sendet.
   * - Die Ereignisse für Google Analytics 4 und Google Tag Manager wurden hinzugefügt (solange keine ID gesetzt ist, wird nichts gesendet).
     - Lösen Sie nach einer Suche ``fess:search:after`` aus und verlinken Sie die Ergebnisse über ``go/`` (siehe `Analytics`_), wenn Sie die Ereignisse wünschen.
   * - Eine ``theme.yml``, die einem Feld, das einen einzelnen Wert enthält, etwa ``author``, eine Liste oder eine Zuordnung gibt, wird nicht mehr geladen.
     - Geben Sie einem solchen Feld einen einzelnen Wert (siehe :doc:`../install/upgrade`).

Die KI-Zusammenfassung (siehe :doc:`../api/api-summary`) ist eine in 15.11 hinzugekommene optionale Funktion. Ein Theme funktioniert auch ohne sie. Den gesamten Ablauf des Upgrades und alle Änderungen finden Sie unter :doc:`../install/upgrade`.
