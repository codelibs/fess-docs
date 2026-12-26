==================================
ServiceNow Connector
==================================

Overview
========

The ServiceNow Connector provides functionality to retrieve the published articles of ServiceNow knowledge bases and register them in the |Fess| index. It reads the Table API with an OAuth client credentials token. Each document can be restricted to the users who may read it according to the user criteria of ServiceNow (see "Permissions" below).

This feature requires the ``fess-ds-servicenow`` plugin.

.. note::

   This plugin is new and is positioned as experimental. Parameters and behavior may change in the future. Please send bug reports and feature requests to the repository's `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__.

.. warning::

   Do not use this connector where custom access controls (ACLs), business rules, IP or SSO restrictions, or custom fields of user criteria restrict knowledge further than the user criteria do. They cannot be seen through the API, so the documents could be found by people who cannot read the articles in ServiceNow. The same applies to a domain-separated instance, unless the integration user sees all domains.

Supported Content
=================

One document is created for each article which is published, active, in an active knowledge base, and whose "Valid to" date is today (UTC) or later. An article without that date is not indexed, because ServiceNow hides it from search.

Attachments, comments, the fields of article templates and knowledge blocks are not indexed.

Every crawl is a full crawl.

Prerequisites
=============

1. |Fess| 15.11 or later is required
2. Plugin installation is required
3. An OAuth client and an integration user in ServiceNow are required

Plugin Installation
-------------------

Install from "System" -> "Plugins" in the admin console, or run ``bin/fess-setup install plugin fess-ds-servicenow`` and restart |Fess|. See :doc:`../../admin/plugin-guide` for details.

ServiceNow Setup
----------------

1. Set the system property ``glide.oauth.inbound.client.credential.grant_type.enabled`` to ``true``.
2. Create an OAuth API endpoint for external clients (Application Registry), and set its "OAuth Application User" to the integration user below. Take its client ID and client secret.
3. If you use REST API Auth Scopes, give the client a scope which covers the Table API.

Integration User
~~~~~~~~~~~~~~~~

Use a user of its own, with a custom role which grants **read** access, and nothing else, to these tables and their fields.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Table
     - Needed
   * - ``kb_knowledge_base``, ``kb_knowledge``
     - Always
   * - ``kb_uc_can_read_mtom``, ``kb_uc_cannot_read_mtom``, ``kb_uc_cannot_contribute_mtom``, ``user_criteria``
     - For ``servicenow.roles``
   * - ``sys_user``, ``sys_user_group``, ``sys_user_grmember``, ``sys_user_role``, ``sys_user_has_role``
     - For ``servicenow.roles``
   * - ``sys_properties`` (``glide.knowman.block_access_with_no_user_criteria``)
     - For ``servicenow.roles``. If it cannot be read, a knowledge base without a "Can Read" criterion is treated as closed
   * - ``m2m_kb_knowledge_to_block``
     - For ``servicenow.roles``, when knowledge blocks are active

The integration user must also be able to read every published article of the crawled knowledge bases, for example as a member of their "Can Read". (``knowledge_admin`` does this too, but it grants write access.)

.. warning::

   The integration user must see every row of these tables. The crawl fails when it notices a missing record or field, but rows which ServiceNow filters out before the query (before-query business rules, domain separation, data filtration) cannot be noticed, and a hidden "Cannot Read" row or group membership would widen access.

Configuration
=============

Configure in the admin console under "Crawler" -> "Data Store" -> "Create New".

Basic Settings
--------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Item
     - Example
   * - Name
     - Company ServiceNow
   * - Handler Name
     - ServiceNowDataStore
   * - Permissions
     - (leave empty when using ``role=servicenow.roles``; see "Permissions")
   * - Enabled
     - On

Parameter Configuration
-----------------------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

Parameter List
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``url``
     - Yes
     - URL of the instance (``http`` or ``https``). It is also the base of the document URLs
   * - ``client_id``
     - Yes
     - Client ID of the OAuth client
   * - ``client_secret``
     - Yes
     - Client secret. It is encrypted when saved and is not passed to the script
   * - ``knowledge_bases``
     - No
     - Comma-separated list of ``sys_id`` values of knowledge bases. If empty, every active knowledge base is crawled
   * - ``user_name``
     - Conditional
     - The ServiceNow field that corresponds to the |Fess| user name: ``user_name`` or ``email``. Required if the script uses ``servicenow.roles``
   * - ``default_permissions``
     - No
     - Comma-separated list of permissions added to ``servicenow.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Comma-separated list of permissions for the articles which are open to everyone in ServiceNow, such as ``{role}guest``
   * - ``max_retry_count``
     - No
     - Number of retries for HTTP 429, 5xx and connection failures (default: ``3``)
   * - ``connection_timeout``
     - No
     - Connection timeout (milliseconds; default: ``10000``)
   * - ``read_timeout``
     - No
     - Read timeout (milliseconds; default: ``30000``)

.. note::

   The crawl fails if ``url``, ``client_id``, ``client_secret``, ``knowledge_bases``, ``user_name``, a numeric value or a permission specification is invalid.

Script Configuration
--------------------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Field
     - Description
   * - ``servicenow.url``
     - URL of the article on ServiceNow (``kb_view.do``)
   * - ``servicenow.title``
     - Short description
   * - ``servicenow.content``
     - Text of the HTML body, or the wiki text as written
   * - ``servicenow.number``
     - Article number
   * - ``servicenow.knowledge_base``
     - Title of the knowledge base
   * - ``servicenow.language``
     - Language of the article
   * - ``servicenow.created``, ``servicenow.updated``, ``servicenow.valid_to``
     - Dates
   * - ``servicenow.roles``
     - The search roles (see "Permissions"). Set only when the script refers to it

Permissions
===========

The "Permissions" Field and the Script
--------------------------------------

The connector offers who may see a document as ``servicenow.roles``, and the script decides whether to use it.

- If ``role=servicenow.roles`` is specified, the roles of a document are replaced with the value of ``servicenow.roles``. The connector includes the value of the "Permissions" field in ``servicenow.roles``, so the value of the "Permissions" field still applies.
- If no script value refers to ``servicenow.roles``, a document has just the value of the "Permissions" field. No user criteria are read, and every published article is indexed, including those which ServiceNow restricts.

``servicenow.roles`` includes the following:

- The users who may read the article (see below)
- The value of ``default_permissions``
- The value of the "Permissions" field of the data store configuration
- The value of ``public_permissions``, only for an article which is open to everyone

There are no group roles: groups and ServiceNow roles are expanded to their users. An article for which there is no reader, no ``default_permissions`` and no ``public_permissions`` is not indexed, even if the "Permissions" field has a value.

.. warning::

   When using ``servicenow.roles``, remove ``{role}guest`` from the "Permissions" field. The "Create New" screen pre-fills this field with ``{role}guest`` (the role given to anonymous, not logged in, searchers). If it is left in place, it is added to ``servicenow.roles``, and restricted articles are searchable by everyone. If the "Permissions" field or ``default_permissions`` contains the guest role, the connector writes a warning to the log on every crawl.

Who May Read
------------

The readers are the active users, not locked out, who are in the "Can Read" criteria of the knowledge base and of the article (each where there is one), and in none of the "Cannot Read" criteria of either, or the "Cannot Contribute" criteria of the knowledge base.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Criteria list
     - Evaluated conditions
   * - Can Read
     - Users; groups (direct members of active groups); roles (except elevated privilege roles). An inactive criterion grants nothing
   * - Cannot Read, Cannot Contribute
     - Users; groups with their child groups. Inactive criteria and groups count as well

A knowledge base without a "Can Read" criterion is open to everyone only when ``glide.knowman.block_access_with_no_user_criteria`` is ``false``. Its articles without "Can Read" criteria are open to everyone and are given ``public_permissions``. Setting ``public_permissions`` is your statement that everyone it names may read them. Without it, they are found by ``default_permissions`` only, or are not indexed.

``{role}guest`` applies only to anonymous searches; a logged-in |Fess| user does not have the guest role. To show open articles to logged-in users as well, add a permission that they all have (for example, ``{role}guest,{group}staff``).

What Is Left Out
----------------

What cannot be evaluated outside ServiceNow is left out with a warning in the crawler log, and the crawl succeeds. A knowledge base or an article is skipped when:

- A criterion has a condition on company, location or department, is scripted or advanced, has no condition, or has "Match All" with conditions of several kinds
- A "Can Read" criterion has "Match All" with several values in one condition (in a "Cannot Read" or "Cannot Contribute" criterion, each of the values denies)
- A "Cannot Read" or "Cannot Contribute" criterion has a condition on roles
- It belongs to a domain other than global

An article is also skipped when:

- Its "Roles" field is filled
- It has, or has had, knowledge blocks
- It is open to everyone but a criterion denies some users

Contributors, owners, managers, knowledge administrators and ownership groups of a knowledge base, and administrators, are not added. Use ``default_permissions`` for them.

User Name Mapping
-----------------

``user_name`` specifies which field of a ServiceNow user matches the |Fess| user name. Choose a field whose value equals the login name in |Fess| and which users cannot edit themselves.

Names keep their case. A name which several accounts have, ignoring case, is given a role only when all of those accounts are readers. The name ``guest`` and names containing a backslash are never given a role.

.. note::

   After the first crawl, search as a user who is denied an article and as a user who is allowed to read it, and compare the results with ServiceNow.

Removed Content and Revoked Access
==================================

When a script uses ``servicenow.roles``, ``keep_expires_docs=false`` applies unless it is specified in the data store configuration. When a crawl succeeds, the documents that the crawl did not read are deleted. Old documents that carry the role of a user whose access has been revoked are also deleted. A change of a membership takes effect at the next successful crawl.

When ``servicenow.roles`` is not used, the default behavior of |Fess| applies, and content removed from ServiceNow remains searchable until the document expires (the "Delete old documents" setting of the General page, three days by default).

.. warning::

   While crawls are failing, old documents and their roles are not deleted and remain searchable until they expire. Monitor "System Info" -> "Failure URL".

Error Handling
==============

- When the connector notices that a knowledge base, a listing, a page, a field or a record which is referred to (such as the user of a group membership) cannot be read, or a document cannot be indexed, the crawl is treated as failed, and documents from previous crawls are not deleted. The status of the crawler job itself remains ``ok``, so check "System Info" -> "Failure URL" and the crawler log.
- HTTP 429 and 5xx and connection failures are retried up to ``max_retry_count`` times. If there is a ``Retry-After`` header, the connector waits for that time (600 seconds at most).

Limitations
===========

- There is no incremental crawl.
- A large audience means a long list of roles on every document of it.
- Records added or deleted while a table is being read can make that crawl fail.

Troubleshooting
===============

The Crawl Fails
---------------

1. Check ``client_id`` and ``client_secret``, and that the client credentials grant is enabled
2. Check that the integration user can read the tables and fields above, and every published article
3. Check that ``knowledge_bases`` specifies the ``sys_id`` values of active knowledge bases
4. Check that ``url`` is the final URL that is not redirected. The connector does not follow HTTP redirects

Documents Do Not Appear in Search Results
-----------------------------------------

1. Check the crawler log for skipped knowledge bases and articles
2. Check that the article is published, active, and has a "Valid to" date of today or later
3. If the script has ``role=servicenow.roles``, check that the |Fess| user name matches the value (including case) of the field specified by ``user_name``. Articles which are open to everyone need ``public_permissions``
4. If there is no ``role=`` line, check that the "Permissions" field is not empty

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- :doc:`../../admin/failureurl-guide` - Failure URL
- :doc:`../../admin/plugin-guide` - Plugin Management Guide
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
