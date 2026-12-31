============================================================
Hybride Suche und Rank Fusion (Semantisch + Schlüsselwort)
============================================================

Übersicht
=========

**Hybride Suche** in |Fess| kombiniert die klassische Schlüsselwortsuche (BM25) mit **semantischer (Vektor-)Suche** und führt beide Ergebnismengen mit **Rank Fusion** zu präziseren, relevanteren Rankings zusammen. Rank Fusion integriert die Ergebnisse mehrerer Sucher zu einem einzigen optimierten Ranking.

Seit |Fess| 15.8 wird die semantische Suche (Content-Chunking + Vektorsuche) als Kernfunktion
bereitgestellt. Ist in 15.11 ``rank.fusion.mode`` nicht ``keyword`` (Standard), wird der
semantische Sucher automatisch bei Rank Fusion registriert (siehe :ref:`rank-fusion-mode`).
Siehe :doc:`search-semantic` zur Konfiguration.

Die Rank Fusion-Funktion von |Fess| integriert mehrere Suchergebnisse,
um genauere Suchergebnisse zu liefern.

Was ist Rank Fusion
====================

Rank Fusion ist eine Technik, die Ergebnisse aus mehreren Suchalgorithmen
oder Bewertungsmethoden (zum Beispiel Schlüsselwort-/BM25- und semantische/Vektor-Suche) kombiniert, um ein einzelnes optimiertes Ranking zu generieren.

Hauptvorteile:

- Kombiniert die Stärken verschiedener Algorithmen
- Verbessert die Suchgenauigkeit
- Liefert vielfältige Suchergebnisse

Unterstützte Algorithmen
=========================

|Fess| unterstützt den RRF (Reciprocal Rank Fusion)-Algorithmus für Rank Fusion.

RRF (Reciprocal Rank Fusion)
----------------------------

RRF berechnet einen Score durch Summierung des Kehrwerts der Rangposition
jedes Dokuments in jedem Suchergebnis. Wenn ein Dokument von mehreren Suchern
abgerufen wird, werden seine Scores addiert.

Formel::

    score(d) = Σ 1 / (k + rank(d))

- ``k``: Konstanter Parameter, der den Einfluss des Rangs steuert (Standard: 20)
- ``rank(d)``: Rang des Dokuments d in jedem Suchergebnis (0-basiert)
- ``Σ``: Summe über alle Sucher, in denen Dokument d vorkommt

.. note::

   Führt |Fess| die Fusion durch (``rank.fusion.mode=legacy`` oder eine Suche, die die Suchmaschine nicht fusionieren kann), ist der Algorithmus fest auf RRF eingestellt und es
   wird keine Gewichtung einzelner Sucher unterstützt — der Beitrag jedes Suchers geht mit
   demselben Gewicht in die Summe ein, und die einzige Stellschraube für die Ranking-Tendenz ist
   ``rank.fusion.rank_constant``. Führt die Suchmaschine die Fusion durch, stehen andere
   Kombinationsverfahren und Gewichte pro Sucher zur Verfügung (siehe :ref:`rank-fusion-engine`).

.. _rank-fusion-mode:

Suchmodus (rank.fusion.mode)
============================

``rank.fusion.mode`` in ``fess_config.properties`` legt fest, wie eine Dokumentsuche die Stichwortsuche
mit der Vektorsuche kombiniert. Eine Änderung erfordert einen Neustart von |Fess|. Unter Docker fügen Sie
``-Dfess.config.rank.fusion.mode=hybrid`` zu ``FESS_JAVA_OPTS`` hinzu.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Wert
     - Verhalten
   * - ``keyword``
     - Standard. Der semantische Sucher nimmt nicht teil; mit den in |Fess| enthaltenen Suchern ist dies also eine reine Stichwortsuche. Ein von einem Plugin hinzugefügter Sucher wird weiterhin von |Fess| fusioniert.
   * - ``hybrid``
     - Für die Hybridsuche empfohlen. Die Suchmaschine fusioniert die Sucher zu einer Anfrage (siehe :ref:`rank-fusion-engine`). Eine Suche, die sie nicht fusionieren kann, fusioniert |Fess|.
   * - ``legacy``
     - Veraltet. |Fess| führt jeden Sucher aus und fusioniert ihre Ergebnisse selbst.
   * - ``fusion``
     - Experimentell. Wie ``hybrid``, aber die Suchmaschine fusioniert mit dem ``fusion``-Block von OpenSearch 3.10 oder höher anstelle einer Such-Pipeline (siehe :ref:`rank-fusion-mode-fusion`).

Ein leerer Wert bedeutet ``keyword``. Ein unbekannter Wert wird ebenfalls als ``keyword`` behandelt, und
|Fess| schreibt beim Start einen ERROR-Log.

``content_chunker.search.enabled`` und ``rank.fusion.engine.enabled`` aus 15.10 und früher wurden entfernt
und werden ignoriert. Beim Upgrade siehe :ref:`upgrade-1511-rank-fusion-mode`. Die Angabe von ``legacy`` in
``rank.fusion.searchers`` hat nichts mit ``rank.fusion.mode=legacy`` zu tun: Sie wählt einen Sucher nur für
die Stichwortsuche, den ``rank.fusion.mode=keyword`` ersetzt.

Einstellungen
=============

fess_config.properties
----------------------

Grundkonfiguration::

    # Fenstergröße (Anzahl der zu fusionierenden Ergebnisse)
    # Hinweis: Muss >= paging.search.page.max.size × 2 sein.
    # Wenn der Wert unter diesem Minimum liegt, wird das Minimum automatisch verwendet.
    rank.fusion.window_size=200

    # Rang-Konstante (k-Parameter für RRF)
    rank.fusion.rank_constant=20

    # Anzahl der Threads für parallele Verarbeitung
    # (bei 0 oder kleiner wird die Anzahl verfügbarer CPU-Kerne × 3 ÷ 2 + 1 verwendet)
    rank.fusion.threads=-1

    # Name des Score-Felds (Feld, in dem der fusionierte Score gespeichert wird)
    rank.fusion.score_field=rf_score

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Eigenschaft
     - Standard
     - Beschreibung
   * - ``rank.fusion.window_size``
     - ``200``
     - Maximale Anzahl der Ergebnisse, die von jedem Sucher für die Fusion abgerufen werden. Muss >= ``paging.search.page.max.size × 2`` (standardmäßig ``200``) sein; bei einem kleineren Wert wird dieser automatisch auf dieses Minimum angehoben (beim Start wird dazu eine WARN-Meldung protokolliert).
   * - ``rank.fusion.rank_constant``
     - ``20``
     - Die Konstante ``k`` in der RRF-Formel. Ein größerer Wert verringert den Score-Unterschied zwischen höher und niedriger platzierten Ergebnissen.
   * - ``rank.fusion.threads``
     - ``-1``
     - Anzahl der Threads des festen Thread-Pools, der mehrere Sucher parallel ausführt. Bei Angabe von ``0`` oder kleiner wird automatisch ``Anzahl verfügbarer CPU-Kerne × 3 ÷ 2 + 1`` verwendet (die Berechnung erfolgt in Ganzzahlarithmetik, Nachkommastellen werden also abgeschnitten; Beispiel: 4 Kerne → 7, 5 Kerne → 8).
   * - ``rank.fusion.score_field``
     - ``rf_score``
     - Name des Ergebnisdokument-Felds, in dem der fusionierte Score gespeichert wird.

.. note::

   **Wann Änderungen wirksam werden**

   Alle vier oben genannten Einstellungen erfordern einen Neustart von |Fess|, damit eine
   Änderung wirksam wird. Aus ``fess_config.properties`` gelesene Werte werden innerhalb der JVM
   zwischengespeichert; ein Bearbeiten der Datei im laufenden Betrieb bleibt daher wirkungslos.

   Ergänzend: ``rank.fusion.window_size`` wird nur einmal beim Start gelesen,
   ``rank.fusion.threads`` beim Anlegen des Thread-Pools. Der Thread-Pool wird angelegt, sobald
   ein anderer Sucher als ``default`` (etwa der semantische Sucher) registriert wird; ist die
   semantische Suche deaktiviert, wird der Thread-Pool gar nicht erst angelegt.

JVM-Systemeigenschaften
-----------------------

Die zu verwendenden Sucher werden als JVM-Systemeigenschaft angegeben. Fügen Sie Folgendes
zu ``fess.in.sh`` hinzu::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Drank.fusion.searchers=default,semantic_chunk"

Bei ``fess.in.bat`` lautet der Eintrag wie folgt::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Drank.fusion.searchers=default,semantic_chunk

Diese Eigenschaft verhält sich wie folgt:

- Sie wird als JVM-Option gesetzt, nicht in ``fess_config.properties``. Geben Sie als Schlüssel
  genau ``rank.fusion.searchers`` an. Die bei anderen Einstellungen gebräuchlichen Formen mit
  vorangestelltem ``-Dfess.config.`` oder ``-Dfess.system.`` (etwa
  ``-Dfess.config.rank.fusion.searchers``) werden nicht erkannt.
- Anstelle einer JVM-Option können Sie den Wert auch in der Verwaltungsoberfläche unter
  „System > Allgemein“ im Feld „Systemeigenschaft“ als einzelne Zeile eintragen, etwa
  ``rank.fusion.searchers=default,semantic_chunk``. Beachten Sie jedoch, dass ein Wert in diesem
  Feld nur angewendet wird, wenn noch keine gleichnamige Systemeigenschaft gesetzt ist. Eine
  Angabe per ``-D`` hat also Vorrang, und um einen bereits angewendeten Wert zu ändern, ist ein
  Neustart von |Fess| erforderlich.
- ``default`` ist der Sucher, der die Standard-Schlüsselwortsuche ausführt, und ist stets verfügbar.
- Der Name eines Suchers leitet sich vom Namen seiner Implementierungsklasse ab: Das abschließende
  ``Searcher`` wird entfernt und der Rest in Snake Case in Kleinbuchstaben umgewandelt
  (``SemanticChunkSearcher`` → ``semantic_chunk``). Der im Kern integrierte semantische Sucher
  (:doc:`search-semantic`) wird unter dem Namen ``semantic_chunk`` registriert.
- Wird diese Eigenschaft nicht angegeben, werden alle registrierten Sucher verwendet. Stimmt keiner der angegebenen Namen mit einem registrierten Sucher überein, wird nur der ``default``-Sucher verwendet. Wenn Sie den im Kern integrierten semantischen Sucher (:doc:`search-semantic`) verwenden, müssen Sie diese Eigenschaft normalerweise überhaupt nicht setzen.
- Die Ergebnisfusion durch Rank Fusion wird nur ausgeführt, wenn zwei oder mehr Sucher verfügbar sind. Bei nur einem verfügbaren Sucher wird keine Fusion durchgeführt und normale Suchergebnisse werden zurückgegeben. Mit ``rank.fusion.mode=keyword`` (Standard) läuft nur der ``default``-Sucher.

.. warning::

   Wenn Sie zuvor das Plugin ``fess-webapp-semantic-search`` aus |Fess| 15.7 oder früher genutzt
   haben, wurde Ihnen möglicherweise empfohlen, diese Eigenschaft auf
   ``-Drank.fusion.searchers=default,semantic`` zu setzen. Dieses Plugin registrierte seinen
   Sucher unter dem Namen ``semantic``, was ein **anderer Sucher** ist als der in 15.8 eingeführte
   Name des im Kern integrierten Suchers, ``semantic_chunk``. Wenn Sie diese Einstellung aus der
   15.7-Ära unverändert nach 15.11 übernehmen, enthält die Allowlist niemals ``semantic_chunk``,
   sodass die im Kern integrierte semantische Suche (Content-Chunking + Vektorsuche) **überhaupt
   nicht funktioniert** — |Fess| liefert stillschweigend weiterhin gewöhnliche
   Schlüsselwortsuchergebnisse (beim Start wird zwar eine Warnung protokolliert, aber der
   Ausschluss pro Anfrage selbst wird nur auf DEBUG-Ebene protokolliert). Wenn Ihre Konfiguration
   ``default,semantic`` angibt, entfernen Sie diese Einstellung entweder oder fügen Sie
   ``semantic_chunk`` hinzu. Siehe „Migration von 15.7 oder früheren Versionen“ in
   :doc:`search-semantic` für Details.

.. _rank-fusion-engine:

Rank Fusion in der Suchmaschine
===============================

Mit ``rank.fusion.mode=hybrid`` (empfohlen) führt OpenSearch statt |Fess| die Fusion durch. Die
Abfragen der Sucher werden zu einer einzigen Suchanfrage (einer ``hybrid``-Abfrage)
zusammengefasst, und eine OpenSearch-Such-Pipeline normalisiert und kombiniert die Scores. Da die
Fusion in einer einzigen Anfrage erfolgt, beziehen sich auch die Gesamttrefferzahl und die
Facettenzahlen auf die fusionierte Ergebnismenge.

Dafür ist das OpenSearch-Plugin neural-search erforderlich. Es ist in der Standarddistribution
von OpenSearch und im Image ``ghcr.io/codelibs/fess-opensearch`` enthalten, nicht jedoch in der
Minimaldistribution.

Die Einstellungen gehören in ``fess_config.properties`` (eine Änderung erfordert einen Neustart
von |Fess|)::

    rank.fusion.mode=hybrid
    rank.fusion.combination.technique=rrf
    rank.fusion.normalization.technique=min_max
    rank.fusion.combination.weights=
    rank.fusion.pagination_depth=1000

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Eigenschaft
     - Standard
     - Beschreibung
   * - ``rank.fusion.mode``
     - ``keyword``
     - Bei ``hybrid`` (oder ``fusion``) führt die Suchmaschine die Fusion durch (siehe :ref:`rank-fusion-mode`).
   * - ``rank.fusion.combination.technique``
     - ``rrf``
     - Wie die Scores kombiniert werden: ``rrf``, ``arithmetic_mean``, ``geometric_mean`` oder ``harmonic_mean``. Bei ``rrf`` wird ``rank.fusion.rank_constant`` als Konstante ``k`` verwendet, sodass sich dieselbe Formel ergibt wie bei der Fusion durch |Fess|.
   * - ``rank.fusion.normalization.technique``
     - ``min_max``
     - Wie die Scores vor dem Kombinieren normalisiert werden: ``min_max``, ``l2`` oder ``z_score``. Wird von ``rrf`` nicht verwendet.
   * - ``rank.fusion.combination.weights``
     - (leer)
     - Gewicht pro Sucher als kommagetrennte ``name:weight``-Paare (zum Beispiel ``default:0.7,semantic_chunk:0.3``). Jedes Gewicht muss zwischen ``0.0`` und ``1.0`` liegen, die Gewichte müssen in der Summe ``1.0`` ergeben, und jeder an der Fusion beteiligte Sucher muss genannt werden. Bei leerem Wert werden die Sucher gleich gewichtet. Ein Wert, der diese Regeln nicht erfüllt, wird mit einer ERROR-Meldung protokolliert, und diese Suche wird von |Fess| fusioniert.
   * - ``rank.fusion.pagination_depth``
     - ``1000``
     - Wie viele Ergebnisse jeder Sucher pro Shard zur Fusion beiträgt. Der Wert begrenzt, wie tief ein Client blättern kann, sowie die Menge der fusionierten Dokumente: Eine in der Suchmaschine fusionierte Suche kann höchstens so viele Ergebnisse durchblättern. Der an die Suchmaschine gesendete Wert überschreitet nie ``indexer.max.result.window.size``. Im Modus ``fusion`` ist er außerdem auf 1023 begrenzt.

.. note::

   Die Normalisierung ``z_score`` lässt sich nur mit ``arithmetic_mean`` kombinieren. Dies ist eine
   Einschränkung des Plugins neural-search. Wird sie mit ``geometric_mean`` oder ``harmonic_mean``
   kombiniert, lehnt |Fess| diese Kombination ab, protokolliert eine ERROR-Meldung, die beide
   Einstellungen nennt, und fusioniert diese Suche selbst.

In den folgenden Fällen führt die Suchmaschine die Fusion nicht durch, und stattdessen fusioniert
|Fess| die Ergebnisse.

- Eine Suche mit Parametern der erweiterten Suche (``as.*``)
- Eine Suche mit Angabe einer Sortierreihenfolge, eine Geolokalisierungssuche oder eine Suche nach
  ähnlichen Dokumenten. Diese überspringen die semantische Suche vollständig, sodass nur
  Ergebnisse der Schlüsselwortsuche zurückgegeben werden (siehe :doc:`search-semantic`).
- Ein Wert von ``rank.fusion.combination.weights``, der die obigen Regeln nicht erfüllt
- Die Normalisierung ``z_score`` in Kombination mit ``geometric_mean`` oder ``harmonic_mean`` (eine
  ERROR-Meldung nennt beide Einstellungen)
- Die Suchmaschine kann fusionierte Anfragen überhaupt nicht ausführen: Sie kennt die
  ``hybrid``-Abfrage oder den Prozessor der Such-Pipeline nicht, zum Beispiel weil das Plugin
  neural-search fehlt oder zu alt ist. Für jede solche Suche wird eine WARN-Meldung protokolliert.
  Die nächste Suche wird wieder an die Suchmaschine gerichtet, sodass die Fusion in der Suchmaschine
  ohne Neustart von |Fess| wieder aufgenommen wird, sobald das Plugin installiert oder aktualisiert ist.

Jeder andere Fehler einer fusionierten Anfrage (eine ungültige Abfrage, ein geschlossener Index, ein
Shard-Fehler usw.) wird nur für diese Suche gemeldet, genau wie ohne Fusion in der Suchmaschine, und
die nächste Suche wird wieder von der Suchmaschine fusioniert.

Beachten Sie Folgendes, wenn die Suchmaschine die Fusion durchführt.

- ``rank.fusion.timeout`` gilt für die Zeit, die die anderen Sucher als der Hauptsucher zum
  Aufbau ihrer Abfragen benötigen. Der semantische Sucher berechnet beim Aufbau seiner Abfrage das
  Embedding der Abfrage; ein langsamer oder nicht antwortender Embedding-Anbieter hält die Suche
  daher höchstens bis ``rank.fusion.timeout`` auf. Ein Sucher, der seine Abfrage bis dahin nicht
  aufgebaut hat oder bei deren Aufbau fehlgeschlagen ist, wird bei dieser Suche ausgelassen, und
  die Ergebnisse werden als unvollständig gekennzeichnet (bei Ablauf der Zeit zusätzlich als
  Zeitüberschreitung).
- ``rank.fusion.window_size`` wird nur verwendet, wenn |Fess| die Fusion durchführt. Führt die
  Suchmaschine die Fusion durch, wird der Thread-Pool von ``rank.fusion.threads`` für den Aufbau
  der Abfragen der anderen Sucher als des Hauptsuchers verwendet.
- Eine fusionierte Suche kann höchstens ``rank.fusion.pagination_depth`` Ergebnisse (im Modus
  ``fusion`` höchstens 1023) durchblättern,
  weil die Suchmaschine nur die ersten ``rank.fusion.pagination_depth`` Ergebnisse jedes Suchers pro
  Shard fusioniert. Seitenanzahl, Link zur nächsten Seite und Seitennummern enden dort, und eine
  Seite, deren Startposition (``start``) an oder jenseits dieser Grenze liegt, wird
  mit demselben Fehler abgelehnt wie bei jeder anderen Suche eine Seite jenseits von
  ``index.max_result_window`` (in der Such-API v2 HTTP 400 mit ``invalid_request``). Eine Seite,
  die nach dem letzten fusionierten Ergebnis, aber innerhalb dieser Grenze beginnt (zum Beispiel
  über einen veralteten Link), wird leer zurückgegeben. Suchen, die nicht in der Suchmaschine
  fusioniert werden, lassen sich wie bisher bis ``index.max_result_window`` durchblättern.
- Im Modus ``hybrid`` ist die Gesamttrefferzahl exakt, solange sie unter ``rank.fusion.pagination_depth`` liegt. Ab
  diesem Wert kann die Suchmaschine weniger Treffer zählen, als tatsächlich übereinstimmen; die
  Zahl wird daher als Untergrenze gemeldet (in der Such-API ist ``record_count_relation`` dann
  ``GREATER_THAN_OR_EQUAL_TO``).
- Ein höherer Wert für ``rank.fusion.pagination_depth`` erlaubt tieferes Blättern, aber jede
  fusionierte Suche sammelt so viele Ergebnisse pro Sucher und Shard; das verlangsamt jede Suche,
  nicht nur tiefe Seiten.
  Im Modus ``fusion`` bleibt die Grenze bei 1023, ein höherer Wert hat daher keine Wirkung.
- Das ``k`` der knn-Abfrage des semantischen Suchers (die Anzahl der Nachbarn pro Shard) ist
  ``content_chunker.search.knn.k``. Eine
  Vektorsuche liefert Nachbarn auch dann, wenn ihre Ähnlichkeit gering ist; ohne
  ``content_chunker.search.min_score`` enthält die Gesamttrefferzahl daher diese Vektortreffer,
  und bei einem kleinen Index kann sie die meisten für den Benutzer sichtbaren Dokumente umfassen.
  Setzen Sie ``content_chunker.search.min_score``, um sie einzugrenzen (siehe
  :doc:`search-semantic`).
- Das Feld ``searcher`` wird den Ergebnissen wie gewohnt hinzugefügt, ``rf_score`` jedoch nicht.

.. _rank-fusion-mode-fusion:

Modus fusion (experimentell)
----------------------------

.. note::

   Dieser Modus ist experimentell. Er kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden (siehe :doc:`experimental-features`). Wenn Ihnen etwas auffällt, lassen Sie es uns bitte im Forum oder auf anderem Weg wissen.

Mit ``rank.fusion.mode=fusion`` werden die Abfragen der Sucher wie bei ``hybrid`` zusammengefasst, die
Anfrage trägt jedoch anstelle einer Such-Pipeline den ``fusion``-Block der ``hybrid``-Abfrage, sodass sich
die Rangfolge von ``hybrid`` unterscheidet. Erforderlich ist OpenSearch 3.10 oder höher mit aktivierter
Hybrid-Fusion. Die obigen Einstellungen für Kombination, Normalisierung und Gewichte gelten ebenso wie die
Fälle, in denen |Fess| die Ergebnisse selbst fusioniert. Die Unterschiede zu ``hybrid`` sind:

- Die ``window_size`` des Blocks ist ``rank.fusion.pagination_depth``, begrenzt auf 1023 (und nicht über
  ``indexer.max.result.window.size``). Eine Suche lässt sich daher durch höchstens 1023 Ergebnisse
  blättern.
- Die Suche zählt jeden Treffer, sodass die Gesamttrefferzahl nicht schon deshalb als Untergrenze
  gemeldet wird, weil sie diese Tiefe erreicht.
- Solange Suchergebnisse zusammengefasst werden (``result.collapsed``), werden Suchen wie bei ``hybrid``
  gesendet, weil ein ``fusion``-Block sein Fenster ordnet, bevor die Ergebnisse zusammengefasst werden.
- Lehnt der Cluster die Anfrage ab (etwa weil OpenSearch älter als 3.10 ist, nicht jeder Knoten neu genug
  ist oder die Fusion abgeschaltet ist), schreibt |Fess| einen WARN-Log und fusioniert diese Suche selbst.
  Die nächste Suche fragt wieder die Suchmaschine.
  Die Suchmaschine fügt der Anfrage für jedes gerankte Ergebnis eine Klausel hinzu. Überschreitet eine
  Anfrage dadurch das Klausellimit der Suchmaschine, fusioniert |Fess| auch diese Suche selbst und schreibt
  einen WARN-Log. Ein kleinerer Wert für ``rank.fusion.pagination_depth`` lässt Platz für die Klauseln der Anfrage.

Integration mit Hybridsuche
============================

Rank Fusion ist besonders effektiv bei der Hybridsuche, die Schlüsselwortsuche
und semantische Suche kombiniert. Um die semantische Suche zu nutzen, konfigurieren Sie die
Content-Chunking-Funktion und setzen Sie anschließend ``rank.fusion.mode=hybrid``.

.. warning::

   Die Einstellungen unter ``content_chunker.*`` — etwa ``content_chunker.enabled`` — sind
   **Systemeigenschaften** und gehören nicht in ``fess_config.properties``. Tragen Sie sie in
   ``conf/system.properties`` ein oder geben Sie sie als JVM-Option an, zum Beispiel
   ``-Dfess.system.content_chunker.enabled=true``. Einträge in ``fess_config.properties`` bleiben
   wirkungslos. ``rank.fusion.mode`` ist dagegen eine Einstellung in ``fess_config.properties``, die beim
   Start gelesen wird; starten Sie |Fess| nach einer Änderung neu.

Siehe :doc:`search-semantic` für Details.

Fusionsergebnisse überprüfen
============================

Ob Rank Fusion tatsächlich arbeitet, erkennen Sie an den beiden folgenden Feldern, die den
Suchergebnissen hinzugefügt werden.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Feld
     - Inhalt
   * - ``searcher``
     - Array mit den Namen der Sucher, die dieses Dokument abgerufen haben (Beispiel: ``["default", "semantic_chunk"]``). Sind beide enthalten, wurde das Dokument sowohl von der Schlüsselwortsuche als auch von der semantischen Suche gefunden.
   * - ``rf_score``
     - Der mit RRF berechnete fusionierte Score. Der Feldname lässt sich über ``rank.fusion.score_field`` ändern.

Beide Werte werden zur Suchzeit dynamisch hinzugefügt und nicht im Index gespeichert.
Da sie standardmäßig nicht in der Antwort von ``/api/v2/search`` enthalten sind, nehmen Sie zum
Überprüfen die folgende Einstellung in ``fess_config.properties`` vor und starten Sie |Fess|
neu::

    query.additional.api.response.fields=rf_score,searcher

.. note::

   ``query.additional.api.response.fields`` fügt der Allowlist der Felder Einträge hinzu, die in
   der Antwort der v2-Such-API enthalten sein dürfen. Nehmen Sie dort keine Felder der
   Zugriffskontrolle wie ``role`` oder ``virtual_host`` auf, da sonst Informationen zur
   Zugriffskontrolle in der Antwort der Such-API offengelegt werden.

Auswirkungen auf die Trefferzahl
================================

Führt |Fess| Rank Fusion durch, entspricht die zurückgegebene Gesamttrefferzahl nicht unverändert
der Trefferzahl des Hauptsuchers (des an erster Stelle registrierten ``default``-Suchers),
sondern wird wie folgt korrigiert::

    Gesamttrefferzahl = Gesamttrefferzahl des Hauptsuchers + Korrekturwert

Der Korrekturwert ist die Anzahl derjenigen Dokumente unter den obersten ``window_size ÷ 2``
Ergebnissen nach der Fusion, die nicht in den obersten ``window_size`` Ergebnissen des
Hauptsuchers enthalten waren. Die Trefferzahl erhöht sich also um die Dokumente, die nicht in
den obersten ``window_size`` Ergebnissen des Hauptsuchers stehen und durch die semantische
Suche in die obersten fusionierten Ergebnisse gelangt sind.
Daher kann sich die Trefferzahl bei derselben Anfrage unterscheiden, je nachdem, ob die
Hybridsuche aktiviert ist oder nicht.

Wird die Gesamttrefferzahl des Hauptsuchers als Näherungswert (Untergrenze) zurückgegeben,
findet diese Korrektur nicht statt.
Die Facettenzahlen (Labels usw.) werden ebenfalls unverändert aus den Ergebnissen des
Hauptsuchers übernommen.

Führt die Suchmaschine die Fusion durch (siehe :ref:`rank-fusion-engine`), umfassen die
Gesamttrefferzahl und die Facettenzahlen die Vereinigungsmenge der Treffer von Schlüsselwortsuche
und semantischer Suche. Jeder Sucher liefert höchstens ``rank.fusion.pagination_depth``
Ergebnisse pro Shard, und der semantische Sucher ist zusätzlich auf
``content_chunker.search.knn.k`` begrenzt. Daher meldet dieselbe Anfrage je nach
``rank.fusion.mode`` unterschiedliche Trefferzahlen und Facettenzahlen, und bei einem
kleinen Index fallen sie tendenziell größer aus, wenn die Suchmaschine die Fusion durchführt, weil
die semantische Suche ihre Treffer beisteuert.

.. _rank-fusion-collapse:

Zusammenfassen von Ergebnissen und Rank Fusion
==============================================

„Doppelte Ergebnisse ausblenden“ (``result.collapsed``, ``minhash`` oder ``host``; siehe :doc:`../admin/general-guide`) wird nur auf die Anfrage des Hauptsuchers angewendet. Der semantische Sucher fasst seine Ergebnisse nicht zusammen. Bei Hybridsuche hat das die folgenden Auswirkungen.

Führt |Fess| die Fusion durch (``rank.fusion.mode=legacy`` oder eine Suche, die die Suchmaschine nicht fusionieren kann):

- Ein Dokument, das nur die semantische Suche gefunden hat, wird den fusionierten Ergebnissen auch dann hinzugefügt, wenn sein Host oder seine Gruppe ähnlicher Dokumente bereits unter den Treffern ist. Eine Antwort kann daher mehrere Treffer desselben Hosts enthalten.
- ``record_count``, die Seitenzahl und die Trefferzahl des Suchprotokolls entsprechen der Zahl des Hauptsuchers plus der unter `Auswirkungen auf die Trefferzahl`_ beschriebenen Korrektur. Bei ``host`` ist es daher nicht die Zahl der Hosts.
- Ein Treffer, den nur die semantische Suche gefunden hat, trägt weder ``collapsed_docs_count`` noch ``collapsed_docs_group``.

Führt die Suchmaschine die Fusion durch (siehe :ref:`rank-fusion-engine`), wird das Zusammenfassen in der Suchmaschine angewendet, und die Treffer sowie ``record_count`` richten sich nach den Gruppen. Beachten Sie Folgendes.

- ``collapsed_docs_count`` eines Treffers zählt auch die Dokumente seiner Gruppe, die die semantische Suche gefunden hat. Die Auflistung von ``collapse_group`` ist eine Schlüsselwortsuche (der semantische Sucher läuft dabei nicht). Sie kann daher weniger Dokumente enthalten, als der Treffer angekündigt hat, und bei einem Treffer, den nur die semantische Suche gefunden hat, keines.
- Eine Seite, die nach der letzten Gruppe beginnt (zum Beispiel über einen veralteten Link), ist die Ausnahme zu der oben beschriebenen leeren Seite: Sie wird nicht leer beantwortet. |Fess| fusioniert diese Suche selbst, sodass die Seite nicht zusammengefasst wird.

Muss eine zusammengefasste Antwort einen Treffer pro Gruppe enthalten, lassen Sie die semantische Suche für diesen Zweck mit ``rank.fusion.mode=keyword`` ausgeschaltet (eine Suche mit angegebener Sortierreihenfolge ist ohnehin reine Schlüsselwortsuche), oder wählen Sie die Fusion in der Suchmaschine und bleiben Sie bei den Seiten der Antwort.

``minhash`` und in Chunks aufgeteilte Dokumente
-----------------------------------------------

Der Scheduler-Job **Content Chunk Vector Indexer** (siehe :doc:`search-semantic`) speichert den Text eines Dokuments in ``content`` als mehrere Chunks, und jeder Chunk erhält in ``content_minhash_bits`` eine eigene Signatur für ähnliche Inhalte. Ein Dokument, dessen Chunks sich unterscheiden, hat dort daher mehr als einen Wert, und ein Zusammenfassen nach ``minhash`` kann nicht nach einem Feld mit mehr als einem Wert gruppieren. Trifft eine Suche mit ``minhash`` auf ein solches Dokument, lehnt die Suchmaschine das Zusammenfassen ab, mit oder ohne Hybridsuche. |Fess| sendet dieselbe Suche dann erneut, ohne zusammenzufassen:

- Die Ergebnisse dieser Suche werden ganz ohne Zusammenfassen zurückgegeben, und kein Treffer trägt ``collapsed_docs_count`` oder ``collapsed_docs_group``.
- Jede solche Suche benötigt zwei Anfragen an die Suchmaschine. Eine Warnung (WARN) wird nur beim ersten Mal nach dem Start von |Fess| protokolliert.
- Führt die Suchmaschine die Fusion durch (siehe :ref:`rank-fusion-engine`): Das Zusammenfassen erfasst auch die Nachbarn, die die semantische Suche findet, sodass die meisten Suchen auf ein solches Dokument treffen und nicht zusammengefasst werden.

Eine Suche, die auf kein solches Dokument trifft, wird wie gewohnt zusammengefasst, und ``host`` ist nicht betroffen. Ein Dokument, das in nur einen Chunk aufgeteilt ist oder dessen Chunks denselben Text haben, ist kein solches Dokument. Wählen Sie ``host`` oder ``none``, wenn der Index in Chunks aufgeteilte Dokumente enthält, denn ``minhash`` fasst die Suchen, die auf diese Dokumente treffen, nicht zusammen.

Anwendungsbeispiele
===================

Grundlegende Hybridsuche
------------------------

1. BM25-Score mit Schlüsselwortsuche berechnen
2. Vektorähnlichkeit mit semantischer Suche berechnen
3. Beide Ergebnisse mit RRF fusionieren
4. Endgültiges Ranking generieren

Suchablauf::

    User Query
        ↓
    ┌──────────────────┬──────────────────┐
    │  Keyword Search  │ Semantic Search  │
    │    (BM25)        │  (Vector)        │
    └────────┬─────────┴────────┬─────────┘
             ↓                  ↓
         Rank List 1        Rank List 2
             └────────┬─────────┘
                      ↓
              Rank Fusion (RRF)
                      ↓
              Final Ranking

Leistungsüberlegungen
======================

Die folgenden Angaben zu Speicherverbrauch und Verarbeitungszeit gelten für die Fusion, die |Fess|
durchführt (``rank.fusion.mode=legacy`` oder eine Suche, die die Suchmaschine nicht fusionieren kann).
Führt die Suchmaschine die Fusion durch, sendet |Fess| eine einzige Suchanfrage, und
``rank.fusion.window_size`` wird nicht verwendet (siehe :ref:`rank-fusion-engine`).

Speicherverbrauch
-----------------

- Der Speicherverbrauch steigt, da mehrere Suchergebnisse vorgehalten werden.
- Verwenden Sie ``rank.fusion.window_size``, um die maximale Anzahl der zu fusionierenden Ergebnisse zu begrenzen. Der Hauptsucher (der führende ``default``-Sucher) ruft bis zu ``window_size`` Ergebnisse ab, während jeder der anderen Sucher ``window_size ÷ Anzahl der Sucher`` Ergebnisse abruft (die ``Anzahl der Sucher`` ist die Gesamtzahl einschließlich des Hauptsuchers, und die Division wird abgerundet).
- Gibt es beispielsweise zwei Sucher (``default`` und ``semantic_chunk``) und gilt ``window_size=200``, so ruft der Hauptsucher 200 und der semantische Sucher 100 Ergebnisse ab; es werden also maximal 300 Dokumente vorgehalten.

::

    # Fenstergröße für die Fusion
    rank.fusion.window_size=200

.. warning::

   ``rank.fusion.window_size`` kann ``paging.search.page.max.size × 2`` nicht unterschreiten.
   Steht ``paging.search.page.max.size`` auf dem Standardwert ``100``, liegt die Untergrenze bei
   ``200`` und damit genau beim Standardwert von ``rank.fusion.window_size``. Das bedeutet: **In
   der Standardkonfiguration lässt sich window_size gar nicht unter den Standardwert senken.**
   Ein kleinerer Wert führt beim Start lediglich zu einer WARN-Meldung und wird auf ``200``
   angehoben. Um den Wert tatsächlich zu verringern, müssen Sie zuerst
   ``paging.search.page.max.size`` senken; damit sinkt jedoch zugleich die maximale Anzahl an
   Ergebnissen, die im Suchbildschirm oder über die API pro Seite angefordert werden kann.

Verarbeitungszeit
-----------------

- Die Antwortzeit steigt, da mehrere Suchen ausgeführt werden.
- Verwenden Sie ``rank.fusion.threads``, um die Anzahl der Threads für die parallele Ausführung festzulegen.

::

    # Anzahl der Threads für parallele Ausführung
    # (bei 0 oder kleiner wird die Anzahl verfügbarer CPU-Kerne × 3 ÷ 2 + 1 verwendet)
    rank.fusion.threads=-1

.. note::

   Führt |Fess| die Fusion durch, wird auf andere Sucher als den Hauptsucher bis zu
   ``rank.fusion.timeout`` Millisekunden (Standard ``10000``) gewartet. Ein Sucher, der bis dahin
   nicht geantwortet hat, wird bei dieser Suche ausgelassen, und die Ergebnisse werden als
   unvollständig (Zeitüberschreitung) gekennzeichnet. Auf den Hauptsucher wird stets gewartet.
   Bei ``0`` oder kleiner wird ohne Begrenzung gewartet. Führt die Suchmaschine die Fusion durch,
   gilt diese Einstellung für die Zeit, die die anderen Sucher als der Hauptsucher zum Aufbau
   ihrer Abfragen benötigen (siehe :ref:`rank-fusion-engine`).

Verhalten bei Fehlern eines Suchers
===================================

Schlägt einer der Sucher mit einer Ausnahme fehl, wird sein Ergebnis als leer behandelt; es wird
eine WARN-Meldung protokolliert und die Fusion mit den Ergebnissen der übrigen Sucher
fortgesetzt. Die Suchanfrage selbst schlägt dadurch nicht fehl, die Ergebnisse werden jedoch als
unvollständig gekennzeichnet (``partial`` ist in der Antwort der Such-API ``true``).

Ausgenommen davon sind Syntaxfehler in der Anfrage (``InvalidQueryException``) und das
Überschreiten der Paging-Obergrenze (``ResultOffsetExceededException``) — diese werden
unverändert als Fehler zurückgegeben. Zudem wird bei tiefen Seiten, auf denen keine Fusion
durchgeführt wird (wo ``start`` größer oder gleich ``rank.fusion.window_size`` plus dem
``offset`` der Anfrage ist), eine im Hauptsucher aufgetretene Ausnahme unverändert als Fehler der
Suchanfrage zurückgegeben.

Kann der semantische Sucher den Embedding-Anbieter nicht erreichen oder schlägt die
Embedding-Verarbeitung fehl (führt |Fess| die Fusion durch, auch wenn die Anfrage der Vektorsuche
fehlschlägt), gibt er ein leeres Ergebnis zurück. Auch in diesem Fall tritt kein Fehler auf;
zurückgegeben werden dann nur die Ergebnisse der Schlüsselwortsuche, und die Ergebnisse werden
als unvollständig gekennzeichnet. Solange der Embedding-Anbieter als nicht verfügbar gilt,
protokolliert der semantische Sucher bei jeder Suche eine WARN-Meldung ohne
Stacktrace. Suchen, auf die die semantische Suche von vornherein nicht angewendet wird, etwa weil
die semantische Suche deaktiviert ist oder nichts einzubetten ist, werden nicht als unvollständig
gekennzeichnet.

Fehlersuche
===========

Suchergebnisse weichen von Erwartungen ab
-----------------------------------------

**Symptom**: Ergebnisse nach Rank Fusion weichen von den Erwartungen ab

**Prüfpunkte**:

1. Prüfen Sie das Feld ``searcher`` (siehe „Fusionsergebnisse überprüfen“). Enthält es bei allen
   Dokumenten nur ``["default"]``, liefert der semantische Sucher keine Ergebnisse. Prüfen Sie auch,
   dass ``rank.fusion.mode`` nicht ``keyword`` (Standard) ist.
2. Prüfen Sie, ob die semantische Suche übersprungen wird. Neben Anfragen, die Suchsyntax wie
   Phrasen enthalten, liefert der semantische Sucher auch bei sortierten Suchen,
   bei der Geolokalisierungssuche und bei der Suche nach ähnlichen Dokumenten keine Ergebnisse;
   zurückgegeben werden dann nur die Ergebnisse der Schlüsselwortsuche. Einzelheiten zu den
   Bedingungen für das Überspringen finden Sie unter :doc:`search-semantic`.
3. Ergebnisse jedes Suchtyps einzeln überprüfen
4. Den Wert von ``rank.fusion.rank_constant`` anpassen
5. Nur die obersten ``rank.fusion.window_size ÷ 2`` Ergebnisse sind nach dem fusionierten Score
   geordnet. Danach (standardmäßig ab dem 101. Ergebnis) folgen die Ergebnisse des Hauptsuchers in
   dessen Reihenfolge. Außerdem wird auf Seiten, bei denen ``start`` größer oder gleich
   ``rank.fusion.window_size`` plus dem ``offset`` der Anfrage ist (standardmäßig ohne ``offset``
   ab dem 201. Ergebnis), keine Fusion durchgeführt und nur der Hauptsucher verwendet. Wenn die
   Fusion mehr Ergebnisse abdecken soll, erhöhen Sie ``rank.fusion.window_size``. Führt die
   Suchmaschine die Fusion durch, gibt es diese Grenzen nicht: Jede Seite wird fusioniert, bis zu
   ``rank.fusion.pagination_depth`` Ergebnisse (im Modus ``fusion`` 1023; siehe
   :ref:`rank-fusion-engine`).

Suche ist langsam
-----------------

**Symptom**: Suche wird bei aktiviertem Rank Fusion langsam

**Lösungen**:

1. ``rank.fusion.threads`` anpassen::

       rank.fusion.threads=4

2. ``rank.fusion.window_size`` reduzieren. Da der Wert die Untergrenze
   (``paging.search.page.max.size × 2``) nicht unterschreiten kann, setzen Sie in der
   Standardkonfiguration die folgenden beiden Werte gemeinsam::

       paging.search.page.max.size=50
       rank.fusion.window_size=100

   Beachten Sie, dass dadurch auch die maximale Anzahl an Ergebnissen sinkt, die pro Seite
   angefordert werden kann. Nach der Änderung ist ein Neustart erforderlich.

3. Führt die Suchmaschine die Fusion durch, reduzieren Sie ``rank.fusion.pagination_depth``.
   Dadurch sinkt auch, wie tief fusionierte Ergebnisse durchblättert werden können. Nach der
   Änderung ist ein Neustart erforderlich.
   Im Modus ``fusion`` wirkt sich nur ein Wert unter 1023 aus.

Speichermangel
--------------

**Symptom**: OutOfMemoryError tritt auf

**Lösungen**:

1. Wenn |Fess| die Fusion durchführt, ``rank.fusion.window_size`` wie unter „Suche ist langsam“ beschrieben reduzieren
2. JVM-Heap-Größe erhöhen

Referenz
========

- :doc:`search-semantic` - Konfiguration der semantischen Suche (Content-Chunking)
- :doc:`scripting-overview` - Skripting-Übersicht
- :doc:`search-advanced` - Erweiterte Sucheinstellungen
- :doc:`llm-overview` - LLM-Integrations-Leitfaden (Semantische Suche)
