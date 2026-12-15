==========================
Suggest API
==========================

Übersicht
=========

Die Suggest API dient zur Verwaltung der Vorschlagswörter, die von der Vorschlagsfunktion in |Fess| verwendet werden.
Sie können statistische Informationen zur Anzahl der Vorschlagswörter abrufen und Vorschlagswörter löschen.

Vorschlagswörter werden entweder aus gecrawlten Dokumenten generiert (Dokument-Herkunft) oder aus den Suchanfragen der Benutzer (Suchanfrage-Herkunft). Über diese API können Sie Vorschlagswörter nach Herkunftstyp oder alle zusammen löschen.

Authentifizierung
=================

Für den Zugriff auf diese API ist eine Authentifizierung mittels Zugriffstoken erforderlich. Geben Sie das Zugriffstoken im Anfrage-Header an.

::

    Authorization: Bearer <Zugriffstoken>

Das Zugriffstoken muss die Berechtigung für die Admin API (standardmäßig ``Radmin-api``) besitzen.
Informationen zur Beschaffung von Zugriffstokens und zu den Berechtigungen finden Sie unter :doc:`api-admin-overview`.

Basis-URL
=========

::

    /api/admin/suggest

Endpunktliste
=============

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Methode
     - Pfad
     - Beschreibung
   * - GET
     - /
     - Statistische Informationen zu Vorschlagswörtern abrufen
   * - DELETE
     - /all
     - Alle Vorschlagswörter löschen
   * - DELETE
     - /document
     - Aus Dokumenten abgeleitete Vorschlagswörter löschen
   * - DELETE
     - /query
     - Aus Suchanfragen abgeleitete Vorschlagswörter löschen

Statistische Informationen zu Vorschlagswörtern abrufen
=======================================================

Ruft statistische Informationen zur Anzahl der Vorschlagswörter ab.

Anfrage
-------

::

    GET /api/admin/suggest

Antwort
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "setting": {
          "total_words_num": 1500,
          "document_words_num": 1200,
          "query_words_num": 450
        }
      }
    }

Antwortfelder
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``setting.total_words_num``
     - Gesamtzahl der Vorschlagswörter (Anzahl der im Vorschlagsindex registrierten Vorschlagswörter)
   * - ``setting.document_words_num``
     - Anzahl der aus Dokumenten abgeleiteten Vorschlagswörter (Vorschlagswörter mit einer Dokumenthäufigkeit von 1 oder mehr)
   * - ``setting.query_words_num``
     - Anzahl der aus Suchanfragen abgeleiteten Vorschlagswörter (Vorschlagswörter mit einer Anfragehäufigkeit von 1 oder mehr)

.. note::

   ``document_words_num`` und ``query_words_num`` schließen sich nicht gegenseitig aus. Wenn ein Vorschlagswort sowohl aus Dokumenten als auch aus Suchanfragen stammt, wird es in beiden Zählungen berücksichtigt. Daher kann die Summe von ``document_words_num`` und ``query_words_num`` von ``total_words_num`` abweichen.

Alle Vorschlagswörter löschen
=============================

Löscht alle Vorschlagswörter. Es werden alle Vorschlagswörter im Vorschlagsindex gelöscht, unabhängig davon, ob sie aus Dokumenten oder Suchanfragen stammen.

Anfrage
-------

::

    DELETE /api/admin/suggest/all

Antwort
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Aus Dokumenten abgeleitete Vorschlagswörter löschen
===================================================

Löscht die aus Dokumenten generierten Vorschlagswörter (Vorschlagswörter mit Dokument-Herkunft).

Anfrage
-------

::

    DELETE /api/admin/suggest/document

Antwort
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Aus Suchanfragen abgeleitete Vorschlagswörter löschen
=====================================================

Löscht die aus Suchanfragen generierten Vorschlagswörter (Vorschlagswörter mit Suchanfrage-Herkunft).

Anfrage
-------

::

    DELETE /api/admin/suggest/query

Antwort
-------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Fehlerantwort
=============

Wenn die Löschoperation fehlschlägt, wird der HTTP-Status ``400`` zurückgegeben, ``status`` im Antwortkörper wird auf ``1`` (BAD_REQUEST) gesetzt und ``message`` enthält eine Fehlermeldung.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "Failed to delete a document."
      }
    }

Wenn das Zugriffstoken fehlt, ungültig ist oder keine ausreichenden Berechtigungen vorliegen, wird ``status`` im Antwortkörper auf ``3`` (UNAUTHORIZED) gesetzt. Eine Liste der ``status``-Werte und HTTP-Statuscodes finden Sie unter :doc:`api-admin-overview`.

Verwendungsbeispiele
====================

Statistische Informationen abrufen
------------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/suggest" \
         -H "Authorization: Bearer YOUR_TOKEN"

Alle Vorschlagswörter löschen
-----------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/suggest/all" \
         -H "Authorization: Bearer YOUR_TOKEN"

Aus Dokumenten abgeleitete Vorschlagswörter löschen
---------------------------------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/suggest/document" \
         -H "Authorization: Bearer YOUR_TOKEN"

Aus Suchanfragen abgeleitete Vorschlagswörter löschen
-----------------------------------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/suggest/query" \
         -H "Authorization: Bearer YOUR_TOKEN"

Referenzinformationen
=====================

- :doc:`api-admin-overview` - Admin API Übersicht
- :doc:`api-admin-badword` - BadWord API
- :doc:`api-admin-elevateword` - ElevateWord API
- :doc:`../../admin/suggest-guide` - Vorschlagswort-Verwaltungsanleitung
