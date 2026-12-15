=======================
Planificateur de tâches
=======================

Présentation
============

Cette section explique les paramètres de configuration du planificateur de tâches.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste de configuration du planificateur de tâches illustrée ci-dessous, cliquez sur [Système > Planificateur] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour ouvrir sa page de détails, puis cliquez sur le bouton Modifier pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration du planificateur.

|image1|

Paramètres de configuration
---------------------------

Nom
::::

Nom affiché dans la liste.

Cible
:::::

La cible peut être utilisée comme identifiant pour déterminer si la tâche doit être exécutée lors de l'exécution directe de commandes par lots, etc.
Si vous n'exécutez pas d'exploration par commande, spécifiez « all ».

Planification
:::::::::::::

Configure la planification.
La tâche décrite dans le script sera exécutée selon la planification configurée ici.

Le format de description est le format CRON et s'écrit sous la forme « minute heure jour mois jour_de_la_semaine ».
Par exemple, « 0 12 \* \* 3 » exécutera la tâche tous les mercredis à 12:00.

Méthode d'exécution
:::::::::::::::::::

Spécifie l'environnement d'exécution du script. Vous pouvez choisir ``javascript``
(valeur par défaut pour les nouvelles tâches, déterminée par la propriété
``job.default.script``) ou ``groovy`` (nécessite le plugin ``fess-script-groovy``).

Avant la 15.9, la tâche s'exécutait toujours dans le langage de script par défaut du
produit, quelle que soit la valeur enregistrée ici. À partir de la 15.9, cette valeur
est réellement utilisée, ce qui permet à chaque tâche de s'exécuter dans un langage de
script différent.

Script
::::::

Décrit le contenu d'exécution de la tâche dans le langage spécifié dans la méthode d'exécution.

Par exemple, si vous souhaitez exécuter uniquement trois configurations d'exploration comme tâche d'exploration, décrivez comme suit (en supposant que les ID des configurations d'exploration Web sont 1 et 2 et que l'ID de la configuration d'exploration du système de fichiers est 1).

::

    return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

.. note::

   L'exemple ci-dessus est écrit pour le moteur JavaScript ; un littéral de tableau JavaScript est
   converti automatiquement en ``String[]`` Java. La forme Groovy
   (``webConfigIds(["1", "2"] as String[])``) nécessite le plugin ``fess-script-groovy``.

Journalisation
::::::::::::::

Si cette option est activée, l'exécution est enregistrée dans le journal des tâches.

Tâche du robot d'exploration
:::::::::::::::::::::::::::::

Si cette option est activée, la tâche est traitée comme une tâche d'exploration.
En configurant job.max.crawler.processes dans fess_config.properties, vous pouvez empêcher le démarrage excessif du robot d'exploration.
Par défaut, il n'y a aucune limite au nombre de démarrages du robot d'exploration.

Statut
::::::

Spécifie l'état actif/inactif de la tâche.
Si désactivé, la tâche ne sera pas exécutée.

Ordre de tri
::::::::::::

Spécifie l'ordre d'affichage dans la liste des tâches.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation.
Cliquez sur le bouton Supprimer dans la boîte de dialogue pour supprimer la configuration.

Méthode d'exploration manuelle
==============================

Cliquez sur « Default Crawler » dans « Planificateur », puis cliquez sur le bouton « Démarrer maintenant ».
Pour arrêter le robot d'exploration, cliquez sur « Default Crawler », puis cliquez sur le bouton « Arrêter ».

.. |image0| image:: ../../../resources/images/fr/15.11/admin/scheduler-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/scheduler-2.png
