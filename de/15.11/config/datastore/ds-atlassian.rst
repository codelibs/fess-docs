==================================
Atlassian-Konnektor
==================================

Übersicht
=========

Der Atlassian-Konnektor bietet die Funktionalität, Daten von Atlassian-Produkten (Jira, Confluence) abzurufen und im |Fess|-Index zu registrieren.

Diese Funktion erfordert das Plugin ``fess-ds-atlassian``.

Unterstützte Produkte
=====================

- Jira (Cloud / Server / Data Center)
- Confluence (Cloud / Server / Data Center)

Voraussetzungen
===============

1. Plugin-Installation ist erforderlich
2. Entsprechende Anmeldedaten für Atlassian-Produkte sind erforderlich
3. Für Cloud-Version ist OAuth 2.0, für Server-Version ist OAuth 1.0a oder Basic-Authentifizierung verfügbar

Plugin-Installation
-------------------

Installieren Sie über „System“ -> „Plugin“ in der Verwaltungsoberfläche:

1. Laden Sie ``fess-ds-atlassian-X.X.X.jar`` aus dem `CodeLibs-Repository <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ herunter (ab Version 15.8.0 nicht mehr auf Maven Central verfügbar)
2. Laden Sie es hoch und installieren Sie es über die Plugin-Verwaltung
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
     - Company Jira/Confluence
   * - Handler-Name
     - JiraDataStore oder ConfluenceDataStore
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

Beispiel für Cloud-Version (OAuth 2.0):

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Beispiel für Server-Version (Basic-Authentifizierung):

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Beispiel für Server-Version (OAuth 1.0a):

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

Parameterliste
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``home``
     - Ja
     - URL der Atlassian-Instanz
   * - ``deployment``
     - Nein
     - ``cloud`` für Atlassian Cloud, ``datacenter`` für Data Center oder Server (``data_center`` und ``dc`` werden ebenfalls akzeptiert). Wenn nicht angegeben, wird ein Hostname mit der Endung ``.atlassian.net`` als Cloud und jeder andere als Data Center behandelt.
   * - ``is_cloud``
     - Nein
     - **Veraltet** (verwenden Sie ``deployment``). ``true`` für Cloud, ``false`` für Data Center / Server. Wird weiterhin ausgewertet und schreibt eine Warnung ins Protokoll; bei Angabe beider Parameter hat ``deployment`` Vorrang. Wird in 16.0 entfernt.
   * - ``auth_type``
     - Ja
     - Authentifizierungstyp: ``oauth``, ``oauth2``, ``basic``, ``pat``
   * - ``oauth.consumer_key``
     - Bei OAuth 1.0a
     - Consumer Key (normalerweise ``OauthKey``)
   * - ``oauth.private_key``
     - Bei OAuth 1.0a
     - RSA Private Key (PEM-Format)
   * - ``oauth.secret``
     - Bei OAuth 1.0a
     - Verification Code
   * - ``oauth.access_token``
     - Bei OAuth 1.0a
     - Zugriffstoken
   * - ``oauth2.client_id``
     - Bei OAuth 2.0
     - Client-ID
   * - ``oauth2.client_secret``
     - Bei OAuth 2.0
     - Client-Secret
   * - ``oauth2.access_token``
     - Bei OAuth 2.0
     - Zugriffstoken
   * - ``oauth2.refresh_token``
     - Nein
     - Aktualisierungstoken (OAuth 2.0)
   * - ``oauth2.token_url``
     - Nein
     - Token-URL (OAuth 2.0, Standard: ``https://auth.atlassian.com/oauth/token``)
   * - ``oauth2.grant_type``
     - Nein
     - Grant-Typ (OAuth 2.0): ``authorization_code`` (Standard) oder ``client_credentials``. Bei ``client_credentials`` sind nur ``oauth2.client_id`` und ``oauth2.client_secret`` erforderlich; die erhaltenen Tokens werden nicht in die Konfiguration des Datenspeichers zurückgeschrieben.
   * - ``basic.username``
     - Bei Basic-Authentifizierung
     - Benutzername
   * - ``basic.password``
     - Bei Basic-Authentifizierung
     - Passwort
   * - ``pat.token``
     - Bei PAT-Authentifizierung
     - Persönliches Zugriffstoken (``auth_type=pat``, nur Data Center)
   * - ``user_name``
     - Für die Rechtesynchronisation
     - Womit ein |Fess|-Benutzer bezeichnet wird. Cloud: ``email`` oder ``account_id``. Data Center: ``username`` oder ``email``. Siehe „Synchronisation der Berechtigungen (Experimental)“
   * - ``default_permissions``
     - Nein
     - Rechtesynchronisation: Berechtigungen, die jedem Dokument hinzugefügt werden (z. B. ``{role}admin``)
   * - ``public_permissions``
     - Nein
     - Rechtesynchronisation für Jira: Berechtigungen für die Dokumente von Vorgängen, die jeder einschließlich anonymer Benutzer ansehen darf (z. B. ``{role}guest``)
   * - ``max_permissions``
     - Nein
     - Rechtesynchronisation in der Cloud: höchste Zahl von Benutzern und Gruppen für einen Vorgang mit Sicherheitsstufe oder einen eingeschränkten Inhalt (Standard: ``1000``)
   * - ``jira.jql``
     - Nein
     - JQL (nur Jira, erweiterte Suchbedingungen). Wenn nicht angegeben, werden alle Issues (``created is not empty``) berücksichtigt.
   * - ``jira.max_results``
     - Nein
     - Maximale Ergebnisse pro Jira-API-Anfrage (Standard: ``50``, nur Jira)
   * - ``confluence.limit``
     - Nein
     - Maximale Inhalte pro Confluence-API-Anfrage (Standard: ``25``, nur Confluence)
   * - ``issue.jql``
     - Nein
     - **Veraltet** (verwenden Sie ``jira.jql``). Wird weiterhin ausgewertet und schreibt eine Warnung ins Protokoll; bei Angabe beider Parameter hat der neue Name Vorrang. Wird in 16.0 entfernt.
   * - ``issue_max_results``
     - Nein
     - **Veraltet** (verwenden Sie ``jira.max_results``). Behandlung wie oben.
   * - ``content_limit``
     - Nein
     - **Veraltet** (verwenden Sie ``confluence.limit``). Behandlung wie oben.
   * - ``ignore_error``
     - Nein
     - Verarbeitung bei Fehlern fortsetzen (Standard: ``true``)
   * - ``include_pattern``
     - Nein
     - URL-Einschlussmuster (Regex)
   * - ``exclude_pattern``
     - Nein
     - URL-Ausschlussmuster (Regex)
   * - ``number_of_threads``
     - Nein
     - Anzahl der Threads für parallele Verarbeitung (Standard: ``1``)
   * - ``proxy_host``
     - Nein
     - HTTP-Proxy-Hostname
   * - ``proxy_port``
     - Nein
     - HTTP-Proxy-Portnummer
   * - ``connection_timeout``
     - Nein
     - HTTP-Verbindungs-Timeout (Millisekunden, Standard: ``20000``)
   * - ``read_timeout``
     - Nein
     - HTTP-Lese-Timeout (Millisekunden, Standard: ``60000``)
   * - ``read_interval``
     - Nein
     - Mindestabstand zwischen API-Anfragen (in Millisekunden, Standard: ``0``). Der Abstand gilt gemeinsam für alle Threads und bleibt daher auch bei ``number_of_threads`` größer als ``1`` erhalten.

Skript-Einstellungen
--------------------

Für Jira
~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

Verfügbare Felder:

- ``issue.view_url`` - URL des Issues
- ``issue.summary`` - Issue-Zusammenfassung
- ``issue.description`` - Issue-Beschreibung
- ``issue.comments`` - Issue-Kommentare
- ``issue.last_modified`` - Letztes Änderungsdatum
- ``issue.roles`` - Rollen derer, die den Vorgang lesen dürfen (siehe „Synchronisation der Berechtigungen (Experimental)“)

Für Confluence
~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

Verfügbare Felder:

- ``content.view_url`` - URL der Seite
- ``content.title`` - Seitentitel
- ``content.body`` - Seiteninhalt
- ``content.comments`` - Seitenkommentare
- ``content.last_modified`` - Letztes Änderungsdatum
- ``content.roles`` - Rollen derer, die den Inhalt lesen dürfen (nur Cloud; siehe „Synchronisation der Berechtigungen (Experimental)“)

.. note::
   Der Confluence-Konnektor ruft sowohl reguläre Seiten (page) als auch Blog-Beiträge (blogpost) ab.

Synchronisation der Berechtigungen (Experimental)
=================================================

``JiraDataStore`` kann jedem Dokument die Berechtigungen seines Vorgangs geben, ``ConfluenceDataStore`` die Ansichtsberechtigungen der Seite oder des Blogbeitrags.
Die Funktion ist aktiv, sobald ein Skript ``issue.roles`` oder ``content.roles`` verwendet; einen Parameter zum Einschalten gibt es nicht.
Ohne diese Verwendung bleibt das Verhalten unverändert.
Die Rechtesynchronisation für Confluence gibt es nur für die Cloud: Verwendet ein Skript unter Data Center ``content.roles``, schlägt der Crawl fehl.

Parameter:

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

Skript (für Jira; für Confluence ``role=content.roles``):

::

    role=issue.roles

``public_permissions`` wird nur von Jira verwendet.

.. warning::

   Entfernen Sie ``{role}guest`` aus dem Feld „Berechtigungen“ der Datenspeicherkonfiguration. Eine neue Konfiguration ist damit vorbelegt;
   bleibt der Wert stehen, erscheinen alle Vorgänge und Inhalte auch in Suchen nicht angemeldeter Benutzer.

``default_permissions`` und der Wert des Felds „Berechtigungen“ werden zu den Berechtigungen der Quelle hinzugefügt.
Gruppennamen werden wie in Atlassian verwendet, die |Fess|-Benutzer brauchen also Gruppen mit denselben Namen (etwa aus LDAP oder einem SSO-Anbieter).
Atlassian Cloud verbirgt E-Mail-Adressen häufig. Mit ``user_name=email`` wird ein Benutzer, dessen Adresse nicht lesbar ist, ausgelassen und protokolliert;
``account_id`` hängt davon nicht ab.

Es gelten die Berechtigungen zum Zeitpunkt des Crawls; crawlen Sie regelmäßig, damit Änderungen wirksam werden.
Verwendet ein Skript die Rollen, gilt ``keep_expires_docs=false``, sofern Sie den Parameter nicht selbst setzen, und ein erfolgreicher Crawl
löscht die Dokumente, die er nicht gelesen hat.

Berechtigungen in Jira
----------------------

``issue.roles`` enthält diejenigen, die im Berechtigungsschema des Projekts **Projekte durchsuchen** (Browse Projects) haben.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Berechtigungsinhaber
     - Zum Dokument hinzugefügt
   * - Gruppe
     - Die Gruppe
   * - Benutzer, Projektleitung, Autor, aktueller Bearbeiter
     - Der Benutzer
   * - Projektrolle
     - Die Benutzer und Gruppen der Rolle im Projekt
   * - Anwendungszugriff
     - Die Gruppen der Anwendung bzw. aller Anwendungen bei „jeder angemeldete Benutzer“
   * - Jeder (anyone)
     - ``public_permissions``
   * - Benutzerdefiniertes Feld, Kunde eines Serviceprojekts (Portal)
     - Nichts

In der Cloud darf einen Vorgang mit Sicherheitsstufe lesen, wer sowohl das Projekt durchsuchen darf als auch in der Stufe ist.
Das Dokument erhält die Gruppen, die beide nennen, sowie die Benutzer, die nach Auflösung der Gruppen in Mitglieder in beiden enthalten sind.
``public_permissions`` wird nur hinzugefügt, wenn jeder beides darf.
Die Mitglieder einer Gruppe, die in beiden steht, werden zusätzlich als Benutzer aufgeführt, sodass eine große Gruppe ``max_permissions`` überschreiten kann.
Ein Vorgang über ``max_permissions`` oder mit einer für den Crawl-Benutzer verborgenen Stufe gilt als Vorgang mit nicht lesbaren Berechtigungen.

Folgendes wird nicht indiziert und entfernt, falls ein früherer Crawl es indiziert hat:

- unter Data Center: Vorgänge mit Sicherheitsstufe
- Vorgänge teamverwalteter Projekte (Next-Gen), deren Berechtigungen nicht lesbar sind. Jedes Projekt wird einmal protokolliert
- Vorgänge, die niemand lesen darf, wenn ``default_permissions`` und das Feld „Berechtigungen“ leer sind

Verweigert Jira die Berechtigungen eines Projekts oder Vorgangs (etwa mit 403 oder 404) oder antwortet es unerwartet, erhalten dessen Dokumente nur ``default_permissions``; ist dieser leer, werden sie nicht indiziert.
Ein vorübergehender Fehler (Netzwerkfehler oder 401, 408, 429 bzw. 5xx nach den Wiederholungen) sowie eine abgeschnittene Liste von Vorgängen, Gruppenmitgliedern oder Mitgliedern einer Sicherheitsstufe lassen den Crawl fehlschlagen, sodass deswegen kein Dokument entfernt wird.
Auf eine Gruppe oder Rolle beschränkte Kommentare und interne Kommentare von Serviceprojekten sind nicht in ``issue.comments`` enthalten.
Unter Data Center ist ein Kommentar eines Serviceprojekts nur enthalten, wenn er als öffentlich markiert ist.

Der Crawl-Benutzer benötigt die globale Berechtigung **Jira verwalten** (Administer Jira) und muss die Vorgänge ansehen können.
Mit OAuth 2.0 sind die Scopes ``read:jira-work``, ``read:jira-user`` und ``manage:jira-configuration`` erforderlich.
Sind die Berechtigungs-Endpunkte gesperrt oder die Mitglieder einer Sicherheitsstufe nicht lesbar, schlägt der Crawl fehl, bevor etwas gespeichert wird.

Berechtigungen in Confluence (Cloud)
------------------------------------

Einen Inhalt darf lesen, wer seinen Bereich ansehen darf und in jeder Ansichtseinschränkung genannt ist, die für ihn gilt:
die eigene und bei Seiten die aller übergeordneten Seiten, Ordner, Whiteboards und Datenbanken. Ein Blogbeitrag erbt nichts.
Eine Ansichtseinschränkung nennt, wer ansehen und wer bearbeiten darf; eine reine Bearbeitungseinschränkung engt nicht ein, wer ansehen darf.
Gibt es nur eine einschränkende Ebene, erhält das Dokument deren Benutzer und Gruppen.
Bei mehreren erhält es die Gruppen, die alle nennen, und die Benutzer, die nach Auflösung der Gruppen in Mitglieder in allen enthalten sind.

- Gelesen werden nur Benutzer und Gruppen mit der Bereichsberechtigung zum Ansehen. Zugriff für anderes, etwa eine Bereichsrolle oder eine Benutzerklasse (alle lizenzierten Benutzer, anonyme Benutzer), gewährt nichts; anonymer Zugriff ist daher nicht erkennbar und ``public_permissions`` wird nicht verwendet.
- Ist eine Ebene nicht lesbar (etwa unterhalb einer Einbettung (Smart Link)) oder hat ein eingeschränkter Inhalt mehr als ``max_permissions`` Benutzer und Gruppen, erhält das Dokument nur ``default_permissions``.
- Ein Inhalt ohne Rollen wird nicht indiziert und entfernt, falls ein früherer Crawl ihn indiziert hat.
- Der Crawl schlägt fehl, wenn eine Liste von Inhalten, Einschränkungen, übergeordneten Inhalten, Bereichsberechtigungen oder Gruppenmitgliedern abgeschnitten ist oder das Lesen einer Berechtigung vorübergehend fehlschlägt (Netzwerkfehler oder 401, 408, 429 bzw. 5xx nach den Wiederholungen), sodass deswegen kein Dokument entfernt wird.
- Text und Kommentare werden aus dem Speicherformat statt aus der gerenderten Seite erzeugt; Text, den Makros wie *Include Page* oder *Excerpt Include* aus anderen Inhalten übernehmen, wird daher nicht indiziert.
- Kommentare lassen sich nicht einzeln einschränken und sind daher alle enthalten.

Der Crawl-Benutzer muss die zu indizierenden Bereiche und Inhalte ansehen können.
Mit OAuth 2.0 sind zusätzlich zu den Scopes der Inhaltssuche folgende erforderlich: ``read:space:confluence``, ``read:page:confluence``,
``read:content.metadata:confluence``, ``read:folder:confluence``, ``read:whiteboard:confluence``, ``read:database:confluence``,
``read:confluence-groups`` und ``read:confluence-user``.
Sind die Berechtigungen überhaupt nicht lesbar, schlägt der Crawl fehl, bevor etwas gespeichert wird.

OAuth 2.0-Authentifizierung einrichten
======================================

Für Cloud-Version (empfohlen)
-----------------------------

1. Erstellen Sie eine Anwendung in der Atlassian Developer Console
2. Erhalten Sie OAuth 2.0-Anmeldedaten
3. Konfigurieren Sie die erforderlichen Scopes:

   - Jira: ``read:jira-work``, ``read:jira-user``
   - Confluence: ``search:confluence``, ``read:confluence-content.all``, ``read:confluence-user``
   - Die Rechtesynchronisation benötigt zusätzliche Scopes (siehe „Synchronisation der Berechtigungen (Experimental)“)

4. Erhalten Sie Zugriffstoken und Aktualisierungstoken

OAuth 1.0a-Authentifizierung einrichten
=======================================

Für Server-Version
------------------

1. Erstellen Sie einen Application Link in Jira oder Confluence
2. Generieren Sie ein RSA-Schlüsselpaar:

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. Registrieren Sie den öffentlichen Schlüssel im Application Link
4. Konfigurieren Sie den privaten Schlüssel in den Parametern

Basic-Authentifizierung einrichten
==================================

Einfache Einrichtung für Server-Version
---------------------------------------

.. warning::
   Basic-Authentifizierung wird aus Sicherheitsgründen nicht empfohlen. Verwenden Sie wenn möglich OAuth-Authentifizierung.

Bei Verwendung von Basic-Authentifizierung:

1. Bereiten Sie ein Benutzerkonto mit Administratorrechten vor
2. Konfigurieren Sie Benutzername und Passwort in den Parametern
3. Stellen Sie eine sichere Verbindung über HTTPS sicher

Erweiterte Suche mit JQL
========================

Filtern von Jira-Issues mit JQL
-------------------------------

Crawlen Sie nur Issues, die bestimmte Bedingungen erfüllen:

::

    # Nur bestimmtes Projekt
    jira.jql=project = "MYPROJECT"

    # Bestimmten Status ausschließen
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # Zeitraum angeben
    jira.jql=updated >= -30d

    # Kombination mehrerer Bedingungen
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

Für Details zu JQL siehe die `Atlassian JQL-Dokumentation <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_.

Anwendungsbeispiele
===================

Jira Cloud crawlen
------------------

Parameter:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

Skript:

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\nKommentare:\n" + issue.comments
    last_modified=issue.last_modified

Confluence Server crawlen
-------------------------

Parameter:

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

Skript:

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\nKommentare:\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

Fehlerbehebung
==============

Authentifizierungsfehler
------------------------

**Symptom**: ``401 Unauthorized`` oder ``403 Forbidden``

**Zu überprüfen**:

1. Überprüfen Sie die Richtigkeit der Anmeldedaten
2. Bei Cloud-Version, überprüfen Sie, ob die entsprechenden Scopes konfiguriert sind
3. Bei Server-Version, überprüfen Sie, ob der Benutzer die entsprechenden Berechtigungen hat
4. Bei OAuth 2.0, überprüfen Sie die Gültigkeit des Tokens

Verbindungsfehler
-----------------

**Symptom**: ``Connection refused`` oder Verbindungs-Timeout

**Zu überprüfen**:

1. Überprüfen Sie, ob die ``home``-URL korrekt ist
2. Überprüfen Sie die Firewall-Einstellungen
3. Überprüfen Sie, ob die Atlassian-Instanz läuft
4. Überprüfen Sie, ob der ``deployment``-Parameter korrekt eingestellt ist (oder, falls er fehlt, ob der Hostname in ``home`` zur Umgebung passt)

Keine Daten abrufbar
--------------------

**Symptom**: Crawling ist erfolgreich, aber 0 Dokumente

**Zu überprüfen**:

1. Überprüfen Sie, ob JQL zu restriktiv filtert
2. Überprüfen Sie, ob der Benutzer Lesezugriff auf die Projekte/Spaces hat
3. Überprüfen Sie die Skript-Einstellungen
4. Prüfen Sie die Protokolle auf Fehler

OAuth 2.0-Token-Aktualisierung
------------------------------

**Symptom**: Authentifizierungsfehler treten nach einiger Zeit auf

**Lösung**:

OAuth 2.0-Zugriffstokens haben ein Ablaufdatum. Durch Konfiguration des Aktualisierungstokens ist eine automatische Aktualisierung möglich:

::

    oauth2.refresh_token=your_refresh_token

Bei einer Token-Aktualisierung werden das neue Zugriffstoken und das neue Aktualisierungstoken automatisch in den Parametern der Datenspeicher-Konfiguration gespeichert, sodass nachfolgende Crawl-Vorgänge die aktualisierten Tokens verwenden (eine manuelle Aktualisierung ist nicht erforderlich).

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-database` - Datenbank-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- `Atlassian Developer <https://developer.atlassian.com/>`_
