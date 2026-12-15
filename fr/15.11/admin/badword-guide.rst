==============
Mots interdits
==============

Présentation
============

Cette section explique la configuration des mots interdits dans les suggestions.
Les suggestions sont affichées en fonction des termes de recherche, mais vous pouvez configurer ces mots pour qu'ils ne soient pas affichés dans les suggestions.


Gestion
=======

Affichage
---------

Pour ouvrir la page de liste de configuration des mots interdits dans les suggestions illustrée ci-dessous, cliquez sur [Suggérer > Mot incorrect] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour la modifier.

Création de configuration
-------------------------

Pour ouvrir la page de création de mots interdits dans les suggestions, cliquez sur le bouton Créer nouveau.

|image1|

Paramètres de configuration
---------------------------

Candidat de suggestion
::::::::::::::::::::::

Enregistre les mots NG.
Les mots enregistrés ici ne seront plus affichés dans les suggestions.

.. note::
   Un mot interdit enregistré n'est pas appliqué immédiatement aux suggestions. Il est retiré des candidats de suggestion existants lorsque la tâche « Suggest Indexer », qui reconstruit l'index de suggestions, s'exécute (par défaut tous les jours à 12:00). Pour l'appliquer tout de suite, cliquez sur « Suggest Indexer » dans [Système > Planificateur], puis sur le bouton « Démarrer maintenant ». Il en va de même pour les mots enregistrés par téléversement d'un fichier CSV.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation.
Appuyer sur le bouton Supprimer supprimera la configuration.

Téléchargement
==============

Télécharge les mots enregistrés au format CSV.
Cliquez sur Télécharger en haut à droite de la page pour ouvrir la page de téléchargement, puis cliquez sur le bouton Télécharger.

|image2|

Contenu du CSV
--------------

La première ligne est l'en-tête.
Les mots interdits sont listés à partir de la deuxième ligne.

::

    "BadWord"
    "exemple"

Téléversement
=============

Enregistre les mots au format CSV.
Cliquez sur Téléverser en haut à droite de la page pour ouvrir la page de téléversement, sélectionnez le fichier CSV dans Fichier de mots incorrects, puis cliquez sur le bouton Téléverser.

|image3|

Contenu du CSV
--------------

La première ligne est l'en-tête.
Décrivez les mots interdits à partir de la deuxième ligne.

::

    "BadWord"
    "exemple"

Le fichier est lu comme un CSV conforme à la RFC 4180, au même format qu'un fichier téléchargé. Entourez de guillemets doubles une valeur qui contient une virgule (``,``) ou un guillemet double (``"``), et doublez un guillemet double à l'intérieur d'une valeur (``"a""b"`` donne ``a"b``). Par exemple, ``"search,engine"`` est enregistré comme un seul mot interdit contenant une virgule.

.. |image0| image:: ../../../resources/images/fr/15.11/admin/badword-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/badword-2.png
.. |image2| image:: ../../../resources/images/fr/15.11/admin/badword-3.png
.. |image3| image:: ../../../resources/images/fr/15.11/admin/badword-4.png
