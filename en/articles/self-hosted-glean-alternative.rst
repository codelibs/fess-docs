==================================
A Self-Hosted Alternative to Glean
==================================

Introduction
============

This page is for readers who are looking for a Glean alternative that they can host and operate themselves.
|Fess| is an open source enterprise search server under the Apache License 2.0.
This page shows what Glean's own pages say, which |Fess| features cover the same needs, and what |Fess| does not provide.

Statements about |Fess| reflect version 15.10.
The information about Glean was checked in December 2026 on the pages listed under "References".
Vendor pages can change, so check them again before you decide.
This page does not rank the products. Glean is a trademark of its owner, and the |Fess| project is not affiliated with Glean.

What Glean's Pages Say
======================

The following table contains only what Glean's own pages say.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Aspect
     - What Glean's pages say
   * - Deployment
     - There are two models. With "Glean Hosted", Glean runs the service on GCP. With "Customer Hosted", it runs in the customer's own GCP or AWS environment, and Glean still operates it as a managed service
   * - Connectors
     - 275+ out-of-the-box connectors, plus other ways to add sources such as custom connectors and MCP servers
   * - Permissions
     - Connectors fetch the permissions from each source, and search results follow the permissions set in the connected application
   * - LLM
     - Models from providers such as OpenAI, Google, Anthropic, and Amazon, with your own key or Glean's key. Availability depends on the deployment

How |Fess| Differs
==================

- |Fess| is software that you install and operate yourself, together with OpenSearch. It runs on your own servers or in your own cloud account, with Docker, on Linux (ZIP, RPM, DEB), or on Windows (ZIP)
- The source code is public, and there are no license fees. The costs are servers and operational effort
- The index is stored in the OpenSearch that you operate. If you use an external LLM or embedding service, questions and document content are sent to that service

How the Parts Correspond
========================

The table maps roles, not feature parity.

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - Need
     - In |Fess|
     - Where to read
   * - Web sites and file servers
     - Web and file crawls (HTTP/HTTPS, ``file``, ``smb``, ``smb1``, ``ftp``), and ``s3://`` and ``gcs://`` with storage plugins
     - :doc:`file-server-search`
   * - SaaS and databases
     - Data store plugins (``fess-ds-*``), listed below
     - :doc:`datastore-basics`
   * - Permission-aware results
     - Roles, groups, and users, with LDAP and single sign-on (OpenID Connect, SAML, SPNEGO, Microsoft Entra ID)
     - :doc:`guide-05`, :doc:`guide-15`
   * - Answers generated from search results
     - AI search mode (RAG) with Ollama, OpenAI, Gemini, or Amazon Bedrock. Experimental and disabled by default
     - :doc:`guide-19`
   * - Search from AI agents
     - The MCP server plugin (``fess-webapp-mcp``) lets AI agents search |Fess|
     - :doc:`guide-20`
   * - Search page and API
     - A theme-based search page and the ``/api/v2`` API
     - :doc:`guide-11`

The following data store plugins are published for 15.10.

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

What |Fess| Does Not Provide
============================

Check these points before you choose |Fess| as a replacement.

- **The same range of connectors.** The list above is much shorter than the one Glean states. For a source that is not listed, you write a data store plugin (:doc:`guide-17`) or register documents through the admin API
- **An agent builder.** |Fess| provides search and AI search mode. It does not build or run business workflows as agents
- **Live queries to the sources.** |Fess| searches the index that it has built, so changes appear after the next crawl
- **A service run for you by the project.** You operate |Fess| and OpenSearch. Commercial support is listed at `Support Services <https://fess.codelibs.org/support-services.html>`__
- **Automatic permission mapping for every source.** How permissions are taken depends on the data store plugin, and some plugins import none. The Permissions field of a new configuration is pre-filled with ``{role}guest``, so review it, and test with a user who must not see a document

When |Fess| Is a Candidate
==========================

|Fess| is a candidate when the following apply.

- You want to operate the search system yourself and keep the index in your own environment
- Your data is mainly on web sites and file servers, or in sources that the data store plugins cover
- You need search itself, with generated answers as an optional addition

A managed product is a better fit when you need many SaaS connectors and agent features without development, and you want to leave operations to the vendor.

Try It with Your Own Data
=========================

Start |Fess| with Docker by following :doc:`guide-02`, crawl part of your data, and check the following.

- Whether the documents you expect have been indexed
- Whether the words your users search for bring the right documents to the top
- Whether a user without permission cannot find restricted documents

To see how |Fess| compares with other kinds of search solutions, read :doc:`comparison`.

References
==========

- `Glean deployment models <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `About Glean connectors <https://docs.glean.com/connectors/about>`__
- `Glean connectors <https://www.glean.com/platform/connectors>`__
- `LLMs in Glean <https://docs.glean.com/administration/llms>`__
- `Data Store Connector Overview <https://fess.codelibs.org/stable/config/datastore/ds-overview.html>`__
- `Role-Based Search Configuration <https://fess.codelibs.org/stable/config/security-role.html>`__
- `Experimental Features <https://fess.codelibs.org/stable/config/experimental-features.html>`__
