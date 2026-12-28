==========================
Admin API Übersicht
==========================

Übersicht
=========

|Fess| Admin API ist eine RESTful API für den programmatischen Zugriff auf Verwaltungsfunktionen.
Die meisten Operationen, die über die Verwaltungsoberfläche durchgeführt werden können, wie Crawl-Konfiguration, Benutzerverwaltung und Scheduler-Steuerung, können über die API ausgeführt werden.

Mit dieser API können Sie die Konfiguration von |Fess| automatisieren oder mit externen Systemen integrieren.

Basis-URL
=========

Die Basis-URL der Admin API hat folgendes Format:

::

    http://<Server Name>/api/admin/

Beispiel für eine lokale Umgebung:

::

    http://localhost:8080/api/admin/

Authentifizierung
=================

Für den Zugriff auf die Admin API ist eine Authentifizierung mit einem Zugriffstoken erforderlich.

Zugriffstoken erhalten
----------------------

1. Melden Sie sich in der Verwaltungsoberfläche an
2. Navigieren Sie zu „System“ -> „Zugriffstoken“
3. Klicken Sie auf „Neu erstellen“
4. Geben Sie einen Token-Namen ein und legen Sie im Feld „Berechtigungen“ die dem Token zu erteilenden Berechtigungen fest (für die Nutzung der Admin API geben Sie ``{role}admin-api`` ein)
5. Klicken Sie auf „Erstellen“, um das Token zu erhalten

Token verwenden
---------------

Fügen Sie das Zugriffstoken in den Anfrage-Header ein:

::

    Authorization: Bearer <Zugriffstoken>

Sie können ``Bearer`` auch weglassen und nur das Token angeben:

::

    Authorization: <Zugriffstoken>

Eine Angabe als Query-Parameter ist ebenfalls möglich, ist aber standardmäßig deaktiviert. Wenn Sie in
``fess_config.properties`` unter ``api.access.token.request.parameter`` einen Parameternamen festlegen, können Sie das
Token unter diesem Namen übergeben (da der Standardwert leer ist, ist nur die Angabe über den Header wirksam).
Wenn Sie zum Beispiel ``api.access.token.request.parameter=token`` festlegen:

::

    ?token=<Zugriffstoken>

cURL-Beispiel
~~~~~~~~~~~~~

.. code-block:: bash

    curl -H "Authorization: Bearer YOUR_TOKEN" \
         "http://localhost:8080/api/admin/scheduler/settings"

Erforderliche Berechtigungen
----------------------------

Der Zugriff auf die Admin API wird nicht pro Funktion, sondern über ein einziges Berechtigungsset gesteuert. Um einen
beliebigen Endpunkt der Admin API zu nutzen, muss dem Zugriffstoken eine der Berechtigungen erteilt sein, die in
``fess_config.properties`` unter ``api.admin.access.permissions`` festgelegt sind.

Der Standardwert ist ``Radmin-api``, was die kodierte Form der Rolle ``admin-api`` ist
(das vorangestellte ``R`` ist der Wert von ``role.search.role.prefix``). Wenn Sie beim Erstellen des Zugriffstokens
im Berechtigungsfeld ``{role}admin-api`` eingeben, wird dies intern als ``Radmin-api`` gespeichert.

.. note::

   Es gibt keine pro Ressource unterschiedlichen Berechtigungen (wie ``admin-scheduler`` oder ``admin-user``) und auch
   keine Platzhalter (``admin-*``). Ein Token mit der festgelegten Berechtigung kann auf
   alle Admin-API-Endpunkte zugreifen. Wenn Sie die Berechtigungen ändern möchten, die den Zugriff erlauben,
   ändern Sie den Wert von ``api.admin.access.permissions``.

Gemeinsame Muster
=================

Ressourcen mit Einstellungen (webconfig, user, role usw.) folgen dem unten beschriebenen gemeinsamen CRUD-Muster.
Einige Ressourcen (systeminfo, stats, storage, plugin, log, backup, maintenance, documents, suggest, dict-Stamm usw.) haben jedoch
eine eigene, von diesem gemeinsamen Muster abweichende Endpunktstruktur. Siehe dazu die Seite der jeweiligen Ressource.

Liste abrufen (GET /settings)
-----------------------------

Ruft eine Liste von Einstellungen ab.

Anfrage
~~~~~~~

::

    GET /api/admin/<resource>/settings

Parameter (Paginierung):

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - Parameter
     - Typ
     - Beschreibung
   * - ``size``
     - Integer
     - Anzahl der Einträge pro Seite (Standard: 25; änderbar über ``paging.page.size`` in ``fess_config.properties``)
   * - ``page``
     - Integer
     - Seitennummer (beginnt bei 1; Standard: 1; Werte <= 0 werden als 1 behandelt)

Diese Parameter sowie die Filterparameter der einzelnen Ressourcen werden in einem JSON-Anfragetext mit Schlüsseln in snake_case angegeben (z. B. ``{"size": 50, "page": 1}``). Werte im Query-String der URL werden ignoriert.

Antwort
~~~~~~~

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "settings": [...],
        "total": 100
      }
    }

.. note::

   Das ``response``-Objekt aller Antworten enthält stets ``version``, das die Produktversion angibt
   (Beispiel: ``"15.11"``). In den folgenden Beispielen wird es der Übersichtlichkeit halber teilweise weggelassen.

Einzelne Einstellung abrufen (GET /setting/{id})
------------------------------------------------

Ruft eine einzelne Einstellung anhand der ID ab.

Anfrage
~~~~~~~

::

    GET /api/admin/<resource>/setting/{id}

Antwort
~~~~~~~

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {...}
      }
    }

Neu erstellen (POST /setting)
-----------------------------

Erstellt eine neue Einstellung.

Anfrage
~~~~~~~

::

    POST /api/admin/<resource>/setting
    Content-Type: application/json

    {
      "name": "...",
      "...": "..."
    }

Antwort
~~~~~~~

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "created_id",
        "created": true
      }
    }

Aktualisieren (PUT /setting)
----------------------------

Aktualisiert eine bestehende Einstellung.

Anfrage
~~~~~~~

::

    PUT /api/admin/<resource>/setting
    Content-Type: application/json

    {
      "id": "...",
      "name": "...",
      "...": "..."
    }

Antwort
~~~~~~~

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "updated_id",
        "created": false
      }
    }

Löschen (DELETE /setting/{id})
------------------------------

Löscht eine Einstellung.

Anfrage
~~~~~~~

::

    DELETE /api/admin/<resource>/setting/{id}

Antwort
~~~~~~~

Das Format der Löschantwort unterscheidet sich je Ressource (Aktion). Viele Ressourcen
geben nur ``status`` zurück.

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

Bei einigen Ressourcen wird das Löschergebnis als ``ApiUpdateResponse`` zurückgegeben, wobei
``id`` der gelöschten Einstellung und ``created`` (beim Löschen ``false``) hinzugefügt werden.

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_id",
        "created": false
      }
    }

Außerdem kann bei Ressourcen, die ein ``ApiDeleteResponse`` zurückgeben, ``count``
(Anzahl der Löschungen, Standardwert ``1``) hinzugefügt werden. Das tatsächliche Format ist auf der Seite der jeweiligen Ressource beschrieben.

Antwortformat
=============

Alle Antworten werden in ein ``response``-Objekt verpackt und enthalten stets
``version`` (die Produktversion) und ``status`` (das Verarbeitungsergebnis).

Die Werte von ``status`` sind wie folgt.

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Wert
     - Beschreibung
   * - ``0``
     - OK (Erfolg)
   * - ``1``
     - BAD_REQUEST (ungültige Anfrage)
   * - ``2``
     - SYSTEM_ERROR (Systemfehler)
   * - ``3``
     - UNAUTHORIZED (Authentifizierungsfehler)
   * - ``9``
     - FAILED (Verarbeitung fehlgeschlagen)

Erfolgreiche Antwort
--------------------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "...": "..."
      }
    }

``status: 0`` zeigt Erfolg an.

Fehlerantwort
-------------

Im Fehlerfall wird in ``status`` ein von 0 verschiedener Wert gesetzt und in ``message`` ist
eine Fehlermeldung enthalten.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "Failed to process the request."
      }
    }

HTTP-Statuscodes
----------------

Die Admin API gibt in den meisten Fällen den HTTP-Status ``200`` zurück und stellt das Verarbeitungsergebnis im
Feld ``status`` des Antwortkörpers dar. Treffen Sie die Entscheidung über Erfolg oder Misserfolg daher nicht anhand des
HTTP-Statuscodes, sondern anhand des Werts von ``status`` im Antwortkörper.

Die tatsächlich zurückgegebenen HTTP-Statuscodes sind wie folgt.

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Code
     - Beschreibung
   * - 200
     - Normale Antwort. Neben dem Erfolgsfall (``status: 0``) werden auch einige Fehler mit diesem Code
       zurückgegeben. Beispielsweise wird bei einem Systemfehler ``status: 2`` mit HTTP ``200`` zurückgegeben.
   * - 400
     - Validierungsfehler der Anfrageparameter. Das Feld ``status`` im Antwortkörper ist ``1``.
       Auch beim Versuch, eine nicht vorhandene Ressource abzurufen, wird dieser Code zurückgegeben.
   * - 401
     - Wenn das Zugriffstoken nicht angegeben oder ungültig ist oder dem Token die Berechtigung
       ``api.admin.access.permissions`` fehlt. Das Feld ``status`` im Antwortkörper ist ``3``.
       Der Code wird auch zurückgegeben, wenn eine Ausnahme im Zusammenhang mit der Login-Authentifizierung auftritt.
   * - 404
     - Die API funktioniert nur mit den CodeLibs-Plugins der Suchmaschine (die Wörterbuch-APIs und Reload in
       :doc:`api-admin-maintenance`), und die Suchmaschine läuft ohne diese Plugins.
       Das Feld ``status`` im Antwortkörper ist ``9``.
   * - 503
     - Eine Änderung (``POST``, ``PUT`` oder ``DELETE``) wird angefordert, während die Konfigurations- oder Benutzerindizes neu erstellt werden; ausgenommen sind die Operationen von :doc:`api-admin-maintenance` und ``PUT /api/admin/scheduler/{id}/stop``. Das Feld ``status`` im Antwortkörper ist ``9``.

.. note::

   Die Admin API gibt keine HTTP-Statuscodes wie ``403`` oder ``500`` zurück.
   Fehlende Berechtigungen werden als ``401`` und nicht vorhandene Ressourcen als ``400`` zurückgegeben.

Verfügbare APIs
===============

|Fess| bietet folgende Admin APIs.

Crawl-Konfiguration
-------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-webconfig`
     - Web-Crawl-Konfiguration
   * - :doc:`api-admin-fileconfig`
     - Datei-Crawl-Konfiguration
   * - :doc:`api-admin-dataconfig`
     - Datenspeicher-Konfiguration

.. note::

   Darüber hinaus werden auch die folgenden Ressourcen zu Anmeldeinformationen und Crawl-Steuerung als API bereitgestellt
   (derzeit gibt es noch keine eigenen Seiten): ``webauth`` (Web-Authentifizierung), ``fileauth`` (Datei-Authentifizierung),
   ``reqheader`` (Anfrage-Header), ``pathmap`` (Pfadzuordnung),
   ``duplicatehost`` (doppelte Hosts).

Index-Verwaltung
----------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-documents`
     - Dokument-Massenoperationen
   * - :doc:`api-admin-crawlinginfo`
     - Crawling-Informationen
   * - :doc:`api-admin-failureurl`
     - Verwaltung von Fehler-URLs
   * - :doc:`api-admin-backup`
     - Backup (nur Abfrage und Download)
   * - :doc:`api-admin-maintenance`
     - Wartungsoperationen

Scheduler
---------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-scheduler`
     - Job-Scheduling
   * - :doc:`api-admin-joblog`
     - Jobprotokoll abrufen

Benutzer- und Rechteverwaltung
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-user`
     - Benutzerverwaltung
   * - :doc:`api-admin-role`
     - Rollenverwaltung
   * - :doc:`api-admin-group`
     - Gruppenverwaltung
   * - :doc:`api-admin-accesstoken`
     - API-Token-Verwaltung

Such-Tuning
-----------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-labeltype`
     - Label-Typen
   * - :doc:`api-admin-tagtype`
     - Tags
   * - :doc:`api-admin-keymatch`
     - Key Match
   * - :doc:`api-admin-boostdoc`
     - Dokument-Boost
   * - :doc:`api-admin-elevateword`
     - Elevate Word
   * - :doc:`api-admin-badword`
     - Ausschlusswörter
   * - :doc:`api-admin-relatedcontent`
     - Verwandte Inhalte
   * - :doc:`api-admin-relatedquery`
     - Verwandte Abfragen
   * - :doc:`api-admin-suggest`
     - Suggest-Verwaltung

System
------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-general`
     - Allgemeine Einstellungen
   * - :doc:`api-admin-systeminfo`
     - Systeminformationen
   * - :doc:`api-admin-stats`
     - Systemstatistiken
   * - :doc:`api-admin-log`
     - Protokoll abrufen
   * - :doc:`api-admin-searchlist`
     - Dokumentsuche und -verwaltung
   * - :doc:`api-admin-storage`
     - Speicherverwaltung
   * - :doc:`api-admin-plugin`
     - Plugin-Verwaltung

Wörterbuch
----------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Endpunkt
     - Beschreibung
   * - :doc:`api-admin-dict`
     - Wörterbuchverwaltung (Synonyme, Stoppwörter usw.)

Verwendungsbeispiele
====================

Web-Crawl-Konfiguration erstellen
---------------------------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/webconfig/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "name": "Example Site",
           "urls": "https://example.com/",
           "included_urls": ".*example.com.*",
           "excluded_urls": "",
           "user_agent": "Mozilla/5.0 (compatible; Fess)",
           "num_of_thread": 1,
           "interval_time": 1000,
           "boost": 1.0,
           "max_access_count": 1000,
           "depth": 3,
           "sort_order": 1,
           "available": "true"
         }'

.. note::

   Beim Erstellen einer Web-Crawl-Konfiguration sind ``name``, ``urls``, ``user_agent``, ``num_of_thread``,
   ``interval_time``, ``boost``, ``available`` und ``sort_order`` erforderlich. Werden diese
   weggelassen, kommt es zu einem Validierungsfehler (``status: 1``). ``available`` wird als Zeichenkette angegeben;
   setzen Sie ``"true"`` oder ``"false"``.

Scheduler-Job starten
---------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/scheduler/{job_id}/start" \
         -H "Authorization: Bearer YOUR_TOKEN"

Benutzerliste abrufen
---------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/user/settings" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 50, "page": 1}'

Referenzinformationen
=====================

- :doc:`../api-overview` - API-Übersicht
- :doc:`../../admin/accesstoken-guide` - Zugriffstoken-Verwaltungsanleitung
