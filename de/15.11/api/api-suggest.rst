==============
Vorschlags-API
==============

Vorschlagswörterliste abrufen
==============================

Anfrage
-------

==================  ====================================================
HTTP-Methode        GET
Endpunkt            ``/api/v2/suggest-words``
==================  ====================================================

Durch Senden einer Anfrage wie ``http://<Server Name>/api/v2/suggest-words?q=fes`` an |Fess| können Sie eine Liste von Vorschlagswörtern für das eingegebene Präfix im JSON-Format erhalten.

Vorschlagswörter stammen aus drei Quellen:

- **Dokumente** — Werden aus gecrawlten Dokumenten generiert. Um sie zu erhalten, aktivieren Sie „Vorschläge aus Dokumenten“ in der Verwaltungsoberfläche unter System > Allgemein.
- **Suchbegriffe (Suchprotokoll)** — Werden aus den Suchprotokollen der Benutzer generiert. Um sie zu erhalten, aktivieren Sie „Vorschläge aus Suchbegriffen“ in der Verwaltungsoberfläche unter System > Allgemein.
- **Benutzerwörterbuch** — Von Administratoren eingetragene Vorschlagswörter. Diese werden unabhängig von den obigen Einstellungen stets zurückgegeben.

Auch wenn „Vorschläge aus Dokumenten“ und „Vorschläge aus Suchbegriffen“ deaktiviert sind, gibt die API keinen Fehler zurück; die entsprechenden Vorschlagswörter werden lediglich aus den Ergebnissen ausgelassen.
Vorschlagswörter werden außerdem automatisch anhand der Rollen des anfragenden Benutzers gefiltert.

Informationen zum gemeinsamen Antwort-Envelope und zum Fehlermodell finden Sie unter :doc:`api-overview`.

Anfrageparameter
----------------

Die verfügbaren Anfrageparameter sind wie folgt:

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Anfrageparameter

   * - q
     - Suchbegriff (Präfix) für den Vorschlag. Wenn nicht angegeben, werden Vorschlagswörter ohne Präfixfilterung zurückgegeben. Die maximale Länge beträgt ``api.param.max.length`` (Standardwert 1000) Zeichen, die maximale Anzahl durch Leerzeichen oder ideografische Leerzeichen getrennter Begriffe ``api.suggest.max.terms`` (Standardwert 20). Wird eine der Grenzen überschritten, wird ein ``invalid_request``-Fehler (HTTP 400) zurückgegeben. (Beispiel) ``q=fes``
   * - num
     - Maximale Anzahl der vorgeschlagenen Wörter (ganze Zahl >= 1). Standard ``10``. Ein Wert von ``0`` oder weniger führt zu ``invalid_request`` (HTTP 400). Ein Wert über ``paging.search.page.max.size`` (Standard ``100``) wird darauf begrenzt. Bei Angabe eines nicht-numerischen Werts wird der Standardwert verwendet. (Beispiel) ``num=20``
   * - fn
     - Feldname zur Eingrenzung der Vorschlagsziele. Kann mehrfach angegeben werden (Array). Höchstens ``api.param.max.array.size`` (Standardwert 100) Werte mit jeweils höchstens ``api.param.max.length`` (Standardwert 1000) Zeichen. Bei Überschreitung wird ein ``invalid_request``-Fehler (HTTP 400) zurückgegeben. (Beispiel) ``fn=content&fn=title``
   * - lang
     - Angabe der Suchsprache. Kann mehrfach angegeben werden (Array). Die Werte werden gemäß ``query.language.mapping`` in Sprachcodes umgewandelt (zum Beispiel ``en-US`` in ``en``), nicht unterstützte und doppelte Werte werden verworfen. Verwendet werden die ersten ``api.suggest.max.languages`` (Standardwert 5) in der angegebenen Reihenfolge, die übrigen werden ohne Fehler ignoriert. Für Anzahl und Länge der Werte gelten dieselben Grenzen wie bei ``fn``. (Beispiel) ``lang=en``
   * - label
     - Label-(Tag-)Name zum Filtern. Kann mehrfach angegeben werden (Array). Die angegebenen Werte werden mit den ``types`` der jeweiligen Vorschlagswörter abgeglichen. Für Anzahl und Länge der Werte gelten dieselben Grenzen wie bei ``fn``. (Beispiel) ``label=java``

.. note::

   In v2 wird der Feldname über den Parameter ``fn`` angegeben (nicht ``fields`` wie in v1).
   Anstatt Werte als kommagetrennte Zeichenkette aufzulisten, wird ``fn`` wiederholt angegeben, um mehrere Werte zu übergeben.

Antwort
-------

Bei Erfolg wird eine Antwort im gemeinsamen Envelope-Format zurückgegeben:

::

    {
      "response": {
        "status": 0,
        "q": "fes",
        "page_size": 10,
        "record_count": 355,
        "query_time": 18,
        "suggest_words": [
          {
            "text": "fess",
            "types": [
              "label1"
            ]
          }
        ]
      }
    }

Die einzelnen Elemente von ``response`` haben folgende Bedeutung:

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Antwortinformationen

   * - q
     - Angefragter Suchbegriff (Zeichenkette). Gibt eine leere Zeichenkette zurück, wenn ``q`` nicht angegeben wurde.
   * - page_size
     - Anzahl der tatsächlich zurückgegebenen Vorschlagswörter (Anzahl der Elemente in ``suggest_words``). Das ist nicht der Wert von ``num`` und kann kleiner sein.
   * - record_count
     - Gesamtanzahl der übereinstimmenden Vorschlagswörter (64-Bit-Ganzzahl).
   * - query_time
     - Abfrageverarbeitungszeit in Millisekunden (64-Bit-Ganzzahl).
   * - suggest_words
     - Array der Vorschlagswörter. Jedes Element enthält ``text`` und ``types``.
   * - text
     - Vorschlagswort (Zeichenkette).
   * - types
     - Array der dem Vorschlagswort zugeordneten Tags (Array von Zeichenketten). Jeder Tag wird aus dem Feld ``label`` oder ``virtual_host`` eines Dokuments abgeleitet oder aus Filterbedingungen, die aus dem Suchprotokoll extrahiert wurden. Gibt ein leeres Array zurück, wenn keine Tags vorhanden sind.

.. note::

   ``types`` enthält Tag-Werte und nicht die Art des Vorschlagsworts (wie z. B. ``document`` oder ``query``). Dieses Array entspricht dem Feld ``labels`` von Vorschlagseinträgen in v1.
   Der Anfrageparameter ``label`` filtert anhand dieser ``types``-Werte.

Verwendungsbeispiele
====================

Beispielanfrage mit curl:

::

    curl "http://localhost:8080/api/v2/suggest-words?q=fes"

Fehlerantwort
=============

Wenn die Vorschlags-API fehlschlägt, wird der gemeinsame Fehler-Envelope zurückgegeben. Details zum Fehlermodell finden Sie unter :doc:`api-overview`.

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Fehlerantwort

   * - Statuscode
     - Beschreibung
   * - 400 Bad Request
     - Wenn ``num`` ``0`` oder weniger ist, wenn ``q``, ``fn``, ``lang`` oder ``label`` ``api.param.max.length`` bzw. ``api.param.max.array.size`` überschreitet oder wenn ``q`` mehr Begriffe als ``api.suggest.max.terms`` enthält. ``error.code`` ist ``invalid_request``.
   * - 401 Unauthorized
     - Wenn eine Authentifizierung erforderlich ist (Anmeldepflicht aktiviert und anonymer Aufrufer, oder die Anfrage enthält ein nicht registriertes oder abgelaufenes Zugriffstoken).
   * - 403 Forbidden
     - Die Anmeldesitzung muss zuerst ihr Passwort ändern. ``error.code`` ist ``password_change_required`` (siehe :ref:`api-password-change-required`).
   * - 405 Method Not Allowed
     - Wenn eine nicht unterstützte HTTP-Methode angegeben wurde. Der ``Allow``-Header gibt ``GET`` an.
   * - 500 Internal Server Error
     - Wenn ein interner Serverfehler auftritt.
   * - 503 Service Unavailable
     - Wenn die Suchmaschine die Anfrage nicht entgegennehmen konnte: Sie ist nicht erreichbar oder hat die Anfrage wegen fehlender Kapazität abgelehnt. ``error.code`` ist ``service_unavailable``, und ein ``Retry-After``-Header nennt die Wartezeit in Sekunden (``5``). Die Anfrage selbst ist in Ordnung; versuchen Sie es nach kurzer Wartezeit erneut.
