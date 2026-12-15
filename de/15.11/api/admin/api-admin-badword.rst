==========================
BadWord API
==========================

Übersicht
=========

Die BadWord API dient zur Verwaltung von Ausschlusswörtern in |Fess| (Ausschluss unangemessener Suchvorschlagswörter).
Sie können Schlüsselwörter festlegen, die in der Suggest-Funktion nicht angezeigt werden sollen.

Basis-URL
=========

::

    /api/admin/badword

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
     - Liste der Ausschlusswörter abrufen
   * - GET
     - /setting/{id}
     - Ausschlusswort abrufen
   * - POST
     - /setting
     - Ausschlusswort erstellen
   * - PUT
     - /setting
     - Ausschlusswort aktualisieren
   * - DELETE
     - /setting/{id}
     - Ausschlusswort löschen
   * - POST
     - /upload
     - CSV-Datei mit Ausschlusswörtern hochladen
   * - GET
     - /download
     - CSV-Datei mit Ausschlusswörtern herunterladen

Liste der Ausschlusswörter abrufen
==================================

Anfrage
-------

::

    GET /api/admin/badword/settings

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
     - Auf das Ausschlusswort mit der angegebenen ID einschränken

Diese Parameter werden im JSON-Anfrage-Body angegeben (z. B. ``{"size": 50, "page": 1}``). Werte im URL-Query-String (z. B. ``?size=50``) werden ignoriert; ohne Angabe im Anfrage-Body werden daher immer die ersten 25 Einträge zurückgegeben.

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "settings": [
          {
            "id": "badword_id_1",
            "suggest_word": "inappropriate_word"
          }
        ],
        "total": 5
      }
    }

Ausschlusswort abrufen
======================

Anfrage
-------

::

    GET /api/admin/badword/setting/{id}

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "badword_id_1",
          "suggest_word": "inappropriate_word"
        }
      }
    }

Ausschlusswort erstellen
========================

Anfrage
-------

::

    POST /api/admin/badword/setting
    Content-Type: application/json

Anfrage-Body
~~~~~~~~~~~~

.. code-block:: json

    {
      "suggest_word": "spam_keyword"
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
     - Auszuschließendes Schlüsselwort (darf keine Leerraumzeichen enthalten; höchstens 120 Zeichen)

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_badword_id",
        "created": true
      }
    }

Ausschlusswort aktualisieren
============================

Anfrage
-------

::

    PUT /api/admin/badword/setting
    Content-Type: application/json

Anfrage-Body
~~~~~~~~~~~~

.. code-block:: json

    {
      "id": "existing_badword_id",
      "suggest_word": "updated_spam_keyword",
      "version_no": 1
    }

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_badword_id",
        "created": false
      }
    }

Ausschlusswort löschen
======================

Anfrage
-------

::

    DELETE /api/admin/badword/setting/{id}

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_badword_id",
        "created": false
      }
    }

CSV-Datei mit Ausschlusswörtern hochladen
=========================================

Registriert Ausschlusswörter in einem Durchgang aus einer CSV-Datei. Die Datei wird als ``multipart/form-data`` gesendet. Der Import wird serverseitig asynchron ausgeführt.

Anfrage
-------

::

    POST /api/admin/badword/upload
    Content-Type: multipart/form-data

Parameter
~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``badWordFile``
     - Ja
     - Hochzuladende CSV-Datei mit Ausschlusswörtern

CSV-Format
~~~~~~~~~~

- Die erste Zeile wird als Kopfzeile übersprungen (der Spaltenname ist beliebig; beim Herunterladen wird ``BadWord`` ausgegeben).
- Ab der zweiten Zeile wird pro Zeile ein Ausschlusswort als ``suggest_word`` angegeben.
- Ein Wort mit mehr als 120 Zeichen wird nicht registriert, sondern übersprungen, und eine Warnung wird in ``fess.log`` geschrieben (das Löschen mit ``--`` ist nicht betroffen).
- Zeilen, deren Wert nur aus Leerzeichen besteht, werden ignoriert.
- Stellen Sie einem Wort ``--`` voran, um es zu löschen (z. B. löscht ``--spam`` das Wort ``spam``).
- Die Angabe eines bereits registrierten Worts wird als Aktualisierung behandelt (der Bearbeiter und der Aktualisierungszeitpunkt werden zurückgesetzt).

.. note::

   Da der Import serverseitig asynchron ausgeführt wird, zeigt eine Antwort mit ``status: 0``
   an, dass die Anfrage angenommen wurde, nicht dass der Import abgeschlossen ist.

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

CSV-Datei mit Ausschlusswörtern herunterladen
=============================================

Lädt die registrierten Ausschlusswörter als CSV-Datei (``badword.csv``) herunter. Die Antwort ist ein Stream vom Typ ``application/octet-stream``.
Die CSV-Datei enthält in der ersten Zeile eine ``BadWord``-Kopfzeile, gefolgt von einem registrierten Ausschlusswort pro Zeile.

Anfrage
-------

::

    GET /api/admin/badword/download

Verwendungsbeispiele
====================

Liste der Ausschlusswörter abrufen
----------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/badword/settings" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 50, "page": 1}'

Spam-Schlüsselwörter ausschließen
---------------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/badword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "spam"
         }'

CSV-Datei hochladen
-------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/badword/upload" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -F "badWordFile=@badword.csv"

CSV-Datei herunterladen
-----------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/badword/download" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o badword.csv

Referenzinformationen
=====================

- :doc:`api-admin-overview` - Admin API Übersicht
- :doc:`api-admin-suggest` - Suggest API
- :doc:`api-admin-elevateword` - ElevateWord API
- :doc:`../../admin/badword-guide` - Ausschlusswort-Verwaltungsanleitung
