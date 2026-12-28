================================================================
Crawler-Konfiguration: Web-, Dateiserver- und Datenbank-Crawling
================================================================

Übersicht
=========

Der Crawler von |Fess| ist eine Funktion, die automatisch Inhalte von Websites, Dateisystemen usw. sammelt und im Suchindex registriert.
Mit dem Web-Crawler für die Website-Suche, dem Datei-Crawler für die Dateiserver-Suche und dem Datenspeicher-Crawler für die Suche in Datenbanken und anderen Datenquellen lässt sich mit einem einzigen |Fess| eine seitenübergreifende Volltextsuche aufbauen.
Dieser Leitfaden erläutert die grundlegenden Konzepte und Konfigurationsmethoden des Crawlers.

Informationen zum Crawling von Datenbanken und anderen Datenquellen finden Sie unter :doc:`datastore/ds-database` und :doc:`datastore/ds-overview`. Um die Relevanz über alle gecrawlten Inhalte hinweg mit hybrider (Keyword- + semantischer) Suche zu verbessern, siehe :doc:`rank-fusion`.

Grundlegende Crawler-Konzepte
=============================

Was ist ein Crawler?
--------------------

Ein Crawler ist ein Programm, das automatisch Inhalte sammelt, indem es von angegebenen URLs oder Dateipfaden ausgehend Links folgt.

Der Crawler von |Fess| hat folgende Merkmale:

- **Multi-Protokoll-Unterstützung**: HTTP/HTTPS, Dateisystem, SMB, FTP usw.
- **Geplante Ausführung**: Regelmäßiges automatisches Crawling
- **Inkrementelles Crawling**: Aktualisierung nur geänderter Inhalte
- **Parallele Verarbeitung**: Gleichzeitiges Crawling mehrerer URLs
- **Beachtung von Robots-Regeln**: Einhaltung von robots.txt

Crawler-Typen
----------------

|Fess| bietet folgende Crawler-Typen je nach Ziel.

.. list-table:: Crawler-Typen
   :header-rows: 1
   :widths: 20 40 40

   * - Typ
     - Ziel
     - Verwendungszweck
   * - **Web-Crawler**
     - Websites (HTTP/HTTPS)
     - Öffentliche Websites, Intranet-Websites
   * - **Datei-Crawler**
     - Dateisystem, SMB, FTP
     - Dateiserver, freigegebene Ordner
   * - **Datenspeicher-Crawler**
     - Datenbanken
     - RDB, CSV, JSON und andere Datenquellen

Erstellen von Crawl-Konfigurationen
===================================

Hinzufügen grundlegender Crawl-Konfigurationen
----------------------------------------------

1. **Zugriff auf Verwaltungsoberfläche**

   Öffnen Sie ``http://localhost:8080/admin`` im Browser und melden Sie sich als Administrator an.

2. **Crawler-Konfigurationsbildschirm öffnen**

   Wählen Sie im linken Menü „Crawler“ → „Web“ oder „Dateisystem“.

3. **Neue Konfiguration erstellen**

   Klicken Sie auf die Schaltfläche „Neu erstellen“.

4. **Grundinformationen eingeben**

   - **Name**: Identifikationsname der Crawl-Konfiguration (z. B. Firmen-Wiki)
   - **URL**: Start-URL für das Crawling (z. B. ``https://wiki.example.com/``)
   - **Intervall**: Zugriffsintervall pro URL in Millisekunden (z. B. 10000)
   - **Anzahl der Threads**: Anzahl paralleler Crawls (z. B. 5)
   - **Tiefe**: Hierarchietiefe für das Folgen von Links (z. B. 3)

5. **Speichern**

   Klicken Sie auf „Erstellen“, um die Konfiguration zu speichern.

Beispiele für Web-Crawler-Konfiguration
---------------------------------------

Crawling von Firmen-Intranet-Sites
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: Firmenportal
    URL: http://intranet.example.com/
    Crawl-Intervall: Einmal täglich
    Anzahl der Threads: 10
    Tiefe: leer (unbegrenzt)
    Maximale Zugriffsanzahl: 10000

Crawling öffentlicher Websites
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: Produkt-Site
    URL: https://www.example.com/products/
    Crawl-Intervall: Einmal wöchentlich
    Anzahl der Threads: 5
    Tiefe: 5
    Maximale Zugriffsanzahl: 1000

Beispiele für Datei-Crawler-Konfiguration
-----------------------------------------

Lokales Dateisystem
~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: Dokumentenordner
    URL: file:///home/share/documents/
    Crawl-Intervall: Einmal täglich
    Anzahl der Threads: 3
    Tiefe: leer (unbegrenzt)

SMB/CIFS (Windows-Dateifreigabe)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: Dateiserver
    URL: smb://fileserver.example.com/share/
    Crawl-Intervall: Einmal täglich
    Anzahl der Threads: 5
    Tiefe: leer (unbegrenzt)

.. note::
   Für einen Server, der SMB3-Verschlüsselung verlangt, siehe :ref:`crawler-smb-encryption`.

Konfiguration von Authentifizierungsinformationen
-------------------------------------------------

Für Sites oder Dateiserver, die Authentifizierung erfordern, konfigurieren Sie Authentifizierungsinformationen.

1. Wählen Sie in der Verwaltungsoberfläche „Crawler“ → „Web-Authentifizierung“ (für Dateiserver: „Datei-Authentifizierung“)
2. Klicken Sie auf „Neu erstellen“
3. Geben Sie Authentifizierungsinformationen ein:

   ::

       Hostname: wiki.example.com
       Port: 443
       Schema: Basic
       Benutzername: crawler_user
       Passwort: ********

   .. note::
      „Schema“ wird aus Basic / Digest / NTLM / Formular ausgewählt.
      Wählen Sie außerdem im Feld „Web-Konfiguration“ (bei Datei-Authentifizierung: „Datei-Crawl-Konfiguration“)
      die zugehörige Crawl-Konfiguration aus. Die Authentifizierungsdaten sind
      an eine Crawl-Konfiguration gebunden.

4. Klicken Sie auf „Erstellen“

Ausführung des Crawlings
========================

Manuelle Ausführung
-------------------

Um einen konfigurierten Crawl sofort auszuführen, starten Sie den Crawler-Job über das Menü „Scheduler“.

1. Öffnen Sie das Menü „Scheduler“
2. Wählen Sie den Job „Default Crawler“
3. Klicken Sie auf die Schaltfläche „Jetzt starten“
4. Überprüfen Sie den Job-Ausführungsstatus

.. note::
   Die Listenansicht der Crawl-Konfigurationen (Web / Dateisystem) enthält keinen individuellen
   „Starten“-Button. Crawls werden als Scheduler-Job ausgeführt.
   Der Job „Default Crawler“ verarbeitet alle aktivierten Crawl-Konfigurationen.

.. note::
   Innerhalb eines Job-Laufs werden die Crawl-Konfigurationen für Web und Dateisystem nacheinander im
   Abstand von 5 Sekunden gestartet. Die Datenspeicher-Konfigurationen werden unabhängig davon auf
   dieselbe Weise gestartet. Wie viele Konfigurationen gleichzeitig laufen dürfen, legen Sie unter
   [System > Allgemein] mit „Gleichzeitige Crawler-Konfiguration“ fest (Standard: 5); der Wert gilt für
   Web und Dateisystem zusammen sowie getrennt für Datenspeicher. Ist diese Zahl erreicht, wird die
   nächste Konfiguration erst gestartet, wenn eine laufende beendet ist. Bei vielen Konfigurationen
   dauert es daher eine Weile, bis alle laufen.

.. note::
   Ein Job-Lauf lädt für Web, Dateisystem und Datenspeicher jeweils höchstens 100
   Crawl-Konfigurationen, gezählt vom Anfang der Sortierung (normalerweise nach Name)
   (Standardwert von ``page.web.config.max.fetch.size``, ``page.file.config.max.fetch.size``
   und ``page.data.config.max.fetch.size``). Diese Werte sind keine Anzahl pro Seite, sondern
   die Obergrenze für die Gesamtzahl der geladenen Konfigurationen. Erreicht die Zahl der Konfigurationen die Obergrenze, werden die darüber hinausgehenden Konfigurationen nicht gecrawlt, und im Crawler-Protokoll ``fess-crawler.log`` wird eine WARN-Zeile ausgegeben (pro Schlüssel einmal je Crawler-Prozess). Da die Warnung bereits ausgegeben wird, sobald die Zahl der geladenen Konfigurationen der Obergrenze entspricht, erscheint sie auch bei genau 100 Konfigurationen. Beispiel: ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.`` Wenn Sie
   mehr als 100 Konfigurationen anlegen, erhöhen Sie diese Werte in ``fess_config.properties``
   (nach der Änderung ist ein Neustart von |Fess| erforderlich).

Geplante Ausführung
-------------------

Um Crawls regelmäßig auszuführen:

1. Öffnen Sie das Menü „Scheduler“
2. Wählen Sie den Job „Default Crawler“
3. Konfigurieren Sie den Zeitplanausdruck (Cron-Format)

   ::

       # Täglich um 2 Uhr morgens ausführen
       0 2 * * *

       # Jede Stunde zur vollen Stunde ausführen
       0 * * * *

       # Montag bis Freitag um 18 Uhr ausführen
       0 18 * * 1-5

4. Klicken Sie auf „Aktualisieren“

.. note::
   Der |Fess|-Scheduler verwendet cron4j-Ausdrücke mit 5 Feldern (Minute Stunde Tag Monat Wochentag).
   Es gibt kein Sekundenfeld und kein ``?`` (anders als bei Quartz).
   Der Wochentag wird als ``0`` (Sonntag) bis ``6`` (Samstag) angegeben.

Überprüfung des Crawl-Status
----------------------------

Überprüfung des Status laufender Crawls:

1. Öffnen Sie das Menü „Scheduler“
2. Überprüfen Sie laufende Jobs
3. Überprüfen Sie Details im Protokoll:

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      Der obige Pfad gilt für RPM/DEB-Paketinstallationen. Bei ZIP-Bereitstellungen befinden sich die Protokolle im Verzeichnis ``logs/``.

Grundlegende Konfigurationselemente
===================================

Beschränkung von Crawl-Zielen
-----------------------------

Beschränkung nach URL-Muster
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sie können bestimmte URL-Muster als Crawl-Ziele einschließen oder ausschließen.

**Einzuschließende URL-Muster (regulärer Ausdruck):**

::

    # Nur unter /docs/ crawlen
    https://example\.com/docs/.*

**Auszuschließende URL-Muster (regulärer Ausdruck):**

::

    # Bestimmte Verzeichnisse ausschließen
    .*/admin/.*
    .*/private/.*

    # Bestimmte Dateierweiterungen ausschließen
    .*\.(jpg|png|gif|css|js)$

Tiefenbeschränkung
~~~~~~~~~~~~~~~~~~

Beschränkung der Hierarchietiefe für das Folgen von Links:

- **0**: Nur Start-URL
- **1**: Start-URL und von dort verlinkte Seiten
- **leer (nicht gesetzt)**: Unbegrenzt (allen Links folgen)

.. note::
   Das Feld „Tiefe“ der Verwaltungsoberfläche akzeptiert nur ganze Zahlen >= 0.
   Für unbegrenztes Crawling lassen Sie das Feld leer (intern als ``-1`` behandelt, was unbegrenzt bedeutet).

Maximale Zugriffsanzahl
~~~~~~~~~~~~~~~~~~~~~~~

Obergrenze für die Anzahl zu crawlender Seiten:

::

    Maximale Zugriffsanzahl: 1000

Stoppt nach dem Crawling von 1000 Seiten. Wird das Feld leer gelassen, ist die Anzahl unbegrenzt (keine Obergrenze).

Anzahl paralleler Crawls (Thread-Anzahl)
----------------------------------------

Gibt die Anzahl gleichzeitig zu crawlender URLs an.

.. list-table:: Empfohlene Thread-Anzahl
   :header-rows: 1
   :widths: 40 30 30

   * - Umgebung
     - Empfohlener Wert
     - Beschreibung
   * - Kleine Site (~10.000 Seiten)
     - 3–5
     - Last auf Zielserver begrenzen
   * - Mittlere Site (10.000–100.000 Seiten)
     - 5–10
     - Ausgewogene Einstellung
   * - Große Site (über 100.000 Seiten)
     - 10–20
     - Schnelles Crawling erforderlich
   * - Dateiserver
     - 3–5
     - Datei-I/O-Last berücksichtigen

.. warning::
   Zu hohe Thread-Anzahlen belasten den Zielserver übermäßig.
   Konfigurieren Sie angemessene Werte.

.. note::
   Der Standard-Thread-Wert bei Neuerstellung beträgt ``1`` (Web-Crawler) bzw. ``5`` (Datei-Crawler).
   Das Standard-Anforderungsintervall (Intervall) beträgt ``10000`` ms (Web-Crawler) bzw. ``1000`` ms (Datei-Crawler).

   Jeder Thread wartet nach der Verarbeitung einer URL das Intervall ab. Mit den Standardwerten
   des Web-Crawlers (ein Thread, 10000 ms) lassen sich daher höchstens etwa 360 URLs pro
   Stunde verarbeiten. Wenn Sie eine Site mit mehreren tausend Seiten oder mehr crawlen,
   erhöhen Sie unter Berücksichtigung der Last auf dem Zielserver die Thread-Anzahl oder
   verkürzen Sie das Intervall.

Crawl-Intervall
---------------

Gibt die Häufigkeit der Crawl-Ausführung an.

::

    # Zeitangabe
    Crawl-Intervall: 3600000  # Millisekunden (1 Stunde)

    # Oder im Scheduler konfigurieren
    0 2 * * *  # Täglich um 2 Uhr morgens

Crawl-Reihenfolge
-----------------

Durch Setzen von ``config.crawl.order`` in den Konfigurationsparametern einer Crawl-Konfiguration
wird die Reihenfolge geändert, in der URLs aus der Warteschlange entnommen werden. Der Wert
ist einer der folgenden Komponentennamen.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Wert
     - Abrufreihenfolge
   * - ``sequentialUrlQueueOrder``
     - Nach absteigendem Gewicht, dann nach Entdeckungsreihenfolge (Standard)
   * - ``randomUrlQueueOrder``
     - Zufällig, mit einem pro Sitzung festen Seed
   * - ``depthFirstUrlQueueOrder``
     - Tiefste URLs zuerst
   * - ``newestFirstUrlQueueOrder``
     - Zuletzt entdeckte URLs zuerst
   * - ``weightFirstUrlQueueOrder``
     - Nur nach absteigendem Gewicht; Gleichstände überlässt sie der Suchmaschine

Die Gewichte sind standardmäßig einheitlich, sofern kein benutzerdefinierter
``UrlQueueWeigher`` installiert ist; alle Einträge sind dann gleichauf und
``sequentialUrlQueueOrder`` sortiert in der Praxis nach Entdeckungsreihenfolge. Das Gewicht ist
ihr primärer Sortierschlüssel, sodass ein Weigher die Abrufreihenfolge ändert, ohne dass
``config.crawl.order`` überhaupt gesetzt werden muss. ``weightFirstUrlQueueOrder``
unterscheidet sich nur bei Einträgen mit gleichem Gewicht: Sie ist für einen großen,
gewichteten Rückstand gedacht, bei dem allein das Gewicht entscheiden soll.

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder`` ist keine strikte Tiefensuche. Der Crawler ruft einen Stapel von
URLs ab und arbeitet ihn vollständig ab, bevor er den nächsten abruft. Tiefere URLs, die
während der Abarbeitung gefunden werden, warten daher auf den nächsten Stapel. Bei einem
Crawl, dessen gesamte Warteschlange in einen Stapel passt, wird daher unabhängig von der
gewählten Reihenfolge Ebene für Ebene abgearbeitet.

Ein nicht auflösbarer Komponentenname wird als Warnung protokolliert, und die
Standardreihenfolge wird verwendet.

.. note::
   Die Werte ``config.crawl.order=sequential`` und ``config.crawl.order=random`` aus früheren Versionen funktionieren weiterhin.

Groß-/Kleinschreibung in URLs
-----------------------------

Manche Server liefern dieselbe Seite für URLs, die sich nur in der Groß-/Kleinschreibung unterscheiden, etwa ``/Docs/Index.html`` und ``/docs/index.html``. Standardmäßig behandelt |Fess| diese als verschiedene URLs und indexiert jede als eigenes Dokument.

Ab 15.11 behandelt |Fess| sie als eine URL, wenn Sie in den „Konfigurationsparametern“ einer Web- oder Datei-Crawl-Konfiguration Folgendes angeben:

::

    config.url.ignore.case=true

Der Standardwert ist ``false``. Bei ``true`` wandelt |Fess| Schema, Host und Pfad jeder URL, die in die Crawl-Warteschlange gelangt, in Kleinbuchstaben um: Start-URLs (Pfade), Links in Seiten, Unterelemente von Verzeichnissen und Weiterleitungsziele. Varianten einer URL werden so zu einer URL und damit zu einem Dokument zusammengeführt. Benutzerinformationen, Query-String und Fragment bleiben unverändert. Die Regeln ``Allow:`` und ``Disallow:`` der robots.txt werden für diese Crawl-Konfiguration ebenfalls ohne Beachtung der Groß-/Kleinschreibung verglichen.

.. warning::
   Aktivieren Sie die Option nur für Server, die URLs ohne Beachtung der Groß-/Kleinschreibung behandeln, etwa Windows-Dateifreigaben oder IIS. Auf einem Server, der die Schreibweise unterscheidet, existiert die in Kleinbuchstaben umgewandelte URL möglicherweise nicht und kann nicht abgerufen werden.

Beachten Sie Folgendes:

- URL-Filter (einzuschließende/auszuschließende URLs), Pfadzuordnung, reguläre Ausdrücke von Labels und das Feld ``url`` erhalten die in Kleinbuchstaben umgewandelte URL. Schreiben Sie die Muster in Kleinbuchstaben.
- Prozentcodierte Nicht-ASCII-Zeichen werden nicht umgewandelt. URLs mit ``s3:`` und ``gcs:`` bleiben unverändert, da Objektschlüssel zwischen Groß- und Kleinschreibung unterscheiden.
- Dokumente, die bereits unter URLs in gemischter Schreibweise indexiert sind, werden nicht umgewandelt. Löschen Sie sie auf der Suchseite (Systeminformationen > Suche) der Verwaltungsoberfläche und crawlen Sie erneut.
- Datenspeicher-Crawls sind nicht abgedeckt. Um die ``url`` eines Datenspeicher-Crawls umzuwandeln, verwenden Sie das Skript der Datenspeicher-Konfiguration.

Konfiguration der Dateigröße
============================

Sie können die Obergrenze für zu crawlende Dateigrößen konfigurieren.

Obergrenze für abzurufende Dateigrößen
--------------------------------------

Fügen Sie Folgendes zu den „Konfigurationsparametern“ der Crawler-Konfiguration hinzu:

::

    client.maxContentLength=10485760

Ruft den Inhalt von Dateien bis zu 10 MB ab. Standardmäßig keine Beschränkung; die Obergrenzen des nächsten Abschnitts gelten jedoch ebenfalls.

.. note::
   Beim Crawling großer Dateien passen Sie auch die Speichereinstellungen an.
   Details siehe :doc:`setup-memory`.

Obergrenze für zu indizierende Dateigrößen
------------------------------------------

Sie können Obergrenzen für zu indizierende Größen nach Dateityp festlegen.

**Standardwerte:**

- HTML-Dateien: 2,5 MB
- Andere Dateien: 10 MB

Um sie zu ändern, setzen Sie die folgenden Schlüssel in ``fess_config.properties``. Beide sind standardmäßig leer; dann gelten die Werte aus ``app/WEB-INF/classes/crawler/contentlength.xml``, sodass Sie diese Datei nicht bearbeiten müssen.

- ``crawler.document.max.content.length``: maximale Größe einer Datei oder Seite in Byte (leer: 10485760). Ein MIME-Typ mit eigenem Eintrag, etwa ``text/html`` (2621440), behält diesen.
- ``crawler.document.max.content.length.mimetypes``: maximale Größe in Byte je MIME-Typ, ein ``mimetype=bytes`` pro Zeile. Diese Werte haben Vorrang vor den Einträgen in ``contentlength.xml``.

**Anpassungsbeispiel (allgemein 20 MB, für HTML 5 MB und für PDF 50 MB):**

::

    crawler.document.max.content.length=20971520
    crawler.document.max.content.length.mimetypes=\
    text/html=5242880\n\
    application/pdf=52428800

.. note::
   Die beiden Schlüssel liest die Klasse ``org.codelibs.fess.crawler.helper.FessContentLengthHelper``, die die ``contentlength.xml`` von |Fess| für ``contentLengthHelper`` angibt. Wenn Sie eine eigene Kopie der Datei mit ``ContentLengthHelper`` verwenden, werden die Schlüssel ignoriert.

.. warning::
   Bei größeren Dateigrößen erhöhen Sie auch die Crawler-Speichereinstellungen.

.. note::
   Überschreitet der extrahierte Text eines Dokuments etwa 37 MB (z. B. sehr große Excel-Dateien), kürzen die Standardlimits den Text oder überspringen das Dokument.
   Wie Sie die Limits erhöhen, steht unter `Limit für sehr großen extrahierten Text erhöhen`_. Die Einstellung ist eine JVM-Systemeigenschaft von OpenSearch und keine Einstellung von ``opensearch.yml``.

Dateien über der maximalen Größe
--------------------------------

Ein Web- oder Datei-Crawl indexiert eine Datei oder Seite, die eine maximale Größe überschreitet, ohne ihren Inhalt und mit ihren Berechtigungen, sodass sie über ihren Namen gefunden werden kann. Er schreibt eine Warnung (``The content is over the maximum length``) in das Crawler-Log und zeichnet keine Fehler-URL auf. Um solche Dateien stattdessen als Fehler-URLs aufzuzeichnen und nicht zu indexieren, setzen Sie den folgenden Schlüssel in ``fess_config.properties``:

::

    crawler.ignore.max.content.length.exception=false

- Eine Sitemap über der maximalen Größe ist bei beiden Werten ein Fehler. Datenspeicher-Crawls verwenden diesen Schlüssel nicht.
- Ein ohne Inhalt indexiertes Dokument wird erst wieder gelesen, wenn sich die Datei ändert. Nachdem Sie eine Obergrenze erhöht haben, führen Sie einmal einen Crawl aus, bei dem „Letzte Änderung prüfen“ auf dem Bildschirm „Allgemein“ deaktiviert ist.

Limit für sehr großen extrahierten Text erhöhen
===============================================

Überblick
---------

OpenSearch kann eine Zeichenfolge von mehr als 50.000.000 Zeichen in einem JSON-Dokument nicht lesen.
Der Crawler speichert den extrahierten Text eines Dokuments als Base64-Zeichenfolge (4/3-mal so groß wie der Text in UTF-8) im Crawl-Datenindex,
sodass ein extrahierter Text von etwa 37 MB oder mehr (z. B. eine sehr große Excel-Datei) das Limit erreicht.
Ein Text mit Multibyte-Zeichen belegt in UTF-8 3 Bytes pro Zeichen und erreicht das Limit daher mit weniger Zeichen.

Standardmäßig arbeitet |Fess| innerhalb des Limits:

- Der Tika-Extraktor (Office-Dokumente, Archive und Text) kürzt den extrahierten Text bei 36.000.000 Bytes in UTF-8 (``crawler.document.tika.max.text.bytes``). Der Text bis dahin wird indexiert, und eine Warnung wird protokolliert.
- Ein Web- oder Datei-Crawl speichert keine Crawl-Daten über 37.000.000 Bytes (``crawler.data.max.bytes``). Eine Warnung wird protokolliert, und das Dokument wird nicht indexiert.
- Sind bereits Crawl-Daten gespeichert, die OpenSearch nicht lesen kann, löscht der Index-Updater sie mit einer Warnung, damit ein einzelnes Dokument den Crawl nicht anhält.

Limit erhöhen
-------------

Um größere Texte zu indexieren, erhöhen Sie die folgenden vier Einstellungen gemeinsam. Die Beispiele setzen das Limit auf 100 MB (104857600).

1. **OpenSearch**: Fügen Sie die folgende Zeile zu ``config/jvm.options`` von OpenSearch (oder zur Umgebungsvariable ``OPENSEARCH_JAVA_OPTS``, z. B. in der Compose-Datei des Containers) hinzu und starten Sie alle OpenSearch-Knoten neu. Es ist eine JVM-Systemeigenschaft; in ``opensearch.yml`` geschrieben, verhindert sie den Start von OpenSearch (``unknown setting``).

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **Crawler-Prozess**: Der Crawler liest die Daten ebenfalls wieder ein; fügen Sie daher dieselbe Option zu ``jvm.crawler.options`` in ``fess_config.properties`` hinzu (siehe :doc:`setup-memory`). Behalten Sie die übrigen Standardoptionen des Wertes bei und erhöhen Sie auch ``-Xmx``.

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``crawler.data.max.bytes``: Setzen Sie den Schlüssel in ``fess_config.properties``.

   ::

       crawler.data.max.bytes=74000000

4. ``crawler.document.tika.max.text.bytes``: Setzen Sie den Schlüssel ebenfalls in ``fess_config.properties``. Zum Beispiel kann eine sehr große Excel-Datei auch als Zip-Bombe eingestuft werden, also als Text mit mehr als 10.000.000 Zeichen, der mehr als doppelt so groß wie die Datei ist (siehe :doc:`crawler-advanced`); von ihrem Text werden dann nur die ersten 1.000.000 Zeichen indexiert. Erhöhen Sie daher auch ``crawler.document.tika.max.compression.ratio`` (Standard: ``2``).

   ::

       crawler.document.tika.max.text.bytes=72000000
       crawler.document.tika.max.compression.ratio=100

Zu wählende Werte
-----------------

Base64 macht aus n Bytes 4 * ceil(n / 3) Zeichen. Halten Sie daher folgende Reihenfolge ein:

``crawler.document.tika.max.text.bytes`` < ``crawler.data.max.bytes`` <= (Wert von ``opensearch.xcontent.string.length.max``) * 3/4

Im Beispiel mit 100 MB ist 104857600 * 3/4 = 78.643.200; mit ``crawler.data.max.bytes`` 74.000.000 und ``crawler.document.tika.max.text.bytes`` 72.000.000 bleibt Platz für die Metadaten.
Der Wert von ``opensearch.xcontent.string.length.max`` ist eine ganze Zahl bis 2.147.483.647.

.. warning::
   OpenSearch hält bei jedem Parsen eines solchen Dokuments eine Zeichenfolge in der Größe des Limits im Speicher, und der Crawler tut dasselbe. Erhöhen Sie daher auch den Heap von OpenSearch und des Crawlers.
   Beim Indexieren des Dokuments gilt dasselbe Limit, der indexierte extrahierte Text muss also ebenfalls hineinpassen.
   Die Obergrenze der Größe der zu crawlenden Datei ist eine eigene Einstellung (siehe `Obergrenze für zu indizierende Dateigrößen`_).

Längenbeschränkung für Wörter
=============================

Übersicht
---------

Lange Zeichenfolgen nur aus alphanumerischen Zeichen oder aufeinanderfolgende Symbole verursachen Indexgrößen-Zunahme und Leistungsverschlechterung.
Daher setzt |Fess| standardmäßig folgende Beschränkungen:

- **Aufeinanderfolgende alphanumerische Zeichen**: Bis zu 20 Zeichen
- **Aufeinanderfolgende Symbole**: Bis zu 10 Zeichen

Konfigurationsmethode
---------------------

Bearbeiten Sie ``fess_config.properties``.

**Standardkonfiguration:**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**Beispiel: Lockerung der Beschränkung**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   Von einer Folge aus ASCII-Buchstaben und -Ziffern, die länger als der Grenzwert ist, werden nur die ersten Zeichen bis zum Grenzwert indexiert.
   Mit dem Standardwert ``20`` kann die Suche nach einem vollständigen Wort mit 34 Zeichen daher zum Beispiel ohne Treffer bleiben.
   Wenn Sie nach langen alphanumerischen Zeichenfolgen als Ganzes suchen müssen (z. B. Seriennummern, Tokens, lange zusammengesetzte Wörter, lange Klassennamen),
   erhöhen Sie diesen Wert und führen Sie den Crawl erneut aus. Beachten Sie jedoch, dass die Indexgröße zunimmt.

Proxy-Konfiguration
===================

Übersicht
---------

Beim Crawling externer Sites aus einem Intranet kann die Verbindung durch eine Firewall blockiert werden.
In diesem Fall crawlen Sie über einen Proxy-Server.

Konfigurationsmethode
---------------------

Fügen Sie in der Verwaltungsoberfläche in der Crawl-Konfiguration unter „Konfigurationsparameter“ Folgendes hinzu.

**Grundlegende Proxy-Konfiguration:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**Proxy mit Authentifizierung:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**SOCKS5-Proxy (ab 15.10):**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- Setzen Sie sowohl ``client.socksProxyHost`` als auch ``client.socksProxyPort``. Ist nur einer der beiden Werte gesetzt, verbindet sich der Crawler direkt ohne Proxy.
- Der SOCKS-Proxy wird ohne Authentifizierung verwendet.
- Der Crawler löst den Hostnamen der Site selbst auf und übergibt dem Proxy eine IP-Adresse. Ein Hostname, der nur auf der Proxy-Seite aufgelöst werden kann, führt daher zu einem Verbindungsfehler.
- Die Einstellung gilt für den Standard-HTTP-Client (HttpClient 5). 15.9 und früher ignorieren diese Schlüssel und verbinden sich direkt.

**Bestimmte Hosts vom Proxy ausschließen:**

Hosts, die vom Proxy ausgeschlossen werden sollen, werden nicht in den Konfigurationsparametern der Crawl-Konfiguration, sondern über JVM-Systemeigenschaften konfiguriert.
Setzen Sie unter Linux / macOS die Umgebungsvariable ``FESS_NON_PROXY_HOSTS``, zum Beispiel in ``fess.in.sh``.

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

Fügen Sie unter Windows die folgende Zeile am Ende von ``bin\fess.in.bat`` hinzu. Der Wert enthält ``|``, setzen Sie ihn daher in Anführungszeichen.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|127.0.0.1|*.example.com"

Wenn Sie |Fess| als Windows-Dienst betreiben, registrieren Sie den Dienst nach der Änderung mit ``bin\service.bat remove`` und ``bin\service.bat install`` neu.

Proxy gemeinsam für alle Crawl-Konfigurationen
----------------------------------------------

Wenn kein Proxy in einer einzelnen Crawl-Konfiguration angegeben ist, wird ein gemeinsamer
Crawler-Proxy aus ``fess_config.properties`` verwendet:

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

Diese Einstellung gilt für alle Crawl-Konfigurationen, die keinen eigenen Proxy festlegen
(wenn ``client.proxyHost`` / ``client.proxyPort`` in einer Crawl-Konfiguration gesetzt sind,
haben diese Werte Vorrang).

Systemweite Proxy-Konfiguration (JVM)
--------------------------------------

Um nicht nur den Crawler, sondern den gesamten HTTP-Verkehr von |Fess|
(Crawler, SSO, LLM-Integration usw.) über einen Proxy zu leiten,
setzen Sie folgende Umgebungsvariablen in ``fess.in.sh`` (Linux/Mac) bzw. ``fess.in.bat`` (Windows).
Diese werden in JVM-Systemeigenschaften (``-Dhttp.proxyHost`` usw.) umgewandelt:

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

Unter Windows verwenden Sie ``set`` statt ``export``. Wenn Sie sie in das Startskript schreiben, fügen Sie sie vor dem Teil ein, der den Proxy einrichtet.

.. code-block:: bat

    set FESS_PROXY_HOST=proxy.example.com
    set FESS_PROXY_PORT=8080

Wie Sie unter Windows Hosts angeben, die vom Proxy ausgeschlossen werden sollen, ist oben unter „Bestimmte Hosts vom Proxy ausschließen“ beschrieben.

.. note::
   ``FESS_PROXY_HOST`` / ``FESS_PROXY_PORT`` gelten sowohl für HTTP als auch für HTTPS.
   Die Shell-Umgebungsvariablen ``http_proxy`` / ``https_proxy`` / ``no_proxy`` werden von der JVM
   nicht ausgewertet und haben daher keine Wirkung.

Konfiguration von robots.txt
============================

Übersicht
---------

robots.txt ist eine Datei, die Crawlern anweist, ob das Crawling erlaubt ist.
|Fess| befolgt standardmäßig robots.txt.
Neben den Regeln ``Allow:`` und ``Disallow:`` beachtet es die Zeile ``Crawl-delay`` und ab 15.10 auch die Zeilen ``Request-rate`` und ``Visit-time``; siehe :doc:`rate-limiting`.

Konfigurationsmethode
---------------------

Um robots.txt zu ignorieren, bearbeiten Sie ``fess_config.properties``.

::

    crawler.ignore.robots.txt=true

Der Standardwert dieses Eintrags ist ``false``: |Fess| hält sich an robots.txt.
Mit ``true`` wird robots.txt ignoriert.

.. warning::
   Beim Crawling externer Sites befolgen Sie robots.txt.
   Das Ignorieren kann übermäßige Last auf Server ausüben oder gegen Nutzungsbedingungen verstoßen.

Robots-Meta-Tag und X-Robots-Tag-Header
---------------------------------------

|Fess| befolgt auch die Robots-Direktiven einer Seite, die im Robots-Meta-Tag einer HTML-Seite (``<meta name="robots" content="noindex">``) oder im Antwort-Header ``X-Robots-Tag`` angegeben sind:

- ``noindex``: Das Dokument wird nicht indexiert.
- ``nofollow``: Den Links der Seite wird nicht gefolgt.
- ``none``: Entspricht ``noindex`` und ``nofollow``.

Bei einer HTML-Seite werden das Meta-Tag und der Header gelesen. Ein Dokument, das kein HTML ist, etwa eine PDF- oder Office-Datei, hat kein Meta-Tag; ab 15.10 wird es nicht indexiert, wenn sein ``X-Robots-Tag``-Header ``noindex`` oder ``none`` angibt.

Der Wert wird Direktive für Direktive gelesen:

- Trennen Sie Direktiven durch Kommas, etwa ``noindex, nofollow``. Jede Direktive wird als Ganzes verglichen, ohne Rücksicht auf Groß- und Kleinschreibung und auf Leerzeichen davor und danach. Eine Direktive mit Wert wie ``max-image-preview:none`` oder ``unavailable_after: ...`` gilt daher nicht als ``none`` oder ``noindex``.
- Ein Wert, der mit einem Namen und einem Doppelpunkt beginnt, etwa ``googlebot: noindex``, ist eine Regel für einen bestimmten Crawler, und der ganze Wert wird ignoriert. Auch eine Regel, die |Fess| beim Namen nennt, wird nicht gelesen; schreiben Sie die Direktiven ohne Namen.
- Bei einer HTML-Seite werden auch nur durch Leerzeichen getrennte Direktiven (``noindex nofollow``) gelesen.

Ein Dokument, das indexiert wurde, bevor die Seite darum bat, nicht indexiert zu werden, wird beim Crawl nicht gelöscht. Um es aus den Suchergebnissen zu entfernen, löschen Sie es in der Suchliste (Verwaltungsoberfläche).

Um das Robots-Meta-Tag und den Header ``X-Robots-Tag`` zu ignorieren, setzen Sie in ``fess_config.properties`` folgende Eigenschaft (Standard: ``false``):

::

    crawler.ignore.robots.tags=true

Um sie nur in einer Crawl-Konfiguration zu ignorieren, fügen Sie ihren „Konfigurationsparameter“ ``config.ignore.robots.tags=true`` hinzu. Dieser Wert hat Vorrang vor der Eigenschaft: Mit ``config.ignore.robots.tags=false`` befolgt diese Konfiguration die Direktiven, auch wenn die Eigenschaft ``true`` ist.

Konfiguration des User-Agent
============================

Sie können den User-Agent des Crawlers ändern.

Für den Web-Crawler
-------------------

Der Web-Crawler verfügt über ein dediziertes Feld „User Agent“ in der Bearbeitungsmaske der Crawl-Konfiguration.
Tragen Sie dort den gewünschten User-Agent-String ein:

::

    User Agent: MyCompanyCrawler/1.0

.. note::
   Bei Web-Crawl-Konfigurationen wird der Wert von ``client.userAgent`` in den Konfigurationsparametern
   durch das dedizierte Feld „User Agent“ überschrieben.
   Verwenden Sie für den Web-Crawler stets das dedizierte Feld.

Für den Datei-Crawler und andere
---------------------------------

Crawler ohne dediziertes User-Agent-Feld konfigurieren Sie über die „Konfigurationsparameter“
der Crawl-Konfiguration:

::

    client.userAgent=MyCompanyCrawler/1.0

Codierungs-Konfiguration
========================

Codierung von Crawl-Daten
--------------------------------

Konfigurieren Sie in ``fess_config.properties``:

::

    crawler.crawling.data.encoding=UTF-8

Codierung von Dateinamen
----------------------------

Codierung von Dateinamen im Dateisystem:

::

    crawler.document.file.name.encoding=

Erkennung der Zeichencodierung von Dokumenten
---------------------------------------------

**HTML (Web-Crawling):**

Enthält ein ``<meta>``-Element der Seite eine Angabe der Zeichencodierung (``charset``), wird diese verwendet. Das ``<meta>``-Element wird in den ersten 2048 Bytes der Seite gesucht (Standardwert).
Fehlt eine ``<meta>``-Angabe, wird die Zeichencodierung anhand der Anfangsbytes ermittelt, wobei das ``charset`` im HTTP-``Content-Type`` als Anhaltspunkt dient.
Das ``charset`` im ``Content-Type`` wird nicht übernommen, wenn es den Bytes widerspricht.

Die ``<meta>``-Angabe hat Vorrang vor der BOM. Widersprechen sich beide, etwa bei einer Seite mit UTF-8-BOM, in der ein ``<meta>`` mit Shift_JIS steht,
wird mit der Zeichencodierung des ``<meta>`` gelesen, und der Text wird fehlerhaft dargestellt. Passen Sie das ``<meta>`` an die tatsächliche Zeichencodierung an.

**Markdown:**

Bei Markdown (``.md``) wird die Zeichencodierung nicht erkannt. Ist eine BOM (UTF-8, UTF-16, UTF-32) vorhanden, wird ihr gefolgt; andernfalls wird mit
``encoding`` von ``markdownExtractor`` gelesen (Standard ist ``UTF-8``). Markdown in einer anderen Codierung als UTF-8, etwa Shift_JIS oder EUC-JP,
wird daher fehlerhaft dargestellt, wenn ``encoding`` nicht gesetzt ist (eine ``.txt``-Datei mit demselben Inhalt wird erkannt und lesbar). ``encoding`` legen Sie fest, indem Sie
``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml`` mit dem folgenden Inhalt anlegen.

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
            "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
            <include path="crawler/container.xml" />
            <component name="markdownExtractor"
                    class="org.codelibs.fess.crawler.extractor.impl.MarkdownExtractor">
                    <property name="encoding">Shift_JIS</property>
            </component>
    </components>

``encoding`` gilt mit demselben Wert für alle Markdown-Dateien. Liegen Markdown-Dateien in unterschiedlichen Zeichencodierungen vor, vereinheitlichen Sie sie auf UTF-8.

Fehlersuche beim Crawling
================================

Crawling startet nicht
----------------------

**Überprüfungspunkte:**

1. Überprüfen Sie, ob der Scheduler aktiviert ist

   - Überprüfen Sie im Menü „Scheduler“, ob der Job „Default Crawler“ aktiviert ist

2. Überprüfen Sie, ob die Crawl-Konfiguration aktiviert ist

   - Überprüfen Sie in der Crawl-Konfigurationsliste, ob die Zielkonfiguration aktiviert ist

3. Überprüfen Sie Protokolle

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

Crawling stoppt mittendrin
--------------------------

**Mögliche Ursachen:**

1. **Speichermangel**

   - Überprüfen Sie ``fess-crawler.log`` auf ``OutOfMemoryError``
   - Erhöhen Sie den Crawler-Speicher (Details siehe :doc:`setup-memory`)

2. **Netzwerkfehler**

   - Passen Sie Timeouts über die Konfigurationsparameter an:

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` ist der Timeout für den Verbindungsaufbau,
     ``client.soTimeout`` der Timeout für den Datenempfang; beide Angaben in Millisekunden.

3. **Fehler im Crawl-Ziel**

   - Überprüfen Sie, ob viele 404-Fehler auftreten
   - Überprüfen Sie Fehlerdetails im Protokoll

Bestimmte Seiten werden nicht gecrawlt
--------------------------------------

**Überprüfungspunkte:**

1. **URL-Muster überprüfen**

   - Überprüfen Sie, ob die URL dem Ausschlussmuster entspricht

2. **robots.txt überprüfen**

   - Überprüfen Sie ``/robots.txt`` der Ziel-Site

3. **Authentifizierung überprüfen**

   - Bei Seiten, die eine Authentifizierung erfordern, überprüfen Sie die Authentifizierungseinstellungen

4. **Tiefenbeschränkung**

   - Überprüfen Sie, ob die Hierarchietiefe der Links die Tiefenbeschränkung überschreitet

5. **Maximale Zugriffsanzahl**

   - Überprüfen Sie, ob die maximale Zugriffsanzahl erreicht wurde

Crawling ist langsam
--------------------

**Gegenmaßnahmen:**

1. **Thread-Anzahl erhöhen**

   - Erhöhen Sie die Anzahl paralleler Crawls (beachten Sie jedoch die Last auf dem Zielserver)

2. **Unnötige URLs ausschließen**

   - Fügen Sie Bilder, CSS-Dateien usw. zu Ausschlussmustern hinzu

3. **Timeout-Einstellungen anpassen**

   - Bei langsamen Sites verkürzen Sie die Timeouts

4. **Crawler-Speicher erhöhen**

   - Details siehe :doc:`setup-memory`

Best Practices
==================

Empfehlungen für Crawl-Konfiguration
------------------------------------

1. **Angemessene Thread-Anzahl konfigurieren**

   Konfigurieren Sie eine angemessene Thread-Anzahl, um den Zielserver nicht übermäßig zu belasten.

2. **URL-Muster optimieren**

   Durch Ausschluss unnötiger Dateien (Bilder, CSS, JavaScript usw.)
   verkürzen Sie die Crawl-Zeit und verbessern die Indexqualität.

3. **Tiefenbeschränkung konfigurieren**

   Konfigurieren Sie eine angemessene Tiefe entsprechend der Site-Struktur.
   Lassen Sie die Tiefe nur dann leer (unbegrenzt), wenn Sie die gesamte Site crawlen.

4. **Maximale Zugriffsanzahl konfigurieren**

   Legen Sie eine Obergrenze fest, um unerwartetes Crawling großer Seitenmengen zu vermeiden.

5. **Crawl-Intervall anpassen**

   Konfigurieren Sie ein angemessenes Intervall entsprechend der Aktualisierungshäufigkeit.

   - Häufig aktualisierte Sites: Jede Stunde bis alle paar Stunden
   - Selten aktualisierte Sites: Täglich bis wöchentlich

Empfehlungen für Zeitplankonfiguration
--------------------------------------

1. **Nächtliche Ausführung**

   Führen Sie zu Zeiten niedriger Serverlast aus (z. B. 2 Uhr nachts).

2. **Vermeidung doppelter Ausführung**

   Konfigurieren Sie, dass der nächste Crawl erst nach Abschluss des vorherigen startet.

3. **Benachrichtigung bei Fehlern**

   Konfigurieren Sie E-Mail-Benachrichtigung bei Crawl-Fehlern.

Referenzinformationen
=====================

- :doc:`crawler-advanced` - Erweiterte Crawler-Konfiguration
- :doc:`crawler-thumbnail` - Thumbnail-Konfiguration
- :doc:`setup-memory` - Speicherkonfiguration
- :doc:`admin-logging` - Protokollkonfiguration
- :doc:`datastore/ds-overview` - Übersicht Datenspeicher-Crawling (Datenbanken und andere Datenquellen)
- :doc:`datastore/ds-database` - Datenbank-Crawling-Konfiguration
- :doc:`rank-fusion` - Hybride Suche und Rank Fusion
- :doc:`../admin/webconfig-guide`
- :doc:`../admin/fileconfig-guide`
- :doc:`../admin/dataconfig-guide`
- :doc:`datastore/index`
- :doc:`search-basic`
