================================
Datei-Crawl (Dateiserver-Suche)
================================

Übersicht
=========

Datei-Crawl ist eine Funktion, mit der Dokumente von internen Dateiservern, freigegebenen Windows-Ordnern oder Cloud-Speichern in den Index von |Fess| aufgenommen werden, sodass sie per Volltextsuche (Dateiserver-Suche) auffindbar sind. Zahlreiche Dateiformate wie Word, Excel, PowerPoint und PDF werden unterstützt.

Auf der Datei-Crawl-Konfigurationsseite können Sie Konfigurationen zum Crawling von Dateien im Dateisystem oder in freigegebenen Netzwerkordnern verwalten. Welche Pfade gecrawlt werden, richtet sich nach dem unter „Pfade“ angegebenen Protokoll:

- ``file:/`` … lokales oder eingehängtes Dateisystem
- ``smb://`` … Windows-Dateiserver/freigegebene Ordner (SMB/CIFS)
- ``smb1://`` … Windows-Dateiserver/freigegebene Ordner über das ältere SMB1-Protokoll
- ``ftp://`` … FTP-Server
- ``s3://`` … Amazon-S3-Bucket (erfordert das Plugin ``fess-storage-s3``)
- ``gcs://`` … Google-Cloud-Storage-Bucket (erfordert das Plugin ``fess-storage-gcs``)

Verwaltung
==========

Anzeige
-------

Um die Übersichtsseite für die Datei-Crawl-Konfiguration zu öffnen, klicken Sie im linken Menü auf [Crawler > Dateisystem].

|image0|

Klicken Sie auf den Konfigurationsnamen, um ihn zu bearbeiten.

Konfiguration erstellen
-----------------------

Um die Datei-Crawl-Konfigurationsseite zu öffnen, klicken Sie auf die Schaltfläche „Neu erstellen“.
Die Seite ist in vier Registerkarten unterteilt: „Allgemein“, „Ein- und Ausschlüsse“, „Crawl-Einstellungen“ und „Zugriff und Status“. Klicken Sie auf den Namen einer Registerkarte, um zu wechseln. Enthält eine Eingabe einen Fehler, wird automatisch die Registerkarte geöffnet, die sie enthält. Die Felder der einzelnen Registerkarten werden nachfolgend beschrieben.

Registerkarte „Allgemein“
-------------------------

|image1|

Name
::::

Der Name der Konfiguration.

Pfade
:::::

Geben Sie hier an, wo das Crawling beginnen soll (z. B. file:/, smb://, s3://, gcs://). Geben Sie einen Pfad pro Zeile an.

Gecrawlt werden nur die Protokolle aus ``crawler.file.protocols`` (Standard: ``file,smb,smb1,ftp``) und die von Plugins hinzugefügten Protokolle wie ``s3`` und ``gcs``. Das gilt auch für URLs, die während des Crawlings gefunden werden. URLs mit ``http:`` und ``https:`` werden nicht gecrawlt; verwenden Sie für Websites eine Web-Crawl-Konfiguration.

Registerkarte „Ein- und Ausschlüsse“
------------------------------------

|image2|

Eingeschlossene Pfade
:::::::::::::::::::::

Pfade, die mit dem regulären Ausdruck (Java-Format) übereinstimmen, der in diesem Element angegeben ist, werden vom |Fess| Crawler gecrawlt.

.. note::
   Das Muster wird auf den gesamten Pfad jedes vom Crawler besuchten Pfads angewendet, einschließlich des Startpfads und der Unterverzeichnisse. Wenn Sie nur Dateiendungen wie ``.*\.(md|rst|adoc)$`` angeben, passen der Startpfad und die Unterverzeichnisse nicht zum Muster; der Crawler erreicht die Dateien nicht, und es wird nichts gecrawlt. Um die Dokumente nach Dateiendung einzugrenzen, geben Sie dasselbe Muster stattdessen unter „Eingeschlossene Dokumentenpfade“ an (die Verzeichnisse werden weiterhin durchlaufen, und nur die passenden Dateien werden durchsucht). Verwenden Sie „Eingeschlossene Pfade“ nur mit Mustern, die auch zum Startpfad und zu den Unterverzeichnissen passen.

Ausgeschlossene Pfade
:::::::::::::::::::::

Pfade, die mit dem regulären Ausdruck (Java-Format) übereinstimmen, der in diesem Element angegeben ist, werden vom |Fess| Crawler nicht gecrawlt.

Eingeschlossene Dokumentenpfade
:::::::::::::::::::::::::::::::

Pfade, die mit dem regulären Ausdruck (Java-Format) übereinstimmen, der in diesem Element angegeben ist, werden in die Suche einbezogen.

Ausgeschlossene Dokumentenpfade
:::::::::::::::::::::::::::::::

Pfade, die mit dem regulären Ausdruck (Java-Format) übereinstimmen, der in diesem Element angegeben ist, werden von der Suche ausgeschlossen.

.. note::
   Diese Angabe wirkt sich nur auf Dokumente aus, die bei späteren Crawls indexiert werden (übereinstimmende Dokumente werden nicht indexiert). Bereits indexierte Dokumente werden durch das Hinzufügen dieser Angabe nicht gelöscht und bleiben in den Suchergebnissen. Ist „Letzte Änderung prüfen“ in den allgemeinen Einstellungen aktiviert (Standard), wird die Ablaufzeit nicht geänderter Dokumente bei jedem Crawl verlängert (siehe „Letzte Änderung prüfen“ in :doc:`general-guide`); daher verschwinden sie nicht zwangsläufig, wenn die unter „Alte Dokumente löschen“ festgelegte Frist erreicht ist. Dokumente, die sicher aus den Suchergebnissen verschwinden sollen, löschen Sie in der Suchliste (Verwaltungsoberfläche). Ein gelöschtes Dokument wird beim nächsten Crawl nicht erneut indexiert, solange es mit dieser Angabe übereinstimmt.

Registerkarte „Crawl-Einstellungen“
-----------------------------------

|image3|

Konfigurationsparameter
:::::::::::::::::::::::

Sie können Crawl-Konfigurationsinformationen angeben.

Beim Crawling von Pfaden, die mit ``file:`` beginnen (lokales oder eingehängtes Dateisystem), legen Sie mit ``client.followSymlink`` fest, ob symbolischen Links gefolgt wird. Der Standardwert ist ``true`` (Links werden verfolgt). Bei ``false`` werden symbolische Links übersprungen, und die Dateien, auf die sie verweisen, werden nicht über den Link gecrawlt (jeder übersprungene Link wird in ``fess-crawler.log`` auf INFO-Ebene protokolliert). Wird einem Link gefolgt, wird die Zieldatei ein zweites Mal mit den Berechtigungen der Konfiguration registriert, die den Link enthält. Erwägen Sie daher ``false``, wenn Sie eine Freigabe crawlen, die für mehr Benutzer lesbar ist als die Verzeichnisstruktur, auf die ihre Links verweisen.

::

    client.followSymlink=false

Um einen FTPS-Server zu crawlen, geben Sie ``ftp://``-Pfade an und setzen ``client.isImplicit``: ``true`` für implizites
FTPS, ``false`` für explizites FTPS (``AUTH TLS``). Ohne diese Angabe wird normales FTP verwendet. Ein Pfad ohne Port
verwendet Port 21; geben Sie daher bei implizitem FTPS den Port an, etwa ``ftp://server:990/``.

::

    client.isImplicit=false

Das Serverzertifikat wird mit dem Truststore der JVM geprüft und muss den Host im Pfad nennen. Bei einem Zertifikat einer
privaten CA importieren Sie das CA-Zertifikat in den Truststore der JVMs von |Fess| (Crawler, Thumbnail-Prozess und
Webanwendung, die eine aus den Suchergebnissen geöffnete Datei liest). Um jedes Zertifikat ohne Prüfung des Hostnamens zu akzeptieren, etwa ein
selbstsigniertes, fügen Sie ``client.trustManager=all`` hinzu. Ein Datenspeicher, der Dateien crawlt, erhält diese
Einstellungen als ``crawler.param.isImplicit`` und ``crawler.param.trustManager``.

Verzeichnislisten und Dateien werden über TLS übertragen. Ein Server, der die Wiederaufnahme der TLS-Sitzung auf
Datenverbindungen verlangt, wie vsftpd standardmäßig (``require_ssl_reuse=YES``), kann nicht gecrawlt werden; schalten Sie
diese Anforderung auf dem Server ab.

Tiefe
:::::

Geben Sie die Tiefe der zu crawlenden Dateisystemstruktur an.

Maximale Zugriffsanzahl
:::::::::::::::::::::::

Geben Sie die Anzahl der zu indizierenden Pfade an.

Anzahl der Threads
::::::::::::::::::

Geben Sie die Anzahl der für diese Konfiguration zu verwendenden Threads an.

Intervall
:::::::::

Geben Sie in Millisekunden an, wie lange ein Thread nach dem Crawlen eines Pfads wartet.

Boost
:::::

Der Boost-Wert ist die Priorität von Dokumenten, die durch diese Konfiguration indiziert werden.

Registerkarte „Zugriff und Status“
----------------------------------

|image4|

Berechtigungen
::::::::::::::

Geben Sie die Berechtigung für diese Konfiguration an.
Um beispielsweise Suchergebnisse für Benutzer anzuzeigen, die zur Gruppe „developer“ gehören, geben Sie {group}developer an.
Für Benutzerebene geben Sie {user}Benutzername an, für Rollenebene {role}Rollenname und für Gruppenebene {group}Gruppenname.
Stellen Sie einem Eintrag ``(deny)`` voran, z. B. ``(deny){role}Rollenname``, um den Zugriff zu verweigern. Ab 15.10 werden beim Speichern folgende Einträge mit einem Fehler abgelehnt: Leerzeichen (auch ein Leerzeichen in Vollbreite oder ein geschütztes Leerzeichen) direkt nach ``(allow)`` / ``(deny)`` oder am Zeilenanfang vor ``{user}``, ``{group}`` oder ``{role}``; ``(deny)``, ``{role}`` und Ähnliches, das mit Zeichen in Vollbreite eingegeben wurde; sowie ein unsichtbares Zeichen (z. B. ein Zero-Width-Space oder eine Byte-Order-Mark) am Anfang eines Eintrags oder direkt nach ``(allow)`` / ``(deny)``. Wenn ein mit einer früheren Version gespeicherter Wert eine dieser Formen enthält, geben Sie ihn erneut ein. Einzelheiten finden Sie unter :doc:`../config/security-role`.

Virtuelle Hosts
:::::::::::::::

Geben Sie die Hostnamen der virtuellen Hosts an, einen pro Zeile.
Weitere Details finden Sie unter :doc:`Virtueller Host im Konfigurationshandbuch <../config/security-virtual-host>`.

Status
::::::

Wenn diese Konfiguration aktiviert ist, enthält der Standard-Crawler-Job diese Konfiguration beim Crawling.

Beschreibung
::::::::::::

Sie können eine Beschreibung eingeben.

Konfiguration löschen
---------------------

Klicken Sie auf den Konfigurationsnamen auf der Übersichtsseite und dann auf die Schaltfläche „Löschen“. Es wird ein Bestätigungsdialog angezeigt. Klicken Sie auf die Schaltfläche „Löschen“, um die Konfiguration zu löschen.

.. note::

   Beim Löschen einer Konfiguration werden die Dokumente, die sie bereits im Index registriert hat, nicht gelöscht. Sie bleiben durchsuchbar, bis sie ablaufen. Ein Dokument läuft nach der Anzahl von Tagen ab, die unter „Alte Dokumente löschen“ in :doc:`general-guide` (``day.for.cleanup``, standardmäßig ``3``) angegeben ist, gerechnet ab dem Beginn des letzten Crawls, der es registriert oder aktualisiert hat; der Doc-Purger-Job entfernt es dann aus dem Index. Bei ``-1`` werden Dokumente, die ohne Ablaufzeit registriert wurden, auf diesem Weg nie entfernt.

   Um die Dokumente sofort zu entfernen, löschen Sie sie selbst aus dem Index. Suchen Sie auf dem Bildschirm „Suche“ (:doc:`searchlist-guide`) nach den Dokumenten der Konfiguration (zum Beispiel mit ``url:`` oder ``host:``), prüfen Sie die Treffer und klicken Sie auf die Schaltfläche „Alle mit dieser Abfrage löschen“. Dasselbe ist mit ``DELETE /api/admin/searchlist/query`` möglich (siehe :doc:`../api/admin/api-admin-searchlist`).

   Anders verhält es sich, wenn Sie die Berechtigungen einer Konfiguration ändern und erneut crawlen: Die Dokument-ID hängt von den Berechtigungen ab, und beim Registrieren eines Dokuments löscht der Crawler die Dokumente mit derselben URL und einer anderen ID, die dieselbe Konfiguration zuvor registriert hat.

Beispiele
=========

Lokale Dateien crawlen
----------------------

Um Dateien unter /home/share zu crawlen, würde die Konfiguration wie folgt aussehen:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Name
     - Wert
   * - Name
     - Freigabeverzeichnis
   * - Pfade
     - file:/home/share

Andere Parameter können mit Standardeinstellungen belassen werden.

Windows-Freigabeordner crawlen
-------------------------------

Um Dateien unter ``\\SERVER\SharedFolder`` zu crawlen, würde die Konfiguration wie folgt aussehen:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Name
     - Wert
   * - Name
     - Freigabeordner
   * - Pfade
     - smb://SERVER/SharedFolder/

Wenn für den Zugriff auf den Freigabeordner ein Benutzername/Passwort erforderlich ist, müssen Sie eine Dateiauthentifizierungskonfiguration über [Crawler > Datei-Authentifizierung] im linken Menü erstellen.
Die Konfiguration dafür würde wie folgt aussehen:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Name
     - Wert
   * - Hostname
     - SERVER
   * - Schema
     - Samba
   * - Benutzername
     - (Bitte eingeben)
   * - Passwort
     - (Bitte eingeben)

Amazon-S3-Buckets crawlen
-------------------------

Um Dateien im Bucket my-bucket zu crawlen, würde die Konfiguration wie folgt aussehen:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Name
     - Wert
   * - Name
     - S3-Bucket
   * - Pfade
     - s3://my-bucket/

Für den S3-Zugriff sind Anmeldeinformationen erforderlich. Fügen Sie Folgendes zu „Konfigurationsparameter“ hinzu:

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=YOUR_ACCESS_KEY
    client.secretKey=YOUR_SECRET_KEY
    client.region=ap-northeast-1

.. note::
   Die Unterstützung für Amazon S3 und S3-kompatible Speicher kommt aus dem Plugin
   ``fess-storage-s3``, das nicht Teil der Distribution ist. Installieren Sie es über die
   Seite „System > Plugin“ in der Verwaltungsoberfläche oder mit
   ``bin/fess-setup install plugin fess-storage-s3``.

Google-Cloud-Storage-Buckets crawlen
------------------------------------

Um Dateien im Bucket my-gcs-bucket zu crawlen, würde die Konfiguration wie folgt aussehen:

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Name
     - Wert
   * - Name
     - GCS-Bucket
   * - Pfade
     - gcs://my-gcs-bucket/

Für den GCS-Zugriff sind Anmeldeinformationen erforderlich. Fügen Sie Folgendes zu „Konfigurationsparameter“ hinzu:

::

    client.projectId=your-project-id
    client.credentialsFile=/path/to/service-account.json

.. note::
   Die Unterstützung für Google Cloud Storage kommt aus dem Plugin ``fess-storage-gcs``, das
   nicht Teil der Distribution ist. Installieren Sie es über die Seite „System > Plugin“ in
   der Verwaltungsoberfläche oder mit ``bin/fess-setup install plugin fess-storage-gcs``.

Verwandte Seiten
================

- :doc:`../config/crawler-basic`
- :doc:`fileauth-guide`
- :doc:`../config/datastore/ds-overview`
- :doc:`../config/search-basic`
- :doc:`../user/index`


.. |image0| image:: ../../../resources/images/de/15.11/admin/fileconfig-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/fileconfig-2.png
.. |image2| image:: ../../../resources/images/de/15.11/admin/fileconfig-3.png
.. |image3| image:: ../../../resources/images/de/15.11/admin/fileconfig-4.png
.. |image4| image:: ../../../resources/images/de/15.11/admin/fileconfig-5.png
.. pdf            :height: 940 px
