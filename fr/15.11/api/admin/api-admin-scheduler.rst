==========================
API Scheduler
==========================

Vue d'ensemble
==============

L'API Scheduler permet de gérer les tâches planifiées de |Fess|.
Vous pouvez démarrer/arrêter les tâches d'exploration, créer/modifier/supprimer des configurations de planification, etc.

URL de base
===========

::

    /api/admin/scheduler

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
     - Obtention de la liste des tâches planifiées
   * - GET
     - /setting/{id}
     - Obtention d'une tâche planifiée
   * - POST
     - /setting
     - Création d'une tâche planifiée
   * - PUT
     - /setting
     - Mise à jour d'une tâche planifiée
   * - DELETE
     - /setting/{id}
     - Suppression d'une tâche planifiée
   * - PUT
     - /{id}/start
     - Démarrage d'une tâche
   * - PUT
     - /{id}/stop
     - Arrêt d'une tâche

Obtention de la liste des tâches planifiées
===========================================

Requête
-------

::

    GET /api/admin/scheduler/settings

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
     - Nombre d'éléments par page (défaut : 25 ; configurable via ``paging.page.size`` dans ``fess_config.properties``)
   * - ``page``
     - Integer
     - Non
     - Numéro de page (base 1 ; défaut : 1)

Réponse
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "settings": [
          {
            "id": "job_id_1",
            "name": "Default Crawler",
            "target": "all",
            "cron_expression": "0 0 * * *",
            "script_type": "javascript",
            "script_data": "...",
            "job_logging": "true",
            "crawler": "true",
            "available": "true",
            "sort_order": 0,
            "version_no": 1,
            "running": false
          }
        ],
        "total": 5
      }
    }

.. note::

   L'objet ``response`` contient toujours ``version`` (version du produit) et ``status`` (code de résultat). Consultez :doc:`api-admin-overview` pour le format de réponse commun. Les exemples suivants peuvent omettre ``version`` par souci de concision.

.. note::

   Dans les réponses, ``job_logging`` / ``crawler`` / ``available`` sont retournés sous forme de chaînes de caractères (``"true"`` / ``"false"``). ``running`` est un champ booléen, spécifique aux réponses, indiquant si la tâche est en cours d'exécution (ne peut pas être spécifié dans les requêtes). ``total`` est le nombre total de tâches correspondant à la requête.

Obtention d'une tâche planifiée
===============================

Requête
-------

::

    GET /api/admin/scheduler/setting/{id}

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "job_id_1",
          "name": "Default Crawler",
          "target": "all",
          "cron_expression": "0 0 * * *",
          "script_type": "javascript",
          "script_data": "return container.getComponent(\"crawlJob\").execute();",
          "job_logging": "true",
          "crawler": "true",
          "available": "true",
          "sort_order": 0,
          "version_no": 1,
          "running": false
        }
      }
    }

Création d'une tâche planifiée
==============================

Requête
-------

::

    POST /api/admin/scheduler/setting
    Content-Type: application/json

Corps de la requête
~~~~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "name": "Daily Crawler",
      "target": "all",
      "cron_expression": "0 2 * * *",
      "script_type": "javascript",
      "script_data": "return container.getComponent(\"crawlJob\").execute();",
      "job_logging": "true",
      "crawler": "true",
      "available": "true",
      "sort_order": 1
    }

Description des champs
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Champ
     - Requis
     - Description
   * - ``name``
     - Oui
     - Nom de la tâche (max 100 caractères)
   * - ``target``
     - Oui
     - Cible d'exécution (max 100 caractères). Spécifier ``all`` ou un nom de cible spécifique
   * - ``cron_expression``
     - Non
     - Expression Cron (cinq champs : minute heure jour mois jour-semaine, au format cron4j). Max 100 caractères, validée en tant qu'expression cron. Un champ de secondes de style Quartz et ``?`` ne sont pas utilisables (``0 0 * * * ?`` est refusée). Si vide, la tâche n'est pas planifiée et ne peut être démarrée que manuellement
   * - ``script_type``
     - Oui
     - Type de script (max 100 caractères). ``javascript`` (valeur par défaut pour les nouvelles tâches, déterminée par la propriété ``job.default.script``) ou ``groovy`` (nécessite le plugin ``fess-script-groovy``)
   * - ``script_data``
     - Non
     - Script à exécuter. La taille maximale est définie par ``form.admin.max.input.size`` dans ``fess_config.properties``
   * - ``job_logging``
     - Non
     - Activer la journalisation des tâches (chaîne)
   * - ``crawler``
     - Non
     - S'il s'agit d'une tâche d'exploration (chaîne)
   * - ``available``
     - Non
     - Activé/Désactivé (chaîne)
   * - ``sort_order``
     - Oui
     - Ordre d'affichage (entier entre 0 et 2147483647)

.. note::

   ``job_logging`` / ``crawler`` / ``available`` sont des champs de type chaîne. Dans les requêtes, spécifier ``"on"`` ou ``"true"`` (insensible à la casse) les active ; toute autre valeur (``"false"``, chaîne vide ou non spécifié) est traitée comme désactivée. Dans les réponses, ils sont retournés sous la forme ``"true"`` / ``"false"``.

.. note::

   ``crud_mode`` est défini automatiquement côté serveur et n'a pas besoin d'être spécifié dans les requêtes. Les champs d'audit tels que ``created_by`` / ``created_time`` sont également définis côté serveur.

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_job_id",
        "created": true
      }
    }

Exemples d'expressions Cron
~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Expression Cron
     - Description
   * - ``0 2 * * *``
     - Exécution tous les jours à 2h du matin
   * - ``0 */6 * * *``
     - Exécution toutes les 6 heures (à 0h, 6h, 12h et 18h)
   * - ``0 2 * * 1``
     - Exécution tous les lundis à 2h du matin (les jours de la semaine vont de ``0`` pour dimanche à ``6`` pour samedi)
   * - ``0 2 1 * *``
     - Exécution le 1er de chaque mois à 2h du matin

Mise à jour d'une tâche planifiée
=================================

Requête
-------

::

    PUT /api/admin/scheduler/setting
    Content-Type: application/json

Corps de la requête
~~~~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "id": "existing_job_id",
      "name": "Updated Crawler",
      "target": "all",
      "cron_expression": "0 3 * * *",
      "script_type": "javascript",
      "script_data": "...",
      "job_logging": "true",
      "crawler": "true",
      "available": "true",
      "sort_order": 1,
      "version_no": 1
    }

.. note::

   Pour les mises à jour, ``id`` (max 1000 caractères) et ``version_no`` sont obligatoires. ``version_no`` est utilisé pour le verrouillage optimiste ; spécifiez la valeur retournée dans la réponse de récupération. Si la valeur ne correspond pas, la mise à jour échoue. Les autres champs obligatoires (``name`` / ``target`` / ``script_type`` / ``sort_order``) sont identiques à ceux de la création.

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_job_id",
        "created": false
      }
    }

Suppression d'une tâche planifiée
=================================

Une tâche en cours d'exécution est arrêtée avant d'être supprimée. |Fess| attend jusqu'à 30 secondes la fin de la tâche ; la réponse peut donc prendre autant de temps. Si la tâche ne peut pas être arrêtée ou n'est pas terminée au bout de 30 secondes, elle n'est pas supprimée et une erreur est renvoyée (statut HTTP ``400``, ``status`` ``1``).

Requête
-------

::

    DELETE /api/admin/scheduler/setting/{id}

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_job_id",
        "created": false
      }
    }

Démarrage d'une tâche
=====================

Exécute immédiatement une tâche planifiée.

Requête
-------

::

    PUT /api/admin/scheduler/{id}/start

Réponse
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "job_log_id": "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6"
      }
    }

Champs de la réponse
~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``job_log_id``
     - ID du journal de la tâche démarrée. Émis lorsque la journalisation des tâches est activée. Absent de la réponse lorsque la journalisation des tâches est désactivée.

Notes
-----

- Si la tâche est déjà en cours d'exécution, le démarrage échoue et une erreur est retournée (``status`` différent de ``0``).
- Si la tâche est désactivée (``available`` n'est pas activé), le démarrage échoue également avec une erreur.
- ``job_log_id`` est émis uniquement lorsque la journalisation des tâches est activée (``job_logging`` est activé).

Arrêt d'une tâche
=================

Arrête une tâche en cours d'exécution.

Requête
-------

::

    PUT /api/admin/scheduler/{id}/stop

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

Création et exécution d'une tâche d'exploration
-----------------------------------------------

.. code-block:: bash

    # Créer la tâche
    curl -X POST "http://localhost:8080/api/admin/scheduler/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "name": "Hourly Crawler",
           "target": "all",
           "cron_expression": "0 * * * *",
           "script_type": "javascript",
           "script_data": "return container.getComponent(\"crawlJob\").execute();",
           "job_logging": "true",
           "crawler": "true",
           "available": "true",
           "sort_order": 1
         }'

    # Exécuter la tâche immédiatement
    curl -X PUT "http://localhost:8080/api/admin/scheduler/{job_id}/start" \
         -H "Authorization: Bearer YOUR_TOKEN"

Vérification de l'état des tâches
---------------------------------

.. code-block:: bash

    # Vérifier l'état de toutes les tâches
    curl "http://localhost:8080/api/admin/scheduler/settings" \
         -H "Authorization: Bearer YOUR_TOKEN"

    # Le champ running indique si la tâche est en cours d'exécution

Informations complémentaires
============================

- :doc:`api-admin-overview` - Vue d'ensemble de l'API Admin
- :doc:`api-admin-joblog` - API des journaux de tâches
- :doc:`../../admin/scheduler-guide` - Guide de gestion du planificateur
