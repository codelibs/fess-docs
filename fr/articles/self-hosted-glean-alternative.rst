=====================================
Une alternative auto-hébergée à Glean
=====================================

Introduction
============

Cette page s'adresse aux personnes qui recherchent une alternative à Glean qu'elles peuvent héberger et exploiter elles-mêmes.
|Fess| est un serveur de recherche d'entreprise open source sous licence Apache License 2.0.
Cette page présente ce que disent les pages de Glean, les fonctionnalités de |Fess| qui répondent aux mêmes besoins et ce que |Fess| ne fournit pas.

Les informations sur |Fess| correspondent à la version 15.10.
Les informations sur Glean ont été vérifiées en décembre 2026 sur les pages listées sous « Références ».
Les pages des éditeurs peuvent changer ; vérifiez-les de nouveau avant de décider.
Cette page ne classe pas les produits. Glean est une marque de son propriétaire, et le projet |Fess| n'est pas affilié à Glean.

Ce que disent les pages de Glean
================================

Le tableau suivant ne contient que ce que disent les pages de Glean.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Aspect
     - Ce que disent les pages de Glean
   * - Déploiement
     - Il existe deux modèles. Avec « Glean Hosted », Glean exécute le service sur GCP. Avec « Customer Hosted », il s'exécute dans l'environnement GCP ou AWS propre au client, et Glean l'exploite tout de même en tant que service géré
   * - Connecteurs
     - 275+ connecteurs prêts à l'emploi, ainsi que d'autres moyens d'ajouter des sources, tels que des connecteurs personnalisés et des serveurs MCP
   * - Permissions
     - Les connecteurs récupèrent les permissions de chaque source, et les résultats de recherche respectent les permissions définies dans l'application connectée
   * - LLM
     - Des modèles de fournisseurs tels qu'OpenAI, Google, Anthropic et Amazon, avec votre propre clé ou celle de Glean. La disponibilité dépend du déploiement

En quoi |Fess| est différent
============================

- |Fess| est un logiciel que vous installez et exploitez vous-même, avec OpenSearch. Il s'exécute sur vos propres serveurs ou dans votre propre compte cloud, avec Docker, sous Linux (ZIP, RPM, DEB) ou sous Windows (ZIP)
- Le code source est public et il n'y a aucun coût de licence. Les coûts sont les serveurs et l'effort d'exploitation
- L'index est stocké dans l'OpenSearch que vous exploitez. Si vous utilisez un service externe de LLM ou d'embedding, les questions et le contenu des documents sont envoyés à ce service

Correspondance des composants
=============================

Le tableau associe des rôles, et non une équivalence de fonctionnalités.

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - Besoin
     - Dans |Fess|
     - Où lire
   * - Sites web et serveurs de fichiers
     - Crawls web et de fichiers (HTTP/HTTPS, ``file``, ``smb``, ``smb1``, ``ftp``), ainsi que ``s3://`` et ``gcs://`` avec les plugins de stockage
     - :doc:`file-server-search`
   * - SaaS et bases de données
     - Plugins DataStore (``fess-ds-*``), listés ci-dessous
     - :doc:`datastore-basics`
   * - Résultats tenant compte des permissions
     - Rôles, groupes et utilisateurs, avec LDAP et l'authentification unique (OpenID Connect, SAML, SPNEGO, Microsoft Entra ID)
     - :doc:`guide-05`, :doc:`guide-15`
   * - Réponses générées à partir des résultats de recherche
     - Mode de recherche IA (RAG) avec Ollama, OpenAI, Gemini ou Amazon Bedrock. Fonctionnalité expérimentale, désactivée par défaut
     - :doc:`guide-19`
   * - Recherche depuis des agents IA
     - Le plugin serveur MCP (``fess-webapp-mcp``) permet aux agents IA de rechercher dans |Fess|
     - :doc:`guide-20`
   * - Page de recherche et API
     - Une page de recherche basée sur un thème et l'API ``/api/v2``
     - :doc:`guide-11`

Les plugins DataStore suivants sont publiés pour 15.10.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Catégorie
     - Plugin (cible)
   * - Stockage cloud
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams, etc.)
   * - Collaboration
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (SharePoint Server sur site)
   * - Développement et systèmes métier
     - ``fess-ds-git`` (dépôts Git), ``fess-ds-salesforce`` (Salesforce)
   * - Données
     - ``fess-ds-db`` (bases de données accessibles via JDBC), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (dumps de Wikipédia)

Ce que |Fess| ne fournit pas
============================

Vérifiez les points suivants avant de choisir |Fess| comme solution de remplacement.

- **La même étendue de connecteurs.** La liste ci-dessus est beaucoup plus courte que celle qu'annonce Glean. Pour une source absente de la liste, vous écrivez un plugin DataStore (:doc:`guide-17`) ou enregistrez les documents via l'API d'administration
- **Un outil de création d'agents.** |Fess| fournit la recherche et le mode de recherche IA. Il ne construit ni n'exécute de processus métier sous forme d'agents
- **Des requêtes en direct vers les sources.** |Fess| effectue la recherche dans l'index qu'il a construit ; les modifications apparaissent donc après le crawl suivant
- **Un service exploité pour vous par le projet.** Vous exploitez vous-même |Fess| et OpenSearch. Le support commercial est présenté sur la page `Support commercial <https://fess.codelibs.org/fr/support-services.html>`__
- **La correspondance automatique des permissions pour chaque source.** La façon dont les permissions sont reprises dépend du plugin DataStore, et certains plugins n'en importent aucune. Le champ « Autorisations » d'une nouvelle configuration est prérempli avec ``{role}guest`` ; vérifiez-le donc, et testez avec un utilisateur qui ne doit pas voir un document

Quand |Fess| est un candidat
============================

|Fess| est un candidat dans les cas suivants.

- Vous souhaitez exploiter vous-même le système de recherche et conserver l'index dans votre propre environnement
- Vos données se trouvent principalement sur des sites web et des serveurs de fichiers, ou dans des sources couvertes par les plugins DataStore
- Vous avez besoin de la recherche elle-même, les réponses générées étant un complément facultatif

Un produit géré convient mieux lorsque vous avez besoin de nombreux connecteurs SaaS et de fonctionnalités d'agents sans développement, et que vous souhaitez confier l'exploitation à l'éditeur.

Essayer avec vos propres données
================================

Démarrez |Fess| avec Docker en suivant :doc:`guide-02`, explorez une partie de vos données et vérifiez les points suivants.

- Les documents attendus ont-ils été indexés
- Les mots recherchés par vos utilisateurs font-ils remonter les bons documents en tête
- Un utilisateur sans permission est-il bien incapable de trouver les documents à accès restreint

Pour voir comment |Fess| se compare à d'autres types de solutions de recherche, lisez :doc:`comparison`.

Références
==========

- `Glean deployment models <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `About Glean connectors <https://docs.glean.com/connectors/about>`__
- `Glean connectors <https://www.glean.com/platform/connectors>`__
- `LLMs in Glean <https://docs.glean.com/administration/llms>`__
- `Aperçu des connecteurs DataStore <https://fess.codelibs.org/fr/stable/config/datastore/ds-overview.html>`__
- `Configuration de la recherche basée sur les rôles <https://fess.codelibs.org/fr/stable/config/security-role.html>`__
- `Fonctionnalités expérimentales <https://fess.codelibs.org/fr/stable/config/experimental-features.html>`__
