================================
Start, Stopp, Erstkonfiguration
================================

Diese Seite beschreibt die Verfahren zum Starten, Stoppen und zur Ersteinrichtung des |Fess|-Servers.

.. important::

   Starten Sie vor dem Start von |Fess| unbedingt OpenSearch.
   Wenn OpenSearch nicht läuft, funktioniert |Fess| nicht ordnungsgemäß.

.. tip::

   Führen Sie vor dem ersten Start ``bin/fess-setup init`` aus, um das Anfangspasswort des Benutzers ``admin`` und den Chiffrierschlüssel (``app.cipher.key``) in ``fess_config.properties`` zu setzen. Mit dem mitgelieferten Chiffrierschlüssel schreibt |Fess| beim Start eine Warnung in ``fess.log``. Siehe :doc:`fess-setup` und :doc:`security`.

Startmethoden
=============

Die Startverfahren unterscheiden sich je nach Installationsmethode.

ZIP-Version
--------------

Start von OpenSearch
~~~~~~~~~~~~~~~~~~~~

::

    $ cd /path/to/opensearch-3.10.1
    $ ./bin/opensearch

Start im Hintergrund::

    $ ./bin/opensearch -d

.. note::

   ``bin/fess-setup install opensearch`` legt OpenSearch in ``opensearch/opensearch-3.10.1`` im
   |Fess|-Verzeichnis ab.

.. important::

   Starten Sie OpenSearch als normaler Benutzer. Als ``root`` verweigert es den Start und beendet
   sich mit ``can not run opensearch as root``. Der verweigerte Start hinterlässt dennoch Dateien wie
   ``config/opensearch.keystore`` im Besitz von ``root``, und der nächste Start als normaler
   Benutzer schlägt dann mit ``AccessDeniedException`` fehl. Übertragen Sie das
   OpenSearch-Verzeichnis vor dem nächsten Start wieder an diesen Benutzer, zum Beispiel::

       $ sudo chown -R <user> /path/to/opensearch-3.10.1

Start von |Fess|
~~~~~~~~~~~~~~~~

::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess

Start im Hintergrund::

    $ ./bin/fess -d

.. note::

   Der Start kann einige Minuten dauern.
   Der Startstatus kann in den Protokolldateien im Verzeichnis ``logs/`` überprüft werden: ``fess.log``
   enthält die Meldungen von |Fess| selbst, ``server_0.log`` die des eingebetteten Tomcat (einschließlich
   der Startabschlussmeldung).

.. important::

   Die ZIP-Version schreibt in das entpackte Verzeichnis (neben ``logs/`` und ``temp/`` auch zum Beispiel ``app/WEB-INF/conf/system.properties``). Entpacken Sie sie an einen Ort, der dem Benutzer gehört, unter dem |Fess| läuft. Ein Entpacken an einen schreibgeschützten Ort oder an einen Ort, der einem anderen Benutzer gehört, wird nicht unterstützt. Auch wenn Sie den Speicherort von Protokollen und temporären Dateien mit ``FESS_LOG_PATH`` und ``FESS_TEMP_PATH`` verlegen, wird ``system.properties`` in das entpackte Verzeichnis geschrieben, sodass |Fess| nicht startet. Nicht beschreibbare Pfade nennt die Fehlermeldung beim Start.

ZIP-Version (Windows)
---------------------

Start von OpenSearch
~~~~~~~~~~~~~~~~~~~~

1. Öffnen Sie das OpenSearch-Installationsverzeichnis
2. Doppelklicken Sie auf ``opensearch.bat`` im ``bin``-Ordner

Oder von der Eingabeaufforderung::

    C:\> cd C:\opensearch-3.10.1
    C:\opensearch-3.10.1> bin\opensearch.bat

Start von |Fess|
~~~~~~~~~~~~~~~~

1. Öffnen Sie das |Fess|-Installationsverzeichnis
2. Doppelklicken Sie auf ``fess.bat`` im ``bin``-Ordner

Oder von der Eingabeaufforderung::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

Für den Dauerbetrieb registrieren Sie |Fess| mit ``bin\service.bat`` als Windows-Dienst (siehe :doc:`install-windows`).

RPM/DEB-Version (chkconfig)
----------------------------

Start von OpenSearch::

    $ sudo service opensearch start

Start von |Fess|::

    $ sudo service fess start

Überprüfung des Startstatus::

    $ sudo service fess status

RPM/DEB-Version (systemd)
--------------------------

Start von OpenSearch::

    $ sudo systemctl start opensearch.service

Start von |Fess|::

    $ sudo systemctl start fess.service

Überprüfung des Startstatus::

    $ sudo systemctl status fess.service

Aktivierung des automatischen Starts::

    $ sudo systemctl enable opensearch.service
    $ sudo systemctl enable fess.service

Docker-Version
--------------

.. note::

   ``compose.yaml`` und ``compose-opensearch3.yaml`` sind nicht im Lieferumfang von |Fess| selbst enthalten. Sie werden vom docker-fess-Projekt (https://github.com/codelibs/docker-fess) bereitgestellt. Laden Sie das Repository herunter und führen Sie die folgenden Befehle im Verzeichnis ``compose`` aus.

Start mit Docker Compose::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Überprüfung des Startstatus::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml ps

Überprüfung der Protokolle::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

Überprüfung des Starts
======================

Überprüfen Sie, dass |Fess| erfolgreich gestartet wurde.

Health-Check
------------

Greifen Sie über den Browser oder mit dem curl-Befehl auf folgende URL zu::

    http://localhost:8080/

Bei erfolgreichem Start wird die |Fess|-Suchseite angezeigt.

Überprüfung über die Kommandozeile::

    $ curl -I http://localhost:8080/

Wenn ``HTTP/1.1 200 OK`` zurückgegeben wird, ist der Start erfolgreich.

Überprüfung der Protokolle
---------------------------

Überprüfen Sie die Startprotokolle und stellen Sie sicher, dass keine Fehler vorliegen.

ZIP-Version::

    $ tail -f /path/to/fess-15.11.0/logs/fess.log

RPM/DEB-Version::

    $ sudo tail -f /var/log/fess/fess.log

Oder mit journalctl::

    $ sudo journalctl -u fess.service -f

Docker-Version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

.. tip::

   Wenn der Start erfolgreich abgeschlossen wurde, wird eine Startabschlussmeldung wie die folgende in die Datei ``server_0.log`` im Protokollverzeichnis geschrieben (``logs/`` der ZIP-Version, ``/var/log/fess/`` der RPM/DEB-Version). Sie erscheint weder auf der Konsole noch in ``fess.log``:

   ::

       ...Booting the Tomcat: port=8080 contextPath=
       ...
       Boot successful: url -> http://localhost:8080

Zugriff über den Browser
=========================

Greifen Sie auf folgende URLs zu und überprüfen Sie die Weboberfläche.

Suchseite
---------

**URL**: http://localhost:8080/

Die |Fess|-Suchseite wird angezeigt. Im Ausgangszustand werden keine Suchergebnisse angezeigt, da noch keine Crawl-Konfiguration vorgenommen wurde.

Die Suchseite ist ``bootstrap``, das mit |Fess| mitgelieferte Theme. Um ihr Aussehen zu
ändern, installieren Sie ein anderes Theme über „System“ → „Theme“ in der Verwaltungsoberfläche oder mit
``bin/fess-setup install theme <name>`` (siehe :doc:`fess-setup`), oder kopieren Sie das mitgelieferte
Theme und ändern Sie die Kopie (siehe :ref:`theme-customize-bundled`).

Verwaltungsoberfläche
---------------------

**URL**: http://localhost:8080/admin

Standard-Administratorkonto:

- **Benutzername**: ``admin``
- **Passwort**: ``admin``

.. warning::

   **Wichtiger Sicherheitshinweis**

   Bei der ersten Anmeldung mit ``admin`` / ``admin`` werden Sie aufgefordert, ein neues Passwort festzulegen; bis Sie es geändert haben, ist in dieser Sitzung nichts anderes möglich (siehe :doc:`security`).
   Wenn Sie vor dem ersten Start mit ``bin/fess-setup init`` ein anderes Anfangspasswort festgelegt haben, melden Sie sich stattdessen mit diesem an.

Erstkonfiguration
=================

Nach der Anmeldung in der Verwaltungsoberfläche führen Sie folgende Erstkonfigurationen durch.

Schritt 1: Änderung des Administratorpassworts
-----------------------------------------------

Wenn Sie bei der ersten Anmeldung bereits ein neues Passwort festgelegt haben, können Sie diesen Schritt überspringen.

1. Anmeldung in der Verwaltungsoberfläche (http://localhost:8080/admin)
2. Klicken Sie im linken Menü auf „Benutzer“ → „Benutzer“
3. Klicken Sie auf den Benutzer ``admin``
4. Geben Sie ein neues Passwort in das Feld „Passwort“ ein
5. Geben Sie dasselbe Passwort erneut in das Feld „Passwort (bestätigen)“ ein
6. Klicken Sie auf die Schaltfläche „Aktualisieren“

.. important::

   Es wird empfohlen, dass Passwörter folgende Bedingungen erfüllen:

   - 8 Zeichen oder mehr (die erforderliche Mindestlänge, festgelegt durch ``password.min.length``)
   - Kombination aus Groß- und Kleinbuchstaben, Zahlen und Sonderzeichen
   - Nicht leicht zu erraten

   Standardmäßig wird nur die Mindestlänge (8 Zeichen) geprüft; eine Kombination aus verschiedenen Zeichentypen wird nicht erzwungen. Anforderungen an Zeichentypen können mit Einstellungen wie ``password.require.uppercase`` aktiviert werden.

Schritt 2: Erstellung der Crawl-Konfiguration
----------------------------------------------

Erstellen Sie eine Konfiguration zum Crawling der zu durchsuchenden Websites oder Dateisysteme.

1. Klicken Sie im linken Menü auf „Crawler“ → „Web“
2. Klicken Sie auf die Schaltfläche „Neu erstellen“
3. Geben Sie die erforderlichen Informationen ein:

   - **Name**: Name der Crawl-Konfiguration (z.B.: Firmen-Website)
   - **URL**: Ziel-URL für das Crawling (z.B.: https://www.example.com/). Um mehrere URLs anzugeben, geben Sie eine URL pro Zeile ein
   - **Maximale Zugriffsanzahl**: Maximale Anzahl der zu crawlenden Dokumente (optional)
   - **Intervall**: Wartezeit zwischen den Zugriffen (Millisekunden; Standard: ``10000``)

   .. note::

      Andere Felder (wie Benutzeragent, Anzahl der Threads und Tiefe) verwenden
      ihre Standardwerte, wenn sie leer gelassen werden.

4. Klicken Sie auf die Schaltfläche „Erstellen“

Schritt 3: Ausführung des Crawls
---------------------------------

1. Klicken Sie im linken Menü auf „System“ → „Scheduler“
2. Öffnen Sie den Job „Default Crawler“ und klicken Sie auf die Schaltfläche „Jetzt starten“
3. Warten Sie, bis der Crawl abgeschlossen ist (Fortschritt kann im Dashboard überprüft werden)

Schritt 4: Überprüfung der Suche
---------------------------------

1. Greifen Sie auf die Suchseite zu (http://localhost:8080/)
2. Geben Sie ein Suchwort ein
3. Überprüfen Sie, dass Suchergebnisse angezeigt werden

.. note::

   Das Crawling kann Zeit in Anspruch nehmen.
   Bei großen Websites kann es mehrere Stunden bis Tage dauern.

Weitere empfohlene Einstellungen
=================================

Bei Betrieb in Produktionsumgebungen sollten Sie auch folgende Einstellungen in Betracht ziehen.

Haupteinstellungen über Umgebungsvariablen
------------------------------------------

Einstellungen wie Portnummer, JVM-Heap-Größe und die OpenSearch-Verbindungs-URL können über Umgebungsvariablen geändert werden. Bearbeiten Sie ``bin/fess.in.sh`` für die ZIP-Version, ``/etc/sysconfig/fess`` für die RPM-Version und ``/etc/default/fess`` für die DEB-Version. Nach Änderungen ist ein Neustart von |Fess| erforderlich.

.. list-table::
   :widths: 30 25 45
   :header-rows: 1

   * - Umgebungsvariable
     - Standardwert
     - Beschreibung
   * - ``FESS_PORT``
     - ``8080``
     - Der HTTP-Port, auf dem |Fess| lauscht.
   * - ``FESS_HEAP_SIZE``
     - (nicht gesetzt)
     - JVM-Heap-Größe. Setzt denselben Wert für Minimum und Maximum. Wenn nicht gesetzt, werden mindestens ``256m`` und maximal ``2g`` verwendet (die Windows-ZIP-Version verwendet maximal ``1g``); die RPM/DEB-Version verwendet ``512m``.
   * - ``SEARCH_ENGINE_HTTP_URL``
     - ``http://localhost:9200``
     - URL des OpenSearch, zu dem eine Verbindung hergestellt wird. Bei der ZIP-Version setzt ``bin/fess.in.sh`` diesen Wert standardmäßig. Exportieren Sie die Variable oder bearbeiten Sie ``bin/fess.in.sh``, wenn OpenSearch auf einem anderen Port oder Host läuft. Die RPM/DEB-Version setzt ihn in der Paketumgebungsdatei.
   * - ``FESS_LOG_LEVEL``
     - ``warn``
     - Protokollebene von |Fess|.
   * - ``FESS_HEAP_NEWSIZE``
     - (nicht gesetzt)
     - Größe der Young Generation des JVM-Heaps (``-Xmn``), z. B. ``256m``. Wenn nicht gesetzt, entscheidet die JVM.
   * - ``FESS_TEMP_PATH``
     - ``temp`` im |Fess|-Verzeichnis (RPM/DEB-Version: ``/var/tmp/fess``)
     - Verzeichnis für temporäre Dateien, einschließlich des Arbeitsverzeichnisses des eingebetteten Tomcat. Der Benutzer, unter dem |Fess| läuft, muss darin schreiben können.
   * - ``FESS_CONF_PATH``
     - (nicht gesetzt) (RPM/DEB-Version: ``/etc/fess``)
     - Verzeichnis mit den Konfigurationsdateien. ``bin/fess`` stellt es an den Anfang des Klassenpfads und übergibt es als ``-Dfess.conf.path`` an |Fess|. Von Dateien wie ``tomcat_config.properties`` in ``lib/classes`` hat die Datei in diesem Verzeichnis Vorrang. In der ZIP-Version liest die Webanwendung jedoch zuerst die Dateien in ``app/WEB-INF/classes``; eine in diesem Verzeichnis abgelegte ``fess_config.properties`` überschreibt daher die Werte der ``fess_config.properties`` in ``app/WEB-INF/classes`` nicht (Kindprozesse wie der Crawler lesen dieses Verzeichnis vor ``WEB-INF/classes``). Ändern Sie in der ZIP-Version die Datei in ``app/WEB-INF/classes``, um ``fess_config.properties`` anzupassen. Die RPM/DEB-Version legt keine ``fess_config.properties`` in ``app/WEB-INF/classes`` ab und verwendet nur die Datei in ``/etc/fess``.
   * - ``FESS_USE_IPV4``
     - (nicht gesetzt)
     - Mit einem beliebigen nicht leeren Wert verwendet die JVM nur den IPv4-Stack (``-Djava.net.preferIPv4Stack=true``).
   * - ``FESS_USE_GC_LOGGING``
     - (nicht gesetzt)
     - Mit einem beliebigen nicht leeren Wert schreibt die JVM ihr GC-Protokoll nach ``gc-fess.log`` im Protokollverzeichnis (bis zu 5 Dateien mit je 64 MB).

.. note::

   Die Datei ``bin\fess.in.bat`` der Windows-ZIP-Version liest von diesen Umgebungsvariablen ``FESS_HEAP_SIZE``, ``FESS_HEAP_NEWSIZE``, ``FESS_USE_IPV4`` und ``FESS_USE_GC_LOGGING`` sowie die folgenden Umgebungsvariablen, die nicht in der Tabelle stehen:

   - ``FESS_MIN_MEM``, ``FESS_MAX_MEM``: Legen die minimale und die maximale Heap-Größe einzeln fest (werden ignoriert, wenn ``FESS_HEAP_SIZE`` gesetzt ist).
   - ``FESS_DIRECT_SIZE``: Obergrenze des Direct Memory (``-XX:MaxDirectMemorySize``).
   - ``FESS_DICTIONARY_PATH``: Das Wörterbuchverzeichnis von OpenSearch, passend zu dessen ``configsync.config_path``. ``dictionary/`` bezeichnet das Verzeichnis ``config\dictionary`` dieses OpenSearch und wird von ``bin\fess.in.bat`` gesetzt, wenn die Variable nicht gesetzt ist und ``opensearch\`` genau ein mit ``bin\fess-setup`` installiertes OpenSearch enthält.
   - ``FESS_PROXY_HOST``, ``FESS_PROXY_PORT``, ``FESS_NON_PROXY_HOSTS``: Proxy-Einstellungen. Wie Sie mehrere auszuschließende Hosts angeben, ist unter :doc:`../config/setup-port-network` beschrieben.
   - ``FESS_JAVA_OPTS``: ``fess.in.bat`` hängt diese JVM-Optionen hinter die bereits gesetzten Werte an.
   - ``PLAYWRIGHT_NODEJS_PATH``: Die ausführbare Node.js-Datei, die das Playwright-Plugin verwendet.
   - ``JAVA_HOME``: Erforderlich.

   ``FESS_PORT``, ``FESS_LOG_LEVEL``, ``FESS_TEMP_PATH``, ``FESS_CONF_PATH`` und ``SEARCH_ENGINE_HTTP_URL``
   werden nicht gelesen. Um die Portnummer, die Protokollebene, das temporäre Verzeichnis oder die OpenSearch-URL zu ändern, bearbeiten Sie direkt die Zeile ``-Dfess.port``, ``-Dfess.log.level``, ``-Dfess.temp.path`` bzw. ``-Dfess.search_engine.http_address`` in ``bin\fess.in.bat``.

   Bei einem mit ``bin\service.bat`` registrierten Windows-Dienst haben die Werte von ``-Dfess.port``, ``-Dfess.context.path``, ``-Dfess.log.level``, ``-Dfess.temp.path`` und ``-Dfess.log.path`` in ``FESS_PARAMS`` von ``service.bat`` Vorrang; bearbeiten Sie daher ``service.bat``. Die Heap-Größe legen Sie vor der Registrierung mit Umgebungsvariablen wie ``FESS_HEAP_SIZE`` fest. Die Einstellungen werden bei der Registrierung übernommen: Führen Sie nach einer Änderung ``bin\service.bat remove`` und ``bin\service.bat install`` aus.

Konfiguration des Mail-Servers
-------------------------------

Um Fehlermeldungen und ähnliche Nachrichten per E-Mail zu erhalten, konfigurieren Sie den SMTP-Server und die Empfängeradresse für Benachrichtigungen.

1. Geben Sie in ``fess_env_web.properties`` und ``fess_env_crawler.properties`` den SMTP-Serverhost und -port in ``mail.smtp.server.main.host.and.port`` an (Standard: ``localhost:25``). Die Dateien liegen beim ZIP-Paket in ``app/WEB-INF/classes/`` und bei den RPM/DEB-Paketen in ``/etc/fess/``. Der Web-Prozess von |Fess| liest die erste, der Crawler, der die E-Mail zum Abschluss des Crawlings sendet, die zweite; ``fess_env.properties`` wird nicht verwendet. Nach der Änderung ist ein Neustart von |Fess| erforderlich.
2. Klicken Sie in der Verwaltungsoberfläche im linken Menü auf „System“ → „Allgemein“.
3. Geben Sie die Empfänger-E-Mail-Adresse in das Feld „Benachrichtigungs-E-Mail“ ein.
4. Klicken Sie auf die Schaltfläche „Aktualisieren“.
5. Mit der Schaltfläche „Test-E-Mail senden“ können Sie überprüfen, ob E-Mails korrekt versendet werden.

Zeitzoneneinstellung
--------------------

|Fess| verwendet die Zeitzone des Servers (Betriebssystem / JVM). Es gibt keine Einstellung zur Änderung der Zeitzone in der Verwaltungsoberfläche. Um sie zu ändern, passen Sie die Zeitzoneneinstellung des Betriebssystems an oder fügen Sie die JVM-Option ``-Duser.timezone=Asia/Tokyo`` zu ``FESS_JAVA_OPTS`` in ``bin/fess.in.sh`` hinzu (unter Windows: ``bin\fess.in.bat``).

Anpassung der Protokollebene
-------------------------------

In Produktionsumgebungen kann die Protokollebene angepasst werden, um die Festplattennutzung zu reduzieren.

Die Gesamtprotokollebene von |Fess| kann mit der Umgebungsvariable ``FESS_LOG_LEVEL`` geändert werden (Standard: ``warn``). Zur detaillierten Steuerung einzelner Logger bearbeiten Sie die Konfigurationsdatei ``app/WEB-INF/classes/log4j2.xml``. Crawling, Vorschläge und die Thumbnail-Generierung laufen als separate Prozesse; konfigurieren Sie deren Protokollebenen daher separat in ``app/WEB-INF/env/{crawler,suggest,thumbnail}/resources/log4j2.xml``.

Weitere Informationen finden Sie unter :doc:`../admin/index`.

Stoppmethoden
=============

ZIP-Version
------------------

Stoppen von |Fess|
~~~~~~~~~~~~~~~~~~

Beenden Sie den Prozess mit kill::

    $ ps aux | grep fess
    $ kill <PID>

Oder stoppen Sie über die Konsole mit ``Ctrl+C`` (bei Vordergrundausführung).

Stoppen von OpenSearch::

    $ ps aux | grep opensearch
    $ kill <PID>

Unter Windows drücken Sie ``Ctrl+C`` in den Konsolen, in denen ``fess.bat`` und ``opensearch.bat`` laufen. Ist |Fess| als Windows-Dienst registriert, führen Sie ``bin\service.bat stop`` aus.

RPM/DEB-Version (chkconfig)
----------------------------

Stoppen von |Fess|::

    $ sudo service fess stop

Stoppen von OpenSearch::

    $ sudo service opensearch stop

RPM/DEB-Version (systemd)
--------------------------

Stoppen von |Fess|::

    $ sudo systemctl stop fess.service

Stoppen von OpenSearch::

    $ sudo systemctl stop opensearch.service

Docker-Version
--------------

Stoppen der Container::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop

Stoppen und Löschen der Container::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Zum Löschen auch der Volumes mit dem Befehl ``down`` fügen Sie die Option ``-v`` hinzu.
   In diesem Fall werden alle Daten gelöscht, seien Sie also vorsichtig.

Neustartmethoden
================

ZIP-Version
------------------

Stoppen Sie zuerst und starten Sie dann neu.

RPM/DEB-Version
---------------

chkconfig::

    $ sudo service fess restart

systemd::

    $ sudo systemctl restart fess.service

Docker-Version
--------------

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml restart

Fehlerbehebung
==============

Wenn es nicht startet
---------------------

1. **Überprüfen Sie, ob OpenSearch läuft**

   ::

       $ curl http://localhost:9200/

   Wenn OpenSearch nicht läuft, starten Sie zunächst OpenSearch.

2. **Überprüfen Sie Portnummer-Konflikte**

   ::

       $ sudo ss -tuln | grep 8080

   Ist net-tools installiert, liefert ``sudo netstat -tuln | grep 8080`` dieselben Informationen.

   Wenn Port 8080 bereits verwendet wird, ändern Sie die Portnummer:

   - ZIP-Version: Ändern Sie ``FESS_PORT`` in ``bin/fess.in.sh``
   - ZIP-Version (Windows): Bearbeiten Sie ``-Dfess.port=8080`` direkt in ``bin\fess.in.bat`` (bei einem Windows-Dienst bearbeiten Sie ``-Dfess.port=8080`` in ``bin\service.bat`` und registrieren den Dienst erneut)
   - RPM-Version: Ändern Sie ``FESS_PORT`` in ``/etc/sysconfig/fess``
   - DEB-Version: Ändern Sie ``FESS_PORT`` in ``/etc/default/fess``

3. **Überprüfen Sie die Protokolle**

   Identifizieren Sie das Problem anhand der Fehlermeldungen.

4. **Überprüfen Sie die Java-Version**

   ::

       $ java -version

   Vergewissern Sie sich, dass Java 21 installiert ist.

Detaillierte Fehlerbehebung finden Sie unter :doc:`troubleshooting`.

Nächste Schritte
================

Nach erfolgreichem Start von |Fess| beginnen Sie den Betrieb unter Bezugnahme auf folgende Dokumentation:

- :doc:`../admin/index` - Details zu Crawl-Konfiguration, Such-Konfiguration und Systemeinstellungen
- :doc:`security` - Sicherheitseinstellungen für Produktionsumgebungen
- :doc:`troubleshooting` - Häufige Probleme und Lösungen
- :doc:`upgrade` - Upgrade-Verfahren
- :doc:`uninstall` - Deinstallationsverfahren
