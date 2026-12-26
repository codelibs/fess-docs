===================================================
Ce que |Fess| peut explorer : liste des connecteurs
===================================================

Introduction
============

Cette page répertorie les sources que |Fess|, un serveur de recherche d'entreprise open source sous licence Apache License 2.0, peut rendre consultables.
Pour chaque source, elle indique ce qui est importé et si les autorisations de la source sont reprises.
Le contenu correspond à |Fess| 15.10, et les plugins cités ici sont publiés en version 15.10.0.

|Fess| collecte les contenus de deux manières.

- **Exploration** : |Fess| suit les liens des sites web et parcourt les répertoires des serveurs de fichiers et du stockage objet
- **Plugins de magasin de données** (``fess-ds-*``) : un plugin lit des enregistrements ou des fichiers d'un service via son API, une base de données ou un fichier

Vérifiez les autorisations avant d'explorer
===========================================

Une nouvelle configuration d'exploration, qu'elle concerne le web, un système de fichiers ou un magasin de données, contient ``{role}guest`` dans **Autorisations**.
Les utilisateurs non connectés ont ce rôle ; en l'état, ils peuvent donc trouver tous les documents enregistrés par la configuration, **y compris les documents dont l'accès est restreint dans la source**.

Pour limiter qui voit quoi, faites l'une des choses suivantes avant la première exploration.

- Supprimez ``{role}guest`` de **Autorisations**, puis saisissez les groupes ou les rôles qui doivent voir les documents, ou laissez les autorisations de la source les fournir
- Activez **Connexion requise** dans **Système** → **Général**, afin que personne ne puisse effectuer de recherche sans se connecter. Les utilisateurs connectés n'ont pas le rôle ``guest`` sauf s'il leur est attribué ; ils ne voient donc que les documents dont ils possèdent les autres rôles. Un document dont le seul rôle est ``guest`` leur est alors masqué

Importer les autorisations d'une source ne représente que la moitié du travail : les utilisateurs qui effectuent des recherches doivent avoir les mêmes noms d'utilisateur ou de groupe dans |Fess|, via LDAP, Active Directory ou l'authentification unique.
Les autorisations sont écrites dans l'index au moment où un document est exploré ; une modification dans la source ne prend donc effet dans la recherche qu'après une nouvelle exploration du document.
Le rôle ``guest`` est également attribué à l'utilisateur intégré ``admin`` ; effectuez donc vos tests avec d'autres utilisateurs.

Sites web, systèmes de fichiers et stockage objet
=================================================

Ces sources sont explorées depuis **Robot d'exploration** → **Web** ou **Robot d'exploration** → **Système de fichiers**.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Source
     - Ce qui est importé
     - Autorisations de la source
   * - `Sites web (HTTP, HTTPS) <https://fess.codelibs.org/fr/stable/admin/webconfig-guide.html>`__
     - Les pages et les fichiers atteints en suivant les liens
     - Non. Seules les **Autorisations** de la configuration d'exploration s'appliquent
   * - `Partages de fichiers Windows et NAS (SMB) <https://fess.codelibs.org/fr/stable/admin/fileconfig-guide.html>`__
     - Les fichiers situés sous des chemins ``smb://`` et ``smb1://``
     - Oui, par défaut : la liste de contrôle d'accès (ACL) de chaque fichier. Les autorisations de partage ne sont pas lues
   * - `Répertoires locaux et montés <https://fess.codelibs.org/fr/stable/admin/fileconfig-guide.html>`__
     - Les fichiers situés sous des chemins ``file:`` sur le serveur |Fess|
     - Oui, par défaut : l'ACL sous Windows. Sous Linux, uniquement le propriétaire et le groupe du fichier, même lorsque le groupe n'a pas le droit de lecture ; les ACL POSIX, y compris celles d'un NAS monté, ne sont pas lues
   * - `Serveurs FTP <https://fess.codelibs.org/fr/stable/admin/fileconfig-guide.html>`__
     - Les fichiers situés sous des chemins ``ftp://``
     - Oui, par défaut : le propriétaire et le groupe renvoyés par le serveur, même lorsque le groupe n'a pas le droit de lecture
   * - `Amazon S3 et stockage compatible S3 <https://fess.codelibs.org/fr/stable/admin/fileconfig-guide.html>`__
     - Les objets situés sous des chemins ``s3://``, avec le plugin ``fess-storage-s3``
     - Non
   * - `Google Cloud Storage <https://fess.codelibs.org/fr/stable/admin/fileconfig-guide.html>`__
     - Les objets situés sous des chemins ``gcs://``, avec le plugin ``fess-storage-gcs``
     - Non

Les deux plugins de stockage sont inclus dans l'image Docker. Avec les paquets ZIP, RPM ou DEB, installez-les d'abord.
Pour les détails sur les serveurs de fichiers, consultez :doc:`file-server-search`.
Les pages qui construisent leur contenu avec JavaScript nécessitent le `plugin de robot d'exploration Playwright <https://fess.codelibs.org/fr/stable/config/crawler-advanced.html>`__.

Plugins de magasin de données
=============================

Avec les paquets ZIP, RPM ou DEB, les plugins de magasin de données s'ajoutent depuis **Système** → **Plugin** (redémarrez |Fess| ensuite).
Avec Docker, indiquez-les dans ``FESS_PLUGINS``, par exemple ``fess-ds-slack:15.10.0``, car les plugins installés depuis la console d'administration sont perdus lorsque le conteneur est recréé.
Créez ensuite une configuration dans **Robot d'exploration** → **Magasin de données**.

Dans la dernière colonne, **Oui** signifie que le plugin lit les autorisations de la source.
Sauf indication contraire, elles ne parviennent aux documents que si le script de la configuration du magasin de données les mappe vers ``role``, comme indiqué dans cette colonne.

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - Source et plugin
     - Ce qui est importé
     - Autorisations de la source
   * - `Box <https://fess.codelibs.org/fr/stable/config/datastore/ds-box.html>`__ (``fess-ds-box``)
     - Les fichiers des utilisateurs de votre entreprise
     - Oui : les collaborations sur les fichiers et les dossiers. Mappez ``role=file.roles``
   * - `Dropbox <https://fess.codelibs.org/fr/stable/config/datastore/ds-dropbox.html>`__ (``fess-ds-dropbox``)
     - Les fichiers et les documents Dropbox Paper
     - En partie, pour les comptes d'équipe : les fichiers d'un membre reçoivent ce membre. Les fichiers des dossiers d'équipe reçoivent **tous les membres de l'équipe**, car la liste des membres du dossier n'est pas lue. Le partage de fichiers individuels n'est pas lu. Mappez ``role=file.roles`` ou ``role=paper.roles``
   * - `Google Drive <https://fess.codelibs.org/fr/stable/config/datastore/ds-gsuite.html>`__ (``fess-ds-gsuite``)
     - Les fichiers de Google Drive
     - Oui : le partage Drive. Le partage par simple lien ne donne aucun accès. Dans les Drive partagés, les autorisations des dossiers ne sont pas lues ; un fichier placé dans un dossier à accès limité est donc traité comme visible par tous les membres du Drive partagé. Mappez ``role=file.roles``
   * - `OneDrive <https://fess.codelibs.org/fr/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Les fichiers de OneDrive et des autres lecteurs Microsoft 365
     - Oui : les utilisateurs et les groupes ayant accès à chaque fichier, plus le propriétaire du OneDrive d'un utilisateur. Chaque fichier du lecteur d'un groupe Microsoft 365 reçoit également le groupe entier, même lorsque l'accès au fichier est restreint à un nombre plus réduit de personnes. Mappez ``role=file.roles``
   * - `Microsoft Teams <https://fess.codelibs.org/fr/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Les messages des canaux, et les messages d'une conversation désignée par ``chat_id``
     - Oui : les membres du canal ou de la conversation. Mappez ``role=message.roles``
   * - `OneNote <https://fess.codelibs.org/fr/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Les blocs-notes des utilisateurs, des groupes et des sites
     - En partie : le propriétaire d'un bloc-notes d'utilisateur ou de groupe. Blocs-notes de site : non. Mappez ``role=notebook.roles``
   * - `SharePoint Online <https://fess.codelibs.org/fr/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Les éléments de liste et les pages. Les bibliothèques de documents sous forme d'une entrée chacune (leurs fichiers sont importés par le magasin de données OneDrive)
     - Listes et pages : non. Entrées des bibliothèques de documents : les autorisations à la racine de la bibliothèque, avec ``role=doclib.roles``
   * - `SharePoint Server <https://fess.codelibs.org/fr/stable/config/datastore/ds-sharepoint.html>`__ (``fess-ds-sharepoint``)
     - Les fichiers des bibliothèques de documents, les éléments de liste et les pièces jointes d'un serveur sur site
     - Oui, appliquées sans entrée dans le script : les utilisateurs et les groupes SharePoint
   * - `Confluence et Jira <https://fess.codelibs.org/fr/stable/config/datastore/ds-atlassian.html>`__ (``fess-ds-atlassian``)
     - Les contenus Confluence et les tickets Jira (Cloud, Server, Data Center)
     - Non
   * - `Slack <https://fess.codelibs.org/fr/stable/config/datastore/ds-slack.html>`__ (``fess-ds-slack``)
     - Les messages des canaux et, en option, les fichiers. Pas de messages directs
     - Oui, si activé : les membres des canaux privés. Définissez ``include_private=true`` et ``permission_sync=true``, et mappez ``role=message.roles``. Sans ``permission_sync``, les messages des canaux privés ne reçoivent que les **Autorisations** de la configuration
   * - `Notion <https://fess.codelibs.org/fr/stable/config/datastore/ds-notion.html>`__ (``fess-ds-notion``)
     - Les pages et les lignes de bases de données partagées avec l'intégration
     - Non : l'API Notion ne les expose pas
   * - `Backlog <https://fess.codelibs.org/fr/stable/config/datastore/ds-backlog.html>`__ (``fess-ds-backlog``)
     - Les tickets, les pages Wiki, les documents et les fichiers
     - Oui : les membres du projet. Mappez ``role=backlog.roles``
   * - `Dépôts Git <https://fess.codelibs.org/fr/stable/config/datastore/ds-git.html>`__ (``fess-ds-git``)
     - Les fichiers d'un dépôt
     - Non
   * - `Salesforce <https://fess.codelibs.org/fr/stable/config/datastore/ds-salesforce.html>`__ (``fess-ds-salesforce``)
     - Les objets standard et personnalisés
     - Non
   * - `Bases de données <https://fess.codelibs.org/fr/stable/config/datastore/ds-database.html>`__ (``fess-ds-db``)
     - Les lignes renvoyées par votre requête SQL, via JDBC
     - Pas automatiquement : votre script peut définir ``role`` à partir d'une colonne
   * - `Fichiers CSV <https://fess.codelibs.org/fr/stable/config/datastore/ds-csv.html>`__ (``fess-ds-csv``)
     - Les lignes de fichiers CSV
     - Pas automatiquement : votre script peut définir ``role`` à partir d'une colonne
   * - `Fichiers JSON <https://fess.codelibs.org/fr/stable/config/datastore/ds-json.html>`__ (``fess-ds-json``)
     - Les enregistrements de fichiers JSON et JSON Lines sur le serveur
     - Pas automatiquement : votre script peut définir ``role`` à partir d'un champ
   * - `Wikipedia <https://fess.codelibs.org/fr/stable/config/datastore/ds-wikipedia.html>`__ (``fess-ds-wikipedia``)
     - Les pages des dumps de Wikipedia et d'autres sites MediaWiki
     - Non

N'oubliez pas que les **Autorisations** de la configuration s'ajoutent généralement aux rôles issus de la source ; un ``{role}guest`` laissé à cet endroit rend donc ces documents visibles par les utilisateurs non connectés.
Google Drive, Dropbox, les bases de données, les fichiers CSV et les fichiers JSON se comportent différemment lorsque ``role`` est mappé : la valeur du script remplace le champ **Autorisations**.
Pour les bases de données, les fichiers CSV et les fichiers JSON, la valeur doit être une chaîne de rôle telle que ``1alice`` (utilisateur), ``2sales`` (groupe) ou ``Rguest``, et non un simple nom.
Chaque plugin a ses propres conditions, comme la forme des noms d'utilisateur et le traitement des liens partagés. Lisez sa page de configuration et testez avec un utilisateur qui ne doit pas voir un document.

Si votre source ne figure pas dans la liste
===========================================

Vous pouvez écrire un plugin de magasin de données (:doc:`guide-17`) ou enregistrer des documents via l'API (:doc:`guide-11`).

Pour aller plus loin
====================

- Fonctionnement des paramètres de magasin de données, des scripts, des étiquettes et de la planification : :doc:`datastore-basics`
- Restreindre les résultats par utilisateur et par groupe : :doc:`guide-05`
- Exécuter |Fess| là où il n'y a pas d'accès à Internet : :doc:`self-hosted-offline-search`
