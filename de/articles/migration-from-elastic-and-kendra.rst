===================================================
Migration von Elastic Enterprise Search oder Kendra
===================================================

Einleitung
==========

Wenn Sie für die Websitesuche oder die interne Suche Elastic Enterprise Search (App Search, Workplace Search oder den verwalteten Webcrawler) oder Amazon Kendra einsetzen, haben beide Anbieter Änderungen an der Verfügbarkeit dieser Produkte veröffentlicht.
Diese Seite richtet sich an Leserinnen und Leser, die entscheiden müssen, wohin sie diese Suche verlagern, und wissen möchten, was |Fess| übernehmen kann und was neu aufgebaut werden muss.
Sie führt die von den Anbietern veröffentlichten Termine mit Links zu den Quellen auf, ordnet die Bestandteile dieser Produkte den passenden |Fess|-Funktionen zu und nennt die Reihenfolge der Arbeiten für einen Umstieg.

Die Angaben zu |Fess| beziehen sich auf Version 15.10.
Die Anbieterinformationen wurden im Dezember 2026 auf den Seiten geprüft, die unter „Was die Anbieter veröffentlicht haben“ aufgeführt sind.
Die Seiten der Anbieter können sich ändern; prüfen Sie sie daher vor Ihrer Entscheidung erneut.
Diese Seite bewertet die Produkte nicht. Sie behandelt nur, was |Fess| leistet und was Sie neu aufbauen müssen.

Was die Anbieter veröffentlicht haben
=====================================

Die folgende Tabelle enthält nur das, was die jeweilige Seite des Anbieters selbst sagt.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Produkt
     - Was die Seite des Anbieters sagt
   * - Elastic Enterprise Search
     - Die Produktlinie ist Enterprise Search 8.x; sie umfasst App Search, Workplace Search, die verwalteten Crawler (App Search Web Crawler und Elastic Web Crawler) und die verwalteten Konnektoren. Das Datum der Einstellungsankündigung ist der 15. April 2025. Die 8.x-Versionen werden bis zum 15. Januar 2027 gewartet und bis zum 15. Juli 2027 unterstützt. Elastic erklärt, dass es über den offiziellen Supportzeitraum hinaus keinen erweiterten Support anbieten kann. Elastic empfiehlt Elasticsearch (Elastic Cloud Serverless oder die gehostete Version 9.0) und für die verwalteten Crawler seinen selbstverwalteten Open Crawler
   * - Amazon Kendra
     - AWS hat Amazon Kendra mit Wirkung zum 30. Juni 2026 in den Maintenance Mode versetzt, und der Dienst steht seit dem 30. Juli 2026 für Neukunden nicht mehr zur Verfügung. Im Maintenance Mode wird der Dienst weiterhin vollständig unterstützt, mit Fehlerbehebungen und Sicherheitsupdates für Bestandskunden, jedoch ohne Entwicklung neuer Funktionen. AWS empfiehlt Amazon Bedrock Managed Knowledge Base. Weder die Seite zur Änderung der Verfügbarkeit noch die Produktseite, die unter der Überschrift „End of Support Notice“ den Hinweis für Neukunden enthält, nennt ein Datum für das Ende des Supports

Quellen (zuletzt im Dezember 2026 geprüft):

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS-Dokumentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra (AWS) <https://aws.amazon.com/kendra/>`__

|Fess| ist ein mögliches Ziel.
Die Wege, die die Anbieter empfehlen, bleiben weiterhin verfügbar.
|Fess| kommt infrage, wenn Sie eine Suche möchten, die Sie selbst betreiben und deren Quellcode öffentlich ist.

Was sich beim Umstieg auf |Fess| ändert
=======================================

- |Fess| ist Open-Source-Software unter der Apache License 2.0, die Sie zusammen mit OpenSearch selbst betreiben. |Fess| speichert seinen Index in OpenSearch; Elasticsearch wird nicht als Suchmaschine verwendet
- |Fess| importiert keinen bestehenden Elasticsearch-Index, keine App-Search-Engine und keinen Kendra-Index. Sie bauen den Index neu auf, entweder durch Crawling der ursprünglichen Daten oder durch die Registrierung von Dokumenten über die API
- Konfiguration und API sind andere. Die Crawl-Einstellungen, die Berechtigungseinstellungen und der Client-Code, der die Such-API aufruft, müssen für |Fess| neu geschrieben werden
- Die Funktionen entsprechen sich nicht eins zu eins. Betreiben Sie |Fess| mit Ihren eigenen Dokumenten und Suchanfragen und vergleichen Sie die Ergebnisse, wie unten beschrieben

Wie die Bestandteile einander entsprechen
=========================================

Die Tabelle führt die Bestandteile auf, die die Seiten der Anbieter nennen, und die |Fess|-Funktion, die Sie jeweils verwenden würden.
Sie ordnet zu, welche Funktion welche Aufgabe übernimmt; sie sagt nichts über Funktionsgleichheit aus.

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - In Elastic Enterprise Search oder Kendra
     - In |Fess|
     - Wo Sie nachlesen
   * - Webcrawler (App Search Web Crawler, Elastic Web Crawler, Open Crawler)
     - Web-Crawl-Konfiguration unter [Crawler] > [Web]: Start-URLs, URL-Muster zum Ein- und Ausschließen und Web-Authentifizierung (BASIC, DIGEST, NTLM und Formular)
     - :doc:`guide-04`
   * - Dateien und freigegebene Ordner; Amazon S3 als Datenquelle
     - Datei-Crawl-Konfiguration unter [Crawler] > [Dateisystem]. Unterstützt werden die Pfade ``file:``, ``smb:``, ``smb1:`` und ``ftp:`` sowie ``s3://`` und ``gcs://`` mit den Plugins ``fess-storage-s3`` und ``fess-storage-gcs``
     - :doc:`file-server-search`
   * - Verwaltete Konnektoren; Kendra-Datenquellen-Konnektoren
     - Datenspeicher-Plugins (``fess-ds-*``). Siehe die Liste im nächsten Abschnitt
     - :doc:`datastore-basics`
   * - Kendra-Index; App-Search-Engines und -Dokumente
     - Der Index, den |Fess| in OpenSearch anlegt und verwaltet; Sie entwerfen also keinen Index pro Engine. Mit Labels können Benutzer die Ergebnisse nach Quelle eingrenzen, mit Rollen steuern Sie, wer was sieht. Wie Sie von einem |Fess| aus getrennte Organisationen bedienen, lesen Sie im Artikel zu virtuellen Hosts
     - :doc:`guide-13`
   * - Über eine API gesendete Dokumente (zum Beispiel Kendra ``BatchPutDocument``)
     - ``PUT /api/admin/documents/bulk`` der Admin API
     - :doc:`guide-11`
   * - Such-API (Kendra Query und Retrieve, App-Search-Suche)
     - ``GET /api/v2/search``, das JSON zurückgibt. Anfrageparameter und Antwortfelder unterscheiden sich, daher muss der Client-Code angepasst werden
     - :doc:`guide-11`
   * - Facetten
     - Die Parameter ``facet.field`` und ``facet.query`` von ``/api/v2/search``
     - `Such-API <https://fess.codelibs.org/de/stable/api/api-search.html>`__
   * - Suchvorschläge
     - ``GET /api/v2/suggest-words``. Die Wörter stammen aus gecrawlten Dokumenten, aus Suchbegriffen und aus Wörtern, die ein Administrator registriert
     - `Vorschlags-API <https://fess.codelibs.org/de/stable/api/api-suggest.html>`__
   * - Synonyme (der Kendra-Thesaurus)
     - Das Synonym-Wörterbuch unter [System] > [Wörterbuch]. Die Daten müssen im Format von |Fess| neu eingegeben werden
     - `Synonym-Wörterbuch <https://fess.codelibs.org/de/stable/admin/synonym-guide.html>`__
   * - Zugriffskontrolle nach Benutzer und Gruppe
     - Rollen, Gruppen und Benutzer in Crawl-Konfigurationen und Dokumenten; LDAP und Single Sign-on
     - :doc:`guide-05`, :doc:`guide-15`
   * - Generierte Antworten auf Grundlage der Suchergebnisse
     - KI-Suchmodus (experimentell, standardmäßig deaktiviert). Siehe „KI-Suchfunktionen“ weiter unten
     - :doc:`guide-19`

Datenquellen, die |Fess| erfassen kann
--------------------------------------

Neben Web- und Datei-Crawls sind für 15.10 die folgenden Datenspeicher-Plugins veröffentlicht.
Wenn eine von Ihnen genutzte Quelle nicht in dieser Liste steht, können Sie ein Datenspeicher-Plugin schreiben (:doc:`guide-17`) oder Dokumente über die Admin API registrieren.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Kategorie
     - Plugin (Ziel)
   * - Cloud-Speicher
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams und mehr)
   * - Zusammenarbeit
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (SharePoint Server vor Ort)
   * - Entwicklungs- und Geschäftssysteme
     - ``fess-ds-git`` (Git-Repositories), ``fess-ds-salesforce`` (Salesforce)
   * - Daten
     - ``fess-ds-db`` (über JDBC erreichbare Datenbanken), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (Wikipedia-Dumps)

Vergleichen Sie diese Liste mit den Konnektoren, die Sie heute nutzen.
Gehen Sie nicht davon aus, dass es für jeden Konnektor, den Sie heute nutzen, hier ein Äquivalent gibt, und lesen Sie die Seite jedes benötigten Plugins, um zu sehen, was es erfasst.

Zugriffskontrolle
=================

|Fess| kann Suchergebnisse nach Rollen filtern.
Dokumente erhalten Berechtigungen wie ``{role}name``, ``{group}name`` oder ``{user}name`` aus dem Feld „Berechtigungen“ einer Crawl-Konfiguration oder aus den Daten, die sie registrieren, und eine Suche liefert nur die Dokumente, deren Berechtigungen zum suchenden Benutzer passen (ein nicht angemeldeter Besucher wird als Gast behandelt).
Rollen, Gruppen und Benutzer können aus |Fess| selbst, aus LDAP (einschließlich Active Directory) oder aus Single Sign-on mit OpenID Connect, SAML, SPNEGO (Kerberos) oder Microsoft Entra ID stammen.
Beim Crawling von SMB- oder lokalen Dateien lassen sich auch Dateiberechtigungen als Rollen übernehmen (siehe :doc:`file-server-search`); was übernommen wird, hängt vom Dateisystem ab.

Wie Berechtigungen aus einer Datenquelle übernommen werden, hängt vom Datenspeicher-Plugin ab, und manche Plugins übernehmen keine.
In der Verwaltungsoberfläche ist das Feld „Berechtigungen“ einer neuen Konfiguration mit ``{role}guest`` vorbelegt, und bei vielen Konnektoren und beim Datei-Crawling werden die übernommenen Berechtigungen dazu hinzugefügt, statt sie zu ersetzen; prüfen Sie dieses Feld daher als Erstes.
Lesen Sie die Dokumentation jedes verwendeten Plugins, und testen Sie, bevor Sie sich darauf verlassen, sowohl als angemeldeter Benutzer, der ein Dokument nicht sehen darf, als auch ohne Anmeldung.

Suchseiten und Clients
======================

|Fess| stellt eine Suchseite bereit, die von einem Theme gerendert wird; Sie können sie unverändert verwenden oder ihr Aussehen anpassen.
Wenn Sie Ihre eigene Anwendung oder Suchseite Ihrer Website beibehalten möchten, rufen Sie von dort ``/api/v2/search`` und die zugehörigen ``/api/v2``-Endpunkte auf.
``/api/v1`` und die älteren JSON-APIs sind nur mit den Plugins ``fess-webapp-v1-api`` und ``fess-webapp-classic-api`` verfügbar.

KI-Suchfunktionen
=================

Der KI-Suchmodus (RAG) und die semantische Suche sind experimentelle Funktionen und standardmäßig deaktiviert.
Sie können in einer zukünftigen Version inkompatibel geändert oder entfernt werden (siehe `Experimentelle Funktionen <https://fess.codelibs.org/de/stable/config/experimental-features.html>`__).
Der KI-Suchmodus benötigt eines der Plugins ``fess-llm-ollama``, ``fess-llm-openai``, ``fess-llm-gemini`` oder ``fess-llm-bedrock``, und die Frage sowie der Inhalt der gefundenen Dokumente werden an das von Ihnen gewählte LLM gesendet.
Zum KI-Suchmodus siehe :doc:`guide-19`, zur semantischen Suche :doc:`guide-18`.

Reihenfolge der Arbeiten
========================

1. **Erfassen Sie, was Sie heute nutzen.** Notieren Sie die Datenquellen, wer welche Dokumente sehen darf, die Seiten und Anwendungen, die die Such-API aufrufen, und die Wörter, die Sie abgestimmt haben (Synonyme, Suchvorschläge)
2. **Starten Sie** |Fess| **und crawlen Sie einen Teil Ihrer Daten.** Folgen Sie :doc:`guide-02`
3. **Bauen Sie die Datenerfassung neu auf.** Legen Sie für jede Quelle Web-, Datei- und Datenspeicher-Konfigurationen an und richten Sie den Zeitplan ein. Registrieren Sie Dokumente aus Ihren eigenen Systemen über die Admin API
4. **Bauen Sie die Berechtigungen neu auf.** Legen Sie Berechtigungen für jede Konfiguration fest und melden Sie sich als Benutzer mit unterschiedlichen Rollen an, um zu prüfen, was sie sehen
5. **Stellen Sie die Clients um.** Ändern Sie die Anwendung oder Seite, die die alte Such-API aufruft, so, dass sie ``/api/v2/search`` aufruft, oder wechseln Sie zur Suchseite von |Fess|
6. **Vergleichen Sie.** Führen Sie die Suchanfragen, die Ihre Benutzer am häufigsten eingeben, auf beiden Systemen aus und prüfen Sie die Ergebnisse. :doc:`guide-08` zeigt, wie Sie Suchen ohne Treffer finden und mit Synonymen und Schlüsselübereinstimmung beheben
7. **Schalten Sie um und nehmen Sie das alte System außer Betrieb.** Stellen Sie den Einstiegspunkt auf |Fess| um, behalten Sie das alte System, bis Sie zufrieden sind, und nehmen Sie es dann außer Betrieb. Planen Sie dies bei Elastic Enterprise Search vor dem oben genannten Ende des Supports

Prüfen Sie Folgendes, bevor Sie sich für den Umstieg entscheiden.

- Ob die von Ihnen genutzten Quellen von den Crawls und Datenspeicher-Plugins von |Fess| abgedeckt werden oder sich durch ein Plugin oder die API abdecken lassen
- Ob Sie |Fess| und OpenSearch selbst betreiben können (:doc:`guide-10` und :doc:`guide-14`)
- Ob sich die Berechtigungen, auf die Sie sich stützen, in |Fess| nachbilden lassen

Wie sich |Fess| im Vergleich zu anderen Arten von Suchlösungen darstellt, lesen Sie unter :doc:`comparison`.

Referenzen
==========

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS-Dokumentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Übersicht der Datenspeicher-Konnektoren <https://fess.codelibs.org/de/stable/config/datastore/ds-overview.html>`__
- `Konfiguration rollenbasierter Suche <https://fess.codelibs.org/de/stable/config/security-role.html>`__
- `API-Übersicht <https://fess.codelibs.org/de/stable/api/api-overview.html>`__
- `Documents API <https://fess.codelibs.org/de/stable/api/admin/api-admin-documents.html>`__
- `Suchmaschinentyp <https://fess.codelibs.org/de/stable/config/search-engine-type.html>`__
