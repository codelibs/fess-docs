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
     - 15.11
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - OpenSearch-Sitzungsspeicher
     - 15.11
     - Umgebungsvariable ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - API für ähnliche Dokumente
     - 15.11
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
   * - Rank Fusion in der Suchmaschine
     - 15.9
     - ``rank.fusion.engine.enabled=true``
     - :ref:`rank-fusion-engine`
   * - Semantische Suche
     - 15.8
     - ``content_chunker.search.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - Content-Chunking
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - KI-Suchmodus (RAG)
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`, :doc:`../api/api-chat`

Ein Plugin, das die semantische Suche verwendet, etwa ``fess-webapp-multimodal``, verwendet eine experimentelle Funktion.

Protokoll beim Start
======================

Ist eine experimentelle Funktion aktiviert, schreibt |Fess| beim Start je Funktion eine Warnung in ``fess.log``::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

Kontakt
=========

- Forum: https://discuss.codelibs.org/c/FessEN/
- GitHub Issues: https://github.com/codelibs/fess/issues
