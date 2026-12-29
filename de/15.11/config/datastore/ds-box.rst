==================================
Box-Konnektor
==================================

.. note::

   Dieser Konnektor ist experimentell. Er wurde nicht mit einem Box-Konto geprüft. Er kann inkompatibel geändert werden (:doc:`../experimental-features`).

   Das Plugin für 15.11 verwendet das Box Java SDK 10. Beim Upgrade von einer früheren Version muss ein Skript, das eine Klasse aus ``com.box.sdk`` nennt, umgeschrieben werden. Siehe `UPGRADING.md <https://github.com/codelibs/fess-ds-box/blob/main/UPGRADING.md>`__.

Übersicht
=========

Der Box-Konnektor bietet die Funktionalität, Dateien aus dem Box.com-Cloud-Speicher abzurufen und im |Fess|-Index zu registrieren.

Dieser Konnektor verbindet sich mit dem Unternehmen mittels JWT (Server Authentication) und crawlt rekursiv die Dateien, auf die jeder Benutzer im Unternehmen zugreifen kann, indem er die Identität des jeweiligen Benutzers annimmt (Impersonation). Die zu crawlenden Benutzer können mit dem Parameter ``filter_term`` eingeschränkt werden.

Für diese Funktion ist das Plugin ``fess-ds-box`` erforderlich.

Voraussetzungen
===============

1. Die Installation des Plugins ist erforderlich
2. Ein Box-Entwicklerkonto und eine Anwendung müssen erstellt werden
3. Die Konfiguration der JWT-Authentifizierung (JSON Web Token) ist erforderlich

Plugin-Installation
-------------------

Methode 1: JAR-Datei direkt platzieren

::

    # Aus dem CodeLibs-Repository herunterladen (ab 15.8.0 nicht auf Maven Central verfügbar)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-box/X.X.X/fess-ds-box-X.X.X.jar

    # Platzieren
    cp fess-ds-box-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # oder
    cp fess-ds-box-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

Methode 2: Über die Verwaltungsoberfläche installieren

1. Öffnen Sie „System“ -> „Plugin“
2. Laden Sie die JAR-Datei hoch
3. Starten Sie |Fess| neu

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
     - Company Box Storage
   * - Handler-Name
     - BoxDataStore
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

Beispiel für JWT-Authentifizierung:

::

    client_id=hdf8a7sd9f8a7sdf9a87sdf98a7sd
    client_secret=kMN7sd8f7a9sd8f7a9sd8f7a9sd8f
    public_key_id=4tg5h6j7
    private_key=<YOUR_PRIVATE_KEY>
    passphrase=7ba8sd9f7a9sd8f7a9sd8f7a9sd8f
    enterprise_id=1923456

Parameterliste
~~~~~~~~~~~~~~

Authentifizierungsparameter (erforderlich)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``client_id``
     - Ja
     - Client-ID der Box-App
   * - ``client_secret``
     - Ja
     - Client-Secret der Box-App
   * - ``public_key_id``
     - Ja
     - ID des öffentlichen Schlüssels
   * - ``private_key``
     - Ja
     - Privater Schlüssel (PEM-Format, Zeilenumbrüche als ``\n``)
   * - ``passphrase``
     - Ja
     - Passphrase des privaten Schlüssels
   * - ``enterprise_id``
     - Ja
     - Box Enterprise-ID

Crawl-Parameter (optional)
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Parameter
     - Standardwert
     - Beschreibung
   * - ``max_size``
     - ``10000000``
     - Maximale Dateigröße für das Crawling (Bytes). Standard ist 10 MB.
   * - ``supported_mimetypes``
     - ``.*``
     - MIME-Typen für das Crawling (regulärer Ausdruck). Mehrere Werte können durch Komma getrennt angegeben werden.
   * - ``include_pattern``
     - (keine)
     - URL-Muster, die in das Crawling eingeschlossen werden sollen
   * - ``exclude_pattern``
     - (keine)
     - URL-Muster, die vom Crawling ausgeschlossen werden sollen
   * - ``number_of_threads``
     - ``1``
     - Anzahl der Threads für die Crawl-Verarbeitung
   * - ``ignore_folder``
     - ``true``
     - Gibt an, ob Ordner von der Indexierung ausgeschlossen werden sollen. Bei ``false`` wird zusätzlich jeder Ordner unterhalb des gecrawlten Stamms als eigenes Dokument mit leerem Inhalt indexiert.
   * - ``ignore_error``
     - ``true``
     - Gibt an, ob die Verarbeitung bei einem Fehler fortgesetzt werden soll
   * - ``filter_term``
     - (keine)
     - Filterbedingung zur Einschränkung der zu crawlenden Unternehmensbenutzer. Wenn nicht angegeben, werden alle Unternehmensbenutzer erfasst.
   * - ``fields``
     - (alle Felder)
     - Angabe der Felder, die über die Box API abgerufen werden sollen
   * - ``default_permissions``
     - (keine)
     - Berechtigungen, die zu ``file.roles`` jedes Dokuments hinzugefügt werden, kommagetrennt, in der Form ``{role}name``, ``{group}name`` oder ``{user}name``.
   * - ``company_shared_link_role``
     - (keine)
     - Berechtigung, die zu ``file.roles`` eines Elements hinzugefügt wird, dessen freigegebener Link für das gesamte Unternehmen offen ist, zum Beispiel ``{role}employee``.

.. note::
   Können die Ordner eines Benutzers nicht gecrawlt werden, wird eine Fehler-URL (``BoxDataStore:user:<Benutzer-ID>``) erfasst, die übrigen Benutzer werden weiterhin gecrawlt, und anschließend schlägt der Crawl fehl. Die Dokumente früherer Crawls werden nicht als veraltet gelöscht.

Verbindungsparameter (optional)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Parameter
     - Standardwert
     - Beschreibung
   * - ``base_url``
     - ``https://app.box.com``
     - Basis-URL zur Konstruktion der URL zum Öffnen einer Datei im Browser (``file.url``). Die vom Box SDK verwendeten API-Endpunkte werden dadurch nicht beeinflusst.
   * - ``max_retry_count``
     - ``10``
     - Maximale Anzahl von Wiederholungsversuchen für API-Aufrufe
   * - ``proxy_host``
     - (keine)
     - Hostname des HTTP-Proxys
   * - ``proxy_port``
     - (keine)
     - Portnummer des HTTP-Proxys
   * - ``refresh_token_interval``
     - ``3540``
     - Intervall für die Token-Aktualisierung (Sekunden). Standard ist 59 Minuten.

Skript-Einstellungen
--------------------

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

.. warning::

   Damit die Box-Berechtigungen für die Suchergebnisse gelten, ist beides nötig:

   - ``role=file.roles`` im Skript. Ohne diese Angabe hat ein Dokument nur den Wert des Feldes „Berechtigungen“.
   - Kein ``{role}guest`` im Feld „Berechtigungen“. Der Bildschirm „Neu erstellen“ füllt es vorab aus, und es wird auch zu ``file.roles`` hinzugefügt: Bleibt es dort stehen, kann jeder, auch ohne Anmeldung, jedes Dokument finden, einschließlich privater Dateien.

Verfügbare Felder
~~~~~~~~~~~~~~~~~

Hauptfelder
^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``file.url``
     - Link zum Öffnen der Datei im Browser
   * - ``file.contents``
     - Textinhalt der Datei
   * - ``file.roles``
     - Aus den Box-Kollaborationen erzeugte Suchrollen (siehe „Berechtigungen und Zugriffskontrolle“)
   * - ``file.mimetype``
     - MIME-Typ der Datei
   * - ``file.filetype``
     - Dateityp
   * - ``file.name``
     - Dateiname
   * - ``file.size``
     - Dateigröße (Bytes)
   * - ``file.created_at``
     - Erstellungsdatum
   * - ``file.modified_at``
     - Datum der letzten Änderung
   * - ``file.download_url``
     - Direkte Box-Download-URL
   * - ``file.id``
     - Box-Element-ID
   * - ``file.description``
     - Dateibeschreibung
   * - ``file.extension``
     - Dateiendung
   * - ``file.sha1``
     - SHA1-Hash der Datei
   * - ``file.path_collection``
     - Liste der Ordnerpfade

Metadatenfelder
^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``file.type``
     - Elementtyp ("file" oder "folder")
   * - ``file.file_version``
     - Dateiversion-Informationen
   * - ``file.sequence_id``
     - Sequenz-ID
   * - ``file.etag``
     - ETag-Hash
   * - ``file.trashed_at``
     - Datum der Verschiebung in den Papierkorb
   * - ``file.purged_at``
     - Datum der endgültigen Löschung
   * - ``file.content_created_at``
     - Erstellungsdatum des Inhalts
   * - ``file.content_modified_at``
     - Änderungsdatum des Inhalts
   * - ``file.created_by``
     - Informationen zum Ersteller
   * - ``file.modified_by``
     - Informationen zum letzten Bearbeiter
   * - ``file.owned_by``
     - Informationen zum Eigentümer
   * - ``file.shared_link``
     - Informationen zum freigegebenen Link
   * - ``file.parent``
     - Informationen zum übergeordneten Ordner
   * - ``file.item_status``
     - Elementstatus
   * - ``file.version_number``
     - Versionsnummer
   * - ``file.comment_count``
     - Anzahl der Kommentare
   * - ``file.permissions``
     - Berechtigungsinformationen
   * - ``file.tags``
     - Tag-Informationen
   * - ``file.lock``
     - Sperrinformationen
   * - ``file.is_package``
     - Paket-Flag
   * - ``file.is_watermark``
     - Wasserzeichen-Flag
   * - ``file.collections``
     - Sammlungsinformationen
   * - ``file.representations``
     - Darstellungsformat-Informationen
   * - ``file.api``
     - Box-Datei-API-Objekt (für den Abruf von Kollaborations- und Berechtigungsinformationen)

Weitere Details finden Sie unter `Box File Object <https://developer.box.com/reference#file-object>`_.

Box-Authentifizierung konfigurieren
====================================

Schritte zur JWT-Authentifizierung
-----------------------------------

1. Anwendung in der Box Developer Console erstellen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Besuchen Sie https://app.box.com/developers/console:

1. Klicken Sie auf „Create New App“
2. Wählen Sie „Custom App“
3. Wählen Sie als Authentifizierungsmethode „Server Authentication (with JWT)“
4. Geben Sie den App-Namen ein und erstellen Sie sie

2. Anwendungskonfiguration
~~~~~~~~~~~~~~~~~~~~~~~~~~

Konfigurieren Sie im Tab „Configuration“:

**Application Scopes**:

- Aktivieren Sie „Read all files and folders stored in Box“

**Advanced Features**:

- Klicken Sie auf „Generate a Public/Private Keypair“
- Laden Sie die generierte JSON-Datei herunter (wichtig!)

**App Access Level**:

- Wählen Sie „App + Enterprise Access“

3. Enterprise-Genehmigung
~~~~~~~~~~~~~~~~~~~~~~~~~

In der Box-Admin-Konsole:

1. Öffnen Sie „Apps“ -> „Custom Apps“
2. Genehmigen Sie die erstellte App

4. Authentifizierungsinformationen abrufen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Rufen Sie die folgenden Informationen aus der heruntergeladenen JSON-Datei ab:

::

    {
      "boxAppSettings": {
        "clientID": "hdf8a7sd...",         // client_id
        "clientSecret": "kMN7sd8f...",      // client_secret
        "appAuth": {
          "publicKeyID": "4tg5h6j7",        // public_key_id
          "privateKey": "-----BEGIN...",    // private_key
          "passphrase": "7ba8sd9f..."       // passphrase
        }
      },
      "enterpriseID": "1923456"             // enterprise_id
    }

Format des privaten Schlüssels
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``private_key`` wird in eine Zeile umgewandelt, wobei Zeilenumbrüche durch ``\n`` ersetzt werden:

::

    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgk...=\n-----END ENCRYPTED PRIVATE KEY-----\n

Anwendungsbeispiele
===================

Gesamten Box-Speicher des Unternehmens crawlen
----------------------------------------------

Parameter:

::

    client_id=abc123def456ghi789jkl012mno345
    client_secret=pqr678stu901vwx234yz567abc890
    public_key_id=a1b2c3d4
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wOzAbBgkqhkiG9w0BBQwwDgQI...=\n-----END ENCRYPTED PRIVATE KEY-----\n
    passphrase=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
    enterprise_id=123456789

Skript:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

Nur bestimmte Ordner crawlen
----------------------------

Mit dem Parameter ``include_pattern`` ist eine Filterung nach Ordnerpfaden möglich.

Parameter:

::

    client_id=abc123def456ghi789jkl012mno345
    client_secret=pqr678stu901vwx234yz567abc890
    public_key_id=a1b2c3d4
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wOzAbBgkqhkiG9w0BBQwwDgQI...=\n-----END ENCRYPTED PRIVATE KEY-----\n
    passphrase=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
    enterprise_id=123456789
    include_pattern=.*Documents/Projects/.*

Skript:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

Nur PDF-Dateien crawlen
-----------------------

Mit dem Parameter ``supported_mimetypes`` ist eine Filterung nach MIME-Typ möglich.

Parameter:

::

    client_id=abc123def456ghi789jkl012mno345
    client_secret=pqr678stu901vwx234yz567abc890
    public_key_id=a1b2c3d4
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wOzAbBgkqhkiG9w0BBQwwDgQI...=\n-----END ENCRYPTED PRIVATE KEY-----\n
    passphrase=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
    enterprise_id=123456789
    supported_mimetypes=application/pdf

Skript:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    created=file.created_at
    last_modified=file.modified_at
    role=file.roles

Fehlerbehebung
==============

Authentifizierungsfehler
------------------------

**Symptom**: ``Authentication failed`` oder ``Invalid grant``

**Zu überprüfen**:

1. Überprüfen Sie, ob ``client_id`` und ``client_secret`` korrekt sind
2. Überprüfen Sie, ob der private Schlüssel korrekt kopiert wurde (Zeilenumbrüche als ``\n``)
3. Überprüfen Sie, ob die Passphrase korrekt ist
4. Überprüfen Sie, ob die App in der Box-Admin-Konsole genehmigt wurde
5. Überprüfen Sie, ob die ``enterprise_id`` korrekt ist

Formatfehler beim privaten Schlüssel
-------------------------------------

**Symptom**: ``Invalid private key format``

**Lösung**:

Überprüfen Sie, ob die Zeilenumbrüche im privaten Schlüssel korrekt in ``\n`` umgewandelt wurden:

::

    # Korrektes Format
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDj...\n-----END ENCRYPTED PRIVATE KEY-----\n

    # Falsches Format (enthält tatsächliche Zeilenumbrüche)
    private_key=-----BEGIN ENCRYPTED PRIVATE KEY-----
    MIIFDj...
    -----END ENCRYPTED PRIVATE KEY-----

Keine Dateien abrufbar
----------------------

**Symptom**: Crawling erfolgreich, aber 0 Dateien

**Zu überprüfen**:

1. Überprüfen Sie, ob „Read all files and folders“ in den Application Scopes aktiviert ist
2. Überprüfen Sie, ob der App Access Level auf „App + Enterprise Access“ gesetzt ist
3. Überprüfen Sie, ob tatsächlich Dateien im Box-Speicher existieren
4. Überprüfen Sie, ob das Service-Konto die entsprechenden Berechtigungen hat

Bei großen Dateimengen
----------------------

**Symptom**: Crawling dauert lange oder Timeout

**Lösung**:

Teilen Sie die Verarbeitung in den Datenspeicher-Einstellungen auf:

1. Passen Sie das Crawl-Intervall an
2. Teilen Sie in mehrere Datenspeicher auf (z.B. nach Ordner)
3. Erhöhen Sie die Anzahl der Threads mit dem Parameter ``number_of_threads``
4. Verteilen Sie die Last über die Zeitplaneinstellungen

Berechtigungen und Zugriffskontrolle
=====================================

Box-Kollaborationsberechtigungen abbilden
------------------------------------------

Geben Sie im Skript ``role=file.roles`` an. ``file.roles`` ist die Liste der Suchrollen jeder Datei (bei ``ignore_folder=false`` auch jedes Ordners). Sie wird erzeugt aus:

- den angenommenen Kollaborationen des Elements und aller übergeordneten Ordner sowie dem Eigentümer des Elements (ausstehende und abgelehnte Kollaborationen sowie die Uploader-Rolle gewähren nichts)
- ``default_permissions``
- ``company_shared_link_role``, wenn der freigegebene Link des Elements für das gesamte Unternehmen offen ist
- dem Feld „Berechtigungen“ der Datenspeicher-Konfiguration

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    created=file.created_at
    last_modified=file.modified_at

.. note::
   ``file.api.collaborationRoles``, eine ältere Form, gibt nur die Rollen aus den eigenen Kollaborationen der Datei zurück: nicht die der übergeordneten Ordner, nicht ``default_permissions``, ``company_shared_link_role`` oder das Feld „Berechtigungen“. ``file.api`` gibt es nur bei Dateien. Mit ``ignore_folder=false`` schlägt ein Skript, das es verwendet, daher bei jedem Ordner fehl.

Um allen Dateien eine feste Rolle zuzuweisen, geben Sie diese wie folgt an:

::

    role="Rbox-users"

.. note::
   Der Wert von ``role`` im Skript wird unverändert indexiert. Geben Sie die Suchrolle an
   (``R`` + Rollenname, ``2`` + Gruppenname, ``1`` + Benutzername), nicht die Schreibweise
   ``{role}name`` aus dem Feld „Berechtigungen“. Eine Zeichenkette gilt als einzelne Rolle
   und wird nicht an Kommas oder Semikolons getrennt.

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-dropbox` - Dropbox-Konnektor
- :doc:`ds-gsuite` - Google Workspace-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- `Box Developer Documentation <https://developer.box.com/>`_
- `Box Platform Authentication <https://developer.box.com/guides/authentication/>`_
