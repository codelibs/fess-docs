===============================
Port- und Netzwerkkonfiguration
===============================

Übersicht
=========

Dieser Abschnitt beschreibt die netzwerkbezogenen Konfigurationen von |Fess|.
Er behandelt Einstellungen für Netzwerkverbindungen wie Änderungen der Portnummer, Proxy-Konfiguration und HTTP-Kommunikationseinstellungen.

Konfiguration der verwendeten Ports
===================================

Standard-Ports
----------------

|Fess| verwendet standardmäßig die folgenden Ports.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Dienst
     - Portnummer
   * - |Fess|-Webanwendung
     - 8080
   * - OpenSearch (HTTP)
     - 9200
   * - OpenSearch (Transport)
     - 9300

Ändern des Ports der |Fess|-Webanwendung
----------------------------------------

Konfiguration in Linux-Umgebungen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Um die Portnummer unter Linux / macOS zu ändern, setzen Sie ``FESS_PORT`` im oberen Teil von ``bin/fess.in.sh``.

::

    FESS_PORT=8080

Beispiel für die Verwendung von Port 80:

::

    FESS_PORT=80

.. note::
   Für die Verwendung von Portnummern unter 1024 sind Root-Rechte oder entsprechende Berechtigungen (CAP_NET_BIND_SERVICE) erforderlich.

Konfiguration über Umgebungsvariablen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sie können die Portnummer auch über eine Umgebungsvariable angeben.

::

    export FESS_PORT=8080

.. warning::
   Die Umgebungsvariable ``FESS_PORT`` ist nur unter Linux / macOS verfügbar. Unter Windows bearbeiten Sie ``-Dfess.port`` direkt in ``bin\fess.in.bat``.

Bei RPM/DEB-Paketen
~~~~~~~~~~~~~~~~~~~~~~~~

Bei RPM-Paketen bearbeiten Sie ``/etc/sysconfig/fess``, bei DEB-Paketen ``/etc/default/fess``.

::

    FESS_PORT=8080

Konfiguration in Windows-Umgebungen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In Windows-Umgebungen bearbeiten Sie ``bin\fess.in.bat``.

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.port=8080

Bei Registrierung als Windows-Dienst
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Wenn Sie |Fess| in einer Windows-Umgebung als Dienst registrieren und verwenden möchten, ändern Sie bitte auch die Portkonfiguration in ``bin\service.bat``.
Weitere Informationen finden Sie unter :doc:`setup-windows-service`.

Konfiguration des Kontextpfads
------------------------------

Wenn Sie |Fess| in einem Unterverzeichnis veröffentlichen möchten, können Sie einen Kontextpfad konfigurieren.

**Linux:**

::

    export FESS_CONTEXT_PATH=/search

Unter Windows bearbeiten Sie ``-Dfess.context.path`` direkt in ``bin\fess.in.bat``.

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.context.path=/search

Mit dieser Einstellung wird der Zugriff unter ``http://localhost:8080/search/`` möglich.

.. warning::
   Die Umgebungsvariable ``FESS_CONTEXT_PATH`` ist nur unter Linux / macOS verfügbar. Unter Windows bearbeiten Sie ``-Dfess.context.path`` direkt in ``bin\fess.in.bat``.
   Bei einem mit ``service.bat`` registrierten Windows-Dienst hat ``-Dfess.context.path`` in ``FESS_PARAMS`` Vorrang; bearbeiten Sie daher auch ``service.bat`` und registrieren Sie den Dienst erneut.

.. warning::
   Wenn Sie den Kontextpfad ändern, müssen Sie auch die Pfade für statische Dateien entsprechend konfigurieren.

Proxy-Konfiguration
===================

Übersicht
---------

Beim Crawling externer Websites aus einem Intranet oder beim Zugriff auf externe APIs kann die Kommunikation durch eine Firewall blockiert werden.
In solchen Umgebungen ist eine Konfiguration für die Kommunikation über einen Proxy-Server erforderlich.

Proxy-Konfiguration für den Crawler
-----------------------------------

Grundkonfiguration
~~~~~~~~~~~~~~~~~~

Geben Sie in den Crawl-Einstellungen in der Verwaltungsoberfläche die folgenden Konfigurationsparameter an.

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

Konfiguration eines Proxys mit Authentifizierung
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Wenn der Proxy-Server eine Authentifizierung erfordert, fügen Sie Folgendes hinzu.

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

Ausschluss bestimmter Hosts vom Proxy
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Die Crawler-Proxy-Einstellungen unterstützen nonProxyHosts nicht.
Um bestimmte Hosts vom Proxy auszuschließen, verwenden Sie die Umgebungsvariable ``FESS_NON_PROXY_HOSTS``.
Diese Einstellung wird in die Java-Systemeigenschaft ``http.nonProxyHosts`` umgewandelt und gilt für die gesamte HTTP-Kommunikation von |Fess|.

::

    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

Standard-Proxy-Konfiguration für den Crawler
--------------------------------------------

Um einen Standard-Proxy festzulegen, wenn ``client.proxyHost`` nicht in den einzelnen Crawl-Konfigurationen angegeben ist, konfigurieren Sie dies in ``fess_config.properties``.
Diese Einstellung gilt für den Standard-Proxy des Crawlers sowie für die HTTP-Kommunikation der LLM-Integration und für Plugin-Downloads.
Sie gilt jedoch nicht für die Kommunikation einiger Java-Bibliotheken wie der SSO-Authentifizierung.
Um einen Proxy für die gesamte |Fess|-Anwendung (einschließlich SSO-Authentifizierung) anzuwenden, verwenden Sie die weiter unten beschriebenen Umgebungsvariablen (``FESS_PROXY_HOST`` usw.).

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

.. warning::
   Passwörter werden unverschlüsselt gespeichert. Setzen Sie entsprechende Dateiberechtigungen.

.. note::
   Die Einstellungen ``http.proxy.*`` gelten nicht für die SSO-Authentifizierung usw.
   Um einen Proxy für die gesamte |Fess|-Anwendung einschließlich SSO-Authentifizierung (JVM-weite HTTP-Kommunikation) zu verwenden, setzen Sie die Umgebungsvariablen ``FESS_PROXY_HOST`` und ``FESS_PROXY_PORT``.
   Einzelheiten siehe „Proxy-Konfiguration über Umgebungsvariablen“ weiter unten.

Proxy-Konfiguration über Umgebungsvariablen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Wenn Java-Bibliotheken wie SSO-Authentifizierung einen Proxy verwenden müssen, müssen Sie ihn über Umgebungsvariablen konfigurieren.
Diese Umgebungsvariablen werden in Java-Systemeigenschaften (``http.proxyHost``, ``https.proxyHost`` usw.) umgewandelt.

::

    FESS_PROXY_HOST=proxy.example.com
    FESS_PROXY_PORT=8080
    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

Für RPM-Pakete konfigurieren Sie in ``/etc/sysconfig/fess``. Für DEB-Pakete konfigurieren Sie in ``/etc/default/fess``.

Um beim Windows-ZIP-Paket Hosts anzugeben, die vom Proxy ausgeschlossen werden sollen, fügen Sie die folgende Zeile am Ende von ``bin\fess.in.bat`` hinzu. Der Wert enthält ``|``, setzen Sie ihn daher in Anführungszeichen.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|*.local|192.168.*"

Wenn Sie |Fess| als Windows-Dienst betreiben, registrieren Sie den Dienst nach der Änderung mit ``bin\service.bat remove`` und ``bin\service.bat install`` neu.

.. note::
   Die Einstellungen ``http.proxy.*`` in ``fess_config.properties`` werden für den Standard-Proxy des Crawlers sowie für die LLM-Integration und Plugin-Downloads verwendet.
   Um einen Proxy für die gesamte |Fess|-Anwendung einschließlich SSO-Authentifizierung (JVM-weite HTTP-Kommunikation) zu verwenden, setzen Sie die oben genannten Umgebungsvariablen.

HTTP-Kommunikationseinstellungen
================================

Beschränkung von Datei-Uploads
------------------------------

Sie können die Größe von Datei-Uploads aus der Verwaltungsoberfläche beschränken.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Konfigurationselement
     - Beschreibung
   * - ``http.fileupload.max.size``
     - Maximale Datei-Upload-Größe (Standard: 262144000 Bytes = 250 MB)
   * - ``http.fileupload.threshold.size``
     - Schwellenwertgröße für die Speicherung im Arbeitsspeicher (Standard: 262144 Bytes = 256 KB)
   * - ``http.fileupload.max.file.count``
     - Anzahl der Dateien, die gleichzeitig hochgeladen werden können (Standard: 10)

Konfigurationsbeispiel in ``fess_config.properties``:

::

    http.fileupload.max.size=524288000
    http.fileupload.threshold.size=524288
    http.fileupload.max.file.count=20

OpenSearch-Verbindungseinstellungen
------------------------------------

Sie können die OpenSearch-Verbindungs-URL und das Intervall der Integritätsprüfung (Heartbeat) konfigurieren.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Konfigurationselement
     - Beschreibung
   * - ``search_engine.http.url``
     - OpenSearch-URL (Standard: http://localhost:9200). Die Umgebungsvariable ``SEARCH_ENGINE_HTTP_URL`` hat Vorrang (siehe unten).
   * - ``search_engine.heartbeat_interval``
     - Intervall der Integritätsprüfung (Millisekunden, Standard: 10000)

Ändern der OpenSearch-Verbindung
--------------------------------

Die URL, zu der |Fess| sich verbindet, legen Sie mit der Umgebungsvariablen
``SEARCH_ENGINE_HTTP_URL`` fest. Sie hat Vorrang vor ``search_engine.http.url``
in ``fess_config.properties``. ``bin/fess.in.sh`` des ZIP-Pakets und die
Umgebungsdatei der RPM/DEB-Pakete setzen diese Variable standardmäßig auf
``http://localhost:9200``. Eine Änderung von ``search_engine.http.url`` ändert
das Verbindungsziel daher nicht. Das ZIP-Paket unter Windows liest diese
Variable nicht.

Wo Sie sie setzen, hängt von der Installationsart ab:

- ZIP-Paket: Bearbeiten Sie die Zeile ``SEARCH_ENGINE_HTTP_URL`` in
  ``bin/fess.in.sh``, oder exportieren Sie ``SEARCH_ENGINE_HTTP_URL`` in der
  Umgebung, in der |Fess| gestartet wird (siehe :doc:`../install/install-linux`).
- RPM/DEB-Paket: ``SEARCH_ENGINE_HTTP_URL`` in ``/etc/sysconfig/fess`` (RPM)
  oder ``/etc/default/fess`` (DEB).
- Docker: die Container-Umgebungsvariable ``SEARCH_ENGINE_HTTP_URL`` (siehe
  :doc:`../install/install-docker`).
- ZIP-Paket unter Windows: die Zeile ``-Dfess.search_engine.http_address`` in
  ``bin\fess.in.bat`` (siehe :doc:`../install/install-windows`).

::

    SEARCH_ENGINE_HTTP_URL=http://opensearch-cluster.example.com:9200

Verbindung zu mehreren Knoten
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Um eine Verbindung zu mehreren OpenSearch-Knoten herzustellen, trennen Sie die
URLs durch Kommas. Sind einige der Knoten ausgefallen, verbindet sich |Fess| mit
den übrigen.

::

    SEARCH_ENGINE_HTTP_URL=http://node1:9200,http://node2:9200,http://node3:9200

Konfiguration von SSL/TLS-Verbindungen
--------------------------------------

Für HTTPS-Verbindungen zu OpenSearch geben Sie auf dieselbe Weise wie oben eine
``https://``-URL an:

::

    SEARCH_ENGINE_HTTP_URL=https://opensearch.example.com:9200

Das CA-Zertifikat und die Anmeldedaten legen Sie in ``fess_config.properties``
fest:

::

    search_engine.http.ssl.certificate_authorities=/path/to/ca.crt
    search_engine.username=admin
    search_engine.password=admin_password

.. note::
   Für die Zertifikatsvalidierung geben Sie den Pfad zum CA-Zertifikat unter ``certificate_authorities`` an.

Konfiguration virtueller Hosts
==============================

Übersicht
---------

|Fess| kann Suchergebnisse basierend auf dem Hostnamen, über den darauf zugegriffen wird, unterschiedlich darstellen.
Weitere Informationen finden Sie unter :doc:`security-virtual-host`.

Grundkonfiguration
------------------

Konfigurieren Sie virtuelle Hosts über die Verwaltungsoberfläche „System > Allgemein“ (``virtual.host.headers``).
Geben Sie pro Zeile einen virtuellen Host im Format ``Host:Hostname[:Port]=VirtualHostName`` an.
Der Standardwert ist leer (nicht gesetzt), und die Funktion für virtuelle Hosts ist deaktiviert.

::

    Host:search1.example.com=site1
    Host:search2.example.com=site2

.. note::
   Der Wert von ``virtual.host.headers`` ist KEINE Liste von Header-Namen wie ``X-Forwarded-Host,Host``.
   Jede Zeile beschreibt eine Zuordnung in der Form ``Header-Name:Header-Wert=VirtualHostName``.
   Einzelheiten zum Format und zu den Einschränkungen finden Sie unter :doc:`security-virtual-host`.

Integration mit Reverse-Proxys
==============================

Konfigurationsbeispiel für Nginx
--------------------------------

::

    server {
        listen 80;
        server_name search.example.com;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

Konfigurationsbeispiel für Apache
---------------------------------

::

    <VirtualHost *:80>
        ServerName search.example.com

        ProxyPreserveHost On
        ProxyPass / http://localhost:8080/
        ProxyPassReverse / http://localhost:8080/

        RequestHeader set X-Forwarded-Proto "http"
        RequestHeader set X-Forwarded-Host "search.example.com"
    </VirtualHost>

SSL/TLS-Terminierung
--------------------

Konfigurationsbeispiel für SSL/TLS-Terminierung am Reverse-Proxy (Nginx):

::

    server {
        listen 443 ssl http2;
        server_name search.example.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto https;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

.. note::
   Die Weitergabe des Headers ``X-Forwarded-Proto`` ändert nicht das Schema, mit dem |Fess| absolute URLs bildet (zum Beispiel im OpenSearch-Beschreibungsdokument und im SAML-Ziel). Das Schema wird durch die Connector-Einstellungen bestimmt. Setzen Sie ``tomcat.secure=true``, ``tomcat.scheme=https`` und ``tomcat.proxyPort=443`` in ``tomcat_config.properties`` (standardmäßig auskommentiert), lassen Sie den Reverse-Proxy den ursprünglichen ``Host``-Header unverändert weitergeben und starten Sie |Fess| neu.

Firewall-Konfiguration
======================

Öffnen erforderlicher Ports
---------------------------

Um |Fess| von extern zugänglich zu machen, öffnen Sie die folgenden Ports.

**Konfigurationsbeispiel für iptables:**

::

    # Fess-Webanwendung
    iptables -A INPUT -p tcp --dport 8080 -j ACCEPT

    # Für HTTPS-Zugriff (über Reverse-Proxy)
    iptables -A INPUT -p tcp --dport 443 -j ACCEPT

**Konfigurationsbeispiel für firewalld:**

::

    # Fess-Webanwendung
    firewall-cmd --permanent --add-port=8080/tcp
    firewall-cmd --reload

Konfiguration von Sicherheitsgruppen (Cloud-Umgebungen)
-------------------------------------------------------

In Cloud-Umgebungen wie AWS, GCP oder Azure öffnen Sie bitte die entsprechenden Ports über Sicherheitsgruppen oder Netzwerk-ACLs.

Empfohlene Konfiguration:

- Eingehend: Ports 80/443 (über HTTP-Reverse-Proxy)
- Zugriff auf Port 8080 nur intern erlauben
- Zugriff auf die OpenSearch-Ports 9200/9300 nur intern erlauben

Fehlersuche
======================

Kein Zugriff nach Portänderung möglich
--------------------------------------

1. Überprüfen Sie, ob |Fess| neu gestartet wurde.
2. Überprüfen Sie, ob der entsprechende Port in der Firewall geöffnet ist.
3. Überprüfen Sie Fehler in der Protokolldatei (``fess.log``).

Crawling über Proxy nicht möglich
---------------------------------

1. Überprüfen Sie, ob Hostname und Port des Proxy-Servers korrekt sind.
2. Wenn der Proxy-Server eine Authentifizierung erfordert, konfigurieren Sie Benutzername und Passwort.
3. Überprüfen Sie, ob Verbindungsversuche im Protokoll des Proxy-Servers aufgezeichnet werden.
4. Überprüfen Sie, ob die Konfiguration von ``nonProxyHosts`` korrekt ist.

Keine Verbindung zu OpenSearch möglich
--------------------------------------

1. Überprüfen Sie, ob OpenSearch läuft.
2. Überprüfen Sie, ob die Einstellung ``search_engine.http.url`` korrekt ist.
3. Überprüfen Sie die Netzwerkverbindung: ``curl http://localhost:9200``
4. Überprüfen Sie Fehler im OpenSearch-Protokoll.

Fehlfunktion beim Zugriff über Reverse-Proxy
----------------------------------------------------

1. Überprüfen Sie, ob der Header ``X-Forwarded-Host`` korrekt konfiguriert ist.
2. Überprüfen Sie, ob der Header ``X-Forwarded-Proto`` korrekt konfiguriert ist. Dieser Header allein ändert das Schema der absoluten URLs, die |Fess| bildet, nicht; zusätzlich sind ``tomcat.secure``, ``tomcat.scheme`` und ``tomcat.proxyPort`` erforderlich (siehe den Hinweis im Abschnitt SSL/TLS-Terminierung oben).
3. Überprüfen Sie, ob der Kontextpfad korrekt konfiguriert ist.
4. Überprüfen Sie Fehler im Reverse-Proxy-Protokoll.

Referenzinformationen
=====================

- :doc:`setup-memory` - Speicherkonfiguration
- :doc:`setup-windows-service` - Windows-Dienst-Konfiguration
- :doc:`security-virtual-host` - Konfiguration virtueller Hosts
- :doc:`crawler-advanced` - Erweiterte Crawler-Konfiguration
- `OpenSearch Configuration <https://opensearch.org/docs/latest/install-and-configure/configuration/>`_
