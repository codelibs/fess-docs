=======================================
Übersicht der Datenspeicher-Konnektoren
=======================================

Übersicht
=========

Die Datenspeicher-Konnektoren von |Fess| bieten die Funktionalität, Inhalte aus anderen Datenquellen als Webseiten oder Dateisystemen abzurufen und zu indizieren.

Mit Datenspeicher-Konnektoren können Sie Daten aus folgenden Quellen durchsuchbar machen:

- Cloud-Speicher (Box, Dropbox, Google Drive, OneDrive)
- Kollaborationstools (Confluence, Jira, Slack, Notion, Backlog)
- Datenbanken (MySQL, PostgreSQL, Oracle usw.)
- Andere Systeme (Git, Salesforce, Wikipedia-Dumps usw.)

Verfügbare Konnektoren
======================

|Fess| bietet Konnektoren für verschiedene Datenquellen an.
Viele Konnektoren werden als Plugins bereitgestellt und können bei Bedarf installiert werden.

Wie die einzelnen Konnektoren Berechtigungen, inkrementelles Crawling und Löschungen behandeln, zeigt :doc:`ds-support-matrix`.

Cloud-Speicher
--------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Konnektor
     - Plugin
     - Beschreibung
   * - :doc:`ds-box`
     - fess-ds-box
     - Crawlt Dateien und Ordner von Box.com
   * - :doc:`ds-dropbox`
     - fess-ds-dropbox
     - Crawlt Dateien und Ordner von Dropbox
   * - :doc:`ds-gsuite`
     - fess-ds-gsuite
     - Crawlt Google Drive
   * - :doc:`ds-microsoft365`
     - fess-ds-microsoft365
     - Crawlt OneDrive, SharePoint, Outlook-E-Mail usw.

Kollaborationstools
-------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Konnektor
     - Plugin
     - Beschreibung
   * - :doc:`ds-atlassian`
     - fess-ds-atlassian
     - Crawlt Confluence und Jira
   * - :doc:`ds-slack`
     - fess-ds-slack
     - Crawlt Slack-Nachrichten und -Dateien
   * - :doc:`ds-sharepoint`
     - fess-ds-sharepoint
     - Crawlt On-Premises-SharePoint-Server-Sites
   * - :doc:`ds-notion`
     - fess-ds-notion
     - Crawlt Notion-Seiten und -Datenbanken
   * - :doc:`ds-backlog`
     - fess-ds-backlog
     - Crawlt Backlog-Vorgänge, Wiki-Seiten, Dokumente und Dateien
   * - :doc:`ds-kintone`
     - fess-ds-kintone
     - Crawlt kintone-Datensätze

Entwicklungs- und Betriebstools
-------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Konnektor
     - Plugin
     - Beschreibung
   * - :doc:`ds-git`
     - fess-ds-git
     - Crawlt Quellcode aus Git-Repositories
   * - :doc:`ds-github`
     - fess-ds-github
     - Crawlt GitHub-Issues, Pull Requests und Textdateien
   * - :doc:`ds-gitlab`
     - fess-ds-gitlab
     - Crawlt GitLab-Issues, Merge Requests, Dateien und Wikis
   * - :doc:`ds-redmine`
     - fess-ds-redmine
     - Crawlt Redmine-Tickets und Wiki-Seiten
   * - :doc:`ds-salesforce`
     - fess-ds-salesforce
     - Crawlt Salesforce-Objekte
   * - :doc:`ds-servicenow`
     - fess-ds-servicenow
     - Crawlt ServiceNow-Wissensartikel

Datenbank und Dateien
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Konnektor
     - Plugin
     - Beschreibung
   * - :doc:`ds-database`
     - fess-ds-db
     - Ruft Daten aus JDBC-kompatiblen Datenbanken ab
   * - :doc:`ds-csv`
     - fess-ds-csv
     - Ruft Daten aus CSV-Dateien ab
   * - :doc:`ds-json`
     - fess-ds-json
     - Ruft Daten aus JSON-Dateien ab
   * - :doc:`ds-wikipedia`
     - fess-ds-wikipedia
     - Crawlt Seiten aus einer Wikipedia-Dumpdatei (MediaWiki)

Installation von Konnektoren
============================

Plugin-Installation
-------------------

Datenspeicher-Konnektor-Plugins können über die Verwaltungsoberfläche installiert werden.

Über die Verwaltungsoberfläche
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Bei der Verwaltungsoberfläche anmelden
2. Zu „System“ → „Plugin“ navigieren
3. Auf die Schaltfläche „Installieren“ klicken
4. Das Plugin im Tab „Remote“ auswählen (oder im Tab „Lokal“ eine JAR-Datei hochladen)
5. Auf „Installieren“ klicken
6. |Fess| neu starten


Grundlagen der Datenspeicher-Konfiguration
==========================================

Die Konfiguration der Datenspeicher-Konnektoren erfolgt in der Verwaltungsoberfläche unter „Crawler“ → „Datenspeicher“.

Gemeinsame Einstellungen
------------------------

Einstellungen, die allen Datenspeicher-Konnektoren gemeinsam sind:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Einstellung
     - Beschreibung
   * - Name
     - Identifikationsname der Konfiguration
   * - Beschreibung
     - Beschreibung der Konfiguration
   * - Handler-Name
     - Name des zu verwendenden Konnektor-Handlers (z.B. ``CsvDataStore``)
   * - Parameter
     - Konnektor-spezifische Konfigurationsparameter (Format key=value)
   * - Skript
     - Mapping-Skript für Index-Felder
   * - Boost
     - Priorität in den Suchergebnissen
   * - Berechtigungen
     - Zugriffsberechtigungen für die gecrawlten Dokumente
   * - Virtuelle Hosts
     - Virtuelle Hosts, denen diese Konfiguration zugeordnet ist
   * - Sortierreihenfolge
     - Reihenfolge zur Sortierung der Konfigurationen in der Verwaltungsliste
   * - Aktiviert
     - Ob diese Konfiguration aktiviert ist

Parameter-Einstellungen
-----------------------

Parameter werden im Format ``key=value`` mit Zeilenumbrüchen als Trennzeichen angegeben:

::

    api.key=xxxxxxxxxxxxx
    folder.id=0
    max.depth=3

Skript-Einstellungen
--------------------

Im Skript werden die abgerufenen Daten auf die Index-Felder von |Fess| abgebildet.
Die linke Seite jeder Zeile ist das |Fess|-Indexfeld, die rechte Seite das vom Konnektor gelieferte Feld.

Das folgende Beispiel gilt für den CSV-Konnektor mit den Spaltenüberschriften ``link``, ``subject`` und ``body``:

::

    url=link
    title=subject
    content=body

.. note::

   Die im Skript referenzierbaren Feldnamen unterscheiden sich je nach Konnektor.
   Box/Dropbox/Google Drive/OneDrive referenzieren das abgerufene Objekt über das Präfix ``file.*``;
   Slack verwendet ``message.*``; Jira verwendet ``issue.*``.
   CSV-, JSON- und Datenbank-Konnektoren verwenden kein Präfix — die Felder werden direkt referenziert:

   - CSV: Spaltenüberschriften (bei ``has_header_line=true``), oder ``cell1``, ``cell2``, ... (1-basierter Spaltenindex); zusätzlich stehen ``csvfile`` und ``csvfilename`` zur Verfügung.
   - JSON: Feldnamen des JSON-Objekts.
   - Datenbank: Spaltennamen (Aliasse) aus dem SELECT-Ergebnis.

   Weitere Details finden Sie in der Dokumentation des jeweiligen Konnektors.

Authentifizierung
=================

Viele Datenspeicher-Konnektoren erfordern eine Authentifizierung (OAuth 2.0, API-Schlüssel, Dienstkonten usw.).
Die Authentifizierungsparameter sind konnektorspezifisch.
Weitere Informationen zu den erforderlichen Einstellungen finden Sie in der Dokumentation des jeweiligen Konnektors.

Gemeinsame Parameter
====================

Die folgenden Parameter werden von ``AbstractDataStore`` vererbt und stehen in allen Konnektoren zur Verfügung:

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - Parameter
     - Standardwert
     - Beschreibung
   * - ``readInterval``
     - ``0``
     - Wartezeit in Millisekunden zwischen der Verarbeitung einzelner Datensätze. Kann verwendet werden, um die Last auf die Datenquelle zu begrenzen.
   * - ``script_type``
     - ``javascript``
     - Typ der Skript-Engine für das Mapping der Indexfelder. JavaScript ist die in |Fess|
       eingebaute Skript-Engine, und die Anlegemaske einer neuen Datenspeicher-Konfiguration ist mit
       ``script_type=javascript`` vorbelegt. ``groovy`` steht weiterhin über das Plugin
       ``fess-script-groovy`` zur Verfügung. Eine Konfiguration ohne hinterlegten ``script_type``
       wird als Groovy behandelt, sodass eine vor 15.9 erstellte Konfiguration unverändert
       weiterläuft. Siehe :doc:`../scripting-overview` für Details.

Fehlerbehebung
==============

Konnektor wird nicht angezeigt
------------------------------

1. Überprüfen Sie, ob das Plugin korrekt installiert ist
2. Starten Sie |Fess| neu
3. Prüfen Sie die Protokolle auf Fehler

Authentifizierungsfehler
------------------------

1. Überprüfen Sie die Richtigkeit der Anmeldedaten
2. Überprüfen Sie die Gültigkeit des Tokens
3. Überprüfen Sie, ob die erforderlichen Berechtigungen erteilt wurden
4. Überprüfen Sie, ob der API-Zugriff auf der Service-Seite erlaubt ist

Keine Daten abrufbar
--------------------

1. Überprüfen Sie das Format der Parameter
2. Überprüfen Sie die Zugriffsrechte auf die Ziel-Ordner/Dateien
3. Überprüfen Sie die Filtereinstellungen
4. Prüfen Sie detaillierte Fehlermeldungen in den Protokollen

Debug-Einstellungen
-------------------

Bei der Untersuchung von Problemen passen Sie die Protokollebene an.
Das Crawling von Datenspeichern läuft im Crawler-Prozess, daher muss die Protokollkonfigurationsdatei des Crawlers bearbeitet werden:

``app/WEB-INF/env/crawler/resources/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.ds" level="DEBUG"/>

Weiterführende Informationen
============================

- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- :doc:`../../admin/plugin-guide` - Leitfaden zur Plugin-Verwaltung
- :doc:`../../api/admin/api-admin-dataconfig` - Datenspeicher-Konfigurations-API
