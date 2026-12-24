==========================
Documents API
==========================

Übersicht
=========

Die Documents API ist eine Admin API von |Fess|, mit der Dokumente gesammelt im Index registriert werden können.
Externe Systeme können Dokumente direkt zum Index hinzufügen, ohne den Crawler zu verwenden.
Mit einer einzigen Anfrage können mehrere Dokumente auf einmal registriert werden.

Basis-URL
=========

::

    /api/admin/documents

Authentifizierung
=================

Um diese API aufzurufen, ist eine Authentifizierung mit einem Zugriffstoken erforderlich, wie in :doc:`api-admin-overview` beschrieben.
Das Zugriffstoken muss mit der Zugriffsberechtigung für die Admin API (standardmäßig ``Radmin-api``) ausgestattet sein.
Diese Berechtigung kann über den Konfigurationsschlüssel ``api.admin.access.permissions`` geändert werden.

.. warning::

   Ein Token mit dieser Berechtigung kann alle Admin-APIs aufrufen, nicht nur diesen Endpunkt.
   Stellen Sie für die Registrierung ein eigenes Token aus, setzen Sie ein Ablaufdatum und halten Sie es geheim.
   Geben Sie im Berechtigungsfeld des Zugriffstoken-Bildschirms ``{role}admin-api`` ein (gespeichert wird ``Radmin-api``).

Endpunktliste
=============

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Methode
     - Pfad
     - Beschreibung
   * - PUT
     - /bulk
     - Dokumente gesammelt registrieren

.. note::

   Dieser Endpunkt akzeptiert ausschließlich die Methode ``PUT``.

Dokumente gesammelt registrieren
=================================

Registriert mehrere Dokumente gesammelt im Index.

Anfrage
-------

::

    PUT /api/admin/documents/bulk
    Content-Type: application/json

Anfrage-Body
~~~~~~~~~~~~

.. code-block:: json

    {
      "documents": [
        {
          "url": "https://example.com/page1",
          "title": "Beispielseite 1",
          "content": "Dies ist der Textinhalt von Seite 1."
        },
        {
          "url": "https://example.com/page2",
          "title": "Beispielseite 2",
          "content": "Dies ist der Textinhalt von Seite 2."
        }
      ]
    }

Feldbeschreibungen
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Feld
     - Erforderlich
     - Beschreibung
   * - ``documents``
     - Ja
     - Array der zu registrierenden Dokumente. Jedes Dokument wird als Map aus Feldnamen und Werten angegeben. Bei ``null`` oder einem leeren Array wird ein Fehler zurückgegeben (``status`` = ``1``).

Dokumentenfelder
~~~~~~~~~~~~~~~~

Für jedes Dokument können die Felder des Index frei als Map aus Namen und Werten angegeben werden.
Mindestens ``url`` und ``title`` müssen angegeben werden (gemäß der Konfiguration der Pflichtfelder
``index.admin.required.fields``; der Standardwert ist ``url,title,role,boost``, wobei
``role`` und ``boost`` wie unten beschrieben automatisch ergänzt werden und daher praktisch nur
``url`` und ``title`` verpflichtend sind).

Fehlt bei nur einem Dokument ein Pflichtfeld oder passt ein Typ nicht, wird die gesamte Anfrage abgelehnt und kein Dokument registriert.

Die folgenden Felder werden automatisch ergänzt, wenn sie weggelassen werden:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Standardwert bei Weglassen
   * - ``content_length``
     - Summe der Zeichenanzahl von ``title`` und ``content``
   * - ``favorite_count``
     - ``0``
   * - ``click_count``
     - ``0``
   * - ``boost``
     - ``1.0``
   * - ``role``
     - ``["Rguest", "1guest"]`` (Gastrollen, wenn ``role.search.guest.permissions`` den Standardwert hat)
   * - ``last_modified``
     - Aktueller Zeitstempel
   * - ``timestamp``
     - Aktueller Zeitstempel

Außerdem werden folgende Felder bei der Registrierung automatisch generiert:

- ``id`` - Wird deterministisch aus der ``url`` (sowie ``role`` und ``virtual_host``) des Dokuments
  generiert und als Dokument-ID (``_id``) in OpenSearch verwendet. Der Wert wird in
  ``items[].id`` der Antwort zurückgegeben.
- ``doc_id`` - Bei jeder Registrierung wird eine zufällige UUID generiert und als Dokumentfeld gespeichert.

.. note::

   ``id`` wird aus der Kombination von ``url``, ``role`` und ``virtual_host`` erzeugt. Wird dieselbe Kombination
   erneut registriert, wird das vorhandene Dokument vollständig ersetzt (``items[].result`` ist ``OK``). Weggelassene
   Felder werden nicht übernommen, und Werte wie ``click_count`` fallen auf den Standardwert zurück.

   Mit anderem ``role`` oder ``virtual_host`` entsteht ein weiteres Dokument, und das Dokument mit den alten
   Berechtigungen bleibt bestehen. Um Berechtigungen zu ändern, löschen Sie nach URL (siehe Verwendungsbeispiele)
   und registrieren Sie erneut.

Berechtigungen angeben (role)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Werte von ``role`` werden nicht umgewandelt, sondern genau wie angegeben gespeichert.
Werte der Form ``{user}taro`` oder ``{role}guest`` passen zu keinem Suchbenutzer.
Geben Sie kodierte Werte wie die folgenden als Array an.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Wert
     - Bedeutung
   * - ``1taro``
     - Benutzer ``taro`` (Präfix ``1``)
   * - ``2sales``
     - Gruppe ``sales`` (Präfix ``2``)
   * - ``Radmin``
     - Rolle ``admin`` (Präfix ``R``)
   * - ``D2sales``
     - Gruppe ``sales`` verweigern (``D`` vor den zu verweigernden Wert setzen)

Namen werden exakt verglichen, auch hinsichtlich Groß- und Kleinschreibung.
Geben Sie Verweigerungswerte zusammen mit Erlaubniswerten an. Ein Dokument nur mit Verweigerungswerten erscheint nicht in den Suchergebnissen.
Wird ``role`` weggelassen, werden die Gastrollen gesetzt, und das Dokument erscheint auch bei Suchen nicht angemeldeter Benutzer.

Ergänzende Hinweise
~~~~~~~~~~~~~~~~~~~

- Enthält das Feld ``lang`` den Wert ``"auto"``, wird die Sprache automatisch aus dem Fließtext erkannt.
- Wird ``config_id`` angegeben, wird die Ingest-Pipeline der entsprechenden Crawl-Konfiguration angewendet.
- Ist die Thumbnail-Generierung aktiviert (``thumbnail.crawler.enabled``), wird bei der Registrierung
  versucht, ein Thumbnail zu erstellen.
- Die Werte der einzelnen Felder werden gemäß den Typkonfigurationen (``index.admin.array.fields``,
  ``index.admin.date.fields``, ``index.admin.long.fields`` usw.) validiert.
  Bei Typinkonsistenz wird ein Fehler zurückgegeben (``status`` = ``1``).
- Ingest-Plugins von |Fess| werden nicht angewendet (die über ``config_id`` gewählte Ingest-Pipeline ist eine Funktion der Suchmaschine und hat damit nichts zu tun).
- ``label`` wird nicht anhand der Ziel-URLs der Label-Einstellungen vergeben. Geben Sie bei Bedarf Label-Werte als Array in ``label`` an.
  Der Job "Label Updater" überschreibt ``label`` mit den Werten, die sich aus der URL ergeben.

Antwort
-------

Die Antwort gibt das Verarbeitungsergebnis jedes registrierten Dokuments im Array ``items`` zurück.
Erfolgreiche Einträge enthalten ``result`` und ``id``, fehlgeschlagene Einträge enthalten ``result`` und ``message``.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "items": [
          {
            "result": "CREATED",
            "id": "abcdef0123456789"
          },
          {
            "result": "CREATED",
            "id": "0123456789abcdef"
          }
        ]
      }
    }

Ein ``status`` von ``0`` zeigt an, dass alle Dokumente erfolgreich registriert wurden.
Bei ``items[].result`` wird ``CREATED`` für neu erstellte Dokumente und ``OK`` für aktualisierte
vorhandene Dokumente gesetzt.

Schlägt die Registrierung bei einem der Einträge fehl, wird ``status`` zu ``9`` (FAILED) und
der betreffende Eintrag enthält ein ``message``-Feld (``result`` enthält dann einen Fehlerstatusnamen
wie ``CONFLICT`` oder ``BAD_REQUEST``). Erfolgreiche Einträge geben weiterhin ihre ``id`` zurück.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 9,
        "items": [
          {
            "result": "CREATED",
            "id": "abcdef0123456789"
          },
          {
            "result": "BAD_REQUEST",
            "message": "failure reason ..."
          }
        ]
      }
    }

.. note::

   Ist die Anfrage selbst ungültig (``documents`` nicht angegeben oder leer, fehlende Pflichtfelder,
   Typinkonsistenz bei Feldern usw.), wird die Dokumentregistrierung nicht ausgeführt und es wird
   eine Fehlerantwort mit ``status`` = ``1`` (BAD_REQUEST) und ``message`` zurückgegeben.
   In diesem Fall wird kein ``items``-Array zurückgegeben.

Antwortfelder
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``items``
     - Array der Verarbeitungsergebnisse je Dokument
   * - ``items[].result``
     - Statusname des Verarbeitungsergebnisses. ``CREATED`` bei Neuerstellung, ``OK`` bei Aktualisierung, bei Fehlschlag ein Fehlerstatusname wie ``BAD_REQUEST``
   * - ``items[].id``
     - ID des registrierten Dokuments (nur bei Erfolg)
   * - ``items[].message``
     - Meldung mit dem Fehlergrund (nur bei Fehlschlag)

Verwendungsbeispiele
====================

Dokumente gesammelt registrieren
---------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/documents/bulk" \
         -H "Authorization: Bearer ${FESS_TOKEN}" \
         -H "Content-Type: application/json" \
         -d '{
           "documents": [
             {
               "url": "https://example.com/page1",
               "title": "Beispielseite 1",
               "content": "Dies ist der Textinhalt von Seite 1.",
               "role": ["Rguest"]
             }
           ]
         }'

Dokumente nach URL löschen
--------------------------

Zum Löschen dient ``DELETE /api/admin/searchlist/query`` der :doc:`api-admin-searchlist`.
``q`` wird im JSON-Anfragetext angegeben, nicht in der Query-Zeichenfolge der URL.
Steht die URL in Anführungszeichen, wie in ``url:"..."``, werden die Dokumente mit genau dieser URL ausgewählt.

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/searchlist/query" \
         -H "Authorization: Bearer ${FESS_TOKEN}" \
         -H "Content-Type: application/json" \
         -d '{"q": "url:\"https://example.com/page1\""}'

Auch Dokumente mit anderem ``role`` oder ``virtual_host`` sowie gecrawlte Dokumente mit derselben URL werden gelöscht.
Die Anzahl der gelöschten Dokumente wird in ``count`` zurückgegeben (``status`` ist auch ohne Treffer ``0``).
``items[].id`` der Massenregistrierung ist keine ``doc_id`` und kann daher nicht für ``DELETE /api/admin/searchlist/doc/{id}`` verwendet werden.

Referenzinformationen
=====================

- :doc:`api-admin-overview` - Admin API Übersicht
- :doc:`api-admin-searchlist` - Dokumentsuche- und -verwaltungs-API
- :doc:`api-admin-crawlinginfo` - Crawling-Informationen-API
- :doc:`../../admin/searchlist-guide` - Suchlistenverwaltungsanleitung
