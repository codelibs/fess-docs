============
API Overview
============


APIs Provided by |Fess|
=======================

This document describes the Web API (v2) provided by |Fess|.
By using the API, you can use |Fess| as a search server from existing web systems, single-page applications (SPAs), and other clients.

.. note::

   In |Fess| 15.7, the API has been updated to **v2**. The former ``/api/v1``
   JSON search API and chat API have been discontinued and consolidated into ``/api/v2``.
   Clients using ``/api/v1`` should migrate to ``/api/v2``.

Base URL
========

The |Fess| v2 API endpoints are provided at the following base URL:

::

    http://<Server Name>/api/v2/

For example, when running in a local environment:

::

    http://localhost:8080/api/v2/

Response Envelope
=================

All v2 JSON responses are returned in a common envelope structure.

::

    {
      "response": {
        "status": 0,
        ...
      }
    }

``response.status`` represents the processing result, following the convention established in v1.

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Values of status

   * - 0
     - Success
   * - 1
     - Client error
   * - 9
     - System error

Table: Values of status

Note that ``response.status >= 1`` always corresponds to an HTTP status code of ``400`` or higher.

Field Names
-----------

All JSON keys — including request bodies, response bodies, and SSE event data — use ``snake_case`` consistently.

Error Response
==============

On error, an ``error`` object is added to the envelope.

::

    {
      "response": {
        "status": 1,
        "error": {
          "code": "invalid_request",
          "message": "..."
        }
      }
    }

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Elements of error

   * - code
     - A stable error code (``snake_case``). Clients are recommended to use this value for localization.
   * - message
     - A human-readable error message. Messages that have a translation, such as the refusals of search parameters and of the tag API, are written in the language of the ``Accept-Language`` request header (in English when the request has no ``Accept-Language`` header); the others (for example ``internal error`` or ``invalid access token``) are the same English text in every language. ``code`` and the HTTP status code do not change with the language, so clients should branch on ``code``, not on the text of ``message``. When every message must be shown in the user's language, localize based on ``code`` on the client side.
   * - details
     - An optional object containing additional structured information (may be omitted). Only some endpoints include it. For example, :doc:`api-health` embeds a search engine cluster snapshot under ``error.details.engine``.

Table: Elements of error

Error Codes and HTTP Status Codes
----------------------------------

The default HTTP status code is determined by ``error.code``.

.. tabularcolumns:: |p{5cm}|p{3cm}|p{7cm}|
.. list-table:: Error Code List

   * - error.code
     - HTTP Status
     - Description
   * - ``invalid_request``
     - 400
     - The request is invalid.
   * - ``auth_required``
     - 401
     - Authentication is required, or the credentials are invalid.
   * - ``forbidden``
     - 403
     - Not permitted (e.g., missing or expired CSRF token).
   * - ``password_change_required``
     - 403
     - The login session must change its password first (see :ref:`api-password-change-required`).
   * - ``not_found``
     - 404
     - The resource was not found.
   * - ``method_not_allowed``
     - 405
     - The HTTP method is not allowed. Supported methods are listed in the ``Allow`` header.
   * - ``not_acceptable``
     - 406
     - The request is not acceptable. This code is reserved and no endpoint currently returns it (a request is never rejected because of the value of the ``Accept`` header).
   * - ``conflict``
     - 409
     - A resource conflict occurred.
   * - ``payload_too_large``
     - 413
     - The request body exceeds the size limit.
   * - ``unsupported_media_type``
     - 415
     - The ``Content-Type`` is not supported (most endpoints require ``application/json``).
   * - ``rate_limited``
     - 429
     - A per-endpoint attempt limit, such as for login, password change or chat, has been exceeded. The ``Retry-After`` header indicates the number of seconds to wait.
   * - ``internal_error``
     - 500
     - An internal server error occurred.
   * - ``service_unavailable``
     - 503
     - The service is temporarily unavailable.

Table: Error Code List

.. note::

   Responses with ``method_not_allowed`` include an ``Allow`` header listing
   the supported HTTP methods.

.. note::

   The server-wide HTTP request rate limit (``rate.limit.enabled=true``; see :doc:`../config/rate-limiting`)
   is applied before the v2 API, so its responses do not use the envelope above.
   A request over the limit gets HTTP 429 with a ``Retry-After`` header (``rate.limit.retry.after.seconds``,
   default ``60``) and this body:

   ::

       {"error":"rate_limit_exceeded","message":"Too many requests. Please retry after 60 seconds.","retry_after":60}

   An IP address over the limit is blocked for ``rate.limit.block.duration.ms``. Requests during that time
   (and requests from IP addresses in ``rate.limit.blocked.ips``) get HTTP 403 with this body.
   This response has no ``Retry-After`` header.

   ::

       {"error":"ip_blocked","message":"Access denied."}

Authentication and Sessions
===========================

The v2 API uses session-based authentication.
Log in via ``POST /auth/login``; on success, a session is established and a CSRF token is issued.
The current authentication state can be checked with ``GET /auth/me``. See :doc:`api-auth` for details.

Endpoints such as search that do not require login can be used anonymously (depending on the System Settings "Login Required" option).

.. _api-password-change-required:

Sessions that must change their password
----------------------------------------

When a local user signs in with a password listed in ``password.invalid.admin.passwords`` (``admin`` by default), the session can do nothing but change the password until it is changed. This applies to logins on the login page (``/login/``) and by ``POST /auth/login``. Until then the v2 API answers ``403 password_change_required``, except for the following endpoints.

- ``/auth/password``
- ``/auth/me``, ``/auth/login``, ``/auth/logout``
- The passkey login (``/auth/passkey/login/options``, ``/auth/passkey/login/verify``)
- ``/ui/config``, ``/health``

Changing the password with ``POST /auth/password`` lifts the restriction. A successful change invalidates the session, so sign in again with the new password. LDAP and SSO users are not affected (an LDAP user who calls ``POST /auth/login`` with a listed password only gets ``password_change_required`` in the response). An empty ``password.invalid.admin.passwords`` turns the check off.

The web APIs that plugins provide (such as ``/api/v1``, ``/json``, ``/suggest`` and ``/mcp``) also answer such a session ``403 password_change_required``. Requests without a session, such as admin API calls and other requests that use only an access token, are not affected.

Credentials
-----------

The OpenAPI definition of the v2 API (``openapi-user.yaml``) lists the credentials that each operation accepts in its ``security`` entry. There are two kinds:

- ``sessionCookie``: the session cookie ``JSESSIONID`` that the response of ``POST /auth/login`` (or of the passkey login) sets. Send it with every request after the login. The login rotates the session ID, so keep the cookie of the login response. The cookie is ``HttpOnly``; the ``Secure`` attribute is added when ``tomcat.sessionCookieSecure`` is enabled, and ``SameSite`` is ``Lax`` by default (``tomcat.sameSiteCookies``). Its name does not change when sessions are kept in the search engine (``FESS_SESSION_STORE``). ``tomcat.sessionCookieName`` changes the name (see :ref:`session-cookie-name`).
- ``accessToken``: an access token that an administrator created, sent as ``Authorization: Bearer <token>`` (a bare ``Authorization: <token>`` is accepted too). Only the search operations list it: ``/search``, ``/documents/all``, ``/documents/export``, ``/documents/{docId}/similar``, ``/suggest-words``, ``/labels`` and ``/popular-words``. The token decides which documents they return and, while "Login Required" is enabled, it stands in for the login. It does not stand in for a login on the other endpoints (favorites, tags, search history, password change, passkeys, chat, AI summary, click, cache). A token that is malformed, not registered or expired is answered ``401 auth_required``.

An empty entry in ``security`` means that the operation also works without a credential, which holds only while "Login Required" is disabled. The ``X-Fess-CSRF-Token`` header is not a credential but a separate requirement (see below).

CSRF Token
----------

Requests that change state (``POST`` / ``PUT`` / ``DELETE``) require the ``X-Fess-CSRF-Token`` header.
A CSRF token can be obtained in the following ways:

- The ``csrf_token`` field in the response from ``POST /auth/login``
- The response from ``GET /ui/config`` (the ``csrf_token`` field when ``csrf_required=true``)

The token is rotated on every login, logout, and password change.

.. note::

   CSRF validation is performed **before** authentication. Therefore, a state-changing request
   that has neither a valid session nor a valid CSRF token will receive
   ``403 forbidden`` rather than ``401 auth_required``.
   ``/auth/login`` is exempt from CSRF validation because no token exists before login.

Streaming Format
================

Some endpoints return responses in a streaming format rather than plain JSON.

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: Streaming Formats

   * - Endpoint
     - Content-Type
     - Description
   * - ``/chat/stream``
     - ``text/event-stream``
     - Server-Sent Events (SSE). See :doc:`api-chat` for details.
   * - ``/search/summary``
     - ``text/event-stream``
     - Server-Sent Events (SSE). See :doc:`api-summary` for details.
   * - ``/documents/all``
     - ``application/x-ndjson``
     - NDJSON (each line is one document in ``{"data":{...}}`` format. Only if a failure occurs mid-stream does the final line become ``{"error":{...}}``). See :doc:`api-search` for details.

Table: Streaming Formats

Types of APIs
=============

|Fess| provides the following v2 APIs.

.. tabularcolumns:: |p{3cm}|p{4cm}|p{8cm}|
.. list-table::

   * - Type
     - Main endpoints
     - Description
   * - :doc:`search <api-search>`
     - ``/search`` , ``/documents/all``
     - API for searching documents and fetching all documents (scroll).
   * - :doc:`label <api-label>`
     - ``/labels``
     - API for retrieving the list of configured labels.
   * - :doc:`suggest <api-suggest>`
     - ``/suggest-words``
     - API for retrieving suggest words.
   * - :doc:`popularword <api-popularword>`
     - ``/popular-words``
     - API for retrieving popular words.
   * - :doc:`related <api-related>`
     - ``/related-queries`` , ``/related-content``
     - API for retrieving related queries and related content.
   * - :doc:`health <api-health>`
     - ``/health``
     - API for retrieving the state of the search engine cluster.
   * - :doc:`auth <api-auth>`
     - ``/auth/login`` , ``/auth/logout`` , ``/auth/me`` , ``/auth/password``
     - API for authentication and session operations (login, logout, authentication state retrieval, password change).
   * - :doc:`ui <api-uiconfig>`
     - ``/ui/config``
     - API for retrieving initial configuration (UI settings) for SPAs.
   * - :doc:`favorite <api-favorite>`
     - ``/favorites`` , ``/documents/{docId}/favorite``
     - API for managing favorite documents.
   * - :doc:`click <api-click>`
     - ``/click``
     - API for recording search result clicks.
   * - :doc:`cache <api-cache>`
     - ``/cache/{docId}``
     - API for retrieving cached document content.
   * - :doc:`similar <api-similar>`
     - ``/documents/{docId}/similar``
     - API for retrieving the documents that have the same content as a document.
   * - :doc:`summary <api-summary>`
     - ``/search/summary``
     - API for getting an AI summary of the search results (experimental).
   * - :doc:`chat <api-chat>`
     - ``/chat`` , ``/chat/stream``
     - API for using the AI search mode (RAG chat) feature.

Table: Types of APIs
