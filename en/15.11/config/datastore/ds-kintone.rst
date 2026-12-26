==================================
kintone Connector
==================================

Overview
========

The kintone Connector provides functionality to retrieve the records of kintone apps and register them in the |Fess| index. It signs in with the login name and password of a kintone user. Each document can be restricted so that only the users who may view it in kintone can search it (see "Permissions" below).

This feature requires the ``fess-ds-kintone`` plugin.

.. note::

   This plugin is new and is positioned as experimental. Parameters and behavior may change in the future. Please send bug reports and feature requests to the repository's `GitHub Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__.

Supported Content
=================

One document is created for each record of the apps you list. It is made of the fields of the record, including the fields inside tables. Rich text is indexed without its markup, and a file field as the names of its files.

Record comments, the contents of attached files, related records lists and the threads of spaces are not indexed.

Every crawl is a full crawl.

Prerequisites
=============

1. |Fess| 15.11 or later is required
2. Plugin installation is required
3. A kintone user for crawling is required, with password authentication available

Plugin Installation
-------------------

Install from "System" -> "Plugins" in the admin console, or run ``bin/fess-setup install plugin fess-ds-kintone`` and restart |Fess|. See :doc:`../../admin/plugin-guide` for details.

kintone Setup
-------------

Create a user for crawling and give it the following:

- The right to view all records and fields of every app to be indexed
- When using ``kintone.roles``, the right to manage each of those apps (reading their permissions requires it)
- Membership of each private space which holds one of the apps

.. warning::

   Such a user is a powerful account. This plugin only reads.

Note the following about authentication:

- Password authentication does not work for a user with two-factor authentication
- Where cybozu.com allows signing in with SAML only, just cybozu.com administrators can use password authentication
- Basic authentication and client certificates are not supported
- An IP address restriction has to let the |Fess| server in

``password`` is encrypted when saved and is not passed to the script.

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
     - Company kintone
   * - Handler Name
     - KintoneDataStore
   * - Permissions
     - (leave empty when using ``role=kintone.roles``; see "Permissions")
   * - Enabled
     - On

Parameter Configuration
-----------------------

::

    url=https://example.cybozu.com
    login_name=fess-crawler
    password=********
    apps=1,2
    user_name=code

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
     - URL of your kintone domain (``http`` or ``https``). It is also the base of the document URLs
   * - ``login_name``
     - Yes
     - Login name of the user who crawls
   * - ``password``
     - Yes
     - Password of that user
   * - ``apps``
     - Yes
     - Comma-separated list of app IDs: the number in the URL of an app, ``/k/<app ID>/``
   * - ``user_name``
     - Conditional
     - The kind of name that corresponds to the |Fess| user name: ``code`` (the login name) or ``email``. Required if the script uses ``kintone.roles``
   * - ``default_permissions``
     - No
     - Comma-separated list of permissions added to ``kintone.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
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

   The crawl fails if ``url``, ``login_name``, ``password``, ``apps``, ``user_name``, a numeric value or a permission specification is invalid.

Script Configuration
--------------------

::

    url=kintone.url
    title=kintone.title
    content=kintone.content
    digest=kintone.content
    last_modified=kintone.updated
    role=kintone.roles

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Field
     - Description
   * - ``kintone.url``
     - URL of the record
   * - ``kintone.title``
     - Value of the title field of the app, or ``<app name> #<record ID>``
   * - ``kintone.content``
     - Values of the fields of the record, one per line
   * - ``kintone.app_id``, ``kintone.app_name``
     - ID and name of the app
   * - ``kintone.record_id``
     - Record ID
   * - ``kintone.creator``, ``kintone.modifier``
     - Names of who created and last changed the record
   * - ``kintone.created``, ``kintone.updated``
     - Creation and update timestamps
   * - ``kintone.roles``
     - The search roles (see "Permissions"). Set only when the script refers to it

Permissions
===========

The "Permissions" Field and the Script
--------------------------------------

The connector offers who may see a document as ``kintone.roles``, and the script decides whether to use it.

- If ``role=kintone.roles`` is specified, the roles of a document are replaced with the value of ``kintone.roles``. The connector includes the value of the "Permissions" field in ``kintone.roles``, so the value of the "Permissions" field still applies.
- If no script value refers to ``kintone.roles``, a document has just the value of the "Permissions" field, and **no permission of kintone is read or applied**. Every field of every record of the listed apps is indexed, including apps with record or field permissions, and is found by whoever that field names. ``user_name`` is not needed, and ``default_permissions`` has no effect.

``kintone.roles`` includes the following:

- The users who may view the records of the app (see below)
- The value of ``default_permissions``
- The value of the "Permissions" field of the data store configuration

There are no group roles. A record for which this list is empty is not indexed.

.. warning::

   When using ``kintone.roles``, remove ``{role}guest`` from the "Permissions" field. The "Create New" screen pre-fills this field with ``{role}guest`` (the role given to anonymous, not logged in, searchers). If it is left in place, it is added to ``kintone.roles``, and the records are searchable by everyone without logging in. If the "Permissions" field or ``default_permissions`` contains the guest role, the connector writes a warning to the log on every crawl.

Who Is Given a Role
-------------------

- Users who are active and use kintone. Guest users and suspended users are not given a role
- App permissions: the first row which matches a user decides whether the user may view records. A user whom no row matches may not. Rows which name users, groups, everyone, organizations (with or without those below them) and the creator of the app are evaluated
- Private spaces: an app in a private space is limited to the members of the space. Apps in guest spaces are not supported, and make the crawl fail
- Record permissions: an app which has any record permission is skipped as a whole, with a warning, and its documents of earlier crawls are removed
- Field permissions: a field with permissions is left out for everyone, including the fields of a field group with permissions

Permission changes take effect at the next crawl.

User Name Mapping
-----------------

``user_name`` specifies which name of a kintone user matches the |Fess| user name. A name must match including case.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Name used
     - Notes
   * - ``code``
     - Login name
     - Use where |Fess| users are named by their cybozu.com login name, for example from the same directory
   * - ``email``
     - Email address of the user
     - A user without one, or who shares it with another active user, is not given a role

What You Have to Check
----------------------

The API does not tell the connector the following, so it cannot apply them:

- **App groups**: the kintone system administration can deny the use of all apps of an app group to some users. Do not list an app whose app group denies anyone, because those users would still find its records in |Fess|
- **Access between organizations**: "Block access between organizations" of cybozu.com has to be off. When it is on, the user who crawls may see only a part of the members of an organization or group, and a user missing from a row which denies access could be allowed by a later row
- **Dynamic groups**: if the permissions of an app deny a group whose members are decided by conditions, check that those users do not find the records of the app in |Fess|

Removed Content and Revoked Access
==================================

When a script uses ``kintone.roles``, ``keep_expires_docs=false`` applies unless it is specified in the data store configuration. When a crawl succeeds, the documents that the crawl did not read are deleted. Old documents that carry the role of a user whose access has been revoked are also deleted.

When ``kintone.roles`` is not used, the default behavior of |Fess| applies, and content deleted in kintone remains searchable until the document expires (the "Delete old documents" setting of the General page, three days by default).

.. warning::

   While crawls are failing, old documents are not deleted and remain searchable until they expire. The same applies to documents that carry revoked access. Monitor "System Info" -> "Failure URL".

Error Handling
==============

- If an app, a permission, a space, a list of users or a list of records cannot be read, or a document cannot be indexed, the crawl is treated as failed, and documents from previous crawls are not deleted. The status of the crawler job itself remains ``ok``, so check "System Info" -> "Failure URL" and the crawler log.
- HTTP 429 and 5xx and connection failures are retried up to ``max_retry_count`` times. If there is a ``Retry-After`` header, the connector waits for that time (600 seconds at most).

Limitations
===========

- Records can be found by fewer people than in kintone: nobody finds the records of an app with record permissions, or what is in a field with permissions, even those kintone allows (when using ``kintone.roles``).
- The cybozu.com ``Administrator`` account is not given a role. Use ``default_permissions`` for administrators.
- There is no incremental crawl.
- kintone limits the number of API requests of each app per day. A crawl takes a few requests per app, and one for each 500 records.

Troubleshooting
===============

The Crawl Fails
---------------

1. Check that the user can view the records and fields of the apps and, when using ``kintone.roles``, can manage the apps
2. Check that the user has no two-factor authentication and is allowed to use password authentication
3. Check that no app in a guest space is listed in ``apps``
4. Check that ``url`` is the final URL that is not redirected. The connector does not follow HTTP redirects

Documents Do Not Appear in Search Results
-----------------------------------------

1. If the script has ``role=kintone.roles``, check that the |Fess| user name matches the name (including case) specified by ``user_name``
2. Check the app permissions, and that the app has no record permissions
3. If there is no ``role=`` line, check that the "Permissions" field is not empty

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- :doc:`../../admin/failureurl-guide` - Failure URL
- :doc:`../../admin/plugin-guide` - Plugin Management Guide
- `fess-ds-kintone <https://github.com/codelibs/fess-ds-kintone>`__
