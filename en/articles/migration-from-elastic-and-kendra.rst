==================================================
Migrating from Elastic Enterprise Search or Kendra
==================================================

Introduction
============

If you run site search or internal search on Elastic Enterprise Search (App Search, Workplace Search, or the managed web crawler) or on Amazon Kendra, both vendors have published changes to the availability of these products.
This page is for readers who need to decide where to move that search, and who want to know what |Fess| can take over and what has to be rebuilt.
It lists the vendors' published dates with links to the sources, maps the parts of those products to the matching |Fess| features, and gives the order of work for a move.

Statements about |Fess| reflect version 15.10.
The vendor information was checked in December 2026 on the pages listed under "What the Vendors Have Published".
Vendor pages can change, so check them again before you decide.
This page does not rank the products. It covers only what |Fess| does and what you need to rebuild.

What the Vendors Have Published
===============================

The following table contains only what each vendor's own page says.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Product
     - What the vendor's page says
   * - Elastic Enterprise Search
     - The product line is Enterprise Search 8.x, which includes App Search, Workplace Search, the managed crawlers (App Search Web Crawler and Elastic Web Crawler), and the managed connectors. The retirement notice date is April 15, 2025. The 8.x versions are maintained until January 15, 2027 and supported until July 15, 2027. Elastic states that it cannot offer extended support beyond the official support period. Elastic recommends Elasticsearch (Elastic Cloud Serverless or the hosted 9.0 version) and, for the managed crawlers, its self-managed Open Crawler
   * - Amazon Kendra
     - AWS put Amazon Kendra into Maintenance Mode effective June 30, 2026, and the service has been closed to new customers since July 30, 2026. During Maintenance Mode the service remains fully supported, with bug fixes and security updates for existing customers, but without new feature development. AWS recommends Amazon Bedrock Managed Knowledge Base. Neither the availability-change page nor the product page, which carries an "End of Support Notice" heading over the new-customer notice, gives an end-of-support date

Sources (last checked December 2026):

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS documentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra (AWS) <https://aws.amazon.com/kendra/>`__

|Fess| is one possible destination.
The paths that the vendors recommend remain available.
|Fess| is a candidate if you want search that you operate yourself and whose source code is public.

What Changes When You Move to |Fess|
====================================

- |Fess| is open source software under the Apache License 2.0 that you operate yourself, together with OpenSearch. |Fess| stores its index in OpenSearch; it does not use Elasticsearch as its search engine
- |Fess| does not import an existing Elasticsearch index, an App Search engine, or a Kendra index. You build the index again, either by crawling the original data or by registering documents through the API
- The configuration and the API are different. The crawl settings, the permission settings, and the client code that calls the search API need to be written again for |Fess|
- The features do not correspond one to one. Run |Fess| with your own documents and queries and compare the results, as described below

How the Parts Correspond
========================

The table lists the parts that the vendors' pages name, and the |Fess| feature you would use for each.
It maps roles, not feature parity.

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - In Elastic Enterprise Search or Kendra
     - In |Fess|
     - Where to read
   * - Web crawlers (App Search Web Crawler, Elastic Web Crawler, Open Crawler)
     - Web crawl configuration under [Crawler] > [Web]: start URLs, URL patterns to include and exclude, and web authentication (BASIC, DIGEST, NTLM and form)
     - :doc:`guide-04`
   * - Files and shared folders; Amazon S3 as a data source
     - File crawl configuration under [Crawler] > [File System]. ``file:``, ``smb:``, ``smb1:`` and ``ftp:`` paths are supported, and ``s3://`` and ``gcs://`` with the ``fess-storage-s3`` and ``fess-storage-gcs`` plugins
     - :doc:`file-server-search`
   * - Managed connectors; Kendra data source connectors
     - Data store plugins (``fess-ds-*``). See the list in the next section
     - :doc:`datastore-basics`
   * - Kendra index; App Search engines and documents
     - The index that |Fess| creates and manages in OpenSearch, so you do not design an index per engine. Use labels to let users narrow results by source, and roles to control who sees what. To serve separate organizations from one |Fess|, see the virtual host article
     - :doc:`guide-13`
   * - Documents sent through an API (for example Kendra ``BatchPutDocument``)
     - ``PUT /api/admin/documents/bulk`` of the Admin API
     - :doc:`guide-11`
   * - Search API (Kendra Query and Retrieve, App Search search)
     - ``GET /api/v2/search``, which returns JSON. The request parameters and the response fields are different, so client code must be changed
     - :doc:`guide-11`
   * - Facets
     - The ``facet.field`` and ``facet.query`` parameters of ``/api/v2/search``
     - `Search API <https://fess.codelibs.org/stable/api/api-search.html>`__
   * - Query suggestions
     - ``GET /api/v2/suggest-words``. The words come from crawled documents, from search terms, and from words that an administrator registers
     - `Suggest API <https://fess.codelibs.org/stable/api/api-suggest.html>`__
   * - Synonyms (the Kendra thesaurus)
     - The synonym dictionary under [System] > [Dictionary]. The data has to be entered again in |Fess|'s format
     - `Synonym Dictionary <https://fess.codelibs.org/stable/admin/synonym-guide.html>`__
   * - Access control by user and group
     - Roles, groups and users on crawl configurations and documents; LDAP and single sign-on
     - :doc:`guide-05`, :doc:`guide-15`
   * - Generated answers over search results
     - AI search mode (Experimental, disabled by default). See "AI Search Features" below
     - :doc:`guide-19`

Data Sources |Fess| Can Collect
-------------------------------

Besides web and file crawls, the following data store plugins are published for 15.10.
If a source you use is not in this list, you can write a data store plugin (:doc:`guide-17`) or register documents through the Admin API.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Category
     - Plugin (target)
   * - Cloud storage
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams, and more)
   * - Collaboration
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (on-premises SharePoint Server)
   * - Development and business systems
     - ``fess-ds-git`` (Git repositories), ``fess-ds-salesforce`` (Salesforce)
   * - Data
     - ``fess-ds-db`` (databases reachable through JDBC), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (Wikipedia dumps)

Compare this list with the connectors you use today.
Do not assume that every connector you use today has an equivalent here, and read the page of each plugin you need to see what it collects.

Access Control
==============

|Fess| can filter search results by role.
Documents get permissions such as ``{role}name``, ``{group}name`` or ``{user}name`` from the Permissions field of a crawl configuration or from the data that registers them, and a search returns only the documents whose permissions match the searching user (a visitor who is not logged in is treated as a guest).
Roles, groups and users can come from |Fess| itself, from LDAP (including Active Directory), or from single sign-on with OpenID Connect, SAML, SPNEGO (Kerberos) or Microsoft Entra ID.
When crawling SMB or local files, file permissions can also be imported as roles (see :doc:`file-server-search`); what is taken differs by file system.

How permissions are taken from a data source depends on the data store plugin, and some plugins import none.
In the admin screens, the Permissions field of a new configuration is pre-filled with ``{role}guest``, and in many connectors and in file crawling the imported permissions are added to it rather than replacing it, so review this field first.
Check the documentation of each plugin you use, and before you rely on it, test both as a logged-in user who must not see a document and without logging in.

Search Pages and Clients
========================

|Fess| provides a search page rendered by a theme, so you can use it as is or change its look.
To keep your own application or site search page, call ``/api/v2/search`` and the related ``/api/v2`` endpoints from it.
``/api/v1`` and the older JSON APIs are available only with the ``fess-webapp-v1-api`` and ``fess-webapp-classic-api`` plugins.

AI Search Features
==================

AI search mode (RAG) and semantic search are Experimental features and are disabled by default.
They may change incompatibly or be removed in a future release (see `Experimental Features <https://fess.codelibs.org/stable/config/experimental-features.html>`__).
AI search mode needs one of the ``fess-llm-ollama``, ``fess-llm-openai``, ``fess-llm-gemini`` or ``fess-llm-bedrock`` plugins, and the question and the content of the documents found are sent to the LLM that you choose.
See :doc:`guide-19` for AI search mode and :doc:`guide-18` for semantic search.

Order of Work
=============

1. **List what you use today.** Write down the data sources, who may see which documents, the pages and applications that call the search API, and the words you tuned (synonyms, suggestions)
2. **Run** |Fess| **and crawl a part of your data.** Follow :doc:`guide-02`
3. **Rebuild the collection.** Create web, file and data store configurations for each source and set the schedule. Register documents that come from your own systems through the Admin API
4. **Rebuild the permissions.** Set permissions on each configuration and log in as users in different roles to check what they see
5. **Move the clients.** Change the application or page that calls the old search API to call ``/api/v2/search``, or switch to the |Fess| search page
6. **Compare.** Run the queries your users type most on both systems and check the results. :doc:`guide-08` shows how to find zero-hit searches and fix them with synonyms and Key Match
7. **Switch and retire.** Switch the entry point to |Fess|, keep the old system until you are satisfied, and then retire it. For Elastic Enterprise Search, plan this before the end-of-support date above

Check the following before you decide to move.

- Whether the sources you use are covered by |Fess|'s crawls and data store plugins, or can be covered by a plugin or the API
- Whether you can operate |Fess| and OpenSearch yourself (:doc:`guide-10` and :doc:`guide-14`)
- Whether the permissions you rely on can be reproduced in |Fess|

To see how |Fess| compares with other kinds of search solutions, read :doc:`comparison`.

References
==========

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS documentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Data Store Connector Overview <https://fess.codelibs.org/stable/config/datastore/ds-overview.html>`__
- `Role-Based Search Configuration <https://fess.codelibs.org/stable/config/security-role.html>`__
- `API Overview <https://fess.codelibs.org/stable/api/api-overview.html>`__
- `Documents API <https://fess.codelibs.org/stable/api/admin/api-admin-documents.html>`__
- `Search Engine Type <https://fess.codelibs.org/stable/config/search-engine-type.html>`__
