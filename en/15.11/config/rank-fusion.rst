===================================================
Hybrid Search and Rank Fusion (Semantic + Keyword)
===================================================

Overview
========

**Hybrid search** in |Fess| combines traditional keyword search (BM25) with **semantic (vector) search** and merges the two result sets with **Rank Fusion** to produce more accurate, more relevant rankings. Rank Fusion integrates the results of multiple searchers into a single optimized ranking.

Since |Fess| 15.8, semantic search (content chunking + vector search) has been provided as a core
feature. In 15.11, when ``rank.fusion.mode`` is not ``keyword`` (the default), the
semantic searcher is registered with Rank Fusion automatically (see :ref:`rank-fusion-mode`).
See :doc:`search-semantic` for how to configure it.

The Rank Fusion feature of |Fess| integrates multiple search results to
provide more accurate search results.

What is Rank Fusion
===================

Rank Fusion is a technique that combines results from multiple search algorithms
or scoring methods (for example keyword/BM25 and semantic/vector search) to generate a single optimized ranking.

Key benefits:

- Combines the strengths of different algorithms
- Improves search accuracy
- Provides diverse search results

Supported Algorithm
===================

|Fess| supports the RRF (Reciprocal Rank Fusion) algorithm for Rank Fusion.

RRF (Reciprocal Rank Fusion)
----------------------------

RRF calculates a score by summing the reciprocal of each document's rank in each
search result. When a document is retrieved by multiple searchers, its scores are
added together.

Formula::

    score(d) = Σ 1 / (k + rank(d))

- ``k``: Constant parameter that controls the influence of rank (default: 20)
- ``rank(d)``: Rank of document d in each search result (0-based)
- ``Σ``: Sum over all searchers in which document d appears

.. note::

   When |Fess| performs the fusion (``rank.fusion.mode=legacy``, or a search that the search engine cannot fuse), the algorithm is fixed to RRF and per-searcher
   weighting is not supported: every searcher contributes with the same weight when the scores are
   summed, and ``rank.fusion.rank_constant`` is the only setting that lets you adjust the ranking
   behavior. When the search engine performs the fusion, other combination techniques and
   per-searcher weights are available (see :ref:`rank-fusion-engine`).

.. _rank-fusion-mode:

Search Mode (rank.fusion.mode)
==============================

``rank.fusion.mode`` in ``fess_config.properties`` selects how a document search combines the keyword
search with vector search. A change requires a restart of |Fess|. With Docker, add
``-Dfess.config.rank.fusion.mode=hybrid`` to ``FESS_JAVA_OPTS``.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Value
     - Behavior
   * - ``keyword``
     - Default. The semantic searcher takes no part, so with the searchers shipped with |Fess| this is keyword search only. A searcher added by a plugin is still fused by |Fess|.
   * - ``hybrid``
     - Recommended for hybrid search. The search engine fuses the searchers into one request (see :ref:`rank-fusion-engine`). A search that it cannot fuse is fused by |Fess|.
   * - ``legacy``
     - Deprecated. |Fess| runs every searcher and fuses their results itself.
   * - ``fusion``
     - Experimental. Like ``hybrid``, but the search engine fuses with the ``fusion`` block of OpenSearch 3.10 or later instead of a search pipeline (see :ref:`rank-fusion-mode-fusion`).

A blank value means ``keyword``. An unknown value is also treated as ``keyword``, and |Fess| writes an
ERROR log at startup.

``content_chunker.search.enabled`` and ``rank.fusion.engine.enabled`` of 15.10 and earlier were removed
and are ignored. See :ref:`upgrade-1511-rank-fusion-mode` when upgrading. Naming ``legacy`` in
``rank.fusion.searchers`` is unrelated to ``rank.fusion.mode=legacy``: it selects a keyword-only
searcher, which ``rank.fusion.mode=keyword`` replaces.

Settings
========

fess_config.properties
----------------------

Basic configuration::

    # Window size (number of results to fuse)
    # Note: Must be >= paging.search.page.max.size × 2.
    # If the value is below this minimum, the minimum is used automatically.
    rank.fusion.window_size=200

    # Rank constant (k parameter for RRF)
    rank.fusion.rank_constant=20

    # Number of threads for parallel processing
    # (if 0 or less, availableProcessors × 3 / 2 + 1 is used)
    rank.fusion.threads=-1

    # Score field name (field that stores the fused score)
    rank.fusion.score_field=rf_score

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Property
     - Default
     - Description
   * - ``rank.fusion.window_size``
     - ``200``
     - Maximum number of results retrieved from each searcher for fusion. Must be >= ``paging.search.page.max.size × 2`` (``200`` by default); if a smaller value is set, it is automatically raised to this minimum (a WARN log is written at startup).
   * - ``rank.fusion.rank_constant``
     - ``20``
     - The constant ``k`` in the RRF formula. A larger value reduces the score difference between higher- and lower-ranked results.
   * - ``rank.fusion.threads``
     - ``-1``
     - Number of threads in the fixed thread pool used to run multiple searchers in parallel. If ``0`` or less is specified, ``availableProcessors × 3 / 2 + 1`` is used automatically (the calculation uses integer arithmetic, so the fractional part is truncated: for example, 4 cores → 7 and 5 cores → 8).
   * - ``rank.fusion.score_field``
     - ``rf_score``
     - Name of the result-document field used to store the fused score.

.. note::

   **When changes take effect**

   All four settings above require |Fess| to be restarted before a change takes effect. Values
   read from ``fess_config.properties`` are cached in the JVM, so editing the file while |Fess| is
   running has no effect.

   For reference, ``rank.fusion.window_size`` is read once at startup and ``rank.fusion.threads``
   is read when the thread pool is created. The thread pool is created when a searcher other than
   ``default`` (such as the semantic searcher) is registered, so if semantic search is disabled,
   no thread pool is created at all.

JVM System Properties
---------------------

The searchers to use are specified as a JVM system property. Add the following to
``fess.in.sh``::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Drank.fusion.searchers=default,semantic_chunk"

For ``fess.in.bat``, write it as follows::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Drank.fusion.searchers=default,semantic_chunk

This property behaves as follows:

- It is set as a JVM option, not in ``fess_config.properties``. Specify the key name
  ``rank.fusion.searchers`` exactly as-is. The prefixed forms that are common for other settings,
  ``-Dfess.config.`` and ``-Dfess.system.`` (for example ``-Dfess.config.rank.fusion.searchers``),
  are not recognized.
- Instead of a JVM option, you can also enter it on a single line, such as
  ``rank.fusion.searchers=default,semantic_chunk``, in the "System Property" field under
  System > General in the admin console. Note that a value in that field is applied only when
  a system property of the same name is not already set. A ``-D`` option therefore takes
  precedence, and changing a value that has already been applied requires restarting |Fess|.
- ``default`` is the searcher that performs standard keyword search and is always available.
- A searcher's name is derived from its implementation class name by removing the trailing
  ``Searcher`` and decamelizing the remainder into lowercase snake_case
  (``SemanticChunkSearcher`` → ``semantic_chunk``). The core-integrated semantic searcher
  (:doc:`search-semantic`) is registered under the name ``semantic_chunk``.
- If this property is not specified, all registered searchers are used. If none of the specified names match a registered searcher, only the ``default`` searcher is used. If you use the core-integrated semantic searcher (:doc:`search-semantic`), you normally do not need to set this property at all.
- Result fusion is performed only when two or more searchers are available. When only one searcher is available, no fusion is performed and normal search results are returned. With ``rank.fusion.mode=keyword`` (the default), only the ``default`` searcher runs.

.. warning::

   If you previously used the ``fess-webapp-semantic-search`` plugin from |Fess| 15.7 or earlier,
   you may have been told to set this property to
   ``-Drank.fusion.searchers=default,semantic``. That plugin registered its searcher under the
   name ``semantic``, which is a **different searcher** from the core-integrated searcher's name,
   ``semantic_chunk``, introduced in 15.8. If you carry that 15.7-era setting forward into 15.11
   as-is, the allowlist never includes ``semantic_chunk``, so the core-integrated semantic search
   (content chunking + vector search) **does not work at all** — |Fess| silently keeps returning
   ordinary keyword search results (a warning is logged at startup, but the per-request exclusion
   itself is only logged at DEBUG level). If your configuration specifies
   ``default,semantic``, either remove this setting or add ``semantic_chunk`` to it. See
   "Migrating from 15.7 or Earlier" in :doc:`search-semantic` for details.

.. _rank-fusion-engine:

Rank Fusion in the Search Engine
================================

With ``rank.fusion.mode=hybrid`` (recommended), OpenSearch, rather than |Fess|, performs the fusion.
The searchers' queries are combined into a single search request (a ``hybrid`` query), and an
OpenSearch search pipeline normalizes and combines the scores. Because the fusion happens in one
request, the total hit count and the facet counts also describe the fused result set.

This requires the OpenSearch neural-search plugin. It is included in the standard OpenSearch
distribution and in the ``ghcr.io/codelibs/fess-opensearch`` image, but not in the minimal
distribution.

The settings go in ``fess_config.properties`` (a change requires a restart of |Fess|)::

    rank.fusion.mode=hybrid
    rank.fusion.combination.technique=rrf
    rank.fusion.normalization.technique=min_max
    rank.fusion.combination.weights=
    rank.fusion.pagination_depth=1000

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Property
     - Default
     - Description
   * - ``rank.fusion.mode``
     - ``keyword``
     - ``hybrid`` (or ``fusion``) has the search engine perform the fusion (see :ref:`rank-fusion-mode`).
   * - ``rank.fusion.combination.technique``
     - ``rrf``
     - How the scores are combined: ``rrf``, ``arithmetic_mean``, ``geometric_mean`` or ``harmonic_mean``. For ``rrf``, ``rank.fusion.rank_constant`` is used as the constant ``k``, giving the same formula as when |Fess| performs the fusion.
   * - ``rank.fusion.normalization.technique``
     - ``min_max``
     - How the scores are normalized before they are combined: ``min_max``, ``l2`` or ``z_score``. Not used by ``rrf``.
   * - ``rank.fusion.combination.weights``
     - (empty)
     - Weight per searcher, as comma-separated ``name:weight`` pairs (for example ``default:0.7,semantic_chunk:0.3``). Each weight must be between ``0.0`` and ``1.0``, the weights must sum to ``1.0``, and every searcher taking part in the fusion must be named. Empty weights the searchers equally. A value that does not meet these rules is reported with an ERROR log, and that search is fused by |Fess|.
   * - ``rank.fusion.pagination_depth``
     - ``1000``
     - How many results each searcher contributes to the fusion per shard. It bounds how deep a client can page and the set of documents that are fused: a search fused in the search engine pages through at most this many results. The value sent to the search engine never exceeds ``indexer.max.result.window.size``. In ``fusion`` mode it is also capped at 1023.

.. note::

   ``z_score`` normalization can only be combined with ``arithmetic_mean``. This is a restriction of
   the neural-search plugin. If it is combined with ``geometric_mean`` or ``harmonic_mean``, |Fess|
   refuses the combination, writes an ERROR log naming both settings, and fuses that search itself.

In the following cases the search engine does not perform the fusion, and |Fess| fuses the results
instead.

- A search that includes advanced search parameters (``as.*``)
- A search that specifies a sort order, a geolocation search or a similar-document search. These
  skip semantic search altogether, so the results are keyword-only (see :doc:`search-semantic`).
- A ``rank.fusion.combination.weights`` value that does not meet the rules above
- ``z_score`` normalization combined with ``geometric_mean`` or ``harmonic_mean`` (an ERROR log
  names both settings)
- The search engine cannot run fused requests at all: it does not know the ``hybrid`` query or the
  search pipeline processor, for example because the neural-search plugin is missing or too old. A
  WARN log is written for each such search, and the next search asks the search engine again, so
  engine-side fusion resumes on its own once the plugin is installed or upgraded, without
  restarting |Fess|.

Any other failure of a fused request (an invalid query, a closed index, a shard failure, and so on)
is reported for that search only, as it would be without engine-side fusion, and the next search is
fused by the search engine again.

Keep the following in mind when the search engine performs the fusion.

- ``rank.fusion.timeout`` applies to the time the searchers other than the main one take to build
  their queries. The semantic searcher embeds the query while building it, so a slow or
  unresponsive embedding provider holds the search only up to ``rank.fusion.timeout``. A searcher
  that has not built its query by then, or that failed to build it, is left out of that search,
  and the results are flagged as partial (and also as timed out when the searcher ran out of
  time).
- ``rank.fusion.window_size`` is used only when |Fess| performs the fusion. When the search engine
  performs the fusion, the ``rank.fusion.threads`` thread pool is used to build the queries of the
  searchers other than the main one.
- A fused search pages through at most ``rank.fusion.pagination_depth`` results (at most 1023 in ``fusion`` mode), because the
  search engine fuses only the top ``rank.fusion.pagination_depth`` results of each searcher per
  shard. The page count, the next-page link and the page numbers stop there, and a page whose
  start position (``start``) is at or beyond that limit is refused with the same
  error as a page beyond ``index.max_result_window`` in any other search (in the v2 search API,
  HTTP 400 with ``invalid_request``). A page that starts after the last fused result but within
  that limit (for example, from an outdated link) is returned empty. Searches that are not fused
  in the search engine page up to ``index.max_result_window`` as before.
- In ``hybrid`` mode, the total hit count is exact while it is below ``rank.fusion.pagination_depth``. At or above it,
  the search engine can count fewer hits than actually match, so the count is reported as a lower
  bound (in the search API, ``record_count_relation`` is ``GREATER_THAN_OR_EQUAL_TO``).
- Raising ``rank.fusion.pagination_depth`` lets users page deeper, but every fused search collects
  that many results per searcher and shard, so it makes every search slower, not only deep pages.
  In ``fusion`` mode the limit stays at 1023, so a value above that has no effect.
- The ``k`` of the semantic searcher's knn query (the number of neighbors per shard) is
  ``content_chunker.search.knn.k``. A vector search
  returns neighbors even when their similarity is low, so without
  ``content_chunker.search.min_score`` the total hit count includes those vector hits, and on a
  small index it can cover most of the documents the user can see. Set
  ``content_chunker.search.min_score`` to narrow it (see :doc:`search-semantic`).
- The ``searcher`` field is added to the results as usual, but ``rf_score`` is not.

.. _rank-fusion-mode-fusion:

fusion Mode (Experimental)
--------------------------

.. note::

   This mode is experimental. It may change incompatibly or be removed in a future release (see :doc:`experimental-features`). If you notice any issue, please let us know on the forum or elsewhere.

With ``rank.fusion.mode=fusion``, the searchers' queries are combined as in ``hybrid``, but the request
carries the ``fusion`` block of the ``hybrid`` query instead of a search pipeline, so the ranking differs
from ``hybrid``. It needs OpenSearch 3.10 or later with hybrid fusion turned on. The combination,
normalization and weight settings above apply, and so do the cases in which |Fess| fuses the results
itself. The differences from ``hybrid`` are as follows.

- The block's ``window_size`` is ``rank.fusion.pagination_depth``, capped at 1023 (and not above
  ``indexer.max.result.window.size``), so a search pages through at most 1023 results.
- The search counts every match, so the total hit count is not reported as a lower bound merely because
  it reaches that depth.
- While search results are collapsed (``result.collapsed``), searches are sent as in ``hybrid``,
  because a ``fusion`` block ranks its window before the results are collapsed.
- When the cluster refuses the request (for example, OpenSearch is older than 3.10, not every node is
  new enough, or fusion is turned off), |Fess| writes a WARN log and fuses that search itself. The next
  search asks the search engine again.
  The search engine adds a clause to the request for every ranked result. When a request exceeds
  its clause limit because of this, |Fess| also fuses that search itself, with a WARN log. Lowering
  ``rank.fusion.pagination_depth`` leaves room for the clauses of the query.

Integration with Hybrid Search
===============================

Rank Fusion is particularly effective for hybrid search, which combines keyword
search and semantic search. To use semantic search, configure the content chunking feature and
then set ``rank.fusion.mode=hybrid``.

.. warning::

   The ``content_chunker.*`` settings, such as ``content_chunker.enabled``, are **system properties**,
   not ``fess_config.properties`` settings. Write them in ``conf/system.properties``, or specify them
   as JVM options such as ``-Dfess.system.content_chunker.enabled=true``. Writing them in
   ``fess_config.properties`` has no effect. ``rank.fusion.mode``, on the other hand, is a
   ``fess_config.properties`` setting that is read at startup, so restart |Fess| after changing it.

See :doc:`search-semantic` for details.

Verifying Fusion Results
========================

You can check whether Rank Fusion is actually working by looking at the following two fields added
to the search results.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Field
     - Description
   * - ``searcher``
     - An array of the names of the searchers that retrieved the document (for example, ``["default", "semantic_chunk"]``). If both are present, the document was hit by both keyword search and semantic search.
   * - ``rf_score``
     - The fused score calculated by RRF. The field name can be changed with ``rank.fusion.score_field``.

Both values are added dynamically at search time and are not stored in the index.
They are also not included in the ``/api/v2/search`` response by default, so to see them, add the
following to ``fess_config.properties`` and restart |Fess|::

    query.additional.api.response.fields=rf_score,searcher

.. note::

   ``query.additional.api.response.fields`` adds entries to the allowlist of fields that may be
   included in the v2 search API response. Do not add access control fields such as ``role`` or
   ``virtual_host``, because doing so exposes access control information in search API responses.

Impact on Hit Counts
====================

When |Fess| performs Rank Fusion, the total hit count that is returned is not the count from the main
searcher (the ``default`` searcher registered first) as-is; it is adjusted as follows::

    total hits = total hits of the main searcher + adjustment

The adjustment is the number of documents among the top ``window_size ÷ 2`` fused results that
were not among the top ``window_size`` results of the main searcher. In other words, the count
increases by the number of documents that are not in the main searcher's top ``window_size``
results and reached the top of the fused results through semantic search.
As a result, the same query can report a different hit count depending on whether hybrid search is
enabled.

Note that this adjustment is not applied when the total hit count of the main searcher is returned
as an approximate (lower-bound) value.
The facet counts (labels and so on) are also taken from the main searcher's results as they are.

When the search engine performs the fusion (see :ref:`rank-fusion-engine`), the total hit count
and the facet counts cover the union of the hits of both keyword search and semantic search. Each
searcher contributes at most ``rank.fusion.pagination_depth`` results per shard, and the semantic
searcher is further limited to ``content_chunker.search.knn.k``. As a result, the same query
reports different counts and facet counts depending on ``rank.fusion.mode``, and on a
small index they tend to be larger when the search engine performs the fusion, because semantic
search contributes its hits.

.. _rank-fusion-collapse:

Result Collapsing and Rank Fusion
=================================

"Collapse Duplicate Results" (``result.collapsed``, ``minhash`` or ``host``; see :doc:`../admin/general-guide`) is applied to the query of the main searcher only. The semantic searcher does not collapse its results. This has the following effects when hybrid search is used.

When |Fess| performs the fusion (``rank.fusion.mode=legacy``, or a search that the search engine cannot fuse):

- A document that only semantic search found is added to the fused results even when its host or its group of similar documents is already among the hits, so one answer can hold several hits of the same host.
- ``record_count``, the number of pages and the hit count of the search log are the count of the main searcher plus the adjustment described in `Impact on Hit Counts`_. With ``host`` they are therefore not the number of hosts.
- A hit that only semantic search found carries no ``collapsed_docs_count`` or ``collapsed_docs_group``.

When the search engine performs the fusion (see :ref:`rank-fusion-engine`), the collapse is applied in the search engine and the hits and ``record_count`` follow the groups. Keep the following in mind.

- ``collapsed_docs_count`` of a hit counts the documents of its group that semantic search found as well. The listing of ``collapse_group`` is a keyword search (it does not run the semantic searcher), so it can hold fewer documents than the hit announced, and none for a hit that only semantic search found.
- A page that starts after the last group (for example, from an outdated link) is the exception to the empty page described above: it is not returned empty. |Fess| fuses that search itself, so the page is not collapsed.

When a collapsed answer must hold one hit per group, leave semantic search off for that use with ``rank.fusion.mode=keyword`` (a search that specifies a sort order is already keyword-only), or choose the search engine fusion and keep to the pages of the answer.

``minhash`` and chunked documents
---------------------------------

The content chunk job (see :doc:`search-semantic`) stores the text of a document in ``content`` as several chunks, and each chunk gets its own similar-content signature in ``content_minhash_bits``. A document whose chunks differ therefore has more than one value there, and a collapse by ``minhash`` cannot group by a field with more than one value. When a search with ``minhash`` matches such a document, the search engine refuses the collapse, with or without hybrid search. |Fess| then sends the same search again without collapsing:

- The results of that search are returned without any collapsing, and no hit carries ``collapsed_docs_count`` or ``collapsed_docs_group``.
- Each such search takes two requests to the search engine. A warning (WARN) is logged only the first time after |Fess| starts.
- When the search engine performs the fusion (see :ref:`rank-fusion-engine`): the collapse also covers the neighbours that semantic search finds, so most searches match such a document and are not collapsed.

A search that matches no such document is collapsed as usual, and ``host`` is not affected. A document that is split into a single chunk, or whose chunks are the same text, is not such a document. Choose ``host`` or ``none`` when the index holds chunked documents, because ``minhash`` does not collapse the searches that reach them.

Usage Examples
==============

Basic Hybrid Search
-------------------

1. Calculate the BM25 score with keyword search
2. Calculate vector similarity with semantic search
3. Fuse both results with RRF
4. Generate the final ranking

Search Flow::

    User Query
        ↓
    ┌──────────────────┬──────────────────┐
    │  Keyword Search  │ Semantic Search  │
    │    (BM25)        │  (Vector)        │
    └────────┬─────────┴────────┬─────────┘
             ↓                  ↓
         Rank List 1        Rank List 2
             └────────┬─────────┘
                      ↓
              Rank Fusion (RRF)
                      ↓
              Final Ranking

Performance Considerations
==========================

Memory usage and processing time below are about the fusion that |Fess| performs
(``rank.fusion.mode=legacy``, or a search that the search engine cannot fuse). When the search
engine performs the fusion, |Fess| sends a single search request and ``rank.fusion.window_size``
is not used (see :ref:`rank-fusion-engine`).

Memory Usage
------------

- Memory usage increases because multiple search results are retained.
- Use ``rank.fusion.window_size`` to limit the maximum number of results to fuse. The main searcher (the leading ``default`` searcher) retrieves up to ``window_size`` results, while each of the other searchers retrieves ``window_size ÷ number of searchers`` results (``number of searchers`` is the total including the main searcher, and the division is truncated).
- For example, with two searchers (``default`` and ``semantic_chunk``) and ``window_size=200``, the main searcher retrieves 200 results and the semantic searcher retrieves 100, so up to 300 documents are retained.

::

    # Window size for fusion
    rank.fusion.window_size=200

.. warning::

   ``rank.fusion.window_size`` cannot go below ``paging.search.page.max.size × 2``. When
   ``paging.search.page.max.size`` has its default value of ``100``, the lower bound is ``200``,
   which is exactly the default value of ``rank.fusion.window_size``. In other words, **in the
   default configuration you cannot set window_size to anything smaller than its default**. If you
   configure a smaller value, a WARN log is written at startup and the value is raised to ``200``.
   To lower it in practice, you must first lower ``paging.search.page.max.size``, but that also
   lowers the maximum number of results per page that clients can request.

Processing Time
---------------

- Response time increases because multiple searches are executed.
- Use ``rank.fusion.threads`` to set the number of threads for parallel execution.

::

    # Number of threads for parallel execution
    # (if 0 or less, availableProcessors × 3 / 2 + 1)
    rank.fusion.threads=-1

.. note::

   When |Fess| performs the fusion, searchers other than the main one are waited for up to
   ``rank.fusion.timeout`` milliseconds (default ``10000``). A searcher that has not answered by
   then is left out of that search, and the results are flagged as partial (timed out). The main
   searcher is always waited for. ``0`` or less waits without a limit. When the search engine
   performs the fusion, this setting applies to the time the searchers other than the main one take
   to build their queries (see :ref:`rank-fusion-engine`).

Behavior When a Searcher Fails
==============================

If a searcher fails with an exception, its results are treated as empty, a WARN log is written,
and fusion continues with the results of the remaining searchers. The search request itself does
not fail, but the results are flagged as partial (``partial`` is ``true`` in the search API
response).

Query syntax errors (``InvalidQueryException``) and paging limit violations
(``ResultOffsetExceededException``) are the exceptions to this rule: they are returned as errors
as-is. In addition, on deep pages where fusion is not performed (where ``start`` is greater than
or equal to ``rank.fusion.window_size`` plus the ``offset`` of the request), an exception raised by
the main searcher is returned as a search request error as-is.

The semantic searcher returns empty results when it cannot connect to the embedding provider or
when embedding processing fails (and, when |Fess| performs the fusion, also when the vector search
request fails). This does not cause an error either; the response contains keyword search results
only, and the results are flagged as partial. While the embedding provider is judged unavailable,
the semantic searcher writes a WARN log without a stack trace for each search. Searches
to which semantic search does not apply in the first place, such as when semantic search is
disabled or there is nothing to embed, are not flagged as partial.

Troubleshooting
===============

Search Results Differ from Expectations
----------------------------------------

**Symptom**: Results after Rank Fusion differ from expectations

**Checks**:

1. Check the ``searcher`` field (see "Verifying Fusion Results"). If every document has only
   ``["default"]``, the semantic searcher is not returning any results. Also check that
   ``rank.fusion.mode`` is not ``keyword`` (the default).
2. Check whether semantic search is being skipped. The semantic searcher returns no results, so
   only keyword search results are used, for queries that contain search syntax such as phrases,
   as well as for sorted searches, geo searches, and similar-document searches. See
   :doc:`search-semantic` for details on the skip conditions.
3. Verify the results of each search type individually
4. Adjust the ``rank.fusion.rank_constant`` value
5. Only the top ``rank.fusion.window_size ÷ 2`` results are ordered by the fused score. After
   them (from the 101st result by default), the results of the main searcher follow in its own
   order. In addition, on pages where ``start`` is greater than or equal to
   ``rank.fusion.window_size`` plus the ``offset`` of the request (from the 201st result by default
   when no ``offset`` is sent), fusion is not performed and only the main searcher is used. If you
   want fusion to cover more results, increase ``rank.fusion.window_size``. These boundaries do not
   exist when the search engine performs the fusion: every page is fused, up to
   ``rank.fusion.pagination_depth`` results (1023 in ``fusion`` mode; see :ref:`rank-fusion-engine`).

Slow Search
-----------

**Symptom**: Search becomes slow when Rank Fusion is enabled

**Solutions**:

1. Adjust ``rank.fusion.threads``::

       rank.fusion.threads=4

2. Reduce ``rank.fusion.window_size``. Because it cannot go below its lower bound
   (``paging.search.page.max.size × 2``), in the default configuration you have to set the
   following two properties together::

       paging.search.page.max.size=50
       rank.fusion.window_size=100

   Note that this also lowers the maximum number of results that can be requested per page. A
   restart is required after changing these settings.

3. When the search engine performs the fusion, reduce ``rank.fusion.pagination_depth``. This
   also lowers how deep users can page through fused results. A restart is required after
   changing it.
   In ``fusion`` mode, only a value below 1023 has an effect.

Out of Memory
-------------

**Symptom**: OutOfMemoryError occurs

**Solutions**:

1. When |Fess| performs the fusion, reduce ``rank.fusion.window_size`` using the same procedure as in "Slow Search"
2. Increase the JVM heap size

Reference
=========

- :doc:`search-semantic` - Semantic Search (Content Chunking) Settings
- :doc:`scripting-overview` - Scripting Overview
- :doc:`search-advanced` - Advanced Search Settings
- :doc:`llm-overview` - LLM Integration Guide (Semantic Search)
