========
Chat-API
========

.. note::

   Diese Funktion ist experimentell. Sie kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden (siehe :doc:`../config/experimental-features`). Wenn Ihnen etwas auffällt, lassen Sie es uns bitte im Forum oder auf anderem Weg wissen.

Übersicht
=========

Die Chat-API ist eine v2-API für den programmatischen Zugriff auf den KI-Suchmodus (RAG-Chat) von |Fess|.
Sie ermöglicht den Abruf von LLM-basierten Antworten (Vervollständigungen) auf Basis von Suchergebnissen.

Diese API stellt drei Endpunkte bereit:

.. tabularcolumns:: |p{6cm}|p{9cm}|
.. list-table::
   :header-rows: 1

   * - Endpunkt
     - Beschreibung
   * - ``POST /chat``
     - RAG-Chat-Vervollständigung als Gesamtantwort (ohne Streaming).
   * - ``POST /chat/stream``
     - Streaming-RAG-Chat-Vervollständigung (Server-Sent Events).
   * - ``DELETE /chat/sessions/{session_id}``
     - Löscht den Gesprächsverlauf einer Chat-Sitzung.

Informationen zur Basis-URL sowie zum gemeinsamen Antwort-Envelope und zu Fehlercodes finden Sie unter :doc:`api-overview`.

::

    http://<Server Name>/api/v2/

Beispiel für eine lokale Umgebung:

::

    http://localhost:8080/api/v2

Voraussetzungen
===============

Für die Verwendung der Chat-API sind folgende Einstellungen erforderlich:

1. Der KI-Suchmodus (RAG-Chat) muss aktiviert sein (``rag.chat.enabled=true``).
2. Ein LLM-Anbieter muss konfiguriert sein.

Wenn die Funktion deaktiviert ist (``rag.chat.enabled=false``), wird die Anfrage mit einem ``invalid_request``-Fehler beantwortet.

Detaillierte Konfigurationsanweisungen finden Sie unter :doc:`../config/rag-chat` und :doc:`../config/llm-overview`.

Authentifizierung und CSRF
==========================

Da alle Endpunkte der Chat-API zustandsändernde Anfragen (``POST`` / ``DELETE``) sind, ist der ``X-Fess-CSRF-Token``-Header erforderlich.
Informationen zum Abrufen des CSRF-Tokens sowie zu Authentifizierung und Sitzungen finden Sie unter :doc:`api-overview`.

Rate-Limiting
=============

Für ``POST /chat``, ``POST /chat/stream`` und ``DELETE /chat/sessions/{session_id}`` gilt ein benutzerspezifisches Rate-Limit.

- Standardwert: 30 Anfragen pro Minute (pro Benutzer)
- Konfigurationsschlüssel: ``api.chat.rate.limit.per.user.per.minute`` (``system.properties``)
- Bei einem Wert von ``0`` oder kleiner ist das Rate-Limit deaktiviert.

Bei Überschreitung des Rate-Limits wird der Fehler ``rate_limited`` (HTTP 429) zurückgegeben. Der ``Retry-After``-Header ist auf den festen Wert ``60`` (Sekunden) gesetzt.
Dieses Rate-Limit wird zwischen ``POST /chat``, ``POST /chat/stream`` und ``DELETE /chat/sessions/{session_id}`` geteilt.

.. note::

   Angemeldete Benutzer werden nach Benutzername gezählt, Gäste (anonyme Aufrufer) nach der Client-IP-Adresse. IPv6-Adressen mit demselben Präfix der Länge ``rate.limit.ipv6.prefix.length`` (Standard ``64``) werden zusammen gezählt. Auch ein Aufruf mit Zugriffstoken, aber ohne Anmeldesitzung, wird nach der IP-Adresse gezählt. Gäste hinter demselben NAT oder hinter einem Reverse-Proxy, der nicht in ``rate.limit.trusted.proxies`` eingetragen ist, teilen sich einen Zähler (siehe :doc:`../config/rate-limiting`).

Limit gleichzeitiger Anfragen
-----------------------------

``POST /chat`` und ``POST /chat/stream`` begrenzen außerdem, wie viele Anfragen eines Aufrufers (ermittelt wie beim Rate-Limit oben) gleichzeitig laufen dürfen. Beide Endpunkte teilen sich das Limit, und jeder |Fess|-Knoten zählt für sich.

- Standardwert: 3
- Konfigurationsschlüssel: ``api.chat.max.concurrent.requests.per.user`` (``system.properties``)
- Ein Wert von ``0`` oder kleiner deaktiviert dieses Limit.

Eine Anfrage über dem Limit erhält den Fehler ``rate_limited`` (HTTP 429), ohne dass das LLM aufgerufen wird. ``error.details.reason`` ist ``concurrent_limit``, und der ``Retry-After``-Header ist ``5`` (Sekunden). Ein Platz wird frei, wenn eine laufende Anfrage endet.

POST /chat
==========

Führt eine synchrone Chat-Vervollständigung durch.
Sitzungen werden durch ``session_id`` identifiziert. Wenn ``session_id`` weggelassen wird, erstellt der Server eine Sitzung und gibt sie als ``session_id`` in der Antwort zurück.

Ungültige Werte in ``fields.label`` oder ``extra_queries`` werden stillschweigend aus der aufgelösten Anfrage entfernt und sind im Antwort-Envelope nicht sichtbar.

Endpunkt
--------

::

    POST /api/v2/chat

Anfrage-Body
------------

JSON-Body mit ``Content-Type: application/json``.

Die Größenbegrenzung des Anfrage-Bodys beträgt 32 KiB. Bei Überschreitung wird ein ``payload_too_large``-Fehler (HTTP 413) zurückgegeben.

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: ChatRequest
   :header-rows: 1

   * - Feld
     - Typ
     - Pflicht
     - Beschreibung
   * - ``message``
     - string
     - Ja
     - Benutzernachricht (Frage). Die maximale Länge wird durch ``rag.chat.message.max.length`` (Standardwert 4000) begrenzt. Bei Überschreitung wird ein ``invalid_request``-Fehler (HTTP 400) zurückgegeben.
   * - ``session_id``
     - string
     - Nein
     - Sitzungs-ID. Wenn weggelassen, erstellt der Server eine Sitzung und gibt sie in der Antwort zurück.
   * - ``fields``
     - object
     - Nein
     - Optionale Filterfelder für den Abrufschritt.
   * - ``fields.label``
     - string / string-Array
     - Nein
     - Schränkt den Abruf auf zugelassene Labels ein.
   * - ``extra_queries``
     - string / string-Array
     - Nein
     - Zugelassene Facettenabfrageausdrücke.

Anfrage-Beispiel:

.. code-block:: json

    {
      "message": "Was ist Fess?",
      "session_id": "abc123def456",
      "fields": {
        "label": "news"
      },
      "extra_queries": "label:faq"
    }

Antwort
-------

**Bei Erfolg (HTTP 200, ChatResponse)**

Die Antwort ist im gemeinsamen Envelope ``response`` enthalten. ``session_id`` ist stets vorhanden.

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elemente von response
   :header-rows: 1

   * - Feld
     - Typ
     - Beschreibung
   * - ``session_id``
     - string
     - Sitzungs-ID.
   * - ``content``
     - string (nullable)
     - Generierter Nachrichtentext. Stets vorhanden, kann aber ``null`` sein, wenn das Modell keinen Inhalt generiert hat.
   * - ``sources``
     - array
     - Array der Quelldokumente. Jedes Element ist ein ChatSource-Objekt.

**ChatSource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elemente von ChatSource
   :header-rows: 1

   * - Feld
     - Typ
     - Beschreibung
   * - ``rank``
     - integer
     - 1-basierte Position im Abruf-Set.
   * - ``title``
     - string (nullable)
     - Titel des Dokuments.
   * - ``url``
     - string (nullable)
     - URL des Dokuments.
   * - ``doc_id``
     - string (nullable)
     - Dokument-ID.
   * - ``snippet``
     - string (nullable)
     - Snippet.
   * - ``url_link``
     - string (nullable)
     - URL-Link zur Anzeige.
   * - ``go_url``
     - string (nullable)
     - URL für die Weiterleitung.

Antwort-Beispiel:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123def456",
        "content": "Fess ist ein Volltextsuchserver. Zu den wichtigsten Merkmalen gehören...",
        "sources": [
          {
            "rank": 1,
            "title": "Überblick über Fess",
            "url": "https://fess.codelibs.org/de/overview.html",
            "doc_id": "abcdef0123456789",
            "snippet": "Fess ist...",
            "url_link": "https://fess.codelibs.org/de/overview.html",
            "go_url": "/go/?docId=abcdef0123456789"
          }
        ]
      }
    }

HTTP-Statuscodes
----------------

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Code
     - Beschreibung
   * - 200
     - Anfrage erfolgreich.
   * - 400
     - Ungültige Anfrage (z. B. fehlendes ``message``-Feld, Überschreitung der maximalen Nachrichtenlänge, ``rag.chat.enabled=false``).
   * - 401
     - Eine Anmeldung ist erforderlich oder die Zugangsdaten sind ungültig (``auth_required``): ein anonymer Aufrufer, solange „Anmeldung erforderlich“ aktiviert ist, ein anonymer Aufrufer, den ``rag.chat.permissions`` nicht zulässt, oder ein Zugriffstoken, das fehlerhaft, nicht registriert oder abgelaufen ist.
   * - 403
     - Fehlendes oder abgelaufenes CSRF-Token, oder ein angemeldeter Benutzer, den ``rag.chat.permissions`` nicht zulässt. Auch eine Anmeldesitzung, die zuerst ihr Passwort ändern muss, erhält 403, mit dem ``error.code`` ``password_change_required`` (siehe :ref:`api-password-change-required`).
   * - 405
     - HTTP-Methode nicht erlaubt.
   * - 413
     - Der Anfrage-Body überschreitet die Größenbegrenzung (32 KiB).
   * - 415
     - ``Content-Type`` ist nicht ``application/json``, fehlt oder ``charset`` ist nicht UTF-8.
   * - 429
     - Rate-Limit oder Limit gleichzeitiger Anfragen überschritten.
   * - 500
     - Interner Serverfehler. Bei einem Fehler des LLM ist ``error.details.error_code`` ``context_length_exceeded``, ``invalid_response`` oder ``unknown``.
   * - 503
     - Das LLM ist nicht verfügbar (``service_unavailable``). ``error.details.error_code`` ist ``rate_limit``, ``service_unavailable``, ``connection_error``, ``timeout``, ``auth_error`` oder ``model_not_found``.

       503 wird auch zurückgegeben, wenn die Suchmaschine die Suche nicht annehmen kann oder sie nicht innerhalb von ``index.search.timeout`` beantwortet. In dieser Antwort ist ``error.code`` ``service_unavailable``, ein ``Retry-After``-Header nennt die Wartezeit in Sekunden (``5``), und es gibt keine ``error.details``.

Schlägt das LLM fehl, enthält ``error.details.error_code`` den Fehlercode des LLM, denselben Code wie das Ereignis ``error`` von ``POST /chat/stream``. Ein Rate-Limit des LLM wird mit 503 beantwortet, nicht mit 429, und diese 503-Antworten haben keinen ``Retry-After``-Header. Eine 500-Antwort, deren Ursache nicht das LLM ist, hat keine ``details``. ``message`` enthält nie den Text des Fehlers.

cURL-Beispiel
-------------

.. code-block:: bash

    # CSRF-Token (response.csrf_token) und Sitzungs-Cookie abrufen und das Token für <token> einsetzen
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"Was ist Fess?","session_id":"abc123def456"}'

POST /chat/stream
=================

Führt eine Streaming-Chat-Vervollständigung durch.
Der Anfrage-Body ist identisch mit ``POST /chat`` (ChatRequest).

Die Erfolgsantwort ist im Format ``text/event-stream`` (Server-Sent Events) mit benannten Ereignissen.
Jedes Ereignis besteht aus ``event: <Name>`` und ``data: <JSON>``.

Validierungsfehler vor dem Stream werden weiterhin als JSON-Envelope zurückgegeben (gleiche Fehlercodes wie ``POST /chat``).
Ungültige Werte in ``fields.label`` oder ``extra_queries`` werden stillschweigend entfernt und sind weder im Antwort-Envelope noch in SSE-Ereignissen sichtbar.

Endpunkt
--------

::

    POST /api/v2/chat/stream

SSE-Ereignisse
--------------

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table::
   :header-rows: 1

   * - Ereignis
     - Beschreibung (Payload)
   * - ``phase``
     - Phasenübergang der Pipeline (``{ phase, status, message?, keywords?, hit_count?, ... }``). ``message`` und ``keywords`` werden bei onPhaseStart ausgegeben. Zusätzliche optionale Felder (z. B. ``hit_count``) stammen aus dem Payload von onPhaseComplete.
   * - ``chunk``
     - Fragment des generierten Textes (``{ content }``).
   * - ``sources``
     - Abgerufene Quellen (``{ sources: [ChatSource] }``).
   * - ``retry``
     - Backoff bei vorübergehendem Fehler (``{ phase, operation, attempt, max_attempts, sleep_ms, cause? }``).
   * - ``waiting``
     - Fortschritt bei lang andauernden Phasen (``{ phase, reason, elapsed_ms, timeout_ms }``).
   * - ``fallback``
     - Umschreibung der Abfrage oder Strategie-Fallback (``{ phase, reason, original_query?, new_query? }``).
   * - ``warning``
     - Behebbarer Warnhinweis (``{ phase, code, detail? }``).
   * - ``done``
     - Stream-Ende (``{ session_id, html_content? }``).
   * - ``error``
     - Abschließender Fehler mitten im Stream (``{ phase?, message, error_code }``). Das Feld ``message`` enthält denselben Wert wie ``error_code``. Clients sollten ``error_code`` zur Lokalisierung verwenden.

SSE-Stream-Beispiel:

::

    event: phase
    data: {"phase":"search","status":"start","message":"Searching documents...","keywords":"Fess Installation"}

    event: chunk
    data: {"content":"Fess ist"}

    event: sources
    data: {"sources":[{"rank":1,"title":"Installationsanleitung","url":"https://fess.codelibs.org/de/stable/install/index.html"}]}

    event: done
    data: {"session_id":"abc123def456"}

HTTP-Statuscodes
----------------

Wenn die Validierung vor dem Stream fehlschlägt, werden folgende Fehlercodes als JSON-Envelope zurückgegeben:

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Code
     - Beschreibung
   * - 200
     - SSE-Stream gestartet (Erfolg).
   * - 400
     - Ungültige Anfrage (z. B. fehlendes ``message``-Feld, ``rag.chat.enabled=false``).
   * - 401
     - Eine Anmeldung ist erforderlich oder die Zugangsdaten sind ungültig (``auth_required``): ein anonymer Aufrufer, solange „Anmeldung erforderlich“ aktiviert ist, ein anonymer Aufrufer, den ``rag.chat.permissions`` nicht zulässt, oder ein Zugriffstoken, das fehlerhaft, nicht registriert oder abgelaufen ist.
   * - 403
     - Fehlendes oder abgelaufenes CSRF-Token, oder ein angemeldeter Benutzer, den ``rag.chat.permissions`` nicht zulässt. Auch eine Anmeldesitzung, die zuerst ihr Passwort ändern muss, erhält 403, mit dem ``error.code`` ``password_change_required`` (siehe :ref:`api-password-change-required`).
   * - 405
     - HTTP-Methode nicht erlaubt.
   * - 413
     - Der Anfrage-Body überschreitet die Größenbegrenzung (32 KiB).
   * - 415
     - ``Content-Type`` ist nicht ``application/json``, fehlt oder ``charset`` ist nicht UTF-8.
   * - 429
     - Rate-Limit oder Limit gleichzeitiger Anfragen überschritten.
   * - 500
     - Interner Serverfehler.

cURL-Beispiel
-------------

.. code-block:: bash

    # CSRF-Token (response.csrf_token) und Sitzungs-Cookie abrufen und das Token für <token> einsetzen
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat/stream" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"message":"Erzählen Sie mir etwas über die Funktionen von Fess"}'

DELETE /chat/sessions/{session_id}
===================================

Löscht den Gesprächsverlauf der angegebenen Chat-Sitzung.
Die Sitzung wird durch den Pfadparameter ``session_id`` identifiziert.

Bei Erfolg wird ``cleared: true`` zurückgegeben. Wenn keine übereinstimmende aktive Sitzung gefunden wird, wird ein ``not_found``-Fehler (HTTP 404) zurückgegeben.

Endpunkt
--------

::

    DELETE /api/v2/chat/sessions/{session_id}

Pfadparameter
-------------

.. tabularcolumns:: |p{3cm}|p{2cm}|p{10cm}|
.. list-table::
   :header-rows: 1

   * - Parameter
     - Typ
     - Beschreibung
   * - ``session_id``
     - string
     - Sitzungs-ID, deren Verlauf gelöscht werden soll. minLength 1, maxLength 100, Muster ``^[A-Za-z0-9._-]+$``.

Antwort
-------

**Bei Erfolg (HTTP 200, ChatClearResponse)**

Die Antwort ist im gemeinsamen Envelope ``response`` enthalten. ``session_id`` und ``cleared`` sind stets vorhanden.

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elemente von response
   :header-rows: 1

   * - Feld
     - Typ
     - Beschreibung
   * - ``session_id``
     - string
     - Sitzungs-ID.
   * - ``cleared``
     - boolean
     - Stets ``true`` (wenn die Sitzung gefunden und gelöscht wurde).

Antwort-Beispiel:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123def456",
        "cleared": true
      }
    }

HTTP-Statuscodes
----------------

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Code
     - Beschreibung
   * - 200
     - Sitzung wurde gelöscht.
   * - 400
     - Ungültige Anfrage (z. B. ``session_id`` entspricht nicht dem Muster ``^[A-Za-z0-9._-]+$`` oder der Längenbegrenzung von 1–100 Zeichen, oder ``rag.chat.enabled=false``).
   * - 401
     - Eine Anmeldung ist erforderlich oder die Zugangsdaten sind ungültig (``auth_required``): ein anonymer Aufrufer, solange „Anmeldung erforderlich“ aktiviert ist, ein anonymer Aufrufer, den ``rag.chat.permissions`` nicht zulässt, oder ein Zugriffstoken, das fehlerhaft, nicht registriert oder abgelaufen ist.
   * - 403
     - Fehlendes oder abgelaufenes CSRF-Token, oder ein angemeldeter Benutzer, den ``rag.chat.permissions`` nicht zulässt. Auch eine Anmeldesitzung, die zuerst ihr Passwort ändern muss, erhält 403, mit dem ``error.code`` ``password_change_required`` (siehe :ref:`api-password-change-required`).
   * - 404
     - Keine übereinstimmende aktive Sitzung gefunden.
   * - 405
     - HTTP-Methode nicht erlaubt.
   * - 429
     - Rate-Limit überschritten.
   * - 500
     - Interner Serverfehler.

cURL-Beispiel
-------------

.. code-block:: bash

    # CSRF-Token (response.csrf_token) und Sitzungs-Cookie abrufen und das Token für <token> einsetzen
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X DELETE "http://localhost:8080/api/v2/chat/sessions/abc123def456" \
         -b cookies.txt \
         -H "X-Fess-CSRF-Token: <token>"

Sicherheit
==========

Sicherheitshinweise bei der Verwendung der Chat-API:

1. **Authentifizierung**: Die v2-API verwendet sitzungsbasierte Authentifizierung. Details siehe :doc:`api-overview`.
2. **CSRF**: Für zustandsändernde Anfragen ist der ``X-Fess-CSRF-Token``-Header erforderlich.
3. **Rate-Limiting**: Zum Schutz vor DoS-Angriffen gilt ein benutzerspezifisches Rate-Limit (Standard: 30/Minute). Der Konfigurationsschlüssel ist ``api.chat.rate.limit.per.user.per.minute``.

Referenzinformationen
=====================

- :doc:`../config/rag-chat` - Konfiguration des KI-Suchmodus
- :doc:`../config/llm-overview` - Übersicht zur LLM-Integration
- :doc:`../user/chat-search` - Chat-Suchanleitung für Endbenutzer
- :doc:`api-overview` - API-Übersicht
