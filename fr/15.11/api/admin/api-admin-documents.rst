==========================
Documents API
==========================

Vue d'ensemble
==============

L'API Documents est une API d'administration de |Fess| permettant d'enregistrer en masse des documents dans l'index.
Elle permet aux systèmes externes d'ajouter directement des documents à l'index sans passer par le robot d'exploration.
Plusieurs documents peuvent être enregistrés en une seule requête.

URL de base
===========

::

    /api/admin/documents

Authentification
================

Pour appeler cette API, une authentification par jeton d'accès est requise, comme expliqué dans :doc:`api-admin-overview`.
Le jeton doit disposer des permissions d'accès à l'API d'administration (par défaut ``Radmin-api``).
Cette permission peut être modifiée via la clé de configuration ``api.admin.access.permissions``.

.. warning::

   Un jeton disposant de cette permission peut appeler toutes les API d'administration, pas seulement ce point de terminaison.
   Émettez un jeton dédié à l'enregistrement, définissez une date d'expiration et gardez-le secret.
   Dans le champ des permissions de l'écran des jetons d'accès, saisissez ``{role}admin-api`` (la valeur enregistrée est ``Radmin-api``).

Liste des points de terminaison
===============================

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Méthode
     - Chemin
     - Description
   * - PUT
     - /bulk
     - Enregistrement en masse de documents

.. note::

   Ce point de terminaison accepte uniquement la méthode ``PUT``.

Enregistrement en masse de documents
=====================================

Enregistre plusieurs documents dans l'index en une seule fois.

Requête
-------

::

    PUT /api/admin/documents/bulk
    Content-Type: application/json

Corps de la requête
~~~~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "documents": [
        {
          "url": "https://example.com/page1",
          "title": "Page d'exemple 1",
          "content": "Voici le texte du corps de la page 1."
        },
        {
          "url": "https://example.com/page2",
          "title": "Page d'exemple 2",
          "content": "Voici le texte du corps de la page 2."
        }
      ]
    }

Description des champs
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Champ
     - Requis
     - Description
   * - ``documents``
     - Oui
     - Tableau des documents à enregistrer. Chaque document est spécifié sous forme de correspondance entre nom de champ et valeur. Si la valeur est ``null`` ou un tableau vide, une erreur est retournée (``status`` = ``1``).

Champs du document
~~~~~~~~~~~~~~~~~~

Chaque document peut spécifier librement les champs de l'index sous forme de correspondance entre nom et valeur.
Au minimum, ``url`` et ``title`` doivent être spécifiés (conformément au paramètre
``index.admin.required.fields``, dont la valeur par défaut est ``url,title,role,boost`` ;
``role`` et ``boost`` étant complétés automatiquement comme indiqué ci-après, seuls ``url`` et ``title`` sont en pratique obligatoires).

Si un seul document a un champ obligatoire manquant ou un type incorrect, toute la requête est rejetée et aucun document n'est enregistré.

Les champs suivants sont complétés automatiquement lorsqu'ils sont omis :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Valeur par défaut en cas d'omission
   * - ``content_length``
     - Somme du nombre de caractères de ``title`` et de ``content``
   * - ``favorite_count``
     - ``0``
   * - ``click_count``
     - ``0``
   * - ``boost``
     - ``1.0``
   * - ``role``
     - ``["Rguest", "1guest"]`` (rôles invité, lorsque ``role.search.guest.permissions`` a sa valeur par défaut)
   * - ``last_modified``
     - Heure actuelle
   * - ``timestamp``
     - Heure actuelle

De plus, les champs suivants sont générés automatiquement lors de l'enregistrement :

- ``id`` - Généré de façon déterministe à partir de l'``url`` du document (ainsi que de ``role`` et ``virtual_host``),
  et utilisé comme identifiant de document OpenSearch (``_id``). Cette valeur est retournée dans ``items[].id`` de la réponse.
- ``doc_id`` - Un UUID aléatoire est généré à chaque enregistrement et stocké comme champ du document.

.. note::

   ``id`` est généré à partir de la combinaison de ``url``, ``role`` et ``virtual_host``. Enregistrer à nouveau la
   même combinaison remplace entièrement le document existant (``items[].result`` vaut ``OK``). Les champs omis ne
   sont pas conservés et des valeurs comme ``click_count`` reviennent à leur valeur par défaut.

   Avec un autre ``role`` ou ``virtual_host``, un autre document est créé et celui qui porte les anciennes
   permissions subsiste. Pour modifier les permissions, supprimez par URL (voir Exemples d'utilisation), puis
   enregistrez à nouveau.

Spécification des permissions (role)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les valeurs de ``role`` ne sont pas converties : elles sont stockées telles quelles.
Les valeurs de la forme ``{user}taro`` ou ``{role}guest`` ne correspondent à aucun utilisateur de recherche.
Indiquez dans un tableau des valeurs encodées comme les suivantes.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Valeur
     - Signification
   * - ``1taro``
     - Utilisateur ``taro`` (préfixe ``1``)
   * - ``2sales``
     - Groupe ``sales`` (préfixe ``2``)
   * - ``Radmin``
     - Rôle ``admin`` (préfixe ``R``)
   * - ``D2sales``
     - Refuser le groupe ``sales`` (placer ``D`` devant la valeur à refuser)

Les noms sont comparés à l'identique, en tenant compte de la casse.
Indiquez les valeurs de refus avec des valeurs d'autorisation. Un document n'ayant que des valeurs de refus n'apparaît pas dans les résultats.
Si ``role`` est omis, les rôles invité sont attribués et le document apparaît aussi dans les recherches d'utilisateurs non connectés.

Remarques
~~~~~~~~~

- Si le champ ``lang`` contient ``"auto"``, la langue est détectée automatiquement à partir du contenu.
- Si ``config_id`` est spécifié, le pipeline d'ingestion (ingest pipeline) de la configuration d'exploration correspondante est appliqué.
- Si la génération de miniatures est activée (``thumbnail.crawler.enabled``), une tentative de génération de miniature est effectuée lors de l'enregistrement.
- La valeur de chaque champ est validée en fonction du type de champ configuré (``index.admin.array.fields``,
  ``index.admin.date.fields``, ``index.admin.long.fields``, etc.).
  Si le type ne correspond pas, une erreur est retournée (``status`` = ``1``).
- Les plugins d'ingestion de |Fess| ne sont pas appliqués (l'ingest pipeline choisi par ``config_id`` est une fonction du moteur de recherche, distincte de ces plugins).
- ``label`` n'est pas attribué d'après les URL cibles de la configuration des labels. Si nécessaire, indiquez dans ``label`` un tableau de valeurs de label.
  L'exécution de la tâche « Label Updater » remplace ``label`` par les valeurs déduites de l'URL.

Réponse
-------

La réponse retourne le résultat du traitement de chaque document enregistré dans un tableau ``items``.
Les éléments traités avec succès contiennent ``result`` et ``id`` ; les éléments en échec contiennent ``result`` et ``message``.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "items": [
          {
            "result": "CREATED",
            "id": "abcdef0123456789"
          },
          {
            "result": "CREATED",
            "id": "0123456789abcdef"
          }
        ]
      }
    }

Si ``status`` est ``0``, cela indique que tous les documents ont été enregistrés avec succès.
``items[].result`` est ``CREATED`` lors d'une création, et ``OK`` lors de la mise à jour d'un document existant.

Si l'enregistrement échoue pour l'un des éléments, ``status`` devient ``9`` (FAILED) et
l'élément concerné contient un champ ``message`` (``result`` est alors un nom de statut d'erreur tel que ``CONFLICT`` ou
``BAD_REQUEST``). Les éléments traités avec succès retournent leur ``id`` normalement.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 9,
        "items": [
          {
            "result": "CREATED",
            "id": "abcdef0123456789"
          },
          {
            "result": "BAD_REQUEST",
            "message": "failure reason ..."
          }
        ]
      }
    }

.. note::

   Si la requête elle-même est invalide (``documents`` absent ou vide, champ obligatoire manquant,
   type de champ incorrect, etc.), le traitement d'enregistrement des documents n'est pas exécuté et
   une réponse d'erreur contenant ``status`` = ``1`` (BAD_REQUEST) et ``message`` est retournée.
   Dans ce cas, le tableau ``items`` n'est pas retourné.

Champs de la réponse
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``items``
     - Tableau des résultats de traitement de chaque document
   * - ``items[].result``
     - Nom du statut du résultat de traitement. ``CREATED`` lors d'une création, ``OK`` lors d'une mise à jour, ou un nom de statut d'erreur tel que ``BAD_REQUEST`` en cas d'échec
   * - ``items[].id``
     - ID du document enregistré (en cas de succès uniquement)
   * - ``items[].message``
     - Message indiquant la raison de l'échec (en cas d'échec uniquement)

Exemples d'utilisation
======================

Enregistrement en masse de documents
-------------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/documents/bulk" \
         -H "Authorization: Bearer ${FESS_TOKEN}" \
         -H "Content-Type: application/json" \
         -d '{
           "documents": [
             {
               "url": "https://example.com/page1",
               "title": "Page d'\''exemple 1",
               "content": "Voici le texte du corps de la page 1.",
               "role": ["Rguest"]
             }
           ]
         }'

Suppression de documents par URL
--------------------------------

Pour supprimer, utilisez ``DELETE /api/admin/searchlist/query`` de l':doc:`api-admin-searchlist`.
Indiquez ``q`` dans un corps de requête JSON, et non dans la chaîne de requête de l'URL.
Entourer l'URL de guillemets doubles, comme dans ``url:"..."``, sélectionne les documents dont l'URL correspond exactement.

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/searchlist/query" \
         -H "Authorization: Bearer ${FESS_TOKEN}" \
         -H "Content-Type: application/json" \
         -d '{"q": "url:\"https://example.com/page1\""}'

Les documents ayant un autre ``role`` ou ``virtual_host``, ainsi que les documents explorés de même URL, sont également supprimés.
Le nombre de documents supprimés est retourné dans ``count`` (``status`` vaut ``0`` même sans correspondance).
``items[].id`` de l'enregistrement en masse n'est pas un ``doc_id`` et ne peut donc pas être utilisé avec ``DELETE /api/admin/searchlist/doc/{id}``.

Informations complémentaires
=============================

- :doc:`api-admin-overview` - Vue d'ensemble de l'API Admin
- :doc:`api-admin-searchlist` - API de recherche et de gestion des documents
- :doc:`api-admin-crawlinginfo` - API des informations d'exploration
- :doc:`../../admin/searchlist-guide` - Guide de gestion de la liste de recherche
