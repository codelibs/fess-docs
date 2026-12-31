================
General Settings
================

Overview
========

This administration page allows you to manage |Fess| configuration settings.
You can modify various |Fess| settings without restarting |Fess|.
The settings are divided into tabs (System, Crawler, Logging, Suggest, LDAP, OpenID Connect, SAML, SPNEGO, Entra ID, Notice, Notify and Storage). The tabs are saved together with the [Update] button at the bottom of the form.

Configuration Options
=====================

System
------

|image0|

JSON Response
:::::::::::::

Specify whether to enable the JSON API.

Login Required
::::::::::::::

Specify whether to require login for search functionality.

Show Login Link
:::::::::::::::

Configures whether to display a link to the login page on the search screen.

Collapse Duplicate Results
::::::::::::::::::::::::::

Specifies what the search results are collapsed by. A collapsed search returns one hit for each group of documents.

* ``None``: The results are not collapsed.
* ``Similar content``: Documents with similar (near-duplicate) content are collapsed into one hit.
* ``Same host``: The documents of one host are collapsed into one hit.

The setting (``result.collapsed``) and the Admin API express them as ``none``, ``minhash`` and ``host``. Of the values of the former on/off switch, ``true`` and ``on`` are read as ``minhash`` and ``false`` as ``none``.

When ``search_engine.type`` is ``vanilla`` or ``aws``, "Similar content" is not offered, and a stored ``minhash`` is treated as ``none``. "Same host" needs no plugin, so it can be selected (see :doc:`../config/search-engine-type`).

When collapsing by "Same host", the number of hits and the number of pages count the hosts, not the documents.

Show Thumbnail
::::::::::::::

Specify whether to enable thumbnail display.

System Property
:::::::::::::::

Configures the system properties of |Fess|.
Specify in ``key=value`` format, one per line.

Google Analytics 4 Measurement ID
:::::::::::::::::::::::::::::::::

Specifies the Google Analytics 4 measurement ID (``G-XXXXXXXXXX``).
While an ID is set, the search pages load Google's tag and send search terms and the IDs of clicked documents to Google.
Leave both this field and the Google Tag Manager Container ID empty to send nothing.

Google Tag Manager Container ID
:::::::::::::::::::::::::::::::

Specifies the Google Tag Manager container ID (``GTM-XXXXXXX``).
The same applies as for the Google Analytics 4 Measurement ID: while an ID is set, the search pages load Google's tag.

Default Label Value
:::::::::::::::::::

Specifies the label value to add to the search conditions by default.
To specify per role or group, add "role:" or "group:" prefix, such as "role:admin=label1".

Default Sort Value
::::::::::::::::::

Specifies the sort value to add to the search conditions by default.
To specify per role or group, add "role:" or "group:" prefix, such as "role:admin=content_length.desc".

Virtual Host
::::::::::::

Configures virtual hosts.
For details, see :doc:`Virtual Hosts in the Configuration Guide <../config/security-virtual-host>`.

Popular Word Response
:::::::::::::::::::::

Specify whether to enable the popular word API.

CSV File Encoding
:::::::::::::::::

Specifies the encoding for downloadable CSV files.

Append Search Parameters
::::::::::::::::::::::::

Enable when passing parameters to the search result display.

Search File Proxy
:::::::::::::::::

Specify whether to enable file proxy for search results.

Use Browser Locale
::::::::::::::::::

When enabled, a search whose request has no ``lang`` parameter also searches the language fields for the browser's language, such as ``title_ja``. It is enabled by default.
When disabled, such a search does not search any language fields. It does not affect suggest.
If ``query.default.languages`` is set, it takes precedence (see :doc:`../config/search-advanced`).

SSO Type
::::::::

Specifies the single sign-on type.

- **None**: Do not use SSO
- **OpenID Connect**: Use OpenID Connect (requires the ``fess-sso-oidc`` plugin)
- **SAML**: Use SAML (requires the ``fess-sso-saml`` plugin)
- **SPNEGO**: Use SPNEGO (requires the ``fess-sso-spnego`` plugin)
- **Entra ID**: Use Microsoft Entra ID (requires the ``fess-sso-entraid`` plugin)

Theme Settings
::::::::::::::

Specifies the settings passed to the theme, one ``key=value`` per line. |Fess| does not interpret them; the theme defines the keys and what they mean (see :ref:`theme-settings`). The settings reach the theme as ``theme_settings`` in the search UI API (``GET /api/v2/ui/config``).

- A key starts with a letter or digit and consists of letters, digits, underscores, dots and hyphens, up to 64 characters. ``__proto__``, ``constructor`` and ``prototype`` cannot be used.
- A value has at most 1000 characters and no control characters.
- At most 100 settings can be saved. When a key appears on several lines, the later line wins.
- A line that breaks these rules, or more than 100 settings, is rejected when you save. Saving with the field empty removes the settings.
- A change takes effect without restarting |Fess|.

.. warning::

   The values are visible to every user of the search UI. Do not enter secrets such as passwords. When "Login Required" is enabled, nothing is passed to users who are not logged in.

Crawler
-------

|image1|

Check Last Modified
:::::::::::::::::::

Enable to perform differential crawling.

For HTTP/HTTPS URLs, when the ``Last-Modified`` of the HEAD response cannot decide (no last
modified date is indexed, the HEAD response has no ``Last-Modified``, or the HEAD returns a status
other than 200/404/410), the GET is sent as a conditional GET with ``If-None-Match`` (the indexed
``ETag``) and/or ``If-Modified-Since``. A page answered with ``304 Not Modified`` is handled like an
unchanged page and is not fetched again. To fetch everything again, for example after changing crawl
settings, turn this setting off for a crawl.

For an HTTP/HTTPS page whose document is in the index, a ``404`` or ``410`` answer, to the HEAD request or to the GET, deletes the document from the index, and the URL is not recorded as a failure URL. A ``404`` or ``410`` for a URL that has no document in the index is still recorded as a failure URL. When this setting is off, a ``404`` or ``410`` does not delete the document.

A page whose HEAD ``Last-Modified`` is equal to or older than the last modified date recorded in the index is judged unchanged and is not fetched again. If the server has ever returned a ``Last-Modified`` newer than the actual modification time (for example, the time of the response), that value is recorded in the index, and later updates whose ``Last-Modified`` stays at or below that value are not detected. A document judged unchanged has its expiration extended on every crawl, so while crawls continue it is not fetched again even when the period set by "Delete old documents" passes. To apply the change, delete the document from the index and crawl again, or turn this setting off for a crawl.

Concurrent Crawler Config
:::::::::::::::::::::::::

Specifies the number of crawl configurations to execute simultaneously.

User Agent
::::::::::

Specifies the user agent name used by the crawler.

Delete old documents
::::::::::::::::::::

Specifies the expiration period of documents in days. A document that is registered or updated by a crawl expires this many days after the crawl started, and a document that is found again by the next crawl has its expiration extended. The Doc Purger job of the scheduler (run every minute by default) deletes expired documents from the index.

The default is ``3`` and the allowed values are ``-1`` to ``1000``. With ``-1``, no expiration is set on documents registered or updated by later crawls (an expiration that is already set is not extended).

Ignore Failure Types
::::::::::::::::::::

Failure URLs that exceed the threshold are excluded from crawl targets, but exception names specified here will be crawl targets even if they exceed the failure URL threshold.

Failure Count Threshold
:::::::::::::::::::::::

If a crawl target document is recorded in failure URLs at least as many times as specified here, it will be excluded from the next crawl.

Logging
-------

|image2|

Search Log
::::::::::

Specifies whether to enable recording of search logs.

User Log
::::::::

Specifies whether to enable recording of user logs.

Favorite Log
::::::::::::

Specifies whether to enable recording of favorite logs.

Delete old search logs
::::::::::::::::::::::

Deletes search logs older than the specified number of days. The default is ``-1``; with ``-1``, logs are never deleted and are kept indefinitely.
Click logs, favorite logs, and chat logs are deleted by the same number of days.

Delete old job logs
:::::::::::::::::::

Deletes job logs older than the specified number of days. The default is ``-1``; with ``-1``, they are not deleted.

Delete old user logs
::::::::::::::::::::

Deletes user logs older than the specified number of days. The default is ``-1``; with ``-1``, they are not deleted.

Bot names to delete logs
::::::::::::::::::::::::

Specifies bot names to exclude from search logs.

Log Level
:::::::::

Specify the log level for fess.log.

Suggest
-------

|image3|

Suggest from Search Terms
:::::::::::::::::::::::::

Specifies whether to generate suggest candidates from search logs.

Suggest from Documents
::::::::::::::::::::::

Specifies whether to generate suggest candidates from indexed documents.

Delete old suggest info
:::::::::::::::::::::::

Deletes suggest data older than the specified number of days.

LDAP
----

|image4|

LDAP URL
::::::::

Specifies the URL of the LDAP server.

Base DN
:::::::

Specifies the base distinguished name for logging into the search screen.

Bind DN
:::::::

Specifies the Bind DN for administrators.

Password
::::::::

Specifies the password for the Bind DN.

User DN
:::::::

Specifies the distinguished name for users.

Account Filter
::::::::::::::

Specifies the user's Common Name, uid, etc.

Group Filter
::::::::::::

Specifies the filter conditions for the groups to retrieve.

memberOf Attribute
::::::::::::::::::

Specifies the memberOf attribute name available on the LDAP server.
For Active Directory, it is "memberOf".
For other LDAP servers, it may be "isMemberOf".

Security Authentication
:::::::::::::::::::::::

Specifies the LDAP security authentication method (e.g., simple).

Initial Context Factory
:::::::::::::::::::::::

Specifies the LDAP initial context factory class (e.g., com.sun.jndi.ldap.LdapCtxFactory).

OpenID Connect
--------------

|image5|

Client ID
:::::::::

Specifies the client ID of the OpenID Connect provider.

Client Secret
:::::::::::::

Specifies the client secret of the OpenID Connect provider.

Authorization Server URL
::::::::::::::::::::::::

Specifies the authorization server URL for OpenID Connect.

Token Server URL
::::::::::::::::

Specifies the token server URL for OpenID Connect.

Redirect URL
::::::::::::

Specifies the redirect URL for OpenID Connect.

Scope
:::::

Specifies the scope for OpenID Connect.

Base URL
::::::::

Specifies the base URL for OpenID Connect.

Default Groups
::::::::::::::

Specifies the default groups to assign to users during OpenID Connect authentication.

Default Roles
:::::::::::::

Specifies the default roles to assign to users during OpenID Connect authentication.

SAML
----

|image6|

IdP Entity ID
:::::::::::::

Specifies the entity ID of the IdP (Identity Provider).

IdP SSO URL
:::::::::::

Specifies the Single Sign-On service URL of the IdP.

IdP SLO URL
:::::::::::

Specifies the Single Logout service URL of the IdP.

IdP X.509 Certificate
:::::::::::::::::::::

Specifies the X.509 public key certificate used for SAML assertion signature verification of the IdP.
Specify only the Base64-encoded content without ``-----BEGIN CERTIFICATE-----`` and ``-----END CERTIFICATE-----`` lines.

SP Base URL
:::::::::::

Specifies the base URL of the SAML Service Provider.

SP Entity ID
::::::::::::

Specifies the entity ID of the SP (Service Provider).
Automatically configured when ``SP Base URL`` is set.

SP ACS URL
::::::::::

Specifies the Assertion Consumer Service (ACS) URL that receives SAML assertions.
Automatically configured when ``SP Base URL`` is set.

SP SLO URL
::::::::::

Specifies the Single Logout service URL of the SP.
Automatically configured when ``SP Base URL`` is set.

SP NameID Format
::::::::::::::::

Specifies the NameID format used in SAML assertions.

Group Attribute Name
::::::::::::::::::::

Specifies the attribute name to retrieve groups from the SAML response.

Role Attribute Name
:::::::::::::::::::

Specifies the attribute name to retrieve roles from the SAML response.

Default Groups
::::::::::::::

Specifies the default groups to assign to users during SAML authentication.

Default Roles
:::::::::::::

Specifies the default roles to assign to users during SAML authentication.

SPNEGO
------

|image7|

.. note::
   SPNEGO settings are shared process-wide inside the underlying library, so a |Fess| restart is required to apply changes to them.

Krb5 Config
:::::::::::

Specifies the path to the Kerberos 5 configuration file.

Login Config
::::::::::::

Specifies the path to the JAAS (Java Authentication and Authorization Service) login configuration file.

Login Client Module
:::::::::::::::::::

Specifies the JAAS client login module name.

Login Server Module
:::::::::::::::::::

Specifies the JAAS server login module name.

Pre-Auth Username
:::::::::::::::::

Specifies the username for SPNEGO pre-authentication.
Leaving the username and password empty enables keytab-based server login.

Pre-Auth Password
:::::::::::::::::

Specifies the password for SPNEGO pre-authentication.

Allow Basic Auth
::::::::::::::::

Specify whether to allow Basic authentication fallback.

Allow Unsecure Basic Auth
:::::::::::::::::::::::::

Specify whether to allow Basic authentication over unsecure (HTTP) connections.
This is disabled by default to prevent credentials from being sent in clear text (Basic authentication is still offered over HTTPS connections).

Prompt NTLM
::::::::::::

Specify whether to enable NTLM prompt.

Allow Localhost
:::::::::::::::

Specify whether to allow access from localhost.
This is disabled by default for security reasons, because when enabled, same-host requests are authenticated as the server OS user without Kerberos verification.

Allow Delegation
::::::::::::::::

Specify whether to allow Kerberos delegation.

Allowed Realms
::::::::::::::

Specifies the Kerberos realms accepted in addition to the server realm, separated by commas.
For details, see :doc:`../config/sso-spnego`.

Logger Level
::::::::::::

Specifies the log output level for SPNEGO authentication as a numeric value from 0 to 7.
If left empty or set to a non-numeric value, the log level is detected automatically.

Entra ID
--------

|image8|

Tenant (ID or Domain)
:::::::::::::::::::::

Specifies the tenant ID or domain for Microsoft Entra ID.

Authority
:::::::::

Specifies the authority URL for Microsoft Entra ID.

Client ID
:::::::::

Specifies the application (client) ID for Microsoft Entra ID.

Client Secret
:::::::::::::

Specifies the client secret for Microsoft Entra ID.

Reply URL
:::::::::

Specifies the reply (redirect) URL for Microsoft Entra ID.

Response Mode
:::::::::::::

Specifies how the authorization response is returned: ``query`` or ``form_post``. The default is ``query``.
For the conditions under which ``form_post`` works, see :doc:`../config/sso-entraid`.

State TTL
:::::::::

Specifies the time-to-live (TTL) for the authentication state.

Permission Fields
:::::::::::::::::

Specifies the fields to retrieve permission information from Entra ID.

Default Groups
::::::::::::::

Specifies the default groups to assign to users during Entra ID authentication.

Default Roles
:::::::::::::

Specifies the default roles to assign to users during Entra ID authentication.

Use Domain Services
:::::::::::::::::::

Specify whether to use Entra ID Domain Service.

Notice
------

|image9|

.. note::

   The notices accept HTML. When a search theme displays a notice, only an allowlist of tags and attributes is kept: ``<script>`` and ``<style>`` elements, ``<iframe>``, event-handler attributes such as ``onclick`` and ``javascript:`` links are removed, and any other tag outside the list, such as ``<form>``, loses its markup but keeps its text. Because the HTML is shown to every visitor of the page, allow only trusted administrators to edit these fields.

.. note::

   The notice of the login page is shown in the sign-in dialog of the theme and is filtered in the same way. The built-in login page of the admin console (``/login/``) does not show it.

Login Page
::::::::::

Enter the message to display on the login screen.

Search Top Page
:::::::::::::::

Enter the message to display on the search top screen.

Advanced Search Page
::::::::::::::::::::

Enter the message to display on the advanced search screen.

Notify
------

|image10|

Notification Mail
:::::::::::::::::

Specify the email address to notify when crawling is complete.
Multiple addresses can be specified separated by commas. A mail server is required to use this feature.
Click the Send Test Mail button next to the field to send a test mail to the specified addresses. The addresses are also saved when the test mail is sent.

The ``Status`` in the notification mail indicates whether the crawl processing or the registration to the index failed with an exception. A failure to fetch an individual URL is not reflected in ``Status`` (it is ``ok`` even if all URLs fail to be fetched) and is recorded as a failure URL. Check fetch failures in System Info > Failure URL of the admin console.

Slack Webhook URLs
::::::::::::::::::

Specifies the webhook URL for Slack notifications.

Google Chat Webhook URLs
::::::::::::::::::::::::

Specifies the webhook URL for Google Chat notifications.

Log Notification
::::::::::::::::

Specifies whether to enable the log notification feature that automatically captures ERROR and WARN level log events and sends notifications.
For details, see :doc:`Log Notification Configuration <../config/admin-log-notification>`.

Log Notification Level
::::::::::::::::::::::

Specifies the log level threshold for log notifications.
Log events at the selected level and above will be notified.

- **ERROR**: Notify errors only (default)
- **WARN**: Notify warnings and above
- **INFO**: Notify info and above
- **DEBUG**: Notify debug and above
- **TRACE**: Notify all logs

Storage
-------

|image11|

After configuring each item, a [System > Storage] menu will appear in the left menu.
For file management, see :doc:`Storage <../admin/storage-guide>`.

Type
::::

Specifies the storage type.
When "Auto" is selected, the storage type is automatically determined from the endpoint.

- **Auto**: Auto-detect from endpoint
- **S3**: Amazon S3 (requires the ``fess-storage-s3`` plugin)
- **GCS**: Google Cloud Storage (requires the ``fess-storage-gcs`` plugin)

Bucket
::::::

Specifies the bucket name to manage.

Endpoint
::::::::

Specifies the endpoint URL of the storage server.

- S3: Uses AWS default endpoint if left blank
- GCS: Uses Google Cloud default endpoint if left blank
- S3-compatible storage (such as shelfgate): The endpoint URL of the storage server

Access Key
::::::::::

Specifies the access key for S3 or S3-compatible storage.

Secret Key
::::::::::

Specifies the secret key for S3 or S3-compatible storage.

Region
::::::

Specifies the S3 region (e.g., ap-northeast-1).

Project ID
::::::::::

Specifies the Google Cloud project ID for GCS.

Credentials Path
::::::::::::::::

Specifies the path to the service account credentials JSON file for GCS.

LLM
---

This section is displayed only when ``rag.chat.enabled`` or ``rag.summary.enabled`` is ``true`` and an LLM plugin is installed.
The LLM selected here is used by the AI search mode and by the AI summary (see :ref:`rag-summary`).

LLM Provider
::::::::::::

Selects the LLM provider to use (``rag.llm.name``).

Log Level
:::::::::

Selects the log level of the LLM-related packages (OFF, ERROR, WARN, INFO, DEBUG, TRACE).

AI Search
---------

This section is displayed only when ``rag.chat.enabled`` is ``true`` and an LLM plugin is installed.
For details of the AI mode, see :doc:`AI Mode Configuration <../config/rag-chat>`.

Chat Permissions
::::::::::::::::

Specifies, separated by commas, the permissions allowed to use the chat, in the same notation as the permissions of a crawl configuration.
Include the guest role to allow anonymous users. If left empty, all users can use the chat.
Permissions passed in a request through the parameter name of an access token (see :doc:`accesstoken-guide`) are included in this check.

Chat Labels
:::::::::::

Specifies, separated by commas, the label values the chat may retrieve documents from.
If left empty, every document the user may see is used.

Examples
========

LDAP Configuration Example
--------------------------

.. tabularcolumns:: |p{4cm}|p{4cm}|p{4cm}|
.. list-table:: LDAP/Active Directory Configuration
   :header-rows: 1

   * - Name
     - Value (LDAP)
     - Value (Active Directory)
   * - LDAP URL
     - ldap://SERVERNAME:389
     - ldap://SERVERNAME:389
   * - Base DN
     - dc=fess,dc=codelibs,dc=org
     - dc=fess,dc=codelibs,dc=org
   * - Bind DN
     - cn=Directory Manager
     - manager@fess.codelibs.org
   * - User DN
     - uid=%s,ou=People,dc=fess,dc=codelibs,dc=org
     - %s@fess.codelibs.org
   * - Account Filter
     - cn=%s or uid=%s
     - (&(objectClass=user)(sAMAccountName=%s))
   * - Group Filter
     -
     - (member:1.2.840.113556.1.4.1941:=%s)
   * - memberOf
     - isMemberOf
     - memberOf

.. |image0| image:: ../../../resources/images/en/15.11/admin/general-1.png
.. |image1| image:: ../../../resources/images/en/15.11/admin/general-2.png
.. |image2| image:: ../../../resources/images/en/15.11/admin/general-3.png
.. |image3| image:: ../../../resources/images/en/15.11/admin/general-4.png
.. |image4| image:: ../../../resources/images/en/15.11/admin/general-5.png
.. |image5| image:: ../../../resources/images/en/15.11/admin/general-6.png
.. |image6| image:: ../../../resources/images/en/15.11/admin/general-7.png
.. |image7| image:: ../../../resources/images/en/15.11/admin/general-8.png
.. |image8| image:: ../../../resources/images/en/15.11/admin/general-9.png
.. |image9| image:: ../../../resources/images/en/15.11/admin/general-10.png
.. |image10| image:: ../../../resources/images/en/15.11/admin/general-11.png
.. |image11| image:: ../../../resources/images/en/15.11/admin/general-12.png
.. pdf            :height: 940 px