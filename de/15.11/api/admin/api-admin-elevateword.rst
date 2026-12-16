==========================
ElevateWord API
==========================

Übersicht
=========

Die ElevateWord API dient zur Verwaltung von Elevate Words (Wörter, die den Vorschlagskandidaten hinzugefügt werden) in |Fess|.
Die Vorschlagswörter für Schlüsselwörter werden automatisch aus Suchanfragen und indexierten Inhalten erzeugt; Sie können ihnen Wörter hinzufügen.
Ein Elevate Word ändert den Rang der Suchergebnisse nicht; dazu siehe die :doc:`api-admin-keymatch` und die :doc:`api-admin-boostdoc`.

Basis-URL
=========

::

    /api/admin/elevateword

Endpunktliste
=============

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Methode
     - Pfad
     - Beschreibung
   * - GET
     - /settings
     - Liste der Elevate Words abrufen
   * - GET
     - /setting/{id}
     - Elevate Word abrufen
   * - POST
     - /setting
     - Elevate Word erstellen
   * - PUT
     - /setting
     - Elevate Word aktualisieren
   * - DELETE
     - /setting/{id}
     - Elevate Word löschen
   * - POST
     - /upload
     - CSV-Datei mit Elevate Words hochladen
   * - GET
     - /download
     - CSV-Datei mit Elevate Words herunterladen

Liste der Elevate Words abrufen
===============================

Anfrage
-------

::

    GET /api/admin/elevateword/settings

Parameter
~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - Parameter
     - Typ
     - Erforderlich
     - Beschreibung
   * - ``size``
     - Integer
     - Nein
     - Anzahl der Einträge pro Seite (Standard: 25; änderbar über ``paging.page.size`` in ``fess_config.properties``)
   * - ``page``
     - Integer
     - Nein
     - Seitennummer (beginnt bei 1, Standard: 1)
   * - ``id``
     - String
     - Nein
     - Filtert anhand der exakten Übereinstimmung mit der Elevate-Word-ID

Diese Parameter werden im JSON-Anfragekörper angegeben (z. B. ``{"size": 50, "page": 1}``). Werte im URL-Query-String (z. B. ``?size=50``) werden ignoriert; ohne Angabe im Anfragekörper werden daher immer die ersten 25 Einträge zurückgegeben.

Antwort
-------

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

Elevate Word abrufen
====================

Anfrage
-------

::

    GET /api/admin/elevateword/setting/{id}

Antwort
-------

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

Elevate Word erstellen
======================

Anfrage
-------

::

    POST /api/admin/elevateword/setting
    Content-Type: application/json

Anfrage-Body
~~~~~~~~~~~~

.. code-block:: json

    {
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest",
      "boost": 100.0,
      "label_type_ids": ["label1"]
    }

Feldbeschreibungen
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Feld
     - Erforderlich
     - Beschreibung
   * - ``suggest_word``
     - Ja
     - Das hervorzuhebende Schlüsselwort
   * - ``reading``
     - Nein
     - Lesehilfe (Kana)
   * - ``permissions``
     - Nein
     - Zugriffsberechtigungen (durch Zeilenumbrüche getrennte Zeichenkette, ein Eintrag pro Zeile. Formular-Standardwert: Standard-Anzeigeberechtigung der Suche)
   * - ``boost``
     - Ja
     - Boost-Wert (Formular-Standardwert: 100.0)
   * - ``label_type_ids``
     - Nein
     - Ziel-Label-IDs (Array von Zeichenketten)

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_elevate_id",
        "created": true
      }
    }

Elevate Word aktualisieren
==========================

Anfrage
-------

::

    PUT /api/admin/elevateword/setting
    Content-Type: application/json

Anfrage-Body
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

   Bei einer Aktualisierung sind zusätzlich zu den Feldern, die bei der Erstellung verwendet werden, folgende Felder erforderlich:

   - ``id`` - ID des zu aktualisierenden Elevate Words
   - ``version_no`` - Versionsnummer für optimistisches Sperren. Geben Sie den Wert an, der über ``GET /setting/{id}`` abgerufen wurde.

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_elevate_id",
        "created": false
      }
    }

Elevate Word löschen
====================

Anfrage
-------

::

    DELETE /api/admin/elevateword/setting/{id}

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_elevate_id",
        "created": false
      }
    }

CSV-Datei mit Elevate Words hochladen
=====================================

Registriert Elevate Words in einem Durchgang aus einer CSV-Datei. Die Datei wird als ``multipart/form-data`` gesendet. Der Import wird serverseitig asynchron ausgeführt.

Anfrage
-------

::

    POST /api/admin/elevateword/upload
    Content-Type: multipart/form-data

Parameter
~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``elevateWordFile``
     - Ja
     - Hochzuladende Elevate-Word-CSV-Datei

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

CSV-Datei mit Elevate Words herunterladen
=========================================

Lädt die registrierten Elevate Words als CSV-Datei (``elevate.csv``) herunter. Die Antwort ist ein Stream vom Typ ``application/octet-stream``.

Anfrage
-------

::

    GET /api/admin/elevateword/download

Verwendungsbeispiele
====================

Produktnamen hervorheben
------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "Product X",
           "boost": 100.0,
           "permissions": "{role}guest"
         }'

Hervorheben für ein bestimmtes Label
------------------------------------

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

CSV-Datei hochladen
-------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/upload" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -F "elevateWordFile=@elevate.csv"

CSV-Datei herunterladen
-----------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/elevateword/download" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o elevate.csv

Referenzinformationen
=====================

- :doc:`api-admin-overview` - Admin API Übersicht
- :doc:`api-admin-keymatch` - KeyMatch API
- :doc:`api-admin-boostdoc` - BoostDoc API
- :doc:`../../admin/elevateword-guide` - Elevate-Word-Verwaltungsanleitung
