==========
Search API
==========

This document describes the v2 Search API of |Fess|.
For the common response envelope, error model, and CSRF, see :doc:`api-overview`.

The base URL is ``http://<Server Name>/api/v2/`` (local environment example: ``http://localhost:8080/api/v2``).

Document Search
===============

Request
-------

==================  ====================================================
HTTP Method         GET
Endpoint            ``/api/v2/search``
==================  ====================================================

Searches for documents matching the query and returns the results in a common envelope.
All field names in the payload use ``snake_case``.

The ``q`` parameter accepts the same search syntax available on the standard search screen -- AND/OR/NOT search, field-specified search, wildcard search, fuzzy search, and more. For details on the search syntax, see :doc:`../user/index`.

Request Parameters
~~~~~~~~~~~~~~~~~~

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Request Parameters

   * - ``q``
     - Search term (URL-encoded). The maximum length is limited by ``api.param.max.length`` (default 1000). Exceeding it results in an ``invalid_request`` error (HTTP 400). This limit is separate from the search engine's own limits.
   * - ``start``
     - Zero-based start position (integer, ``>=0``, default ``0``).
   * - ``offset``
     - Send back the ``offset`` of the response to the previous page when you request a page that starts at or beyond ``rank.fusion.window_size`` (``200`` by default) (integer, ``>=0``, default ``0``). When |Fess| performs the rank fusion (``rank.fusion.mode=legacy``, ``keyword`` with a searcher added by a plugin, or a search that the search engine cannot fuse), the first pages are fused results and the later pages are keyword results. ``offset`` is how many of the top fused results are not in the window of the keyword results; it shifts ``start`` back so that the later pages follow the fused ones without a gap or a repeat. When the search engine performs the fusion, every page is fused and ``offset`` is ``0``. If omitted, it is ``0``.
   * - ``num``
     - Page size (integer, ``>=1``, default ``10``). A value of ``<= 0`` results in ``invalid_request``. Values exceeding the configured maximum are silently clamped. Whether clamping occurred can be detected by comparing the request ``num`` with the response ``page_size``.
   * - ``sort``
     - Sort order (e.g., ``score``).
   * - ``lang``
     - Search language. Can be specified multiple times (array). Example: ``en``.
   * - ``ex_q``
     - Additional query expression. Can be specified multiple times.
   * - ``collapse_group``
     - Lists the documents of one collapse group: pass the ``collapsed_docs_group`` of a hit. The search is then not collapsed. While the results are not collapsed, it filters on the content signature (this needs the CodeLibs plugins; it is ignored without them).
   * - ``fields.label``
     - Filter by label name. Can be specified multiple times. This is the most common case of the general ``fields.<name>`` family; any ``fields.<name>`` query parameter narrows results to documents where field ``<name>`` matches the specified value.
   * - ``as.*``
     - Advanced search conditions. Any ``as.<name>`` (e.g., ``as.q``, ``as.filetype``) is passed to the advanced search condition builder. Can be specified multiple times per name.
   * - ``track_total_hits``
     - Forwarded to the search engine to control accurate hit count (e.g., ``true`` or an integer threshold). Affects whether ``record_count_relation`` is ``EQUAL_TO`` or ``GREATER_THAN_OR_EQUAL_TO``. ``false`` is not accepted and produces ``invalid_request``.
   * - ``facet.field``
     - Facet field. Can be specified multiple times (array).
   * - ``facet.query``
     - Facet query. Can be specified multiple times (array).
   * - ``facet.size``
     - Maximum number of facet terms to return (integer, ``>=1``). When given together with ``facet.field`` or ``facet.query``, a value of ``0`` or less and a value that is not an integer produce ``invalid_request`` (HTTP 400). A value above ``query.facet.fields.size.max`` (default ``1000``) is silently clamped.
   * - ``facet.minDocCount``
     - Minimum number of documents a facet term must appear in (integer). When given together with ``facet.field`` or ``facet.query``, a value that is not an integer produces ``invalid_request``.
   * - ``facet.sort``
     - Facet sort order.
   * - ``facet.missing``
     - How to handle faceting for documents that do not have a value.
   * - ``geo.location.point``
     - Center point for geographic coordinates (e.g., ``35.0,139.0``).
   * - ``geo.location.distance``
     - Distance from the center point (e.g., ``10km``).

Table: Request Parameters

Response
--------

On success (200), the following fields are returned directly under ``response`` in the common envelope.

::

    {
      "response": {
        "status": 0,
        "q": "Fess",
        "query_id": "f8b1c2d3e4a5",
        "exec_time": 0.012,
        "query_time": 8,
        "page_size": 20,
        "page_number": 1,
        "record_count": 42,
        "record_count_relation": "EQUAL_TO",
        "page_count": 3,
        "offset": 0,
        "highlight_params": "&hq=Fess",
        "next_page": true,
        "prev_page": false,
        "start_record_number": 1,
        "end_record_number": 20,
        "page_numbers": ["1", "2", "3"],
        "partial": false,
        "timed_out": false,
        "shard_failed": false,
        "search_query": "title:Fess OR content:Fess",
        "requested_time": 1717142400000,
        "related_query": ["enterprise search"],
        "related_contents": [],
        "data": [
          {
            "doc_id": "a1b2c3d4e5f6",
            "url": "https://example.com/",
            "title": "Example",
            "content_description": "An example document about Fess.",
            "score": 1.2345
          }
        ],
        "facet_field": [
          {
            "name": "label",
            "result": [
              { "value": "news", "count": 12 }
            ]
          }
        ],
        "facet_query": [
          { "value": "filetype:html", "count": 30 }
        ],
        "permission_state": "RESOLVED"
      }
    }

Each field is described below.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Response Fields

   * - ``q``
     - Search term (nullable).
   * - ``query_id``
     - Query identifier.
   * - ``exec_time``
     - Execution time (double, seconds).
   * - ``query_time``
     - Search engine query time (int64, milliseconds).
   * - ``page_size``
     - Page size.
   * - ``page_number``
     - Current page number.
   * - ``record_count``
     - Number of hits (int64). The exact count is tracked only up to ``query.track.total.hits`` (default: ``10000``); when there are more hits, this value is that limit and ``record_count_relation`` is ``GREATER_THAN_OR_EQUAL_TO``. The limit can be changed per request with ``track_total_hits``.
   * - ``record_count_relation``
     - When ``EQUAL_TO``, the count is exact; when ``GREATER_THAN_OR_EQUAL_TO``, only the lower bound is known.
   * - ``page_count``
     - Total number of pages.
   * - ``offset``
     - The value of the request parameter ``offset`` to send with a request for a later page (integer, ``>=0``); see ``offset`` in the request parameters. ``0`` when |Fess| does not fuse the results.
   * - ``highlight_params``
     - Query parameter string for highlighting.
   * - ``next_page``
     - Whether there is a next page (bool).
   * - ``prev_page``
     - Whether there is a previous page (bool).
   * - ``start_record_number``
     - Starting record number for this page.
   * - ``end_record_number``
     - Ending record number for this page.
   * - ``page_numbers``
     - Array of page numbers to display in the pager (strings).
   * - ``partial``
     - Whether the result may be incomplete (bool). Always ``true`` when ``timed_out`` or ``shard_failed`` is ``true``; it can also be ``true`` when neither is, for example when the search could not be run, or when the semantic search of a hybrid search could not be run (for example when the embedding provider cannot be reached; only the keyword search results are returned).
   * - ``timed_out``
     - Whether the query timeout (``query.timeout``) elapsed and the search engine stopped collecting results, or the semantic search of a hybrid search did not answer within ``rank.fusion.timeout`` and was left out (bool).
   * - ``shard_failed``
     - Whether one or more shards failed (bool).
   * - ``search_query``
     - The actual search query that was executed.
   * - ``requested_time``
     - Request timestamp (int64, epoch milliseconds).
   * - ``related_query``
     - Array of related queries (strings).
   * - ``related_contents``
     - Array of related content (strings).
   * - ``data``
     - Array of search results; one element per document. Only fields permitted by ``QueryFieldConfig#isApiResponseField`` are included; null values and empty keys are excluded.
   * - ``facet_field``
     - Array present only when facet fields were requested. Each element is ``{name, result:[{value, count}]}``.
   * - ``facet_query``
     - Array present only when facet queries were requested. Each element is ``{value, count}``.
   * - ``permission_state``
     - Whether the group and role permissions of the searching user have been resolved (``RESOLVED``, ``PENDING`` or ``FAILED``). ``PENDING`` (still being resolved) and ``FAILED`` (failed, or only partly resolved) mean that the user holds fewer permissions than they should, so the results may miss documents the user should be able to see. A guest is ``RESOLVED``.

Table: Response Fields

.. note::

   When a plugin sends the search elsewhere instead of running it (for example a DuckDuckGo-style bang such as ``!g``), the success response holds only ``q`` and ``redirect_url``. The client is expected to navigate to ``redirect_url``.

.. note::

   A result with ``partial: true``, ``record_count: 0`` and an empty ``data`` does not mean that no document matches. |Fess| answers in this form, with HTTP status 200, when the search engine cannot run the search, for example when it is stopped or cannot be reached; the search page of the bundled theme shows it as an incomplete search, not as an error. Check ``partial`` before a client treats 0 hits as "no results", and use :doc:`api-health` to find out whether the search engine is available: while it is not, ``/api/v2/health`` answers 503. When the search engine refuses the search for lack of capacity, the index is closed, or the search engine does not answer the search within ``index.search.timeout``, the answer is the 503 described in the table below instead.

Error Response
--------------

For details on the error model, see :doc:`api-overview`. The HTTP statuses returned by this endpoint are as follows.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Error Response

   * - Status Code
     - Description
   * - 400 Bad Request
     - The request is invalid (for example an invalid query, ``num`` of ``0`` or less, an invalid ``facet.*`` parameter, or ``track_total_hits=false``).
   * - 401 Unauthorized
     - Authentication is required (the login-required setting is enabled with an anonymous caller, or the request carries an access token that is not registered or has expired).
   * - 403 Forbidden
     - The login session must change its password first. ``error.code`` is ``password_change_required`` (see :ref:`api-password-change-required`).
   * - 405 Method Not Allowed
     - The HTTP method is not allowed.
   * - 500 Internal Server Error
     - An internal server error occurred.
   * - 503 Service Unavailable
     - The search engine refused the search for lack of capacity (it answered 429 or 503), or did not answer it within ``index.search.timeout`` (``3m`` by default). ``error.code`` is ``service_unavailable``, and a ``Retry-After`` header gives the number of seconds to wait (``5``). The query itself is fine, so retry after a short wait.

Table: Error Response

Fetching All Documents (Scroll Search / NDJSON)
===============================================

Request
-------

==================  ====================================================
HTTP Method         GET
Endpoint            ``/api/v2/documents/all``
==================  ====================================================

Streams all documents matching the query as NDJSON (``application/x-ndjson``).
Each line is a ``{"data":{...}}`` object containing fields permitted by ``QueryFieldConfig#isApiResponseField``. Unlike ``GET /search``, the search score ``score`` is not included.

If a failure occurs mid-stream, including a search that is not answered within ``index.search.timeout``, the status stays ``200`` and the final line is flushed as follows:

::

    {"error":{"code":"internal_error","message":"stream error"}}

Therefore, clients must check the first key of the last line to distinguish successful completion (``data``) from a server error (``error``).

The query is built from ``q``, ``sort``, ``lang``, ``ex_q``, ``fields.*`` and ``as.*``. ``num`` is the number of documents read from the search engine in each batch, not a limit on the stream. The results are not collapsed, and ``collapse_group``, ``start``, ``offset``, ``track_total_hits``, ``facet.*`` and ``geo.*`` are ignored.
Scroll search is disabled by default (``api.search.scroll=false``). While it is disabled, the endpoint returns ``invalid_request`` (400). To enable it, set ``api.search.scroll=true`` in ``fess_config.properties`` (see :doc:`../config/search-scroll`).

Request Parameters
~~~~~~~~~~~~~~~~~~

The parameters explicitly specified in the spec are as follows.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Request Parameters

   * - ``q``
     - Search term.
   * - ``sort``
     - Sort order.
   * - ``num``
     - Page (scroll batch) size (integer, ``>=1``). A value of ``<= 0`` results in ``invalid_request``.
   * - ``lang``
     - Search language. Can be specified multiple times (array).
   * - ``ex_q``
     - Additional query expression. Can be specified multiple times (array).
   * - ``fields.label``
     - Filter by label name. Can be specified multiple times (array). Part of the general ``fields.<name>`` family (see ``GET /search``).

Table: Request Parameters

Response
--------

On success (200), the Content-Type is ``application/x-ndjson``, with one document per line as shown below.

::

    {"data":{"url":"https://example.com/","title":"Example"}}
    {"data":{"url":"https://example.org/","title":"Example Org"}}

Error Response
--------------

For details on the error model, see :doc:`api-overview`. The HTTP statuses returned by this endpoint are as follows.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Error Response

   * - Status Code
     - Description
   * - 400 Bad Request
     - Invalid query, ``num <= 0``, or scroll search disabled with ``api.search.scroll=false``.
   * - 401 Unauthorized
     - Authentication is required (the login-required setting is enabled with an anonymous caller, or the request carries an access token that is not registered or has expired).
   * - 403 Forbidden
     - The login session must change its password first. ``error.code`` is ``password_change_required`` (see :ref:`api-password-change-required`).
   * - 405 Method Not Allowed
     - The HTTP method is not allowed.
   * - 500 Internal Server Error
     - An internal server error occurred.
   * - 503 Service Unavailable
     - The search engine could not take the request: it is not reachable, it refused the request for lack of capacity, or it did not answer a search within ``index.search.timeout`` before the first document was sent. ``error.code`` is ``service_unavailable``, and a ``Retry-After`` header gives the number of seconds to wait (``5``). The request itself is fine, so retry after a short wait.

Table: Error Response

Related Topics
==============

- :doc:`../user/search-field` - Field-specified search
- :doc:`../user/special-char` - Special characters and escaping
- :doc:`../user/search-wildcard` - Wildcard search
- :doc:`api-similar` - Similar documents API
