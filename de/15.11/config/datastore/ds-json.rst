================
JSON-Konnektor
================

Übersicht
===========

Der JSON-Konnektor bietet die Funktionalität, Daten aus JSON-Dateien im lokalen
Dateisystem oder aus per HTTP abgerufenem JSON einzulesen und im |Fess|-Index zu
registrieren.

Für diese Funktion ist das Plugin ``fess-ds-json`` erforderlich.

Es werden die folgenden drei Formate unterstützt; standardmäßig wird das Format
automatisch anhand des Dateiinhalts erkannt.

- JSON-Lines-Format (ein JSON-Objekt pro Zeile)
- Array von JSON-Objekten (sowohl formatiert/eingerückt als auch in einer einzigen
  Zeile möglich)
- ein einzelnes JSON-Objekt

Da die Datensätze einzeln eingelesen werden, wird selbst bei einem großen Array
niemals die gesamte Datei im Speicher gehalten.

.. note::

   Der Abruf über HTTP (Parameter ``urls``) und das Setzen von Berechtigungen aus
   den Datensätzen stehen ab ``fess-ds-json`` 15.11 zur Verfügung.

Voraussetzungen
==================

1. Die Installation des Plugins ist erforderlich
2. Zugriffsrechte auf die JSON-Dateien oder die API sind erforderlich
3. Die Struktur der JSON-Daten muss bekannt sein

Plugin-Installation
----------------------

Methode 1: Installation über die Verwaltungsoberfläche

1. Öffnen Sie „System“ -> „Plugin“
2. Laden Sie die JAR-Datei hoch
3. Starten Sie |Fess| neu

Methode 2: JAR-Datei direkt platzieren

::

    # Vom CodeLibs-Repository herunterladen
    wget https://maven.codelibs.org/org/codelibs/fess/fess-ds-json/X.X.X/fess-ds-json-X.X.X.jar

    # Platzieren
    cp fess-ds-json-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # oder
    cp fess-ds-json-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

.. note::

   Ab Version 15.8.0 werden die JAR-Dateien über das
   `CodeLibs-Repository <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-json/>`_
   bereitgestellt. Für Version 15.7.0 und früher finden Sie sie auf
   `Maven Central <https://repo1.maven.org/maven2/org/codelibs/fess/fess-ds-json/>`_.

Konfiguration
===============

Konfigurieren Sie über die Verwaltungsoberfläche unter „Crawler“ -> „Datenspeicher“ -> „Neu erstellen“.

Grundeinstellungen
----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Einstellung
     - Beispielwert
   * - Name
     - Products JSON
   * - Handler-Name
     - JsonDataStore
   * - Aktiviert
     - Ein

Parameter-Einstellungen
---------------------------

Lokale Datei:

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

Mehrere Dateien:

::

    files=/var/data/data1.json,/var/data/data2.json
    file_encoding=UTF-8

Verzeichnisangabe:

::

    directories=/var/data/json_dir/
    file_encoding=UTF-8

Parameterliste
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - Parameter
     - Standardwert
     - Beschreibung
   * - ``files``
     -
     - Pfad zu den zu verarbeitenden JSON-Dateien (mehrere Angaben möglich: kommagetrennt). Die Dateien werden in der angegebenen Reihenfolge verarbeitet.
   * - ``directories``
     -
     - Pfad zu Verzeichnissen, die JSON-Dateien enthalten (mehrere Angaben möglich: kommagetrennt).
   * - ``recursive``
     - ``false``
     - Gibt an, ob ``directories`` auch in Unterverzeichnissen durchsucht wird.
   * - ``max_depth``
     - ``10``
     - Bei ``recursive=true`` die Anzahl der Verzeichnisebenen, bis zu der jeweils hinabgestiegen wird. Bei ``0`` entspricht das Verhalten ``recursive=false``.
   * - ``include_pattern``
     -
     - Regulärer Ausdruck, dem der absolute Pfad einer Datei vollständig entsprechen muss.
   * - ``exclude_pattern``
     -
     - Regulärer Ausdruck, dem der absolute Pfad einer Datei nicht entsprechen darf.
   * - ``file_suffixes``
     - ``.json,.jsonl``
     - Zu verarbeitende Dateiendungen (mehrere Angaben möglich: kommagetrennt). Groß-/Kleinschreibung wird nicht unterschieden.
   * - ``file_encoding``
     - ``UTF-8``
     - Zeichenkodierung der Datei.
   * - ``format``
     - ``auto``
     - Format des Dokuments. Einer von ``auto``, ``jsonl`` oder ``json``.
   * - ``root_path``
     -
     - JSON Pointer, der die Position angibt, ab der Datensätze gelesen werden (Beispiel: ``/data/items``).

.. note::

   Die Parameternamen sind hier in snake_case angegeben; die entsprechende Schreibweise
   in camelCase (z. B. ``fileEncoding`` für ``file_encoding``) kann jedoch ebenso
   verwendet werden.

.. note::

   Geben Sie mindestens einen der Parameter ``files``, ``directories`` oder ``urls`` an.
   Sind alle leer, führt dies zu einem Fehler.
   Die Parameter schließen sich nicht gegenseitig aus; werden mehrere angegeben,
   werden alle verarbeitet. Ist dieselbe Datei sowohl über ``files`` als auch über
   ``directories`` erreichbar, wird sie dennoch nur einmal eingelesen.

Verarbeitungsreihenfolge der Dateien
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Die mit ``files`` angegebenen Dateien werden in der angegebenen Reihenfolge
  verarbeitet.
- Die unter ``directories`` gefundenen Dateien werden in aufsteigender Reihenfolge
  nach Änderungsdatum (älteste zuerst) verarbeitet.
- Die mit ``files`` angegebenen Dateien werden vor den Dateien unter ``directories``
  verarbeitet.

Die Einschränkung durch ``file_suffixes`` gilt auch für die direkt über ``files``
angegebenen Dateien. Dateien, deren Endung nicht übereinstimmt, werden übersprungen,
wobei der Grund im Protokoll ausgegeben wird.

Das Crawling schlägt fehl, wenn ``files`` oder ``directories`` nicht vollständig gelesen werden können:
bei einem nicht vorhandenen Pfad, einem bei ``files`` angegebenen Verzeichnis, einer bei
``directories`` angegebenen Datei, einem Verzeichnis, das nicht aufgelistet werden kann, einer nicht
lesbaren Datei oder einer Datei oder einem Datensatz, die nicht geparst werden können. Jeder Fall wird
als Fehler-URL erfasst, und alles Übrige wird trotzdem gelesen. Die Dokumente früherer Crawls bleiben
erhalten. Ein leeres Verzeichnis ist kein Fehler.

``format``
-------------

``auto`` liest den Anfang des Dokuments und bestimmt das Format anhand seiner Syntax.
Bei einer korrekt geschriebenen Datei lässt sich das Format so unabhängig davon
erkennen, um welches der drei Formate es sich handelt.

``format=jsonl`` sollten Sie explizit angeben, wenn es sich um eine Datei im
JSON-Lines-Format handelt, bei der die Zeilen nahe dem Dateianfang möglicherweise
beschädigt sind (z. B. Banner-Zeilen, Fortschrittsprotokolle oder durch einen
abgebrochenen Transfer unvollständige Datensätze). Die automatische Erkennung müsste
solche Zeilen überspringen, um das Format zu bestimmen.

Diese Einstellung bestimmt zugleich, wie weit sich ein fehlerhafter Datensatz
auswirkt.

- **JSON-Lines-Format**: Da jede Zeile unabhängig geparst wird, betrifft eine
  fehlerhafte Zeile ausschließlich diese Zeile selbst. Der Fehler wird unter dem
  Schlüssel ``<absoluter Dateipfad>@<Zeilennummer>`` als Fehler-URL erfasst, und die
  Verarbeitung wird ab der nächsten Zeile unverändert fortgesetzt.
- **Alle anderen Formate**: Da die Datei als Token-Stream eingelesen wird, kann ein
  einzelner Fehler nachfolgende Datensätze in Mitleidenschaft ziehen. Ein Dokument,
  das mitten in einem Objekt abbricht, kann sich davon nicht mehr erholen; schlägt die
  Verarbeitung eine bestimmte Anzahl Mal in Folge fehl, wird die betreffende Datei mit
  einer Warnung abgebrochen.

``root_path``
----------------

Geben Sie einen JSON Pointer an, der auf ein verschachteltes Array zeigt, werden
dessen Elemente als Datensätze registriert.

::

    root_path=/data/items

.. code-block:: json

    { "meta": { "count": 2 }, "data": { "items": [ { "id": "1" }, { "id": "2" } ] } }

- Zeigt der Pointer auf ein Array, wird jedes seiner Elemente zu einem Datensatz.
- Zeigt der Pointer auf ein Objekt, wird dieses Objekt zu einem einzigen Datensatz.
- Trifft der Pointer auf nichts zu, führt dies nicht zu einem Fehler, sondern zu
  0 Datensätzen.
- Die JSON-Pointer-Escape-Sequenzen (``~1`` für ``/`` und ``~0`` für ``~``) können
  verwendet werden.

``root_path`` hat Vorrang vor ``format``. Ein über einen JSON Pointer erreichtes
Dokument wird nicht zeilenweise eingelesen; wird ``root_path`` zusammen mit
``format=jsonl`` angegeben, wird dazu eine entsprechende Warnung im Protokoll ausgegeben.

.. warning::

   ``root_path`` muss mit ``/`` beginnen. Fehlt das führende ``/`` wie bei
   ``data/items``, kann der Wert nicht als JSON Pointer interpretiert werden, und die
   gesamte Datenspeicher-Konfiguration schlägt mit einem Fehler fehl. Die Fehler-URL
   wird in diesem Fall nicht unter dem Parameternamen, sondern unter der
   Datenspeicher-Konfiguration selbst erfasst; welcher Parameter die Ursache ist,
   lässt sich daher nur anhand von
   ``JSON Pointer expression must start with '/'`` im Protokoll erkennen.

.. note::

   Wird ein über mehrere Zeilen formatiertes Dokument (ein sogenanntes
   Wrapper-Format, das Metainformationen und ein Array enthält) ohne Angabe von
   ``root_path`` eingelesen, wird versucht, es zeilenweise zu parsen; die
   beabsichtigten Datensätze werden dabei nicht erfasst, und es wird ein Fehler
   aufgezeichnet. Geben Sie für solche Dokumente ``root_path`` an.

Abruf von URLs (``urls``)
-------------------------

Geben Sie eine URL an, die JSON zurückgibt, etwa eine REST-API, wird die Antwort
eingelesen und registriert.

::

    urls=https://api.example.com/v1/articles
    auth_type=bearer
    bearer.token=xxxxxxxx
    paging.type=cursor
    paging.next_pointer=/meta/next_cursor
    root_path=/data

Jede URL wird mit ``GET`` abgerufen. Mehrere URLs werden durch Kommas getrennt
(ein Komma innerhalb einer Query wirkt nicht als Trennzeichen). ``format``,
``root_path`` und ``file_encoding`` gelten auch für die Antwort.

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - Parameter
     - Standardwert
     - Beschreibung
   * - ``urls``
     -
     - URLs mit ``http`` / ``https`` (mehrere Angaben möglich: kommagetrennt). In der URL kann kein Benutzername angegeben werden.
   * - ``auth_type``
     - ``none``
     - Einer von ``none``, ``bearer``, ``basic`` oder ``api_key``.
   * - ``bearer.token``
     -
     - Das Token für ``bearer``.
   * - ``basic.username``, ``basic.password``
     -
     - Benutzername und Passwort für ``basic``.
   * - ``api_key.header``, ``api_key.token``
     -
     - Der Name des Request-Headers und der darin gesendete Schlüssel für ``api_key``.
   * - ``header.<Name>``
     -
     - Zusätzlicher Request-Header.
   * - ``paging.type``
     - ``none``
     - Einer von ``none``, ``page``, ``offset``, ``cursor`` oder ``link``.
   * - ``paging.page_param``, ``paging.start``
     - ``page``, ``1``
     - Name des Query-Parameters und erste Seitennummer beim Verfahren ``page``.
   * - ``paging.offset_param``, ``paging.limit_param``, ``paging.limit``
     - ``offset``, ``limit``, ``100``
     - Namen der Query-Parameter und Anzahl der Einträge pro Seite beim Verfahren ``offset``.
   * - ``paging.cursor_param``
     - ``cursor``
     - Name des Query-Parameters, mit dem beim Verfahren ``cursor`` der Cursor übergeben wird.
   * - ``paging.next_pointer``
     -
     - JSON Pointer auf den nächsten Cursor (beim Verfahren ``cursor`` erforderlich) oder auf die nächste URL (Verfahren ``link``). Wird er beim Verfahren ``link`` weggelassen, wird der ``Link``-Header mit ``rel="next"`` verwendet.
   * - ``paging.max_pages``
     - ``10000``
     - Überschreitet die Anzahl der Seiten diesen Wert, schlägt das Crawling fehl.
   * - ``max_retry_count``
     - ``3``
     - Anzahl der Wiederholungen bei einer Antwort mit ``429`` oder ``5xx``. Es wird gemäß ``Retry-After`` gewartet (maximal 60 Sekunden).
   * - ``connection_timeout``, ``read_timeout``
     - ``10000``, ``30000``
     - Zeitüberschreitungen (in Millisekunden).

- ``page`` und ``offset`` enden bei einer Antwort ohne Datensätze.
- ``cursor`` und ``link`` enden, wenn es keinen nächsten Wert mehr gibt.
- Eine URL der nächsten Seite mit abweichendem Schema, Host oder Port wird nicht
  angefordert. Weiterleitungen werden ebenfalls nicht verfolgt.
- An alle URLs in ``urls`` werden dieselben Authentifizierungsdaten und ``header.*`` gesendet.
  Geben Sie nur Server an, an die diese gesendet werden dürfen.
- Geben Sie Zugangsdaten in ``bearer.token``, ``basic.password`` oder
  ``api_key.token`` an. Parameter mit diesen Namen werden von |Fess| verschlüsselt.
  ``urls``, ``header.*``, ``auth_type``, ``basic.*``, ``bearer.*`` und ``api_key.*``
  können aus Skripten nicht referenziert werden.
- Inkrementeller Abruf, OAuth und ``POST`` werden nicht unterstützt. Es gibt auch
  keine Proxy-Einstellungen.

Wenn der Abruf fehlschlägt
~~~~~~~~~~~~~~~~~~~~~~~~~~

In den folgenden Fällen schlägt das Crawling der betreffenden
Datenspeicher-Konfiguration fehl.

- Der Status der Antwort ist nicht ``2xx``
- Die Antwort ist leer oder kann nicht geparst werden
- ``root_path`` trifft auf nichts zu
- ``paging.max_pages`` wurde überschritten

Der Grund wird in der Fehler-URL erfasst, wobei die Query aus der URL entfernt wird.
Das Einlesen der anderen URLs wird fortgesetzt. Ab |Fess| 15.11 bleiben die in
früheren Crawlings registrierten Dokumente erhalten. In älteren Versionen werden die
Dokumente gelöscht, die diesmal nicht eingelesen wurden.

.. note::

   Beim Verfahren ``page`` oder ``offset`` schlägt das Crawling aus diesem Grund bei
   APIs fehl, die nach der letzten Seite ``404`` zurückgeben, oder bei APIs, die den
   Schlüssel aus ``root_path`` selbst nicht mehr zurückgeben.

Berechtigungen aus den Datensätzen verwenden
--------------------------------------------

Enthalten die Datensätze Namen von Benutzern oder Gruppen, können Sie diese als
Berechtigungen der Dokumente verwenden. Dies ist sowohl bei Dateien als auch bei
URLs möglich.

::

    role.user_pointer=/acl/users
    role.group_pointer=/acl/groups
    default_permissions={role}admin

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Parameter
     - Beschreibung
   * - ``role.user_pointer``, ``role.group_pointer``
     - JSON Pointer auf einen Namen oder ein Array von Namen innerhalb jedes Datensatzes (unterhalb von ``root_path``).
   * - ``default_permissions``
     - Berechtigungen wie ``{role}admin`` (kommagetrennt). Sie werden zu ``json.roles`` hinzugefügt. Wird nur verwendet, wenn einer der oben genannten Parameter angegeben ist.

Das Plugin setzt die Berechtigungen nicht selbst. Es stellt sie dem Skript als
``json.roles`` bereit, und angewendet werden sie, wenn das Skript die folgende Zeile
enthält.

::

    role=json.roles

``json.roles`` enthält Folgendes:

- die Benutzer- und Gruppennamen, auf die die Pointer im Datensatz verweisen
- ``default_permissions``
- das Feld **Berechtigungen** der Datenspeicher-Konfiguration

.. warning::

   Entfernen Sie ``{role}guest`` aus dem Feld **Berechtigungen**. Eine neue
   Datenspeicher-Konfiguration enthält diesen Wert standardmäßig, und er wird wie die
   übrigen Werte des Feldes zu ``json.roles`` hinzugefügt. Solange Sie ihn nicht
   entfernen, sind alle Dokumente ohne Anmeldung durchsuchbar.

Verweist kein Skriptwert auf ``json.roles``, hat ein Dokument nur die Werte des Feldes
**Berechtigungen**, und die Pointer und ``default_permissions`` bleiben ohne Wirkung.

Die Namen müssen mit den Namen übereinstimmen, anhand derer |Fess| Benutzer und
Gruppen identifiziert. Objekte und Namen, die einen Backslash enthalten, werden mit
einer Warnung übersprungen. Ein Datensatz ohne Namen erhält nur
``default_permissions`` und die Werte des Feldes **Berechtigungen**; ist beides leer,
erscheint das Dokument nicht in den Suchergebnissen. Geben Sie in
``default_permissions`` ``{role}guest`` an, sind alle Dokumente ohne
Anmeldung durchsuchbar.

.. warning::

   Auch wenn sich Berechtigungen ändern, wird die frühere Version eines Dokuments
   nicht unbedingt sofort gelöscht. Da die Berechtigungen Teil der Dokument-ID sind,
   wird ein geänderter Datensatz als neues Dokument registriert, und das alte Dokument
   bleibt mit den früheren Berechtigungen durchsuchbar, bis es abläuft
   (Bereinigungszeitraum, standardmäßig 3 Tage). Dasselbe gilt für Dokumente, die vor
   der erstmaligen Verwendung von ``json.roles`` registriert wurden (diese haben
   normalerweise ``{role}guest``).

   Verwendet das Skript ``json.roles`` und liest die Datenspeicher-Konfiguration nur
   ``urls``, wird ``keep_expires_docs=false`` gesetzt, sofern die Konfiguration den
   Parameter nicht angibt. Ein normal beendetes Crawling löscht dann die Dokumente, die
   es nicht erneut registriert hat, auch die von Datensätzen, die im Skript
   fehlgeschlagen sind.

   Bei ``files`` oder ``directories`` wird der Parameter nicht gesetzt. Geben Sie
   ``keep_expires_docs=false`` selbst an, hat er dieselbe Wirkung.

Skript-Einstellungen
------------------------

Die Werte der einzelnen Felder werden unter Bezugnahme auf die Werte der Felder des
JSON-Objekts zusammengesetzt. Auf die Felder der obersten Ebene des JSON-Objekts kann
im Skript direkt als **Variablen ohne Präfix** zugegriffen werden (es wird kein
Präfix wie ``data.`` verwendet).

Einfaches JSON-Objekt:

::

    url="https://shop.example.com/product/" + id
    title=name
    content=description
    digest=description
    host="shop.example.com"
    site="shop.example.com"

Verschachtelte Objekte können als Map, verschachtelte Arrays als Liste referenziert
werden:

::

    url="https://example.com/product/" + id
    title=product.name
    content=product.description
    price=product.pricing.amount
    first_tag=tags[0]

Verfügbare Felder
~~~~~~~~~~~~~~~~~~~~

- ``<Feldname>`` - direkter Zugriff auf ein Feld der obersten Ebene des
  JSON-Objekts über seinen Namen
- ``<Elternteil>.<Kind>`` - Feld eines verschachtelten Objekts
- ``<Array>[<Index>]`` - Array-Element
- ``<Array>.<Methode>`` - Methoden der übergebenen ``java.util.List``, etwa ``size()``.
  JavaScript-Array-Methoden wie ``join()`` und ``map()`` stehen darauf **nicht** zur
  Verfügung (siehe „Array-Verknüpfung“)

.. note::

   Ist der Wert eines Feldes ``null``, wird dieses Feld nicht im Dokument
   registriert.

.. note::

   In |Fess| 15.9 ist JavaScript die eingebaute Skript-Engine. Groovy wird als
   Plugin ``fess-script-groovy`` bereitgestellt. Welche Engine verwendet wird, geben
   Sie über den Datenspeicher-Parameter ``script_type`` an (z. B.
   ``script_type=javascript``). Wird der Parameter weggelassen, wird ``groovy``
   verwendet. Einfache Verweise und Zeichenkettenverkettungen wie in den obigen
   Beispielen funktionieren mit beiden Engines auf dieselbe Weise; darüber
   hinausgehende Notationen unterscheiden sich jedoch je nach Engine.

Hinweise
==========

Parameter, deren Name auf ``app.encrypt.property.pattern`` passt (standardmäßig
Namen, die auf ``password``, ``passphrase``, ``key``, ``token`` oder ``secret`` enden, unabhängig von der Groß- und Kleinschreibung), werden im
Skript als ``null`` referenziert. Dies verhindert, dass in den
Datenspeicher-Parametern hinterlegte Zugangsdaten in ein Indexfeld kopiert werden.

Existiert auf Seiten des Datensatzes ein Feld mit demselben Namen, hat wie bei den
übrigen Parametern der Wert aus dem Datensatz Vorrang.

.. note::

   Der Abgleich erfolgt als vollständige, groß-/kleinschreibungssensitive
   Übereinstimmung mit dem Parameternamen. ``access_token`` wird erfasst, das in
   camelCase geschriebene ``accessToken`` hingegen nicht. Notieren Sie Zugangsdaten
   in Parametern daher in snake_case.

Fehlerhafte Parameter und Fehler
===================================

Wird für ``format``, ``include_pattern`` oder ``exclude_pattern`` ein ungültiger Wert
angegeben, oder sind die Einstellungen von ``urls``, der Authentifizierung, ``paging.*``,
``role.*`` oder ``default_permissions`` fehlerhaft, schlägt das Crawling bereits vor dem
Einlesen der Daten fehl, und es wird eine Fehler-URL erfasst (Beispiel:
``JsonDataStore:format``). Fehler bei ``urls``, der Authentifizierung und ``paging.*`` werden als
``JsonDataStore:urls``, Fehler bei ``role.*`` und ``default_permissions`` als
``JsonDataStore:role`` erfasst.

Wird für ``max_depth`` ein nicht-numerischer Wert angegeben, wird dies im Protokoll
vermerkt, und es wird der Standardwert verwendet.

.. note::

   Ein Datenspeicher-Crawling wird als Job selbst dann erfolgreich beendet, wenn
   kein einziger Datensatz abgerufen werden konnte. Weicht die Anzahl der
   abgerufenen Datensätze von der Erwartung ab, überprüfen Sie die Anzahl der
   Dokumente im Index, die Fehler-URLs sowie ``fess-crawler.log``.

Anwendungsbeispiele
======================

Produktkatalog
------------------

Parameter:

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

Skript:

::

    url="https://shop.example.com/product/" + product_id
    title=name
    content=description
    digest=category
    host="shop.example.com"
    site="shop.example.com"

Als Datei gespeicherte API-Antwort
--------------------------------------

Parameter:

::

    files=/var/data/response.json
    root_path=/data/items

Skript:

::

    url="https://example.com/item/" + id
    title=title
    content=body
    host="example.com"
    site="example.com"

Rekursive Verarbeitung eines Verzeichnisses
-----------------------------------------------

Parameter:

::

    directories=/var/data/exports
    recursive=true
    max_depth=3
    include_pattern=.*\.jsonl
    file_encoding=UTF-8

Erweiterte Skript-Beispiele
============================

Bedingte Verarbeitung
-----------------------

Jedes Feld wird als eigenständiger Ausdruck ausgewertet. Für bedingte Werte verwenden Sie den
ternären Operator:

::

    url=status == "published" ? "https://example.com/product/" + id : null
    title=status == "published" ? name : null
    content=status == "published" ? description : null
    price=status == "published" ? price : null

Array-Verknüpfung
-------------------

::

    url="https://example.com/article/" + id
    title=title
    content=content
    tags=tags != null ? java.lang.String.join(", ", tags) : ""
    categories=categories != null ? Java.from(categories).map(c => c.name).join(", ") : ""

.. note::

   Ein JSON-Array wird dem Skript als ``java.util.List`` übergeben, ein verschachteltes
   JSON-Objekt als ``java.util.Map`` - nicht als JavaScript-Array bzw. -Objekt. Die
   JavaScript-Array-Methoden existieren darauf daher nicht: ``tags.join(", ")`` schlägt mit
   ``TypeError: tags.join is not a function`` fehl und das Feld wird verworfen. Verwenden Sie
   ``java.lang.String.join()``, um eine Liste von Zeichenketten zu verketten, oder wandeln Sie
   die Liste mit ``Java.from()`` in ein JavaScript-Array um, wenn Sie ``map()`` und die übrigen
   Array-Methoden benötigen. Indexzugriff (``categories[0]``) und Eigenschaftszugriff auf ein
   verschachteltes Objekt (``.name``) stehen über die Java-Interoperabilität zur Verfügung und
   funktionieren wie angegeben.

Standardwerte festlegen
-------------------------

::

    url="https://example.com/item/" + id
    title=title || "Ohne Titel"
    content=description || summary || "Keine Beschreibung"
    price=price || 0

Datumsformatierung
--------------------

::

    url="https://example.com/post/" + id
    title=title
    content=body
    created=created_at
    last_modified=updated_at

Numerische Verarbeitung
-------------------------

::

    url="https://example.com/product/" + id
    title=name
    content=description
    price=parseFloat(price)
    stock=parseInt(stock_quantity, 10)

``parseFloat`` und ``parseInt`` liefern beide eine Gleitkommazahl, aus der OpenSearch ein
``float``-Feld anlegt. Definieren Sie ``price`` (``double``) und ``stock`` (``long``) vor dem ersten
Crawl im Index-Mapping, wie unter :ref:`search-custom-field-facet-sort-range` beschrieben.

Fehlerbehebung
================

Datei nicht gefunden
------------------------

**Symptom**: Im Protokoll wird ``... does not exist.``, ``... is not a file.`` oder
``... is skipped because its suffix is not one of ...`` ausgegeben

**Zu überprüfen**:

1. Überprüfen Sie, ob der Dateipfad korrekt ist
2. Überprüfen Sie, ob die Datei existiert
3. Überprüfen Sie, ob die Dateiendung mit ``file_suffixes`` (standardmäßig
   ``.json`` oder ``.jsonl``) übereinstimmt
4. Überprüfen Sie, ob der |Fess|-Ausführungsbenutzer über Leserechte verfügt

JSON-Analysefehler
----------------------

**Symptom**: Im Protokoll wird ``Failed to parse ...`` oder ``Failed to read ...``
ausgegeben, oder es wird eine Fehler-URL erfasst

**Zu überprüfen**:

1. Prüfen Sie, ob die Datei gültiges JSON enthält

   ::

       # Bei JSON-Lines-Format: prüfen, ob jede Zeile ein gültiges JSON-Objekt ist
       cat data.jsonl | jq -c .

       # Bei Array oder einzelnem Objekt
       jq . data.json

2. Überprüfen Sie, ob die Zeichenkodierung korrekt ist
3. Überprüfen Sie, ob die Datei nicht abgeschnitten ist
4. Überprüfen Sie, ob Kommentare enthalten sind (Kommentare sind im JSON-Standard
   nicht zulässig)

Keine Daten abrufbar
------------------------

**Symptom**: Das Crawling ist erfolgreich, die Anzahl beträgt jedoch 0

**Zu überprüfen**:

1. Wenn ``root_path`` angegeben ist, überprüfen Sie, ob der JSON Pointer mit der
   Struktur des Dokuments übereinstimmt (bei fehlender Übereinstimmung entsteht kein
   Fehler, sondern es werden 0 Datensätze erzeugt)
2. Überprüfen Sie, ob durch ``include_pattern``, ``exclude_pattern`` oder
   ``file_suffixes`` sämtliche Dateien ausgeschlossen wurden. In diesem Fall wird im
   Protokoll ``No sources to process`` ausgegeben
3. Überprüfen Sie die Skript-Einstellungen (ob Feldverweise ohne ``data.``-Präfix
   angegeben sind)
4. Überprüfen Sie die Feldnamen (einschließlich Groß-/Kleinschreibung)
5. Überprüfen Sie, ob ``url`` korrekt zusammengesetzt wird. Ist ``url`` leer,
   schlägt der jeweilige Datensatz fehl

Zeichenkodierungsprobleme
-----------------------------

**Symptom**: Die Zeichen im registrierten Dokument sind verstümmelt

Geben Sie bei ``file_encoding`` eine existierende, aber falsche Kodierung an, tritt
kein Fehler auf, und das Dokument wird mit verstümmelten Zeichen registriert.
Überprüfen Sie die tatsächliche Zeichenkodierung der Datei. Geben Sie einen nicht
existierenden Kodierungsnamen an, wird für jede Datei eine Fehler-URL erfasst.

Große JSON-Dateien
----------------------

**Symptom**: Speichermangel oder Zeitüberschreitung

Da die Datensätze einzeln eingelesen werden, wirkt sich die Gesamtgröße der Datei
nicht direkt auf den Speicherverbrauch aus. Probleme können jedoch auftreten, wenn
ein einzelner Datensatz extrem groß ist oder die Last bei der Indexierung sehr hoch
ist.

**Lösung**:

1. Teilen Sie die JSON-Datei in mehrere Dateien auf
2. Erhöhen Sie die Heap-Größe von |Fess|

Weiterführende Informationen
===============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-csv` - CSV-Konnektor
- :doc:`ds-database` - Datenbank-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- `JSON (JavaScript Object Notation) <https://www.json.org/>`_
- `JSON Lines <https://jsonlines.org/>`_
- `JSON Pointer (RFC 6901) <https://datatracker.ietf.org/doc/html/rfc6901>`_
- `jq - JSON processor <https://stedolan.github.io/jq/>`_
