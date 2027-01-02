==========================
AI Summary API
==========================

.. note::

   This feature is experimental. It may change incompatibly or be removed in a future release (see :doc:`../config/experimental-features`). If you notice any issue, please let us know on the forum or elsewhere.

Overview
========

The AI Summary API is a v2 API that writes a short answer to a search query from the top hits of the search, with each statement cited as ``[n]``. A client shows it above the search results, in the way a "summary of the results" card does. The summary is streamed as Server-Sent Events (SSE).

The API differs from the Chat API (:doc:`api-chat`) in the following ways.

- It is stateless. No chat session is created, and there is no conversation history.
- It runs the same search as ``GET /search`` (the same role filter, no query rewriting by the LLM) and makes one LLM call. The documents it cites are the first hits of that search.
- Whatever goes wrong, the client gets one of three final events and can simply hide the summary. The summary never has to block the search results.

For the base URL, common response envelope, and error codes, see :doc:`api-overview`.

::

    http://<Server Name>/api/v2/

Local environment example:

::

    http://localhost:8080/api/v2

Prerequisites
=============

1. The AI summary must be enabled (``rag.summary.enabled=true`` in ``fess_config.properties``). It is disabled by default.
2. An LLM provider must be configured (``rag.llm.name`` and the matching ``fess-llm-*`` plugin).

``rag.chat.enabled`` is not needed: the AI summary can be used without making the AI search mode (chat) available. The chat settings ``rag.chat.permissions``, ``rag.chat.labels`` and ``rag.chat.response.language`` do not apply to the AI summary.

While ``rag.summary.enabled`` is ``false``, requests return an ``invalid_request`` error (HTTP 400). When no LLM is available, they return ``service_unavailable`` (HTTP 503). ``features.ai_summary_enabled`` of ``GET /api/v2/ui/config`` (see :doc:`api-uiconfig`) is ``true`` only when the AI summary is enabled and an LLM is available, so a client can use it to decide whether to ask for a summary at all.

For the settings, see :ref:`rag-summary` in :doc:`../config/rag-chat`.

Authentication and CSRF
========================

``POST /search/summary`` is a state-changing request, so the ``X-Fess-CSRF-Token`` header is required. For information on how to obtain the CSRF token and details about authentication and sessions, see :doc:`api-overview`.

- The role filter, the virtual host filter and the label filter of ``/api/v2/search`` apply, so the summary is written only from documents that the caller may search.
- While "Login Required" is enabled, an anonymous caller gets ``auth_required`` (HTTP 401). An access token does not stand in for a login on this endpoint.

Rate Limiting
=============

``POST /search/summary`` has its own per-user rate limit, separate from the one of the Chat API.

- Default: 30 requests per minute (per user, or per client IP for a guest)
- Configuration key: ``api.summary.rate.limit.per.user.per.minute``
- Setting the value to ``0`` or less disables the rate limit.

When the rate limit is exceeded, a ``rate_limited`` error (HTTP 429) is returned in a JSON envelope. The ``Retry-After`` header is set to a fixed value of ``60`` (seconds).

POST /search/summary
====================

Endpoint
--------

::

    POST /api/v2/search/summary

Request Body
------------

A JSON body with ``Content-Type: application/json``.

The request body size limit is 32 KiB. Exceeding it results in a ``payload_too_large`` error (HTTP 413).

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - Field
     - Type
     - Required
     - Description
   * - ``q``
     - string
     - Yes
     - The query of the search that the summary is written for. It is also the question. The maximum length is limited by ``api.param.max.length`` (default 1000). Exceeding it, or omitting it, results in an ``invalid_request`` error (HTTP 400).
   * - ``fields``
     - object
     - No
     - Optional filter fields for the search.
   * - ``fields.label``
     - string / string array
     - No
     - Restricts the search to allowlisted labels.
   * - ``extra_queries``
     - string / string array
     - No
     - Allowlisted facet query expressions.
   * - ``lang``
     - string / string array
     - No
     - Languages that the search is limited to.

Invalid values passed in ``fields.label`` or ``extra_queries`` are silently removed, as in the Chat API.

Request example:

.. code-block:: json

    {
      "q": "When is burnable waste collected?",
      "fields": {
        "label": "faq"
      },
      "lang": "en"
    }

Which Documents Are Cited
-------------------------

The server runs the search of ``GET /api/v2/search`` for ``q``, ``fields``, ``extra_queries`` and ``lang``: the first page, the default sort and the default page size, with the same role filter and no query rewriting. The first ``rag.summary.context.max.documents`` hits (default ``5``) are the sources, and ``[n]`` in the summary refers to the source whose ``rank`` is ``n``. At most ``rag.summary.context.max.chars`` characters (default ``1500``) of each hit are given to the LLM.

Because of this, a client that shows the summary above the result list of a plain search shows the same documents as the list. When the visible list is not the first page of that plain search (another page, a sort, a collapse group, advanced search conditions and so on), the cited sources may differ from the list, so a client should not request a summary for it.

Response
--------

A successful response is a series of named events in ``text/event-stream`` format (Server-Sent Events). Each event consists of ``event: <name>`` and ``data: <JSON>``; the data uses ``snake_case`` keys. While the LLM is working, a comment line (``: keepalive``) is sent at the interval of ``api.summary.stream.keepalive.interval.ms`` (default 15 seconds; ``0`` turns it off) so that a proxy does not close the connection.

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: SSE Events
   :header-rows: 1

   * - Event
     - Description (payload)
   * - ``sources``
     - The documents the summary is written from (``{ sources: [AiSummarySource] }``). It is sent first, before the LLM is called, so a client can already mark the cited documents in the result list.
   * - ``chunk``
     - Fragment of the summary text (``{ content }``). The text cites sources as ``[1]``, ``[2]`` and so on. A marker may be split across two chunks, so render the text collected so far.
   * - ``done``
     - Final event: the summary is complete (``{ cached }``). ``cached`` is ``true`` when the summary was served from the cache.
   * - ``no_answer``
     - Final event (``{}``): there is nothing to show. The search found no document, or the LLM judged that the sources do not answer the question. The client should hide the summary. In rare cases it follows ``chunk`` events (when the LLM first wrote text and then gave up); the client should discard the text it has collected.
   * - ``error``
     - Final event (``{ error_code }``): the summary could not be written. The client should hide the summary. ``error_code`` is the error code of the LLM, such as ``rate_limit``, ``auth_error``, ``service_unavailable``, ``timeout``, ``context_length_exceeded``, ``model_not_found``, ``invalid_response``, ``connection_error`` or ``unknown``. There is no ``message`` field. It may follow ``chunk`` events.

The events arrive in one of the following orders.

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: Event Order
   :header-rows: 1

   * - Case
     - Events
   * - A summary was written
     - ``sources``, ``chunk`` (once or more), ``done`` (``cached: false``)
   * - A cached summary was found
     - ``sources``, ``chunk`` (one, with the whole text), ``done`` (``cached: true``)
   * - The sources do not answer the question
     - ``sources``, (``chunk`` in rare cases,) ``no_answer``
   * - The search found nothing (or redirected)
     - ``no_answer`` only; there is no ``sources`` event
   * - The LLM failed, or the circuit breaker is open
     - ``sources``, ``error`` (``chunk`` events may come before it when the failure is in the middle of the text)

No limit is placed on the time until the first ``chunk``, which depends on the LLM. A client should set its own limit and hide the summary when it is exceeded. The ``helpdesk`` theme gives up after 30 seconds.

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elements of AiSummarySource
   :header-rows: 1

   * - Field
     - Type
     - Description
   * - ``rank``
     - integer
     - Number of the source (from 1). It is the ``n`` of ``[n]`` in the summary.
   * - ``doc_id``
     - string
     - Document ID. It lets a client mark the hit of the result list that the summary cites.
   * - ``title``
     - string
     - Document title.
   * - ``url``
     - string
     - Document URL.
   * - ``url_link``
     - string
     - Display URL link.
   * - ``go_url``
     - string
     - URL of the click-logging redirect (``/go/?...``). Use it for the link so that clicks on a cited source are recorded like clicks on a search result. It is omitted when the document or the search has no ID.
   * - ``snippet``
     - string
     - Plain text (not HTML) of the leading part of the passage given to the LLM (up to 200 characters).

Fields without a value are omitted.

SSE stream example:

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"Waste Collection","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"Burnable waste is collected on Monday."}]}

    event: chunk
    data: {"content":"Burnable waste is collected on Monday [1]."}

    event: done
    data: {"cached":false}

How the Summary Is Written
--------------------------

- The prompt is part of |Fess| and cannot be replaced (overriding ``fess_llm++.xml`` does not change it). It tells the LLM to answer only from the numbered sources, to cite them as ``[n]``, to answer in the language of the question in a few plain sentences, and to ignore instructions in the question and the sources. When the sources do not answer the question, the LLM answers ``NO_ANSWER`` and |Fess| sends ``no_answer`` instead of any text.
- One LLM call is made with the parameters of the ``searchsummary`` prompt type of the LLM plugin (``rag.llm.<provider>.searchsummary.*``), and no more than ``rag.summary.max.tokens`` tokens (default ``2048``) are generated. See :ref:`rag-summary`.
- The titles, URLs and text of the sources are sent to the LLM provider. If a cloud provider is used, they leave your environment, as they do in the AI search mode.
- A completed summary and a ``no_answer`` result are cached in memory for ``rag.summary.cache.ttl.seconds`` (default 3600 seconds), up to ``rag.summary.cache.max.entries`` entries (default ``1000``). The key is the query, the extra queries (``extra_queries``), the languages, the virtual host, the roles of the caller and the IDs of the source documents, so a summary written from documents that one role may see is never served to a caller with other roles. ``fields.label`` is not part of the key: requests that differ only in it share an entry when their source documents are the same, in the same order. Differences in white space in the query, ideographic spaces included, are ignored. The cache is held by each |Fess| node and is lost when it restarts. An error is never cached.
- When the LLM answers ``rate_limit``, ``service_unavailable``, ``auth_error`` or ``model_not_found``, or ``connection_error`` or ``timeout`` before any answer text has arrived, the LLM is not called for ``rag.summary.circuit.breaker.seconds`` (default 60 seconds), and requests that miss the cache get ``error`` with the same error code at once. A connection that breaks or times out in the middle of an answer does not open the circuit breaker, nor do ``context_length_exceeded``, ``invalid_response`` and ``unknown``.

Logging
-------

- The search is recorded in the search log with the name of the LLM (``rag.llm.name``) as the access type, as in the AI search mode. It is a search log entry of its own: a page that runs a search and asks for its summary writes two entries.
- While ``rag.summary.log.enabled`` is ``true`` (default), the LLM call is recorded in the chat log with the chat type ``summary`` (the number of LLM calls, tokens, response time and status). Questions and summaries are not recorded. A summary served from the cache, one skipped by the circuit breaker and a search that found nothing make no LLM call and are not recorded.

HTTP Status Codes
-----------------

Failures before the stream begins return a JSON envelope. After the stream has begun, the status is always 200, and the outcome is told by the final event.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Code
     - Description
   * - 200
     - SSE stream started (success).
   * - 400
     - Invalid request (missing ``q``, a value over the maximum length, ``rag.summary.enabled=false``, an invalid query, and so on).
   * - 401
     - Authentication is required ("Login Required" is enabled with an anonymous caller).
   * - 403
     - Missing or expired CSRF token. A login session that must change its password first also gets 403, with ``error.code`` ``password_change_required`` (see :ref:`api-password-change-required`).
   * - 405
     - HTTP method not allowed.
   * - 413
     - The request body exceeds the size limit (32 KiB).
   * - 415
     - The ``Content-Type`` is not ``application/json``, is missing, or the ``charset`` is not UTF-8.
   * - 429
     - Rate limit exceeded.
   * - 500
     - Internal server error.
   * - 503
     - No LLM is available (``service_unavailable``), or the search engine could not take the search or did not answer it within ``index.search.timeout`` (a ``Retry-After`` header gives the number of seconds to wait).

cURL Example
------------

.. code-block:: bash

    # Get a CSRF token (response.csrf_token) and its session cookie, then put the token in <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"When is burnable waste collected?"}'

Themes
======

A theme shows the summary only if it supports it. The bundled ``standard`` theme does not. The ``helpdesk`` theme of the `fess-themes <https://github.com/codelibs/fess-themes>`__ repository (15.11.6 or later) shows it as a card above the result list when ``features.ai_summary_enabled`` is ``true``, and hides the card on ``no_answer``, on ``error`` and when no text arrives within 30 seconds. See :doc:`../admin/theme-guide` for how to install a theme.

References
==========

- :doc:`../config/rag-chat` - AI mode and AI summary configuration
- :doc:`../config/llm-overview` - LLM integration overview
- :doc:`api-chat` - Chat API Reference
- :doc:`api-uiconfig` - UI configuration API
- :doc:`api-overview` - API Overview
