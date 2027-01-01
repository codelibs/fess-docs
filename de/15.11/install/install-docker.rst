=====================================
Installation mit Docker (Detailliert)
=====================================

Diese Seite beschreibt die Installationsschritte von |Fess| mit Docker und Docker Compose.
Mit Docker können Sie schnell und einfach eine |Fess|-Umgebung einrichten.

Voraussetzungen
================

- Die in :doc:`prerequisites` beschriebenen Systemanforderungen sind erfüllt
- Docker 20.10 oder höher ist installiert
- Docker Compose 2.0 oder höher ist installiert

Überprüfung der Docker-Installation
====================================

Überprüfen Sie die Version von Docker und Docker Compose mit folgenden Befehlen.

::

    $ docker --version
    $ docker compose version

.. note::

   Bei Verwendung einer älteren Version von Docker Compose verwenden Sie den Befehl ``docker-compose``.
   Diese Dokumentation verwendet das neue ``docker compose``-Befehlsformat.

Über Docker-Images
===================

Wenn Sie |Fess| mit Docker Compose starten, laufen die folgenden zwei Container:

- |Fess| (``fess01``): das Volltext-Suchsystem selbst
- **OpenSearch** (``search01``): die Suchmaschine

Das offizielle Docker-Image wird auf der `GitHub Container Registry <https://github.com/codelibs/docker-fess/pkgs/container/fess>`__ veröffentlicht.
Die Compose-Dateien und die Startanleitung werden im Repository `docker-fess <https://github.com/codelibs/docker-fess>`__ verwaltet.

Schritt 1: Abrufen der Docker Compose-Dateien
==============================================

Für den Start mit Docker Compose werden folgende Dateien benötigt.

Methode 1: Dateien einzeln herunterladen
-----------------------------------------

Laden Sie folgende Dateien herunter:

::

    $ mkdir fess-docker
    $ cd fess-docker
    $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
    $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

Methode 2: Repository mit Git klonen
-------------------------------------

Wenn Git installiert ist, können Sie auch das gesamte Repository klonen:

::

    $ git clone --depth 1 --branch v15.11.0 https://github.com/codelibs/docker-fess.git
    $ cd docker-fess/compose

Schritt 2: Überprüfung der Docker Compose-Dateien
==================================================

Inhalt von ``compose.yaml``
----------------------------

``compose.yaml`` enthält die Konfiguration von |Fess| selbst (dem ``fess01``-Dienst).

Hauptkonfigurationspunkte:

- **Portnummer**: Port der |Fess|-Weboberfläche (Standard: 8080)
- **Umgebungsvariablen**: z. B. das OpenSearch-Verbindungsziel (``SEARCH_ENGINE_HTTP_URL``) oder der Pfad der Wörterbuchdateien (``FESS_DICTIONARY_PATH``)
- **Startreihenfolge**: Über ``depends_on`` ist konfiguriert, dass der Start erst erfolgt, nachdem OpenSearch (``search01``) einen normalen Zustand erreicht hat

Inhalt von ``compose-opensearch3.yaml``
----------------------------------------

``compose-opensearch3.yaml`` enthält die Konfiguration der Suchmaschine (des ``search01``-Dienstes, OpenSearch).

Hauptkonfigurationspunkte:

- **OpenSearch-Image**: das verwendete OpenSearch-Image (``ghcr.io/codelibs/fess-opensearch``)
- **Speichereinstellungen**: JVM-Heap-Größe
- **Volumes**: Volumes zur Datenpersistenz (``search01_data``: Indexdaten, ``search01_dictionary``: Wörterbuchdateien)

Anpassung der Konfiguration (Optional)
-----------------------------------------

Wenn Sie die Standardkonfiguration ändern möchten, bearbeiten Sie ``compose.yaml``.

Beispiel: Änderung der Portnummer::

    services:
      fess01:
        ports:
          - "9080:8080"  # Zuordnung zu Port 9080 auf dem Host

Beispiel: Änderung der Speichereinstellungen::

    services:
      fess01:
        environment:
          - "FESS_HEAP_SIZE=2g"  # Fess-Heap-Größe auf 2 GB setzen

Image-Typen und Thumbnails
--------------------------

Die Docker-Images von |Fess| gibt es in mehreren Varianten, die sich durch ein Tag-Suffix (``-noble``, ``-al2023`` usw.) unterscheiden. Das Standard-Image ohne Suffix (Alpine-basiert) enthält nicht die externen Werkzeuge, die Thumbnails von Bildern, PDF-Dateien und Office-Dokumenten erzeugen (ImageMagick, poppler-utils, unoconv und LibreOffice). Mit diesem Image werden nur für HTML-Seiten Thumbnails erzeugt; für Bilder, PDF-Dateien und Office-Dokumente entstehen keine Thumbnails.

Benötigen Sie diese Thumbnails, setzen Sie ``image`` in ``compose.yaml`` auf ein Tag mit dem Suffix ``-noble``, das die Werkzeuge enthält.

::

    services:
      fess01:
        image: ghcr.io/codelibs/fess:15.11.0-noble

Die folgende Tabelle zeigt, was die einzelnen Images unterstützen.

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Tag
     - Bilder und PDF
     - Office-Dokumente
   * - ``15.11.0-noble``
     - Wird erzeugt
     - Wird erzeugt
   * - ``15.11.0-al2023``
     - Wird erzeugt
     - Wird nicht erzeugt
   * - ``15.11.0``, ``15.11.0-slim``, ``15.11.0-slim-noble``, ``15.11.0-slim-al2023``
     - Wird nicht erzeugt
     - Wird nicht erzeugt

Das Thumbnail einer HTML-Seite wird bei jedem Image aus einem Bild auf der Seite erzeugt. Damit Thumbnails angezeigt werden, aktivieren Sie außerdem die Thumbnail-Anzeige in den allgemeinen Einstellungen der Verwaltungsoberfläche. Details finden Sie unter :doc:`../config/crawler-thumbnail`.

.. warning::

   Geben Sie für das Image ein Tag mit Version an, etwa ``15.11.0``. Verwenden Sie nicht das Tag ``latest``. Wenn Sie ``docker pull ghcr.io/codelibs/fess`` ohne Tag ausführen oder bei ``image`` ``latest`` angeben, wird ``latest`` verwendet.

Schritt 3: Starten der Docker-Container
========================================

Grundlegender Start
--------------------

Starten Sie |Fess| und OpenSearch mit folgendem Befehl:

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   - Mit der Option ``-f`` werden mehrere Compose-Dateien angegeben
   - Mit der Option ``-d`` wird im Hintergrund ausgeführt

Überprüfung der Startprotokolle::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

Drücken Sie ``Ctrl+C``, um die Protokollanzeige zu beenden.

Überprüfung des Starts
------------------------

Überprüfen Sie den Status der Container::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml ps

Vergewissern Sie sich, dass folgende Container gestartet sind:

- ``fess01``
- ``search01``

.. tip::

   Der Start kann einige Minuten dauern. Zuerst erreicht OpenSearch (``search01``) einen normalen Zustand, danach startet |Fess| (``fess01``).
   Überprüfen Sie mit ``docker compose ... ps`` den Status der einzelnen Container; sobald ``fess01`` gestartet ist, können Sie im Browser auf http://localhost:8080/ zugreifen.

Schritt 4: Zugriff über den Browser
====================================

Nach Abschluss des Starts greifen Sie auf folgende URL zu:

- **Suchseite**: http://localhost:8080/
- **Verwaltungsseite**: http://localhost:8080/admin

Die Suchseite ist ``standard``, das mit |Fess| mitgelieferte Theme. Wie Sie ihr Aussehen
ändern, lesen Sie unter :doc:`../admin/theme-guide`.

Standard-Administratorkonto:

- Benutzername: ``admin``
- Passwort: ``admin``

.. warning::

   **Wichtiger Sicherheitshinweis**

   Bei der ersten Anmeldung mit diesem Passwort werden Sie aufgefordert, ein neues festzulegen; bis Sie es geändert haben, ist in dieser Sitzung nichts anderes möglich.
   Weitere Informationen finden Sie unter :doc:`security`.

Aktivierung des KI-Suchmodus (LLM-Plugins)
============================================

Seit |Fess| 15.6 wurde die Funktion des KI-Suchmodus (RAG Chat) als ``fess-llm-*``-Plugins ausgelagert.
Das offizielle Repository `docker-fess <https://github.com/codelibs/docker-fess>`__ enthält Overlay-Dateien für die wichtigsten LLM-Anbieter.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Overlay
     - Verwendung
   * - ``compose-ollama.yaml``
     - Ollama (lokales LLM, startet zusätzlichen ``ollama01``-Dienst)
   * - ``compose-gemini.yaml``
     - Google Gemini (Cloud-API)
   * - ``compose-openai.yaml``
     - OpenAI (Cloud-API)

Jedes Overlay lädt automatisch das entsprechende Plugin über ``FESS_PLUGINS`` und aktiviert RAG Chat, indem es
``-Dfess.config.rag.chat.enabled=true`` in ``FESS_JAVA_OPTS`` setzt.
Bei Gemini und OpenAI, die Cloud-APIs verwenden, wird zusätzlich über ``-Dfess.system.rag.llm.name`` der verwendete Anbieter angegeben,
und es werden der API-Schlüssel (``rag.llm.<provider>.api.key``) sowie das Modell (``rag.llm.<provider>.model``) konfiguriert.
Bei Ollama wird der Standardwert von ``rag.llm.name`` (``ollama``) unverändert verwendet, sodass keine explizite Angabe erforderlich ist,
und es wird lediglich das Verbindungsziel (``rag.llm.ollama.api.url``) konfiguriert.

Beispiel für die Verwendung von Gemini::

    $ export GEMINI_API_KEY="AIzaSy..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-gemini.yaml up -d

Beispiel für die Verwendung von OpenAI::

    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

.. note::

   Das verwendete Modell kann über die Umgebungsvariablen ``GEMINI_MODEL`` und ``OPENAI_MODEL`` geändert werden
   (die Standardwerte sind ``gemini-3.5-flash-lite`` bzw. ``gpt-6-luna``).

Beispiel für die Verwendung von Ollama::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

.. warning::

   Der ``ollama01``-Dienst in ``compose-ollama.yaml`` ist standardmäßig so definiert, dass er eine NVIDIA-GPU verwendet
   (dafür ist das `NVIDIA Container Toolkit <https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html>`__ erforderlich).
   Wenn Sie in einer Umgebung ohne GPU ausführen, entfernen oder kommentieren Sie den ``deploy:``-Block (die GPU-Angabe unter ``reservations``) in ``compose-ollama.yaml``.

.. tip::

   Nach dem Start können Sie in der Verwaltungsoberfläche unter „System > Allgemein“ den verwendeten LLM-Anbieter (``rag.llm.name``)
   und anbieterspezifische Einstellungen ändern. Diese Änderungen werden jedoch in einer Konfigurationsdatei innerhalb des Containers gespeichert
   und gehen daher verloren, wenn der Container neu erstellt wird (``docker compose down`` gefolgt von ``up``).
   Um die Einstellungen dauerhaft zu speichern, geben Sie sie wie in den obigen Beispielen über ``FESS_JAVA_OPTS`` in der Compose-Datei an.

Datenpersistenz
================

Alle Daten von |Fess| (Index, gecrawlte Dokumente, Benutzerinformationen, Einstellungen usw.) werden in OpenSearch gespeichert.
Da diese Daten in den Volumes von OpenSearch persistiert werden, bleiben sie auch nach dem Löschen der Container erhalten.
Der Container von |Fess| selbst (``fess01``) ist zustandslos und besitzt kein eigenes Volume.

Überprüfung der Volumes::

    $ docker volume ls

Die in ``compose-opensearch3.yaml`` definierten Hauptvolumes:

- ``search01_data``: Indexdaten von OpenSearch (enthält alle Daten von |Fess|)
- ``search01_dictionary``: Wörterbuchdateien

.. note::

   Dem Volume-Namen von Docker Compose wird der Projektname (standardmäßig der Name des Verzeichnisses, in dem sich die Compose-Datei befindet) als Präfix vorangestellt.
   Wenn Sie beispielsweise im Verzeichnis ``compose`` starten, lautet der tatsächliche Volume-Name z. B. ``compose_search01_data``.

.. important::

   Beim Löschen der Container werden die Volumes nicht gelöscht.
   Um Volumes zu löschen, muss explizit der Befehl ``docker volume rm`` ausgeführt werden.

Stoppen der Docker-Container
=============================

Container stoppen::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop

Container stoppen und löschen::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Der Befehl ``down`` löscht die Container, aber nicht die Volumes.
   Wenn Sie auch die Volumes (z. B. ``search01_data``) löschen möchten, fügen Sie die Option ``-v`` hinzu::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

   **Achtung**: Wenn Sie diesen Befehl ausführen, werden alle in OpenSearch gespeicherten Daten gelöscht.

Erweiterte Konfiguration
==========================

Anpassung der Umgebungsvariablen
-----------------------------------

Durch Hinzufügen oder Ändern von Umgebungsvariablen in ``compose.yaml`` sind detaillierte Konfigurationen möglich.

Hauptumgebungsvariablen:

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Umgebungsvariable
     - Beschreibung
   * - ``FESS_HEAP_SIZE``
     - |Fess|-JVM-Heap-Größe (Standardwert des Docker-Images: 512m)
   * - ``FESS_JAVA_OPTS``
     - Angabe zusätzlicher JVM-Optionen (z. B. Überschreiben von Einstellungen mittels ``-Dfess.config.*``)
   * - ``FESS_PLUGINS``
     - Beim Start automatisch zu installierende Plugins (durch Leerzeichen getrenntes Format ``name:version``. Beispiel: ``fess-ds-wikipedia:15.11.0``)
   * - ``SEARCH_ENGINE_HTTP_URL``
     - HTTP-Endpunkt von OpenSearch (Standardwert in ``compose.yaml``: ``http://search01:9200``)
   * - ``SEARCH_ENGINE_TYPE``
     - Der Typ der Suchmaschine (``default``, ``vanilla`` oder ``aws``). ``vanilla`` erfordert ein Image ab |Fess| 15.9; verwenden Sie bei älteren Images ``cloud`` (siehe :doc:`../config/search-engine-type`). Bei den 15.8-Images gibt nur die ``-noble``-Variante den Wert an |Fess| weiter.
   * - ``SEARCH_ENGINE_USERNAME`` / ``SEARCH_ENGINE_PASSWORD``
     - Anmeldedaten für die Verbindung zu einem OpenSearch mit aktivierter Authentifizierung
   * - ``FESS_DICTIONARY_PATH``
     - Pfad der Wörterbuchdateien (mit OpenSearch gemeinsam genutztes Verzeichnis)
   * - ``FESS_PORT``
     - Port, auf dem |Fess| innerhalb des Containers lauscht (Standardwert: 8080)

Beispiel::

    services:
      fess01:
        environment:
          - "FESS_HEAP_SIZE=4g"

.. note::

   Wenn Sie die Zeitzone ändern möchten, geben Sie in ``FESS_JAVA_OPTS`` beispielsweise ``-Duser.timezone=Asia/Tokyo`` an.

Anwendung von Konfigurationsdateien
--------------------------------------

Detaillierte Einstellungen von |Fess| werden in der Datei ``fess_config.properties`` beschrieben.
Im Docker-Image befindet sich ``fess_config.properties`` unter ``/etc/fess`` im Container.
Um die Einstellungen in der Docker-Umgebung zu übernehmen, gibt es folgende Methoden.

Methode 1: Konfigurationsdatei mounten
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``/etc/fess`` enthält auch andere Konfigurationsdateien, die für den Betrieb von |Fess| erforderlich sind. Wenn Sie dieses Verzeichnis direkt durch ein Mount ersetzen, schlägt der Start fehl.
Verwenden Sie stattdessen das Override-Verzeichnis ``/opt/fess``, das an den Anfang des Klassenpfads angehängt wird (im Ausgangszustand ist es leer).

1. Erstellen Sie auf der Host-Seite ein Verzeichnis zur Bereitstellung der Konfigurationsdatei::

       $ mkdir -p /path/to/fess-config

2. Holen Sie die Vorlage der Konfigurationsdatei (nur beim ersten Mal)::

       $ curl -o /path/to/fess-config/fess_config.properties https://raw.githubusercontent.com/codelibs/fess/refs/tags/fess-15.11.0/src/main/resources/fess_config.properties

3. Bearbeiten Sie ``/path/to/fess-config/fess_config.properties`` und tragen Sie die erforderlichen Einstellungen ein::

       # Beispiel
       crawler.document.cache.enabled=false
       adaptive.load.control=20
       query.facet.fields=label,host

4. Fügen Sie im ``fess01``-Dienst von ``compose.yaml`` einen Volume-Mount hinzu::

       services:
         fess01:
           volumes:
             - /path/to/fess-config/fess_config.properties:/opt/fess/fess_config.properties

5. Starten Sie den Container::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Da ``/opt/fess`` an den Anfang des Klassenpfads angehängt wird, hat die hier abgelegte ``fess_config.properties``
   Vorrang vor der im Image enthaltenen ``/etc/fess/fess_config.properties``.
   Property-Dateien werden dateiweise geladen und nicht Eintrag für Eintrag zusammengeführt.
   Ein Eintrag, der in Ihrer Datei fehlt, führt nicht zu einem Fehler: |Fess| verwendet den mit seiner Version ausgelieferten Standardwert und schreibt pro Eintrag eine Warnung ins Protokoll.
   Eine Datei, die nur die zu ändernden Einträge enthält, funktioniert daher. Um die Warnungen zu vermeiden, gehen Sie wie in Schritt 2 von der vollständigen Datei aus.
   Wenn Sie nur einzelne Einträge ändern möchten, verwenden Sie die im Folgenden beschriebene „Methode 2“.
   Ist ein Eintrag sowohl in dieser Datei als auch mit ``-Dfess.config.`` (Methode 2) gesetzt, gilt der mit ``-D`` gesetzte Wert.

Methode 2: Konfiguration über Systemeigenschaften
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sie können die Konfigurationseinträge von ``fess_config.properties`` über Umgebungsvariablen als Systemeigenschaften überschreiben.

Konfigurationseinträge, die in ``fess_config.properties`` stehen (z. B. ``crawler.document.cache.enabled=false``),
geben Sie im Format ``-Dfess.config.Einstellungsname=Wert`` an.

Fügen Sie den Umgebungsvariablen des ``fess01``-Dienstes in ``compose.yaml`` ``FESS_JAVA_OPTS`` hinzu::

    services:
      fess01:
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.cache.enabled=false -Dfess.config.adaptive.load.control=20 -Dfess.config.query.facet.fields=label,host"

.. note::

   Der Teil nach ``-Dfess.config.`` entspricht dem Namen des Konfigurationseintrags in ``fess_config.properties``.
   Wenn Sie nur einzelne Einträge überschreiben möchten, ist diese Methode einfacher.

.. warning::

   Übergeben Sie ein Geheimnis wie ein Passwort oder einen API-Schlüssel per Umgebungsvariable und nicht als JVM-Option ``-Dfess.config.``. Der Wert einer ``-D``-Option wird von ``ps`` und ``docker top`` angezeigt und in der Befehlszeile des Crawlers und anderer Prozesse wiederholt, die |Fess| startet. Ein Eintrag aus ``fess_config.properties`` kann auch über die Umgebungsvariable übergeben werden, die aus ``FESS_CONFIG_``, gefolgt vom Schlüssel in Großbuchstaben, besteht, wobei jedes Zeichen, das weder Buchstabe noch Ziffer ist, durch ``_`` ersetzt wird (zum Beispiel wird ``http.proxy.password`` zu ``FESS_CONFIG_HTTP_PROXY_PASSWORD``).

   ::

       services:
         fess01:
           environment:
             - "FESS_CONFIG_HTTP_PROXY_PASSWORD=${PROXY_PASSWORD}"

   Einzelheiten finden Sie unter :ref:`config-env-override`.

Verbindung zu externem OpenSearch
------------------------------------

Wenn Sie einen bestehenden OpenSearch-Cluster verwenden möchten, starten Sie nur mit ``compose.yaml`` ohne ``compose-opensearch3.yaml`` und ändern das Verbindungsziel.

1. Starten Sie, ohne ``compose-opensearch3.yaml`` anzugeben::

       $ docker compose -f compose.yaml up -d

2. Legen Sie im ``fess01``-Dienst von ``compose.yaml`` das Verbindungsziel fest::

       environment:
         - "SEARCH_ENGINE_HTTP_URL=http://your-opensearch-host:9200"

.. note::

   Wenn Sie sich mit einem OpenSearch mit aktivierter Authentifizierung verbinden, geben Sie zusätzlich ``SEARCH_ENGINE_USERNAME`` und ``SEARCH_ENGINE_PASSWORD`` an.

Weitere Overlays und Konfigurationen
----------------------------------------

Das ``docker-fess``-Repository enthält neben den oben genannten weitere Compose-Dateien und Verzeichnisse für unterschiedliche Einsatzzwecke.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Datei / Verzeichnis
     - Verwendung
   * - ``compose-dashboards3.yaml``
     - Fügt OpenSearch Dashboards hinzu (Port 5601, für die Datenvisualisierung)
   * - ``compose-shelfgate.yaml``
     - Fügt `shelfgate <https://github.com/codelibs/shelfgate>`__ (Objektspeicher) hinzu und verwendet es als Speicherziel für die Speicherfunktion von |Fess|. Setzen Sie vor dem Start die Umgebungsvariable ``SHELFGATE_SECRET_KEY`` auf einen geheimen Schlüssel mit mindestens 8 Zeichen
   * - ``vanilla/``
     - Konfiguration mit einem reinen OpenSearch ohne die CodeLibs-Plugins (``SEARCH_ENGINE_TYPE=vanilla``; erfordert ein Image ab |Fess| 15.9, bei älteren Images ``cloud`` verwenden). Einige Funktionen wie die Wörterbuchverwaltung stehen nicht zur Verfügung (siehe :doc:`../config/search-engine-type`)
   * - ``snapshot/``
     - Konfiguration mit Entwicklungs-(Snapshot-)Images (einschließlich Cluster-Konfigurationen und der Kombination mit Elasticsearch 8)
   * - ``multi-instance/``
     - Konfiguration zum Starten mehrerer |Fess|-Instanzen, die sich ein einzelnes OpenSearch teilen

Konfiguration des Docker-Netzwerks
--------------------------------------

Bei der Integration mit mehreren Diensten können Sie ein benutzerdefiniertes Netzwerk verwenden.

Beispiel::

    networks:
      fess-network:
        driver: bridge

    services:
      fess01:
        networks:
          - fess-network

Produktionsbetrieb mit Docker Compose
=======================================

Empfohlene Einstellungen bei Verwendung von Docker Compose in Produktionsumgebungen:

1. **Festlegen von Ressourcenbeschränkungen**::

       deploy:
         resources:
           limits:
             cpus: '2.0'
             memory: 4G
           reservations:
             cpus: '1.0'
             memory: 2G

2. **Festlegen der Neustartrichtlinie**::

       restart: unless-stopped

3. **Protokollkonfiguration**::

       logging:
         driver: "json-file"
         options:
           max-size: "10m"
           max-file: "3"

4. **Aktivierung der Sicherheitseinstellungen**

   Aktivieren Sie das Sicherheits-Plugin von OpenSearch und konfigurieren Sie eine geeignete Authentifizierung.
   Weitere Informationen finden Sie unter :doc:`security`.

Eine andere Registry verwenden oder offline installieren
========================================================

Die Images von |Fess| und OpenSearch werden von ``ghcr.io`` bezogen. Wenn Ihr Host die Registry nicht oder nur langsam erreicht, verwenden Sie eines der folgenden Verfahren.

Einen Mirror verwenden
----------------------

Beim Installationsskript von docker-fess (``install.sh``) geben Sie in ``FESS_IMAGE_REGISTRY`` (``host[:port][/path]``) eine Registry an, die ``ghcr.io`` spiegelt::

    $ curl -fsSLO https://github.com/codelibs/docker-fess/releases/latest/download/install.sh
    $ FESS_IMAGE_REGISTRY=registry.example.com bash install.sh

Das Installationsskript selbst und die Compose-Dateien, die es herunterlädt, werden von GitHub bezogen. Wenn Ihr Host auch GitHub nicht erreicht, verwenden Sie das unten beschriebene Offline-Verfahren.

Wenn Sie die Compose-Dateien direkt verwenden, ersetzen Sie ``ghcr.io`` in den ``image:``-Zeilen von ``compose.yaml`` und ``compose-opensearch3.yaml``. Die Docker-Einstellung ``registry-mirrors`` gilt nur für Docker Hub, nicht für ``ghcr.io``.

Installation ohne Zugriff auf die Registry
------------------------------------------

Laden Sie auf einem Host, der ``ghcr.io`` erreicht, die Images für die CPU-Architektur des Zielhosts (``linux/amd64`` oder ``linux/arm64``) herunter und speichern Sie sie in einer Datei::

    $ docker pull --platform linux/amd64 ghcr.io/codelibs/fess:15.11.0
    $ docker pull --platform linux/amd64 ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker save -o fess-images.tar ghcr.io/codelibs/fess:15.11.0 ghcr.io/codelibs/fess-opensearch:3.10.1

Kopieren Sie ``fess-images.tar``, ``compose.yaml`` und ``compose-opensearch3.yaml`` auf den Zielhost, laden Sie dort die Images und starten Sie die Container::

    $ docker load -i fess-images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Die in ``FESS_PLUGINS`` angegebenen Plugins werden beim Start des Containers heruntergeladen und benötigen daher weiterhin Netzwerkzugriff.

Fehlerbehebung
================

Container startet nicht
--------------------------

1. Überprüfen Sie die Protokolle::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs

2. Überprüfen Sie Portnummer-Konflikte::

       $ sudo ss -tuln | grep 8080
       $ sudo ss -tuln | grep 9200

3. Überprüfen Sie den Festplattenspeicherplatz::

       $ df -h

Speicher-Fehler
------------------

Wenn OpenSearch aufgrund von Speichermangel nicht startet, muss ``vm.max_map_count`` erhöht werden.

Unter Linux::

    $ sudo sysctl -w vm.max_map_count=262144

Für eine dauerhafte Einstellung::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

Dateninitialisierung
-----------------------

Alle Daten löschen und in den Ausgangszustand zurücksetzen::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down -v
    $ docker volume prune

.. warning::

   Wenn Sie diesen Befehl ausführen, werden alle Daten vollständig gelöscht.

Nächste Schritte
==================

Nach Abschluss der Installation lesen Sie bitte die folgende Dokumentation:

- :doc:`run` - Start und Ersteinrichtung von |Fess|
- :doc:`security` - Sicherheitseinstellungen für Produktionsumgebungen
- :doc:`troubleshooting` - Fehlerbehebung

Häufig gestellte Fragen
==========================

F: Wie viel Speicherplatz wird für den Download der Images benötigt?
------------------------------------------------------------------------

A: Die Images von |Fess| und OpenSearch werden beim ersten Start heruntergeladen und benötigen zusammen einige GB an Speicherplatz.
Je nach Netzwerkumgebung kann der Download einige Zeit in Anspruch nehmen.

F: Ist ein Betrieb unter Kubernetes möglich?
-----------------------------------------------

A: Ja. CodeLibs veröffentlicht ein `Helm-Chart für Fess <https://github.com/codelibs/helm-charts/tree/main/charts/fess>`__ für |Fess| 15.10.
Standardmäßig stellt es |Fess| zusammen mit einem OpenSearch mit einem einzelnen Knoten bereit.

::

    $ helm install fess oci://ghcr.io/codelibs/charts/fess --version 0.1.0 --namespace fess --create-namespace

Setzen Sie für den Produktivbetrieb vor dem ersten Start das Administratorpasswort und den Chiffrierschlüssel, wie im README des Charts beschrieben.
Sie können auch die Docker-Compose-Dateien mit einem Tool wie ``kompose`` konvertieren oder eigene Manifeste erstellen.

F: Wie aktualisiert man die Container?
------------------------------------------

A: Aktualisieren Sie mit folgenden Schritten:

1. Besorgen Sie die neuesten Compose-Dateien
2. Stoppen Sie die Container::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

3. Holen Sie neue Images::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

4. Starten Sie die Container::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

F: Ist eine Multi-Node-Konfiguration möglich?
-------------------------------------------------

A: Ja, das ist möglich. Anhand von ``snapshot/compose-cluster.yaml`` im ``docker-fess``-Repository können Sie OpenSearch mit mehreren Knoten konfigurieren,
oder anhand von ``multi-instance/`` mehrere |Fess|-Instanzen konfigurieren, die sich ein einzelnes OpenSearch teilen.
Für Produktionsumgebungen wird jedoch die Verwendung von Orchestrierungs-Tools wie Kubernetes empfohlen.
Wenn Sie mehrere |Fess|-Instanzen hinter einem Load Balancer betreiben, finden Sie unter :doc:`../config/session-store`, wie Sie HTTP-Sitzungen zwischen ihnen teilen.
