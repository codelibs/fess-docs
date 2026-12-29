==================================
Salesforce-Konnektor
==================================

.. note::

   ``auth_type=oauth_client_credentials`` ist experimentell. Es wurde nicht mit einer Salesforce-Organisation geprüft (:doc:`../experimental-features`).

Übersicht
=========

Der Salesforce-Konnektor bietet die Funktionalität, Daten von Salesforce-Objekten (Standardobjekte, benutzerdefinierte Objekte) abzurufen und im |Fess|-Index zu registrieren.

Für diese Funktion ist das Plugin ``fess-ds-salesforce`` erforderlich.

Unterstützte Objekte
====================

- **Standardobjekte**: Vordefinierte Standardobjekte (Account, Contact, Lead, Opportunity, Case, Solution usw.). Die Menge der Standardobjekte ist fest vorgegeben; bei jedem Crawl werden alle davon abgerufen.
- **Benutzerdefinierte Objekte**: Selbst definierte Objekte, die über den Parameter ``custom`` angegeben werden (Objekte, deren API-Namen auf ``__c`` enden).

.. note::

   Standardobjekte werden immer vollständig gecrawlt (es ist nicht möglich, einzelne Standardobjekte gezielt auszuwählen). Um unerwünschte Objekte auszuschließen, verwenden Sie das URL-Filtering über ``include_pattern`` / ``exclude_pattern``.

Liste der Standardobjekte
--------------------------

Die folgenden Standardobjekte werden gecrawlt. „Objektname“ ist der Bezeichner, der im Feldmapping verwendet wird (z.B. ``<Objektname>.title``); ``object.type`` ist der Objekttyp-Wert, den Sie in Skripten referenzieren können.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - Objektname
     - ``object.type``
     - Beschreibung
   * - ``ACCOUNT``
     - ``Account``
     - Account
   * - ``CONTACT``
     - ``Contact``
     - Contact
   * - ``LEAD``
     - ``Lead``
     - Lead
   * - ``OPPORTUNITY``
     - ``Opportunity``
     - Opportunity
   * - ``CASE``
     - ``Case``
     - Case
   * - ``SOLUTION``
     - ``Solution``
     - Solution
   * - ``CONTRACT``
     - ``Contract``
     - Contract
   * - ``ORDER``
     - ``Order``
     - Order
   * - ``CAMPAIGN``
     - ``Campaign``
     - Campaign
   * - ``PRODUCT2``
     - ``Product2``
     - Product
   * - ``PRICEBOOK2``
     - ``Pricebook2``
     - Price Book
   * - ``ASSET``
     - ``Asset``
     - Asset
   * - ``ASSET_RELATIONSHIP``
     - ``AssetRelationship``
     - Asset Relationship
   * - ``TASK``
     - ``Task``
     - Task
   * - ``USER``
     - ``User``
     - User
   * - ``COLLABORATION_GROUP``
     - ``CollaborationGroup``
     - Chatter Group
   * - ``IDEA``
     - ``Idea``
     - Idea
   * - ``RECOMMENDATION``
     - ``Recommendation``
     - Recommendation
   * - ``QUICK_TEXT``
     - ``QuickText``
     - Quick Text
   * - ``MACRO``
     - ``Macro``
     - Macro
   * - ``LIST_EMAIL``
     - ``ListEmail``
     - List Email
   * - ``IMAGE``
     - ``Image``
     - Image
   * - ``DAND_B_COMPANY``
     - ``DandBCompany``
     - D&B Company

Voraussetzungen
===============

1. Die Installation des Plugins ist erforderlich
2. In Salesforce muss eine externe Client-Anwendung (External Client App) oder eine Connected App erstellt werden
3. OAuth-Authentifizierung muss konfiguriert werden
4. Lesezugriff auf die Objekte ist erforderlich

Plugin-Installation
-------------------

Installieren Sie über die Verwaltungsoberfläche unter „System“ → „Plugin“.

Weitere Details finden Sie unter :doc:`../../admin/plugin-guide`.

Konfiguration
=============

Konfigurieren Sie über die Verwaltungsoberfläche unter „Crawler“ → „Datenspeicher“ → „Neu erstellen“.

Grundeinstellungen
------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Einstellung
     - Beispielwert
   * - Name
     - Salesforce CRM
   * - Handler-Name
     - SalesforceDataStore
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

OAuth Token-Authentifizierung (empfohlen):

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true
    custom=FessObj,CustomProduct
    FessObj.title=Name
    FessObj.contents=Name,Description__c
    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c

OAuth Client-Credentials-Authentifizierung:

::

    base_url=https://MyDomainName.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9...
    client_secret=...
    number_of_threads=1
    ignore_error=true

OAuth Password-Authentifizierung (wird von Salesforce eingestellt):

.. warning::

   Salesforce stellt den OAuth-2.0-Username-Password-Flow für Connected Apps am 20. Februar 2027 ein; externe Client-Anwendungen unterstützen ihn nicht.
   Wechseln Sie zu ``oauth_client_credentials`` oder ``oauth_token``.

::

    base_url=https://login.salesforce.com
    auth_type=oauth_password
    username=admin@example.com
    password=YourPassword
    client_id=3MVG9...
    client_secret=1234567890ABCDEF
    security_token=AbCdEfGhIjKlMnOpQrSt
    number_of_threads=1
    ignore_error=true

Parameterliste
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``base_url``
     - bei oauth_client_credentials
     - Salesforce-URL (Standard: ``https://login.salesforce.com``, Sandbox: ``https://test.salesforce.com``). Bei ``oauth_client_credentials`` die URL für „Meine Domäne“ (My Domain) der Organisation angeben; diese beiden URLs werden nicht unterstützt
   * - ``auth_type``
     - Ja
     - Authentifizierungstyp (``oauth_client_credentials``, ``oauth_token`` oder ``oauth_password``)
   * - ``username``
     - bei oauth_token und oauth_password
     - Salesforce-Benutzername
   * - ``password``
     - bei oauth_password
     - Salesforce-Passwort
   * - ``client_id``
     - Ja
     - Consumer Key der externen Client-Anwendung oder Connected App
   * - ``private_key``
     - bei oauth_token
     - Privater Schlüssel (PEM-Format, Zeilenumbrüche als ``\n``)
   * - ``client_secret``
     - bei oauth_client_credentials und oauth_password
     - Consumer Secret der externen Client-Anwendung oder Connected App
   * - ``security_token``
     - bei oauth_password
     - Sicherheitstoken des Benutzers
   * - ``number_of_threads``
     - Nein
     - Anzahl paralleler Verarbeitungs-Threads (Standard: 1)
   * - ``ignore_error``
     - Nein
     - Verhalten, wenn ein Batch oder eine Batch-Statusabfrage fehlschlägt (Standard: true). Bei ``true`` wird das Objekt übersprungen, eine Fehler-URL (``SalesforceDataStore:<Objektname>``) erfasst und der Crawl fortgesetzt; bei ``false`` wird sofort abgebrochen. In beiden Fällen schlägt der Crawl fehl, und die Dokumente früherer Crawls werden nicht als veraltet gelöscht (Dokumente mit Ablaufdatum laufen weiterhin ab). Ein Batch, den Salesforce als ``NotProcessed`` kennzeichnet, gilt als fehlgeschlagen
   * - ``custom``
     - Nein
     - Namen benutzerdefinierter Objekte (kommagetrennt)
   * - ``include_pattern``
     - Nein
     - URL-Filter Einschlussmuster (Regex)
   * - ``exclude_pattern``
     - Nein
     - URL-Filter Ausschlussmuster (Regex)
   * - ``refresh_token_interval``
     - Nein
     - Token-Aktualisierungsintervall in Sekunden für ``oauth_client_credentials`` und ``oauth_token`` (Standard: 3540). Kürzer als das in Salesforce eingestellte Sitzungs-Timeout wählen
   * - ``proxy_host``
     - Nein
     - HTTP-Proxy-Hostname
   * - ``proxy_port``
     - wenn proxy_host gesetzt ist
     - HTTP-Proxy-Port
   * - ``connection_timeout``
     - Nein
     - Verbindungs-Timeout jeder Anfrage an Salesforce in Millisekunden (Standard: 20000, 0: kein Timeout)
   * - ``read_timeout``
     - Nein
     - Lese-Timeout jeder Anfrage an Salesforce in Millisekunden (Standard: 0, kein Timeout). Läuft das Timeout einer Anfrage ab, wird das Objekt übersprungen oder der Crawl abgebrochen. In beiden Fällen schlägt der Crawl fehl, und die Dokumente früherer Crawls werden nicht als veraltet gelöscht
   * - ``<Objekt>.title``
     - Nein
     - Feldname für Titel
   * - ``<Objekt>.contents``
     - Nein
     - Feldnamen für Inhalt (kommagetrennt)
   * - ``<Objekt>.descriptions``
     - Nein
     - Feldnamen für Beschreibung (kommagetrennt)
   * - ``<Objekt>.thumbnail``
     - Nein
     - Feldname für Thumbnail

Skript-Einstellungen
--------------------

::

    title="[" + object.type + "] " + object.title
    digest=object.description
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Verfügbare Felder
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Feld
     - Beschreibung
   * - ``object.type``
     - Objekttyp (z.B.: Case, User, Solution)
   * - ``object.title``
     - Name des Objekts
   * - ``object.description``
     - Beschreibung des Objekts
   * - ``object.content``
     - Textinhalt des Objekts
   * - ``object.id``
     - Objekt-ID
   * - ``object.content_length``
     - Länge des Inhalts
   * - ``object.created``
     - Erstellungsdatum
   * - ``object.last_modified``
     - Letztes Änderungsdatum
   * - ``object.url``
     - URL des Objekts
   * - ``object.thumbnail``
     - Thumbnail-URL

Skripte können außerdem die Parameter des Datenspeichers lesen, mit Ausnahme von ``password``, ``security_token``, ``client_secret`` und ``private_key``.

Salesforce Connected App konfigurieren
======================================

1. Connected App erstellen
--------------------------

Im Salesforce Setup:

1. Öffnen Sie „App-Manager“
2. Klicken Sie auf „Neue verbundene App“
3. Geben Sie die grundlegenden Informationen ein:

   - Name der verbundenen App: |Fess| Crawler
   - API-Name: Fess_Crawler
   - Kontakt-E-Mail: your-email@example.com

4. Aktivieren Sie „API aktivieren (OAuth-Einstellungen aktivieren)“

.. note::

   Seit Spring '26 schränkt Salesforce das Anlegen neuer Connected Apps ein und empfiehlt stattdessen externe Client-Anwendungen. Vorhandene Connected Apps können weiterhin verwendet werden.

2. OAuth Token-Authentifizierung konfigurieren (empfohlen)
----------------------------------------------------------

In den OAuth-Einstellungen:

1. Aktivieren Sie „Digitale Signatur verwenden“
2. Laden Sie ein Zertifikat hoch (im folgenden Schritt erstellt)
3. Ausgewählte OAuth-Bereiche:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

4. Klicken Sie auf „Speichern“
5. Kopieren Sie den Consumer Key

Zertifikaterstellung:

::

    # Privaten Schlüssel generieren
    openssl genrsa -out private_key.pem 2048

    # Zertifikat generieren
    openssl req -new -x509 -key private_key.pem -out certificate.crt -days 365

    # Privaten Schlüssel überprüfen
    cat private_key.pem

Laden Sie das Zertifikat (certificate.crt) in Salesforce hoch und setzen Sie den Inhalt des privaten Schlüssels (private_key.pem) in den Parametern.

3. OAuth Client-Credentials-Authentifizierung konfigurieren
-----------------------------------------------------------

In einer externen Client-Anwendung oder Connected App:

1. Fügen Sie den OAuth-Bereich „Manage user data via APIs (api)“ hinzu
2. Aktivieren Sie den Flow für Client-Anmeldeinformationen
3. Legen Sie den Ausführungsbenutzer („Run As“) fest. Der Crawl liest Salesforce als dieser Benutzer; geben Sie ihm daher Zugriff auf die zu indizierenden Objekte
4. Kopieren Sie Consumer Key und Consumer Secret

Setzen Sie ``base_url`` auf die URL für „Meine Domäne“ der Organisation (im Setup unter „Meine Domäne“). ``https://login.salesforce.com`` und ``https://test.salesforce.com`` werden von diesem Flow nicht unterstützt.

4. OAuth Password-Authentifizierung konfigurieren
-------------------------------------------------

In den OAuth-Einstellungen:

1. Callback-URL: ``https://localhost`` (wird nicht verwendet, aber erforderlich)
2. Ausgewählte OAuth-Bereiche:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

3. Klicken Sie auf „Speichern“
4. Kopieren Sie Consumer Key und Consumer Secret

Sicherheitstoken abrufen:

1. Öffnen Sie die persönlichen Einstellungen in Salesforce
2. Klicken Sie auf „Mein Sicherheitstoken zurücksetzen“
3. Kopieren Sie das per E-Mail gesendete Token

5. Connected App genehmigen
---------------------------

Unter „Verwalten“ → „Verbundene Apps verwalten“:

1. Wählen Sie die erstellte Connected App
2. Klicken Sie auf „Bearbeiten“
3. Ändern Sie „Zulässige Benutzer“ auf „Vom Administrator genehmigte Benutzer sind vorab genehmigt“
4. Weisen Sie Profile oder Berechtigungssets zu

Benutzerdefinierte Objekte konfigurieren
========================================

Benutzerdefinierte Objekte crawlen
----------------------------------

Geben Sie in den Parametern mit ``custom`` die Namen der benutzerdefinierten Objekte an:

::

    custom=FessObj,CustomProduct,ProjectTask

Feldmapping für jedes Objekt:

::

    FessObj.title=Name
    FessObj.contents=Name,Description__c,Notes__c

    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c,Specifications__c

    ProjectTask.title=Task_Name__c
    ProjectTask.contents=Task_Name__c,Task_Description__c

Feldmapping-Regeln
~~~~~~~~~~~~~~~~~~

- ``<Objektname>.title`` - Feld für Titel (einzelnes Feld)
- ``<Objektname>.contents`` - Felder für Inhalt (mehrere kommagetrennt)
- ``<Objektname>.descriptions`` - Felder für Beschreibung (mehrere kommagetrennt)
- ``<Objektname>.thumbnail`` - Feld für Thumbnail

Bei Feldnamen wird nicht zwischen Groß- und Kleinschreibung unterschieden. Ein Feld, das ``null`` ist oder im Datensatz fehlt (etwa ein Beziehungsfeld wie ``Owner.Name``), bleibt leer.

.. note::

   Beim Feldmapping für Standardobjekte wird der UPPER_SNAKE_CASE-Objektname verwendet
   (der Wert aus der Spalte „Objektname“ in der `Liste der Standardobjekte`_)
   (z.B. ``ACCOUNT.title=Name``, ``DAND_B_COMPANY.title=Name``).
   Bei benutzerdefinierten Objekten wird der API-Name direkt verwendet (z.B. ``Product__c.title=Name``).

Anwendungsbeispiele
===================

Standardobjekte crawlen
-----------------------

Parameter:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true

Skript:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    digest=object.description
    created=object.created
    timestamp=object.last_modified
    url=object.url

Benutzerdefinierte Objekte crawlen
----------------------------------

Parameter:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=2
    ignore_error=true
    custom=Product__c,Contract__c
    Product__c.title=Name
    Product__c.contents=Name,Description__c,Category__c
    Contract__c.title=Contract_Name__c
    Contract__c.contents=Contract_Name__c,Terms__c,Notes__c

Skript:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Sandbox-Umgebung crawlen
------------------------

Parameter:

::

    base_url=https://MyDomainName--SandboxName.sandbox.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    client_secret=1234567890ABCDEF1234567890ABCDEF
    number_of_threads=1
    ignore_error=true

Skript:

::

    title="[SANDBOX] [" + object.type + "] " + object.title
    content=object.content
    timestamp=object.last_modified
    url=object.url

Fehlerbehebung
==============

Authentifizierungsfehler
------------------------

**Symptom**: ``Authentication failed`` oder ``invalid_grant``

**Zu überprüfen**:

1. Bei OAuth Token-Authentifizierung:

   - Überprüfen Sie, ob der Consumer Key korrekt ist
   - Überprüfen Sie, ob der private Schlüssel korrekt kopiert wurde (Zeilenumbrüche als ``\n``)
   - Überprüfen Sie, ob das Zertifikat in Salesforce hochgeladen wurde
   - Überprüfen Sie, ob der Benutzername korrekt ist

2. Bei OAuth Password-Authentifizierung:

   - Überprüfen Sie Consumer Key und Consumer Secret
   - Überprüfen Sie das Sicherheitstoken
   - Überprüfen Sie, dass Passwort und Sicherheitstoken nicht verkettet sind (separat konfigurieren)

3. Bei OAuth Client-Credentials-Authentifizierung:

   - Überprüfen Sie, ob ``base_url`` die URL für „Meine Domäne“ der Organisation ist
   - Überprüfen Sie, ob der Flow für Client-Anmeldeinformationen aktiviert und ein „Run As“-Benutzer festgelegt ist
   - Überprüfen Sie Consumer Key und Consumer Secret

4. Allgemein:

   - Überprüfen Sie, ob base_url korrekt ist (Produktions- oder Sandbox-Umgebung)
   - Überprüfen Sie, ob die Connected App genehmigt wurde

Objekte werden nicht abgerufen
------------------------------

**Symptom**: Crawling erfolgreich, aber 0 Objekte

**Zu überprüfen**:

1. Überprüfen Sie, ob der Benutzer Leseberechtigung für die Objekte hat
2. Bei benutzerdefinierten Objekten überprüfen Sie, ob der Objektname korrekt ist (API-Name)
3. Überprüfen Sie das Feldmapping
4. Überprüfen Sie die Protokolle auf Fehlermeldungen

Name des benutzerdefinierten Objekts
------------------------------------

API-Namen des benutzerdefinierten Objekts ermitteln:

1. Öffnen Sie „Objekt-Manager“ im Salesforce Setup
2. Wählen Sie das benutzerdefinierte Objekt
3. Kopieren Sie den „API-Namen“ (endet normalerweise mit ``__c``)

Beispiel:

- Bezeichnung: Product
- API-Name: Product__c (diesen verwenden)

Feldname ermitteln
------------------

API-Namen des benutzerdefinierten Felds ermitteln:

1. Öffnen Sie „Felder und Beziehungen“ des Objekts
2. Wählen Sie das benutzerdefinierte Feld
3. Kopieren Sie den „Feldnamen“ (endet normalerweise mit ``__c``)

Beispiel:

- Feldbeschriftung: Product Description
- Feldname: Product_Description__c (diesen verwenden)

API-Ratenbegrenzung
-------------------

**Symptom**: ``REQUEST_LIMIT_EXCEEDED``

**Lösung**:

1. Reduzieren Sie ``number_of_threads`` (auf 1 setzen)
2. Verlängern Sie das Crawl-Intervall
3. Überprüfen Sie die Salesforce API-Nutzung
4. Bei Bedarf zusätzliche API-Limits erwerben

Bei großen Datenmengen
----------------------

**Symptom**: Crawling dauert lange oder Timeout

**Lösung**:

1. Teilen Sie Objekte in mehrere Datenspeicher auf
2. Passen Sie ``number_of_threads`` an (ca. 2-4)
3. Verteilen Sie die Crawl-Zeitplanung
4. Ordnen Sie nur die benötigten Felder zu

Formatfehler beim privaten Schlüssel
------------------------------------

**Symptom**: ``Invalid private key format``

**Lösung**:

Überprüfen Sie, ob die Zeilenumbrüche im privaten Schlüssel korrekt als ``\n`` vorliegen:

::

    # Korrektes Format
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n

    # Falsches Format (enthält tatsächliche Zeilenumbrüche)
    private_key=-----BEGIN PRIVATE KEY-----
    MIIEvgIBADANBgkqhkiG9w0BAQE...
    -----END PRIVATE KEY-----

Weiterführende Informationen
============================

- :doc:`ds-overview` - Übersicht der Datenspeicher-Konnektoren
- :doc:`ds-database` - Datenbank-Konnektor
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- `Salesforce REST API <https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/>`_
- `Salesforce OAuth 2.0 JWT Bearer Flow <https://help.salesforce.com/s/articleView?id=sf.remoteaccess_oauth_jwt_flow.htm>`_
- `Salesforce OAuth 2.0 Client Credentials Flow <https://help.salesforce.com/s/articleView?id=xcloud.remoteaccess_oauth_client_credentials_flow.htm&type=5>`_
- `Salesforce Connected Apps <https://help.salesforce.com/s/articleView?id=sf.connected_app_overview.htm>`_
