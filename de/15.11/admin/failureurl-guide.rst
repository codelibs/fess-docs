===========
Fehler-URLs
===========

Übersicht
=========

Hier werden Fehler-URLs erläutert.
URLs, die beim Crawling nicht abgerufen werden konnten, werden aufgezeichnet und können als Fehler-URLs überprüft werden.

Fehler-URLs sind ein Verlauf. Wird die Ursache behoben und die URL anschließend erfolgreich gecrawlt, wird der Eintrag nicht automatisch gelöscht.
Nicht mehr benötigte Einträge löschen Sie in der Verwaltungsoberfläche (mit der Schaltfläche „Löschen“ auf der Detailseite oder der Schaltfläche „Alle löschen“ unter der Liste) oder über die Admin-API.

Verwaltung
==========

Anzeige
-------

Um die Übersichtsseite zur Überprüfung von Fehler-URLs zu öffnen, klicken Sie im linken Menü auf [Systeminformationen > Fehler-URL].

|image0|

Grenzen Sie die Liste mit dem Suchformular (URL, Fehleranzahl und Typ) und der Schaltfläche „Suchen“ ein; die Schaltfläche „Zurücksetzen“ löscht die Bedingungen.
Klicken Sie auf eine Zeile der Liste, um die Details anzuzeigen.
Klicken Sie unter der Liste auf die Schaltfläche „Alle löschen“, um alle Fehler-URLs zu löschen. Es wird ein Bestätigungsdialog angezeigt.

Angezeigte Spalten
------------------

Die Liste zeigt URL, Typ, MIME-Typ, HTTP-Status, Größe (Bytes) und letzte Zugriffszeit.

MIME-Typ, HTTP-Status und Größe werden nur aufgezeichnet, wenn der Crawler sie kannte; andernfalls bleiben sie leer.

- Aufgezeichnet bei: Verarbeitung nach dem Abruf des Dokuments fehlgeschlagen oder der Server hat einen HTTP-Status geliefert, der in ``crawler.failure.url.status.codes`` aufgeführt ist. Wird eine Datei oder Seite über der maximalen Größe vor dem Abruf abgelehnt (mit ``crawler.ignore.max.content.length.exception=false``), wird nur die Größe aufgezeichnet.
- Nicht aufgezeichnet bei: keine Antwort erhalten, etwa bei Zeitüberschreitung oder Verbindungsfehler, sowie bei Fehlern von Datenspeicher-Crawls. Ein Fehler bei der Textextraktion (z. B. bei einer nicht lesbaren PDF-Datei) wird mit dem Standardwert ``crawler.ignore.content.exception=true`` ebenfalls nicht aufgezeichnet: Das Dokument wird ohne Textkörper indiziert. Aufgezeichnet wird er nur, wenn dieser Schlüssel ``false`` ist. Eine vermutete Zip-Bombe wird ebenfalls nicht aufgezeichnet, solange auch ``crawler.ignore.zip.bomb.exception`` ``true`` ist (Standard): Sie wird mit den ersten 1.000.000 Zeichen ihres Textes indiziert, oder ohne Textkörper, wenn diese keinen Text enthalten. Ist dieser Schlüssel ``false``, wird sie als Fehler-URL aufgezeichnet und nicht indiziert. Eine Datei oder Seite über der maximalen Größe wird ohne Inhalt indiziert und nicht aufgezeichnet, solange ``crawler.ignore.max.content.length.exception`` ``true`` ist (Standard).
- Der HTTP-Status wird nur für ``http``-/``https``-URLs aufgezeichnet. Für Dateien, SMB und andere Protokolle bleibt er leer.
- Bei einer Fehler-URL, die vor |Fess| 15.10 aufgezeichnet wurde, bleiben diese Angaben leer, bis die URL erneut fehlschlägt.
- ``5xx`` in ``crawler.failure.url.status.codes`` kann nur |Fess| 15.10 und später lesen. 15.9 und früher können es nicht lesen und zeichnen jede Seite als Fehler-URL auf; entfernen Sie den Eintrag daher, bevor Sie zurückrollen (siehe :ref:`Rollback-Verfahren <upgrade-1510-rollback-5xx>`).

CSV-Download
------------

Mit der Schaltfläche [CSV herunterladen] in der Liste laden Sie die Fehler-URLs, die den im Suchformular eingegebenen Bedingungen (URL, Fehleranzahl und Typ) entsprechen, als CSV-Datei herunter. Der Dateiname lautet ``failureurl_yyyyMMddHHmmss.csv``.

- Die erste Zeile enthält die Spaltennamen in dieser Reihenfolge: ``url``, ``errorName``, ``errorCount``, ``lastAccessTime``, ``httpStatusCode``, ``mimeType`` und ``contentLength``. Das Protokoll (Stacktrace) ist nicht enthalten.
- Alle passenden Zeilen werden geschrieben, die mit der neuesten letzten Zugriffszeit zuerst. Die Seitenaufteilung gilt nicht, und die Zeilenzahl ist nicht begrenzt.
- ``lastAccessTime`` steht im ISO-8601-Format in UTC (z. B. ``2026-01-01T00:00:00.000Z``).
- Die Zeichenkodierung folgt „CSV-Dateikodierung“ unter [System > Allgemein]; eine UTF-8-Datei beginnt mit einer Byte-Order-Mark.
- Damit eine Tabellenkalkulation einen Wert nicht als Formel ausführt, wird einem Wert, der mit ``=``, ``+``, ``-``, ``@``, einem Tabulator oder einem Wagenrücklauf beginnt, ein ``'`` vorangestellt.

Fehler-URL-Details
==================

In den Fehler-URL-Details werden beim Crawling aufgetretene Ausnahmen aufgezeichnet.

|image1|

Detailinhalt
------------

ID
::

Die ID der Fehler-URL.

URL
:::

Die URL, bei der die Ausnahme aufgetreten ist.

Thread-Name
:::::::::::

Der Name des Threads, der den Crawl ausgeführt hat.
Kann beim Überprüfen von Protokolldateien verwendet werden.

Typ
:::

Der Typ der Ausnahme.

HTTP-Status
:::::::::::

Der HTTP-Status der Antwort für das Dokument. Wird nur für ``http``-/``https``-URLs aufgezeichnet, und nur wenn der Crawler ihn kannte.

MIME-Typ
::::::::

Der MIME-Typ des Dokuments. Wird nur aufgezeichnet, wenn der Crawler ihn kannte.

Größe (Bytes)
:::::::::::::

Die Größe des Dokuments. Wird nur aufgezeichnet, wenn der Crawler sie kannte.

Protokoll
:::::::::

Der Inhalt der Ausnahme.

Fehleranzahl
::::::::::::

Die Anzahl, wie oft diese Ausnahme aufgetreten ist.

Letzte Zugriffszeit
:::::::::::::::::::

Die Uhrzeit, zu der diese Ausnahme aufgetreten ist.

Klicken Sie auf der Detailseite auf die Schaltfläche „Löschen“, um die Fehler-URL zu löschen. Es wird ein Bestätigungsdialog angezeigt.


.. |image0| image:: ../../../resources/images/de/15.11/admin/failureurl-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/failureurl-2.png
