=================================
Exploration de magasin de données
=================================

Présentation
============

L'exploration de magasin de données permet d'enregistrer dans l'index de |Fess| diverses sources de données autres que les sites Web ou les fichiers, telles que les bases de données relationnelles (MySQL, PostgreSQL, Oracle, etc.) et les fichiers CSV, pour la recherche en texte intégral. Les sources de données prises en charge peuvent être étendues à l'aide de plugins connecteurs de magasin de données.

Dans |Fess|, vous pouvez cibler des sources de données telles que des bases de données ou des fichiers CSV pour l'exploration.
Cette section explique la configuration du magasin de données nécessaire à cet effet.

.. note::

   ``DatabaseDataStore`` est fourni par le plugin connecteur de base de données (``fess-ds-db``), et ``CsvDataStore`` / ``CsvListDataStore`` par le plugin connecteur CSV (``fess-ds-csv``). Pour la liste des connecteurs disponibles, consultez :doc:`../config/datastore/ds-overview`.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste pour configurer le magasin de données illustrée ci-dessous, cliquez sur [Robot d'exploration > Magasin de données] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration du magasin de données.

|image1|

Paramètres de configuration
---------------------------

Nom
::::

Spécifie le nom de la configuration d'exploration.

Nom du gestionnaire
:::::::::::::::::::

Nom du gestionnaire qui traite le magasin de données.

* DatabaseDataStore : Explorer une base de données
* CsvDataStore : Explorer des fichiers CSV/TSV cibles
* CsvListDataStore : Explorer un fichier CSV décrivant les chemins de fichiers cibles d'indexation

La liste déroulante du nom du gestionnaire n'affiche que les gestionnaires fournis par les plugins connecteurs de magasin de données installés (``fess-ds-*``).
Si aucun plugin n'est installé, aucun gestionnaire ne peut être sélectionné.
Pour les autres gestionnaires, consultez les pages des connecteurs listées dans :doc:`../config/datastore/ds-overview`.
Notez que ``EsDataStore`` (le plugin ``fess-ds-elasticsearch``), décrit dans la documentation des versions précédentes, n'est plus publié depuis la version 15.6.0 et n'est pas disponible dans la version 15.11.

Paramètres
::::::::::

Spécifie les paramètres relatifs au magasin de données.

Le paramètre ``script_type`` sélectionne le moteur de script utilisé pour évaluer
le champ Script ci-dessous. Les nouvelles configurations sont préremplies avec
``script_type=javascript``. Si ``script_type`` n'est pas spécifié, le script est évalué en tant que Groovy.

Script
::::::

Spécifie dans quel champ définir les valeurs obtenues du magasin de données.
Les expressions sont écrites dans la syntaxe du moteur de script sélectionné par
``script_type`` ci-dessus (JavaScript par défaut).

.. warning::

   Avec JavaScript, écrivez chaque ligne comme une expression pure sans point-virgule final. Une
   ligne qui ne peut être analysée qu'en tant que bloc d'instructions — tout ce qui se termine
   par un point-virgule, ou une déclaration ``let`` / ``const`` — est évaluée à ``null`` sauf si
   elle contient un ``return`` explicite, et un mapping évalué à ``null`` ne définit tout
   simplement pas ce champ. Il n'y a ni erreur ni ligne de journal ; le seul symptôme est un
   champ qui se vide silencieusement. Voir :ref:`javascript-statement-null`
   (dans :doc:`../config/scripting-javascript`).

Boost
:::::

Spécifie la valeur de boost des documents lors de l'exploration avec cette configuration.

Autorisations
:::::::::::::

Spécifie la permission pour cette configuration.
Pour la méthode de spécification de permission, par exemple, pour afficher les résultats de recherche aux utilisateurs appartenant au groupe developer, spécifiez {group}developer.
La spécification par utilisateur est {user}nom_utilisateur, par rôle {role}nom_rôle, par groupe {group}nom_groupe.
Faites précéder une entrée de ``(deny)``, par exemple ``(deny){role}nom_rôle``, pour refuser l'accès. Depuis la version 15.10, les entrées suivantes sont rejetées avec une erreur lors de l'enregistrement : une espace (y compris une espace pleine chasse ou une espace insécable) juste après ``(allow)`` / ``(deny)``, ou en début de ligne avant ``{user}``, ``{group}`` ou ``{role}`` ; ``(deny)``, ``{role}`` et similaires saisis en caractères pleine chasse ; et un caractère invisible (par exemple une espace de largeur nulle ou une marque d'ordre des octets) au début d'une entrée ou juste après ``(allow)`` / ``(deny)``. Si une valeur enregistrée par une version antérieure a l'une de ces formes, saisissez-la de nouveau. Voir :doc:`../config/security-role` pour plus de détails.

Hôtes virtuels
::::::::::::::

Spécifie les noms d'hôte des hôtes virtuels, un par ligne.
Pour plus de détails, consultez :doc:`Configuration de l'hôte virtuel dans le guide de configuration <../config/security-virtual-host>`.

Statut
::::::

Spécifie si cette configuration d'exploration doit être utilisée.

Description
:::::::::::

Vous pouvez saisir une description.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation.
Appuyer sur le bouton Supprimer supprimera la configuration.

.. note::

   La suppression d'une configuration ne supprime pas les documents qu'elle a déjà enregistrés dans l'index. Ils restent consultables jusqu'à leur expiration. Un document expire après le nombre de jours indiqué par « Supprimer les anciens documents » dans :doc:`general-guide` (``day.for.cleanup``, ``3`` par défaut), compté à partir du début de la dernière exploration qui l'a enregistré ou mis à jour ; la tâche Doc Purger le supprime alors de l'index. Avec ``-1``, les documents enregistrés sans expiration ne sont jamais supprimés de cette façon.

   Pour supprimer les documents immédiatement, supprimez-les vous-même de l'index. Dans l'écran Recherche (:doc:`searchlist-guide`), recherchez les documents de la configuration (par exemple avec ``url:`` ou ``host:``), vérifiez les résultats, puis cliquez sur le bouton « Tout supprimer par cette requête ». Vous pouvez faire de même avec ``DELETE /api/admin/searchlist/query`` (voir :doc:`../api/admin/api-admin-searchlist`).

Exemples
========

DatabaseDataStore
-----------------

Explication de l'exploration de base de données.

À titre d'exemple, supposons qu'il y ait une table comme suit dans une base de données appelée testdb dans MySQL, et qu'elle puisse être connectée avec le nom d'utilisateur hoge et le mot de passe fuga.

::

    CREATE TABLE doc (
        id BIGINT NOT NULL AUTO_INCREMENT,
        title VARCHAR(100) NOT NULL,
        content VARCHAR(255) NOT NULL,
        latitude VARCHAR(20),
        longitude VARCHAR(20),
        versionNo INTEGER NOT NULL,
        PRIMARY KEY (id)
    );

Ici, les données suivantes sont insérées.

::

    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titre 1', 'Ceci est le contenu 1.', '37.77493', ' -122.419416', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titre 2', 'Ceci est le contenu 2.', '34.701909', '135.494977', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titre 3', 'Ceci est le contenu 3.', '-33.868901', '151.207091', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titre 4', 'Ceci est le contenu 4.', '51.500152', '-0.113736', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titre 5', 'Ceci est le contenu 5.', '35.681137', '139.766084', 1);

Paramètres
::::::::::

Un exemple de configuration des paramètres est le suivant.

::

    driver=com.mysql.cj.jdbc.Driver
    url=jdbc:mysql://localhost:3306/testdb?useUnicode=true&characterEncoding=UTF-8
    username=hoge
    password=fuga
    sql=select * from doc

Les paramètres sont au format « clé=valeur ». La description des clés est la suivante.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - driver
     - Nom de la classe du pilote
   * - url
     - URL
   * - username
     - Nom d'utilisateur pour se connecter à la DB
   * - password
     - Mot de passe pour se connecter à la DB
   * - sql
     - Instruction SQL pour obtenir les cibles d'exploration

Tableau : Exemple de paramètres de configuration pour DB


Script
::::::

Un exemple de configuration du script est le suivant.

::

    url="http://SERVERNAME/" + id
    host="SERVERNAME"
    site="SERVERNAME"
    title=title
    content=content
    cache=content
    digest=content
    anchor=
    content_length=content.length()
    last_modified=new java.util.Date()
    location=latitude + "," + longitude
    latitude=latitude
    longitude=longitude

Les paramètres sont au format « clé=valeur ». La description des clés est la suivante.

Le côté valeur est écrit dans la syntaxe du moteur de script sélectionné par ``script_type``.
Les chaînes doivent être fermées par des guillemets doubles. En accédant par le nom de colonne de la base de données, vous obtenez cette valeur.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - url
     - URL (configurez une URL accessible aux données selon votre environnement)
   * - host
     - Nom d'hôte
   * - site
     - Chemin du site
   * - title
     - Titre
   * - content
     - Contenu du document (chaîne cible d'indexation)
   * - cache
     - Cache du document (non cible d'indexation)
   * - digest
     - Partie digest affichée dans les résultats de recherche
   * - anchor
     - Liens contenus dans le document (généralement pas besoin de spécifier)
   * - content_length
     - Longueur du document
   * - last_modified
     - Date de dernière modification du document

Tableau : Contenu de la configuration du script


Pilote
::::::

Un pilote est nécessaire pour se connecter à la base de données. Placez le fichier jar dans app/WEB-INF/lib.

CsvDataStore
------------

Explication de l'exploration ciblant les fichiers CSV.

Par exemple, créez le fichier test.csv dans le répertoire /home/taro/csv avec le contenu suivant.
L'encodage du fichier est UTF-8.

::

    1,Titre 1,Ceci est le test 1.
    2,Titre 2,Ceci est le test 2.
    3,Titre 3,Ceci est le test 3.
    4,Titre 4,Ceci est le test 4.
    5,Titre 5,Ceci est le test 5.
    6,Titre 6,Ceci est le test 6.
    7,Titre 7,Ceci est le test 7.
    8,Titre 8,Ceci est le test 8.
    9,Titre 9,Ceci est le test 9.


Paramètres
::::::::::

Un exemple de configuration des paramètres est le suivant.

::

    directories=/home/taro/csv
    fileEncoding=UTF-8

Les paramètres sont au format « clé=valeur ». La description des clés est la suivante.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - Répertoire contenant les fichiers CSV (.csv ou .tsv)
   * - files
     - Fichier CSV (en cas de spécification directe)
   * - fileEncoding
     - Encodage du fichier CSV
   * - separatorCharacter
     - Caractère de séparation


Tableau : Exemple de paramètres de configuration pour fichiers CSV


Script
::::::

Un exemple de configuration du script est le suivant.

::

    url="http://SERVERNAME/" + cell1
    host="SERVERNAME"
    site="SERVERNAME"
    title=cell2
    content=cell3
    cache=cell3
    digest=cell3
    anchor=
    content_length=cell3.length()
    last_modified=new java.util.Date()

Les paramètres sont au format « clé=valeur ».
Les clés sont les mêmes que pour l'exploration de base de données.
Les données dans le fichier CSV sont conservées dans cell[nombre] (le nombre commence à 1).
Si aucune donnée n'existe dans la cellule du fichier CSV, elle peut être null.

CsvListDataStore
----------------

Utilisé pour explorer un grand nombre de fichiers.
En plaçant un fichier CSV contenant les chemins des fichiers mis à jour et en n'explorant que les chemins spécifiés, vous pouvez réduire le temps d'exécution de l'exploration.

Le format pour décrire les chemins est le suivant.

::

    [action]<caractère de séparation>[chemin]

Pour l'action, spécifiez l'un des suivants :

* create : Le fichier a été créé
* modify : Le fichier a été mis à jour
* delete : Le fichier a été supprimé

Par exemple, créez le fichier test.csv dans le répertoire /home/taro/csv avec le contenu suivant.
L'encodage du fichier est UTF-8.

Les chemins sont décrits dans la même notation que lors de la spécification du chemin cible d'exploration dans l'exploration de fichiers.
Spécifiez comme suit : « ``file:/[chemin]`` » ou « ``smb://[chemin]`` ».

::

    modify,smb://servername/data/testfile1.txt
    modify,smb://servername/data/testfile2.txt
    modify,smb://servername/data/testfile3.txt
    modify,smb://servername/data/testfile4.txt
    modify,smb://servername/data/testfile5.txt
    modify,smb://servername/data/testfile6.txt
    modify,smb://servername/data/testfile7.txt
    modify,smb://servername/data/testfile8.txt
    modify,smb://servername/data/testfile9.txt
    modify,smb://servername/data/testfile10.txt


Paramètres
::::::::::

Un exemple de configuration des paramètres est le suivant.

::

    directories=/home/taro/csv
    fileEncoding=UTF-8

Les paramètres sont au format « clé=valeur ». La description des clés est la suivante.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - Répertoire contenant les fichiers CSV (.csv ou .tsv)
   * - fileEncoding
     - Encodage du fichier CSV
   * - separatorCharacter
     - Caractère de séparation


Tableau : Exemple de paramètres de configuration pour fichiers CSV


Script
::::::

Un exemple de configuration du script est le suivant.

::

    event_type=cell1
    url=cell2

Les paramètres sont au format « clé=valeur ».
Les clés sont les mêmes que pour l'exploration de base de données.

Si une authentification est requise à la destination de l'exploration, vous devez également configurer ce qui suit.

::

    crawler.file.auth=example
    crawler.file.auth.example.scheme=SAMBA
    crawler.file.auth.example.username=username
    crawler.file.auth.example.password=password

Pages associées
===============

- :doc:`../config/datastore/index`
- :doc:`../config/datastore/ds-database`
- :doc:`../config/datastore/ds-overview`
- :doc:`../config/crawler-basic`

.. |image0| image:: ../../../resources/images/fr/15.11/admin/dataconfig-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/dataconfig-2.png
