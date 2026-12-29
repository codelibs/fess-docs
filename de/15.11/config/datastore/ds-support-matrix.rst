==================================================================================
Unterstützung der Konnektoren: Berechtigungen, inkrementelles Crawling und Löschen
==================================================================================

Diese Seite zeigt, wie die Datenspeicher-Konnektoren von |Fess| 15.11 Berechtigungen der Datenquelle, inkrementelles Crawling und Löschungen behandeln.
Parameter und genaue Bedingungen finden Sie auf der jeweiligen Seite, die über den Konnektornamen in den Tabellen verlinkt ist.

Das Feld "Berechtigungen" und role=
===================================

- Die Berechtigungen im Feld "Berechtigungen" der Datenspeicher-Einstellung werden zu den Berechtigungen der Dokumente, die diese Einstellung indiziert.
  Eine neue Einstellung ist mit ``{role}guest`` vorausgefüllt. Damit erscheinen die Dokumente in Suchen nicht angemeldeter Benutzer.
- Um Berechtigungen der Datenquelle zu übernehmen, fügen Sie dem Skript eine Zeile ``role=`` hinzu (z. B. ``role=file.roles``).
  Mit ``role=`` erhält ein Dokument den Wert dieser Zeile anstelle des Werts im Feld "Berechtigungen".
- Steht unten in der Spalte "Feld Berechtigungen" der Eintrag "Ergänzt", fügt der Konnektor den Wert des Feldes "Berechtigungen" den Berechtigungen der Datenquelle hinzu.
  Soll nur die Datenquelle den Zugriff bestimmen, löschen Sie ``{role}guest``. Bleibt der Eintrag stehen, erscheinen auch in der Datenquelle private Dokumente in Suchen nicht angemeldeter Benutzer.
- Bei "Ersetzt" wird das Feld "Berechtigungen" nicht verwendet, sobald ``role=`` gesetzt ist.
- Ohne Zeile ``role=`` gilt nur das Feld "Berechtigungen" (außer bei Konnektoren mit der Variable "Automatisch").
- Benutzer- und Gruppennamen müssen mit den Namen und Gruppen der Benutzer übereinstimmen, die sich bei |Fess| anmelden.

Berechtigungen der Datenquelle
==============================

Diese Konnektoren können Berechtigungen der Datenquelle auf die Dokumente übertragen.

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - Konnektor
     - Variable
     - Übernommen
     - Nicht übernommen
     - Feld Berechtigungen
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - Besitzer sowie Mitwirkende der Datei und ihrer übergeordneten Ordner (angenommen, außer Uploader). Mit ``company_shared_link_role`` auch unternehmensweite Freigabelinks
     - Auflösung von Gruppenmitgliedern, Gruppennamen (Gruppen werden über ID und Login angegeben), andere als unternehmensweite Freigabelinks
     - Ergänzt
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - Dateien eines Mitglieds: dieses Mitglied. Teamordner: standardmäßig die Ordnermitglieder (Gruppen aufgelöst), mit ``use_team_folder_members=false`` alle Teammitglieder. ``basic_plan``: nur ``default_permissions``
     - Freigabelinks und Freigabeeinstellungen, Einschränkungen von Unterordnern in Teamordnern, Benutzer außerhalb des Teams
     - Ersetzt
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - Besitzer, Benutzer, Gruppen (E-Mail-Adresse), Domänen und per Suche auffindbare öffentliche Freigaben (Gast). Eine Datei ohne Berechtigungen erhält ``default_permissions`` oder wird nicht indiziert, wenn dieser Parameter fehlt. Eine Datei in „Meine Ablage“, die kein gecrawlter Benutzer freigeben kann, erhält nur ihre Besitzer und die gecrawlten Benutzer, die sie aufgelistet haben
     - Auflösung von Gruppenmitgliedern, Freigaben, die nur mit dem Link geöffnet werden können
     - Ersetzt
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - Benutzer und Gruppen jeder Datei, Besitzer des Laufwerks (bei einem Gruppenlaufwerk erhält die Gruppe jede Datei), organisationsweite Links (Gruppe ``EVERYONE_IN_TENANT``)
     - SharePoint-Websitegruppen, anonyme Links, Zugriffsrechte für Anwendungen
     - Ergänzt
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - Benutzer oder Gruppe, denen das Notizbuch gehört. Website-Notizbücher: nur ``default_permissions``
     - Freigabeeinstellungen von Notizbüchern und Abschnitten
     - Ergänzt
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - Kanalmitglieder (bei einem freigegebenen Kanal einschließlich der Mitglieder der Teams, mit denen er geteilt ist). Bei ``chat_id`` die Chatmitglieder, die den gesamten indizierten Verlauf sehen können
     - Eigene Berechtigungen angehängter Dateien (es gelten die der Nachricht)
     - Ergänzt
   * - :doc:`SharePoint-Dokumentbibliotheken <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - Benutzer und Gruppen des Stammverzeichnisses der Bibliothek (indiziert werden die Angaben zur Bibliothek)
     - SharePoint-Websitegruppen
     - Ergänzt
   * - :doc:`SharePoint-Listen und -Seiten <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - Nur die Angaben in ``default_permissions``
     - Berechtigungen von Websites, Listen, Elementen und Seiten
     - Ergänzt
   * - :doc:`Outlook-E-Mail <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - Besitzer des Postfachs
     - Stellvertretungen und Ordnerfreigaben. Ist eine Gastberechtigung angegeben, wird der Crawl abgebrochen
     - Ergänzt
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - Automatisch (kein ``role=`` nötig)
     - Benutzer und Gruppen jedes Listenelements und jeder Datei (SharePoint-Gruppen werden aufgelöst). Auch benutzerdefinierte Berechtigungsstufen mit „Elemente anzeigen“
     - Zuweisungen, deren Berechtigungsstufe das Lesen von Elementen nicht erlaubt (etwa nur beschränkter Zugriff), andere Claims als Windows und ``membership``
     - Ergänzt
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       Erfordert ``permission_sync=true``
     - Mitglieder privater Kanäle (E-Mail-Adresse). Private Kanäle werden mit ``include_private=true`` gecrawlt
     - Mitglieder öffentlicher Kanäle (dort gelten nur das Feld "Berechtigungen" und ``default_permissions``), Benutzergruppen, Mitglieder ohne E-Mail-Adresse
     - Ergänzt
   * - :doc:`Confluence und Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental; Confluence nur in der Cloud
     - Jira: die Berechtigung zum Durchsuchen des Projekts (in der Cloud auch Sicherheitsstufen). Confluence Cloud: Ansichtsberechtigung des Bereichs und Ansichtseinschränkungen
     - Alle Berechtigungen, wenn weder ``issue.roles`` noch ``content.roles`` verwendet wird; Berechtigungen von Confluence Data Center; Bereichsrollen und anonymer Zugriff; in Jira Zuweisungen an benutzerdefinierte Felder und Portalkunden. Vorgänge mit Sicherheitsstufe unter Data Center und Vorgänge teamverwalteter Projekte werden nicht indiziert
     - Ergänzt
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - Projektmitglieder (E-Mail-Adresse und Benutzer-ID)
     - Einschränkungen einzelner Vorgänge oder Wiki-Seiten, Berechtigungen je Funktion, Administratoren, die keine Mitglieder sind
     - Ergänzt
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - App-Berechtigungen und Mitglieder privater Bereiche (Gruppen und Organisationen in Benutzer aufgelöst)
     - Datensatzberechtigungen (eine App mit solchen wird nicht indiziert), Feldberechtigungen (diese Felder werden nicht indiziert), Einschränkungen von App-Gruppen
     - Ergänzt
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - Benutzerkriterien von Wissensdatenbanken und Artikeln (Benutzer, Gruppen, Rollen)
     - Kriterien mit Skripten, Unternehmen, Standort oder Abteilung, das Feld ``roles`` eines Artikels, Wissensblöcke (solche Artikel werden nicht indiziert), ACLs und Geschäftsregeln
     - Ergänzt
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - Mitwirkende, die das Repository lesen können (als Benutzer)
     - Team- und Organisationsnamen als Rollen (Zugriff über Teams und Organisationen wird in Benutzer aufgelöst übernommen), SSO- und IP-Adress-Einschränkungen
     - Ergänzt
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - Projektmitglieder (als Benutzer). Vertrauliche Issues und interne Notizen werden nicht indiziert
     - Gruppennamen als Rollen (Mitglieder über Gruppen werden in Benutzer aufgelöst übernommen), Einschränkungen, die GitLab bei jedem Zugriff prüft, etwa IP-Adress-Einschränkungen
     - Ergänzt
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - Projektmitglieder (Gruppen aufgelöst), Sichtbarkeit und private Tickets. Private Notizen werden nicht indiziert
     - Tracker-Einschränkungen von Rollen (eine eingeschränkte Rolle gilt als berechtigt für alle Tracker), Rollen für Nichtmitglieder und anonyme Benutzer
     - Ergänzt
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - Benutzer- und Gruppennamen im Datensatz, angegeben mit ``role.user_pointer`` und ``role.group_pointer`` (``role=json.roles`` ergänzen, die Vorlage enthält es nicht)
     - Verweigerungseinträge, Auflösung von Gruppenmitgliedern
     - Ergänzt
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Beliebige Spalte (``role=<Spalte>``)
     - Der Spaltenwert unverändert, in der Form ``1<Benutzer>``, ``2<Gruppe>`` oder ``R<Rolle>`` (mehrere Werte im Skript in ein Array aufteilen)
     - Keine Umwandlung der Werte (ein Dokument mit leerem Wert erscheint nicht in Suchen)
     - Ersetzt
   * - :doc:`Datenbank <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - Beliebige Spalte (``role=<Spalte>``)
     - Der Spaltenwert unverändert, in der Form ``1<Benutzer>``, ``2<Gruppe>`` oder ``R<Rolle>`` (mehrere Werte im Skript in ein Array aufteilen)
     - Keine Umwandlung der Werte (ein Dokument mit leerem Wert erscheint nicht in Suchen)
     - Ersetzt
   * - :doc:`CSV-Liste <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Automatisch (kein ``role=`` nötig)
     - ACL der gecrawlten Datei (Datei, SMB, FTP)
     - Berechtigungen von HTTP- und S3-URLs (nur Feld "Berechtigungen"), ``role=`` im Skript
     - Ergänzt

Die folgenden Konnektoren übernehmen keine Berechtigungen der Datenquelle; die Dokumente erhalten den Wert des Feldes "Berechtigungen". Legen Sie dort fest, wer sie sehen darf.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Konnektor
     - Nicht übernommen
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - Freigabeeinstellungen von Seiten
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - Zugriffsrechte des Repositorys
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - Freigaberegeln, Objekt- und Feldberechtigungen
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - Keine (Dump-Dateien enthalten keine Berechtigungsangaben)

Inkrementelles Crawling und Löschen
===================================

"Ablaufdatum" und "Bei erfolgreichem Crawl" in der Tabelle bedeuten Folgendes.

- **Ablaufdatum**: Jedes Dokument hat ein Ablaufdatum ("Alte Dokumente löschen" in den allgemeinen Einstellungen, standardmäßig 3 Tage), das jeder erneute Crawl verlängert.
  Ein in der Datenquelle gelöschtes oder nicht mehr lesbares Dokument wird nicht verlängert und daher nach Ablauf entfernt.
- **Bei erfolgreichem Crawl**: Der Konnektor setzt ``keep_expires_docs=false``, und ein erfolgreicher Crawl entfernt die nicht gelesenen Dokumente.

In 15.11 entfernt ein fehlgeschlagener oder abgebrochener Crawl keine nicht gelesenen Dokumente. Geänderte Berechtigungen gelten, sobald das Dokument erneut gecrawlt wird.

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - Konnektor
     - Inkrementelles Crawling
     - Wirkung von Löschung und Rechteentzug
     - Experimental
   * - :doc:`Confluence und Jira <ds-atlassian>`
     - Nein (liest alles)
     - Bei erfolgreichem Crawl, wenn irgendein Skriptwert ``issue.roles`` oder ``content.roles`` verwendet, sonst Ablaufdatum
     - —
   * - :doc:`Box <ds-box>`, :doc:`Dropbox <ds-dropbox>`, :doc:`Microsoft 365 (außer Outlook) <ds-microsoft365>`, :doc:`SharePoint Server <ds-sharepoint>`, :doc:`Slack <ds-slack>`, :doc:`Salesforce <ds-salesforce>`, :doc:`Datenbank <ds-database>`, :doc:`CSV <ds-csv>`, :doc:`Wikipedia <ds-wikipedia>`
     - Nein (liest alles)
     - Ablaufdatum
     - —
   * - :doc:`Notion <ds-notion>`, :doc:`Backlog <ds-backlog>`
     - Nein (liest alles)
     - Ablaufdatum
     - Experimental
   * - :doc:`Outlook-E-Mail <ds-microsoft365>`
     - Nein (liest alles)
     - Bei erfolgreichem Crawl
     - Experimental
   * - :doc:`kintone <ds-kintone>`, :doc:`ServiceNow <ds-servicenow>`, :doc:`GitHub <ds-github>`, :doc:`GitLab <ds-gitlab>`, :doc:`Redmine <ds-redmine>`
     - Nein (liest alles)
     - Bei erfolgreichem Crawl, wenn ``role=`` im Skript die Berechtigungsvariable des Konnektors verwendet, sonst Ablaufdatum
     - Experimental
   * - :doc:`JSON <ds-json>`
     - Nein (liest alles)
     - Bei erfolgreichem Crawl, wenn ``urls`` die einzige Quelle ist und ``role=json.roles`` verwendet wird, sonst Ablaufdatum
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - Ja, mit ``incremental=true``
     - Beim inkrementellen Crawling wirken Löschen und Verschieben in den Papierkorb beim nächsten Crawl, und die Dokumente laufen nicht ab. Geänderte Berechtigungen übergeordneter Ordner usw. gelten ab dem regelmäßigen vollständigen Durchlauf (``full_walk_interval_hours``, standardmäßig 23 Stunden). Eine Datei, für die sich keine Berechtigungen ergeben oder deren eigene Berechtigungen Drive nicht auflisten lässt, wird beim Crawlen aus dem Index entfernt, auch bei einem vollständigen Crawl. Dokumente bleiben im Index, wenn eine geteilte Ablage entfernt wird; ein einmaliger Lauf mit ``incremental=false`` entfernt sie. Sie bleiben auch dann, wenn dem crawlenden Konto die Berechtigungen einer geteilten Ablage verweigert werden und ``default_permissions`` nicht gesetzt ist. Ohne inkrementelles Crawling: Ablaufdatum
     - —
   * - :doc:`Git <ds-git>`
     - Ja (Unterschied zum vorherigen Commit)
     - Gelöschte und umbenannte Dateien werden beim nächsten Crawl entfernt (``base_url`` erforderlich). Die Dokumente laufen nicht ab
     - —
   * - :doc:`CSV-Liste <ds-csv>`
     - Verarbeitet die URLs aus CSV-Zeilen (``create``, ``modify``, ``delete``)
     - Entfernt durch eine ``delete``-Zeile. Mit ``delete_processed_file=true`` (Standard) haben die Dokumente kein Ablaufdatum und bleiben erhalten, bis eine ``delete``-Zeile sie entfernt, sofern weder ``time_to_live`` gesetzt ist noch das Skript ``expires`` setzt. Mit ``delete_processed_file=false``: Ablaufdatum
     - —

Auch ein Konnektor mit "Ablaufdatum" entfernt Dokumente bei erfolgreichem Crawl, wenn Sie den Parameter ``keep_expires_docs=false`` angeben.
Ist der Crawl eines Konnektors jedoch erfolgreich, obwohl einige Elemente nicht gelesen werden konnten, werden auch deren Dokumente entfernt.
Crawlen Sie in kürzeren Abständen als die Ablauffrist.

Funktionswünsche
================

Wenn Sie etwas benötigen, das nicht als unterstützt aufgeführt ist, etwa eine nicht übernommene Berechtigung oder inkrementelles Crawling, erstellen Sie über den Link "Issues" in den Tabellen einen Funktionswunsch im jeweiligen Repository.
