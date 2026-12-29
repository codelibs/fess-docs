==================================
Connecteur Dropbox
==================================

Aperçu
======

Le connecteur Dropbox fournit une fonctionnalité pour récupérer des fichiers depuis le
stockage cloud Dropbox et les enregistrer dans l'index de |Fess|.

Cette fonctionnalité nécessite le plugin ``fess-ds-dropbox``.

Services pris en charge
=======================

- Dropbox (stockage de fichiers)
- Dropbox Paper (documents)

Prérequis
=========

1. L'installation du plugin est requise
2. Un compte développeur Dropbox et la création d'une application sont nécessaires
3. L'obtention d'un jeton d'accès ou d'un jeton d'actualisation est requise (le jeton d'actualisation nécessite le plugin 15.10.2 ou ultérieur)

Installation du plugin
----------------------

Installez depuis l'interface d'administration sous « Système » → « Plugins » :

1. Téléchargez ``fess-ds-dropbox-X.X.X.jar`` depuis le `dépôt CodeLibs <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-dropbox/>`__ (à partir de la 15.8.0, il n'est plus sur Maven Central)
2. Uploadez et installez depuis l'interface de gestion des plugins
3. Redémarrez |Fess|

Ou consultez :doc:`../../admin/plugin-guide` pour plus de détails.

.. note::

   Le SDK Dropbox inclus dans le plugin 15.10.2 et les versions antérieures échoue lors de la négociation TLS avec l'API Dropbox (``SSLHandshakeException``), de sorte que les explorations échouent. Utilisez le plugin 15.10.3 ou ultérieur.

Méthode de configuration
========================

Configurez depuis l'interface d'administration : « Crawler » → « DataStore » → « Nouveau ».

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Exemple de configuration
   * - Nom
     - Company Dropbox
   * - Nom du handler
     - DropboxDataStore ou DropboxPaperDataStore
   * - Actif
     - Oui

Configuration des paramètres
-----------------------------

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Liste des paramètres
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``access_token``
     - Sans ``refresh_token``
     - Jeton d'accès Dropbox (généré dans App Console). Il expire au bout d'environ quatre heures ; pour les explorations planifiées, utilisez ``refresh_token`` (plugin 15.10.2 ou ultérieur). N'est pas utilisé lorsque ``refresh_token`` est défini
   * - ``refresh_token``
     - Non
     - Plugin 15.10.2 ou ultérieur. Jeton d'actualisation Dropbox, qui sert à obtenir des jetons d'accès selon les besoins (voir « Authentification par jeton d'actualisation »)
   * - ``app_key``
     - Avec ``refresh_token``
     - Plugin 15.10.2 ou ultérieur. App key de votre application Dropbox
   * - ``app_secret``
     - Avec ``refresh_token``
     - Plugin 15.10.2 ou ultérieur. App secret de votre application Dropbox
   * - ``basic_plan``
     - Non
     - ``true`` pour les comptes individuels, ``false`` pour les comptes d'équipe (défaut : ``false``)
   * - ``use_team_folder_members``
     - Non
     - Plugin 15.10.1 ou ultérieur. Les fichiers d'un dossier d'équipe reçoivent uniquement les rôles des membres de ce dossier, directement ou via un groupe. Avec ``false``, ils reçoivent les rôles de tous les membres de l'équipe (défaut : ``true``). Voir « Membres des dossiers d'équipe »
   * - ``proxy_host``
     - Non
     - Nom d'hôte du proxy HTTP par lequel passer pour se connecter à Dropbox. S'il n'est pas défini, Dropbox est accédé directement. Les paramètres de proxy de la JVM (comme ``-Dhttps.proxyHost``) ne sont pas utilisés car le SDK Dropbox les ignore ; définissez donc ce paramètre dans un environnement qui n'accède à l'extérieur que par un proxy. Il s'applique aux magasins de données Dropbox et Dropbox Paper. Il n'existe pas de paramètre pour l'authentification auprès du proxy
   * - ``proxy_port``
     - Si ``proxy_host`` est défini
     - Port du proxy HTTP. Si ``proxy_host`` est défini et que cette valeur est absente ou n'est pas un nombre, le magasin de données échoue avec une erreur
   * - ``max_size``
     - Non
     - Taille maximale des fichiers pour l'indexation en octets (défaut : ``10000000``)
   * - ``number_of_threads``
     - Non
     - Nombre de threads pour l'exploration (défaut : ``1``)
   * - ``ignore_folder``
     - Non
     - Ignorer les métadonnées des dossiers (défaut : ``true``)
   * - ``ignore_error``
     - Non
     - Ignorer les erreurs lors de l'extraction de contenu (défaut : ``true``)
   * - ``supported_mimetypes``
     - Non
     - Motifs regex pour les types MIME autorisés, séparés par des virgules (défaut : ``.*``)
   * - ``include_pattern``
     - Non
     - Motif d'URL à inclure dans l'exploration
   * - ``exclude_pattern``
     - Non
     - Motif d'URL à exclure de l'exploration
   * - ``default_permissions``
     - Non
     - Permissions par défaut pour les documents indexés, séparées par des virgules
   * - ``max_cached_content_size``
     - Non
     - Taille maximale du contenu mis en cache en mémoire en octets. Le contenu dépassant cette taille est écrit dans un fichier temporaire (défaut : ``1048576``)

Configuration du script
-----------------------

Pour les fichiers Dropbox
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Champs disponibles :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``file.url``
     - Lien de prévisualisation du fichier
   * - ``file.contents``
     - Contenu texte du fichier
   * - ``file.mimetype``
     - Type MIME du fichier
   * - ``file.filetype``
     - Type de fichier
   * - ``file.name``
     - Nom du fichier
   * - ``file.path_display``
     - Chemin du fichier
   * - ``file.size``
     - Taille du fichier (octets)
   * - ``file.client_modified``
     - Date de dernière modification côté client
   * - ``file.server_modified``
     - Date de dernière modification côté serveur
   * - ``file.roles``
     - Autorisations d'accès au fichier
   * - ``file.id``
     - Identifiant du fichier Dropbox
   * - ``file.path_lower``
     - Chemin du fichier en minuscules
   * - ``file.parent_shared_folder_id``
     - ID du dossier partagé parent
   * - ``file.content_hash``
     - Hash du contenu
   * - ``file.rev``
     - Révision du fichier

Pour Dropbox Paper
~~~~~~~~~~~~~~~~~~

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Champs disponibles :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Champ
     - Description
   * - ``paper.url``
     - Lien de prévisualisation du document Paper
   * - ``paper.contents``
     - Contenu texte du document Paper
   * - ``paper.mimetype``
     - Type MIME
   * - ``paper.filetype``
     - Type de fichier
   * - ``paper.title``
     - Titre du document Paper
   * - ``paper.owner``
     - Propriétaire du document Paper
   * - ``paper.roles``
     - Autorisations d'accès au document
   * - ``paper.revision``
     - Révision du document Paper

Configuration de l'authentification Dropbox
============================================

Type de compte et token d'accès
---------------------------------

Ce connecteur bascule entre deux modes de fonctionnement via le paramètre ``basic_plan``.
Le type d'application et de token d'accès à créer diffère selon le mode ; vérifiez ce point en premier.

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - Mode
     - ``basic_plan``
     - Description
   * - Compte d'équipe (défaut)
     - ``false``
     - Pour les comptes Dropbox Business (équipe). Un token d'accès disposant des droits d'administrateur d'équipe est requis ; il explore les fichiers des membres de l'équipe et les dossiers d'équipe de manière transversale.
   * - Compte individuel
     - ``true``
     - Pour les comptes personnels (hors équipe). Utilise un token d'accès étendu standard et explore directement les fichiers du compte.

.. note::
   Par défaut (``basic_plan=false``), le connecteur utilise les API de gestion d'équipe (liste des membres, accès aux fichiers par membre, dossiers d'équipe) ;
   un compte Dropbox Business et un token disposant des droits d'administrateur d'équipe sont donc obligatoires. Si vous utilisez un compte individuel, définissez impérativement ``basic_plan=true``.

Procédure d'obtention du token d'accès
---------------------------------------

1. Créer une application dans Dropbox App Console
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Accédez à https://www.dropbox.com/developers/apps :

1. Cliquez sur « Create app »
2. Sélectionnez « Scoped access » pour le type d'API
3. Sélectionnez le type d'accès (« Full Dropbox » recommandé pour explorer l'intégralité d'un compte d'équipe)
4. Saisissez le nom de l'application et créez-la

2. Configuration des permissions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dans l'onglet « Permissions », sélectionnez les permissions nécessaires :

**Permissions requises pour l'exploration des fichiers et de Paper** :

- ``files.metadata.read`` - Lecture des métadonnées des fichiers
- ``files.content.read`` - Lecture du contenu des fichiers et des documents Paper
- ``sharing.read`` - Lecture des informations de partage

**Permissions supplémentaires requises pour les comptes d'équipe** (``basic_plan=false``) :

- ``members.read`` - Lecture de la liste des membres de l'équipe
- ``groups.read`` - Lecture des membres des groupes (dossiers d'équipe dont un groupe fait partie des membres)
- Permissions d'accès aux données d'équipe / espaces d'équipe (nécessaires pour explorer les fichiers par membre et les dossiers d'équipe)

.. note::
   En mode compte d'équipe, le connecteur accède à chaque membre et dossier d'équipe en tant qu'administrateur d'équipe.
   Activez les permissions liées à l'équipe ci-dessus dans l'onglet Permissions, puis générez un token d'administrateur d'équipe.

3. Génération du token d'accès
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dans l'onglet « Settings » :

1. Faites défiler jusqu'à la section « Generated access token »
2. Cliquez sur le bouton « Generate »
3. Copiez le token généré (ce token ne s'affiche qu'une seule fois)

Un jeton généré dans l'App Console est de courte durée et expire au bout d'environ quatre heures. Pour les explorations planifiées, utilisez un jeton d'actualisation (plugin 15.10.2 ou ultérieur ; voir « Authentification par jeton d'actualisation »). Les jetons émis auparavant comme jetons de longue durée continuent de fonctionner.

.. warning::
   Conservez le token d'accès en sécurité. Ce token permet d'accéder à votre compte Dropbox.

4. Configuration du token
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Configurez le token obtenu dans les paramètres :

::

    access_token=sl.your-dropbox-token-here

Authentification par jeton d'actualisation
------------------------------------------

.. note::
   L'authentification par jeton d'actualisation est nouvelle ; ses paramètres et son comportement peuvent changer. Si elle ne fonctionne pas comme prévu, signalez-le dans les `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__.

Lorsque ``refresh_token``, ``app_key`` et ``app_secret`` sont définis, le magasin de données obtient lui-même les jetons d'accès. Les trois doivent être définis ensemble. Les scripts ne peuvent pas les lire.

::

    refresh_token=<REFRESH_TOKEN>
    app_key=<APP_KEY>
    app_secret=<APP_SECRET>

Obtenez un jeton d'actualisation comme suit (voir aussi l'`OAuth Guide <https://developers.dropbox.com/oauth-guide>`__ de Dropbox).

1. Ouvrez votre application dans l'`App Console <https://www.dropbox.com/developers/apps>`__, sélectionnez dans l'onglet « Permissions » les permissions nécessaires à l'exploration, puis notez l'App key et l'App secret.
2. Ouvrez dans un navigateur l'URL suivante, avec votre App key, et autorisez l'accès. C'est ``token_access_type=offline`` qui fait que Dropbox délivre un jeton d'actualisation. Un code d'autorisation s'affiche ensuite.

   ::

       https://www.dropbox.com/oauth2/authorize?client_id=<APP_KEY>&response_type=code&token_access_type=offline

3. Échangez le code d'autorisation, utilisable une seule fois, contre les jetons.

   ::

       curl https://api.dropboxapi.com/oauth2/token \
           -d grant_type=authorization_code \
           -d code=<AUTHORIZATION_CODE> \
           -d client_id=<APP_KEY> \
           -d client_secret=<APP_SECRET>

4. Indiquez la valeur ``refresh_token`` de la réponse dans le paramètre ``refresh_token``.

Après une modification des permissions de l'application, obtenez un nouveau jeton d'actualisation.

Le plugin 15.10.2 ou ultérieur est nécessaire. Si vous effectuez une mise à jour, notez qu'un paramétrage ne définissant qu'une partie des trois échoue désormais. Par exemple, ``access_token`` avec seulement ``app_key`` ou ``app_secret`` fonctionnait auparavant, car ceux-ci étaient ignorés, et provoque maintenant une erreur.

Configuration pour compte individuel
======================================

Utilisation avec un compte individuel
---------------------------------------

Pour les comptes individuels (pas les comptes d'équipe),
définissez le paramètre ``basic_plan`` sur ``true`` :

::

    access_token=sl.your-dropbox-token-here
    basic_plan=true

Quand ``false`` (défaut), le connecteur fonctionne comme un compte d'équipe et explore les fichiers des membres et des dossiers d'équipe.
Quand ``true``, il fonctionne comme un compte individuel et explore directement les fichiers du compte.

Exemples d'utilisation
=======================

Explorer l'ensemble des fichiers Dropbox
-----------------------------------------

Paramètres :

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Script :

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Explorer les documents Dropbox Paper
--------------------------------------

Paramètres :

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Script :

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Exploration avec permissions
------------------------------

Paramètres :

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    default_permissions={role}admin

Script (fichiers Dropbox) :

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Script (Dropbox Paper) :

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Explorer uniquement certains types de fichiers
-----------------------------------------------

Pour n'indexer que certains types MIME, spécifiez dans le paramètre ``supported_mimetypes``
les expressions régulières des types MIME autorisés, séparées par des virgules.

.. note::
   Les scripts de datastore évaluent chaque ligne comme une expression indépendante sous la forme ``champ=expression``.
   Il n'est donc pas possible d'affecter plusieurs champs à l'intérieur d'un bloc ``if`` multiligne.
   Le filtrage par type MIME doit être réalisé via le paramètre ``supported_mimetypes``, et non dans le script.

Paramètres (PDF et fichiers Word uniquement) :

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    supported_mimetypes=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

Script :

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified
    role=file.roles

Dépannage
==========

Erreur d'authentification
--------------------------

**Symptôme** : ``Invalid access token`` ou ``401 Unauthorized``

**Points à vérifier** :

1. Vérifiez que le token d'accès est correctement copié
2. Vérifiez que le jeton n'a pas expiré (un jeton d'accès expire au bout d'environ quatre heures ; pour les explorations planifiées, utilisez ``refresh_token``, avec le plugin 15.10.2 ou ultérieur)
3. Vérifiez que les permissions nécessaires sont accordées dans Dropbox App Console
4. Vérifiez que l'application n'est pas désactivée

Impossible de récupérer les fichiers
--------------------------------------

**Symptôme** : L'exploration réussit mais 0 fichier

**Points à vérifier** :

1. Vérifiez le « Access type » de l'application :

   - « Full Dropbox » : Accès à l'ensemble de Dropbox
   - « App folder » : Accès à un dossier spécifique uniquement

2. Vérifiez que les permissions nécessaires sont accordées :

   - ``files.metadata.read``
   - ``files.content.read``
   - ``sharing.read``

3. Vérifiez que des fichiers existent dans le compte Dropbox

Erreur de limitation de débit API
-----------------------------------

**Symptôme** : Erreur ``429 Too Many Requests``

**Solution** :

1. Réduisez ``number_of_threads`` pour diminuer le nombre de requêtes simultanées
2. Divisez le datastore en plusieurs parties (par dossier, etc.) et décalez les horaires d'exécution

.. note::
   ``basic_plan`` est un paramètre qui bascule entre le type de compte (équipe/individuel) et n'a pas d'effet sur la gestion des limites de débit. Configurez-le correctement selon votre compte.

Impossible de récupérer les documents Paper
--------------------------------------------

**Symptôme** : Les documents Paper ne sont pas explorés

**Points à vérifier** :

1. Vérifiez que le nom du handler est ``DropboxPaperDataStore``
2. Vérifiez que ``files.content.read`` est inclus dans les permissions
3. Vérifiez que des documents Paper existent réellement

En cas de grand nombre de fichiers
------------------------------------

**Symptôme** : L'exploration prend du temps ou expire

**Solution** :

1. Divisez les datastores en plusieurs parties (par dossier, etc.)
2. Répartissez la charge avec les paramètres de planification
3. Pour le plan Basic, faites attention aux limites de débit API

Permissions et contrôle d'accès
=================================

Reflet des permissions d'accès Dropbox
--------------------------------------

Avec ``role=file.roles`` (``role=paper.roles`` pour Paper) dans le script, les rôles déterminés pendant le crawl sont attribués aux documents :

Paramètres :

::

    access_token=sl.your-dropbox-token-here
    default_permissions={role}dropbox-users

Script :

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified

Pour un compte d'équipe (``basic_plan=false``), ``file.roles`` et ``paper.roles`` contiennent le
rôle correspondant à l'adresse e-mail du membre de l'équipe auprès duquel le fichier a été
récupéré (pour les fichiers des dossiers d'équipe, par défaut, les membres du dossier) ainsi que
les valeurs de ``default_permissions``. Avec ``basic_plan=true``, ils ne contiennent que les
valeurs de ``default_permissions`` et, si aucune n'est définie, les documents n'apparaissent dans
les résultats de personne. Hormis les membres des dossiers d'équipe, les paramètres de partage
Dropbox ne sont pas reflétés.

Membres des dossiers d'équipe
-----------------------------

Par défaut, les fichiers d'un dossier d'équipe reçoivent uniquement les rôles des membres de ce dossier, directement ou via un groupe. Avec ``use_team_folder_members=false``, ils reçoivent les rôles de tous les membres de l'équipe (``DropboxDataStore`` avec un compte d'équipe uniquement).

- Le plugin 15.10.1 ou ultérieur est nécessaire. Avec la version 15.10.0, tous les membres de l'équipe peuvent trouver les fichiers des dossiers d'équipe.
- Avec le plugin 15.10.3 ou ultérieur, les dossiers d'équipe archivés ou en cours d'archivage ne sont pas explorés. Les documents indexés auparavant restent jusqu'à leur expiration.
- Les permissions ``sharing.read`` et ``groups.read`` sont nécessaires pour lister les membres d'un dossier et d'un groupe. Sans elles, l'exploration échoue. Un jeton ne reçoit pas une permission ajoutée à l'application après son émission : obtenez-en un nouveau.
- Les scripts doivent contenir ``role=file.roles``. Sans cette ligne, ni les rôles des membres ni ``default_permissions`` n'atteignent les documents.
- Un dossier d'équipe dont les membres ne peuvent pas être listés n'est pas indexé et l'exploration échoue. Les documents des explorations précédentes restent jusqu'à leur expiration. Toutefois, s'ils n'ont pas de date d'expiration (« Supprimer les anciens documents » de Général vaut ``-1``) ou avec ``keep_expires_docs=false``, |Fess| 15.10 les supprime même si l'exploration échoue.
- Si aucun membre de l'équipe n'est membre du dossier d'équipe lui-même (par exemple lorsque les membres ne sont ajoutés qu'à des dossiers qu'il contient), ses fichiers ne reçoivent aucun rôle de membre et ne peuvent être trouvés que via ``default_permissions``. Un avertissement est journalisé.
- Les membres sont ceux du dossier d'équipe lui-même. Les membres d'un dossier intérieur ne sont pas utilisés : un membre ajouté uniquement à un tel dossier n'obtient aucun rôle sur les documents du dossier d'équipe. Un dossier intérieur qui a ses propres membres reçoit les membres du dossier d'équipe.
- Après la mise à jour depuis la version 15.10.0, les documents dont les rôles ont changé ne remplacent pas les anciens : les documents que tous les membres de l'équipe peuvent trouver restent jusqu'à leur expiration (environ trois jours avec les paramètres par défaut). Supprimez-les s'ils ne doivent pas être trouvés d'ici là.

Informations de référence
==========================

- :doc:`ds-overview` - Aperçu des connecteurs DataStore
- :doc:`ds-box` - Connecteur Box
- :doc:`ds-gsuite` - Connecteur Google Workspace
- :doc:`../../admin/dataconfig-guide` - Guide de configuration DataStore
- `Dropbox Developers <https://www.dropbox.com/developers>`_
- `Dropbox API Documentation <https://www.dropbox.com/developers/documentation>`_
