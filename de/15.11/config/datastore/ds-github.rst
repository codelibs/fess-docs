==================================
GitHub-Konnektor
==================================

Übersicht
=========

Der GitHub-Konnektor bietet die Funktionalität, Issues, Pull Requests und Textdateien aus GitHub-Repositories abzurufen und im |Fess|-Index zu registrieren. Er verwendet die GitHub-API und authentifiziert sich mit einem persönlichen Zugriffstoken oder einer GitHub App. Jedes Dokument kann so eingeschränkt werden, dass nur Benutzer, die das zugehörige Repository ansehen können, danach suchen können (siehe „Berechtigungen“ weiter unten).

Für diese Funktion ist das Plugin ``fess-ds-github`` erforderlich.

.. note::

   Dieses Plugin ist neu und als experimentell (Experimental) eingestuft. Parameter und Verhalten können sich künftig ändern. Bitte senden Sie Problemberichte und Funktionswünsche an die `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__ des Repositories.

Unterstützte Inhalte
====================

- Issues (einschließlich Kommentaren)
- Pull Requests (einschließlich Kommentaren und Review-Kommentaren)
- Textdateien des Standard-Branches (die Dateiendungen werden mit ``file_suffixes`` angegeben)

Jeder Crawl ist ein vollständiger Crawl.

Abgrenzung zum Git-Konnektor
----------------------------

Auch :doc:`ds-git` liest Repositories. Beide überschneiden sich nur bei den Textdateien des Standard-Branches.

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Merkmal
     - Git-Konnektor
     - GitHub-Konnektor
   * - Gegenstand
     - Dateien beliebiger Git-Repositories (über Extraktoren auch Binärformate)
     - GitHub-Issues, Pull Requests, Kommentare und Textdateien
   * - Leseverfahren
     - Klont das Repository und liest die Änderungen seit dem letzten Crawl
     - Ruft die GitHub-API auf und liest jedes Mal alles
   * - Berechtigungen
     - Werden in der Datenspeicher-Konfiguration angegeben
     - Können aus den Benutzern ermittelt werden, die das Repository ansehen können

Verwenden Sie den Git-Konnektor für Quellcode und für andere Git-Server als GitHub, und den GitHub-Konnektor für Issues, Pull Requests und die Berechtigungssteuerung pro Repository. Wenn Sie beide für dasselbe Repository verwenden, geben Sie beim GitHub-Konnektor ``content=issues,pulls`` an, damit die Dateien nicht doppelt indexiert werden.

Voraussetzungen
===============

1. |Fess| 15.11 oder höher ist erforderlich
2. Die Installation des Plugins ist erforderlich
3. GitHub-Anmeldedaten (eine installierte GitHub App oder ein persönliches Zugriffstoken) sind erforderlich

Plugin-Installation
-------------------

Installieren Sie über die Verwaltungsoberfläche unter „System“ -> „Plugin“ oder führen Sie ``bin/fess-setup install plugin fess-ds-github`` aus und starten Sie |Fess| neu. Weitere Details finden Sie unter :doc:`../../admin/plugin-guide`.

Einrichtung in GitHub
---------------------

Die Authentifizierung erfolgt auf eine der folgenden Arten. Wenn ``token`` angegeben ist, wird ``token`` verwendet und die Parameter der GitHub App werden nicht verwendet.

**GitHub App**

1. Erstellen Sie eine GitHub App und erteilen Sie ihr als Repository-Berechtigungen Lesezugriff auf Metadata, Contents, Issues und Pull requests. Wenn Sie für ``user_name`` den Wert ``saml`` oder ``verified_email`` verwenden, erteilen Sie zusätzlich Lesezugriff auf die Mitglieder der Organization.
2. Installieren Sie die App in der Ziel-Organization oder im Zielkonto.
3. Geben Sie die App ID (oder Client-ID), die Installations-ID und den privaten Schlüssel in ``app_id``, ``installation_id`` und ``private_key`` an. Der private Schlüssel ist ein unverschlüsseltes PEM (PKCS#1 oder PKCS#8), das in einer einzigen Zeile angegeben wird, wobei die Zeilenumbrüche durch ``\n`` ersetzt werden.

**Persönliches Zugriffstoken**

Geben Sie das Token in ``token`` an. Wenn Sie ``github.roles`` verwenden, benötigt das Token Push-Berechtigung für das Repository, weil GitHub die Liste der Mitarbeiter (Collaborators) nur an Anmeldedaten mit ausreichenden Berechtigungen für das Repository zurückgibt. Kann das Token auch auf Repositories ohne Push-Berechtigung zugreifen, führen Sie in ``repositories`` die Repositories mit Push-Berechtigung auf.

``token`` und ``private_key`` werden beim Speichern verschlüsselt und nicht an das Skript übergeben.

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
     - Company GitHub
   * - Handler-Name
     - GitHubDataStore
   * - Berechtigungen
     - (Bei Verwendung von ``role=github.roles`` leer lassen; siehe „Berechtigungen“)
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

Beispiel für die Authentifizierung mit einer GitHub App:

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

Beispiel für die Authentifizierung mit einem persönlichen Zugriffstoken:

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

Parameterliste
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``token``
     - Bedingt
     - Persönliches Zugriffstoken. Erforderlich, wenn keine GitHub App verwendet wird
   * - ``app_id``
     - Bedingt
     - App ID oder Client-ID der GitHub App. Erforderlich, wenn ``token`` fehlt
   * - ``private_key``
     - Bedingt
     - Privater Schlüssel der GitHub App (einzeiliges PEM, Zeilenumbrüche als ``\n``). Erforderlich, wenn ``token`` fehlt
   * - ``installation_id``
     - Bedingt
     - Installations-ID der GitHub App. Erforderlich, wenn ``token`` fehlt
   * - ``api_url``
     - Nein
     - Basis-URL der API. Bei GitHub Enterprise Server geben Sie ``https://Hostname/api/v3`` an (Standard: ``https://api.github.com``)
   * - ``repositories``
     - Nein
     - Kommagetrennte Liste der zu crawlenden ``owner/name``. Ist sie leer, werden bei einer GitHub App alle Repositories der Installation und bei einem Token alle Repositories gecrawlt, auf die das Token zugreifen kann
   * - ``include_archived``
     - Nein
     - Von den aus der Auflistung ermittelten Repositories auch die archivierten crawlen (Standard: ``false``). In ``repositories`` angegebene Repositories werden immer gecrawlt
   * - ``content``
     - Nein
     - Kommagetrennte Liste aus ``issues``, ``pulls`` und ``files`` (Standard: ``issues,pulls,files``)
   * - ``file_suffixes``
     - Nein
     - Kommagetrennte Liste der Dateiendungen der zu indexierenden Dateien (Groß-/Kleinschreibung wird nicht unterschieden. Standard: ``.md,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - Nein
     - Dateien, die größer als diese Anzahl Bytes sind, werden übersprungen (Standard: ``10485760``)
   * - ``user_name``
     - Bedingt
     - Art des Namens, der dem |Fess|-Benutzernamen entspricht. Entweder ``login``, ``verified_email`` oder ``saml``. Erforderlich, wenn das Skript ``github.roles`` verwendet
   * - ``default_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``github.roles`` hinzugefügt werden (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Nein
     - Kommagetrennte Liste der Berechtigungen, die zu ``github.roles`` öffentlicher Repositories hinzugefügt werden
   * - ``max_retry_count``
     - Nein
     - Anzahl der Wiederholungen bei Verbindungsfehlern und HTTP 5xx (Standard: ``3``)
   * - ``max_rate_limit_wait``
     - Nein
     - Obergrenze für die gesamte Zeit, die während eines Crawls auf die Aufhebung der Ratenbegrenzung gewartet wird (Sekunden, Standard: ``14400``)
   * - ``connection_timeout``
     - Nein
     - Verbindungs-Timeout (Millisekunden, Standard: ``10000``)
   * - ``read_timeout``
     - Nein
     - Lese-Timeout (Millisekunden, Standard: ``30000``)

.. note::

   Bei ungültigen Angaben für ``content``, ``repositories``, ``user_name``, Zahlenwerte oder Berechtigungen schlägt der Crawl fehl.

Skript-Einstellungen
--------------------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

Verfügbare Felder
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Feld
     - Typen
     - Beschreibung
   * - ``github.type``
     - alle
     - ``issue``, ``pull_request`` oder ``file``
   * - ``github.repository``
     - alle
     - ``owner/name``
   * - ``github.url``
     - alle
     - URL der Seite auf GitHub (bei Dateien die ``/blob/``-URL des Standard-Branches)
   * - ``github.title``
     - alle
     - Bei Issues und Pull Requests der Titel, bei Dateien der Pfad
   * - ``github.content``
     - alle
     - Bei Issues und Pull Requests der Text und die Kommentare (bei Pull Requests auch die Review-Kommentare), bei Dateien der Inhalt
   * - ``github.number``, ``github.author``, ``github.labels``, ``github.state``
     - Issue, Pull Request
     - Nummer, Anmeldename des Autors, Liste der Label-Namen, Status
   * - ``github.created``, ``github.updated``
     - Issue, Pull Request
     - Erstellungs- und Änderungsdatum. Bei Dateien ohne Wert
   * - ``github.path``
     - Datei
     - Pfad im Repository
   * - ``github.roles``
     - alle
     - Suchrollen (siehe „Berechtigungen“). Werden nur gesetzt, wenn das Skript darauf verweist

Berechtigungen
==============

Zusammenhang zwischen dem Feld „Berechtigungen“ und dem Skript
--------------------------------------------------------------

- Enthält das Skript keine Zeile ``role=``, bestehen die Rollen eines Dokuments nur aus dem Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration. Die Mitarbeiter werden nicht abgerufen, ``user_name`` ist nicht erforderlich, und ``default_permissions`` und ``public_permissions`` haben keine Wirkung. Auch die Inhalte privater Repositories können von den im Feld „Berechtigungen“ angegebenen Benutzern durchsucht werden.
- Ist ``role=github.roles`` angegeben, werden die Rollen eines Dokuments durch den Wert von ``github.roles`` ersetzt. Da der Konnektor den Wert des Felds „Berechtigungen“ in ``github.roles`` aufnimmt, gilt der Wert des Felds „Berechtigungen“ weiterhin.
- Ein Dokument ohne eine einzige Rolle wird bei der Suche nicht gefunden.

``github.roles`` enthält Folgendes:

- Mitarbeiter, die das Repository lesen können (einschließlich Zugriff über Teams, über die Basisberechtigung der Organization und als Eigentümer)
- den Wert von ``default_permissions``
- den Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration
- bei öffentlichen Repositories den Wert von ``public_permissions``

Rollen für Teams oder Gruppen gibt es nicht.

.. warning::

   Wenn Sie ``github.roles`` verwenden, entfernen Sie ``{role}guest`` aus dem Feld „Berechtigungen“. Die Seite zum Neuerstellen füllt dieses Feld vorab mit ``{role}guest`` aus (der Rolle, die anonyme, nicht angemeldete Suchende erhalten). Bleibt es stehen, wird es zu ``github.roles`` hinzugefügt, und auch private Inhalte können ohne Anmeldung durchsucht werden. Befindet sich eine Gastrolle im Feld „Berechtigungen“ oder in ``default_permissions``, gibt der Konnektor bei jedem Crawl eine Warnung im Protokoll aus.

Zuordnung der Benutzernamen
---------------------------

``user_name`` legt fest, welcher Name eines GitHub-Benutzers mit dem |Fess|-Benutzernamen übereinstimmt.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Verwendeter Name
     - Hinweise
   * - ``saml``
     - NameID der SAML-Identität innerhalb der Organization
     - Die Organization muss SAML Single Sign-on verwenden
   * - ``verified_email``
     - E-Mail-Adresse einer von der Organization verifizierten Domain
     - Gilt nur für Mitglieder der Organization. Externe Mitarbeiter erhalten keine Rolle
   * - ``login``
     - GitHub-Anmeldename
     - Verwenden Sie diesen Wert nur in Umgebungen, in denen die Anmeldenamen aus einem Verzeichnis vergeben werden (Enterprise Managed Users, GitHub Enterprise Server). Andernfalls kann jeder seinen Anmeldenamen selbst wählen, sodass er mit dem Namen einer anderen Person in |Fess| übereinstimmen kann

``saml`` und ``verified_email`` gelten für Repositories, die einer Organization gehören.

Die Namen werden so verwendet, wie GitHub sie zurückgibt. Da |Fess| Rollen unter Beachtung der Groß-/Kleinschreibung vergleicht, muss der Name einschließlich der Groß-/Kleinschreibung mit dem |Fess|-Benutzernamen übereinstimmen. Mitarbeiter ohne Namen und Mitarbeiter mit einem Namen, der nicht zu einer Rolle werden kann (etwa der Name des Gastbenutzers), werden ausgeschlossen und im Protokoll ausgegeben.

Öffentliche Repositories
------------------------

Berechtigungen, die nur für öffentliche Repositories vergeben werden sollen, geben Sie nicht in ``default_permissions``, sondern in ``public_permissions`` an. Repositories mit der Sichtbarkeit ``internal`` werden wie private behandelt.

``{role}guest`` gilt nur für anonyme Suchen; angemeldete |Fess|-Benutzer haben keine Gastrolle. Um öffentliche Repositories auch angemeldeten Benutzern anzuzeigen, fügen Sie ``public_permissions`` eine Berechtigung hinzu, die alle besitzen (z. B. ``{role}guest,{group}staff``).

Gelöschte Inhalte und entzogene Zugriffsrechte
==============================================

Wenn das Skript ``github.roles`` verwendet, gilt ``keep_expires_docs=false``, sofern in der Datenspeicher-Konfiguration nichts anderes angegeben ist. Ist der Crawl erfolgreich, werden die Dokumente gelöscht, die bei diesem Crawl nicht gelesen wurden. Auch alte Dokumente mit den Rollen von Benutzern, denen die Zugriffsrechte entzogen wurden, werden gelöscht.

Wird ``github.roles`` nicht verwendet, gilt das Standardverhalten von |Fess|: Auf GitHub gelöschte Inhalte bleiben durchsuchbar, bis die Gültigkeitsdauer des Dokuments abläuft („Alte Dokumente löschen“ in den allgemeinen Einstellungen, standardmäßig 3 Tage).

.. warning::

   Solange der Crawl fehlschlägt, werden alte Dokumente nicht gelöscht und bleiben bis zum Ablauf ihrer Gültigkeitsdauer durchsuchbar. Das gilt auch für Dokumente mit entzogenen Zugriffsrechten. Überwachen Sie „Systeminformationen“ -> „Fehler-URL“.

Fehlerbehandlung
================

- Schlägt das Auflisten der Repositories, das Abrufen der Berechtigungen, das Abrufen von Dateien oder Ähnliches fehl, wird die Verarbeitung dieses Repositories abgebrochen und mit dem nächsten Repository fortgefahren. Konnte ein Dokument nicht indexiert werden, wird mit dem nächsten Dokument fortgefahren.
- Gibt es auch nur einen Fehler, wird der Crawl am Ende als fehlgeschlagen gewertet, und die Dokumente früherer Crawls werden nicht gelöscht. Der Status des Crawler-Jobs selbst bleibt ``ok``; prüfen Sie daher „Systeminformationen“ -> „Fehler-URL“ und das Crawler-Protokoll.
- Bei einer Ratenbegrenzung durch GitHub wird gewartet, bis die Begrenzung aufgehoben ist. Überschreitet die gesamte Wartezeit ``max_rate_limit_wait``, liegt ein Fehler vor.
- Für jede Datei ist eine Anfrage erforderlich. Wenn in großen Umgebungen der Crawl wegen der Ratenbegrenzung fehlschlägt, erhöhen Sie ``max_rate_limit_wait`` oder grenzen Sie den Umfang mit ``repositories``, ``content`` und ``file_suffixes`` ein.
- Repositories mit deaktivierten Issues und leere Repositories führen nicht zu einem Fehler.

Einschränkungen
===============

- Es gibt kein inkrementelles Crawling. Die Kommentare eines Repositories werden im Arbeitsspeicher gehalten, während dieses Repository gecrawlt wird.
- Discussions, Wikis, Anhänge, der Dateiverlauf und andere Branches als der Standard-Branch werden nicht indexiert.
- Zusammenfassende Kommentare im Haupttext eines Pull-Request-Reviews werden nicht indexiert (Review-Kommentare zu Zeilen werden indexiert).
- Symbolische Links, Submodule und Dateien, die keine Textdateien sind (die NUL-Zeichen enthalten), werden nicht indexiert. Dateien werden als UTF-8 gelesen.

Fehlerbehebung
==============

Der Crawl schlägt beim Start fehl
---------------------------------

1. Prüfen Sie, ob ``token`` oder die drei Parameter ``app_id``, ``private_key`` und ``installation_id`` angegeben sind
2. Prüfen Sie, ob ``private_key`` ein unverschlüsseltes PEM ist und die Zeilenumbrüche als ``\n`` angegeben sind
3. Wenn ``role=github.roles`` angegeben ist, prüfen Sie, ob ``user_name`` angegeben ist

Ein Repository schlägt fehl
---------------------------

1. Prüfen Sie, ob die Anmeldedaten auf das Repository zugreifen können und die erforderlichen Berechtigungen besitzen
2. Prüfen Sie, ob der Name des Repositories geändert wurde. Da der Konnektor HTTP-Weiterleitungen nicht folgt, geben Sie den aktuellen Namen an
3. Prüfen Sie bei ``user_name=saml``, ob die SAML-Konfiguration der Organization mit den Anmeldedaten abgerufen werden kann

Dokumente erscheinen nicht in den Suchergebnissen
-------------------------------------------------

1. Wenn das Skript ``role=github.roles`` enthält, prüfen Sie, ob der |Fess|-Benutzername mit dem durch ``user_name`` bestimmten Namen (einschließlich Groß-/Kleinschreibung) übereinstimmt
2. Prüfen Sie im Protokoll, ob Mitarbeiter ausgeschlossen wurden, weil sie keinen Namen haben
3. Wenn es keine Zeile ``role=`` gibt, prüfen Sie, ob das Feld „Berechtigungen“ leer ist

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-git` - Git-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- :doc:`../../admin/failureurl-guide` - Fehler-URLs
- :doc:`../../admin/plugin-guide` - Leitfaden zur Plugin-Verwaltung
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
