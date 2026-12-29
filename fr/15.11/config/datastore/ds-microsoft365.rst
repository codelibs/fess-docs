==================================
Connecteur Microsoft 365
==================================

Aperçu
======

Le connecteur Microsoft 365 fournit la fonctionnalité permettant de récupérer des données
depuis les services Microsoft 365 (OneDrive, OneNote, Teams, SharePoint, courrier Outlook) et de les enregistrer dans l'index |Fess|.

Cette fonctionnalité nécessite le plugin ``fess-ds-microsoft365``.

.. note::

   Le SharePoint ciblé par ce connecteur est SharePoint Online (Microsoft 365). Pour explorer un
   déploiement SharePoint Server sur site (2013, 2016, 2019 ou Subscription Edition), utilisez
   plutôt :doc:`ds-sharepoint`.

Services pris en charge
=======================

- **OneDrive** : Drives utilisateurs, drives de groupe, documents partagés
- **OneNote** : Carnets (sites, utilisateurs, groupes)
- **Teams** : Canaux, messages, chats
- **SharePoint Document Libraries** : Métadonnées des bibliothèques de documents
- **SharePoint Lists** : Listes et éléments de liste
- **SharePoint Pages** : Pages de site, articles d'actualités
- **Courrier Outlook** (Experimental) : Corps des messages des boîtes aux lettres que vous indiquez (voir « Courrier Outlook (Experimental) » plus loin)

Prérequis
=========

1. L'installation du plugin est requise
2. L'enregistrement de l'application Azure AD est nécessaire
3. La configuration des permissions de l'API Microsoft Graph et le consentement administrateur sont requis
4. Java 21, |Fess| 15.2.0 ou supérieur

Installation du plugin
----------------------

Méthode 1 : Placement direct du fichier JAR

::

    # Télécharger depuis le dépôt CodeLibs (les versions 15.8.0 et ultérieures ne sont pas sur Maven Central)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # Placement
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # ou
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

Méthode 2 : Build depuis les sources

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

Après l'installation, redémarrez |Fess|.

Configuration
=============

Configurez depuis l'interface d'administration via « Robot d'exploration » → « Magasin de données » → « Créer nouveau ».

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Exemple de configuration
   * - Nom
     - Microsoft 365 OneDrive
   * - Nom du gestionnaire
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - Activé
     - Oui

.. warning::

   L'écran « Créer un nouveau » préremplit le champ « Autorisations » avec ``{role}guest``. Les magasins de données OneDrive, OneNote, Teams, bibliothèques de documents SharePoint, listes SharePoint et pages SharePoint ajoutent la valeur du champ « Autorisations » aux rôles de chaque document (``file.roles``, ``message.roles``, etc.). Si vous la laissez, tout le monde, y compris sans être connecté, peut trouver tous les documents, dont les fichiers des OneDrive personnels et les messages de discussion Teams. Pour que les permissions de Microsoft 365 s'appliquent, supprimez ``{role}guest`` du champ « Autorisations » et relancez l'exploration. Les listes SharePoint, les pages SharePoint et les blocs-notes OneNote de sites ne reçoivent aucune permission de Microsoft 365 : indiquez leurs lecteurs dans ``default_permissions`` ou dans « Autorisations », sinon personne ne peut les trouver. Le magasin de données pour le courrier Outlook s'arrête avec une erreur en présence d'un rôle invité (voir « Courrier Outlook (Experimental) »).

Configuration des paramètres (communs)
--------------------------------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

Liste des paramètres communs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``tenant``
     - Oui
     - ID de locataire Azure AD
   * - ``client_id``
     - Oui
     - ID client de l'enregistrement d'application
   * - ``client_secret``
     - Oui (inutile lorsque ``username`` et ``password`` sont définis)
     - Secret client de l'enregistrement d'application
   * - ``username``
     - Non
     - Nom d'utilisateur pour l'authentification déléguée. Obligatoire pour ``OneNoteDataStore`` (voir « Permissions requises par magasin de données » ci-dessous)
   * - ``password``
     - Non
     - Mot de passe pour l'authentification déléguée. Toujours à définir avec ``username``
   * - ``number_of_threads``
     - Non
     - Nombre de threads de traitement parallèle (par défaut : 1)
   * - ``ignore_error``
     - Non
     - Continuer le traitement en cas d'erreur (par défaut : false)
   * - ``max_content_length``
     - Non
     - Taille maximale du contenu récupéré (par défaut : -1, illimité)
   * - ``cache_size``
     - Non
     - Taille du cache des informations utilisateur/groupe (par défaut : 10000)
   * - ``proxy_host``
     - Non
     - Hôte du proxy HTTP
   * - ``proxy_port``
     - Non
     - Port du proxy HTTP
   * - ``proxy_username``
     - Non
     - Nom d'utilisateur pour l'authentification proxy
   * - ``proxy_password``
     - Non
     - Mot de passe pour l'authentification proxy

Enregistrement d'application Azure AD
======================================

1. Enregistrer une application dans le portail Azure
-----------------------------------------------------

Ouvrez Azure Active Directory dans https://portal.azure.com :

1. Cliquez sur « Inscriptions d'applications » → « Nouvelle inscription »
2. Entrez le nom de l'application
3. Sélectionnez les types de comptes pris en charge
4. Cliquez sur « Inscrire »

2. Création du secret client
-----------------------------

Dans « Certificats et secrets » :

1. Cliquez sur « Nouveau secret client »
2. Définissez une description et une date d'expiration
3. Copiez la valeur du secret (attention : elle ne sera plus visible après)

3. Ajout des permissions API
-----------------------------

Dans « Autorisations des API » :

1. Cliquez sur « Ajouter une autorisation »
2. Sélectionnez « Microsoft Graph »
3. Sélectionnez « Autorisations d'application » (pour OneNote, « Autorisations déléguées » ; voir OneNoteDataStore ci-dessous)
4. Ajoutez les permissions nécessaires (voir ci-dessous)
5. Cliquez sur « Accorder un consentement d'administrateur »

Permissions requises par magasin de données
===========================================

OneDriveDataStore
-----------------

Permissions requises :

- ``Files.Read.All``

Permissions conditionnelles :

- ``User.Read.All`` - si user_drive_crawler=true
- ``Group.Read.All`` - si group_drive_crawler=true
- ``Sites.Read.All`` - si shared_documents_drive_crawler=true

OneNoteDataStore
----------------

.. note::

   Microsoft a supprimé le 31 mars 2025 l'accès en application seule à l'API OneNote de Microsoft Graph : ``OneNoteDataStore`` doit donc se connecter en tant qu'utilisateur. Définissez ``username`` et ``password`` uniquement dans les paramètres de la configuration de magasin de données OneNote ; ``client_secret`` n'y est pas nécessaire. N'en définir qu'un des deux est une erreur. Dans l'inscription de l'application, activez « Autoriser les flux clients publics » et accordez les permissions ci-dessous en tant que permissions **déléguées**, avec le consentement administrateur. Le compte ne doit pas être soumis à l'authentification multifacteur ni à une stratégie d'accès conditionnel bloquant cette connexion (il s'agit du flux par mot de passe du propriétaire de la ressource, que Microsoft a déprécié). L'exploration n'atteint que ce que ce compte peut voir : les blocs-notes des sites qu'il peut lire, ceux des groupes dont il est membre, et les blocs-notes personnels uniquement lorsque leur propriétaire les a partagés avec ce compte.

Permissions requises :

- ``Notes.Read.All``

Permissions conditionnelles :

- ``User.Read.All`` - si user_note_crawler=true
- ``Group.Read.All`` - si group_note_crawler=true
- ``Sites.Read.All`` - si site_note_crawler=true

TeamsDataStore
--------------

Permissions requises :

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

Permissions conditionnelles :

- ``Chat.Read.All`` - si chat_id est spécifié
- ``Files.Read.All`` - si append_attachment=true

SharePointDocLibDataStore
-------------------------

Permissions requises :

- ``Files.Read.All``
- ``Sites.Read.All``

Ou ``Sites.Selected`` (lorsque site_id est spécifié, configuration requise par site)

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

Permissions requises :

- ``Sites.Read.All``

Ou ``Sites.Selected`` (lorsque site_id est spécifié, configuration requise par site)

OutlookDataStore
----------------

Permissions requises :

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read`` peut être limité aux boîtes aux lettres que vous explorez : au lieu de donner le consentement dans Microsoft Entra ID, attribuez à l'application le rôle RBAC Exchange Online ``Application Mail.Read`` avec une étendue de gestion contenant ces boîtes aux lettres (voir `Contrôle d'accès en fonction du rôle pour les applications <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__). Ne donnez pas en plus le consentement pour ``Mail.Read`` dans Entra ID : les deux autorisations s'additionnent, et l'application pourrait lire toutes les boîtes aux lettres. ``Mail.ReadBasic`` ne renvoie pas le corps des messages.

Configuration du script
========================

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Champs disponibles :

- ``file.name`` - Nom du fichier
- ``file.description`` - Description du fichier
- ``file.contents`` - Contenu textuel
- ``file.mimetype`` - Type MIME
- ``file.filetype`` - Type de fichier
- ``file.created`` - Date de création
- ``file.last_modified`` - Date de dernière modification
- ``file.size`` - Taille du fichier
- ``file.web_url`` - URL pour ouvrir dans le navigateur
- ``file.url`` - URL du fichier
- ``file.id`` - ID de l'élément du drive
- ``file.ctag`` - Tag de modification (cTag)
- ``file.etag`` - Tag d'entité (eTag)
- ``file.webdav_url`` - URL WebDAV
- ``file.parent_id`` - ID du dossier parent
- ``file.parent_name`` - Nom du dossier parent
- ``file.parent_path`` - Chemin du dossier parent
- ``file.roles`` - Permissions d'accès

.. note::

   En plus des champs ci-dessus, d'autres champs de métadonnées Microsoft Graph sont disponibles, notamment ``file.createdby_user``, ``file.last_modifiedby_user``, ``file.image``,
   ``file.video``, ``file.special_folder``, etc.

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

Champs disponibles :

- ``notebook.name`` - Nom du carnet
- ``notebook.contents`` - Contenu intégré des sections et pages, y compris celles des groupes de sections
- ``notebook.size`` - Taille du contenu (nombre de caractères)
- ``notebook.created`` - Date de création
- ``notebook.last_modified`` - Date de dernière modification
- ``notebook.web_url`` - URL pour ouvrir dans le navigateur
- ``notebook.roles`` - Permissions d'accès

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

Champs disponibles :

- ``message.title`` - Titre du message
- ``message.content`` - Contenu du message
- ``message.body`` - Corps du message (données brutes incluant le HTML)
- ``message.subject`` - Objet du message
- ``message.summary`` - Résumé du message
- ``message.importance`` - Importance
- ``message.from`` - Informations sur l'expéditeur
- ``message.created_date_time`` - Date de création
- ``message.last_modified_date_time`` - Date de dernière modification
- ``message.last_edited_date_time`` - Date de dernière édition
- ``message.deleted_date_time`` - Date de suppression
- ``message.web_url`` - URL pour ouvrir dans le navigateur
- ``message.id`` - ID du message
- ``message.etag`` - Tag d'entité
- ``message.locale`` - Paramètre régional
- ``message.chat_id`` - ID du chat
- ``message.reply_to_id`` - ID du message d'origine de la réponse
- ``message.channel_identity`` - Identité du canal (ID d'équipe et ID de canal)
- ``message.mentions`` - Informations sur les mentions
- ``message.attachments`` - Informations sur les pièces jointes
- ``message.replies`` - Messages de réponse
- ``message.hosted_contents`` - Contenu en ligne (images, etc.)
- ``message.roles`` - Permissions d'accès

Champs de premier niveau (définis uniquement pour les messages de canal) :

- ``team`` - Équipe (objet ``Group`` de Microsoft Graph)
- ``channel`` - Canal (objet ``Channel`` de Microsoft Graph)
- ``parent`` - Message parent (défini pour les messages de réponse)

Membres et autorisations :

- Les rôles d'un canal partagé proviennent de tous ses membres (``allMembers``), y compris ceux des équipes avec lesquelles il est partagé et les membres d'autres locataires.
- Une conversation est indexée en un seul document : un membre ne reçoit un rôle que si l'historique partagé avec lui (``visibleHistoryStartDateTime``) remonte à son premier message, hors événements système. Un membre ajouté avec une partie seulement de l'historique ne peut pas trouver la conversation.

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

Champs disponibles :

- ``doclib.name`` - Nom de la bibliothèque de documents
- ``doclib.description`` - Description de la bibliothèque
- ``doclib.content`` - Contenu intégré pour la recherche
- ``doclib.created`` - Date de création
- ``doclib.modified`` - Date de dernière modification
- ``doclib.url`` - URL SharePoint
- ``doclib.web_url`` - URL pour ouvrir dans le navigateur
- ``doclib.id`` - ID de la bibliothèque de documents
- ``doclib.type`` - Type de document
- ``doclib.site_name`` - Nom du site
- ``doclib.site_url`` - URL du site
- ``doclib.roles`` - Permissions d'accès

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Champs disponibles :

- ``item.title`` - Titre de l'élément de liste
- ``item.content`` - Contenu textuel
- ``item.created`` - Date de création
- ``item.modified`` - Date de dernière modification
- ``item.url`` - URL SharePoint
- ``item.web_url`` - URL pour ouvrir dans le navigateur
- ``item.id`` - ID de l'élément de liste
- ``item.content_type`` - Type de contenu
- ``item.fields`` - Map de tous les champs
- ``item.roles`` - Permissions d'accès

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

Champs disponibles :

- ``page.title`` - Titre de la page
- ``page.content`` - Contenu de la page
- ``page.created`` - Date de création
- ``page.modified`` - Date de dernière modification
- ``page.url`` - URL SharePoint
- ``page.web_url`` - URL pour ouvrir dans le navigateur
- ``page.id`` - ID de la page
- ``page.description`` - Description de la page
- ``page.author`` - Auteur
- ``page.type`` - Type de page (news/article/page)
- ``page.site_name`` - Nom du site
- ``page.site_url`` - URL du site
- ``page.promotion_state`` - État de promotion
- ``page.roles`` - Permissions d'accès

Pages non publiées : seule une page dont le ``publishingState.level`` est ``published``, ou pour laquelle Graph n'indique aucun niveau, est indexée.
Une page extraite (un brouillon, ou une page publiée avec des modifications non publiées) est ignorée, car Graph renvoie sa dernière version et ne permet pas de lire la version publiée.
Un document indexé par une exploration précédente reste jusqu'à son expiration. Avec ``keep_expires_docs=false`` dans les paramètres, il est supprimé après la prochaine exploration réussie.

Courrier Outlook
----------------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

Champs disponibles :

- ``mail.title`` - Objet
- ``mail.content`` - Corps sous forme de texte
- ``mail.from`` - Expéditeur, sous la forme ``Nom <adresse>``
- ``mail.to`` - Destinataires, séparés par des virgules
- ``mail.cc`` - Destinataires en copie (Cc), séparés par des virgules (Bcc n'est pas lu)
- ``mail.mailbox`` - Nom d'utilisateur principal de la boîte aux lettres
- ``mail.id`` - ID du message
- ``mail.web_url`` - Lien qui ouvre le message dans Outlook sur le web
- ``mail.roles`` - Permissions d'accès
- ``mail.received_date_time`` - Date et heure de réception
- ``mail.sent_date_time`` - Date et heure d'envoi
- ``mail.created_date_time`` - Date et heure de création
- ``mail.last_modified_date_time`` - Date et heure de dernière modification

Paramètres supplémentaires par magasin de données
=================================================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Chaque fichier d'un lecteur de groupe Microsoft 365 (``group_drive_crawler``) reçoit le rôle du groupe, en plus des rôles issus des permissions du fichier. Un fichier ou un dossier partagé avec quelques membres du groupe seulement peut donc être trouvé par tous. Pour ne pas indexer ces fichiers, excluez-les avec ``exclude_pattern``, une expression régulière qui doit correspondre à l'URL complète d'un fichier (``file.url``, encodée en pourcentage), par exemple ``exclude_pattern=.*/Confidential/.*``. Le motif s'applique à tous les lecteurs explorés par la configuration du magasin de données.

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
-----------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

Courrier Outlook
----------------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``mailboxes``
     - Oui
     - Liste des boîtes aux lettres à explorer, séparées par des virgules : noms d'utilisateur principaux ou ID d'objet. Il n'existe pas de réglage pour toutes les boîtes aux lettres
   * - ``default_permissions``
     - Non
     - Permissions ajoutées à chaque message de cette configuration du magasin de données. Toutes les personnes désignées ici peuvent lire toutes les boîtes aux lettres de la configuration

``tenant``, ``client_id`` et ``client_secret`` sont également requis ; ``username`` et ``password`` ne sont pas acceptés. Les paramètres de proxy s'appliquent. ``number_of_threads``, ``ignore_error``, ``include_pattern`` et ``exclude_pattern`` ne sont pas utilisés : les boîtes aux lettres sont lues une à une.

Courrier Outlook (Experimental)
===============================

``OutlookDataStore`` indexe le corps des messages des boîtes aux lettres désignées dans ``mailboxes``, un document par message et par boîte aux lettres. Il fait partie du plugin ``fess-ds-microsoft365`` à partir de la version 15.11.

.. note::

   Ce magasin de données est récent et considéré comme expérimental (Experimental). Ses paramètres et son comportement pourront changer. Signalez les problèmes et proposez des fonctionnalités dans les `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__ du dépôt.

Qui peut lire un message
------------------------

Chaque message est indexé avec les rôles :

- du compte de sa boîte aux lettres (son ID d'objet et son nom d'utilisateur principal ; un utilisateur qui se connecte à |Fess| sous un autre nom, par exemple un nom court Active Directory, ne correspond pas)
- de ``default_permissions``
- du champ « Autorisations » de la configuration du magasin de données

Les délégués, les membres et le partage de dossiers ne sont pas lus dans Microsoft 365. Conservez ``role=mail.roles`` dans le script ; sans cette ligne, un document n'a que le champ « Autorisations », et un message qui serait indexé sans aucun rôle fait échouer l'exploration.

.. warning::

   Supprimez ``{role}guest`` du champ « Autorisations », que l'écran « Créer un nouveau » préremplit. Si « Autorisations » ou ``default_permissions`` contient un rôle invité, l'exploration s'arrête avec une erreur avant de lire quoi que ce soit.

- **Boîtes aux lettres personnelles** : laissez « Autorisations » et ``default_permissions`` vides, de sorte que seul le propriétaire trouve les messages.
- **Une boîte aux lettres partagée** : donnez-lui sa propre configuration du magasin de données et désignez ses lecteurs dans « Autorisations ». Son propre compte reçoit un rôle comme toute boîte aux lettres ; si la connexion est bloquée pour ce compte, comme Microsoft le recommande pour les boîtes aux lettres partagées, personne n'a ce rôle.
- Toutes les personnes désignées dans « Autorisations » ou ``default_permissions`` peuvent lire toutes les boîtes aux lettres de la configuration ; ne mélangez donc pas boîtes personnelles et partagées dans une même configuration.

Ce qui est lu
-------------

Tous les dossiers de courrier de chaque boîte aux lettres sont lus, sauf les brouillons et les messages placés directement dans Courrier indésirable ou Éléments supprimés. Les messages des sous-dossiers de ces deux dossiers sont indexés. Un même message dans deux boîtes aux lettres donne deux documents, chacun avec ses propres lecteurs.

Limitations du courrier Outlook
-------------------------------

- Il n'y a ni limite de date ni exploration incrémentale : chaque exécution lit et indexe tous les messages, et les modifications et suppressions apparaissent à l'exécution suivante.
- Une exploration dans laquelle une boîte aux lettres ou un message échoue se termine en erreur, enregistre une URL en échec et ne supprime aucun ancien document. Tant qu'un échec persiste, le courrier supprimé, les boîtes retirées et les lecteurs retirés restent consultables jusqu'à ce qu'une exploration réussisse ou que leurs documents expirent : corrigez l'entrée ou supprimez-la.
- Les lecteurs sont ceux de la dernière exploration réussie. Un nom d'utilisateur principal attribué ensuite à une autre personne correspond jusque-là aux anciens documents.
- Un message déplacé ou supprimé pendant le parcours de sa boîte aux lettres peut faire manquer un autre message jusqu'à l'exécution suivante.
- Seul le corps du message est indexé, pas les pièces jointes. Un courrier chiffré ou protégé par des droits peut ne pas avoir de texte lisible.
- Les calendriers, les contacts, les boîtes aux lettres des groupes Microsoft 365 et les boîtes d'archivage ne sont pas explorés.
- ``keep_expires_docs`` vaut ``false`` sauf si vous le définissez, afin que les documents aux rôles périmés soient supprimés par la prochaine exploration réussie.

Exemples d'utilisation
=======================

Exploration de tous les drives OneDrive
---------------------------------------

Paramètres :

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

Script :

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Exploration des messages Teams d'une équipe spécifique
------------------------------------------------------

Paramètres :

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

Script :

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

Exploration des listes SharePoint
---------------------------------

Paramètres :

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

Script :

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Dépannage
==========

Erreur d'authentification
--------------------------

**Symptôme** : ``Authentication failed`` ou ``Insufficient privileges``

**Points à vérifier** :

1. Vérifier si l'ID de locataire, l'ID client et le secret client sont corrects
2. Vérifier si les permissions API nécessaires sont accordées dans le portail Azure
3. Vérifier si le consentement administrateur a été accordé
4. Vérifier la date d'expiration du secret client

Erreur de limitation de débit API
-----------------------------------

**Symptôme** : ``429 Too Many Requests``

**Solution** :

1. Réduire ``number_of_threads`` (définir à 1 ou 2)
2. Augmenter l'intervalle d'exploration
3. Définir ``ignore_error=true`` pour continuer le traitement

Impossible de récupérer les données
-------------------------------------

**Symptôme** : L'exploration réussit mais aucun document n'est récupéré

**Points à vérifier** :

1. Vérifier si les données cibles existent
2. Vérifier si les permissions API sont correctement configurées
3. Vérifier les paramètres du robot d'exploration de drive utilisateur/groupe
4. Vérifier les messages d'erreur dans les journaux

Comment vérifier l'ID de site SharePoint
------------------------------------------

Vérifier avec PowerShell :

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

Ou avec l'API Microsoft Graph :

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

Exploration de données volumineuses
-----------------------------------

**Solution** :

1. Diviser en plusieurs magasins de données (par site, par drive, etc.)
2. Répartir la charge avec les paramètres de planification
3. Ajuster ``number_of_threads`` pour le traitement parallèle
4. Explorer uniquement des dossiers/sites spécifiques

Informations de référence
===========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`ds-sharepoint` - Connecteur SharePoint Server (version sur site)
- :doc:`ds-gsuite` - Connecteur Google Workspace
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
