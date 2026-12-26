===================================================
Serveur de recherche plein texte open source |Fess|
===================================================

Aperçu
====

|Fess| est un «\ **serveur de recherche plein texte facile à construire en 5 minutes**\ ».

C'est un logiciel open source de recherche d'entreprise (recherche interne à l'entreprise), construit sur OpenSearch, permettant d'effectuer une recherche plein texte transversale sur les documents dispersés au sein de l'entreprise, qu'ils proviennent de sites Web, de serveurs de fichiers ou de bases de données.

Des plugins optionnels ajoutent la recherche sémantique (vectorielle), la recherche hybride, ainsi qu'un mode de recherche IA (RAG) propulsé par des LLM tels qu'Ollama, OpenAI et Google Gemini.

.. figure:: ../resources/images/en/demo-1.png
   :scale: 100%
   :alt: Démo standard
   :figclass: side-by-side
   :target: https://search.n2sm.co.jp/

   Démo standard

.. figure:: ../resources/images/en/demo-5.png
   :scale: 100%
   :alt: Démo de recherche IA sur site
   :figclass: side-by-side
   :target: https://faqsearch.codelibs.org/

   Démo de recherche IA sur site (ville fictive, surtout en japonais)

.. figure:: ../resources/images/en/demo-3.png
   :scale: 100%
   :alt: Démo de recherche sur site
   :figclass: side-by-side
   :target: https://www.n2sm.net/search.html?q=Fess

   Démo de recherche sur site

.. figure:: ../resources/images/en/demo-2.png
   :scale: 100%
   :alt: Code Search
   :figclass: side-by-side
   :target: https://codesearch.codelibs.org/

   Recherche de code source

.. figure:: ../resources/images/en/demo-4.png
   :scale: 100%
   :alt: Document Search
   :figclass: side-by-side
   :target: https://docsearch.codelibs.org/

   Recherche de documents

Il peut être exécuté sur n'importe quel système d'exploitation avec un environnement d'exécution Java ou Docker.
|Fess| est fourni sous licence Apache et peut être utilisé gratuitement (logiciel libre).


Téléchargement
============

- :doc:`Fess 15.10.0 <downloads>` (packages zip/rpm/deb)

Caractéristiques
====

-  Fourni sous licence Apache (gratuit car logiciel libre)

-  Crawl du Web, des systèmes de fichiers, des dossiers partagés Windows et des bases de données (exploration Web, serveur de fichiers et base de données)

-  Prise en charge de nombreux formats de fichiers tels que MS Office (Word/Excel/PowerPoint) et PDF

-  Indépendant du système d'exploitation (construit sur Java)

-  Fourniture de JavaScript pour l'intégration dans des sites existants

-  Utilisation d'OpenSearch comme moteur de recherche

-  Possibilité de rechercher des sites avec authentification BASIC/DIGEST/NTLM/FORM

-  Possibilité de différencier les résultats de recherche en fonction de l'état de connexion

-  Authentification unique (SSO) utilisant Active Directory, SAML, etc.

-  Recherche d'informations géographiques en lien avec des cartes

-  Configuration des cibles de crawl et édition de l'écran de recherche possible dans le navigateur

-  Classification des résultats de recherche par étiquetage

-  Ajout d'informations dans les en-têtes de requête, configuration de domaines en double, transformation des chemins dans les résultats de recherche

-  Possibilité d'intégration avec des systèmes externes grâce à la sortie des résultats de recherche au format JSON

-  Agrégation des journaux de recherche et de clics

-  Support des facettes et du drill-down

-  Fonctionnalités d'autocomplétion et de suggestion

-  Fonction d'édition de dictionnaire utilisateur et de dictionnaire de synonymes

-  Fonction d'affichage du cache et des vignettes des résultats de recherche

-  Fonction proxy pour les résultats de recherche

-  Compatible avec les smartphones (Responsive Web Design)

-  Intégration avec des systèmes externes via des jetons d'accès

-  Prise en charge de l'extraction de texte externe comme l'OCR

-  Conception flexible pour répondre à divers besoins

-  Mode de recherche IA (RAG : Retrieval-Augmented Generation) avec intégration LLM — Ollama, OpenAI et Google Gemini (via les plugins ``fess-llm-*``)

-  Recherche hybride combinant recherche par mots-clés (BM25) et recherche sémantique (vectorielle) via le plugin Semantic Search

Actualités
========

2026-12-06
    `Version Fess 15.10.0 <https://github.com/codelibs/fess/releases/tag/fess-15.10.0>`__

2026-10-15
    `Version Fess 15.9.0 <https://github.com/codelibs/fess/releases/tag/fess-15.9.0>`__

2026-08-20
    `Version Fess 15.8.0 <https://github.com/codelibs/fess/releases/tag/fess-15.8.0>`__

2026-06-25
    `Version Fess 15.7.0 <https://github.com/codelibs/fess/releases/tag/fess-15.7.0>`__

2026-04-18
    `Version Fess 15.6.0 <https://github.com/codelibs/fess/releases/tag/fess-15.6.0>`__

Pour les anciennes actualités, veuillez consulter :doc:`ici <news>`.

Forum
==========

Si vous avez des questions, veuillez utiliser le `forum <https://discuss.codelibs.org/c/FessJA/>`__.

Support commercial
============

|Fess| est un produit open source fourni sous licence Apache et peut être utilisé librement et gratuitement à des fins personnelles ou commerciales.

Si vous avez besoin de services de support pour la personnalisation, l'introduction ou la construction de |Fess|, veuillez consulter le \ `support commercial (payant) <https://www.n2sm.net/en/support/fess_support.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=fr-index-support>`__\.
Le support commercial prend également en charge l'optimisation des performances, notamment l'amélioration de la qualité de recherche et de la vitesse de crawl.

- `N2 Search <https://www.n2sm.net/en/products/n2search.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=fr-index-n2search>`__ (package commercial optimisé de Fess)

- `N2 Search ASP <https://www.n2sm.net/en/service/fess_asp.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=fr-index-asp>`__ (service hébergé de recherche de site)

- :doc:`Divers services de support <support-services>`


Fess Site Search
================

Le projet CodeLibs propose `Fess Site Search (FSS) <https://fss-generator.codelibs.org/ja/>`__.
Il suffit de placer du JavaScript sur un site existant pour intégrer la page de recherche |Fess|.
En utilisant FSS, vous pouvez facilement migrer depuis Google Site Search ou Yahoo! Custom Search.
Si vous avez besoin d'un serveur Fess abordable, veuillez consulter `N2 Search ASP <https://www.n2sm.net/en/service/fess_asp.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=fr-index-fss>`__.

Plugins Data Store
====================

- `Confluence/Jira <https://github.com/codelibs/fess-ds-atlassian>`__
- `Box <https://github.com/codelibs/fess-ds-box>`__
- `CSV <https://github.com/codelibs/fess-ds-csv>`__
- `Database <https://github.com/codelibs/fess-ds-db>`__
- `Dropbox <https://github.com/codelibs/fess-ds-dropbox>`__
- `Elasticsearch <https://github.com/codelibs/fess-ds-elasticsearch>`__
- `Git <https://github.com/codelibs/fess-ds-git>`__
- `Gitbucket <https://github.com/codelibs/fess-ds-gitbucket>`__
- `G Suite <https://github.com/codelibs/fess-ds-gsuite>`__
- `JSON <https://github.com/codelibs/fess-ds-json>`__
- `Office 365 <https://github.com/codelibs/fess-ds-office365>`__
- `S3 <https://github.com/codelibs/fess-ds-s3>`__
- `Salesforce <https://github.com/codelibs/fess-ds-salesforce>`__
- `SharePoint <https://github.com/codelibs/fess-ds-sharepoint>`__
- `Slack <https://github.com/codelibs/fess-ds-slack>`__

Plugins Theme
===============

- `Simple <https://github.com/codelibs/fess-theme-simple>`__
- `Classic <https://github.com/codelibs/fess-theme-classic>`__

Plugins Ingester
==================

- `Logger <https://github.com/codelibs/fess-ingest-logger>`__
- `NDJSON <https://github.com/codelibs/fess-ingest-ndjson>`__

Plugins Script
==================

- `Groovy <https://github.com/codelibs/fess-script-groovy>`__
- `OGNL <https://github.com/codelibs/fess-script-ognl>`__

Projets connexes
================

- `Code Search <https://github.com/codelibs/docker-codesearch>`__
- `Document Search <https://github.com/codelibs/docker-docsearch>`__
- `Fione <https://github.com/codelibs/docker-fione>`__
- `Form Assist <https://github.com/codelibs/docker-formassist>`__


.. |image0| image:: ../resources/images/en/demo-1.png
.. |image1| image:: ../resources/images/en/demo-2.png
.. |image2| image:: ../resources/images/en/demo-3.png
.. |image3| image:: ../resources/images/en/n2search_225x50.png
   :target: https://www.n2sm.net/en/products/n2search.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=fr-index-banner
.. |image4| image:: ../resources/images/en/n2search_b.png


.. toctree::
   :hidden:

   overview
   basic
   documentation
   guide
   development
   support
   others
   archives


