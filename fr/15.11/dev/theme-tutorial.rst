.. _theme-tutorial:

====================================
Créer votre propre thème
====================================

Aperçu
======

L'écran de recherche de |Fess| est affiché par un thème qui utilise l'API ``/api/v2/*``. Vous pouvez créer votre propre thème de deux façons.

- Copiez le thème fourni ``bootstrap`` et modifiez la copie. C'est la façon la plus simple si vous ne changez que l'apparence ou les textes (voir :ref:`theme-customize-bundled`).
- Écrivez-en un à partir de zéro. Cette page l'explique avec un thème minimal.

Dans les deux cas, vérifiez `Ce qu'un thème doit gérer`_. Si vous utilisez un thème créé pour une version antérieure de |Fess|, vérifiez aussi `Utiliser un thème créé pour 15.10 ou antérieur`_. Pour la structure des répertoires, les champs de ``theme.yml``, l'empaquetage et la publication, voir :doc:`theme-development`.

Un thème minimal
================

Les trois fichiers suivants forment un thème qui gère la recherche, la pagination, les résultats regroupés, la connexion et la déconnexion, le changement de mot de passe et le défi anti-bot.

::

    minimal/
    ├── theme.yml
    ├── index.html
    └── assets/
        └── app.js

``theme.yml`` :

.. code-block:: yaml

    apiVersion: fess.codelibs.org/v1
    kind: StaticTheme
    name: minimal
    displayName: "Minimal Theme"
    version: "15.11.0"
    minFessVersion: "15.11"

``index.html`` :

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

``assets/app.js`` :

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

Gardez à l'esprit les points suivants.

- |Fess| insère ``<base href>`` juste après ``<head>``. Écrivez les URL de l'API et des pages en chemins relatifs, comme ``api/v2/...`` et ``search``, pour qu'elles fonctionnent quel que soit le chemin de contexte. Notez qu'un lien ``href="#..."`` est résolu par rapport à ``<base href>``, et non par rapport à la page affichée.
- Référencez les fichiers du thème depuis ``index.html`` sous la forme ``{{themePath}}/...``.
- ``index.html`` est servi avec un en-tête ``Content-Security-Policy`` : les scripts en ligne ne s'exécutent donc pas. Placez les scripts dans des fichiers. Les scripts, les feuilles de style et les polices d'un CDN externe ne sont pas chargés non plus.
- Le même ``index.html`` est renvoyé pour chaque chemin de l'écran de recherche, comme ``/`` et ``/search``. Cet exemple envoie le formulaire à ``search`` avec ``GET`` et recherche le ``q`` de l'URL.
- Les textes de l'exemple sont écrits directement en anglais et il n'a pas de style. Dans un vrai thème, ajoutez la prise en charge multilingue et les styles dont vous avez besoin.

Pour essayer le thème, placez le contenu du répertoire dans un fichier ZIP, téléversez-le dans [Système > Thème] de l'écran d'administration et définissez-le comme thème par défaut (voir :doc:`../admin/theme-guide`).

::

    $ cd minimal && zip -r ../minimal.zip .

Ce qu'un thème doit gérer
=========================

Pour le détail de l'API, voir :doc:`../api/api-overview` et la page de chaque API.

Lire une réponse
----------------

Le JSON de l'API v2 a la forme ``{"response": {"status": 0, ...}}``. Lorsque ``status`` n'est pas ``0``, décidez quoi faire d'après ``error.code``. Ne vous fiez pas au texte de ``message``. Les réponses du défi anti-bot et de la limitation de débit, ainsi que les pages d'erreur d'un proxy inverse, n'ont pas cette forme. Traitez aussi comme une erreur une réponse sans ``response``.

Jeton CSRF
----------

Les requêtes ``POST``, ``PUT`` et ``DELETE`` nécessitent l'en-tête ``X-Fess-CSRF-Token`` (la connexion n'en a pas besoin). Utilisez le ``csrf_token`` de ``GET /api/v2/ui/config`` ou de la réponse de connexion. Il change à chaque connexion, déconnexion et changement de mot de passe. Une requête modifiant l'état envoyée après la fin de la session reçoit ``403 forbidden``, et non ``401`` : vérifiez donc l'état de connexion avec ``GET /api/v2/auth/me``.

Connexion
---------

- Lorsque ``login_required`` de ``GET /api/v2/ui/config`` vaut ``true``, affichez un formulaire de connexion à l'utilisateur non connecté.
- Demandez aussi une connexion lorsque la recherche ou une autre API répond ``401 auth_required``. Un mot de passe erroné reçoit également ``auth_required``.
- Proposez la connexion sauf si ``features.login_link`` vaut ``false``. Lorsque le SSO est activé, la valeur est la chaîne ``sso/`` : allez à cette adresse au lieu d'ouvrir un formulaire.
- Lorsque ``features.sso_enabled`` vaut ``true``, le thème fourni va aussi vers ``sso/`` quand une connexion est nécessaire. L'exemple ci-dessus ne prend pas en charge le SSO.

Changement de mot de passe
--------------------------

Lorsqu'un utilisateur local se connecte avec un mot de passe figurant dans ``password.invalid.admin.passwords`` (``admin`` par défaut), la réponse de connexion contient ``password_change_required: true``, et la recherche et les autres API répondent ``403 password_change_required`` à cette session jusqu'au changement du mot de passe (voir :ref:`api-password-change-required`). Un thème le gère ainsi.

- Affichez un formulaire pour le mot de passe actuel, le nouveau et sa confirmation, et appelez ``POST /api/v2/auth/password`` (voir :doc:`../api/api-auth`).
- Un changement réussi met fin à la session : faites reconnecter l'utilisateur avec le nouveau mot de passe.
- L'utilisateur a pu recharger la page : affichez le formulaire non seulement d'après la réponse de connexion, mais aussi sur l'erreur ``password_change_required`` de l'API.

Un utilisateur LDAP reçoit seulement ``password_change_required`` dans la réponse et n'est pas restreint.

Défi anti-bot
----------------

Lorsque le défi anti-bot est activé (expérimental, désactivé par défaut ; voir :doc:`../config/bot-challenge`), un navigateur sans pass reçoit la page du défi à la place de la page de recherche. Ce qu'un thème doit faire, c'est gérer la réponse de l'API. Les API concernées (par défaut la recherche, le chat, les requêtes associées, le contenu associé et tout ce qui se trouve sous ``/api/v2/documents``) répondent HTTP 403 avec le corps suivant lorsqu'il n'y a pas de pass ou qu'il a expiré. Il ne contient pas de ``response``.

.. code-block:: json

    {"error":"challenge_required","message":"...","challenge_url":"/search"}

À cette réponse, rechargez la page si c'est toujours la page de recherche, et sinon allez à ``challenge_url``. Laissez un délai entre les tentatives, afin qu'un navigateur qui refuse les cookies ne boucle pas.

Afficher les résultats
----------------------

- ``content_title`` et ``content_description`` sont du HTML que |Fess| a échappé puis complété de balises de mise en évidence. Les autres champs, comme ``title`` et ``digest``, ne sont pas échappés : affichez-les comme du texte (par exemple avec ``textContent``).
- Un lien de résultat qui passe par ``go/`` enregistre le clic. Voir les paramètres dans ``addResult`` de l'exemple.
- Lorsque ``partial`` vaut ``true`` et qu'il n'y a aucun résultat, cela ne signifie pas que rien ne correspond, mais que la recherche n'a pas pu être exécutée (voir :doc:`../api/api-search`).

Résultats regroupés
-------------------

Lorsque les résultats de recherche sont regroupés, un résultat possède ``collapsed_docs_count`` (le nombre de documents qu'il représente) et ``collapsed_docs_group`` (la valeur qui identifie le groupe). Une recherche avec la valeur de ``collapsed_docs_group`` dans le paramètre ``collapse_group`` liste les documents du groupe. ``features.collapse_type`` indique le critère de regroupement (voir :doc:`../api/api-uiconfig`).

Analytics
---------

Tant qu'un ID de mesure Google Analytics 4 ou un ID de conteneur Google Tag Manager est défini dans la page « Général » (voir :doc:`../admin/general-guide`), |Fess| ajoute ``js/analytics.js`` au fichier d'entrée du thème. Il envoie l'événement ``search`` lorsque le thème déclenche ``fess:search:after`` sur ``document`` après une recherche, avec la réponse de la recherche comme ``detail``, et l'événement ``select_content`` lorsqu'un lien de résultat ``go/`` est cliqué. Un thème qui déclenche ``fess:search:after`` et dont les liens de résultat passent par ``go/`` n'a besoin d'aucun code d'analyse propre. Rien n'est envoyé tant que les deux ID sont vides.

Pages d'erreur
--------------

Le thème affiche aussi les écrans d'erreur. ``index.html`` reçoit alors un élément ``<meta name="x-fess-error-code">``, dont la valeur est ``400``, ``403``, ``404``, ``429``, ``500`` ou ``503``, selon le statut HTTP.

Utiliser un thème créé pour 15.10 ou antérieur
==============================================

En 15.11, l'API utilisée par les thèmes a changé comme suit. Pour un thème créé pour 15.9 ou antérieur, vérifiez aussi dans :doc:`../install/upgrade` quelles bibliothèques ne sont plus servies depuis la racine de l'application web. Si votre thème est une copie modifiée du thème fourni, copiez à nouveau le thème fourni de la version 15.11 et appliquez-y vos modifications.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Changement
     - Ce que le thème doit faire
   * - ``similar_docs_count`` et ``similar_docs_hash`` d'un résultat sont devenus ``collapsed_docs_count`` et ``collapsed_docs_group``, et le paramètre de recherche ``sdh`` est devenu ``collapse_group``. Les anciens noms ne sont plus lus.
     - Remplacez les noms. Sinon, le lien qui ouvre les résultats regroupés n'apparaît pas, ou la recherche n'est pas limitée au groupe.
   * - Une session ouverte avec un mot de passe à changer n'est pas utilisable tant qu'il n'est pas changé.
     - Ajoutez la gestion du `Changement de mot de passe`_. Sans elle, cet utilisateur ne peut pas effectuer de recherche.
   * - Le défi anti-bot a été ajouté (désactivé par défaut).
     - Si vous l'activez, ajoutez la gestion du `Défi anti-bot`_.
   * - ``POST /api/v2/chat`` peut répondre à un échec du LLM par ``503 service_unavailable`` au lieu de ``500``.
     - Un thème avec une fonction de chat traite aussi ``503`` comme une erreur (voir :doc:`../api/api-chat`).
   * - Un ``collapse_group`` ou un ``track_total_hits`` trop long reçoit ``400 invalid_request``.
     - Rien à faire pour un thème qui envoie les valeurs reçues dans les réponses.
   * - Les événements pour Google Analytics 4 et Google Tag Manager ont été ajoutés (rien n'est envoyé tant qu'aucun ID n'est défini).
     - Déclenchez ``fess:search:after`` après une recherche et faites passer les liens de résultat par ``go/`` (voir `Analytics`_), si vous voulez ces événements.
   * - Un ``theme.yml`` qui donne une liste ou un mappage à un champ qui ne contient qu'une valeur, comme ``author``, n'est plus chargé.
     - Donnez à un tel champ une valeur unique (voir :doc:`../install/upgrade`).

Le résumé IA (voir :doc:`../api/api-summary`) est une fonction facultative ajoutée en 15.11. Un thème fonctionne sans elle. Pour la procédure de mise à niveau complète et tous les changements, voir :doc:`../install/upgrade`.
