==================================
Dropbox-Konnektor
==================================

Übersicht
=========

Der Dropbox-Konnektor bietet die Funktionalität, Dateien aus dem Dropbox-Cloud-Speicher abzurufen
und im |Fess|-Index zu registrieren.

Für diese Funktion ist das Plugin ``fess-ds-dropbox`` erforderlich.

Unterstützte Dienste
====================

- Dropbox (Dateispeicher)
- Dropbox Paper (Dokumente)

Voraussetzungen
===============

1. Die Installation des Plugins ist erforderlich
2. Ein Dropbox-Entwicklerkonto und eine Anwendung müssen erstellt werden
3. Ein Zugriffstoken oder ein Refresh-Token muss abgerufen werden (ein Refresh-Token erfordert Plugin 15.10.2 oder höher)

Plugin-Installation
-------------------

Installieren Sie über die Administrationsoberfläche unter "System" -> "Plugins":

1. Laden Sie ``fess-ds-dropbox-X.X.X.jar`` aus dem `CodeLibs-Repository <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-dropbox/>`__ herunter (ab Version 15.8.0 nicht mehr auf Maven Central verfügbar)
2. Laden Sie es über die Plugin-Verwaltungsoberfläche hoch und installieren Sie es
3. Starten Sie |Fess| neu

Weitere Details finden Sie unter :doc:`../../admin/plugin-guide`.

.. note::

   Das in Plugin 15.10.2 und älter enthaltene Dropbox SDK scheitert beim TLS-Handshake mit der Dropbox-API (``SSLHandshakeException``), sodass Crawls fehlschlagen. Verwenden Sie Plugin 15.10.3 oder höher.

Konfiguration
=============

Konfigurieren Sie über die Administrationsoberfläche unter "Crawler" -> "Datenspeicher" -> "Neu erstellen".

Grundeinstellungen
------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Einstellung
     - Beispielwert
   * - Name
     - Company Dropbox
   * - Handler-Name
     - DropboxDataStore oder DropboxPaperDataStore
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Parameterliste
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``access_token``
     - Ohne ``refresh_token``
     - Zugriffstoken von Dropbox (in der App Console generiert). Es läuft nach etwa vier Stunden ab, verwenden Sie daher für geplante Crawls ``refresh_token`` (ab Plugin 15.10.2). Wird nicht verwendet, wenn ``refresh_token`` gesetzt ist
   * - ``refresh_token``
     - Nein
     - Ab Plugin 15.10.2. Refresh-Token von Dropbox, mit dem bei Bedarf Zugriffstoken abgerufen werden (siehe „Authentifizierung mit Refresh-Token“)
   * - ``app_key``
     - Mit ``refresh_token``
     - Ab Plugin 15.10.2. App Key Ihrer Dropbox-App
   * - ``app_secret``
     - Mit ``refresh_token``
     - Ab Plugin 15.10.2. App Secret Ihrer Dropbox-App
   * - ``basic_plan``
     - Nein
     - Bei Einzelkonto auf ``true``, bei Teamkonto auf ``false`` setzen (Standard: ``false``)
   * - ``use_team_folder_members``
     - Nein
     - Ab Plugin 15.10.1. Die Dateien eines Teamordners erhalten nur die Rollen der Mitglieder dieses Ordners, direkt oder über eine Gruppe. Mit ``false`` erhalten sie die Rollen aller Teammitglieder (Standard: ``true``). Siehe „Mitglieder von Teamordnern“
   * - ``proxy_host``
     - Nein
     - Hostname des HTTP-Proxys, über den die Verbindung zu Dropbox hergestellt wird. Ist er nicht gesetzt, wird direkt auf Dropbox zugegriffen. Die Proxy-Einstellungen der JVM (etwa ``-Dhttps.proxyHost``) werden nicht verwendet, da das Dropbox-SDK sie ignoriert; setzen Sie diesen Parameter daher in Umgebungen, die nur über einen Proxy nach außen gelangen. Er gilt für die Datenspeicher Dropbox und Dropbox Paper. Für die Proxy-Authentifizierung gibt es keinen Parameter
   * - ``proxy_port``
     - Wenn ``proxy_host`` gesetzt ist
     - Port des HTTP-Proxys. Ist ``proxy_host`` gesetzt und fehlt dieser Wert oder ist er keine Zahl, schlägt der Datenspeicher mit einem Fehler fehl
   * - ``max_size``
     - Nein
     - Maximale Dateigröße für die Indizierung in Bytes (Standard: ``10000000``)
   * - ``number_of_threads``
     - Nein
     - Anzahl der Threads für das Crawling (Standard: ``1``)
   * - ``ignore_folder``
     - Nein
     - Ordner-Metadaten überspringen (Standard: ``true``)
   * - ``ignore_error``
     - Nein
     - Fehler bei der Inhaltsextraktion ignorieren (Standard: ``true``)
   * - ``supported_mimetypes``
     - Nein
     - Regex-Muster für erlaubte MIME-Typen, kommagetrennt (Standard: ``.*``)
   * - ``include_pattern``
     - Nein
     - URL-Muster für einzuschließendes Crawling
   * - ``exclude_pattern``
     - Nein
     - URL-Muster für auszuschließendes Crawling
   * - ``default_permissions``
     - Nein
     - Standardberechtigungen für indizierte Dokumente, kommagetrennt
   * - ``max_cached_content_size``
     - Nein
     - Maximale im Speicher gecachte Inhaltsgröße in Bytes. Inhalte, die diesen Wert überschreiten, werden in eine temporäre Datei geschrieben (Standard: ``1048576``)

Skript-Einstellungen
--------------------

Für Dropbox-Dateien
~~~~~~~~~~~~~~~~~~~

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Verfügbare Felder:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``file.url``
     - Vorschau-Link der Datei
   * - ``file.contents``
     - Textinhalt der Datei
   * - ``file.mimetype``
     - MIME-Typ der Datei
   * - ``file.filetype``
     - Dateityp
   * - ``file.name``
     - Dateiname
   * - ``file.path_display``
     - Pfad der Datei
   * - ``file.size``
     - Dateigröße (Bytes)
   * - ``file.client_modified``
     - Letztes Änderungsdatum auf Client-Seite
   * - ``file.server_modified``
     - Letztes Änderungsdatum auf Server-Seite
   * - ``file.roles``
     - Zugriffsberechtigungen der Datei
   * - ``file.id``
     - Dropbox-Datei-ID
   * - ``file.path_lower``
     - Dateipfad in Kleinbuchstaben
   * - ``file.parent_shared_folder_id``
     - ID des übergeordneten freigegebenen Ordners
   * - ``file.content_hash``
     - Inhaltshash
   * - ``file.rev``
     - Dateirevision

Für Dropbox Paper
~~~~~~~~~~~~~~~~~

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Verfügbare Felder:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``paper.url``
     - Vorschau-Link des Paper-Dokuments
   * - ``paper.contents``
     - Textinhalt des Paper-Dokuments
   * - ``paper.mimetype``
     - MIME-Typ
   * - ``paper.filetype``
     - Dateityp
   * - ``paper.title``
     - Titel des Paper-Dokuments
   * - ``paper.owner``
     - Eigentümer des Paper-Dokuments
   * - ``paper.roles``
     - Zugriffsberechtigungen des Dokuments
   * - ``paper.revision``
     - Revision des Paper-Dokuments

Dropbox-Authentifizierung konfigurieren
=======================================

Kontotyp und Zugriffstoken
---------------------------

Dieser Konnektor schaltet über den Parameter ``basic_plan`` zwischen zwei Betriebsmodi um.
Da die Art der zu erstellenden App und des Zugriffstokens unterschiedlich ist, überprüfen Sie dies zuerst.

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - Modus
     - ``basic_plan``
     - Beschreibung
   * - Teamkonto (Standard)
     - ``false``
     - Für Dropbox Business (Team)-Konten. Erfordert ein Zugriffstoken mit Teamadministrator-Rechten und crawlt kontoübergreifend Dateien von Teammitgliedern und Teamordnern.
   * - Einzelkonto
     - ``true``
     - Für persönliche (Nicht-Team)-Konten. Verwendet ein reguläres Zugriffstoken mit Bereichseinschränkung und crawlt Dateien direkt aus diesem Konto.

.. note::
   Im Standardmodus (``basic_plan=false``) werden Team-Verwaltungs-APIs verwendet (Teammitglieder-Liste, Dateizugriff pro Mitglied, Teamordner).
   Daher sind ein Dropbox Business-Konto und ein Token mit Teamadministrator-Rechten zwingend erforderlich. Wenn Sie ein Einzelkonto verwenden, setzen Sie unbedingt ``basic_plan=true``.

Schritte zum Abrufen des Zugriffstokens
----------------------------------------

1. App in der Dropbox App Console erstellen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Besuchen Sie https://www.dropbox.com/developers/apps:

1. Klicken Sie auf "Create app"
2. Wählen Sie als API-Typ "Scoped access"
3. Wählen Sie den Zugriffstyp (bei kontoübergreifendem Crawling wird "Full Dropbox" empfohlen)
4. Geben Sie den App-Namen ein und erstellen Sie sie

2. Berechtigungen konfigurieren
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Wählen Sie im Tab "Permissions" die erforderlichen Berechtigungen aus:

**Erforderliche Berechtigungen für das Crawlen von Dateien und Paper**:

- ``files.metadata.read`` - Lesen von Datei-Metadaten
- ``files.content.read`` - Lesen von Datei- und Paper-Dokumentinhalten
- ``sharing.read`` - Lesen von Freigabeinformationen

**Zusätzlich erforderliche Berechtigungen für Teamkonten** (``basic_plan=false``):

- ``members.read`` - Lesen der Teammitgliederliste
- ``groups.read`` - Lesen der Gruppenmitglieder (Teamordner, zu deren Mitgliedern eine Gruppe gehört)
- Zugriffsberechtigungen für Teamdaten/Teamspaces (erforderlich für das Crawling von Dateien einzelner Mitglieder und Teamordnern)

.. note::
   Im Teamkontomodus erfolgt der Zugriff auf einzelne Mitglieder und Teamordner als Teamadministrator.
   Aktivieren Sie die oben genannten teambezogenen Berechtigungen im Tab "Permissions" und generieren Sie ein Token mit Teamadministrator-Rechten.

3. Zugriffstoken generieren
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Im Tab "Settings":

1. Scrollen Sie zum Abschnitt "Generated access token"
2. Klicken Sie auf die Schaltfläche "Generate"
3. Kopieren Sie das generierte Token (dieses Token wird nur einmal angezeigt)

Ein in der App Console generiertes Token ist kurzlebig und läuft nach etwa vier Stunden ab. Verwenden Sie für geplante Crawls ein Refresh-Token (ab Plugin 15.10.2, siehe „Authentifizierung mit Refresh-Token“). Früher als langlebig ausgestellte Tokens funktionieren weiterhin.

.. warning::
   Bewahren Sie das Zugriffstoken sicher auf. Mit diesem Token kann auf das Dropbox-Konto zugegriffen werden.

4. Token konfigurieren
~~~~~~~~~~~~~~~~~~~~~~~

Setzen Sie das abgerufene Token in den Parametern:

::

    access_token=sl.your-dropbox-token-here

Authentifizierung mit Refresh-Token
-----------------------------------

.. note::
   Die Authentifizierung mit Refresh-Token ist neu, ihre Parameter und ihr Verhalten können sich noch ändern. Falls sie nicht wie erwartet funktioniert, melden Sie dies bitte unter `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__.

Sind ``refresh_token``, ``app_key`` und ``app_secret`` gesetzt, ruft der Datenspeicher die Zugriffstoken selbst ab. Die drei müssen gemeinsam gesetzt werden. Skripte können sie nicht lesen.

::

    refresh_token=<REFRESH_TOKEN>
    app_key=<APP_KEY>
    app_secret=<APP_SECRET>

Ein Refresh-Token erhalten Sie wie folgt (siehe auch den `OAuth Guide <https://developers.dropbox.com/oauth-guide>`__ von Dropbox).

1. Öffnen Sie Ihre App in der `App Console <https://www.dropbox.com/developers/apps>`__, wählen Sie im Tab „Permissions“ die für den Crawl benötigten Berechtigungen und notieren Sie App Key und App Secret.
2. Öffnen Sie die folgende URL mit Ihrem App Key in einem Browser und erlauben Sie den Zugriff. Erst ``token_access_type=offline`` bewirkt, dass Dropbox ein Refresh-Token ausstellt. Anschließend wird ein Autorisierungscode angezeigt.

   ::

       https://www.dropbox.com/oauth2/authorize?client_id=<APP_KEY>&response_type=code&token_access_type=offline

3. Tauschen Sie den Autorisierungscode, der nur einmal verwendet werden kann, gegen die Token ein.

   ::

       curl https://api.dropboxapi.com/oauth2/token \
           -d grant_type=authorization_code \
           -d code=<AUTHORIZATION_CODE> \
           -d client_id=<APP_KEY> \
           -d client_secret=<APP_SECRET>

4. Setzen Sie den Wert ``refresh_token`` der Antwort in den Parameter ``refresh_token`` ein.

Rufen Sie nach einer Änderung der Berechtigungen der App ein neues Refresh-Token ab.

Dies erfordert Plugin 15.10.2 oder höher. Beachten Sie beim Aktualisieren: Eine Einstellung, in der nur ein Teil der drei gesetzt ist, schlägt jetzt fehl. Zum Beispiel wurden ``app_key`` oder ``app_secret`` allein neben ``access_token`` bisher ignoriert, führen nun aber zu einem Fehler.

Einzelkonto-Einstellungen
=========================

Nutzung mit Einzelkonten
------------------------

Bei einem Einzelkonto (kein Teamkonto)
setzen Sie den Parameter ``basic_plan`` auf ``true``:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=true

Bei ``false`` (Standard) wird als Teamkonto gearbeitet und Dateien von Teammitgliedern und Teamordnern gecrawlt.
Bei ``true`` wird als Einzelkonto gearbeitet und Dateien direkt aus dem Konto gecrawlt.

Anwendungsbeispiele
===================

Alle Dropbox-Dateien crawlen
----------------------------

Parameter:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Skript:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Dropbox Paper-Dokumente crawlen
--------------------------------

Parameter:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Skript:

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Crawlen mit Berechtigungen
--------------------------

Parameter:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    default_permissions={role}admin

Skript (Dropbox-Dateien):

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Skript (Dropbox Paper):

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Nur bestimmte Dateitypen crawlen
---------------------------------

Um nur bestimmte MIME-Typen zu indizieren, geben Sie im Parameter ``supported_mimetypes``
die zulässigen MIME-Typen als kommagetrennte Regex-Ausdrücke an.

.. note::
   Skripte im Datenspeicher werden zeilenweise als eigenständige Ausdrücke der Form ``Feldname=Ausdruck`` ausgewertet.
   Daher ist es nicht möglich, mit einem mehrzeiligen ``if``-Block mehrere Felder gemeinsam zuzuweisen.
   Die Einschränkung nach MIME-Typ sollte über den Parameter ``supported_mimetypes`` und nicht über das Skript erfolgen.

Parameter (nur PDF- und Word-Dateien):

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    supported_mimetypes=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

Skript:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified
    role=file.roles

Fehlerbehebung
==============

Authentifizierungsfehler
------------------------

**Symptom**: ``Invalid access token`` oder ``401 Unauthorized``

**Zu überprüfen**:

1. Überprüfen Sie, ob das Zugriffstoken korrekt kopiert wurde
2. Überprüfen Sie, ob das Token nicht abgelaufen ist (ein Zugriffstoken läuft nach etwa vier Stunden ab; verwenden Sie für geplante Crawls ``refresh_token``, ab Plugin 15.10.2)
3. Überprüfen Sie, ob die erforderlichen Berechtigungen in der Dropbox App Console erteilt wurden
4. Überprüfen Sie, ob die App nicht deaktiviert wurde

Keine Dateien abrufbar
----------------------

**Symptom**: Crawling erfolgreich, aber 0 Dateien

**Zu überprüfen**:

1. Überprüfen Sie, ob der "Access type" der App korrekt ist:

   - "Full Dropbox": Zugriff auf gesamte Dropbox
   - "App folder": Zugriff nur auf bestimmten Ordner

2. Überprüfen Sie, ob die erforderlichen Berechtigungen erteilt wurden:

   - ``files.metadata.read``
   - ``files.content.read``
   - ``sharing.read``

3. Überprüfen Sie, ob Dateien im Dropbox-Konto existieren

API-Ratenbegrenzungsfehler
--------------------------

**Symptom**: ``429 Too Many Requests`` Fehler

**Lösung**:

1. ``number_of_threads`` verringern, um die Anzahl gleichzeitiger Anfragen zu reduzieren
2. Datenspeicher in mehrere aufteilen (z.B. nach Ordner) und die Ausführungszeiten versetzt planen

.. note::
   ``basic_plan`` ist ein Parameter zur Auswahl des Kontotyps (Team/Einzelkonto) und hat keinen Einfluss auf die Ratenbegrenzung. Setzen Sie ihn entsprechend Ihrem Konto korrekt.

Paper-Dokumente werden nicht abgerufen
--------------------------------------

**Symptom**: Paper-Dokumente werden nicht gecrawlt

**Zu überprüfen**:

1. Überprüfen Sie, ob der Handler-Name ``DropboxPaperDataStore`` ist
2. Überprüfen Sie, ob ``files.content.read`` in den Berechtigungen enthalten ist
3. Überprüfen Sie, ob Paper-Dokumente tatsächlich existieren

Bei großen Dateimengen
----------------------

**Symptom**: Crawling dauert lange oder Timeout

**Lösung**:

1. Datenspeicher in mehrere aufteilen (z.B. nach Ordner)
2. Last über Zeitplaneinstellungen verteilen
3. Bei Basic-Plan auf API-Ratenbegrenzung achten

Berechtigungen und Zugriffskontrolle
=====================================

Dropbox-Zugriffsberechtigungen abbilden
---------------------------------------

Mit ``role=file.roles`` (``role=paper.roles`` für Paper) im Skript werden die beim Crawl ermittelten Rollen den Dokumenten zugewiesen:

Parameter:

::

    access_token=sl.your-dropbox-token-here
    default_permissions={role}dropbox-users

Skript:

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified

Bei einem Team-Konto (``basic_plan=false``) enthalten ``file.roles`` und ``paper.roles`` die Rolle
zur E-Mail-Adresse des Teammitglieds, bei dem die Datei abgerufen wurde (bei Dateien in
Teamordnern standardmäßig die Ordnermitglieder), sowie die Werte von ``default_permissions``. Mit
``basic_plan=true`` enthalten sie nur die Werte von ``default_permissions``; ist keiner gesetzt,
erscheinen die Dokumente in den Suchergebnissen von niemandem. Abgesehen von den Mitgliedern der
Teamordner werden die Dropbox-Freigabeeinstellungen nicht übernommen.

Mitglieder von Teamordnern
--------------------------

Standardmäßig erhalten die Dateien eines Teamordners nur die Rollen derjenigen, die direkt oder über eine Gruppe Mitglied dieses Ordners sind. Mit ``use_team_folder_members=false`` erhalten sie die Rollen aller Teammitglieder (nur ``DropboxDataStore`` mit Teamkonto).

- Dies erfordert Plugin 15.10.1 oder höher. Mit 15.10.0 kann jedes Teammitglied die Dateien der Teamordner finden.
- Ab Plugin 15.10.3 werden archivierte Teamordner und solche, die gerade archiviert werden, nicht gecrawlt. Zuvor indizierte Dokumente bleiben bis zu ihrem Ablauf erhalten.
- Zum Auflisten der Mitglieder eines Ordners und einer Gruppe sind die Berechtigungen ``sharing.read`` und ``groups.read`` erforderlich. Ohne sie schlägt der Crawl fehl. Ein Token erhält keine Berechtigung, die der App erst nach seiner Ausstellung hinzugefügt wurde; beziehen Sie daher ein neues.
- Die Skripte benötigen ``role=file.roles``. Ohne diese Zeile gelangen weder die Mitgliederrollen noch ``default_permissions`` in die Dokumente.
- Ein Teamordner, dessen Mitglieder nicht aufgelistet werden können, wird nicht indexiert, und der Crawl schlägt fehl. Die Dokumente früherer Crawls bleiben bis zu ihrem Ablauf erhalten. Haben sie jedoch kein Ablaufdatum („Alte Dokumente löschen“ unter „Allgemein“ ist ``-1``) oder ist ``keep_expires_docs=false`` gesetzt, löscht |Fess| 15.10 sie, obwohl der Crawl fehlschlägt.
- Ist kein Teammitglied Mitglied des Teamordners selbst (zum Beispiel, wenn Mitglieder nur zu Unterordnern hinzugefügt wurden), erhalten seine Dateien keine Mitgliederrolle und sind nur über ``default_permissions`` auffindbar. Es wird eine Warnung protokolliert.
- Die Mitglieder werden vom Teamordner selbst übernommen. Die Mitglieder eines Unterordners werden nicht verwendet, sodass ein nur dort hinzugefügtes Mitglied keine Rolle für die Dokumente des Teamordners erhält. Ein Unterordner mit eigenen Mitgliedern erhält die Mitglieder des Teamordners.
- Nach der Aktualisierung von 15.10.0 ersetzen Dokumente mit geänderten Rollen die alten nicht, sodass die für alle Teammitglieder auffindbaren Dokumente bis zu ihrem Ablauf bleiben (mit den Standardeinstellungen etwa drei Tage). Löschen Sie sie, wenn sie bis dahin nicht gefunden werden dürfen.

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-box` - Box-Konnektor
- :doc:`ds-gsuite` - Google Workspace-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- `Dropbox Developers <https://www.dropbox.com/developers>`_
- `Dropbox API Documentation <https://www.dropbox.com/developers/documentation>`_
