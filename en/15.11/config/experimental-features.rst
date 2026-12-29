.. _experimental-features:

=======================
Experimental Features
=======================

An experimental feature may change incompatibly or be removed in a future release. Migration of the data in the indices or fields that it created is not guaranteed. Changes, removals and promotions to a regular feature are announced in the release notes and in ``UPGRADING.md``. If you notice any issue, please let us know on the forum or elsewhere.

How They Are Handled
======================

- Every experimental feature is disabled by default. Nothing changes unless you enable it.
- When a feature becomes a regular one, the experimental label is removed and the release notes say so.
- A removal is described in the release notes and in ``UPGRADING.md``. There may be no deprecation period before it.

Experimental Features in This Version
=======================================

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - Feature
     - Added in
     - Enabled by
     - Documentation
   * - Passkey (WebAuthn) login
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - OpenSearch session store
     - 15.10
     - Environment variable ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - Similar documents API
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - AI summary
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary`, :doc:`../api/api-summary`
   * - Bot challenge
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - User tags
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide`, :doc:`../api/api-tag`
   * - Semantic search
     - 15.8
     - ``rank.fusion.mode`` other than ``keyword``
     - :doc:`search-semantic`
   * - Rank fusion ``fusion`` mode
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - Content chunking
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - AI search mode (RAG)
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`, :doc:`../api/api-chat`

A plugin that uses semantic search, such as ``fess-webapp-multimodal``, uses an experimental feature.

Some data store connectors are experimental too: see the "Experimental" column of the table in :doc:`datastore/ds-support-matrix`. ``auth_type=oauth_client_credentials`` of :doc:`datastore/ds-salesforce` and the permission sync of :doc:`datastore/ds-atlassian` are experimental as well. They log no warning at startup.

Rank fusion in the search engine, which was experimental up to 15.10 (``rank.fusion.engine.enabled``), is no longer experimental: it is ``rank.fusion.mode=hybrid`` (see :ref:`rank-fusion-mode`).

Log at Startup
================

When an experimental feature is enabled, |Fess| writes one warning for each such feature to ``fess.log`` at startup::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

Contact
=========

- Forum: https://discuss.codelibs.org/c/FessEN/
- GitHub Issues: https://github.com/codelibs/fess/issues
