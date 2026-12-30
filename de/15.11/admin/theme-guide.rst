=====
Theme
=====

Übersicht
=========

Die Theme-Funktion verwaltet Themes – Pakete aus statischen Assets (HTML / CSS / JavaScript usw.), die das Erscheinungsbild des Suchbildschirms bestimmen. Themes werden als ZIP-Archiv hochgeladen und in das Theme-Verzeichnis auf dem Server entpackt (Standard: ``themes``, änderbar über ``theme.directory.path``). Im Stammverzeichnis jedes Themes muss sich das ``theme.yml``-Manifest mit den Theme-Metadaten befinden.

Der Suchbildschirm ist immer ein Theme. Ist kein Standardtheme festgelegt, verwendet |Fess| ``standard``, das mitgelieferte Theme. Das mitgelieferte Theme kann nicht gelöscht werden. Wenn Sie ein Theme namens ``standard`` installieren, ersetzt es das mitgelieferte, sodass sich der Standard-Suchbildschirm ohne ein neues |Fess|-Release aktualisieren lässt. Für eigene Änderungen kopieren Sie es unter einem neuen Namen (siehe :ref:`theme-customize-bundled`).

Bis 15.10 hieß das mitgelieferte Theme ``bootstrap``. ``theme.default=bootstrap``, ein virtueller Host-Key ``bootstrap`` und URLs unter ``/themes/bootstrap/`` wählen es weiterhin aus. Der Name ``bootstrap`` ist reserviert: Ein Theme mit diesem Namen kann weder hochgeladen noch installiert werden.

.. note::
   JSP-basierte Themes (``fess-theme-*``-JAR-Theme-Plugins) wurden in 15.9 entfernt. Verwenden Sie ein Theme, um das Aussehen zu ändern (siehe :ref:`upgrade-159-static-theme`).
   Für die hier beschriebenen Operationen ist die Rolle ``admin-theme`` erforderlich (für reinen Lesezugriff genügt die Rolle ``admin-theme-view``).

Ein Theme beziehen
==================

Die vom |Fess|-Projekt entwickelten Themes werden als ZIP-Archive unter
https://maven.codelibs.org/release/org/codelibs/fess/themes/ veröffentlicht, als
``<name>/<version>/<name>-<version>.zip`` mit einer ``.sha1``-Prüfsumme daneben.

Die Version eines Themes benennt die |Fess|-Linie, für die es gebaut ist: ``15.11.0`` ist ein Theme
für |Fess| 15.11, und ``minFessVersion`` sagt dasselbe. Ein Feld für eine Obergrenze gibt es nicht.
Ein veröffentlichtes Archiv ändert sich nie, eine Obergrenze ließe sich also nachträglich nicht
ergänzen, wenn ein Theme auf einem neueren |Fess| nicht mehr läuft. Es für diese Linie nicht zu
veröffentlichen sagt dasselbe -- zu dem Zeitpunkt, an dem man es weiß.

Es gibt drei Wege, eines zu installieren.

* Aus dem Repository auf dieser Seite installieren, wie unten unter `Aus dem Repository installieren`_
  beschrieben.
* ``bin/fess-setup install theme <name>`` lädt das für dieses |Fess| gebaute Theme herunter, prüft
  es gegen die veröffentlichte Prüfsumme und installiert es. Siehe :doc:`../install/fess-setup`.
* Das ZIP herunterladen und auf dieser Seite hochladen, wie unter `Theme hochladen`_ beschrieben.

Ein Theme lässt sich auch aus einem Checkout des Repositorys
`fess-themes <https://github.com/codelibs/fess-themes>`__ paketieren, was immer zu dem Quellstand
passt, den Sie vor sich haben; siehe :doc:`../dev/theme-development`.

Verwaltung
==========

Anzeige
-------

Um die Übersichtsseite der registrierten Themes zu öffnen, klicken Sie im linken Menü auf [System > Theme].

|image0|

Themenliste
-----------

Die Übersichtsseite zeigt alle im Theme-Verzeichnis registrierten Themes an. Folgende Spalten werden pro Eintrag angezeigt:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - Vorschaubild
     - Zeigt die Datei ``thumbnail.png`` im Theme-Verzeichnis an. Ist diese Datei nicht vorhanden, wird kein Bild angezeigt.
   * - Name
     - Name des Themes (entspricht dem Verzeichnisnamen des Themes). Durch Klicken wird die Detailseite geöffnet.
   * - Anzeigename
     - Der Wert ``displayName`` aus dem Manifest.
   * - Version
     - Der Wert ``version`` aus dem Manifest.
   * - Standard
     - Ein Häkchen wird angezeigt, wenn dieses Theme als Standardtheme festgelegt ist.
   * - Aktion
     - Zeigt eine Schaltfläche „Löschen“ zum Entfernen des Themes an (wird für das Standardtheme nicht angezeigt).

Tabelle: Spalten der Themenliste


Standardtheme festlegen
-----------------------

Wählen Sie im Dropdown-Menü [Standard-Theme] oben auf der Übersichtsseite ein Theme aus und klicken Sie auf die Schaltfläche [Festlegen], um das Standardtheme für den Suchbildschirm festzulegen. Wenn Sie [(kein Standard)] auswählen und bestätigen, wird die Standardtheme-Zuweisung aufgehoben, und das mitgelieferte Theme ``standard`` wird wieder verwendet. Nach dem Speichern werden die Theme-Informationen neu geladen und die Änderung tritt sofort in Kraft.



Aus dem Repository installieren
-------------------------------

Die Übersichtsseite installiert auch Themes, die im Theme-Repository veröffentlicht sind (``theme.repositories``, standardmäßig https://maven.codelibs.org/release/org/codelibs/fess/themes/ ).

Im Abschnitt „Theme installieren“ unterhalb der Liste wählen Sie das Theme und anschließend seine Version.

1. Wählen Sie das Theme im Dropdown-Menü [Name] aus und klicken Sie auf [Auswählen]. Die Seite zeigt dann den Namen des Themes und ein Dropdown-Menü [Version] an.
2. Wählen Sie die Version aus und klicken Sie auf [Installieren]. Die neueste stabile Version ist vorausgewählt; eine Vorabversion ist nur dann vorausgewählt, wenn das Theme keine stabile Version hat.

Kann der Index des Repositorys nicht gelesen werden oder ist kein Theme veröffentlicht, zeigt der Abschnitt stattdessen eine Meldung. Installieren Sie das Theme in diesem Fall, indem Sie seine ZIP-Datei hochladen (siehe `Theme hochladen`_).

Das ZIP wird aus dem Repository heruntergeladen, gegen seine veröffentlichte ``.sha1``-Prüfsumme geprüft und dann auf dieselbe Weise wie ein Upload installiert, sodass dieselben Prüfungen gelten. Legen Sie das Theme anschließend als Standard fest, um es zu verwenden.


Theme hochladen
---------------

Klicken Sie auf die Schaltfläche [Hochladen], um die Upload-Seite zu öffnen. Wählen Sie eine Theme-ZIP-Datei unter „Theme-ZIP-Datei“ aus und klicken Sie auf die Schaltfläche [Hochladen], um das Theme zu installieren.

|image1|

* Es können nur Archive im Format ``.zip`` hochgeladen werden.
* Die maximale Dateigröße des komprimierten Archivs beträgt standardmäßig 50 MB (``theme.upload.max.size``).
* Das ZIP-Archiv muss im Stammverzeichnis ein ``theme.yml``-Manifest enthalten.

Wenn bereits ein Theme mit demselben Namen vorhanden ist, wird es ersetzt. Das ersetzte Theme wird für einen festgelegten Zeitraum (Standard: 7 Tage, ``theme.upload.attic.retention.days``) als Sicherung aufbewahrt.

Falls das hochgeladene Archiv die Manifest-Validierung nicht besteht oder die Größe, Anzahl der Einträge oder das Komprimierungsverhältnis nach dem Entpacken die Servergrenzen überschreitet (Schutz vor Zip-Bomben), wird die Installation abgelehnt und eine Fehlermeldung angezeigt.


theme.yml-Manifest
------------------

Im Stammverzeichnis eines Themes muss die Datei ``theme.yml`` (YAML-Format) mit den Theme-Metadaten vorhanden sein. Folgende Felder können angegeben werden:

.. tabularcolumns:: |p{3cm}|p{2cm}|p{7cm}|
.. list-table::
   :header-rows: 1

   * - Feld
     - Pflichtfeld
     - Beschreibung
   * - ``apiVersion``
     - Pflichtfeld
     - Gibt ``fess.codelibs.org/v1`` an.
   * - ``kind``
     - Pflichtfeld
     - Gibt ``StaticTheme`` an.
   * - ``name``
     - Pflichtfeld
     - Name des Themes. Muss dem Muster ``^[a-z0-9][a-z0-9_-]{0,63}$`` entsprechen und mit dem Verzeichnisnamen des Themes übereinstimmen.
   * - ``displayName``
     - Pflichtfeld
     - Der auf der Oberfläche angezeigte Name (maximal 4096 Zeichen).
   * - ``version``
     - Pflichtfeld
     - Versionsnummer im SemVer-Format (Beispiel: ``1.0.0``).
   * - ``author``
     - Optional
     - Autor des Themes.
   * - ``description``
     - Optional
     - Beschreibung des Themes.
   * - ``license``
     - Optional
     - Lizenz des Themes.
   * - ``homepage``
     - Optional
     - Homepage-URL des Themes.
   * - ``minFessVersion``
     - Optional
     - Mindest-|Fess|-Version, die von diesem Theme unterstützt wird.
   * - ``supportedLocales``
     - Optional
     - Vom Theme unterstützte Sprachregionen.
   * - ``entry``
     - Optional
     - Einstiegspunktdatei des Themes (Standard: ``index.html``).
   * - ``spaFallback``
     - Optional
     - Veraltet und wird nicht mehr gelesen. Seit 15.9 wird für die Pfade des Suchbildschirms immer die Einstiegsdatei ausgeliefert.

Tabelle: Felder der theme.yml


Theme löschen
-------------

Ein Theme kann über die Schaltfläche „Löschen“ in der Übersichtsseite oder über die Schaltfläche [Löschen] auf der Detailseite entfernt werden. Das als Standardtheme festgelegte Theme kann nicht gelöscht werden. Heben Sie zuerst die Standardtheme-Zuweisung auf, bevor Sie das Theme löschen. Gelöschte Themes werden für einen festgelegten Zeitraum (Standard: 7 Tage, ``theme.upload.attic.retention.days``) als Sicherung aufbewahrt.


Neu laden
---------

Wenn das Theme-Verzeichnis direkt auf dem Server bearbeitet wurde, können Sie durch Klicken auf die Schaltfläche [Neu laden] die Theme-Informationen vom Datenträger neu in den Arbeitsspeicher laden.


Theme-Details
-------------

Durch Klicken auf einen Theme-Namen in der Übersichtsseite wird die Detailseite geöffnet. Auf der Detailseite können die Manifest-Inhalte eingesehen werden (Name, Anzeigename, Version, Standard-Flag, Zustand).


.. _theme-settings:

Theme-Einstellungen
-------------------

Manche Themes lassen sich durch übergebene Einstellungen im Verhalten anpassen. Tragen Sie die Einstellungen in der Verwaltungsoberfläche unter [System > Allgemein] auf der Registerkarte [System] im Feld „Theme-Einstellungen“ ein, eine ``key=value``-Angabe pro Zeile (siehe :doc:`general-guide`). |Fess| interpretiert sie nicht, sondern gibt sie als ``theme_settings`` in ``GET /api/v2/ui/config`` an das Theme weiter (siehe :doc:`../api/api-uiconfig`). Welche Schlüssel gelten und was ihre Werte bedeuten, legt jedes Theme selbst fest.

Die Werte sind für alle Benutzer der Suchoberfläche sichtbar. Geben Sie daher keine geheimen Daten wie Passwörter ein.

``filesearch.roots`` des Themes „File Search“
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Mit ``filesearch.roots`` legen Sie beim Theme „File Search“ (``filesearch``, ab Version 15.10.6) fest, welche Ordner auf der obersten Ebene des Ordnerbaums erscheinen. Ohne diese Einstellung beginnt der Baum bei den Quellen (Hosts). Erforderlich ist |Fess| 15.10 oder neuer.

::

    filesearch.roots=smb://server/share/Documents/|file:/data/docs/

- Der Wert ist eine Liste von URL-Präfixen, getrennt durch ``|``. Leerzeichen um einen Eintrag werden ignoriert; ein Leerzeichen innerhalb eines Eintrags gehört zur URL.
- Schreiben Sie jedes Präfix so, wie das Feld ``url`` eines Suchergebnisses es speichert: ``smb:``-URLs dekodiert (``smb://server/share/My Docs/``), ``file:``-URLs prozentkodiert (``file:/data/My%20Docs/``). Fehlt der abschließende ``/``, wird er ergänzt.
- Es werden höchstens 20 Wurzeln verwendet, und die prozentkodierten Wurzeln müssen zusammen in ein Größenlimit passen (bei Pfaden mit japanischen Zeichen weniger). Die Wurzeln werden in der geschriebenen Reihenfolge übernommen, der Rest wird ignoriert; nennen Sie die wichtigen daher zuerst. Eine Wurzel darf bis zu 500 Zeichen lang sein. Ein Eintrag, der keine URL ist, ein Steuerzeichen enthält oder innerhalb eines anderen Eintrags liegt, wird ebenfalls ignoriert.
- Die oberste Ebene des Baums besteht genau aus den angegebenen Ordnern in alphabetischer Reihenfolge. Ein Ordner ohne Dokument unter dem aktuellen Suchbegriff und den Filtern wird nicht angezeigt; ein falsch geschriebenes Präfix fällt daher als fehlender Ordner auf.
- Die Ordner ändern nur den Startpunkt des Baums. Sie sind keine Zugriffskontrolle: Suchbereich und sichtbare Dokumente bleiben gleich. Zur Einschränkung dienen Rollen (siehe :doc:`../config/security-role`).

Konfigurationseigenschaften
===========================

Die wichtigsten Einstellungen der Theme-Funktion können in ``fess_config.properties`` geändert werden.

.. tabularcolumns:: |p{6cm}|p{3cm}|p{5cm}|
.. list-table::
   :header-rows: 1

   * - Eigenschaft
     - Standardwert
     - Beschreibung
   * - ``theme.directory.path``
     - ``themes``
     - Verzeichnis zur Speicherung der Themes (relativer Pfad vom Servlet-Kontext oder absoluter Pfad).
   * - ``theme.upload.max.size``
     - ``52428800``
     - Maximale ZIP-Uploadgröße in Bytes (ca. 50 MB).
   * - ``theme.upload.max.extracted.size``
     - ``209715200``
     - Maximale Gesamtgröße nach dem Entpacken in Bytes (ca. 200 MB).
   * - ``theme.upload.max.entries``
     - ``1000``
     - Maximale Anzahl von Einträgen im ZIP-Archiv.
   * - ``theme.upload.max.compression.ratio``
     - ``100``
     - Maximales Komprimierungsverhältnis pro Eintrag.
   * - ``theme.upload.zip.ratio.max``
     - ``50``
     - Obergrenze des kumulierten Komprimierungsverhältnisses (Schutz vor Zip-Bomben).
   * - ``theme.upload.zip.ratio.check.threshold.bytes``
     - ``65536``
     - Komprimierte Bytegröße, ab der das kumulierte Komprimierungsverhältnis geprüft wird.
   * - ``theme.upload.attic.retention.days``
     - ``7``
     - Anzahl der Tage, für die Sicherungen ersetzter oder gelöschter Themes aufbewahrt werden.
   * - ``theme.repositories``
     - ``https://maven.codelibs.org/release/org/codelibs/fess/themes/``
     - Die Repository-URLs (kommagetrennt), aus denen Themes installiert werden.

Tabelle: Konfigurationseigenschaften der Theme-Funktion

.. |image0| image:: ../../../resources/images/de/15.11/admin/theme-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/theme-2.png
