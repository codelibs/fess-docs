==================================
Microsoft 365-Konnektor
==================================

Übersicht
=========

Der Microsoft 365-Konnektor bietet die Funktionalität, Daten von Microsoft 365-Diensten (OneDrive, OneNote, Teams, SharePoint, Outlook-E-Mail) abzurufen und im |Fess|-Index zu registrieren.

Für diese Funktion ist das Plugin ``fess-ds-microsoft365`` erforderlich.

.. note::

   Der SharePoint, den dieser Konnektor anspricht, ist SharePoint Online (Microsoft 365).
   Zum Crawling einer On-Premises-Installation von SharePoint Server (2013, 2016, 2019,
   Subscription Edition) verwenden Sie :doc:`ds-sharepoint`.

Unterstützte Dienste
====================

- **OneDrive**: Benutzer-Drives, Gruppen-Drives, freigegebene Dokumente
- **OneNote**: Notizbücher (Site, Benutzer, Gruppe)
- **Teams**: Kanäle, Nachrichten, Chats
- **SharePoint Document Libraries**: Dokumentbibliothek-Metadaten
- **SharePoint Lists**: Listen und Listenelemente
- **SharePoint Pages**: Site-Seiten, Nachrichtenartikel
- **Outlook-E-Mail** (Experimental): Nachrichtentexte der angegebenen Postfächer (siehe „Outlook-E-Mail (Experimental)“ weiter unten)

Voraussetzungen
===============

1. Die Installation des Plugins ist erforderlich
2. Eine Azure AD-Anwendungsregistrierung ist erforderlich
3. Microsoft Graph API-Berechtigungen und Administratoreinwilligung sind erforderlich
4. Java 21, |Fess| 15.2.0 oder höher

Plugin-Installation
-------------------

Methode 1: JAR-Datei direkt platzieren

::

    # Aus dem CodeLibs-Repository herunterladen (ab 15.8.0 nicht auf Maven Central verfügbar)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # Platzieren
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # oder
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

Methode 2: Aus Quellcode erstellen

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

Starten Sie |Fess| nach der Installation neu.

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
     - Microsoft 365 OneDrive
   * - Handler-Name
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - Aktiviert
     - Ein

.. warning::

   Die Maske „Neu erstellen“ füllt das Feld „Berechtigungen“ mit ``{role}guest`` vor. Die Datenspeicher für OneDrive, OneNote, Teams, SharePoint-Dokumentbibliotheken, SharePoint-Listen und SharePoint-Seiten fügen den Wert von „Berechtigungen“ zu den Rollen jedes Dokuments hinzu (``file.roles``, ``message.roles`` usw.). Bleibt er stehen, kann jeder, auch ohne Anmeldung, jedes Dokument finden, einschließlich Dateien in persönlichen OneDrive-Laufwerken und Teams-Chatnachrichten. Sollen die Berechtigungen von Microsoft 365 gelten, entfernen Sie ``{role}guest`` aus dem Feld „Berechtigungen“ und crawlen Sie erneut. SharePoint-Listen, SharePoint-Seiten und OneNote-Website-Notizbücher erhalten keine Berechtigungen von Microsoft 365: Nennen Sie ihre Leser in ``default_permissions`` oder „Berechtigungen“, sonst kann sie niemand finden. Der Datenspeicher für Outlook-E-Mail bricht bei einer Gastrolle mit einem Fehler ab (siehe „Outlook-E-Mail (Experimental)“).

Parameter-Einstellungen (gemeinsam)
-----------------------------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

Gemeinsame Parameterliste
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``tenant``
     - Ja
     - Azure AD Mandanten-ID
   * - ``client_id``
     - Ja
     - Client-ID der App-Registrierung
   * - ``client_secret``
     - Ja (nicht nötig, wenn ``username`` und ``password`` gesetzt sind)
     - Client-Secret der App-Registrierung
   * - ``username``
     - Nein
     - Benutzername für die delegierte Authentifizierung. Für ``OneNoteDataStore`` erforderlich (siehe unten „Erforderliche Berechtigungen nach Datenspeicher“)
   * - ``password``
     - Nein
     - Passwort für die delegierte Authentifizierung. Immer zusammen mit ``username`` angeben
   * - ``number_of_threads``
     - Nein
     - Anzahl paralleler Verarbeitungs-Threads (Standard: 1)
   * - ``ignore_error``
     - Nein
     - Bei Fehler Verarbeitung fortsetzen (Standard: false)
   * - ``max_content_length``
     - Nein
     - Maximale Größe des abgerufenen Inhalts (Standard: -1, unbegrenzt)
   * - ``cache_size``
     - Nein
     - Cache-Größe für Benutzer- und Gruppeninformationen (Standard: 10000)
   * - ``proxy_host``
     - Nein
     - HTTP-Proxy-Host
   * - ``proxy_port``
     - Nein
     - HTTP-Proxy-Port
   * - ``proxy_username``
     - Nein
     - Proxy-Authentifizierungsbenutzername
   * - ``proxy_password``
     - Nein
     - Proxy-Authentifizierungspasswort

Azure AD-Anwendungsregistrierung
================================

1. Anwendung im Azure Portal registrieren
-----------------------------------------

Öffnen Sie Azure Active Directory unter https://portal.azure.com:

1. Klicken Sie auf „App-Registrierungen“ -> „Neue Registrierung“
2. Geben Sie den Anwendungsnamen ein
3. Wählen Sie den unterstützten Kontotyp
4. Klicken Sie auf „Registrieren“

2. Client-Secret erstellen
--------------------------

Unter „Zertifikate und Geheimnisse“:

1. Klicken Sie auf „Neuer geheimer Clientschlüssel“
2. Legen Sie Beschreibung und Ablaufdatum fest
3. Kopieren Sie den Wert des Client-Secrets (kann später nicht mehr eingesehen werden)

3. API-Berechtigungen hinzufügen
--------------------------------

Unter „API-Berechtigungen“:

1. Klicken Sie auf „Berechtigung hinzufügen“
2. Wählen Sie „Microsoft Graph“
3. Wählen Sie „Anwendungsberechtigungen“ (für OneNote „Delegierte Berechtigungen“; siehe unten OneNoteDataStore)
4. Fügen Sie die erforderlichen Berechtigungen hinzu (siehe unten)
5. Klicken Sie auf „Administratoreinwilligung erteilen“

Erforderliche Berechtigungen nach Datenspeicher
===============================================

OneDriveDataStore
-----------------

Erforderliche Berechtigungen:

- ``Files.Read.All``

Bedingte Berechtigungen:

- ``User.Read.All`` - bei user_drive_crawler=true
- ``Group.Read.All`` - bei group_drive_crawler=true
- ``Sites.Read.All`` - bei shared_documents_drive_crawler=true

OneNoteDataStore
----------------

.. note::

   Microsoft hat den App-only-Zugriff auf die OneNote-API von Microsoft Graph am 31. März 2025 eingestellt, daher muss sich ``OneNoteDataStore`` als Benutzer anmelden. Setzen Sie ``username`` und ``password`` nur in den Parametern der Datenspeicher-Konfiguration für OneNote; ``client_secret`` ist dort nicht nötig. Nur einen der beiden Werte anzugeben ist ein Fehler. Aktivieren Sie in der App-Registrierung „Öffentliche Clientflows zulassen“ und erteilen Sie die folgenden Berechtigungen als **delegierte** Berechtigungen mit Administratoreinwilligung. Für das Konto darf weder eine mehrstufige Authentifizierung noch eine Richtlinie für bedingten Zugriff gelten, die diese Anmeldung blockiert (verwendet wird der von Microsoft als veraltet eingestufte Flow mit Kennwort des Ressourcenbesitzers). Der Crawl erreicht nur, was dieses Konto sehen kann: Notizbücher der Sites, die es lesen kann, Notizbücher der Gruppen, in denen es Mitglied ist, und persönliche Notizbücher nur, wenn deren Besitzer sie für das Konto freigegeben haben.

Erforderliche Berechtigungen:

- ``Notes.Read.All``

Bedingte Berechtigungen:

- ``User.Read.All`` - bei user_note_crawler=true
- ``Group.Read.All`` - bei group_note_crawler=true
- ``Sites.Read.All`` - bei site_note_crawler=true

TeamsDataStore
--------------

Erforderliche Berechtigungen:

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

Bedingte Berechtigungen:

- ``Chat.Read.All`` - bei Angabe von chat_id
- ``Files.Read.All`` - bei append_attachment=true

SharePointDocLibDataStore
-------------------------

Erforderliche Berechtigungen:

- ``Files.Read.All``
- ``Sites.Read.All``

Oder ``Sites.Selected`` (bei Angabe von site_id, muss pro Site konfiguriert werden)

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

Erforderliche Berechtigungen:

- ``Sites.Read.All``

Oder ``Sites.Selected`` (bei Angabe von site_id, muss pro Site konfiguriert werden)

OutlookDataStore
----------------

Erforderliche Berechtigungen:

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read`` kann auf die gecrawlten Postfächer beschränkt werden: Statt die Berechtigung in Microsoft Entra ID zuzustimmen, weisen Sie der Anwendung die Exchange-Online-RBAC-Rolle ``Application Mail.Read`` mit einem Verwaltungsbereich zu, der diese Postfächer enthält (siehe `Rollenbasierte Zugriffssteuerung für Anwendungen <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__). Stimmen Sie ``Mail.Read`` nicht zusätzlich in Entra ID zu: Beide Zuweisungen addieren sich, sodass die Anwendung jedes Postfach lesen könnte. ``Mail.ReadBasic`` liefert keine Nachrichtentexte.

Skript-Einstellungen
====================

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Verfügbare Felder:

- ``file.name`` - Dateiname
- ``file.description`` - Dateibeschreibung
- ``file.contents`` - Textinhalt
- ``file.mimetype`` - MIME-Typ
- ``file.filetype`` - Dateityp
- ``file.created`` - Erstellungsdatum
- ``file.last_modified`` - Letztes Änderungsdatum
- ``file.size`` - Dateigröße
- ``file.web_url`` - URL zum Öffnen im Browser
- ``file.url`` - Datei-URL
- ``file.id`` - Drive-Element-ID
- ``file.ctag`` - Änderungs-Tag (cTag)
- ``file.etag`` - Entitäts-Tag (eTag)
- ``file.webdav_url`` - WebDAV-URL
- ``file.parent_id`` - ID des übergeordneten Ordners
- ``file.parent_name`` - Name des übergeordneten Ordners
- ``file.parent_path`` - Pfad des übergeordneten Ordners
- ``file.roles`` - Zugriffsberechtigungen

.. note::

   Neben den oben genannten Feldern stehen weitere Microsoft Graph-Metadatenfelder zur Verfügung, wie ``file.createdby_user``, ``file.last_modifiedby_user``, ``file.image``,
   ``file.video`` und ``file.special_folder``.

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

Verfügbare Felder:

- ``notebook.name`` - Notizbuchname
- ``notebook.contents`` - Integrierter Inhalt von Abschnitten und Seiten, einschließlich derer in Abschnittsgruppen
- ``notebook.size`` - Inhaltsgröße (Zeichenanzahl)
- ``notebook.created`` - Erstellungsdatum
- ``notebook.last_modified`` - Letztes Änderungsdatum
- ``notebook.web_url`` - URL zum Öffnen im Browser
- ``notebook.roles`` - Zugriffsberechtigungen

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

Verfügbare Felder:

- ``message.title`` - Nachrichtentitel
- ``message.content`` - Nachrichteninhalt
- ``message.body`` - Nachrichtentext (Rohdaten einschließlich HTML)
- ``message.subject`` - Betreff der Nachricht
- ``message.summary`` - Zusammenfassung der Nachricht
- ``message.importance`` - Wichtigkeit
- ``message.from`` - Absenderinformationen
- ``message.created_date_time`` - Erstellungsdatum
- ``message.last_modified_date_time`` - Letztes Änderungsdatum
- ``message.last_edited_date_time`` - Zuletzt bearbeitetes Datum
- ``message.deleted_date_time`` - Löschdatum
- ``message.web_url`` - URL zum Öffnen im Browser
- ``message.id`` - Nachrichten-ID
- ``message.etag`` - Entitäts-Tag
- ``message.locale`` - Gebietsschema
- ``message.chat_id`` - Chat-ID
- ``message.reply_to_id`` - ID der übergeordneten Nachricht
- ``message.channel_identity`` - Kanalidentifikation (Team-ID und Kanal-ID)
- ``message.mentions`` - Erwähnungsinformationen
- ``message.attachments`` - Anhangsinformationen
- ``message.replies`` - Antwortnachrichten
- ``message.hosted_contents`` - Inline-Inhalte (z. B. Bilder)
- ``message.roles`` - Zugriffsberechtigungen

Felder der obersten Ebene (nur bei Kanalnachrichten gesetzt):

- ``team`` - Team (``Group``-Objekt aus Microsoft Graph)
- ``channel`` - Kanal (``Channel``-Objekt aus Microsoft Graph)
- ``parent`` - Übergeordnete Nachricht (bei Antwortnachrichten gesetzt)

Mitglieder und Berechtigungen:

- Die Rollen eines freigegebenen Kanals stammen von allen seinen Mitgliedern (``allMembers``), einschließlich derer der Teams, mit denen er geteilt ist, und Mitgliedern anderer Mandanten.
- Ein Chat wird als ein Dokument indiziert; ein Mitglied erhält daher nur dann eine Rolle, wenn der mit ihm geteilte Verlauf (``visibleHistoryStartDateTime``) bis zur ersten Nachricht zurückreicht, Systemereignisse ausgenommen. Wer nur mit einem Teil des Verlaufs hinzugefügt wurde, findet den Chat nicht.

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

Verfügbare Felder:

- ``doclib.name`` - Name der Dokumentbibliothek
- ``doclib.description`` - Beschreibung der Bibliothek
- ``doclib.content`` - Integrierter Suchinhalt
- ``doclib.created`` - Erstellungsdatum
- ``doclib.modified`` - Letztes Änderungsdatum
- ``doclib.url`` - SharePoint-URL
- ``doclib.web_url`` - URL zum Öffnen im Browser
- ``doclib.id`` - Dokumentbibliothek-ID
- ``doclib.type`` - Dokumenttyp
- ``doclib.site_name`` - Site-Name
- ``doclib.site_url`` - Site-URL
- ``doclib.roles`` - Zugriffsberechtigungen

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Verfügbare Felder:

- ``item.title`` - Titel des Listenelements
- ``item.content`` - Textinhalt
- ``item.created`` - Erstellungsdatum
- ``item.modified`` - Letztes Änderungsdatum
- ``item.url`` - SharePoint-URL
- ``item.web_url`` - URL zum Öffnen im Browser
- ``item.id`` - Listenelement-ID
- ``item.content_type`` - Inhaltstyp
- ``item.fields`` - Map aller Felder
- ``item.roles`` - Zugriffsberechtigungen

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

Verfügbare Felder:

- ``page.title`` - Seitentitel
- ``page.content`` - Seiteninhalt
- ``page.created`` - Erstellungsdatum
- ``page.modified`` - Letztes Änderungsdatum
- ``page.url`` - SharePoint-URL
- ``page.web_url`` - URL zum Öffnen im Browser
- ``page.id`` - Seiten-ID
- ``page.description`` - Seitenbeschreibung
- ``page.author`` - Ersteller
- ``page.type`` - Seitentyp (news/article/page)
- ``page.site_name`` - Site-Name
- ``page.site_url`` - Site-URL
- ``page.promotion_state`` - Promotionsstatus
- ``page.roles`` - Zugriffsberechtigungen

Nicht veröffentlichte Seiten: Indiziert wird nur eine Seite, deren ``publishingState.level`` ``published`` ist oder für die Graph keine Stufe meldet.
Eine ausgecheckte Seite (ein Entwurf oder eine veröffentlichte Seite mit unveröffentlichten Änderungen) wird übersprungen, weil Graph die neueste Version liefert und die veröffentlichte nicht lesbar ist.
Ein Dokument aus einem früheren Crawl bleibt bis zu seinem Ablaufdatum erhalten. Mit ``keep_expires_docs=false`` in den Parametern wird es nach dem nächsten erfolgreichen Crawl gelöscht.

Outlook-E-Mail
--------------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

Verfügbare Felder:

- ``mail.title`` - Betreff
- ``mail.content`` - Nachrichtentext als Text
- ``mail.from`` - Absender als ``Name <Adresse>``
- ``mail.to`` - Empfänger, kommagetrennt
- ``mail.cc`` - Cc-Empfänger, kommagetrennt (Bcc wird nicht gelesen)
- ``mail.mailbox`` - Benutzerprinzipalname des Postfachs
- ``mail.id`` - Nachrichten-ID
- ``mail.web_url`` - Link, der die Nachricht in Outlook im Web öffnet
- ``mail.roles`` - Zugriffsberechtigungen
- ``mail.received_date_time`` - Empfangsdatum und -uhrzeit
- ``mail.sent_date_time`` - Sendedatum und -uhrzeit
- ``mail.created_date_time`` - Erstellungsdatum und -uhrzeit
- ``mail.last_modified_date_time`` - Datum und Uhrzeit der letzten Änderung

Zusätzliche Parameter nach Datenspeicher
========================================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Jede Datei eines Gruppenlaufwerks von Microsoft 365 (``group_drive_crawler``) erhält zusätzlich zu den Rollen aus den eigenen Berechtigungen der Datei die Rolle der Gruppe. Eine Datei oder ein Ordner, der nur für einige Mitglieder der Gruppe freigegeben ist, kann daher von allen Mitgliedern gefunden werden. Um solche Dateien nicht zu indexieren, schließen Sie sie mit ``exclude_pattern`` aus. Dieser reguläre Ausdruck muss zur gesamten URL einer Datei passen (``file.url``, prozentkodiert), zum Beispiel ``exclude_pattern=.*/Confidential/.*``. Das Muster gilt für jedes Laufwerk, das die Datenspeicher-Konfiguration crawlt.

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
-----------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

Outlook-E-Mail
--------------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``mailboxes``
     - Ja
     - Kommagetrennte Liste der zu crawlenden Postfächer: Benutzerprinzipalnamen oder Objekt-IDs. Eine Einstellung für alle Postfächer gibt es nicht
   * - ``default_permissions``
     - Nein
     - Berechtigungen, die jeder Nachricht dieser Datenspeicher-Konfiguration hinzugefügt werden. Alle hier Genannten können jedes Postfach der Konfiguration lesen

``tenant``, ``client_id`` und ``client_secret`` sind ebenfalls erforderlich; ``username`` und ``password`` werden nicht akzeptiert. Die Proxy-Parameter gelten. ``number_of_threads``, ``ignore_error``, ``include_pattern`` und ``exclude_pattern`` werden nicht verwendet: Die Postfächer werden nacheinander gelesen.

Outlook-E-Mail (Experimental)
=============================

``OutlookDataStore`` indexiert die Nachrichtentexte der in ``mailboxes`` genannten Postfächer, ein Dokument je Nachricht und Postfach. Er ist ab Version 15.11 im Plugin ``fess-ds-microsoft365`` enthalten.

.. note::

   Dieser Datenspeicher ist neu und als experimentell (Experimental) eingestuft. Parameter und Verhalten können sich künftig ändern. Bitte senden Sie Problemberichte und Funktionswünsche an die `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__ des Repositories.

Wer eine Nachricht lesen darf
-----------------------------

Jede Nachricht wird mit folgenden Rollen indexiert:

- dem Konto ihres Postfachs (Objekt-ID und Benutzerprinzipalname; ein Benutzer, der sich unter einem anderen Namen bei |Fess| anmeldet, etwa einem Active-Directory-Kurznamen, stimmt nicht überein)
- ``default_permissions``
- dem Feld „Berechtigungen“ der Datenspeicher-Konfiguration

Stellvertretungen, Mitglieder und Ordnerfreigaben werden nicht aus Microsoft 365 gelesen. Behalten Sie ``role=mail.roles`` im Skript; ohne diese Zeile hat ein Dokument nur das Feld „Berechtigungen“, und eine Nachricht, die ganz ohne Rolle indexiert würde, lässt den Crawl fehlschlagen.

.. warning::

   Entfernen Sie ``{role}guest`` aus dem Feld „Berechtigungen“, das die Maske „Neu erstellen“ vorausfüllt. Enthält „Berechtigungen“ oder ``default_permissions`` eine Gastrolle, bricht der Crawl mit einem Fehler ab, bevor er etwas liest.

- **Persönliche Postfächer**: Lassen Sie „Berechtigungen“ und ``default_permissions`` leer, damit nur der Inhaber die Nachrichten findet.
- **Ein freigegebenes Postfach**: Geben Sie ihm eine eigene Datenspeicher-Konfiguration und nennen Sie seine Leser unter „Berechtigungen“. Sein eigenes Konto erhält wie jedes Postfach eine Rolle; ist die Anmeldung für dieses Konto gesperrt, wie Microsoft es für freigegebene Postfächer empfiehlt, hat niemand diese Rolle.
- Alle unter „Berechtigungen“ oder ``default_permissions`` Genannten können jedes Postfach der Konfiguration lesen. Mischen Sie daher persönliche und freigegebene Postfächer nicht in einer Konfiguration.

Was gelesen wird
----------------

Es werden alle E-Mail-Ordner jedes Postfachs gelesen, außer Entwürfen und den Nachrichten direkt in Junk-E-Mail oder Gelöschte Elemente. Nachrichten in Unterordnern dieser beiden Ordner werden indexiert. Dieselbe Nachricht in zwei Postfächern ergibt zwei Dokumente mit jeweils eigenen Lesern.

Einschränkungen bei Outlook-E-Mail
----------------------------------

- Es gibt weder eine Datumsbeschränkung noch ein inkrementelles Crawling: Jeder Lauf liest und indexiert alle Nachrichten; Änderungen und Löschungen erscheinen beim nächsten Lauf.
- Ein Crawl, bei dem ein Postfach oder eine Nachricht fehlschlägt, endet mit einem Fehler, verzeichnet eine Fehler-URL und löscht keine alten Dokumente. Solange etwas fehlschlägt, bleiben gelöschte E-Mails, entfernte Postfächer und entfernte Leser durchsuchbar, bis ein Crawl erfolgreich ist oder ihre Dokumente ablaufen: Korrigieren Sie den Eintrag oder entfernen Sie ihn.
- Als Leser gelten die des letzten erfolgreichen Crawls. Ein Benutzerprinzipalname, der später an eine andere Person vergeben wird, passt bis dahin zu den alten Dokumenten.
- Wird eine Nachricht verschoben oder gelöscht, während ihr Postfach aufgelistet wird, kann eine andere bis zum nächsten Lauf fehlen.
- Es wird nur der Nachrichtentext indexiert, keine Anhänge. Verschlüsselte oder rechtegeschützte E-Mails haben möglicherweise keinen lesbaren Text.
- Kalender, Kontakte, Postfächer von Microsoft-365-Gruppen und Archivpostfächer werden nicht gecrawlt.
- ``keep_expires_docs`` ist ``false``, sofern Sie es nicht setzen, damit Dokumente mit veralteten Rollen beim nächsten erfolgreichen Crawl entfernt werden.

Anwendungsbeispiele
===================

Alle OneDrive-Drives crawlen
-----------------------------

Parameter:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

Skript:

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Teams-Nachrichten eines bestimmten Teams crawlen
------------------------------------------------

Parameter:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

Skript:

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

SharePoint-Listen crawlen
-------------------------

Parameter:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

Skript:

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Fehlerbehebung
==============

Authentifizierungsfehler
------------------------

**Symptom**: ``Authentication failed`` oder ``Insufficient privileges``

**Zu überprüfen**:

1. Überprüfen Sie, ob Mandanten-ID, Client-ID und Client-Secret korrekt sind
2. Überprüfen Sie, ob die erforderlichen API-Berechtigungen im Azure Portal erteilt wurden
3. Überprüfen Sie, ob die Administratoreinwilligung erteilt wurde
4. Überprüfen Sie das Ablaufdatum des Client-Secrets

API-Ratenbegrenzungsfehler
--------------------------

**Symptom**: ``429 Too Many Requests``

**Lösung**:

1. Reduzieren Sie ``number_of_threads`` (auf 1 oder 2 setzen)
2. Verlängern Sie das Crawl-Intervall
3. Setzen Sie ``ignore_error=true`` zur Fortsetzung der Verarbeitung

Keine Daten abrufbar
--------------------

**Symptom**: Crawling erfolgreich, aber 0 Dokumente

**Zu überprüfen**:

1. Überprüfen Sie, ob die Zieldaten existieren
2. Überprüfen Sie, ob die API-Berechtigungen korrekt konfiguriert sind
3. Überprüfen Sie die Einstellungen der Benutzer-/Gruppen-Drive-Crawler
4. Überprüfen Sie die Protokolle auf Fehlermeldungen

SharePoint-Site-ID ermitteln
----------------------------

Mit PowerShell:

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

Oder mit Microsoft Graph API:

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

Crawling großer Datenmengen
---------------------------

**Lösung**:

1. In mehrere Datenspeicher aufteilen (nach Site, Drive usw.)
2. Last über Zeitplaneinstellungen verteilen
3. ``number_of_threads`` für parallele Verarbeitung anpassen
4. Nur bestimmte Ordner/Sites crawlen

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-gsuite` - Google Workspace-Konnektor
- :doc:`ds-sharepoint` - SharePoint Server-Konnektor (On-Premises)
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
