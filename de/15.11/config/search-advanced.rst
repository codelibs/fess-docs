================================
Suchbezogene Konfigurationen
================================

Die nachfolgend beschriebenen Einstellungen werden in fess_config.properties angegeben.
Nach Änderungen ist ein Neustart von |Fess| erforderlich.

Fuzzy-Suche
===========

Für 4 oder mehr Zeichen wird Fuzzy-Suche angewendet, die auch bei einem Zeichenunterschied Treffer erzielt.
Um diese Einstellung zu deaktivieren, geben Sie ``-1`` an.
::

    query.boost.fuzzy.min.length=-1

Standardwert ist ``4``. Detaillierte Einstellungen zur Fuzzy-Suche finden Sie im nachfolgenden Abschnitt „Einstellungen für Relevanz (Boost)“.

Such-Timeout-Wert
=================

Sie können den Timeout-Wert für Suchen in Millisekunden angeben.
Standardwert ist 10 Sekunden (10000 Millisekunden).
::

    query.timeout=10000

Maximale Zeichenanzahl bei der Suche
=====================================

Sie können die maximale Zeichenanzahl für Suchanfragen angeben.
Suchanfragen, die diese Länge überschreiten, werden nicht akzeptiert.
Standardwert ist 1000 Zeichen.
::

    query.max.length=1000

Protokollierung von Such-Timeouts
==================================

Legt fest, ob Suchen protokolliert werden, deren Ergebnisse unvollständig sind, weil das Such-Timeout abgelaufen ist oder ein Shard fehlgeschlagen ist.
Ist die Einstellung aktiviert, wird in folgenden Fällen eine Protokollzeile der Stufe WARN ausgegeben:

- ``[SEARCH TIMEOUT]``: Das Such-Timeout (``query.timeout``) ist abgelaufen und die Suchmaschine hat das Sammeln von Treffern abgebrochen.
- ``[SEARCH SHARD FAILURE]``: Bei einem oder mehreren Shards ist ein Fehler aufgetreten.

Tritt beides auf, werden beide Zeilen ausgegeben.
Jede Zeile enthält ``exec_time`` (Millisekunden), die Anfrage und die vollständige Antwort.
Bei einem Shard-Fehler steht die Ursache in ``_shards.failures`` dieser Antwort; die Suchmaschine selbst protokolliert sie nur auf der Stufe DEBUG.
Standardwert ist ``true`` (aktiviert).
::

    query.timeout.logging=true

Anzeige der Trefferzahl
=======================

Gibt die Obergrenze für die exakt ermittelte Trefferzahl an.
Bei der Standardeinstellung wird bei über 10.000 Treffern folgende Anzeige ausgegeben:

``Ergebnisse 1 - 10 von über 10.000 für xxxxx (4,94 Sekunden)``

Wenn eine genaue Trefferzahl über 10.000 angezeigt werden soll, geben Sie einen größeren Wert an.
::

    query.track.total.hits=10000

.. note::
   Größere Werte können die Suchleistung beeinträchtigen. Wählen Sie einen für Ihren Anwendungsfall geeigneten Wert.

Maximaler Offset bei Suchergebnissen
=====================================

Gibt die Obergrenze für den Offset (Startposition der Suche) bei Suchergebnissen an.
Wird ein Offset angegeben, der diesen Wert überschreitet, führt die Suche zu einem Fehler.
Dieser Wert dient als Obergrenze für das Blättern zu tiefen Seiten per Paging.
Standardwert ist 100000.
::

    query.max.search.result.offset=100000

Schwellenwert für erneute Suche per ODER-Verknüpfung
======================================================

Beträgt die Trefferzahl einer normalen Suche höchstens den hier angegebenen Wert, wird die Suche mit dem ODER-Operator wiederholt.
Dadurch können Ergebnisse ergänzt werden, wenn die UND-Suche nur wenige Treffer liefert.
Standardwert ist ``-1``; diese Funktion ist deaktiviert.
::

    query.orsearch.min.hit.count=-1

Feldname für die Standortsuche
================================

Gibt den Feldnamen an, der bei der Standortsuche verwendet wird.
Mehrere Felder werden durch Komma getrennt angegeben.
Standardwert ist ``location``.
::

    query.geo.fields=location

Informationen zur Verwendung der Standortsuche finden Sie unter :doc:`search-geosearch`.

Sprachangabe über Anfrageparameter
==================================

Gibt den Parameternamen für die Sprachangabe über Anfrageparameter an.
Wird beispielsweise ``browser_lang=en`` als Anfrageparameter in der URL übergeben, wechselt die Anzeigesprache des Bildschirms zu Englisch.
::

    query.browser.lang.parameter.name=browser_lang

Standardsprache für die Suche
================================

Gibt die Standardsprache für Suchanfragen als kommagetrennte Liste an.
Ist ein Wert gesetzt, hat dieser Vorrang vor dem Anfrageparameter und der Browsersprache.
Standardwert ist leer (nicht angegeben); in diesem Fall wird der Anfrageparameter oder die Browsersprache verwendet.
Die Browsersprache wird verwendet, wenn „Browser-Gebietsschema verwenden“ in den allgemeinen Einstellungen aktiviert ist (Standard).
::

    query.default.languages=

Zuordnung von Sprachcodes
===========================

Gibt die Normalisierungszuordnung für Sprachcodes an, die bei der Suche verwendet werden.
Sprachcodes vom Browser oder aus der Anfrage werden in die intern von |Fess| verwendeten Sprachcodes umgewandelt.
In der Regel muss diese Einstellung nicht geändert werden. Im Standardwert sind die Zuordnungen der wichtigsten Sprachen definiert.
::

    query.language.mapping=\
    ar=ar\n\
    bg=bg\n\
    ...

Angabe der Präfixsuche
========================

Wird am Ende eines Suchbegriffs ``*`` angegeben (Beispiel: ``Suche*``), wird dieser Begriff als Präfixabfrage gesucht.
Standardwert ist ``true`` (aktiviert). Bei Angabe von ``false`` wird ein Begriff mit abschließendem ``*`` unverändert gesucht.
::

    query.replace.term.with.prefix.query=true

Hervorhebungszeichen
====================

Sätze werden mit den hier angegebenen Zeichenfolgen getrennt, um eine natürliche Hervorhebungsanzeige zu realisieren.
Die angegebenen Zeichenfolgen werden als Unicode-Zeichen mit u als Anfangstrennzeichen angegeben.
::

    query.highlight.terminal.chars=u0021u002Cu002Eu003Fu0589u061Fu06D4u0700u0701u0702u0964u104Au104Bu1362u1367u1368u166Eu1803u1809u203Cu203Du2047u2048u2049u3002uFE52uFE57uFF01uFF0EuFF1FuFF61

Standardwerte sind wie folgt konfiguriert (dekodiert):

``! , . ? ։ ؟ ۔ ܀ ܁ ܂ । ၊ ။ ። ፧ ፨ ᙮ ᠃ ᠉ ‼ ‽ ⁇ ⁈ ⁉ 。 ﹒ ﹗ ！ ． ？ ｡``

Hervorhebungsfragmente
======================

Gibt die Zeichenanzahl und die Fragmentanzahl für Hervorhebungsfragmente an, die von OpenSearch abgerufen werden.
::

    query.highlight.fragment.size=60
    query.highlight.number.of.fragments=2

Hervorhebungs-Generierungsmethode
===================================

Gibt die Hervorhebungs-Generierungsmethode von OpenSearch an.
::

    query.highlight.type=fvh

Tags für die Hervorhebung
===========================

Gibt Start- und End-Tags für die Hervorhebung an.
::

    query.highlight.tag.pre=<strong>
    query.highlight.tag.post=</strong>

An den OpenSearch-Highlighter übergebene Werte
================================================

Gibt die an den OpenSearch-Highlighter übergebenen Werte an.
::

    query.highlight.boundary.chars=u0009u000Au0013u0020
    query.highlight.boundary.max.scan=20
    query.highlight.boundary.scanner=chars
    query.highlight.encoder=default

Erweiterte Hervorhebungseinstellungen
======================================

Einstellungen zur Steuerung des detaillierten Hervorhebungsverhaltens.
::

    query.highlight.force.source=false
    query.highlight.fragmenter=span
    query.highlight.fragment.offset=-1
    query.highlight.no.match.size=0
    query.highlight.order=score
    query.highlight.phrase.limit=256
    query.highlight.content.description.fields=hl_content,digest
    query.highlight.boundary.position.detect=true
    query.highlight.text.fragment.type=query
    query.highlight.text.fragment.size=3
    query.highlight.text.fragment.prefix.length=5
    query.highlight.text.fragment.suffix.length=5

Zur Antwort hinzuzufügende Feldnamen
====================================

Gibt Feldnamen an, die zur Antwort bei normaler Suche oder API-Suche hinzugefügt werden.
Jeweils entsprechend für normale Suche, API-(JSON/GSA-)Suche, Scroll-Suche und Cache-Anzeige.
::

    query.additional.response.fields=
    query.additional.api.response.fields=
    query.additional.scroll.response.fields=
    query.additional.cache.response.fields=

.. note::

   ``query.additional.api.response.fields`` fügt Felder nur zur Liste der Felder hinzu, die in die
   Antwort der Such-API (``/api/v2/search``) geschrieben werden dürfen. Allein damit erscheint ein Feld
   nicht in der Antwort. Die Such-API ruft dieselben Felder aus der Suchmaschine ab wie eine normale
   Suche, einschließlich derer in ``query.additional.response.fields``, und gibt davon nur die Felder
   zurück, die in dieser Liste stehen. Um ein eigenes Feld in die Antwort der Such-API aufzunehmen,
   geben Sie denselben Feldnamen in beiden Einstellungen an.

   ::

       query.additional.response.fields=category
       query.additional.api.response.fields=category

Weitere Details zu den Antwortfeldern der Scroll-Suche finden Sie unter :doc:`search-scroll`.

Hinzufügen von Feldnamen
==========================

Wird angegeben, wenn Suchfeldnamen, Facetten-Feldnamen, Sortierfelder und ähnliche Felder hinzugefügt werden sollen.
::

    query.additional.default.fields=
    query.additional.search.fields=
    query.additional.facet.fields=
    query.additional.sort.fields=
    query.additional.highlighted.fields=
    query.additional.analyzed.fields=
    query.additional.not.analyzed.fields=

Die Bedeutung der einzelnen Einstellungen ist wie folgt:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Einstellung
     - Beschreibung
   * - ``query.additional.default.fields``
     - Fügt Felder zu den Standardfeldern hinzu, die bei Abfragen ohne Feldangabe durchsucht werden.
   * - ``query.additional.search.fields``
     - Fügt Felder hinzu, die bei feldspezifischer Suche angegeben werden können.
   * - ``query.additional.facet.fields``
     - Fügt Felder hinzu, die als Facetten verwendet werden können.
   * - ``query.additional.sort.fields``
     - Fügt Felder hinzu, die als Sortierkriterien verwendet werden können.
   * - ``query.additional.highlighted.fields``
     - Fügt Felder hinzu, die für die Hervorhebung vorgesehen sind.
   * - ``query.additional.analyzed.fields``
     - Fügt Felder hinzu, die durch den Analyzer analysiert werden.
   * - ``query.additional.not.analyzed.fields``
     - Fügt Felder hinzu, die nicht durch den Analyzer analysiert werden.

.. _search-custom-field-facet-sort-range:

Benutzerdefinierte Felder für Facetten, Sortierung und Bereichssuche verwenden
------------------------------------------------------------------------------

Ein Feld, das ein Datenspeicher-Skript oder eine Crawl-Konfiguration hinzufügt, etwa ``category``
oder ``price``, hat keine Definition im Index-Mapping. OpenSearch legt anhand des ersten Werts, den
es für dieses Feld indiziert, eine Definition an:

- Eine Zeichenkette wird zu einem ``text``-Feld mit einem ``keyword``-Unterfeld namens
  ``<field>.keyword`` (Zeichenketten mit mehr als 256 Zeichen werden nicht im Unterfeld gespeichert).
- Eine Zahl wird zu einem numerischen Feld: ``long`` für eine ganze Zahl, ``float`` für eine Zahl
  mit Nachkommastellen. Die JavaScript-Engine übergibt jede Zahl als Gleitkommawert, daher wird auch
  ein mit ``parseInt`` umgewandelter Wert zu ``float``.

Jede Verwendung benötigt das passende:

.. list-table::
   :header-rows: 1
   :widths: 15 45 40

   * - Verwendung
     - Zu verwendendes Feld
     - Einstellung
   * - Facette
     - ``<field>.keyword``. Eine Facette auf dem ``text``-Feld selbst schlägt mit ``400`` fehl.
     - ``query.additional.facet.fields``
   * - Sortierung
     - Ein numerisches Feld (oder Datumsfeld). Der Sortierwert ist ``<field>.asc`` oder
       ``<field>.desc``, daher kann nach einem Feldnamen mit Punkt wie ``<field>.keyword`` nicht
       sortiert werden, und eine Sortierung nach einem ``text``-Feld schlägt mit ``400`` fehl.
     - ``query.additional.sort.fields``
   * - Bereichssuche
     - Ein numerisches Feld (oder Datumsfeld). Bei einem Zeichenkettenfeld werden die Grenzen als
       Text verglichen: ``price:[1000 TO 5000]`` trifft ohne Fehler auch auf ``120000`` zu.
     - ``query.additional.search.fields``. Ein nicht aufgeführtes Feld wird überhaupt nicht als
       Bereich durchsucht.

Ein aus CSV, JSON oder einer Datenbank gelesener Wert ist eine Zeichenkette, sofern das Skript ihn
nicht umwandelt; wandeln Sie also die Werte um, nach denen Sie sortieren oder per Bereich suchen
möchten. Mit der JavaScript-Engine, dem Standard für in 15.9 erstellte
Datenspeicher-Konfigurationen (``script_type=javascript``)::

    url="https://example.com/product/" + id
    title=name
    content=description
    category=category
    price=parseInt(price, 10)

Definieren Sie ein numerisches Feld im Index-Mapping, bevor das erste Dokument indiziert wird, das es
enthält. Der sonst angelegte Typ ``float`` hat nur etwa sieben signifikante Stellen, und eine ganze
Zahl über 16.777.216 kann auf einen benachbarten Wert gerundet werden: Ein Dokument, dessen ``price``
``20000001`` ist, trifft auf ``price:[20000000 TO 20000000]`` zu, und die Sortierung kann die beiden
nicht unterscheiden. Verwenden Sie ``long`` für ganze Zahlen und ``double`` für Dezimalzahlen.

1. Fügen Sie das Feld über den Alias ``fess.update`` dem aktuellen Dokumentindex hinzu.

   ::

       $ curl -X PUT http://localhost:9200/fess.update/_mapping -H 'Content-Type: application/json' \
           -d '{"properties":{"price":{"type":"long"}}}'

2. Fügen Sie dieselbe Definition unter ``properties`` in
   ``app/WEB-INF/classes/fess_indices/fess/doc.json`` der Installation hinzu, damit auch ein
   Dokumentindex, den |Fess| später anlegt (beim ersten Start mit einem leeren Cluster oder durch eine
   Neuindizierung auf der Seite :doc:`../admin/maintenance-guide`), sie enthält. Ein Upgrade ersetzt
   ``doc.json`` durch die Datei der neuen Version; fügen Sie die Definition nach dem Upgrade erneut
   hinzu.

   ::

       "properties": {
         "price": {
           "type": "long"
         },
         "anchor": {
           "type": "keyword"
         },
         ...

Führen Sie die Felder anschließend in ``fess_config.properties`` auf und starten Sie |Fess| neu::

    query.additional.search.fields=price
    query.additional.facet.fields=category.keyword
    query.additional.sort.fields=price

Danach lassen sich die Felder über die Such-API verwenden::

    $ curl -G http://localhost:8080/api/v2/search --data-urlencode 'q=price:[1000 TO 5000]' \
        --data-urlencode 'facet.field=category.keyword' --data-urlencode 'sort=price.desc'

.. note::

   Der Typ eines Felds wird festgelegt, wenn das erste Dokument indiziert wird, das es enthält,
   und die Mapping-API kann ihn danach nicht mehr ändern. Um den Typ eines bereits indizierten
   Felds zu ändern, etwa einer Zeichenkette oder eines ``float``, fügen Sie die Definition wie in
   Schritt 2 oben zu ``doc.json`` hinzu und führen Sie auf der Seite
   :doc:`../admin/maintenance-guide` eine Neuindizierung mit aktiviertem „Aliase ersetzen“ aus.
   Die Dokumente werden in einen neuen Index kopiert, der aus ``doc.json`` erstellt wird.

.. note::

   Die mit |Fess| mitgelieferte Suchoberfläche (das Theme ``standard``) zeigt nur die
   Facette ``label`` an (sowie die Facettenabfragen von ``query.facet.queries``), und ihr
   Sortiermenü bietet nur die Standardfelder. Facetten auf anderen Feldern stehen über die API
   oder in einem eigenen Theme zur Verfügung. Eine Bereichssuche und eine im Suchfeld als
   ``sort:price.desc`` geschriebene Sortierung funktionieren auch in der Suchoberfläche.

Zusammenfassen ähnlicher Dokumente (Collapse)
===============================================

Einstellungen für die Collapse-Funktion, die die Dokumente einer Gruppe zu einem Treffer zusammenfasst und gebündelt anzeigt.
Wonach zusammengefasst wird, legen Sie in der Verwaltungsoberfläche unter [System > Allgemein] bei „Doppelte Ergebnisse ausblenden“ fest (siehe :doc:`../admin/general-guide`):
``minhash`` fasst ähnliche (nahezu doppelte) Dokumente anhand des Feldes ``content_minhash_bits`` zusammen und ``host`` die Dokumente eines Hosts.
``query.collapse.inner.hits.name`` ist das Präfix der Antwortschlüssel eines zusammengefassten Treffers (Standardwert ``collapsed_docs``): Ein Treffer, der mehrere Dokumente vertritt, enthält ``collapsed_docs_count`` und ``collapsed_docs_group``;
``query.collapse.inner.hits.size`` ist die Anzahl der Dokumente, die pro Gruppe abgerufen werden (``0`` bedeutet kein Abruf);
``query.collapse.inner.hits.sorts`` gibt die Sortierreihenfolge beim Abruf dieser Dokumente an;
``query.collapse.max.concurrent.group.results`` gibt die maximale Anzahl gleichzeitiger Anfragen beim Gruppenabruf an.
::

    query.collapse.max.concurrent.group.results=4
    query.collapse.inner.hits.name=collapsed_docs
    query.collapse.inner.hits.size=0
    query.collapse.inner.hits.sorts=

Such-Präferenz
================

Gibt die Präferenz (Wert zur Bestimmung des zu durchsuchenden Shards) an, die bei API-Suche im JSON-Format an OpenSearch übergeben wird.
Bei Angabe von ``_query`` wird der Hash-Wert der Suchanfrage als Präferenz verwendet, sodass dieselbe Anfrage immer demselben Shard zugewiesen wird.
Standardwert ist ``_query``.
::

    query.json.default.preference=_query

Einstellungen für Relevanz (Boost)
=====================================

Gibt die Boost-Werte an, die bei der Relevanzkalkulation (Score) während der Suche verwendet werden.
Einstellungen mit ``.lang`` beziehen sich auf sprachspezifische Felder (z. B. ``content_ja``).
::

    query.boost.title=0.5
    query.boost.title.lang=1.0
    query.boost.content=0.05
    query.boost.content.lang=0.1
    query.boost.important_content=-1.0
    query.boost.important_content.lang=-1.0

Boost-Werte und Verhalten der Fuzzy-Suche werden wie folgt angegeben.
``query.boost.fuzzy.min.length`` ist die minimale Zeichenanzahl, ab der Fuzzy-Suche angewendet wird (``-1`` deaktiviert sie).
::

    query.boost.fuzzy.min.length=4
    query.boost.fuzzy.title=0.01
    query.boost.fuzzy.title.fuzziness=AUTO
    query.boost.fuzzy.title.expansions=10
    query.boost.fuzzy.title.prefix_length=0
    query.boost.fuzzy.title.transpositions=true
    query.boost.fuzzy.content=0.005
    query.boost.fuzzy.content.fuzziness=AUTO
    query.boost.fuzzy.content.expansions=10
    query.boost.fuzzy.content.prefix_length=0
    query.boost.fuzzy.content.transpositions=true

Einstellungen für den Abfragetyp
==================================

Gibt den bei der Suche verwendeten Abfragetyp sowie dessen detailliertes Verhalten an.
``query.default.query_type`` ist der standardmäßig verwendete Abfragetyp;
``query.dismax.tie_breaker`` ist der Tie-Breaker-Wert für dismax-Abfragen;
``query.bool.minimum_should_match`` ist der minimum_should_match-Wert für bool-Abfragen (leer bedeutet nicht angegeben).
::

    query.default.query_type=bool
    query.dismax.tie_breaker=0.1
    query.bool.minimum_should_match=

Detaillierte Einstellungen für Präfix- und Fuzzy-Suche
========================================================

Gibt das detaillierte Verhalten von Präfix- und Fuzzy-Abfragen an.
::

    query.prefix.expansions=50
    query.prefix.slop=0
    query.fuzzy.prefix_length=0
    query.fuzzy.expansions=50
    query.fuzzy.transpositions=true

Facetteneinstellungen
======================

Gibt das Standardverhalten der Facettensuche an.
``query.facet.fields`` gibt die Facettenfelder an;
``query.facet.fields.size`` gibt die maximale Anzahl der abzurufenden Facettenwerte an;
``query.facet.fields.min_doc_count`` gibt die minimale Dokumentanzahl für die Anzeige in der Facette an;
``query.facet.fields.sort`` gibt die Sortierreihenfolge der Facetten an;
``query.facet.fields.missing`` gibt den Wert an, der Dokumenten ohne entsprechenden Wert zugewiesen wird.
::

    query.facet.fields=label
    query.facet.fields.size=100
    query.facet.fields.min_doc_count=1
    query.facet.fields.sort=count.desc
    query.facet.fields.missing=

Die mit |Fess| mitgelieferte Suchoberfläche fordert unabhängig von ``query.facet.fields`` nur die
Facette ``label`` an; siehe :ref:`search-custom-field-facet-sort-range`.

.. _search-result-link-schemes:

URL-Schemata, auf die ein Suchergebnis verlinken darf
=====================================================

Der Titel eines Suchergebnisses verlinkt auf die URL des Dokuments. ``search.result.link.schemes`` listet die URL-Schemata (den Teil vor ``:``, etwa ``http``) auf, auf die ein Ergebnis verlinken darf.
Der Standardwert ist die folgende Liste, die den Schemata entspricht, die die mitgelieferte Suchoberfläche (das Theme ``bootstrap``) bis 15.9 in einer festen Liste zuließ.
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

- Geben Sie die Schemata durch Komma getrennt und ohne ``:`` an (ein ``:`` wird entfernt, wenn Sie es schreiben). Leerzeichen um jeden Eintrag werden entfernt, und die Groß- und Kleinschreibung wird ignoriert (``HTTP`` entspricht ``http``). Ein doppelt geschriebenes Schema zählt einmal.
- Ein leerer Wert lässt kein Schema zu. Kein Suchergebnis wird zum Link, und ``/go/`` antwortet für ein Dokument, dessen URL ein Schema hat, mit ``404``.
- Eine URL ohne Schema (eine relative URL) lässt ``/go/`` immer zu.
- Die Einstellung steht nicht unter „System“ > „Allgemein“ der Verwaltungsoberfläche. Es ist ein Schlüssel von ``fess_config.properties``.

Die Liste wird an diesen Stellen verwendet.

- Die mitgelieferte Suchoberfläche (das Theme ``standard``) erhält die Liste als ``result_link_schemes`` von ``/api/v2/ui/config`` (siehe :doc:`../api/api-uiconfig`). Ein Suchergebnis, dessen URL ein nicht zugelassenes Schema hat, wird nicht zum Link.
- ``/go/`` prüft das Schema der URL, nachdem die Pfadzuordnungen für „Anzeige“ angewendet wurden. Bei einem nicht zugelassenen Schema antwortet es mit ``404`` und schreibt die Warnung ``The scheme of the redirect URL is not allowed by search.result.link.schemes`` in ``fess.log``.
- Die Titellinks von „Suche“ („Suchliste“) in der Verwaltungsoberfläche verwenden dieselbe Liste.
- Das Theme ``docsearch`` von fess-themes folgt ebenfalls ``result_link_schemes``. Einige andere Themes behalten ihre eigene feste Liste von Schemata. Bei einem solchen Theme ändert diese Einstellung nicht, ob ein Ergebnis zum Link wird; prüfen Sie es daher mit dem Theme, das Sie verwenden.

Schreibt eine Pfadzuordnung für „Anzeige“ (:doc:`../admin/pathmap-guide`) URLs auf ein eigenes Schema um (zum Beispiel ``hammerspoon://...``), ergänzen Sie dieses Schema.
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs,hammerspoon

.. warning::

   Führen Sie ``javascript``, ``data`` und ``vbscript`` nicht auf. ``/go/`` antwortet für ein Dokument, dessen URL mit einem davon beginnt, mit ``404``, sodass ein Klick es nicht ausführt. „Suche“ in der Verwaltungsoberfläche verwendet jedoch die URL eines Dokuments mit zugelassenem Schema unverändert als Linkziel. Wenn Sie eines davon aufführen, erscheint dort ein Dokument, dessen URL dieses Schema hat, als Link.

Konfiguration für GSA-kompatibles XML-Format bei Suchergebnissen
=================================================================

Wird beim Abrufen von Suchergebnissen im GSA-kompatiblen XML-Format verwendet.

Gibt Feldnamen an, die zur Antwort bei Verwendung des GSA-kompatiblen XML-Formats hinzugefügt werden.
    ::

        query.gsa.response.fields=UE,U,T,RK,S,LANG

Gibt die Sprache bei Verwendung des GSA-kompatiblen XML-Formats an.
    ::

        query.gsa.default.lang=en

Gibt die Standard-Sortierung bei Verwendung des GSA-kompatiblen XML-Formats an.
    ::

        query.gsa.default.sort=

Gibt das Metadaten-Präfix bei Verwendung des GSA-kompatiblen XML-Formats an.
    ::

        query.gsa.meta.prefix=MT_

Gibt das charset-Feld bei Verwendung des GSA-kompatiblen XML-Formats an.
    ::

        query.gsa.index.field.charset=charset

Gibt das content_type-Feld bei Verwendung des GSA-kompatiblen XML-Formats an.
    ::

        query.gsa.index.field.content_type.=content_type

Gibt die Standard-Präferenz bei Verwendung des GSA-kompatiblen XML-Formats an.
    ::

        query.gsa.default.preference=_query
