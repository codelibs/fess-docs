===============================================
Anthropic-Claude-Konfiguration (KI-Suche / RAG)
===============================================

Übersicht
=========

Diese Seite beschreibt, wie Sie das Plugin ``fess-llm-claude`` konfigurieren, damit |Fess| Anthropic Claude für den **KI-Suchmodus (RAG: Retrieval-Augmented Generation)** und die :ref:`KI-Zusammenfassung <rag-summary>` verwenden kann. Das Plugin ruft die Messages API von Anthropic auf. Embeddings (semantische Suche) stellt es nicht bereit.

Unterstützte Modelle
--------------------

Geben Sie die Modell-ID in ``rag.llm.claude.model`` an. Zum Beispiel:

- ``claude-haiku-5-5`` - Standard
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   Die verfügbaren Modelle finden Sie in der Modellliste von Anthropic. Ein anderes als das Standardmodell benötigt unter Umständen eine andere :ref:`Thinking-Einstellung <claude-thinking>`.

Voraussetzungen
===============

Bereiten Sie vor der Verwendung von Claude Folgendes vor.

1. **Anthropic-Konto**: Erstellen Sie ein Konto auf der `Claude Developer Platform <https://platform.claude.com/>`__
2. **API-Schlüssel**: Erstellen Sie einen Schlüssel wie unter `Get your API key <https://platform.claude.com/docs/en/get-api-key>`__ beschrieben

.. warning::
   Der API-Schlüssel ist vertraulich. Übernehmen Sie ihn nicht in die Versionsverwaltung und bewahren Sie ihn sicher auf.

Plugin-Installation
===================

Die Claude-Anbindung wird als Plugin bereitgestellt.

1. Laden Sie ``fess-llm-claude-15.11.0.jar`` herunter
2. Legen Sie die JAR-Datei im Verzeichnis ``app/WEB-INF/plugin/`` von |Fess| ab::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. Starten Sie |Fess| neu

.. note::
   Die Plugin-Version sollte zur Version von |Fess| passen.

Grundeinstellungen
==================

``system.properties`` (auch unter Administration > System > Allgemein einstellbar):

::

    # LLM-Anbieter auf Claude setzen
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # KI-Suchmodus aktivieren
    rag.chat.enabled=true

    # Claude-API-Schlüssel
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # Zu verwendendes Modell
    rag.llm.claude.model=claude-haiku-5-5

Einstellungselemente
====================

Alle Einstellungen außer ``rag.llm.name`` werden in ``fess_config.properties`` gesetzt.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Eigenschaft
     - Beschreibung
     - Standard
   * - ``rag.llm.claude.api.key``
     - Claude-API-Schlüssel (erforderlich)
     - ``""``
   * - ``rag.llm.claude.api.url``
     - Basis-URL der API (``/v1/messages`` usw. werden angehängt)
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - Zu verwendende Modell-ID
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - Timeout der Anfrage (Millisekunden)
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - Wert des Headers ``anthropic-version``. Ab ``2026-10-21`` akzeptiert die API kein ``temperature``; setzen Sie dann ``temperature`` nicht
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - Wert für Anfragen ohne Angabe der maximalen Tokenanzahl
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - Wert von ``thinking.type`` (siehe :ref:`claude-thinking`)
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - Maximale Anzahl der HTTP-Versuche (einschließlich des ersten)
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - Basisverzögerung des exponentiellen Backoffs (Millisekunden)
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - Intervall der Verfügbarkeitsprüfung (Sekunden)
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - Maximale Anzahl gleichzeitiger Anfragen
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - Timeout beim Warten auf einen freien Anfrageplatz (Millisekunden)
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - Maximale Anzahl relevanter Dokumente bei der Bewertung
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - Maximale Zeichenzahl der Dokumentbeschreibung bei der Bewertung
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - Maximale Zeichenzahl des Gesprächsverlaufs
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - Maximale Zeichenzahl einer Assistentennachricht
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - Maximale Zeichenzahl einer Assistentenzusammenfassung
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - Maximale Anzahl Verlaufsnachrichten bei der Absichtserkennung
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - Maximale Verlaufszeichen bei der Absichtserkennung
     - ``5000``

Prompttypspezifische Einstellungen
==================================

Folgende Werte können je Prompttyp in ``fess_config.properties`` gesetzt werden.

- ``rag.llm.claude.{promptType}.temperature`` - Wird nur gesendet, wenn gesetzt. Aktuelle Claude-Modelle lehnen vom Standard abweichende Werte ab; lassen Sie den Wert daher in der Regel ungesetzt
- ``rag.llm.claude.{promptType}.max.tokens`` - Maximale Anzahl Token
- ``rag.llm.claude.{promptType}.context.max.chars`` - Maximale Zeichenzahl des Kontexts (Standard: ``16000`` für ``answer`` und ``summary``, sonst ``10000``)

Die Standardwerte von ``max.tokens`` sind wie folgt.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Prompttyp
     - Max Tokens
   * - ``evaluation``, ``queryregeneration``
     - 256
   * - ``intent``, ``unclear``, ``noresults``, ``docnotfound``
     - 512
   * - ``direct``, ``faq``
     - 2048
   * - ``summary``, ``searchsummary``
     - 4096
   * - ``answer``
     - 8192

``searchsummary`` wird von der :ref:`KI-Zusammenfassung <rag-summary>` verwendet. Die maximale Tokenanzahl der KI-Zusammenfassung ist durch ``rag.summary.max.tokens`` von |Fess| begrenzt (Standard ``2048``).

.. _claude-thinking:

Thinking-Einstellungen
======================

Neuere Claude-Modelle denken standardmäßig nach, und die dafür verbrauchten Token zählen zur maximalen Tokenanzahl. Das Plugin sendet standardmäßig ``thinking: {"type": "disabled"}``. Ein Modell, das ``disabled`` nicht akzeptiert, antwortet mit HTTP 400; passen Sie den Wert daher an das Modell an. Der Wert gilt für alle Prompttypen.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Modell
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` (Standard)
   * - ``claude-sonnet-5-5``
     - ``between_tools`` (schaltet Thinking ab; nur dieses Modell akzeptiert den Wert)
   * - ``claude-sonnet-5-6``, ``claude-opus-5-6``, ``claude-opus-5-5``, ``claude-fable-5-2`` und andere Modelle, die ``disabled`` nicht akzeptieren
     - ``adaptive`` oder leer (es wird kein Feld ``thinking`` gesendet)

Wenn das Modell nachdenkt, erhöhen Sie ``{promptType}.max.tokens`` (für die KI-Zusammenfassung auch ``rag.summary.max.tokens``), damit Antworten nicht abgeschnitten werden. Der Inhalt des Nachdenkens wird den Benutzern nicht angezeigt.

Retry-Verhalten
===============

Antworten mit ``429``, ``500``, ``502``, ``503``, ``504`` oder ``529`` werden mit exponentiellem Backoff (mit Jitter) wiederholt, bis zu ``rag.llm.claude.retry.max`` Versuche einschließlich des ersten. Ein ``Retry-After``-Header (Sekunden) hat Vorrang (höchstens 60 Sekunden). Verbindungsfehler und Timeouts werden nicht wiederholt. Beim Streaming wird nur vor Beginn des Antwortinhalts wiederholt.

Konfiguration über JVM-Optionen
===============================

Wir empfehlen, den API-Schlüssel über die Umgebungsvariable ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` statt in einer Datei zu setzen. Zur Bildung der Variablennamen siehe :ref:`config-env-override`.

Docker-Umgebung
---------------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

Für Claude gibt es keine Compose-Overlay-Datei; ergänzen Sie die obigen Einstellungen in Ihrer ``compose.yaml``. ``-Dfess.system.rag.llm.name=claude`` ist der Standardwert beim ersten Start, solange noch kein Wert gespeichert ist. Danach kann er auch unter Administration > System > Allgemein geändert werden.

systemd-Umgebung
----------------

Ergänzen Sie Folgendes in ``/etc/sysconfig/fess`` (oder ``/etc/default/fess``). Schreiben Sie die Zeile mit dem API-Schlüssel ohne ``export``.

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

HTTP-Proxy verwenden
====================

Der Claude-Client verwendet die HTTP-Proxy-Einstellungen von |Fess| (``http.proxy.host``, ``http.proxy.port``, ``http.proxy.username``, ``http.proxy.password``). Geben Sie sie in Docker-Umgebungen in ``FESS_JAVA_OPTS`` wie folgt an::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

Fehlerbehebung
==============

KI-Suchmodus nicht verfügbar
----------------------------

Prüfen Sie Folgendes.

1. Das Plugin ``fess-llm-claude`` ist installiert
2. ``rag.llm.name=claude`` ist gesetzt
3. ``rag.chat.enabled=true`` ist gesetzt
4. ``rag.llm.claude.api.key`` ist gesetzt

API-Fehler
----------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Fehler (HTTP-Status)
     - Zu prüfen
   * - ``auth_error`` (401, 403)
     - Der API-Schlüssel ist korrekt und gültig
   * - ``model_not_found`` (404)
     - Die Modell-ID in ``rag.llm.claude.model``
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` passt zum Modell, und ``temperature`` ist nicht gesetzt
   * - ``rate_limit`` (429)
     - ``rag.llm.claude.max.concurrent.requests`` verringern
   * - ``timeout``
     - ``rag.llm.claude.timeout`` erhöhen

Einzelheiten stehen im Protokoll unter ``[LLM:CLAUDE] API error.``.

Antworten werden abgeschnitten
------------------------------

Zeigt das Protokoll ``[LLM:CLAUDE] Stream finished abnormally`` oder ``Chat finished abnormally`` mit ``stopReason=max_tokens``, erhöhen Sie ``{promptType}.max.tokens`` für diesen Prompttyp.

Debug-Einstellungen
-------------------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

Sicherheitshinweise
===================

1. **Datenschutz**: Fragen, Gesprächsverlauf und Inhalte der Suchergebnisse werden an die Server von Anthropic gesendet
2. **Verwaltung der API-Schlüssel**: Ein offengelegter Schlüssel führt zu Missbrauch
3. **Compliance**: Prüfen Sie bei vertraulichen Daten die Richtlinien Ihrer Organisation

Weiterführende Informationen
============================

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - Überblick über die LLM-Integration
- :doc:`rag-chat` - Der KI-Suchmodus im Detail
- :doc:`../user/chat-search` - Verwendung des KI-Suchmodus
