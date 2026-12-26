==================================
Redmine Connector
==================================

Overview
========

The Redmine Connector provides functionality to retrieve the issues and Wiki pages of Redmine projects and register them in the |Fess| index. It authenticates with a REST API key. Each document can be restricted so that only the members who can view it in its project can search it (see "Permissions" below).

This feature requires the ``fess-ds-redmine`` plugin.

.. note::

   This plugin is new and is positioned as experimental. Parameters and behavior may change in the future. Please send bug reports and feature requests to the repository's `GitHub Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__.

Supported Content
=================

- Issues (subject, description, notes). Private notes are not indexed
- Wiki pages (the current text is indexed as is; macros such as ``{{include}}`` are not expanded)

Projects with the issue tracking or Wiki module enabled are targeted. Closed projects are also indexed, but archived projects are not.

Every crawl is a full crawl.

Prerequisites
=============

1. |Fess| 15.11 or later is required
2. Plugin installation is required
3. The Redmine REST API must be enabled and an administrator's API key must be available

Plugin Installation
-------------------

Install from "System" -> "Plugins" in the admin console, or run ``bin/fess-setup install plugin fess-ds-redmine`` and restart |Fess|. See :doc:`../../admin/plugin-guide` for details.

Redmine Setup
-------------

1. Enable the REST API under "Administration" -> "Settings" -> "API".
2. Obtain the API key from the account page of an administrator.

.. warning::

   An administrator's API key has all the permissions of the administrator, including writing. This plugin only reads.

``api_key`` is encrypted when saved and is not passed to the script.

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
     - Company Redmine
   * - Handler Name
     - RedmineDataStore
   * - Permissions
     - (leave empty when using ``role=redmine.roles``; see "Permissions")
   * - Enabled
     - On

Parameter Configuration
-----------------------

::

    url=https://redmine.example.com
    api_key=****************************************
    user_name=login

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
     - URL of Redmine (``http`` or ``https``). Include the subpath if Redmine is served under a subpath. It is also the base of the document URLs
   * - ``api_key``
     - Yes
     - An administrator's API key
   * - ``projects``
     - No
     - Comma-separated list of project identifiers. If empty, all projects that are not archived are crawled. Subprojects are not included automatically, so specify them individually
   * - ``content``
     - No
     - Comma-separated list of ``issues`` and ``wiki`` (default: ``issues,wiki``)
   * - ``user_name``
     - Conditional
     - The kind of name that corresponds to the |Fess| user name: ``login`` or ``mail``. Required if the script uses ``redmine.roles``
   * - ``default_permissions``
     - No
     - Comma-separated list of permissions added to ``redmine.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Comma-separated list of permissions added to ``redmine.roles`` of public projects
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

   The crawl fails if ``url``, ``api_key``, ``content``, ``projects``, ``user_name``, a numeric value or a permission specification is invalid.

Script Configuration
--------------------

::

    url=redmine.url
    title=redmine.title
    content=redmine.content
    digest=redmine.content
    last_modified=redmine.updated
    role=redmine.roles

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Field
     - Types
     - Description
   * - ``redmine.type``
     - all
     - ``issue`` or ``wiki``
   * - ``redmine.project``
     - all
     - Project identifier
   * - ``redmine.url``
     - all
     - URL of the page on Redmine
   * - ``redmine.title``
     - all
     - Subject of the issue, or title of the Wiki page
   * - ``redmine.content``
     - all
     - Description and notes for an issue; the Wiki text for a Wiki page
   * - ``redmine.author``
     - all
     - Name of the author
   * - ``redmine.created``, ``redmine.updated``
     - all
     - Creation and update timestamps
   * - ``redmine.number``, ``redmine.tracker``, ``redmine.state``
     - issue
     - Issue number, tracker name, status name
   * - ``redmine.roles``
     - all
     - The search roles (see "Permissions"). Set only when the script refers to it

Permissions
===========

The "Permissions" Field and the Script
--------------------------------------

- If the script has no ``role=`` line, the roles of a document are only the value of the "Permissions" field of the data store configuration. Members are not retrieved, ``user_name`` is not needed, and ``default_permissions`` and ``public_permissions`` have no effect. Private issues can also be searched by the users specified in the "Permissions" field.
- If ``role=redmine.roles`` is specified, the roles of a document are replaced with the value of ``redmine.roles``. The connector includes the value of the "Permissions" field in ``redmine.roles``, so the value of the "Permissions" field still applies.
- A document with no role at all is not returned by searches.

``redmine.roles`` includes the following:

- Of the members of the document's project, the users whose role permits them to view it
- The value of ``default_permissions``
- The value of the "Permissions" field of the data store configuration
- For public projects, the value of ``public_permissions`` (described below)

There are no group roles.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Document
     - Members who are given a role
   * - Wiki pages
     - Members with a role that has the "View wiki" permission
   * - Issues
     - Members with a role that has the "View Issues" permission and who meet one of the following: the issue visibility of the role is "All issues"; the visibility is "All non private issues" and the issue is not private; the member is the author or assignee of the issue; a group the member belongs to is the assignee

Locked users are not given a role.

.. warning::

   When using ``redmine.roles``, remove ``{role}guest`` from the "Permissions" field. The "Create New" screen pre-fills this field with ``{role}guest`` (the role given to anonymous, not logged in, searchers). If it is left in place, it is added to ``redmine.roles``, and private content, including private issues, also becomes searchable without logging in. If the "Permissions" field or ``default_permissions`` contains the guest role, the connector writes a warning to the log on every crawl.

User Name Mapping
-----------------

``user_name`` specifies which name of a Redmine user matches the |Fess| user name.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Name used
     - Notes
   * - ``mail``
     - Email address of the account
     - Use in environments where |Fess| user names are email addresses
   * - ``login``
     - Redmine login ID
     - Use only in environments where Redmine and |Fess| accounts are issued from the same directory. In a Redmine that allows users to register themselves, users can choose their own login IDs, so a login ID may match the name of a different person in |Fess|

Names are used as Redmine returns them. |Fess| compares roles case-sensitively, so a name must match the |Fess| user name including case. Users whose name cannot be used as a role (such as the guest user name, or a name containing a backslash) are excluded and written to the log.

Public Projects
---------------

If ``public_permissions`` is not specified, ``redmine.roles`` names only the same people as for a private project, even for public projects. Specifying it means that you yourself have judged that everyone in the specified audience may view the issues and Wiki of public projects. The connector does not check what the "Non member" role and the "Anonymous" role of Redmine permit. ``public_permissions`` is not added to private issues, or to projects that have the "Non member" or "Anonymous" group as a member. Specify permissions that you want to grant only to public projects here, not in ``default_permissions``.

``{role}guest`` applies only to anonymous searches; a logged-in |Fess| user does not have the guest role. To show public projects to logged-in users as well, add a permission that everyone has (for example, ``{role}guest,{group}staff``).

Removed Content and Revoked Access
==================================

When the script uses ``redmine.roles``, ``keep_expires_docs=false`` applies unless it is specified in the data store configuration. When a crawl succeeds, the documents that the crawl did not read are deleted. Old documents that carry the role of a user whose access has been revoked are also deleted.

When ``redmine.roles`` is not used, the default behavior of |Fess| applies, and content deleted in Redmine remains searchable until the document expires (the "Delete old documents" setting of the General page, three days by default).

.. warning::

   While crawls are failing, old documents are not deleted and remain searchable until they expire. The same applies to documents that carry revoked access. Monitor "System Info" -> "Failure URL".

Error Handling
==============

- If reading a project, a list, members, an issue or a Wiki page fails, processing of that project is aborted and the crawl moves on to the next project. If a document cannot be indexed, the crawl moves on to the next document.
- If there is even one failure, the crawl is treated as failed at the end, and documents from previous crawls are not deleted. The status of the crawler job itself remains ``ok``, so check "System Info" -> "Failure URL" and the crawler log.
- HTTP 429 and 5xx and connection failures are retried up to ``max_retry_count`` times. If there is a ``Retry-After`` header, the connector waits for that time (600 seconds at most).

Limitations
===========

- Tracker restrictions of roles are not applied. A role that shows issues of only some trackers is treated as showing issues of all trackers (because the REST API does not return this restriction). Do not index the affected projects.
- In public projects, documents are also shown to members whose role lets them see a narrower range than "Non member", if ``public_permissions`` specifies a permission that those members have.
- The following people cannot search content even though they can view it in Redmine: administrators who are not members (use ``default_permissions``), non-members who can view an issue as its author or assignee, and people who can view a project through the membership settings of "Non member" or "Anonymous".
- Custom fields, attachments, forums, news, documents, files and the history of Wiki pages are not indexed.
- There is no incremental crawl. Issues and Wiki pages each require one request.
- If an issue is deleted while the list is being read, another issue may be skipped until the next crawl. If an issue is deleted before it is read, that crawl fails.

Troubleshooting
===============

The Crawl Fails
---------------

1. Check that the Redmine REST API is enabled and that ``api_key`` belongs to an administrator
2. Check that ``url`` is the final URL that is not redirected. The connector does not follow HTTP redirects
3. Check that ``projects`` specifies identifiers rather than project names, and that no archived project is specified

Documents Do Not Appear in Search Results
-----------------------------------------

1. If the script has ``role=redmine.roles``, check that the |Fess| user name matches the name (including case) specified by ``user_name``
2. Check that the role of the project member permits viewing
3. If there is no ``role=`` line, check that the "Permissions" field is not empty

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- :doc:`../../admin/failureurl-guide` - Failure URL
- :doc:`../../admin/plugin-guide` - Plugin Management Guide
- `fess-ds-redmine <https://github.com/codelibs/fess-ds-redmine>`__
