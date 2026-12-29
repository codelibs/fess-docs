==================================
Connecteur Atlassian
==================================

Aperçu
======

Le connecteur Atlassian fournit une fonctionnalité pour récupérer des données depuis les produits Atlassian (Jira, Confluence) et les enregistrer dans l'index de |Fess|.

Cette fonctionnalité nécessite le plugin ``fess-ds-atlassian``.

Produits pris en charge
=======================

- Jira (Cloud / Server / Data Center)
- Confluence (Cloud / Server / Data Center)

Prérequis
=========

1. L'installation du plugin est requise
2. Les informations d'authentification appropriées pour les produits Atlassian sont nécessaires
3. Pour la version Cloud, OAuth 2.0 est disponible ; pour la version Server, OAuth 1.0a ou l'authentification basique sont disponibles

Installation du plugin
----------------------

Installez depuis l'interface d'administration sous « Système » → « Plugin » :

1. Téléchargez ``fess-ds-atlassian-X.X.X.jar`` depuis le `dépôt CodeLibs <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ (à partir de la 15.8.0, il n'est plus sur Maven Central)
2. Téléversez et installez depuis l'interface de gestion des plugins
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
     - Company Jira/Confluence
   * - Nom du gestionnaire
     - JiraDataStore ou ConfluenceDataStore
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

Exemple version Cloud (OAuth 2.0) :

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Exemple version Server (authentification basique) :

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Exemple version Server (OAuth 1.0a) :

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

Liste des paramètres
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``home``
     - Oui
     - URL de l'instance Atlassian
   * - ``deployment``
     - Non
     - ``cloud`` pour Atlassian Cloud, ``datacenter`` pour Data Center ou Server (``data_center`` et ``dc`` sont aussi acceptés). Si omis, un nom d'hôte se terminant par ``.atlassian.net`` est traité comme Cloud et tout autre comme Data Center.
   * - ``is_cloud``
     - Non
     - **Obsolète** (utilisez ``deployment``). ``true`` pour Cloud, ``false`` pour Data Center / Server. Toujours pris en compte, avec un avertissement dans le journal ; si les deux sont définis, ``deployment`` est prioritaire. Sera supprimé dans la version 16.0.
   * - ``auth_type``
     - Oui
     - Type d'authentification : ``oauth``, ``oauth2``, ``basic``, ``pat``
   * - ``oauth.consumer_key``
     - Pour OAuth 1.0a
     - Clé consommateur (généralement ``OauthKey``)
   * - ``oauth.private_key``
     - Pour OAuth 1.0a
     - Clé privée RSA (format PEM)
   * - ``oauth.secret``
     - Pour OAuth 1.0a
     - Code de vérification
   * - ``oauth.access_token``
     - Pour OAuth 1.0a
     - Jeton d'accès
   * - ``oauth2.client_id``
     - Pour OAuth 2.0
     - ID client
   * - ``oauth2.client_secret``
     - Pour OAuth 2.0
     - Secret client
   * - ``oauth2.access_token``
     - Pour OAuth 2.0
     - Jeton d'accès
   * - ``oauth2.refresh_token``
     - Non
     - Jeton d'actualisation (OAuth 2.0)
   * - ``oauth2.token_url``
     - Non
     - URL du jeton (OAuth 2.0, défaut : ``https://auth.atlassian.com/oauth/token``)
   * - ``oauth2.grant_type``
     - Non
     - Type d'autorisation (OAuth 2.0) : ``authorization_code`` (défaut) ou ``client_credentials``. Avec ``client_credentials``, seuls ``oauth2.client_id`` et ``oauth2.client_secret`` sont requis, et les jetons obtenus ne sont pas réécrits dans la configuration du magasin de données.
   * - ``basic.username``
     - Pour auth basique
     - Nom d'utilisateur
   * - ``basic.password``
     - Pour auth basique
     - Mot de passe
   * - ``pat.token``
     - Pour auth PAT
     - Jeton d'accès personnel (``auth_type=pat``, Data Center uniquement)
   * - ``user_name``
     - Pour la synchronisation des autorisations
     - Ce qui désigne un utilisateur de |Fess|. Cloud : ``email`` ou ``account_id``. Data Center : ``username`` ou ``email``. Voir « Synchronisation des autorisations (Experimental) »
   * - ``default_permissions``
     - Non
     - Synchronisation des autorisations : autorisations ajoutées à tous les documents (par exemple ``{role}admin``)
   * - ``public_permissions``
     - Non
     - Synchronisation Jira : autorisations ajoutées aux documents des tickets que tout le monde, y compris les utilisateurs anonymes, peut consulter (par exemple ``{role}guest``)
   * - ``max_permissions``
     - Non
     - Synchronisation Cloud : nombre maximal d'utilisateurs et de groupes d'un ticket avec niveau de sécurité ou d'un contenu restreint (par défaut : ``1000``)
   * - ``jira.jql``
     - Non
     - JQL (Jira uniquement, conditions de recherche avancées). Si non spécifié, tous les tickets (``created is not empty``) sont ciblés.
   * - ``jira.max_results``
     - Non
     - Nombre maximum de résultats par requête API Jira (défaut : ``50``, Jira uniquement)
   * - ``confluence.limit``
     - Non
     - Nombre maximum d'éléments par requête API Confluence (défaut : ``25``, Confluence uniquement)
   * - ``issue.jql``
     - Non
     - **Obsolète** (utilisez ``jira.jql``). Toujours pris en compte, avec un avertissement dans le journal ; si les deux sont définis, le nouveau nom est prioritaire. Sera supprimé dans la version 16.0.
   * - ``issue_max_results``
     - Non
     - **Obsolète** (utilisez ``jira.max_results``). Même traitement que ci-dessus.
   * - ``content_limit``
     - Non
     - **Obsolète** (utilisez ``confluence.limit``). Même traitement que ci-dessus.
   * - ``ignore_error``
     - Non
     - Continuer le traitement en cas d'erreur (défaut : ``true``)
   * - ``include_pattern``
     - Non
     - Modèle d'inclusion d'URL (regex)
   * - ``exclude_pattern``
     - Non
     - Modèle d'exclusion d'URL (regex)
   * - ``number_of_threads``
     - Non
     - Nombre de threads pour le traitement parallèle (défaut : ``1``)
   * - ``proxy_host``
     - Non
     - Nom d'hôte du proxy HTTP
   * - ``proxy_port``
     - Non
     - Numéro de port du proxy HTTP
   * - ``connection_timeout``
     - Non
     - Délai d'attente de connexion HTTP (millisecondes, défaut : ``20000``)
   * - ``read_timeout``
     - Non
     - Délai d'attente de lecture HTTP (millisecondes, défaut : ``60000``)
   * - ``read_interval``
     - Non
     - Intervalle minimal entre les requêtes API (en millisecondes, défaut : ``0``). L'intervalle est partagé par tous les threads ; il est donc conservé même si ``number_of_threads`` est supérieur à ``1``.

Configuration du script
-----------------------

Pour Jira
~~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

Champs disponibles :

- ``issue.view_url`` - URL du ticket
- ``issue.summary`` - Résumé du ticket
- ``issue.description`` - Description du ticket
- ``issue.comments`` - Commentaires du ticket
- ``issue.last_modified`` - Date de dernière modification
- ``issue.roles`` - Rôles de ceux qui peuvent lire le ticket (voir « Synchronisation des autorisations (Experimental) »)

Pour Confluence
~~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

Champs disponibles :

- ``content.view_url`` - URL de la page
- ``content.title`` - Titre de la page
- ``content.body`` - Corps de la page
- ``content.comments`` - Commentaires de la page
- ``content.last_modified`` - Date de dernière modification
- ``content.roles`` - Rôles de ceux qui peuvent lire le contenu (Cloud uniquement ; voir « Synchronisation des autorisations (Experimental) »)

.. note::
   Le connecteur Confluence récupère à la fois les pages normales (page) et les articles de blog (blogpost).

Synchronisation des autorisations (Experimental)
================================================

``JiraDataStore`` peut donner à chaque document les autorisations de son ticket, et ``ConfluenceDataStore`` les autorisations de consultation de sa page ou de son billet de blog.
Elle s'active lorsqu'un script fait référence à ``issue.roles`` ou ``content.roles`` ; aucun paramètre ne sert à l'activer.
Sans cette référence, le comportement est inchangé.
La synchronisation Confluence ne fonctionne que sur Cloud : sur Data Center, une exploration dont le script utilise ``content.roles`` échoue.

Paramètres :

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

Script (pour Jira ; pour Confluence, ``role=content.roles``) :

::

    role=issue.roles

``public_permissions`` n'est utilisé que par Jira.

.. warning::

   Supprimez ``{role}guest`` du champ « Autorisations » de la configuration du magasin de données. Une nouvelle configuration en est préremplie ;
   si vous le conservez, tous les tickets et contenus apparaissent aussi dans les recherches des utilisateurs non connectés.

``default_permissions`` et la valeur du champ « Autorisations » sont ajoutés aux autorisations de la source.
Les noms de groupe sont repris tels qu'ils sont dans Atlassian : les utilisateurs de |Fess| doivent donc avoir des groupes de mêmes noms (issus de LDAP ou d'un fournisseur SSO, par exemple).
Atlassian Cloud masque souvent les adresses e-mail. Avec ``user_name=email``, un utilisateur dont l'adresse ne peut pas être lue est ignoré et journalisé ;
``account_id`` n'en dépend pas.

Les autorisations sont celles du moment de l'exploration ; explorez régulièrement pour appliquer les changements.
Lorsqu'un script utilise les rôles, ``keep_expires_docs=false`` s'applique sauf si vous définissez ce paramètre, et une exploration réussie
supprime les documents qu'elle n'a pas lus.

Autorisations Jira
------------------

``issue.roles`` contient ceux qui ont **Parcourir les projets** (Browse Projects) dans le schéma d'autorisations du projet.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Détenteur
     - Ajouté au document
   * - Groupe
     - Le groupe
   * - Utilisateur, responsable de projet, rapporteur, responsable actuel du ticket
     - L'utilisateur
   * - Rôle de projet
     - Les utilisateurs et groupes du rôle dans le projet
   * - Accès à une application
     - Les groupes de l'application, ou de toutes les applications pour « tout utilisateur connecté »
   * - Tout le monde (anyone)
     - ``public_permissions``
   * - Champ personnalisé, client d'un projet de service (portail)
     - Rien

Sur Cloud, un ticket ayant un niveau de sécurité peut être lu par ceux qui peuvent à la fois parcourir le projet et figurent dans le niveau.
Le document reçoit les groupes nommés par les deux, et les utilisateurs présents dans les deux une fois les groupes développés en leurs membres.
``public_permissions`` n'est ajouté que lorsque tout le monde peut faire les deux.
Les membres d'un groupe présent dans les deux sont aussi listés comme utilisateurs ; un grand groupe peut donc dépasser ``max_permissions``.
Un ticket au-delà de ``max_permissions``, ou dont le niveau est masqué à l'utilisateur d'exploration, est traité comme un ticket aux autorisations illisibles.

Ne sont pas indexés, et sont supprimés si une exploration précédente les avait indexés :

- Sur Data Center, les tickets ayant un niveau de sécurité
- Les tickets des projets gérés par l'équipe (next-gen), dont les autorisations ne peuvent pas être lues. Chaque projet est journalisé une fois
- Les tickets que personne ne peut lire, lorsque ``default_permissions`` et le champ « Autorisations » sont vides

Lorsque Jira refuse les autorisations d'un projet ou d'un ticket (403 ou 404, par exemple) ou renvoie une réponse inattendue, ses documents ne reçoivent que ``default_permissions`` et ne sont pas indexés s'il est vide.
Un échec passager (erreur réseau, ou 401, 408, 429 ou 5xx après les nouvelles tentatives) ainsi qu'une liste tronquée de tickets, de membres de groupe ou de membres d'un niveau de sécurité font échouer l'exploration, de sorte qu'aucun document n'est supprimé pour cette raison.
Les commentaires restreints à un groupe ou un rôle, et les commentaires internes des projets de service, ne figurent pas dans ``issue.comments``.
Sur Data Center, un commentaire d'un projet de service n'est inclus que s'il est marqué comme public.

L'utilisateur d'exploration doit avoir l'autorisation globale **Administrer Jira** et pouvoir consulter les tickets.
Avec OAuth 2.0, les portées ``read:jira-work``, ``read:jira-user`` et ``manage:jira-configuration`` sont nécessaires.
L'exploration échoue avant tout enregistrement lorsque les points de terminaison des autorisations sont interdits ou que les membres d'un niveau de sécurité ne peuvent pas être lus.

Autorisations Confluence (Cloud)
--------------------------------

Un contenu peut être lu par ceux qui peuvent consulter son espace et sont nommés par chaque restriction de consultation qui s'y applique :
la sienne et, pour une page, celles de toutes les pages, dossiers, tableaux blancs et bases de données au-dessus. Un billet de blog n'en hérite aucune.
Une restriction de consultation nomme ceux qui peuvent consulter et ceux qui peuvent modifier ; une restriction de modification seule ne réduit pas qui peut consulter.
Avec une seule couche limitante, le document reçoit ses utilisateurs et groupes.
Avec plusieurs, il reçoit les groupes nommés par toutes, et les utilisateurs présents dans toutes une fois les groupes développés en leurs membres.

- Seuls les utilisateurs et groupes disposant de l'autorisation d'espace de consultation sont lus. Un accès donné à autre chose, comme un rôle d'espace ou une catégorie d'utilisateurs (tous les utilisateurs sous licence, utilisateurs anonymes), n'accorde rien ; l'accès anonyme ne peut donc pas être détecté et ``public_permissions`` n'est pas utilisé.
- Lorsqu'une couche ne peut pas être lue (par exemple sous une intégration (Smart Link)), ou qu'un contenu restreint compte plus de ``max_permissions`` utilisateurs et groupes, le document ne reçoit que ``default_permissions``.
- Un contenu sans rôle n'est pas indexé, et est supprimé si une exploration précédente l'avait indexé.
- L'exploration échoue lorsqu'une liste de contenus, de restrictions, d'ancêtres, d'autorisations d'espace ou de membres de groupe est tronquée, ou lorsque la lecture d'une autorisation échoue de façon passagère (erreur réseau, ou 401, 408, 429 ou 5xx après les nouvelles tentatives), de sorte qu'aucun document n'est supprimé pour cette raison.
- Le corps et les commentaires sont produits à partir du format de stockage et non de la page rendue ; le texte que des macros comme *Include Page* et *Excerpt Include* reprennent d'autres contenus n'est donc pas indexé.
- Les commentaires ne peuvent pas être restreints individuellement ; ils sont tous inclus.

L'utilisateur d'exploration doit pouvoir consulter les espaces et contenus à indexer.
Avec OAuth 2.0, les portées suivantes sont nécessaires en plus de celles de la recherche de contenu : ``read:space:confluence``, ``read:page:confluence``,
``read:content.metadata:confluence``, ``read:folder:confluence``, ``read:whiteboard:confluence``, ``read:database:confluence``,
``read:confluence-groups`` et ``read:confluence-user``.
Lorsque les autorisations ne peuvent pas être lues du tout, l'exploration échoue avant tout enregistrement.

Configuration de l'authentification OAuth 2.0
=============================================

Pour la version Cloud (recommandé)
----------------------------------

1. Créez une application dans Atlassian Developer Console
2. Obtenez les informations d'authentification OAuth 2.0
3. Configurez les scopes nécessaires :

   - Jira : ``read:jira-work``, ``read:jira-user``
   - Confluence : ``search:confluence``, ``read:confluence-content.all``, ``read:confluence-user``
   - La synchronisation des autorisations nécessite des portées supplémentaires (voir « Synchronisation des autorisations (Experimental) »)

4. Obtenez le jeton d'accès et le jeton d'actualisation

Configuration de l'authentification OAuth 1.0a
==============================================

Pour la version Server
----------------------

1. Créez un Application Link dans Jira ou Confluence
2. Générez une paire de clés RSA :

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. Enregistrez la clé publique dans l'Application Link
4. Configurez la clé privée dans les paramètres

Configuration de l'authentification basique
===========================================

Configuration simple pour la version Server
-------------------------------------------

.. warning::
   L'authentification basique n'est pas recommandée pour des raisons de sécurité. Utilisez l'authentification OAuth autant que possible.

Pour utiliser l'authentification basique :

1. Préparez un compte utilisateur avec des privilèges d'administration
2. Configurez le nom d'utilisateur et le mot de passe dans les paramètres
3. Utilisez HTTPS pour assurer une connexion sécurisée

Recherche avancée avec JQL
==========================

Filtrer les tickets Jira avec JQL
---------------------------------

Explorer uniquement les tickets correspondant à des conditions spécifiques :

::

    # Projet spécifique uniquement
    jira.jql=project = "MYPROJECT"

    # Exclure certains statuts
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # Spécifier une période
    jira.jql=updated >= -30d

    # Combinaison de conditions multiples
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

Pour plus de détails sur JQL, consultez la `documentation JQL Atlassian <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_.

Exemples d'utilisation
======================

Exploration de Jira Cloud
-------------------------

Paramètres :

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

Script :

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\nCommentaires:\n" + issue.comments
    last_modified=issue.last_modified

Exploration de Confluence Server
--------------------------------

Paramètres :

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

Script :

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\nCommentaires:\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

Dépannage
=========

Erreur d'authentification
-------------------------

**Symptôme** : ``401 Unauthorized`` ou ``403 Forbidden``

**Points à vérifier** :

1. Vérifiez que les informations d'authentification sont correctes
2. Pour la version Cloud, vérifiez que les scopes appropriés sont configurés
3. Pour la version Server, vérifiez que l'utilisateur dispose des autorisations appropriées
4. Pour OAuth 2.0, vérifiez la date d'expiration du jeton

Erreur de connexion
-------------------

**Symptôme** : ``Connection refused`` ou dépassement du délai d'attente de connexion

**Points à vérifier** :

1. Vérifiez que l'URL ``home`` est correcte
2. Vérifiez les paramètres du pare-feu
3. Vérifiez que l'instance Atlassian est en cours d'exécution
4. Vérifiez que le paramètre ``deployment`` est correctement configuré (ou, s'il est omis, que le nom d'hôte de ``home`` correspond à l'environnement)

Impossible de récupérer les données
-----------------------------------

**Symptôme** : L'exploration réussit mais aucun document n'est récupéré

**Points à vérifier** :

1. Vérifiez que le JQL n'est pas trop restrictif
2. Vérifiez que l'utilisateur a des droits de lecture sur les projets/espaces
3. Vérifiez la configuration du script
4. Vérifiez les erreurs dans les journaux

Actualisation du jeton OAuth 2.0
-----------------------------------

**Symptôme** : Des erreurs d'authentification se produisent après un certain temps

**Solution** :

Les jetons d'accès OAuth 2.0 ont une date d'expiration. Configurez le jeton d'actualisation pour permettre le renouvellement automatique :

::

    oauth2.refresh_token=your_refresh_token

Lors du renouvellement des jetons, le nouveau jeton d'accès et le nouveau jeton d'actualisation sont automatiquement enregistrés dans la configuration du magasin de données, de sorte que les explorations suivantes utilisent les jetons mis à jour (aucune mise à jour manuelle n'est nécessaire).

Informations de référence
=========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`ds-database` - Connecteur base de données
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- `Atlassian Developer <https://developer.atlassian.com/>`_
