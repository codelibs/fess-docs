==========================
Maintenance API
==========================

Übersicht
=========

Mit der Maintenance API lassen sich die Operationen der Seite :doc:`../../admin/maintenance-guide` mit einem Zugriffstoken ausführen: Neuindizierung starten, Dokumentindex neu laden, Crawler-Indizes löschen, Konfigurationsindizes neu erstellen, Diagnoseinformationen herunterladen und den Ausführungsstatus dieser Operationen abrufen.

Authentifizierung
=================

Für den Zugriff auf diese API ist eine Authentifizierung mittels Zugriffstoken erforderlich. Geben Sie das Zugriffstoken im Anfrage-Header an.

::

    Authorization: Bearer <Zugriffstoken>

Das Zugriffstoken muss die Berechtigung für die Admin API (standardmäßig ``Radmin-api``) besitzen. Informationen zur Beschaffung von Zugriffstokens und zu den Berechtigungen finden Sie unter :doc:`api-admin-overview`.

Basis-URL
=========

::

    /api/admin/maintenance

Endpunktliste
=============

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - Methode
     - Pfad
     - Beschreibung
   * - GET
     - /
     - Ausführungsstatus abrufen
   * - PUT
     - /reindex
     - Neuindizierung starten
   * - PUT
     - /reload
     - Dokumentindex neu laden
   * - DELETE
     - /crawler
     - Crawler-Indizes löschen
   * - PUT
     - /rebuild
     - Konfigurationsindizes neu erstellen
   * - GET
     - /diagnostic
     - Diagnoseinformationen herunterladen

Neuindizierung, Neuladen, Löschen und Neuerstellen werden asynchron ausgeführt. Eine Antwort mit ``status`` ``0`` bedeutet, dass die Operation angenommen wurde, nicht dass sie abgeschlossen oder erfolgreich ist. Solange dieselbe Operation läuft, wird die Anfrage abgelehnt.

.. note::

   Diese Operationen werden auch dann nicht gestartet, wenn auf irgendeiner Instanz ein Job läuft. Es wird der HTTP-Status ``400`` zurückgegeben, und ``message`` nennt die laufenden Jobs. Auch Jobs, die jede Minute ausgeführt werden, wie ``Thumbnail Generator``, zählen, während sie laufen; wiederholen Sie eine abgelehnte Anfrage daher nach einigen Sekunden. Ein Job, der auf einer gestoppten oder neu gestarteten Instanz lief, zählt noch bis zu ``coordinator.heartbeat.ttl`` (standardmäßig 180000 Millisekunden, also 3 Minuten) als laufend.

Ausführungsstatus abrufen
=========================

Anfrage
-------

::

    GET /api/admin/maintenance

Antwort
-------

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

   * - Feld
     - Beschreibung
   * - ``operations[].name``
     - Name der Operation: ``reindex`` (``/reindex``), ``reload_doc_index`` (``/reload``), ``clear_crawler_index`` (``/crawler``) oder ``reindex_config`` (``/rebuild``)
   * - ``operations[].running``
     - ``true``, solange die Operation läuft
   * - ``operations[].hostname``
     - Name des Hosts, der die Operation ausführt (nur während der Ausführung)
   * - ``operations[].created_time``
     - Startzeitpunkt der Operation in Epoch-Millisekunden (nur während der Ausführung)

.. note::

   Beachten Sie beim Auswerten von ``running`` Folgendes.

   - ``false`` bedeutet nicht Erfolg. Der Wert ist auch nach einer fehlgeschlagenen Operation ``false``. Fehler werden im Server-Protokoll aufgezeichnet.
   - Der Ausführungsstatus einer Neuindizierung wird verlängert, bis der Kopiervorgang endet, auch wenn ``replace_aliases`` auf ``false`` steht. Stoppt die ausführende Instanz, läuft er spätestens nach ``coordinator.heartbeat.ttl`` (standardmäßig 180000 Millisekunden, also 3 Minuten) ab. Kann jedoch der Status der Kopieraufgabe nicht gelesen werden (zum Beispiel, wenn dem Benutzer der Suchmaschine die Berechtigung ``cluster:monitor/task/get`` fehlt), wird der Ausführungsstatus aufgehoben und zeigt ``false``, während noch kopiert wird.
   - Der Ausführungsstatus einer Neuerstellung der Konfigurationsindizes (``reindex_config``) wird verlängert, bis die Neuerstellung endet. Stoppt die ausführende Instanz, läuft er spätestens nach ``coordinator.heartbeat.ttl`` ab. Bleibt eine Neuerstellung hängen, bleibt der Status bestehen, bis Sie diese Instanz neu starten. Prüfen Sie in diesem Fall vor einer weiteren Neuerstellung wie unter :doc:`../../admin/maintenance-guide` beschrieben, ob ein Sicherungsindex zurückgeblieben ist.
   - Bei ``reload_doc_index`` und ``clear_crawler_index`` läuft der Ausführungsstatus nach ``coordinator.operation.ttl`` (standardmäßig 7200000 Millisekunden, also 2 Stunden) ab und wird nicht verlängert. Eine länger dauernde Operation zeigt ``false``, obwohl sie noch läuft, und dieselbe Operation wird erneut angenommen.
   - Der Wert ist auch ``false``, wenn der Status nicht aus der Suchmaschine gelesen werden kann.

Neuindizierung starten
======================

Kopiert die Dokumente des aktuellen Dokumentindex in einen neuen Index. Alle Felder sind optional; die Anfrage kann auch ohne Body gesendet werden.

Anfrage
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

   * - Feld
     - Typ
     - Standardwert
     - Beschreibung
   * - ``replace_aliases``
     - boolean
     - ``true``
     - Nach Abschluss des Kopierens die Aliase ``fess.search`` und ``fess.update`` auf den neuen Index umstellen
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - Die Wörterbucheinstellungen zurücksetzen. Bei einer Suchmaschine ohne die CodeLibs-Plugins hat dies keine Wirkung
   * - ``number_of_shards_for_doc``
     - string
     - Wert von ``index.number_of_shards``
     - Anzahl der Shards des neuen Index (höchstens 10 Zeichen). Bei leerem Wert gilt der Standardwert
   * - ``auto_expand_replicas_for_doc``
     - string
     - Wert von ``index.auto_expand_replicas``
     - ``index.auto_expand_replicas`` des neuen Index (höchstens 10 Zeichen). Bei leerem Wert gilt der Standardwert

Der HTTP-Status ``400`` wird zurückgegeben, wenn der neue Index nicht erstellt werden kann, zum Beispiel bei einer ungültigen Anzahl von Shards.

Antwort
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Dokumentindex neu laden
=======================

Schreibt die gespeicherten Wörterbücher in die Dateien der Suchmaschine und schließt und öffnet anschließend den Index, auf den der Alias ``fess.update`` zeigt. Während der Index geschlossen ist, kann er nicht durchsucht werden. Die Anfrage hat keinen Body.

Anfrage
-------

::

    PUT /api/admin/maintenance/reload

.. note::

   Bei einer Suchmaschine ohne die CodeLibs-Plugins (``search_engine.type`` auf ``vanilla``, ``aws`` oder ``cloud``) steht diese Funktion nicht zur Verfügung; es wird der HTTP-Status ``404`` zurückgegeben.

Crawler-Indizes löschen
=======================

Löscht die Crawler-Indizes (``fess_crawler.queue``, ``fess_crawler.data`` und ``fess_crawler.filter``). Die Anfrage hat keinen Body.

Anfrage
-------

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   Führen Sie diese Operation nicht aus, während ein Crawler läuft.

Konfigurationsindizes neu erstellen
===================================

Erstellt die Konfigurationsindizes mit den aktuellen Mappings neu. Die gespeicherten Daten werden übernommen.

Während die Konfigurations- oder Benutzerindizes (``rebuild_config_index`` oder ``rebuild_user_index``) neu erstellt werden, werden ändernde Anfragen an die Admin API (``POST``, ``PUT``, ``DELETE``) mit HTTP ``503`` abgelehnt, ausgenommen die Operationen auf dieser Seite und ``PUT /api/admin/scheduler/{id}/stop``. Auch Änderungen in der Administrationsoberfläche sowie Änderungen an Passwort, Passkeys, Favoriten und Tags über die v2 API werden abgelehnt. In dieser Zeit werden keine Jobs gestartet. Wenn nur die Protokollindizes neu erstellt werden, werden Änderungen nicht abgelehnt.

Anfrage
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

   * - Feld
     - Typ
     - Standardwert
     - Beschreibung
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - Die Konfigurationsindizes (``fess_config``) neu erstellen
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - Die Benutzerindizes (``fess_user``) neu erstellen
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - Die Protokollindizes (``fess_log``) neu erstellen
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - Beim Neuerstellen die Standarddaten laden. Vorhandene Daten werden nicht überschrieben

Setzen Sie mindestens eines der Felder ``rebuild_config_index``, ``rebuild_user_index`` und ``rebuild_log_index`` auf ``true``. Anders als in der Verwaltungsoberfläche ist kein Ziel vorausgewählt.

.. warning::

   Sichern Sie vor der Ausführung Ihre Konfiguration.

   ``rebuild_config_index`` löscht und erstellt auch den Index neu, der die Zugriffstokens enthält (``fess_config.access_token``). Währenddessen kann die API-Authentifizierung fehlschlagen. In einem Test mit wenigen Daten schlugen etwa im Sekundenabstand gesendete Anfragen nicht fehl. Der Index mit dem Ausführungsstatus (``fess_config.coordinator``) wird nicht neu erstellt.

Diagnoseinformationen herunterladen
===================================

Liefert dieselbe Diagnose-ZIP-Datei wie „Protokolle herunterladen“ in der Verwaltungsoberfläche. Die enthaltenen Dateien sind unter :doc:`../../admin/maintenance-guide` beschrieben.

Anfrage
-------

::

    GET /api/admin/maintenance/diagnostic

Antwort
-------

Die Antwort ist eine Datei vom Typ ``application/octet-stream`` mit dem Namen ``log<yyyyMMddHHmm>.zip``. Sie enthält keine Zugriffstokens der Admin API, und geheime Werte in den Konfigurationsdateien werden durch ``XXXXXXXX`` ersetzt.

.. warning::

   Die Protokolldateien werden nicht maskiert. In ``fess_basic_config.bulk`` werden die folgenden Werte durch ``XXXXXXXX`` ersetzt: die Werte von Anforderungsheadern, die Passwörter der Web-Authentifizierung und der Datei-Authentifizierung, die Werte der ``name=value``-Zeilen in Parametern und Datenspeicher-Skripten (Zeilen in anderer Form vollständig), die Skripte geplanter Jobs, ein als Ersetzung einer Pfadzuordnung verwendetes Skript (nach dem Namen der Engine) sowie die Werte von Abfrageparametern in den URLs und Pfaden der Crawl-Einstellungen, Pfadzuordnungen und Labels. Die Benutzerinformationen (``user:password@``) in diesen URLs und Pfaden werden entfernt. Zugriffstoken werden nicht ausgegeben. Alles andere wird so ausgegeben, wie es gespeichert ist. Prüfen Sie den Inhalt, bevor Sie die ZIP-Datei weitergeben.

Fehlerantworten
===============

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - HTTP-Status
     - ``status``
     - Ursache
   * - 400
     - 1
     - Dieselbe Operation läuft bereits
   * - 400
     - 1
     - Ein Job läuft
   * - 400
     - 1
     - Der Zielindex der Neuindizierung kann nicht erstellt werden
   * - 400
     - 1
     - Es wurde kein Ziel zum Neuerstellen angegeben
   * - 400
     - 1
     - Ein Feldwert ist ungültig, etwa eine Zeichenkette mit mehr als 10 Zeichen
   * - 401
     - 3
     - Das Zugriffstoken fehlt, ist ungültig oder hat nicht die erforderliche Berechtigung
   * - 404
     - 9
     - Neuladen bei einer Suchmaschine ohne die CodeLibs-Plugins

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "Die Operation wird bereits auf fess-node1 ausgeführt."
      }
    }

Eine andere Zeichenkette als ``true`` oder ``false`` in einem booleschen Feld wird nicht abgelehnt, sondern als ``false`` behandelt.

Einzelheiten zu den Werten von ``status`` und zu den HTTP-Statuscodes finden Sie unter :doc:`api-admin-overview`.

Verwendungsbeispiele
====================

Ausführungsstatus abrufen
-------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

Neuindizierung starten
----------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

Dokumentindex neu laden
-----------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

Crawler-Indizes löschen
-----------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

Konfigurationsindizes neu erstellen
-----------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

Diagnoseinformationen herunterladen
-----------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

Referenzinformationen
=====================

- :doc:`api-admin-overview` - Übersicht der Admin API
- :doc:`api-admin-backup` - Backup API
- :doc:`../../admin/maintenance-guide` - Verwaltungsanleitung für die Wartung
