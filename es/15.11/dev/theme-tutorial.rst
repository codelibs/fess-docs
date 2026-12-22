.. _theme-tutorial:

====================================
Cómo crear su propio tema
====================================

Visión General
==============

La pantalla de búsqueda de |Fess| la muestra un tema que utiliza la API ``/api/v2/*``. Puede crear su propio tema de dos maneras.

- Copie el tema incluido ``bootstrap`` y modifique la copia. Es la forma más sencilla cuando solo cambia el aspecto o los textos (consulte :ref:`theme-customize-bundled`).
- Escríbalo desde cero. Esta página lo explica con un tema mínimo.

En ambos casos, revise `Lo que debe gestionar un tema`_. Si utiliza un tema creado para una versión anterior de |Fess|, revise también `Uso de un tema creado para 15.10 o anterior`_. Para la estructura de directorios, los campos de ``theme.yml``, el empaquetado y la publicación, consulte :doc:`theme-development`.

Un tema mínimo
==============

Los tres archivos siguientes forman un tema que gestiona la búsqueda, la paginación, los resultados contraídos, el inicio y cierre de sesión, el cambio de contraseña y el desafío para bots.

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

Tenga en cuenta los siguientes puntos.

- |Fess| inserta ``<base href>`` justo después de ``<head>``. Escriba las URL de la API y de las páginas como rutas relativas, como ``api/v2/...`` y ``search``, para que funcionen con cualquier ruta de contexto. Observe que un enlace ``href="#..."`` se resuelve respecto a ``<base href>``, no respecto a la página en pantalla.
- Haga referencia a los archivos del tema desde ``index.html`` como ``{{themePath}}/...``.
- ``index.html`` se sirve con un encabezado ``Content-Security-Policy``, por lo que los scripts en línea no se ejecutan. Coloque los scripts en archivos. Los scripts, las hojas de estilo y las fuentes de un CDN externo tampoco se cargan.
- Se devuelve el mismo ``index.html`` para cada ruta de la pantalla de búsqueda, como ``/`` y ``/search``. Este ejemplo envía el formulario a ``search`` con ``GET`` y busca el ``q`` de la URL.
- El ejemplo tiene los textos escritos directamente en inglés y no tiene estilos. En un tema real, añada la localización y los estilos que necesite.

Para probar el tema, comprima el contenido del directorio en un archivo ZIP, súbalo en [Sistema > Tema] de la pantalla de administración y establézcalo como tema predeterminado (consulte :doc:`../admin/theme-guide`).

::

    $ cd minimal && zip -r ../minimal.zip .

Lo que debe gestionar un tema
=============================

Para los detalles de la API, consulte :doc:`../api/api-overview` y la página de cada API.

Lectura de una respuesta
------------------------

El JSON de la API v2 tiene la forma ``{"response": {"status": 0, ...}}``. Cuando ``status`` no es ``0``, decida qué hacer según ``error.code``. No decida según el texto de ``message``. Las respuestas del desafío para bots y de la limitación de tasa, así como las páginas de error de un proxy inverso, no tienen esta forma. Trate también como error una respuesta sin ``response``.

Token CSRF
----------

Las solicitudes ``POST``, ``PUT`` y ``DELETE`` necesitan el encabezado ``X-Fess-CSRF-Token`` (el inicio de sesión no). Utilice el ``csrf_token`` de ``GET /api/v2/ui/config`` o de la respuesta del inicio de sesión. Cambia en cada inicio de sesión, cierre de sesión y cambio de contraseña. Una solicitud que cambia el estado, posterior al fin de la sesión, se responde con ``403 forbidden``, no con ``401``, así que compruebe el estado de la sesión con ``GET /api/v2/auth/me``.

Inicio de sesión
----------------

- Cuando ``login_required`` de ``GET /api/v2/ui/config`` es ``true``, muestre un formulario de inicio de sesión al usuario que no haya iniciado sesión.
- Pida también que se inicie sesión cuando la búsqueda u otra API responda ``401 auth_required``. Una contraseña incorrecta también recibe ``auth_required``.
- Ofrezca el inicio de sesión salvo que ``features.login_link`` sea ``false``. Si SSO está habilitado, el valor es la cadena ``sso/``: vaya allí en lugar de abrir un formulario.
- Si ``features.sso_enabled`` es ``true``, el tema incluido también va a ``sso/`` cuando se necesita iniciar sesión. El ejemplo anterior no admite SSO.

Cambio de contraseña
--------------------

Cuando un usuario local inicia sesión con una contraseña incluida en ``password.invalid.admin.passwords`` (``admin`` de forma predeterminada), la respuesta del inicio de sesión contiene ``password_change_required: true``, y la búsqueda y las demás API responden a esa sesión ``403 password_change_required`` hasta que se cambie la contraseña (consulte :ref:`api-password-change-required`). Un tema lo gestiona así.

- Muestre un formulario con la contraseña actual, la nueva y su confirmación, y llame a ``POST /api/v2/auth/password`` (consulte :doc:`../api/api-auth`).
- Un cambio correcto finaliza la sesión, así que pida al usuario que vuelva a iniciarla con la nueva contraseña.
- El usuario puede haber recargado la página: muestre el formulario no solo por la respuesta del inicio de sesión, sino también por el error ``password_change_required`` de la API.

Un usuario de LDAP solo recibe ``password_change_required`` en la respuesta y no queda restringido.

Desafío para bots
-----------------

Cuando el desafío para bots está habilitado (experimental, desactivado de forma predeterminada; consulte :doc:`../config/bot-challenge`), un navegador sin pase recibe la página del desafío en lugar de la página de búsqueda. Lo que debe hacer un tema es gestionar la respuesta de la API. Las API afectadas (de forma predeterminada la búsqueda, el chat, las consultas relacionadas, el contenido relacionado y todo lo que está bajo ``/api/v2/documents``) responden HTTP 403 con el siguiente cuerpo cuando no hay pase o ha caducado. No tiene ``response``.

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

Ante esta respuesta, recargue la página si sigue siendo la de búsqueda y, en caso contrario, vaya a ``challenge_url``. Deje un tiempo entre intentos, para que un navegador que rechaza las cookies no entre en un bucle.

Presentación de los resultados
------------------------------

- ``content_title`` y ``content_description`` son HTML que |Fess| ha escapado y al que después ha añadido etiquetas de resaltado. Los demás campos, como ``title`` y ``digest``, no están escapados: muéstrelos como texto (por ejemplo con ``textContent``).
- Un enlace de resultado que pasa por ``go/`` registra el clic. Consulte los parámetros en ``addResult`` del ejemplo.
- Cuando ``partial`` es ``true`` y no hay resultados, no significa que no haya coincidencias, sino que la búsqueda no se pudo ejecutar (consulte :doc:`../api/api-search`).

Resultados contraídos
---------------------

Cuando los resultados de búsqueda se contraen, un resultado tiene ``collapsed_docs_count`` (el número de documentos que representa) y ``collapsed_docs_group`` (el valor que identifica el grupo). Una búsqueda con el valor de ``collapsed_docs_group`` en el parámetro ``collapse_group`` enumera los documentos del grupo. ``features.collapse_type`` indica según qué criterio se contraen (consulte :doc:`../api/api-uiconfig`).

Analítica
---------

Mientras haya un ID de Google Analytics 4 o de Google Tag Manager configurado en la página "General" (consulte :doc:`../admin/general-guide`), |Fess| añade ``js/analytics.js`` al HTML de entrada del tema. Envía el evento ``search`` cuando el tema emite ``fess:search:after`` en ``document`` después de una búsqueda, con la respuesta de la búsqueda como ``detail``, y el evento ``select_content`` cuando se hace clic en un enlace de resultado ``go/``. Un tema que emite ``fess:search:after`` y enlaza sus resultados mediante ``go/`` no necesita código de analítica propio. No se envía nada mientras ambos ID estén vacíos.

Páginas de error
----------------

El tema también muestra las pantallas de error. En ese caso ``index.html`` recibe un elemento ``<meta name="x-fess-error-code">``, cuyo valor es ``400``, ``403``, ``404``, ``429``, ``500`` o ``503``, según el estado HTTP.

Uso de un tema creado para 15.10 o anterior
===========================================

En 15.11, la API que utilizan los temas cambió como sigue. Para un tema creado para 15.9 o anterior, compruebe además en :doc:`../install/upgrade` qué bibliotecas ya no se sirven desde la raíz de la aplicación web. Si su tema es una copia modificada del tema incluido, vuelva a copiar el tema incluido de 15.11 y aplique en él sus cambios.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Cambio
     - Qué necesita el tema
   * - ``similar_docs_count`` y ``similar_docs_hash`` de un resultado son ahora ``collapsed_docs_count`` y ``collapsed_docs_group``, y el parámetro de búsqueda ``sdh`` es ahora ``collapse_group``. Los nombres antiguos no se leen.
     - Sustituya los nombres. En caso contrario no aparece el enlace que abre los resultados contraídos, o la búsqueda no se limita al grupo.
   * - Una sesión iniciada con una contraseña que debe cambiarse no puede usarse hasta que se cambie.
     - Añada la gestión del `Cambio de contraseña`_. Sin ella, ese usuario no puede buscar.
   * - Se añadió el desafío para bots (desactivado de forma predeterminada).
     - Si lo habilita, añada la gestión del `Desafío para bots`_.
   * - ``POST /api/v2/chat`` puede responder a un fallo del LLM con ``503 service_unavailable`` en lugar de ``500``.
     - Un tema con función de chat trata también ``503`` como error (consulte :doc:`../api/api-chat`).
   * - Un ``collapse_group`` o ``track_total_hits`` demasiado largo recibe ``400 invalid_request``.
     - Nada que hacer si el tema envía los valores que recibió en las respuestas.
   * - Se añadieron los eventos para Google Analytics 4 y Google Tag Manager (no se envía nada mientras no haya ningún ID configurado).
     - Emita ``fess:search:after`` después de una búsqueda y enlace los resultados mediante ``go/`` (consulte `Analítica`_), si desea los eventos.
   * - Un ``theme.yml`` que da una lista o un mapeo a un campo que contiene un solo valor, como ``author``, ya no se carga.
     - Dé a ese campo un único valor (consulte :doc:`../install/upgrade`).

El resumen con IA (consulte :doc:`../api/api-summary`) es una función opcional añadida en 15.11. Un tema funciona sin ella. Para el procedimiento completo de actualización y todos los cambios, consulte :doc:`../install/upgrade`.
