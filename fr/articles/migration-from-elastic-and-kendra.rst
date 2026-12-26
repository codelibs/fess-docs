=========================================================
Migrer depuis Elastic Enterprise Search ou depuis Kendra
=========================================================

Introduction
============

Si vous exploitez une recherche de site ou une recherche interne sur Elastic Enterprise Search (App Search, Workplace Search ou le robot d'exploration web géré) ou sur Amazon Kendra, les deux éditeurs ont publié des changements concernant la disponibilité de ces produits.
Cette page s'adresse aux personnes qui doivent décider vers quoi déplacer cette recherche, et qui veulent savoir ce que |Fess| peut reprendre et ce qu'il faut reconstruire.
Elle indique les dates publiées par les éditeurs avec des liens vers les sources, associe les composants de ces produits aux fonctionnalités correspondantes de |Fess|, et donne l'ordre des opérations pour une migration.

Les informations sur |Fess| correspondent à la version 15.10.
Les informations sur les éditeurs ont été vérifiées en décembre 2026 sur les pages listées sous « Ce que les éditeurs ont publié ».
Les pages des éditeurs peuvent changer ; vérifiez-les de nouveau avant de décider.
Cette page ne classe pas les produits. Elle traite uniquement de ce que fait |Fess| et de ce que vous devez reconstruire.

Ce que les éditeurs ont publié
==============================

Le tableau suivant ne contient que ce que dit la page de chaque éditeur.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Produit
     - Ce que dit la page de l'éditeur
   * - Elastic Enterprise Search
     - La gamme de produits est Enterprise Search 8.x, qui comprend App Search, Workplace Search, les robots d'exploration gérés (App Search Web Crawler et Elastic Web Crawler) et les connecteurs gérés. La date de l'avis de fin de vie est le 15 avril 2025. Les versions 8.x sont maintenues jusqu'au 15 janvier 2027 et prises en charge jusqu'au 15 juillet 2027. Elastic indique qu'elle ne peut pas offrir de support étendu au-delà de la période de support officielle. Elastic recommande Elasticsearch (Elastic Cloud Serverless ou la version hébergée 9.0) et, pour les robots d'exploration gérés, son Open Crawler auto-géré
   * - Amazon Kendra
     - AWS a placé Amazon Kendra en mode de maintenance (Maintenance Mode) à compter du 30 juin 2026, et le service est fermé aux nouveaux clients depuis le 30 juillet 2026. En mode de maintenance, le service reste entièrement pris en charge, avec des corrections de bogues et des mises à jour de sécurité pour les clients existants, mais sans développement de nouvelles fonctionnalités. AWS recommande Amazon Bedrock Managed Knowledge Base. Ni la page sur le changement de disponibilité, ni la page du produit, qui comporte un titre « End of Support Notice » au-dessus de l'avis destiné aux nouveaux clients, n'indique de date de fin de support

Sources (dernière vérification en décembre 2026) :

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS documentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra (AWS) <https://aws.amazon.com/kendra/>`__

|Fess| est une destination possible.
Les voies que recommandent les éditeurs restent disponibles.
|Fess| est un candidat si vous voulez une recherche que vous exploitez vous-même et dont le code source est public.

Ce qui change en passant à |Fess|
=================================

- |Fess| est un logiciel open source sous licence Apache License 2.0 que vous exploitez vous-même, avec OpenSearch. |Fess| stocke son index dans OpenSearch ; il n'utilise pas Elasticsearch comme moteur de recherche
- |Fess| n'importe ni un index Elasticsearch existant, ni un moteur App Search, ni un index Kendra. Vous reconstruisez l'index, soit en explorant les données d'origine, soit en enregistrant des documents via l'API
- La configuration et l'API sont différentes. Les paramètres d'exploration, les paramètres d'autorisation et le code client qui appelle l'API de recherche doivent être réécrits pour |Fess|
- Les fonctionnalités ne correspondent pas une à une. Exécutez |Fess| avec vos propres documents et requêtes et comparez les résultats, comme décrit plus loin

Correspondance des composants
=============================

Le tableau liste les composants que nomment les pages des éditeurs, et la fonctionnalité de |Fess| que vous utiliseriez pour chacun.
Il associe des rôles, et non une équivalence de fonctionnalités.

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - Dans Elastic Enterprise Search ou Kendra
     - Dans |Fess|
     - Où lire
   * - Robots d'exploration web (App Search Web Crawler, Elastic Web Crawler, Open Crawler)
     - Configuration d'exploration web sous [Robot d'exploration] > [Web] : URL de départ, motifs d'URL à inclure et à exclure, et authentification web (BASIC, DIGEST, NTLM et formulaire)
     - :doc:`guide-04`
   * - Fichiers et dossiers partagés ; Amazon S3 comme source de données
     - Configuration d'exploration de fichiers sous [Robot d'exploration] > [Système de fichiers]. Les chemins ``file:``, ``smb:``, ``smb1:`` et ``ftp:`` sont pris en charge, ainsi que ``s3://`` et ``gcs://`` avec les plugins ``fess-storage-s3`` et ``fess-storage-gcs``
     - :doc:`file-server-search`
   * - Connecteurs gérés ; connecteurs de sources de données de Kendra
     - Plugins de magasin de données (``fess-ds-*``). Voir la liste dans la section suivante
     - :doc:`datastore-basics`
   * - Index Kendra ; moteurs et documents App Search
     - L'index que |Fess| crée et gère dans OpenSearch, de sorte que vous ne concevez pas un index par moteur. Utilisez les étiquettes pour permettre aux utilisateurs de restreindre les résultats par source, et les rôles pour contrôler qui voit quoi. Pour servir des organisations distinctes à partir d'un seul |Fess|, voir l'article sur les hôtes virtuels
     - :doc:`guide-13`
   * - Documents envoyés via une API (par exemple Kendra ``BatchPutDocument``)
     - ``PUT /api/admin/documents/bulk`` de l'API d'administration
     - :doc:`guide-11`
   * - API de recherche (Kendra Query et Retrieve, recherche App Search)
     - ``GET /api/v2/search``, qui renvoie du JSON. Les paramètres de requête et les champs de réponse sont différents, le code client doit donc être modifié
     - :doc:`guide-11`
   * - Facettes
     - Les paramètres ``facet.field`` et ``facet.query`` de ``/api/v2/search``
     - `API de recherche <https://fess.codelibs.org/fr/stable/api/api-search.html>`__
   * - Suggestions de requêtes
     - ``GET /api/v2/suggest-words``. Les mots proviennent des documents explorés, des termes de recherche et des mots qu'un administrateur enregistre
     - `API de suggestions <https://fess.codelibs.org/fr/stable/api/api-suggest.html>`__
   * - Synonymes (le thésaurus de Kendra)
     - Le dictionnaire de synonymes sous [Système] > [Dictionnaire]. Les données doivent être saisies de nouveau dans le format de |Fess|
     - `Dictionnaire de synonymes <https://fess.codelibs.org/fr/stable/admin/synonym-guide.html>`__
   * - Contrôle d'accès par utilisateur et par groupe
     - Rôles, groupes et utilisateurs sur les configurations d'exploration et les documents ; LDAP et authentification unique
     - :doc:`guide-05`, :doc:`guide-15`
   * - Réponses générées à partir des résultats de recherche
     - Mode de recherche IA (expérimental, désactivé par défaut). Voir « Fonctionnalités de recherche IA » plus loin
     - :doc:`guide-19`

Sources de données que |Fess| peut collecter
--------------------------------------------

Outre l'exploration web et de fichiers, les plugins de magasin de données suivants sont publiés pour la version 15.10.
Si une source que vous utilisez ne figure pas dans cette liste, vous pouvez écrire un plugin de magasin de données (:doc:`guide-17`) ou enregistrer des documents via l'API d'administration.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Catégorie
     - Plugin (cible)
   * - Stockage cloud
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams, etc.)
   * - Collaboration
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (SharePoint Server sur site)
   * - Systèmes de développement et de gestion
     - ``fess-ds-git`` (dépôts Git), ``fess-ds-salesforce`` (Salesforce)
   * - Données
     - ``fess-ds-db`` (bases de données accessibles via JDBC), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (dumps de Wikipédia)

Comparez cette liste avec les connecteurs que vous utilisez aujourd'hui.
Ne supposez pas que chaque connecteur que vous utilisez aujourd'hui a un équivalent ici, et lisez la page de chaque plugin dont vous avez besoin pour voir ce qu'il collecte.

Contrôle d'accès
================

|Fess| peut filtrer les résultats de recherche par rôle.
Les documents reçoivent des autorisations telles que ``{role}name``, ``{group}name`` ou ``{user}name`` à partir du champ « Autorisations » d'une configuration d'exploration ou des données qui les enregistrent, et une recherche ne renvoie que les documents dont les autorisations correspondent à l'utilisateur qui effectue la recherche (un visiteur non connecté est traité comme un invité).
Les rôles, groupes et utilisateurs peuvent provenir de |Fess| lui-même, de LDAP (y compris Active Directory) ou de l'authentification unique avec OpenID Connect, SAML, SPNEGO (Kerberos) ou Microsoft Entra ID.
Lors de l'exploration de fichiers SMB ou locaux, les autorisations des fichiers peuvent aussi être importées comme rôles (voir :doc:`file-server-search`) ; ce qui est repris diffère selon le système de fichiers.

La façon dont les autorisations sont reprises d'une source de données dépend du plugin de magasin de données, et certains plugins n'en importent aucune.
Dans l'interface d'administration, le champ « Autorisations » d'une nouvelle configuration est prérempli avec ``{role}guest`` ; dans de nombreux connecteurs et dans l'exploration de fichiers, les autorisations importées s'y ajoutent au lieu de le remplacer, vérifiez donc d'abord ce champ.
Consultez la documentation de chaque plugin que vous utilisez et, avant de vous y fier, testez à la fois en tant qu'utilisateur connecté qui ne doit pas voir un document et sans vous connecter.

Pages de recherche et clients
=============================

|Fess| fournit une page de recherche générée par un thème ; vous pouvez donc l'utiliser telle quelle ou en changer l'apparence.
Pour conserver votre propre application ou la page de recherche de votre site, appelez-y ``/api/v2/search`` et les points de terminaison ``/api/v2`` associés.
``/api/v1`` et les anciennes API JSON ne sont disponibles qu'avec les plugins ``fess-webapp-v1-api`` et ``fess-webapp-classic-api``.

Fonctionnalités de recherche IA
===============================

Le mode de recherche IA (RAG) et la recherche sémantique sont des fonctionnalités expérimentales et sont désactivés par défaut.
Ils peuvent changer de manière incompatible ou être supprimés dans une version future (voir `Fonctionnalités expérimentales <https://fess.codelibs.org/fr/stable/config/experimental-features.html>`__).
Le mode de recherche IA nécessite l'un des plugins ``fess-llm-ollama``, ``fess-llm-openai``, ``fess-llm-gemini`` ou ``fess-llm-bedrock``, et la question ainsi que le contenu des documents trouvés sont envoyés au LLM que vous choisissez.
Voir :doc:`guide-19` pour le mode de recherche IA et :doc:`guide-18` pour la recherche sémantique.

Ordre des opérations
====================

1. **Dresser la liste de ce que vous utilisez aujourd'hui.** Notez les sources de données, qui peut voir quels documents, les pages et applications qui appellent l'API de recherche, et les mots que vous avez ajustés (synonymes, suggestions)
2. **Lancer** |Fess| **et explorer une partie de vos données.** Suivez :doc:`guide-02`
3. **Reconstruire la collecte.** Créez des configurations web, de fichiers et de magasin de données pour chaque source et définissez la planification. Enregistrez via l'API d'administration les documents qui proviennent de vos propres systèmes
4. **Reconstruire les autorisations.** Définissez les autorisations de chaque configuration et connectez-vous avec des utilisateurs de rôles différents pour vérifier ce qu'ils voient
5. **Migrer les clients.** Modifiez l'application ou la page qui appelle l'ancienne API de recherche pour qu'elle appelle ``/api/v2/search``, ou passez à la page de recherche de |Fess|
6. **Comparer.** Exécutez sur les deux systèmes les requêtes que vos utilisateurs saisissent le plus souvent et vérifiez les résultats. :doc:`guide-08` montre comment repérer les recherches sans résultat et les corriger avec les synonymes et les correspondances de clé
7. **Basculer et mettre hors service.** Faites pointer le point d'entrée vers |Fess|, conservez l'ancien système jusqu'à ce que vous soyez satisfait, puis mettez-le hors service. Pour Elastic Enterprise Search, prévoyez cette étape avant la date de fin de support indiquée plus haut

Vérifiez les points suivants avant de décider de migrer :

- Si les sources que vous utilisez sont couvertes par les explorations et les plugins de magasin de données de |Fess|, ou peuvent l'être par un plugin ou par l'API
- Si vous pouvez exploiter vous-même |Fess| et OpenSearch (:doc:`guide-10` et :doc:`guide-14`)
- Si les autorisations sur lesquelles vous vous appuyez peuvent être reproduites dans |Fess|

Pour voir comment |Fess| se compare à d'autres types de solutions de recherche, lisez :doc:`comparison`.

Références
==========

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS documentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Aperçu des connecteurs DataStore <https://fess.codelibs.org/fr/stable/config/datastore/ds-overview.html>`__
- `Configuration de la recherche basée sur les rôles <https://fess.codelibs.org/fr/stable/config/security-role.html>`__
- `Vue d'ensemble de l'API <https://fess.codelibs.org/fr/stable/api/api-overview.html>`__
- `Documents API <https://fess.codelibs.org/fr/stable/api/admin/api-admin-documents.html>`__
- `Type de moteur de recherche <https://fess.codelibs.org/fr/stable/config/search-engine-type.html>`__
