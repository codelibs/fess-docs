==================================
Microsoft 365 Connector
==================================

Overview
========

The Microsoft 365 Connector provides functionality to retrieve data from Microsoft 365 services
(OneDrive, OneNote, Teams, SharePoint, Outlook mail) and register it in the |Fess| index.

This feature requires the ``fess-ds-microsoft365`` plugin.

.. note::

   The SharePoint this connector targets is SharePoint Online (Microsoft 365). To crawl an
   on-premises SharePoint Server deployment (2013, 2016, 2019, or Subscription Edition), use
   :doc:`ds-sharepoint` instead.

Supported Services
==================

- **OneDrive**: User drives, group drives, shared documents
- **OneNote**: Notebooks (sites, users, groups)
- **Teams**: Channels, messages, chats
- **SharePoint Document Libraries**: Document library metadata
- **SharePoint Lists**: Lists and list items
- **SharePoint Pages**: Site pages, news articles
- **Outlook mail** (Experimental): Message bodies of the mailboxes you name (see "Outlook Mail (Experimental)" below)

Prerequisites
=============

1. Plugin installation is required
2. Azure AD application registration is required
3. Microsoft Graph API permissions configuration and admin consent is required
4. Java 21, |Fess| 15.2.0 or higher

Installing the Plugin
---------------------

Method 1: Direct JAR file placement

::

    # Download from the CodeLibs repository (15.8.0 and later are not on Maven Central)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # Place the file
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # or
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

Method 2: Build from source

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

Restart |Fess| after installation.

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
     - Microsoft 365 OneDrive
   * - Handler Name
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - Enabled
     - On

.. warning::

   The "Create New" screen pre-fills the "Permissions" field with ``{role}guest``. The OneDrive, OneNote, Teams, SharePoint document library, SharePoint list and SharePoint page data stores add the value of "Permissions" to the roles of every document (``file.roles``, ``message.roles`` and so on). Left there, every document, including files in personal OneDrive drives and Teams chat messages, can be found by anyone, including users who have not logged in. If the permissions of Microsoft 365 are to apply, remove ``{role}guest`` from the "Permissions" field and crawl again. SharePoint lists, SharePoint pages and OneNote site notebooks get no permissions from Microsoft 365: name their readers in ``default_permissions`` or "Permissions", or nobody can find them. The Outlook mail data store stops with an error when there is a guest role (see "Outlook Mail (Experimental)").

Common Parameter Configuration
-------------------------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

Common Parameter List
~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``tenant``
     - Yes
     - Azure AD tenant ID
   * - ``client_id``
     - Yes
     - App registration client ID
   * - ``client_secret``
     - Yes (not needed when ``username`` and ``password`` are set)
     - App registration client secret
   * - ``username``
     - No
     - User name for delegated authentication. Required by ``OneNoteDataStore`` (see "Required Permissions by Data Store" below)
   * - ``password``
     - No
     - Password for delegated authentication. Always set it together with ``username``
   * - ``number_of_threads``
     - No
     - Number of parallel processing threads (default: 1)
   * - ``ignore_error``
     - No
     - Continue processing on errors (default: false)
   * - ``max_content_length``
     - No
     - Maximum size of content to retrieve (default: -1, unlimited)
   * - ``cache_size``
     - No
     - Cache size for user/group information (default: 10000)
   * - ``proxy_host``
     - No
     - HTTP proxy host
   * - ``proxy_port``
     - No
     - HTTP proxy port
   * - ``proxy_username``
     - No
     - Proxy authentication username
   * - ``proxy_password``
     - No
     - Proxy authentication password

Azure AD Application Registration
==================================

1. Register an Application in Azure Portal
------------------------------------------

Open Azure Active Directory at https://portal.azure.com:

1. Click "App registrations" -> "New registration"
2. Enter the application name
3. Select the supported account types
4. Click "Register"

2. Create Client Secret
-----------------------

In "Certificates & secrets":

1. Click "New client secret"
2. Set the description and expiration
3. Copy the secret value (it cannot be viewed later)

3. Add API Permissions
----------------------

In "API permissions":

1. Click "Add a permission"
2. Select "Microsoft Graph"
3. Select "Application permissions" (for OneNote, "Delegated permissions"; see OneNoteDataStore below)
4. Add the required permissions (see below)
5. Click "Grant admin consent"

Required Permissions by Data Store
====================================

OneDriveDataStore
-----------------

Required permissions:

- ``Files.Read.All``

Conditional permissions:

- ``User.Read.All`` - When user_drive_crawler=true
- ``Group.Read.All`` - When group_drive_crawler=true
- ``Sites.Read.All`` - When shared_documents_drive_crawler=true

OneNoteDataStore
----------------

.. note::

   Microsoft retired app-only access to the OneNote API of Microsoft Graph on March 31, 2025, so ``OneNoteDataStore`` has to sign in as a user. Set ``username`` and ``password`` in the parameters of the OneNote data store configuration only; ``client_secret`` is not needed there. Setting only one of the two is an error. In the app registration, enable "Allow public client flows" and grant the permissions below as **delegated** permissions with admin consent. The account must not be subject to multi-factor authentication or to a conditional access policy which blocks this sign-in (it is the resource owner password credentials flow, which Microsoft has deprecated). The crawl reaches only what this account can see: notebooks of the sites it can read, notebooks of the groups it is a member of, and personal notebooks only where their owner has shared them with the account.

Required permissions:

- ``Notes.Read.All``

Conditional permissions:

- ``User.Read.All`` - When user_note_crawler=true
- ``Group.Read.All`` - When group_note_crawler=true
- ``Sites.Read.All`` - When site_note_crawler=true

TeamsDataStore
--------------

Required permissions:

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

Conditional permissions:

- ``Chat.Read.All`` - When specifying chat_id
- ``Files.Read.All`` - When append_attachment=true

SharePointDocLibDataStore
-------------------------

Required permissions:

- ``Files.Read.All``
- ``Sites.Read.All``

Or ``Sites.Selected`` (when site_id is specified, configuration is required per site)

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

Required permissions:

- ``Sites.Read.All``

Or ``Sites.Selected`` (when site_id is specified, configuration is required per site)

OutlookDataStore
----------------

Required permissions:

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read`` can be limited to the mailboxes you crawl: instead of consenting it in Microsoft Entra ID, assign the Exchange Online RBAC role ``Application Mail.Read`` to the application with a management scope that holds those mailboxes (see `Role Based Access Control for Applications <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__). Do not also consent ``Mail.Read`` in Entra ID: the two grants add up, so the application could read every mailbox. ``Mail.ReadBasic`` does not return message bodies.

Script Configuration
====================

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Available fields:

- ``file.name`` - File name
- ``file.description`` - File description
- ``file.contents`` - Text content
- ``file.mimetype`` - MIME type
- ``file.filetype`` - File type
- ``file.created`` - Creation date and time
- ``file.last_modified`` - Last modified date and time
- ``file.size`` - File size
- ``file.web_url`` - URL to open in browser
- ``file.url`` - File URL
- ``file.id`` - Drive item ID
- ``file.ctag`` - Change tag (cTag)
- ``file.etag`` - Entity tag (eTag)
- ``file.webdav_url`` - WebDAV URL
- ``file.parent_id`` - Parent folder ID
- ``file.parent_name`` - Parent folder name
- ``file.parent_path`` - Parent folder path
- ``file.roles`` - Access permissions

.. note::

   In addition to the above, Microsoft Graph metadata fields such as ``file.createdby_user``,
   ``file.last_modifiedby_user``, ``file.image``, ``file.video``, and ``file.special_folder``
   are also available.

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

Available fields:

- ``notebook.name`` - Notebook name
- ``notebook.contents`` - Integrated content of sections and pages, including those in section groups
- ``notebook.size`` - Content size (character count)
- ``notebook.created`` - Creation date and time
- ``notebook.last_modified`` - Last modified date and time
- ``notebook.web_url`` - URL to open in browser
- ``notebook.roles`` - Access permissions

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

Available fields:

- ``message.title`` - Message title
- ``message.content`` - Message content
- ``message.body`` - Message body (raw data including HTML)
- ``message.subject`` - Message subject
- ``message.summary`` - Message summary
- ``message.importance`` - Importance
- ``message.from`` - Sender information
- ``message.created_date_time`` - Creation date and time
- ``message.last_modified_date_time`` - Last modified date and time
- ``message.last_edited_date_time`` - Last edited date and time
- ``message.deleted_date_time`` - Deletion date and time
- ``message.web_url`` - URL to open in browser
- ``message.id`` - Message ID
- ``message.etag`` - Entity tag
- ``message.locale`` - Locale
- ``message.chat_id`` - Chat ID
- ``message.reply_to_id`` - Reply-to message ID
- ``message.channel_identity`` - Channel identity information (team ID and channel ID)
- ``message.mentions`` - Mention information
- ``message.attachments`` - Attachment information
- ``message.replies`` - Reply messages
- ``message.hosted_contents`` - Inline content (images, etc.)
- ``message.roles`` - Access permissions

Top-level fields (set only for channel messages):

- ``team`` - Team (Microsoft Graph ``Group`` object)
- ``channel`` - Channel (Microsoft Graph ``Channel`` object)
- ``parent`` - Parent message (set when the message is a reply)

Members and permissions:

- The roles of a shared channel come from all of its members (``allMembers``), including those of the teams it is shared with and members from other tenants.
- A chat is indexed as one document, so a member gets a role on it only when the history shared with them (``visibleHistoryStartDateTime``) reaches back to its first message, system events aside. A member who was added with only part of the history cannot find the chat.

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

Available fields:

- ``doclib.name`` - Document library name
- ``doclib.description`` - Library description
- ``doclib.content`` - Integrated content for search
- ``doclib.created`` - Creation date and time
- ``doclib.modified`` - Last modified date and time
- ``doclib.url`` - SharePoint URL
- ``doclib.web_url`` - URL to open in browser
- ``doclib.id`` - Document library ID
- ``doclib.type`` - Document type
- ``doclib.site_name`` - Site name
- ``doclib.site_url`` - Site URL
- ``doclib.roles`` - Access permissions

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Available fields:

- ``item.title`` - List item title
- ``item.content`` - Text content
- ``item.created`` - Creation date and time
- ``item.modified`` - Last modified date and time
- ``item.url`` - SharePoint URL
- ``item.web_url`` - URL to open in browser
- ``item.id`` - List item ID
- ``item.content_type`` - Content type
- ``item.fields`` - Map of all fields
- ``item.roles`` - Access permissions

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

Available fields:

- ``page.title`` - Page title
- ``page.content`` - Page content
- ``page.created`` - Creation date and time
- ``page.modified`` - Last modified date and time
- ``page.url`` - SharePoint URL
- ``page.web_url`` - URL to open in browser
- ``page.id`` - Page ID
- ``page.description`` - Page description
- ``page.author`` - Author
- ``page.type`` - Page type (news/article/page)
- ``page.site_name`` - Site name
- ``page.site_url`` - Site URL
- ``page.promotion_state`` - Promotion state
- ``page.roles`` - Access permissions

Unpublished pages: only a page whose ``publishingState.level`` is ``published``, or for which Graph reports no level, is indexed.
A checked out page (a draft, or a published page with unpublished changes) is skipped, because Graph returns its latest version and offers no way to read the published one.
A document indexed by an earlier crawl stays until it expires. With ``keep_expires_docs=false`` in the parameters, the next successful crawl deletes it.

Outlook Mail
------------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

Available fields:

- ``mail.title`` - Subject
- ``mail.content`` - Body as text
- ``mail.from`` - Sender, as ``Name <address>``
- ``mail.to`` - Recipients, comma-separated
- ``mail.cc`` - Cc recipients, comma-separated (Bcc is not read)
- ``mail.mailbox`` - User principal name of the mailbox
- ``mail.id`` - Message ID
- ``mail.web_url`` - Link which opens the message in Outlook on the web
- ``mail.roles`` - Access permissions
- ``mail.received_date_time`` - Date and time the message was received
- ``mail.sent_date_time`` - Date and time the message was sent
- ``mail.created_date_time`` - Creation date and time
- ``mail.last_modified_date_time`` - Last modified date and time

Additional Parameters by Data Store
=====================================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Every file of a Microsoft 365 group drive (``group_drive_crawler``) gets the role of the group, in addition to the roles of the file's own permissions. A file or folder shared with only some members of the group can therefore be found by all of them. To keep such files out of the index, exclude them with ``exclude_pattern``, a regular expression which has to match the whole URL of a file (``file.url``, percent-encoded), for example ``exclude_pattern=.*/Confidential/.*``. The pattern applies to every drive the data store configuration crawls.

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
------------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

Outlook Mail
------------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``mailboxes``
     - Yes
     - Comma-separated list of the mailboxes to crawl: user principal names or object IDs. There is no setting for all mailboxes
   * - ``default_permissions``
     - No
     - Permissions added to every message of this data store configuration. Everyone named here can read every mailbox of the configuration

``tenant``, ``client_id`` and ``client_secret`` are also required; ``username`` and ``password`` are not accepted. The proxy parameters apply. ``number_of_threads``, ``ignore_error``, ``include_pattern`` and ``exclude_pattern`` are not used: mailboxes are read one at a time.

Outlook Mail (Experimental)
===========================

``OutlookDataStore`` indexes the message bodies of the mailboxes named in ``mailboxes``, one document per message and mailbox. It is part of the ``fess-ds-microsoft365`` plugin 15.11 or later.

.. note::

   This data store is new and is positioned as experimental. Parameters and behavior may change in the future. Please send bug reports and feature requests to the repository's `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__.

Who Can Read a Message
----------------------

Every message is indexed with the roles of:

- the account of its mailbox (its object ID and its user principal name; a user who signs in to |Fess| under another name, for example an Active Directory short name, does not match)
- ``default_permissions``
- the "Permissions" field of the data store configuration

Delegates, members and folder sharing are not read from Microsoft 365. Keep ``role=mail.roles`` in the script; without it, a document has just the "Permissions" field, and a message which would be indexed without any role makes the crawl fail.

.. warning::

   Remove ``{role}guest`` from the "Permissions" field, which the "Create New" screen pre-fills. With a guest role in "Permissions" or ``default_permissions``, the crawl stops with an error before it reads anything.

- **Personal mailboxes**: leave "Permissions" and ``default_permissions`` empty, so that only the owner finds the messages.
- **A shared mailbox**: give it a data store configuration of its own and name its readers in "Permissions". Its own account is given a role like any mailbox; with sign-in blocked for that account, as Microsoft recommends for shared mailboxes, nobody has that role.
- Everyone in "Permissions" or ``default_permissions`` can read every mailbox of the configuration, so do not mix personal and shared mailboxes in one configuration.

What Is Read
------------

All mail folders of each mailbox are read, except drafts and the messages directly in Junk Email or Deleted Items. Messages in subfolders of those two folders are indexed. The same message in two mailboxes is two documents, each with its own readers.

Limitations of Outlook Mail
---------------------------

- There is no date limit and no incremental crawl: every run reads and indexes every message, and changes and deletions show up at the next run.
- A crawl in which a mailbox or a message fails ends with an error, records a failure URL and deletes no old documents. While something keeps failing, deleted mail, removed mailboxes and removed readers stay searchable until one crawl succeeds or their documents expire: fix the entry or remove it.
- Readers are those of the last successful crawl. A user principal name which is later given to another person matches the old documents until then.
- A message which is moved or deleted while its mailbox is being listed can make another one be missed until the next run.
- Only the message body is indexed, not attachments. Encrypted or rights-protected mail may have no readable text.
- Calendars, contacts, Microsoft 365 group mailboxes and archive mailboxes are not crawled.
- ``keep_expires_docs`` is ``false`` unless you set it, so that documents with outdated roles are removed by the next successful crawl.

Usage Examples
==============

Crawling All OneDrive Drives
-----------------------------

Parameters:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

Script:

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Crawling Teams Messages from a Specific Team
---------------------------------------------

Parameters:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

Script:

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

Crawling a SharePoint List
---------------------------

Parameters:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

Script:

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Troubleshooting
===============

Authentication Errors
---------------------

**Symptom**: ``Authentication failed`` or ``Insufficient privileges``

**Check**:

1. Verify that the tenant ID, client ID, and client secret are correct
2. Verify that the required API permissions are granted in Azure Portal
3. Verify that admin consent has been granted
4. Check the client secret expiration

API Rate Limit Errors
---------------------

**Symptom**: ``429 Too Many Requests``

**Resolution**:

1. Reduce ``number_of_threads`` (set to 1 or 2)
2. Increase the crawl interval
3. Set ``ignore_error=true`` to continue processing

Cannot Retrieve Data
--------------------

**Symptom**: Crawl succeeds but 0 documents

**Check**:

1. Verify that the target data exists
2. Verify that the API permissions are correctly configured
3. Check the user/group drive crawler settings
4. Check the logs for error messages

How to Find the SharePoint Site ID
------------------------------------

Using PowerShell:

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

Or using the Microsoft Graph API:

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

Crawling Large Volumes of Data
-------------------------------

**Resolution**:

1. Split into multiple data stores (per site, per drive, etc.)
2. Use scheduled settings to distribute the load
3. Adjust ``number_of_threads`` for parallel processing
4. Crawl only specific folders/sites

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`ds-sharepoint` - SharePoint Server Connector (on-premises)
- :doc:`ds-gsuite` - Google Workspace Connector
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
