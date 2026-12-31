=========
Allgemein
=========

Übersicht
=========

Auf dieser Verwaltungsseite können Sie die Konfiguration von |Fess| verwalten.
Sie können verschiedene Konfigurationen von |Fess| ändern, ohne |Fess| neu zu starten.
Die Einstellungen sind auf Registerkarten verteilt (System, Crawler, Protokollierung, Vorschlagen, LDAP, OpenID Connect, SAML, SPNEGO, Entra ID, Ankündigung, Benachrichtigung und Speicher). Die Registerkarten werden zusammen mit der Schaltfläche [Aktualisieren] am Ende des Formulars gespeichert.

Konfigurationsinhalt
====================

System
------

|image0|

JSON-Antwort
::::::::::::

Gibt an, ob die JSON-API aktiviert werden soll.

Anmeldung erforderlich
::::::::::::::::::::::

Gibt an, ob eine Anmeldung für die Suchfunktion erforderlich ist.

Anmeldelink anzeigen
::::::::::::::::::::

Konfiguriert, ob auf dem Suchbildschirm ein Link zur Anmeldeseite angezeigt werden soll.

Doppelte Ergebnisse ausblenden
:::::::::::::::::::::::::::::::

Legt fest, wonach die Suchergebnisse zusammengefasst werden. Eine zusammengefasste Suche liefert pro Dokumentgruppe einen Treffer.

* ``Keine``: Die Ergebnisse werden nicht zusammengefasst.
* ``Ähnlicher Inhalt``: Dokumente mit ähnlichem (nahezu doppeltem) Inhalt werden zu einem Treffer zusammengefasst.
* ``Gleicher Host``: Die Dokumente eines Hosts werden zu einem Treffer zusammengefasst.

Die Einstellung (``result.collapsed``) und die Admin-API verwenden dafür ``none``, ``minhash`` und ``host``. Von den Werten des früheren Ein/Aus-Schalters werden ``true`` und ``on`` als ``minhash`` und ``false`` als ``none`` gelesen.

Ist ``search_engine.type`` auf ``vanilla`` oder ``aws`` gesetzt, steht „Ähnlicher Inhalt“ nicht zur Auswahl, und ein gespeichertes ``minhash`` wird als ``none`` behandelt. „Gleicher Host“ benötigt kein Plugin und kann gewählt werden (siehe :doc:`../config/search-engine-type`).

Beim Zusammenfassen nach „Gleicher Host“ zählen die Trefferzahl und die Seitenzahl die Hosts, nicht die Dokumente.

Miniaturansicht anzeigen
::::::::::::::::::::::::

Konfiguriert, ob die Miniaturansicht aktiviert werden soll.

Systemeigenschaft
:::::::::::::::::

Konfiguriert die Systemeigenschaften von |Fess|.
Geben Sie im Format ``key=value`` an, eine pro Zeile.

Google Analytics 4 Mess-ID
::::::::::::::::::::::::::

Gibt die Mess-ID von Google Analytics 4 (``G-XXXXXXXXXX``) an.
Solange eine ID gesetzt ist, laden die Suchseiten das Google-Tag und senden Suchbegriffe und die IDs angeklickter Dokumente an Google.
Lassen Sie dieses Feld und die Google Tag Manager Container-ID leer, um nichts zu senden.

Google Tag Manager Container-ID
:::::::::::::::::::::::::::::::

Gibt die Container-ID von Google Tag Manager (``GTM-XXXXXXX``) an.
Es gilt dasselbe wie für die Google Analytics 4 Mess-ID: Solange eine ID gesetzt ist, laden die Suchseiten das Google-Tag.

Standard-Labelwert
:::::::::::::::::::

Beschreiben Sie den Label-Wert, der standardmäßig zur Suchbedingung hinzugefügt werden soll.
Um ihn für Rollen oder Gruppen anzugeben, fügen Sie „role:“ oder „group:“ hinzu, wie z. B. „role:admin=label1“.

Standard-Sortierwert
::::::::::::::::::::

Beschreiben Sie den Sortierwert, der standardmäßig zur Suchbedingung hinzugefügt werden soll.
Um ihn für Rollen oder Gruppen anzugeben, fügen Sie „role:“ oder „group:“ hinzu, wie z. B. „role:admin=content_length.desc“.

Virtueller Host
:::::::::::::::

Konfigurieren Sie den virtuellen Host.
Weitere Details finden Sie unter :doc:`Virtueller Host im Konfigurationshandbuch <../config/security-virtual-host>`.

Antwort für beliebtes Wort
::::::::::::::::::::::::::

Gibt an, ob die API für beliebte Wörter aktiviert werden soll.

CSV-Dateikodierung
:::::::::::::::::::

Geben Sie die Kodierung für heruntergeladene CSV-Dateien an.

Suchparameter anhängen
::::::::::::::::::::::

Aktivieren Sie dies, wenn Sie Parameter an die Suchergebnisanzeige übergeben möchten.

Suchdatei-Proxy
:::::::::::::::

Gibt an, ob der Datei-Proxy für Suchergebnisse aktiviert werden soll.

Browser-Gebietsschema verwenden
::::::::::::::::::::::::::::::::

Ist die Option aktiviert, durchsucht eine Anfrage ohne den Parameter ``lang`` auch die sprachspezifischen Felder der Browsersprache, zum Beispiel ``title_ja``. Die Option ist standardmäßig aktiviert.
Ist sie deaktiviert, werden bei einer solchen Anfrage keine sprachspezifischen Felder durchsucht. Auf Suchvorschläge hat die Option keinen Einfluss.
Ist ``query.default.languages`` gesetzt, hat diese Einstellung Vorrang (siehe :doc:`../config/search-advanced`).

SSO-Typ
:::::::

Gibt den Typ der Einmalanmeldung (Single Sign-On) an.

- **Keine**: SSO nicht verwenden
- **OpenID Connect**: OpenID Connect verwenden (erfordert das Plugin ``fess-sso-oidc``)
- **SAML**: SAML verwenden (erfordert das Plugin ``fess-sso-saml``)
- **SPNEGO**: SPNEGO verwenden (erfordert das Plugin ``fess-sso-spnego``)
- **Entra ID**: Microsoft Entra ID verwenden (erfordert das Plugin ``fess-sso-entraid``)

Theme-Einstellungen
:::::::::::::::::::

Legt die Einstellungen fest, die an das Theme übergeben werden, eine ``key=value``-Angabe pro Zeile. |Fess| interpretiert sie nicht; das Theme bestimmt die Schlüssel und ihre Bedeutung (siehe :ref:`theme-settings`). Die Einstellungen gelangen als ``theme_settings`` über die API der Suchoberfläche (``GET /api/v2/ui/config``) zum Theme.

- Ein Schlüssel beginnt mit einem Buchstaben oder einer Ziffer und besteht aus Buchstaben, Ziffern, Unterstrichen, Punkten und Bindestrichen (höchstens 64 Zeichen). ``__proto__``, ``constructor`` und ``prototype`` sind nicht erlaubt.
- Ein Wert hat höchstens 1000 Zeichen und enthält keine Steuerzeichen.
- Es können höchstens 100 Einstellungen gespeichert werden. Kommt ein Schlüssel in mehreren Zeilen vor, gilt die spätere Zeile.
- Eine Zeile, die diese Regeln verletzt, oder mehr als 100 Einstellungen werden beim Speichern abgelehnt. Wird das Feld leer gespeichert, werden die Einstellungen entfernt.
- Eine Änderung wird ohne Neustart von |Fess| wirksam.

.. warning::

   Die Werte sind für alle Benutzer der Suchoberfläche sichtbar. Geben Sie keine geheimen Daten wie Passwörter ein. Ist „Anmeldung erforderlich“ aktiviert, wird an nicht angemeldete Benutzer nichts übergeben.

Crawler
-------

|image1|

Letzte Änderung prüfen
::::::::::::::::::::::

Aktivieren Sie dies für differenzielles Crawling.

Bei HTTP/HTTPS-URLs wird, wenn der ``Last-Modified``-Wert der HEAD-Antwort keine Entscheidung
erlaubt (kein Änderungsdatum im Index, kein ``Last-Modified`` in der HEAD-Antwort oder ein anderer
Status als 200/404/410), der GET als bedingter GET mit ``If-None-Match`` (dem indexierten ``ETag``)
und/oder ``If-Modified-Since`` gesendet. Eine mit ``304 Not Modified`` beantwortete Seite wird wie
eine unveränderte Seite behandelt und nicht erneut abgerufen. Um alles erneut abzurufen, etwa nach
einer Änderung der Crawl-Einstellungen, deaktivieren Sie diese Einstellung für einen Crawl.

Antwortet eine HTTP/HTTPS-Seite, deren Dokument im Index steht, auf die HEAD-Anfrage oder den GET mit ``404`` oder ``410``, wird das Dokument aus dem Index gelöscht, und die URL wird nicht als Fehler-URL erfasst. Ein ``404`` oder ``410`` für eine URL ohne Dokument im Index wird weiterhin als Fehler-URL erfasst. Ist diese Einstellung deaktiviert, löscht ein ``404`` oder ``410`` das Dokument nicht.

Seiten, deren ``Last-Modified``-Wert der HEAD-Antwort nicht neuer ist als das im Index gespeicherte
Änderungsdatum, gelten als unverändert und werden nicht erneut abgerufen. Hat der Server einmal ein
``Last-Modified`` geliefert, das neuer ist als die tatsächliche Änderungszeit (zum Beispiel den
Zeitpunkt der Antwort), wird dieser Wert im Index gespeichert; spätere Änderungen, bei denen
``Last-Modified`` nicht über diesen Wert hinausgeht, werden dann nicht erkannt. Die Ablaufzeit von
Dokumenten, die als unverändert gelten, wird bei jedem Crawl verlängert. Solange der Crawl weiterläuft,
werden sie daher auch dann nicht erneut abgerufen, wenn die unter „Alte Dokumente löschen“ festgelegte
Frist erreicht ist. Um die Änderungen zu übernehmen, löschen Sie die betroffenen Dokumente aus dem Index
und crawlen anschließend erneut, oder deaktivieren Sie diese Einstellung für einen Crawl.

Gleichzeitige Crawler-Konfiguration
:::::::::::::::::::::::::::::::::::::

Geben Sie die Anzahl der gleichzeitig auszuführenden Crawl-Konfigurationen an.

Benutzer-Agent (User Agent)
:::::::::::::::::::::::::::

Geben Sie den Benutzer-Agent-Namen an, der vom Crawler verwendet wird.

Alte Dokumente löschen
::::::::::::::::::::::

Geben Sie die Gültigkeitsdauer von Dokumenten in Tagen an. Ein Dokument, das bei einem Crawl registriert oder aktualisiert wird, läuft diese Anzahl von Tagen nach dem Beginn des Crawls ab; wird ein Dokument beim nächsten Crawl erneut gefunden, verlängert sich seine Gültigkeit. Der Doc-Purger-Job des Schedulers (standardmäßig jede Minute ausgeführt) löscht abgelaufene Dokumente aus dem Index.

Der Standardwert ist ``3``; zulässig sind Werte von ``-1`` bis ``1000``. Bei ``-1`` wird für Dokumente, die bei späteren Crawls registriert oder aktualisiert werden, kein Ablaufdatum gesetzt (ein bereits gesetztes Ablaufdatum wird nicht verlängert).

Fehlertypen ignorieren
::::::::::::::::::::::

Fehler-URLs, die den Schwellenwert überschreiten, werden vom Crawling ausgeschlossen, aber hier angegebene Ausnahmenamen usw. werden auch dann gecrawlt, wenn sie den Schwellenwert überschreiten.

Fehleranzahlschwelle
::::::::::::::::::::

Wenn ein zu crawlendes Dokument mindestens so oft, wie hier angegeben, in Fehler-URLs aufgezeichnet wurde, wird es beim nächsten Crawl ausgeschlossen.

Protokollierung
---------------

|image2|

Suchprotokoll
:::::::::::::

Gibt an, ob die Suchprotokollierung aktiviert werden soll.

Benutzerprotokoll
:::::::::::::::::

Gibt an, ob die Benutzerprotokollierung aktiviert werden soll.

Favoritenprotokoll
::::::::::::::::::

Gibt an, ob die Favoritenprotokollierung aktiviert werden soll.

Alte Suchprotokolle löschen
:::::::::::::::::::::::::::

Löscht Suchprotokolle, die älter als die angegebene Anzahl von Tagen sind. Der Standardwert ist ``-1``; bei ``-1`` werden die Protokolle nicht gelöscht, sondern unbegrenzt aufbewahrt.
Klickprotokolle, Favoritenprotokolle und Chat-Protokolle werden nach derselben Anzahl von Tagen gelöscht.

Alte Jobprotokolle löschen
::::::::::::::::::::::::::

Löscht Jobprotokolle, die älter als die angegebene Anzahl von Tagen sind. Der Standardwert ist ``-1``; bei ``-1`` werden sie nicht gelöscht.

Alte Benutzerprotokolle löschen
:::::::::::::::::::::::::::::::

Löscht Benutzerprotokolle, die älter als die angegebene Anzahl von Tagen sind. Der Standardwert ist ``-1``; bei ``-1`` werden sie nicht gelöscht.

Bot-Namen zum Löschen von Protokollen
::::::::::::::::::::::::::::::::::::::

Geben Sie Bot-Namen an, die aus Suchprotokollen ausgeschlossen werden sollen.

Protokollebene
::::::::::::::

Geben Sie die Protokollebene für fess.log an.

Vorschlagen
-----------

|image3|

Vorschläge aus Suchbegriffen
::::::::::::::::::::::::::::

Gibt an, ob Vorschlagskandidaten aus Suchprotokollen generiert werden sollen.

Vorschläge aus Dokumenten
:::::::::::::::::::::::::

Gibt an, ob Vorschlagskandidaten aus indizierten Dokumenten generiert werden sollen.

Alte Vorschlagsinformationen löschen
:::::::::::::::::::::::::::::::::::::

Löscht Vorschlagsdaten, die älter als die angegebene Anzahl von Tagen sind.

LDAP
----

|image4|

LDAP-URL
::::::::

Geben Sie die URL des LDAP-Servers an.

Basis-DN
::::::::

Geben Sie den Basis-Distinguished-Name für die Anmeldung am Suchbildschirm an.

Bind-DN
:::::::

Geben Sie den Bind-DN des Administrators an.

Passwort
::::::::

Geben Sie das Passwort für den Bind-DN an.

Benutzer-DN
:::::::::::

Geben Sie den Distinguished-Name des Benutzers an.

Kontofilter
:::::::::::

Geben Sie z. B. den Common Name oder die UID des Benutzers an.

Gruppenfilter
:::::::::::::

Geben Sie die Filterbedingung für abzurufende Gruppen an.

memberOf-Attribut
:::::::::::::::::

Geben Sie den memberOf-Attributnamen an, der auf dem LDAP-Server verfügbar ist.
Für Active Directory ist es memberOf.
Für andere LDAP-Server kann es isMemberOf sein.

Sicherheitsauthentifizierung (Security Authentication)
::::::::::::::::::::::::::::::::::::::::::::::::::::::

Gibt die LDAP-Sicherheitsauthentifizierungsmethode an (z. B. simple).

Initiale Kontextfabrik (Initial Context Factory)
::::::::::::::::::::::::::::::::::::::::::::::::

Gibt die LDAP-Klasse der initialen Kontextfabrik an (z. B. com.sun.jndi.ldap.LdapCtxFactory).

OpenID Connect
--------------

|image5|

Client-ID
:::::::::

Gibt die Client-ID des OpenID Connect-Anbieters an.

Geheimer Clientschlüssel
::::::::::::::::::::::::

Gibt den geheimen Clientschlüssel des OpenID Connect-Anbieters an.

Autorisierungsserver-URL
::::::::::::::::::::::::

Gibt die URL des Autorisierungsservers für OpenID Connect an.

Token-Server-URL
::::::::::::::::

Gibt die URL des Token-Servers für OpenID Connect an.

Weiterleitungs-URL
::::::::::::::::::

Gibt die Weiterleitungs-URL für OpenID Connect an.

Geltungsbereich (Scope)
:::::::::::::::::::::::

Gibt den Geltungsbereich für OpenID Connect an.

Basis-URL
:::::::::

Gibt die Basis-URL für OpenID Connect an.

Standardgruppen
:::::::::::::::

Gibt die Standardgruppen an, die Benutzern bei der OpenID Connect-Authentifizierung zugewiesen werden.

Standardrollen
::::::::::::::

Gibt die Standardrollen an, die Benutzern bei der OpenID Connect-Authentifizierung zugewiesen werden.

SAML
----

|image6|

IdP-Entitäts-ID (IdP Entity ID)
:::::::::::::::::::::::::::::::

Gibt die Entitäts-ID des IdP (Identity Provider) an.

SSO-URL des IdP (IdP SSO URL)
:::::::::::::::::::::::::::::

Gibt die Single Sign-On-Dienst-URL des IdP an.

SLO-URL des IdP (IdP SLO URL)
:::::::::::::::::::::::::::::

Gibt die Single Logout-Dienst-URL des IdP an.

IdP-X.509-Zertifikat
::::::::::::::::::::

Gibt das öffentliche X.509-Schlüsselzertifikat für die SAML-Assertion-Signaturverifizierung des IdP an.
Geben Sie nur den Base64-kodierten Inhalt ohne ``-----BEGIN CERTIFICATE-----`` und ``-----END CERTIFICATE-----`` Zeilen an.

SP-Basis-URL
::::::::::::

Gibt die Basis-URL des SAML Service Providers an.

SP-Entitäts-ID (SP Entity ID)
:::::::::::::::::::::::::::::

Gibt die Entitäts-ID des SP (Service Provider) an.
Wird automatisch konfiguriert, wenn ``SP-Basis-URL`` gesetzt ist.

ACS-URL des SP (SP ACS URL)
:::::::::::::::::::::::::::

Gibt die Assertion Consumer Service (ACS) URL an, die SAML-Assertions empfängt.
Wird automatisch konfiguriert, wenn ``SP-Basis-URL`` gesetzt ist.

SLO-URL des SP (SP SLO URL)
:::::::::::::::::::::::::::

Gibt die Single Logout-Dienst-URL des SP an.
Wird automatisch konfiguriert, wenn ``SP-Basis-URL`` gesetzt ist.

SP-NameID-Format
::::::::::::::::

Gibt das NameID-Format an, das in SAML-Assertions verwendet wird.

Name des Gruppenattributs
:::::::::::::::::::::::::

Gibt den Attributnamen zum Abrufen von Gruppen aus der SAML-Antwort an.

Name des Rollenattributs
::::::::::::::::::::::::

Gibt den Attributnamen zum Abrufen von Rollen aus der SAML-Antwort an.

Standardgruppen
:::::::::::::::

Gibt die Standardgruppen an, die Benutzern bei der SAML-Authentifizierung zugewiesen werden.

Standardrollen
::::::::::::::

Gibt die Standardrollen an, die Benutzern bei der SAML-Authentifizierung zugewiesen werden.

SPNEGO
------

|image7|

.. note::
   SPNEGO-bezogene Einstellungen werden prozessweit innerhalb der zugrunde liegenden Bibliothek gemeinsam genutzt. Damit Änderungen daran wirksam werden, ist ein Neustart von |Fess| erforderlich.

Krb5-Konfiguration
::::::::::::::::::

Gibt den Pfad zur Kerberos 5-Konfigurationsdatei an.

Login-Konfiguration
:::::::::::::::::::

Gibt den Pfad zur JAAS-Anmeldekonfigurationsdatei (Java Authentication and Authorization Service) an.

Login-Client-Modul
::::::::::::::::::

Gibt den Namen des JAAS-Client-Anmeldemoduls an.

Login-Server-Modul
::::::::::::::::::

Gibt den Namen des JAAS-Server-Anmeldemoduls an.

Pre-Auth-Benutzername
:::::::::::::::::::::

Gibt den Benutzernamen für die SPNEGO-Vorab-Authentifizierung an.
Werden Benutzername und Passwort leer gelassen, wird die keytab-basierte Serveranmeldung verwendet.

Pre-Auth-Passwort
:::::::::::::::::

Gibt das Passwort für die SPNEGO-Vorab-Authentifizierung an.

Basic-Authentifizierung zulassen
::::::::::::::::::::::::::::::::

Gibt an, ob Basic-Authentifizierung als Fallback erlaubt werden soll.

Unsichere Basic-Authentifizierung zulassen
::::::::::::::::::::::::::::::::::::::::::

Gibt an, ob Basic-Authentifizierung über unsichere (HTTP) Verbindungen erlaubt werden soll.
Dies ist standardmäßig deaktiviert, damit Anmeldedaten nicht im Klartext übertragen werden (über HTTPS-Verbindungen wird Basic-Authentifizierung weiterhin angeboten).

NTLM-Aufforderung (Prompt NTLM)
:::::::::::::::::::::::::::::::

Gibt an, ob die NTLM-Aufforderung aktiviert werden soll.

Localhost zulassen
::::::::::::::::::

Gibt an, ob der Zugriff vom Localhost erlaubt werden soll.
Dies ist aus Sicherheitsgründen standardmäßig deaktiviert, da bei Aktivierung Anfragen vom selben Host ohne Kerberos-Prüfung als Server-Betriebssystembenutzer authentifiziert werden.

Delegierung zulassen
::::::::::::::::::::

Gibt an, ob Kerberos-Delegierung erlaubt werden soll.

Zugelassene Realms
::::::::::::::::::

Gibt die Kerberos-Realms an, die zusätzlich zum Server-Realm akzeptiert werden, durch Kommas getrennt.
Weitere Details finden Sie unter :doc:`../config/sso-spnego`.

Protokollebene
::::::::::::::

Gibt die Protokollausgabeebene für die SPNEGO-Authentifizierung als numerischen Wert von 0 bis 7 an.
Wird das Feld leer gelassen oder ein nicht-numerischer Wert angegeben, wird die Protokollebene automatisch ermittelt.

Entra ID
--------

|image8|

Mandant (ID oder Domäne)
::::::::::::::::::::::::

Gibt die Mandanten-ID oder Domäne für Microsoft Entra ID an.

Autorität (Authority)
:::::::::::::::::::::

Gibt die Autoritäts-URL für Microsoft Entra ID an.

Client-ID
:::::::::

Gibt die Anwendungs-(Client-)ID für Microsoft Entra ID an.

Geheimer Clientschlüssel
::::::::::::::::::::::::

Gibt den geheimen Clientschlüssel für Microsoft Entra ID an.

Antwort-URL
:::::::::::

Gibt die Antwort-(Weiterleitungs-)URL für Microsoft Entra ID an.

Antwortmodus
::::::::::::

Gibt an, wie die Autorisierungsantwort zurückgegeben wird: ``query`` oder ``form_post``. Der Standardwert ist ``query``.
Zu den Bedingungen, unter denen ``form_post`` funktioniert, siehe :doc:`../config/sso-entraid`.

Status-TTL (State TTL)
::::::::::::::::::::::

Gibt die Gültigkeitsdauer (TTL) des Authentifizierungsstatus an.

Berechtigungsfelder
:::::::::::::::::::

Gibt die Felder an, aus denen Berechtigungsinformationen von Entra ID abgerufen werden.

Standardgruppen
:::::::::::::::

Gibt die Standardgruppen an, die Benutzern bei der Entra ID-Authentifizierung zugewiesen werden.

Standardrollen
::::::::::::::

Gibt die Standardrollen an, die Benutzern bei der Entra ID-Authentifizierung zugewiesen werden.

Domänendienste verwenden
::::::::::::::::::::::::

Gibt an, ob der Entra ID-Domänendienst verwendet werden soll.

Ankündigung
-----------

|image9|

.. note::

   Die Ankündigungen akzeptieren HTML. Wenn ein Such-Theme eine Ankündigung anzeigt, bleiben nur die Tags und Attribute einer Zulassungsliste erhalten: Die Elemente ``<script>`` und ``<style>``, ``<iframe>``, Ereignis-Handler-Attribute wie ``onclick`` sowie Links mit ``javascript:`` werden entfernt, und jedes andere Tag außerhalb der Liste, etwa ``<form>``, verliert sein Markup, behält aber seinen Text. Da das HTML jedem Besucher der Seite angezeigt wird, sollten nur vertrauenswürdige Administratoren diese Felder bearbeiten dürfen.

.. note::

   Die Ankündigung der Anmeldeseite wird im Anmeldedialog des Themes angezeigt und auf dieselbe Weise gefiltert. Die Standard-Anmeldeseite der Verwaltungskonsole (``/login/``) zeigt sie nicht an.

Anmeldeseite
::::::::::::

Beschreiben Sie die Nachricht, die auf dem Anmeldebildschirm angezeigt werden soll.

Such-Startseite
:::::::::::::::

Beschreiben Sie die Nachricht, die auf dem Such-Startbildschirm angezeigt werden soll.

Seite für die erweiterte Suche
::::::::::::::::::::::::::::::

Beschreiben Sie die Nachricht, die auf dem erweiterten Suchbildschirm angezeigt werden soll.

Benachrichtigung
----------------

|image10|

Benachrichtigungs-E-Mail
:::::::::::::::::::::::::

Geben Sie die E-Mail-Adresse an, die bei Abschluss des Crawls benachrichtigt werden soll.
Mehrere Adressen können durch Kommas getrennt angegeben werden. Ein E-Mail-Server ist erforderlich.
Klicken Sie auf die Schaltfläche „Test-E-Mail senden“ neben dem Feld, um eine Test-E-Mail an die angegebenen Adressen zu senden. Die Adressen werden beim Senden der Test-E-Mail ebenfalls gespeichert.

Der ``Status`` in der Benachrichtigungs-E-Mail gibt an, ob die Verarbeitung des Crawls oder die Registrierung im Index durch eine Ausnahme fehlgeschlagen ist. Dass einzelne URLs nicht abgerufen werden konnten, spiegelt sich nicht im ``Status`` wider (auch wenn der Abruf aller URLs fehlschlägt, lautet er ``ok``); diese Fehler werden als Fehler-URLs aufgezeichnet. Prüfen Sie fehlgeschlagene Abrufe in der Verwaltungsoberfläche unter [Systeminformationen > Fehler-URL].

Slack-Webhook-URLs (Slack Webhook URLs)
:::::::::::::::::::::::::::::::::::::::

Gibt die Webhook-URL für Slack-Benachrichtigungen an.

Google-Chat-Webhook-URLs (Google Chat Webhook URLs)
:::::::::::::::::::::::::::::::::::::::::::::::::::

Gibt die Webhook-URL für Google Chat-Benachrichtigungen an.

Protokollbenachrichtigung
:::::::::::::::::::::::::

Gibt an, ob die Protokollbenachrichtigungsfunktion aktiviert werden soll, die automatisch ERROR- und WARN-Protokollereignisse erfasst und Benachrichtigungen sendet.
Weitere Informationen finden Sie unter :doc:`Protokollbenachrichtigungskonfiguration <../config/admin-log-notification>`.

Protokollbenachrichtigungsebene
:::::::::::::::::::::::::::::::

Gibt die Protokollebene für Protokollbenachrichtigungen an.
Protokollereignisse auf der ausgewählten Ebene und darüber werden benachrichtigt.

- **ERROR**: Nur Fehler benachrichtigen (Standard)
- **WARN**: Warnungen und höher benachrichtigen
- **INFO**: Informationen und höher benachrichtigen
- **DEBUG**: Debug und höher benachrichtigen
- **TRACE**: Alle Protokolle benachrichtigen

Speicher
--------

|image11|

Nach der Konfiguration dieser Elemente wird das Menü [System > Speicher] im linken Menü angezeigt.
Informationen zur Dateiverwaltung finden Sie unter :doc:`Speicher <../admin/storage-guide>`.

Typ
:::

Geben Sie den Speichertyp an.
Bei Auswahl von „Auto“ wird der Speichertyp automatisch anhand des Endpunkts bestimmt.

- **Auto**: Automatische Erkennung vom Endpunkt
- **S3**: Amazon S3 (erfordert das Plugin ``fess-storage-s3``)
- **GCS**: Google Cloud Storage (erfordert das Plugin ``fess-storage-gcs``)

Bucket
::::::

Geben Sie den zu verwaltenden Bucket-Namen an.

Endpunkt
::::::::

Geben Sie die Endpunkt-URL des Speicherservers an.

- S3: Verwendet den AWS-Standard-Endpunkt, wenn leer
- GCS: Verwendet den Google Cloud-Standard-Endpunkt, wenn leer
- S3-kompatibler Speicher (wie shelfgate): Die Endpunkt-URL des Speicherservers

Zugriffsschlüssel
:::::::::::::::::

Geben Sie den Zugriffsschlüssel für S3 oder S3-kompatiblen Speicher an.

Geheimer Schlüssel
::::::::::::::::::

Geben Sie den geheimen Schlüssel für S3 oder S3-kompatiblen Speicher an.

Region
::::::

Geben Sie die S3-Region an (z. B. ap-northeast-1).

Projekt-ID
::::::::::

Geben Sie die Google Cloud-Projekt-ID für GCS an.

Anmeldedaten-Pfad
:::::::::::::::::

Geben Sie den Pfad zur Dienstkonto-Anmeldedaten-JSON-Datei für GCS an.

LLM
---

Dieser Abschnitt wird nur angezeigt, wenn ``rag.chat.enabled`` oder ``rag.summary.enabled`` auf ``true`` gesetzt und ein LLM-Plugin installiert ist.
Das hier ausgewählte LLM wird vom KI-Suchmodus und von der KI-Zusammenfassung (siehe :ref:`rag-summary`) verwendet.

LLM-Anbieter
::::::::::::

Wählt den zu verwendenden LLM-Anbieter aus (``rag.llm.name``).

Protokollebene
::::::::::::::

Wählt die Protokollebene der LLM-bezogenen Pakete aus (OFF, ERROR, WARN, INFO, DEBUG, TRACE).

KI-Suche
--------

Dieser Abschnitt wird nur angezeigt, wenn ``rag.chat.enabled`` auf ``true`` gesetzt und ein LLM-Plugin installiert ist.
Einzelheiten zum KI-Suchmodus finden Sie unter :doc:`KI-Suchmodus-Funktion konfigurieren <../config/rag-chat>`.

Chat-Berechtigungen
:::::::::::::::::::

Gibt, durch Kommas getrennt, die Berechtigungen an, die den Chat verwenden dürfen, in derselben Schreibweise wie die Berechtigungen einer Crawl-Konfiguration.
Fügen Sie die Gastrolle hinzu, um anonyme Benutzer zuzulassen. Bei leerem Feld können alle Benutzer den Chat verwenden.
Auch Berechtigungen, die in einer Anfrage über den Parameternamen eines Zugriffstokens übergeben werden (siehe :doc:`accesstoken-guide`), werden bei dieser Prüfung berücksichtigt.

Chat-Labels
:::::::::::

Gibt, durch Kommas getrennt, die Label-Werte an, aus denen der Chat Dokumente abrufen darf.
Bei leerem Feld werden alle Dokumente verwendet, die der Benutzer sehen darf.

Beispiele
=========

LDAP-Konfigurationsbeispiele
-----------------------------

.. tabularcolumns:: |p{4cm}|p{4cm}|p{4cm}|
.. list-table:: LDAP/Active Directory-Konfiguration
   :header-rows: 1

   * - Name
     - Wert (LDAP)
     - Wert (Active Directory)
   * - LDAP-URL
     - ldap://SERVERNAME:389
     - ldap://SERVERNAME:389
   * - Basis-DN
     - dc=fess,dc=codelibs,dc=org
     - dc=fess,dc=codelibs,dc=org
   * - Bind-DN
     - cn=Directory Manager
     - manager@fess.codelibs.org
   * - Benutzer-DN
     - uid=%s,ou=People,dc=fess,dc=codelibs,dc=org
     - %s@fess.codelibs.org
   * - Kontofilter
     - cn=%s oder uid=%s
     - (&(objectClass=user)(sAMAccountName=%s))
   * - Gruppenfilter
     -
     - (member:1.2.840.113556.1.4.1941:=%s)
   * - memberOf
     - isMemberOf
     - memberOf

.. |image0| image:: ../../../resources/images/de/15.11/admin/general-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/general-2.png
.. |image2| image:: ../../../resources/images/de/15.11/admin/general-3.png
.. |image3| image:: ../../../resources/images/de/15.11/admin/general-4.png
.. |image4| image:: ../../../resources/images/de/15.11/admin/general-5.png
.. |image5| image:: ../../../resources/images/de/15.11/admin/general-6.png
.. |image6| image:: ../../../resources/images/de/15.11/admin/general-7.png
.. |image7| image:: ../../../resources/images/de/15.11/admin/general-8.png
.. |image8| image:: ../../../resources/images/de/15.11/admin/general-9.png
.. |image9| image:: ../../../resources/images/de/15.11/admin/general-10.png
.. |image10| image:: ../../../resources/images/de/15.11/admin/general-11.png
.. |image11| image:: ../../../resources/images/de/15.11/admin/general-12.png
.. pdf            :height: 940 px