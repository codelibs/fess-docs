===============================================================
Benutzerauthentifizierung für MCP einrichten (Modus fess_oauth)
===============================================================

Einleitung
==========

Mit dem Plugin ``fess-webapp-mcp`` arbeitet |Fess| im Modus ``fess_oauth`` als OAuth-2.1-Autorisierungsserver.
Benutzer eines MCP-Clients melden sich bei |Fess| an und geben die Verbindung frei; der Client sucht dann mit den Berechtigungen dieses Benutzers.

Diese Seite beschreibt die Anforderungen des Modus ``fess_oauth``, die Einstellungen, die zu veröffentlichenden Pfade und die Verwaltung der Freigaben.
Wie Sie das Plugin installieren und welche Werkzeuge ``/mcp`` bereitstellt, erklärt :doc:`guide-20`.

Den Authentifizierungsmodus wählen
==================================

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - Für die Suche verwendete Berechtigungen
     - Einsatzzweck
   * - ``none`` (Standardwert)
     - Gast
     - Ohne Authentifizierung. Funktionstest in der lokalen Umgebung
   * - ``fess_token``
     - Die im Zugriffstoken festgelegten
     - Batch-Jobs und Agenten, die nicht zwischen Benutzern unterscheiden
   * - ``oauth``
     - Die aus einem JWT eines externen Autorisierungsservers ermittelten
     - Umgebungen, die einen vorhandenen Autorisierungsserver nutzen
   * - ``fess_oauth``
     - Die des angemeldeten Benutzers
     - Umgebungen, die den Suchumfang je Benutzer trennen. Ein externer Autorisierungsserver ist nicht erforderlich

Anforderungen
=============

- |Fess| 15.10 und ``fess-webapp-mcp`` 15.10.1 oder neuer
- Benutzerkonten (|Fess|-Benutzer, LDAP oder ein eingerichtetes SSO)
- Eine öffentliche ``https``-URL. ``http`` kann nur für ``localhost``, ``127.0.0.1`` und ``[::1]`` verwendet werden

.. warning::

   ``fess-webapp-mcp`` 15.10.0 unterstützt ``fess_oauth`` nicht.
   Wenn Sie ``mcp.auth.mode=fess_oauth`` festlegen und noch 15.10.0 verwenden, läuft ``/mcp`` ohne Authentifizierung.
   Besteht Ihre Konfiguration aus mehreren Knoten, aktualisieren Sie das Plugin auf allen Knoten, bevor Sie die Einstellung vornehmen.

Den Modus aktivieren
====================

Fügen Sie in ``system.properties`` die folgenden zwei Zeilen hinzu.
Die Datei liegt bei der ZIP-Version unter ``app/WEB-INF/conf/system.properties``, bei den RPM/DEB-Versionen unter ``/etc/fess/system.properties``.

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

Geben Sie in ``mcp.oauth.server.issuer`` die URL von |Fess| an, über die die Benutzer zugreifen.
Gibt es einen Kontextpfad, schließen Sie ihn mit ein.
Änderungen wirken nach wenigen Sekunden; ein Neustart ist nicht nötig.

Geben Sie bei der Docker-Version die Einstellungen in ``compose.yaml`` als Umgebungsvariablen von ``fess01`` an und erstellen Sie den Container neu.

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

Die Einstellungen prüfen
------------------------

Rufen Sie die Metadaten des Autorisierungsservers ab.
Prüfen Sie, dass HTTP 200 zurückgegeben wird und ``issuer`` mit der festgelegten URL übereinstimmt.

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

Rufen Sie anschließend ``/mcp`` ohne Anmeldedaten auf.
Wird HTTP 401 zurückgegeben, ist die Authentifizierung aktiv.

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

Verbindungen von Webdiensten zulassen
=====================================

In der Standardkonfiguration lassen sich nur Clients registrieren, die das Ergebnis der Autorisierung auf dem Computer des Benutzers entgegennehmen (etwa Claude Code).
Wenn Sie einen Webdienst wie claude.ai verwenden, registrieren Sie die Redirect-URI dieses Dienstes.

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Dienst
     - Redirect-URI
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT (Experimental)
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

Trennen Sie mehrere URIs durch Kommas.
Geben Sie vollständige ``https``-URLs an. Platzhalter (Wildcards) können nicht verwendet werden.

.. warning::

   An die zugelassenen Dienste werden die Suchergebnisse der Benutzer und die Texte von Dokumenten gesendet.
   Legen Sie vor der Registrierung fest, welche Dokumente gesendet werden dürfen.

Bei Clients registrieren
========================

Registrieren Sie bei jedem Client ``https://fess.example.com/mcp``.
Clients werden über die dynamische Client-Registrierung (RFC 7591) automatisch registriert, sodass Sie weder eine Client-ID noch ein Client-Secret ausstellen müssen.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Client
     - Registrierung
   * - Claude Code
     - Führen Sie ``claude mcp add --transport http fess https://fess.example.com/mcp`` aus und authentifizieren Sie sich über ``/mcp``
   * - Claude (claude.ai)
     - Fügen Sie ihn als benutzerdefinierten Konnektor hinzu. Die Anmeldemethode ist OAuth, der OAuth-Client wird automatisch registriert (DCR). Bei den Plänen Team und Enterprise fügt ein Inhaber der Organisation ihn hinzu
   * - ChatGPT (Experimental)
     - Fügen Sie ihn als benutzerdefinierten MCP-Server mit OAuth hinzu. Verfügbar für Workspaces der Pläne Business, Enterprise und Edu

.. warning::

   Weisen Sie die Benutzer an, nur eine Verbindung zu erlauben, die sie selbst begonnen haben.
   Wer einen von einer anderen Person geschickten Link genehmigt, ermöglicht dieser Person möglicherweise, mit den Berechtigungen des Benutzers zu suchen.
   Auch die Freigabeseite weist darauf hin.

Einen Reverse-Proxy konfigurieren
=================================

Einstellungen in |Fess|
-----------------------

Wenn |Fess| hinter einem Reverse-Proxy läuft, legen Sie in ``fess_config.properties`` die folgenden Werte fest.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Schlüssel
     - Wert
   * - ``rate.limit.trusted.proxies``
     - Fügen Sie die IP-Adresse des Proxys zum Standardwert ``127.0.0.1,::1`` hinzu. Ohne diese Ergänzung teilen sich alle Benutzer die Obergrenzen für die Anmeldung (Client-Registrierung und Token-Anfragen), die je IP-Adresse gezählt werden
   * - ``session.cookie.secure``
     - ``true``

Zu veröffentlichende Pfade
--------------------------

Ein Webdienst verbindet sich von den Servern des Dienstes aus mit |Fess|.
Nur die folgenden Pfade müssen im Internet erreichbar sein.

- ``/mcp``
- ``/mcp-oauth/register``, ``/mcp-oauth/token``, ``/mcp-oauth/revoke``, ``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``, ``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

Die Anmeldeseite und die Freigabeseite werden vom Browser des Benutzers geöffnet, daher ist auch eine Konfiguration möglich, in der sie nur im internen Netzwerk erreichbar sind.

Lassen Sie die Pfade nur bei exakter Übereinstimmung zu.
Wenn Sie eine Regel mit Präfixabgleich wie ``/css/`` hinzufügen, lässt sich die Beschränkung möglicherweise mit einem Pfad wie ``/css/..;/admin/`` umgehen.
Wenn Sie den Präfixabgleich verwenden, weisen Sie Anfragen ab, deren Pfad ``;``, ``%``, ``\``, ``//`` oder ``/..`` enthält.

Bei Verwendung eines Kontextpfads
---------------------------------

Clients suchen die Metadaten direkt unter dem Stammverzeichnis des Hosts.
Ist |Fess| unter ``https://fess.example.com/fess`` veröffentlicht, richten Sie im Proxy die folgenden Weiterleitungen ein.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Anfrage
     - Weiterleitungsziel
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

Freigaben verwalten
===================

Gültigkeitsdauer
----------------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Benutzer
     - Dauer der Freigabe
     - Bedingungen für ein Ende vor Ablauf
   * - |Fess|-Benutzer
     - 7 Tage
     - Widerruf, Änderung von Passwort, Rollen oder Gruppen, Löschen des Benutzers
   * - Benutzer aus LDAP und SSO
     - 8 Stunden
     - Widerruf

Ein Zugriffstoken ist 1 Stunde gültig; solange die Freigabe gültig ist, erneuert der Client es.
Für Benutzer aus LDAP und SSO werden bis zum Ende der Freigabe die Berechtigungen zum Zeitpunkt der Anmeldung verwendet.
Auch wenn das Konto in der Authentifizierungsinfrastruktur deaktiviert wird, sind Suchen möglich, bis die Freigabe widerrufen wird oder abläuft.

Widerruf
--------

Unter ``https://fess.example.com/mcp-oauth/grants`` können Sie die Liste der Freigaben einsehen und Freigaben widerrufen.
Benutzern werden ihre eigenen Freigaben angezeigt, Administratoren die Freigaben aller Benutzer.

Durch die folgenden Aktionen werden Freigaben nicht widerrufen.

- Abmelden von |Fess|
- Ändern von ``mcp.auth.mode``
- Entfernen einer URI aus ``mcp.oauth.server.allowed.redirect.uris`` (nur neue Freigaben werden verhindert)

Auch wenn Sie die Verbindung auf der Client-Seite löschen, kann die Freigabe in |Fess| bestehen bleiben.
Prüfen Sie nach Ende der Nutzung in der Liste, dass sie widerrufen ist.

Audit-Protokoll
---------------

Freigaben und Widerrufe werden im Audit-Protokoll (``audit.log``) als ``MCP_OAUTH_GRANT`` und ``MCP_OAUTH_REVOKE`` aufgezeichnet.

Einstellungen
=============

Die folgenden Einstellungen geben Sie in ``system.properties`` an.

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - Schlüssel
     - Standardwert
     - Inhalt
   * - ``mcp.oauth.server.issuer``
     - (leer)
     - Öffentliche URL von |Fess|. Erforderlich
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - (leer)
     - Redirect-URIs der Webdienste, denen die Verbindung erlaubt ist
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - Gültigkeitsdauer eines Zugriffstokens (Sekunden)
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - Gültigkeitsdauer der Freigabe eines |Fess|-Benutzers (Sekunden)
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - Gültigkeitsdauer der Freigabe eines Benutzers aus LDAP oder SSO (Sekunden)

``mcp.oauth.issuer`` und andere Schlüssel, die ``server`` nicht enthalten, sind Einstellungen für den Modus ``oauth``.

Fehlerbehebung
==============

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Symptom
     - Ursache und Abhilfe
   * - ``/mcp`` antwortet ohne Authentifizierung
     - Das Plugin ist älter als 15.10.1, oder ``mcp.auth.mode`` ist nicht wirksam geworden. Prüfen Sie die Version in der Administrationsoberfläche unter [System] > [Plugin]
   * - ``/mcp`` gibt HTTP 503 zurück
     - ``mcp.oauth.server.issuer`` ist leer oder eine ``http``-URL, die die oben genannten Anforderungen nicht erfüllt. Dies tritt auch bei einem falschen Wert von ``mcp.auth.mode`` auf
   * - Die Registrierung des Clients scheitert mit ``invalid_redirect_uri``
     - Die Redirect-URI des Dienstes ist nicht in ``mcp.oauth.server.allowed.redirect.uris`` enthalten
   * - Die Verbindung erfolgt als anderer Benutzer
     - Im Browser besteht noch eine Anmeldung bei |Fess|. Öffnen Sie ``/logout/`` und verbinden Sie sich dann erneut
   * - Ein bestimmtes Dokument wird bei der Suche nicht gefunden
     - Die Berechtigungen des Benutzers enthalten die Rollen des Dokuments nicht. Suchen Sie als derselbe Benutzer über die Suchseite und vergleichen Sie die Ergebnisse

Testumgebung
============

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ ist eine Docker-Compose-Umgebung, in der der Modus ``fess_oauth`` bereits eingerichtet ist.
Sie enthält Beispieldokumente und zwei Benutzer.
Auch auf einem Computer ohne öffentliche URL können Sie mit dem mitgelieferten ``bin/tunnel.py`` eine temporäre ``https``-URL erzeugen und sich von claude.ai aus verbinden.
Das Vorgehen und die Einschränkungen finden Sie in der README des Repositorys.

Weiterführende Artikel
======================

- Die Werkzeuge von ``/mcp`` und die Verbindung mit einem Zugriffstoken: :doc:`guide-20`
- Berechtigungen für Dokumente entwerfen: :doc:`guide-05`
- LDAP und SSO einrichten: :doc:`guide-15`

Referenzen
==========

- `fess-webapp-mcp README (15.10.1) <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Benutzerdefinierte Konnektoren von Claude <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
