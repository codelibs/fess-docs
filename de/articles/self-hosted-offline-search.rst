=================================================
Lokale KI und Suche ohne Internetzugang betreiben
=================================================

Durchsuchen Sie eigene Dokumente und befragen Sie eine lokale KI auf Ihren eigenen Servern, auch in einem Netzwerk ohne Internetzugang – mit |Fess| und Ollama.

Einleitung
==========

Diese Seite richtet sich an Leserinnen und Leser, deren Daten im eigenen Haus bleiben müssen oder die einen Suchserver in einem Netzwerk ohne Internetzugang betreiben müssen.
Sie zeigt mit |Fess|, einem Open-Source-Enterprise-Suchserver unter der Apache License 2.0, was auf Ihren eigenen Servern läuft, wofür Netzwerkzugriff nötig ist und wie Sie dies vorab vorbereiten.

Die Angaben beziehen sich auf |Fess| 15.10 und Docker.
Wir haben die Schritte mit den Containern in einem als ``internal`` gekennzeichneten Docker-Netzwerk durchgeführt, das keine Route nach außen hat.
In diesem Netzwerk starteten |Fess| und OpenSearch mit leeren Volumes, |Fess| crawlte Dateien aus einem eingehängten Verzeichnis, die Suche funktionierte, und der KI-Suchmodus beantwortete eine Frage mit einem lokalen Ollama.

Diese Seite beschreibt, wie sich die Software verhält. Sie ist keine Sicherheitsbewertung und gibt keine Garantie für die Einhaltung von Gesetzen oder Normen.

Was auf Ihren Servern läuft
===========================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Komponente
     - Aufgabe
   * - |Fess|
     - Die Suchseite, die Administrationsoberfläche, die API und der Crawler
   * - OpenSearch
     - Speichert den Index, die Einstellungen, die Benutzer und die Logs
   * - Ollama (optional)
     - Führt das Sprachmodell für den KI-Suchmodus aus

Für die Suche wird kein LLM benötigt
====================================

Crawlen und Suchen funktionieren ohne ein großes Sprachmodell (LLM).
Der KI-Suchmodus und die semantische Suche sind standardmäßig deaktiviert.

Wenn Sie eines davon aktivieren, wählen Sie, wo das Modell läuft.
Mit Ollama läuft es auf Ihrem eigenen Server.
Bei einem Cloud-Dienst wie OpenAI, Gemini oder Amazon Bedrock werden Fragen und Dokumentinhalte an diesen Dienst gesendet.

Wofür Netzwerkzugriff nötig ist
===============================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - Was
     - Ohne Internetzugang
     - Vorab zu erledigen
   * - Container-Images
     - Sie können nicht heruntergeladen werden
     - Mit ``docker save`` sichern und mit ``docker load`` laden
   * - In ``FESS_PLUGINS`` aufgeführte Plugins
     - Der Download wird bei jedem Start des Containers versucht. Er schlägt mit einer ``ERROR``-Zeile im Log fehl, und |Fess| startet **ohne** das Plugin
     - Ein Image bauen, das die Plugins enthält, und ``FESS_PLUGINS`` nicht setzen
   * - Modelle für Ollama
     - ``ollama pull`` schlägt fehl
     - Auf einem Rechner mit Netzzugang herunterladen und das Modellverzeichnis kopieren
   * - Die Plugin-Liste unter **System** → **Plugin**
     - Der Installationsbildschirm zeigt „Keine verfügbaren Plugins gefunden.“
     - Die Plugins in das Image aufnehmen. Eine auf diesem Bildschirm hochgeladene JAR-Datei geht beim Neuerstellen des Containers verloren
   * - Die Theme-Liste unter **System** → **Theme**
     - Der Bildschirm meldet, dass keine installierbaren Themes gefunden wurden
     - Die ZIP-Datei eines Themes hochladen. Sie geht beim Neuerstellen des Containers verloren
   * - Anfragen von Ollama an ``ollama.com``
     - Sie schlagen mit Warnungen im Log fehl; der KI-Suchmodus antwortete trotzdem
     - ``OLLAMA_NO_CLOUD=1`` setzen, was die Cloud-Funktionen von Ollama abschaltet
   * - Die optionalen Tesseract-Images (OCR) und Playwright-Images von docker-fess
     - Beim Bauen werden Pakete heruntergeladen
     - Auf einem Rechner mit Netzzugang bauen
   * - Hilfe-Links in der Administrationsoberfläche
     - Sie verweisen auf ``fess.codelibs.org``
     - Eine Kopie der benötigten Dokumentation aufbewahren

Die Plugins für Groovy-Skripte, für S3- und GCS-Speicher sowie für Single Sign-On sind bereits im |Fess|-Image enthalten.
Andere Plugins, darunter die Datenspeicher-Plugins und die LLM-Plugins, sind es nicht.

In unserem Test luden das HTML, JavaScript und CSS der Suchseite, der Chat-Seite und der Anmeldeseite keine Dateien von anderen Servern.

Was Sie konfigurieren, kann natürlich das Netzwerk benötigen: Ein Crawl einer Website oder eines Cloud-Dienstes muss diese Website oder diesen Dienst erreichen, und Single Sign-On mit einem externen Identitätsanbieter muss den Anbieter erreichen.

Auf einem Rechner mit Netzzugang vorbereiten
============================================

Die Images müssen zur CPU-Architektur des Rechners passen, auf dem sie laufen werden.
Wenn sich die beiden Rechner unterscheiden, geben Sie bei ``docker pull`` und ``docker build`` die Plattform an, zum Beispiel ``--platform linux/amd64``.

1. Die Compose-Dateien holen
----------------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

2. Ein Image mit Ihren Plugins bauen
------------------------------------

Dieses Beispiel fügt das Ollama-Plugin hinzu. Führen Sie Ihre Datenspeicher-Plugins auf dieselbe Weise auf, zum Beispiel ``fess-ds-db:15.10.0``.

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. Eine Overlay-Datei hinzufügen
--------------------------------

Speichern Sie Folgendes als ``compose-offline.yaml``. Die Datei verwendet Ihr Image, fügt Ollama hinzu und aktiviert den KI-Suchmodus, der eine :doc:`experimentelle Funktion <guide-19>` ist.
Wenn Sie den KI-Suchmodus nicht benötigen, behalten Sie unter ``fess01`` nur die Zeile ``image``.

.. code-block:: yaml

    services:
      fess01:
        image: fess-offline:15.10.0
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434 -Dfess.config.rag.llm.ollama.model=gemma3:1b"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        environment:
          - "OLLAMA_NO_CLOUD=1"
        volumes:
          - ./ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped

``gemma3:1b`` ist ein kleines Modell, mit dem wir geprüft haben, dass der Aufbau funktioniert. Über die Antwortqualität sagt es wenig aus. Wählen Sie daher ein Modell, das zu Ihrer Hardware und Sprache passt (:doc:`guide-19`).
Ohne GPU dauern die Antworten länger.

4. Die Images und das Modell herunterladen
------------------------------------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

In unserem Test war ``images.tar`` etwa 5 GB groß und das Verzeichnis mit dem Modell etwa 800 MB.

Kopieren Sie das Verzeichnis ``fess-offline`` mit ``images.tar``, den Compose-Dateien und ``ollama-data`` auf den Zielrechner.

Auf dem Zielrechner starten
===========================

Setzen Sie unter Linux ``vm.max_map_count`` für OpenSearch wie in :doc:`guide-02` beschrieben.
Führen Sie anschließend im kopierten Verzeichnis Folgendes aus:

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

Öffnen Sie auf diesem Rechner ``http://localhost:8080/admin/`` und folgen Sie :doc:`guide-02`, um sich anzumelden und ein Crawling einzurichten.

Zur Installation von Plugins mit ``fess-setup`` ohne Docker siehe `Umgebungen ohne Internetzugang <https://fess.codelibs.org/de/stable/install/fess-setup.html>`__. Einen Aufbau ohne Docker haben wir für diese Seite nicht getestet.

Verwenden Sie ``internal: true`` im Netzwerk nicht, um den ausgehenden Datenverkehr eines Servers zu blockieren, den Browser erreichen müssen: In unserem Test veröffentlichte Docker die Ports von Containern nicht, die sich nur in einem solchen Netzwerk befanden.
Steuern Sie den ausgehenden Datenverkehr stattdessen mit der Firewall Ihres Netzwerks oder Hosts.

Ports und Authentifizierung
===========================

Prüfen Sie diese Punkte, bevor andere Personen den Server erreichen können.

- **Port 8080** (|Fess|) wird auf allen Schnittstellen des Hosts veröffentlicht. Der Compose-Aufbau liefert unverschlüsseltes HTTP aus
- **Port 9200** (OpenSearch) wird durch die Compose-Dateien des Tags ``v15.10.0-2`` nur auf ``127.0.0.1`` veröffentlicht. Das Security-Plugin von OpenSearch ist dort deaktiviert, sodass jeder, der den Port erreicht, die Daten ohne Anmeldung lesen, ändern und löschen kann. Die Dateien des Tags ``v15.10.0`` veröffentlichen ihn auf allen Schnittstellen; wenn Sie diese verwenden, binden Sie ihn an ``127.0.0.1``
- **Die Suche erfordert** standardmäßig **keine Anmeldung**. Eine neue Crawl-Konfiguration hat ``{role}guest`` in **Berechtigungen**, sodass jeder, der Port 8080 erreicht, finden kann, was sie crawlt. Aktivieren Sie unter **System** → **Allgemein** die Option **Anmeldung erforderlich** oder ändern Sie die Berechtigungen. Ist **Anmeldung erforderlich** aktiviert, haben gewöhnliche angemeldete Benutzer die Rolle ``guest`` nicht. Geben Sie den Dokumenten daher Rollen, die diese Benutzer besitzen (:doc:`guide-05`)
- **Der Administrator** beginnt als ``admin`` mit dem Passwort ``admin``. Bei der ersten Anmeldung verlangt |Fess|, ein neues zu setzen
- **Der Chiffrierschlüssel**, der gespeicherte Passwörter verschlüsselt, hat einen öffentlich bekannten Standardwert. Setzen Sie Ihren eigenen, bevor Sie Zugangsdaten registrieren (`Sicherheit <https://fess.codelibs.org/de/stable/install/security.html>`__). Fügen Sie bei Docker unter ``environment`` von ``fess01`` den Eintrag ``FESS_CONFIG_APP_CIPHER_KEY`` (16, 24 oder 32 Zeichen) hinzu und behalten Sie von da an denselben Wert: Gespeicherte Passwörter lassen sich mit einem anderen Schlüssel nicht entschlüsseln
- **Ollama** hat in diesem Aufbau keine Authentifizierung. Das oben gezeigte Overlay veröffentlicht dafür keinen Port. Die ``compose-ollama.yaml`` von docker-fess veröffentlicht Port 11434 nur auf ``127.0.0.1``

.. warning::

   Unter **System** → **Allgemein** gespeicherte Einstellungen, einschließlich **Anmeldung erforderlich**, gehen verloren, wenn der |Fess|-Container neu erstellt wird, zum Beispiel nachdem Sie eine Compose-Datei geändert haben.
   Laden Sie vorher ``system.properties`` unter **Systeminformationen** → **Sicherung** herunter, laden Sie die Datei danach wieder hoch und klicken Sie dann unter **System** → **Allgemein** auf **Aktualisieren**, um sie zu speichern (:doc:`guide-15`).
   Um nur **Anmeldung erforderlich** beizubehalten, können Sie stattdessen unter ``environment`` von ``fess01`` den Eintrag ``FESS_SYSTEM_LOGIN_REQUIRED=true`` hinzufügen.
   In OpenSearch gespeicherte Daten, etwa Crawl-Konfigurationen und das Administratorpasswort, bleiben in dessen Volume erhalten.

Weiterführende Informationen
============================

- Was |Fess| crawlen kann: :doc:`connectors`
- Einführung einer Volltextsuche für Dateiserver: :doc:`file-server-search`
- KI-Suchmodus: :doc:`guide-19`
- |Fess| betreiben: :doc:`guide-10`
