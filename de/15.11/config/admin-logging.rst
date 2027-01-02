======================
Protokollkonfiguration
======================

Übersicht
=========

|Fess| gibt mehrere Protokolldateien aus, um Systembetriebsstatus und Fehlerinformationen aufzuzeichnen.
Durch angemessene Protokollkonfiguration werden Fehlersuche und Systemüberwachung erleichtert.

Arten von Protokolldateien
==========================

Hauptprotokolldateien
---------------------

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
--------------------------------

**Bei ZIP-Installation:**

::

    {FESS_HOME}/logs/

**Bei RPM/DEB-Paketen:**

::

    /var/log/fess/

Protokollüberprüfung bei Fehlersuche
------------------------------------

Bei Problemen überprüfen Sie die Protokolle wie folgt:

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

4. **Kontext des Fehlers überprüfen**

   Überprüfen Sie die Protokolle vor und nach dem Auftreten des Fehlers, um die Ursache zu ermitteln.

   ::

       grep -B 10 -A 10 "OutOfMemoryError" /var/log/fess/fess.log

Konfiguration der Protokollebenen
=================================

Was sind Protokollebenen?
-------------------------

Protokollebenen steuern den Detailgrad der auszugebenden Protokolle.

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
--------------------------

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
   * - Bei der Problemanalyse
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

Änderung über die Konfigurationsdatei
-------------------------------------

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

**Beispiel: Auf DEBUG-Ebene ändern**

Sie können anstelle der Variable auch direkt eine Ebene angeben.

::

    <Logger name="org.codelibs" level="debug"/>

**Beispiel: Protokollebene für ein bestimmtes Paket ändern**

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

Konfiguration der Crawler-Protokolle
====================================

Crawler-Protokolle werden standardmäßig auf der Ebene ``INFO`` ausgegeben.

Konfiguration über den Scheduler
--------------------------------

1. Wählen Sie in der Verwaltungsoberfläche im Menü „System“ den Punkt „Scheduler“.
2. Öffnen Sie den gewünschten Crawl-Job (z. B. „Default Crawler“).
3. Ändern Sie ``.logLevel("info")`` im Skript auf die gewünschte Ebene.

::

    return container.getComponent("crawlJob").logLevel("DEBUG")...

Mögliche Werte:

- ``FATAL``
- ``ERROR``
- ``WARN``
- ``INFO``
- ``DEBUG``
- ``TRACE``

Protokollrotation
==================

Übersicht
---------

Protokolldateien wachsen mit der Zeit, daher ist regelmäßige Rotation (Generationsverwaltung) erforderlich.

Automatische Rotation durch Log4j2
----------------------------------

|Fess| verwendet den RollingFileAppender von Log4j2 für automatische Protokollrotation.

Standardkonfiguration
~~~~~~~~~~~~~~~~~~~~~

- **Dateigröße**: Rotation bei Überschreiten von 100 MB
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

Beispiel für die Konfigurationsdatei (``log4j2.xml``):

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
                <!-- the crawler writes fess-urls.log whatever the log name is -->
                <IfAny>
                    <IfFileName glob="${domain.name}*.log.gz" />
                    <IfFileName glob="fess-urls*.log.gz" />
                </IfAny>
                <IfLastModified age="P${backup.max.age}D" />
            </Delete>
        </DefaultRolloverStrategy>
    </RollingFile>

Konfiguration der täglichen Rotation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Für eine tägliche statt einer größenbasierten Rotation:

::

    <RollingFile name="AppFile"
                 fileName="${log.file.basedir}/fess.log"
                 filePattern="${log.file.basedir}/fess.log.%d{yyyy-MM-dd}">
        <PatternLayout pattern="%d [%t] %-5p %msg%n"/>
        <Policies>
            <TimeBasedTriggeringPolicy interval="1" modulate="true"/>
        </Policies>
        <DefaultRolloverStrategy max="30"/>
    </RollingFile>

Konfiguration der Komprimierung
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Für eine automatische Komprimierung bei der Rotation:

::

    <RollingFile name="AppFile"
                 fileName="${log.file.basedir}/fess.log"
                 filePattern="${log.file.basedir}/fess.log.%d{yyyy-MM-dd}.gz">
        <PatternLayout pattern="%d [%t] %-5p %msg%n"/>
        <Policies>
            <TimeBasedTriggeringPolicy interval="1" modulate="true"/>
        </Policies>
        <DefaultRolloverStrategy max="30"/>
    </RollingFile>

Rotation mit logrotate
----------------------

In Linux-Umgebungen können Sie die Protokollrotation auch mit logrotate verwalten.

Beispiel für ``/etc/logrotate.d/fess``:

::

    /var/log/fess/*.log {
        daily
        rotate 14
        compress
        delaycompress
        missingok
        notifempty
        create 0644 fess fess
        sharedscripts
        postrotate
            systemctl reload fess > /dev/null 2>&1 || true
        endscript
    }

Erläuterung der Konfiguration:

- ``daily``: Tägliche Rotation
- ``rotate 14``: 14 Generationen aufbewahren
- ``compress``: Alte Protokolle komprimieren
- ``delaycompress``: Die jeweils vorherige Generation nicht komprimieren (die Anwendung schreibt möglicherweise noch hinein)
- ``missingok``: Kein Fehler, wenn die Protokolldatei fehlt
- ``notifempty``: Leere Protokolldateien nicht rotieren
- ``create 0644 fess fess``: Berechtigungen und Besitzer der neuen Protokolldatei

Protokollüberwachung
====================

In Produktionsumgebungen wird empfohlen, Protokolldateien zur frühzeitigen Fehlererkennung zu überwachen.

Zu überwachende Protokollmuster
-------------------------------

Wichtige Fehlermuster
~~~~~~~~~~~~~~~~~~~~~

- Protokolle der Ebenen ``ERROR`` und ``FATAL``
- ``OutOfMemoryError``
- ``Connection refused``
- ``Timeout``
- ``Exception``
- ``circuit_breaker_exception``
- ``Too many open files``

Muster, die eine Warnung auslösen sollten
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Häufige Protokolle der Ebene ``WARN``
- ``Retrying``
- ``Slow query``
- ``Queue full``

Dokumentanzahl im Index und Aktualität des Crawls
-------------------------------------------------

Allein anhand der Protokolle und der Job-Ergebnisse bemerken Sie nicht immer, dass Dokumente aus dem Index verschwinden, etwa wenn alle Anfragen an eine Website mit Fehlern beantwortet werden oder wenn die Ablaufzeit von Dokumenten erreicht ist.
Ein Crawl-Job kann mit ``ok`` enden, und die :doc:`Health API <../api/api-health>` gibt den Zustand des Suchmaschinen-Clusters an (zum Beispiel ``GREEN``), nicht den Inhalt des Index.
Auch der ``Status`` in der Benachrichtigungs-E-Mail zum Crawl-Abschluss spiegelt fehlgeschlagene Abrufe einzelner URLs nicht wider (siehe „Benachrichtigungs-E-Mail“ in :doc:`../admin/general-guide`).

Prüfen Sie daher mit einer externen Überwachung regelmäßig die folgenden zwei Punkte:

- Dokumentanzahl im Index: Prüfen Sie ``record_count`` der Such-API (:doc:`../api/api-search`) und achten Sie darauf, dass der Wert gegenüber dem letzten Wert nicht plötzlich stark sinkt. Wenn Sie die genaue Anzahl benötigen, geben Sie ``track_total_hits=true`` an und prüfen Sie, dass ``record_count_relation`` ``EQUAL_TO`` ist.
- Zeitpunkt des letzten abgeschlossenen Crawls: Prüfen Sie ``end_time`` im Jobprotokoll (``GET /api/admin/joblog/logs``, siehe :doc:`../api/admin/api-admin-joblog`) und lösen Sie eine Warnung aus, wenn der Wert länger als das erwartete Intervall nicht aktualisiert wurde.

Echtzeitüberwachung
-------------------

Echtzeitüberwachung mit dem Befehl ``tail``:

::

    tail -f /var/log/fess/fess.log | grep -i "error\|exception"

Gleichzeitige Überwachung mehrerer Protokolldateien:

::

    tail -f /var/log/fess/*.log

Beispiele für Überwachungswerkzeuge
-----------------------------------

**Logwatch**

Periodische Analyse von Protokolldateien und Berichterstellung.

::

    # Installation (CentOS/RHEL)
    yum install logwatch

    # Täglichen Bericht senden
    logwatch --service fess --mailto admin@example.com

**Logstash + OpenSearch + OpenSearch Dashboards**

Echtzeit-Analyse und Visualisierung von Protokollen.

**Fluentd**

Sammlung und Weiterleitung von Protokollen.

::

    <source>
      @type tail
      path /var/log/fess/fess.log
      pos_file /var/log/fluentd/fess.log.pos
      tag fess.app
      <parse>
        @type multiline
        format_firstline /^\d{4}-\d{2}-\d{2}/
        format1 /^(?<time>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) \[(?<thread>.*?)\] (?<level>\w+)\s+(?<logger>.*?) - (?<message>.*)/
      </parse>
    </source>

**Prometheus + Grafana**

Überwachung von Metriken und Alarmierung.

Alarmkonfiguration
------------------

Beispiel für eine Benachrichtigung bei erkannten Fehlern:

::

    # Einfaches Skript für E-Mail-Benachrichtigungen
    tail -n 0 -f /var/log/fess/fess.log | while read line; do
        echo "$line" | grep -i "error\|fatal" && \
        echo "$line" | mail -s "Fess Error Alert" admin@example.com
    done

Protokollformat
===============

Standardformat
--------------

Standardmäßiges Protokollformat von |Fess|:

::

    %d [%t] %-5p %msg%n

Erläuterung der einzelnen Elemente:

- ``%d``: Zeitstempel
- ``[%t]``: Thread-Name
- ``%-5p``: Protokollebene (5 Zeichen breit, linksbündig)
- ``%msg``: Nachricht
- ``%n``: Zeilenumbruch

Beispiele für benutzerdefinierte Formate
----------------------------------------

Protokollausgabe im JSON-Format
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    <PatternLayout>
        <pattern>{"timestamp":"%d{ISO8601}","thread":"%t","level":"%-5p","logger":"%c","message":"%m"}%n</pattern>
    </PatternLayout>

Ausführlichere Informationen einbeziehen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    <PatternLayout pattern="%d{ISO8601} [%t] %-5p %c{1.} [%F:%L] - %m%n"/>

Zusätzliche Informationen:

- ``%c{1.}``: Abgekürzter Paketname
- ``%F``: Dateiname
- ``%L``: Zeilennummer

Auswirkungen auf die Leistung
=============================

Die Protokollausgabe beeinflusst die Festplatten-E/A und die Leistung.

Best Practices
--------------

1. **In Produktionsumgebungen die Ebene WARN oder höher verwenden**

   Vermeiden Sie die Ausgabe unnötiger detaillierter Protokolle.

2. **Protokolldateien regelmäßig bereinigen**

   Löschen oder komprimieren Sie alte Protokolldateien.

3. **Asynchrone Protokollausgabe verwenden**

   Verwenden Sie den asynchronen Appender von Log4j2, um den Aufwand der Protokollausgabe zu verringern.

   ::

       <Async name="AsyncFile">
           <AppenderRef ref="AppFile"/>
       </Async>

4. **Ausreichend Speicherplatz sicherstellen**

   Stellen Sie ausreichend Speicherplatz für Protokolldateien bereit.

5. **Geeignete Protokollebene wählen**

   Legen Sie eine zur Umgebung passende Protokollebene fest.

Leistungsmessung
----------------

Auswirkungen der Protokollausgabe messen:

::

    # Umfang der Protokollausgabe prüfen
    du -sh /var/log/fess/

    # Protokollzuwachs pro Stunde
    watch -n 3600 'du -sh /var/log/fess/'

Fehlerbehebung
==============

Protokolle werden nicht ausgegeben
----------------------------------

**Ursachen und Lösungen:**

1. **Berechtigungen des Protokollverzeichnisses**

   ::

       ls -ld /var/log/fess/
       # Berechtigungen bei Bedarf ändern
       sudo chown -R fess:fess /var/log/fess/
       sudo chmod 755 /var/log/fess/

2. **Speicherplatz**

   ::

       df -h /var/log
       # Bei Platzmangel alte Protokolle löschen
       find /var/log/fess/ -name "*.log.*" -mtime +30 -delete

3. **Log4j2-Konfigurationsdatei**

   ::

       # Syntax der Konfigurationsdatei prüfen
       xmllint --noout /usr/share/fess/app/WEB-INF/classes/log4j2.xml

4. **SELinux prüfen**

   ::

       # Wenn SELinux aktiviert ist
       getenforce
       # Kontext bei Bedarf setzen
       restorecon -R /var/log/fess/

Protokolldateien werden zu groß
-------------------------------

1. **Protokollebene anpassen**

   Setzen Sie sie auf ``WARN`` oder höher.

2. **Konfiguration der Protokollrotation prüfen**

   ::

       # Konfiguration in log4j2.xml prüfen
       grep -A 5 "RollingFile" /usr/share/fess/app/WEB-INF/classes/log4j2.xml

3. **Unnötige Protokollausgabe deaktivieren**

   ::

       # Protokolle für bestimmte Pakete unterdrücken
       <Logger name="org.apache.http" level="error"/>

4. **Vorübergehende Maßnahmen**

   ::

       # Alte Protokolldateien komprimieren
       gzip /var/log/fess/fess.log.[1-9]

       # Alte Protokolldateien löschen
       find /var/log/fess/ -name "*.log.*" -mtime +7 -delete

Bestimmte Protokolle sind nicht auffindbar
------------------------------------------

1. **Protokollebene prüfen**

   Liegt die Protokollebene höher als die Ebene der gesuchten Meldungen, werden diese Protokolle nicht ausgegeben.

   ::

       grep "org.codelibs.fess" /usr/share/fess/app/WEB-INF/classes/log4j2.xml

2. **Pfad der Protokolldatei prüfen**

   ::

       # Tatsächliches Ausgabeziel der Protokolle prüfen
       ps aux | grep fess
       lsof -p <PID> | grep log

3. **Zeitstempel prüfen**

   Überprüfen Sie, ob die Systemzeit korrekt ist.

   ::

       date
       timedatectl status

4. **Pufferung der Protokolle**

   Protokolle werden möglicherweise nicht sofort geschrieben.

   ::

       # Protokollausgabe erzwingen (Flush)
       systemctl reload fess

Protokolle weisen Probleme mit der Zeichencodierung auf
-------------------------------------------------------

1. **Konfiguration der Zeichencodierung**

   Geben Sie die Zeichencodierung in ``log4j2.xml`` an:

   ::

       <PatternLayout pattern="%d [%t] %-5p %msg%n" charset="UTF-8"/>

2. **Konfiguration über Umgebungsvariablen**

   ::

       export LANG=ja_JP.UTF-8
       export LC_ALL=ja_JP.UTF-8

Referenzinformationen
=====================

- :doc:`admin-log-notification` - Konfiguration der Protokollbenachrichtigung
- :doc:`setup-memory` - Speicherkonfiguration
- :doc:`crawler-advanced` - Erweiterte Crawler-Konfiguration
- :doc:`admin-index-backup` - Sicherung des Index
- `Log4j2 Documentation <https://logging.apache.org/log4j/2.x/>`_
