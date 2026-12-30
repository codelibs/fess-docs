================================
Erweiterte Crawler-Konfiguration
================================

Übersicht
=========

Dieser Leitfaden beschreibt erweiterte Konfigurationen für den |Fess|-Crawler.
Für grundlegende Crawler-Konfigurationen siehe :doc:`crawler-basic`.

.. warning::
   Die Einstellungen auf dieser Seite können systemweite Auswirkungen haben.
   Testen Sie Konfigurationsänderungen gründlich, bevor Sie sie in Produktionsumgebungen anwenden.

Allgemeine Konfiguration
========================

Speicherort der Konfigurationsdateien
-------------------------------------

Erweiterte Crawler-Konfigurationen werden in folgenden Dateien vorgenommen:

- **Hauptkonfiguration**: ``/etc/fess/fess_config.properties`` (oder ``app/WEB-INF/classes/fess_config.properties``)
- **Inhaltslängen-Konfiguration**: ``app/WEB-INF/classes/crawler/contentlength.xml``
- **Komponenten-Konfiguration**: ``app/WEB-INF/classes/crawler/container.xml``

.. _config-env-override:

Einstellungen überschreiben (JVM-Optionen und Umgebungsvariablen)
-----------------------------------------------------------------

Eine Einstellung aus ``fess_config.properties`` kann beim Start mit einer JVM-Option oder einer Umgebungsvariablen überschrieben werden, ohne die Datei zu bearbeiten. Eine Einstellung aus ``system.properties`` kann auf dieselbe Weise übergeben werden.

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Ziel
     - JVM-Option
     - Umgebungsvariable
   * - Ein Schlüssel aus ``fess_config.properties``
     - ``-Dfess.config.<key>=value``
     - ``FESS_CONFIG_<KEY>``
   * - Ein Schlüssel aus ``system.properties``
     - ``-Dfess.system.<key>=value``
     - ``FESS_SYSTEM_<KEY>``
   * - Ein Schlüssel ``tomcat.<name>`` aus ``tomcat_config.properties``
     - ``-Dfess.tomcat.<name>=value``
     - ``FESS_TOMCAT_<NAME>``

Der Name der Variablen besteht aus dem Präfix (``FESS_CONFIG_`` oder ``FESS_SYSTEM_``), gefolgt vom Schlüssel in Großbuchstaben, wobei jedes Zeichen, das weder Buchstabe noch Ziffer ist, durch ``_`` ersetzt wird. Beispielsweise wird ``http.proxy.password`` zu ``FESS_CONFIG_HTTP_PROXY_PASSWORD``, ``rag.llm.gemini.api.key`` zu ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` und ``rag.llm.name`` zu ``FESS_SYSTEM_RAG_LLM_NAME``.

- Ein Schlüssel aus ``fess_config.properties`` wird in dieser Reihenfolge gelesen: ``-D``-Option, Umgebungsvariable, ``fess_config.properties``, danach der mit |Fess| ausgelieferte Standardwert.
- Bei einem Schlüssel aus ``system.properties`` wird ein Wert in ``system.properties`` (auch einer, der unter Administration > System > Allgemein gesetzt wurde) verwendet, sofern vorhanden. Die ``-D``-Option und die Umgebungsvariable gelten nur, wenn ``system.properties`` keinen Wert enthält, wobei die ``-D``-Option Vorrang hat.
- Ein Schlüssel aus ``tomcat_config.properties`` wird aus der ``-D``-Option, dann aus der Umgebungsvariable, dann aus der Datei gelesen. Die Variable zu ``tomcat.sessionTimeout`` ist ``FESS_TOMCAT_SESSIONTIMEOUT``. Diese Optionen werden nicht in die Befehlszeile der von |Fess| gestarteten Prozesse übernommen.
- Eine leere Umgebungsvariable gilt als nicht gesetzt. Eine ``-D``-Option mit leerem Wert verdeckt keine gesetzte Umgebungsvariable.
- Die Variablen werden an die Prozesse vererbt, die |Fess| startet, etwa den Crawler.
- Eine Einstellung, für die die ``-D``-Option nicht berücksichtigt wird, berücksichtigt auch die Umgebungsvariable nicht.

Übergeben Sie ein Geheimnis wie ein Passwort oder einen API-Schlüssel per Umgebungsvariable. Eine ``-D``-Option ist Teil der Befehlszeile, die ``ps`` und ``docker top`` anzeigen, und sie wird in der Befehlszeile der Crawler-, Suggest-, Thumbnail- und Chunk-Prozesse wiederholt, die |Fess| startet. Wird ein Geheimnis als ``-Dfess.config.*``- oder ``-Dfess.system.*``-Option übergeben, schreibt |Fess| beim Start eine Warnung in ``fess.log``. Die Warnung nennt den Schlüssel und die Variable, nie den Wert. Sie gilt für die Schlüssel, deren Werte unter Administration > Systeminformationen als Geheimnisse maskiert werden (zum Beispiel ``search_engine.password``, ``app.cipher.key`` und ``rag.llm.*.api.key``), und nicht für eine Option mit leerem Wert. Eine SSO-Client-ID (``*.client.id``) wird in der URL der Login-Weiterleitung gesendet und ist kein Geheimnis, daher wird dafür nicht gewarnt. Die Werte der Variablen ``FESS_CONFIG_*`` und ``FESS_SYSTEM_*`` werden unter Administration > Systeminformationen maskiert.

Wo die Variable gesetzt wird, hängt davon ab, wie |Fess| gestartet wird:

- Docker: Übergeben Sie sie mit ``environment:`` in ``compose.yaml`` oder mit ``docker run -e``. ``docker inspect`` zeigt den Wert jedem, der den Docker-Socket verwenden kann.
- RPM-/DEB-Pakete (systemd): ``/etc/sysconfig/fess`` (bei DEB ``/etc/default/fess``) wird als systemd-``EnvironmentFile`` gelesen. Fügen Sie daher eine Zeile ``FESS_CONFIG_<KEY>=value`` ohne ``export`` hinzu. Das SysV-Init-Skript gibt nur eine feste Liste von Variablen an |Fess| weiter, schreiben Sie dort also ``export FESS_CONFIG_<KEY>=value``. Die Datei sollte nur für ``root`` lesbar sein.

Standard-Skript
---------------

``crawler.default.script`` wurde in |Fess| 15.9 entfernt, und jede Dokument-Boosting-Regel wählt ihren Skripttyp jetzt einzeln auf der Seite :doc:`../admin/boostdoc-guide` aus.

HTTP-Thread-Pool
------------------

Thread-Pool-Konfiguration für den HTTP-Crawler.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.http.thread_pool.size``
     - HTTP-Thread-Pool-Größe
     - ``0``

::

    # Bei 0 automatische Konfiguration
    crawler.http.thread_pool.size=0

Dokumentverarbeitungs-Konfiguration
===================================

Grundkonfiguration
------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.max.site.length``
     - Maximale Zeichenlänge des Site-Namen-Felds
     - ``100``
   * - ``crawler.document.site.encoding``
     - Codierung der Dokumentsite
     - ``UTF-8``
   * - ``crawler.document.unknown.hostname``
     - Ersatzwert für unbekannte Hostnamen
     - ``unknown``
   * - ``crawler.document.use.site.encoding.on.english``
     - Site-Codierung für englische Dokumente verwenden
     - ``false``
   * - ``crawler.document.append.data``
     - Daten zum Dokument hinzufügen
     - ``true``
   * - ``crawler.document.append.filename``
     - Dateinamen zum Dokument hinzufügen
     - ``false``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.max.site.length=100
    crawler.document.site.encoding=UTF-8
    crawler.document.unknown.hostname=unknown
    crawler.document.use.site.encoding.on.english=false
    crawler.document.append.data=true
    crawler.document.append.filename=false

Wortverarbeitungs-Konfiguration
-------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.max.alphanum.term.size``
     - Maximale Länge alphanumerischer Wörter
     - ``20``
   * - ``crawler.document.max.symbol.term.size``
     - Maximale Länge von Symbol-Wörtern
     - ``10``
   * - ``crawler.document.duplicate.term.removed``
     - Entfernung doppelter Wörter
     - ``false``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Maximale Länge alphanumerischer Zeichen auf 50 ändern
    crawler.document.max.alphanum.term.size=50

    # Maximale Länge von Symbolen auf 20 ändern
    crawler.document.max.symbol.term.size=20

    # Doppelte Wörter entfernen
    crawler.document.duplicate.term.removed=true

.. note::
   Das Erhöhen von ``max.alphanum.term.size`` ermöglicht die vollständige Indizierung langer IDs, Tokens, URLs usw., erhöht jedoch die Indexgröße.

Zeichenverarbeitungs-Konfiguration
----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.space.chars``
     - Definition von Leerzeichen
     - ``u0009u000A...``
   * - ``crawler.document.fullstop.chars``
     - Definition von Satzendzeichen
     - ``u002eu06d4...``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Standardwerte (einschließlich Unicode-Zeichen)
    crawler.document.space.chars=u0009u000Au000Bu000Cu000Du001Cu001Du001Eu001Fu0020u00A0u1680u180Eu2000u2001u2002u2003u2004u2005u2006u2007u2008u2009u200Au200Bu200Cu202Fu205Fu3000uFEFFuFFFDu00B6

    crawler.document.fullstop.chars=u002eu06d4u2e3cu3002

Protokoll-Konfiguration
=======================

Unterstützte Protokolle
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.web.protocols``
     - Protokolle für Web-Crawling
     - ``http,https``
   * - ``crawler.file.protocols``
     - Protokolle für Datei-Crawling
     - ``file,smb,smb1,ftp``
   * - ``crawler.crawling.data.encoding``
     - Codierung der Crawl-Daten
     - ``UTF-8``

Ein Web-Crawling folgt nur den Protokollen aus ``crawler.web.protocols``, ein Datei-Crawling nur den Protokollen aus ``crawler.file.protocols``; in beiden Fällen gehören die von Plugins hinzugefügten Protokolle dazu. Das gilt für die Start-URLs und Startpfade und auch für die URLs, die der Crawler während des Crawlings findet und in seine Warteschlange aufnimmt, etwa Links in Dokumenten, Sitemap-URLs und Weiterleitungsziele. Während des Crawlings gefundene URLs mit anderen Protokollen werden übersprungen; dies wird nur auf der Stufe DEBUG protokolliert. Datenspeicher-Crawls sind nicht betroffen.

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.web.protocols=http,https
    crawler.file.protocols=file,smb,smb1,ftp
    crawler.crawling.data.encoding=UTF-8

Umgebungsvariablen-Parameter
----------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.data.env.param.key.pattern``
     - Muster für Umgebungsvariablen-Parameterschlüssel
     - ``^FESS_ENV_.*``

::

    # Umgebungsvariablen beginnend mit FESS_ENV_ können in Crawl-Konfigurationen verwendet werden
    crawler.data.env.param.key.pattern=^FESS_ENV_.*

Daten-Serialisierer
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.data.serializer``
     - Serialisierungsmethode für Crawl-Daten
     - ``kryo``

::

    crawler.data.serializer=kryo

robots.txt-Konfiguration
========================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.ignore.robots.txt``
     - robots.txt ignorieren
     - ``false``
   * - ``crawler.ignore.robots.tags``
     - Robots-Meta-Tags ignorieren
     - ``false``
   * - ``crawler.ignore.content.exception``
     - Inhaltsausnahmen ignorieren
     - ``true``
   * - ``crawler.ignore.zip.bomb.exception``
     - Ein als Zip-Bombe vermutetes Dokument mit dem Anfang seines Textes indexieren
     - ``true``
   * - ``crawler.ignore.max.content.length.exception``
     - Eine Datei oder Seite über der maximalen Größe ohne Inhalt indexieren
     - ``true``

Konfigurationsbeispiel
----------------------

::

    # robots.txt ignorieren (nicht empfohlen)
    crawler.ignore.robots.txt=false

    # Robots-Meta-Tags (einschließlich X-Robots-Tag) ignorieren
    crawler.ignore.robots.tags=false

    # Inhaltsausnahmen ignorieren
    crawler.ignore.content.exception=true

.. note::
   Ein Dokument, das der Tika-Extraktor für eine Zip-Bombe hält, wird mit den ersten 1.000.000 Zeichen seines Textes indexiert, oder ohne Inhalt, wenn diese keinen Text enthalten, und eine Warnung wird in das Crawler-Log geschrieben. Mit ``crawler.ignore.zip.bomb.exception=false`` oder ``crawler.ignore.content.exception=false`` wird es als Fehler-URL aufgezeichnet und nicht indiziert. Der Extraktor hält ein Dokument für eine Zip-Bombe, wenn sein Text länger als ``crawler.document.tika.max.uncompression.size`` (Standard: ``10000000``) Zeichen und zugleich länger als das ``crawler.document.tika.max.compression.ratio``-Fache (Standard: ``2``) der Dateigröße in Byte ist.

   Eine Datei oder Seite über der maximalen Größe wird ebenfalls ohne Inhalt indexiert. Mit ``crawler.ignore.max.content.length.exception=false`` wird sie als Fehler-URL aufgezeichnet und nicht indiziert (siehe :doc:`crawler-basic`).

.. warning::
   Die Einstellung ``crawler.ignore.robots.txt=true`` kann gegen Nutzungsbedingungen von Websites verstoßen. Seien Sie vorsichtig beim Crawling externer Sites.

Fehlerbehandlungs-Konfiguration
===============================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.failure.url.status.codes``
     - Als Fehler behandelte HTTP-Statuscodes (kommagetrennt)
     - ``404,403,410,401,5xx``

Eine Klasse wie ``5xx`` steht für alle Statuscodes von 500 bis 599.

Konfigurationsbeispiel
----------------------

::

    # Soll 5xx (500–599) nicht als Fehler-URL gelten, entfernen Sie 5xx
    crawler.failure.url.status.codes=404,403,410,401

Systemüberwachungs-Konfiguration
================================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.system.monitor.interval``
     - Systemüberwachungsintervall (Sekunden)
     - ``60``

::

    # System alle 30 Sekunden überwachen
    crawler.system.monitor.interval=30

Hot-Thread-Konfiguration
------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.hotthread.ignore_idle_threads``
     - Leerlaufende Threads ignorieren
     - ``true``
   * - ``crawler.hotthread.interval``
     - Snapshot-Intervall
     - ``500ms``
   * - ``crawler.hotthread.snapshots``
     - Anzahl Snapshots
     - ``10``
   * - ``crawler.hotthread.threads``
     - Anzahl überwachter Threads
     - ``3``
   * - ``crawler.hotthread.timeout``
     - Timeout
     - ``30s``
   * - ``crawler.hotthread.type``
     - Überwachungstyp
     - ``cpu``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.hotthread.ignore_idle_threads=true
    crawler.hotthread.interval=500ms
    crawler.hotthread.snapshots=10
    crawler.hotthread.threads=3
    crawler.hotthread.timeout=30s
    crawler.hotthread.type=cpu

Metadaten-Konfiguration
=======================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.metadata.content.excludes``
     - Auszuschließende Metadaten
     - ``resourceName,X-Parsed-By...``
   * - ``crawler.metadata.content.image.includes``
     - Metadaten, die dem Inhalt eines Bildes hinzugefügt werden
     - ``dc:title,dc:description...``
   * - ``crawler.metadata.name.mapping``
     - Metadaten-Namen-Mapping
     - ``title=title:string...``

Konfigurationsbeispiel
----------------------

::

    # Auszuschließende Metadaten
    crawler.metadata.content.excludes=resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length

    # Metadaten, die dem Inhalt eines Bildes (image/*) hinzugefügt werden
    crawler.metadata.content.image.includes=dc:title,dc:description,dc:creator,dc:subject,dc:rights,w:Comments,Exif IFD0:Image Description,Exif IFD0:Artist,Exif IFD0:Copyright,Exif IFD0:Windows XP .*,Exif SubIFD:User Comment,Object Name,Headline,Caption/Abstract,By-line,By-line Title,Credit,Source,Copyright Notice,Sub-location,City,Province/State,Country/Primary Location Name,Special Instructions,tEXt tEXtEntry,iTXt iTXtEntry,zTXt zTXtEntry

    # Metadaten-Namen-Mapping
    crawler.metadata.name.mapping=\
        title=title:string\n\
        Title=title:string\n\
        dc:title=title:string

Metadatennamen, die mit ``tk:``, ``X-TIKA:`` oder ``zip:`` beginnen, entfernt |Fess|, bevor sie das Dokument erreichen, unabhängig davon, ob sie in ``crawler.metadata.content.excludes`` stehen. Sie lassen sich daher weder in ``crawler.metadata.name.mapping`` noch in Skripten verwenden. Tika 4 hat außerdem viele weitere Metadatennamen umbenannt; zur Auswirkung auf ``crawler.metadata.name.mapping`` siehe :ref:`upgrade-1510-tika-metadata`.

Die Metadaten eines Dokuments mit dem MIME-Typ ``image/*`` werden dem Inhalt nur hinzugefügt, wenn ihr Name zu ``crawler.metadata.content.image.includes`` passt, denn die übrigen Metadaten eines Bildes (Größe, Farbprofil und Kameraeinstellungen) sind für eine Suche nutzlos. Standardmäßig sind das Titel, Beschreibung, Urheber, Schlüsselwörter, Kommentare, Copyright und Ortsnamen aus EXIF, XMP und IPTC, die Eigenschaften des Windows-Explorers und die Textblöcke einer PNG-Datei. Die übrigen Metadaten werden weiterhin extrahiert und können daher in ``crawler.metadata.name.mapping`` und in Skripten verwendet werden. ``crawler.metadata.content.excludes`` gilt auch für die Namen, auf die die Liste passt.

HTML-Crawler-Konfiguration
==========================

XPath-Konfiguration
-------------------

XPath-Konfiguration zum Extrahieren von HTML-Elementen.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.html.content.xpath``
     - XPath für Inhalt
     - ``//BODY``
   * - ``crawler.document.html.lang.xpath``
     - XPath für Sprache
     - ``//HTML/@lang``
   * - ``crawler.document.html.digest.xpath``
     - XPath für Digest
     - ``//META[@name='description']/@content``
   * - ``crawler.document.html.canonical.xpath``
     - XPath für kanonische URL
     - ``//LINK[@rel='canonical'][1]/@href``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Standardkonfiguration
    crawler.document.html.content.xpath=//BODY
    crawler.document.html.lang.xpath=//HTML/@lang
    crawler.document.html.digest.xpath=//META[@name='description']/@content
    crawler.document.html.canonical.xpath=//LINK[@rel='canonical'][1]/@href

Beispiele für benutzerdefinierte XPath
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Nur bestimmte div-Elemente als Inhalt extrahieren
    crawler.document.html.content.xpath=//DIV[@id='main-content']

    # Auch Meta-Keywords in Digest einbeziehen
    crawler.document.html.digest.xpath=//META[@name='description']/@content|//META[@name='keywords']/@content

Dies sind systemweite Einstellungen, die für alle Web-Crawl-Konfigurationen gelten.

.. note::

   Eine Änderung wirkt sich auf Dokumente aus, sobald sie das nächste Mal gecrawlt und indexiert werden.
   Ist in den allgemeinen Einstellungen „Letzte Änderung prüfen“ (inkrementelles Crawling) aktiviert, wird
   ein Dokument, das sich seit dem letzten Crawl nicht geändert hat (sein ``Last-Modified`` ist nicht neuer
   als der Zeitpunkt der letzten Änderung im Index), beim erneuten Crawling nicht wieder abgerufen und behält
   den mit dem alten XPath extrahierten Inhalt. Um die Änderung auf bereits gecrawlte Dokumente anzuwenden,
   bauen Sie den Index neu auf, zum Beispiel indem Sie diese Dokumente aus dem Index löschen und erneut crawlen.

Um für eine einzelne Crawl-Konfiguration einen anderen XPath zu verwenden, geben Sie ihn in den
„Konfigurationsparametern“ der Web-Crawl-Konfiguration wie folgt an. Für diese Crawl-Konfiguration hat er
Vorrang vor ``crawler.document.html.*.xpath``. Sprache und Digest lassen sich ebenso mit
``field.xpath.default.lang`` und ``field.xpath.default.digest`` festlegen.

::

    field.xpath.default.content=//DIV[@id='main-content']

HTML-Tag-Verarbeitung
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.html.pruned.tags``
     - Zu entfernende HTML-Tags
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
   * - ``crawler.document.html.max.digest.length``
     - Maximale Digest-Länge
     - ``120``
   * - ``crawler.document.html.default.lang``
     - Standardsprache
     - (leer)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Tags zum Entfernen hinzufügen
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form

    # Digest-Länge auf 200 Zeichen
    crawler.document.html.max.digest.length=200

    # Standardsprache auf Deutsch
    crawler.document.html.default.lang=de

URL-Musterfilter
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.html.default.include.index.patterns``
     - In Index einzuschließende URL-Muster
     - (leer)
   * - ``crawler.document.html.default.exclude.index.patterns``
     - Aus Index auszuschließende URL-Muster
     - ``(?i).*(css|js|jpeg...)``
   * - ``crawler.document.html.default.include.search.patterns``
     - In Suchergebnisse einzuschließende URL-Muster
     - (leer)
   * - ``crawler.document.html.default.exclude.search.patterns``
     - Aus Suchergebnissen auszuschließende URL-Muster
     - (leer)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Standard-Ausschlussmuster
    crawler.document.html.default.exclude.index.patterns=(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)

    # Nur bestimmte Pfade indizieren
    crawler.document.html.default.include.index.patterns=https://example\\.com/docs/.*

Datei-Crawler-Konfiguration
===========================

Grundkonfiguration
------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.file.name.encoding``
     - Dateinamen-Codierung
     - (leer)
   * - ``crawler.document.file.no.title.label``
     - Label für Dateien ohne Titel
     - ``No title.``
   * - ``crawler.document.file.ignore.empty.content``
     - Leere Inhalte ignorieren
     - ``false``
   * - ``crawler.document.file.max.title.length``
     - Maximale Titellänge
     - ``100``
   * - ``crawler.document.file.max.digest.length``
     - Maximale Digest-Länge
     - ``200``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Windows-31J-Dateinamen verarbeiten
    crawler.document.file.name.encoding=Windows-31J

    # Label für Dateien ohne Titel
    crawler.document.file.no.title.label=Kein Titel

    # Leere Dateien ignorieren
    crawler.document.file.ignore.empty.content=true

    # Titel- und Digest-Länge
    crawler.document.file.max.title.length=200
    crawler.document.file.max.digest.length=500

Inhaltsverarbeitung
-------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.file.append.meta.content``
     - Metadaten zum Inhalt hinzufügen
     - ``true``
   * - ``crawler.document.file.append.body.content``
     - Haupttext zum Inhalt hinzufügen
     - ``true``
   * - ``crawler.document.file.default.lang``
     - Standardsprache
     - (leer)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.file.append.meta.content=true
    crawler.document.file.append.body.content=true
    crawler.document.file.default.lang=de

Datei-URL-Musterfilter
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.file.default.include.index.patterns``
     - In Index einzuschließende Muster
     - (leer)
   * - ``crawler.document.file.default.exclude.index.patterns``
     - Aus Index auszuschließende Muster
     - (leer)
   * - ``crawler.document.file.default.include.search.patterns``
     - In Suchergebnisse einzuschließende Muster
     - (leer)
   * - ``crawler.document.file.default.exclude.search.patterns``
     - Aus Suchergebnissen auszuschließende Muster
     - (leer)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Nur bestimmte Erweiterungen indizieren
    crawler.document.file.default.include.index.patterns=.*\\.(pdf|docx|xlsx|pptx)$

    # Temp-Ordner ausschließen
    crawler.document.file.default.exclude.index.patterns=.*/temp/.*

MIME-Typ-Erkennung überschreiben
----------------------------------

Standardmäßig verwendet |Fess| Apache Tika für die inhaltsbasierte MIME-Typ-Erkennung.
In einigen Fällen kann die inhaltsbasierte Erkennung falsche Ergebnisse liefern.
Beispielsweise können Oracle-SQL-Dateien, die mit ``REM``-Kommentaren beginnen,
fälschlicherweise als Batch-Dateien (``application/x-bat``) erkannt werden,
da das Schlüsselwort ``REM`` dem Magic-Pattern von Batch-Dateien entspricht.

Die Eigenschaft ``crawler.document.mimetype.extension.overrides`` ermöglicht es,
die MIME-Typ-Erkennung basierend auf Dateierweiterungen zu überschreiben und
die inhaltsbasierte Erkennung für bestimmte Dateitypen zu umgehen.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.mimetype.extension.overrides``
     - Zuordnungen von Erweiterung zu MIME-Typ (eine pro Zeile, Format: ``.ext=mime/type``)
     - (leer)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~~

::

    # MIME-Typ-Erkennung für SQL-Dateien überschreiben
    crawler.document.mimetype.extension.overrides=\
    .sql=text/x-sql\n\
    .plsql=text/x-plsql\n\
    .pls=text/x-plsql

Jede Zeile enthält eine Zuordnung im Format ``.Erweiterung=MIME-Typ``.
Mehrere Zuordnungen werden durch ``\n`` (Zeilenumbruch) getrennt.
Der Erweiterungsabgleich unterscheidet nicht zwischen Groß- und Kleinschreibung (``.SQL`` und ``.sql`` werden gleich behandelt).

.. note::
   Wenn eine Dateierweiterung einem Eintrag in dieser Zuordnung entspricht, wird der konfigurierte
   MIME-Typ sofort zurückgegeben, ohne eine inhaltsbasierte Erkennung durchzuführen.
   Dateien mit Erweiterungen, die nicht in der Zuordnung enthalten sind, verwenden weiterhin die normale Tika-Erkennung.

Cache-Konfiguration
===================

Dokumenten-Cache
----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``crawler.document.cache.enabled``
     - Dokumenten-Cache aktivieren
     - ``true``
   * - ``crawler.document.cache.max.size``
     - Maximale Cache-Größe (Bytes)
     - ``2621440`` (2,5 MB)
   * - ``crawler.document.cache.supported.mimetypes``
     - Zu cachende MIME-Typen
     - ``text/html``
   * - ``crawler.document.cache.html.mimetypes``
     - Als HTML zu behandelnde MIME-Typen
     - ``text/html``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    # Dokumenten-Cache aktivieren
    crawler.document.cache.enabled=true

    # Cache-Größe auf 5 MB
    crawler.document.cache.max.size=5242880

    # Zu cachende MIME-Typen
    crawler.document.cache.supported.mimetypes=text/html,application/xhtml+xml

    # Als HTML zu behandelnde MIME-Typen
    crawler.document.cache.html.mimetypes=text/html,application/xhtml+xml

.. note::
   Bei aktiviertem Cache wird in Suchergebnissen ein Cache-Link angezeigt,
   über den Benutzer den Inhalt zum Zeitpunkt des Crawlings einsehen können.

JVM-Optionen
==============

Sie können JVM-Optionen für den Crawler-Prozess konfigurieren.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``jvm.crawler.options``
     - JVM-Optionen für Crawler
     - ``-Xms128m``, ``-Xmx512m``, ...

Standardkonfiguration
---------------------

::

    jvm.crawler.options=\
    -Djava.awt.headless=true\n\
    ...
    -Xms128m\n\
    -Xmx512m\n\
    -XX:MaxMetaspaceSize=128m\n\
    ...
    -XX:-HeapDumpOnOutOfMemoryError\n\
    ...
    -XX:+UseG1GC\n\
    ...
    -XX:MaxGCPauseMillis=60000\n\
    ...

.. note::
   Oben sind nur die wichtigsten Optionen aufgeführt. Die tatsächlichen Standardwerte umfassen etwa 40 Optionen, darunter jcifs-SMB-Timeouts, Netty-Einstellungen, Log4j-Konfiguration, detaillierte G1GC-Einstellungen, PDFBox-Einstellungen usw.
   Die vollständigen Standardwerte finden Sie in ``fess_config.properties``.
   Ändern Sie bei der Anpassung nur die erforderlichen Optionen und behalten Sie die anderen Standardwerte bei.

.. note::
   Schreiben Sie pro Zeile eine Option und beenden Sie jede Zeile mit ``\n\``. ``\n`` ist das Trennzeichen, das abschließende ``\`` setzt den Wert in der nächsten Zeile fort. ``...`` steht für ausgelassene Zeilen.
   |Fess| teilt den Wert an ``\n`` und übergibt jedes Element als ein einzelnes Argument an die JVM. Werden die Optionen durch Leerzeichen getrennt, etwa ``-Xms128m -Xmx512m``, wird der gesamte Text zu einem Argument; die JVM startet nicht und der Crawl wird nicht ausgeführt.
   Wird diese Eigenschaft gesetzt, ersetzt sie alle Standardoptionen. Behalten Sie daher die Standardwerte aus ``fess_config.properties`` bei und ändern Sie nur die gewünschten Zeilen.

Erklärung wichtiger Optionen
----------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Beschreibung
   * - ``-Xms128m``
     - Initiale Heap-Größe (128 MB)
   * - ``-Xmx512m``
     - Maximale Heap-Größe (512 MB)
   * - ``-XX:MaxMetaspaceSize=128m``
     - Maximale Metaspace-Größe (128 MB)
   * - ``-XX:+UseG1GC``
     - G1-Garbage-Collector verwenden
   * - ``-XX:MaxGCPauseMillis=60000``
     - Ziel für GC-Pausenzeit (60 Sekunden)
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - Heap-Dumps bei OutOfMemory deaktivieren

Beispiele für benutzerdefinierte Konfiguration
----------------------------------------------

Die folgenden Beispiele zeigen nur die Zeilen des Standardwerts, die Sie ändern. Lassen Sie alle anderen Zeilen unverändert.

**Beim Crawling großer Dateien:**

::

    -Xms256m\n\
    -Xmx2g\n\
    -XX:MaxMetaspaceSize=256m\n\

**Beim Debuggen:**

::

    -XX:+HeapDumpOnOutOfMemoryError\n\
    -XX:HeapDumpPath=/tmp/crawler_dump.hprof\n\

Ersetzen Sie die Standardzeile ``-XX:-HeapDumpOnOutOfMemoryError`` durch diese beiden Zeilen.

Details siehe :doc:`setup-memory`.

.. _crawler-smb-encryption:

Einstellungen des SMB-Clients
-----------------------------

Der SMB-Client des Crawlers (``smb://``) liest seine Einstellungen ``jcifs.*`` nur aus den JVM-Systemeigenschaften des Crawler-Prozesses. Setzen Sie sie als ``-D``-Optionen in ``jvm.crawler.options``, wie es der Standardwert für die SMB-Timeouts tut. Eine Zeile ``jcifs.*`` in den „Konfigurationsparametern“ einer Dateisystem-Crawl-Konfiguration erreicht den SMB-Client nicht.

**Für einen Server, der SMB3-Verschlüsselung verlangt:**

Mit den Standardeinstellungen bietet der Client keine Verschlüsselung an. Eine Freigabe, die sie verlangt, weil der gesamte Server Verschlüsselung verlangt (etwa Samba mit ``server smb encrypt = required``) oder die Freigabe selbst, kann deshalb nicht gecrawlt werden: Der Crawl schlägt mit ``SmbAuthException: Access is denied.`` fehl, und nichts davon wird indexiert. Fügen Sie dem Wert von ``jvm.crawler.options`` folgende Zeile hinzu und behalten Sie die übrigen Zeilen bei:

::

    -Djcifs.client.encryptionEnabled=true\n\

Der Client bietet dann Verschlüsselung an. Er verschlüsselt die Sitzungen und Freigaben, für die der Server sie verlangt, auch bei einem Server, der sie nur bevorzugt (Samba mit ``server smb encrypt = desired``), und liest die übrigen Server wie bisher unverschlüsselt. Die Option gilt für alle Dateisystem-Crawl-Konfigurationen.

Mit dieser Option schlägt der Zugriff ohne Konto (ohne Dateiauthentifizierung) auf einen Server mit ``server smb encrypt = desired`` fehl: Eine Gastfreigabe, die sich ohne die Option so lesen lässt, schlägt dann mit ``Encryption is required but no session key is available`` fehl. Richten Sie für einen solchen Server eine Dateiauthentifizierung mit einem Konto ein.

Um jede SMB-Verbindung von Anfang an zu verschlüsseln, verwenden Sie stattdessen folgende Zeile:

::

    -Djcifs.client.encryptionRequired=true\n\

Eine Verbindung, die nicht verschlüsselt werden kann, schlägt dann fehl, statt unverschlüsselt weiterzulaufen: ein Server oder eine Protokollversion ohne SMB3-Verschlüsselung sowie eine anonyme Sitzung.

Der Thumbnail-Job liest die Dateien in einem eigenen Prozess, der mit ``jvm.thumbnail.options`` gestartet wird. Werden für Dateien auf einer solchen Freigabe Thumbnails erzeugt, fügen Sie die zu ``jvm.crawler.options`` hinzugefügte Zeile auch dort hinzu.

Eine aus den Suchergebnissen heruntergeladene Datei wird vom Prozess des |Fess|-Servers selbst gelesen. Für Dateien auf einer Freigabe, die Verschlüsselung verlangt, fügen Sie die gewählte Option ohne ``\n\`` auch zu ``FESS_JAVA_OPTS`` hinzu: in ``bin/fess.in.sh`` (unter Windows ``bin\fess.in.bat``) oder bei Docker in der Umgebungsvariablen ``FESS_JAVA_OPTS`` des Containers.

``smb1://`` verwendet SMB1, das keine Verschlüsselung kennt.

Leistungsoptimierung
==========================

Optimierung der Crawl-Geschwindigkeit
-------------------------------------

**1. Thread-Anzahl anpassen**

Durch Erhöhung der Anzahl paralleler Crawls kann die Crawl-Geschwindigkeit verbessert werden.

::

    # Thread-Anzahl in Crawl-Konfiguration der Verwaltungsoberfläche anpassen
    Thread-Anzahl: 10

Beachten Sie jedoch die Last auf dem Zielserver.

**2. Timeout anpassen**

Bei langsamen Sites passen Sie Timeouts an.

::

    # Zu „Konfigurationsparametern“ der Crawl-Konfiguration hinzufügen
    client.connectionTimeout=10000
    client.soTimeout=30000

**3. Unnötige Inhalte ausschließen**

Durch Ausschluss von Bildern, CSS, JavaScript-Dateien usw. wird die Crawl-Geschwindigkeit verbessert.

::

    # URL-Ausschlussmuster
    .*\.(jpg|jpeg|png|gif|css|js|ico)$

**4. Einstellungen für Wiederholungen**

Die Anzahl der HTTP-Crawl-Wiederholungsversuche (Standard: 5) und das Wiederholungsintervall (Standard: 500 ms) sind fest eingebaut und können nicht über das Feld „Konfigurationsparameter“ einer Crawl-Konfiguration geändert werden. Um die Wartezeit bei nicht reagierenden URLs zu verkürzen, passen Sie die oben beschriebenen Timeouts an oder schließen Sie nicht benötigte URLs aus.

Optimierung der Speichernutzung
-------------------------------

**1. Heap-Größe anpassen**

Ändern Sie die Zeilen ``-Xms128m`` und ``-Xmx512m`` des Standardwerts wie folgt.

::

    -Xms256m\n\
    -Xmx1g\n\

**2. Cache-Größe anpassen**

::

    # 1 MB
    crawler.document.cache.max.size=1048576

**3. Inhalt großer Dateien auslassen**

::

    # Zu „Konfigurationsparametern“ der Crawl-Konfiguration hinzufügen
    client.maxContentLength=10485760

Eine größere Datei wird ohne ihren Inhalt unter ihrem Namen indexiert (siehe :doc:`crawler-basic`).

Details siehe :doc:`setup-memory`.

Verbesserung der Indexqualität
------------------------------

**1. XPath optimieren**

Schließen Sie unnötige Elemente (Navigation, Werbung usw.) aus.

::

    crawler.document.html.content.xpath=//DIV[@id='main-content']
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form,iframe

**2. Digest optimieren**

::

    crawler.document.html.max.digest.length=200

**3. Metadaten-Mapping**

::

    crawler.metadata.name.mapping=\
        title=title:string\n\
        description=digest:string\n\
        keywords=label:string

Fehlerbehebung
==============

Speichermangel
--------------

**Symptome:**

- ``OutOfMemoryError`` in ``fess-crawler.log`` aufgezeichnet
- Crawling stoppt mittendrin

**Gegenmaßnahmen:**

1. Crawler-Heap-Größe erhöhen (ändern Sie dazu die Zeilen ``-Xms`` und ``-Xmx`` des Standardwerts von ``jvm.crawler.options``)

   ::

       -Xms256m\n\
       -Xmx2g\n\

2. Anzahl paralleler Threads reduzieren

3. Große Dateien ausschließen

Details siehe :doc:`setup-memory`.

Crawling ist langsam
--------------------

**Symptome:**

- Crawling dauert zu lange
- Häufige Timeouts

**Gegenmaßnahmen:**

1. Thread-Anzahl erhöhen (Last auf Zielserver beachten)

2. Timeouts anpassen

   ::

       client.connectionTimeout=5000
       client.soTimeout=10000

3. Unnötige URLs ausschließen

Bestimmte Inhalte können nicht extrahiert werden
------------------------------------------------

**Symptome:**

- Seitentext wird nicht korrekt extrahiert
- Wichtige Informationen fehlen in Suchergebnissen

**Gegenmaßnahmen:**

1. XPath überprüfen und anpassen

   ::

       crawler.document.html.content.xpath=//DIV[@class='content']

2. Zu entfernende Tags überprüfen

   ::

       crawler.document.html.pruned.tags=script,style

3. Bei dynamisch durch JavaScript generierten Inhalten alternative Methoden (z. B. API-Crawling) in Betracht ziehen

Zeichencodierungsprobleme treten auf
------------------------------------

**Symptome:**

- Zeichencodierungsprobleme in Suchergebnissen
- Bestimmte Sprachen werden nicht korrekt angezeigt

**Gegenmaßnahmen:**

1. Codierungseinstellungen überprüfen

   ::

       crawler.document.site.encoding=UTF-8
       crawler.crawling.data.encoding=UTF-8

2. Dateinamen-Codierung konfigurieren

   ::

       crawler.document.file.name.encoding=Windows-31J

3. Codierungsfehler im Protokoll überprüfen

   ::

       grep -i "encoding" /var/log/fess/fess-crawler.log

Best Practices
==================

1. **In Testumgebung validieren**

   Validieren Sie gründlich in Testumgebung, bevor Sie in Produktionsumgebung anwenden.

2. **Schrittweise Anpassung**

   Ändern Sie Konfigurationen nicht auf einmal stark, sondern passen Sie schrittweise an und überprüfen Sie die Wirkung.

3. **Protokolle überwachen**

   Überwachen Sie nach Konfigurationsänderungen Protokolle auf Fehler oder Leistungsprobleme.

   ::

       tail -f /var/log/fess/fess-crawler.log

4. **Backup**

   Erstellen Sie vor Änderung von Konfigurationsdateien unbedingt ein Backup.

   ::

       cp /etc/fess/fess_config.properties /etc/fess/fess_config.properties.bak

5. **Dokumentation**

   Dokumentieren Sie geänderte Konfigurationen und deren Begründung.

S3/GCS-Crawler-Konfiguration
============================

S3-Crawler
----------

.. note::
   Die Unterstützung für Amazon S3 und S3-kompatible Speicher kommt aus dem Plugin
   ``fess-storage-s3``, das nicht Teil der Distribution ist. Installieren Sie es über die
   Seite **System > Plugin** in der Verwaltungsoberfläche oder mit
   ``bin/fess-setup install plugin fess-storage-s3``.

Konfiguration für das Crawling von S3 und S3-kompatiblem Speicher (wie shelfgate).
Fügen Sie Folgendes zu „Konfigurationsparameter“ in den Datei-Crawl-Einstellungen hinzu.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parameter
     - Beschreibung
     - Standard
   * - ``client.endpoint``
     - S3-Endpunkt-URL
     - (Erforderlich)
   * - ``client.accessKey``
     - Zugriffsschlüssel
     - (Erforderlich)
   * - ``client.secretKey``
     - Geheimer Schlüssel
     - (Erforderlich)
   * - ``client.region``
     - AWS-Region
     - ``us-east-1``
   * - ``client.maxContentLength``
     - Maximale Größe (Bytes) der abzurufenden Objekte; ein größeres Objekt wird ohne Inhalt indexiert (siehe ``crawler.ignore.max.content.length.exception``)
     - (unbegrenzt)
   * - ``client.maxCachedContentSize``
     - Maximale Größe (Bytes), die im Arbeitsspeicher gecacht wird; größere Inhalte werden in einer temporären Datei gespeichert
     - ``1048576`` (1 MB)
   * - ``client.accessTimeout``
     - Zugriffs-Timeout (Sekunden). Deaktiviert, wenn nicht gesetzt
     - (unbegrenzt)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=AKIAIOSFODNN7EXAMPLE
    client.secretKey=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client.region=ap-northeast-1

GCS-Crawler
-----------

.. note::
   Die Unterstützung für Google Cloud Storage kommt aus dem Plugin ``fess-storage-gcs``, das
   nicht Teil der Distribution ist. Installieren Sie es über die Seite **System > Plugin** in
   der Verwaltungsoberfläche oder mit ``bin/fess-setup install plugin fess-storage-gcs``.

Konfiguration für das Crawling von Google Cloud Storage.
Fügen Sie Folgendes zu „Konfigurationsparameter“ in den Datei-Crawl-Einstellungen hinzu.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parameter
     - Beschreibung
     - Standard
   * - ``client.projectId``
     - Google Cloud-Projekt-ID
     - (Erforderlich)
   * - ``client.credentialsFile``
     - Pfad zur Dienstkonto-JSON-Datei
     - (Optional)
   * - ``client.endpoint``
     - Benutzerdefinierter Endpunkt
     - (Optional)
   * - ``client.maxContentLength``
     - Maximale Größe (Bytes) der abzurufenden Objekte; ein größeres Objekt wird ohne Inhalt indexiert (siehe ``crawler.ignore.max.content.length.exception``)
     - (unbegrenzt)
   * - ``client.maxCachedContentSize``
     - Maximale Größe (Bytes), die im Arbeitsspeicher gecacht wird; größere Inhalte werden in einer temporären Datei gespeichert
     - ``1048576`` (1 MB)
   * - ``client.accessTimeout``
     - Zugriffs-Timeout (Sekunden). Deaktiviert, wenn nicht gesetzt
     - (unbegrenzt)

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    client.projectId=my-gcp-project
    client.credentialsFile=/etc/fess/gcs-credentials.json

.. note::
   Wenn ``credentialsFile`` weggelassen wird, wird die Umgebungsvariable ``GOOGLE_APPLICATION_CREDENTIALS`` verwendet.

Crawling dynamischer Inhalte (Playwright)
=========================================

Bei Seiten, die per JavaScript gerendert werden (etwa SPAs), erhält der
gewöhnliche HTTP-Crawler nur das HTML vor dem Rendern, sodass ihr Fließtext
nicht indiziert wird. Der Playwright-Crawler rendert die Seite zunächst in
einem Headless-Browser und ruft anschließend den Inhalt ab.

Aktivierung
-----------

Fügen Sie Folgendes zu „Konfigurationsparameter“ in einer
Web-Crawl-Konfiguration hinzu.

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*

Der Teil nach ``playwright:`` ist ein regulärer Ausdruck für die URLs, die mit
Playwright abgerufen werden sollen. Im obigen Beispiel wird jede
HTTP/HTTPS-URL mit Playwright abgerufen. Um Playwright nur für bestimmte Sites
zu verwenden, geben Sie diese wie folgt an.

::

    client.crawlerClients=playwright:https://example\.com/app/.*

.. note::
   Die Browser-Binärdateien von Playwright sind nicht im |Fess|-Paket
   enthalten. Sie werden beim ersten Crawl heruntergeladen. Installieren Sie
   sie daher in einer Umgebung ohne Zugang zu externen Netzwerken vorab als
   der Betriebssystembenutzer, der den Crawler ausführt.

   ::

       npx playwright install --with-deps

.. note::
   Seit 15.9 gehört auch die Node.js-Programmdatei, die Playwright ausführt, nicht
   mehr zum |Fess|-Paket. Installieren Sie sie mit dem folgenden Befehl;
   ``bin/fess.in.sh`` findet sie und übergibt ``PLAYWRIGHT_NODEJS_PATH`` an den
   Crawler-Prozess.

   ::

       $ bin/fess-setup install nodejs

   Um ein Node.js von einem anderen Ort zu verwenden, setzen Sie
   ``PLAYWRIGHT_NODEJS_PATH`` in ``bin/fess.in.sh`` auf den vollständigen Pfad der
   Programmdatei. Playwright wertet ``PATH`` nicht aus.

Konfigurationsparameter
-----------------------

Die folgenden Parameter werden mit dem Präfix ``client.`` in
„Konfigurationsparameter“ einer Crawl-Konfiguration eingetragen.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parameter
     - Beschreibung
     - Standard
   * - ``client.renderedState``
     - Ladezustand, auf den vor dem Abrufen des Inhalts gewartet wird. Geben Sie ``LOAD``, ``DOMCONTENTLOADED`` oder ``NETWORKIDLE`` in Großbuchstaben an
     - ``NETWORKIDLE``
   * - ``client.renderedStateTimeout``
     - Obergrenze für das Warten auf ``renderedState`` (Millisekunden). Bei 0 oder kleiner gilt der Playwright-Standardwert (30000)
     - ``0``
   * - ``client.navigationTimeout``
     - Obergrenze für einen Seitenwechsel (Millisekunden). Bei 0 oder kleiner gilt der Playwright-Standardwert (30000)
     - (nicht gesetzt)
   * - ``client.contentWaitDuration``
     - Zusätzliche Wartezeit nach dem Erreichen von ``renderedState`` und vor dem Abrufen des Inhalts (Millisekunden)
     - ``0``
   * - ``client.sharedClient``
     - Den Playwright-Worker (Browser) für alle Clients gemeinsam nutzen
     - ``false``
   * - ``client.blockedResourceTypes``
     - Ressourcentypen, die der Browser nicht abrufen soll (kommagetrennt)
     - (leer)
   * - ``client.ignoreHttpsErrors``
     - Fehler bei der Überprüfung von HTTPS-Zertifikaten ignorieren
     - ``false``
   * - ``client.proxyBypass``
     - Hosts, die den Proxy umgehen (kommagetrennt)
     - (leer)

.. note::
   Eine Seite, die sich mit ``location.replace(...)`` oder ``<meta http-equiv="refresh" content="0;url=...">`` selbst auf eine andere Seite weiterleitet, wird wie eine Weiterleitung behandelt: Das Ziel wird anhand der URL-Filter der Crawl-Konfiguration geprüft und unter seiner eigenen URL indiziert; ein Ziel außerhalb des Crawls wird ohne Fehler-URL übersprungen. Löst eine Weiterleitung erst aus, nachdem ``client.renderedState`` erreicht wurde (zum Beispiel ein Timer von einigen Sekunden bei ``NETWORKIDLE``), wird die Seite so indiziert, wie sie vor der Weiterleitung war; in diesem Fall können Sie die Wartezeit mit ``client.contentWaitDuration`` verlängern.

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*
    client.renderedState=NETWORKIDLE
    client.renderedStateTimeout=20000
    client.navigationTimeout=60000
    client.contentWaitDuration=1000
    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

.. note::
   Der User-Agent und die Anfrage-Header, die in der Crawl-Konfiguration
   konfiguriert sind, werden unverändert verwendet. Gemeinsame Parameter wie
   ``client.proxyHost``, ``client.proxyPort`` und ``client.maxContentLength``
   werden ebenfalls auf den Browser angewendet.
   Die Web-Authentifizierung wird teilweise anders behandelt; siehe :doc:`../admin/webauth-guide`.

.. note::
   Ein Playwright-Client verwendet eine Browser-Seite, und die Anfragen an ihn
   werden seriell verarbeitet. Eine höhere Thread-Anzahl in der
   Crawl-Konfiguration beschleunigt den Abruf mit Playwright nicht
   entsprechend.

Nur in der DI-Definition konfigurierbare Einträge
-------------------------------------------------

Die folgenden Einträge können nicht über „Konfigurationsparameter“ geändert
werden. Um sie zu ändern, erstellen Sie
``app/WEB-INF/classes/crawler/client+playwrightClient.xml`` und definieren
die Komponente ``playwrightClient`` neu.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``browserName``
     - Zu verwendender Browser: ``chromium``, ``firefox`` oder ``webkit``
     - ``chromium``
   * - ``launchOptions``
     - Startoptionen des Browsers (``BrowserType.LaunchOptions``)
     - ``headless=true``
   * - ``newContextOptions``
     - Optionen des Browser-Kontexts (``Browser.NewContextOptions``)
     - (keine)
   * - ``downloadTimeout``
     - Obergrenze für das Warten auf einen Dateidownload (Sekunden)
     - ``15``
   * - ``closeTimeout``
     - Obergrenze für das Warten auf das Beenden des Browsers (Sekunden)
     - ``15``

Konfigurationsbeispiel
~~~~~~~~~~~~~~~~~~~~~~

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
        "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
        <include path="crawler/container.xml" />
        <component name="playwrightClient"
            class="org.codelibs.fess.crawler.client.http.PlaywrightClient"
            instance="prototype">
            <property name="downloadTimeout">60</property>
            <property name="closeTimeout">30</property>
            <property name="launchOptions">
                <component
                    class="com.microsoft.playwright.BrowserType$LaunchOptions"
                    instance="prototype">
                    <property name="headless">true</property>
                </component>
            </property>
        </component>
    </components>

.. note::
   Wenn Sie ``playwrightClient`` neu definieren, wird die
   Komponentendefinition aus der ``crawler/client++.xml`` des Plugins
   vollständig ersetzt. Eigenschaften, die Sie nicht angeben, kehren zu ihren
   Standardwerten zurück; geben Sie daher wie im obigen Beispiel alle
   benötigten Eigenschaften an. Kopieren Sie außerdem die
   ``crawler/client++.xml`` nicht einfach an diese Stelle: Dieselbe Komponente
   wäre dann doppelt registriert und der Start würde fehlschlagen.

.. warning::
   ``downloadTimeout`` und ``closeTimeout`` werden in Sekunden angegeben,
   ``navigationTimeout``, ``renderedStateTimeout`` und
   ``contentWaitDuration`` dagegen in Millisekunden. Achten Sie darauf, sie
   nicht zu verwechseln.

Blockieren unnötiger Ressourcen
-------------------------------

``client.blockedResourceTypes`` nimmt eine kommagetrennte Liste der
Ressourcentypen entgegen, die der Browser nicht abrufen soll. Zulässig sind
die Ressourcentypen von Playwright (``stylesheet``, ``image``, ``media``,
``font``, ``script``, ``texttrack``, ``xhr``, ``fetch``, ``eventsource``,
``websocket``, ``manifest``, ``other``, ``ping``, ``cspreport`` und
``beacon``). Standardmäßig wird nichts blockiert.

``image``, ``media``, ``font``, ``ping``, ``beacon`` und ``cspreport`` sind
die Typen, die sich gefahrlos angeben lassen. Bei den letzten dreien handelt
es sich um Tracker-Verkehr nach Beacon-Art, den nichts auf der Seite
zurückliest.

::

    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

Geben Sie nur Typen an, die ein Crawl nicht liest. Wenn weniger Ressourcen abgerufen werden, die eine Seite nur für die Anzeige
benötigt (etwa Bilder und Schriftarten), verringern sich sowohl die Dauer eines
Crawls als auch das übertragene Datenvolumen.

.. warning::
   Geben Sie ``document`` nicht an. Der Abruf der Seite selbst würde blockiert
   und der Crawl käme nicht zustande; der Wert wird daher mit einer Warnung
   ignoriert.

.. note::
   Auch ein Typ, der nicht in der obigen Liste steht, wird mit einer Warnung
   gemeldet. Ein Tippfehler im Plural wie ``images`` passt auf keine Anfrage
   und blockiert daher nichts. Die Liste ist die Vereinigung der Typen, die
   die drei Browser-Engines melden; einige Typen werden vom jeweils
   verwendeten Browser deshalb nie gemeldet: ``texttrack`` meldet nur
   Chromium, und WebKit meldet weder ``media`` noch ``manifest``. Die Angabe
   eines Typs, der nicht gemeldet wird, blockiert einfach nichts.

.. note::
   Das Blockieren von ``script`` oder ``xhr`` verhindert das Rendern durch
   JavaScript, womit der Einsatz von Playwright sinnlos wird. Für einen Crawl,
   der ausschließlich serverseitig gerenderte Seiten erfasst, ist es nützlich;
   wählen Sie jedoch normalerweise aus den oben genannten Typen aus, die sich
   gefahrlos angeben lassen.

Änderungen in 15.8
------------------

Beim Upgrade von 15.7 oder älter hat sich das Verhalten des
Playwright-Crawlers wie folgt geändert.

- **User-Agent**: Der User-Agent der Crawl-Konfiguration wird jetzt
  tatsächlich vom Browser gesendet. In 15.7 und älter wurde der
  Browser-Standardwert ``HeadlessChrome/...`` gesendet. Bei Sites, die ihre
  Antwort je nach User-Agent unterschiedlich ausgeben, kann sich der
  abgerufene Inhalt ändern.

- **Anfrage-Header**: Die Anfrage-Header der Crawl-Konfiguration werden jetzt
  auf den Browser angewendet. Kommt derselbe Header-Name mehrfach vor, werden
  die Werte zu einem einzigen kommagetrennten Wert zusammengefasst.

- **Downloads über eine Weiterleitung**: Die aufgezeichnete URL ist jetzt das
  Weiterleitungsziel (die URL, die die Datei tatsächlich zurückgegeben hat).
  Ist das Weiterleitungsziel eine URL außerhalb des Crawl-Bereichs, wird sie
  als außerhalb des Bereichs ausgeschlossen.

- **Warten auf** ``renderedState``: Eine Zeitüberschreitung während des
  Wartens gilt nicht mehr als Fehler; der zu diesem Zeitpunkt geladene Inhalt
  wird unverändert verwendet. Auch Seiten, die ``NETWORKIDLE`` nie erreichen,
  können indiziert werden.

- **Angabe von Timeouts**: ``client.navigationTimeout`` und
  ``client.renderedStateTimeout``, die die Ladezeit der gesamten Seite
  begrenzen, wurden hinzugefügt. ``client.connectionTimeout`` und
  ``client.soTimeout`` sind Timeouts pro Socket und werden nicht auf den
  Browser angewendet.

Referenzinformationen
=====================

- :doc:`crawler-basic` - Grundlegende Crawler-Konfiguration
- :doc:`crawler-thumbnail` - Thumbnail-Konfiguration
- :doc:`setup-memory` - Speicherkonfiguration
- :doc:`admin-logging` - Protokollkonfiguration
- :doc:`search-advanced` - Erweiterte Suchkonfiguration
