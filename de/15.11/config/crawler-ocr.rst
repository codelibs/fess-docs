=====================================================
OCR-Konfiguration (Texterkennung in Bildern)
=====================================================

Übersicht
=========

|Fess| extrahiert Text aus Dokumenten mit Apache Tika.
Der Tesseract-OCR-Parser von Tika ist in |Fess| enthalten. Wenn Sie ihn aktivieren, erkennt |Fess| Text in Bildern und gescannten PDFs und macht ihn durchsuchbar.

OCR wird ausgeführt, wenn beide der folgenden Bedingungen erfüllt sind:

- Der Befehl ``tesseract`` ist auf dem Host installiert, auf dem der Crawler-Prozess von |Fess| läuft
- OCR ist in |Fess| aktiviert, entweder für alle Crawl-Konfigurationen (``crawler.document.ocr.enabled``) oder für eine einzelne Crawl-Konfiguration (siehe unten)

OCR ist standardmäßig deaktiviert.
Ist ``tesseract`` nicht installiert, überspringt |Fess| die OCR. Es tritt kein Fehler auf.

Wofür OCR gilt
==============

Bei aktivierter OCR gilt sie für Folgendes:

- Bilddateien (PNG, JPEG, TIFF, GIF, BMP, WebP usw.)
- In Dokumente eingebettete Bilder, die Tika verarbeitet (z. B. Office-Dateien)
- PDFs mit leerer Textebene (gescannte PDFs)

Behandlung gescannter PDFs
--------------------------

|Fess| extrahiert Text aus PDFs normalerweise mit PDFBox.
Ist OCR aktiviert und erhält PDFBox aus einem PDF überhaupt keinen Text, extrahiert |Fess| das PDF erneut über Tika.
Tika rendert die Seiten als Bilder und führt OCR darauf aus.

.. note::
   PDFs, die bereits Text enthalten, werden nicht per OCR verarbeitet.
   Gemischte PDFs, bei denen nur einige Seiten gescannte Bilder sind, werden nicht abgedeckt.

Tesseract installieren
======================

Installieren Sie Tesseract auf dem Host, auf dem |Fess| läuft.
Um japanischen Text zu erkennen, benötigen Sie außerdem die japanischen Trainingsdaten (traineddata).

Der Befehl ``tesseract`` (und ImageMagick, falls Sie es verwenden) muss im ``PATH`` des |Fess|-Crawler-Prozesses gefunden werden. Den Pfad von ``tesseract`` können Sie nicht mehr in ``tika.xml`` festlegen, da |Fess| 15.11 diese Datei nicht liest.

Debian / Ubuntu::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-jpn

RHEL / Rocky Linux / AlmaLinux (EPEL zuvor aktivieren)::

    $ sudo dnf install tesseract tesseract-langpack-jpn

Die installierten Sprachen prüfen Sie mit folgendem Befehl::

    $ tesseract --list-langs

OCR aktivieren
==============

Legen Sie in ``fess_config.properties`` die folgenden Eigenschaften fest.

- ZIP-Paket: ``app/WEB-INF/classes/fess_config.properties``
- RPM/DEB-Paket: ``/etc/fess/fess_config.properties``

::

    # OCR aktivieren (Standard: false)
    crawler.document.ocr.enabled=true

    # Tesseract-Sprache(n), mit + verbunden (Standard: eng)
    crawler.document.ocr.language=jpn+eng

    # Timeout in Sekunden für einen Tesseract-Lauf (Standard: 120)
    crawler.document.ocr.timeout=120

    # Maximale Größe in Byte eines PDF, auf das OCR angewendet wird (0 für unbegrenzt, Standard: 0)
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Eigenschaft
     - Standard
     - Beschreibung
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - Mit ``true`` wird OCR aktiviert.
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Tesseract-Sprache(n). Mehrere Sprachen werden mit ``+`` verbunden (z. B. ``jpn+eng``). Die passenden Trainingsdaten (traineddata) müssen installiert sein. Vereinfachtes Chinesisch ist ``chi_sim``, traditionelles Chinesisch ``chi_tra``.
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Timeout für einen Tesseract-Lauf (ein Bild oder eine PDF-Seite) in Sekunden.
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - Auf ein PDF, das größer als diese Größe in Byte ist, wird keine OCR angewendet. ``0`` bedeutet unbegrenzt. Siehe :ref:`ocr-pdf-max-size`.

Sie können diese Einstellungen auch als JVM-Systemeigenschaften angeben.
Geben Sie sie zum Beispiel in ``FESS_JAVA_OPTS`` an. Das ist in Docker-Umgebungen praktisch.

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng

.. note::
   Starten Sie |Fess| nach einer Änderung dieser Einstellungen neu.

.. _ocr-pdf-max-size:

OCR für große PDFs überspringen
-------------------------------

Gescannte PDFs großer Zeichnungen oder Karten benötigen für die OCR viel Zeit und Speicher.
Mit ``crawler.document.ocr.pdf.max.size`` wird auf ein PDF, das größer als die angegebene Größe ist, keine OCR angewendet.
Um zum Beispiel PDFs über 10 MB auszunehmen, geben Sie Folgendes an::

    crawler.document.ocr.pdf.max.size=10485760

Ein PDF über dieser Größe wird trotzdem indexiert und ist zum Beispiel über den Dateinamen auffindbar. Der Inhalt eines gescannten PDFs ohne Text bleibt leer.
Die Textextraktion aus PDFs mit Text ändert sich nicht. Eine übersprungene OCR wird in ``fess-crawler.log`` protokolliert.

Ein PDF über der :doc:`maximalen Dateigröße für die Indexierung <crawler-basic>` (standardmäßig 10 MB) wird unabhängig von dieser Eigenschaft ohne Inhalt indexiert, und es wird keine OCR angewendet (mit ``crawler.ignore.max.content.length.exception=false`` wird es gar nicht indexiert).
Um OCR auf PDFs über 10 MB anzuwenden, erhöhen Sie diese Grenze in ``fess_config.properties``. Um die Grenze für PDFs zum Beispiel auf 50 MB zu setzen::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- Geprüft wird nur die Dateigröße, nicht die Seitenzahl. Auch auf ein mehrseitiges gescanntes PDF über dieser Größe wird keine OCR angewendet. Auf ein PDF innerhalb der Größe wird OCR auch dann angewendet, wenn seine Seiten groß sind.
- Die Grenze gilt auch, wenn eine Crawl-Konfiguration ``config.tika.tesseract.config`` angibt.
- Die Grenze gilt für PDF-Anhänge von E-Mails (EML). Sie gilt nicht für PDFs in ZIP-Dateien, für Bilddateien und für in Dokumente eingebettete Bilder.

OCR mit Docker verwenden
========================

Um OCR in einer Docker-Umgebung zu nutzen, fügen Sie dem |Fess|-Image Tesseract hinzu.
Erstellen Sie mit ``compose/tesseract/Dockerfile`` aus `docker-fess <https://github.com/codelibs/docker-fess>`__ ein Image mit Tesseract.

Beispiel für ``compose/tesseract/Dockerfile``::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

Die zu installierenden Sprachen geben Sie im Build-Argument ``TESSERACT_LANGS`` als durch Leerzeichen getrennte traineddata-Namen an (Standard ``eng jpn``). Um beispielsweise vereinfachtes Chinesisch zu lesen, setzen Sie ``TESSERACT_LANGS`` auf ``eng chi_sim`` und ``crawler.document.ocr.language`` auf ``eng+chi_sim``.

Ersetzen Sie in ``compose/compose.yaml`` die Zeile ``image:`` durch den folgenden ``build:``-Block und aktivieren Sie die Zeile ``FESS_JAVA_OPTS``.

::

    services:
      fess01:
        # image: ghcr.io/codelibs/fess:15.11.0
        build:
          context: ./tesseract
          args:
            TESSERACT_LANGS: "${TESSERACT_LANGS:-eng jpn}"
        container_name: fess01
        environment:
          - "SEARCH_ENGINE_HTTP_URL=http://search01:9200"
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng"

Erstellen Sie nach der Änderung das Image neu und starten Sie die Container::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   Wenn Sie ein Basis-Image verwenden, das nicht auf Alpine basiert (z. B. ``-noble``), installieren Sie Tesseract statt mit ``apk`` mit dem Paketmanager der jeweiligen Distribution.
   Die Standard-Repositorys von Amazon Linux 2023 enthalten kein Paket ``tesseract``. Verwenden Sie für OCR daher das Alpine- oder das ``-noble``-Image.

Weitere Informationen finden Sie unter :doc:`../install/install-docker`.

Einstellungen pro Crawl-Konfiguration
=====================================

Wenn Sie in den „Konfigurationsparametern“ einer Crawl-Konfiguration ``config.tika.tesseract.config`` angeben, können Sie die OCR-Einstellungen nur für diese Crawl-Konfiguration überschreiben.

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties`` ist ein Klassenpfad-Ressourcenname, kein Dateisystempfad.
Legen Sie die Datei im Konfigurationsverzeichnis von |Fess| ab, das im Klassenpfad des Crawlers liegt.

- ZIP-Paket: ``app/WEB-INF/classes/``
- RPM/DEB-Paket: ``/etc/fess/``

In ``tesseract.properties`` schreiben Sie Eigenschaften der Tika-Klasse ``TesseractOCRConfig``.
Zuverlässig angewendet werden nur einfache Schlüssel wie ``language`` und ``timeoutMillis``.

::

    language=jpn
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` ist in Millisekunden angegeben (die globale Einstellung ``crawler.document.ocr.timeout`` ist in Sekunden angegeben).
Den Schlüssel ``timeoutSeconds`` von Tika 3 wandelt |Fess| in ``timeoutMillis`` um (Wert mal 1000) und schreibt eine Warnung in ``fess-crawler.log``.
Ein Schlüssel, den ``TesseractOCRConfig`` nicht setzen kann, wird ignoriert; |Fess| schreibt dafür eine Warnung in dieselbe Protokolldatei.
``tesseractPath``, ``tessdataPath`` und ``imageMagickPath`` haben in dieser Datei keine Wirkung.

Die Datei wird nicht mit den globalen Einstellungen zusammengeführt: Eine Eigenschaft, die in der Datei nicht gesetzt ist, hat den Standardwert von Tika und nicht den Wert von ``crawler.document.ocr.*``. Der Standardwert von ``language`` ist ``eng``, der von ``timeoutMillis`` ist ``120000`` und der von ``preserveInterwordSpacing`` ist ``false``.
Schreiben Sie ``language`` immer in diese Datei.
Wenn Sie Japanisch, Chinesisch oder Koreanisch erkennen, schreiben Sie auch ``preserveInterwordSpacing=true``; für die globalen Einstellungen setzt |Fess| diesen Wert. Ohne ihn setzt Tesseract ein Leerzeichen zwischen die Zeichen (zum Beispiel ``請 求 書``), und eine Suche nach ``請求書`` findet das Dokument nicht.

Die Angabe von ``config.tika.tesseract.config`` schaltet außerdem OCR für diese Crawl-Konfiguration ein oder aus:

- OCR läuft für die Crawl-Konfiguration auch dann, wenn ``crawler.document.ocr.enabled`` auf ``false`` steht. Das gilt für Bilder, für in Dokumente eingebettete Bilder und für gescannte PDFs. Der Befehl ``tesseract`` ist weiterhin erforderlich.
- Um OCR für die Crawl-Konfiguration auszuschalten, obwohl ``crawler.document.ocr.enabled`` auf ``true`` steht, schreiben Sie ``skipOcr=true`` in die Datei.

Betriebshinweise
================

- OCR ist rechenintensiv und verlangsamt das Crawling erheblich. Erwägen Sie, die Anzahl der Crawler-Threads zu verringern oder OCR nur für die Crawl-Konfigurationen zu aktivieren, die sie benötigen.
- Bei neuen Web-Crawl-Konfigurationen schließt das standardmäßige Ausschlussmuster Bild-URLs (jpg, png, gif usw.) aus. Um Bilder auf einer Website zu crawlen, entfernen Sie diese aus „Ausgeschlossene URLs“. Beim Dateisystem-Crawl werden Bilder ebenfalls gecrawlt.
- Auch die Größenbeschränkungen des Crawlers gelten. Die Größenbeschränkung für die Indexierung je Dateityp (Standard: 10 MB) finden Sie unter :doc:`crawler-basic`.
- Die OCR-Genauigkeit hängt von der Qualität des Scans ab. Handschrift wird im Allgemeinen nicht gut erkannt.
- Tesseract erkennt die Ausrichtung einer auf dem Kopf stehenden Seite mit wenig Text unter Umständen nicht; scannen Sie Seiten daher aufrecht.
- Dateien, die vor dem Aktivieren von OCR indexiert wurden, werden nicht automatisch per OCR verarbeitet. Bei aktiviertem inkrementellem Crawling („Letzte Änderung prüfen“ in :doc:`../admin/general-guide`) wird eine Datei, deren Änderungszeit sich nicht geändert hat, beim erneuten Crawling nicht noch einmal abgerufen. Um OCR auf diese Dateien anzuwenden, deaktivieren Sie „Letzte Änderung prüfen“ für einen Crawl, oder löschen Sie die Dokumente aus dem Index und crawlen Sie erneut.

Hinweise zum Upgrade
====================

Bis 15.8 schloss die mitgelieferte ``tika.xml`` ``org.apache.tika.parser.ocr.TesseractOCRParser`` aus, sodass OCR auch mit ``crawler.document.ocr.enabled=true`` ausgeschaltet blieb.
Die ``tika.xml`` von 15.9 schloss diesen Parser nicht mehr aus.
15.11 verwendet Apache Tika 4, das keine XML-Konfigurationsdatei hat. |Fess| liefert ``tika.xml`` nicht mehr mit und liest sie nicht. OCR wird über ``crawler.document.ocr.enabled`` eingeschaltet. Ausgeschaltet bleibt OCR außerdem, wenn die Tesseract-Properties-Datei der Crawl-Konfiguration ``skipOcr=true`` setzt, wenn der Befehl ``tesseract`` fehlt oder wenn die OCR-Einstellungen ungültig sind.

Zu einer ``tika.xml``, die von einer früheren Version übrig ist, und zu den Properties-Dateien einer Crawl-Konfiguration siehe :ref:`upgrade-1510-tika`.

OCR überprüfen
==============

1. Legen Sie eine Dateisystem-Crawl-Konfiguration für einen Ordner an, der ein gescanntes Bild (ein Bild mit Text) enthält.
2. Führen Sie den Crawl aus.
3. Suchen Sie nach einem Wort, das im Bild vorkommt, und prüfen Sie, ob das Bild in den Suchergebnissen erscheint.

Erscheint das Bild nicht, prüfen Sie Folgendes:

- ``tesseract --list-langs`` listet die verwendete Sprache auf
- ``crawler.document.ocr.enabled`` ist ``true``
- ``fess-crawler.log`` des Crawls zeigt ``OCR is enabled`` (die Warnung ``Tesseract OCR is not available`` bedeutet, dass |Fess| Tesseract nicht verwenden kann)
