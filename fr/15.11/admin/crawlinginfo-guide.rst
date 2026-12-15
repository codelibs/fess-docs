==============================
Informations sur l'exploration
==============================

Présentation
============

Les résultats d'exécution de l'exploration sont enregistrés et les informations d'exploration peuvent être vérifiées dans cet écran d'administration.

Gestion
=======

Liste
=====

Chaque fois qu'une exploration est exécutée, elle est enregistrée comme informations d'exploration.
Dans la liste, vous pouvez vérifier le nom de session de l'exploration exécutée et l'heure d'exécution.
Si vous souhaitez vérifier les détails des informations d'exploration, cliquez sur les informations d'exploration cibles.

|image0|

La liste affiche l'ID de session et l'heure de création de chaque information d'exploration. Pour restreindre la liste, saisissez un ID de session dans le formulaire de recherche et cliquez sur le bouton Rechercher (le bouton Réinitialiser l'efface).
Cliquez sur le bouton Tout supprimer sous la liste pour supprimer toutes les informations d'exploration. Une boîte de dialogue de confirmation s'affiche.

Explorations en cours
=====================

Tant que des explorations sont en cours, « Explorations en cours » s'affiche au-dessus de la liste. Il comporte une ligne par configuration d'exploration (web, système de fichiers ou magasin de données), avec les éléments suivants.

- Configuration d'exploration : le nom de la configuration d'exploration.
- Documents traités : le nombre de documents que l'exploration en cours a traités jusqu'ici. Pour les explorations web et de système de fichiers, c'est le nombre de résultats d'accès ; pour les explorations de magasins de données, c'est le nombre de documents indexés pour la configuration d'exploration.
- Progression : les documents traités en pourcentage du nombre de documents de la dernière exploration terminée. Elle ne dépasse pas 99 % tant que l'exploration n'est pas terminée. S'il n'y a pas d'exploration terminée précédente (par exemple lors de la première exploration), aucun pourcentage ne peut être calculé : ``-`` s'affiche et seul le nombre est indiqué.

Remarques :

- Le bloc affiche l'état au moment de l'ouverture de la page. Rechargez la page pour voir les valeurs les plus récentes.
- Une exploration terminée n'est plus dans le bloc à la prochaine ouverture de la page. Une exploration arrêtée, ou que le robot d'exploration interrompt sans l'enregistrer (par exemple lorsque le processus est tué), disparaît dans un délai d'environ 30 secondes (par défaut) après sa dernière mise à jour ; elle peut donc rester affichée brièvement après l'arrêt. Une exploration arrêtée ou en échec laisse inchangé le nombre de documents de la dernière exploration terminée, de même qu'une exploration qui se termine sans avoir traité aucun document.
- L'état de progression est enregistré par le système dans le champ ``metadata`` de la configuration d'exploration. Il ne peut être modifié ni dans l'interface d'administration ni par l'API d'administration.
- Les mêmes informations sont disponibles via l'API d'administration (voir :doc:`../api/admin/api-admin-crawlinginfo`).

Détails
=======

En cliquant sur l'ID de session des informations d'exploration dans la liste, les détails des informations d'exploration cibles s'affichent.

|image1|

Cliquez sur le bouton Supprimer de la page de détails pour supprimer les informations d'exploration. Une boîte de dialogue de confirmation s'affiche.

Liste des éléments
------------------

ID de session
:::::::::::::

ID de session lors de l'exécution de l'exploration.

Heure de début du robot d'exploration
:::::::::::::::::::::::::::::::::::::

Heure de début de l'ensemble de l'exploration.

Heure de début de l'exploration (Web/Fichier)
:::::::::::::::::::::::::::::::::::::::::::::

Heure de début de l'exploration Web et du système de fichiers.

Heure de début de l'exploration (Magasin de données)
::::::::::::::::::::::::::::::::::::::::::::::::::::

Heure de début de l'exploration du magasin de données.

Heure de fin de l'exploration (Web/Fichier)
:::::::::::::::::::::::::::::::::::::::::::

Heure de fin de l'exploration Web et du système de fichiers.

Durée d'exécution de l'exploration (Web/Fichier)
::::::::::::::::::::::::::::::::::::::::::::::::

Durée d'exécution de l'exploration Web et du système de fichiers (en millisecondes).

Durée d'exécution de l'indexation (Web/Fichier)
::::::::::::::::::::::::::::::::::::::::::::::::

Temps nécessaire pour indexer les résultats de l'exploration Web et du système de fichiers (en millisecondes).

Taille de l'index (Web/Fichier)
:::::::::::::::::::::::::::::::

Nombre de documents indexés par l'exploration Web et par celle du système de fichiers.

Durée d'exécution de l'exploration (Magasin de données)
:::::::::::::::::::::::::::::::::::::::::::::::::::::::

Durée d'exécution de l'exploration du magasin de données (en millisecondes).

Durée d'exécution de l'indexation (Magasin de données)
:::::::::::::::::::::::::::::::::::::::::::::::::::::::

Temps nécessaire pour indexer les résultats de l'exploration du magasin de données (en millisecondes).

Taille de l'index (Magasin de données)
:::::::::::::::::::::::::::::::::::::::

Nombre de documents indexés par l'exploration du magasin de données.

Heure de fin de l'exploration (Magasin de données)
::::::::::::::::::::::::::::::::::::::::::::::::::

Heure de fin de l'exploration du magasin de données.

État du robot d'exploration
:::::::::::::::::::::::::::

Si l'exploration a réussi ou non.

Heure de fin du robot d'exploration
:::::::::::::::::::::::::::::::::::

Heure de fin de l'ensemble de l'exploration.

Durée d'exécution du robot d'exploration
::::::::::::::::::::::::::::::::::::::::

Durée d'exécution de l'ensemble de l'exploration (en millisecondes).

.. |image0| image:: ../../../resources/images/fr/15.11/admin/crawlinginfo-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/crawlinginfo-2.png
