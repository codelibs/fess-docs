===========
Maintenance
===========

Présentation
============

La page de maintenance est utilisée pour exécuter des opérations de données système.

|image0|

Méthode d'opération
===================

.. note::

   À l'exception du téléchargement des informations de diagnostic, les opérations de cette page ne sont pas lancées tant qu'une tâche est en cours d'exécution sur une instance, et l'écran indique le nom des tâches en cours. Attendez qu'elles se terminent ou arrêtez-les, puis réessayez. Les tâches exécutées toutes les minutes, comme ``Thumbnail Generator``, comptent aussi pendant leur exécution ; si l'une d'elles est indiquée, réessayez après quelques secondes. Une tâche qui s'exécutait sur une instance arrêtée ou redémarrée est encore prise en compte pendant ``coordinator.heartbeat.ttl`` au maximum (3 minutes par défaut).

Réindexation
------------

Vous pouvez recréer un nouvel index à partir de l'index fess existant.
Exécutez cela lorsque vous souhaitez modifier le mapping de l'index, par exemple.

.. note::

   Pendant une réindexation, les tâches qui écrivent des documents échouent : les tâches de crawl (comme ``Default Crawler``), ``Content Chunk Vector Indexer``, ``Tag Updater``, ``Label Updater``, ainsi que ``Score Updater`` lorsqu'un booster de score est configuré. Relancez-les après la réindexation ou attendez leur prochaine exécution planifiée.


Paramètres de configuration
---------------------------

Remplacer les alias
:::::::::::::::::::

En l'activant, après la fin de la réindexation, vous pouvez réattribuer les alias fess.search et fess.update assignés à l'index existant au nouvel index.


Réinitialiser les dictionnaires
:::::::::::::::::::::::::::::::

En l'activant, vous pouvez initialiser la configuration du dictionnaire.

Si ``search_engine.type`` vaut ``vanilla`` ou ``aws``, cet élément n'est pas affiché.


Nombre de partitions
::::::::::::::::::::

Vous pouvez spécifier le nombre de shards OpenSearch (index.number_of_shards).


Développer automatiquement les répliques
::::::::::::::::::::::::::::::::::::::::

Vous pouvez spécifier le nombre maximum de répliques OpenSearch (index.auto_expand_replicas).


Reconstruire l'index de configuration
--------------------------------------

Vous pouvez reconstruire les index de configuration (fess_config, fess_user, fess_log) avec les mappings les plus récents.
Cette opération s'exécute en arrière-plan. Veuillez sauvegarder votre configuration avant l'exécution.

Pendant la reconstruction de fess_config ou de fess_user, les modifications des paramètres et des utilisateurs ne sont pas acceptées. Les modifications dans l'interface d'administration et par l'API d'administration sont refusées (l'API d'administration renvoie HTTP 503), sauf l'arrêt d'une tâche et les opérations de maintenance. Les modifications de mot de passe, de clés d'accès, de favoris et de tags par l'API v2 reçoivent également 503. Le changement de mot de passe demandé par l'écran de connexion est également refusé. Aucune tâche n'est démarrée pendant ce temps. La recherche, le chat et la connexion par mot de passe continuent de fonctionner ; une connexion par clé d'accès peut échouer. Refaites la modification une fois la reconstruction terminée.

Index cibles
::::::::::::

Sélectionnez les index à reconstruire. Vous pouvez choisir parmi fess_config, fess_user et fess_log.

Charger les données par défaut
::::::::::::::::::::::::::::::

En l'activant, les données par défaut seront chargées lors de la reconstruction. Les documents existants ne seront pas écrasés.

En cas d'échec de la reconstruction
:::::::::::::::::::::::::::::::::::

La reconstruction copie l'index d'origine dans un index nommé ``<nom de l'index>.backup.<horodatage>``, recrée l'index d'origine, puis y recopie les documents. Si le nombre de documents restaurés ne correspond pas, ou si l'index ne peut pas être recréé, la sauvegarde n'est pas supprimée et ``fess.log`` contient un message tel que les suivants. Suivez ces étapes lorsque le journal indique ainsi une sauvegarde (``Keeping backup:``).

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

Une reconstruction interrompue, par exemple parce que le processus est tué, peut laisser une sauvegarde sans écrire de message de ce type. Cette sauvegarde peut alors être la seule copie complète des documents. Suivez les mêmes étapes, en reprenant les noms d'index et de sauvegarde dans la liste de l'étape 1. Si l'étape 1 n'affiche aucune sauvegarde, il n'y a rien à recopier : relancez la reconstruction avec les mêmes index cibles.

.. warning::

   Ne relancez pas la reconstruction avant d'avoir terminé la récupération. L'index incomplet servirait de source à la nouvelle reconstruction : les documents manquants ne reviendraient pas, même si celle-ci réussit. Si vous l'avez déjà relancée et qu'il existe plusieurs sauvegardes d'un même index, utilisez la sauvegarde et le message du journal de la première exécution en échec.

   Bloquez l'accès externe jusqu'à la recopie des documents si le journal indique ``Failed to recreate index`` (ou si la reconstruction a été interrompue) et que ``fess_user.user`` n'apparaît pas dans la liste ou a été créé après la sauvegarde, ou si vous recréez ``fess_user.user`` à l'étape 3. Il peut être créé avec les données par défaut au démarrage de |Fess|, ou sans redémarrage par une tâche exécutée par |Fess| : l'utilisateur ``admin`` peut alors se connecter avec le mot de passe initial.

Si les informations des utilisateurs n'ont pas pu être restaurées, il se peut que vous ne puissiez pas vous connecter à l'écran d'administration. Les étapes suivantes accèdent donc directement à OpenSearch. Remplacez ``http://localhost:9200`` par votre point d'accès et, si une authentification est requise, ajoutez des options telles que ``-u`` de curl. Utilisez les noms d'index et de sauvegarde indiqués dans le journal.

Les copies de la reconstruction s'exécutent dans OpenSearch et peuvent continuer après l'arrêt de |Fess|. Avant l'étape 1, attendez qu'aucune copie ne soit en cours, c'est-à-dire que ``nodes`` soit vide dans la réponse à la requête suivante. Des nombres de documents comparés avant cela peuvent induire en erreur, et un index supprimé alors qu'une copie y écrit encore peut être recréé avec des mappings générés automatiquement.

.. code-block:: bash

    curl "http://localhost:9200/_tasks?actions=*reindex&pretty"

1. Vérifiez le nombre de documents et la date de création des index.

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. Dans la liste, comparez la date de création et le nombre de documents de l'index avec ceux de sa sauvegarde. Dans chacun des cas suivants, l'index contient déjà les documents. Ignorez les étapes 3 et 4 et passez à l'étape 5.

   - Le journal indique ``Failed to recreate index``, ou ne contient aucun message ``Keeping backup:`` pour cette sauvegarde (comme après une reconstruction interrompue), et l'index a été créé avant la sauvegarde. Il s'agit de l'index d'origine, qui n'a pas été supprimé.
   - Le journal indique ``Document count mismatch`` et l'index apparaît dans la liste. Les documents sont restaurés.
   - Le journal ne contient aucun message ``Keeping backup:`` pour cette sauvegarde, l'index a été créé après elle, il contient au moins autant de documents qu'elle et il contient vos propres données antérieures à la reconstruction, comme vos paramètres et vos utilisateurs, et pas seulement les données par défaut. Il est restauré. Les données par défaut peuvent compter autant de documents que la sauvegarde (pour ``fess_user.user``, il s'agit du seul utilisateur ``admin``) : le nombre seul ne le montre donc pas.

   Si aucun de ces cas ne s'applique, ou si vous avez un doute, passez à l'étape 3.

3. Si l'index n'apparaît pas dans la liste, redémarrez |Fess|. L'index est créé au démarrage avec les bons mappings et les données par défaut. Si l'index existe, vérifiez ses mappings.

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   Si les mappings sont vides, ou si un champ de type ``keyword`` dans la sauvegarde est de type ``text``, arrêtez |Fess|, supprimez cet index, puis redémarrez |Fess|. Sa suppression fait perdre ce qui y a été écrit depuis la reconstruction ; si vous en avez besoin, copiez-le d'abord dans un index portant un autre nom. Si les mappings sont corrects, conservez l'index même s'il lui manque des documents : l'étape 4 les ajoute.

   N'exécutez pas l'étape 4 tant que l'index n'existe pas. Les mappings seraient générés automatiquement et |Fess| ne fonctionnerait pas correctement.

4. Recopiez les documents depuis la sauvegarde, et vérifiez que ``failures`` est vide dans la réponse. Utilisez la première requête ci-dessous pour un index qui ne contient que les données par défaut, comme un index que |Fess| a recréé au démarrage : il n'est pas restauré. Utilisez la seconde pour un index qui contient vos propres données mais moins de documents que la sauvegarde, ou si vous avez un doute : des documents peuvent manquer.

   La première requête remplace les documents ayant le même ID par ceux de la sauvegarde, et les documents supprimés après la reconstruction réapparaissent. Les données par défaut absentes de la sauvegarde, par exemple un utilisateur ``admin`` que vous aviez supprimé, restent après la copie. Ajustez-les si nécessaire. Si l'index a été modifié depuis la création de la sauvegarde, enregistrez-le d'abord, par exemple en le copiant dans un index portant un autre nom, ou utilisez la seconde requête.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   La seconde requête n'ajoute que les documents manquants. Les documents déjà présents dans l'index restent tels quels, y compris les données par défaut que |Fess| charge au démarrage : l'utilisateur ``admin``, les rôles ``admin`` et ``guest`` et les tâches planifiées par défaut. Vos modifications sur ceux-ci ne figurent alors que dans la sauvegarde : comparez-les avant de la supprimer. Les documents supprimés réapparaissent dans ce cas aussi.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"conflicts":"proceed","source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user","op_type":"create"}}'

   Si vous avez recopié ``fess_config.scheduled_job``, redémarrez ensuite |Fess| sur toutes les instances. Une tâche dont l'heure planifiée arrive alors qu'elle est absente de l'index est retirée de la planification, et la recopier dans l'index ne suffit pas pour qu'elle s'exécute à nouveau selon sa planification.

5. Vérifiez le nombre de documents, la connexion et vos paramètres, puis supprimez la sauvegarde. Conservez-la si l'index contient moins de documents qu'elle et que vous ne les avez pas supprimés vous-même.

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

   Si la reconstruction a été interrompue, relancez-la après avoir traité toutes les sauvegardes de la liste, avec les mêmes index cibles (reconstruire seulement ``fess_config``, par exemple, ne débloque pas un index ``fess_user``). Un index d'utilisateurs peut continuer à refuser les écritures, de sorte que l'enregistrement d'un utilisateur, d'un rôle ou d'un groupe échoue. La reconstruction corrige ce problème. Jusqu'à ``coordinator.heartbeat.ttl`` (3 minutes par défaut) après l'arrêt de |Fess|, la demande peut être refusée parce que la reconstruction compte encore comme en cours ; réessayez alors plus tard.

Recharger l'index des documents
-------------------------------

Vous pouvez recharger l'index de documents pour appliquer la configuration de l'index.
C'est aussi ainsi que les modifications de dictionnaire sont appliquées aux recherches : les
dictionnaires enregistrés sont écrits dans leurs fichiers dans OpenSearch, puis l'index vers lequel
pointe l'alias ``fess.update`` est fermé et rouvert. Tant que l'index est fermé, il ne peut pas être
interrogé. Voir :ref:`dict-apply-changes`.

Si ``search_engine.type`` vaut ``vanilla`` ou ``aws``, cette fonction n'est pas affichée.


Index du robot d'exploration
----------------------------

Vous pouvez supprimer l'index fess_crawler (informations d'exploration).
Ne l'exécutez pas pendant l'exécution du robot d'exploration.


Diagnostics
-----------

Vous pouvez télécharger un fichier zip de diagnostic. Le zip contient les fichiers suivants dans le répertoire ``log<yyyyMMddHHmm>/``.

- Les fichiers ``*.log`` et ``*.log.gz`` du répertoire des journaux (``fess.log``, ``fess-crawler.log``, ``audit.log``, ``searchlog.log``, etc.)
- ``system.properties`` (paramètres système) et ``fess_config.properties`` (paramètres de l'application)
- ``fess_basic_config.bulk`` (contenu des index de configuration, tels que les paramètres d'exploration, d'authentification et les étiquettes ; les jetons d'accès de l'API d'administration n'y figurent pas)
- ``es_cat_*.txt`` et ``es_*.json`` (sortie des API ``_cat`` d'OpenSearch et état du cluster, des nœuds et des tâches)

Le téléversement du ``fess_basic_config.bulk`` de ce zip ne restaure rien ; pour migrer la configuration, utilisez les fichiers téléchargés depuis la page :doc:`backup-guide`.

Dans ``system.properties`` et ``fess_config.properties``, les valeurs secrètes sont remplacées par ``XXXXXXXX`` selon la même règle que l'écran Informations système. Cela concerne par exemple la clé secrète de stockage, les URL de webhook (Slack et Google Chat), les secrets client SSO, les clés d'API des LLM et d'embedding, ainsi que la clé de chiffrement de l'application (``app.cipher.key``). Les clés sont conservées : on voit donc toujours quels paramètres existent.

.. note::

   Les fichiers journaux ne sont pas masqués. Dans ``fess_basic_config.bulk``, les éléments suivants sont remplacés par ``XXXXXXXX`` : les valeurs des en-têtes de requête, les mots de passe des authentifications Web et fichier, les valeurs des lignes ``name=value`` des paramètres et des scripts de magasin de données (les lignes d'une autre forme en entier), les scripts des tâches planifiées, un script utilisé comme remplacement d'un mappage de chemin (après le nom du moteur), ainsi que les valeurs des paramètres de requête des URL et chemins des configurations d'exploration, des mappages de chemin et des étiquettes. Les informations utilisateur (``user:password@``) de ces URL et chemins sont supprimées. Les jetons d'accès ne sont pas inclus. Tout le reste est écrit tel qu'il est enregistré. Vérifiez le contenu avant d'envoyer le zip en dehors de votre organisation.

.. |image0| image:: ../../../resources/images/fr/15.11/admin/maintenance-1.png
