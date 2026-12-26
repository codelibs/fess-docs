==================================
Connecteur GitLab
==================================

Aperçu
======

Le connecteur GitLab fournit la fonctionnalité permettant de récupérer les issues, les merge requests, les fichiers texte et les pages Wiki de projet d'un GitLab auto-géré et de les enregistrer dans l'index |Fess|.
Il s'authentifie avec un jeton d'accès.
Chaque document peut être limité de façon que seuls les membres qui peuvent le consulter dans son projet le trouvent (voir « Autorisations » ci-dessous).

Cette fonctionnalité nécessite le plugin ``fess-ds-gitlab``.

.. note::

   Ce plugin est récent et considéré comme expérimental (Experimental). Ses paramètres et son comportement pourront changer. Signalez les problèmes et proposez des fonctionnalités dans les `GitHub Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__ du dépôt.

Contenu pris en charge
======================

- Issues, incidents et tâches (avec la description et les commentaires)
- Merge requests (avec la description et les commentaires)
- Fichiers texte de la branche par défaut (les extensions sont indiquées avec ``file_suffixes``)
- Pages Wiki de projet

Les fonctionnalités désactivées dans un projet ne sont pas lues. Les projets archivés sont également indexés. Les issues confidentielles, les notes internes, les notes système (par exemple « a modifié le titre ») et le contenu écrit par des utilisateurs bannis (banned) ne sont pas indexés.

Chaque exploration est une exploration complète.

Prérequis
=========

1. |Fess| 15.11 ou une version ultérieure est requis
2. L'installation du plugin est requise
3. Un jeton d'accès GitLab est requis

Installation du plugin
----------------------

Installez depuis l'interface d'administration via « Système » → « Plugin », ou exécutez ``bin/fess-setup install plugin fess-ds-gitlab`` puis redémarrez |Fess|. Consultez :doc:`../../admin/plugin-guide` pour plus de détails.

Configuration côté GitLab
-------------------------

Créez un jeton d'accès avec la portée ``read_api``. Seul le jeton d'un administrateur renvoie les adresses e-mail des utilisateurs ; un jeton d'administrateur est donc nécessaire si vous utilisez ``user_name=email``. Si vous utilisez un jeton d'administrateur dans un environnement où l'Admin Mode est activé, la portée ``admin_mode`` est également nécessaire.

.. warning::

   Le jeton permet de lire tout le contenu auquel son propriétaire a accès.

Si vous n'utilisez pas ``user_name=email``, le connecteur fonctionne aussi avec un autre compte qui est au moins Reporter dans chacun des projets à explorer. Dans ce cas, indiquez les cibles dans ``projects``. Si le jeton ne peut pas lire les issues d'un projet, l'exploration échoue.

``token`` est chiffré lors de l'enregistrement et n'est pas transmis au script.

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
     - Company GitLab
   * - Nom du gestionnaire
     - GitLabDataStore
   * - Autorisations
     - (laissez vide si vous utilisez ``role=gitlab.roles`` ; voir « Autorisations »)
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

::

    url=https://gitlab.example.com
    token=glpat-********************
    user_name=username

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
     - URL de GitLab (``http`` ou ``https``). Si GitLab est exploité sous un sous-chemin, incluez aussi le sous-chemin
   * - ``token``
     - Oui
     - Jeton d'accès
   * - ``projects``
     - Non
     - Liste séparée par des virgules de chemins complets de projets, tels que ``group/subgroup/project``. Si vide, tous les projets que le jeton peut lister sont explorés. Avec un jeton qui n'est pas celui d'un administrateur, cela inclut aussi les projets publics et internes dont le compte n'est pas membre
   * - ``content``
     - Non
     - Liste séparée par des virgules de ``issues``, ``merge_requests``, ``files`` et ``wiki`` (par défaut : tous)
   * - ``file_suffixes``
     - Non
     - Liste séparée par des virgules des extensions de fichiers à indexer (insensible à la casse ; par défaut : ``.md,.markdown,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - Non
     - Les fichiers dépassant ce nombre d'octets sont ignorés (par défaut : ``10485760``)
   * - ``user_name``
     - Conditionnel
     - Type de nom correspondant au nom d'utilisateur |Fess| : ``username`` ou ``email``. Requis si le script utilise ``gitlab.roles``
   * - ``default_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``gitlab.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``gitlab.roles`` pour le contenu des projets publics que tout le monde peut consulter
   * - ``internal_permissions``
     - Non
     - Liste séparée par des virgules d'autorisations ajoutées à ``gitlab.roles`` pour le contenu des projets internes (internal) que tous les utilisateurs connectés peuvent consulter. Le rôle invité ne peut pas être indiqué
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

   L'exploration échoue si ``url``, ``token``, ``content``, ``projects``, ``user_name``, une valeur numérique ou une autorisation est invalide.

Configuration du script
-----------------------

::

    url=gitlab.url
    title=gitlab.title
    content=gitlab.content
    digest=gitlab.content
    last_modified=gitlab.updated
    role=gitlab.roles

Champs disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Champ
     - Types
     - Description
   * - ``gitlab.type``
     - tous
     - ``issue``, ``merge_request``, ``file`` ou ``wiki``
   * - ``gitlab.project``
     - tous
     - Chemin complet du projet
   * - ``gitlab.url``
     - tous
     - URL de la page sur GitLab
   * - ``gitlab.title``
     - tous
     - Le titre pour les issues, les merge requests et les pages Wiki, le chemin pour les fichiers
   * - ``gitlab.content``
     - tous
     - La description et les commentaires, le contenu du fichier ou le texte du Wiki
   * - ``gitlab.path``
     - fichier
     - Chemin dans le dépôt
   * - ``gitlab.number``, ``gitlab.author``, ``gitlab.labels``, ``gitlab.state``
     - issue, merge request
     - Numéro dans le projet, nom d'utilisateur de l'auteur, liste des noms de labels, état
   * - ``gitlab.created``, ``gitlab.updated``
     - issue, merge request
     - Dates de création et de mise à jour. Les fichiers et les pages Wiki n'ont pas de valeur
   * - ``gitlab.roles``
     - tous
     - Les rôles de recherche (voir « Autorisations »). Définis uniquement lorsque le script y fait référence

Autorisations
=============

Relation entre le champ « Autorisations » et le script
------------------------------------------------------

- Si le script ne contient pas de ligne ``role=``, les rôles d'un document sont uniquement la valeur du champ « Autorisations » de la configuration du magasin de données. Les membres ne sont pas récupérés, ``user_name`` n'est pas nécessaire, et ``default_permissions``, ``public_permissions`` et ``internal_permissions`` sont sans effet. Le contenu des projets privés peut lui aussi être trouvé par les utilisateurs indiqués dans le champ « Autorisations ».
- Si ``role=gitlab.roles`` est indiqué, les rôles d'un document sont remplacés par la valeur de ``gitlab.roles``. Comme le connecteur inclut la valeur du champ « Autorisations » dans ``gitlab.roles``, la valeur du champ « Autorisations » continue de s'appliquer.
- Un document sans aucun rôle n'apparaît pas dans les recherches.

``gitlab.roles`` contient les éléments suivants :

- parmi les membres du projet du document (directs, via un groupe ou via un groupe invité), les utilisateurs qui remplissent les conditions du tableau ci-dessous
- la valeur de ``default_permissions``
- la valeur du champ « Autorisations » de la configuration du magasin de données
- pour un projet public ou interne, la valeur de ``public_permissions`` ou de ``internal_permissions``

Il n'y a pas de rôles de groupe.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Document
     - Membres qui reçoivent un rôle
   * - Issue, page Wiki
     - Guest ou supérieur
   * - Merge request, fichier
     - Reporter ou supérieur

Cette condition est la même pour tous les projets, privés, internes ou publics. Les utilisateurs bloqués, désactivés, bannis ou verrouillés, ainsi que les appartenances dont la date d'expiration est le jour même ou antérieure, ne reçoivent pas de rôle.

Si vous utilisez ``gitlab.roles``, les types de contenu que personne ne peut consulter, ni parmi les membres ni parmi les autorisations des paramètres (``default_permissions``, etc.), ne sont pas indexés, quel que soit le contenu du champ « Autorisations ».

.. warning::

   Si vous utilisez ``gitlab.roles``, supprimez ``{role}guest`` du champ « Autorisations ». L'écran de création préremplit ce champ avec ``{role}guest`` (le rôle attribué aux utilisateurs de recherche anonymes, non connectés). S'il est conservé, il est ajouté à ``gitlab.roles``, et le contenu privé devient lui aussi consultable sans connexion. Si le champ « Autorisations » ou ``default_permissions`` contient le rôle invité, le connecteur consigne un avertissement dans le journal à chaque exploration.

Correspondance des noms d'utilisateur
-------------------------------------

``user_name`` indique quel nom d'un utilisateur GitLab correspond au nom d'utilisateur |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nom utilisé
     - Remarque
   * - ``email``
     - Adresse e-mail principale du compte
     - Un jeton d'administrateur est nécessaire. Les comptes non confirmés (confirm) ne reçoivent pas de rôle. Vérifiez que GitLab rend obligatoire la confirmation des adresses e-mail
   * - ``username``
     - Nom d'utilisateur GitLab
     - À n'utiliser que dans les environnements où les comptes GitLab et |Fess| sont attribués par le même annuaire. Si chacun peut choisir son nom d'utilisateur, celui-ci peut correspondre au nom d'une autre personne dans |Fess|

Les noms sont utilisés tels que GitLab les renvoie. |Fess| compare les rôles en tenant compte de la casse ; le nom doit donc correspondre au nom d'utilisateur |Fess|, majuscules et minuscules comprises. Les utilisateurs dont le nom correspond au nom de l'utilisateur invité de |Fess| (``guest``) ou contient une barre oblique inverse ne reçoivent pas de rôle.

Projets publics et projets internes
-----------------------------------

Si ``public_permissions`` et ``internal_permissions`` ne sont pas indiqués, ``gitlab.roles`` désigne, même pour les projets publics ou internes, uniquement les mêmes personnes que pour un projet privé. En les indiquant, vous décidez vous-même que les destinataires indiqués peuvent consulter le projet.

- ``public_permissions`` est ajouté aux documents des projets publics. Si vous indiquez ``{role}guest``, ils apparaissent dans les recherches anonymes. Vérifiez que GitLab rend les projets publics accessibles également aux personnes non connectées.
- ``internal_permissions`` est ajouté aux documents des projets internes. N'indiquez pas d'autorisations détenues par les utilisateurs externes (external user) de GitLab. Les utilisateurs externes peuvent ne pas avoir le droit de consulter les projets internes.

Ni l'un ni l'autre n'est ajouté au contenu des fonctionnalités réglées sur « Uniquement les membres du projet ».

``{role}guest`` ne s'applique qu'aux recherches anonymes : un utilisateur |Fess| connecté n'a pas le rôle invité. Pour que les utilisateurs connectés voient aussi les projets publics, ajoutez une autorisation que tout le monde possède (par exemple ``{role}guest,{group}staff``).

Contenu supprimé et accès révoqué
=================================

Si le script utilise ``gitlab.roles``, ``keep_expires_docs=false`` s'applique, sauf indication contraire dans la configuration du magasin de données. Lorsqu'une exploration réussit, les documents que cette exploration n'a pas lus sont supprimés. Les anciens documents portant le rôle d'un utilisateur dont l'accès a été révoqué sont eux aussi supprimés. Les modifications des membres, de la visibilité et des fonctionnalités sont prises en compte à partir de l'exploration réussie suivante.

Si vous n'utilisez pas ``gitlab.roles``, c'est le comportement par défaut de |Fess| qui s'applique : le contenu supprimé dans GitLab reste consultable jusqu'à l'expiration du document (le paramètre « Supprimer les anciens documents » de Général, trois jours par défaut).

.. warning::

   Tant que l'exploration échoue, les anciens documents ne sont pas supprimés et restent consultables jusqu'à leur expiration. Il en va de même pour les documents portant des droits d'accès révoqués. Surveillez « Informations système » → « URL d'échec ».

Gestion des erreurs
===================

- En cas d'échec de lecture d'un projet, d'une liste, de membres, d'un élément ou d'un fichier, le traitement de ce projet est abandonné et l'exploration passe au projet suivant. Si un document ne peut pas être indexé, elle passe au document suivant.
- S'il y a ne serait-ce qu'un échec, l'exploration est finalement considérée comme échouée et les documents des explorations précédentes ne sont pas supprimés. La tâche d'exploration elle-même reste à l'état ``ok`` ; consultez donc « Informations système » → « URL d'échec » et le journal du robot d'exploration.
- Les HTTP 429 et 5xx ainsi que les échecs de connexion font l'objet de nouvelles tentatives, jusqu'à ``max_retry_count`` fois. Si l'en-tête ``Retry-After`` est présent, le connecteur attend la durée qu'il indique (600 secondes au maximum).

Limitations
===========

Limitations concernant les autorisations :

- Les restrictions que GitLab vérifie à chaque requête ne sont pas appliquées. Il s'agit des restrictions par adresse IP, de l'autorisation externe, de l'obligation de l'authentification unique SAML d'un groupe, de l'authentification à deux facteurs obligatoire et de l'acceptation des conditions d'utilisation. Les membres qui, à cause de celles-ci, ne peuvent pas accéder à GitLab peuvent tout de même trouver les documents. N'indexez pas les projets concernés.
- Les personnes suivantes ne peuvent pas trouver le contenu par la recherche, même si elles peuvent le consulter dans GitLab :

  - les administrateurs et les auditeurs qui ne sont pas membres (utilisez ``default_permissions``)
  - pour les merge requests et les fichiers, les Planner, ainsi que les Guest des projets publics ou internes
  - les personnes qui ne sont pas membres d'un projet public ou interne (sauf si elles sont désignées par les paramètres d'autorisations ci-dessus)
  - avec un jeton qui n'est pas celui d'un administrateur, les membres des groupes privés invités que le propriétaire du jeton ne peut pas consulter
  - les membres qui n'ont accès que par un rôle personnalisé ajoutant des autorisations à un rôle de base inférieur

Limitations concernant le contenu :

- Les Wiki de groupe, les epics, les snippets, les commentaires de commit, les releases, les pièces jointes, les pipelines, les journaux de jobs, les tickets du Service Desk, les cas de test, les branches autres que la branche par défaut, les liens symboliques et les sous-modules ne sont pas indexés. Pour les fichiers gérés par Git LFS, c'est le fichier pointeur qui est indexé. Les fichiers non textuels (ceux qui contiennent le caractère NUL) ne sont pas indexés, et les fichiers sont lus en UTF-8.
- Il n'y a pas d'exploration incrémentale. Les issues, les merge requests et les fichiers nécessitent chacun une requête ou plus.
- Si un élément est supprimé pendant la lecture d'un projet, l'exploration peut échouer ou un autre élément peut être ignoré jusqu'à l'exploration suivante.

Dépannage
=========

L'exploration échoue
--------------------

1. Vérifiez que ``url`` est l'URL finale, qui n'est pas redirigée. Le connecteur ne suit pas les redirections HTTP
2. Vérifiez que ``token`` est valide et dispose de la portée ``read_api``
3. Avec ``user_name=email``, vérifiez qu'il s'agit d'un jeton d'administrateur
4. Avec un jeton qui n'est pas celui d'un administrateur, vérifiez que son compte est au moins Reporter dans tous les projets de ``projects``

N'apparaît pas dans les résultats de recherche
----------------------------------------------

1. Si le script contient ``role=gitlab.roles``, vérifiez que le nom d'utilisateur |Fess| correspond au nom (casse comprise) désigné par ``user_name``
2. Vérifiez si le journal signale un contenu non indexé parce que personne ne peut le consulter, ou des avertissements sur des utilisateurs exclus
3. En l'absence de ligne ``role=``, vérifiez que le champ « Autorisations » n'est pas vide

Informations de référence
=========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`ds-git` - Connecteur Git
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- :doc:`../../admin/failureurl-guide` - URL en échec
- :doc:`../../admin/plugin-guide` - Guide de gestion des plugins
- `fess-ds-gitlab <https://github.com/codelibs/fess-ds-gitlab>`__
