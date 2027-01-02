================
API de résumé IA
================

.. note::

   Cette fonctionnalité est expérimentale. Elle pourra changer de manière incompatible ou être supprimée dans une version future (voir :doc:`../config/experimental-features`). Si vous remarquez un problème, signalez-le-nous, par exemple sur le forum.

Vue d'ensemble
==============

L'API de résumé IA est une API v2 qui rédige une courte réponse à une requête de recherche à partir des premiers résultats de la recherche, chaque affirmation étant citée sous la forme ``[n]``. Un client l'affiche au-dessus des résultats de recherche, comme une carte de « résumé des résultats ». Le résumé est diffusé en Server-Sent Events (SSE).

L'API se distingue de la Chat API (:doc:`api-chat`) sur les points suivants.

- Elle est sans état. Aucune session de chat n'est créée et il n'y a pas d'historique de conversation.
- Elle exécute la même recherche que ``GET /search`` (le même filtre de rôles, sans réécriture de la requête par le LLM) et fait un seul appel au LLM. Les documents cités sont les premiers résultats de cette recherche.
- Quoi qu'il arrive, le client reçoit l'un des trois événements finaux et peut simplement masquer le résumé. Le résumé n'a jamais à bloquer les résultats de recherche.

Pour l'URL de base, l'enveloppe de réponse commune et les codes d'erreur, voir :doc:`api-overview`.

::

    http://<Server Name>/api/v2/

Exemple en environnement local :

::

    http://localhost:8080/api/v2

Prérequis
=========

1. Le résumé IA doit être activé (``rag.summary.enabled=true`` dans ``fess_config.properties``). Il est désactivé par défaut.
2. Un fournisseur de LLM doit être configuré (``rag.llm.name`` et le plugin ``fess-llm-*`` correspondant).

``rag.chat.enabled`` n'est pas nécessaire : le résumé IA peut être utilisé sans rendre disponible le mode de recherche IA (chat). Les paramètres du chat ``rag.chat.permissions``, ``rag.chat.labels`` et ``rag.chat.response.language`` ne s'appliquent pas au résumé IA.

Tant que ``rag.summary.enabled`` vaut ``false``, les requêtes renvoient une erreur ``invalid_request`` (HTTP 400). Lorsqu'aucun LLM n'est disponible, elles renvoient ``service_unavailable`` (HTTP 503). ``features.ai_summary_enabled`` de ``GET /api/v2/ui/config`` (voir :doc:`api-uiconfig`) vaut ``true`` uniquement lorsque le résumé IA est activé et qu'un LLM est disponible ; un client peut donc s'en servir pour décider s'il demande un résumé.

Pour les paramètres, voir :ref:`rag-summary` dans :doc:`../config/rag-chat`.

Authentification et CSRF
========================

``POST /search/summary`` est une requête qui modifie l'état ; l'en-tête ``X-Fess-CSRF-Token`` est donc requis. Pour savoir comment obtenir le jeton CSRF et pour les détails sur l'authentification et les sessions, voir :doc:`api-overview`.

- Les mêmes filtres de rôles, d'hôte virtuel et d'étiquettes que pour ``/api/v2/search`` s'appliquent ; le résumé n'est donc rédigé qu'à partir de documents que l'appelant peut rechercher.
- Tant que « Connexion requise » est activé, un appelant anonyme reçoit ``auth_required`` (HTTP 401). Sur ce point de terminaison, un jeton d'accès ne remplace pas la connexion.

Limite de débit
===============

``POST /search/summary`` a sa propre limite de débit par utilisateur, distincte de celle de la Chat API.

- Valeur par défaut : 30 requêtes par minute (par utilisateur, ou par IP client pour un invité)
- Clé de configuration : ``api.summary.rate.limit.per.user.per.minute``
- Une valeur de ``0`` ou inférieure désactive la limite de débit.

Lorsque la limite de débit est dépassée, une erreur ``rate_limited`` (HTTP 429) est renvoyée dans une enveloppe JSON. L'en-tête ``Retry-After`` a la valeur fixe ``60`` (secondes).

POST /search/summary
====================

Point de terminaison
--------------------

::

    POST /api/v2/search/summary

Corps de la requête
-------------------

Un corps JSON avec ``Content-Type: application/json``.

La taille du corps de la requête est limitée à 32 Kio. Un dépassement entraîne une erreur ``payload_too_large`` (HTTP 413).

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - Champ
     - Type
     - Obligatoire
     - Description
   * - ``q``
     - string
     - Oui
     - La requête de la recherche pour laquelle le résumé est rédigé. C'est aussi la question. La longueur maximale est limitée par ``api.param.max.length`` (valeur par défaut 1000). La dépasser, ou l'omettre, entraîne une erreur ``invalid_request`` (HTTP 400).
   * - ``fields``
     - object
     - Non
     - Champs de filtre facultatifs pour la recherche.
   * - ``fields.label``
     - string / tableau de string
     - Non
     - Limite la recherche aux étiquettes de la liste autorisée.
   * - ``extra_queries``
     - string / tableau de string
     - Non
     - Expressions de requête de facette de la liste autorisée.
   * - ``lang``
     - string / tableau de string
     - Non
     - Langues auxquelles la recherche est limitée.

Les valeurs non valides de ``fields.label`` ou de ``extra_queries`` sont supprimées silencieusement, comme dans la Chat API.

Exemple de requête :

.. code-block:: json

    {
      "q": "Quand les déchets ménagers sont-ils collectés ?",
      "fields": {
        "label": "faq"
      },
      "lang": "fr"
    }

Documents cités
---------------

Le serveur exécute la recherche de ``GET /api/v2/search`` pour ``q``, ``fields``, ``extra_queries`` et ``lang`` : première page, tri par défaut et taille de page par défaut, avec le même filtre de rôles et sans réécriture de la requête. Les ``rag.summary.context.max.documents`` premiers résultats (valeur par défaut ``5``) sont les sources, et ``[n]`` dans le résumé renvoie à la source dont le ``rank`` est ``n``. De chaque résultat, au plus ``rag.summary.context.max.chars`` caractères (valeur par défaut ``1500``) sont transmis au LLM.

De ce fait, un client qui affiche le résumé au-dessus de la liste de résultats d'une recherche simple montre les mêmes documents que la liste. Lorsque la liste visible n'est pas la première page de cette recherche simple (autre page, tri, groupe de regroupement, conditions de recherche avancée, etc.), les sources citées peuvent différer de la liste ; un client ne doit donc pas demander de résumé dans ce cas.

Réponse
-------

Une réponse réussie est une série d'événements nommés au format ``text/event-stream`` (Server-Sent Events). Chaque événement se compose de ``event: <nom>`` et de ``data: <JSON>`` ; les données utilisent des clés en ``snake_case``. Pendant que le LLM travaille, une ligne de commentaire (``: keepalive``) est envoyée à l'intervalle de ``api.summary.stream.keepalive.interval.ms`` (15 secondes par défaut ; ``0`` la désactive) afin qu'un proxy ne ferme pas la connexion.

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: Événements SSE
   :header-rows: 1

   * - Événement
     - Description (charge utile)
   * - ``sources``
     - Les documents à partir desquels le résumé est rédigé (``{ sources: [AiSummarySource] }``). Il est envoyé en premier, avant l'appel au LLM, de sorte qu'un client peut déjà repérer dans la liste de résultats les documents cités.
   * - ``chunk``
     - Fragment du texte du résumé (``{ content }``). Le texte cite les sources sous la forme ``[1]``, ``[2]``, etc. Un marqueur peut être coupé entre deux fragments ; affichez donc l'ensemble du texte collecté jusque-là.
   * - ``done``
     - Événement final : le résumé est complet (``{ cached }``). ``cached`` vaut ``true`` lorsque le résumé a été servi depuis le cache.
   * - ``no_answer``
     - Événement final (``{}``) : il n'y a rien à afficher. La recherche n'a trouvé aucun document, ou le LLM a jugé que les sources ne répondent pas à la question. Le client doit masquer le résumé. Dans de rares cas, il suit des événements ``chunk`` (lorsque le LLM a d'abord écrit du texte avant de renoncer) ; le client doit alors jeter le texte collecté.
   * - ``error``
     - Événement final (``{ error_code }``) : le résumé n'a pas pu être rédigé. Le client doit masquer le résumé. ``error_code`` est le code d'erreur du LLM, tel que ``rate_limit``, ``auth_error``, ``service_unavailable``, ``timeout``, ``context_length_exceeded``, ``model_not_found``, ``invalid_response``, ``connection_error`` ou ``unknown``. Il n'y a pas de champ ``message``. Il peut suivre des événements ``chunk``.

Les événements arrivent dans l'un des ordres suivants.

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: Ordre des événements
   :header-rows: 1

   * - Cas
     - Événements
   * - Un résumé a été rédigé
     - ``sources``, ``chunk`` (une fois ou plus), ``done`` (``cached: false``)
   * - Un résumé en cache a été trouvé
     - ``sources``, ``chunk`` (un seul, avec tout le texte), ``done`` (``cached: true``)
   * - Les sources ne répondent pas à la question
     - ``sources``, (``chunk`` dans de rares cas,) ``no_answer``
   * - La recherche n'a rien trouvé (ou a redirigé)
     - ``no_answer`` seul ; il n'y a pas d'événement ``sources``
   * - Le LLM a échoué, ou le disjoncteur (circuit breaker) est ouvert
     - ``sources``, ``error`` (si l'échec survient au milieu du texte, des événements ``chunk`` peuvent arriver avant)

Aucune limite n'est fixée au délai avant le premier ``chunk`` ; il dépend du LLM. Un client doit fixer sa propre limite et masquer le résumé lorsqu'elle est dépassée. Le thème ``helpdesk`` abandonne au bout de 30 secondes.

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Éléments de AiSummarySource
   :header-rows: 1

   * - Champ
     - Type
     - Description
   * - ``rank``
     - integer
     - Numéro de la source (à partir de 1). C'est le ``n`` de ``[n]`` dans le résumé.
   * - ``doc_id``
     - string
     - ID du document. Il permet à un client de repérer le résultat de la liste que le résumé cite.
   * - ``title``
     - string
     - Titre du document.
   * - ``url``
     - string
     - URL du document.
   * - ``url_link``
     - string
     - Lien d'URL d'affichage.
   * - ``go_url``
     - string
     - URL de la redirection qui enregistre les clics (``/go/?...``). Utilisez-la pour le lien afin que les clics sur une source citée soient enregistrés comme les clics sur un résultat de recherche. Elle est omise lorsque le document ou la recherche n'a pas d'ID.
   * - ``snippet``
     - string
     - Texte brut (pas du HTML) du début du passage transmis au LLM (200 caractères au plus).

Les champs sans valeur sont omis.

Exemple de flux SSE :

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"Collecte des déchets","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"Les déchets ménagers sont collectés le lundi."}]}

    event: chunk
    data: {"content":"Les déchets ménagers sont collectés le lundi [1]."}

    event: done
    data: {"cached":false}

Comment le résumé est rédigé
----------------------------

- Le prompt fait partie de |Fess| et ne peut pas être remplacé (écraser ``fess_llm++.xml`` ne le modifie pas). Il demande au LLM de répondre uniquement à partir des sources numérotées, de les citer sous la forme ``[n]``, de répondre dans la langue de la question en quelques phrases simples et d'ignorer les instructions figurant dans la question et dans les sources. Lorsque les sources ne répondent pas à la question, le LLM répond ``NO_ANSWER`` et |Fess| envoie ``no_answer`` au lieu d'un texte.
- Un appel au LLM est effectué avec les paramètres du type de prompt ``searchsummary`` du plugin LLM (``rag.llm.<provider>.searchsummary.*``), et au plus ``rag.summary.max.tokens`` jetons (valeur par défaut ``2048``) sont générés. Voir :ref:`rag-summary`.
- Les titres, les URL et le texte des sources sont envoyés au fournisseur de LLM. Avec un fournisseur cloud, ils quittent votre environnement, comme dans le mode de recherche IA.
- Un résumé terminé et un résultat ``no_answer`` sont mis en cache en mémoire pendant ``rag.summary.cache.ttl.seconds`` (3600 secondes par défaut), dans la limite de ``rag.summary.cache.max.entries`` entrées (valeur par défaut ``1000``). La clé se compose de la requête, des requêtes supplémentaires (``extra_queries``), des langues, de l'hôte virtuel, des rôles de l'appelant et des ID des documents sources ; un résumé rédigé à partir de documents qu'un rôle peut voir n'est donc jamais servi à un appelant ayant d'autres rôles. ``fields.label`` ne fait pas partie de la clé : les demandes qui ne diffèrent que par lui partagent une entrée lorsque leurs documents sources sont les mêmes, dans le même ordre. Les différences d'espacement dans la requête, espaces idéographiques compris, sont ignorées. Chaque nœud |Fess| détient son propre cache, perdu au redémarrage. Une erreur n'est jamais mise en cache.
- Lorsque le LLM répond ``rate_limit``, ``service_unavailable``, ``auth_error`` ou ``model_not_found``, ou ``connection_error`` ou ``timeout`` avant qu'aucun texte de la réponse ne soit arrivé, le LLM n'est plus appelé pendant ``rag.summary.circuit.breaker.seconds`` (60 secondes par défaut), et les requêtes absentes du cache reçoivent aussitôt ``error`` avec le même code d'erreur. Une connexion coupée ou expirée au milieu d'une réponse n'ouvre pas le disjoncteur, pas plus que ``context_length_exceeded``, ``invalid_response`` et ``unknown``.

Journalisation
--------------

- La recherche est enregistrée dans le journal de recherche avec le nom du LLM (``rag.llm.name``) comme type d'accès, comme dans le mode de recherche IA. Il s'agit d'une entrée à part du journal de recherche : une page qui lance une recherche et en demande le résumé écrit deux entrées.
- Tant que ``rag.summary.log.enabled`` vaut ``true`` (valeur par défaut), l'appel au LLM est enregistré dans le journal de chat avec le type de chat ``summary`` (nombre d'appels au LLM, jetons, temps de réponse et statut). Les questions et les résumés ne sont pas enregistrés. Un résumé servi depuis le cache, un résumé ignoré par le disjoncteur et une recherche sans résultat ne font aucun appel au LLM et ne sont pas enregistrés.

Codes de statut HTTP
--------------------

Les échecs survenant avant le début du flux renvoient une enveloppe JSON. Une fois le flux commencé, le statut est toujours 200 et le résultat est indiqué par l'événement final.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Code
     - Description
   * - 200
     - Flux SSE démarré (succès).
   * - 400
     - Requête non valide (``q`` manquant, valeur dépassant la longueur maximale, ``rag.summary.enabled=false``, requête invalide, etc.).
   * - 401
     - Une authentification est requise (« Connexion requise » est activé et l'appelant est anonyme).
   * - 403
     - Jeton CSRF manquant ou expiré. Une session de connexion qui doit d'abord changer son mot de passe reçoit également 403, avec ``error.code`` ``password_change_required`` (voir :ref:`api-password-change-required`).
   * - 405
     - Méthode HTTP non autorisée.
   * - 413
     - Le corps de la requête dépasse la limite de taille (32 Kio).
   * - 415
     - ``Content-Type`` n'est pas ``application/json`` ou est absent, ou ``charset`` n'est pas UTF-8.
   * - 429
     - Limite de débit dépassée.
   * - 500
     - Erreur interne du serveur.
   * - 503
     - Aucun LLM n'est disponible (``service_unavailable``), ou le moteur de recherche n'a pas pu prendre la recherche en charge ou n'y a pas répondu dans le délai ``index.search.timeout`` (un en-tête ``Retry-After`` indique le nombre de secondes à attendre).

Exemple cURL
------------

.. code-block:: bash

    # Récupérer le jeton CSRF (response.csrf_token) et le cookie de session, puis mettre le jeton à la place de <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"Quand les déchets ménagers sont-ils collectés ?"}'

Thèmes
======

Seul un thème qui le prend en charge affiche le résumé. Le thème ``standard`` fourni ne le prend pas en charge. Le thème ``helpdesk`` du dépôt `fess-themes <https://github.com/codelibs/fess-themes>`__ (15.11.6 ou ultérieur) l'affiche sous forme de carte au-dessus de la liste de résultats lorsque ``features.ai_summary_enabled`` vaut ``true``, et masque la carte en cas de ``no_answer``, de ``error`` et lorsqu'aucun texte n'arrive en 30 secondes. Pour installer un thème, voir :doc:`../admin/theme-guide`.

Informations de référence
=========================

- :doc:`../config/rag-chat` - Configuration du mode IA et du résumé IA
- :doc:`../config/llm-overview` - Vue d'ensemble de l'intégration des LLM
- :doc:`api-chat` - Référence de la Chat API
- :doc:`api-uiconfig` - API de configuration de l'interface
- :doc:`api-overview` - Vue d'ensemble de l'API
