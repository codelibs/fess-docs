========================
API de configuration UI
========================

Vue d'ensemble
==============

L'API de configuration UI renvoie la configuration initiale dont a besoin une application monopage (SPA) : thème, indicateurs de fonctionnalités, limite de pagination, et — si CSRF est requis — un nouveau jeton CSRF.
Ce point de terminaison est appelé de manière anonyme avant la connexion.

Pour l'enveloppe de réponse commune et le modèle d'erreur, voir :doc:`api-overview`.

Récupération de la configuration UI
=====================================

Requête
-------

====================  ====================================================
Méthode HTTP          GET
Point de terminaison  ``/api/v2/ui/config``
====================  ====================================================

Renvoie la configuration initiale dont a besoin la SPA.

Réponse
-------

En cas de succès (HTTP 200, UiConfigResponse), une réponse au format d'enveloppe commune est renvoyée (extrait).

.. code-block:: json

    {
      "response": {
        "status": 0,
        "site_name": "Fess",
        "login_required": false,
        "locales": ["en", "ja"],
        "ui_locale": "ja",
        "default_label_values": [],
        "default_sort": "",
        "theme": {
          "name": "default",
          "display_name": "Default Theme",
          "version": "1.0.0",
          "supported_locales": ["en", "ja"]
        },
        "theme_settings": {},
        "features": {
          "user_favorite": false,
          "search_history": true,
          "search_export": false,
          "similar_documents": false,
          "collapse_type": "none",
          "user_tag": false,
          "popular_word": true,
          "suggest_search_log": true,
          "suggest_documents": true,
          "login_required": false,
          "eoled": false,
          "development_mode": false,
          "search_log_enabled": true,
          "thumbnail_enabled": true,
          "display_label_type": false,
          "clipboard_copy_icon": true,
          "eol_link": "",
          "installation_link": "https://fess.codelibs.org/15.11/install/",
          "login_link": true,
          "sso_enabled": false,
          "osdd_link": true,
          "rag_chat_enabled": false,
          "ai_summary_enabled": false,
          "ai_summary_rate_limit_notice": true,
          "passkey_enabled": false
        },
        "result_link_schemes": ["http", "https", "ftp", "ftps", "file", "smb", "smb1", "storage", "s3", "gcs"],
        "page_size_default": 20,
        "page_size_max": 100,
        "sort_options": [
          {"value": "", "label_key": "labels.search_result_sort_score_desc"}
        ],
        "num_options": [10, 20, 30, 40, 50, 100],
        "lang_options": [
          {"value": "all", "label_key": "labels.searchoptions_all_langs"},
          {"value": "ja", "label_key": "labels.lang_ja"}
        ],
        "label_options": [],
        "notifications": {
          "search_top": "",
          "advance_search": "",
          "login": ""
        },
        "facet_views": [],
        "facet_fields": ["label"],
        "filetype_options": [
          {"value": "html", "label_key": "labels.facet_filetype_html"}
        ],
        "csrf_required": true,
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f"
      }
    }

Les détails de chaque élément de ``response`` sont les suivants. Tous les champs sont obligatoires.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: Informations de réponse
   :header-rows: 1
   :widths: 25 15 60

   * - Champ
     - Type
     - Description
   * - ``site_name``
     - string
     - Nom du site. Lorsque le thème actif inclut un manifeste, il s'agit de son nom d'affichage (``display_name``) ; sinon ``Fess``.
   * - ``login_required``
     - boolean
     - Indique si la connexion est requise.
   * - ``locales``
     - string[]
     - Tableau des paramètres régionaux disponibles.
   * - ``ui_locale``
     - string
     - La langue d'affichage de l'écran de recherche sous forme d'étiquette BCP 47 (par exemple ``ja`` ou ``pt-BR``). Elle est déterminée à partir du paramètre de requête ``browser_lang`` (mémorisé dans la session une fois indiqué), puis de la session, puis de l'en-tête ``Accept-Language``. Vide si elle ne peut pas être déterminée. À ne pas confondre avec ``locales``, qui liste les langues de recherche. Sans paramètre de requête, sans session et sans en-tête ``Accept-Language``, il s'agit de la locale par défaut du serveur.
   * - ``default_label_values``
     - string[]
     - Valeurs d'étiquette que l'écran de recherche présélectionne. Pour l'utilisateur courant, elles sont tirées de « Valeur d'étiquette par défaut » dans Système > Général de l'écran d'administration, y compris les valeurs définies par rôle ou par groupe. Tableau vide lorsque ``label_options`` est vide. ``/api/v2/search`` ne les applique pas.
   * - ``default_sort``
     - string
     - Valeur de tri que l'écran de recherche présélectionne. Pour l'utilisateur courant, elle est tirée de « Valeur de tri par défaut » au même endroit. Vide si aucune ne s'applique. ``/api/v2/search`` ne l'applique pas.
   * - ``theme``
     - object
     - Descripteur du thème actif. Voir le tableau ci-dessous.
   * - ``theme_settings``
     - object
     - Contenu de « Paramètres du thème » dans Système > Général de l'écran d'administration, sous forme d'objet plat de valeurs textuelles par clé ; ``{}`` si rien n'est défini. Voir ``theme_settings`` ci-dessous.
   * - ``features``
     - object
     - Indicateurs de fonctionnalités. Voir le tableau ci-dessous.
   * - ``result_link_schemes``
     - string[]
     - Les schémas d'URL (en minuscules, sans les deux-points) qu'un lien de résultat de recherche et une redirection ``/go/`` peuvent utiliser. C'est la valeur de ``search.result.link.schemes`` dans ``fess_config.properties`` ; le tableau est vide lorsque la valeur est vide (voir :ref:`search-result-link-schemes`).
   * - ``page_size_default``
     - integer
     - Taille de page par défaut.
   * - ``page_size_max``
     - integer
     - Taille de page maximale.
   * - ``sort_options``
     - object[]
     - Options de tri pour l'interface de recherche. Voir le tableau ci-dessous.
   * - ``num_options``
     - integer[]
     - Tableau des tailles de page sélectionnables. Limité aux valeurs ne dépassant pas ``page_size_max``.
   * - ``lang_options``
     - object[]
     - Options de filtre de langue. Voir le tableau ci-dessous.
   * - ``label_options``
     - object[]
     - Options des étiquettes configurées. Voir le tableau ci-dessous.
   * - ``notifications``
     - object
     - Extraits HTML de notification affichés en haut de certaines vues. Voir le tableau ci-dessous.
   * - ``facet_views``
     - object[]
     - Groupes de vues de facettes configurés. Voir le tableau ci-dessous.
   * - ``facet_fields``
     - string[]
     - Champs indiqués dans ``query.facet.fields`` sur lesquels une recherche peut créer des facettes. Les champs non intégrés doivent aussi être indiqués dans ``query.additional.facet.fields``. Au maximum ``api.param.max.array.size`` éléments (100 par défaut). Vide s'il n'y en a aucun.
   * - ``filetype_options``
     - object[]
     - Options de facette de type de fichier pour le formulaire de recherche avancée. Voir le tableau ci-dessous.
   * - ``csrf_required``
     - boolean
     - Indique si un jeton CSRF est requis.
   * - ``csrf_token``
     - string
     - Chaîne vide si ``csrf_required`` vaut ``false`` ; sinon, nouveau jeton associé à la session courante.

theme
~~~~~

``theme`` est toujours présent, mais peut être un objet vide si aucun thème personnalisé n'est associé à la requête.
Les clés issues du manifeste (``display_name`` / ``version`` / ``supported_locales``) ne sont présentes que si le thème actif inclut un manifeste.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: theme
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``name``
     - string
     - Nom du thème.
   * - ``display_name``
     - string
     - Nom d'affichage du thème.
   * - ``version``
     - string
     - Version du thème.
   * - ``supported_locales``
     - string[]
     - Tableau des paramètres régionaux pris en charge par le thème.

theme_settings
~~~~~~~~~~~~~~

Renvoie les paramètres saisis par un administrateur dans « Paramètres du thème » de Système > Général de l'écran d'administration (propriété système ``theme.settings``), sous forme d'objet plat de valeurs textuelles par clé. |Fess| ne les interprète pas : le thème actif définit les clés et leur signification. L'objet est vide si rien n'est défini.

.. code-block:: json

    "theme_settings": {
      "filesearch.roots": "smb://server/share/Documents/|file:/data/docs/"
    }

- Une clé correspond à ``[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`` et n'est ni ``__proto__``, ni ``constructor``, ni ``prototype``.
- Une valeur compte 1000 caractères au maximum et ne contient pas de caractères de contrôle.
- Seules les entrées valides sont renvoyées, 100 au maximum, dans l'ordre enregistré. Lorsqu'une clé apparaît plusieurs fois, la valeur de la dernière ligne est utilisée.
- Ce point de terminaison peut être appelé sans connexion, même lorsque « Connexion requise » est activé. Dans ce cas, un appelant anonyme reçoit un objet vide.
- Les valeurs sont visibles de tous les utilisateurs de l'interface de recherche et ne doivent donc contenir aucun secret. Un thème doit traiter les valeurs comme de simples données : ne jamais les insérer comme HTML et ne jamais les utiliser comme cible d'un lien ou d'une redirection.

features
~~~~~~~~

Tous les champs sont obligatoires.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: features
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``user_favorite``
     - boolean
     - Indique si la fonctionnalité de favoris utilisateur est activée.
   * - ``search_history``
     - boolean
     - Indique si l'historique de recherche (``GET /api/v2/search-history``) est disponible (``true`` lorsque ``search.history.enabled`` et le journal de recherche sont activés).
   * - ``search_export``
     - boolean
     - Indique si l'exportation des résultats de recherche (``GET /api/v2/documents/export``) est activée (``api.search.export``).
   * - ``similar_documents``
     - boolean
     - Indique si l'API des documents similaires (``GET /api/v2/documents/{docId}/similar``) est activée (``api.search.similar``). Toujours ``false`` lorsque ``search_engine.type`` vaut ``vanilla``, ``aws`` ou ``cloud``.
   * - ``collapse_type``
     - string
     - Selon quel critère les résultats de recherche sont réduits (``result.collapsed``) : ``none``, ``minhash`` (contenu similaire) ou ``host``.
   * - ``user_tag``
     - boolean
     - Indique si les tags propres à chaque utilisateur sont activés (``user.tag.enabled``) : les points de terminaison des tags (``/api/v2/tags``, ``/api/v2/documents/{docId}/tags``) répondent et les résultats de recherche portent ``tags``.
   * - ``popular_word``
     - boolean
     - Indique si la fonctionnalité de mots populaires est activée.
   * - ``suggest_search_log``
     - boolean
     - Indique si la suggestion basée sur les journaux de recherche est activée.
   * - ``suggest_documents``
     - boolean
     - Indique si la suggestion basée sur les documents est activée.
   * - ``login_required``
     - boolean
     - Indique si la connexion est requise.
   * - ``eoled``
     - boolean
     - Indique si ce build de |Fess| a atteint sa fin de vie (EOL).
   * - ``development_mode``
     - boolean
     - Toujours ``false``. Ce champ indiquait que le moteur de recherche intégré (mode développement) était utilisé, une configuration supprimée en 15.9.
   * - ``search_log_enabled``
     - boolean
     - Indique si les journaux de recherche sont activés.
   * - ``thumbnail_enabled``
     - boolean
     - Indique si les miniatures sont activées.
   * - ``display_label_type``
     - boolean
     - Vaut ``true`` lorsqu'au moins une étiquette est configurée.
   * - ``clipboard_copy_icon``
     - boolean
     - Indique si l'icône de copie dans le presse-papiers doit être affichée.
   * - ``eol_link``
     - string
     - URL résolue des informations EOL. Chaîne vide si non en EOL ou si l'URL ne peut pas être résolue.
   * - ``installation_link``
     - string
     - URL résolue du guide d'installation. Chaîne vide si l'URL ne peut pas être résolue.
   * - ``login_link``
     - boolean ou string
     - Indique si le lien de connexion doit être affiché (« Afficher le lien de connexion » dans Système > Général de l'écran d'administration). Si le lien est activé et que la connexion passe par le SSO (``sso_enabled`` ci-dessous vaut ``true``), la chaîne ``"sso/"``, une URL relative à l'URL de base de la page, est renvoyée à la place d'un booléen.
   * - ``sso_enabled``
     - boolean
     - ``true`` lorsque ``sso.type`` est défini et que le plugin ``fess-sso-*`` qui le prend en charge est installé.
   * - ``osdd_link``
     - boolean
     - ``true`` lorsque le document de description OpenSearch (``osdd``) est servi (``osdd.link.enabled`` ; avec ``auto``, il n'est pas servi sous SSO).
   * - ``rag_chat_enabled``
     - boolean
     - Indique si la fonctionnalité de chat RAG est disponible.
   * - ``ai_summary_enabled``
     - boolean
     - Indique si le résumé IA (``POST /api/v2/search/summary``) est disponible : ``true`` lorsque ``rag.summary.enabled`` vaut ``true`` et qu'un LLM est disponible. Il ne dépend pas de ``rag.chat.enabled`` (voir :doc:`api-summary`).
   * - ``ai_summary_rate_limit_notice``
     - boolean
     - Indique si le thème signale que le résumé IA est indisponible lorsqu'il est limité en débit (par le LLM ou par ``api.summary.rate.limit.per.user.per.minute``), au lieu de simplement le masquer. ``rag.summary.rate.limit.notice.enabled`` (``true`` par défaut) le définit (voir :doc:`api-summary`).
   * - ``passkey_enabled``
     - boolean
     - Indique si la connexion avec une clé d'accès (WebAuthn) est disponible : ``true`` lorsque ``passkey.enabled`` vaut ``true`` et que ``passkey.rp.id`` et ``passkey.origins`` contiennent des valeurs utilisables. Tant que la valeur est ``false``, tous les points de terminaison sous ``/api/v2/auth/passkey`` répondent ``404`` (voir :doc:`../config/security-passkey`).

sort_options
~~~~~~~~~~~~

Tableau des options de tri pour l'interface de recherche.
Chaque élément possède ``value`` et ``label_key``.
Les éléments ``click_count.*`` ne sont présents que si les journaux de recherche sont activés, et les éléments ``favorite_count.*`` ne sont présents que si les favoris utilisateur sont activés.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Éléments de sort_options
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``value``
     - string
     - Valeur de tri.
   * - ``label_key``
     - string
     - Clé de libellé.

num_options
~~~~~~~~~~~

Tableau d'entiers des tailles de page sélectionnables. Limité aux valeurs ne dépassant pas ``page_size_max``.

lang_options
~~~~~~~~~~~~

Tableau des options de filtre de langue.
Chaque élément possède ``value`` et ``label_key``.
Le premier élément est la sentinelle ``all``, suivie d'un élément par code de langue pris en charge.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Éléments de lang_options
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``value``
     - string
     - Valeur de langue.
   * - ``label_key``
     - string
     - Clé de libellé.

label_options
~~~~~~~~~~~~~

Tableau des options des étiquettes configurées. Tableau vide si aucune étiquette n'est définie.
Chaque élément possède ``value`` et ``name``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Éléments de label_options
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``value``
     - string
     - Valeur de l'étiquette.
   * - ``name``
     - string
     - Nom de l'étiquette.

notifications
~~~~~~~~~~~~~

Extraits HTML de notification affichés en haut de certaines vues. Une chaîne vide signifie qu'il n'y a pas de notification pour cette vue.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: notifications
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``search_top``
     - string
     - Notification affichée sur la page d'accueil de recherche.
   * - ``advance_search``
     - string
     - Notification affichée sur la page de recherche avancée.
   * - ``login``
     - string
     - Notification affichée sur la page de connexion.

facet_views
~~~~~~~~~~~

Tableau des groupes de vues de facettes configurés. Tableau vide si aucun groupe n'est défini.
Chaque élément possède ``group_name`` et ``queries``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Éléments de facet_views
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``group_name``
     - string
     - Nom du groupe.
   * - ``queries``
     - object[]
     - Tableau des requêtes de facette de ce groupe. Chaque élément possède ``label_key`` (string) et ``value`` (string).

filetype_options
~~~~~~~~~~~~~~~~

Tableau des options de facette de type de fichier pour le formulaire de recherche avancée.
Chaque élément possède ``value`` et ``label_key``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Éléments de filetype_options
   :header-rows: 1
   :widths: 28 15 57

   * - Champ
     - Type
     - Description
   * - ``value``
     - string
     - Valeur du type de fichier.
   * - ``label_key``
     - string
     - Clé de libellé.

Réponse d'erreur
----------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Réponses d'erreur
   :header-rows: 1
   :widths: 25 75

   * - Code de statut
     - Description
   * - 400 Bad Request
     - Un paramètre de requête impossible à décoder (par exemple ``?q=%ff``) a été fourni. ``error.code`` vaut ``invalid_request``.
   * - 405 Method Not Allowed
     - Une méthode HTTP non prise en charge a été spécifiée.
   * - 500 Internal Server Error
     - Une erreur interne s'est produite sur le serveur.
