=====================================
What |Fess| Can Crawl: Connector List
=====================================

Introduction
============

This page lists the sources that |Fess|, an open source enterprise search server under the Apache License 2.0, can make searchable.
For each source, it shows what is imported and whether the permissions of the source come with it.
The content is based on |Fess| 15.10, and the plugins listed here are published as version 15.10.0.

|Fess| collects content in two ways.

- **Crawling**: |Fess| follows links on web sites, and walks directories on file servers and object storage
- **Data store plugins** (``fess-ds-*``): A plugin reads records or files from a service through its API, a database, or a file

Check Permissions Before You Crawl
==================================

A new crawl configuration, whether for the web, a file system, or a data store, has ``{role}guest`` in **Permissions**.
Users who are not logged in have that role, so as it is, they can find every document the configuration registers, **including documents that are restricted at the source**.

To limit who sees what, do one of the following before the first crawl.

- Delete ``{role}guest`` from **Permissions**, and enter the groups or roles that should see the documents, or let the permissions of the source provide them
- Turn on **Login Required** in **System** → **General**, so that nobody can search without logging in. Logged-in users do not have the ``guest`` role unless it is assigned to them, so they see only the documents whose other roles they have. A document whose only role is ``guest`` is then hidden from them

Importing the permissions of a source is only half of the work: the users who search must have the same user or group names in |Fess|, through LDAP, Active Directory, or single sign-on.
Permissions are written to the index when a document is crawled, so a change at the source does not take effect in search until the document is crawled again.
The ``guest`` role is also given to the built-in ``admin`` user, so test with other users.

Web Sites, File Systems, and Object Storage
===========================================

These sources are crawled from **Crawler** → **Web** or **Crawler** → **File System**.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Source
     - What is imported
     - Permissions of the source
   * - `Web sites (HTTP, HTTPS) <https://fess.codelibs.org/stable/admin/webconfig-guide.html>`__
     - Pages and files reached by following links
     - No. Only the **Permissions** of the crawl configuration apply
   * - `Windows file shares and NAS (SMB) <https://fess.codelibs.org/stable/admin/fileconfig-guide.html>`__
     - Files under ``smb://`` and ``smb1://`` paths
     - Yes, by default: the access control list (ACL) of each file. Share permissions are not read
   * - `Local and mounted directories <https://fess.codelibs.org/stable/admin/fileconfig-guide.html>`__
     - Files under ``file:`` paths on the |Fess| server
     - Yes, by default: the ACL on Windows. On Linux, only the file's owner and group, even when the group has no read permission; POSIX ACLs, including those of a mounted NAS, are not read
   * - `FTP servers <https://fess.codelibs.org/stable/admin/fileconfig-guide.html>`__
     - Files under ``ftp://`` paths
     - Yes, by default: the owner and group that the server returns, even when the group has no read permission
   * - `Amazon S3 and S3-compatible storage <https://fess.codelibs.org/stable/admin/fileconfig-guide.html>`__
     - Objects under ``s3://`` paths, with the ``fess-storage-s3`` plugin
     - No
   * - `Google Cloud Storage <https://fess.codelibs.org/stable/admin/fileconfig-guide.html>`__
     - Objects under ``gcs://`` paths, with the ``fess-storage-gcs`` plugin
     - No

The two storage plugins are included in the Docker image. With the ZIP, RPM, or DEB packages, install them first.
For details on file servers, see :doc:`file-server-search`.
Pages that build their content with JavaScript need the `Playwright crawler plugin <https://fess.codelibs.org/stable/config/crawler-advanced.html>`__.

Data Store Plugins
==================

With the ZIP, RPM, or DEB packages, data store plugins are added from **System** → **Plugin** (restart |Fess| afterwards).
With Docker, list them in ``FESS_PLUGINS``, for example ``fess-ds-slack:15.10.0``, because plugins installed from the admin console are lost when the container is re-created.
Then create a configuration in **Crawler** → **Data Store**.

In the last column, **Yes** means that the plugin reads permissions from the source.
Unless noted otherwise, they reach the documents only when the script of the data store configuration maps them to ``role``, as shown in that column.

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - Source and plugin
     - What is imported
     - Permissions of the source
   * - `Box <https://fess.codelibs.org/stable/config/datastore/ds-box.html>`__ (``fess-ds-box``)
     - Files of the users in your enterprise
     - Yes: collaborations on files and folders. Map ``role=file.roles``
   * - `Dropbox <https://fess.codelibs.org/stable/config/datastore/ds-dropbox.html>`__ (``fess-ds-dropbox``)
     - Files and Dropbox Paper documents
     - Partly, for team accounts: a member's files get that member. Files in team folders get **every member of the team**, because the membership of the folder is not read. Sharing of individual files is not read. Map ``role=file.roles`` or ``role=paper.roles``
   * - `Google Drive <https://fess.codelibs.org/stable/config/datastore/ds-gsuite.html>`__ (``fess-ds-gsuite``)
     - Files in Google Drive
     - Yes: Drive sharing. Link-only sharing gives no access. In shared drives, folder permissions are not read, so a file in a folder with limited access is treated as visible to every member of the shared drive. Map ``role=file.roles``
   * - `OneDrive <https://fess.codelibs.org/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Files in OneDrive and other Microsoft 365 drives
     - Yes: the users and groups with access to each file, plus the owner of a user's OneDrive. Every file in the drive of a Microsoft 365 group also gets the whole group, even when the file is restricted to fewer people. Map ``role=file.roles``
   * - `Microsoft Teams <https://fess.codelibs.org/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Channel messages, and the messages of a chat given by ``chat_id``
     - Yes: channel or chat members. Map ``role=message.roles``
   * - `OneNote <https://fess.codelibs.org/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Notebooks of users, groups, and sites
     - Partly: the owner of a user or group notebook. Site notebooks: no. Map ``role=notebook.roles``
   * - `SharePoint Online <https://fess.codelibs.org/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - List items and pages. Document libraries as one entry each (their files are imported by the OneDrive data store)
     - Lists and pages: no. Document library entries: the permissions at the root of the library, with ``role=doclib.roles``
   * - `SharePoint Server <https://fess.codelibs.org/stable/config/datastore/ds-sharepoint.html>`__ (``fess-ds-sharepoint``)
     - Document library files, list items, and attachments of an on-premises server
     - Yes, applied without a script entry: SharePoint users and groups
   * - `Confluence and Jira <https://fess.codelibs.org/stable/config/datastore/ds-atlassian.html>`__ (``fess-ds-atlassian``)
     - Confluence content and Jira issues (Cloud, Server, Data Center)
     - No
   * - `Slack <https://fess.codelibs.org/stable/config/datastore/ds-slack.html>`__ (``fess-ds-slack``)
     - Channel messages and, optionally, files. No direct messages
     - Yes, when enabled: members of private channels. Set ``include_private=true`` and ``permission_sync=true``, and map ``role=message.roles``. Without ``permission_sync``, private channel messages get only the **Permissions** of the configuration
   * - `Notion <https://fess.codelibs.org/stable/config/datastore/ds-notion.html>`__ (``fess-ds-notion``)
     - Pages and database rows shared with the integration
     - No: the Notion API does not expose them
   * - `Backlog <https://fess.codelibs.org/stable/config/datastore/ds-backlog.html>`__ (``fess-ds-backlog``)
     - Issues, Wiki pages, Documents, and files
     - Yes: project members. Map ``role=backlog.roles``
   * - `Git repositories <https://fess.codelibs.org/stable/config/datastore/ds-git.html>`__ (``fess-ds-git``)
     - Files in a repository
     - No
   * - `Salesforce <https://fess.codelibs.org/stable/config/datastore/ds-salesforce.html>`__ (``fess-ds-salesforce``)
     - Standard and custom objects
     - No
   * - `Databases <https://fess.codelibs.org/stable/config/datastore/ds-database.html>`__ (``fess-ds-db``)
     - Rows returned by your SQL query, over JDBC
     - Not automatically: your script can set ``role`` from a column
   * - `CSV files <https://fess.codelibs.org/stable/config/datastore/ds-csv.html>`__ (``fess-ds-csv``)
     - Rows of CSV files
     - Not automatically: your script can set ``role`` from a column
   * - `JSON files <https://fess.codelibs.org/stable/config/datastore/ds-json.html>`__ (``fess-ds-json``)
     - Records of JSON and JSON Lines files on the server
     - Not automatically: your script can set ``role`` from a field
   * - `Wikipedia <https://fess.codelibs.org/stable/config/datastore/ds-wikipedia.html>`__ (``fess-ds-wikipedia``)
     - Pages in dumps of Wikipedia and other MediaWiki sites
     - No

Remember that the **Permissions** of the configuration are usually added to the roles taken from the source, so ``{role}guest`` left there makes those documents visible to users who are not logged in.
Google Drive, Dropbox, databases, CSV files, and JSON files are different when ``role`` is mapped: the script value replaces the **Permissions** field.
For databases, CSV files, and JSON files, the value must be a role string such as ``1alice`` (user), ``2sales`` (group), or ``Rguest``, not a plain name.
Each plugin has its own conditions, such as the form of the user names and what happens to shared links. Read its configuration page, and test with a user who must not see a document.

If Your Source Is Not Listed
============================

You can write a data store plugin (:doc:`guide-17`), or register documents through the API (:doc:`guide-11`).

Next Steps
==========

- How data store settings, scripts, labels, and schedules work: :doc:`datastore-basics`
- Restricting results by user and group: :doc:`guide-05`
- Running |Fess| where there is no internet access: :doc:`self-hosted-offline-search`
