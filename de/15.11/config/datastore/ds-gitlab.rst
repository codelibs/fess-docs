==================================
GitLab-Konnektor
==================================

Übersicht
=========

Der GitLab-Konnektor bietet die Funktionalität, Issues, Merge Requests, Textdateien und Wiki-Seiten von Projekten aus einem selbstverwalteten (Self-Managed) GitLab abzurufen und im |Fess|-Index zu registrieren. Er authentifiziert sich mit einem Zugriffstoken. Jedes Dokument kann so eingeschränkt werden, dass nur Mitglieder, die es im zugehörigen Projekt ansehen können, danach suchen können (siehe „Berechtigungen“ weiter unten).

Für diese Funktion ist das Plugin ``fess-ds-gitlab`` erforderlich.

.. note::

   Dieses Plugin ist neu und als experimentell (Experimental) eingestuft. Parameter und Verhalten können sich künftig ändern. Bitte senden Sie Problemberichte und Funktionswünsche an die `GitHub Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__ des Repositories.

Unterstützte Inhalte
====================

- Issues, Incidents und Tasks (einschließlich Beschreibung und Kommentaren)
- Merge Requests (einschließlich Beschreibung und Kommentaren)
- Textdateien des Standard-Branches (die Dateiendungen werden mit ``file_suffixes`` angegeben)
- Wiki-Seiten von Projekten

In einem Projekt deaktivierte Funktionen werden nicht gelesen. Auch archivierte Projekte werden indexiert. Vertrauliche Issues, interne Notizen, Systemnotizen (etwa „Titel geändert“) und Inhalte, die von gesperrten (banned) Benutzern verfasst wurden, werden nicht indexiert.

Jeder Crawl ist ein vollständiger Crawl.

Voraussetzungen
===============

1. |Fess| 15.11 oder höher ist erforderlich
2. Die Installation des Plugins ist erforderlich
3. Ein GitLab-Zugriffstoken ist erforderlich

Plugin-Installation
-------------------

Installieren Sie über die Verwaltungsoberfläche unter „System“ -> „Plugin“ oder führen Sie ``bin/fess-setup install plugin fess-ds-gitlab`` aus und starten Sie |Fess| neu. Weitere Details finden Sie unter :doc:`../../admin/plugin-guide`.

Einrichtung in GitLab
---------------------

Erstellen Sie ein Zugriffstoken mit dem Scope ``read_api``. Die E-Mail-Adressen der Benutzer werden nur für Administrator-Tokens zurückgegeben; für ``user_name=email`` ist daher ein Administrator-Token erforderlich. Wenn Sie in einer Umgebung mit aktiviertem Admin Mode ein Administrator-Token verwenden, ist außerdem der Scope ``admin_mode`` erforderlich.

.. warning::

   Das Token kann alle Inhalte lesen, auf die sein Eigentümer zugreifen kann.

Wird ``user_name=email`` nicht verwendet, funktioniert auch ein anderes Konto, das in allen zu crawlenden Projekten mindestens Reporter ist. Geben Sie in diesem Fall die Ziele in ``projects`` an. Kann das Token die Issues eines Projekts nicht lesen, schlägt der Crawl fehl.

``token`` wird beim Speichern verschlüsselt und nicht an das Skript übergeben.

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
     - Company GitLab
   * - Handler-Name
     - GitLabDataStore
   * - Berechtigungen
     - (Bei Verwendung von ``role=gitlab.roles`` leer lassen; siehe „Berechtigungen“)
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

::

    url=https://gitlab.example.com
    token=glpat-********************
    user_name=username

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
     - URL von GitLab (``http`` oder ``https``). Bei Betrieb unter einem Unterpfad geben Sie auch den Unterpfad an
   * - ``token``
     - Ja
     - Zugriffstoken
   * - ``projects``
     - Nein
     - Kommagetrennte Liste vollständiger Projektpfade wie ``group/subgroup/project``. Ist sie leer, werden alle Projekte gecrawlt, die mit dem Token aufgelistet werden können. Bei einem Token ohne Administratorrechte gehören dazu auch öffentliche und interne Projekte, in denen das Konto kein Mitglied ist
   * - ``content``
     - Nein
     - Kommagetrennte Liste aus ``issues``, ``merge_requests``, ``files`` und ``wiki`` (Standard: alle)
   * - ``file_suffixes``
     - Nein
     - Kommagetrennte Liste der Dateiendungen der zu indexierenden Dateien (Groß-/Kleinschreibung wird nicht unterschieden. Standard: ``.md,.markdown,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - Nein
     - Dateien, die größer als diese Anzahl Bytes sind, werden übersprungen (Standard: ``10485760``)
   * - ``user_name``
     - Bedingt
     - Art des Namens, der dem |Fess|-Benutzernamen entspricht. ``username`` oder ``email``. Erforderlich, wenn das Skript ``gitlab.roles`` verwendet
   * - ``default_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``gitlab.roles`` hinzugefügt werden (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``gitlab.roles`` derjenigen Inhalte öffentlicher Projekte hinzugefügt werden, die jeder ansehen kann
   * - ``internal_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``gitlab.roles`` derjenigen Inhalte interner (internal) Projekte hinzugefügt werden, die alle angemeldeten Benutzer ansehen können. Gastrollen können nicht angegeben werden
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

   Bei ungültigen Angaben für ``url``, ``token``, ``content``, ``projects``, ``user_name``, Zahlenwerte oder Berechtigungen schlägt der Crawl fehl.

Skript-Einstellungen
--------------------

::

    url=gitlab.url
    title=gitlab.title
    content=gitlab.content
    digest=gitlab.content
    last_modified=gitlab.updated
    role=gitlab.roles

Verfügbare Felder
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Feld
     - Typen
     - Beschreibung
   * - ``gitlab.type``
     - alle
     - ``issue``, ``merge_request``, ``file`` oder ``wiki``
   * - ``gitlab.project``
     - alle
     - Vollständiger Pfad des Projekts
   * - ``gitlab.url``
     - alle
     - URL der Seite in GitLab
   * - ``gitlab.title``
     - alle
     - Bei Issues, Merge Requests und Wiki-Seiten der Titel, bei Dateien der Pfad
   * - ``gitlab.content``
     - alle
     - Beschreibung und Kommentare, Dateiinhalt oder Wiki-Text
   * - ``gitlab.path``
     - Datei
     - Pfad im Repository
   * - ``gitlab.number``, ``gitlab.author``, ``gitlab.labels``, ``gitlab.state``
     - Issue, Merge Request
     - Nummer innerhalb des Projekts, Benutzername des Autors, Liste der Label-Namen, Status
   * - ``gitlab.created``, ``gitlab.updated``
     - Issue, Merge Request
     - Erstellungs- und Änderungsdatum. Bei Dateien und Wiki-Seiten ohne Wert
   * - ``gitlab.roles``
     - alle
     - Suchrollen (siehe „Berechtigungen“). Werden nur gesetzt, wenn das Skript darauf verweist

Berechtigungen
==============

Zusammenhang zwischen dem Feld „Berechtigungen“ und dem Skript
--------------------------------------------------------------

- Enthält das Skript keine Zeile ``role=``, bestehen die Rollen eines Dokuments nur aus dem Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration. Die Mitglieder werden nicht abgerufen, ``user_name`` ist nicht erforderlich, und ``default_permissions``, ``public_permissions`` und ``internal_permissions`` haben keine Wirkung. Auch die Inhalte privater Projekte können von den im Feld „Berechtigungen“ angegebenen Benutzern durchsucht werden.
- Ist ``role=gitlab.roles`` angegeben, werden die Rollen eines Dokuments durch den Wert von ``gitlab.roles`` ersetzt. Da der Konnektor den Wert des Felds „Berechtigungen“ in ``gitlab.roles`` aufnimmt, gilt der Wert des Felds „Berechtigungen“ weiterhin.
- Ein Dokument ohne eine einzige Rolle wird bei der Suche nicht gefunden.

``gitlab.roles`` enthält Folgendes:

- die Benutzer unter den Mitgliedern des Projekts des Dokuments (direkt, über Gruppen oder über eingeladene Gruppen), die die Bedingungen der folgenden Tabelle erfüllen
- den Wert von ``default_permissions``
- den Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration
- bei öffentlichen oder internen Projekten den Wert von ``public_permissions`` bzw. ``internal_permissions``

Rollen für Gruppen gibt es nicht.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Dokument
     - Mitglieder, die eine Rolle erhalten
   * - Issues, Wiki-Seiten
     - Guest oder höher
   * - Merge Requests, Dateien
     - Reporter oder höher

Diese Bedingungen gelten gleichermaßen für private, interne und öffentliche Projekte. Blockierte, deaktivierte, gesperrte (banned) und verriegelte (locked) Benutzer sowie Mitgliedschaften, deren Ablaufdatum am heutigen Tag oder früher liegt, erhalten keine Rolle.

Bei Verwendung von ``gitlab.roles`` wird eine Art von Inhalten, für die es weder unter den Mitgliedern noch in den Berechtigungen der Parameter (``default_permissions`` usw.) jemanden gibt, der sie ansehen kann, unabhängig vom Inhalt des Felds „Berechtigungen“ nicht indexiert.

.. warning::

   Wenn Sie ``gitlab.roles`` verwenden, entfernen Sie ``{role}guest`` aus dem Feld „Berechtigungen“. Die Seite zum Neuerstellen füllt dieses Feld vorab mit ``{role}guest`` aus (der Rolle, die anonyme, nicht angemeldete Suchende erhalten). Bleibt es stehen, wird es zu ``gitlab.roles`` hinzugefügt, und auch private Inhalte können ohne Anmeldung durchsucht werden. Befindet sich eine Gastrolle im Feld „Berechtigungen“ oder in ``default_permissions``, gibt der Konnektor bei jedem Crawl eine Warnung im Protokoll aus.

Zuordnung der Benutzernamen
---------------------------

``user_name`` legt fest, welcher Name eines GitLab-Benutzers mit dem |Fess|-Benutzernamen übereinstimmt.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Verwendeter Name
     - Hinweise
   * - ``email``
     - Primäre E-Mail-Adresse des Kontos
     - Ein Administrator-Token ist erforderlich. Nicht bestätigte (confirm) Konten erhalten keine Rolle. Prüfen Sie, ob GitLab die Bestätigung der E-Mail-Adresse verpflichtend vorschreibt
   * - ``username``
     - GitLab-Benutzername
     - Verwenden Sie diesen Wert nur in Umgebungen, in denen die Konten von GitLab und |Fess| aus demselben Verzeichnis vergeben werden. Wenn die Benutzer ihren Benutzernamen selbst wählen können, kann er mit dem Namen einer anderen Person in |Fess| übereinstimmen

Die Namen werden so verwendet, wie GitLab sie zurückgibt. Da |Fess| Rollen unter Beachtung der Groß-/Kleinschreibung vergleicht, muss der Name einschließlich der Groß-/Kleinschreibung mit dem |Fess|-Benutzernamen übereinstimmen. Benutzer, deren Name mit dem Namen des |Fess|-Gastbenutzers (``guest``) übereinstimmt oder einen Backslash enthält, erhalten keine Rolle.

Öffentliche und interne Projekte
--------------------------------

Wenn ``public_permissions`` und ``internal_permissions`` nicht angegeben sind, benennt ``gitlab.roles`` auch bei öffentlichen und internen Projekten nur dieselben Personen wie bei privaten Projekten. Mit der Angabe dieser Parameter entscheiden Sie selbst, dass die angegebenen Empfänger das Projekt ansehen dürfen.

- ``public_permissions`` wird den Dokumenten öffentlicher Projekte hinzugefügt. Mit der Angabe ``{role}guest`` erscheinen sie in anonymen Suchen. Prüfen Sie, ob GitLab die öffentlichen Projekte auch für nicht angemeldete Personen freigibt.
- ``internal_permissions`` wird den Dokumenten interner Projekte hinzugefügt. Geben Sie keine Berechtigungen an, die externe Benutzer von GitLab (external user) besitzen. Externe Benutzer können interne Projekte unter Umständen nicht ansehen.

Keiner der beiden Werte wird den Inhalten von Funktionen hinzugefügt, die auf „Nur Projektmitglieder“ eingestellt sind.

``{role}guest`` gilt nur für anonyme Suchen; angemeldete |Fess|-Benutzer haben keine Gastrolle. Um öffentliche Projekte auch angemeldeten Benutzern anzuzeigen, fügen Sie eine Berechtigung hinzu, die alle besitzen (z. B. ``{role}guest,{group}staff``).

Gelöschte Inhalte und entzogene Zugriffsrechte
==============================================

Wenn das Skript ``gitlab.roles`` verwendet, gilt ``keep_expires_docs=false``, sofern in der Datenspeicher-Konfiguration nichts anderes angegeben ist. Ist der Crawl erfolgreich, werden die Dokumente gelöscht, die bei diesem Crawl nicht gelesen wurden. Auch alte Dokumente mit den Rollen von Benutzern, denen die Zugriffsrechte entzogen wurden, werden gelöscht. Änderungen an Mitgliedern, Sichtbarkeit und Funktionen werden ab dem nächsten erfolgreichen Crawl wirksam.

Wird ``gitlab.roles`` nicht verwendet, gilt das Standardverhalten von |Fess|: In GitLab gelöschte Inhalte bleiben durchsuchbar, bis die Gültigkeitsdauer des Dokuments abläuft („Alte Dokumente löschen“ in den allgemeinen Einstellungen, standardmäßig 3 Tage).

.. warning::

   Solange der Crawl fehlschlägt, werden alte Dokumente nicht gelöscht und bleiben bis zum Ablauf ihrer Gültigkeitsdauer durchsuchbar. Das gilt auch für Dokumente mit entzogenen Zugriffsrechten. Überwachen Sie „Systeminformationen“ -> „Fehler-URL“.

Fehlerbehandlung
================

- Schlägt das Lesen eines Projekts, einer Liste, der Mitglieder, eines Elements oder einer Datei fehl, wird die Verarbeitung dieses Projekts abgebrochen und mit dem nächsten Projekt fortgefahren. Konnte ein Dokument nicht indexiert werden, wird mit dem nächsten Dokument fortgefahren.
- Gibt es auch nur einen Fehler, wird der Crawl am Ende als fehlgeschlagen gewertet, und die Dokumente früherer Crawls werden nicht gelöscht. Der Status des Crawler-Jobs selbst bleibt ``ok``; prüfen Sie daher „Systeminformationen“ -> „Fehler-URL“ und das Crawler-Protokoll.
- HTTP 429 und 5xx sowie Verbindungsfehler werden bis zu ``max_retry_count`` Mal wiederholt. Ist der Header ``Retry-After`` vorhanden, wird entsprechend lange gewartet (höchstens 600 Sekunden).

Einschränkungen
===============

Einschränkungen bei den Berechtigungen:

- Beschränkungen, die GitLab bei jeder Anfrage prüft, werden nicht angewendet. Dazu gehören IP-Adressbeschränkungen, externe Autorisierung, die Erzwingung von SAML Single Sign-on für Gruppen, die verpflichtende Zwei-Faktor-Authentifizierung und die Zustimmung zu Nutzungsbedingungen. Auch Mitglieder, die deswegen nicht auf GitLab zugreifen können, können die Dokumente durchsuchen. Indexieren Sie betroffene Projekte nicht.
- Die folgenden Personen können Inhalte in GitLab ansehen, aber nicht durchsuchen:

  - Administratoren und Auditoren, die keine Mitglieder sind (verwenden Sie ``default_permissions``)
  - bei Merge Requests und Dateien: Planner sowie Guests öffentlicher oder interner Projekte
  - Personen, die keine Mitglieder öffentlicher oder interner Projekte sind (sofern sie nicht über die oben genannten Berechtigungsparameter angegeben werden)
  - bei Verwendung eines Tokens ohne Administratorrechte: Mitglieder eingeladener privater Gruppen, die der Eigentümer des Tokens nicht sehen kann
  - Mitglieder, deren Zugriff ausschließlich auf einer benutzerdefinierten Rolle beruht, die einer niedrigeren Basisrolle Berechtigungen hinzufügt

Einschränkungen bei den Inhalten:

- Gruppen-Wikis, Epics, Snippets, Commit-Kommentare, Releases, Anhänge, Pipelines, Job-Protokolle, Service-Desk-Tickets, Testfälle, andere Branches als der Standard-Branch, symbolische Links und Submodule werden nicht indexiert. Bei mit Git LFS verwalteten Dateien wird die Zeigerdatei (Pointer-Datei) indexiert. Dateien, die keine Textdateien sind (die NUL-Zeichen enthalten), werden nicht indexiert; Dateien werden als UTF-8 gelesen.
- Es gibt kein inkrementelles Crawling. Für jedes Issue, jeden Merge Request und jede Datei ist mindestens eine Anfrage erforderlich.
- Wird ein Element gelöscht, während ein Projekt gelesen wird, kann der Crawl fehlschlagen oder ein anderes Element bis zum nächsten Crawl übersprungen werden.

Fehlerbehebung
==============

Der Crawl schlägt fehl
----------------------

1. Prüfen Sie, ob ``url`` die endgültige URL ist, die nicht weitergeleitet wird. Der Konnektor folgt HTTP-Weiterleitungen nicht
2. Prüfen Sie, ob ``token`` gültig ist und den Scope ``read_api`` besitzt
3. Prüfen Sie bei ``user_name=email``, ob es sich um ein Administrator-Token handelt
4. Prüfen Sie bei einem Token ohne Administratorrechte, ob es in allen Projekten aus ``projects`` mindestens Reporter ist

Dokumente erscheinen nicht in den Suchergebnissen
-------------------------------------------------

1. Wenn das Skript ``role=gitlab.roles`` enthält, prüfen Sie, ob der |Fess|-Benutzername mit dem durch ``user_name`` bestimmten Namen (einschließlich Groß-/Kleinschreibung) übereinstimmt
2. Prüfen Sie im Protokoll, ob es Meldungen gibt, dass Inhalte mangels berechtigter Personen nicht indexiert werden, oder Warnungen zu ausgeschlossenen Benutzern
3. Wenn es keine Zeile ``role=`` gibt, prüfen Sie, ob das Feld „Berechtigungen“ leer ist

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-git` - Git-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- :doc:`../../admin/failureurl-guide` - Fehler-URLs
- :doc:`../../admin/plugin-guide` - Leitfaden zur Plugin-Verwaltung
- `fess-ds-gitlab <https://github.com/codelibs/fess-ds-gitlab>`__
