==================================
Connecteur ServiceNow
==================================

Aperçu
======

Le connecteur ServiceNow fournit la fonctionnalité permettant de récupérer les articles publiés des bases de connaissances ServiceNow et de les enregistrer dans l'index |Fess|.
Il lit la Table API avec un jeton OAuth obtenu par le flux « client credentials ».
Chaque document peut être limité aux utilisateurs qui peuvent le lire selon les critères utilisateur (user criteria) de ServiceNow (voir « Autorisations » ci-dessous).

Cette fonctionnalité nécessite le plugin ``fess-ds-servicenow``.

.. note::

   Ce plugin est récent et considéré comme expérimental (Experimental). Ses paramètres et son comportement pourront changer. Signalez les problèmes et proposez des fonctionnalités dans les `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__ du dépôt.

.. warning::

   N'utilisez pas ce connecteur lorsque des contrôles d'accès personnalisés (ACL), des règles métier, des restrictions IP ou SSO, ou des champs personnalisés des critères utilisateur restreignent les connaissances davantage que les critères utilisateur. Ils ne sont pas visibles via l'API, et les documents pourraient donc être trouvés par des personnes qui ne peuvent pas lire les articles dans ServiceNow. Il en va de même pour une instance à séparation de domaines, sauf si l'utilisateur d'intégration voit tous les domaines.

Contenu pris en charge
======================

Un document est créé pour chaque article publié et actif, appartenant à une base de connaissances active, dont la date « Valid to » est aujourd'hui (UTC) ou ultérieure. Un article sans cette date n'est pas indexé, car ServiceNow le masque dans la recherche.

Les pièces jointes, les commentaires, les champs des modèles d'article et les blocs de connaissances ne sont pas indexés.

Chaque exploration est une exploration complète.

Prérequis
=========

1. |Fess| 15.11 ou une version ultérieure est requis
2. L'installation du plugin est requise
3. Un client OAuth et un utilisateur d'intégration dans ServiceNow sont requis

Installation du plugin
----------------------

Installez-le depuis « Système » → « Plugins » dans l'écran d'administration, ou exécutez ``bin/fess-setup install plugin fess-ds-servicenow`` puis redémarrez |Fess|. Voir :doc:`../../admin/plugin-guide` pour plus de détails.

Configuration côté ServiceNow
-----------------------------

1. Définissez la propriété système ``glide.oauth.inbound.client.credential.grant_type.enabled`` sur ``true``.
2. Créez un point de terminaison OAuth API pour les clients externes (Application Registry) et définissez comme « OAuth Application User » l'utilisateur d'intégration décrit ci-dessous. Relevez l'ID client et le secret client.
3. Si vous utilisez REST API Auth Scopes, attribuez au client une portée qui couvre la Table API.

Utilisateur d'intégration
~~~~~~~~~~~~~~~~~~~~~~~~~

Utilisez un utilisateur dédié, avec un rôle personnalisé qui accorde un accès en **lecture**, et rien d'autre, à ces tables et à leurs champs.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Table
     - Nécessaire
   * - ``kb_knowledge_base``, ``kb_knowledge``
     - Toujours
   * - ``kb_uc_can_read_mtom``, ``kb_uc_cannot_read_mtom``, ``kb_uc_cannot_contribute_mtom``, ``user_criteria``
     - Pour ``servicenow.roles``
   * - ``sys_user``, ``sys_user_group``, ``sys_user_grmember``, ``sys_user_role``, ``sys_user_has_role``
     - Pour ``servicenow.roles``
   * - ``sys_properties`` (``glide.knowman.block_access_with_no_user_criteria``)
     - Pour ``servicenow.roles``. Si elle ne peut pas être lue, une base de connaissances sans critère « Can Read » est traitée comme fermée
   * - ``m2m_kb_knowledge_to_block``
     - Pour ``servicenow.roles``, lorsque les blocs de connaissances sont actifs

L'utilisateur d'intégration doit aussi pouvoir lire tous les articles publiés des bases de connaissances explorées, par exemple en tant que membre de leur « Can Read ». (``knowledge_admin`` le permet aussi, mais accorde un accès en écriture.)

.. warning::

   L'utilisateur d'intégration doit voir toutes les lignes de ces tables. L'exploration échoue lorsqu'elle constate qu'un enregistrement ou un champ manque, mais les lignes que ServiceNow filtre avant la requête (règles métier « before query », séparation de domaines, filtrage de données) ne peuvent pas être détectées, et une ligne « Cannot Read » ou une appartenance à un groupe masquée élargirait l'accès.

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
     - Company ServiceNow
   * - Nom du gestionnaire
     - ServiceNowDataStore
   * - Autorisations
     - (laissez vide si vous utilisez ``role=servicenow.roles`` ; voir « Autorisations »)
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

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
     - URL de l'instance (``http`` ou ``https``). Elle sert aussi de base aux URL des documents
   * - ``client_id``
     - Oui
     - ID client du client OAuth
   * - ``client_secret``
     - Oui
     - Secret client. Il est chiffré lors de l'enregistrement et n'est pas transmis au script
   * - ``knowledge_bases``
     - Non
     - Liste de valeurs ``sys_id`` de bases de connaissances séparées par des virgules. Si elle est vide, toutes les bases actives sont explorées
   * - ``user_name``
     - Conditionnel
     - Le champ ServiceNow qui correspond au nom d'utilisateur |Fess| : ``user_name`` ou ``email``. Requis si le script utilise ``servicenow.roles``
   * - ``default_permissions``
     - Non
     - Liste d'autorisations séparées par des virgules ajoutées à ``servicenow.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Non
     - Liste d'autorisations séparées par des virgules pour les articles ouverts à tous dans ServiceNow, par exemple ``{role}guest``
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

   L'exploration échoue si ``url``, ``client_id``, ``client_secret``, ``knowledge_bases``, ``user_name``, une valeur numérique ou une spécification d'autorisation est invalide.

Configuration du script
-----------------------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

Champs disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Champ
     - Description
   * - ``servicenow.url``
     - URL de l'article dans ServiceNow (``kb_view.do``)
   * - ``servicenow.title``
     - Description courte
   * - ``servicenow.content``
     - Texte du corps HTML, ou texte wiki tel qu'il est écrit
   * - ``servicenow.number``
     - Numéro de l'article
   * - ``servicenow.knowledge_base``
     - Titre de la base de connaissances
   * - ``servicenow.language``
     - Langue de l'article
   * - ``servicenow.created``, ``servicenow.updated``, ``servicenow.valid_to``
     - Dates
   * - ``servicenow.roles``
     - Les rôles de recherche (voir « Autorisations »). Défini uniquement lorsque le script y fait référence

Autorisations
=============

Relation entre le champ « Autorisations » et le script
------------------------------------------------------

Le connecteur propose sous le nom ``servicenow.roles`` les personnes qui peuvent voir un document, et le script décide de l'utiliser ou non.

- Si ``role=servicenow.roles`` est spécifié, les rôles d'un document sont remplacés par la valeur de ``servicenow.roles``. Le connecteur inclut la valeur du champ « Autorisations » dans ``servicenow.roles``, de sorte que cette valeur s'applique toujours.
- Si aucune valeur du script ne fait référence à ``servicenow.roles``, un document n'a que la valeur du champ « Autorisations ». Aucun critère utilisateur n'est lu, et tous les articles publiés sont indexés, y compris ceux que ServiceNow restreint.

``servicenow.roles`` comprend les éléments suivants :

- les utilisateurs qui peuvent lire l'article (voir plus loin)
- la valeur de ``default_permissions``
- la valeur du champ « Autorisations » de la configuration du magasin de données
- la valeur de ``public_permissions``, uniquement pour un article ouvert à tous

Il n'y a pas de rôles de groupe : les groupes et les rôles ServiceNow sont développés en leurs utilisateurs. Un article pour lequel il n'y a ni lecteur, ni ``default_permissions``, ni ``public_permissions`` n'est pas indexé, même si le champ « Autorisations » a une valeur.

.. warning::

   Si vous utilisez ``servicenow.roles``, supprimez ``{role}guest`` du champ « Autorisations ». L'écran « Créer un nouveau » préremplit ce champ avec ``{role}guest`` (le rôle accordé aux recherches anonymes, sans connexion). S'il est conservé, il est ajouté à ``servicenow.roles``, et les articles restreints sont consultables par tous. Si le champ « Autorisations » ou ``default_permissions`` contient le rôle invité, le connecteur écrit un avertissement dans le journal à chaque exploration.

Qui peut lire
-------------

Les lecteurs sont les utilisateurs actifs et non verrouillés qui figurent dans les critères « Can Read » de la base de connaissances et de l'article (pour chacun, lorsqu'il y en a), et dans aucun des critères « Cannot Read » de l'un ou de l'autre, ni dans les critères « Cannot Contribute » de la base de connaissances.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Liste de critères
     - Conditions évaluées
   * - Can Read
     - Utilisateurs ; groupes (membres directs des groupes actifs) ; rôles (sauf les rôles à privilèges élevés). Un critère inactif n'accorde rien
   * - Cannot Read, Cannot Contribute
     - Utilisateurs ; groupes avec leurs sous-groupes. Les critères et les groupes inactifs comptent aussi

Une base de connaissances sans critère « Can Read » n'est ouverte à tous que lorsque ``glide.knowman.block_access_with_no_user_criteria`` vaut ``false``. Ses articles sans critère « Can Read » sont ouverts à tous et reçoivent ``public_permissions``. En définissant ``public_permissions``, vous déclarez que toutes les personnes désignées peuvent les lire. Sans lui, ils ne sont trouvés que par ``default_permissions``, ou ne sont pas indexés.

``{role}guest`` ne s'applique qu'aux recherches anonymes ; un utilisateur |Fess| connecté n'a pas le rôle invité. Pour montrer aussi les articles ouverts aux utilisateurs connectés, ajoutez une autorisation que tous possèdent (par exemple ``{role}guest,{group}staff``).

Ce qui est omis
---------------

Ce qui ne peut pas être évalué en dehors de ServiceNow est omis avec un avertissement dans le journal du robot, et l'exploration réussit. Une base de connaissances ou un article est ignoré lorsque :

- un critère comporte une condition sur l'entreprise, le lieu ou le service, est scripté ou avancé, n'a aucune condition, ou a « Match All » avec des conditions de plusieurs types
- un critère « Can Read » a « Match All » avec plusieurs valeurs dans une même condition (dans un critère « Cannot Read » ou « Cannot Contribute », chacune des valeurs refuse)
- un critère « Cannot Read » ou « Cannot Contribute » comporte une condition sur des rôles
- il appartient à un domaine autre que global

Un article est également ignoré lorsque :

- son champ « Roles » est rempli
- il a, ou a eu, des blocs de connaissances
- il est ouvert à tous mais un critère refuse certains utilisateurs

Les contributeurs, propriétaires, gestionnaires, administrateurs de connaissances et groupes propriétaires d'une base de connaissances, ainsi que les administrateurs, ne sont pas ajoutés. Utilisez ``default_permissions`` pour eux.

Correspondance des noms d'utilisateur
-------------------------------------

``user_name`` indique quel champ d'un utilisateur ServiceNow correspond au nom d'utilisateur |Fess|. Choisissez un champ dont la valeur est égale au nom de connexion dans |Fess| et que les utilisateurs ne peuvent pas modifier eux-mêmes.

La casse des noms est conservée. Un nom porté par plusieurs comptes, sans tenir compte de la casse, ne reçoit un rôle que lorsque tous ces comptes sont lecteurs. Le nom ``guest`` et les noms contenant une barre oblique inverse ne reçoivent jamais de rôle.

.. note::

   Après la première exploration, effectuez une recherche en tant qu'utilisateur à qui un article est refusé et en tant qu'utilisateur autorisé à le lire, et comparez les résultats avec ServiceNow.

Contenu supprimé et accès révoqué
=================================

Lorsqu'un script utilise ``servicenow.roles``, ``keep_expires_docs=false`` s'applique, sauf s'il est spécifié dans la configuration du magasin de données. Quand une exploration réussit, les documents que l'exploration n'a pas lus sont supprimés. Les anciens documents portant le rôle d'un utilisateur dont l'accès a été révoqué sont également supprimés. Une modification d'appartenance prend effet à la prochaine exploration réussie.

Lorsque ``servicenow.roles`` n'est pas utilisé, le comportement par défaut de |Fess| s'applique, et un contenu retiré de ServiceNow reste consultable jusqu'à l'expiration du document (réglage « Supprimer les anciens documents » de la page Général, trois jours par défaut).

.. warning::

   Tant que les explorations échouent, les anciens documents et leurs rôles ne sont pas supprimés et restent consultables jusqu'à leur expiration. Surveillez « Informations système » → « URL en échec ».

Gestion des erreurs
===================

- Lorsque le connecteur constate qu'une base de connaissances, une liste, une page, un champ ou un enregistrement référencé (comme l'utilisateur d'une appartenance à un groupe) ne peut pas être lu, ou qu'un document ne peut pas être indexé, l'exploration est considérée comme un échec et les documents des explorations précédentes ne sont pas supprimés. Le statut de la tâche du robot reste ``ok`` ; vérifiez donc « Informations système » → « URL en échec » et le journal du robot d'exploration.
- Les erreurs HTTP 429 et 5xx et les échecs de connexion donnent lieu à de nouvelles tentatives, jusqu'à ``max_retry_count`` fois. S'il y a un en-tête ``Retry-After``, le connecteur attend cette durée (600 secondes au maximum).

Limitations
===========

- Il n'y a pas d'exploration incrémentale.
- Un public nombreux implique une longue liste de rôles sur chacun de ses documents.
- Des enregistrements ajoutés ou supprimés pendant la lecture d'une table peuvent faire échouer l'exploration.

Dépannage
=========

L'exploration échoue
--------------------

1. Vérifiez ``client_id`` et ``client_secret``, et que le flux « client credentials » est activé
2. Vérifiez que l'utilisateur d'intégration peut lire les tables et champs ci-dessus ainsi que tous les articles publiés
3. Vérifiez que ``knowledge_bases`` indique les valeurs ``sys_id`` de bases de connaissances actives
4. Vérifiez que ``url`` est l'URL finale, qui ne redirige pas. Le connecteur ne suit pas les redirections HTTP

N'apparaît pas dans les résultats de recherche
----------------------------------------------

1. Recherchez dans le journal du robot les bases de connaissances et articles ignorés
2. Vérifiez que l'article est publié et actif et que sa date « Valid to » est aujourd'hui ou ultérieure
3. Si le script contient ``role=servicenow.roles``, vérifiez que le nom d'utilisateur |Fess| correspond (casse comprise) à la valeur du champ désigné par ``user_name``. Les articles ouverts à tous nécessitent ``public_permissions``
4. En l'absence de ligne ``role=``, vérifiez que le champ « Autorisations » n'est pas vide

Informations de référence
=========================

- :doc:`ds-overview` - Vue d'ensemble des connecteurs de magasin de données
- :doc:`../../admin/dataconfig-guide` - Guide de configuration des magasins de données
- :doc:`../../admin/failureurl-guide` - URL en échec
- :doc:`../../admin/plugin-guide` - Guide de gestion des plugins
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
