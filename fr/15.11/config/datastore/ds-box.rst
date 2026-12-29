==================================
Connecteur Box
==================================

.. note::

   Ce connecteur est expérimental. Il n'a pas été vérifié avec un compte Box. Il peut changer de manière incompatible (:doc:`../experimental-features`).

   Le plugin de la 15.11 utilise Box Java SDK 10. Lors d'une mise à niveau depuis une version antérieure, un script qui nomme une classe de ``com.box.sdk`` doit être réécrit. Voir `UPGRADING.md <https://github.com/codelibs/fess-ds-box/blob/main/UPGRADING.md>`__.

Aperçu
======

Le connecteur Box fournit une fonctionnalité pour récupérer des fichiers depuis
le stockage cloud Box.com et les enregistrer dans l'index de |Fess|.

Ce connecteur s'authentifie auprès de l'entreprise via JWT (Server Authentication)
et explore récursivement les fichiers accessibles à chaque utilisateur de l'entreprise
en usurpant son identité (impersonation). Les utilisateurs à explorer peuvent être restreints
avec le paramètre ``filter_term``.

Cette fonctionnalité nécessite le plugin ``fess-ds-box``.

Prérequis
=========

1. L'installation du plugin est requise
2. Un compte développeur Box et la création d'une application sont nécessaires
3. La configuration de l'authentification JWT (JSON Web Token) est requise

Installation du plugin
----------------------

Méthode 1 : Placement direct du fichier JAR

::

    # Télécharger depuis le dépôt CodeLibs (les versions 15.8.0 et ultérieures ne sont pas sur Maven Central)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-box/X.X.X/fess-ds-box-X.X.X.jar

    # Placement
    cp fess-ds-box-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # ou
    cp fess-ds-box-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

Méthode 2 : Installation depuis l'interface d'administration

1. Ouvrez « Système » → « Plugin »
2. Téléversez le fichier JAR
3. Redémarrez |Fess|

Méthode de configuration
========================

Configurez depuis l'interface d'administration : « Robot d'exploration » → « Magasin de données » → « Créer nouveau ».

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Exemple de configuration
   * - Nom
     - Company Box Storage
   * - Nom du gestionnaire
     - BoxDataStore
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

Exemple d'authentification JWT :

::

    client_id=hdf8a7sd9f8a7sdf9a87sdf98a7sd
    client_secret=kMN7sd8f7a9sd8f7a9sd8f7a9sd8f
    public_key_id=4tg5h6j7
    private_key=<YOUR_PRIVATE_KEY>
    passphrase=7ba8sd9f7a9sd8f7a9sd8f7a9sd8f
    enterprise_id=1923456

Liste des paramètres
~~~~~~~~~~~~~~~~~~~~

Paramètres d'authentification (obligatoires)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``client_id``
     - Oui
     - ID client de l'application Box
   * - ``client_secret``
     - Oui
     - Secret client de l'application Box
   * - ``public_key_id``
     - Oui
     - ID de la clé publique
   * - ``private_key``
     - Oui
     - Clé privée (format PEM, les retours à la ligne sont représentés par ``\n``)
   * - ``passphrase``
     - Oui
     - Phrase de passe de la clé privée
   * - ``enterprise_id``
     - Oui
     - ID Box Enterprise

Paramètres d'exploration (optionnels)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Paramètre
     - Valeur par défaut
     - Description
   * - ``max_size``
     - ``10000000``
     - Taille maximale des fichiers à explorer (en octets). Par défaut 10 Mo.
   * - ``supported_mimetypes``
     - ``.*``
     - Types MIME des fichiers à explorer (expression régulière). Plusieurs valeurs séparées par des virgules.
   * - ``include_pattern``
     - (aucun)
     - Modèle d'URL à inclure dans l'exploration
   * - ``exclude_pattern``
     - (aucun)
     - Modèle d'URL à exclure de l'exploration
   * - ``number_of_threads``
     - ``1``
     - Nombre de threads pour le traitement de l'exploration
   * - ``ignore_folder``
     - ``true``
     - Indique si les dossiers doivent être exclus de l'indexation. Avec ``false``, chaque dossier situé sous la racine explorée est aussi indexé comme un document distinct, au contenu vide.
   * - ``ignore_error``
     - ``true``
     - Indique si le traitement doit continuer en cas d'erreur
   * - ``filter_term``
     - (aucun)
     - Condition de filtrage pour restreindre les utilisateurs de l'entreprise à explorer. Si ce paramètre n'est pas spécifié, tous les utilisateurs de l'entreprise sont ciblés.
   * - ``fields``
     - (tous les champs)
     - Spécification des champs à récupérer depuis l'API Box
   * - ``default_permissions``
     - (aucun)
     - Autorisations ajoutées à ``file.roles`` de chaque document, séparées par des virgules, sous la forme ``{role}nom``, ``{group}nom`` ou ``{user}nom``.
   * - ``company_shared_link_role``
     - (aucun)
     - Autorisation ajoutée à ``file.roles`` d'un élément dont le lien partagé est ouvert à toute l'entreprise, par exemple ``{role}employee``.

.. note::
   Si les dossiers d'un utilisateur ne peuvent pas être explorés, une URL en échec (``BoxDataStore:user:<ID utilisateur>``) est enregistrée, les autres utilisateurs sont tout de même explorés, puis l'exploration échoue. Les documents des explorations précédentes ne sont pas supprimés comme obsolètes.

Paramètres de connexion (optionnels)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Paramètre
     - Valeur par défaut
     - Description
   * - ``base_url``
     - ``https://app.box.com``
     - URL de base utilisée pour construire l'URL permettant d'ouvrir un fichier dans un navigateur (``file.url``). Elle n'affecte pas les points de terminaison de l'API utilisés par le SDK Box.
   * - ``max_retry_count``
     - ``10``
     - Nombre maximum de tentatives pour les appels API
   * - ``proxy_host``
     - (aucun)
     - Nom d'hôte du proxy HTTP
   * - ``proxy_port``
     - (aucun)
     - Numéro de port du proxy HTTP
   * - ``refresh_token_interval``
     - ``3540``
     - Intervalle de renouvellement du jeton (en secondes). Par défaut 59 minutes.

Configuration du script
-----------------------

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

.. warning::

   Pour que les permissions Box s'appliquent aux résultats de recherche, les deux conditions suivantes sont nécessaires :

   - ``role=file.roles`` dans le script. Sans cela, un document n'a que la valeur du champ « Autorisations ».
   - Pas de ``{role}guest`` dans le champ « Autorisations ». L'écran de création le préremplit, et il est aussi ajouté à ``file.roles`` : si vous le laissez, tout le monde, y compris sans être connecté, peut trouver tous les documents, fichiers privés compris.

Champs disponibles
~~~~~~~~~~~~~~~~~~

Champs principaux
^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``file.url``
     - Lien pour ouvrir le fichier dans le navigateur
   * - ``file.contents``
     - Contenu texte du fichier
   * - ``file.roles``
     - Rôles de recherche construits à partir des collaborations Box (voir « Droits et contrôle d'accès »)
   * - ``file.mimetype``
     - Type MIME du fichier
   * - ``file.filetype``
     - Type de fichier
   * - ``file.name``
     - Nom du fichier
   * - ``file.size``
     - Taille du fichier (en octets)
   * - ``file.created_at``
     - Date de création
   * - ``file.modified_at``
     - Date de dernière modification
   * - ``file.download_url``
     - URL de téléchargement direct Box
   * - ``file.id``
     - ID de l'élément Box
   * - ``file.description``
     - Description du fichier
   * - ``file.extension``
     - Extension du fichier
   * - ``file.sha1``
     - Hachage SHA1 du fichier
   * - ``file.path_collection``
     - Liste des chemins de dossiers

Champs de métadonnées
^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``file.type``
     - Type d'élément (« file » ou « folder »)
   * - ``file.file_version``
     - Informations de version du fichier
   * - ``file.sequence_id``
     - ID de séquence
   * - ``file.etag``
     - Hachage ETag
   * - ``file.trashed_at``
     - Date de déplacement vers la corbeille
   * - ``file.purged_at``
     - Date de suppression définitive
   * - ``file.content_created_at``
     - Date de création du contenu
   * - ``file.content_modified_at``
     - Date de modification du contenu
   * - ``file.created_by``
     - Informations sur le créateur
   * - ``file.modified_by``
     - Informations sur le modificateur
   * - ``file.owned_by``
     - Informations sur le propriétaire
   * - ``file.shared_link``
     - Informations sur le lien partagé
   * - ``file.parent``
     - Informations sur le dossier parent
   * - ``file.item_status``
     - Statut de l'élément
   * - ``file.version_number``
     - Numéro de version
   * - ``file.comment_count``
     - Nombre de commentaires
   * - ``file.permissions``
     - Informations sur les permissions
   * - ``file.tags``
     - Informations sur les tags
   * - ``file.lock``
     - Informations sur le verrou
   * - ``file.is_package``
     - Indicateur de package
   * - ``file.is_watermark``
     - Indicateur de filigrane
   * - ``file.collections``
     - Informations sur les collections
   * - ``file.representations``
     - Informations sur les représentations
   * - ``file.api``
     - Objet BoxFileAPI (pour récupérer les informations de collaboration et de permissions)

Pour plus de détails, consultez `Box File Object <https://developer.box.com/reference#file-object>`_.

Configuration de l'authentification Box
=======================================

Procédure de configuration de l'authentification JWT
-----------------------------------------------------

1. Créer une application dans Box Developer Console
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Accédez à https://app.box.com/developers/console :

1. Cliquez sur « Create New App »
2. Sélectionnez « Custom App »
3. Sélectionnez « Server Authentication (with JWT) » comme méthode d'authentification
4. Entrez le nom de l'application et créez

2. Configuration de l'application
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Configurez dans l'onglet « Configuration » :

**Application Scopes** :

- Cochez « Read all files and folders stored in Box »

**Advanced Features** :

- Cliquez sur « Generate a Public/Private Keypair »
- Téléchargez le fichier JSON généré (important !)

**App Access Level** :

- Sélectionnez « App + Enterprise Access »

3. Autorisation dans l'entreprise
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dans la console d'administration Box :

1. Ouvrez « Apps » → « Custom Apps »
2. Autorisez l'application créée

4. Obtention des informations d'authentification
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtenez les informations suivantes depuis le fichier JSON téléchargé :

::

    {
      "boxAppSettings": {
        "clientID": "hdf8a7sd...",         // client_id
        "clientSecret": "kMN7sd8f...",      // client_secret
        "appAuth": {
          "publicKeyID": "4tg5h6j7",        // public_key_id
          "privateKey": "-----BEGIN...",    // private_key
          "passphrase": "7ba8sd9f..."       // passphrase
        }
      },
      "enterpriseID": "1923456"             // enterprise_id
    }

Format de la clé privée
~~~~~~~~~~~~~~~~~~~~~~~

Remplacez les retours à la ligne de ``private_key`` par ``\n`` pour mettre sur une seule ligne :

::

    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgk...=\n-----END ENCRYPTED PRIVATE KEY-----\n

Exemples d'utilisation
======================

Explorer l'ensemble du stockage Box de l'entreprise
----------------------------------------------------

Paramètres :

::

    client_id=abc123def456ghi789jkl012mno345
    client_secret=pqr678stu901vwx234yz567abc890
    public_key_id=a1b2c3d4
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wOzAbBgkqhkiG9w0BBQwwDgQI...=\n-----END ENCRYPTED PRIVATE KEY-----\n
    passphrase=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
    enterprise_id=123456789

Script :

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

Explorer uniquement un dossier spécifique
-----------------------------------------

Le filtrage par chemin de dossier est possible avec le paramètre ``include_pattern``.

Paramètres :

::

    client_id=abc123def456ghi789jkl012mno345
    client_secret=pqr678stu901vwx234yz567abc890
    public_key_id=a1b2c3d4
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wOzAbBgkqhkiG9w0BBQwwDgQI...=\n-----END ENCRYPTED PRIVATE KEY-----\n
    passphrase=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
    enterprise_id=123456789
    include_pattern=.*Documents/Projects/.*

Script :

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

Explorer uniquement les fichiers PDF
-------------------------------------

Le filtrage par type MIME est possible avec le paramètre ``supported_mimetypes``.

Paramètres :

::

    client_id=abc123def456ghi789jkl012mno345
    client_secret=pqr678stu901vwx234yz567abc890
    public_key_id=a1b2c3d4
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wOzAbBgkqhkiG9w0BBQwwDgQI...=\n-----END ENCRYPTED PRIVATE KEY-----\n
    passphrase=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
    enterprise_id=123456789
    supported_mimetypes=application/pdf

Script :

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

Dépannage
=========

Erreur d'authentification
--------------------------

**Symptôme** : ``Authentication failed`` ou ``Invalid grant``

**Points à vérifier** :

1. Vérifiez que ``client_id`` et ``client_secret`` sont corrects
2. Vérifiez que la clé privée est correctement copiée (les retours à la ligne sont-ils ``\n`` ?)
3. Vérifiez que la phrase de passe est correcte
4. Vérifiez que l'application est autorisée dans la console d'administration Box
5. Vérifiez que ``enterprise_id`` est correct

Erreur de format de clé privée
--------------------------------

**Symptôme** : ``Invalid private key format``

**Solution** :

Vérifiez que les retours à la ligne sont correctement convertis en ``\n`` :

::

    # Format correct
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDj...\n-----END ENCRYPTED PRIVATE KEY-----\n

    # Format incorrect (contient des retours à la ligne réels)
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----
    MIIFDj...
    -----END ENCRYPTED PRIVATE KEY-----

Impossible de récupérer les fichiers
--------------------------------------

**Symptôme** : L'exploration réussit mais aucun fichier n'est récupéré

**Points à vérifier** :

1. Vérifiez que « Read all files and folders » est activé dans Application Scopes
2. Vérifiez que App Access Level est « App + Enterprise Access »
3. Vérifiez que des fichiers existent réellement dans le stockage Box
4. Vérifiez que le compte de service dispose des autorisations appropriées

Nombre de fichiers important
-----------------------------

**Symptôme** : L'exploration prend du temps ou dépasse le délai d'attente

**Solution** :

Répartissez le traitement dans la configuration du magasin de données :

1. Ajustez l'intervalle d'exploration
2. Répartissez sur plusieurs magasins de données (par dossier, par exemple)
3. Augmentez le nombre de threads avec le paramètre ``number_of_threads``
4. Répartissez la charge avec la configuration des planifications

Droits et contrôle d'accès
===========================

Prise en compte des permissions de collaboration Box
-----------------------------------------------------

Indiquez ``role=file.roles`` dans le script. ``file.roles`` est la liste des rôles de recherche de chaque fichier (et, avec ``ignore_folder=false``, de chaque dossier), construite à partir :

- des collaborations acceptées de l'élément et de tous ses dossiers parents, ainsi que du propriétaire de l'élément (les collaborations en attente ou refusées et le rôle « uploader » n'accordent rien)
- de ``default_permissions``
- de ``company_shared_link_role``, lorsque le lien partagé de l'élément est ouvert à toute l'entreprise
- du champ « Autorisations » de la configuration du magasin de données

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    created=file.created_at
    last_modified=file.modified_at

.. note::
   ``file.api.collaborationRoles``, une forme plus ancienne, ne retourne que les rôles des collaborations du fichier lui-même : ni ceux des dossiers parents, ni ``default_permissions``, ``company_shared_link_role`` ou le champ « Autorisations ». ``file.api`` n'existe que pour les fichiers : avec ``ignore_folder=false``, un script qui l'utilise échoue sur chaque dossier.

Pour attribuer un rôle fixe à tous les fichiers, spécifiez-le comme suit :

::

    role="Rbox-users"

.. note::
   La valeur de ``role`` dans le script est indexée telle quelle. Indiquez le rôle de
   recherche (``R`` + nom du rôle, ``2`` + nom du groupe, ``1`` + nom de l'utilisateur) et non
   la notation ``{role}nom`` du champ « Autorisations ». Une chaîne est traitée comme un seul
   rôle et n'est pas découpée aux virgules ni aux points-virgules.

Informations de référence
=========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`ds-dropbox` - Connecteur Dropbox
- :doc:`ds-gsuite` - Connecteur Google Workspace
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- `Box Developer Documentation <https://developer.box.com/>`_
- `Box Platform Authentication <https://developer.box.com/guides/authentication/>`_
