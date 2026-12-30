=======================
Vue d'ensemble de l'API
=======================


API fournies par |Fess|
=======================

Ce document décrit les API Web (v2) fournies par |Fess|.
En utilisant ces API, vous pouvez intégrer |Fess| comme serveur de recherche dans vos systèmes Web existants ou dans des applications monopage (SPA).

.. note::

   Dans |Fess| 15.7, l'API a été remaniée en **v2**. L'ancienne API de recherche JSON
   ``/api/v1`` et l'API de chat ont été supprimées et fusionnées dans ``/api/v2``.
   Les clients utilisant ``/api/v1`` doivent migrer vers ``/api/v2``.

URL de base
===========

Les points de terminaison de l'API v2 de |Fess| sont fournis à l'URL de base suivante.

::

    http://<Server Name>/api/v2/

Par exemple, dans un environnement local :

::

    http://localhost:8080/api/v2/

Enveloppe de réponse
====================

Toutes les réponses JSON de la v2 sont retournées dans une structure d'enveloppe commune.

::

    {
      "response": {
        "status": 0,
        ...
      }
    }

``response.status`` indique le résultat du traitement, en reprenant la convention de la v1.

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Valeurs de status

   * - 0
     - Succès
   * - 1
     - Erreur client
   * - 9
     - Erreur système

Tableau : Valeurs de status

Notez que ``response.status >= 1`` correspond toujours à un code de statut HTTP ``400`` ou supérieur.

Noms des champs
---------------

Toutes les clés JSON — corps de requête, corps de réponse et données d'événements SSE inclus — utilisent le format ``snake_case``.

Réponse d'erreur
================

En cas d'erreur, un objet ``error`` est ajouté à l'enveloppe.

::

    {
      "response": {
        "status": 1,
        "error": {
          "code": "invalid_request",
          "message": "..."
        }
      }
    }

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Éléments de error

   * - code
     - Code d'erreur stable (``snake_case``). Il est recommandé que les clients localisent les messages en se basant sur cette valeur.
   * - message
     - Message d'erreur lisible par l'utilisateur. Les messages qui disposent d'une traduction, comme le refus de paramètres de recherche ou d'entrées de l'API des tags, sont renvoyés dans la langue de l'en-tête de requête ``Accept-Language`` (en anglais si la requête n'a pas d'en-tête ``Accept-Language``) ; les autres (par exemple ``internal error`` ou ``invalid access token``) sont le même texte anglais dans toutes les langues. ``code`` et le code de statut HTTP ne changent pas selon la langue : le client doit donc se baser sur ``code`` et non sur le texte de ``message``. Si tous les messages doivent être affichés dans la langue de l'utilisateur, veuillez localiser côté client en vous basant sur ``code``.
   * - details
     - Objet facultatif contenant des informations structurées supplémentaires (peut être absent). Seuls certains points de terminaison l'incluent. Par exemple, :doc:`api-health` intègre un instantané du cluster du moteur de recherche sous ``error.details.engine``.

Tableau : Éléments de error

Codes d'erreur et codes de statut HTTP
---------------------------------------

Le code de statut HTTP par défaut est déterminé en fonction de ``error.code``.

.. tabularcolumns:: |p{5cm}|p{3cm}|p{7cm}|
.. list-table:: Liste des codes d'erreur

   * - error.code
     - Statut HTTP
     - Description
   * - ``invalid_request``
     - 400
     - La requête est incorrecte.
   * - ``auth_required``
     - 401
     - Authentification requise ou informations d'authentification incorrectes.
   * - ``forbidden``
     - 403
     - Non autorisé (jeton CSRF manquant ou expiré, etc.).
   * - ``password_change_required``
     - 403
     - La session de connexion doit d'abord changer son mot de passe (voir :ref:`api-password-change-required`).
   * - ``not_found``
     - 404
     - Ressource introuvable.
   * - ``method_not_allowed``
     - 405
     - Méthode HTTP non autorisée. Les méthodes acceptées sont listées dans l'en-tête ``Allow``.
   * - ``not_acceptable``
     - 406
     - Requête non acceptable. Code réservé, qu'aucun point de terminaison ne renvoie actuellement (une requête n'est pas rejetée en fonction de la valeur de l'en-tête ``Accept``).
   * - ``conflict``
     - 409
     - Conflit de ressource détecté.
   * - ``payload_too_large``
     - 413
     - Le corps de la requête dépasse la limite de taille.
   * - ``unsupported_media_type``
     - 415
     - ``Content-Type`` non pris en charge (la plupart des points de terminaison requièrent ``application/json``).
   * - ``rate_limited``
     - 429
     - Limite de tentatives propre à un point de terminaison (connexion, changement de mot de passe, chat, etc.) dépassée. L'en-tête ``Retry-After`` indique le nombre de secondes d'attente.
   * - ``internal_error``
     - 500
     - Une erreur interne s'est produite sur le serveur.
   * - ``service_unavailable``
     - 503
     - Le service est temporairement indisponible.

Tableau : Liste des codes d'erreur

.. note::

   La réponse ``method_not_allowed`` est accompagnée d'un en-tête ``Allow``
   listant les méthodes HTTP acceptées.

.. note::

   La limitation de débit des requêtes HTTP de l'ensemble du serveur (``rate.limit.enabled=true``, voir
   :doc:`../config/rate-limiting`) s'applique avant l'API v2 ; sa réponse n'utilise donc pas le format
   d'enveloppe ci-dessus. Une requête qui dépasse la limite reçoit HTTP 429 avec l'en-tête
   ``Retry-After`` (``rate.limit.retry.after.seconds``, ``60`` par défaut) et ce corps :

   ::

       {"error":"rate_limit_exceeded","message":"Too many requests. Please retry after 60 seconds.","retry_after":60}

   L'adresse IP qui a dépassé la limite est bloquée pendant ``rate.limit.block.duration.ms`` ; les
   requêtes reçues pendant ce temps (comme celles des adresses IP listées dans ``rate.limit.blocked.ips``)
   reçoivent HTTP 403 avec le corps suivant. Cette réponse ne comporte pas d'en-tête ``Retry-After``.

   ::

       {"error":"ip_blocked","message":"Access denied."}

Authentification et session
===========================

L'API v2 utilise une authentification basée sur les sessions.
La connexion s'effectue via ``POST /auth/login`` ; en cas de succès, une session est établie et un jeton CSRF est émis.
L'état d'authentification actuel peut être consulté via ``GET /auth/me``. Pour plus de détails, voir :doc:`api-auth`.

Les points de terminaison qui ne nécessitent pas de connexion, comme la recherche, peuvent être utilisés de manière anonyme (selon l'option « Connexion requise » des Paramètres système).

.. _api-password-change-required:

Sessions devant changer leur mot de passe
-----------------------------------------

Lorsqu'un utilisateur local se connecte avec un mot de passe figurant dans ``password.invalid.admin.passwords`` (``admin`` par défaut), la session ne peut que changer le mot de passe tant qu'il n'a pas été changé. Cela vaut pour la connexion sur la page de connexion (``/login/``) et par ``POST /auth/login``. Jusque-là, l'API v2 répond ``403 password_change_required``, sauf pour les points de terminaison suivants.

- ``/auth/password``
- ``/auth/me``, ``/auth/login``, ``/auth/logout``
- La connexion par clé d'accès (``/auth/passkey/login/options``, ``/auth/passkey/login/verify``)
- ``/ui/config``, ``/health``

Le changement du mot de passe avec ``POST /auth/password`` lève la restriction. Un changement réussi invalide la session : reconnectez-vous avec le nouveau mot de passe. Les utilisateurs LDAP et SSO ne sont pas concernés (un utilisateur LDAP qui appelle ``POST /auth/login`` avec un mot de passe de la liste reçoit seulement ``password_change_required`` dans la réponse). Un ``password.invalid.admin.passwords`` vide désactive la vérification.

Les API web fournies par des plugins (comme ``/api/v1``, ``/json``, ``/suggest`` et ``/mcp``) répondent elles aussi ``403 password_change_required`` à une telle session. Les requêtes sans session, par exemple les appels à l'API d'administration et les autres requêtes qui n'utilisent qu'un jeton d'accès, ne sont pas concernées.

Informations d'authentification
-------------------------------

La définition OpenAPI de l'API v2 (``openapi-user.yaml``) énumère, dans l'entrée ``security`` de chaque opération, les informations d'authentification qu'elle accepte. Il en existe deux sortes :

- ``sessionCookie`` : le cookie de session ``JSESSIONID`` que définit la réponse de ``POST /auth/login`` (ou de la connexion par clé d'accès). Envoyez-le avec chaque requête après la connexion. La connexion renouvelle l'ID de session ; conservez donc le cookie de la réponse de connexion. Le cookie est ``HttpOnly`` ; l'attribut ``Secure`` est ajouté lorsque ``tomcat.sessionCookieSecure`` est activé, et ``SameSite`` vaut ``Lax`` par défaut (``tomcat.sameSiteCookies``). Son nom ne change pas lorsque les sessions sont conservées dans le moteur de recherche (``FESS_SESSION_STORE``). ``tomcat.sessionCookieName`` permet de changer ce nom (voir :ref:`session-cookie-name`).
- ``accessToken`` : un jeton d'accès créé par un administrateur, envoyé sous la forme ``Authorization: Bearer <jeton>`` (un simple ``Authorization: <jeton>`` est également accepté). Seules les opérations de recherche l'énumèrent : ``/search``, ``/documents/all``, ``/documents/export``, ``/documents/{docId}/similar``, ``/suggest-words``, ``/labels`` et ``/popular-words``. Le jeton détermine les documents qu'elles renvoient et, tant que « Connexion requise » est activé, il tient lieu de connexion. Il ne tient pas lieu de connexion sur les autres points de terminaison (favoris, tags, historique de recherche, changement de mot de passe, clés d'accès, chat, résumé IA, clic, cache). Un jeton mal formé, non enregistré ou expiré reçoit la réponse ``401 auth_required``.

Une entrée vide dans ``security`` signifie que l'opération fonctionne aussi sans information d'authentification, ce qui n'est vrai que tant que « Connexion requise » est désactivé. L'en-tête ``X-Fess-CSRF-Token`` n'est pas une information d'authentification, mais une exigence distincte (voir ci-dessous).

Jeton CSRF
----------

Les requêtes modifiant l'état (``POST`` / ``PUT`` / ``DELETE``) nécessitent l'en-tête ``X-Fess-CSRF-Token``.
Le jeton CSRF peut être obtenu de la manière suivante.

- Champ ``csrf_token`` dans la réponse de ``POST /auth/login``
- Réponse de ``GET /ui/config`` (champ ``csrf_token`` lorsque ``csrf_required=true``)

Le jeton est renouvelé à chaque connexion, déconnexion ou changement de mot de passe.

.. note::

   La vérification CSRF est effectuée **avant** l'authentification. Par conséquent,
   une requête de modification d'état sans session valide ni jeton CSRF valide recevra
   ``403 forbidden`` plutôt que ``401 auth_required``. ``/auth/login`` est exclu de la
   vérification CSRF car aucun jeton n'existe avant la connexion.

Format de streaming
===================

Certains points de terminaison retournent des réponses en format de streaming plutôt qu'en JSON ordinaire.

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: Formats de streaming

   * - Point de terminaison
     - Content-Type
     - Description
   * - ``/chat/stream``
     - ``text/event-stream``
     - Server-Sent Events (SSE). Pour plus de détails, voir :doc:`api-chat`.
   * - ``/search/summary``
     - ``text/event-stream``
     - Server-Sent Events (SSE). Pour plus de détails, voir :doc:`api-summary`.
   * - ``/documents/all``
     - ``application/x-ndjson``
     - NDJSON (chaque ligne est un document au format ``{"data":{...}}``. En cas d'échec en cours de stream, la dernière ligne sera ``{"error":{...}}``). Pour plus de détails, voir :doc:`api-search`.

Tableau : Formats de streaming

Types d'API
===========

|Fess| fournit les API v2 suivantes.

.. tabularcolumns:: |p{3cm}|p{4cm}|p{8cm}|
.. list-table::

   * - Type
     - Points de terminaison principaux
     - Description
   * - :doc:`search <api-search>`
     - ``/search`` , ``/documents/all``
     - API de recherche de documents et de récupération complète (défilement).
   * - :doc:`label <api-label>`
     - ``/labels``
     - API de récupération de la liste des étiquettes configurées.
   * - :doc:`suggest <api-suggest>`
     - ``/suggest-words``
     - API de récupération des mots suggérés.
   * - :doc:`popularword <api-popularword>`
     - ``/popular-words``
     - API de récupération des mots populaires.
   * - :doc:`related <api-related>`
     - ``/related-queries`` , ``/related-content``
     - API de récupération des requêtes associées et du contenu associé.
   * - :doc:`health <api-health>`
     - ``/health``
     - API de récupération de l'état du cluster du moteur de recherche.
   * - :doc:`auth <api-auth>`
     - ``/auth/login`` , ``/auth/logout`` , ``/auth/me`` , ``/auth/password``
     - API d'authentification et de gestion de session (connexion, déconnexion, récupération de l'état d'authentification, changement de mot de passe).
   * - :doc:`ui <api-uiconfig>`
     - ``/ui/config``
     - API de récupération de la configuration initiale (paramètres d'interface) pour les SPA.
   * - :doc:`favorite <api-favorite>`
     - ``/favorites`` , ``/documents/{docId}/favorite``
     - API de gestion des documents favoris.
   * - :doc:`click <api-click>`
     - ``/click``
     - API d'enregistrement des clics sur les résultats de recherche.
   * - :doc:`cache <api-cache>`
     - ``/cache/{docId}``
     - API de récupération du contenu en cache d'un document.
   * - :doc:`similar <api-similar>`
     - ``/documents/{docId}/similar``
     - API pour obtenir les documents ayant le même contenu qu'un document.
   * - :doc:`summary <api-summary>`
     - ``/search/summary``
     - API d'obtention d'un résumé IA des résultats de recherche (expérimental).
   * - :doc:`chat <api-chat>`
     - ``/chat`` , ``/chat/stream``
     - API d'accès à la fonctionnalité de mode de recherche IA (chat RAG).

Tableau : Types d'API
