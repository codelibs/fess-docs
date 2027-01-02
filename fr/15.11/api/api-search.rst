================
API de recherche
================

Ce document décrit l'API de recherche v2 de |Fess|.
Pour l'enveloppe de réponse commune, le modèle d'erreur et les jetons CSRF, voir :doc:`api-overview`.

L'URL de base est ``http://<Server Name>/api/v2/`` (exemple en environnement local : ``http://localhost:8080/api/v2``).

Le paramètre ``q`` accepte la même syntaxe de recherche que l'écran de recherche standard (recherche AND/OR/NOT, spécification de champ, caractères génériques, recherche floue, etc.). Pour plus de détails sur la syntaxe de recherche, consultez :doc:`../user/index`.

Recherche de documents
======================

Requête
-------

====================  ====================================================
Méthode HTTP          GET
Point de terminaison  ``/api/v2/search``
====================  ====================================================

Recherche les documents correspondant à la requête et retourne les résultats dans l'enveloppe commune.
Tous les noms de champs dans le corps de la réponse utilisent le format ``snake_case``.

Paramètres de requête
---------------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Paramètres de requête

   * - ``q``
     - Terme de recherche (encodé en URL). La longueur maximale est limitée par ``api.param.max.length`` (valeur par défaut 1000). La dépasser entraîne une erreur ``invalid_request`` (HTTP 400). Cette limite est distincte de celles du moteur de recherche.
   * - ``start``
     - Position de départ à base zéro (entier, ``>=0``, valeur par défaut ``0``).
   * - ``offset``
     - Renvoyez le ``offset`` de la réponse de la page précédente lorsque vous demandez une page qui commence à ``rank.fusion.window_size`` (``200`` par défaut) ou au-delà (entier, ``>=0``, valeur par défaut ``0``). Lorsque |Fess| effectue la fusion des classements (``rank.fusion.mode=legacy``, ``keyword`` avec un moteur ajouté par un plugin, ou une recherche que le moteur de recherche ne peut pas fusionner), les premières pages sont des résultats fusionnés et les suivantes des résultats par mots-clés. ``offset`` est le nombre des premiers résultats fusionnés qui ne figurent pas dans la fenêtre des résultats par mots-clés ; il ramène ``start`` en arrière de cette valeur pour que les pages suivantes prolongent les pages fusionnées sans trou ni répétition. Lorsque la fusion est effectuée côté moteur de recherche, toutes les pages sont fusionnées et ``offset`` vaut ``0``. S'il est omis, il vaut ``0``.
   * - ``num``
     - Taille de la page (entier, ``>=1``, valeur par défaut ``10``). Une valeur ``<= 0`` provoque une erreur ``invalid_request``. Les valeurs dépassant la limite maximale configurée sont plafonnées silencieusement. Vous pouvez détecter ce plafonnement en comparant ``num`` dans la requête avec ``page_size`` dans la réponse.
   * - ``sort``
     - Critère de tri (ex. : ``score``).
   * - ``lang``
     - Langue de recherche. Peut être répété (tableau). Ex. : ``en``.
   * - ``ex_q``
     - Expression de requête supplémentaire. Peut être répété.
   * - ``collapse_group``
     - Liste les documents d'un groupe de regroupement : indiquez le ``collapsed_docs_group`` d'un résultat. La recherche n'est alors pas regroupée. Tant que les résultats ne sont pas regroupés, le filtre porte sur la signature de contenu (les plugins CodeLibs sont nécessaires ; sans eux, le paramètre est ignoré).
   * - ``fields.label``
     - Filtre par nom d'étiquette. Peut être répété. Il s'agit du cas le plus courant de la famille générique ``fields.<name>`` : tout paramètre de requête ``fields.<name>`` restreint les résultats aux documents dont le champ ``<name>`` correspond à la valeur spécifiée.
   * - ``as.*``
     - Conditions de recherche avancée. Tout paramètre ``as.<name>`` (ex. : ``as.q``, ``as.filetype``) est transmis au générateur de conditions de recherche avancée. Peut être répété pour chaque nom.
   * - ``track_total_hits``
     - Transmis au moteur de recherche pour contrôler le comptage précis des résultats (ex. : ``true`` ou un seuil entier). Influence la valeur de ``record_count_relation`` (``EQUAL_TO`` ou ``GREATER_THAN_OR_EQUAL_TO``). ``false`` n'est pas accepté et produit ``invalid_request``.
   * - ``facet.field``
     - Champ de facette. Peut être répété (tableau).
   * - ``facet.query``
     - Requête de facette. Peut être répété (tableau).
   * - ``facet.size``
     - Nombre maximum de termes de facette à retourner (entier, ``>=1``). Lorsqu'il est indiqué avec ``facet.field`` ou ``facet.query``, une valeur inférieure ou égale à ``0`` et une valeur qui n'est pas un entier produisent ``invalid_request`` (HTTP 400). Une valeur supérieure à ``query.facet.fields.size.max`` (``1000`` par défaut) est silencieusement plafonnée.
   * - ``facet.minDocCount``
     - Nombre minimum de documents contenant un terme de facette (entier). Lorsqu'il est indiqué avec ``facet.field`` ou ``facet.query``, une valeur qui n'est pas un entier produit ``invalid_request``.
   * - ``facet.sort``
     - Tri des facettes.
   * - ``facet.missing``
     - Traitement des facettes pour les documents sans valeur.
   * - ``geo.location.point``
     - Point central des coordonnées géographiques (ex. : ``35.0,139.0``).
   * - ``geo.location.distance``
     - Distance depuis le point central (ex. : ``10km``).

Tableau : Paramètres de requête

Réponse
-------

En cas de succès (200), les champs suivants sont retournés directement sous ``response`` dans l'enveloppe commune.

::

    {
      "response": {
        "status": 0,
        "q": "Fess",
        "query_id": "f8b1c2d3e4a5",
        "exec_time": 0.012,
        "query_time": 8,
        "page_size": 20,
        "page_number": 1,
        "record_count": 42,
        "record_count_relation": "EQUAL_TO",
        "page_count": 3,
        "offset": 0,
        "highlight_params": "&hq=Fess",
        "next_page": true,
        "prev_page": false,
        "start_record_number": 1,
        "end_record_number": 20,
        "page_numbers": ["1", "2", "3"],
        "partial": false,
        "timed_out": false,
        "shard_failed": false,
        "search_query": "title:Fess OR content:Fess",
        "requested_time": 1717142400000,
        "related_query": ["enterprise search"],
        "related_contents": [],
        "data": [
          {
            "doc_id": "a1b2c3d4e5f6",
            "url": "https://example.com/",
            "title": "Example",
            "content_description": "An example document about Fess.",
            "score": 1.2345
          }
        ],
        "facet_field": [
          {
            "name": "label",
            "result": [
              { "value": "news", "count": 12 }
            ]
          }
        ],
        "facet_query": [
          { "value": "filetype:html", "count": 30 }
        ],
        "permission_state": "RESOLVED"
      }
    }

Les détails de chaque champ sont les suivants.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Champs de réponse

   * - ``q``
     - Terme de recherche (nullable).
   * - ``query_id``
     - Identifiant de la requête.
   * - ``exec_time``
     - Temps d'exécution (double, secondes).
   * - ``query_time``
     - Temps de requête du moteur de recherche (int64, millisecondes).
   * - ``page_size``
     - Taille de la page.
   * - ``page_number``
     - Numéro de la page courante.
   * - ``record_count``
     - Nombre de résultats (int64). Le décompte exact n'est suivi que jusqu'à ``query.track.total.hits`` (par défaut : ``10000``) ; s'il y a davantage de résultats, cette valeur correspond à cette limite et ``record_count_relation`` vaut ``GREATER_THAN_OR_EQUAL_TO``. La limite peut être modifiée pour chaque requête avec ``track_total_hits``.
   * - ``record_count_relation``
     - ``EQUAL_TO`` indique un comptage exact ; ``GREATER_THAN_OR_EQUAL_TO`` indique que seule la borne inférieure est connue.
   * - ``page_count``
     - Nombre total de pages.
   * - ``offset``
     - Valeur du paramètre de requête ``offset`` à envoyer pour demander une page ultérieure (entier, ``>=0``) ; voir ``offset`` dans les paramètres de requête. ``0`` lorsque |Fess| ne fusionne pas les résultats.
   * - ``highlight_params``
     - Chaîne de paramètres de requête pour la mise en évidence.
   * - ``next_page``
     - Indique s'il existe une page suivante (bool).
   * - ``prev_page``
     - Indique s'il existe une page précédente (bool).
   * - ``start_record_number``
     - Numéro du premier enregistrement de cette page.
   * - ``end_record_number``
     - Numéro du dernier enregistrement de cette page.
   * - ``page_numbers``
     - Tableau des numéros de page à afficher dans le paginateur (chaînes de caractères).
   * - ``partial``
     - Indique si les résultats peuvent être partiels (bool). Vaut toujours ``true`` lorsque ``timed_out`` ou ``shard_failed`` vaut ``true`` ; peut aussi valoir ``true`` sans que ce soit le cas de l'un ou l'autre, par exemple lorsque la recherche n'a pas pu être exécutée ou lorsque la recherche sémantique d'une recherche hybride n'a pas pu être exécutée (par exemple parce que le fournisseur d'embedding est injoignable ; seuls les résultats de la recherche par mots-clés sont alors retournés).
   * - ``timed_out``
     - Indique si le délai d'attente de la requête (``query.timeout``) a été dépassé et que le moteur de recherche a cessé de collecter les résultats, ou si la recherche sémantique d'une recherche hybride n'a pas répondu dans le délai ``rank.fusion.timeout`` et a été écartée (bool).
   * - ``shard_failed``
     - Indique si un ou plusieurs shards ont échoué (bool).
   * - ``search_query``
     - Requête de recherche réellement exécutée.
   * - ``requested_time``
     - Horodatage de la requête (int64, epoch en millisecondes).
   * - ``related_query``
     - Tableau des requêtes associées (chaînes de caractères).
   * - ``related_contents``
     - Tableau des contenus associés (chaînes de caractères).
   * - ``data``
     - Tableau des résultats de recherche, un élément par document. Seuls les champs autorisés par ``QueryFieldConfig#isApiResponseField`` sont inclus ; les valeurs null et les clés vides sont exclues.
   * - ``facet_field``
     - Tableau présent uniquement si des facettes de champ ont été demandées. Chaque élément est de la forme ``{name, result:[{value, count}]}``.
   * - ``facet_query``
     - Tableau présent uniquement si des requêtes de facette ont été demandées. Chaque élément est de la forme ``{value, count}``.
   * - ``permission_state``
     - Indique si les permissions de groupe et de rôle de l'utilisateur qui recherche ont été résolues (``RESOLVED``, ``PENDING`` ou ``FAILED``). ``PENDING`` (encore en cours de résolution) et ``FAILED`` (échec, ou résolution partielle seulement) signifient que l'utilisateur a moins de permissions qu'il ne devrait, de sorte que les résultats peuvent omettre des documents qu'il devrait pouvoir voir. Un invité est ``RESOLVED``.

Tableau : Champs de réponse

.. note::

   Lorsqu'un plugin envoie la recherche ailleurs au lieu de l'exécuter (par exemple un « bang » à la DuckDuckGo comme ``!g``), la réponse de succès ne contient que ``q`` et ``redirect_url``. Le client doit naviguer vers ``redirect_url``.

.. note::

   Un résultat avec ``partial: true``, ``record_count: 0`` et ``data`` vide ne signifie pas qu'aucun document ne correspond. |Fess| répond sous cette forme, avec le statut HTTP 200, lorsque le moteur de recherche ne peut pas exécuter la recherche, par exemple parce qu'il est arrêté ou injoignable ; la page de recherche du thème fourni l'affiche comme une recherche incomplète, et non comme une erreur. Vérifiez ``partial`` avant qu'un client ne traite 0 résultat comme « aucun résultat », et utilisez :doc:`api-health` pour savoir si le moteur de recherche est disponible : tant qu'il ne l'est pas, ``/api/v2/health`` répond 503. Lorsque le moteur de recherche refuse la recherche faute de capacité, que l'index est fermé ou que le moteur de recherche ne répond pas à la recherche dans le délai ``index.search.timeout``, la réponse est à la place le 503 décrit dans le tableau ci-dessous.

Réponse d'erreur
----------------

Pour le détail du modèle d'erreur, voir :doc:`api-overview`. Les statuts HTTP retournés par ce point de terminaison sont les suivants.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Réponses d'erreur

   * - Code de statut
     - Description
   * - 400 Bad Request
     - La requête est incorrecte (par exemple une requête de recherche invalide, ``num`` inférieur ou égal à ``0``, un paramètre ``facet.*`` invalide ou ``track_total_hits=false``).
   * - 401 Unauthorized
     - Authentification requise (connexion obligatoire activée avec un appelant anonyme, ou requête portant un jeton d'accès non enregistré ou expiré).
   * - 403 Forbidden
     - La session de connexion doit d'abord changer son mot de passe. ``error.code`` vaut ``password_change_required`` (voir :ref:`api-password-change-required`).
   * - 405 Method Not Allowed
     - La méthode HTTP n'est pas autorisée.
   * - 500 Internal Server Error
     - Une erreur interne s'est produite sur le serveur.
   * - 503 Service Unavailable
     - Le moteur de recherche a refusé la recherche faute de capacité (il a répondu 429 ou 503), ou n'y a pas répondu dans le délai ``index.search.timeout`` (``3m`` par défaut). ``error.code`` vaut ``service_unavailable`` et un en-tête ``Retry-After`` indique le nombre de secondes à attendre (``5``). La requête elle-même est correcte : réessayez après une courte attente.

Tableau : Réponses d'erreur

Récupération de tous les documents (recherche par défilement / NDJSON)
======================================================================

Requête
-------

====================  ====================================================
Méthode HTTP          GET
Point de terminaison  ``/api/v2/documents/all``
====================  ====================================================

Diffuse en continu tous les documents correspondant à la requête au format NDJSON (``application/x-ndjson``).
Chaque ligne est un objet ``{"data":{...}}`` contenant les champs autorisés par ``QueryFieldConfig#isApiResponseField``. Contrairement à ``GET /search``, le score de recherche ``score`` n'est pas inclus.

En cas d'échec en cours de diffusion, y compris lorsqu'une recherche reste sans réponse dans le délai ``index.search.timeout``, le statut reste ``200``, la ligne suivante est écrite en dernière ligne et le flux est vidé (flush).

::

    {"error":{"code":"internal_error","message":"stream error"}}

Le client doit donc vérifier la première clé de la dernière ligne pour distinguer une fin normale (``data``) d'une erreur serveur (``error``).

La requête est construite à partir de ``q``, ``sort``, ``lang``, ``ex_q``, ``fields.*`` et ``as.*``. ``num`` est le nombre de documents lus dans le moteur de recherche à chaque lot, et non une limite pour le flux. Les résultats ne sont pas regroupés, et ``collapse_group``, ``start``, ``offset``, ``track_total_hits``, ``facet.*`` et ``geo.*`` sont ignorés.
La recherche par défilement est désactivée par défaut (``api.search.scroll=false``). Tant qu'elle est désactivée, une erreur ``invalid_request`` (400) est retournée. Pour l'activer, définissez ``api.search.scroll=true`` dans ``fess_config.properties`` (voir :doc:`../config/search-scroll`).

Paramètres de requête
---------------------

Les paramètres explicitement définis dans la spécification sont les suivants.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Paramètres de requête

   * - ``q``
     - Terme de recherche.
   * - ``sort``
     - Critère de tri.
   * - ``num``
     - Taille de la page (lot de défilement) (entier, ``>=1``). Une valeur ``<= 0`` provoque une erreur ``invalid_request``.
   * - ``lang``
     - Langue de recherche. Peut être répété (tableau).
   * - ``ex_q``
     - Expression de requête supplémentaire. Peut être répété (tableau).
   * - ``fields.label``
     - Filtre par nom d'étiquette. Peut être répété (tableau). Fait partie de la famille générique ``fields.<name>`` (voir ``GET /search``).

Tableau : Paramètres de requête

Réponse
-------

En cas de succès (200), le Content-Type est ``application/x-ndjson``, et les résultats sont retournés à raison d'un document par ligne.

::

    {"data":{"url":"https://example.com/","title":"Example"}}
    {"data":{"url":"https://example.org/","title":"Example Org"}}

Réponse d'erreur
----------------

Pour le détail du modèle d'erreur, voir :doc:`api-overview`. Les statuts HTTP retournés par ce point de terminaison sont les suivants.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Réponses d'erreur

   * - Code de statut
     - Description
   * - 400 Bad Request
     - Requête incorrecte, ``num <= 0``, ou recherche par défilement désactivée (``api.search.scroll=false``).
   * - 401 Unauthorized
     - Authentification requise (connexion obligatoire activée avec un appelant anonyme, ou requête portant un jeton d'accès non enregistré ou expiré).
   * - 403 Forbidden
     - La session de connexion doit d'abord changer son mot de passe. ``error.code`` vaut ``password_change_required`` (voir :ref:`api-password-change-required`).
   * - 405 Method Not Allowed
     - La méthode HTTP n'est pas autorisée.
   * - 500 Internal Server Error
     - Une erreur interne s'est produite sur le serveur.
   * - 503 Service Unavailable
     - Le moteur de recherche n'a pas pu prendre la requête en charge : il est injoignable, a refusé la requête faute de capacité ou n'a pas répondu à une recherche dans le délai ``index.search.timeout`` avant l'envoi du premier document. ``error.code`` vaut ``service_unavailable`` et un en-tête ``Retry-After`` indique le nombre de secondes à attendre (``5``). La requête elle-même est correcte : réessayez après une courte attente.

Tableau : Réponses d'erreur

Voir aussi
==========

- :doc:`../user/search-field`
- :doc:`../user/special-char`
- :doc:`../user/search-wildcard`
- :doc:`api-similar` - API des documents similaires
