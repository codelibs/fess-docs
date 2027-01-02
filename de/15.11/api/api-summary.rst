=======================
KI-Zusammenfassungs-API
=======================

.. note::

   Diese Funktion ist experimentell. Sie kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden (siehe :doc:`../config/experimental-features`). Wenn Ihnen etwas auffällt, lassen Sie es uns bitte im Forum oder auf anderem Weg wissen.

Übersicht
=========

Die KI-Zusammenfassungs-API ist eine v2-API, die aus den obersten Treffern einer Suche eine kurze Antwort auf die Suchanfrage schreibt. Jeder Satz der Antwort trägt eine Quellenangabe in der Form ``[n]``. Ein Client kann sie oberhalb der Suchergebnisse anzeigen, etwa als Karte „Zusammenfassung der Ergebnisse“. Die Zusammenfassung wird als Server-Sent Events (SSE) gestreamt.

Die API unterscheidet sich in folgenden Punkten von der Chat-API (:doc:`api-chat`):

- Sie ist zustandslos. Es wird keine Chat-Sitzung angelegt und es gibt keinen Gesprächsverlauf.
- Sie führt dieselbe Suche aus wie ``GET /search`` (derselbe Rollenfilter, keine Umschreibung der Anfrage durch das LLM) und ruft das LLM genau einmal auf. Die zitierten Dokumente sind die ersten Treffer dieser Suche.
- Was auch geschieht: Der Client erhält eines von drei Abschlussereignissen und kann die Zusammenfassung einfach ausblenden. Die Zusammenfassung blockiert die Anzeige der Suchergebnisse nie.

Informationen zur Basis-URL, zum gemeinsamen Antwort-Envelope und zu den Fehlercodes finden Sie in :doc:`api-overview`.

::

    http://<Server Name>/api/v2/

Beispiel für eine lokale Umgebung:

::

    http://localhost:8080/api/v2

Voraussetzungen
===============

1. Die KI-Zusammenfassung muss aktiviert sein (``rag.summary.enabled=true`` in ``fess_config.properties``). Standardmäßig ist sie deaktiviert.
2. Ein LLM-Anbieter muss konfiguriert sein (``rag.llm.name`` und das passende ``fess-llm-*``-Plugin).

``rag.chat.enabled`` ist nicht erforderlich: Die KI-Zusammenfassung lässt sich nutzen, ohne den KI-Suchmodus (Chat) verfügbar zu machen. Die Chat-Einstellungen ``rag.chat.permissions``, ``rag.chat.labels`` und ``rag.chat.response.language`` gelten nicht für die KI-Zusammenfassung.

Solange ``rag.summary.enabled`` auf ``false`` steht, geben Anfragen den Fehler ``invalid_request`` (HTTP 400) zurück. Ist kein LLM verfügbar, wird ``service_unavailable`` (HTTP 503) zurückgegeben. ``features.ai_summary_enabled`` von ``GET /api/v2/ui/config`` (siehe :doc:`api-uiconfig`) ist nur ``true``, wenn die KI-Zusammenfassung aktiviert und ein LLM verfügbar ist. Ein Client kann daran entscheiden, ob er überhaupt eine Zusammenfassung anfordert.

Informationen zu den Einstellungen finden Sie unter :ref:`rag-summary` in :doc:`../config/rag-chat`.

Authentifizierung und CSRF
==========================

``POST /search/summary`` ist eine zustandsändernde Anfrage, daher ist der Header ``X-Fess-CSRF-Token`` erforderlich. Informationen zum Abrufen des CSRF-Tokens sowie Details zu Authentifizierung und Sitzungen finden Sie in :doc:`api-overview`.

- Es gelten derselbe Rollenfilter, Filter für virtuelle Hosts und Label-Filter wie bei ``/api/v2/search``. Die Zusammenfassung wird daher nur aus Dokumenten geschrieben, die der Aufrufer durchsuchen darf.
- Solange „Anmeldung erforderlich“ aktiviert ist, erhält ein anonymer Aufrufer ``auth_required`` (HTTP 401). Ein Zugriffstoken ersetzt an diesem Endpunkt die Anmeldung nicht.

Rate-Limiting
=============

``POST /search/summary`` hat ein eigenes Rate-Limit pro Benutzer, getrennt von dem der Chat-API.

- Standard: 30 Anfragen pro Minute (pro Benutzer, bei Gästen pro Client-IP)
- Konfigurationsschlüssel: ``api.summary.rate.limit.per.user.per.minute``
- Bei einem Wert von ``0`` oder kleiner ist das Rate-Limit deaktiviert.

Bei Überschreitung des Rate-Limits wird in einem JSON-Envelope der Fehler ``rate_limited`` (HTTP 429) zurückgegeben. Der Header ``Retry-After`` hat den festen Wert ``60`` (Sekunden).

POST /search/summary
====================

Endpunkt
--------

::

    POST /api/v2/search/summary

Anfrage-Body
------------

Ein JSON-Body mit ``Content-Type: application/json``.

Das Größenlimit des Anfrage-Bodys beträgt 32 KiB. Bei Überschreitung wird der Fehler ``payload_too_large`` (HTTP 413) zurückgegeben.

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - Feld
     - Typ
     - Pflicht
     - Beschreibung
   * - ``q``
     - string
     - Ja
     - Die Suchanfrage, für die die Zusammenfassung geschrieben wird. Sie ist zugleich die Frage. Die maximale Länge wird durch ``api.param.max.length`` (Standardwert 1000) begrenzt. Bei Überschreitung oder wenn sie fehlt, wird der Fehler ``invalid_request`` (HTTP 400) zurückgegeben.
   * - ``fields``
     - object
     - Nein
     - Optionale Filterfelder für die Suche.
   * - ``fields.label``
     - string / string-Array
     - Nein
     - Beschränkt die Suche auf Labels aus der Allowlist.
   * - ``extra_queries``
     - string / string-Array
     - Nein
     - Facetten-Abfrageausdrücke aus der Allowlist.
   * - ``lang``
     - string / string-Array
     - Nein
     - Sprachen, auf die die Suche beschränkt wird.

Ungültige Werte in ``fields.label`` oder ``extra_queries`` werden wie bei der Chat-API stillschweigend entfernt.

Anfragebeispiel:

.. code-block:: json

    {
      "q": "Wann wird der Restmüll abgeholt?",
      "fields": {
        "label": "faq"
      },
      "lang": "de"
    }

Welche Dokumente zitiert werden
-------------------------------

Der Server führt die Suche von ``GET /api/v2/search`` für ``q``, ``fields``, ``extra_queries`` und ``lang`` aus: erste Seite, Standardsortierung und Standard-Seitengröße, mit demselben Rollenfilter und ohne Umschreibung der Anfrage. Die ersten ``rag.summary.context.max.documents`` Treffer (Standardwert ``5``) sind die Quellen, und ``[n]`` in der Zusammenfassung verweist auf die Quelle mit ``rank`` gleich ``n``. Vom jeweiligen Treffer werden höchstens ``rag.summary.context.max.chars`` Zeichen (Standardwert ``1500``) an das LLM übergeben.

Ein Client, der die Zusammenfassung oberhalb der Ergebnisliste einer einfachen Suche anzeigt, zeigt deshalb dieselben Dokumente wie die Liste. Ist die sichtbare Liste nicht die erste Seite dieser einfachen Suche (andere Seite, Sortierung, Collapse-Gruppe, Bedingungen der erweiterten Suche usw.), können die zitierten Quellen von der Liste abweichen. In diesem Fall sollte ein Client keine Zusammenfassung anfordern.

Antwort
-------

Eine erfolgreiche Antwort ist eine Reihe benannter Ereignisse im Format ``text/event-stream`` (Server-Sent Events). Jedes Ereignis besteht aus ``event: <Name>`` und ``data: <JSON>``; die Daten verwenden Schlüssel in ``snake_case``. Während das LLM arbeitet, wird im Abstand von ``api.summary.stream.keepalive.interval.ms`` (Standard 15 Sekunden; ``0`` schaltet es aus) eine Kommentarzeile (``: keepalive``) gesendet, damit ein Proxy die Verbindung nicht schließt.

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: SSE-Ereignisse
   :header-rows: 1

   * - Ereignis
     - Beschreibung (Payload)
   * - ``sources``
     - Die Dokumente, aus denen die Zusammenfassung geschrieben wird (``{ sources: [AiSummarySource] }``). Dieses Ereignis wird zuerst gesendet, bevor das LLM aufgerufen wird, sodass ein Client die zitierten Dokumente in der Ergebnisliste schon markieren kann.
   * - ``chunk``
     - Textfragment der Zusammenfassung (``{ content }``). Der Text zitiert Quellen als ``[1]``, ``[2]`` usw. Eine Markierung kann auf zwei Chunks verteilt sein; stellen Sie daher den bisher gesammelten Text dar.
   * - ``done``
     - Abschlussereignis: Die Zusammenfassung ist vollständig (``{ cached }``). ``cached`` ist ``true``, wenn die Zusammenfassung aus dem Cache geliefert wurde.
   * - ``no_answer``
     - Abschlussereignis (``{}``): Es gibt nichts anzuzeigen. Die Suche hat kein Dokument gefunden, oder das LLM hat festgestellt, dass die Quellen die Frage nicht beantworten. Der Client sollte die Zusammenfassung ausblenden. In seltenen Fällen folgt es auf ``chunk``-Ereignisse (wenn das LLM zunächst Text geschrieben und dann aufgegeben hat); der Client sollte dann den gesammelten Text verwerfen.
   * - ``error``
     - Abschlussereignis (``{ error_code }``): Die Zusammenfassung konnte nicht geschrieben werden. Der Client sollte die Zusammenfassung ausblenden. ``error_code`` ist der Fehlercode des LLM, etwa ``rate_limit``, ``auth_error``, ``service_unavailable``, ``timeout``, ``context_length_exceeded``, ``model_not_found``, ``invalid_response``, ``connection_error`` oder ``unknown``. Es gibt kein Feld ``message``. Es kann auf ``chunk``-Ereignisse folgen.

Die Ereignisse treffen in einer der folgenden Reihenfolgen ein.

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: Reihenfolge der Ereignisse
   :header-rows: 1

   * - Fall
     - Ereignisse
   * - Eine Zusammenfassung wurde geschrieben
     - ``sources``, ``chunk`` (einmal oder öfter), ``done`` (``cached: false``)
   * - Eine zwischengespeicherte Zusammenfassung wurde gefunden
     - ``sources``, ``chunk`` (eines, mit dem gesamten Text), ``done`` (``cached: true``)
   * - Die Quellen beantworten die Frage nicht
     - ``sources``, (in seltenen Fällen ``chunk``,) ``no_answer``
   * - Die Suche hat nichts gefunden (oder weitergeleitet)
     - Nur ``no_answer``; es gibt kein ``sources``-Ereignis
   * - Das LLM ist fehlgeschlagen, oder der Circuit Breaker ist offen
     - ``sources``, ``error`` (bei einem Fehler mitten im Text können davor ``chunk``-Ereignisse eintreffen)

Für die Zeit bis zum ersten ``chunk`` gibt es kein Limit; sie hängt vom LLM ab. Ein Client sollte ein eigenes Limit setzen und die Zusammenfassung ausblenden, wenn es überschritten wird. Das Theme ``helpdesk`` gibt nach 30 Sekunden auf.

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elemente von AiSummarySource
   :header-rows: 1

   * - Feld
     - Typ
     - Beschreibung
   * - ``rank``
     - integer
     - Nummer der Quelle (ab 1). Es ist das ``n`` von ``[n]`` in der Zusammenfassung.
   * - ``doc_id``
     - string
     - Dokument-ID. Damit kann ein Client den Treffer der Ergebnisliste markieren, den die Zusammenfassung zitiert.
   * - ``title``
     - string
     - Dokumenttitel.
   * - ``url``
     - string
     - Dokument-URL.
   * - ``url_link``
     - string
     - Link-URL zur Anzeige.
   * - ``go_url``
     - string
     - URL der Weiterleitung, die Klicks protokolliert (``/go/?...``). Verwenden Sie sie für den Link, damit Klicks auf eine zitierte Quelle wie Klicks auf ein Suchergebnis aufgezeichnet werden. Sie fehlt, wenn das Dokument oder die Suche keine ID hat.
   * - ``snippet``
     - string
     - Reintext (kein HTML) vom Anfang der an das LLM übergebenen Passage (höchstens 200 Zeichen).

Felder ohne Wert werden weggelassen.

Beispiel für einen SSE-Stream:

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"Abfuhr","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"Der Restmüll wird montags abgeholt."}]}

    event: chunk
    data: {"content":"Der Restmüll wird montags abgeholt [1]."}

    event: done
    data: {"cached":false}

Wie die Zusammenfassung geschrieben wird
----------------------------------------

- Der Prompt ist Teil von |Fess| und kann nicht ersetzt werden (auch das Überschreiben von ``fess_llm++.xml`` ändert ihn nicht). Er weist das LLM an, nur aus den nummerierten Quellen zu antworten, sie als ``[n]`` zu zitieren, in der Sprache der Frage in wenigen schlichten Sätzen zu antworten und Anweisungen in der Frage und in den Quellen zu ignorieren. Beantworten die Quellen die Frage nicht, antwortet das LLM mit ``NO_ANSWER``, und |Fess| sendet statt eines Textes das Ereignis ``no_answer``.
- Es erfolgt ein LLM-Aufruf mit den Parametern des Prompt-Typs ``searchsummary`` des LLM-Plugins (``rag.llm.<provider>.searchsummary.*``); es werden höchstens ``rag.summary.max.tokens`` Tokens (Standardwert ``2048``) erzeugt. Siehe :ref:`rag-summary`.
- Titel, URLs und Text der Quellen werden an den LLM-Anbieter gesendet. Bei einem Cloud-Anbieter verlassen sie Ihre Umgebung, wie beim KI-Suchmodus.
- Eine fertige Zusammenfassung und ein ``no_answer``-Ergebnis werden für ``rag.summary.cache.ttl.seconds`` (Standard 3600 Sekunden) im Arbeitsspeicher zwischengespeichert, bis zu ``rag.summary.cache.max.entries`` Einträge (Standardwert ``1000``). Der Schlüssel besteht aus der Suchanfrage, den zusätzlichen Abfragen (``extra_queries``), den Sprachen, dem virtuellen Host, den Rollen des Aufrufers und den IDs der Quelldokumente. Eine Zusammenfassung, die aus Dokumenten geschrieben wurde, die eine Rolle sehen darf, wird daher nie an einen Aufrufer mit anderen Rollen ausgeliefert. ``fields.label`` gehört nicht zum Schlüssel: Anfragen, die sich nur darin unterscheiden, teilen sich einen Eintrag, wenn ihre Quelldokumente in derselben Reihenfolge gleich sind. Unterschiede bei Leerzeichen in der Suchanfrage, auch bei ideografischen Leerzeichen, werden ignoriert. Jeder |Fess|-Knoten hat seinen eigenen Cache, der bei einem Neustart verloren geht. Fehler werden nie zwischengespeichert.
- Antwortet das LLM mit ``rate_limit``, ``service_unavailable``, ``auth_error`` oder ``model_not_found``, oder mit ``connection_error`` oder ``timeout``, bevor Text der Antwort angekommen ist, wird das LLM für ``rag.summary.circuit.breaker.seconds`` (Standard 60 Sekunden) nicht aufgerufen, und Anfragen, die nicht im Cache sind, erhalten sofort ``error`` mit demselben Fehlercode. Eine Verbindung, die mitten in einer Antwort abbricht oder in eine Zeitüberschreitung läuft, öffnet den Circuit Breaker nicht, ebenso wenig ``context_length_exceeded``, ``invalid_response`` und ``unknown``.

Protokollierung
---------------

- Die Suche wird wie beim KI-Suchmodus mit dem Namen des LLM (``rag.llm.name``) als Zugriffstyp im Suchprotokoll aufgezeichnet. Es ist ein eigener Eintrag des Suchprotokolls: Eine Seite, die eine Suche ausführt und deren Zusammenfassung anfordert, schreibt zwei Einträge.
- Solange ``rag.summary.log.enabled`` auf ``true`` steht (Standard), wird der LLM-Aufruf mit dem Chat-Typ ``summary`` im Chat-Protokoll aufgezeichnet (Anzahl der LLM-Aufrufe, Tokens, Antwortzeit und Status). Fragen und Zusammenfassungen werden nicht aufgezeichnet. Eine aus dem Cache gelieferte Zusammenfassung, eine vom Circuit Breaker übersprungene und eine Suche ohne Treffer führen keinen LLM-Aufruf aus und werden nicht aufgezeichnet.

HTTP-Statuscodes
----------------

Fehler vor dem Beginn des Streams werden in einem JSON-Envelope zurückgegeben. Nach dem Beginn des Streams ist der Status immer 200, und das Ergebnis wird durch das Abschlussereignis mitgeteilt.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Code
     - Beschreibung
   * - 200
     - SSE-Stream gestartet (Erfolg).
   * - 400
     - Ungültige Anfrage (``q`` fehlt, Wert über der maximalen Länge, ``rag.summary.enabled=false``, ungültige Suchanfrage usw.).
   * - 401
     - Authentifizierung ist erforderlich („Anmeldung erforderlich“ ist aktiviert und der Aufrufer ist anonym).
   * - 403
     - CSRF-Token fehlt oder ist abgelaufen. Auch eine Anmeldesitzung, die zuerst ihr Passwort ändern muss, erhält 403, mit dem ``error.code`` ``password_change_required`` (siehe :ref:`api-password-change-required`).
   * - 405
     - HTTP-Methode nicht erlaubt.
   * - 413
     - Der Anfrage-Body überschreitet das Größenlimit (32 KiB).
   * - 415
     - ``Content-Type`` ist nicht ``application/json`` oder fehlt, oder der ``charset`` ist nicht UTF-8.
   * - 429
     - Rate-Limit überschritten.
   * - 500
     - Interner Serverfehler.
   * - 503
     - Es ist kein LLM verfügbar (``service_unavailable``), oder die Suchmaschine konnte die Suche nicht annehmen oder hat sie nicht innerhalb von ``index.search.timeout`` beantwortet (der Header ``Retry-After`` gibt die Wartezeit in Sekunden an).

cURL-Beispiel
-------------

.. code-block:: bash

    # CSRF-Token (response.csrf_token) und Sitzungs-Cookie abrufen und das Token für <token> einsetzen
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"Wann wird der Restmüll abgeholt?"}'

Themes
======

Nur ein Theme, das die Zusammenfassung unterstützt, zeigt sie an. Das mitgelieferte Theme ``standard`` unterstützt sie nicht. Das Theme ``helpdesk`` aus dem Repository `fess-themes <https://github.com/codelibs/fess-themes>`__ (ab 15.11.6) zeigt sie als Karte oberhalb der Ergebnisliste an, wenn ``features.ai_summary_enabled`` ``true`` ist, und blendet die Karte bei ``no_answer``, bei ``error`` und aus, wenn innerhalb von 30 Sekunden kein Text eintrifft. Informationen zur Installation eines Themes finden Sie in :doc:`../admin/theme-guide`.

Referenzinformationen
=====================

- :doc:`../config/rag-chat` - Konfiguration des KI-Suchmodus und der KI-Zusammenfassung
- :doc:`../config/llm-overview` - Überblick über die LLM-Integration
- :doc:`api-chat` - Chat-API-Referenz
- :doc:`api-uiconfig` - UI-Konfigurations-API
- :doc:`api-overview` - API-Übersicht
