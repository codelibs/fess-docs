==================================
Connecteur GitHub
==================================

Aperçu
======

Le connecteur GitHub fournit la fonctionnalité permettant de récupérer les issues, les pull requests et les fichiers texte des dépôts GitHub et de les enregistrer dans l'index |Fess|.
Il utilise l'API de GitHub et s'authentifie avec un jeton d'accès personnel ou une GitHub App.
Chaque document peut être limité de façon que seuls les utilisateurs qui peuvent consulter le dépôt le trouvent (voir « Autorisations » ci-dessous).

Cette fonctionnalité nécessite le plugin ``fess-ds-github``.

.. note::

   Ce plugin est récent et considéré comme expérimental (Experimental). Ses paramètres et son comportement pourront changer. Signalez les problèmes et proposez des fonctionnalités dans les `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__ du dépôt.

Contenu pris en charge
======================

- Issues (avec leurs commentaires)
- Pull requests (avec leurs commentaires et commentaires de revue)
- Fichiers texte de la branche par défaut (les extensions sont indiquées avec ``file_suffixes``)

Chaque exploration est une exploration complète.

Choisir entre ce connecteur et le connecteur Git
------------------------------------------------

:doc:`ds-git` lit également des dépôts. Les deux ne se recoupent que sur les fichiers texte de la branche par défaut.

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Élément
     - Connecteur Git
     - Connecteur GitHub
   * - Cible
     - Les fichiers de n'importe quel dépôt Git (y compris les formats binaires, via les extracteurs)
     - Les issues, pull requests, commentaires et fichiers texte de GitHub
   * - Mode de lecture
     - Clone le dépôt et lit les modifications depuis l'exploration précédente
     - Appelle l'API de GitHub et lit tout à chaque fois
   * - Autorisations
     - Indiquées dans la configuration du magasin de données
     - Peuvent être obtenues à partir des utilisateurs qui peuvent consulter le dépôt

Utilisez le connecteur Git pour le code source et les serveurs Git autres que GitHub, et le connecteur GitHub pour les issues, les pull requests et le contrôle des autorisations par dépôt. Si vous utilisez les deux sur le même dépôt, indiquez ``content=issues,pulls`` au connecteur GitHub pour que les fichiers ne soient pas indexés deux fois.

Prérequis
=========

1. |Fess| 15.11 ou une version ultérieure est requis
2. L'installation du plugin est requise
3. Des informations d'authentification GitHub sont requises (une installation de GitHub App ou un jeton d'accès personnel)

Installation du plugin
----------------------

Installez depuis l'interface d'administration via « Système » → « Plugin », ou exécutez ``bin/fess-setup install plugin fess-ds-github`` puis redémarrez |Fess|. Consultez :doc:`../../admin/plugin-guide` pour plus de détails.

Configuration côté GitHub
-------------------------

Authentifiez-vous avec l'une des méthodes suivantes. Si ``token`` est indiqué, c'est ``token`` qui est utilisé et les paramètres de la GitHub App ne sont pas utilisés.

**GitHub App**

1. Créez une GitHub App et accordez-lui, comme autorisations de dépôt, la lecture de Metadata, Contents, Issues et Pull requests. Si vous utilisez ``saml`` ou ``verified_email`` pour ``user_name``, accordez également la lecture des membres de l'Organization.
2. Installez l'App sur l'organisation ou le compte cible.
3. Indiquez l'App ID (ou le client ID), l'ID d'installation et la clé privée dans ``app_id``, ``installation_id`` et ``private_key``. La clé privée est un PEM non chiffré (PKCS#1 ou PKCS#8), indiqué sur une seule ligne en remplaçant les sauts de ligne par ``\n``.

**Jeton d'accès personnel**

Indiquez le jeton dans ``token``. Si vous utilisez ``github.roles``, le jeton doit disposer du droit de push sur le dépôt, car GitHub ne renvoie la liste des collaborateurs qu'à des informations d'authentification disposant de droits suffisants sur le dépôt. Si le jeton peut aussi accéder à des dépôts sur lesquels il ne dispose pas du droit de push, énumérez dans ``repositories`` les dépôts sur lesquels il en dispose.

``token`` et ``private_key`` sont chiffrés lors de l'enregistrement et ne sont pas transmis au script.

Configuration
=============

Configurez depuis l'interface d'administration via « Robot d'exploration » → « Magasin de données » → « Créer nouveau ».

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Exemple
   * - Nom
     - Company GitHub
   * - Nom du gestionnaire
     - GitHubDataStore
   * - Autorisations
     - (laissez vide si vous utilisez ``role=github.roles`` ; voir « Autorisations »)
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

Exemple d'authentification avec une GitHub App :

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

Exemple d'authentification avec un jeton d'accès personnel :

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

Liste des paramètres
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``token``
     - Conditionnel
     - Jeton d'accès personnel. Requis si vous n'utilisez pas de GitHub App
   * - ``app_id``
     - Conditionnel
     - App ID ou client ID de la GitHub App. Requis en l'absence de ``token``
   * - ``private_key``
     - Conditionnel
     - Clé privée de la GitHub App (PEM sur une seule ligne, avec les sauts de ligne remplacés par ``\n``). Requis en l'absence de ``token``
   * - ``installation_id``
     - Conditionnel
     - ID d'installation de la GitHub App. Requis en l'absence de ``token``
   * - ``api_url``
     - Non
     - URL de base de l'API. Pour GitHub Enterprise Server, indiquez ``https://nom-d-hôte/api/v3`` (par défaut : ``https://api.github.com``)
   * - ``repositories``
     - Non
     - Liste de ``owner/name`` à explorer, séparés par des virgules. Si vide, sont explorés tous les dépôts de l'installation avec une GitHub App, ou tous les dépôts accessibles avec le jeton dans le cas d'un jeton
   * - ``include_archived``
     - Non
     - Parmi les dépôts obtenus à partir de la liste, explorer aussi ceux qui sont archivés (par défaut : ``false``). Les dépôts indiqués dans ``repositories`` sont toujours explorés
   * - ``content``
     - Non
     - Liste séparée par des virgules de ``issues``, ``pulls`` et ``files`` (par défaut : ``issues,pulls,files``)
   * - ``file_suffixes``
     - Non
     - Liste séparée par des virgules des extensions de fichiers à indexer (insensible à la casse ; par défaut : ``.md,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - Non
     - Les fichiers dépassant ce nombre d'octets sont ignorés (par défaut : ``10485760``)
   * - ``user_name``
     - Conditionnel
     - Type de nom correspondant au nom d'utilisateur |Fess| : ``login``, ``verified_email`` ou ``saml``. Requis si le script utilise ``github.roles``
   * - ``default_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``github.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``github.roles`` pour les dépôts publics
   * - ``max_retry_count``
     - Non
     - Nombre de nouvelles tentatives en cas d'échec de connexion et de HTTP 5xx (par défaut : ``3``)
   * - ``max_rate_limit_wait``
     - Non
     - Limite de la durée totale d'attente de la levée de la limite de débit au cours d'une exploration (en secondes, par défaut : ``14400``)
   * - ``connection_timeout``
     - Non
     - Délai de connexion (en millisecondes, par défaut : ``10000``)
   * - ``read_timeout``
     - Non
     - Délai de lecture (en millisecondes, par défaut : ``30000``)

.. note::

   L'exploration échoue si ``content``, ``repositories``, ``user_name``, une valeur numérique ou une autorisation est invalide.

Configuration du script
-----------------------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

Champs disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Champ
     - Types
     - Description
   * - ``github.type``
     - tous
     - ``issue``, ``pull_request`` ou ``file``
   * - ``github.repository``
     - tous
     - ``owner/name``
   * - ``github.url``
     - tous
     - URL de la page sur GitHub (pour un fichier, l'URL ``/blob/`` de la branche par défaut)
   * - ``github.title``
     - tous
     - Le titre pour les issues et les pull requests, le chemin pour les fichiers
   * - ``github.content``
     - tous
     - Pour les issues et les pull requests, le corps et les commentaires (les pull requests incluent aussi les commentaires de revue) ; pour les fichiers, le contenu
   * - ``github.number``, ``github.author``, ``github.labels``, ``github.state``
     - issue, pull request
     - Numéro, nom de connexion de l'auteur, liste des noms de labels, état
   * - ``github.created``, ``github.updated``
     - issue, pull request
     - Dates de création et de mise à jour. Les fichiers n'ont pas de valeur
   * - ``github.path``
     - fichier
     - Chemin dans le dépôt
   * - ``github.roles``
     - tous
     - Les rôles de recherche (voir « Autorisations »). Définis uniquement lorsque le script y fait référence

Autorisations
=============

Relation entre le champ « Autorisations » et le script
------------------------------------------------------

- Si le script ne contient pas de ligne ``role=``, les rôles d'un document sont uniquement la valeur du champ « Autorisations » de la configuration du magasin de données. Les collaborateurs ne sont pas récupérés, ``user_name`` n'est pas nécessaire, et ``default_permissions`` et ``public_permissions`` sont sans effet. Le contenu des dépôts privés peut lui aussi être trouvé par les utilisateurs indiqués dans le champ « Autorisations ».
- Si ``role=github.roles`` est indiqué, les rôles d'un document sont remplacés par la valeur de ``github.roles``. Comme le connecteur inclut la valeur du champ « Autorisations » dans ``github.roles``, la valeur du champ « Autorisations » continue de s'appliquer.
- Un document sans aucun rôle n'apparaît pas dans les recherches.

``github.roles`` contient les éléments suivants :

- les collaborateurs qui peuvent lire le dépôt (y compris l'accès via une équipe, via l'autorisation de base de l'Organization et en tant que propriétaire)
- la valeur de ``default_permissions``
- la valeur du champ « Autorisations » de la configuration du magasin de données
- pour un dépôt public, la valeur de ``public_permissions``

Il n'y a pas de rôles d'équipe ni de groupe.

.. warning::

   Si vous utilisez ``github.roles``, supprimez ``{role}guest`` du champ « Autorisations ». L'écran de création préremplit ce champ avec ``{role}guest`` (le rôle attribué aux utilisateurs de recherche anonymes, non connectés). S'il est conservé, il est ajouté à ``github.roles``, et le contenu privé devient lui aussi consultable sans connexion. Si le champ « Autorisations » ou ``default_permissions`` contient le rôle invité, le connecteur consigne un avertissement dans le journal à chaque exploration.

Correspondance des noms d'utilisateur
-------------------------------------

``user_name`` indique quel nom d'un utilisateur GitHub correspond au nom d'utilisateur |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nom utilisé
     - Remarque
   * - ``saml``
     - NameID de l'identité SAML dans l'Organization
     - L'Organization doit utiliser l'authentification unique SAML
   * - ``verified_email``
     - Adresses e-mail dans les domaines vérifiés par l'Organization
     - Seuls les membres de l'Organization sont concernés. Les collaborateurs externes ne reçoivent pas de rôle
   * - ``login``
     - Nom de connexion GitHub
     - À n'utiliser que dans les environnements où les noms de connexion sont attribués par l'annuaire (Enterprise Managed Users, GitHub Enterprise Server). Ailleurs, chacun choisit son nom de connexion, qui peut donc correspondre au nom d'une autre personne dans |Fess|

``saml`` et ``verified_email`` concernent les dépôts détenus par une Organization.

Les noms sont utilisés tels que GitHub les renvoie. |Fess| compare les rôles en tenant compte de la casse ; le nom doit donc correspondre au nom d'utilisateur |Fess|, majuscules et minuscules comprises. Les collaborateurs sans nom et ceux dont le nom ne peut pas servir de rôle (le nom de l'utilisateur invité, par exemple) sont exclus et consignés dans le journal.

Dépôts publics
--------------

Indiquez dans ``public_permissions``, et non dans ``default_permissions``, les autorisations que vous voulez accorder uniquement pour les dépôts publics. Les dépôts ``internal`` sont traités comme des dépôts privés.

``{role}guest`` ne s'applique qu'aux recherches anonymes : un utilisateur |Fess| connecté n'a pas le rôle invité. Pour que les utilisateurs connectés voient aussi les dépôts publics, ajoutez à ``public_permissions`` une autorisation que tout le monde possède (par exemple ``{role}guest,{group}staff``).

Contenu supprimé et accès révoqué
=================================

Si le script utilise ``github.roles``, ``keep_expires_docs=false`` s'applique, sauf indication contraire dans la configuration du magasin de données. Lorsqu'une exploration réussit, les documents que cette exploration n'a pas lus sont supprimés. Les anciens documents portant le rôle d'un utilisateur dont l'accès a été révoqué sont eux aussi supprimés.

Si vous n'utilisez pas ``github.roles``, c'est le comportement par défaut de |Fess| qui s'applique : le contenu supprimé dans GitHub reste consultable jusqu'à l'expiration du document (le paramètre « Supprimer les anciens documents » de Général, trois jours par défaut).

.. warning::

   Tant que l'exploration échoue, les anciens documents ne sont pas supprimés et restent consultables jusqu'à leur expiration. Il en va de même pour les documents portant des droits d'accès révoqués. Surveillez « Informations système » → « URL d'échec ».

Gestion des erreurs
===================

- En cas d'échec, par exemple lors de la récupération de la liste des dépôts, des autorisations ou des fichiers, le traitement de ce dépôt est abandonné et l'exploration passe au dépôt suivant. Si un document ne peut pas être indexé, elle passe au document suivant.
- S'il y a ne serait-ce qu'un échec, l'exploration est finalement considérée comme échouée et les documents des explorations précédentes ne sont pas supprimés. La tâche d'exploration elle-même reste à l'état ``ok`` ; consultez donc « Informations système » → « URL d'échec » et le journal du robot d'exploration.
- Lorsque la limite de débit de GitHub est atteinte, le connecteur attend qu'elle soit levée. Il échoue si la durée totale d'attente dépasse ``max_rate_limit_wait``.
- Chaque fichier nécessite une requête. Si les explorations d'un grand environnement échouent à cause de la limite de débit, augmentez ``max_rate_limit_wait`` ou restreignez la cible avec ``repositories``, ``content`` et ``file_suffixes``.
- Les dépôts dont les issues sont désactivées et les dépôts vides ne constituent pas des échecs.

Limitations
===========

- Il n'y a pas d'exploration incrémentale. Les commentaires d'un dépôt sont conservés en mémoire pendant l'exploration de ce dépôt.
- Les Discussions, le Wiki, les pièces jointes, l'historique des fichiers et les branches autres que la branche par défaut ne sont pas indexés.
- Le commentaire de synthèse écrit dans le corps d'une revue de pull request n'est pas indexé (les commentaires de revue sur les lignes le sont).
- Les liens symboliques, les sous-modules et les fichiers non textuels (ceux qui contiennent le caractère NUL) ne sont pas indexés. Les fichiers sont lus en UTF-8.

Dépannage
=========

L'exploration échoue au démarrage
---------------------------------

1. Vérifiez que ``token``, ou bien les trois paramètres ``app_id``, ``private_key`` et ``installation_id``, sont indiqués
2. Vérifiez que ``private_key`` est un PEM non chiffré et que les sauts de ligne sont remplacés par ``\n``
3. Si vous avez indiqué ``role=github.roles``, vérifiez que ``user_name`` est indiqué

Un dépôt échoue
---------------

1. Vérifiez que les informations d'authentification donnent accès à ce dépôt et disposent des autorisations requises
2. Vérifiez que le dépôt n'a pas été renommé. Le connecteur ne suit pas les redirections HTTP ; indiquez donc le nom actuel
3. Avec ``user_name=saml``, vérifiez que la configuration SAML de l'Organization est accessible avec les informations d'authentification

N'apparaît pas dans les résultats de recherche
----------------------------------------------

1. Si le script contient ``role=github.roles``, vérifiez que le nom d'utilisateur |Fess| correspond au nom (casse comprise) désigné par ``user_name``
2. Vérifiez dans le journal qu'un collaborateur n'a pas été exclu parce qu'il n'a pas de nom
3. En l'absence de ligne ``role=``, vérifiez que le champ « Autorisations » n'est pas vide

Informations de référence
=========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`ds-git` - Connecteur Git
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- :doc:`../../admin/failureurl-guide` - URL en échec
- :doc:`../../admin/plugin-guide` - Guide de gestion des plugins
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
