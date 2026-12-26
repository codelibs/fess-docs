==================================
Connecteur Redmine
==================================

Aperçu
======

Le connecteur Redmine fournit la fonctionnalité permettant de récupérer les demandes et les pages Wiki des projets Redmine et de les enregistrer dans l'index |Fess|.
Il s'authentifie avec une clé d'API de l'API REST.
Chaque document peut être limité de façon que seuls les membres qui peuvent le consulter dans son projet le trouvent (voir « Autorisations » ci-dessous).

Cette fonctionnalité nécessite le plugin ``fess-ds-redmine``.

.. note::

   Ce plugin est récent et considéré comme expérimental (Experimental). Ses paramètres et son comportement pourront changer. Signalez les problèmes et proposez des fonctionnalités dans les `GitHub Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__ du dépôt.

Contenu pris en charge
======================

- Demandes (sujet, description, notes). Les notes privées ne sont pas indexées
- Pages Wiki (le texte actuel est indexé tel quel ; les macros telles que ``{{include}}`` ne sont pas développées)

Sont concernés les projets dans lesquels le module de suivi des demandes ou le module Wiki est activé. Les projets fermés sont également indexés, mais les projets archivés ne le sont pas.

Chaque exploration est une exploration complète.

Prérequis
=========

1. |Fess| 15.11 ou une version ultérieure est requis
2. L'installation du plugin est requise
3. Il faut activer l'API REST de Redmine et disposer de la clé d'API d'un administrateur

Installation du plugin
----------------------

Installez depuis l'interface d'administration via « Système » → « Plugin », ou exécutez ``bin/fess-setup install plugin fess-ds-redmine`` puis redémarrez |Fess|. Consultez :doc:`../../admin/plugin-guide` pour plus de détails.

Configuration côté Redmine
--------------------------

1. Activez l'API REST dans « Administration » → « Configuration » → « API ».
2. Récupérez la clé d'API sur la page du compte d'un administrateur.

.. warning::

   La clé d'API d'un administrateur dispose de tous les droits de l'administrateur, y compris l'écriture. Ce plugin ne fait que lire.

``api_key`` est chiffré lors de l'enregistrement et n'est pas transmis au script.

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
     - Company Redmine
   * - Nom du gestionnaire
     - RedmineDataStore
   * - Autorisations
     - (laissez vide si vous utilisez ``role=redmine.roles`` ; voir « Autorisations »)
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

::

    url=https://redmine.example.com
    api_key=****************************************
    user_name=login

Liste des paramètres
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Paramètre
     - Requis
     - Description
   * - ``url``
     - Oui
     - URL de Redmine (``http`` ou ``https``). Si Redmine est exploité sous un sous-chemin, incluez aussi le sous-chemin. Sert également de base aux URL des documents
   * - ``api_key``
     - Oui
     - Clé d'API d'un administrateur
   * - ``projects``
     - Non
     - Liste séparée par des virgules d'identifiants de projets. Si vide, tous les projets non archivés sont explorés. Les sous-projets ne sont pas inclus automatiquement ; indiquez-les individuellement
   * - ``content``
     - Non
     - Liste séparée par des virgules de ``issues`` et ``wiki`` (par défaut : ``issues,wiki``)
   * - ``user_name``
     - Conditionnel
     - Type de nom correspondant au nom d'utilisateur |Fess| : ``login`` ou ``mail``. Requis si le script utilise ``redmine.roles``
   * - ``default_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``redmine.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``redmine.roles`` pour les projets publics
   * - ``max_retry_count``
     - Non
     - Nombre de nouvelles tentatives pour HTTP 429, 5xx et échecs de connexion (par défaut : ``3``)
   * - ``connection_timeout``
     - Non
     - Délai de connexion (en millisecondes, par défaut : ``10000``)
   * - ``read_timeout``
     - Non
     - Délai de lecture (en millisecondes, par défaut : ``30000``)

.. note::

   L'exploration échoue si ``url``, ``api_key``, ``content``, ``projects``, ``user_name``, une valeur numérique ou une autorisation est invalide.

Configuration du script
-----------------------

::

    url=redmine.url
    title=redmine.title
    content=redmine.content
    digest=redmine.content
    last_modified=redmine.updated
    role=redmine.roles

Champs disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Champ
     - Types
     - Description
   * - ``redmine.type``
     - tous
     - ``issue`` ou ``wiki``
   * - ``redmine.project``
     - tous
     - Identifiant du projet
   * - ``redmine.url``
     - tous
     - URL de la page sur Redmine
   * - ``redmine.title``
     - tous
     - Sujet de la demande ou titre de la page Wiki
   * - ``redmine.content``
     - tous
     - Pour une demande, la description et les notes ; pour une page Wiki, le texte du Wiki
   * - ``redmine.author``
     - tous
     - Nom de l'auteur
   * - ``redmine.created``, ``redmine.updated``
     - tous
     - Dates de création et de mise à jour
   * - ``redmine.number``, ``redmine.tracker``, ``redmine.state``
     - demande
     - Numéro de la demande, nom du tracker, nom du statut
   * - ``redmine.roles``
     - tous
     - Les rôles de recherche (voir « Autorisations »). Définis uniquement lorsque le script y fait référence

Autorisations
=============

Relation entre le champ « Autorisations » et le script
------------------------------------------------------

- Si le script ne contient pas de ligne ``role=``, les rôles d'un document sont uniquement la valeur du champ « Autorisations » de la configuration du magasin de données. Les membres ne sont pas récupérés, ``user_name`` n'est pas nécessaire, et ``default_permissions`` et ``public_permissions`` sont sans effet. Les demandes privées peuvent elles aussi être trouvées par les utilisateurs indiqués dans le champ « Autorisations ».
- Si ``role=redmine.roles`` est indiqué, les rôles d'un document sont remplacés par la valeur de ``redmine.roles``. Comme le connecteur inclut la valeur du champ « Autorisations » dans ``redmine.roles``, la valeur du champ « Autorisations » continue de s'appliquer.
- Un document sans aucun rôle n'apparaît pas dans les recherches.

``redmine.roles`` contient les éléments suivants :

- parmi les membres du projet du document, les utilisateurs auxquels leur rôle permet de le consulter
- la valeur de ``default_permissions``
- la valeur du champ « Autorisations » de la configuration du magasin de données
- pour un projet public, la valeur de ``public_permissions`` (voir plus loin)

Il n'y a pas de rôles de groupe.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Document
     - Membres qui reçoivent un rôle
   * - Page Wiki
     - Les membres ayant un rôle qui dispose de l'autorisation « Voir le wiki »
   * - Demande
     - Les membres ayant un rôle qui dispose de l'autorisation « Voir les demandes » et qui remplissent l'une des conditions suivantes : la visibilité du rôle est « Toutes les demandes » ; la visibilité est « Toutes les demandes non privées » et la demande n'est pas privée ; le membre est lui-même l'auteur de la demande ou la personne à qui elle est assignée ; un groupe auquel appartient le membre est assigné à la demande

Les utilisateurs verrouillés ne reçoivent pas de rôle.

.. warning::

   Si vous utilisez ``redmine.roles``, supprimez ``{role}guest`` du champ « Autorisations ». L'écran de création préremplit ce champ avec ``{role}guest`` (le rôle attribué aux utilisateurs de recherche anonymes, non connectés). S'il est conservé, il est ajouté à ``redmine.roles``, et le contenu privé, y compris les demandes privées, devient lui aussi consultable sans connexion. Si le champ « Autorisations » ou ``default_permissions`` contient le rôle invité, le connecteur consigne un avertissement dans le journal à chaque exploration.

Correspondance des noms d'utilisateur
-------------------------------------

``user_name`` indique quel nom d'un utilisateur Redmine correspond au nom d'utilisateur |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nom utilisé
     - Remarque
   * - ``mail``
     - Adresse e-mail du compte
     - À utiliser dans les environnements où les noms d'utilisateur |Fess| sont des adresses e-mail
   * - ``login``
     - Identifiant de connexion Redmine
     - À n'utiliser que dans les environnements où les comptes Redmine et |Fess| sont attribués par le même annuaire. Sur un Redmine qui autorise l'inscription par les utilisateurs eux-mêmes, chacun choisit son identifiant de connexion, qui peut donc correspondre au nom d'une autre personne dans |Fess|

Les noms sont utilisés tels que Redmine les renvoie. |Fess| compare les rôles en tenant compte de la casse ; le nom doit donc correspondre au nom d'utilisateur |Fess|, majuscules et minuscules comprises. Les utilisateurs dont le nom ne peut pas servir de rôle (le nom de l'utilisateur invité ou un nom contenant une barre oblique inverse, par exemple) sont exclus et consignés dans le journal.

Projets publics
---------------

Si ``public_permissions`` n'est pas indiqué, ``redmine.roles`` désigne, même pour les projets publics, uniquement les mêmes personnes que pour un projet non public. En l'indiquant, vous décidez vous-même que tous les destinataires indiqués peuvent consulter les demandes et le Wiki des projets publics. Le connecteur ne vérifie pas ce qu'autorisent les rôles « Non membre » et « Anonyme » de Redmine. ``public_permissions`` n'est pas ajouté aux demandes privées ni aux projets qui comptent parmi leurs membres le groupe « Non membre » ou « Anonyme ». Indiquez ici, et non dans ``default_permissions``, les autorisations que vous voulez accorder uniquement pour les projets publics.

``{role}guest`` ne s'applique qu'aux recherches anonymes : un utilisateur |Fess| connecté n'a pas le rôle invité. Pour que les utilisateurs connectés voient aussi les projets publics, ajoutez une autorisation que tout le monde possède (par exemple ``{role}guest,{group}staff``).

Contenu supprimé et accès révoqué
=================================

Si le script utilise ``redmine.roles``, ``keep_expires_docs=false`` s'applique, sauf indication contraire dans la configuration du magasin de données. Lorsqu'une exploration réussit, les documents que cette exploration n'a pas lus sont supprimés. Les anciens documents portant le rôle d'un utilisateur dont l'accès a été révoqué sont eux aussi supprimés.

Si vous n'utilisez pas ``redmine.roles``, c'est le comportement par défaut de |Fess| qui s'applique : le contenu supprimé dans Redmine reste consultable jusqu'à l'expiration du document (le paramètre « Supprimer les anciens documents » de Général, trois jours par défaut).

.. warning::

   Tant que l'exploration échoue, les anciens documents ne sont pas supprimés et restent consultables jusqu'à leur expiration. Il en va de même pour les documents portant des droits d'accès révoqués. Surveillez « Informations système » → « URL d'échec ».

Gestion des erreurs
===================

- En cas d'échec de lecture d'un projet, d'une liste, de membres, d'une demande ou d'une page Wiki, le traitement de ce projet est abandonné et l'exploration passe au projet suivant. Si un document ne peut pas être indexé, elle passe au document suivant.
- S'il y a ne serait-ce qu'un échec, l'exploration est finalement considérée comme échouée et les documents des explorations précédentes ne sont pas supprimés. La tâche d'exploration elle-même reste à l'état ``ok`` ; consultez donc « Informations système » → « URL d'échec » et le journal du robot d'exploration.
- Les HTTP 429 et 5xx ainsi que les échecs de connexion font l'objet de nouvelles tentatives, jusqu'à ``max_retry_count`` fois. Si l'en-tête ``Retry-After`` est présent, le connecteur attend la durée qu'il indique (600 secondes au maximum).

Limitations
===========

- Les restrictions par tracker des rôles ne sont pas appliquées. Un rôle qui n'affiche que les demandes de certains trackers est traité comme affichant les demandes de tous les trackers (car l'API REST ne renvoie pas cette restriction). N'indexez pas les projets concernés.
- Dans un projet public, les membres dont le rôle n'affiche qu'un périmètre plus restreint que « Non membre » voient eux aussi les documents si ``public_permissions`` désigne une autorisation que ces membres possèdent.
- Les personnes suivantes ne peuvent pas trouver le contenu par la recherche, même si elles peuvent le consulter dans Redmine : les administrateurs qui ne sont pas membres (utilisez ``default_permissions``), les non-membres qui peuvent consulter une demande en tant qu'auteur ou assigné, et les personnes qui peuvent consulter un projet par l'intermédiaire de l'appartenance du groupe « Non membre » ou « Anonyme ».
- Les champs personnalisés, les pièces jointes, les forums, les annonces, les documents, les fichiers et l'historique des pages Wiki ne sont pas indexés.
- Il n'y a pas d'exploration incrémentale. Les demandes et les pages Wiki nécessitent chacune une requête.
- Si une demande est supprimée pendant la lecture de la liste, une autre demande peut être ignorée jusqu'à l'exploration suivante. Si elle est supprimée avant d'avoir été lue, cette exploration échoue.

Dépannage
=========

L'exploration échoue
--------------------

1. Vérifiez que l'API REST de Redmine est activée et que ``api_key`` est celle d'un administrateur
2. Vérifiez que ``url`` est l'URL finale, qui n'est pas redirigée. Le connecteur ne suit pas les redirections HTTP
3. Vérifiez que ``projects`` indique des identifiants et non des noms de projets, et qu'il ne désigne pas de projet archivé

N'apparaît pas dans les résultats de recherche
----------------------------------------------

1. Si le script contient ``role=redmine.roles``, vérifiez que le nom d'utilisateur |Fess| correspond au nom (casse comprise) désigné par ``user_name``
2. Vérifiez que le rôle des membres du projet autorise la consultation
3. En l'absence de ligne ``role=``, vérifiez que le champ « Autorisations » n'est pas vide

Informations de référence
=========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- :doc:`../../admin/failureurl-guide` - URL en échec
- :doc:`../../admin/plugin-guide` - Guide de gestion des plugins
- `fess-ds-redmine <https://github.com/codelibs/fess-ds-redmine>`__
