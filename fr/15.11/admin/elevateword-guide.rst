=============
Élever un mot
=============

Présentation
============

Cette section explique la configuration des candidats de mots à élever pour les suggestions. Les suggestions sont affichées en fonction des termes de recherche, et vous pouvez ajouter ces mots.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste pour configurer les mots à élever illustrée ci-dessous, cliquez sur [Suggérer > Élever un mot] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration des mots à élever.

|image1|

Paramètres de configuration
---------------------------

Mot
::::

Spécifie le mot à afficher comme candidat de suggestion.

Lecture
:::::::

Spécifie la lecture phonétique du mot candidat de suggestion.

Permission
::::::::::

Configure les informations de rôle pour le mot.
La suggestion n'est affichée que pour les utilisateurs ayant le rôle configuré.
La spécification par utilisateur est {user}nom_utilisateur, par rôle {role}nom_rôle, par groupe {group}nom_groupe.

.. note::
   Les permissions d'un mot à élever ne peuvent pas comporter d'entrée ``(deny)``, car la suggestion propose le mot à tout utilisateur qui possède l'un de ses rôles et ne peut pas le masquer à un utilisateur donné. Les permissions comportant une entrée ``(deny)`` sont refusées à l'écran et par l'API d'administration ; lors d'un téléversement CSV, la ligne est ignorée avec un avertissement dans ``fess.log``, et les autres lignes sont enregistrées.

Étiquette
:::::::::

Configure l'étiquette pour le mot.
Si une étiquette autre que celle configurée est sélectionnée, elle ne sera pas affichée dans les suggestions.

Valeur de boost
:::::::::::::::

Configure la valeur de boost pour le mot.

.. note::
   Les mots que vous enregistrez, modifiez ou supprimez (y compris par téléversement d'un fichier CSV) ne sont pas appliqués immédiatement aux suggestions. Ils sont pris en compte lorsque la tâche « Suggest Indexer », qui reconstruit l'index de suggestions, s'exécute (par défaut tous les jours à 12:00). Pour les appliquer tout de suite, cliquez sur « Suggest Indexer » dans [Système > Planificateur], puis sur le bouton « Démarrer maintenant ».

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
Les mots à élever sont listés à partir de la deuxième ligne.

::

    "SuggestWord","Reading","Permissions","Labels","Boost"
    "fess","ふぇす","{role}role1","label1","100"

Téléversement
=============

Enregistre les mots au format CSV.
Cliquez sur Téléverser en haut à droite de la page pour ouvrir la page de téléversement, sélectionnez le fichier CSV dans Fichier de mots à élever, puis cliquez sur le bouton Téléverser.

|image3|

Contenu du CSV
--------------

La première ligne est l'en-tête.
Décrivez les mots à élever à partir de la deuxième ligne.

::

    "SuggestWord","Reading","Permissions","Labels","Boost"
    "fess","ふぇす","{role}role1","label1","100"

.. note::
   Dans la colonne Permissions, indiquez chaque valeur avec ``{role}``, ``{user}`` ou ``{group}``, par exemple ``{role}role1`` (séparez plusieurs valeurs par des virgules). Une valeur sans préfixe, comme ``role1``, n'est pas traitée comme un rôle et le mot n'est pas suggéré aux utilisateurs qui ont ce rôle. Les lignes contenant ``(deny)`` ne sont pas enregistrées (voir « Permission » ci-dessus).


.. |image0| image:: ../../../resources/images/fr/15.11/admin/elevateword-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/elevateword-2.png
.. |image2| image:: ../../../resources/images/fr/15.11/admin/elevateword-3.png
.. |image3| image:: ../../../resources/images/fr/15.11/admin/elevateword-4.png
