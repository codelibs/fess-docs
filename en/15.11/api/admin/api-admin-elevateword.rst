==========================
ElevateWord API
==========================

Overview
========

ElevateWord API is an API for managing |Fess| elevate words (words added to the suggest candidates).
The keyword suggest words are generated from search queries and indexed contents automatically, and you can add words to them.
An elevate word does not change the ranking of search results; for that, see the Key Match and Document Boost APIs.

Base URL
========

::

    /api/admin/elevateword

Endpoint List
=============

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Method
     - Path
     - Description
   * - GET
     - /settings
     - List elevate words
   * - GET
     - /setting/{id}
     - Get elevate word
   * - POST
     - /setting
     - Create elevate word
   * - PUT
     - /setting
     - Update elevate word
   * - DELETE
     - /setting/{id}
     - Delete elevate word
   * - POST
     - /upload
     - Upload elevate word CSV
   * - GET
     - /download
     - Download elevate word CSV

List Elevate Words
==================

Request
-------

::

    GET /api/admin/elevateword/settings

Parameters
~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - Parameter
     - Type
     - Required
     - Description
   * - ``size``
     - Integer
     - No
     - Number of items per page (default: 25; can be changed with ``paging.page.size`` in ``fess_config.properties``)
   * - ``page``
     - Integer
     - No
     - Page number (starts from 1, default: 1)
   * - ``id``
     - String
     - No
     - Exact-match filter by elevate word ID

These parameters are given in the JSON request body (for example, ``{"size": 50, "page": 1}``). Values given in the URL query string (for example, ``?size=50``) are ignored, so the first 25 items are always returned unless you specify them in the body.

Response
--------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "settings": [
          {
            "id": "elevate_id_1",
            "suggest_word": "fess",
            "reading": "",
            "permissions": "{role}guest",
            "boost": 100.0,
            "label_type_ids": []
          }
        ],
        "total": 5
      }
    }

Get Elevate Word
================

Request
-------

::

    GET /api/admin/elevateword/setting/{id}

Response
--------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "elevate_id_1",
          "suggest_word": "fess",
          "reading": "",
          "permissions": "{role}guest",
          "boost": 100.0,
          "label_type_ids": []
        }
      }
    }

Create Elevate Word
===================

Request
-------

::

    POST /api/admin/elevateword/setting
    Content-Type: application/json

Request Body
~~~~~~~~~~~~

.. code-block:: json

    {
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest",
      "boost": 100.0,
      "label_type_ids": ["label1"]
    }

Field Description
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Field
     - Required
     - Description
   * - ``suggest_word``
     - Yes
     - Keyword to elevate
   * - ``reading``
     - No
     - Phonetic reading
   * - ``permissions``
     - No
     - Access permissions (one entry per line, newline-separated string. Form default value: default display permissions for search)
   * - ``boost``
     - Yes
     - Boost value (form default value: 100.0)
   * - ``label_type_ids``
     - No
     - Target label IDs (array of strings)

Response
--------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_elevate_id",
        "created": true
      }
    }

Update Elevate Word
===================

Request
-------

::

    PUT /api/admin/elevateword/setting
    Content-Type: application/json

Request Body
~~~~~~~~~~~~

.. code-block:: json

    {
      "id": "existing_elevate_id",
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest\n{role}user",
      "boost": 100.0,
      "label_type_ids": ["label1"],
      "version_no": 1
    }

.. note::

   When updating, the following fields are required in addition to the fields used for creation:

   - ``id`` - ID of the elevate word to update
   - ``version_no`` - Version number for optimistic locking. Specify the value obtained from ``GET /setting/{id}``.

Response
--------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_elevate_id",
        "created": false
      }
    }

Delete Elevate Word
===================

Request
-------

::

    DELETE /api/admin/elevateword/setting/{id}

Response
--------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_elevate_id",
        "created": false
      }
    }

Upload Elevate Word CSV
=======================

Bulk-registers elevate words from a CSV file. The file is sent as ``multipart/form-data``. The import is executed asynchronously on the server side.

Request
-------

::

    POST /api/admin/elevateword/upload
    Content-Type: multipart/form-data

Parameters
~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``elevateWordFile``
     - Yes
     - Elevate word CSV file to upload

Response
--------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

Download Elevate Word CSV
=========================

Downloads the registered elevate words as a CSV file (``elevate.csv``). The response is an ``application/octet-stream`` stream.

Request
-------

::

    GET /api/admin/elevateword/download

Usage Examples
==============

Elevate Product Name
--------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "Product X",
           "boost": 100.0,
           "permissions": "{role}guest"
         }'

Elevate to Specific Label
-------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "API reference",
           "boost": 100.0,
           "label_type_ids": ["technical_docs"],
           "permissions": "{role}guest"
         }'

Upload CSV File
---------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/upload" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -F "elevateWordFile=@elevate.csv"

Download CSV File
-----------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/elevateword/download" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o elevate.csv

Reference
=========

- :doc:`api-admin-overview` - Admin API Overview
- :doc:`api-admin-keymatch` - Key Match API
- :doc:`api-admin-boostdoc` - Document Boost API
- :doc:`../../admin/elevateword-guide` - Elevate Word Management Guide

