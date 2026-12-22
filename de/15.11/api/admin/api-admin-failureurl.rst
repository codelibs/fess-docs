==========================
FailureUrl API
==========================

Übersicht
=========

Die FailureUrl API dient zur Verwaltung von Fehler-URLs in |Fess|.
Sie können URLs, bei denen während des Crawlings ein Fehler aufgetreten ist, auflisten, einzeln abrufen und löschen.

Basis-URL
=========

::

    /api/admin/failureurl

Endpunktliste
=============

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Methode
     - Pfad
     - Beschreibung
   * - GET
     - /logs
     - Fehler-URLs auflisten
   * - GET
     - /log/{id}
     - Fehler-URL abrufen
   * - DELETE
     - /log/{id}
     - Fehler-URL löschen
   * - DELETE
     - /all
     - Alle Fehler-URLs löschen

Fehler-URLs auflisten
=====================

Anfrage
-------

::

    GET /api/admin/failureurl/logs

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
   * - ``url``
     - String
     - Nein
     - URL-Filter (Wildcards ``*`` ``?`` werden unterstützt)
   * - ``error_count_min``
     - Integer
     - Nein
     - Untergrenze für die Fehleranzahl (größer oder gleich dem angegebenen Wert)
   * - ``error_count_max``
     - Integer
     - Nein
     - Obergrenze für die Fehleranzahl (kleiner oder gleich dem angegebenen Wert)
   * - ``error_name``
     - String
     - Nein
     - Fehlername-Filter (Wildcard-Abgleich mit dem gespeicherten vollständig qualifizierten Klassennamen; ``*`` ``?`` werden unterstützt)

Diese Parameter werden im JSON-Anfragekörper angegeben (z. B. ``{"size": 50, "page": 1}``). Werte im URL-Query-String (z. B. ``?size=50``) werden ignoriert; ohne Angabe im Anfragekörper werden daher immer die ersten 25 Einträge zurückgegeben.

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "logs": [
          {
            "id": "failure_id_1",
            "url": "https://example.com/broken-page",
            "thread_name": "Crawler-1",
            "error_name": "java.net.ConnectException",
            "error_log": "Connection refused: connect",
            "error_count": "3",
            "last_access_time": "1738144800000",
            "config_id": "webConfig_id_1"
          },
          {
            "id": "failure_id_2",
            "url": "https://example.com/not-found",
            "thread_name": "Crawler-2",
            "error_name": "org.codelibs.fess.exception.ContentNotFoundException",
            "error_log": "Not found: https://example.com/not-found",
            "error_count": "1",
            "last_access_time": "1738143000000",
            "content_length": "512",
            "mime_type": "text/html",
            "http_status_code": "404",
            "config_id": "webConfig_id_1"
          }
        ],
        "total": 45
      }
    }

Antwortfelder
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``id``
     - Fehler-URL-ID
   * - ``url``
     - Die Fehler-URL
   * - ``thread_name``
     - Thread-Name
   * - ``error_name``
     - Fehlername (vollständig qualifizierter Klassenname der aufgetretenen Ausnahme; z. B. ``java.net.ConnectException``)
   * - ``error_log``
     - Fehlerprotokoll (Ausnahmemeldung oder Stacktrace)
   * - ``error_count``
     - Anzahl der aufgetretenen Fehler (numerischer Wert als Zeichenkette)
   * - ``last_access_time``
     - Letzte Zugriffszeit (Epoch-Millisekunden als Zeichenkette)
   * - ``content_length``
     - Größe des Dokuments in Bytes (ein numerischer Wert als Zeichenkette)
   * - ``mime_type``
     - MIME-Typ des Dokuments
   * - ``http_status_code``
     - HTTP-Status (ein numerischer Wert als Zeichenkette; nur ``http``-/``https``-URLs)
   * - ``config_id``
     - Crawl-Konfigurations-ID

.. note::

   Alle Antwortfelder werden als Zeichenketten (JSON string) zurückgegeben. ``error_count`` ist ein numerischer Wert, der als Zeichenkette dargestellt wird, und ``last_access_time`` sind Epoch-Millisekunden, die als Zeichenkette dargestellt werden.

.. note::

   ``content_length``, ``mime_type`` und ``http_status_code`` sind nur enthalten, wenn der Crawler sie kannte; andernfalls entfällt das Feld. Zu den erfassten Fehlern siehe :doc:`../../admin/failureurl-guide`.

Fehler-URL abrufen
==================

Anfrage
-------

::

    GET /api/admin/failureurl/log/{id}

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0,
        "log": {
          "id": "failure_id_1",
          "url": "https://example.com/broken-page",
          "thread_name": "Crawler-1",
          "error_name": "java.net.ConnectException",
          "error_log": "Connection refused: connect",
          "error_count": "3",
          "last_access_time": "1738144800000",
          "config_id": "webConfig_id_1"
        }
      }
    }

Fehler-URL löschen
==================

Anfrage
-------

::

    DELETE /api/admin/failureurl/log/{id}

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

Alle Fehler-URLs löschen
========================

Löscht alle Fehler-URLs. Es gibt keine Parameter.

Anfrage
-------

::

    DELETE /api/admin/failureurl/all

Antwort
-------

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

Fehlertypen
===========

``error_name`` speichert den vollständig qualifizierten Klassennamen der Ausnahme, die während des Crawlings aufgetreten ist, genau so wie er erfasst wurde. Es handelt sich nicht um eine feste Aufzählung; je nach ausgelöster Ausnahme kann ein beliebiger Klassenname erscheinen. Im Folgenden sind repräsentative Beispiele aufgeführt.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Fehlername (Beispiel)
     - Beschreibung
   * - ``java.net.ConnectException``
     - Verbindung verweigert (keine Verbindung zum Server möglich)
   * - ``java.net.UnknownHostException``
     - Hostname konnte nicht aufgelöst werden (DNS-Fehler)
   * - ``java.net.SocketTimeoutException``
     - Verbindungs- oder Lese-Timeout
   * - ``javax.net.ssl.SSLException``
     - SSL/TLS-Handshake- oder Zertifikatsfehler
   * - ``java.io.IOException``
     - Ein-/Ausgabefehler
   * - ``org.codelibs.fess.exception.ContentNotFoundException``
     - URL, die einen HTTP-Statuscode zurückgegeben hat, der in ``crawler.failure.url.status.codes`` konfiguriert ist (Standard: 404, 403, 410, 401, 5xx; ``5xx`` steht für 500–599)
   * - ``org.codelibs.fess.crawler.exception.MaxLengthExceededException``
     - Inhalt hat die maximale Länge überschritten. Wird hauptsächlich bei einer Sitemap aufgezeichnet sowie bei einer Datei oder Seite über der maximalen Größe mit ``crawler.ignore.max.content.length.exception=false``. Mit ``crawler.ignore.content.exception=false`` wird er auch aufgezeichnet, wenn ein eigenes Limit eines Extraktors überschritten wird (z. B. Größe oder Anzahl der Einträge eines Archivs oder Größe einer EML-Nachricht). Standardmäßig wird eine Datei oder Seite über der maximalen Größe stattdessen ohne Inhalt indiziert

Verwendungsbeispiele
====================

Fehler-URLs auflisten
---------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 100, "page": 1}'

Nach Fehleranzahl filtern
-------------------------

.. code-block:: bash

    # Nur URLs mit 3 oder mehr Fehlern abrufen
    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"error_count_min": 3}'

Nach Fehlername filtern
-----------------------

.. code-block:: bash

    # error_name speichert den vollständig qualifizierten Klassennamen, daher mit Wildcard angeben
    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"error_name": "*ConnectException"}'

Fehler-URL abrufen
------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/failureurl/log/failure_id_1" \
         -H "Authorization: Bearer YOUR_TOKEN"

Fehler-URL löschen
------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/failureurl/log/failure_id_1" \
         -H "Authorization: Bearer YOUR_TOKEN"

Alle Fehler-URLs löschen
------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/failureurl/all" \
         -H "Authorization: Bearer YOUR_TOKEN"

Nach Fehlertyp aggregieren
--------------------------

.. code-block:: bash

    # Anzahl nach Fehlertyp zählen
    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 1000}' | \
         jq '[.response.logs[].error_name] | group_by(.) | map({error: .[0], count: length})'

Referenzinformationen
=====================

- :doc:`api-admin-overview` - Admin API Übersicht
- :doc:`api-admin-crawlinginfo` - Crawling-Informationen-API
- :doc:`api-admin-joblog` - Jobprotokoll-API
- :doc:`../../admin/failureurl-guide` - Verwaltungsanleitung für Fehler-URLs
