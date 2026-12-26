==========================================
Was |Fess| crawlen kann: Konnektorenliste
==========================================

Einleitung
==========

Diese Seite führt die Quellen auf, die |Fess|, ein Open-Source-Enterprise-Suchserver unter der Apache License 2.0, durchsuchbar machen kann.
Für jede Quelle zeigt sie, was importiert wird und ob die Berechtigungen der Quelle mitkommen.
Die Angaben beziehen sich auf |Fess| 15.10, und die hier aufgeführten Plugins sind als Version 15.10.0 veröffentlicht.

|Fess| sammelt Inhalte auf zwei Arten.

- **Crawlen**: |Fess| folgt Links auf Websites und durchläuft Verzeichnisse auf Dateiservern und in Objektspeichern
- **Datenspeicher-Plugins** (``fess-ds-*``): Ein Plugin liest Datensätze oder Dateien aus einem Dienst über dessen API, aus einer Datenbank oder aus einer Datei

Berechtigungen vor dem Crawlen prüfen
=====================================

Bei einer neuen Crawl-Konfiguration, ob für Web, Dateisystem oder Datenspeicher, steht ``{role}guest`` in **Berechtigungen**.
Nicht angemeldete Benutzer haben diese Rolle. So wie die Konfiguration ist, können sie daher jedes Dokument finden, das sie registriert, **auch Dokumente, die in der Quelle zugriffsbeschränkt sind**.

Um einzuschränken, wer was sieht, tun Sie vor dem ersten Crawlen eines der folgenden Dinge.

- Löschen Sie ``{role}guest`` aus **Berechtigungen** und tragen Sie die Gruppen oder Rollen ein, die die Dokumente sehen sollen, oder lassen Sie diese aus den Berechtigungen der Quelle kommen
- Aktivieren Sie unter **System** → **Allgemein** die Option **Anmeldung erforderlich**, damit niemand ohne Anmeldung suchen kann. Angemeldete Benutzer haben die Rolle ``guest`` nicht, sofern sie ihnen nicht zugewiesen ist. Sie sehen daher nur die Dokumente, deren übrige Rollen sie besitzen. Ein Dokument, dessen einzige Rolle ``guest`` ist, bleibt ihnen dann verborgen

Die Berechtigungen einer Quelle zu importieren, ist nur die halbe Arbeit: Die Benutzer, die suchen, müssen in |Fess| dieselben Benutzer- oder Gruppennamen haben, über LDAP, Active Directory oder Single Sign-On.
Berechtigungen werden beim Crawlen eines Dokuments in den Index geschrieben. Eine Änderung in der Quelle wirkt sich daher erst auf die Suche aus, wenn das Dokument erneut gecrawlt wurde.
Die Rolle ``guest`` erhält auch der mitgelieferte Benutzer ``admin``. Testen Sie deshalb mit anderen Benutzern.

Websites, Dateisysteme und Objektspeicher
=========================================

Diese Quellen werden über **Crawler** → **Web** oder **Crawler** → **Dateisystem** gecrawlt.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Quelle
     - Was importiert wird
     - Berechtigungen der Quelle
   * - `Websites (HTTP, HTTPS) <https://fess.codelibs.org/de/stable/admin/webconfig-guide.html>`__
     - Seiten und Dateien, die durch das Verfolgen von Links erreicht werden
     - Nein. Es gelten nur die **Berechtigungen** der Crawl-Konfiguration
   * - `Windows-Dateifreigaben und NAS (SMB) <https://fess.codelibs.org/de/stable/admin/fileconfig-guide.html>`__
     - Dateien unter ``smb://``- und ``smb1://``-Pfaden
     - Ja, standardmäßig: die Zugriffssteuerungsliste (ACL) jeder Datei. Freigabeberechtigungen werden nicht gelesen
   * - `Lokale und eingehängte Verzeichnisse <https://fess.codelibs.org/de/stable/admin/fileconfig-guide.html>`__
     - Dateien unter ``file:``-Pfaden auf dem |Fess|-Server
     - Ja, standardmäßig: unter Windows die ACL. Unter Linux nur Besitzer und Gruppe der Datei, auch wenn die Gruppe keine Leseberechtigung hat; POSIX-ACLs, auch die eines eingehängten NAS, werden nicht gelesen
   * - `FTP-Server <https://fess.codelibs.org/de/stable/admin/fileconfig-guide.html>`__
     - Dateien unter ``ftp://``-Pfaden
     - Ja, standardmäßig: Besitzer und Gruppe, die der Server zurückgibt, auch wenn die Gruppe keine Leseberechtigung hat
   * - `Amazon S3 und S3-kompatible Speicher <https://fess.codelibs.org/de/stable/admin/fileconfig-guide.html>`__
     - Objekte unter ``s3://``-Pfaden, mit dem Plugin ``fess-storage-s3``
     - Nein
   * - `Google Cloud Storage <https://fess.codelibs.org/de/stable/admin/fileconfig-guide.html>`__
     - Objekte unter ``gcs://``-Pfaden, mit dem Plugin ``fess-storage-gcs``
     - Nein

Die beiden Speicher-Plugins sind im Docker-Image enthalten. Bei den ZIP-, RPM- oder DEB-Paketen installieren Sie sie zuerst.
Näheres zu Dateiservern finden Sie unter :doc:`file-server-search`.
Für Seiten, die ihren Inhalt mit JavaScript aufbauen, wird das `Playwright-Crawler-Plugin <https://fess.codelibs.org/de/stable/config/crawler-advanced.html>`__ benötigt.

Datenspeicher-Plugins
=====================

Bei den ZIP-, RPM- oder DEB-Paketen werden Datenspeicher-Plugins über **System** → **Plugin** hinzugefügt (starten Sie |Fess| danach neu).
Bei Docker führen Sie sie in ``FESS_PLUGINS`` auf, zum Beispiel ``fess-ds-slack:15.10.0``, denn Plugins, die über die Administrationsoberfläche installiert wurden, gehen beim Neuerstellen des Containers verloren.
Legen Sie anschließend unter **Crawler** → **Datenspeicher** eine Konfiguration an.

In der letzten Spalte bedeutet **Ja**, dass das Plugin Berechtigungen aus der Quelle liest.
Sofern nicht anders angegeben, gelangen sie nur dann in die Dokumente, wenn das Skript der Datenspeicher-Konfiguration sie ``role`` zuordnet, wie in dieser Spalte gezeigt.

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - Quelle und Plugin
     - Was importiert wird
     - Berechtigungen der Quelle
   * - `Box <https://fess.codelibs.org/de/stable/config/datastore/ds-box.html>`__ (``fess-ds-box``)
     - Dateien der Benutzer in Ihrem Unternehmen
     - Ja: Kollaborationen an Dateien und Ordnern. Zuordnung: ``role=file.roles``
   * - `Dropbox <https://fess.codelibs.org/de/stable/config/datastore/ds-dropbox.html>`__ (``fess-ds-dropbox``)
     - Dateien und Dropbox-Paper-Dokumente
     - Teilweise, bei Team-Konten: Die Dateien eines Mitglieds erhalten dieses Mitglied. Dateien in Teamordnern erhalten **jedes Mitglied des Teams**, weil die Mitgliedschaft des Ordners nicht gelesen wird. Die Freigabe einzelner Dateien wird nicht gelesen. Zuordnung: ``role=file.roles`` oder ``role=paper.roles``
   * - `Google Drive <https://fess.codelibs.org/de/stable/config/datastore/ds-gsuite.html>`__ (``fess-ds-gsuite``)
     - Dateien in Google Drive
     - Ja: Drive-Freigaben. Eine reine Freigabe per Link gewährt keinen Zugriff. In geteilten Ablagen werden Ordnerberechtigungen nicht gelesen, sodass eine Datei in einem Ordner mit eingeschränktem Zugriff als für jedes Mitglied der geteilten Ablage sichtbar behandelt wird. Zuordnung: ``role=file.roles``
   * - `OneDrive <https://fess.codelibs.org/de/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Dateien in OneDrive und anderen Microsoft-365-Laufwerken
     - Ja: die Benutzer und Gruppen mit Zugriff auf die jeweilige Datei, zusätzlich der Besitzer des OneDrive eines Benutzers. Jede Datei im Laufwerk einer Microsoft-365-Gruppe erhält außerdem die gesamte Gruppe, auch wenn die Datei auf weniger Personen beschränkt ist. Zuordnung: ``role=file.roles``
   * - `Microsoft Teams <https://fess.codelibs.org/de/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Kanalnachrichten und die Nachrichten eines über ``chat_id`` angegebenen Chats
     - Ja: die Mitglieder des Kanals oder Chats. Zuordnung: ``role=message.roles``
   * - `OneNote <https://fess.codelibs.org/de/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Notizbücher von Benutzern, Gruppen und Websites
     - Teilweise: der Besitzer eines Benutzer- oder Gruppennotizbuchs. Website-Notizbücher: nein. Zuordnung: ``role=notebook.roles``
   * - `SharePoint Online <https://fess.codelibs.org/de/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Listenelemente und Seiten. Dokumentbibliotheken als je ein Eintrag (ihre Dateien werden vom OneDrive-Datenspeicher importiert)
     - Listen und Seiten: nein. Einträge für Dokumentbibliotheken: die Berechtigungen auf der obersten Ebene der Bibliothek, mit ``role=doclib.roles``
   * - `SharePoint Server <https://fess.codelibs.org/de/stable/config/datastore/ds-sharepoint.html>`__ (``fess-ds-sharepoint``)
     - Dateien aus Dokumentbibliotheken, Listenelemente und Anlagen eines lokal betriebenen Servers
     - Ja, wird ohne Skripteintrag angewendet: SharePoint-Benutzer und -Gruppen
   * - `Confluence und Jira <https://fess.codelibs.org/de/stable/config/datastore/ds-atlassian.html>`__ (``fess-ds-atlassian``)
     - Confluence-Inhalte und Jira-Vorgänge (Cloud, Server, Data Center)
     - Nein
   * - `Slack <https://fess.codelibs.org/de/stable/config/datastore/ds-slack.html>`__ (``fess-ds-slack``)
     - Kanalnachrichten und optional Dateien. Keine Direktnachrichten
     - Ja, wenn aktiviert: die Mitglieder privater Kanäle. Setzen Sie ``include_private=true`` und ``permission_sync=true`` und ordnen Sie ``role=message.roles`` zu. Ohne ``permission_sync`` erhalten Nachrichten aus privaten Kanälen nur die **Berechtigungen** der Konfiguration
   * - `Notion <https://fess.codelibs.org/de/stable/config/datastore/ds-notion.html>`__ (``fess-ds-notion``)
     - Seiten und Datenbankzeilen, die mit der Integration geteilt wurden
     - Nein: Die Notion-API stellt sie nicht bereit
   * - `Backlog <https://fess.codelibs.org/de/stable/config/datastore/ds-backlog.html>`__ (``fess-ds-backlog``)
     - Vorgänge, Wiki-Seiten, Dokumente und Dateien
     - Ja: die Projektmitglieder. Zuordnung: ``role=backlog.roles``
   * - `Git-Repositorys <https://fess.codelibs.org/de/stable/config/datastore/ds-git.html>`__ (``fess-ds-git``)
     - Dateien in einem Repository
     - Nein
   * - `Salesforce <https://fess.codelibs.org/de/stable/config/datastore/ds-salesforce.html>`__ (``fess-ds-salesforce``)
     - Standard- und benutzerdefinierte Objekte
     - Nein
   * - `Datenbanken <https://fess.codelibs.org/de/stable/config/datastore/ds-database.html>`__ (``fess-ds-db``)
     - Die von Ihrer SQL-Abfrage zurückgegebenen Zeilen, über JDBC
     - Nicht automatisch: Ihr Skript kann ``role`` aus einer Spalte setzen
   * - `CSV-Dateien <https://fess.codelibs.org/de/stable/config/datastore/ds-csv.html>`__ (``fess-ds-csv``)
     - Zeilen von CSV-Dateien
     - Nicht automatisch: Ihr Skript kann ``role`` aus einer Spalte setzen
   * - `JSON-Dateien <https://fess.codelibs.org/de/stable/config/datastore/ds-json.html>`__ (``fess-ds-json``)
     - Datensätze aus JSON- und JSON-Lines-Dateien auf dem Server
     - Nicht automatisch: Ihr Skript kann ``role`` aus einem Feld setzen
   * - `Wikipedia <https://fess.codelibs.org/de/stable/config/datastore/ds-wikipedia.html>`__ (``fess-ds-wikipedia``)
     - Seiten aus Dumps von Wikipedia und anderen MediaWiki-Sites
     - Nein

Denken Sie daran, dass die **Berechtigungen** der Konfiguration in der Regel zu den aus der Quelle übernommenen Rollen hinzugefügt werden. Ein dort belassenes ``{role}guest`` macht diese Dokumente also für nicht angemeldete Benutzer sichtbar.
Bei Google Drive, Dropbox, Datenbanken, CSV-Dateien und JSON-Dateien ist das anders, wenn ``role`` zugeordnet ist: Der Wert aus dem Skript ersetzt das Feld **Berechtigungen**.
Bei Datenbanken, CSV-Dateien und JSON-Dateien muss der Wert eine Rollenzeichenfolge wie ``1alice`` (Benutzer), ``2sales`` (Gruppe) oder ``Rguest`` sein, kein einfacher Name.
Jedes Plugin hat eigene Bedingungen, etwa die Form der Benutzernamen und den Umgang mit geteilten Links. Lesen Sie seine Konfigurationsseite und testen Sie mit einem Benutzer, der ein Dokument nicht sehen darf.

Wenn Ihre Quelle nicht aufgeführt ist
=====================================

Sie können ein Datenspeicher-Plugin schreiben (:doc:`guide-17`) oder Dokumente über die API registrieren (:doc:`guide-11`).

Nächste Schritte
================

- Wie Datenspeicher-Einstellungen, Skripte, Labels und Zeitpläne funktionieren: :doc:`datastore-basics`
- Ergebnisse nach Benutzer und Gruppe einschränken: :doc:`guide-05`
- |Fess| dort betreiben, wo es keinen Internetzugang gibt: :doc:`self-hosted-offline-search`
