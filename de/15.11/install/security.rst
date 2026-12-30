========================
Sicherheitseinstellungen
========================

Diese Seite beschreibt die empfohlenen Sicherheitseinstellungen für den sicheren Betrieb von |Fess| in Produktionsumgebungen.

.. danger::

   **Sicherheit ist äußerst wichtig**

   In Produktionsumgebungen wird dringend empfohlen, alle auf dieser Seite beschriebenen Sicherheitseinstellungen zu implementieren.
   Vernachlässigung der Sicherheitseinstellungen erhöht das Risiko von unbefugtem Zugriff, Datenlecks und Systemkompromittierung.

Erforderliche Sicherheitseinstellungen
=======================================

Änderung des Administratorpassworts
------------------------------------

Das Standard-Administratorpasswort (``admin`` / ``admin``) muss unbedingt geändert werden.

**Vorgehensweise:**

1. Melden Sie sich an der Verwaltungsoberfläche an: http://localhost:8080/admin
2. Klicken Sie auf „Benutzer“ → „Benutzer“
3. Wählen Sie den Benutzer ``admin``
4. Setzen Sie ein starkes Passwort
5. Klicken Sie auf die Schaltfläche „Aktualisieren“

.. note::

   Sobald Sie das Passwort von ``admin`` geändert haben, können Sie es nicht mehr auf einen einfachen Wert wie ``admin`` zurücksetzen (eine Sperrliste für Administratorpasswörter wird über ``password.invalid.admin.passwords`` konfiguriert). Außerdem können Sie das Initialpasswort des Benutzers ``admin`` bereits vor dem ersten Start ändern, indem Sie ``index.user.initial_password`` in ``fess_config.properties`` setzen. ``bin/fess-setup init`` setzt es für Sie; siehe :doc:`fess-setup`.

.. note::

   Meldet sich ein lokaler Benutzer mit einem Passwort an, das in ``password.invalid.admin.passwords`` aufgeführt ist (standardmäßig ``admin``), kann die Sitzung nur das Passwort ändern, bis es geändert ist. Die Verwaltungsoberfläche und andere Seiten werden auf die Seite zum Ändern des Passworts geleitet, und ``/api/v2`` antwortet mit ``403 password_change_required`` (siehe :ref:`api-password-change-required`). Auch die von Plugins bereitgestellten Web-APIs (etwa ``/api/v1``, ``/json``, ``/suggest`` und ``/mcp``) antworten einer solchen Sitzung mit ``403 password_change_required``. Anfragen ohne Sitzung, etwa Aufrufe der Admin API und andere Anfragen, die nur ein Zugriffstoken verwenden, sind nicht betroffen. LDAP- und SSO-Benutzer sind nicht betroffen. Ein leeres ``password.invalid.admin.passwords`` schaltet die Prüfung ab. Verwendet ein Skript eine Sitzung, die mit dem Initialpasswort angemeldet wurde, ändern Sie zuerst das Passwort. Bei einer Neuinstallation können Sie stattdessen vor dem ersten Start mit ``bin/fess-setup init`` oder ``index.user.initial_password`` ein anderes Initialpasswort setzen.

**Empfohlene Passwort-Richtlinie:**

|Fess| bietet eine integrierte Funktion, die die Mindest- und Höchstlänge des Passworts sowie Anforderungen an die Zeichenarten erzwingt. Konfigurieren Sie die folgenden Eigenschaften in ``fess_config.properties`` (Standardwerte in Klammern):

- ``password.min.length`` (Standard: ``8``): Mindestlänge. 12 oder mehr wird empfohlen.
- ``password.max.length`` (Standard: ``100``): Höchstlänge in Zeichen. Unabhängig von diesem Wert ist ein Passwort durch den Passwort-Hash-Algorithmus auch in UTF-8-Bytes begrenzt (siehe unten).
- ``password.require.uppercase`` (Standard: ``false``): Großbuchstaben erforderlich.
- ``password.require.lowercase`` (Standard: ``false``): Kleinbuchstaben erforderlich.
- ``password.require.digit`` (Standard: ``false``): Ziffern erforderlich.
- ``password.require.special.char`` (Standard: ``false``): Sonderzeichen erforderlich.

.. note::

   Standardmäßig beträgt die Mindestlänge ``8`` und alle Anforderungen an Zeichenarten sind deaktiviert. Um Passwörter zu stärken, setzen Sie die oben genannten Eigenschaften explizit. Beachten Sie, dass |Fess| keine Funktion zum Ablaufen von Passwörtern (erzwungene regelmäßige Änderung) besitzt. Wenn Sie regelmäßige Passwortänderungen als Betriebsregel durchsetzen möchten, führen Sie diese manuell durch.

**Passwort-Hashing und Byte-Begrenzung:**

|Fess| speichert das Passwort eines lokalen Benutzers als Hash. ``app.password.algorithm`` (Standard: ``bcrypt``) wählt den Algorithmus für neue und geänderte Passwörter, und ``app.password.bcrypt.cost`` (Standard: ``10``) legt den Kostenfaktor von BCrypt fest. Solange ``app.password.upgrade.enabled`` den Wert ``true`` hat (Standard), erhält ein Benutzer, dessen gespeicherter Hash älter ist (ein alter Hash ohne Präfix ``{id}``, der Hash eines anderen Algorithmus oder ein BCrypt-Hash mit niedrigerem Kostenfaktor), bei der nächsten erfolgreichen Anmeldung einen neuen Hash. Der Algorithmus ist eine Komponente, ein Plugin kann also einen anderen bereitstellen (siehe :ref:`webapp-plugin-password-encoder`).

Die Byte-Begrenzung gehört zum Algorithmus. BCrypt liest nur die ersten 72 Bytes eines Passworts in UTF-8. Seit 15.10 wird daher ein Passwort, das länger als 72 Bytes ist, beim Festlegen (Benutzerverwaltung, erzwungene Passwortänderung im Anmeldeformular, ``/api/v2/auth/password`` und Admin API) mit „Das Passwort darf höchstens 72 Bytes lang sein.“ abgelehnt, unabhängig davon, was ``password.max.length`` (standardmäßig 100 Zeichen) erlaubt. Ein Zeichen außerhalb von ASCII belegt mehr als ein Byte (3 Bytes bei den meisten japanischen, chinesischen und koreanischen Zeichen). Ein Konto, dessen Passwort zuvor länger als 72 Bytes festgelegt wurde, kann sich weiterhin anmelden, weil die Prüfung eines Passworts keine Längenbegrenzung anwendet. Es werden jedoch nur die ersten 72 Bytes verglichen; jedes beliebige Ende nach dem 72. Byte wird daher akzeptiert. Das Festlegen eines neuen Passworts (höchstens 72 Bytes) beseitigt das.

**Sitzungen nach einer Passwortänderung:**

Wird das Passwort eines lokalen Benutzers geändert, sei es durch den Benutzer selbst oder durch einen Administrator auf der Benutzerverwaltungsseite oder über die Admin API, enden die übrigen Anmeldesitzungen dieses Benutzers bei ihrer nächsten Prüfung (siehe unten). Jede Anmeldesitzung liest den Zeitpunkt der letzten Passwortänderung höchstens einmal je ``password.changed.check.interval`` aus ``fess_config.properties`` aus dem Benutzerindex (Standard: ``60`` Sekunden; bei ``0`` oder weniger wird bei jeder Anfrage geprüft), sodass die übrigen Sitzungen auf jedem Knoten innerhalb dieser Anzahl von Sekunden enden. Über LDAP oder SSO authentifizierte Benutzer sind nicht betroffen, da ihre Passwörter außerhalb von |Fess| verwaltet werden.

**Sitzungen nach einer Änderung von Rollen oder Gruppen:**

Werden die Rollen oder die Gruppen eines lokalen Benutzers geändert, nachdem eine Sitzung geöffnet wurde, endet die Anmeldesitzung dieses Benutzers. Das gilt für die Bearbeitung des Benutzers (auf der Benutzerverwaltungsseite oder über die Admin API) und auch für das Löschen einer Rolle oder einer Gruppe, die der Benutzer hatte. Das Prüfintervall ist dasselbe ``password.changed.check.interval`` (Standard: ``60`` Sekunden) wie bei einer Passwortänderung. Anders als bei einer Passwortänderung gibt es keine Ausnahme für die Sitzung, die die Änderung vorgenommen hat: Ändert ein Administrator beispielsweise die eigenen Rollen, endet auch die Sitzung des Administrators, und er muss sich erneut anmelden. Eine beendete Sitzung wird im Audit-Protokoll als ``SESSION_END`` mit ``reason`` ``permissions_changed`` aufgezeichnet. Über LDAP oder SSO authentifizierte Benutzer sind nicht betroffen, da ihre Rollen und Gruppen bei jeder Anmeldung von der Authentifizierungsquelle bezogen werden.

Chiffrierschlüssel ändern
-------------------------

``app.cipher.key`` in ``fess_config.properties`` ist der Schlüssel, der die in Crawl-Konfigurationen und Datenspeicher-Konfigurationen gespeicherten Passwörter verschlüsselt. Der mitgelieferte Wert (``___change__me___``) ist öffentlich bekannt. Ist der Schlüssel noch der mitgelieferte Wert, schreibt |Fess| beim Start eine Warnung in ``fess.log``. Ist der Schlüssel leer, bricht |Fess| den Start ab (siehe :ref:`upgrade-1510-cipher-key`). |Fess| ändert den Schlüssel nicht selbstständig.

Legen Sie ihn vor dem ersten Start fest, zusammen mit dem Initialpasswort des Benutzers ``admin``::

    $ bin/fess-setup init

Bei den RPM- und DEB-Paketen führen Sie ``/usr/share/fess/bin/fess-setup init`` aus. Der Befehl erzeugt einen zufälligen Schlüssel oder übernimmt einen mit ``--cipher-key`` angegebenen; siehe :doc:`fess-setup`. Um ihn stattdessen von Hand zu setzen, bearbeiten Sie ``app.cipher.key`` in ``fess_config.properties`` (``app/WEB-INF/classes/fess_config.properties`` beim ZIP-Paket, ``/etc/fess/fess_config.properties`` bei den RPM- und DEB-Paketen). Mit dem Standardwert ``aes`` für ``app.cipher.algorithm`` muss der Schlüssel 16, 24 oder 32 Zeichen lang sein.

.. warning::

   Wird der Schlüssel geändert, nachdem Passwörter in Crawl- oder Datenspeicher-Konfigurationen gespeichert wurden, lassen sich diese Werte nicht mehr entschlüsseln. Bewahren Sie den Schlüssel zusammen mit Ihren Sicherungen von ``fess_config.properties`` auf und verwenden Sie bei einem Umzug auf eine andere Installation denselben Schlüssel.

   Um gespeicherte Werte auf den neuen Schlüssel umzustellen, verwenden Sie ``bin/fess-setup rekey`` (siehe :doc:`fess-setup`).

Aktivierung des OpenSearch-Sicherheits-Plugins
-----------------------------------------------

**Vorgehensweise:**

1. Entfernen oder kommentieren Sie folgende Zeile in ``opensearch.yml``::

       # plugins.security.disabled: true

2. Konfiguration des Sicherheits-Plugins::

       plugins.security.allow_default_init_securityindex: true
       plugins.security.authcz.admin_dn:
         - CN=admin,OU=SSL,O=Test,L=Test,C=DE

3. Konfiguration von TLS/SSL-Zertifikaten

4. Neustart von OpenSearch

5. Konfigurieren Sie auf Seiten von |Fess| die Verbindung zu OpenSearch.

   Geben Sie unter Linux / macOS die Verbindungs-URL über die Umgebungsvariable ``SEARCH_ENGINE_HTTP_URL`` an (bearbeiten Sie ``bin/fess.in.sh`` oder die Umgebungsdatei des Dienstes; der Standardwert stammt aus ``search_engine.http.url`` in ``fess_config.properties``)::

       SEARCH_ENGINE_HTTP_URL=https://opensearch:9200

   Das Windows-ZIP-Paket liest diese Variable nicht. Entfernen Sie ``REM`` aus der folgenden Zeile in ``bin\fess.in.bat`` (ist |Fess| als Windows-Dienst registriert, registrieren Sie den Dienst erneut)::

       set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.search_engine.http_address=https://opensearch:9200

   Geben Sie die Zugangsdaten über die folgenden Eigenschaften in ``fess_config.properties`` an (die ZIP-, RPM- und DEB-Pakete kennen die Umgebungsvariablen ``SEARCH_ENGINE_USERNAME`` / ``SEARCH_ENGINE_PASSWORD`` nicht; die docker-fess-Images unterstützen sie)::

       search_engine.username=admin
       search_engine.password=<strong_password>

Details finden Sie unter `OpenSearch Security Plugin <https://opensearch.org/docs/latest/security-plugin/>`__.

Aktivierung von HTTPS
----------------------

HTTP-Kommunikation ist nicht verschlüsselt und birgt Risiken von Abhören und Manipulation. In Produktionsumgebungen muss unbedingt HTTPS verwendet werden.

**Methode 1: Verwendung eines Reverse-Proxys (empfohlen)**

Platzieren Sie Nginx oder Apache vor |Fess| für HTTPS-Terminierung.

Nginx-Konfigurationsbeispiel::

    server {
        listen 443 ssl http2;
        server_name your-fess-domain.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }

Wenn TLS am Reverse-Proxy terminiert wird, setzen Sie zusätzlich Folgendes in ``tomcat_config.properties``, damit das Session-Cookie das Attribut ``Secure`` erhält. Starten Sie |Fess| nach der Änderung neu. Setzen Sie den Wert nicht, wenn Benutzer |Fess| auch über unverschlüsseltes HTTP aufrufen, da dann über HTTP keine Sitzung aufgebaut werden kann::

    tomcat.sessionCookieSecure=true

**Methode 2: HTTPS-Konfiguration in** |Fess| **selbst**

Fügen Sie in ``tomcat_config.properties`` Folgendes hinzu::

    tomcat.secure=true
    tomcat.scheme=https
    tomcat.SSLEnabled=true
    tomcat.certificateKeystoreFile=[Pfad zur Keystore-Datei]
    tomcat.certificateKeystorePassword=[Passwort, das beim Erstellen der Keystore-Datei angegeben wurde]
    tomcat.certificateKeyAlias=[Zertifikat-Alias]
    tomcat.sslProtocol=[SSL-Protokoll (z.B. TLS)]
    tomcat.enabledProtocols=Liste der aktivierten Protokolle (kommagetrennt) (z.B. TLSv1.2,TLSv1.3)

Empfohlene Sicherheitseinstellungen
====================================

Firewall-Konfiguration
-----------------------

Öffnen Sie nur erforderliche Ports und schließen Sie unnötige Ports.

**Zu öffnende Ports:**

- **8080** (oder HTTPS 443): |Fess| Weboberfläche (bei externem Zugriff erforderlich)
- **22**: SSH (nur für Verwaltung, nur von vertrauenswürdigen IP-Adressen)

**Zu schließende Ports:**

- **9200, 9300**: OpenSearch (nur interne Kommunikation, externer Zugriff blockieren)

Linux (firewalld) Konfigurationsbeispiel::

    $ sudo firewall-cmd --permanent --add-service=https
    $ sudo firewall-cmd --permanent --add-port=8080/tcp  # nur bei direktem Zugriff auf Fess über Port 8080
    $ sudo firewall-cmd --reload

IP-Adressbeschränkung::

    $ sudo firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="192.168.1.0/24" port port="8080" protocol="tcp" accept'

Zugriffskontroll-Konfiguration
-------------------------------

Erwägen Sie, den Zugriff auf die Verwaltungsoberfläche auf bestimmte IP-Adressen zu beschränken.

Nginx-Zugriffsbeschränkungsbeispiel::

    location /admin {
        allow 192.168.1.0/24;
        deny all;

        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
    }

Rollen und Zugriffskontrolle
----------------------------

|Fess| stellt standardmäßig zwei Rollen bereit:

- ``admin``: Administratorrolle, die alle Operationen einschließlich der Verwaltungsseite ausführen kann.
- ``guest``: Rolle, die nicht angemeldeten (anonymen) Benutzern zugewiesen wird.

Alle anderen Rollen können frei über die Verwaltungsoberfläche erstellt werden. In |Fess| ist eine Rolle ein Tag, das nur einen Namen besitzt, und wird hauptsächlich zur Zugriffskontrolle von Suchergebnissen verwendet (welche Dokumente ein Benutzer einsehen darf). Eine Ausnahme bildet eine Rolle mit dem Namen ``admin-``, gefolgt vom Namen einer Verwaltungsseite, etwa ``admin-user`` oder ``admin-scheduler``: Sie erlaubt es einem Benutzer, diese Seite zu öffnen, und die ``-view``-Form, etwa ``admin-user-view``, erlaubt reinen Lesezugriff.

.. warning::

   Die ``admin-*``-Rollen ermöglichen es, alltägliche Verwaltungsseiten auf mehrere Betreiber aufzuteilen, sie sind jedoch keine Berechtigungsgrenze. Ein Benutzer mit ``admin-user`` kann jedem Benutzer eine beliebige vorhandene Rolle zuweisen, einschließlich der Administratorrolle; ``admin-accesstoken`` kann ein Zugriffstoken mit der Berechtigung ``Radmin-api`` ausstellen, die die gesamte Admin API freigibt; ``admin-scheduler`` kann Skript-Jobs auf dem Server ausführen, und ``admin-plugin`` kann Plugins installieren. Behandeln Sie jede ``admin-*``-Rolle wie die Administratorrolle (``authentication.admin.roles``, Standardwert ``admin``) und gewähren Sie sie nur vertrauenswürdigen Betreibern.

Befolgen Sie das Prinzip der geringsten Rechte: Gewähren Sie die Administratorrolle (``admin``) nur Benutzern, die administrative Aufgaben durchführen, und nicht allgemeinen Suchbenutzern.

**Vorgehensweise:**

1. Klicken Sie in der Verwaltungsoberfläche auf „Benutzer“ → „Rolle“
2. Erstellen Sie die erforderlichen Rollen
3. Weisen Sie Benutzern unter „Benutzer“ → „Benutzer“ Rollen zu

.. _session-timeout:

Sitzungs-Timeout
----------------

Eine HTTP-Sitzung einschließlich der Anmeldung läuft nach 30 Minuten ohne Anfrage ab. Um das zu ändern, setzen Sie ``tomcat.sessionTimeout`` (in Minuten) in ``tomcat_config.properties`` und starten |Fess| neu::

    tomcat.sessionTimeout=60

``tomcat_config.properties`` liegt an folgendem Ort.

- ZIP-Paket: ``lib/classes/tomcat_config.properties`` im entpackten Verzeichnis
- RPM/DEB-Paket: ``/etc/fess/tomcat_config.properties``

Ein Schlüssel aus ``tomcat_config.properties`` kann auch über die Systemeigenschaft ``fess.<Schlüssel>`` oder über eine Umgebungsvariable angegeben werden, zum Beispiel mit der JVM-Option ``-Dfess.tomcat.sessionTimeout=60`` oder der Variable ``FESS_TOMCAT_SESSIONTIMEOUT=60``. Der Variablenname ist ``fess.<Schlüssel>`` in Großbuchstaben, wobei ``.`` durch ``_`` ersetzt wird. Die Systemeigenschaft hat Vorrang vor der Variable und die Variable vor der Datei. Unter Docker verwenden Sie die Umgebungsvariable. Wo Umgebungsvariablen gesetzt werden, steht unter :ref:`config-env-override`.

.. _session-cookie-name:

Name des Sitzungs-Cookies
-------------------------

Das Sitzungs-Cookie heißt ``JSESSIONID``. Ein Browser teilt Cookies zwischen den Ports eines Hostnamens. Laufen getrennte |Fess|-Installationen unter einem Hostnamen, beendet daher die Anmeldung an einer davon Ihre Sitzung an einer anderen. Geben Sie in diesem Fall jeder mit ``tomcat.sessionCookieName`` in ``tomcat_config.properties`` (oder mit der JVM-Option ``-Dfess.tomcat.sessionCookieName``) einen eigenen Namen. Die Knoten eines Clusters erhalten denselben Namen.

``tomcat.sessionTrackingModes`` (Standard: ``cookie``) legt fest, wie eine Sitzung verfolgt wird.

Audit-Protokollierung
----------------------

Der Verlauf von Systemoperationen, etwa Authentifizierung und administrativen Vorgängen, wird standardmäßig als Audit-Protokoll aufgezeichnet. Das Audit-Protokoll wird vom Logger ``fess.log.audit`` ausgegeben, der in ``log4j2.xml`` definiert ist, und sein Standard-Ausgabeziel ist ``audit.log``.

Da dies standardmäßig aktiviert ist, ist keine zusätzliche Konfiguration erforderlich. Um das Ausgabeziel oder die Protokollebene anzupassen, bearbeiten Sie die folgende Definition in ``log4j2.xml``::

    <Logger name="fess.log.audit" additivity="false" level="info">
        <AppenderRef ref="AuditFile"/>
    </Logger>

Jeder Audit-Eintrag ist eine Zeile aus tabulatorgetrennten ``key:value``-Feldern (LTSV). Ein Eintrag beginnt mit ``action`` und endet mit ``ip`` (der IP-Adresse des Clients) und ``time`` (UTC, ISO 8601). Ist ``app.audit.log.format`` auf ``ecs`` gesetzt, oder ist es leer und die Umgebungsvariable ``FESS_APP_TYPE`` hat den Wert ``docker``, werden die Einträge stattdessen als ECS-JSON geschrieben, mit den Feldern als ``labels.<key>``.

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - Aktion
     - Felder
     - Wird geschrieben, wenn
   * - ``LOGIN``
     - ``user``, ``permissions``
     - sich ein Benutzer anmeldet.
   * - ``LOGOUT``
     - ``user``, ``permissions``
     - sich ein Benutzer abmeldet.
   * - ``SESSION_END``
     - ``user``, ``reason``
     - |Fess| von sich aus eine Anmeldesitzung beendet, im Unterschied zu einer Abmeldung, die der Benutzer verlangt hat (das ist ``LOGOUT``). Für jede beendete Sitzung wird ein Eintrag geschrieben.
   * - ``LOGIN_FAILURE``
     - ``class``, ``user``
     - eine Anmeldung abgelehnt wird, im Anmeldeformular, in der Anmelde-API oder per SSO. Auch eine Anmeldung, die ein SSO-Authentifikator mit einer Ausnahme ablehnt, wird erfasst.
   * - ``ACCESS``
     - ``user``, ``path``, ``execute``, ``method``, ``id``
     - eine Anfrage an die Verwaltungsoberfläche oder die Admin API eingeht, bevor die Aktion ausgeführt wird. Bei der Admin API geschieht das, nachdem das Zugriffstoken akzeptiert wurde.
   * - ``ACCESS_DENIED``
     - ``user``, ``path``
     - eine Anfrage an die Verwaltungsoberfläche wegen der Rollen des Benutzers abgelehnt wird oder eine Anfrage an die Admin API von der Prüfung des Zugriffstokens abgelehnt wird (die API antwortet mit HTTP 401).
   * - ``UPDATE_PASSWORD``
     - ``user``, ``target``
     - ein Passwort geändert wird: von einem Benutzer über die Anmeldeseite oder ``/api/v2/auth/password`` oder von einem Administrator, der auf der Benutzerverwaltungsseite oder über die Admin API ein neues Passwort für einen Benutzer setzt.
   * - ``UPDATE_PERMISSION``
     - ``user``, ``permissions``
     - die Berechtigungen eines LDAP-Benutzers aktualisiert werden.
   * - ``REGISTER_PASSKEY``
     - ``user``, ``target``, ``credentialId``
     - ein Passkey registriert wird.
   * - ``DELETE_PASSKEY``
     - ``user``, ``target``, ``credentialId``
     - ein Passkey gelöscht wird: vom Benutzer selbst oder von einem Administrator auf der Benutzerverwaltungsseite. Setzt ein Administrator für einen Benutzer ein neues Passwort, werden alle Passkeys dieses Benutzers gelöscht, und für jeden Passkey wird ein Eintrag geschrieben.
   * - ``SCRIPT_EXECUTION``
     - ``scriptType``, ``source``, ``user``, ``result``, ``script``
     - ein Skript ausgeführt wird. Siehe :doc:`../config/scripting-overview`.

- ``LOGIN_FAILURE``: ``user`` ist der eingegebene Benutzername und ``class`` der Typ der Anmeldeinformationen. Lehnt ein SSO-Authentifikator eine Anmeldung mit einer Ausnahme ab, wurden keine Anmeldeinformationen ermittelt; der Eintrag enthält dann weder ``user`` noch ``class``, und nichts aus der Ausnahme wird geschrieben.
- ``ACCESS``: ``user`` ist der angemeldete Benutzer, wenn die Anfrage eine Sitzung mitbringt. Wird die Admin API nur mit einem Zugriffstoken und ohne Sitzung aufgerufen, ist es der Name des Zugriffstokens (das Token selbst wird nie geschrieben; ``-``, wenn der Name nicht ermittelt werden kann). ``user`` von ``ACCESS_DENIED`` folgt derselben Regel. ``method`` ist die HTTP-Methode. ``id`` ist der Wert des Anfrageparameters ``id`` und wird nur geschrieben, wenn die Anfrage ihn enthält (bei einer Upload-Anfrage wird er nicht gelesen). Kein anderer Anfrageparameter wird geschrieben, weil die Verwaltungsformulare Passwörter und Schlüssel enthalten.
- ``ACCESS_DENIED``: Bei einer abgelehnten Anfrage an die Admin API wird nur der Pfad der Anfrage geschrieben. Weder das Zugriffstoken noch der Parameter, der es übermittelt hat, wird erfasst.
- ``REGISTER_PASSKEY`` und ``DELETE_PASSKEY``: ``user`` ist der Benutzer, der den Vorgang ausgeführt hat, und ``target`` der Name des Benutzers, dem der Passkey gehört. ``credentialId`` sind die ersten 8 Zeichen der Credential-ID, gefolgt von ``...``, wenn sie länger ist. Der Schlüssel des Passkeys wird nie geschrieben.
- ``UPDATE_PASSWORD``: ``user`` ist der Benutzer, der das Passwort geändert hat, und ``target`` der Name des Benutzers, dessen Passwort geändert wurde. Das Passwort und sein Hash werden nie geschrieben, und eine abgelehnte Änderung erzeugt keinen Eintrag.
- ``SESSION_END``: ``user`` ist der Benutzer, dessen Sitzung endete, und ``reason`` der Grund. ``password_changed``: Das Passwort des Benutzers wurde geändert, nachdem die Sitzung geöffnet wurde. ``permissions_changed``: Die Rollen oder die Gruppen des lokalen Benutzers wurden geändert, nachdem die Sitzung geöffnet wurde (durch Bearbeiten des Benutzers oder durch Löschen einer Rolle oder einer Gruppe, die der Benutzer hatte). ``user_not_found``: Das Dokument des lokalen Benutzers existiert nicht mehr, zum Beispiel weil der Benutzer gelöscht oder umbenannt wurde. ``idp_session_ended``: Der Identity Provider hat seine Sitzung beendet (das ``SessionNotOnOrAfter`` von SAML, siehe :doc:`../config/sso-saml`, oder das Back-Channel-Logout von OpenID Connect, siehe :doc:`../config/sso-oidc`).

Regelmäßige Sicherheitsupdates
-------------------------------

Wenden Sie regelmäßig Sicherheitsupdates für |Fess| und OpenSearch an.

**Empfohlene Vorgehensweise:**

1. Regelmäßige Überprüfung von Sicherheitsinformationen

   - `Fess-Versionsinformationen <https://github.com/codelibs/fess/releases>`__
   - `OpenSearch Security Advisories <https://github.com/opensearch-project/OpenSearch/security/advisories>`__

2. Überprüfung von Updates in der Testumgebung
3. Anwendung von Updates in der Produktionsumgebung

Datenschutz
===========

Verschlüsselung von Backups
----------------------------

Backup-Daten können vertrauliche Informationen enthalten. Verschlüsseln und speichern Sie Backup-Dateien.

Beispiel für verschlüsselte Backups::

    $ tar czf fess-backup.tar.gz /etc/fess
    $ gpg --symmetric --cipher-algo AES256 fess-backup.tar.gz

Das Datenverzeichnis eines laufenden OpenSearch (``/var/lib/opensearch``) lässt sich durch Kopieren der Dateien nicht konsistent sichern. Verwenden Sie für die Indexdaten die `Snapshot-Funktion von OpenSearch <https://docs.opensearch.org/latest/tuning-your-cluster/availability-and-recovery/snapshots/index/>`__. Die Konfigurationsdaten von |Fess| können auf der Backup-Seite der Verwaltungsoberfläche heruntergeladen werden (siehe :doc:`../admin/backup-guide`).

Sicherheits-Best-Practices
===========================

Prinzip der geringsten Rechte
------------------------------

- |Fess| und OpenSearch nicht als Root-Benutzer ausführen
- Mit dediziertem Benutzerkonto ausführen
- Minimal erforderliche Dateisystemberechtigungen gewähren

Netzwerk-Isolation
------------------

- OpenSearch in privatem Netzwerk platzieren
- VPN oder privates Netzwerk für interne Kommunikation verwenden
- Nur |Fess| Weboberfläche in DMZ platzieren

Regelmäßige Sicherheitsaudits
------------------------------

- Regelmäßige Überprüfung von Zugriffsprotokollen
- Erkennung abnormaler Zugriffsmuster
- Regelmäßige Durchführung von Schwachstellen-Scans

Konfiguration von Sicherheits-Headern
--------------------------------------

|Fess| setzt bei HTML-Antworten standardmäßig ``X-Frame-Options: SAMEORIGIN`` (``response.headers`` in ``fess_config.properties``); der Header muss daher nicht im Proxy ergänzt werden.

Konfigurieren Sie bei Bedarf Sicherheits-Header in Nginx oder Apache::

    add_header X-Content-Type-Options "nosniff" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

Sicherheits-Checkliste
=======================

Überprüfen Sie vor der Bereitstellung in der Produktionsumgebung folgende Checkliste:

Grundkonfiguration
------------------

- [ ] Administratorpasswort geändert
- [ ] Chiffrierschlüssel (``app.cipher.key``) vom mitgelieferten Wert geändert
- [ ] HTTPS aktiviert
- [ ] Standard-Portnummer geändert (optional)

Netzwerksicherheit
------------------

- [ ] Unnötige Ports mit Firewall geschlossen
- [ ] Zugriff auf die Verwaltungsoberfläche IP-beschränkt (falls möglich)
- [ ] Zugriff auf OpenSearch nur auf internes Netzwerk beschränkt

Zugriffskontrolle
-----------------

- [ ] Rollen und Zugriffsberechtigungen angemessen konfiguriert (Administratorrolle nur an notwendige Benutzer vergeben)
- [ ] Unnötige Benutzerkonten gelöscht
- [ ] Passwort-Richtlinie konfiguriert

Überwachung und Protokollierung
--------------------------------

- [ ] Bestätigt, dass die Audit-Protokollierung aktiviert ist
- [ ] Aufbewahrungsdauer für Protokolle konfiguriert
- [ ] Protokollüberwachungsmechanismus eingerichtet (falls möglich)

Backup und Recovery
-------------------

- [ ] Regelmäßiger Backup-Zeitplan konfiguriert
- [ ] Backup-Daten verschlüsselt
- [ ] Wiederherstellungsverfahren getestet

Update- und Patch-Management
-----------------------------

- [ ] Mechanismus zum Empfangen von Sicherheitsupdate-Benachrichtigungen eingerichtet
- [ ] Update-Verfahren dokumentiert
- [ ] System zur Überprüfung von Updates in Testumgebung eingerichtet

Reaktion auf Sicherheitsvorfälle
=================================

Reaktionsverfahren bei Sicherheitsvorfällen:

1. **Erkennung von Vorfällen**

   - Überprüfung von Protokollen
   - Erkennung abnormaler Zugriffsmuster
   - Überprüfung von Systemanormalitäten

2. **Erstreaktion**

   - Identifizierung des Umfangs der Auswirkungen
   - Verhinderung der Schadensausweitung (Stoppen betroffener Dienste etc.)
   - Sicherung von Beweisen

3. **Untersuchung und Analyse**

   - Detaillierte Analyse von Protokollen
   - Identifizierung des Eindringwegs
   - Identifizierung möglicherweise durchgesickerter Daten

4. **Wiederherstellung**

   - Behebung von Schwachstellen
   - Systemwiederherstellung
   - Verstärkung der Überwachung

5. **Nachbereitung**

   - Erstellung eines Vorfallsberichts
   - Umsetzung von Präventivmaßnahmen
   - Berichterstattung an Stakeholder

Referenzinformationen
======================

- `OpenSearch Security Plugin <https://opensearch.org/docs/latest/security-plugin/>`__
- `OWASP Top 10 <https://owasp.org/www-project-top-ten/>`__
- `CIS Benchmarks <https://www.cisecurity.org/cis-benchmarks/>`__

Bei Fragen oder Problemen zur Sicherheit wenden Sie sich bitte an:

- Issues: https://github.com/codelibs/fess/issues
- Kommerzieller Support: https://www.n2sm.net/en.html
