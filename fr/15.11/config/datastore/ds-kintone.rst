==================================
Connecteur kintone
==================================

Aperçu
======

Le connecteur kintone fournit la fonctionnalité permettant de récupérer les enregistrements des applications kintone et de les enregistrer dans l'index |Fess|.
Il se connecte avec le nom de connexion et le mot de passe d'un utilisateur kintone.
Chaque document peut être limité de façon que seuls les utilisateurs qui peuvent le consulter dans kintone le trouvent (voir « Autorisations » ci-dessous).

Cette fonctionnalité nécessite le plugin ``fess-ds-kintone``.

.. note::

   Ce plugin est récent et considéré comme expérimental (Experimental). Ses paramètres et son comportement pourront changer. Signalez les problèmes et proposez des fonctionnalités dans les `GitHub Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__ du dépôt.

Contenu pris en charge
======================

Un document est créé pour chaque enregistrement des applications indiquées. Il est composé des champs de l'enregistrement, y compris les champs contenus dans les tableaux. Le texte enrichi est indexé sans sa mise en forme, et un champ de fichiers par les noms de ses fichiers.

Les commentaires des enregistrements, le contenu des fichiers joints, les listes d'enregistrements liés et les fils de discussion des espaces ne sont pas indexés.

Chaque exploration est une exploration complète.

Prérequis
=========

1. |Fess| 15.11 ou une version ultérieure est requis
2. L'installation du plugin est requise
3. Un utilisateur kintone pour l'exploration, pouvant utiliser l'authentification par mot de passe, est requis

Installation du plugin
----------------------

Installez-le depuis « Système » → « Plugins » dans l'écran d'administration, ou exécutez ``bin/fess-setup install plugin fess-ds-kintone`` puis redémarrez |Fess|. Voir :doc:`../../admin/plugin-guide` pour plus de détails.

Configuration côté kintone
--------------------------

Créez un utilisateur pour l'exploration et accordez-lui ce qui suit :

- le droit de consulter tous les enregistrements et champs de chaque application à indexer
- si vous utilisez ``kintone.roles``, le droit de gérer chacune de ces applications (nécessaire pour lire leurs autorisations)
- l'appartenance à chaque espace privé qui contient l'une des applications

.. warning::

   Un tel utilisateur est un compte puissant. Ce plugin ne fait que lire.

Notez les points suivants concernant l'authentification :

- L'authentification par mot de passe ne fonctionne pas pour un utilisateur avec l'authentification à deux facteurs
- Lorsque cybozu.com n'autorise la connexion que par SAML, seuls les administrateurs cybozu.com peuvent utiliser l'authentification par mot de passe
- L'authentification Basic et les certificats clients ne sont pas pris en charge
- Une restriction par adresse IP doit autoriser le serveur |Fess|

``password`` est chiffré lors de l'enregistrement et n'est pas transmis au script.

Configuration
=============

Configurez dans l'écran d'administration via « Robot d'exploration » → « Magasin de données » → « Créer un nouveau ».

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Exemple
   * - Nom
     - Company kintone
   * - Nom du gestionnaire
     - KintoneDataStore
   * - Autorisations
     - (laissez vide si vous utilisez ``role=kintone.roles`` ; voir « Autorisations »)
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

::

    url=https://example.cybozu.com
    login_name=fess-crawler
    password=********
    apps=1,2
    user_name=code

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
     - URL de votre domaine kintone (``http`` ou ``https``). Elle sert aussi de base aux URL des documents
   * - ``login_name``
     - Oui
     - Nom de connexion de l'utilisateur qui explore
   * - ``password``
     - Oui
     - Mot de passe de cet utilisateur
   * - ``apps``
     - Oui
     - Liste d'ID d'applications séparés par des virgules : le nombre présent dans l'URL d'une application, ``/k/<ID de l'application>/``
   * - ``user_name``
     - Conditionnel
     - Le type de nom qui correspond au nom d'utilisateur |Fess| : ``code`` (le nom de connexion) ou ``email``. Requis si le script utilise ``kintone.roles``
   * - ``default_permissions``
     - Non
     - Liste d'autorisations séparées par des virgules ajoutées à ``kintone.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``max_retry_count``
     - Non
     - Nombre de nouvelles tentatives pour HTTP 429, 5xx et les échecs de connexion (par défaut : ``3``)
   * - ``connection_timeout``
     - Non
     - Délai de connexion (millisecondes ; par défaut : ``10000``)
   * - ``read_timeout``
     - Non
     - Délai de lecture (millisecondes ; par défaut : ``30000``)

.. note::

   L'exploration échoue si ``url``, ``login_name``, ``password``, ``apps``, ``user_name``, une valeur numérique ou une spécification d'autorisation est invalide.

Configuration du script
-----------------------

::

    url=kintone.url
    title=kintone.title
    content=kintone.content
    digest=kintone.content
    last_modified=kintone.updated
    role=kintone.roles

Champs disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Champ
     - Description
   * - ``kintone.url``
     - URL de l'enregistrement
   * - ``kintone.title``
     - Valeur du champ titre de l'application, ou ``<nom de l'application> #<ID de l'enregistrement>``
   * - ``kintone.content``
     - Valeurs des champs de l'enregistrement, une par ligne
   * - ``kintone.app_id``, ``kintone.app_name``
     - ID et nom de l'application
   * - ``kintone.record_id``
     - ID de l'enregistrement
   * - ``kintone.creator``, ``kintone.modifier``
     - Noms de la personne qui a créé l'enregistrement et de celle qui l'a modifié en dernier
   * - ``kintone.created``, ``kintone.updated``
     - Dates de création et de mise à jour
   * - ``kintone.roles``
     - Les rôles de recherche (voir « Autorisations »). Défini uniquement lorsque le script y fait référence

Autorisations
=============

Relation entre le champ « Autorisations » et le script
------------------------------------------------------

Le connecteur propose sous le nom ``kintone.roles`` les personnes qui peuvent voir un document, et le script décide de l'utiliser ou non.

- Si ``role=kintone.roles`` est spécifié, les rôles d'un document sont remplacés par la valeur de ``kintone.roles``. Le connecteur inclut la valeur du champ « Autorisations » dans ``kintone.roles``, de sorte que cette valeur s'applique toujours.
- Si aucune valeur du script ne fait référence à ``kintone.roles``, un document n'a que la valeur du champ « Autorisations », et **aucune autorisation de kintone n'est lue ni appliquée**. Tous les champs de tous les enregistrements des applications indiquées sont indexés, y compris ceux des applications ayant des autorisations d'enregistrement ou de champ, et toute personne nommée par ce champ les trouve. ``user_name`` n'est pas nécessaire et ``default_permissions`` est sans effet.

``kintone.roles`` comprend les éléments suivants :

- les utilisateurs qui peuvent consulter les enregistrements de l'application (voir plus loin)
- la valeur de ``default_permissions``
- la valeur du champ « Autorisations » de la configuration du magasin de données

Il n'y a pas de rôles de groupe. Un enregistrement pour lequel cette liste est vide n'est pas indexé.

.. warning::

   Si vous utilisez ``kintone.roles``, supprimez ``{role}guest`` du champ « Autorisations ». L'écran « Créer un nouveau » préremplit ce champ avec ``{role}guest`` (le rôle accordé aux recherches anonymes, sans connexion). S'il est conservé, il est ajouté à ``kintone.roles``, et les enregistrements sont consultables par tous sans connexion. Si le champ « Autorisations » ou ``default_permissions`` contient le rôle invité, le connecteur écrit un avertissement dans le journal à chaque exploration.

Qui reçoit un rôle
------------------

- Les utilisateurs actifs qui utilisent kintone. Les utilisateurs invités et les utilisateurs suspendus ne reçoivent pas de rôle
- Autorisations d'application : la première ligne qui correspond à un utilisateur décide s'il peut consulter les enregistrements. Un utilisateur auquel aucune ligne ne correspond ne le peut pas. Sont évaluées les lignes qui désignent des utilisateurs, des groupes, tout le monde, des organisations (avec ou sans celles qui en dépendent) et le créateur de l'application
- Espaces privés : une application d'un espace privé est limitée aux membres de l'espace. Les applications des espaces invités ne sont pas prises en charge et font échouer l'exploration
- Autorisations d'enregistrement : une application qui en possède est entièrement ignorée, avec un avertissement, et ses documents des explorations précédentes sont supprimés
- Autorisations de champ : un champ avec des autorisations est omis pour tout le monde, y compris les champs d'un groupe de champs avec des autorisations

Les modifications d'autorisations prennent effet à l'exploration suivante.

Correspondance des noms d'utilisateur
-------------------------------------

``user_name`` indique quel nom d'un utilisateur kintone correspond au nom d'utilisateur |Fess|. Le nom doit correspondre, casse comprise.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nom utilisé
     - Remarques
   * - ``code``
     - Nom de connexion
     - À utiliser lorsque les utilisateurs |Fess| portent leur nom de connexion cybozu.com, par exemple à partir du même annuaire
   * - ``email``
     - Adresse e-mail de l'utilisateur
     - Un utilisateur sans adresse, ou qui la partage avec un autre utilisateur actif, ne reçoit pas de rôle

Ce que vous devez vérifier
--------------------------

L'API n'indique pas les éléments suivants au connecteur, qui ne peut donc pas les appliquer :

- **Groupes d'applications** : l'administration système de kintone peut interdire à certains utilisateurs l'usage de toutes les applications d'un groupe d'applications. N'indiquez pas une application dont le groupe d'applications refuse l'accès à quelqu'un, car ces utilisateurs trouveraient toujours ses enregistrements dans |Fess|
- **Accès entre organisations** : l'option « Block access between organizations » de cybozu.com doit être désactivée. Lorsqu'elle est activée, l'utilisateur qui explore peut ne voir qu'une partie des membres d'une organisation ou d'un groupe, et un utilisateur absent d'une ligne qui refuse l'accès pourrait être autorisé par une ligne ultérieure
- **Groupes dynamiques** : si les autorisations d'une application refusent un groupe dont les membres sont déterminés par des conditions, vérifiez que ces utilisateurs ne trouvent pas les enregistrements de l'application dans |Fess|

Contenu supprimé et accès révoqué
=================================

Lorsqu'un script utilise ``kintone.roles``, ``keep_expires_docs=false`` s'applique, sauf s'il est spécifié dans la configuration du magasin de données. Quand une exploration réussit, les documents que l'exploration n'a pas lus sont supprimés. Les anciens documents portant le rôle d'un utilisateur dont l'accès a été révoqué sont également supprimés.

Lorsque ``kintone.roles`` n'est pas utilisé, le comportement par défaut de |Fess| s'applique, et un contenu supprimé dans kintone reste consultable jusqu'à l'expiration du document (réglage « Supprimer les anciens documents » de la page Général, trois jours par défaut).

.. warning::

   Tant que les explorations échouent, les anciens documents ne sont pas supprimés et restent consultables jusqu'à leur expiration. Il en va de même pour les documents portant un accès révoqué. Surveillez « Informations système » → « URL en échec ».

Gestion des erreurs
===================

- Si une application, une autorisation, un espace, une liste d'utilisateurs ou une liste d'enregistrements ne peut pas être lue, ou si un document ne peut pas être indexé, l'exploration est considérée comme un échec et les documents des explorations précédentes ne sont pas supprimés. Le statut de la tâche du robot reste ``ok`` ; vérifiez donc « Informations système » → « URL en échec » et le journal du robot d'exploration.
- Les erreurs HTTP 429 et 5xx et les échecs de connexion donnent lieu à de nouvelles tentatives, jusqu'à ``max_retry_count`` fois. S'il y a un en-tête ``Retry-After``, le connecteur attend cette durée (600 secondes au maximum).

Limitations
===========

- Les enregistrements peuvent être trouvés par moins de personnes que dans kintone : si vous utilisez ``kintone.roles``, personne ne trouve les enregistrements d'une application ayant des autorisations d'enregistrement, ni le contenu d'un champ avec des autorisations, même les personnes que kintone autorise.
- Le compte ``Administrator`` de cybozu.com ne reçoit pas de rôle. Utilisez ``default_permissions`` pour les administrateurs.
- Il n'y a pas d'exploration incrémentale.
- kintone limite le nombre de requêtes d'API de chaque application par jour. Une exploration utilise quelques requêtes par application, plus une par tranche de 500 enregistrements.

Dépannage
=========

L'exploration échoue
--------------------

1. Vérifiez que l'utilisateur peut consulter les enregistrements et les champs des applications et, si vous utilisez ``kintone.roles``, qu'il peut les gérer
2. Vérifiez que l'utilisateur n'a pas d'authentification à deux facteurs et peut utiliser l'authentification par mot de passe
3. Vérifiez que ``apps`` ne contient aucune application d'un espace invité
4. Vérifiez que ``url`` est l'URL finale, qui ne redirige pas. Le connecteur ne suit pas les redirections HTTP

N'apparaît pas dans les résultats de recherche
----------------------------------------------

1. Si le script contient ``role=kintone.roles``, vérifiez que le nom d'utilisateur |Fess| correspond (casse comprise) au nom désigné par ``user_name``
2. Vérifiez les autorisations de l'application, et que celle-ci n'a pas d'autorisations d'enregistrement
3. En l'absence de ligne ``role=``, vérifiez que le champ « Autorisations » n'est pas vide

Informations de référence
=========================

- :doc:`ds-overview` - Vue d'ensemble des connecteurs de magasin de données
- :doc:`../../admin/dataconfig-guide` - Guide de configuration des magasins de données
- :doc:`../../admin/failureurl-guide` - URL en échec
- :doc:`../../admin/plugin-guide` - Guide de gestion des plugins
- `fess-ds-kintone <https://github.com/codelibs/fess-ds-kintone>`__
