==================================
Atlassian Connector
==================================

Overview
========

The Atlassian Connector provides functionality to retrieve data from Atlassian products (Jira, Confluence)
and register it in the |Fess| index.

This feature requires the ``fess-ds-atlassian`` plugin.

Supported Products
==================

- Jira (Cloud / Server / Data Center)
- Confluence (Cloud / Server / Data Center)

Prerequisites
=============

1. Plugin installation is required
2. Appropriate authentication credentials for Atlassian products are required
3. For Cloud versions, OAuth 2.0 is available; for Server versions, OAuth 1.0a or Basic authentication is available

Installing the Plugin
---------------------

Install from the admin console under "System" -> "Plugins":

1. Download ``fess-ds-atlassian-X.X.X.jar`` from the `CodeLibs repository <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ (15.8.0 and later are not on Maven Central)
2. Upload and install from the plugin management screen
3. Restart |Fess|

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
     - Company Jira/Confluence
   * - Handler Name
     - JiraDataStore or ConfluenceDataStore
   * - Enabled
     - On

Parameter Configuration
-----------------------

Cloud version (OAuth 2.0) example:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Server version (Basic authentication) example:

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Server version (OAuth 1.0a) example:

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

Parameter List
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``home``
     - Yes
     - Atlassian instance URL
   * - ``deployment``
     - No
     - ``cloud`` for Atlassian Cloud, ``datacenter`` for Data Center or Server (``data_center`` and ``dc`` are also accepted). If omitted, a host name ending in ``.atlassian.net`` is treated as Cloud and anything else as Data Center.
   * - ``is_cloud``
     - No
     - **Deprecated** (use ``deployment``). ``true`` for Cloud, ``false`` for Data Center / Server. It is still honored with a warning in the log, but ``deployment`` takes precedence when both are set. It will be removed in 16.0.
   * - ``auth_type``
     - Yes
     - Authentication type: ``oauth``, ``oauth2``, ``basic``, ``pat``
   * - ``oauth.consumer_key``
     - For OAuth 1.0a
     - Consumer key (usually ``OauthKey``)
   * - ``oauth.private_key``
     - For OAuth 1.0a
     - RSA private key (PEM format)
   * - ``oauth.secret``
     - For OAuth 1.0a
     - Verification code
   * - ``oauth.access_token``
     - For OAuth 1.0a
     - Access token
   * - ``oauth2.client_id``
     - For OAuth 2.0
     - Client ID
   * - ``oauth2.client_secret``
     - For OAuth 2.0
     - Client secret
   * - ``oauth2.access_token``
     - For OAuth 2.0
     - Access token
   * - ``oauth2.refresh_token``
     - No
     - Refresh token (OAuth 2.0)
   * - ``oauth2.token_url``
     - No
     - Token URL (OAuth 2.0, default: ``https://auth.atlassian.com/oauth/token``)
   * - ``oauth2.grant_type``
     - No
     - Grant type (OAuth 2.0): ``authorization_code`` (default) or ``client_credentials``. With ``client_credentials``, only ``oauth2.client_id`` and ``oauth2.client_secret`` are required, and the obtained tokens are not saved back to the data store configuration.
   * - ``basic.username``
     - For Basic auth
     - Username
   * - ``basic.password``
     - For Basic auth
     - Password
   * - ``pat.token``
     - For PAT auth
     - Personal access token (``auth_type=pat``, Data Center only)
   * - ``user_name``
     - For permission sync
     - What a |Fess| user is called. Cloud: ``email`` or ``account_id``. Data Center: ``username`` or ``email``. See "Permission Sync (Experimental)"
   * - ``default_permissions``
     - No
     - Permission sync: permissions added to every document (for example, ``{role}admin``)
   * - ``public_permissions``
     - No
     - Jira permission sync: permissions added to the documents of issues that anyone, including anonymous users, may browse (for example, ``{role}guest``)
   * - ``max_permissions``
     - No
     - Cloud permission sync: the most users and groups that an issue with a security level or a restricted content may have (default: ``1000``)
   * - ``jira.jql``
     - No
     - JQL (Jira only, advanced search conditions). If not specified, all issues (``created is not empty``) are targeted.
   * - ``jira.max_results``
     - No
     - Maximum results per Jira API request (default: ``50``, Jira only)
   * - ``confluence.limit``
     - No
     - Maximum content items per Confluence API request (default: ``25``, Confluence only)
   * - ``issue.jql``
     - No
     - **Deprecated** (use ``jira.jql``). Still honored with a warning in the log; the new name takes precedence when both are set. It will be removed in 16.0.
   * - ``issue_max_results``
     - No
     - **Deprecated** (use ``jira.max_results``). Same handling as above.
   * - ``content_limit``
     - No
     - **Deprecated** (use ``confluence.limit``). Same handling as above.
   * - ``ignore_error``
     - No
     - Whether to continue processing on error (default: ``true``)
   * - ``include_pattern``
     - No
     - URL include pattern (regex)
   * - ``exclude_pattern``
     - No
     - URL exclude pattern (regex)
   * - ``number_of_threads``
     - No
     - Number of threads for parallel processing (default: ``1``)
   * - ``proxy_host``
     - No
     - HTTP proxy hostname
   * - ``proxy_port``
     - No
     - HTTP proxy port number
   * - ``connection_timeout``
     - No
     - HTTP connection timeout (milliseconds, default: ``20000``)
   * - ``read_timeout``
     - No
     - HTTP read timeout (milliseconds, default: ``60000``)
   * - ``read_interval``
     - No
     - Minimum interval between API requests (in milliseconds, default: ``0``). The interval is shared by all threads, so it is kept even when ``number_of_threads`` is greater than ``1``.

Script Configuration
--------------------

For Jira
~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

Available fields:

- ``issue.view_url`` - Issue URL
- ``issue.summary`` - Issue summary
- ``issue.description`` - Issue description
- ``issue.comments`` - Issue comments
- ``issue.last_modified`` - Last modified date
- ``issue.roles`` - Roles of those who may read the issue (see "Permission Sync (Experimental)")

For Confluence
~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

Available fields:

- ``content.view_url`` - Page URL
- ``content.title`` - Page title
- ``content.body`` - Page body
- ``content.comments`` - Page comments
- ``content.last_modified`` - Last modified date
- ``content.roles`` - Roles of those who may read the content (Cloud only; see "Permission Sync (Experimental)")

.. note::
   The Confluence connector retrieves both regular pages (page) and blog posts (blogpost).

Permission Sync (Experimental)
==============================

``JiraDataStore`` can give each document the permissions of its issue, and ``ConfluenceDataStore`` the view permissions of its page or blog post.
It is enabled when a script refers to ``issue.roles`` or ``content.roles``; there is no parameter to switch it on.
Without that reference, the behavior is unchanged.
Confluence permission sync works on Cloud only: on Data Center, a crawl whose script uses ``content.roles`` fails.

Parameters:

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

Script (for Jira; for Confluence, ``role=content.roles``):

::

    role=issue.roles

``public_permissions`` is used by Jira only.

.. warning::

   Remove ``{role}guest`` from the "Permissions" field of the data store setting. A new setting is prefilled with it,
   and if you keep it, every issue and content also appears in searches by users who are not logged in.

``default_permissions`` and the value of the "Permissions" field are added to the source permissions.
Group names are used as they are in Atlassian, so |Fess| users need groups of the same names (from LDAP or an SSO provider, for example).
Atlassian Cloud often hides email addresses. With ``user_name=email``, a user whose address cannot be read is left out and logged;
``account_id`` does not depend on it.

Permissions are those at the time of the crawl, so crawl regularly to apply changes.
When a script refers to the roles, ``keep_expires_docs=false`` applies unless you set the parameter, and a successful crawl
removes the documents it did not read.

Jira Permissions
----------------

``issue.roles`` holds those who have **Browse Projects** in the permission scheme of the project.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Holder
     - Added to the document
   * - Group
     - The group
   * - User, project lead, reporter, current assignee
     - The user
   * - Project role
     - The users and groups of the role in the project
   * - Application access
     - The groups of the application, or of every application for "any logged in user"
   * - Anyone
     - ``public_permissions``
   * - Custom field, service project customer (portal)
     - Nothing

On Cloud, an issue with a security level may be read by those who both may browse the project and are in the level.
The document gets the groups named by both, and the users who are in both once the groups are expanded to their members.
``public_permissions`` is added only when anyone may do both.
The members of a group that is in both are also listed as users, so a large group there can exceed ``max_permissions``.
An issue over ``max_permissions``, or whose level is hidden from the crawl user, counts as one whose permissions cannot be read.

The following are not indexed, and are removed if an earlier crawl indexed them:

- On Data Center, issues that have a security level
- Issues of team-managed (next-gen) projects, whose permissions cannot be read. Each project is logged once
- Issues that nobody may read, when ``default_permissions`` and the "Permissions" field are empty

When Jira refuses the permissions of a project or an issue (403 or 404, for example) or answers with something unexpected, its documents get only ``default_permissions``, and are not indexed if it is empty.
A transient failure (a network error, or 401, 408, 429 or 5xx after retries), and a listing of issues, group members or security level members that is cut short, fail the crawl, so that no document is removed for it.
Comments restricted to a group or role, and internal comments of service projects, are not included in ``issue.comments``.
On Data Center, a comment of a service project is included only when it is marked as public.

The crawl user needs the **Administer Jira** global permission and needs to be able to browse the issues.
With OAuth 2.0, the scopes ``read:jira-work``, ``read:jira-user`` and ``manage:jira-configuration`` are needed.
The crawl fails before anything is stored when the permission endpoints are forbidden or the members of a security level cannot be read.

Confluence Permissions (Cloud)
------------------------------

A content may be read by those who may view its space and who are named by every view restriction that applies to it:
its own and, for a page, those of every page, folder, whiteboard and database above it. A blog post inherits none.
A view restriction names those who may view and those who may edit; an edit restriction alone does not narrow who may view.
With one limiting layer, the document gets its users and groups.
With several, it gets the groups named by all of them, and the users who are in all of them once the groups are expanded to their members.

- Only users and groups with the space permission to view are read. Access given to anything else, such as a space role or a class of users (all licensed users, anonymous users), grants nothing, so anonymous access cannot be detected and ``public_permissions`` is not used.
- When a layer cannot be read (for example, below an embed (Smart Link)), or a restricted content has more than ``max_permissions`` users and groups, the document gets only ``default_permissions``.
- A content with no roles is not indexed, and is removed if an earlier crawl indexed it.
- The crawl fails when a list of contents, restrictions, ancestors, space permissions or group members is cut short, or when reading a permission fails transiently (a network error, or 401, 408, 429 or 5xx after retries), so that no document is removed for it.
- The body and comments are made from the storage format instead of the rendered page, so text that macros such as *Include Page* and *Excerpt Include* take from other content is not indexed.
- Comments cannot be restricted on their own, so all of them are included.

The crawl user needs to be able to view the spaces and content to be indexed.
With OAuth 2.0, the following scopes are needed in addition to those of the content search: ``read:space:confluence``, ``read:page:confluence``,
``read:content.metadata:confluence``, ``read:folder:confluence``, ``read:whiteboard:confluence``, ``read:database:confluence``,
``read:confluence-groups`` and ``read:confluence-user``.
When the permissions cannot be read at all, the crawl fails before anything is stored.

OAuth 2.0 Authentication Setup
==============================

For Cloud Version (Recommended)
-------------------------------

1. Create an application in Atlassian Developer Console
2. Obtain OAuth 2.0 credentials
3. Configure required scopes:

   - Jira: ``read:jira-work``, ``read:jira-user``
   - Confluence: ``search:confluence``, ``read:confluence-content.all``, ``read:confluence-user``
   - Permission sync needs additional scopes (see "Permission Sync (Experimental)")

4. Obtain access token and refresh token

OAuth 1.0a Authentication Setup
===============================

For Server Version
------------------

1. Create an Application Link in Jira or Confluence
2. Generate RSA key pair:

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. Register the public key in the Application Link
4. Set the private key in the parameters

Basic Authentication Setup
==========================

Simple Setup for Server Version
-------------------------------

.. warning::
   Basic authentication is not recommended for security reasons. Use OAuth authentication whenever possible.

When using Basic authentication:

1. Prepare a user account with administrator privileges
2. Set the username and password in the parameters
3. Use HTTPS to ensure secure connections

Advanced JQL Search
===================

Filtering Jira Issues with JQL
------------------------------

Crawl only issues matching specific conditions:

::

    # Specific project only
    jira.jql=project = "MYPROJECT"

    # Exclude specific statuses
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # Specify time period
    jira.jql=updated >= -30d

    # Combination of multiple conditions
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

For JQL details, refer to `Atlassian JQL Documentation <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_.

Usage Examples
==============

Crawling Jira Cloud
-------------------

Parameters:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

Script:

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\nComments:\n" + issue.comments
    last_modified=issue.last_modified

Crawling Confluence Server
--------------------------

Parameters:

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

Script:

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\nComments:\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

Troubleshooting
===============

Authentication Errors
---------------------

**Symptom**: ``401 Unauthorized`` or ``403 Forbidden``

**Check**:

1. Verify authentication credentials are correct
2. For Cloud version, verify appropriate scopes are configured
3. For Server version, verify user has appropriate permissions
4. For OAuth 2.0, check token expiration

Connection Errors
-----------------

**Symptom**: ``Connection refused`` or connection timeout

**Check**:

1. Verify ``home`` URL is correct
2. Check firewall settings
3. Verify Atlassian instance is running
4. Verify the ``deployment`` parameter is correctly set (or, if omitted, that the ``home`` host name matches the deployment)

Cannot Retrieve Data
--------------------

**Symptom**: Crawl succeeds but 0 documents

**Check**:

1. Verify JQL is not too restrictive
2. Verify user has read permission for projects/spaces
3. Verify script settings are correct
4. Check logs for errors

OAuth 2.0 Token Refresh
-----------------------

**Symptom**: Authentication errors occur after some time

**Resolution**:

OAuth 2.0 access tokens have an expiration time. Setting a refresh token enables automatic refresh:

::

    oauth2.refresh_token=your_refresh_token

When tokens are refreshed, the new access token and refresh token are automatically saved back into the data store configuration parameters, so subsequent crawls use the updated tokens (no manual update is required).

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`ds-database` - Database Connector
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- `Atlassian Developer <https://developer.atlassian.com/>`_
