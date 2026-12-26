==========================================
Schnellstart für die KI-Suche mit Docker
==========================================

.. note::

   Diese Funktion ist experimentell. Sie kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden (siehe :doc:`experimental-features`). Wenn Ihnen etwas auffällt, lassen Sie es uns bitte im Forum oder auf anderem Weg wissen.

Übersicht
=========

Diese Seite beschreibt den kürzesten Weg, den KI-Suchmodus (RAG) auf einem |Fess| zu aktivieren, das mit Docker Compose läuft.
Sie verwendet die Overlay-Compose-Dateien für Ollama, OpenAI und Google Gemini, die `docker-fess <https://github.com/codelibs/docker-fess>`__ bereitstellt.
Der KI-Suchmodus ist standardmäßig deaktiviert (``rag.chat.enabled=false``); die Overlay-Dateien aktivieren ihn.

Diese Seite führt nur auf, was Sie für den Start benötigen.
Details zu den einzelnen Einstellungen finden Sie unter :doc:`llm-overview`, :doc:`llm-ollama`, :doc:`llm-openai` und :doc:`llm-gemini`.
Zur Installation ohne Docker siehe :doc:`llm-overview`.
Zur Zugriffskontrolle siehe :doc:`rag-chat`.

Voraussetzungen
===============

- Ein mit Docker Compose gestartetes |Fess|, bei dem mindestens ein Crawling abgeschlossen ist (:doc:`../install/install-docker`)
- Ein OpenAI-API-Schlüssel, ein Gemini-API-Schlüssel oder ein Host, auf dem Ollama laufen kann (die mitgelieferte Ollama-Datei setzt eine NVIDIA-GPU voraus)
- Ein Netzwerk, das ``maven.codelibs.org`` erreichen kann; von dort lädt der Container beim Start das Plugin herunter

Schritt 1: Overlay-Datei auswählen
==================================

Jede Overlay-Datei fügt ``fess01`` ein ``fess-llm-*``-Plugin hinzu und legt die Verbindung zu diesem LLM fest.

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - Overlay-Datei
     - Plugin (``FESS_PLUGINS``)
     - ``rag.llm.name``
     - Was Sie bereitstellen
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai`` (von der Datei gesetzt)
     - Die Umgebungsvariable ``OPENAI_API_KEY``. ``OPENAI_MODEL`` ist optional
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini`` (von der Datei gesetzt)
     - Die Umgebungsvariable ``GEMINI_API_KEY``. ``GEMINI_MODEL`` ist optional
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama`` (der Standardwert; wird von der Datei nicht gesetzt)
     - Ein Modell, das in den Container ``ollama01`` geladen wurde (Schritt 2)

Für Amazon Bedrock und Anthropic Claude gibt es keine Overlay-Datei. Siehe :doc:`llm-bedrock` bzw. :doc:`llm-claude`.

Jede Overlay-Datei setzt außerdem ``-Dfess.config.rag.chat.enabled=true`` in ``FESS_JAVA_OPTS``.
Bei OpenAI und Gemini wird der API-Schlüssel als Umgebungsvariable ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` bzw. ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` übergeben (|Fess| 15.10 oder höher); so erscheint der Schlüssel nicht in der Prozessliste.
Bei Ollama setzt die Datei ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434``, weil ``localhost`` innerhalb des Containers ``fess01`` der Container selbst ist.

Woher das Plugin stammt
-----------------------

Der Plugin-Name ist der Artefaktname, und ``FESS_PLUGINS`` erwartet ``<artifact name>:<version>``, zum Beispiel ``fess-llm-openai:15.11.0``.
Beim Start des Containers lädt der Entrypoint von docker-fess
``https://maven.codelibs.org/release/org/codelibs/fess/<artifact name>/<version>/<artifact name>-<version>.jar``
herunter, prüft die SHA-1-Prüfsumme und installiert das Plugin, bevor |Fess| startet.
Verwenden Sie dieselbe Minor-Version wie |Fess|.

Ohne Docker listet der Bildschirm [System] > [Plugin] die Plugins auf, die in den Repositories von ``plugin.repositories`` gefunden werden (standardmäßig ``maven.codelibs.org``, Maven Central und ``https://fess.codelibs.org/plugin/artifacts.yaml``).
Ein Plugin, dessen Name mit ``fess-llm`` beginnt, wird als LLM-Plugin behandelt.

Schritt 2: Starten
==================

OpenAI (bei Gemini ist es mit ``compose-gemini.yaml`` und ``GEMINI_API_KEY`` dasselbe)::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` legt kein Modell fest, daher verwendet |Fess| den Standardwert ``gemma4:e4b``.
Der Ollama-Client meldet sich nur dann als verfügbar, wenn das konfigurierte Modell in der von Ollama zurückgegebenen Liste (``/api/tags``) enthalten ist; er prüft dies standardmäßig alle 60 Sekunden (``rag.llm.ollama.availability.check.interval``).
Der KI-Suchmodus ist daher etwa eine Minute nach Abschluss des Ladens nutzbar.
Um ein anderes Modell zu verwenden, laden Sie es und fügen ``-Dfess.config.rag.llm.ollama.model=<model name>`` zu ``FESS_JAVA_OPTS`` hinzu.
Der Dienst ``ollama01`` in der Datei fordert eine NVIDIA-GPU an. Für eine Umgebung ohne GPU siehe :doc:`../install/install-docker`.

Geben Sie bei späteren Befehlen wie ``ps``, ``logs`` und ``down`` dieselben drei Dateien an.

Schritt 3: Prüfen
=================

1. Öffnen Sie ``http://localhost:8080/``. [KI-Suche] erscheint in der Navigationsleiste und öffnet die Chat-Seite (``/chat``)
2. Stellen Sie eine Frage, die Ihre gecrawlten Dokumente beantworten können. Die Antwort wird zusammen mit den Dokumenten angezeigt, auf denen sie beruht

Für eine Prüfung ohne die Seite liefert ``GET /api/v2/ui/config`` den Wert ``response.features.rag_chat_enabled``; er ist ``true``, wenn der Chat für diesen Benutzer verfügbar ist.

Ob das Plugin installiert wurde, prüfen Sie im Protokoll des Containers::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` bedeutet, dass das Plugin installiert ist.
Wenn ``[LLM] LlmClient not found`` immer wieder erscheint, stimmt ``rag.llm.name`` nicht mit dem installierten Plugin überein.
Der Standardwert von ``rag.llm.name`` ist ``ollama``, daher muss bei jedem anderen Anbieter ``rag.llm.name`` gesetzt werden (die Overlay-Dateien für OpenAI und Gemini tun das).

Einen OpenAI-kompatiblen Server verwenden
=========================================

Das Plugin ``fess-llm-openai`` kann mit einem anderen Server als OpenAI kommunizieren, der eine OpenAI-kompatible API bereitstellt.
Setzen Sie ``rag.llm.openai.api.url`` auf die Basis-URL dieses Servers.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Einstellung
     - Bedeutung
   * - ``rag.llm.openai.api.url``
     - Basis-URL. Der Standardwert ist ``https://api.openai.com/v1``. Nehmen Sie den Versionspfad (etwa ``/v1``) auf, wenn der Server ihn erwartet, und beenden Sie die URL nicht mit ``/``, da das Plugin den Pfad direkt anhängt
   * - ``rag.llm.openai.api.key``
     - Darf nicht leer sein. Ist er leer, meldet sich das Plugin als nicht verfügbar. Der Wert wird als ``Authorization: Bearer <key>`` gesendet
   * - ``rag.llm.openai.model``
     - Der Modellname, den der Server erwartet. Legen Sie ihn ausdrücklich fest, da der Standardwert ein OpenAI-Modellname ist
   * - ``rag.llm.name``
     - ``openai``

Für den KI-Suchmodus ruft das Plugin die folgenden beiden Pfade unterhalb von ``rag.llm.openai.api.url`` auf.

- ``GET /models`` für die Verfügbarkeitsprüfung. Der Server muss mit einem ``2xx``-Status antworten
- ``POST /chat/completions`` für Antworten, mit und ohne Streaming

Die URL darf keine Anmeldeinformationen in der Form ``user:password@host`` enthalten.
Das Plugin lehnt eine solche URL ab und schreibt einen Fehler ins Protokoll.
Übergeben Sie den Schlüssel über ``rag.llm.openai.api.key``, oder konfigurieren Sie ``http.proxy.*``, wenn ein authentifizierender Proxy dazwischenliegt.

Wenn der Server das Feld ``stream_options`` in Streaming-Anfragen ablehnt, setzen Sie ``rag.llm.openai.stream.include.usage=false`` (siehe :doc:`llm-openai`).

In Docker Compose wird eine Variable wie ``FESS_JAVA_OPTS`` oder ``FESS_PLUGINS``, die eine Overlay-Datei setzt, von einer späteren Datei, die dieselbe Variable setzt, ersetzt und nicht zusammengeführt.
Speichern Sie Folgendes als Datei (hier ``compose-compatible.yaml`` genannt), die alle Optionen enthält.
Der API-Schlüssel muss eine nicht leere Zeichenfolge sein.
Wenn Ihr Server den Schlüssel nicht prüft, genügt ein beliebiger Platzhalterwert, der Wert muss aber dennoch gesetzt sein.

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

Verwenden Sie sie anstelle von ``compose-openai.yaml``::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

Läuft der Server auf demselben Host wie Docker, bezeichnet ``localhost`` in der URL den Container ``fess01`` und nicht den Host.

Deaktivieren
============

Der KI-Suchmodus ist ausgeschaltet, solange ``rag.chat.enabled=true`` nicht gesetzt ist; ein Start ohne die Overlay-Datei lässt ihn also deaktiviert.
Was mit Einstellungen geschieht, die Sie auf dem Bildschirm [System] > [Allgemein] geändert haben, wenn der Container neu erstellt wird, steht unter :doc:`../install/install-docker`.

Weiterführende Informationen
============================

- :doc:`llm-overview` - Anbieter, Plugin-Installation und gemeinsame Einstellungen
- :doc:`rag-chat` - Funktionsweise des KI-Suchmodus und Zugriffskontrolle für den Chat
- :doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini`, :doc:`llm-bedrock`, :doc:`llm-claude` - Einstellungen für die einzelnen Anbieter
- :doc:`experimental-features` - Was „experimentell“ bedeutet, und die weiteren experimentellen Funktionen
- :doc:`../install/install-docker` - Installation mit Docker Compose
