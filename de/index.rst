=====================================
Open Source Volltextsuchserver |Fess|
=====================================

Überblick
=========

|Fess| ist ein **"in 5 Minuten einfach zu erstellender Volltextsuchserver"**.

Es handelt sich um eine Open-Source-Software für Enterprise Search (unternehmensinterne Suche), mit der sich im Unternehmen verstreute Dokumente – etwa auf Websites, Dateiservern oder in Datenbanken – seitenübergreifend per Volltextsuche durchsuchen lassen. |Fess| basiert auf OpenSearch und bietet von Haus aus Schlüsselwort-, Facetten- und rollenbasierte Suche. Optionale Plugins ergänzen **semantische (Vektor-)Suche**, **Hybridsuche** und einen **AI-Suchmodus (RAG)**, der von LLMs wie Ollama, OpenAI und Google Gemini angetrieben wird.

.. figure:: ../resources/images/en/demo-1.png
   :scale: 100%
   :alt: Standard-Demo
   :figclass: side-by-side
   :target: https://search.n2sm.co.jp/

   Standard-Demo

.. figure:: ../resources/images/en/demo-5.png
   :scale: 100%
   :alt: KI-Site-Suche Demo
   :figclass: side-by-side
   :target: https://faqsearch.codelibs.org/

   KI-Site-Suche Demo (fiktive Stadt, meist Japanisch)

.. figure:: ../resources/images/en/demo-3.png
   :scale: 100%
   :alt: Site-Suche Demo
   :figclass: side-by-side
   :target: https://www.n2sm.net/search.html?q=Fess

   Site-Suche Demo

.. figure:: ../resources/images/en/demo-2.png
   :scale: 100%
   :alt: Code Search
   :figclass: side-by-side
   :target: https://codesearch.codelibs.org/

   Quellcode-Suche

.. figure:: ../resources/images/en/demo-4.png
   :scale: 100%
   :alt: Document Search
   :figclass: side-by-side
   :target: https://docsearch.codelibs.org/

   Dokumentensuche

|Fess| kann auf jedem Betriebssystem ausgeführt werden, auf dem Java oder Docker verfügbar ist.
|Fess| wird unter der Apache-Lizenz bereitgestellt und ist kostenlos (Freeware) nutzbar.


Download
========

- :doc:`Fess 15.10.0 <downloads>` (zip/rpm/deb-Pakete)

.. tip::

   **Schnellster Einstieg mit Docker:**

   .. code-block:: bash

       mkdir fess && cd fess
       curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
       curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml
       docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

   Nach wenigen Minuten: http://localhost:8080/ (Admin: admin/admin)

Funktionen
==========

-  Bereitstellung unter Apache-Lizenz (kostenlose Nutzung als Freeware)

-  Crawling von Web, Dateisystemen, Windows-Freigabeordnern und Datenbanken (Web-, Dateiserver- und Datenbank-Crawling)

-  Unterstützung vieler Dateiformate wie MS Office (Word/Excel/PowerPoint) und PDF

-  Betriebssystemunabhängig (Java-basiert)

-  Bereitstellung von JavaScript zur Integration in bestehende Websites

-  Verwendung von OpenSearch als Suchmaschine

-  Durchsuchbar auch für Sites mit BASIC/DIGEST/NTLM/FORM-Authentifizierung

-  Unterschiedliche Suchergebnisse je nach Anmeldestatus möglich

-  Single Sign-On (SSO) mit Active Directory, SAML usw.

-  Standortbasierte Suche in Verbindung mit Karteninformationen

-  Konfiguration von Crawl-Zielen und Bearbeitung der Suchoberfläche im Browser möglich

-  Klassifizierung von Suchergebnissen durch Labeling

-  Hinzufügen von Informationen zu Anfrage-Headern, Konfiguration doppelter Domains, Pfadkonvertierung von Suchergebnissen

-  Integration mit externen Systemen durch Ausgabe von Suchergebnissen im JSON-Format

-  Aggregation von Suchprotokollen und Klickprotokollen

-  Unterstützung von Facetten und Drill-Down

-  Autovervollständigungs- und Vorschlagsfunktionen

-  Bearbeitungsfunktion für Benutzerwörterbücher und Synonymwörterbücher

-  Cache-Anzeigefunktion und Miniaturbildanzeigefunktion für Suchergebnisse

-  Proxy-Funktion für Suchergebnisse

-  Unterstützung für Smartphones (Responsive Web Design)

-  Integration externer Systeme durch Zugangstoken

-  Unterstützung für externe Textextraktion wie OCR

-  Flexibles Design je nach Verwendungszweck

-  AI-Suchmodus (RAG: Retrieval-Augmented Generation) mit LLM-Integration – Ollama, OpenAI und Google Gemini (über ``fess-llm-*``-Plugins)

-  Hybride Suche, die Schlüsselwortsuche (BM25) und semantische (Vektor-)Suche über das Semantic Search-Plugin kombiniert

Nachrichten
===========

2026-12-06
    `Fess 15.10.0 Release <https://github.com/codelibs/fess/releases/tag/fess-15.10.0>`__

2026-10-15
    `Fess 15.9.0 Release <https://github.com/codelibs/fess/releases/tag/fess-15.9.0>`__

2026-08-20
    `Fess 15.8.0 Release <https://github.com/codelibs/fess/releases/tag/fess-15.8.0>`__

2026-06-25
    `Fess 15.7.0 Release <https://github.com/codelibs/fess/releases/tag/fess-15.7.0>`__

2026-04-18
    `Fess 15.6.0 Release <https://github.com/codelibs/fess/releases/tag/fess-15.6.0>`__

Für ältere Nachrichten siehe :doc:`hier <news>`.

Forum
=====

Wenn Sie Fragen haben, nutzen Sie bitte das `Forum <https://discuss.codelibs.org/c/FessJA/>`__.

Kommerzieller Support
=====================

|Fess| ist ein Open-Source-Produkt unter der Apache-Lizenz und kann sowohl privat als auch kommerziell kostenlos genutzt werden.

Wenn Sie Unterstützungsdienste für die Anpassung, Einführung oder den Aufbau von |Fess| benötigen, siehe `kommerzieller Support (kostenpflichtig) <https://www.n2sm.net/en/support/fess_support.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=de-index-support>`__.
Darüber hinaus werden auch Performance-Tuning-Maßnahmen wie die Verbesserung der Suchqualität und Crawl-Geschwindigkeit im kommerziellen Support angeboten.

- `N2 Search <https://www.n2sm.net/en/products/n2search.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=de-index-n2search>`__ (optimiertes kommerzielles Fess-Paket)

- `N2 Search ASP <https://www.n2sm.net/en/service/fess_asp.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=de-index-asp>`__ (gehosteter Site-Search-Dienst)

- :doc:`Verschiedene Support-Services <support-services>`


Fess Site Search
================

Das CodeLibs-Projekt bietet `Fess Site Search (FSS) <https://fss-generator.codelibs.org/ja/>`__ an.
Durch einfaches Platzieren von JavaScript auf bestehenden Websites können Sie die |Fess|-Suchseite integrieren.
Mit FSS ist auch die Migration von Google Site Search oder Yahoo! Custom Search einfach möglich.
Wenn Sie einen kostengünstigen Fess-Server benötigen, siehe `N2 Search ASP <https://www.n2sm.net/en/service/fess_asp.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=de-index-fss>`__.

Data Store Plugins
==================

- `Confluence/Jira <https://github.com/codelibs/fess-ds-atlassian>`__
- `Box <https://github.com/codelibs/fess-ds-box>`__
- `CSV <https://github.com/codelibs/fess-ds-csv>`__
- `Database <https://github.com/codelibs/fess-ds-db>`__
- `Dropbox <https://github.com/codelibs/fess-ds-dropbox>`__
- `Elasticsearch <https://github.com/codelibs/fess-ds-elasticsearch>`__
- `Git <https://github.com/codelibs/fess-ds-git>`__
- `Gitbucket <https://github.com/codelibs/fess-ds-gitbucket>`__
- `G Suite <https://github.com/codelibs/fess-ds-gsuite>`__
- `JSON <https://github.com/codelibs/fess-ds-json>`__
- `Office 365 <https://github.com/codelibs/fess-ds-office365>`__
- `S3 <https://github.com/codelibs/fess-ds-s3>`__
- `Salesforce <https://github.com/codelibs/fess-ds-salesforce>`__
- `SharePoint <https://github.com/codelibs/fess-ds-sharepoint>`__
- `Slack <https://github.com/codelibs/fess-ds-slack>`__

Theme Plugins
=============

- `Simple <https://github.com/codelibs/fess-theme-simple>`__
- `Classic <https://github.com/codelibs/fess-theme-classic>`__

Ingester Plugins
================

- `Logger <https://github.com/codelibs/fess-ingest-logger>`__
- `NDJSON <https://github.com/codelibs/fess-ingest-ndjson>`__

Script Plugins
==============

- `Groovy <https://github.com/codelibs/fess-script-groovy>`__
- `OGNL <https://github.com/codelibs/fess-script-ognl>`__

Verwandte Projekte
==================

- `Code Search <https://github.com/codelibs/docker-codesearch>`__
- `Document Search <https://github.com/codelibs/docker-docsearch>`__
- `Fione <https://github.com/codelibs/docker-fione>`__
- `Form Assist <https://github.com/codelibs/docker-formassist>`__


.. |image0| image:: ../resources/images/en/demo-1.png
.. |image1| image:: ../resources/images/en/demo-2.png
.. |image2| image:: ../resources/images/en/demo-3.png
.. |image3| image:: ../resources/images/en/n2search_225x50.png
   :target: https://www.n2sm.net/en/products/n2search.html?utm_source=fess-docs&utm_medium=referral&utm_campaign=commercial-support&utm_content=de-index-banner
.. |image4| image:: ../resources/images/en/n2search_b.png


.. toctree::
   :hidden:

   overview
   basic
   documentation
   guide
   development
   support
   others
   archives


