=====================================
Selbst gehostete Alternative zu Glean
=====================================

Einleitung
==========

Diese Seite richtet sich an Leserinnen und Leser, die eine Alternative zu Glean suchen, die sie selbst hosten und betreiben können.
|Fess| ist ein Open-Source-Enterprise-Suchserver unter der Apache License 2.0.
Diese Seite zeigt, was die eigenen Seiten von Glean sagen, welche Funktionen von |Fess| dieselben Anforderungen abdecken und was |Fess| nicht bietet.

Die Angaben zu |Fess| beziehen sich auf Version 15.10.
Die Informationen über Glean wurden im Dezember 2026 auf den Seiten geprüft, die unter „Referenzen“ aufgeführt sind.
Die Seiten der Anbieter können sich ändern; prüfen Sie sie daher vor Ihrer Entscheidung erneut.
Diese Seite bewertet die Produkte nicht. Glean ist eine Marke ihres Inhabers, und das |Fess|-Projekt steht in keiner Verbindung zu Glean.

Was die Seiten von Glean sagen
==============================

Die folgende Tabelle enthält nur das, was die eigenen Seiten von Glean sagen.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Aspekt
     - Was die Seiten von Glean sagen
   * - Bereitstellung
     - Es gibt zwei Modelle. Bei „Glean Hosted“ betreibt Glean den Dienst auf GCP. Bei „Customer Hosted“ läuft er in der eigenen GCP- oder AWS-Umgebung des Kunden, und Glean betreibt ihn weiterhin als Managed Service
   * - Konnektoren
     - 275+ sofort einsatzbereite Konnektoren sowie weitere Möglichkeiten, Quellen hinzuzufügen, etwa benutzerdefinierte Konnektoren und MCP-Server
   * - Berechtigungen
     - Konnektoren rufen die Berechtigungen aus jeder Quelle ab, und die Suchergebnisse folgen den Berechtigungen, die in der angebundenen Anwendung festgelegt sind
   * - LLM
     - Modelle von Anbietern wie OpenAI, Google, Anthropic und Amazon, mit Ihrem eigenen Schlüssel oder dem Schlüssel von Glean. Die Verfügbarkeit hängt von der Bereitstellung ab

Worin sich |Fess| unterscheidet
===============================

- |Fess| ist Software, die Sie zusammen mit OpenSearch selbst installieren und betreiben. Sie läuft auf Ihren eigenen Servern oder in Ihrem eigenen Cloud-Konto, mit Docker, unter Linux (ZIP, RPM, DEB) oder unter Windows (ZIP)
- Der Quellcode ist öffentlich, und es fallen keine Lizenzkosten an. Die Kosten sind Server und Betriebsaufwand
- Der Index liegt in dem OpenSearch, das Sie selbst betreiben. Wenn Sie einen externen LLM- oder Embedding-Dienst nutzen, werden Fragen und Dokumentinhalte an diesen Dienst gesendet

Wie die Bestandteile einander entsprechen
=========================================

Die Tabelle ordnet Aufgaben zu; sie sagt nichts über Funktionsgleichheit aus.

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - Anforderung
     - In |Fess|
     - Wo Sie nachlesen
   * - Websites und Dateiserver
     - Web- und Datei-Crawls (HTTP/HTTPS, ``file``, ``smb``, ``smb1``, ``ftp``) sowie ``s3://`` und ``gcs://`` mit Storage-Plugins
     - :doc:`file-server-search`
   * - SaaS und Datenbanken
     - Datenspeicher-Plugins (``fess-ds-*``), unten aufgelistet
     - :doc:`datastore-basics`
   * - Berechtigungsabhängige Ergebnisse
     - Rollen, Gruppen und Benutzer, mit LDAP und Single Sign-on (OpenID Connect, SAML, SPNEGO, Microsoft Entra ID)
     - :doc:`guide-05`, :doc:`guide-15`
   * - Aus Suchergebnissen generierte Antworten
     - KI-Suchmodus (RAG) mit Ollama, OpenAI, Gemini oder Amazon Bedrock. Experimentelle Funktion, standardmäßig deaktiviert
     - :doc:`guide-19`
   * - Suche durch KI-Agenten
     - Mit dem MCP-Server-Plugin (``fess-webapp-mcp``) können KI-Agenten |Fess| durchsuchen
     - :doc:`guide-20`
   * - Suchseite und API
     - Eine auf einem Theme basierende Suchseite und die API ``/api/v2``
     - :doc:`guide-11`

Für 15.10 sind die folgenden Datenspeicher-Plugins veröffentlicht.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Kategorie
     - Plugin (Ziel)
   * - Cloud-Speicher
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams und mehr)
   * - Zusammenarbeit
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (lokal betriebener SharePoint Server)
   * - Entwicklung und Geschäftssysteme
     - ``fess-ds-git`` (Git-Repositorys), ``fess-ds-salesforce`` (Salesforce)
   * - Daten
     - ``fess-ds-db`` (über JDBC erreichbare Datenbanken), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (Wikipedia-Dumps)

Was |Fess| nicht bietet
=======================

Prüfen Sie die folgenden Punkte, bevor Sie sich für |Fess| als Ersatz entscheiden.

- **Dieselbe Bandbreite an Konnektoren.** Die obige Liste ist viel kürzer als die, die Glean angibt. Für eine nicht aufgeführte Quelle schreiben Sie ein Datenspeicher-Plugin (:doc:`guide-17`) oder registrieren Dokumente über die Admin-API
- **Ein Agent-Builder.** |Fess| bietet Suche und den KI-Suchmodus. Es erstellt keine Geschäftsabläufe als Agenten und führt sie auch nicht aus
- **Live-Abfragen an die Quellen.** |Fess| durchsucht den Index, den es aufgebaut hat; Änderungen erscheinen daher erst nach dem nächsten Crawl
- **Ein Dienst, den das Projekt für Sie betreibt.** Sie betreiben |Fess| und OpenSearch selbst. Kommerzielle Supportangebote finden Sie unter `Kommerzieller Support <https://fess.codelibs.org/de/support-services.html>`__
- **Automatische Zuordnung der Berechtigungen für jede Quelle.** Wie Berechtigungen übernommen werden, hängt vom Datenspeicher-Plugin ab, und manche Plugins übernehmen keine. Das Feld „Berechtigungen“ einer neuen Konfiguration ist mit ``{role}guest`` vorbelegt; prüfen Sie es daher, und testen Sie mit einem Benutzer, der ein Dokument nicht sehen darf

Wann |Fess| infrage kommt
=========================

|Fess| kommt infrage, wenn Folgendes zutrifft.

- Sie möchten das Suchsystem selbst betreiben und den Index in Ihrer eigenen Umgebung behalten
- Ihre Daten liegen hauptsächlich auf Websites und Dateiservern oder in Quellen, die die Datenspeicher-Plugins abdecken
- Sie benötigen die Suche selbst, mit generierten Antworten als optionaler Ergänzung

Ein verwaltetes Produkt passt besser, wenn Sie viele SaaS-Konnektoren und Agentenfunktionen ohne Entwicklungsaufwand benötigen und den Betrieb dem Anbieter überlassen möchten.

Mit Ihren eigenen Daten ausprobieren
====================================

Starten Sie |Fess| mit Docker nach den Schritten in :doc:`guide-02`, crawlen Sie einen Teil Ihrer Daten und prüfen Sie Folgendes.

- Ob die erwarteten Dokumente indexiert wurden
- Ob die Wörter, nach denen Ihre Benutzer suchen, die richtigen Dokumente oben anzeigen
- Ob ein Benutzer ohne Berechtigung eingeschränkte Dokumente nicht finden kann

Wie sich |Fess| im Vergleich zu anderen Arten von Suchlösungen darstellt, lesen Sie unter :doc:`comparison`.

Referenzen
==========

- `Glean deployment models <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `About Glean connectors <https://docs.glean.com/connectors/about>`__
- `Glean connectors <https://www.glean.com/platform/connectors>`__
- `LLMs in Glean <https://docs.glean.com/administration/llms>`__
- `Übersicht der Datenspeicher-Konnektoren <https://fess.codelibs.org/de/stable/config/datastore/ds-overview.html>`__
- `Konfiguration rollenbasierter Suche <https://fess.codelibs.org/de/stable/config/security-role.html>`__
- `Experimentelle Funktionen <https://fess.codelibs.org/de/stable/config/experimental-features.html>`__
