=================
Mappage de chemin
=================

Présentation
============

Cette section explique la configuration du mappage de chemin.
Le mappage de chemin est une fonction qui utilise des expressions régulières pour transformer les URL des documents explorés par |Fess|.
Par exemple, il peut être utilisé lorsque vous souhaitez explorer des documents d'un serveur de fichiers (chemins commençant par ``file://``) et les rendre accessibles via un serveur web (``http://``) depuis les résultats de recherche.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste de configuration du mappage de chemin illustrée ci-dessous, cliquez sur [Robot d'exploration > Mappage de chemin] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration du mappage de chemin.

|image1|

Paramètres de configuration
---------------------------

Expression régulière
::::::::::::::::::::

Spécifie la chaîne de caractères à remplacer.
La méthode de description suit les expressions régulières Java.

Remplacement
::::::::::::

Spécifie la chaîne de caractères pour remplacer l'expression régulière correspondante.

Lorsque la chaîne de remplacement commence par ``(nom du moteur):``, la partie avant les
deux-points est lue comme le nom d'un moteur de script ; si elle correspond à un moteur
enregistré, le reste de la chaîne est évalué en tant que script par ce moteur. Par
exemple, ``groovy:`` sélectionne le moteur Groovy (nécessite le plugin
``fess-script-groovy``), et ``javascript:`` (alias ``js:``, ``sai:``) sélectionne le
moteur JavaScript. Si la partie avant les deux-points ne correspond à aucun moteur
enregistré — ``https://`` dans une chaîne de remplacement ordinaire, par exemple —,
la chaîne entière n'est pas traitée comme un script et est utilisée telle quelle comme
simple chaîne de remplacement d'expression régulière. Lorsque la chaîne est évaluée en
tant que script, ``url`` représente la chaîne URL à transformer et ``matcher``
représente le ``java.util.regex.Matcher`` de l'expression régulière.

::

    javascript:url.replace(/http:\/\//g, "https://")

Type de processus
::::::::::::::::::

Spécifie le moment du remplacement. Sélectionnez le type approprié selon votre objectif.

Exploration
  Remplace l'URL après l'obtention du document lors de l'exploration et avant l'indexation.
  L'URL convertie est enregistrée dans l'index.
  Utilisez ceci lorsque vous souhaitez convertir les chemins du serveur de fichiers en URL de serveur web et les enregistrer dans l'index.

Affichage
  Remplace l'URL avant l'affichage des résultats de recherche et lors du clic sur les liens des résultats de recherche.
  Les URL stockées dans l'index ne sont pas modifiées.
  Utilisez ceci lorsque vous souhaitez conserver l'URL originale dans l'index mais la convertir en une URL différente uniquement lors de l'affichage des résultats de recherche.

Exploration/Affichage
  Remplace l'URL lors de l'exploration et de l'affichage.
  Utilisez ceci lorsque vous souhaitez appliquer la même conversion aux deux moments.

Conversion d'URL extraite
  Remplace les URL de liens lors de l'extraction de liens à partir de documents HTML.
  Efficace uniquement avec le robot d'exploration web (non efficace avec le robot d'exploration de fichiers).
  Les URL enregistrées dans l'index ne sont pas modifiées.
  Utilisez ceci lorsque vous souhaitez convertir les URL de liens extraites du HTML et les ajouter à la file d'attente d'exploration.

Ordre de tri
::::::::::::

Vous pouvez spécifier l'ordre de traitement du mappage de chemin.
Le traitement s'effectue dans l'ordre croissant.

Agent utilisateur
:::::::::::::::::

Spécifiez ceci lorsque vous souhaitez appliquer le mappage de chemin uniquement à des agents utilisateurs spécifiques.
La correspondance est effectuée à l'aide d'expressions régulières.
Si non défini, il s'applique à toutes les requêtes.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation.
Appuyer sur le bouton Supprimer supprimera la configuration.

Exemples
========

Accéder au serveur de fichiers via le serveur web
-------------------------------------------------

Ceci est un exemple de configuration pour explorer des documents d'un serveur de fichiers et les rendre accessibles via un serveur web depuis les résultats de recherche.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur
   * - Expression régulière
     - ``file:/srv/documents/``
   * - Remplacement
     - ``http://fileserver.example.com/documents/``
   * - Type de processus
     - Exploration

Avec cette configuration, les URL sont enregistrées dans l'index comme ``http://fileserver.example.com/documents/...``.

Convertir l'URL uniquement à l'affichage
----------------------------------------

Ceci est un exemple de configuration pour conserver le chemin de fichier original dans l'index et convertir en URL de serveur web uniquement lors de l'affichage des résultats de recherche.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur
   * - Expression régulière
     - ``file:/srv/documents/``
   * - Remplacement
     - ``http://fileserver.example.com/documents/``
   * - Type de processus
     - Affichage

Avec cette configuration, les URL sont enregistrées dans l'index comme ``file:/srv/documents/...`` et converties en ``http://...`` lors du clic sur les résultats de recherche.

.. note::

   Si une conversion « Affichage » remplace le schéma d'une URL par un schéma qui vous est propre, ajoutez ce schéma à ``search.result.link.schemes`` dans ``fess_config.properties``. Un résultat de recherche dont le schéma ne figure pas dans la liste ne devient pas un lien, et ``/go/`` répond ``404`` (voir :doc:`../config/search-advanced`).

Conversion de liens lors de la migration de serveur
---------------------------------------------------

Ceci est un exemple de configuration pour convertir les liens dans le HTML d'un ancien serveur vers un nouveau serveur lors de l'exploration d'un site web.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur
   * - Expression régulière
     - ``http://old-server\.example\.com/``
   * - Remplacement
     - ``http://new-server.example.com/``
   * - Type de processus
     - Conversion d'URL extraite

Avec cette configuration, les liens extraits du HTML sont convertis et ajoutés à la file d'attente d'exploration.

Notes
=====

À propos de la conversion d'URL extraite
----------------------------------------

La conversion d'URL extraite est efficace uniquement avec le robot d'exploration web.
Elle n'est pas appliquée lors de l'exploration des systèmes de fichiers.
De plus, les URL enregistrées dans l'index ne sont pas modifiées ; seules les URL ajoutées à la file d'attente d'exploration sont converties.

À propos des expressions régulières
-----------------------------------

Les expressions régulières sont écrites au format d'expressions régulières Java.

* Les références arrière (``$1``, ``$2``, etc.) peuvent être utilisées
* Les caractères spéciaux doivent être échappés (par exemple, ``.`` → ``\.``)

À propos de l'ordre de tri
--------------------------

Les mappages de chemin sont appliqués séquentiellement dans l'ordre de tri configuré (croissant).
Lorsque plusieurs mappages de chemin correspondent, ils sont appliqués en commençant par la première correspondance.

.. |image0| image:: ../../../resources/images/fr/15.11/admin/pathmap-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/pathmap-2.png
