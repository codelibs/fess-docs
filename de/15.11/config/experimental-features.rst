.. _experimental-features:

===========================
Experimentelle Funktionen
===========================

Eine experimentelle Funktion kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden. Die Migration der Daten in den Indizes oder Feldern, die sie angelegt hat, wird nicht garantiert. Änderungen, Entfernungen und die Übernahme als reguläre Funktion werden in den Release Notes und in ``UPGRADING.md`` bekannt gegeben. Wenn Ihnen etwas auffällt, lassen Sie es uns bitte im Forum oder auf anderem Weg wissen.

Umgang mit diesen Funktionen
==============================

- Alle experimentellen Funktionen sind standardmäßig deaktiviert. Solange Sie sie nicht aktivieren, ändert sich nichts.
- Wird eine Funktion zu einer regulären Funktion, entfällt die Kennzeichnung als experimentell, und die Release Notes weisen darauf hin.
- Eine Entfernung wird in den Release Notes und in ``UPGRADING.md`` beschrieben. Eine vorherige Abkündigungsfrist gibt es möglicherweise nicht.

Experimentelle Funktionen dieser Version
==========================================

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - Funktion
     - Eingeführt in
     - Aktiviert durch
     - Dokumentation
   * - Anmeldung mit Passkey (WebAuthn)
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - OpenSearch-Sitzungsspeicher
     - 15.10
     - Umgebungsvariable ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - API für ähnliche Dokumente
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - KI-Zusammenfassung
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary`, :doc:`../api/api-summary`
   * - Bot-Challenge
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - Benutzer-Tags
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide`, :doc:`../api/api-tag`
   * - Semantische Suche
     - 15.8
     - ``rank.fusion.mode`` ungleich ``keyword``
     - :doc:`search-semantic`
   * - Modus ``fusion`` von Rank Fusion
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - Content-Chunking
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - KI-Suchmodus (RAG)
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`, :doc:`../api/api-chat`

Ein Plugin, das die semantische Suche verwendet, etwa ``fess-webapp-multimodal``, verwendet eine experimentelle Funktion.

Auch einige Datenspeicher-Konnektoren sind experimentell: siehe die Spalte „Experimental“ der Tabelle in :doc:`datastore/ds-support-matrix`. Ebenfalls experimentell sind ``auth_type=oauth_client_credentials`` beim :doc:`datastore/ds-salesforce` und die Berechtigungssynchronisation beim :doc:`datastore/ds-atlassian`. Sie geben beim Start keine Warnung aus.

Rank Fusion in der Suchmaschine, bis 15.10 experimentell (``rank.fusion.engine.enabled``), ist nicht mehr experimentell: Es ist ``rank.fusion.mode=hybrid`` (siehe :ref:`rank-fusion-mode`).

Protokoll beim Start
======================

Ist eine experimentelle Funktion aktiviert, schreibt |Fess| beim Start je Funktion eine Warnung in ``fess.log``::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

Kontakt
=========

- Forum: https://discuss.codelibs.org/c/FessEN/
- GitHub Issues: https://github.com/codelibs/fess/issues
