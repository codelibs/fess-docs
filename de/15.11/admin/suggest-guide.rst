===============
Vorschlagswort
===============

Übersicht
=========

Die Vorschlagswortseite verwaltet Wörter, die in der Schlüsselwortvorschlagsfunktion angezeigt werden.

Verwaltung
==========

Anzeige
-------

Um die Vorschlagswort-Übersichtsseite zu öffnen, klicken Sie im linken Menü auf [Vorschlagen > Wort vorschlagen].

|image0|

Klicken Sie zum Löschen der Wörter eines Worttyps auf die Schaltfläche „Löschen“ des jeweiligen Worttyps. Es wird ein Bestätigungsdialog angezeigt.


Worttyp
:::::::

- Alle: Alle registrierten Wörter
- Dokument: Aus indizierten Dokumenten generierte Wörter
- Abfrage: Aus Suchprotokollen generierte Wörter

Anzahl der Wörter
:::::::::::::::::

Anzahl der registrierten Wörter

.. note::
   Das Löschen aller Wörter (Worttyp „Alle“) entfernt die zusätzlichen Wörter nicht aus den Vorschlägen: Sie werden direkt nach dem Löschen erneut aus der Konfiguration von „Wort erhöhen“ registriert. Um ein zusätzliches Wort nicht mehr vorzuschlagen, löschen Sie seine Konfiguration unter [Vorschlagen > Wort erhöhen] (siehe :doc:`elevateword-guide`).

Vorschlagskandidaten aus Dokumenten
===================================

Der Job „Suggest Indexer“ erstellt Vorschlagskandidaten aus den Wörtern der indizierten Dokumente. Mit 15.10 kommen zwei Schritte hinzu:

- Komposita: Eine Folge benachbarter Substantive (``新型コロナ``, ``健康診断``) wird als ein Kandidat hinzugefügt; sie wird anhand der Wortarten erkannt, die der japanische Analyzer liefert. Verwendet wird nur eine Folge von 2 bis ``fess.suggest.compound.max.tokens`` Token mit höchstens ``fess.suggest.compound.max.length`` Zeichen, und aus einer längeren Folge wird kein Teil erzeugt. Die Wörter der Folge bleiben weiterhin eigene Kandidaten. Ein Dokument in einer Sprache, deren Analyzer keine Wortarten liefert, erhält keine Komposita.
- Ausschluss von Fragmenten: Ein Wort, das nur aus dem kleinen tsu und dem Langvokalzeichen (``ッ``, ``ー``) besteht, ein Wort ohne Buchstaben oder Ziffer (ein Symbol, ein Emoji) und eine flektierte Form eines Adjektivs, die kein Wort ist (``なかっ``, ``大き``), werden nicht zu Kandidaten. In einem Dokument, dessen Sprache ``ja`` oder nicht festgelegt ist, gilt dies auch für einen einzelnen ASCII-Buchstaben oder eine einzelne Ziffer sowie für ein einzelnes Hiragana- oder Katakana-Zeichen. Die Kandidaten aus den Suchprotokollen werden nur nach den ersten beiden Regeln ausgeschlossen, sodass kurze Suchbegriffe wie ``ai`` und ``月`` erhalten bleiben.

Die folgenden Systemeigenschaften ändern dieses Verhalten.

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Eigenschaft
     - Standardwert
     - Beschreibung
   * - ``fess.suggest.compound.enabled``
     - ``true``
     - Erzeugt die Komposita. Jeder andere Wert als ``true`` (ohne Beachtung der Groß-/Kleinschreibung) deaktiviert dies.
   * - ``fess.suggest.compound.max.tokens``
     - ``5``
     - Die maximale Anzahl von Token eines Kompositums. Ein Wert kleiner als 2 oder ein Wert, der keine Zahl ist, fällt auf den Standardwert zurück.
   * - ``fess.suggest.compound.max.length``
     - ``20``
     - Die maximale Anzahl von Zeichen eines Kompositums. Ein Wert größer als 30 wird als 30 verwendet. Ein Wert von 0 oder kleiner oder ein Wert, der keine Zahl ist, fällt auf den Standardwert zurück.
   * - ``fess.suggest.compound.break.chars``
     - Die Klammern ``()[]{}<>`` sowie ihre Vollbreiten- und japanischen Formen (``（）［］｛｝＜＞〈〉《》「」『』【】〔〕``)
     - Die Zeichen, die ein Kompositum unterbrechen; jedes Zeichen des Werts ist eines davon. Ein Token, das eines davon enthält, wird nicht in ein Kompositum aufgenommen, und die Folge wird davor und danach getrennt. Der Wert ersetzt den Standardwert, statt ihn zu ergänzen. Ein leerer Wert bedeutet, dass es kein Trennzeichen gibt.
   * - ``fess.suggest.compound.break.tokens``
     - ``ら``
     - Die Oberflächenformen der Token, die ein Kompositum unterbrechen, durch Kommas getrennt (zum Beispiel ``ら,たち,等``). Ein Token, dessen Oberflächenform genau einer davon entspricht (mit Beachtung der Groß-/Kleinschreibung), wird wie ein Token mit einem Trennzeichen behandelt. Der Wert ersetzt den Standardwert. Ein leerer Wert bedeutet, dass es kein trennendes Token gibt.
   * - ``fess.suggest.fragment.filter.enabled``
     - ``true``
     - Schließt die oben beschriebenen Fragmente aus. ``false`` (jeder andere Wert als ``true``) deaktiviert alle Regeln außer der für die flektierten Adjektive, einschließlich der Regeln der nächsten beiden Eigenschaften. Die Symbole an beiden Enden eines Kompositums werden unabhängig von diesem Wert entfernt.
   * - ``fess.suggest.fragment.inflection.enabled``
     - ``true``
     - Schließt die flektierten Formen von Adjektiven aus, die keine Wörter sind (``なかっ``, ``大き``, ``難し``). Die Eigenschaft hängt nicht von ``fess.suggest.fragment.filter.enabled`` ab; jeder andere Wert als ``true`` deaktiviert sie.
   * - ``fess.suggest.fragment.latin.short.enabled``
     - ``false``
     - ``true`` schließt auch Wörter aus 2 ASCII-Buchstaben oder -Ziffern aus (``jp`` und auch ``ai``). Wird nur verwendet, solange ``fess.suggest.fragment.filter.enabled`` aktiviert ist.
   * - ``fess.suggest.fragment.single.han.enabled``
     - ``false``
     - ``true`` schließt auch ein einzelnes Han-Zeichen aus (``月``). Wird nur verwendet, solange ``fess.suggest.fragment.filter.enabled`` aktiviert ist.

Die Komposita und die flektierten Adjektive werden mit einer zusätzlichen Anfrage an den Analyzer für jeden Textabschnitt ermittelt. Die Anfrage entfällt nur, wenn sowohl ``fess.suggest.compound.enabled`` als auch ``fess.suggest.fragment.inflection.enabled`` deaktiviert sind.

Fügen Sie die Eigenschaften als JVM-Optionen zu ``FESS_JAVA_OPTS`` hinzu: in ``bin/fess.in.sh`` (unter Windows ``bin\fess.in.bat``) oder bei Docker in der Umgebungsvariablen ``FESS_JAVA_OPTS`` des Containers.

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.suggest.compound.max.length=15"

Die Eigenschaften werden beim Start von |Fess| gelesen. Starten Sie |Fess| nach einer Änderung neu und führen Sie den Job „Suggest Indexer“ aus, um die Vorschlagskandidaten zu aktualisieren. Sowohl die Webanwendung, die die Kandidaten aus den Suchprotokollen hinzufügt, als auch der Job „Suggest Indexer“, der als eigener Prozess läuft, lesen sie; |Fess| gibt die Optionen ``-Dfess.suggest.*`` der Webanwendung an diesen Prozess weiter.

Um die Kandidaten von 15.9 zurückzuerhalten, setzen Sie alle drei Optionen ``-Dfess.suggest.compound.enabled=false``, ``-Dfess.suggest.fragment.filter.enabled=false`` und ``-Dfess.suggest.fragment.inflection.enabled=false`` (siehe :ref:`upgrade-1510-suggest-candidates`).


.. |image0| image:: ../../../resources/images/de/15.11/admin/suggest-1.png

