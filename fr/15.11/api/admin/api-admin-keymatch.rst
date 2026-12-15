==========================
KeyMatch API
==========================

Vue d'ensemble
==============

L'API KeyMatch permet de gérer les correspondances de clé (association entre mots-clés de recherche et résultats) dans |Fess|.
Vous pouvez faire apparaître des documents spécifiques en haut des résultats pour certains mots-clés.

URL de base
===========

::

    /api/admin/keymatch

Liste des points de terminaison
===============================

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Méthode
     - Chemin
     - Description
   * - GET
     - /settings
     - Obtention de la liste des correspondances de clé
   * - GET
     - /setting/{id}
     - Obtention d'une correspondance de clé
   * - POST
     - /setting
     - Création d'une correspondance de clé
   * - PUT
     - /setting
     - Mise à jour d'une correspondance de clé
   * - DELETE
     - /setting/{id}
     - Suppression d'une correspondance de clé

Obtention de la liste des correspondances de clé
================================================

Requête
-------

::

    GET /api/admin/keymatch/settings

Paramètres
~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - Paramètre
     - Type
     - Requis
     - Description
   * - ``size``
     - Integer
     - Non
     - Nombre d'éléments par page (par défaut : 25, valeur du paramètre ``paging.page.size``)
   * - ``page``
     - Integer
     - Non
     - Numéro de page (commence à 1, par défaut : 1)
   * - ``term``
     - String
     - Non
     - Filtrage par mot-clé de recherche (correspondance avec caractères génériques)
   * - ``query``
     - String
     - Non
     - Filtrage par requête de correspondance (correspondance avec caractères génériques)

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "settings": [
          {
            "id": "keymatch_id_1",
            "term": "download",
            "query": "title:download OR content:download",
            "max_size": 10,
            "boost": 10.0,
            "version_no": 1
          }
        ],
        "total": 5
      }
    }

.. note::

   ``total`` contient le nombre total d'éléments correspondant aux critères de filtrage (et non le nombre d'éléments de la page courante).
   En plus des champs ci-dessus, chaque objet de configuration peut inclure ``virtual_host``,
   ``created_by``, ``created_time``, ``updated_by`` et ``updated_time`` lorsque des valeurs sont définies.

Obtention d'une correspondance de clé
=====================================

Requête
-------

::

    GET /api/admin/keymatch/setting/{id}

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "keymatch_id_1",
          "term": "download",
          "query": "title:download OR content:download",
          "max_size": 10,
          "boost": 10.0,
          "created_by": "admin",
          "created_time": 1700000000000,
          "updated_by": "admin",
          "updated_time": 1700000000000,
          "version_no": 1
        }
      }
    }

.. note::

   ``version_no`` est le numéro de version utilisé pour le verrouillage optimiste. Lors de la mise à jour d'une correspondance de clé,
   spécifiez la valeur de ``version_no`` obtenue lors de la récupération dans le corps de la requête.
   Si l'identifiant spécifié n'existe pas, une erreur est renvoyée.

Création d'une correspondance de clé
====================================

Requête
-------

::

    POST /api/admin/keymatch/setting
    Content-Type: application/json

Corps de la requête
~~~~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "term": "pricing",
      "query": "url:*/pricing* OR title:pricing",
      "max_size": 5,
      "boost": 20.0
    }

Description des champs
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - Champ
     - Type
     - Requis
     - Description
   * - ``term``
     - String
     - Oui
     - Mot-clé de recherche (100 caractères maximum)
   * - ``query``
     - String
     - Oui
     - Requête de correspondance (longueur maximale définie par le paramètre ``form.admin.max.input.size``)
   * - ``max_size``
     - Integer
     - Oui
     - Nombre maximum d'affichages (entier supérieur ou égal à 0 ; valeur initiale dans l'interface d'administration : 10)
   * - ``boost``
     - Float
     - Oui
     - Valeur de boost (valeur initiale dans l'interface d'administration : 100.0)
   * - ``virtual_host``
     - String
     - Non
     - Nom d'hôte virtuel (1000 caractères maximum ; à spécifier pour basculer les correspondances de clé par hôte virtuel)

.. note::

   ``max_size`` et ``boost`` sont obligatoires via l'API. Les valeurs initiales affichées dans le formulaire de l'interface d'administration
   ne s'appliquent pas via l'API. En cas d'omission, une erreur de validation est renvoyée.
   Par ailleurs, ``created_by`` et ``created_time`` sont écrasés côté serveur même s'ils sont spécifiés dans la requête.

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_keymatch_id",
        "created": true
      }
    }

Mise à jour d'une correspondance de clé
=======================================

Requête
-------

::

    PUT /api/admin/keymatch/setting
    Content-Type: application/json

Corps de la requête
~~~~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "id": "existing_keymatch_id",
      "term": "pricing",
      "query": "url:*/pricing* OR title:pricing OR content:price",
      "max_size": 10,
      "boost": 15.0,
      "version_no": 1
    }

Description des champs
~~~~~~~~~~~~~~~~~~~~~~

En plus des champs de création (``term``, ``query``, ``max_size``, ``boost``, ``virtual_host``),
les champs suivants doivent être spécifiés.

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - Champ
     - Type
     - Requis
     - Description
   * - ``id``
     - String
     - Oui
     - Identifiant de la correspondance de clé à mettre à jour (1000 caractères maximum)
   * - ``version_no``
     - Integer
     - Oui
     - Numéro de version pour le verrouillage optimiste ; spécifier la valeur obtenue lors de la récupération

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_keymatch_id",
        "created": false
      }
    }

Suppression d'une correspondance de clé
=======================================

Requête
-------

::

    DELETE /api/admin/keymatch/setting/{id}

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

Exemples d'utilisation
======================

Création d'une correspondance de clé pour une page produit
----------------------------------------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/keymatch/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "term": "product features",
           "query": "url:*/products/* AND (title:features OR content:features)",
           "max_size": 10,
           "boost": 15.0
         }'

Correspondance de clé pour les pages de support
-----------------------------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/keymatch/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "term": "help",
           "query": "url:*/support/* OR url:*/help/* OR url:*/faq/*",
           "max_size": 5,
           "boost": 20.0
         }'

Informations complémentaires
============================

- :doc:`api-admin-overview` - Vue d'ensemble de l'API Admin
- :doc:`api-admin-elevateword` - API ElevateWord
- :doc:`../../admin/keymatch-guide` - Guide de gestion des correspondances de clé
