=========================================================
Configuring User Authentication for MCP (fess_oauth Mode)
=========================================================

Introduction
============

With the ``fess-webapp-mcp`` plugin in ``fess_oauth`` mode, |Fess| acts as an OAuth 2.1 authorization server.
Users of an MCP client log in to |Fess| and approve the connection, and the client then searches with that user's permissions.

This page describes the requirements of ``fess_oauth`` mode, its settings, the paths to expose, and how to manage grants.
For how to install the plugin and the tools that ``/mcp`` provides, see :doc:`guide-20`.

Choosing an Authentication Mode
===============================

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - Permissions used for searching
     - Use case
   * - ``none`` (default)
     - Guest
     - No authentication. Checking operation in a local environment
   * - ``fess_token``
     - Those set on the access token
     - Batch jobs, and agents that do not distinguish between users
   * - ``oauth``
     - Those determined from a JWT issued by an external authorization server
     - Environments that use an existing authorization server
   * - ``fess_oauth``
     - Those of the logged-in user
     - Environments that separate the search scope per user. No external authorization server is needed

Requirements
============

- |Fess| 15.10 and ``fess-webapp-mcp`` 15.10.1 or later
- User accounts (|Fess| users, LDAP, or a configured SSO)
- A public ``https`` URL. ``http`` can be used only for ``localhost``, ``127.0.0.1``, and ``[::1]``

.. warning::

   ``fess-webapp-mcp`` 15.10.0 does not support ``fess_oauth``.
   If you set ``mcp.auth.mode=fess_oauth`` while still on 15.10.0, ``/mcp`` runs without authentication.
   In a multi-node configuration, update the plugin on all nodes before applying the setting.

Enabling the Mode
=================

Add the following two lines to ``system.properties``.
The file is located at ``app/WEB-INF/conf/system.properties`` for the ZIP version, and at ``/etc/fess/system.properties`` for the RPM/DEB versions.

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

For ``mcp.oauth.server.issuer``, specify the URL of |Fess| that users access.
If there is a context path, include it as well.
Changes take effect within a few seconds; no restart is needed.

For the Docker version, in ``compose.yaml``, specify the settings as environment variables of ``fess01``, and recreate the container.

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

Verifying the Configuration
---------------------------

Retrieve the authorization server metadata.
Confirm that HTTP 200 is returned and that ``issuer`` matches the URL you set.

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

Next, call ``/mcp`` without credentials.
If HTTP 401 is returned, authentication is enabled.

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

Allowing Connections from Web Services
======================================

With the default settings, the only clients that can be registered are those that receive the authorization result on the user's computer (such as Claude Code).
To use a web service such as claude.ai, register the redirect URI of that service.

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Service
     - Redirect URI
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT (Experimental)
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

Separate multiple URIs with commas.
Specify complete ``https`` URLs. Wildcards cannot be used.

.. warning::

   Users' search results and document bodies are sent to the services you allow.
   Decide which range of documents may be sent before registering them.

Registering with Clients
========================

Register ``https://fess.example.com/mcp`` with any client.
Clients are registered automatically through Dynamic Client Registration (RFC 7591), so you do not need to issue a client ID or secret.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Client
     - How to register
   * - Claude Code
     - Run ``claude mcp add --transport http fess https://fess.example.com/mcp``, then authenticate from ``/mcp``
   * - Claude (claude.ai)
     - Add it as a custom connector. The sign-in method is OAuth, and the OAuth client is registered automatically (DCR). On the Team and Enterprise plans, an organization owner adds it
   * - ChatGPT (Experimental)
     - Add it as a custom MCP server that uses OAuth. Available for Business, Enterprise, and Edu workspaces

.. warning::

   Tell users to approve only a connection they started themselves.
   Approving a link that somebody else sent could let that person search with their permissions.
   The consent screen also shows this warning.

Configuring a Reverse Proxy
===========================

|Fess| Settings
---------------

When running behind a reverse proxy, set the following values in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Key
     - Value
   * - ``rate.limit.trusted.proxies``
     - Add the IP address of the proxy to the default ``127.0.0.1,::1``. If you do not add it, all users share the sign-in limits (client registration and token requests), which are counted per IP address
   * - ``session.cookie.secure``
     - ``true``

Paths to Expose
---------------

A web service connects to |Fess| from the servers of that service.
Only the following paths need to be exposed to the internet.

- ``/mcp``
- ``/mcp-oauth/register``, ``/mcp-oauth/token``, ``/mcp-oauth/revoke``, ``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``, ``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

The login screen and the consent screen are opened by the user's browser, so you can also configure them to be exposed only to the internal network.

Allow the paths by exact match.
If you add a prefix-match rule such as ``/css/``, the restriction may be bypassed with a path such as ``/css/..;/admin/``.
If you use prefix matching, reject requests whose path contains ``;``, ``%``, ``\``, ``//``, or ``/..``.

When Using a Context Path
-------------------------

Clients look for the metadata directly under the root of the host.
If |Fess| is published at ``https://fess.example.com/fess``, configure the following forwarding on the proxy.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Request
     - Forward to
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

Managing Grants
===============

Lifetime
--------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - User
     - Grant lifetime
     - Conditions that end it before expiry
   * - |Fess| users
     - 7 days
     - Revocation, a change of password, roles, or groups, or deletion of the user
   * - LDAP and SSO users
     - 8 hours
     - Revocation

The lifetime of an access token is 1 hour, and the client renews it while the grant is valid.
For LDAP and SSO users, the permissions at the time of login are used until the grant ends.
Even if the account is disabled in the authentication infrastructure, searches remain possible until the grant is revoked or expires.

Revocation
----------

Open ``https://fess.example.com/mcp-oauth/grants`` to view the list of grants and revoke them.
Users see their own grants, and administrators see the grants of all users.

The following operations do not revoke grants.

- Logging out of |Fess|
- Changing ``mcp.auth.mode``
- Removing a URI from ``mcp.oauth.server.allowed.redirect.uris`` (only new grants are stopped)

Even if you delete the connection on the client side, the grant in |Fess| may remain.
When you have finished using it, confirm in the list that it has been revoked.

Audit Log
---------

Grants and revocations are recorded in the audit log (``audit.log``) as ``MCP_OAUTH_GRANT`` and ``MCP_OAUTH_REVOKE``.

Settings
========

Specify the following items in ``system.properties``.

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - Key
     - Default
     - Description
   * - ``mcp.oauth.server.issuer``
     - (empty)
     - Public URL of |Fess|. Required
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - (empty)
     - Redirect URIs of the web services allowed to connect
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - Lifetime of an access token (seconds)
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - Lifetime of a grant by a |Fess| user (seconds)
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - Lifetime of a grant by an LDAP or SSO user (seconds)

``mcp.oauth.issuer`` and other keys that do not contain ``server`` are settings for ``oauth`` mode.

Troubleshooting
===============

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Symptom
     - Cause and solution
   * - ``/mcp`` responds without authentication
     - The plugin is older than 15.10.1, or ``mcp.auth.mode`` has not taken effect. Check the version under [System] > [Plugin] in the admin console
   * - ``/mcp`` returns HTTP 503
     - ``mcp.oauth.server.issuer`` is empty, or is an ``http`` URL that does not meet the requirements above. This also occurs when the value of ``mcp.auth.mode`` is wrong
   * - Client registration fails with ``invalid_redirect_uri``
     - The redirect URI of the service is not in ``mcp.oauth.server.allowed.redirect.uris``
   * - You are connected as a different user
     - A |Fess| login remains in the browser. Open ``/logout/``, then connect again
   * - A particular document is not found by search
     - The user's permissions do not include the document's roles. Search from the search page as the same user and compare the results

Trial Environment
=================

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ is a Docker Compose environment with ``fess_oauth`` mode already configured.
It includes sample documents and two users.
Even on a computer without a public URL, you can use the bundled ``bin/tunnel.py`` to create a temporary ``https`` URL and connect from claude.ai.
For the procedure and limitations, see the README of the repository.

Further Reading
===============

- The ``/mcp`` tools and connecting with an access token: :doc:`guide-20`
- Designing document permissions: :doc:`guide-05`
- Configuring LDAP and SSO: :doc:`guide-15`

References
==========

- `fess-webapp-mcp README (15.10.1) <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Claude custom connectors <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
