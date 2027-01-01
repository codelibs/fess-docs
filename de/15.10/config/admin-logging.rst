============
Protokollkonfiguration
============

Übersicht
====

|Fess| gibt mehrere Protokolldateien aus, um Systembetriebsstatus und Fehlerinformationen aufzuzeichnen.
Durch angemessene Protokollkonfiguration werden Fehlersuche und Systemüberwachung erleichtert.

Arten von Protokolldateien
==================

Hauptprotokoll

dateien
------------------

Hauptprotokolldateien, die |Fess| ausgibt:

.. list-table:: Liste der Protokolldateien
   :header-rows: 1
   :widths: 25 75

   * - Dateiname
     - Inhalt
   * - ``fess.log``
     - Betriebsprotokolle in Verwaltungs- und Suchoberfläche, Anwendungsfehler, Systemereignisse
   * - ``fess-crawler.log``
     - Protokolle bei Crawler-Ausführung, Ziel-URLs, abgerufene Dokumentinformationen, Fehler
   * - ``fess-suggest.log``
     - Protokolle bei Vorschlags-Generierung, Index-Aktualisierungsinformationen
   * - ``fess-thumbnail.log``
     - Protokolle des Thumbnail-Generierungsprozesses
   * - ``fess-chunk.log``
     - Protokolle des Chunk-Verarbeitungsprozesses
   * - ``fess-llm.log``
     - LLM/RAG-Chat-bezogene Protokolle
   * - ``searchlog.log``
     - Suchprotokolle
   * - ``fess-urls.log``
     - Crawler-URL-Statistikprotokoll (wird vom Crawl-Prozess ausgegeben)
   * - ``server_?.log``
     - Systemprotokolle des Anwendungsservers wie Tomcat
   * - ``audit.log``
     - Audit-Protokolle für Benutzerauthentifizierung, An-/Abmeldung, wichtige Operationen

Speicherort der Protokolldateien
------------------

**Bei Zip-Installation:**

::

    {FESS_HOME}/logs/

**Bei RPM/DEB-Paketen:**

::

    /var/log/fess/

Protokollüberprüfung bei Fehlersuche
----------------------------------

Bei Problemen überprüfen Sie Protokolle wie folgt:

1. **Fehlertyp identifizieren**

   - Anwendungsfehler → ``fess.log``
   - Crawler-Fehler → ``fess-crawler.log``
   - Authentifizierungsfehler → ``audit.log``
   - Serverfehler → ``server_?.log``

2. **Neueste Fehler überprüfen**

   ::

       tail -f /var/log/fess/fess.log

3. **Nach bestimmten Fehlern suchen**

   ::

       grep -i "error" /var/log/fess/fess.log
       grep -i "exception" /var/log/fess/fess.log

Konfiguration der Protokollebenen
================

Was sind Protokollebenen?
--------------

Protokollebenen steuern Detailgrad der auszugebenden Protokolle.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Ebene
     - Beschreibung
   * - ``FATAL``
     - Kritische Fehler (Anwendung kann nicht fortgesetzt werden)
   * - ``ERROR``
     - Fehler (Teil der Funktionalität funktioniert nicht)
   * - ``WARN``
     - Warnung (potenzielle Probleme)
   * - ``INFO``
     - Information (wichtige Ereignisse)
   * - ``DEBUG``
     - Debug-Informationen (detaillierte Betriebsprotokolle)
   * - ``TRACE``
     - Trace-Informationen (am detailliertesten)

Empfohlene Protokollebenen
--------------

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Umgebung
     - Empfohlene Ebene
     - Begründung
   * - Produktionsumgebung
     - ``WARN``
     - Fokus auf Leistung und Speicherplatz
   * - Staging-Umgebung
     - ``INFO``
     - Aufzeichnung wichtiger Ereignisse
   * - Entwicklungsumgebung
     - ``DEBUG``
     - Detaillierte Debug-Informationen erforderlich
   * - Bei Problemuntersuchung
     - ``DEBUG`` oder ``TRACE``
     - Temporär detaillierte Protokolle aktivieren

Änderung über die Verwaltungsoberfläche
---------------------------------------

Am einfachsten ändern Sie die Protokollebene über die Verwaltungsoberfläche.

1. Melden Sie sich an der Verwaltungsoberfläche an.
2. Wählen Sie im Menü „System“ den Punkt „Allgemein“.
3. Wählen Sie unter „Protokollebene“ die gewünschte Ebene.
4. Klicken Sie auf die Schaltfläche „Aktualisieren“.

.. note::
   Änderungen der Protokollebene in der Verwaltungsoberfläche wirken sich nur auf die laufende Instanz aus.
   Nach einem Neustart gilt wieder die Einstellung im Startskript.
   Für eine dauerhafte Änderung bearbeiten Sie unter Linux / macOS ``FESS_LOG_LEVEL`` in ``fess.in.sh``, unter Windows ``-Dfess.log.level`` in ``fess.in.bat`` (für einen Windows-Dienst siehe „Konfiguration über Umgebungsvariablen“).

Änderung über Konfigurationsdatei
----------------------------------

Für eine detailliertere Protokollkonfiguration bearbeiten Sie die Log4j2-Konfigurationsdatei.

Speicherort der Konfigurationsdatei
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **ZIP-Installation**: ``app/WEB-INF/classes/log4j2.xml``
- **RPM/DEB-Pakete**: ``/usr/share/fess/app/WEB-INF/classes/log4j2.xml``

Crawling, Vorschlags-Generierung, Thumbnail-Generierung und Chunk-Verarbeitung laufen als separate Prozesse, die ``app/WEB-INF/env/{crawler,suggest,thumbnail,chunk}/resources/log4j2.xml`` verwenden.

Grundlegende Konfigurationsbeispiele
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Standard-Protokollebene:**

In der Standard-Datei ``log4j2.xml`` wird die Protokollebene über die Variable ``${log.level}`` angegeben.
Diese Variable wird beim Start mit dem Wert von ``-Dfess.log.level`` (``FESS_LOG_LEVEL``, Standard: ``warn``) aufgelöst.

::

    <Logger name="org.codelibs" level="${log.level}"/>

Sie können anstelle der Variable auch direkt eine Ebene angeben.

**Beispiel: Auf DEBUG-Ebene ändern**

::

    <Logger name="org.codelibs" level="debug"/>

**Beispiel: Protokollebene für bestimmtes Paket ändern**

::

    <Logger name="org.codelibs.fess.crawler" level="info"/>
    <Logger name="org.codelibs.fess.ds" level="debug"/>
    <Logger name="org.codelibs.fess.app.web" level="warn"/>

.. warning::
   Die Ebenen ``DEBUG`` und ``TRACE`` geben große Mengen an Protokollen aus.
   Verwenden Sie diese nicht in Produktionsumgebungen, da sie Festplattenspeicher und Leistung beeinträchtigen.

Konfiguration über Umgebungsvariablen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Die Protokollebene kann auch beim Systemstart festgelegt werden.
Setzen Sie ``FESS_LOG_LEVEL`` in ``fess.in.sh`` (Linux).

::

    FESS_LOG_LEVEL=debug

Der Standardwert ist ``warn``.

.. note::
   Die Windows-Datei ``fess.in.bat`` liest die Umgebungsvariable ``FESS_LOG_LEVEL`` nicht aus.
   Da der Wert dort direkt als ``-Dfess.log.level=warn`` eingetragen ist, muss diese Zeile in
   ``fess.in.bat`` direkt bearbeitet werden, um die Protokollebene unter Windows zu ändern.

   ::

       set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.log.level=debug

   Bei einem mit ``bin\service.bat`` registrierten Windows-Dienst hat ``-Dfess.log.level=warn`` in ``FESS_PARAMS`` von ``service.bat`` Vorrang. Bearbeiten Sie diesen Wert und registrieren Sie den Dienst erneut.

Protokollrotation
==================

Übersicht
----

Protokolldateien wachsen mit der Zeit, daher ist regelmäßige Rotation (Generationsverwaltung) erforderlich.

Automatische Rotation durch Log4j2
-------------------------------

|Fess| verwendet RollingFileAppender von Log4j2 für automatische Protokollrotation.

Standardkonfiguration
~~~~~~~~~~~~~~~~

- **Dateigröße**: Rotation bei über 100 MB
- **Aufbewahrungsgenerationen**: Maximal 10 Dateien mit demselben Datum
- **Aufbewahrungsdauer**: Komprimierte Dateien (``*.log.gz``) werden bei der Rotation gelöscht, sobald
  seit ihrer letzten Änderung die angegebene Anzahl von Tagen vergangen ist

Die Standardwerte der Aufbewahrungsdauer sind wie folgt. Sie können sie mit den Werten unter
``<Properties>`` in ``log4j2.xml`` ändern.

.. list-table::
   :header-rows: 1

   * - Protokolldatei
     - Aufbewahrungsdauer
     - Eigenschaft
   * - ``fess.log``, ``fess-crawler.log``, ``fess-urls.log``, ``fess-suggest.log``, ``fess-thumbnail.log``, ``fess-chunk.log``, ``fess-llm.log``
     - 90 Tage
     - ``backup.max.age``
   * - ``searchlog.log``
     - 90 Tage
     - ``backup.searchlog.max.age``
   * - ``audit.log``
     - 360 Tage
     - ``backup.audit.max.age``

Auch die Protokolle der Prozesse für Crawling, Vorschlags-Generierung, Thumbnail-Generierung und Chunk-Verarbeitung werden durch die Einstellung in ``app/WEB-INF/classes/log4j2.xml`` gelöscht, und zwar bei der Rotation von ``fess.log``.

Beispiel für Konfigurationsdatei (``log4j2.xml``):

::

    <RollingFile name="AppFile"
                 fileName="${log.file.basedir}/${domain.name}.log"
                 filePattern="${log.file.basedir}/${domain.name}${backup.date.suffix}-%i.log.gz">
        <PatternLayout><Pattern>${log.pattern}</Pattern></PatternLayout>
        <Policies>
            <TimeBasedTriggeringPolicy />
            <SizeBasedTriggeringPolicy size="100 MB"/>
        </Policies>
        <DefaultRolloverStrategy fileIndex="max" min="1"
            max="${backup.max.history}" compressionLevel="9">
            <Delete basePath="${log.file.basedir}">
                <IfFileName glob="${domain.name}*.log.gz" />
                <IfLastModified age="P${backup.max.age}D" />
            </Delete>
        </DefaultRolloverStrategy>
    </RollingFile>

Protokollüberwachung
====================

Dokumentanzahl im Index und Aktualität des Crawls
-------------------------------------------------

Allein anhand der Protokolle und der Job-Ergebnisse bemerken Sie nicht immer, dass Dokumente aus dem Index verschwinden, etwa wenn alle Anfragen an eine Site mit Fehlern beantwortet werden oder wenn die Ablaufzeit von Dokumenten erreicht ist.
Ein Crawl-Job kann mit ``ok`` enden, und die :doc:`Health API <../api/api-health>` gibt den Zustand des Suchmaschinen-Clusters an (zum Beispiel ``GREEN``), nicht den Inhalt des Index.
Auch der ``Status`` in der Benachrichtigungs-E-Mail zum Crawl-Abschluss spiegelt fehlgeschlagene Abrufe einzelner URLs nicht wider (siehe „Benachrichtigungs-E-Mail" in :doc:`../admin/general-guide`).

Prüfen Sie daher mit einer externen Überwachung regelmäßig die folgenden zwei Punkte:

- Dokumentanzahl im Index: Prüfen Sie ``record_count`` der Such-API (:doc:`../api/api-search`) und achten Sie darauf, dass der Wert gegenüber dem letzten Wert nicht plötzlich stark sinkt. Wenn Sie die genaue Anzahl benötigen, geben Sie ``track_total_hits=true`` an und prüfen Sie, dass ``record_count_relation`` ``EQUAL_TO`` ist.
- Zeitpunkt des letzten abgeschlossenen Crawls: Prüfen Sie ``end_time`` im Job-Protokoll (``GET /api/admin/joblog/logs``, siehe :doc:`../api/admin/api-admin-joblog`) und lösen Sie eine Warnung aus, wenn der Wert länger als das erwartete Intervall nicht aktualisiert wurde.

Referenzinformationen
========

- :doc:`admin-log-notification` - Log-Benachrichtigungskonfiguration
- :doc:`setup-memory` - Speicherkonfiguration
- :doc:`crawler-advanced` - Erweiterte Crawler-Konfiguration
- :doc:`admin-index-backup` - Index-Backup
- `Log4j2 Documentation <https://logging.apache.org/log4j/2.x/>`_
