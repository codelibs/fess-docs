========================================================================================
Prise en charge des connecteurs : autorisations, exploration incrémentale et suppression
========================================================================================

Cette page indique comment les connecteurs de magasin de données de |Fess| 15.11 traitent les autorisations de la source, l'exploration incrémentale et les suppressions.
Pour les paramètres et les conditions détaillées, suivez le nom du connecteur dans les tableaux jusqu'à sa page.

Le champ « Autorisations » et role=
===================================

- Les autorisations du champ « Autorisations » de la configuration du magasin de données deviennent celles des documents indexés par cette configuration.
  Une nouvelle configuration est préremplie avec ``{role}guest``, qui affiche les documents dans les recherches des utilisateurs non connectés.
- Pour appliquer les autorisations de la source, ajoutez au script une ligne ``role=`` (par exemple ``role=file.roles``).
  Avec ``role=``, un document reçoit la valeur de cette ligne au lieu de celle du champ « Autorisations ».
- Lorsque la colonne « Champ Autorisations » indique « Fusionné », le connecteur ajoute la valeur du champ « Autorisations » aux autorisations de la source.
  Pour restreindre uniquement selon la source, supprimez ``{role}guest``. Si vous le conservez, les documents privés à la source apparaissent aussi dans les recherches des utilisateurs non connectés.
- Lorsqu'elle indique « Remplacé », le champ « Autorisations » n'est plus utilisé dès que ``role=`` est défini.
- Sans ligne ``role=``, seul le champ « Autorisations » est utilisé (sauf pour les connecteurs dont la variable est « Automatique »).
- Les noms d'utilisateur et de groupe doivent correspondre aux noms et aux groupes des utilisateurs qui se connectent à |Fess|.

Autorisations de la source
==========================

Ces connecteurs peuvent appliquer aux documents les autorisations de la source.

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - Connecteur
     - Variable
     - Repris
     - Non repris
     - Champ Autorisations
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - Propriétaire et collaborateurs du fichier et de ses dossiers parents (acceptés, hors téléverseurs). Avec ``company_shared_link_role``, également les liens partagés dans l'entreprise
     - Développement des membres des groupes, noms de groupe (les groupes sont désignés par ID et identifiant de connexion), liens partagés autres que ceux de l'entreprise
     - Fusionné
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - Fichiers d'un membre : ce membre. Dossiers d'équipe : les membres du dossier (groupes développés) par défaut, ou toute l'équipe avec ``use_team_folder_members=false``. ``basic_plan`` : ``default_permissions`` seulement
     - Liens et paramètres de partage, restrictions de sous-dossiers dans un dossier d'équipe, utilisateurs extérieurs à l'équipe
     - Remplacé
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - Propriétaires, utilisateurs, groupes (adresse e-mail), domaines et accès public trouvable par recherche (invité). Un fichier sans autorisation reçoit ``default_permissions``, ou n'est pas indexé si ce paramètre est absent. Un fichier de Mon Drive qu'aucun utilisateur exploré ne peut partager ne reçoit que ses propriétaires et les utilisateurs explorés qui l'ont listé
     - Développement des membres des groupes, partages que seules les personnes disposant du lien peuvent ouvrir
     - Remplacé
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - Utilisateurs et groupes de chaque fichier, propriétaire du lecteur (pour un lecteur de groupe, le groupe reçoit tous les fichiers), liens d'organisation (groupe ``EVERYONE_IN_TENANT``)
     - Groupes de site SharePoint, liens anonymes, droits accordés à des applications
     - Fusionné
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - L'utilisateur ou le groupe propriétaire du bloc-notes. Blocs-notes de site : ``default_permissions`` seulement
     - Paramètres de partage des blocs-notes et des sections
     - Fusionné
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - Membres du canal (pour un canal partagé, y compris ceux des équipes avec lesquelles il est partagé). Avec ``chat_id``, les membres de la conversation qui voient tout l'historique indexé
     - Autorisations propres aux pièces jointes (celles du message sont utilisées)
     - Fusionné
   * - :doc:`Bibliothèques de documents SharePoint <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - Utilisateurs et groupes de la racine de la bibliothèque (ce sont les informations de la bibliothèque qui sont indexées)
     - Groupes de site SharePoint
     - Fusionné
   * - :doc:`Listes et pages SharePoint <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - Uniquement ce qu'indique ``default_permissions``
     - Autorisations définies sur les sites, listes, éléments et pages
     - Fusionné
   * - :doc:`Courrier Outlook <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - Le propriétaire de la boîte aux lettres
     - Délégués et partages de dossiers. L'exploration est interrompue si une autorisation invité est configurée
     - Fusionné
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - Automatique (``role=`` inutile)
     - Utilisateurs et groupes de chaque élément de liste et fichier (les groupes SharePoint sont développés). Aussi les niveaux d'autorisation personnalisés incluant « Afficher les éléments »
     - Attributions dont le niveau d'autorisation ne permet pas de lire les éléments (accès limité seul, par exemple), revendications autres que Windows et ``membership``
     - Fusionné
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       Nécessite ``permission_sync=true``
     - Membres des canaux privés (adresse e-mail). Les canaux privés sont explorés avec ``include_private=true``
     - Membres des canaux publics (ceux-ci ne reçoivent que le champ « Autorisations » et ``default_permissions``), groupes d'utilisateurs, membres sans adresse e-mail
     - Fusionné
   * - :doc:`Confluence et Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental ; Confluence sur Cloud uniquement
     - Jira : l'autorisation de parcourir le projet (sur Cloud, aussi les niveaux de sécurité). Confluence Cloud : l'autorisation de consultation de l'espace et les restrictions de consultation
     - Toutes les autorisations si ni ``issue.roles`` ni ``content.roles`` n'est utilisé ; les autorisations de Confluence Data Center ; les rôles d'espace et l'accès anonyme ; dans Jira, les attributions à des champs personnalisés et aux clients du portail. Les tickets Data Center avec niveau de sécurité et ceux des projets gérés par l'équipe ne sont pas indexés
     - Fusionné
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - Membres du projet (adresse e-mail et identifiant utilisateur)
     - Restrictions propres à un ticket ou à une page wiki, autorisations par fonctionnalité, administrateurs non membres
     - Fusionné
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - Autorisations de l'application et membres des espaces privés (groupes et organisations développés en utilisateurs)
     - Autorisations d'enregistrement (une application qui en a n'est pas indexée), autorisations de champ (ces champs ne sont pas indexés), restrictions des groupes d'applications
     - Fusionné
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - Critères utilisateur des bases de connaissances et des articles (utilisateurs, groupes, rôles)
     - Critères utilisant des scripts, la société, le lieu ou le service, le champ ``roles`` d'un article, les blocs de connaissances (ces articles ne sont pas indexés), les ACL et les règles métier
     - Fusionné
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - Collaborateurs pouvant lire le dépôt (en tant qu'utilisateurs)
     - Noms d'équipes et d'organisations comme rôles (l'accès par les équipes et les organisations est repris, développé en utilisateurs), restrictions SSO et d'adresses IP
     - Fusionné
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - Membres du projet (en tant qu'utilisateurs). Les tickets confidentiels et les notes internes ne sont pas indexés
     - Noms de groupes comme rôles (les membres via des groupes sont repris, développés en utilisateurs), restrictions que GitLab vérifie à chaque accès, comme les restrictions d'adresses IP
     - Fusionné
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - Membres du projet (groupes développés), visibilité des demandes et demandes privées. Les notes privées ne sont pas indexées
     - Restrictions de tracker des rôles (un rôle restreint est traité comme s'il voyait tous les trackers), rôles des non-membres et des utilisateurs anonymes
     - Fusionné
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - Noms d'utilisateur et de groupe de l'enregistrement, désignés par ``role.user_pointer`` et ``role.group_pointer`` (ajoutez ``role=json.roles``, absent du modèle)
     - Entrées de refus, développement des membres des groupes
     - Fusionné
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Toute colonne (``role=<colonne>``)
     - La valeur de la colonne telle quelle, sous la forme ``1<utilisateur>``, ``2<groupe>`` ou ``R<rôle>`` (séparez plusieurs valeurs en un tableau dans le script)
     - Aucune conversion des valeurs (un document à valeur vide n'apparaît pas dans les recherches)
     - Remplacé
   * - :doc:`Base de données <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - Toute colonne (``role=<colonne>``)
     - La valeur de la colonne telle quelle, sous la forme ``1<utilisateur>``, ``2<groupe>`` ou ``R<rôle>`` (séparez plusieurs valeurs en un tableau dans le script)
     - Aucune conversion des valeurs (un document à valeur vide n'apparaît pas dans les recherches)
     - Remplacé
   * - :doc:`Liste CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Automatique (``role=`` inutile)
     - L'ACL du fichier exploré (fichier, SMB, FTP)
     - Autorisations des URL HTTP et S3 (champ « Autorisations » seulement), ``role=`` dans le script
     - Fusionné

Les connecteurs suivants n'appliquent pas les autorisations de la source : les documents reçoivent la valeur du champ « Autorisations ». Indiquez dans ce champ qui peut les voir.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Connecteur
     - Non repris
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - Paramètres de partage des pages
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - Droits d'accès du dépôt
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - Règles de partage, autorisations d'objet et de champ
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - Rien (les fichiers de dump ne contiennent aucune information d'autorisation)

Exploration incrémentale et suppression
=======================================

Dans le tableau, « Expiration » et « Après une exploration réussie » ont le sens suivant.

- **Expiration** : chaque document a une date d'expiration (« Supprimer les anciens documents » dans les paramètres généraux, 3 jours par défaut), que chaque nouvelle exploration renouvelle.
  Un document supprimé à la source, ou devenu illisible, n'est pas renouvelé et est donc supprimé après son expiration.
- **Après une exploration réussie** : le connecteur définit ``keep_expires_docs=false``, et une exploration réussie supprime les documents qu'elle n'a pas lus.

En 15.11, une exploration qui échoue ou qui est arrêtée ne supprime pas les documents qu'elle n'a pas lus. Un changement d'autorisation s'applique lorsque le document est de nouveau exploré.

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - Connecteur
     - Exploration incrémentale
     - Prise en compte des suppressions et révocations
     - Experimental
   * - :doc:`Confluence et Jira <ds-atlassian>`
     - Non (lit tout)
     - Après une exploration réussie si une valeur quelconque du script utilise ``issue.roles`` ou ``content.roles``, sinon expiration
     - —
   * - :doc:`Microsoft 365 (hors Outlook) <ds-microsoft365>`, :doc:`SharePoint Server <ds-sharepoint>`, :doc:`Slack <ds-slack>`, :doc:`Salesforce <ds-salesforce>`, :doc:`Base de données <ds-database>`, :doc:`CSV <ds-csv>`, :doc:`Wikipedia <ds-wikipedia>`
     - Non (lit tout)
     - Expiration
     - —
   * - :doc:`Box <ds-box>`, :doc:`Dropbox <ds-dropbox>`, :doc:`Notion <ds-notion>`, :doc:`Backlog <ds-backlog>`
     - Non (lit tout)
     - Expiration
     - Experimental
   * - :doc:`Courrier Outlook <ds-microsoft365>`
     - Non (lit tout)
     - Après une exploration réussie
     - Experimental
   * - :doc:`kintone <ds-kintone>`, :doc:`ServiceNow <ds-servicenow>`, :doc:`GitHub <ds-github>`, :doc:`GitLab <ds-gitlab>`, :doc:`Redmine <ds-redmine>`
     - Non (lit tout)
     - Après une exploration réussie si ``role=`` dans le script utilise la variable d'autorisation du connecteur, sinon expiration
     - Experimental
   * - :doc:`JSON <ds-json>`
     - Non (lit tout)
     - Après une exploration réussie si ``urls`` est la seule source et que ``role=json.roles`` est utilisé, sinon expiration
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - Oui, avec ``incremental=true``
     - En exploration incrémentale, la suppression et la mise à la corbeille sont prises en compte à l'exploration suivante, et les documents n'expirent pas. Les changements d'autorisation des dossiers parents, par exemple, s'appliquent lors du parcours complet périodique (``full_walk_interval_hours``, 23 heures par défaut). Un fichier dont les autorisations ne donnent aucun résultat, ou dont Drive refuse de lister les autorisations propres, est supprimé de l'index lorsqu'il est exploré, y compris lors d'une exploration complète. Des documents restent dans l'index lorsqu'un Drive partagé est retiré ; une exécution avec ``incremental=false`` les supprime. Ils restent également lorsque les autorisations d'un Drive partagé sont refusées au compte d'exploration et que ``default_permissions`` n'est pas défini. Sans exploration incrémentale : expiration
     - —
   * - :doc:`Git <ds-git>`
     - Oui (différence avec le commit précédent)
     - Les fichiers supprimés ou renommés sont retirés à l'exploration suivante (``base_url`` requis). Les documents n'expirent pas
     - —
   * - :doc:`Liste CSV <ds-csv>`
     - Traite les URL indiquées par les lignes du CSV (``create``, ``modify``, ``delete``)
     - Suppression par une ligne ``delete``. Avec ``delete_processed_file=true`` (par défaut), les documents n'ont pas de date d'expiration et restent jusqu'à ce qu'une ligne ``delete`` les supprime, sauf si ``time_to_live`` est défini ou si le script définit ``expires``. Avec ``delete_processed_file=false`` : expiration
     - —

Un connecteur marqué « Expiration » supprime aussi les documents après une exploration réussie si vous ajoutez le paramètre ``keep_expires_docs=false``.
Cependant, si l'exploration d'un connecteur réussit alors que certains éléments n'ont pas pu être lus, leurs documents sont également supprimés.
Explorez à un intervalle plus court que la durée d'expiration.

Demandes de fonctionnalités
===========================

Si vous avez besoin d'un élément qui n'est pas indiqué comme pris en charge, par exemple une autorisation non reprise ou l'exploration incrémentale, ouvrez une demande de fonctionnalité dans le dépôt au moyen du lien « Issues » des tableaux.
