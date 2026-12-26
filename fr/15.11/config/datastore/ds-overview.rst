============================================
Aperçu des connecteurs de magasin de données
============================================

Aperçu
======

Les connecteurs de magasin de données de |Fess| fournissent une fonctionnalité permettant de récupérer
et d'indexer du contenu depuis des sources de données autres que les sites web ou les systèmes de fichiers.

En utilisant les connecteurs de magasin de données, vous pouvez rendre recherchables les données provenant des sources suivantes :

- Stockage cloud (Box, Dropbox, Google Drive, OneDrive)
- Outils de collaboration (Confluence, Jira, Slack, Notion, Backlog)
- Bases de données (MySQL, PostgreSQL, Oracle, etc.)
- Autres systèmes (Git, Salesforce, dumps Wikipedia, etc.)

Connecteurs disponibles
=======================

|Fess| fournit des connecteurs pour diverses sources de données.
La plupart des connecteurs sont fournis sous forme de plugins et peuvent être installés selon les besoins.

Pour savoir comment chaque connecteur traite les autorisations, l'exploration incrémentale et la suppression, consultez :doc:`ds-support-matrix`.

Stockage cloud
--------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Connecteur
     - Plugin
     - Description
   * - :doc:`ds-box`
     - fess-ds-box
     - Exploration des fichiers et dossiers Box.com
   * - :doc:`ds-dropbox`
     - fess-ds-dropbox
     - Exploration des fichiers et dossiers Dropbox
   * - :doc:`ds-gsuite`
     - fess-ds-gsuite
     - Exploration de Google Drive
   * - :doc:`ds-microsoft365`
     - fess-ds-microsoft365
     - Exploration d'OneDrive, de SharePoint, du courrier Outlook, etc.

Outils de collaboration
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Connecteur
     - Plugin
     - Description
   * - :doc:`ds-atlassian`
     - fess-ds-atlassian
     - Exploration de Confluence et Jira
   * - :doc:`ds-slack`
     - fess-ds-slack
     - Exploration des messages et fichiers Slack
   * - :doc:`ds-sharepoint`
     - fess-ds-sharepoint
     - Exploration de sites SharePoint Server sur site (on-premises)
   * - :doc:`ds-notion`
     - fess-ds-notion
     - Exploration des pages et bases de données Notion
   * - :doc:`ds-backlog`
     - fess-ds-backlog
     - Exploration des tickets, pages Wiki, documents et fichiers Backlog
   * - :doc:`ds-kintone`
     - fess-ds-kintone
     - Exploration des enregistrements kintone

Outils de développement et opérations
-------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Connecteur
     - Plugin
     - Description
   * - :doc:`ds-git`
     - fess-ds-git
     - Exploration du code source des dépôts Git
   * - :doc:`ds-github`
     - fess-ds-github
     - Exploration des issues, pull requests et fichiers texte GitHub
   * - :doc:`ds-gitlab`
     - fess-ds-gitlab
     - Exploration des issues, merge requests, fichiers et wikis GitLab
   * - :doc:`ds-redmine`
     - fess-ds-redmine
     - Exploration des demandes et pages Wiki Redmine
   * - :doc:`ds-salesforce`
     - fess-ds-salesforce
     - Exploration des objets Salesforce
   * - :doc:`ds-servicenow`
     - fess-ds-servicenow
     - Exploration des articles de connaissances ServiceNow

Bases de données et fichiers
----------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Connecteur
     - Plugin
     - Description
   * - :doc:`ds-database`
     - fess-ds-db
     - Récupération de données depuis les bases de données compatibles JDBC
   * - :doc:`ds-csv`
     - fess-ds-csv
     - Récupération de données depuis les fichiers CSV
   * - :doc:`ds-json`
     - fess-ds-json
     - Récupération de données depuis les fichiers JSON
   * - :doc:`ds-wikipedia`
     - fess-ds-wikipedia
     - Exploration des pages d'un fichier de dump Wikipedia (MediaWiki)

Installation des connecteurs
============================

Installation des plugins
------------------------

Les plugins de connecteurs de magasin de données peuvent être installés depuis l'interface d'administration.

Depuis l'interface d'administration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Connectez-vous à l'interface d'administration
2. Naviguez vers « Système » → « Plugin »
3. Cliquez sur le bouton « Installer »
4. Sélectionnez le plugin dans l'onglet « Distant » (ou téléversez un fichier JAR depuis l'onglet « Local »)
5. Cliquez sur « Installer »
6. Redémarrez |Fess|

Configuration de base des magasins de données
=============================================

La configuration des connecteurs de magasin de données s'effectue dans l'interface d'administration sous « Robot d'exploration » → « Magasin de données ».

Éléments de configuration communs
---------------------------------

Éléments de configuration communs à tous les connecteurs de magasin de données :

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Description
   * - Nom
     - Nom d'identification de la configuration
   * - Description
     - Description de la configuration
   * - Nom du gestionnaire
     - Nom du gestionnaire du connecteur à utiliser (ex. : ``CsvDataStore``)
   * - Paramètres
     - Paramètres de configuration spécifiques au connecteur (format key=value)
   * - Script
     - Script de mappage des champs d'index
   * - Boost
     - Priorité dans les résultats de recherche
   * - Autorisations
     - Autorisations d'accès aux documents récupérés par ce connecteur
   * - Hôtes virtuels
     - Hôte virtuel auquel cette configuration s'applique
   * - Ordre de tri
     - Ordre d'affichage dans la liste des configurations
   * - Activé
     - Activer ou non cette configuration

Configuration des paramètres
----------------------------

Les paramètres sont spécifiés au format ``key=value`` séparés par des retours à la ligne :

::

    api.key=xxxxxxxxxxxxx
    folder.id=0
    max.depth=3

Configuration du script
-----------------------

Le script permet de mapper les données récupérées vers les champs d'index de |Fess|.
Chaque ligne du script associe un champ d'index |Fess| (membre gauche) au champ fourni par le connecteur (membre droit).

Voici un exemple pour le connecteur CSV avec les colonnes d'en-tête ``link``, ``subject`` et ``body`` :

::

    url=link
    title=subject
    content=body

.. note::

   Les noms de champs utilisables dans le script varient selon le connecteur.
   Box/Dropbox/Google Drive/OneDrive référencent l'objet récupéré avec le préfixe ``file.*`` ; Slack utilise ``message.*`` ; Jira utilise ``issue.*``.
   En revanche, les connecteurs CSV, JSON et Base de données n'utilisent aucun préfixe ; les champs sont référencés directement :

   - CSV : noms des colonnes d'en-tête (si ``has_header_line=true``), ou ``cell1``, ``cell2``, ... (index base 1) ; ainsi que ``csvfile`` et ``csvfilename``.
   - JSON : noms des champs de l'objet JSON.
   - Base de données : noms des colonnes (alias) du résultat SELECT.

   Consultez la documentation individuelle de chaque connecteur pour plus de détails.

Configuration de l'authentification
===================================

La plupart des connecteurs de magasin de données nécessitent une authentification (OAuth 2.0, clé API, compte de service, etc.).

Les paramètres d'authentification varient selon le connecteur.
Consultez la documentation de chaque connecteur pour les détails de configuration de l'authentification.

Paramètres communs
==================

Paramètres communs à tous les connecteurs de magasin de données :

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - Paramètre
     - Défaut
     - Description
   * - ``readInterval``
     - ``0``
     - Temps d'attente entre le traitement de chaque enregistrement (en millisecondes). Utilisez ce paramètre pour réduire la charge du serveur lors du traitement de grandes quantités de données.
   * - ``script_type``
     - ``javascript``
     - Type de moteur de script utilisé pour le mappage des champs d'index. JavaScript est le
       moteur de script intégré à |Fess|, et l'écran de création d'une nouvelle configuration de
       magasin de données est prérempli avec ``script_type=javascript``. ``groovy`` reste disponible via
       le plugin ``fess-script-groovy``. Une configuration sans ``script_type`` enregistré est
       traitée comme du Groovy, si bien qu'une configuration créée avant la 15.9 continue de
       fonctionner sans changement. Voir :doc:`../scripting-overview` pour plus de détails.

Dépannage
=========

Le connecteur n'apparaît pas
----------------------------

1. Vérifiez que le plugin est correctement installé
2. Redémarrez |Fess|
3. Vérifiez les erreurs dans les journaux

Erreur d'authentification
-------------------------

1. Vérifiez que les informations d'authentification sont correctes
2. Vérifiez la date d'expiration du jeton
3. Vérifiez que les autorisations nécessaires sont accordées
4. Vérifiez que l'accès API est autorisé côté service

Impossible de récupérer les données
-----------------------------------

1. Vérifiez le format des paramètres
2. Vérifiez les droits d'accès aux dossiers/fichiers cibles
3. Vérifiez les paramètres de filtre
4. Vérifiez les messages d'erreur détaillés dans les journaux

Configuration de débogage
-------------------------

Pour diagnostiquer les problèmes, ajustez le niveau de journalisation. L'exploration des magasins de données s'exécute dans le processus du robot d'exploration ; c'est donc le fichier de configuration des journaux du robot d'exploration qu'il faut modifier :

``app/WEB-INF/env/crawler/resources/log4j2.xml`` :

::

    <Logger name="org.codelibs.fess.ds" level="DEBUG"/>

Informations de référence
=========================

- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- :doc:`../../admin/plugin-guide` - Guide de gestion des plugins
- :doc:`../../api/admin/api-admin-dataconfig` - API de configuration de magasin de données
