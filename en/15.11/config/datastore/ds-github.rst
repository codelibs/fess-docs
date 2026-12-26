==================================
GitHub Connector
==================================

Overview
========

The GitHub Connector provides functionality to retrieve issues, pull requests and text files from GitHub repositories and register them in the |Fess| index. It uses the GitHub API and authenticates with a personal access token or a GitHub App. Each document can be restricted so that only the users who can view its repository can search it (see "Permissions" below).

This feature requires the ``fess-ds-github`` plugin.

.. note::

   This plugin is new and is positioned as experimental. Parameters and behavior may change in the future. Please send bug reports and feature requests to the repository's `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__.

Supported Content
=================

- Issues (with their comments)
- Pull requests (with their comments and review comments)
- Text files of the default branch (extensions are specified with ``file_suffixes``)

Every crawl is a full crawl.

Choosing Between This and the Git Connector
-------------------------------------------

:doc:`ds-git` also reads repositories. The two overlap only in the text files of the default branch.

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Item
     - Git Connector
     - GitHub Connector
   * - Content
     - Files of any Git repository (including binary formats, through extractors)
     - GitHub issues, pull requests, comments and text files
   * - How it reads
     - Clones the repository and reads the changes since the previous crawl
     - Calls the GitHub API and reads everything every time
   * - Permissions
     - Specified in the data store configuration
     - Can be obtained from the users who can view the repository

Use the Git Connector for source code and for Git servers other than GitHub, and the GitHub Connector for issues, pull requests and per-repository access control. If you use both on the same repository, set ``content=issues,pulls`` on the GitHub Connector so that files are not indexed twice.

Prerequisites
=============

1. |Fess| 15.11 or later is required
2. Plugin installation is required
3. GitHub credentials (a GitHub App installation or a personal access token) are required

Plugin Installation
-------------------

Install from "System" -> "Plugins" in the admin console, or run ``bin/fess-setup install plugin fess-ds-github`` and restart |Fess|. See :doc:`../../admin/plugin-guide` for details.

GitHub Setup
------------

Authenticate with one of the following methods. If ``token`` is specified, ``token`` is used and the GitHub App parameters are not used.

**GitHub App**

1. Create a GitHub App and grant it read access to the Metadata, Contents, Issues and Pull requests repository permissions. If you use ``saml`` or ``verified_email`` for ``user_name``, also grant read access to the organization members.
2. Install the App on the target organization or account.
3. Specify the App ID (or client ID), the installation ID and the private key in ``app_id``, ``installation_id`` and ``private_key``. The private key is an unencrypted PEM (PKCS#1 or PKCS#8), specified on one line with line breaks replaced by ``\n``.

**Personal access token**

Specify the token in ``token``. If you use ``github.roles``, the token needs push access to the repository, because GitHub returns the list of collaborators only to credentials that have sufficient permission on the repository. If the token can also see repositories to which it has no push access, list the repositories with push access in ``repositories``.

``token`` and ``private_key`` are encrypted when saved and are not passed to the script.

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
     - Company GitHub
   * - Handler Name
     - GitHubDataStore
   * - Permissions
     - (leave empty when using ``role=github.roles``; see "Permissions")
   * - Enabled
     - On

Parameter Configuration
-----------------------

Example of authentication with a GitHub App:

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

Example of authentication with a personal access token:

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

Parameter List
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``token``
     - Conditional
     - Personal access token. Required if a GitHub App is not used
   * - ``app_id``
     - Conditional
     - App ID or client ID of the GitHub App. Required if there is no ``token``
   * - ``private_key``
     - Conditional
     - Private key of the GitHub App (a one-line PEM with line breaks written as ``\n``). Required if there is no ``token``
   * - ``installation_id``
     - Conditional
     - Installation ID of the GitHub App. Required if there is no ``token``
   * - ``api_url``
     - No
     - Base URL of the API. For GitHub Enterprise Server, specify ``https://hostname/api/v3`` (default: ``https://api.github.com``)
   * - ``repositories``
     - No
     - Comma-separated list of ``owner/name`` to crawl. If empty, all repositories of the installation are crawled with a GitHub App, and all repositories the token can access with a token
   * - ``include_archived``
     - No
     - Also crawl archived repositories among those obtained from the listing (default: ``false``). Repositories specified in ``repositories`` are always crawled
   * - ``content``
     - No
     - Comma-separated list of ``issues``, ``pulls`` and ``files`` (default: ``issues,pulls,files``)
   * - ``file_suffixes``
     - No
     - Comma-separated list of extensions of the files to index (case-insensitive; default: ``.md,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - No
     - Files larger than this many bytes are skipped (default: ``10485760``)
   * - ``user_name``
     - Conditional
     - The kind of name that corresponds to the |Fess| user name: ``login``, ``verified_email`` or ``saml``. Required if the script uses ``github.roles``
   * - ``default_permissions``
     - No
     - Comma-separated list of permissions added to ``github.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Comma-separated list of permissions added to ``github.roles`` of public repositories
   * - ``max_retry_count``
     - No
     - Number of retries for connection failures and HTTP 5xx (default: ``3``)
   * - ``max_rate_limit_wait``
     - No
     - Upper limit of the total time spent waiting for rate limits to be lifted in one crawl (seconds; default: ``14400``)
   * - ``connection_timeout``
     - No
     - Connection timeout (milliseconds; default: ``10000``)
   * - ``read_timeout``
     - No
     - Read timeout (milliseconds; default: ``30000``)

.. note::

   The crawl fails if ``content``, ``repositories``, ``user_name``, a numeric value or a permission specification is invalid.

Script Configuration
--------------------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Field
     - Types
     - Description
   * - ``github.type``
     - all
     - ``issue``, ``pull_request`` or ``file``
   * - ``github.repository``
     - all
     - ``owner/name``
   * - ``github.url``
     - all
     - URL of the page on GitHub (for files, the ``/blob/`` URL of the default branch)
   * - ``github.title``
     - all
     - The title for issues and pull requests; the path for files
   * - ``github.content``
     - all
     - Body and comments for issues and pull requests (pull requests also include review comments); the contents for files
   * - ``github.number``, ``github.author``, ``github.labels``, ``github.state``
     - issue, pull request
     - Number, login name of the creator, list of label names, state
   * - ``github.created``, ``github.updated``
     - issue, pull request
     - Creation and update timestamps. Files have no value
   * - ``github.path``
     - file
     - Path within the repository
   * - ``github.roles``
     - all
     - The search roles (see "Permissions"). Set only when the script refers to it

Permissions
===========

The "Permissions" Field and the Script
--------------------------------------

- If the script has no ``role=`` line, the roles of a document are only the value of the "Permissions" field of the data store configuration. Collaborators are not retrieved, ``user_name`` is not needed, and ``default_permissions`` and ``public_permissions`` have no effect. The content of private repositories can also be searched by the users specified in the "Permissions" field.
- If ``role=github.roles`` is specified, the roles of a document are replaced with the value of ``github.roles``. The connector includes the value of the "Permissions" field in ``github.roles``, so the value of the "Permissions" field still applies.
- A document with no role at all is not returned by searches.

``github.roles`` includes the following:

- Collaborators who can read the repository (including access through teams, through the organization's base permissions, and as an owner)
- The value of ``default_permissions``
- The value of the "Permissions" field of the data store configuration
- For public repositories, the value of ``public_permissions``

There are no team or group roles.

.. warning::

   When using ``github.roles``, remove ``{role}guest`` from the "Permissions" field. The "Create New" screen pre-fills this field with ``{role}guest`` (the role given to anonymous, not logged in, searchers). If it is left in place, it is added to ``github.roles``, and private content also becomes searchable without logging in. If the "Permissions" field or ``default_permissions`` contains the guest role, the connector writes a warning to the log on every crawl.

User Name Mapping
-----------------

``user_name`` specifies which name of a GitHub user matches the |Fess| user name.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Name used
     - Notes
   * - ``saml``
     - NameID of the SAML identity in the organization
     - The organization must use SAML single sign-on
   * - ``verified_email``
     - Email address in a domain verified by the organization
     - Applies only to organization members. Outside collaborators are not given a role
   * - ``login``
     - GitHub login name
     - Use only in environments where login names are issued from a directory (Enterprise Managed Users, GitHub Enterprise Server). Otherwise, users can choose their own login names, so a login name may match the name of a different person in |Fess|

``saml`` and ``verified_email`` apply to repositories owned by an organization.

Names are used as GitHub returns them. |Fess| compares roles case-sensitively, so a name must match the |Fess| user name including case. Collaborators who have no name, and collaborators whose name cannot be used as a role (such as the guest user name), are excluded and written to the log.

Public Repositories
-------------------

Specify permissions that you want to grant only to public repositories in ``public_permissions``, not in ``default_permissions``. ``internal`` repositories are treated the same as private ones.

``{role}guest`` applies only to anonymous searches; a logged-in |Fess| user does not have the guest role. To show public repositories to logged-in users as well, add a permission that everyone has to ``public_permissions`` (for example, ``{role}guest,{group}staff``).

Removed Content and Revoked Access
==================================

When the script uses ``github.roles``, ``keep_expires_docs=false`` applies unless it is specified in the data store configuration. When a crawl succeeds, the documents that the crawl did not read are deleted. Old documents that carry the role of a user whose access has been revoked are also deleted.

When ``github.roles`` is not used, the default behavior of |Fess| applies, and content deleted on GitHub remains searchable until the document expires (the "Delete old documents" setting of the General page, three days by default).

.. warning::

   While crawls are failing, old documents are not deleted and remain searchable until they expire. The same applies to documents that carry revoked access. Monitor "System Info" -> "Failure URL".

Error Handling
==============

- If listing the repositories, retrieving permissions, retrieving files or the like fails, processing of that repository is aborted and the crawl moves on to the next repository. If a document cannot be indexed, the crawl moves on to the next document.
- If there is even one failure, the crawl is treated as failed at the end, and documents from previous crawls are not deleted. The status of the crawler job itself remains ``ok``, so check "System Info" -> "Failure URL" and the crawler log.
- When the GitHub rate limit is hit, the connector waits until the limit is lifted. It fails if the total waiting time would exceed ``max_rate_limit_wait``.
- Each file requires one request. If a large environment fails because of the rate limit, increase ``max_rate_limit_wait``, or narrow the targets with ``repositories``, ``content`` and ``file_suffixes``.
- Repositories with issues disabled and empty repositories are not failures.

Limitations
===========

- There is no incremental crawl. The comments of a repository are held in memory while that repository is crawled.
- Discussions, Wikis, attachments, file history and branches other than the default branch are not indexed.
- The summary comment written in the body of a pull request review is not indexed (review comments on lines are indexed).
- Symbolic links, submodules and non-text files (files containing NUL characters) are not indexed. Files are read as UTF-8.

Troubleshooting
===============

The Crawl Fails at Start
------------------------

1. Check that ``token``, or all three of ``app_id``, ``private_key`` and ``installation_id``, are specified
2. Check that ``private_key`` is an unencrypted PEM with line breaks written as ``\n``
3. If ``role=github.roles`` is specified, check that ``user_name`` is specified

A Repository Fails
------------------

1. Check that the credentials can access the repository and have the required permissions
2. Check that the repository has not been renamed. The connector does not follow HTTP redirects, so specify the current name
3. With ``user_name=saml``, check that the credentials can access the SAML settings of the organization

Documents Do Not Appear in Search Results
-----------------------------------------

1. If the script has ``role=github.roles``, check that the |Fess| user name matches the name (including case) specified by ``user_name``
2. Check the log to see whether a collaborator was excluded for having no name
3. If there is no ``role=`` line, check that the "Permissions" field is not empty

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`ds-git` - Git Connector
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- :doc:`../../admin/failureurl-guide` - Failure URL
- :doc:`../../admin/plugin-guide` - Plugin Management Guide
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
