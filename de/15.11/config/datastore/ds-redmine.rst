==================================
Redmine-Konnektor
==================================

Übersicht
=========

Der Redmine-Konnektor bietet die Funktionalität, Tickets und Wiki-Seiten von Redmine-Projekten abzurufen und im |Fess|-Index zu registrieren. Er authentifiziert sich mit einem API-Schlüssel der REST-API. Jedes Dokument kann so eingeschränkt werden, dass nur Mitglieder, die es im zugehörigen Projekt ansehen können, danach suchen können (siehe „Berechtigungen“ weiter unten).

Für diese Funktion ist das Plugin ``fess-ds-redmine`` erforderlich.

.. note::

   Dieses Plugin ist neu und als experimentell (Experimental) eingestuft. Parameter und Verhalten können sich künftig ändern. Bitte senden Sie Problemberichte und Funktionswünsche an die `GitHub Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__ des Repositories.

Unterstützte Inhalte
====================

- Tickets (Thema, Beschreibung, Kommentare). Private Kommentare werden nicht indexiert
- Wiki-Seiten (der aktuelle Text wird unverändert indexiert. Makros wie ``{{include}}`` werden nicht expandiert)

Berücksichtigt werden Projekte, in denen das Modul für die Ticket-Verfolgung oder das Wiki-Modul aktiviert ist. Auch geschlossene Projekte werden indexiert, archivierte Projekte dagegen nicht.

Jeder Crawl ist ein vollständiger Crawl.

Voraussetzungen
===============

1. |Fess| 15.11 oder höher ist erforderlich
2. Die Installation des Plugins ist erforderlich
3. Die REST-API von Redmine muss aktiviert sein, und der API-Schlüssel eines Administrators muss bereitgestellt werden

Plugin-Installation
-------------------

Installieren Sie über die Verwaltungsoberfläche unter „System“ -> „Plugin“ oder führen Sie ``bin/fess-setup install plugin fess-ds-redmine`` aus und starten Sie |Fess| neu. Weitere Details finden Sie unter :doc:`../../admin/plugin-guide`.

Einrichtung in Redmine
----------------------

1. Aktivieren Sie unter „Administration“ -> „Konfiguration“ -> „API“ die REST-API.
2. Rufen Sie den API-Schlüssel auf der Kontoseite eines Administrators ab.

.. warning::

   Der API-Schlüssel eines Administrators besitzt sämtliche Berechtigungen des Administrators, einschließlich Schreibzugriff. Dieses Plugin führt ausschließlich Lesezugriffe aus.

``api_key`` wird beim Speichern verschlüsselt und nicht an das Skript übergeben.

Konfiguration
=============

Konfigurieren Sie über die Verwaltungsoberfläche unter „Crawler“ -> „Datenspeicher“ -> „Neu erstellen“.

Grundeinstellungen
------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Einstellung
     - Beispielwert
   * - Name
     - Company Redmine
   * - Handler-Name
     - RedmineDataStore
   * - Berechtigungen
     - (Bei Verwendung von ``role=redmine.roles`` leer lassen; siehe „Berechtigungen“)
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

::

    url=https://redmine.example.com
    api_key=****************************************
    user_name=login

Parameterliste
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``url``
     - Ja
     - URL von Redmine (``http`` oder ``https``). Bei Betrieb unter einem Unterpfad geben Sie auch den Unterpfad an. Dient auch als Basis für die URLs der Dokumente
   * - ``api_key``
     - Ja
     - API-Schlüssel eines Administrators
   * - ``projects``
     - Nein
     - Kommagetrennte Liste von Projektkennungen. Ist sie leer, werden alle nicht archivierten Projekte gecrawlt. Unterprojekte sind nicht automatisch enthalten und müssen einzeln angegeben werden
   * - ``content``
     - Nein
     - Kommagetrennte Liste aus ``issues`` und ``wiki`` (Standard: ``issues,wiki``)
   * - ``user_name``
     - Bedingt
     - Art des Namens, der dem |Fess|-Benutzernamen entspricht. ``login`` oder ``mail``. Erforderlich, wenn das Skript ``redmine.roles`` verwendet
   * - ``default_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``redmine.roles`` hinzugefügt werden (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``redmine.roles`` öffentlicher Projekte hinzugefügt werden
   * - ``max_retry_count``
     - Nein
     - Anzahl der Wiederholungen bei HTTP 429, 5xx und Verbindungsfehlern (Standard: ``3``)
   * - ``connection_timeout``
     - Nein
     - Verbindungs-Timeout (Millisekunden, Standard: ``10000``)
   * - ``read_timeout``
     - Nein
     - Lese-Timeout (Millisekunden, Standard: ``30000``)

.. note::

   Bei ungültigen Angaben für ``url``, ``api_key``, ``content``, ``projects``, ``user_name``, Zahlenwerte oder Berechtigungen schlägt der Crawl fehl.

Skript-Einstellungen
--------------------

::

    url=redmine.url
    title=redmine.title
    content=redmine.content
    digest=redmine.content
    last_modified=redmine.updated
    role=redmine.roles

Verfügbare Felder
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Feld
     - Typen
     - Beschreibung
   * - ``redmine.type``
     - alle
     - ``issue`` oder ``wiki``
   * - ``redmine.project``
     - alle
     - Projektkennung
   * - ``redmine.url``
     - alle
     - URL der Seite in Redmine
   * - ``redmine.title``
     - alle
     - Thema des Tickets oder Titel der Wiki-Seite
   * - ``redmine.content``
     - alle
     - Bei Tickets die Beschreibung und die Kommentare, bei Wiki-Seiten der Wiki-Text
   * - ``redmine.author``
     - alle
     - Name des Autors
   * - ``redmine.created``, ``redmine.updated``
     - alle
     - Erstellungs- und Änderungsdatum
   * - ``redmine.number``, ``redmine.tracker``, ``redmine.state``
     - Ticket
     - Ticketnummer, Name des Trackers, Name des Status
   * - ``redmine.roles``
     - alle
     - Suchrollen (siehe „Berechtigungen“). Werden nur gesetzt, wenn das Skript darauf verweist

Berechtigungen
==============

Zusammenhang zwischen dem Feld „Berechtigungen“ und dem Skript
--------------------------------------------------------------

- Enthält das Skript keine Zeile ``role=``, bestehen die Rollen eines Dokuments nur aus dem Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration. Die Mitglieder werden nicht abgerufen, ``user_name`` ist nicht erforderlich, und ``default_permissions`` und ``public_permissions`` haben keine Wirkung. Auch private Tickets können von den im Feld „Berechtigungen“ angegebenen Benutzern durchsucht werden.
- Ist ``role=redmine.roles`` angegeben, werden die Rollen eines Dokuments durch den Wert von ``redmine.roles`` ersetzt. Da der Konnektor den Wert des Felds „Berechtigungen“ in ``redmine.roles`` aufnimmt, gilt der Wert des Felds „Berechtigungen“ weiterhin.
- Ein Dokument ohne eine einzige Rolle wird bei der Suche nicht gefunden.

``redmine.roles`` enthält Folgendes:

- die Benutzer unter den Mitgliedern des Projekts des Dokuments, denen ihre Rolle das Ansehen erlaubt
- den Wert von ``default_permissions``
- den Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration
- bei öffentlichen Projekten den Wert von ``public_permissions`` (siehe unten)

Rollen für Gruppen gibt es nicht.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Dokument
     - Mitglieder, die eine Rolle erhalten
   * - Wiki-Seiten
     - Mitglieder mit einer Rolle, die die Berechtigung „Wiki ansehen“ besitzt
   * - Tickets
     - Mitglieder mit einer Rolle, die die Berechtigung „Tickets anzeigen“ besitzt, und auf die eine der folgenden Bedingungen zutrifft: Die Ticket-Sichtbarkeit der Rolle ist „Alle Tickets“. Die Sichtbarkeit ist „Alle öffentlichen Tickets“, und das Ticket ist nicht privat. Das Mitglied selbst ist der Autor des Tickets oder ihm zugewiesen. Das Ticket ist einer Gruppe zugewiesen, der das Mitglied angehört

Gesperrte Benutzer erhalten keine Rolle.

.. warning::

   Wenn Sie ``redmine.roles`` verwenden, entfernen Sie ``{role}guest`` aus dem Feld „Berechtigungen“. Die Seite zum Neuerstellen füllt dieses Feld vorab mit ``{role}guest`` aus (der Rolle, die anonyme, nicht angemeldete Suchende erhalten). Bleibt es stehen, wird es zu ``redmine.roles`` hinzugefügt, und auch private Inhalte einschließlich privater Tickets können ohne Anmeldung durchsucht werden. Befindet sich eine Gastrolle im Feld „Berechtigungen“ oder in ``default_permissions``, gibt der Konnektor bei jedem Crawl eine Warnung im Protokoll aus.

Zuordnung der Benutzernamen
---------------------------

``user_name`` legt fest, welcher Name eines Redmine-Benutzers mit dem |Fess|-Benutzernamen übereinstimmt.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Verwendeter Name
     - Hinweise
   * - ``mail``
     - E-Mail-Adresse des Kontos
     - Für Umgebungen, in denen die |Fess|-Benutzernamen E-Mail-Adressen sind
   * - ``login``
     - Anmeldename (Login-ID) in Redmine
     - Verwenden Sie diesen Wert nur in Umgebungen, in denen die Konten von Redmine und |Fess| aus demselben Verzeichnis vergeben werden. In einem Redmine, das die Selbstregistrierung von Benutzern erlaubt, kann jeder seinen Anmeldenamen selbst wählen, sodass er mit dem Namen einer anderen Person in |Fess| übereinstimmen kann

Die Namen werden so verwendet, wie Redmine sie zurückgibt. Da |Fess| Rollen unter Beachtung der Groß-/Kleinschreibung vergleicht, muss der Name einschließlich der Groß-/Kleinschreibung mit dem |Fess|-Benutzernamen übereinstimmen. Benutzer mit einem Namen, der nicht zu einer Rolle werden kann (etwa der Name des Gastbenutzers oder ein Name mit Backslash), werden ausgeschlossen und im Protokoll ausgegeben.

Öffentliche Projekte
--------------------

Wenn ``public_permissions`` nicht angegeben ist, benennt ``redmine.roles`` auch bei öffentlichen Projekten nur dieselben Personen wie bei nicht öffentlichen Projekten. Mit der Angabe entscheiden Sie selbst, dass alle angegebenen Empfänger die Tickets und das Wiki öffentlicher Projekte ansehen dürfen. Der Konnektor prüft nicht, was die Redmine-Rollen „Nichtmitglied“ und „Anonym“ erlauben. ``public_permissions`` wird weder privaten Tickets noch Projekten hinzugefügt, bei denen die Gruppe „Nichtmitglied“ oder „Anonym“ Mitglied ist. Berechtigungen, die nur für öffentliche Projekte vergeben werden sollen, geben Sie hier und nicht in ``default_permissions`` an.

``{role}guest`` gilt nur für anonyme Suchen; angemeldete |Fess|-Benutzer haben keine Gastrolle. Um öffentliche Projekte auch angemeldeten Benutzern anzuzeigen, fügen Sie eine Berechtigung hinzu, die alle besitzen (z. B. ``{role}guest,{group}staff``).

Gelöschte Inhalte und entzogene Zugriffsrechte
==============================================

Wenn das Skript ``redmine.roles`` verwendet, gilt ``keep_expires_docs=false``, sofern in der Datenspeicher-Konfiguration nichts anderes angegeben ist. Ist der Crawl erfolgreich, werden die Dokumente gelöscht, die bei diesem Crawl nicht gelesen wurden. Auch alte Dokumente mit den Rollen von Benutzern, denen die Zugriffsrechte entzogen wurden, werden gelöscht.

Wird ``redmine.roles`` nicht verwendet, gilt das Standardverhalten von |Fess|: In Redmine gelöschte Inhalte bleiben durchsuchbar, bis die Gültigkeitsdauer des Dokuments abläuft („Alte Dokumente löschen“ in den allgemeinen Einstellungen, standardmäßig 3 Tage).

.. warning::

   Solange der Crawl fehlschlägt, werden alte Dokumente nicht gelöscht und bleiben bis zum Ablauf ihrer Gültigkeitsdauer durchsuchbar. Das gilt auch für Dokumente mit entzogenen Zugriffsrechten. Überwachen Sie „Systeminformationen“ -> „Fehler-URL“.

Fehlerbehandlung
================

- Schlägt das Lesen eines Projekts, einer Liste, der Mitglieder, eines Tickets oder einer Wiki-Seite fehl, wird die Verarbeitung dieses Projekts abgebrochen und mit dem nächsten Projekt fortgefahren. Konnte ein Dokument nicht indexiert werden, wird mit dem nächsten Dokument fortgefahren.
- Gibt es auch nur einen Fehler, wird der Crawl am Ende als fehlgeschlagen gewertet, und die Dokumente früherer Crawls werden nicht gelöscht. Der Status des Crawler-Jobs selbst bleibt ``ok``; prüfen Sie daher „Systeminformationen“ -> „Fehler-URL“ und das Crawler-Protokoll.
- HTTP 429 und 5xx sowie Verbindungsfehler werden bis zu ``max_retry_count`` Mal wiederholt. Ist der Header ``Retry-After`` vorhanden, wird entsprechend lange gewartet (höchstens 600 Sekunden).

Einschränkungen
===============

- Die Tracker-Einschränkungen der Rollen werden nicht angewendet. Eine Rolle, die nur die Tickets bestimmter Tracker anzeigt, wird so behandelt, als zeige sie die Tickets aller Tracker an (weil die REST-API diese Einschränkung nicht zurückgibt). Indexieren Sie betroffene Projekte nicht.
- In öffentlichen Projekten werden Dokumente auch Mitgliedern mit einer Rolle angezeigt, die weniger sehen darf als „Nichtmitglied“, wenn ``public_permissions`` eine Berechtigung angibt, die dieses Mitglied besitzt.
- Die folgenden Personen können Inhalte in Redmine ansehen, aber nicht durchsuchen: Administratoren, die keine Mitglieder sind (verwenden Sie ``default_permissions``), Nichtmitglieder, die ein Ticket als Autor oder Zugewiesene ansehen können, sowie Personen, die ein Projekt über die Mitgliedschaftseinstellung von „Nichtmitglied“ oder „Anonym“ ansehen können.
- Benutzerdefinierte Felder, Anhänge, Foren, News, Dokumente, Dateien und der Verlauf von Wiki-Seiten werden nicht indexiert.
- Es gibt kein inkrementelles Crawling. Für jedes Ticket und jede Wiki-Seite ist eine Anfrage erforderlich.
- Wird ein Ticket gelöscht, während die Liste gelesen wird, kann ein anderes Ticket bis zum nächsten Crawl übersprungen werden. Wird es vor dem Lesen gelöscht, schlägt dieser Crawl fehl.

Fehlerbehebung
==============

Der Crawl schlägt fehl
----------------------

1. Prüfen Sie, ob die REST-API von Redmine aktiviert ist und ``api_key`` der eines Administrators ist
2. Prüfen Sie, ob ``url`` die endgültige URL ist, die nicht weitergeleitet wird. Der Konnektor folgt HTTP-Weiterleitungen nicht
3. Prüfen Sie, ob in ``projects`` Kennungen und nicht Projektnamen angegeben sind und ob keine archivierten Projekte angegeben sind

Dokumente erscheinen nicht in den Suchergebnissen
-------------------------------------------------

1. Wenn das Skript ``role=redmine.roles`` enthält, prüfen Sie, ob der |Fess|-Benutzername mit dem durch ``user_name`` bestimmten Namen (einschließlich Groß-/Kleinschreibung) übereinstimmt
2. Prüfen Sie, ob die Rolle des Projektmitglieds das Ansehen erlaubt
3. Wenn es keine Zeile ``role=`` gibt, prüfen Sie, ob das Feld „Berechtigungen“ leer ist

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- :doc:`../../admin/failureurl-guide` - Fehler-URLs
- :doc:`../../admin/plugin-guide` - Leitfaden zur Plugin-Verwaltung
- `fess-ds-redmine <https://github.com/codelibs/fess-ds-redmine>`__
