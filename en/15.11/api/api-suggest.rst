===========
Suggest API
===========

Fetching the Suggest Words List
================================

Request
-------

==================  ====================================================
HTTP Method         GET
Endpoint            ``/api/v2/suggest-words``
==================  ====================================================

By sending a request to |Fess| such as ``http://<Server Name>/api/v2/suggest-words?q=fes``, you can receive a list of suggest words for the given prefix in JSON format.

Suggest words come from three sources:

- **Documents** — Generated from crawled documents. To obtain them, enable "Suggest from Documents" in the admin console under System > General.
- **Search terms (search log)** — Generated from users' search logs. To obtain them, enable "Suggest from Search Terms" in the admin console under System > General.
- **User dictionary** — Suggest words registered by administrators. These are always returned regardless of the settings above.

Even when "Suggest from Documents" and "Suggest from Search Terms" are disabled, the API does not return an error; the corresponding suggest words are simply omitted from the results.
Suggest words are also automatically filtered based on the roles of the requesting user.

For the common response envelope and error model, see :doc:`api-overview`.

Request Parameters
------------------

The available request parameters are as follows:

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Request Parameters

   * - q
     - Search term (prefix) for suggestion. If omitted, suggest words are returned without prefix filtering. The maximum length is ``api.param.max.length`` (default 1000) characters, and the maximum number of terms separated by spaces or ideographic spaces is ``api.suggest.max.terms`` (default 20). Exceeding either results in an ``invalid_request`` error (HTTP 400). (Example) ``q=fes``
   * - num
     - Maximum number of suggested words (integer, >= 1). Default ``10``. A value of ``0`` or less produces ``invalid_request`` (HTTP 400). A value above ``paging.search.page.max.size`` (default ``100``) is clamped to it. If a non-numeric value is specified, the default is used. (Example) ``num=20``
   * - fn
     - Field name to narrow down suggestion targets. Can be specified multiple times (array). Up to ``api.param.max.array.size`` (default 100) values of up to ``api.param.max.length`` (default 1000) characters each. Exceeding this results in an ``invalid_request`` error (HTTP 400). (Example) ``fn=content&fn=title``
   * - lang
     - Search language. Can be specified multiple times (array). Values are converted to language codes by ``query.language.mapping`` (for example, ``en-US`` becomes ``en``), and unsupported and duplicate values are dropped. The first ``api.suggest.max.languages`` (default 5) in the order given are used, and the rest are ignored without an error. The limits on the number and length of values are the same as for ``fn``. (Example) ``lang=en``
   * - label
     - Label (tag) name to filter by. Can be specified multiple times (array). The specified values are matched against the ``types`` of each suggest word. The limits on the number and length of values are the same as for ``fn``. (Example) ``label=java``

.. note::

   In v2, field names are specified with the ``fn`` parameter (not ``fields`` as in v1).
   Instead of listing values as a comma-separated string, ``fn`` is repeated to pass multiple values.

Response
--------

On success, the following response is returned in the common envelope format.

::

    {
      "response": {
        "status": 0,
        "q": "fes",
        "page_size": 10,
        "record_count": 355,
        "query_time": 18,
        "suggest_words": [
          {
            "text": "fess",
            "types": [
              "label1"
            ]
          }
        ]
      }
    }

Each element of ``response`` is as follows:

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Response Information

   * - q
     - The requested search term (string). Returns an empty string when ``q`` is omitted.
   * - page_size
     - Number of suggested words actually returned (the number of elements in ``suggest_words``). It is not the value of ``num`` and can be smaller.
   * - record_count
     - Total number of matching suggest words (64-bit integer).
   * - query_time
     - Query processing time in milliseconds (64-bit integer).
   * - suggest_words
     - Array of suggest words. Each element has ``text`` and ``types``.
   * - text
     - Suggest word (string).
   * - types
     - Array of tags associated with the suggest word (array of strings). Each tag is derived from the ``label`` or ``virtual_host`` field of a document, or from filter conditions extracted from the search log. Returns an empty array when there are no tags.

.. note::

   ``types`` contains tag values, not the kind of the suggest word (such as ``document`` or ``query``). This array corresponds to the ``labels`` field of suggest items in v1.
   The ``label`` request parameter filters against these ``types`` values.

Usage Examples
==============

Request example using curl:

::

    curl "http://localhost:8080/api/v2/suggest-words?q=fes"

Error Response
==============

When the Suggest API fails, a common error envelope is returned. For details on the error model, see :doc:`api-overview`.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Error Response

   * - Status Code
     - Description
   * - 400 Bad Request
     - ``num`` is ``0`` or less; ``q``, ``fn``, ``lang`` or ``label`` exceeds ``api.param.max.length`` or ``api.param.max.array.size``; or ``q`` has more terms than ``api.suggest.max.terms``. ``error.code`` is ``invalid_request``.
   * - 401 Unauthorized
     - Authentication is required (the login-required setting is enabled with an anonymous caller, or the request carries an access token that is not registered or has expired).
   * - 403 Forbidden
     - The login session must change its password first. ``error.code`` is ``password_change_required`` (see :ref:`api-password-change-required`).
   * - 405 Method Not Allowed
     - An unsupported HTTP method was specified. The ``Allow`` header indicates ``GET``.
   * - 500 Internal Server Error
     - An internal server error occurred.
   * - 503 Service Unavailable
     - The search engine could not take the request: it is not reachable, or it refused the request for lack of capacity. ``error.code`` is ``service_unavailable``, and a ``Retry-After`` header gives the number of seconds to wait (``5``). The request itself is fine, so retry after a short wait.
