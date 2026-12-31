==========================
Maintenance API
==========================

Vue d'ensemble
==============

L'API Maintenance exécute avec un jeton d'accès les opérations de la page :doc:`../../admin/maintenance-guide` : démarrer la réindexation, recharger l'index des documents, supprimer les index du robot d'exploration, reconstruire les index de configuration, télécharger les informations de diagnostic et consulter l'état d'exécution de ces opérations.

Authentification
================

L'accès à cette API nécessite une authentification par jeton d'accès. Veuillez spécifier le jeton d'accès dans l'en-tête de la requête.

::

    Authorization: Bearer <jeton d'accès>

Le jeton d'accès doit disposer de la permission de l'API Admin (par défaut ``Radmin-api``). Pour plus d'informations sur l'obtention d'un jeton d'accès et les détails des permissions, consultez :doc:`api-admin-overview`.

URL de base
===========

::

    /api/admin/maintenance

Liste des points de terminaison
===============================

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - Méthode
     - Chemin
     - Description
   * - GET
     - /
     - Obtenir l'état d'exécution
   * - PUT
     - /reindex
     - Démarrer la réindexation
   * - PUT
     - /reload
     - Recharger l'index des documents
   * - DELETE
     - /crawler
     - Supprimer les index du robot d'exploration
   * - PUT
     - /rebuild
     - Reconstruire les index de configuration
   * - GET
     - /diagnostic
     - Télécharger les informations de diagnostic

La réindexation, le rechargement, la suppression et la reconstruction sont exécutés de manière asynchrone. Une réponse avec ``status`` ``0`` signifie que l'opération a été acceptée, et non qu'elle est terminée ou réussie. La requête est refusée tant que la même opération est en cours.

.. note::

   Ces opérations ne sont pas non plus lancées tant qu'une tâche est en cours d'exécution sur une instance. Le statut HTTP ``400`` est renvoyé et ``message`` indique le nom des tâches en cours. Les tâches exécutées toutes les minutes, comme ``Thumbnail Generator``, comptent pendant leur exécution ; réessayez donc une requête refusée après quelques secondes. Une tâche qui s'exécutait sur une instance arrêtée ou redémarrée est encore prise en compte pendant ``coordinator.heartbeat.ttl`` au maximum (180000 millisecondes, soit 3 minutes, par défaut).

Obtenir l'état d'exécution
==========================

Requête
-------

::

    GET /api/admin/maintenance

Réponse
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "operations": [
          {"name": "reindex", "running": false},
          {"name": "reload_doc_index", "running": true, "hostname": "fess-node1", "created_time": 1796431977058},
          {"name": "clear_crawler_index", "running": false},
          {"name": "reindex_config", "running": false}
        ]
      }
    }

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``operations[].name``
     - Nom de l'opération : ``reindex`` (``/reindex``), ``reload_doc_index`` (``/reload``), ``clear_crawler_index`` (``/crawler``) ou ``reindex_config`` (``/rebuild``)
   * - ``operations[].running``
     - ``true`` tant que l'opération est en cours
   * - ``operations[].hostname``
     - Nom de l'hôte qui exécute l'opération (uniquement pendant l'exécution)
   * - ``operations[].created_time``
     - Date de début de l'opération, en millisecondes depuis l'époque (uniquement pendant l'exécution)

.. note::

   Tenez compte des points suivants lorsque vous lisez ``running``.

   - ``false`` ne signifie pas que l'opération a réussi. La valeur est aussi ``false`` après un échec. Les échecs sont consignés dans le journal du serveur.
   - L'état d'exécution d'une réindexation est prolongé jusqu'à la fin de la copie, y compris lorsque ``replace_aliases`` vaut ``false``. Si l'instance qui l'exécute s'arrête, il expire au plus tard après ``coordinator.heartbeat.ttl`` (180000 millisecondes, soit 3 minutes, par défaut). Toutefois, si l'état de la tâche de copie ne peut pas être lu (par exemple, lorsque l'utilisateur du moteur de recherche n'a pas l'autorisation ``cluster:monitor/task/get``), l'état d'exécution est libéré et affiche ``false`` alors que des documents sont encore en cours de copie.
   - L'état d'exécution d'une reconstruction des index de configuration (``reindex_config``) est prolongé jusqu'à la fin de la reconstruction. Si l'instance qui l'exécute s'arrête, il expire au plus tard après ``coordinator.heartbeat.ttl``. Si une reconstruction reste bloquée, l'état est conservé jusqu'à ce que vous redémarriez cette instance ; dans ce cas, avant de relancer la reconstruction, vérifiez s'il reste un index de sauvegarde, comme décrit dans :doc:`../../admin/maintenance-guide`.
   - Pour ``reload_doc_index`` et ``clear_crawler_index``, l'état d'exécution expire après ``coordinator.operation.ttl`` (7200000 millisecondes, soit 2 heures, par défaut) et n'est pas prolongé. Une opération plus longue affiche ``false`` alors qu'elle est toujours en cours, et la même opération est de nouveau acceptée.
   - La valeur est également ``false`` lorsque l'état ne peut pas être lu dans le moteur de recherche.

Démarrer la réindexation
========================

Copie les documents de l'index des documents actuel dans un nouvel index. Tous les champs sont facultatifs et la requête peut être envoyée sans corps.

Requête
-------

::

    PUT /api/admin/maintenance/reindex

.. code-block:: json

    {
      "replace_aliases": true,
      "reset_dictionaries": false,
      "number_of_shards_for_doc": "5",
      "auto_expand_replicas_for_doc": "0-1"
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 20 35

   * - Champ
     - Type
     - Valeur par défaut
     - Description
   * - ``replace_aliases``
     - boolean
     - ``true``
     - Déplacer les alias ``fess.search`` et ``fess.update`` vers le nouvel index une fois la copie terminée
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - Réinitialiser les paramètres des dictionnaires. Sans effet avec un moteur de recherche sans les plugins CodeLibs
   * - ``number_of_shards_for_doc``
     - string
     - Valeur de ``index.number_of_shards``
     - Nombre de shards du nouvel index (10 caractères au maximum). La valeur par défaut est utilisée si le champ est vide
   * - ``auto_expand_replicas_for_doc``
     - string
     - Valeur de ``index.auto_expand_replicas``
     - ``index.auto_expand_replicas`` du nouvel index (10 caractères au maximum). La valeur par défaut est utilisée si le champ est vide

Le statut HTTP ``400`` est renvoyé lorsque le nouvel index ne peut pas être créé, par exemple parce que le nombre de shards n'est pas valide.

Réponse
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Recharger l'index des documents
===============================

Écrit les dictionnaires enregistrés dans les fichiers du moteur de recherche, puis ferme et rouvre l'index désigné par l'alias ``fess.update``. L'index ne peut pas être interrogé tant qu'il est fermé. La requête n'a pas de corps.

Requête
-------

::

    PUT /api/admin/maintenance/reload

.. note::

   Cette fonction n'est pas disponible avec un moteur de recherche sans les plugins CodeLibs (``search_engine.type`` à ``vanilla``, ``aws`` ou ``cloud``) ; le statut HTTP ``404`` est renvoyé.

Supprimer les index du robot d'exploration
==========================================

Supprime les index du robot d'exploration (``fess_crawler.queue``, ``fess_crawler.data`` et ``fess_crawler.filter``). La requête n'a pas de corps.

Requête
-------

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   N'exécutez pas cette opération pendant qu'un robot d'exploration est en cours d'exécution.

Reconstruire les index de configuration
=======================================

Recrée les index de configuration avec les mappings les plus récents. Les données enregistrées sont conservées.

Pendant la reconstruction des index de configuration ou des utilisateurs (``rebuild_config_index`` ou ``rebuild_user_index``), les requêtes de modification de l'API d'administration (``POST``, ``PUT``, ``DELETE``) sont refusées avec HTTP ``503``, sauf les opérations de cette page et ``PUT /api/admin/scheduler/{id}/stop``. Les modifications dans l'interface d'administration et les modifications de mot de passe, de clés d'accès, de favoris et de tags par l'API v2 sont également refusées. Aucune tâche n'est démarrée pendant ce temps. La reconstruction des seuls index de journaux ne fait refuser aucune modification.

Requête
-------

::

    PUT /api/admin/maintenance/rebuild

.. code-block:: json

    {
      "rebuild_config_index": true,
      "rebuild_user_index": false,
      "rebuild_log_index": false,
      "load_bulk_data": false
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 40

   * - Champ
     - Type
     - Valeur par défaut
     - Description
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - Reconstruire les index de configuration (``fess_config``)
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - Reconstruire les index des utilisateurs (``fess_user``)
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - Reconstruire les index des journaux (``fess_log``)
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - Charger les données par défaut pendant la reconstruction. Les données existantes ne sont pas écrasées

Mettez à ``true`` au moins l'un des champs ``rebuild_config_index``, ``rebuild_user_index`` et ``rebuild_log_index``. Contrairement à l'écran d'administration, aucune cible n'est sélectionnée par défaut.

.. warning::

   Sauvegardez votre configuration avant d'exécuter cette opération.

   ``rebuild_config_index`` supprime et recrée également l'index qui contient les jetons d'accès (``fess_config.access_token``). Pendant ce temps, l'authentification de l'API peut échouer. Lors d'un test avec peu de données, les requêtes envoyées environ chaque seconde n'ont pas échoué. L'index qui contient l'état d'exécution (``fess_config.coordinator``) n'est pas recréé.

Télécharger les informations de diagnostic
==========================================

Renvoie le même fichier zip de diagnostic que le bouton « Télécharger les journaux » de la page de maintenance. Pour connaître les fichiers qu'il contient, consultez :doc:`../../admin/maintenance-guide`.

Requête
-------

::

    GET /api/admin/maintenance/diagnostic

Réponse
-------

La réponse est un fichier ``application/octet-stream`` nommé ``log<yyyyMMddHHmm>.zip``. Il ne contient pas les jetons d'accès de l'API Admin, et les valeurs secrètes des fichiers de configuration sont remplacées par ``XXXXXXXX``.

.. warning::

   Les fichiers journaux ne sont pas masqués. Dans ``fess_basic_config.bulk``, les éléments suivants sont remplacés par ``XXXXXXXX`` : les valeurs des en-têtes de requête, les mots de passe des authentifications Web et fichier, les valeurs des lignes ``name=value`` des paramètres et des scripts de magasin de données (les lignes d'une autre forme en entier), les scripts des tâches planifiées, un script utilisé comme remplacement d'une correspondance de chemins (après le nom du moteur), ainsi que les valeurs des paramètres de requête des URL et chemins des configurations d'exploration, des correspondances de chemins et des étiquettes. Les informations utilisateur (``user:password@``) de ces URL et chemins sont supprimées. Les jetons d'accès ne sont pas inclus. Tout le reste est écrit tel qu'il est enregistré. Vérifiez le contenu avant de transmettre le fichier zip à des tiers.

Réponses d'erreur
=================

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - Statut HTTP
     - ``status``
     - Cause
   * - 400
     - 1
     - La même opération est déjà en cours
   * - 400
     - 1
     - Une tâche est en cours d'exécution
   * - 400
     - 1
     - L'index de destination de la réindexation ne peut pas être créé
   * - 400
     - 1
     - Aucune cible de reconstruction n'est indiquée
   * - 400
     - 1
     - La valeur d'un champ n'est pas valide, par exemple une chaîne de plus de 10 caractères
   * - 401
     - 3
     - Le jeton d'accès est absent, non valide ou ne dispose pas de la permission requise
   * - 404
     - 9
     - Rechargement avec un moteur de recherche sans les plugins CodeLibs

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "L'opération est déjà en cours d'exécution sur fess-node1."
      }
    }

Une chaîne autre que ``true`` ou ``false`` dans un champ booléen n'est pas refusée ; elle est traitée comme ``false``.

Pour plus de détails sur les valeurs de ``status`` et les codes de statut HTTP, consultez :doc:`api-admin-overview`.

Exemples d'utilisation
======================

Obtenir l'état d'exécution
--------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

Démarrer la réindexation
------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

Recharger l'index des documents
-------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

Supprimer les index du robot d'exploration
------------------------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

Reconstruire les index de configuration
---------------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

Télécharger les informations de diagnostic
------------------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

Informations complémentaires
============================

- :doc:`api-admin-overview` - Vue d'ensemble de l'API Admin
- :doc:`api-admin-backup` - API de sauvegarde
- :doc:`../../admin/maintenance-guide` - Guide d'administration de la maintenance
