===================
Datenspeicher-Crawl
===================

Übersicht
=========

Datenspeicher-Crawl registriert verschiedene Datenquellen jenseits von Websites und Dateien – etwa relationale Datenbanken (MySQL, PostgreSQL, Oracle) und CSV-Dateien – im Index von |Fess| für die Volltextsuche. Die unterstützten Datenquellen lassen sich durch Datenspeicher-Konnektor-Plugins erweitern.

Mit |Fess| können Sie Datenquellen wie Datenbanken oder CSV als Crawl-Ziele festlegen.
Hier wird die erforderliche Datenspeicherkonfiguration dafür erläutert.

.. note::

   ``DatabaseDataStore`` wird durch das Datenbank-Konnektor-Plugin (``fess-ds-db``) bereitgestellt, ``CsvDataStore`` / ``CsvListDataStore`` durch das CSV-Konnektor-Plugin (``fess-ds-csv``). Eine Übersicht der verfügbaren Konnektoren finden Sie unter :doc:`../config/datastore/ds-overview`.

Verwaltung
==========

Anzeige
-------

Um die Übersichtsseite für die Datenspeicherkonfiguration zu öffnen, klicken Sie im linken Menü auf [Crawler > Datenspeicher].

|image0|

Klicken Sie auf den Konfigurationsnamen, um ihn zu bearbeiten.

Konfiguration erstellen
-----------------------

Um die Datenspeicherkonfigurationsseite zu öffnen, klicken Sie auf die Schaltfläche „Neu erstellen“.

|image1|

Konfigurationsparameter
-----------------------

Name
::::

Geben Sie den Namen der Crawl-Konfiguration an.

Handler-Name
::::::::::::

Der Handler-Name zur Verarbeitung des Datenspeichers.

* DatabaseDataStore: Crawlt eine Datenbank
* CsvDataStore: Crawlt CSV/TSV-Dateien
* CsvListDataStore: Crawlt eine CSV-Datei, die Dateipfade zu indizierenden Dateien beschreibt

Die Auswahlliste für den Handler-Namen enthält nur die Handler der installierten Datenspeicher-Konnektor-Plugins (``fess-ds-*``).
Ist kein Plugin installiert, kann kein Handler ausgewählt werden.
Informationen zu weiteren Handlern finden Sie auf den Konnektor-Seiten, die in :doc:`../config/datastore/ds-overview` aufgeführt sind.
Beachten Sie, dass ``EsDataStore`` (das Plugin ``fess-ds-elasticsearch``) aus der Dokumentation früherer Versionen nach 15.6.0 nicht mehr veröffentlicht wurde und in 15.11 nicht verfügbar ist.

Parameter
:::::::::

Geben Sie Parameter für den Datenspeicher an.

Der Parameter ``script_type`` legt fest, mit welcher Skript-Engine das nachfolgende
Skript ausgewertet wird. Neue Konfigurationen sind mit ``script_type=javascript``
vorausgefüllt. Ist ``script_type`` nicht angegeben, wird das Skript als Groovy
ausgewertet.

Skript
::::::

Geben Sie an, in welchen Feldern die vom Datenspeicher abgerufenen Werte festgelegt werden sollen.
Ausdrücke werden in der Syntax der mit ``script_type`` ausgewählten Skript-Engine
geschrieben (standardmäßig JavaScript).

.. warning::

   Schreiben Sie unter JavaScript jede Zeile als reinen Ausdruck ohne abschließendes Semikolon.
   Eine Zeile, die sich nur als Block von Anweisungen parsen lässt — alles mit abschließendem
   Semikolon oder eine ``let`` / ``const``-Deklaration — wird zu ``null`` ausgewertet, sofern
   sie kein explizites ``return`` enthält, und ein Mapping, das zu ``null`` ausgewertet wird,
   setzt dieses Feld schlicht nicht. Es gibt weder einen Fehler noch eine Protokollzeile; das einzige
   Symptom ist ein still leer bleibendes Feld. Siehe :ref:`javascript-statement-null`
   (in :doc:`../config/scripting-javascript`).

Boost
:::::

Geben Sie den Boost-Wert für Dokumente an, die mit dieser Konfiguration gecrawlt werden.

Berechtigungen
::::::::::::::

Geben Sie die Berechtigung für diese Konfiguration an.
Um beispielsweise Suchergebnisse für Benutzer anzuzeigen, die zur Gruppe „developer“ gehören, geben Sie {group}developer an.
Für Benutzerebene geben Sie {user}Benutzername an, für Rollenebene {role}Rollenname und für Gruppenebene {group}Gruppenname.
Stellen Sie einem Eintrag ``(deny)`` voran, z. B. ``(deny){role}Rollenname``, um den Zugriff zu verweigern. Ab 15.10 werden beim Speichern folgende Einträge mit einem Fehler abgelehnt: Leerzeichen (auch ein Leerzeichen in Vollbreite oder ein geschütztes Leerzeichen) direkt nach ``(allow)`` / ``(deny)`` oder am Zeilenanfang vor ``{user}``, ``{group}`` oder ``{role}``; ``(deny)``, ``{role}`` und Ähnliches, das mit Zeichen in Vollbreite eingegeben wurde; sowie ein unsichtbares Zeichen (z. B. ein Zero-Width-Space oder eine Byte-Order-Mark) am Anfang eines Eintrags oder direkt nach ``(allow)`` / ``(deny)``. Wenn ein mit einer früheren Version gespeicherter Wert eine dieser Formen enthält, geben Sie ihn erneut ein. Einzelheiten finden Sie unter :doc:`../config/security-role`.

Virtuelle Hosts
:::::::::::::::

Geben Sie die Hostnamen der virtuellen Hosts an, einen pro Zeile.
Weitere Details finden Sie unter :doc:`Virtueller Host im Konfigurationshandbuch <../config/security-virtual-host>`.

Status
::::::

Geben Sie an, ob diese Crawl-Konfiguration verwendet werden soll.

Beschreibung
::::::::::::

Sie können eine Beschreibung eingeben.

Konfiguration löschen
---------------------

Klicken Sie auf den Konfigurationsnamen auf der Übersichtsseite und dann auf die Schaltfläche „Löschen“. Es wird ein Bestätigungsdialog angezeigt.
Klicken Sie auf die Schaltfläche „Löschen“, um die Konfiguration zu löschen.

.. note::

   Beim Löschen einer Konfiguration werden die Dokumente, die sie bereits im Index registriert hat, nicht gelöscht. Sie bleiben durchsuchbar, bis sie ablaufen. Ein Dokument läuft nach der Anzahl von Tagen ab, die unter „Alte Dokumente löschen“ in :doc:`general-guide` (``day.for.cleanup``, standardmäßig ``3``) angegeben ist, gerechnet ab dem Beginn des letzten Crawls, der es registriert oder aktualisiert hat; der Doc-Purger-Job entfernt es dann aus dem Index. Bei ``-1`` werden Dokumente, die ohne Ablaufzeit registriert wurden, auf diesem Weg nie entfernt.

   Um die Dokumente sofort zu entfernen, löschen Sie sie selbst aus dem Index. Suchen Sie auf dem Bildschirm „Suche“ (:doc:`searchlist-guide`) nach den Dokumenten der Konfiguration (zum Beispiel mit ``url:`` oder ``host:``), prüfen Sie die Treffer und klicken Sie auf die Schaltfläche „Alle mit dieser Abfrage löschen“. Dasselbe ist mit ``DELETE /api/admin/searchlist/query`` möglich (siehe :doc:`../api/admin/api-admin-searchlist`).

Beispiele
=========

DatabaseDataStore
-----------------

Hier wird das Datenbank-Crawling erläutert.

Als Beispiel wird eine Tabelle in der MySQL-Datenbank testdb wie folgt angenommen, auf die mit Benutzername hoge und Passwort fuga zugegriffen werden kann.

::

    CREATE TABLE doc (
        id BIGINT NOT NULL AUTO_INCREMENT,
        title VARCHAR(100) NOT NULL,
        content VARCHAR(255) NOT NULL,
        latitude VARCHAR(20),
        longitude VARCHAR(20),
        versionNo INTEGER NOT NULL,
        PRIMARY KEY (id)
    );

Hier fügen wir folgende Daten ein:

::

    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titel 1', 'Dies ist Inhalt 1.', '37.77493', ' -122.419416', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titel 2', 'Dies ist Inhalt 2.', '34.701909', '135.494977', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titel 3', 'Dies ist Inhalt 3.', '-33.868901', '151.207091', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titel 4', 'Dies ist Inhalt 4.', '51.500152', '-0.113736', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Titel 5', 'Dies ist Inhalt 5.', '35.681137', '139.766084', 1);

Parameter
:::::::::

Ein Beispiel für die Parameterkonfiguration ist wie folgt:

::

    driver=com.mysql.cj.jdbc.Driver
    url=jdbc:mysql://localhost:3306/testdb?useUnicode=true&characterEncoding=UTF-8
    username=hoge
    password=fuga
    sql=select * from doc

Parameter haben das Format „Schlüssel=Wert“. Die Schlüsselerklärungen sind wie folgt:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - driver
     - Treiberklassenname
   * - url
     - URL
   * - username
     - Benutzername für die Datenbankverbindung
   * - password
     - Passwort für die Datenbankverbindung
   * - sql
     - SQL-Anweisung zum Abrufen von Crawl-Zielen

Tabelle: Beispiel für DB-Konfigurationsparameter


Skript
::::::

Ein Beispiel für die Skriptkonfiguration ist wie folgt:

::

    url="http://SERVERNAME/" + id
    host="SERVERNAME"
    site="SERVERNAME"
    title=title
    content=content
    cache=content
    digest=content
    anchor=
    content_length=content.length()
    last_modified=new java.util.Date()
    location=latitude + "," + longitude
    latitude=latitude
    longitude=longitude

Parameter haben das Format „Schlüssel=Wert“. Die Schlüsselerklärungen sind wie folgt:

Die Werte werden in der Syntax der mit ``script_type`` ausgewählten Skript-Engine geschrieben.
Schließen Sie Zeichenketten in doppelte Anführungszeichen ein. Durch Zugriff auf den Datenbank-Spaltennamen wird der entsprechende Wert abgerufen.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - url
     - URL (Passen Sie sie an Ihre Umgebung an, um eine URL zu konfigurieren, über die auf die Daten zugegriffen werden kann)
   * - host
     - Hostname
   * - site
     - Site-Pfad
   * - title
     - Titel
   * - content
     - Dokumentinhalt (zu indizierender Text)
   * - cache
     - Dokument-Cache (nicht zu indizieren)
   * - digest
     - In Suchergebnissen angezeigter Digest-Teil
   * - anchor
     - Im Dokument enthaltene Links (normalerweise nicht erforderlich)
   * - content_length
     - Dokumentlänge
   * - last_modified
     - Letztes Änderungsdatum des Dokuments

Tabelle: Skriptkonfigurationsinhalt


Treiber
:::::::

Zum Verbinden mit der Datenbank ist ein Treiber erforderlich. Platzieren Sie die JAR-Datei in app/WEB-INF/lib.

CsvDataStore
------------

Hier wird das Crawling von CSV-Dateien erläutert.

Erstellen Sie beispielsweise eine test.csv-Datei im Verzeichnis /home/taro/csv mit folgendem Inhalt.
Die Dateikodierung sollte UTF-8 sein.

::

    1,Titel 1,Dies ist Test 1.
    2,Titel 2,Dies ist Test 2.
    3,Titel 3,Dies ist Test 3.
    4,Titel 4,Dies ist Test 4.
    5,Titel 5,Dies ist Test 5.
    6,Titel 6,Dies ist Test 6.
    7,Titel 7,Dies ist Test 7.
    8,Titel 8,Dies ist Test 8.
    9,Titel 9,Dies ist Test 9.


Parameter
:::::::::

Ein Beispiel für die Parameterkonfiguration ist wie folgt:

::

    directories=/home/taro/csv
    fileEncoding=UTF-8

Parameter haben das Format „Schlüssel=Wert“. Die Schlüsselerklärungen sind wie folgt:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - Verzeichnis mit CSV-Dateien (.csv oder .tsv)
   * - files
     - CSV-Dateien (bei direkter Angabe)
   * - fileEncoding
     - Kodierung der CSV-Datei
   * - separatorCharacter
     - Trennzeichen


Tabelle: Beispiel für CSV-Datei-Konfigurationsparameter


Skript
::::::

Ein Beispiel für die Skriptkonfiguration ist wie folgt:

::

    url="http://SERVERNAME/" + cell1
    host="SERVERNAME"
    site="SERVERNAME"
    title=cell2
    content=cell3
    cache=cell3
    digest=cell3
    anchor=
    content_length=cell3.length()
    last_modified=new java.util.Date()

Parameter haben das Format „Schlüssel=Wert“.
Die Schlüssel sind dieselben wie beim Datenbank-Crawling.
Daten in CSV-Dateien werden in cell[Nummer] gespeichert (Nummern beginnen bei 1).
Wenn keine Daten in einer CSV-Zelle vorhanden sind, kann der Wert null sein.

CsvListDataStore
----------------

Wird zum Crawling großer Dateimengen verwendet.
Durch Platzieren einer CSV-Datei mit Pfaden zu aktualisierten Dateien und Crawling nur der angegebenen Pfade kann die Crawl-Ausführungszeit verkürzt werden.

Das Format zum Beschreiben von Pfaden ist wie folgt:

::

    [Aktion]<Trennzeichen>[Pfad]

Geben Sie eine der folgenden Aktionen an:

* create: Datei wurde erstellt
* modify: Datei wurde aktualisiert
* delete: Datei wurde gelöscht

Erstellen Sie beispielsweise eine test.csv-Datei im Verzeichnis /home/taro/csv mit folgendem Inhalt.
Die Dateikodierung sollte UTF-8 sein.

Pfade werden in derselben Notation wie bei der Angabe von Crawl-Zielpfaden beim Datei-Crawling beschrieben.
Geben Sie wie folgt „``file:/[Pfad]``“ oder „``smb://[Pfad]``“ an:

::

    modify,smb://servername/data/testfile1.txt
    modify,smb://servername/data/testfile2.txt
    modify,smb://servername/data/testfile3.txt
    modify,smb://servername/data/testfile4.txt
    modify,smb://servername/data/testfile5.txt
    modify,smb://servername/data/testfile6.txt
    modify,smb://servername/data/testfile7.txt
    modify,smb://servername/data/testfile8.txt
    modify,smb://servername/data/testfile9.txt
    modify,smb://servername/data/testfile10.txt


Parameter
:::::::::

Ein Beispiel für die Parameterkonfiguration ist wie folgt:

::

    directories=/home/taro/csv
    fileEncoding=UTF-8

Parameter haben das Format „Schlüssel=Wert“. Die Schlüsselerklärungen sind wie folgt:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - Verzeichnis mit CSV-Dateien (.csv oder .tsv)
   * - fileEncoding
     - Kodierung der CSV-Datei
   * - separatorCharacter
     - Trennzeichen


Tabelle: Beispiel für CSV-Datei-Konfigurationsparameter


Skript
::::::

Ein Beispiel für die Skriptkonfiguration ist wie folgt:

::

    event_type=cell1
    url=cell2

Parameter haben das Format „Schlüssel=Wert“.
Die Schlüssel sind dieselben wie beim Datenbank-Crawling.

Wenn für das Crawl-Ziel eine Authentifizierung erforderlich ist, müssen auch folgende Einstellungen konfiguriert werden:

::

    crawler.file.auth=example
    crawler.file.auth.example.scheme=SAMBA
    crawler.file.auth.example.username=username
    crawler.file.auth.example.password=password

Verwandte Seiten
================

- :doc:`../config/datastore/index`
- :doc:`../config/datastore/ds-database`
- :doc:`../config/datastore/ds-overview`
- :doc:`../config/crawler-basic`

.. |image0| image:: ../../../resources/images/de/15.11/admin/dataconfig-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/dataconfig-2.png
