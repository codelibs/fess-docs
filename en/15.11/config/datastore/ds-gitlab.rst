==================================
GitLab Connector
==================================

Overview
========

The GitLab Connector provides functionality to retrieve issues, merge requests, text files and project Wiki pages from a self-managed GitLab and register them in the |Fess| index. It authenticates with an access token. Each document can be restricted so that only the members who can view it in its project can search it (see "Permissions" below).

This feature requires the ``fess-ds-gitlab`` plugin.

.. note::

   This plugin is new and is positioned as experimental. Parameters and behavior may change in the future. Please send bug reports and feature requests to the repository's `GitHub Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__.

Supported Content
=================

- Issues, incidents and tasks (with their descriptions and comments)
- Merge requests (with their descriptions and comments)
- Text files of the default branch (extensions are specified with ``file_suffixes``)
- Project Wiki pages

Features that are disabled in a project are not read. Archived projects are also indexed. Confidential issues, internal notes, system notes (such as "changed the title") and content written by banned users are not indexed.

Every crawl is a full crawl.

Prerequisites
=============

1. |Fess| 15.11 or later is required
2. Plugin installation is required
3. A GitLab access token is required

Plugin Installation
-------------------

Install from "System" -> "Plugins" in the admin console, or run ``bin/fess-setup install plugin fess-ds-gitlab`` and restart |Fess|. See :doc:`../../admin/plugin-guide` for details.

GitLab Setup
------------

Create an access token with the ``read_api`` scope. Only an administrator's token returns the email addresses of users, so an administrator's token is required to use ``user_name=email``. When you use an administrator's token in an environment where Admin Mode is enabled, the ``admin_mode`` scope is also required.

.. warning::

   The token can read all content that its owner can access.

If you do not use ``user_name=email``, another account that is at least a Reporter in every project to be crawled also works. In this case, specify the target projects in ``projects``. If the token cannot read the issues of a project, the crawl fails.

``token`` is encrypted when saved and is not passed to the script.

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
     - Company GitLab
   * - Handler Name
     - GitLabDataStore
   * - Permissions
     - (leave empty when using ``role=gitlab.roles``; see "Permissions")
   * - Enabled
     - On

Parameter Configuration
-----------------------

::

    url=https://gitlab.example.com
    token=glpat-********************
    user_name=username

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
     - URL of GitLab (``http`` or ``https``). Include the subpath if GitLab is served under a subpath
   * - ``token``
     - Yes
     - Access token
   * - ``projects``
     - No
     - Comma-separated list of full project paths such as ``group/subgroup/project``. If empty, all projects that the token can list are crawled. With a non-administrator token, this also includes public and internal projects that the account is not a member of
   * - ``content``
     - No
     - Comma-separated list of ``issues``, ``merge_requests``, ``files`` and ``wiki`` (default: all)
   * - ``file_suffixes``
     - No
     - Comma-separated list of extensions of the files to index (case-insensitive; default: ``.md,.markdown,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - No
     - Files larger than this many bytes are skipped (default: ``10485760``)
   * - ``user_name``
     - Conditional
     - The kind of name that corresponds to the |Fess| user name: ``username`` or ``email``. Required if the script uses ``gitlab.roles``
   * - ``default_permissions``
     - No
     - Comma-separated list of permissions added to ``gitlab.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Comma-separated list of permissions added to ``gitlab.roles`` of content that anyone can view in public projects
   * - ``internal_permissions``
     - No
     - Comma-separated list of permissions added to ``gitlab.roles`` of content that all logged-in users can view in internal projects. The guest role cannot be specified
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

   The crawl fails if ``url``, ``token``, ``content``, ``projects``, ``user_name``, a numeric value or a permission specification is invalid.

Script Configuration
--------------------

::

    url=gitlab.url
    title=gitlab.title
    content=gitlab.content
    digest=gitlab.content
    last_modified=gitlab.updated
    role=gitlab.roles

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Field
     - Types
     - Description
   * - ``gitlab.type``
     - all
     - ``issue``, ``merge_request``, ``file`` or ``wiki``
   * - ``gitlab.project``
     - all
     - Full path of the project
   * - ``gitlab.url``
     - all
     - URL of the page on GitLab
   * - ``gitlab.title``
     - all
     - The title for issues, merge requests and Wiki pages; the path for files
   * - ``gitlab.content``
     - all
     - Description and comments, file contents, or the Wiki body
   * - ``gitlab.path``
     - file
     - Path within the repository
   * - ``gitlab.number``, ``gitlab.author``, ``gitlab.labels``, ``gitlab.state``
     - issue, merge request
     - Number within the project, user name of the creator, list of label names, state
   * - ``gitlab.created``, ``gitlab.updated``
     - issue, merge request
     - Creation and update timestamps. Files and Wiki pages have no value
   * - ``gitlab.roles``
     - all
     - The search roles (see "Permissions"). Set only when the script refers to it

Permissions
===========

The "Permissions" Field and the Script
--------------------------------------

- If the script has no ``role=`` line, the roles of a document are only the value of the "Permissions" field of the data store configuration. Members are not retrieved, ``user_name`` is not needed, and ``default_permissions``, ``public_permissions`` and ``internal_permissions`` have no effect. The content of private projects can also be searched by the users specified in the "Permissions" field.
- If ``role=gitlab.roles`` is specified, the roles of a document are replaced with the value of ``gitlab.roles``. The connector includes the value of the "Permissions" field in ``gitlab.roles``, so the value of the "Permissions" field still applies.
- A document with no role at all is not returned by searches.

``gitlab.roles`` includes the following:

- Of the members of the document's project (direct, through a group, or through an invited group), the users who meet the conditions in the table below
- The value of ``default_permissions``
- The value of the "Permissions" field of the data store configuration
- For public or internal projects, the value of ``public_permissions`` or ``internal_permissions``

There are no group roles.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Document
     - Members who are given a role
   * - Issues, Wiki pages
     - Guest or higher
   * - Merge requests, files
     - Reporter or higher

This condition is the same for private, internal and public projects. Blocked, deactivated, banned and locked users, and memberships whose expiration date is today or earlier, are not given a role.

When ``gitlab.roles`` is used, a type of content that has no viewer either among the members or in the permission parameters (such as ``default_permissions``) is not indexed, regardless of the contents of the "Permissions" field.

.. warning::

   When using ``gitlab.roles``, remove ``{role}guest`` from the "Permissions" field. The "Create New" screen pre-fills this field with ``{role}guest`` (the role given to anonymous, not logged in, searchers). If it is left in place, it is added to ``gitlab.roles``, and private content also becomes searchable without logging in. If the "Permissions" field or ``default_permissions`` contains the guest role, the connector writes a warning to the log on every crawl.

User Name Mapping
-----------------

``user_name`` specifies which name of a GitLab user matches the |Fess| user name.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Name used
     - Notes
   * - ``email``
     - Primary email address of the account
     - An administrator's token is required. Accounts that have not been confirmed are not given a role. Check whether GitLab makes email address confirmation mandatory
   * - ``username``
     - GitLab user name
     - Use only in environments where GitLab and |Fess| accounts are issued from the same directory. If users can choose their own user names, a user name may match the name of a different person in |Fess|

Names are used as GitLab returns them. |Fess| compares roles case-sensitively, so a name must match the |Fess| user name including case. Users whose name matches the |Fess| guest user name (``guest``), and users whose name contains a backslash, are not given a role.

Public and Internal Projects
----------------------------

If ``public_permissions`` and ``internal_permissions`` are not specified, ``gitlab.roles`` names only the same people as for a private project, even for public and internal projects. Specifying them means that you yourself have judged that the specified audience may view the project.

- ``public_permissions`` is added to the documents of public projects. If you specify ``{role}guest``, they appear in anonymous searches. Check whether GitLab also makes public projects available to people who are not logged in.
- ``internal_permissions`` is added to the documents of internal projects. Do not specify a permission held by GitLab external users. External users may not be able to view internal projects.

Neither is added to the content of features that are set to "Only project members".

``{role}guest`` applies only to anonymous searches; a logged-in |Fess| user does not have the guest role. To show public projects to logged-in users as well, add a permission that everyone has (for example, ``{role}guest,{group}staff``).

Removed Content and Revoked Access
==================================

When the script uses ``gitlab.roles``, ``keep_expires_docs=false`` applies unless it is specified in the data store configuration. When a crawl succeeds, the documents that the crawl did not read are deleted. Old documents that carry the role of a user whose access has been revoked are also deleted. Changes to members, visibility and features take effect from the next successful crawl.

When ``gitlab.roles`` is not used, the default behavior of |Fess| applies, and content deleted on GitLab remains searchable until the document expires (the "Delete old documents" setting of the General page, three days by default).

.. warning::

   While crawls are failing, old documents are not deleted and remain searchable until they expire. The same applies to documents that carry revoked access. Monitor "System Info" -> "Failure URL".

Error Handling
==============

- If reading a project, a list, members, an item or a file fails, processing of that project is aborted and the crawl moves on to the next project. If a document cannot be indexed, the crawl moves on to the next document.
- If there is even one failure, the crawl is treated as failed at the end, and documents from previous crawls are not deleted. The status of the crawler job itself remains ``ok``, so check "System Info" -> "Failure URL" and the crawler log.
- HTTP 429 and 5xx and connection failures are retried up to ``max_retry_count`` times. If there is a ``Retry-After`` header, the connector waits for that time (600 seconds at most).

Limitations
===========

Limitations on permissions:

- Restrictions that GitLab checks on every request are not applied. These are IP address restrictions, external authorization, enforcement of group SAML single sign-on, mandatory two-factor authentication and acceptance of terms of service. Members who cannot access GitLab because of these can still search the documents. Do not index the affected projects.
- The following people cannot search content even though they can view it in GitLab:

  - Administrators and auditors who are not members (use ``default_permissions``)
  - For merge requests and files, Planners, and Guests of public or internal projects
  - People who are not members of a public or internal project (unless specified with the permission parameters above)
  - When a non-administrator token is used, members of invited private groups that the owner cannot see
  - Members who have access only through a custom role that adds permissions to a lower base role

Limitations on content:

- Group Wikis, epics, snippets, commit comments, releases, attachments, pipelines, job logs, Service Desk tickets, test cases, branches other than the default branch, symbolic links and submodules are not indexed. For files managed with Git LFS, the pointer file is indexed. Non-text files (files containing NUL characters) are not indexed, and files are read as UTF-8.
- There is no incremental crawl. Issues, merge requests and files each require one or more requests.
- If an item is deleted while a project is being read, the crawl may fail, or another item may be skipped until the next crawl.

Troubleshooting
===============

The Crawl Fails
---------------

1. Check that ``url`` is the final URL that is not redirected. The connector does not follow HTTP redirects
2. Check that ``token`` is valid and has the ``read_api`` scope
3. With ``user_name=email``, check that it is an administrator's token
4. With a non-administrator token, check that it is at least a Reporter in all the projects in ``projects``

Documents Do Not Appear in Search Results
-----------------------------------------

1. If the script has ``role=gitlab.roles``, check that the |Fess| user name matches the name (including case) specified by ``user_name``
2. Check the log for messages that content is not indexed because there is no viewer, and for warnings about excluded users
3. If there is no ``role=`` line, check that the "Permissions" field is not empty

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`ds-git` - Git Connector
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- :doc:`../../admin/failureurl-guide` - Failure URL
- :doc:`../../admin/plugin-guide` - Plugin Management Guide
- `fess-ds-gitlab <https://github.com/codelibs/fess-ds-gitlab>`__
