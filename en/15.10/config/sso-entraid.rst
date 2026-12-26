===================================
SSO Configuration with Entra ID
===================================

Overview
========

|Fess| supports Single Sign-On (SSO) authentication using Microsoft Entra ID (formerly Azure AD).
By using Entra ID authentication, you can integrate user information and group information from your Microsoft 365 environment with |Fess| role-based search.

.. note::
   Entra ID authentication comes from the ``fess-sso-entraid`` plugin, which is not part of the
   distribution. Install it from the System > Plugin page in the administration screen, or with
   ``bin/fess-setup install plugin fess-sso-entraid``.
   Until it is installed, ``sso.type=entraid`` (or the legacy ``aad``) only redirects every
   request to ``/sso/`` back to the login page.

How Entra ID Authentication Works
---------------------------------

In Entra ID authentication, |Fess| operates as an OAuth 2.0/OpenID Connect client and collaborates with Microsoft Entra ID for authentication.

1. User accesses the |Fess| SSO endpoint (``/sso/``)
2. |Fess| redirects to the Entra ID authorization endpoint
3. User authenticates with Entra ID (Microsoft sign-in)
4. Entra ID redirects the authorization code to |Fess|
5. |Fess| uses the authorization code to obtain an access token
6. User is logged in
7. In the background, |Fess| uses the Microsoft Graph API to retrieve the user's group and role information and applies it to role-based search once resolution completes

.. note::
   From |Fess| 15.8, the authorization response in step 4 is returned as a GET request, because
   |Fess| asks the authorization endpoint for ``response_mode=query``. Up to 15.7 it was returned
   as a cross-site POST, and the shipped default ``tomcat.sameSiteCookies = lax`` does not send the
   session cookie on such a request, so ``tomcat.sameSiteCookies = none`` was required as a
   workaround. If you set ``none`` only for that reason, you can restore the default.

For role-based search integration, see :doc:`security-role`.

.. note::
   The |Fess| login session does not end when the tokens issued by Entra ID expire. The login lasts until the user logs out, the session timeout is reached, or Entra ID refuses to renew the tokens. SAML differs: its session ends with the IdP session (see :doc:`sso-saml`).

   |Fess| renews the tokens when the access token is about to expire. If Entra ID refuses the renewal — the refresh token was revoked, the account was disabled, its password was reset, its sign-in was blocked, or Entra ID requires a fresh sign-in for a policy reason such as Conditional Access or a sign-in frequency policy — |Fess| ends the login session at the next request, on the search screen, ``/api/v2`` and the admin screens alike, and the user signs in again through Entra ID. A renewal that fails for another reason, such as a timeout or an unreachable endpoint, does not end the session.

.. note::
   When you run several nodes, set the environment variable ``FESS_SESSION_STORE=opensearch`` to share the HTTP session between them; a login started on one node can then be completed on another. Update the plugin on every node to 15.10 before you enable it: a 15.9.0 plugin does not share the login state, and a user who returns to another node stays anonymous. Without a shared session, pin each session to one node on the load balancer. A session used on a node other than the one that handled the login cannot learn there that Entra ID refused to renew the tokens, and is not ended on that node. With a shared session too, a user is stored in it only after the group and role memberships are resolved (or the lookup has failed); until then every other node sees the session as not logged in, so keep configuring session affinity (sticky sessions on the ``JSESSIONID`` cookie) on the load balancer.

   With ``FESS_SESSION_STORE=opensearch``, adding or removing an SSO plugin (``fess-sso-saml``, ``fess-sso-oidc`` or ``fess-sso-entraid``) changes the format version of the stored sessions. Every stored session then becomes invalid and all users have to log in again. Install or remove these plugins on all nodes: a node whose set of these plugins differs from that of the other nodes cannot read the sessions they stored, and they cannot read its sessions. Other plugins, such as the storage, script and SPNEGO plugins, do not change the format.

Prerequisites
=============

Before configuring Entra ID authentication, verify the following prerequisites:

- |Fess| 15.10 or later is installed
- A Microsoft Entra ID (Azure AD) tenant is available
- |Fess| is accessible via HTTPS (required for production environments)
- You have permission to register applications in Entra ID

Basic Configuration
===================

Enabling SSO
------------

To enable Entra ID authentication, add the following setting in ``app/WEB-INF/conf/system.properties``:

::

    sso.type=entraid

Required Settings
-----------------

Configure the information obtained from Entra ID.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``entraid.tenant``
     - Tenant ID (e.g., ``xxx.onmicrosoft.com``)
     - (Required)
   * - ``entraid.client.id``
     - Application (Client) ID
     - (Required)
   * - ``entraid.client.secret``
     - Client secret value
     - (Required)
   * - ``entraid.reply.url``
     - Redirect URI (Callback URL)
     - Uses request URL

.. note::
   Instead of the ``entraid.*`` prefix, you can also use the legacy ``aad.*`` prefix for backward compatibility.

Optional Settings
-----------------

The following settings can be added as needed.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``entraid.authority``
     - Authentication server URL
     - ``https://login.microsoftonline.com/``
   * - ``entraid.state.ttl``
     - State time-to-live (seconds)
     - ``3600``
   * - ``entraid.response.mode``
     - How the authorization response is returned. Either ``query`` or ``form_post``.
     - ``query``
   * - ``entraid.default.groups``
     - Default groups (comma-separated). Applied to every Entra ID user.
     - (None)
   * - ``entraid.default.roles``
     - Default roles (comma-separated). Applied to every Entra ID user.
     - (None)
   * - ``entraid.permission.fields``
     - Group/role fields (comma-separated) to additionally use as permission values. The group/role ID (GUID) is always used as a permission, and the values of the fields specified here (e.g., ``mail``) are added. Only a field whose value is a string can be used. Microsoft Graph answers a field such as ``securityEnabled`` with a boolean and ``groupTypes`` with a list, and neither can become a permission value, so such a field is ignored and a warning naming it is written to the log.
     - ``mail``
   * - ``entraid.use.ds``
     - Domain service integration. When ``true``, for permission values in the ``name@domain`` format, the local part (``name``) with the domain part removed is also added as a permission. This applies to the signed-in user as well as to groups and roles: the local part of the user principal name is added as a user-level permission, but only for a member account of the tenant (``userType`` is ``Member`` in Microsoft Graph), not for a guest account. Setting it to ``false`` therefore removes that user-level permission too, not only the group ones. |Fess| reads whether the account is a member from Microsoft Graph in the background, together with the group membership, after login; this uses the ``User.Read`` permission that the group lookup already needs. Until Microsoft Graph has answered, the local part is not a permission yet; the full user principal name and the object ID always are. If that lookup fails before it has been answered, the search screen tells the user that their group and role permissions could not be fully loaded, as it does when the group lookup fails.
     - ``true``

.. note::

   The group/role ID (GUID) is always used as a permission, but only mail-enabled groups have a
   ``mail`` value. Microsoft 365 groups are mail-enabled, so their name is registered as a
   permission as well. **Security groups are not mail-enabled, so with the default only their GUID
   becomes a permission.** If file system access rights name a security group, the permissions do
   not match and those documents do not appear in search results.

   In that case, add ``displayName``, which every group has:

   .. code-block:: properties

      entraid.permission.fields=mail,displayName

   ``displayName`` is not domain-qualified and is not unique, which is why it is not in the
   default. For example, if Entra ID has a group named ``Administrators``, it also matches
   documents whose access rights name the built-in Windows ``Administrators`` group. Before adding
   it, check that the names do not collide with the ones already used in your access rights.

.. note::

   With ``entraid.use.ds=true``, the local part of a group's ``mail`` is also added as a
   permission. The mail address of a Microsoft 365 group is chosen when the group is created, and
   by default any user of the tenant can create one, so its local part can match the name of an
   unrelated group in the file system access rights. If users can create Microsoft 365 groups in
   your tenant, check the names used in your access rights, or set ``entraid.use.ds=false``, which
   also removes the user-level local part described above.

.. note::
   With the default ``query``, the authorization code is included in the query string of the
   callback URL. ``form_post`` keeps the code out of the URL, and therefore out of browser history
   and the access logs of any front-end proxy or WAF, but it makes the callback a cross-site POST
   and requires ``tomcat.sameSiteCookies = none``. Without that setting the session cookie is not
   sent back and login fails. Browsers also only accept ``none`` on a cookie that carries the
   ``Secure`` attribute, so ``form_post`` additionally requires |Fess| to be served over HTTPS:
   over plain HTTP the browser does not store the session cookie at all and login still fails.
   Most deployments should therefore keep the default. Any other value is ignored with a warning
   and ``query`` is used.

.. warning::

   ``entraid.default.groups`` and ``entraid.default.roles`` are single global values with no
   per-user scoping. |Fess| applies them to every Entra ID user at login and applies them again on
   every later resolution, so Microsoft Graph never takes them away. In particular, never put the
   |Fess| administrator role — ``admin`` with the shipped ``authentication.admin.roles`` — in
   ``entraid.default.roles``: that grants every user in the tenant permanent access to the
   administration screens.

Entra ID Side Configuration
===========================

App Registration in Azure Portal
--------------------------------

1. Sign in to `Azure Portal <https://portal.azure.com/>`_

2. Select **Microsoft Entra ID**

3. Go to **Manage** → **App registrations** → **New registration**

4. Register the application:

   .. list-table::
      :header-rows: 1
      :widths: 30 70

      * - Setting
        - Value
      * - Name
        - Any name (e.g., |Fess| SSO)
      * - Supported account types
        - "Accounts in this organizational directory only"
      * - Platform
        - Web
      * - Redirect URI
        - ``https://<Fess host>/sso/``

5. Click **Register**

Creating a Client Secret
------------------------

1. On the app details page, click **Certificates & secrets**

2. Click **New client secret**

3. Set a description and expiration, then click **Add**

4. Copy and save the generated **Value** (this value will not be shown again)

.. warning::
   The client secret value is only displayed immediately after creation.
   Be sure to record it before navigating away from the page.

Configuring API Permissions
---------------------------

1. Click **API permissions** in the left menu

2. Click **Add a permission**

3. Select **Microsoft Graph**

4. Select **Delegated permissions**

5. Add the following permission:

   - ``User.Read`` - Required to retrieve the signed-in user's group memberships (``/me/memberOf``). Granted by default when the app registration is created
   - ``GroupMember.Read.All`` - Required to read group attributes such as the group name, and to resolve nested groups

6. Click **Add permissions**

7. Click **Grant admin consent for <tenant name>**

.. note::
   Admin consent requires tenant administrator privileges.

.. note::
   ``Group.Read.All`` or ``Directory.Read.All`` can be granted instead of
   ``GroupMember.Read.All``, and the group attribute lookup and the nested group resolution still
   work. However, ``/me/memberOf`` is not authorized by ``Group.Read.All``, so ``User.Read`` is
   required in either case.

.. note::
   The permissions above do not cover the ``displayName`` of a directory role: Microsoft Graph
   returns it as null. Naming ``displayName`` in ``entraid.permission.fields`` therefore adds
   nothing for a directory role, and only the role's ID (GUID) becomes a permission. To use role
   names as permission values, also grant ``RoleManagement.Read.Directory`` (or
   ``Directory.Read.All``).

.. note::
   |Fess| requests the ``https://graph.microsoft.com/.default`` scope when acquiring a token, and from 15.8 it also sends ``openid profile offline_access https://graph.microsoft.com/.default`` to the authorization endpoint so that consent is requested for the same set. This means that all access permissions configured and consented to on the app registration are used. Therefore, to retrieve group information, you must add the permissions above to the app registration and grant administrator consent.

Information to Obtain
---------------------

The following information is used for |Fess| configuration:

- **Application (Client) ID**: Found on the Overview page as "Application (client) ID"
- **Tenant ID**: Found on the Overview page as "Directory (tenant) ID" or in ``xxx.onmicrosoft.com`` format
- **Client secret value**: The value created in Certificates & secrets

Group and Role Mapping
======================

With Entra ID authentication, |Fess| automatically retrieves the groups and roles that a user belongs to using the Microsoft Graph API.
The retrieved group IDs and group names can be used for |Fess| role-based search.

Nested Groups
-------------

|Fess| retrieves not only groups that users directly belong to, but also the parent groups those belong to (nested groups).
Both the direct membership lookup and the parent group lookup run in the same background task after login, so login itself is never slowed down by Microsoft Graph.
The parent group lookup uses the Microsoft Graph ``getMemberGroups`` operation, which resolves transitively: one call per directly assigned group returns every group above it, however deep the nesting goes. The retrieved results are cached for a certain period.
When that background task completes, the user's permissions are recalculated.

Default Group Settings
----------------------

To assign common groups to all Entra ID users:

::

    entraid.default.groups=authenticated_users,entra_users

Configuration Examples
======================

Minimal Configuration (for Testing)
-----------------------------------

The following is a minimal configuration example for verification in a test environment.

::

    # Enable SSO
    sso.type=entraid

    # Entra ID settings
    entraid.tenant=yourcompany.onmicrosoft.com
    entraid.client.id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    entraid.client.secret=your-client-secret-value
    entraid.reply.url=http://localhost:8080/sso/

Recommended Configuration (for Production)
------------------------------------------

The following is a recommended configuration example for production environments.

::

    # Enable SSO
    sso.type=entraid

    # Entra ID settings
    entraid.tenant=yourcompany.onmicrosoft.com
    entraid.client.id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    entraid.client.secret=your-client-secret-value
    entraid.reply.url=https://fess.example.com/sso/

    # Default groups (optional)
    entraid.default.groups=authenticated_users

Legacy Configuration (Backward Compatibility)
---------------------------------------------

For compatibility with previous versions, the ``aad.*`` prefix can also be used.
When each ``entraid.*`` property is not set, the value of the corresponding ``aad.*`` property is used.
In addition, ``sso.type=aad`` is treated the same as ``sso.type=entraid``.

::

    # Enable SSO (sso.type=aad can also be used)
    sso.type=entraid

    # Legacy configuration keys
    aad.tenant=yourcompany.onmicrosoft.com
    aad.client.id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    aad.client.secret=your-client-secret-value
    aad.reply.url=https://fess.example.com/sso/

Troubleshooting
===============

Common Issues and Solutions
---------------------------

Cannot Return to |Fess| After Authentication
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Verify that the Redirect URI is correctly configured in the Azure Portal app registration
- Ensure the ``entraid.reply.url`` value exactly matches the Azure Portal configuration
- Check that the protocol (HTTP/HTTPS) matches
- Verify the Redirect URI ends with ``/``
- If ``entraid.response.mode`` is set to ``form_post``, check both that
  ``tomcat.sameSiteCookies = none`` is configured and that |Fess| is served over HTTPS. With the
  shipped default ``lax`` the browser does not send the session cookie on the callback's
  cross-site POST; with ``none`` over plain HTTP the browser does not store that cookie at all,
  because ``none`` requires the ``Secure`` attribute. Either way the login fails once, on the
  spot: the browser returns to the login page showing "SSO login process failed.", and a warning
  reading ``Failed to process SSO login: could not validate state`` is written to the log

Authentication Errors Occur
~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Verify that the Tenant ID, Client ID, and Client Secret are correctly configured
- Check that the client secret has not expired
- Verify that admin consent has been granted for API permissions

Cannot Retrieve Group Information
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Verify that the ``User.Read`` and ``GroupMember.Read.All`` permissions have been granted
  (``Group.Read.All`` or ``Directory.Read.All`` can replace ``GroupMember.Read.All``, but
  ``/me/memberOf`` still requires ``User.Read``)
- Verify that admin consent has been granted
- Check that the user belongs to groups in Entra ID
- If nested parent groups cannot be resolved, ``Not allowed to read the parent groups of ...`` is
  logged as a warning. Grant ``GroupMember.Read.All`` in that case
- |Fess| resolves the user's group and role membership in the background after login completes,
  so login itself never waits on Microsoft Graph. Until resolution finishes, the user holds only
  their own user-level permission and whatever ``entraid.default.groups`` and
  ``entraid.default.roles`` provide. With neither of those set, which is the shipped default, a
  search made in that window returns no documents at all: ``role.search.default.permissions`` is
  empty out of the box, and a crawling configuration created with the shipped
  ``role.search.default.display.permissions`` grants ``{role}guest``, which a logged-in user does
  not hold. The window is up to about a second of scheduling delay plus the Microsoft Graph calls
  themselves — one for the direct memberships, then one more for each of those groups to walk the
  nested groups, issued one after another on a cold cache — so it grows with the number of groups
  the user belongs to. While it lasts, the search screen tells the user that their group and role
  permissions are still loading and asks them to search again in a moment
- If resolution does not fully succeed, the search screen tells the user that their group and role
  permissions could not be fully loaded, asks them to log out and log in again, and to contact an
  administrator if it keeps happening. "Not fully" is deliberate: the resolution counts as failed
  unless both the direct membership lookup and the nested group walk succeeded, so a user who
  holds their direct groups but not their parent groups gets that message too. The message is also shown when |Fess| could not find out whether the account is a member of the tenant or a guest. One case is
  exempt, and it is the one the previous item describes: when Microsoft Graph refuses the nested
  group lookup with ``Authorization_RequestDenied`` because ``GroupMember.Read.All`` was never
  granted, |Fess| takes that as an answer meaning the group has no parents rather than as a
  failure. Resolution then counts as successful and **no message is shown**, even though the
  parent group permissions are missing. The only sign is the
  ``Not allowed to read the parent groups of ...`` warning in the log, so check for it whenever
  nested groups are in use. Throttling is the usual cause of the partial case — a single HTTP 429
  or 503 from Microsoft Graph makes |Fess| back
  off for as long as the ``Retry-After`` header asks (60 seconds when it says nothing usable, 60
  minutes at most), and every nested group lookup in the whole |Fess| instance is skipped for that
  time while the direct lookups keep answering. The
  failure is not necessarily final: resolution is retried whenever the access token is renewed,
  and a later success clears the message and restores the missing permissions. Logging out and
  logging in again retries it straight away — opening the SSO login URL while still logged in only
  redirects back to the search screen

Debug Settings
--------------

To investigate issues, you can output detailed Entra ID-related logs by adjusting the |Fess| log level.

In ``app/WEB-INF/classes/log4j2.xml``, you can add the following logger to change the log level:

::

    <Logger name="org.codelibs.fess.sso.entraid" level="DEBUG"/>

Reference
=========

- :doc:`security-role` - Role-based search configuration
- :doc:`sso-saml` - SSO configuration with SAML authentication
- :doc:`sso-oidc` - SSO configuration with OpenID Connect authentication
