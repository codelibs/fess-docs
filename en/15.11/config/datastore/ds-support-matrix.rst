==============================================================
Connector Support: Permissions, Incremental Crawl and Deletion
==============================================================

This page shows how the data store connectors of |Fess| 15.11 handle source permissions, incremental crawls and deletions.
For parameters and detailed conditions, follow the connector name in the tables to its page.

The Permissions Field and role=
===============================

- The permissions in the "Permissions" field of the data store setting become the permissions of the documents indexed by that setting.
  A new setting is prefilled with ``{role}guest``, which shows the documents to searches by users who are not logged in.
- To apply source permissions, add a ``role=`` line to the script (for example, ``role=file.roles``).
  With ``role=``, a document gets the value of that line instead of the value of the "Permissions" field.
- Where the "Permissions field" column below says "Merged", the connector adds the value of the "Permissions" field to the source permissions.
  To restrict documents by source permissions only, delete ``{role}guest``. If you keep it, documents that are private at the source also appear in searches by users who are not logged in.
- Where it says "Replaced", the "Permissions" field is not used once you set ``role=``.
- Without a ``role=`` line, only the "Permissions" field is used (except for connectors whose variable is "Automatic").
- User and group names have to match the names and groups of the users who log in to |Fess|.

Source Permissions
==================

These connectors can apply source permissions to documents.

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - Connector
     - Variable
     - Reflected
     - Not reflected
     - Permissions field
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - Owner, and collaborators of the file and its parent folders (accepted, other than uploaders). Company shared links too when ``company_shared_link_role`` is set
     - Expansion of group members, group names (groups are identified by ID and login), shared links other than company links
     - Merged
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - A member's files: that member. Team folders: the folder members (groups expanded) by default, or all team members with ``use_team_folder_members=false``. ``basic_plan``: ``default_permissions`` only
     - Shared links and sharing settings, restrictions on subfolders inside a team folder, users outside the team
     - Replaced
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - Owners, users, groups (email address), domains, and public access that can be found by search (guest). A file without permissions gets ``default_permissions``, or is not indexed if that is not set. A My Drive file that no crawled user can share gets only its owners and the crawled users who listed it
     - Expansion of group members, sharing that only people with the link can open
     - Replaced
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - Users and groups of each file, the drive owner (a group drive gives that group every file), organization links (group ``EVERYONE_IN_TENANT``)
     - SharePoint site groups, anonymous links, grants to applications
     - Merged
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - The user or group that owns the notebook. Site notebooks: ``default_permissions`` only
     - Sharing settings of notebooks and sections
     - Merged
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - Channel members (for a shared channel, including members of the teams it is shared with). With ``chat_id``, the chat members who can see the whole indexed history
     - Permissions of attached files themselves (they use those of the message)
     - Merged
   * - :doc:`SharePoint document libraries <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - Users and groups of the library root (the library information is what is indexed)
     - SharePoint site groups
     - Merged
   * - :doc:`SharePoint lists and pages <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - Only what ``default_permissions`` specifies
     - Permissions set on sites, lists, items and pages
     - Merged
   * - :doc:`Outlook mail <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - The owner of the mailbox
     - Delegates and folder sharing. The crawl is aborted if a guest permission is configured
     - Merged
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - Automatic (no ``role=`` needed)
     - Users and groups of each list item and file (SharePoint groups are expanded). Custom permission levels that include "View Items" too
     - Assignments whose permission level does not allow reading items (such as Limited Access alone), claims other than Windows and ``membership``
     - Merged
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       Requires ``permission_sync=true``
     - Members of private channels (email address). Private channels are crawled with ``include_private=true``
     - Members of public channels (these get the "Permissions" field and ``default_permissions`` only), user groups, members without an email address
     - Merged
   * - :doc:`Confluence and Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental; Confluence on Cloud only
     - Jira: the permission to browse the project (and, on Cloud, security levels). Confluence Cloud: the space view permission and view restrictions
     - All permissions when neither ``issue.roles`` nor ``content.roles`` is used; Confluence Data Center permissions; space roles and anonymous access; Jira grants to custom fields and portal customers. Data Center issues with a security level and issues of team-managed projects are not indexed
     - Merged
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - Project members (email address and user ID)
     - Restrictions on individual issues or wiki pages, permissions per feature, administrators who are not members
     - Merged
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - App permissions and members of private spaces (groups and organizations expanded to users)
     - Record permissions (an app that has them is not indexed), field permissions (such fields are not indexed), app group restrictions
     - Merged
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - User criteria of knowledge bases and articles (users, groups, roles)
     - Criteria that use scripts, company, location or department, the ``roles`` field of an article, knowledge blocks (such articles are not indexed), ACLs and business rules
     - Merged
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - Collaborators who can read the repository (as users)
     - Team and organization names as roles (access through teams and organizations is reflected by expanding it to users), SSO and IP address restrictions
     - Merged
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - Project members (as users). Confidential issues and internal notes are not indexed
     - Group names as roles (members through groups are reflected by expanding them to users), restrictions that GitLab checks on each access, such as IP address restrictions
     - Merged
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - Project members (groups expanded), issue visibility and private issues. Private notes are not indexed
     - Tracker restrictions of roles (a restricted role is treated as seeing every tracker), roles of non-members and anonymous users
     - Merged
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - User and group names in the record, pointed to by ``role.user_pointer`` and ``role.group_pointer`` (add ``role=json.roles``, which the template does not have)
     - Deny entries, expansion of group members
     - Merged
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Any column (``role=<column>``)
     - The column value as it is, in the form ``1<user>``, ``2<group>`` or ``R<role>`` (split multiple values into an array in the script)
     - No conversion of values (a document with an empty value does not appear in searches)
     - Replaced
   * - :doc:`Database <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - Any column (``role=<column>``)
     - The column value as it is, in the form ``1<user>``, ``2<group>`` or ``R<role>`` (split multiple values into an array in the script)
     - No conversion of values (a document with an empty value does not appear in searches)
     - Replaced
   * - :doc:`CSV list <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Automatic (no ``role=`` needed)
     - The ACL of the crawled file (file, SMB, FTP)
     - Permissions of HTTP and S3 URLs ("Permissions" field only), ``role=`` in the script
     - Merged

The following connectors do not apply source permissions, so documents get the value of the "Permissions" field. Set that field to the audience that may see them.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Connector
     - Not reflected
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - Sharing settings of pages
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - Access rights of the repository
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - Sharing rules, object and field permissions
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - None (dump files carry no permission information)

Incremental Crawl and Deletion
==============================

"Expiry" and "On successful crawl" in the table mean the following.

- **Expiry**: each document has an expiration date ("Delete old documents" in the General settings, 3 days by default), which every re-crawl renews.
  A document that was deleted or can no longer be read at the source is not renewed, so it is removed after it expires.
- **On successful crawl**: the connector sets ``keep_expires_docs=false``, and a successful crawl removes the documents it did not read.

In 15.11, a crawl that fails or is stopped does not remove the documents it did not read. A permission change applies when the document is crawled again.

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - Connector
     - Incremental crawl
     - How deletion and revocation apply
     - Experimental
   * - :doc:`Confluence and Jira <ds-atlassian>`
     - No (reads everything)
     - On successful crawl when any script value refers to ``issue.roles`` or ``content.roles``, otherwise expiry
     - —
   * - :doc:`Box <ds-box>`, :doc:`Dropbox <ds-dropbox>`, :doc:`Microsoft 365 (except Outlook) <ds-microsoft365>`, :doc:`SharePoint Server <ds-sharepoint>`, :doc:`Slack <ds-slack>`, :doc:`Salesforce <ds-salesforce>`, :doc:`Database <ds-database>`, :doc:`CSV <ds-csv>`, :doc:`Wikipedia <ds-wikipedia>`
     - No (reads everything)
     - Expiry
     - —
   * - :doc:`Notion <ds-notion>`, :doc:`Backlog <ds-backlog>`
     - No (reads everything)
     - Expiry
     - Experimental
   * - :doc:`Outlook mail <ds-microsoft365>`
     - No (reads everything)
     - On successful crawl
     - Experimental
   * - :doc:`kintone <ds-kintone>`, :doc:`ServiceNow <ds-servicenow>`, :doc:`GitHub <ds-github>`, :doc:`GitLab <ds-gitlab>`, :doc:`Redmine <ds-redmine>`
     - No (reads everything)
     - On successful crawl when ``role=`` in the script uses the permission variable of the connector, otherwise expiry
     - Experimental
   * - :doc:`JSON <ds-json>`
     - No (reads everything)
     - On successful crawl when ``urls`` is the only source and ``role=json.roles`` is used, otherwise expiry
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - Yes, with ``incremental=true``
     - An incremental crawl applies deletion and moves to the trash on the next crawl, and its documents do not expire. Permission changes on parent folders and the like apply at the periodic full walk (``full_walk_interval_hours``, 23 hours by default). A file whose permissions resolve to nothing, or whose own permissions Drive refuses to list, is removed from the index when it is crawled, in a full crawl too. Documents stay in the index when a shared drive is removed; running once with ``incremental=false`` removes them. They also stay when the crawling account is refused the permissions of a shared drive and ``default_permissions`` is not set. Without incremental crawl: expiry
     - —
   * - :doc:`Git <ds-git>`
     - Yes (difference from the previous commit)
     - Deleted and renamed files are removed on the next crawl (``base_url`` is required). Documents do not expire
     - —
   * - :doc:`CSV list <ds-csv>`
     - Processes the URLs given by CSV rows (``create``, ``modify``, ``delete``)
     - Removed by a ``delete`` row. With ``delete_processed_file=true`` (the default), documents have no expiration date and stay until a ``delete`` row removes them, unless ``time_to_live`` is set or the script sets ``expires``. With ``delete_processed_file=false``: expiry
     - —

A connector marked "Expiry" also removes documents on a successful crawl if you add the parameter ``keep_expires_docs=false``.
However, where a connector's crawl succeeds even though some items could not be read, the documents of those items are removed too.
Run crawls more often than the expiration period.

Feature Requests
================

If you need something that is not listed as supported, such as a permission that is not reflected or incremental crawl, open a feature request in the repository through the "Issues" link in the tables.
