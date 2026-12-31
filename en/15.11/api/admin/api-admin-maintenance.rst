==========================
Admin Maintenance API
==========================

Overview
========

The Maintenance API runs the operations of the :doc:`../../admin/maintenance-guide` screen with an access token. It starts a reindex, reloads the document index, deletes the crawler indices, rebuilds the configuration indices, downloads diagnostic information, and returns the running state of these operations.

Authentication
==============

Access to this API requires authentication using an access token. Specify the access token in the request header.

::

    Authorization: Bearer <access_token>

The access token must be granted the Admin API permission (``Radmin-api`` by default). For details on how to obtain an access token and about permissions, see :doc:`api-admin-overview`.

Base URL
========

::

    /api/admin/maintenance

Endpoint List
=============

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - Method
     - Path
     - Description
   * - GET
     - /
     - Get Operation Status
   * - PUT
     - /reindex
     - Start Reindexing
   * - PUT
     - /reload
     - Reload the Document Index
   * - DELETE
     - /crawler
     - Delete the Crawler Indices
   * - PUT
     - /rebuild
     - Rebuild Configuration Indices
   * - GET
     - /diagnostic
     - Download Diagnostic Information

Reindexing, reloading, deleting and rebuilding run asynchronously. A response with ``status`` ``0`` means that the operation was accepted, not that it has finished or succeeded. A request is rejected while the same operation is running.

.. note::

   These operations are also not started while a job is running on any instance. HTTP status ``400`` is returned, and ``message`` names the running jobs. Jobs that run every minute, such as ``Thumbnail Generator``, count while they run, so retry a refused request after a few seconds. A job that was running on an instance that has stopped or restarted counts for up to ``coordinator.heartbeat.ttl`` (180000 milliseconds, or 3 minutes, by default).

Get Operation Status
====================

Request
-------

::

    GET /api/admin/maintenance

Response
--------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "operations": [
          {"name": "reindex", "running": false},
          {"name": "reload_doc_index", "running": true, "hostname": "fess-node1", "created_time": 1796431977058},
          {"name": "clear_crawler_index", "running": false},
          {"name": "reindex_config", "running": false}
        ]
      }
    }

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Field
     - Description
   * - ``operations[].name``
     - Operation name: ``reindex`` (``/reindex``), ``reload_doc_index`` (``/reload``), ``clear_crawler_index`` (``/crawler``) or ``reindex_config`` (``/rebuild``)
   * - ``operations[].running``
     - ``true`` while the operation is running
   * - ``operations[].hostname``
     - Host name running the operation (only while running)
   * - ``operations[].created_time``
     - Time the operation started, in epoch milliseconds (only while running)

.. note::

   Note the following when you read ``running``.

   - ``false`` does not mean success. It is also ``false`` after a failed operation. Failures are written to the server log.
   - The running state of a reindex is renewed until the copy ends, also when ``replace_aliases`` is ``false``. If the instance running it stops, the state expires within ``coordinator.heartbeat.ttl`` (180000 milliseconds, or 3 minutes, by default). However, if the state of the copy task cannot be read (for example, when the search engine user lacks the ``cluster:monitor/task/get`` permission), the running state is cleared and shows ``false`` while documents are still being copied.
   - The running state of a configuration index rebuild (``reindex_config``) is renewed until the rebuild ends. If the instance running it stops, the state expires within ``coordinator.heartbeat.ttl``. If a rebuild hangs, the state stays until you restart that instance; before you rebuild again, check for a leftover backup index as described in :doc:`../../admin/maintenance-guide`.
   - For ``reload_doc_index`` and ``clear_crawler_index``, the running state expires after ``coordinator.operation.ttl`` (7200000 milliseconds, or 2 hours, by default) and is not extended. An operation that takes longer shows ``false`` while still running, and the same operation is accepted again.
   - It is also ``false`` when the state cannot be read from the search engine.

Start Reindexing
================

Copies the documents of the current document index into a new index. All properties are optional, and the request can be sent without a body.

Request
-------

::

    PUT /api/admin/maintenance/reindex

.. code-block:: json

    {
      "replace_aliases": true,
      "reset_dictionaries": false,
      "number_of_shards_for_doc": "5",
      "auto_expand_replicas_for_doc": "0-1"
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 20 35

   * - Field
     - Type
     - Default
     - Description
   * - ``replace_aliases``
     - boolean
     - ``true``
     - Move the ``fess.search`` and ``fess.update`` aliases to the new index after the copy has finished
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - Reset the dictionary settings. It has no effect with a search engine without the CodeLibs plugins
   * - ``number_of_shards_for_doc``
     - string
     - Value of ``index.number_of_shards``
     - Number of shards of the new index (up to 10 characters). The default is used if empty
   * - ``auto_expand_replicas_for_doc``
     - string
     - Value of ``index.auto_expand_replicas``
     - ``index.auto_expand_replicas`` of the new index (up to 10 characters). The default is used if empty

HTTP status ``400`` is returned when the new index cannot be created, for example because the number of shards is invalid.

Response
--------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Reload the Document Index
=========================

Writes the stored dictionaries to the files of the search engine, then closes and reopens the index that the ``fess.update`` alias points to. The index cannot be searched while it is closed. The request has no body.

Request
-------

::

    PUT /api/admin/maintenance/reload

.. note::

   This is not available with a search engine without the CodeLibs plugins (``search_engine.type`` set to ``vanilla``, ``aws`` or ``cloud``); HTTP status ``404`` is returned.

Delete the Crawler Indices
==========================

Deletes the crawler indices (``fess_crawler.queue``, ``fess_crawler.data`` and ``fess_crawler.filter``). The request has no body.

Request
-------

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   Do not run this while a crawler is running.

Rebuild Configuration Indices
=============================

Recreates the configuration indices with the latest mappings. The stored data is carried over.

While the configuration or user indices (``rebuild_config_index`` or ``rebuild_user_index``) are being rebuilt, Admin API requests that change something (``POST``, ``PUT``, ``DELETE``) are rejected with HTTP ``503``, except the operations on this page and ``PUT /api/admin/scheduler/{id}/stop``. Changes on the admin screens and password, passkey, favorite and tag changes through the v2 API are rejected too. Jobs are not started during this time. A rebuild of only the log indices does not reject changes.

Request
-------

::

    PUT /api/admin/maintenance/rebuild

.. code-block:: json

    {
      "rebuild_config_index": true,
      "rebuild_user_index": false,
      "rebuild_log_index": false,
      "load_bulk_data": false
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 40

   * - Field
     - Type
     - Default
     - Description
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - Rebuild the configuration indices (``fess_config``)
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - Rebuild the user indices (``fess_user``)
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - Rebuild the log indices (``fess_log``)
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - Load the default data during the rebuild. Existing data is not overwritten

Set at least one of ``rebuild_config_index``, ``rebuild_user_index`` and ``rebuild_log_index`` to ``true``. Unlike the admin console, no target is selected by default.

.. warning::

   Back up your configuration before you run this.

   ``rebuild_config_index`` also deletes and recreates the index that holds the access tokens (``fess_config.access_token``). While that happens, API authentication may fail. In a test with little data, requests sent about once a second did not fail. The index that holds the running state (``fess_config.coordinator``) is not recreated.

Download Diagnostic Information
===============================

Returns the same diagnostic zip file as the log download on the maintenance screen. For the files it contains, see :doc:`../../admin/maintenance-guide`.

Request
-------

::

    GET /api/admin/maintenance/diagnostic

Response
--------

The response is an ``application/octet-stream`` file named ``log<yyyyMMddHHmm>.zip``. It does not contain Admin API access tokens, and secret values in the configuration files are replaced with ``XXXXXXXX``.

.. warning::

   The log files are not masked. In ``fess_basic_config.bulk``, the following are replaced with ``XXXXXXXX``: the values of request headers, the passwords of web and file authentication, the values of the ``name=value`` lines of parameters and data store scripts (a line of another form as a whole), the scripts of scheduled jobs, a script used as a path mapping replacement (after the engine name), and the query parameter values in the URLs and paths of crawl settings, path mappings and labels. The user information (``user:password@``) in those URLs and paths is removed. Access tokens are left out of the file. Everything else is written as stored. Check the contents before you send the zip file to others.

Error Responses
===============

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - HTTP status
     - ``status``
     - Cause
   * - 400
     - 1
     - The same operation is already running
   * - 400
     - 1
     - A job is running
   * - 400
     - 1
     - The destination index of the reindex cannot be created
   * - 400
     - 1
     - No rebuild target is specified
   * - 400
     - 1
     - A property value is invalid, such as a string longer than 10 characters
   * - 401
     - 3
     - The access token is missing or invalid, or lacks the permission
   * - 404
     - 9
     - Reload with a search engine without the CodeLibs plugins

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "The operation is already running on fess-node1."
      }
    }

A string other than ``true`` or ``false`` in a boolean property is not rejected; it is treated as ``false``.

For details of the ``status`` values and HTTP status codes, see :doc:`api-admin-overview`.

Usage Examples
==============

Get Operation Status
--------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

Start Reindexing
----------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

Reload the Document Index
-------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

Delete the Crawler Indices
--------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

Rebuild Configuration Indices
-----------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

Download Diagnostic Information
-------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

References
==========

- :doc:`api-admin-overview` - Admin API overview
- :doc:`api-admin-backup` - Backup API
- :doc:`../../admin/maintenance-guide` - Maintenance administration guide
