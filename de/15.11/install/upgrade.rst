====================
Upgrade-Verfahren
====================

Diese Seite beschreibt die Verfahren zum Upgrade von |Fess| von einer früheren Version auf die neueste Version.

.. warning::

   **Wichtige Hinweise vor dem Upgrade**

   - Erstellen Sie vor dem Upgrade unbedingt ein Backup
   - Es wird dringend empfohlen, das Upgrade zunächst in einer Testumgebung zu überprüfen
   - Während des Upgrades wird der Dienst gestoppt, planen Sie daher eine angemessene Wartungszeit ein
   - Je nach Version kann sich das Format der Konfigurationsdateien geändert haben

Unterstützte Versionen
======================

Dieses Upgrade-Verfahren unterstützt Upgrades zwischen folgenden Versionen:

- |Fess| 14.x → |Fess| 15.11
- |Fess| 15.x → |Fess| 15.11

.. important::

   |Fess| 14.x unterstützt OpenSearch der 2.x-Reihe, |Fess| 15.11 unterstützt OpenSearch 3.10.1.
   Da die OpenSearch-Plugins für |Fess| exakt mit der OpenSearch-Version übereinstimmen müssen,
   ist beim Upgrade von 14.x auch ein Major-Version-Upgrade von OpenSearch zwingend erforderlich.
   Siehe :ref:`upgrade-opensearch`.

.. note::

   Bei Upgrades von älteren Versionen (13.x oder früher) kann ein stufenweises Upgrade erforderlich sein.
   Details finden Sie in den Release Notes.

Vorbereitung vor dem Upgrade
==============================

Überprüfung der Versionskompatibilität
---------------------------------------

Überprüfen Sie die Kompatibilität zwischen der Zielversion des Upgrades und der aktuellen Version.

- `Release Notes <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - Systemvoraussetzungen für |Fess| 15.11 (Java- und OpenSearch-Version)

Planung der Ausfallzeit
------------------------

Die Upgrade-Arbeiten erfordern einen Systemstopp. Planen Sie die Ausfallzeit unter Berücksichtigung folgender Punkte:

- Backup-Zeit: 10 Minuten bis mehrere Stunden (abhängig vom Datenvolumen)
- Upgrade-Zeit: 10 bis 30 Minuten
- Funktionsprüfungszeit: 30 Minuten bis 1 Stunde
- Pufferzeit: 30 Minuten

**Empfohlene Wartungszeit**: Insgesamt 2 bis 4 Stunden

Schritt 1: Daten-Backup
========================

Erstellen Sie vor dem Upgrade ein Backup aller Daten.

Backup der Konfigurationsdaten
-------------------------------

1. **Backup über die Verwaltungsoberfläche**

   Melden Sie sich in der Verwaltungsoberfläche an und klicken Sie auf „Systeminformationen“ → „Sicherung“.

   Auf der Sicherungsseite werden die folgenden Konfigurationsdaten als einzelne Einträge aufgelistet.
   Klicken Sie auf die jeweilige Zeile, um sie herunterzuladen (keine einzelne ZIP-Datei, sondern eine
   individuelle Datei pro Eintrag. Eine Sammel-Download-Funktion gibt es nicht, laden Sie die
   benötigten Einträge daher einzeln herunter).

   - ``fess_basic_config.bulk`` - Konfigurationsindizes (Crawl-Einstellungen, Scheduler, Labels,
     Schlüsselübereinstimmungen, Rollen, Web-/Datei-Authentifizierung usw., 19 Indizes)
   - ``fess_config.bulk`` - zusätzlich zu den oben genannten 19 Indizes Laufzeitdaten wie
     Crawling-Informationen, Fehler-URLs, Jobprotokolle und Thumbnail-Warteschlange,
     insgesamt 25 Indizes bis 15.8; 15.9 ergänzt den Index ``tag_type``, der die Benutzer-Tags
     enthält, sodass es 26 sind; 15.10 ergänzt den Index ``session``, sodass der Alias ``fess_config``
     27 Indizes umfasst; 15.11 legt ihn außerhalb des Alias an, sodass es 26 sind; die Datei enthält keinen Sitzungsdatensatz, siehe :ref:`Der Index fess_config.session für Sitzungen <upgrade-1510-session-index>`
   - ``fess_user.bulk`` - Benutzer, Rollen und Gruppen
   - ``system.properties`` - Systemeinstellungen einschließlich der allgemeinen Einstellungen
   - ``fess.json`` - Indexeinstellungen (Anzahl der Shards, ``index.knn`` usw.)
   - ``doc.json`` - Dokumenten-Mapping (Felddefinitionen)

   .. note::

      ``fess_config.bulk`` enthält bereits alle Daten aus ``fess_basic_config.bulk``. Als
      Konfigurationssicherung vor dem Upgrade genügen daher ``fess_basic_config.bulk``,
      ``fess_user.bulk`` und ``system.properties``. Stammt die Sicherung von 15.9 oder neuer und werden Benutzer-Tags verwendet, laden Sie zusätzlich ``fess_config.bulk`` herunter, da der Index ``tag_type`` mit den Benutzer-Tags nicht in ``fess_basic_config.bulk`` enthalten ist (siehe :doc:`../admin/tagtype-guide`).

   .. note::

      Protokolldaten wie Suchprotokolle und Klickprotokolle (``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson``; 15.9 bietet zusätzlich ``chat_log.ndjson`` an)
      können ebenfalls von derselben Seite heruntergeladen werden.
      Falls nur die Konfiguration gesichert wird, ist dies nicht erforderlich. Diese ``*.ndjson``-Dateien
      können außerdem nicht über die Sicherungsseite hochgeladen und wiederhergestellt werden
      (siehe „Rollback-Verfahren“).

2. **Backup der Konfigurationsdateien**

   ZIP-Version::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   Beim Windows-ZIP-Paket kopieren Sie ``app\WEB-INF\conf\system.properties``, ``app\WEB-INF\classes\fess_config.properties`` und ``bin\fess.in.bat`` (sowie ``bin\service.bat``, falls Sie diese Datei bearbeitet haben).

   RPM-Version::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   DEB-Version::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess`` (RPM-Version) und ``/etc/default/fess`` (DEB-Version) sind
      Umgebungsvariablen-Dateien, in denen u. a. ``FESS_PORT``, ``FESS_HEAP_SIZE``,
      ``SEARCH_ENGINE_HTTP_URL`` und ``FESS_DICTIONARY_PATH`` festgelegt werden.
      Bei der ZIP-Version befinden sich die entsprechenden Einstellungen in ``bin/fess.in.sh`` (unter Windows ``bin\fess.in.bat``).

3. **Angepasste Konfigurationsdateien**

   Falls angepasste Konfigurationsdateien vorhanden sind, erstellen Sie auch von diesen Backups::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/
       $ cp /path/to/fess/lib/classes/tomcat_config.properties /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` enthält die Protokollkonfiguration für den |Fess|-Hauptprozess
      (Web). Untergeordnete Prozesse wie der Crawler verwenden eigene Dateien
      (z. B. ``app/WEB-INF/env/crawler/resources/log4j2.xml``; je eine Datei für ``crawler``,
      ``suggest``, ``thumbnail`` und ``chunk`` — insgesamt vier). Wenn Sie diese angepasst haben,
      sichern Sie sie ebenfalls.

   RPM/DEB-Version::

       $ sudo cp /etc/fess/tomcat_config.properties /etc/fess/logging.properties /backup/
       $ sudo cp /usr/share/fess/app/WEB-INF/classes/log4j2.xml /backup/log4j2.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/crawler/resources/log4j2.xml /backup/log4j2-crawler.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/suggest/resources/log4j2.xml /backup/log4j2-suggest.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/thumbnail/resources/log4j2.xml /backup/log4j2-thumbnail.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/chunk/resources/log4j2.xml /backup/log4j2-chunk.xml

   Das Paket-Upgrade ersetzt diese ``log4j2.xml``-Dateien, ohne eine Kopie aufzubewahren.

Backup der Indexdaten
----------------------

Erstellen Sie ein Backup der OpenSearch-Indexdaten.

Methode 1: Verwendung der Snapshot-Funktion (empfohlen)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Verwenden Sie die Snapshot-Funktion von OpenSearch für das Backup der Indizes.

.. note::

   Um ein Dateisystem-Repository (``fs``) zu registrieren, müssen Sie zuvor in der ``opensearch.yml`` von OpenSearch
   das Zielverzeichnis für das Backup unter ``path.repo`` angeben und OpenSearch neu starten.

1. Repository-Konfiguration::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. Snapshot-Erstellung::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. Snapshot-Überprüfung::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

Sichern Sie bei der RPM/DEB-Version auch das Wörterbuchverzeichnis (``configsync.config_path``), das für eine Wiederherstellung benötigt wird: ``sudo cp -a /etc/opensearch/dictionary /backup/``. Verweist ``configsync.config_path`` auf ein anderes Verzeichnis, kopieren Sie dieses.

Methode 2: Backup des gesamten Verzeichnisses
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Stoppen Sie OpenSearch und erstellen Sie ein Backup des Datenverzeichnisses.

RPM/DEB-Version::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch /etc/opensearch/dictionary
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

Der dritte Befehl prüft das Archiv: Gibt er keinen Pfad aus, der mit ``var/lib/opensearch/nodes/`` beginnt, erstellen Sie das Archiv erneut.

Die Pakete legen die Daten direkt in ``/var/lib/opensearch`` ab. Ein Archiv, das mit dem früher in dieser Anleitung angegebenen Befehl (``/var/lib/opensearch/data``) erstellt wurde, enthält daher keine Indexdaten. Verwenden Sie Ihre eigenen Pfade, wenn ``path.data`` oder ``configsync.config_path`` abweichen. Wenn ``/etc/opensearch/dictionary`` nicht existiert (zum Beispiel bei einer Installation nach der Anleitung für 15.7 oder früher), lassen Sie das Verzeichnis im Befehl weg.

Sichern Sie bei der ZIP-Version das Verzeichnis ``data`` im OpenSearch-Verzeichnis (bei einer Installation mit ``bin/fess-setup`` unter ``opensearch/`` von |Fess|) und das Wörterbuchverzeichnis (``configsync.config_path``; bei einer Installation mit ``bin/fess-setup`` ist dies ``config/dictionary``).

ZIP-Version (Linux / macOS)::

    $ kill <opensearch_pid>
    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz -C /path/to/opensearch data config/dictionary
    $ /path/to/opensearch/bin/opensearch -d

Beim Windows-ZIP-Paket stoppen Sie OpenSearch und kopieren die Verzeichnisse wie folgt::

    C:\> robocopy C:\path\to\opensearch\data C:\backup\opensearch-data-<YYYYMMDD> /E
    C:\> robocopy C:\path\to\opensearch\config\dictionary C:\backup\opensearch-dictionary-<YYYYMMDD> /E

Backup der Docker-Version
--------------------------

Die OpenSearch-Daten werden in Docker-Volumes gespeichert. ``compose-opensearch3.yaml`` definiert zwei Volumes:
``search01_data`` für Indexdaten und ``search01_dictionary`` für Wörterbuchdateien.

.. note::

   Die tatsächlichen Volume-Namen werden mit dem Compose-Projektnamen als Präfix versehen (standardmäßig der Name des
   Verzeichnisses, das die Compose-Dateien enthält). Überprüfen Sie die genauen Namen mit folgendem Befehl::

       $ docker volume ls

Stoppen Sie die Container und erstellen Sie dann ein Backup der Volumes. Geben Sie bei ``-v`` in
``docker run`` den tatsächlichen Volume-Namen inklusive Präfix an::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   Wenn Sie bei ``-v`` den Namen ``search01_data`` ohne Präfix angeben, greift Docker nicht auf das
   vorhandene Volume zu, sondern legt ein neues, leeres Volume mit demselben Namen an. Der Befehl
   liefert dabei keinen Fehler, sondern erzeugt ein leeres Archiv, sodass es so aussieht, als wäre
   das Backup erfolgreich erstellt worden.

.. note::

   Der |Fess|-Hauptcontainer (``fess01``) besitzt kein eigenes Volume, daher sind ausschließlich die
   beiden oben genannten Volumes zu sichern. Über die Verwaltungsoberfläche geänderte allgemeine
   Einstellungen sowie über die Verwaltungsoberfläche installierte Plugins werden jedoch nur innerhalb des
   Containers gespeichert und gehen beim Neuerstellen des Containers verloren. Sorgen Sie mit
   ``FESS_JAVA_OPTS`` bzw. ``FESS_PLUGINS`` in der Compose-Datei für deren dauerhafte Persistenz.

Schritt 2: Stopp der aktuellen Version
=======================================

.. _upgrade-dictionary-paths:

**Vor dem Stoppen von OpenSearch: Wörterbuchdateien außerhalb des Konfigurationsverzeichnisses**

Überspringen Sie diesen Abschnitt, außer Sie verwenden die TAR.GZ/ZIP- oder RPM/DEB-Version und ``configsync.config_path`` verweist auf einen Ort außerhalb des Konfigurationsverzeichnisses von OpenSearch, wie es die Installationsanleitungen bis 15.7 beschrieben haben (``/var/lib/opensearch/data/config/`` oder ``data/config/`` von OpenSearch). Die Docker-Version legt die Wörterbuchdateien im Konfigurationsverzeichnis ab.

Die Einstellungen eines vorhandenen Index enthalten den Pfad jeder Wörterbuchdatei. OpenSearch 3.8.0 und neuer kann einen Index nicht öffnen, dessen Pfade außerhalb des Konfigurationsverzeichnisses liegen: Der Index bleibt mit ``Resource path must be inside config directory`` rot. Ändern Sie die Pfade auf dem alten OpenSearch, solange es noch läuft, denn das neue verweigert die Änderung.

1. Stoppen Sie |Fess| mit den untenstehenden Befehlen und lassen Sie OpenSearch laufen.

2. Kopieren Sie die Wörterbuchdateien nach ``dictionary/`` unterhalb des Konfigurationsverzeichnisses von OpenSearch. Für die RPM/DEB-Version::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   Für die ZIP-Version::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. Listen Sie die Indizes auf, die das alte Verzeichnis verwenden. Setzen Sie ``OLD`` auf das alte Verzeichnis: den Wert, den ``FESS_DICTIONARY_PATH`` beim Anlegen der Indizes hatte, mit abschließendem Schrägstrich. Unter Windows steht dieser Wert in der Zeile ``-Dfess.dictionary.path`` von ``bin\fess.in.bat``. ``NEW`` ist relativ zum Konfigurationsverzeichnis von OpenSearch. Die Befehle benötigen eine bash- oder zsh-Shell, ``curl`` und ``jq``::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. Ändern Sie die Pfade. Jeder Index wird geschlossen, aktualisiert und wieder geöffnet, und jede Anfrage antwortet mit ``"acknowledged":true``::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   Führen Sie die Befehle aus Punkt 3 erneut aus: Sie dürfen nichts ausgeben. Wird eine Einstellungsanfrage abgelehnt, wird der Index mit seinen alten Pfaden wieder geöffnet: Beheben Sie die Ursache und wiederholen Sie Punkt 4. Zeigt ``GET /_cat/indices`` einen Index als ``close`` an, senden Sie ``POST /<index>/_open``.

5. Stoppen Sie OpenSearch und fahren Sie mit dem Upgrade fort. Ändern Sie keine Wörterbücher, bis das neue |Fess| läuft, denn mit den alten Einstellungen werden sie weiterhin in das alte Verzeichnis geschrieben, das diese Indizes nicht mehr lesen. Bei der ZIP-Version kopieren Sie nach der Installation des neuen OpenSearch ``config/dictionary/`` des alten an dieselbe Stelle im neuen. Wenn Sie ohne Wiederherstellung der Daten zum alten OpenSearch zurückkehren, setzen Sie ``configsync.config_path`` und ``FESS_DICTIONARY_PATH`` auf das neue Verzeichnis, weil die Indizes die Dateien nun dort lesen.

**Wenn OpenSearch 3.8.0 oder neuer bereits läuft und diese Indizes rot sind**

Ihre Pfade lassen sich dort nicht ändern. Stellen Sie sie mit neuen Pfaden aus dem Snapshot wieder her, den Sie in Schritt 1 (Methode 1) erstellt haben. Lassen Sie |Fess| gestoppt und verschieben Sie zuerst das Wörterbuchverzeichnis (Punkt 3 von Schritt 4): Die Dateien müssen in ``dictionary/`` unterhalb des Konfigurationsverzeichnisses liegen, ``configsync.config_path`` muss darauf verweisen, und OpenSearch muss nach dieser Änderung neu gestartet worden sein. Das Snapshot-Repository ``fess_backup`` muss registriert sein. Führen Sie die Befehle aus Punkt 3 oben aus, wobei ``OLD`` weiterhin das alte Verzeichnis und nicht das neue ist, und danach::

    $ while read -r index; do
        curl -s "http://localhost:9200/_snapshot/fess_backup/snapshot_1" \
          | jq -e --arg index "$index" '.snapshots[0] | .state == "SUCCESS" and ((.indices | index($index)) != null)' > /dev/null \
          || { echo "$index: not in the snapshot"; continue; }
        curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
          | jq -c --arg old "$OLD" --arg new "$NEW" --arg index "$index" \
            'select($old != "" and $new != "") | {indices: $index, include_global_state: false, index_settings: (.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old)))} | select(.index_settings != {})' > restore.tmp
        [ -s restore.tmp ] || { echo "$index: skipped"; continue; }
        mv restore.tmp "restore-$index.json"
        curl -X DELETE "http://localhost:9200/$index"
        curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-$index.json"
      done < indices.txt

Für jeden Index speichern die Befehle die Anfrage in ``restore-<index>.json``, löschen den Index und stellen ihn aus dem Snapshot wieder her. Ein Index, den der Snapshot nicht enthält, wird nicht gelöscht. Nach dem Snapshot indexierte Dokumente werden nicht wiederhergestellt, crawlen Sie sie daher erneut. Ohne einen solchen Snapshot kehren Sie mit dem Rollback-Verfahren dieser Anleitung zur alten Version zurück und folgen den obigen Schritten.

Jede Wiederherstellung muss mit ``"failed":0`` antworten, und ``GET /_cluster/health`` darf danach nicht ``red`` sein. Andernfalls beheben Sie die Ursache, etwa eine in ``dictionary/`` fehlende Wörterbuchdatei, und stellen Sie diesen Index mit der gespeicherten Anfrage erneut wieder her::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**Aktuelle Version stoppen**

Stoppen Sie |Fess| und OpenSearch.

Die ZIP-Version enthält für Linux / macOS kein Skript zum Stoppen. Wenn Sie ``bin/fess`` mit der Option ``-p``
gestartet haben, stoppen Sie den Prozess anhand der PID-Datei::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

Wenn Sie ohne ``-p`` gestartet haben, ermitteln Sie die Prozess-ID und beenden Sie den Prozess mit
``kill`` (mit ``-d`` allein wird keine PID-Datei erstellt).

Beim Windows-ZIP-Paket drücken Sie ``Ctrl+C`` in der Konsole, in der ``fess.bat`` läuft. Ist |Fess| als Windows-Dienst registriert, führen Sie ``bin\service.bat stop`` aus. Stoppen Sie auch OpenSearch.

RPM/DEB-Version (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker-Version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Stellen Sie sicher, dass |Fess| gestoppt ist, bevor Sie mit Schritt 3 beginnen, und ersetzen Sie
   weder das Paket noch die Dateien eines |Fess|, das noch läuft. Nachdem das DEB-Paket eines
   laufenden 15.8-|Fess| durch das von 15.9 ersetzt worden war, antwortete die Suchseite mit
   ``404``, bis |Fess| neu gestartet wurde. Bei einer Paketinstallation prüfen Sie dies mit
   ``systemctl status fess.service``.

Schritt 3: Installation der neuen Version
==========================================

Die Vorgehensweise unterscheidet sich je nach Installationsmethode.

ZIP-Version
------------------

1. Neue Version herunterladen und entpacken::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip

   .. note::

      Die Archivversion von |Fess| wird ausschließlich im ZIP-Format bereitgestellt
      (``fess-15.11.0.tar.gz`` steht nicht zur Verfügung).

2. Konfiguration der alten Version kopieren::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.11.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/

   .. warning::

      Unverändert kopiert behalten ``fess_config.properties`` und ``fess.in.sh`` ihre alten Werte,
      auch solche, deren Standardwert sich in 15.9 geändert hat: Danach angelegte Jobs verwenden
      zum Beispiel standardmäßig Groovy. Vergleichen Sie jede Datei vor den letzten beiden Befehlen
      mit der Datei in ``fess-15.11.0`` und übernehmen Sie nur die Werte, die Sie selbst geändert
      haben. Was zu prüfen ist, beschreibt :ref:`upgrade-159-carried-over-config` (ab 15.8), :ref:`upgrade-1510-carried-over-config` (ab 15.9) und
      :ref:`upgrade-1511-carried-over-config` (ab 15.10).

   Beim Windows-ZIP-Paket verwenden Sie ``copy`` statt ``cp``. Vergleichen Sie außerdem ``bin\fess.in.bat`` (nicht ``bin/fess.in.sh``) mit der neuen Datei und übernehmen Sie nur die Werte, die Sie selbst geändert haben (dasselbe gilt, wenn Sie ``service.bat`` bearbeitet haben). Die Verzeichnisse aus Punkt 3 kopieren Sie mit ``robocopy <Quelle> <Ziel> /E``.

3. Falls Sie Anpassungen vorgenommen haben, kopieren Sie zusätzlich Folgendes::

       # Tomcat-Einstellungen (die SAML-Einstellung tomcat.sameSiteCookies=none steht hier)
       $ cp /path/to/old-fess/lib/classes/tomcat_config.properties /path/to/fess-15.11.0/lib/classes/
       # Installierte Plugins
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.11.0/app/WEB-INF/plugin/
       # Selbst hochgeladene Themes (ein Verzeichnis pro Theme; nie bootstrap)
       $ cp -r /path/to/old-fess/app/themes/<your-theme> /path/to/fess-15.11.0/app/themes/

   .. warning::

      Ohne die ``tomcat_config.properties`` der alten Installation fällt ``tomcat.sameSiteCookies``
      stillschweigend auf den Standardwert ``lax`` zurück, und die SAML-Anmeldung funktioniert nicht
      mehr (siehe :ref:`upgrade-159-saml`). Die ausgelieferte Datei von 15.11 unterscheidet sich von
      der aus 15.8.0 und 15.9.0 nur in Kommentarzeilen, darunter die auskommentierten Zeilen
      ``tomcat.sessionTimeout``, ``tomcat.sessionCookieName``, ``tomcat.sessionCookieSecure``,
      ``tomcat.sessionTrackingModes``, ``tomcat.compression`` und ``tomcat.compression.mime``,
      sodass die alte Datei weiterhin unverändert kopiert werden kann.

   .. warning::

      Kopieren Sie ``log4j2.xml`` nicht über die Datei von 15.11. Die Datei von 15.11 belässt den
      Logger ``RequestLoggingFilter`` auf ``warn``, und eine aus 15.8 kopierte Datei entfernt diese
      Einstellung: Bei der Protokollebene DEBUG werden dann die Request-Header (einschließlich
      ``Authorization``) und die Request-Parameter (einschließlich des im Anmeldeformular
      eingegebenen Passworts) in das Protokoll geschrieben. Vergleichen Sie beide Dateien mit ``diff`` und
      übertragen Sie nur die Änderungen, die Sie selbst vorgenommen haben, erneut in die Datei von
      15.11.

   .. warning::

      Kopieren Sie nicht das gesamte Verzeichnis ``app/themes/``. Es enthält auch ``bootstrap``, das
      mit dem alten |Fess| mitgelieferte Theme; mit 15.11 wird ``standard`` mitgeliefert. Kopieren Sie
      nur die Verzeichnisse von Themes, die Sie selbst erstellt haben, und benennen Sie ein Theme
      namens ``standard`` vorher um, damit es das mitgelieferte Theme nicht überschreibt (siehe
      :ref:`upgrade-1511-bundled-theme-name`). Für ein vom |Fess|-Projekt
      veröffentlichtes Theme installieren Sie stattdessen die Version für 15.11 mit
      ``bin/fess-setup install theme <name>`` (siehe :doc:`fess-setup`).

   .. warning::

      Kopieren Sie keine JSPs (``app/WEB-INF/view/``), die Sie über „Seitengestaltung“ in der
      Verwaltungsoberfläche bearbeitet haben. Die Suchoberfläche von 15.11 ist ein Theme und
      verwendet diese JSPs nicht mehr; wohin solche Änderungen jetzt gehören, beschreibt
      :ref:`upgrade-159-static-theme`.

   .. note::

      Aus ``app/WEB-INF/plugin/`` kopierte Plugins wurden für die alte Version gebaut. Führen Sie
      nach dem Kopieren in ``fess-15.11.0`` den Befehl ``bin/fess-setup upgrade plugins`` aus, um
      jedes Plugin durch die für 15.11 gebaute Version zu ersetzen; siehe
      :ref:`upgrade-plugin-versions`.

4. Überprüfen Sie Konfigurationsdifferenzen und passen Sie diese bei Bedarf an

5. Wenn Sie einen Windows-Dienst registriert haben, registrieren Sie ihn mit der neuen Version erneut. Der Dienst merkt sich das Verzeichnis, aus dem er registriert wurde; ohne diesen Schritt startet daher weiterhin die alte Version.
   Führen Sie ``bin\service.bat remove`` im alten Verzeichnis aus. Registrieren Sie die neue Version erst in Schritt 5, nachdem das Wörterbuchverzeichnis und die übrigen Einstellungen festgelegt sind (der Dienst behält die Einstellungen, mit denen er registriert wurde).

6. Ein mit ``bin/fess-setup install opensearch`` installiertes OpenSearch liegt zusammen mit den Indexdaten in ``opensearch/`` im alten Verzeichnis. Löschen Sie das alte Verzeichnis nicht.
   Um beim Upgrade von 15.10 dieses OpenSearch 3.10.1 weiter zu verwenden, setzen Sie die Umgebungsvariable ``FESS_DICTIONARY_PATH=dictionary/`` (die Startskripte des neuen |Fess| suchen ``opensearch/`` nur in ihrem eigenen Verzeichnis). Unter Windows entfernen Sie stattdessen ``REM`` vor der Zeile ``-Dfess.dictionary.path`` in der neuen ``bin\fess.in.bat`` und setzen den Wert auf ``dictionary/``. Beim Upgrade von 15.9 oder älter aktualisieren Sie OpenSearch wie in Schritt 4 beschrieben.

RPM/DEB-Version
---------------

Installieren Sie das Paket der neuen Version::

    # RPM
    $ sudo rpm -Uvh fess-15.11.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.11.0.deb

.. note::

   Bei der RPM-Version sind die Konfigurationsdateien unter ``/etc/fess/*`` als
   ``%config(noreplace)`` registriert und bleiben daher auch beim Upgrade erhalten (die neuen
   Standarddateien werden zusätzlich als ``.rpmnew`` abgelegt). Bei neuen Konfigurationsoptionen ist
   dennoch eine manuelle Anpassung erforderlich. Eine von Ihnen geänderte
   ``/etc/fess/fess_config.properties`` behält in 15.11 ihre alten Werte, genau wie eine im
   ZIP-Verfahren kopierte Datei; siehe :ref:`upgrade-159-carried-over-config`, :ref:`upgrade-1510-carried-over-config` und :ref:`upgrade-1511-carried-over-config`.

.. warning::

   Bei der DEB-Version sind die Dateien unter ``/etc/fess`` (wie ``fess_config.properties`` und
   ``tomcat_config.properties``) als Conffile registriert, ebenso wie ``/etc/default/fess``,
   ``/etc/init.d/fess`` und ``/usr/lib/systemd/system/fess.service``. Beim ersten Upgrade von 15.8
   behandelt ``dpkg`` sie wie folgt:

   - Eine Datei, die Sie nie bearbeitet haben, wird ohne Rückfrage durch die Datei von 15.11 ersetzt.
   - Bei einer Datei, die Sie bearbeitet haben, fragt ``dpkg`` nach. Behalten Sie Ihre Datei (die
     Standardantwort oder ``--force-confold``), wird die Datei von 15.11 daneben als
     ``<Dateiname>.dpkg-dist`` abgelegt. Installieren Sie die neue Datei (``Y`` oder
     ``--force-confnew``), wird Ihre Datei als ``<Dateiname>.dpkg-old`` gesichert.
   - ``dpkg -i`` und ``apt-get install -y`` bleiben bei der ersten Frage stehen, wenn niemand sie
     beantworten kann. Übergeben Sie für ein unbeaufsichtigtes Upgrade ``--force-confold``
     (``--force-confdef`` vermeidet die Fragen ebenfalls), zum Beispiel
     ``sudo dpkg --force-confold -i fess-15.11.0.deb`` oder
     ``sudo apt-get install -y -o Dpkg::Options::=--force-confold ./fess-15.11.0.deb``.

   Sichern Sie ``/etc/fess`` in jedem Fall vorher (Schritt 1). Eine Datei, die Sie behalten, hat
   weiterhin ihre Werte von 15.8; vergleichen Sie sie daher mit der ``.dpkg-dist``-Datei, statt sie
   unverändert zu verwenden (siehe :ref:`upgrade-159-carried-over-config`).
   ``/etc/fess/system.properties`` wird zur Laufzeit erzeugt und ist nicht Teil des Pakets, sodass
   diese Datei nicht überschrieben wird.

Docker-Version
--------------

1. Neue Version der Compose-Dateien herunterladen::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

2. Neue Images herunterladen::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

Schritt 4: Upgrade von OpenSearch
=================================

|Fess| 15.11 unterstützt OpenSearch 3.10.1. Wenn das verbundene OpenSearch älter ist, aktualisieren
Sie es anhand der folgenden Schritte.

.. note::

   Diese Anleitung gilt für die manuelle Verwaltung von OpenSearch bei der ZIP-Version und der RPM/DEB-Version.
   Bei der Docker-Version werden OpenSearch und die Plugins durch das Herunterladen der neuen Images in Schritt 3
   gemeinsam aktualisiert, sodass dieser Schritt nicht erforderlich ist, sofern die Compose-Dateien aus dem
   Tag 15.11 (``v15.11.0``, wie in Schritt 3) stammen. Bei Compose-Dateien, die noch auf einem Tag 15.9 stehen,
   bleiben die Images bei |Fess| 15.9.0 und OpenSearch 3.9.0; ändern Sie beide Image-Tags gemeinsam (oder
   verwenden Sie die Dateien von 15.11), denn |Fess| und OpenSearch verschiedener Versionen sind kein
   unterstütztes Paar. Die Volume-Namen ändern sich nicht, daher starten die Volumes von OpenSearch 3.9.0 ohne
   Migrationsschritt unter 3.10.1. Der Wechsel ist nur in eine Richtung möglich: Zur Rückkehr siehe
   „Rollback-Verfahren“.

.. important::

   |Fess| 15.11 nimmt unabhängig davon, ob die Chunk-Vektor-Suche (semantische Suche) genutzt wird,
   immer ``index.knn`` in die Einstellungen des Suchindex und ``content_chunk_vector`` (Typ
   ``knn_vector``) in das Mapping auf. Daher ist das **k-NN-Plugin im verbundenen OpenSearch
   zwingend erforderlich**.

   - Es ist in der Standarddistribution von OpenSearch sowie im Docker-Image bereits enthalten.
   - **In der Minimal-Distribution ist es nicht enthalten, wodurch die Neuerstellung des Index
     fehlschlägt und** |Fess| **nicht starten kann.**
   - In den Indexeinstellungen wird außerdem stets ``knn.derived_source.enabled`` übermittelt. Bei
     älteren OpenSearch-Versionen, die diese Option nicht kennen, schlägt die Indexerstellung
     unabhängig vom k-NN-Plugin fehl.

   Details finden Sie im Abschnitt „Voraussetzungen“ von :doc:`../config/search-semantic`.

.. warning::

   Führen Sie Major-Version-Upgrades von OpenSearch vorsichtig durch.
   Es können Index-Kompatibilitätsprobleme auftreten.
   |Fess| 14.x setzt auf OpenSearch der 2.x-Reihe, daher trifft dies bei einem Upgrade von 14.x
   immer zu.

   Ein mit OpenSearch 3.10.1 erstellter Snapshot lässt sich nicht in OpenSearch 3.9.x oder älter
   wiederherstellen, und OpenSearch 3.9.x startet nicht auf einem Datenverzeichnis, das ein Knoten
   3.10.1 geöffnet hat. Bewahren Sie den vor dem Upgrade erstellten Snapshot für ein mögliches Rollback
   auf (siehe „Rollback-Verfahren“).

   |Fess| 15.11 prüft nicht, auf welcher OpenSearch-3.x-Version es läuft: 15.10 startete und suchte
   nachweislich auch auf einem unveränderten OpenSearch 3.9.0, und ``bin/fess-setup check`` warnt nur,
   wenn die Knoten eines Clusters verschiedene Versionen ausführen. Diese Kombination wird nicht
   unterstützt. Die |Fess|-Plugins von OpenSearch müssen für die Version von OpenSearch gebaut sein, in
   der sie laufen (3.10.1 für |Fess| 15.11).

1. Installieren Sie die neue Version von OpenSearch

   Bei der ZIP-Version muss das OpenSearch-Home am Ende unter demselben absoluten Pfad liegen wie das
   alte; lesen Sie unten :ref:`ZIP-Version: OpenSearch-Home am alten Pfad belassen <upgrade-opensearch-zip-path>`, bevor Sie Daten verschieben. Die
   RPM/DEB-Pakete behalten das Wörterbuchverzeichnis unter ``/etc/opensearch/dictionary`` bei, das vor
   und nach dem Upgrade derselbe Pfad ist, sodass dort nichts Besonderes nötig ist. Das Upgrade des
   RPM/DEB-Pakets von OpenSearch braucht ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` nicht; die Variable ist
   nur für eine Neuinstallation des Pakets nötig.

2. Plugins neu installieren. Entfernen Sie zuerst die vier Plugins der alten Version, falls das
   OpenSearch-Verzeichnis sie bereits enthält (auch ``bin/fess-setup install opensearch`` installiert die
   vier Plugins)::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-fess
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-extension
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove minhash
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove configsync

   Installieren Sie danach die Plugins der neuen Version::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   .. note::

      Die Versionen dieser Plugins müssen mit der verwendeten OpenSearch-Version übereinstimmen.
      |Fess| 15.11 ist kompatibel mit OpenSearch 3.10.1. Bei Versionsabweichungen schlägt die
      Plugin-Installation fehl.

      Die vier Plugins für |Fess| werden auf maven.codelibs.org veröffentlicht und daher per URL
      installiert. Die Form ``groupId:artifactId:version`` von ``opensearch-plugin install`` sucht
      nur in Maven Central.

   .. warning::

      Ist ein Plugin-Verzeichnis bereits vorhanden, schlägt ``opensearch-plugin install`` mit ``plugin directory [...] already exists`` fehl und lässt das alte Plugin bestehen. OpenSearch 3.10.1 verweigert dann den Start mit ``Plugin [...] was built for OpenSearch version 3.9.0 but version 3.10.1 is running``. ``bin/fess-setup install opensearch-plugins`` belässt ein Plugin, das bereits in der angeforderten Version installiert ist; für ein Plugin einer anderen Version gibt es den Plugin-Namen, die installierte und die angeforderte Version sowie den auszuführenden Befehl ``opensearch-plugin remove`` aus und endet mit Exit-Code ``1``. Entfernen Sie die alten Plugins wie oben gezeigt, bevor Sie die neuen installieren.

      ``opensearch-plugin install`` fragt bei einem Plugin, das zusätzliche Berechtigungen anfordert,
      nach einer Bestätigung (``Continue with installation?``). Kann niemand antworten, wird ein solches
      Plugin nicht installiert: Bei Eingabe von ``/dev/null`` (oder ``sudo`` ohne Terminal) endet der
      Befehl nach einigen Sekunden mit dem Code ``1`` und
      ``IllegalStateException: unable to read from standard input``; bei einer Eingabe, die offen
      bleibt, aber nie antwortet, wartet er und wird nicht beendet. Antworten Sie mit ``y`` oder
      übergeben Sie ``--batch`` (``-b``), um die Frage zu überspringen.

3. Wörterbuchverzeichnis unter das OpenSearch-Konfigurationsverzeichnis verschieben

   Ab OpenSearch 3.8.0 wird die Erstellung eines Index verweigert, wenn sich Wörterbuchdateien außerhalb des OpenSearch-Konfigurationsverzeichnisses befinden.
   Wenn ``configsync.config_path`` gemäß der früheren Anleitung auf ein Verzeichnis außerhalb des Konfigurationsverzeichnisses zeigt, z. B. ``/var/lib/opensearch/data/config/`` (bei der ZIP-Version ``/path/to/opensearch/data/config/``),
   kann |Fess| seine Indizes nicht erstellen und startet nicht.
   Kopieren Sie bei der RPM/DEB-Version die Wörterbuchdateien wie folgt nach ``/etc/opensearch/dictionary/``::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   Ändern Sie anschließend sowohl ``configsync.config_path`` in ``/etc/opensearch/opensearch.yml`` als auch ``FESS_DICTIONARY_PATH`` von |Fess| (``/etc/sysconfig/fess`` bei der RPM-Version, ``/etc/default/fess`` bei der DEB-Version) auf ``/etc/opensearch/dictionary/``.
   Verwenden Sie bei der ZIP-Version ``config/dictionary/`` von OpenSearch. Details finden Sie unter :doc:`install-linux`.

   Bereits vorhandene Indizes behalten die alten Pfade. Ändern Sie diese vor Schritt 2: siehe :ref:`Wörterbuchpfade vorhandener Indizes <upgrade-dictionary-paths>`.

4. OpenSearch starten::

       $ sudo systemctl start opensearch.service

.. _upgrade-opensearch-zip-path:

**ZIP-Version: OpenSearch-Home am alten Pfad belassen**

.. warning::

   Die Analyzer-Einstellungen eines vorhandenen Index (die ``*_path``-Einstellungen) enthalten den
   absoluten Pfad der Wörterbuchdateien, zum Beispiel ``/path/to/fess-15.9.0/opensearch/opensearch-3.9.0/config/dictionary/ja/mapping.txt``.
   OpenSearch öffnet einen solchen Index nur, wenn dieser Pfad innerhalb seines eigenen
   Konfigurationsverzeichnisses liegt. Installieren Sie OpenSearch 3.10.1 in einem anderen
   Verzeichnis, wie es ``bin/fess-setup install opensearch`` tut (es legt ``opensearch-3.10.1`` neben
   ``opensearch-3.9.0`` an), und verschieben Sie ``data/`` und die Wörterbuchdateien dann von Hand
   dorthin, bleiben der Dokumentindex und ``fess_suggest_analyzer``, der ebenfalls die absoluten
   ``*_path``-Einstellungen von 15.9.0 behält, unzugewiesen (``Resource path must
   be inside config directory`` in der Erklärung der Zuweisung), und der Cluster ist rot. Dasselbe
   geschieht, wenn Sie ``data/`` in ein Home kopieren, das bereits einmal gestartet wurde, und wenn
   ein unter 15.9.0 erstellter Snapshot in eine neue 15.11-Installation wiederhergestellt wird, deren
   OpenSearch-Home unter einem anderen Pfad liegt: Der wiederhergestellte Dokumentindex ist rot mit
   ``Resource path must be inside config directory``. Stellen Sie einen solchen Snapshot in einer Engine
   unter dem alten Pfad wieder her. Das folgende
   Verfahren legt die neue Engine unter den Pfad, mit dem die Indizes erstellt wurden:

   1. Installieren Sie bei gestopptem OpenSearch (Schritt 2) OpenSearch 3.10.1 und seine Plugins in einem
      anderen Verzeichnis (zum Beispiel mit ``bin/fess-setup install opensearch`` in ``fess-15.11.0``)
      und starten Sie es nicht. Kopieren Sie ``data/`` und ``config/dictionary/`` des alten Home hinein::

          $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
          $ NEW=/path/to/fess-15.11.0/opensearch/opensearch-3.10.1
          $ mkdir -p $NEW/data $NEW/config/dictionary
          $ cp -a $OLD/data/. $NEW/data/
          $ cp -a $OLD/config/dictionary/. $NEW/config/dictionary/

   2. Verschieben Sie das alte Home aus dem Verzeichnis ``opensearch/`` heraus (behalten Sie es, bis das
      Upgrade abgeschlossen ist; zwei OpenSearch-Verzeichnisse unter ``opensearch/`` lassen
      ``FESS_DICTIONARY_PATH`` in ``bin/fess.in.sh`` ungesetzt), und legen Sie das neue Home unter den
      alten Pfad. Der Verzeichnisname behält die alte Versionsnummer::

          $ mv $OLD /path/to/opensearch-3.9.0-orig
          $ mv $NEW $OLD

   3. Setzen Sie in ``config/opensearch.yml`` des verschobenen Home ``configsync.config_path`` auf den alten
      absoluten Pfad zurück (der vollständige Pfad von ``$OLD/config/dictionary``, nicht die Variable).
      Setzen Sie für |Fess| ``FESS_DICTIONARY_PATH=dictionary/`` (mit dem abschließenden Schrägstrich),
      relativ zum Konfigurationsverzeichnis von OpenSearch, statt des alten absoluten Pfads. Mit dem
      alten absoluten Wert speichert jeder Index, den die „Neuindizierung“ in Schritt 7 anlegt, wieder
      absolute ``*_path``-Einstellungen; mit ``dictionary/`` speichern die neuen Indizes relative Pfade
      und sind neben den alten Indizes grün und durchsuchbar. Eine frische Installation mit
      ``bin/fess-setup install opensearch`` von 15.11 setzt ebenfalls ``dictionary/``. Setzen Sie die Variable ausdrücklich
      (Umgebungsvariable oder ``bin/fess.in.sh``), denn ``bin/fess.in.sh`` setzt sie nur für ein
      OpenSearch unter ``opensearch/`` im |Fess|-Verzeichnis selbst: Mit der in Schritt 3 (ZIP-Version,
      Schritt 2) kopierten ``bin/fess.in.sh`` von 15.9.0 und ohne eigene Einstellung ist ``FESS_DICTIONARY_PATH``
      in dieser Anordnung nicht gesetzt, und die „Neuindizierung“ in Schritt 7 protokolliert
      ``Failed to create index`` und legt nichts an.

      Unter Windows entfernen Sie ``REM`` vor der Zeile ``-Dfess.dictionary.path`` in ``bin\fess.in.bat`` des neuen |Fess| und setzen den Wert auf ``dictionary/``. Er gilt sowohl für ``fess.bat`` als auch für einen danach registrierten Windows-Dienst.

      Die „Neuindizierung“ in Schritt 7 legt ``fess_suggest_analyzer`` nicht neu an, sodass er die
      absoluten ``*_path``-Einstellungen von 15.9.0 behält. Um ihn mit relativen Pfaden neu anzulegen,
      stoppen Sie |Fess|, löschen ``fess_suggest_analyzer`` und starten |Fess| mit
      ``FESS_DICTIONARY_PATH=dictionary/``: |Fess| legt ihn beim Start mit relativen Pfaden neu an, und
      Vorschläge funktionieren nach dem nächsten Lauf des Jobs „Suggest Indexer“.

   4. Starten Sie OpenSearch aus ``$OLD``, veranlassen Sie einen erneuten Zuweisungsversuch für
      fehlgeschlagene Shards (nötig, wenn der Cluster rot ist, weil OpenSearch zuvor unter einem anderen
      Pfad gestartet wurde) und prüfen Sie den Zustand::

          $ curl -X POST "http://localhost:9200/_cluster/reroute?retry_failed=true"
          $ curl "http://localhost:9200/_cluster/health"

Schritt 5: Start der neuen Version
====================================

Falls OpenSearch bei der ZIP-Version nicht läuft, starten Sie es zuerst im OpenSearch-Verzeichnis mit ``bin/opensearch -d`` (unter Windows ``bin\opensearch.bat``).

ZIP-Version::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess -d -p /path/to/fess-15.11.0/fess.pid

.. note::

   Mit ``-p`` wird eine PID-Datei erstellt, mit der Sie den Prozess beim nächsten Stoppen über
   ``kill $(cat /path/to/fess-15.11.0/fess.pid)`` beenden können.

ZIP-Version (Windows)::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

Um |Fess| als Windows-Dienst auszuführen, setzen Sie Umgebungsvariablen wie ``FESS_START_TYPE`` und führen dann stattdessen im neuen Verzeichnis ``bin\service.bat install`` und ``bin\service.bat start`` aus.

RPM/DEB-Version::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker-Version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Schritt 6: Funktionsprüfung
============================

1. **Überprüfung der Protokolle**

   Stellen Sie sicher, dass keine Fehler vorliegen.

   ZIP-Version::

       $ tail -f /path/to/fess/logs/fess.log

   RPM/DEB-Version::

       $ sudo tail -f /var/log/fess/fess.log

   Docker-Version::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      Im selben Protokollverzeichnis werden außerdem ``fess-crawler.log`` (Crawl-Verarbeitung),
      ``audit.log`` (Authentifizierung und Verwaltungsvorgänge) sowie ``searchlog.log``
      (Suchanfragen) ausgegeben.

2. **Zugriff auf die Weboberfläche**

   Greifen Sie mit dem Browser auf http://localhost:8080/ zu.

3. **Anmeldung in der Verwaltungsoberfläche**

   Greifen Sie auf http://localhost:8080/admin zu und melden Sie sich mit dem Administratorkonto an.

4. **Versionsüberprüfung**

   Klicken Sie in der Verwaltungsoberfläche auf „Systeminformationen“ → „Konfigurationsinformationen“ und überprüfen Sie,
   dass ``fess.version`` unter „Systemeigenschaften“ die neue Version anzeigt.

5. **Funktionsprüfung der Suche**

   Führen Sie auf der Suchseite eine Suche durch und überprüfen Sie, dass Ergebnisse korrekt zurückgegeben werden.

Schritt 7: Neuerstellung des Index (empfohlen)
===============================================

Bei Major-Version-Upgrades wird die Neuerstellung des Index empfohlen.

.. note::

   Die folgenden Schritte führen den Crawl erneut aus; sie aktualisieren nicht das Index-Mapping
   (Felddefinitionen). Wenn Sie eine Neuindizierung benötigen, die das Mapping aktualisiert — zum
   Beispiel, um die Chunk-Vektor-Suche (semantische Suche) erstmals zu aktivieren —, führen Sie separat
   die „Neuindizierung“ unter „Systeminformationen“ → „Wartung“ in der Verwaltungsoberfläche aus. Siehe
   :ref:`semantic-search-migration` (:doc:`../config/search-semantic`) für Details.

   Wenn Sie einen mit 15.8 oder älter erstellten Dokumentindex weiterverwenden, lesen Sie auch
   :ref:`upgrade-reindex-new-fields`.

.. warning::

   OpenSearch 3.9.0 und neuer, einschließlich des von 15.11 verwendeten 3.10.1, lehnt
   Wörterbucheinträge ab, die 15.8 noch akzeptiert hat, etwa denselben
   ``mapping``-Eintrag, der zweimal gespeichert wurde, oder ein ``kuromoji``-Token, das ein
   Leerzeichen enthält. Bei einem solchen Eintrag legt die „Neuindizierung“ den neuen Dokumentindex
   nicht an: ``fess.log`` meldet nur ``Failed to create index``, und der alte Index beantwortet
   weiterhin die Suchen. Laden Sie das Wörterbuch unter „System“ → „Wörterbuch“ herunter, entfernen
   Sie die doppelten oder ungültigen Zeilen, laden Sie es erneut hoch und führen Sie die
   „Neuindizierung“ erneut aus. Welche Einträge 15.11 nicht mehr speichert, steht unter
   :ref:`upgrade-159-api-requests`.

1. Überprüfen Sie bestehende Crawl-Zeitpläne
2. Führen Sie „Default Crawler“ unter „System“ → „Scheduler“ aus
3. Warten Sie, bis der Crawl abgeschlossen ist
4. Überprüfen Sie die Suchergebnisse

.. warning::

   Da bei der Neuindizierung der Index mit dem neuen Mapping neu erstellt wird, schlägt dieser
   Vorgang bei OpenSearch ohne k-NN-Plugin fehl. Beachten Sie die Hinweise in Schritt 4.

Upgrade von 15.10 auf 15.11
===========================

Die Änderungen in diesem Abschnitt betreffen jedes Upgrade auf 15.11. Wenn Sie von 15.9 oder älter aktualisieren, lesen Sie auch die folgenden Abschnitte.

.. _upgrade-1511-plugins:

Die Plugins zusammen mit |Fess| aktualisieren
---------------------------------------------

Die ZIP-, RPM- und DEB-Distributionen von |Fess| enthalten keine Plugin-JARs. Ein Upgrade ersetzt daher die JARs in ``app/WEB-INF/plugin`` nicht. Mit dem 15.10-JAR von ``fess-webapp-v1-api`` (``/api/v1``), ``fess-webapp-classic-api`` (``/json``) oder ``fess-webapp-mcp`` (das Werkzeug ``search`` von ``/mcp``) startet |Fess| 15.11 zwar, die Suchen dieser Schnittstellen schlagen jedoch mit ``AbstractMethodError`` fehl. ``/api/v1`` und ``/json`` antworten mit ``500``, und der Fehler wird in ``logs/server_0.log`` geschrieben. Mit dem 15.10-JAR von ``fess-ds-git`` meldet der Crawl-Job Erfolg, hinzugefügte und geänderte Dateien werden jedoch nicht indexiert (``NoSuchMethodError``), umbenannte Dateien werden aus dem Index entfernt, und die gespeicherte Commit-ID rückt trotzdem weiter. Ersetzen Sie dieses Plugin deshalb vor dem nächsten Crawl. Der erste Crawl mit dem 15.11-JAR indexiert alle Dateien neu, auch die ausgelassenen. Mit dem 15.10-JAR von ``fess-storage-gcs`` indexieren ``gcs://``-Crawls, die ``endpoint`` setzen, nichts und erfassen ``NoSuchMethodError`` als Fehler-URL, während der Job dennoch erfolgreich endet.

Führen Sie nach dem Upgrade ``bin/fess-setup upgrade plugins`` aus (bei Docker ändern Sie die in ``FESS_PLUGINS`` angegebenen Versionen; siehe :ref:`upgrade-plugin-versions`). Bauen Sie ein eigenes Plugin, das ``SearchRequestParams`` erweitert, neu. ``bin/fess-setup check`` meldet jedes JAR, das für ein anderes Release gebaut wurde.

.. _upgrade-1511-rank-fusion-mode:

``rank.fusion.mode`` setzen, um weiter mit Vektoren zu suchen
-------------------------------------------------------------

15.11 entfernt ``content_chunker.search.enabled`` (Systemeigenschaft) und ``rank.fusion.engine.enabled``
(``fess_config.properties``); beide werden ignoriert. Eine Einstellung in ``fess_config.properties``,
``rank.fusion.mode``, ersetzt sie. Ihr Standardwert ist ``keyword``, sodass **eine Installation, in der die
semantische Suche aktiviert war, nur noch per Stichwort sucht, bis der Modus gesetzt ist**. Ein Neustart ist
erforderlich. Unter Docker fügen Sie ``-Dfess.config.rank.fusion.mode=hybrid`` zu ``FESS_JAVA_OPTS`` hinzu.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 15.10 ``content_chunker.search.enabled``
     - 15.10 ``rank.fusion.engine.enabled``
     - 15.11 ``rank.fusion.mode``
   * - ``false`` (Standard)
     - beliebig
     - ``keyword`` (Standard)
   * - ``true``
     - ``false`` (Standard)
     - ``hybrid`` (empfohlen) oder ``legacy``, um die Rangfolge beizubehalten
   * - ``true``
     - ``true``
     - ``hybrid``

Beim Start schreibt |Fess| eine Warnung für eine entfernte Einstellung, die noch auf ``true`` steht, und für
das veraltete ``rank.fusion.mode=legacy``. Die Werte sind unter :ref:`rank-fusion-mode` beschrieben.

.. _upgrade-1511-bundled-theme-name:

Das mitgelieferte Such-Theme heißt jetzt ``standard``
-----------------------------------------------------

Das mitgelieferte Such-Theme, bis 15.10 ``bootstrap``, heißt jetzt ``standard``. Es liegt in ``app/themes/standard/``, und ``GET /api/v2/ui/config`` meldet ``standard`` als ``theme.name`` sowie ``Fess Standard`` als ``theme.display_name`` und ``site_name``. ``theme.default=bootstrap``, ein virtueller Host-Key ``bootstrap`` und URLs unter ``/themes/bootstrap/`` funktionieren weiterhin: Sie wählen das Theme ``standard`` aus. Der Name ``bootstrap`` ist reserviert, ein Theme mit diesem Namen kann also weder hochgeladen noch installiert werden. Ein in der Installation verbliebenes Verzeichnis ``themes/bootstrap/`` wird nicht geladen, solange es ein Theme ``standard`` gibt, und Sie können es löschen (``fess.log`` warnt davor, wenn es seine ``theme.yml`` noch enthält). Prüfen Sie vor dem Upgrade Folgendes.

- Haben Sie Dateien des mitgelieferten Themes direkt geändert oder in einem Container ein eigenes Verzeichnis oder eine eigene Datei über ``themes/bootstrap/`` eingebunden, wird die Änderung nicht mehr verwendet. Kopieren Sie das Theme unter einem eigenen Namen, oder übernehmen Sie die Änderung in ``themes/standard/``. Ein RPM- oder DEB-Upgrade entfernt die mit dem Paket gelieferten Dateien, ob geändert oder nicht. Kopieren Sie sie daher vor dem Upgrade.
- Haben Sie ein eigenes Theme namens ``standard``, sichern Sie es und benennen Sie es zuerst um: Das mitgelieferte Theme belegt dieses Verzeichnis, und ein RPM- oder DEB-Upgrade überschreibt die Dateien gleichen Namens.
- Verwenden Sie ``standard`` als virtuellen Host-Key, zeigt dieser Host das mitgelieferte Theme, selbst wenn ``theme.default`` ein anderes Theme nennt. Der Key bestimmt auch, was der Host durchsucht und anzeigt. Wenn Sie ihn umbenennen, ändern Sie ihn daher in den Crawl-Konfigurationen, Labels, Tags, Schlüsselübereinstimmungen, verwandten Inhalten und verwandten Abfragen, die ihn setzen, und crawlen Sie erneut.
- Ist ``app/themes`` ein Volume, das die Dateien der früheren Version behält, enthält es kein Theme ``standard``, und das Theme ``bootstrap`` von 15.10 wird weiterhin verwendet. Kopieren Sie ``themes/standard/`` der 15.11-Distribution in das Volume.
- Solange Knoten mit 15.10 und 15.11 hinter einem gemeinsamen Load Balancer laufen, bleibt eine Seite eines 15.11-Knotens leer, wenn ihre Dateien von einem 15.10-Knoten angefordert werden, der kein ``/themes/standard/`` hat. Halten Sie jeden Client auf einem Knoten (Sticky Sessions), oder aktualisieren Sie alle Knoten gemeinsam.

.. _upgrade-1511-themes:

Die Themes neu installieren
---------------------------

Ein Upgrade von |Fess| aktualisiert kein von Ihnen installiertes Theme, zum Beispiel eines aus `fess-themes <https://github.com/codelibs/fess-themes>`__; mit der Distribution kommt nur das mitgelieferte Theme ``standard``. Installieren Sie von jedem solchen Theme den Build für 15.11 (``bin/fess-setup install theme <name>`` oder „System“ → „Theme“ → „Installieren“ mit der neuesten Version in der Liste). Ein belassenes Theme von 15.10 verhält sich wie folgt.

- Bei aktiviertem Zusammenfassen der Ergebnisse fehlt der Link zu den übrigen Dokumenten einer Gruppe. Solange ``query.collapse.inner.hits.name`` noch ``similar_docs`` ist, wird der Link angezeigt, schränkt die Suche aber nicht ein (:ref:`upgrade-1511-result-collapsing`).
- Es behandelt keine Sitzung, deren Passwort geändert werden muss: Nachdem der Schritt für das neue Passwort geschlossen oder die Seite neu geladen wurde, schlagen Suchen fehl, obwohl die Seite noch angemeldet aussieht (:ref:`upgrade-1511-password-change`).
- Bei aktivierter Bot-Challenge endet die erste Suche von der Startseite mit einem Fehler (:doc:`../config/bot-challenge`).

.. _upgrade-1511-theme-yml:

``theme.yml`` erlaubt einen Wert pro Feld
-----------------------------------------

Ein Theme, dessen ``theme.yml`` einem Feld wie ``author`` eine Liste oder eine Zuordnung gibt oder eine Liste oder Zuordnung über einen YAML-Alias wiederverwendet, wird nicht mehr geladen. ``fess.log`` zeigt ``Skipping malformed theme``, und das Theme ``standard`` wird verwendet, wenn das übersprungene Theme das Standard-Theme war. Eine ZIP-Datei mit einer solchen ``theme.yml`` wird auf der Seite „Theme“ nicht installiert. Ändern Sie das Feld in einen einzelnen Wert. Nur ``supportedLocales`` ist eine Liste.

.. _upgrade-1511-plugin-catalog:

Ein Plugin-Katalog kann nicht auf lokale Dateien verweisen
----------------------------------------------------------

In einem YAML-Plugin-Katalog (ein Eintrag von ``plugin.repositories``, der auf ``.yaml`` endet) muss die ``url`` jedes Artefakts mit ``http://`` oder ``https://`` beginnen. Bis 15.10 wurde jeder andere Wert als Pfad einer Datei auf dem |Fess|-Server gelesen. 15.11 lehnt eine solche URL ab, die Plugin-Ansicht und ``POST /api/admin/plugin`` melden jedoch weiterhin Erfolg; zu erkennen ist es nur an einer Warnung ``Failed to install`` in ``fess.log``. ``bin/fess-setup`` verwendet diese Kataloge nicht; ``--repository`` mit einer ``file:``-URL funktioniert wie bisher.

Stellen Sie die JAR-Dateien über HTTP oder HTTPS bereit, oder laden Sie eine JAR-Datei auf der Registerkarte „Lokal“ der Plugin-Installation unter „Jar-Datei“ hoch, was wie bisher funktioniert (löschen Sie eine ältere Version des Plugins in der Liste der installierten Plugins).

.. _upgrade-1511-crawl-protocols:

Ein Crawling folgt nur den Protokollen seines Konfigurationstyps
----------------------------------------------------------------

Bis 15.10 galten ``crawler.web.protocols`` (Standard: ``http,https``) und ``crawler.file.protocols`` (Standard: ``file,smb,smb1,ftp``) nur für die Start-URLs und Startpfade. Ein Web-Crawling konnte daher auch einem Link oder einer Weiterleitung zu ``file:``, ``smb:``, ``smb1:`` oder ``ftp:`` folgen. In 15.11 folgt ein Web-Crawling nur den Protokollen aus ``crawler.web.protocols`` und ein Datei-Crawling nur denen aus ``crawler.file.protocols``; in beiden Fällen gehören die von Plugins hinzugefügten Protokolle dazu. Links mit anderen Protokollen werden übersprungen; dies wird nur auf der Stufe DEBUG protokolliert. Datenspeicher-Crawls sind nicht betroffen. Prüfen Sie die folgenden Punkte.

- Wenn Sie Dateien über Links auf einer Website indiziert haben, erstellen Sie dafür eine Datei-Crawl-Konfiguration.
- Wenn Sie ein Protokoll zu ``crawler.web.protocols`` hinzufügen, können Web-Crawl-Konfigurationen es auch in ihren Start-URLs verwenden.
- Wenn Sie ``file`` aus ``crawler.file.protocols`` entfernt haben, werden lokale Pfade, die als ``file:``-URLs gecrawlt werden, jetzt übersprungen.

.. _upgrade-1511-playwright-auth:

Der Playwright-Crawler sendet die Web-Authentifizierung nur an die konfigurierten Server
----------------------------------------------------------------------------------------

Bis 15.10 übergab der Playwright-Crawler den Benutzernamen und das Passwort der ersten Web-Authentifizierung mit BASIC,
DIGEST oder NTLM an jeden Server, der danach fragte. Mit dem Plugin ``fess-crawler-playwright`` 15.11 erhält nur der durch
Hostname und Port bezeichnete Server die jeweiligen Zugangsdaten, und alle Einträge werden angewendet. Muss sich ein
Crawl auch an einem anderen Host oder Port anmelden, legen Sie dafür eine weitere Web-Authentifizierung an. Siehe
:doc:`../admin/webauth-guide`.

.. _upgrade-1511-ftps:

FTPS prüft das Serverzertifikat und überträgt Daten über TLS
------------------------------------------------------------

Dies betrifft Datei-Crawls von ``ftp://``-Pfaden, die ``client.isImplicit`` setzen; normales FTP ändert sich nicht. Bis
15.10 wurde standardmäßig nur die Gültigkeitsdauer des Zertifikats geprüft, und Verzeichnislisten und Dateien wurden
unverschlüsselt übertragen. 15.11 prüft die Zertifikatskette mit dem Truststore der
JVM, verlangt, dass das Zertifikat den Host im Pfad nennt, und schützt die Datenverbindung (``PROT P``). Ein Server, der
diese Prüfungen nicht besteht, etwa mit einem selbstsignierten Zertifikat, oder der die Wiederaufnahme der TLS-Sitzung
auf Datenverbindungen verlangt, kann ohne geänderte Einstellungen nicht mehr gecrawlt werden. Siehe
„Konfigurationsparameter“ in :doc:`../admin/fileconfig-guide`.

.. _upgrade-1511-playwright-headers:

Der Playwright-Crawler sendet Anforderungsheader nur an die gecrawlte Site
--------------------------------------------------------------------------

Mit Chromium (Standard) und dem Plugin ``fess-crawler-playwright`` 15.11 werden die Anforderungsheader eines Web-Crawls
(:doc:`../admin/reqheader-guide`) nur Anfragen hinzugefügt, deren Schema, Host und Port denen der gerade gecrawlten URL
entsprechen, und bei einer ``http``-URL auf Port 80 auch ``https`` auf Port 443 desselben Hosts. Bis 15.10 sendete der
Browser sie mit jeder Anfrage, auch für Bilder, Skripte und Frames anderer Server.

- Eine Weiterleitung auf einen anderen Host, auch auf eine Subdomain, erhält sie nicht mehr. Leitet ``example.com`` auf
  ``www.example.com`` weiter, crawlen Sie die ``www``-URL.
- Die robots.txt eines Weiterleitungsziels außerhalb der gecrawlten Site wird ohne sie abgerufen, und eine Antwort
  401 oder 403 erlaubt dort jede URL dieses Ursprungs für den Rest des Crawls.
- Von der Seite geöffnete Fenster und WebSocket-Verbindungen erhalten sie nicht, und Service Worker werden umgangen,
  solange Header konfiguriert sind.

Jede URL, die der Crawler selbst abruft, erhält sie weiterhin, unabhängig vom Host. Firefox und WebKit senden sie weiterhin
mit jeder Anfrage und protokollieren nun eine Warnung.

.. _upgrade-1511-crawl-limits:

Große Dateien und vermutete Zip-Bomben werden indexiert
-------------------------------------------------------

15.10 zeichnete eine Datei oder Seite über der maximalen Inhaltslänge und ein Dokument, das der Tika-Extraktor für eine Zip-Bombe hielt, als Fehler-URL auf und indexierte sie nicht. 15.11 indexiert sie mit ihren Berechtigungen: eine Datei oder Seite über der Länge ohne Inhalt, sodass sie über ihren Namen gefunden werden kann, und eine vermutete Zip-Bombe mit den ersten 1.000.000 Zeichen ihres Textes, oder ohne Inhalt, wenn diese keinen Text enthalten. In das Crawler-Log wird eine Warnung geschrieben (für Ersteres ``The content is over the maximum length``; für Letzteres ``The extracted text is truncated because of a suspected zip bomb`` oder, wenn kein Text erhalten bleibt, ``Could not extract a text``). Eine Sitemap über der Grenze ist weiterhin ein Fehler. Die geänderte Größengrenze betrifft Datenspeicher-Crawls nicht. Die unten beschriebene strengere Zip-Bomben-Prüfung gilt auch für sie, und ein Datenspeicher-Crawl behält den Anfang des Textes auf dieselbe Weise. Mit ``crawler.ignore.zip.bomb.exception=false`` oder ``crawler.ignore.content.exception=false`` behandelt er eine vermutete Zip-Bombe so, wie sein Plugin eine fehlgeschlagene Extraktion behandelt.

- Um sie in Web- und Datei-Crawls wieder als Fehler-URLs aufzuzeichnen, setzen Sie ``crawler.ignore.max.content.length.exception=false`` oder ``crawler.ignore.zip.bomb.exception=false`` in ``fess_config.properties``.
- Die Prüfung auf Zip-Bomben ist strenger. 15.10 hielt einen Text mit mehr als 10.000.000 Zeichen nur dann für eine Zip-Bombe, wenn er auch mehr als 100-mal so groß wie die Datei war; 15.11 tut dies schon bei mehr als dem 2-Fachen, sodass ein großes gewöhnliches Archiv oder Office-Dokument nur mit dem Anfang seines Textes indexiert werden kann. Setzen Sie ``crawler.document.tika.max.compression.ratio=100``, um seinen gesamten Text wie 15.10 zu übernehmen (dafür benötigt der Crawler mehr Heap).
- Die Grenzen lassen sich jetzt in ``fess_config.properties`` festlegen (siehe :doc:`../config/crawler-basic`). Wenn Sie eine eigene Kopie von ``crawler/contentlength.xml``, ``crawler_opensearch+dataService.xml`` oder ``crawler/extractor+tikaExtractor.xml`` in ``app/WEB-INF/classes`` verwenden, übernehmen Sie die Datei von 15.11 und legen Sie Ihre Werte mit diesen Schlüsseln fest: Eine für 15.10 erstellte Kopie liest sie nicht.
- Eine URL, die die „Fehleranzahlschwelle“ des Bildschirms „Allgemein“ erreicht hat, wird weiterhin übersprungen. Löschen Sie die Fehler-URLs solcher Dateien, um sie erneut zu crawlen.
- Ein indexiertes Dokument wird erst wieder gelesen, wenn sich die Datei ändert. Nachdem Sie eine Grenze geändert haben, führen Sie einmal einen Crawl aus, bei dem „Letzte Änderung prüfen“ auf dem Bildschirm „Allgemein“ deaktiviert ist.

.. _upgrade-1511-password-change:

Eine Anmeldung mit dem Initialpasswort kann nur das Passwort ändern
-------------------------------------------------------------------

Bis 15.10 wurde bei der Anmeldung mit einem Passwort, das in ``password.invalid.admin.passwords`` aufgeführt ist (standardmäßig ``admin`` für den Benutzer ``admin``), ein neues Passwort verlangt, die Anmeldung war aber bereits erfolgt, und Verwaltungsoberfläche und ``/api/v2`` ließen sich ohne Änderung nutzen. In 15.11 kann eine Sitzung, die ein lokaler Benutzer mit einem solchen Passwort auf der Anmeldeseite oder über ``POST /api/v2/auth/login`` eröffnet, nur das Passwort ändern, bis es geändert ist. Die Verwaltungsoberfläche und andere Seiten werden auf die Seite zum Ändern des Passworts geleitet, und ``/api/v2`` antwortet mit ``403 password_change_required`` (die weiterhin verfügbaren Endpunkte finden Sie unter :ref:`api-password-change-required`). Auch die von Plugins bereitgestellten Web-APIs (etwa ``/api/v1``, ``/json``, ``/suggest`` und ``/mcp``) antworten einer solchen Sitzung mit ``403 password_change_required``. Anfragen ohne Sitzung, etwa Aufrufe der Admin-API und andere Anfragen, die nur ein Zugriffstoken verwenden, sind nicht betroffen. LDAP- und SSO-Benutzer sind nicht betroffen. Ein leeres ``password.invalid.admin.passwords`` schaltet die Prüfung ab.

Verwendet ein Skript eine Sitzung, die mit dem Initialpasswort angemeldet wurde, ändern Sie zuerst das Passwort. Bei einer Neuinstallation können Sie auch vor dem ersten Start, bei dem der Benutzer ``admin`` angelegt wird, ``bin/fess-setup init`` ausführen oder ``index.user.initial_password`` setzen (auch über die Umgebungsvariable ``FESS_CONFIG_INDEX_USER_INITIAL_PASSWORD`` möglich).

Solange der Benutzer ``admin`` noch ein aufgeführtes Passwort hat, schreibt |Fess| beim Start eine Warnung in ``fess.log``. Melden Sie sich als ``admin`` an und setzen Sie ein neues Passwort, oder ändern Sie es mit einem anderen Administratorkonto auf der Seite „Benutzer“.

Eine vor dem Upgrade eröffnete Anmeldesitzung wird nicht eingeschränkt, auch wenn sie mit einem solchen Passwort eröffnet wurde. Solange Knoten mit 15.10 und 15.11 gemeinsam laufen, wendet ein 15.10-Knoten die Einschränkung nicht an, und eine von einem 15.10-Knoten gespeicherte Sitzung ist nicht mehr eingeschränkt. Ändern Sie das Passwort eines solchen Kontos nach dem Upgrade.

.. _upgrade-1511-classic-login:

Das classic-API-Plugin beachtet login.required
----------------------------------------------

Solange ``login.required`` aktiviert ist, antworten ``/json`` und ``/suggest`` des classic-API-Plugins (``fess-webapp-classic-api``) einem nicht angemeldeten Aufrufer mit ``401``, wie ``/api/v1`` und ``/api/v2``; der Ping wird weiterhin beantwortet. Mit einem gültigen Zugriffstoken funktionieren Suche, Scroll, Labels, beliebte Wörter und Suggest weiterhin, die Favoriten setzen einen angemeldeten Benutzer voraus. Aktualisieren Sie das Plugin auf seine Version 15.11, um dieses Verhalten zu erhalten.

.. _upgrade-1511-result-collapsing:

Zusammenfassen der Ergebnisse: Host sowie neue Namen
-------------------------------------------------------------

„Doppelte Ergebnisse ausblenden“ auf der Seite „Allgemein“ (``result.collapsed``) ist kein Ein/Aus-Schalter mehr, sondern hat einen der Werte ``none``, ``minhash`` (ähnlicher Inhalt, das frühere „Ein“) und ``host``. Ein gespeichertes ``true`` oder ``on`` wird als ``minhash`` und ``false`` als ``none`` gelesen, sodass nichts geändert werden muss. ``host`` benötigt kein Plugin und kann daher auch gewählt werden, wenn ``search_engine.type`` ``vanilla`` oder ``aws`` ist (``minhash`` ist dort nicht verwendbar). Bei ``host`` zählen ``record_count``, die Seitenzahl und die Trefferzahl des Suchprotokolls die Hosts, nicht die Dokumente. Die Admin-API (``result_collapsed`` von ``/api/admin/general``) gibt statt ``true`` / ``false`` den Typnamen zurück (als Eingabe werden beide Formen akzeptiert).

Wenn Sie einen eigenen Client oder ein eigenes Theme haben, ändern Sie die folgenden Namen. Die alten Namen werden nicht gelesen. Das mitgelieferte Theme verwendet die neuen Namen.

.. list-table::
   :header-rows: 1

   * - Bis 15.10
     - 15.11
   * - ``similar_docs_count`` in der Antwort
     - ``collapsed_docs_count``
   * - ``similar_docs_hash`` in der Antwort
     - ``collapsed_docs_group``
   * - Suchparameter ``sdh``
     - ``collapse_group``

Der Standardwert von ``query.collapse.inner.hits.name``, dem Präfix dieser Antwortschlüssel, hat sich von ``similar_docs`` auf ``collapsed_docs`` geändert. Ein in ``fess_config.properties`` gesetzter Wert bleibt erhalten, und die Schlüssel behalten dieses Präfix. Das mitgelieferte Theme liest nur ``collapsed_docs_*``. Steht dort noch ``query.collapse.inner.hits.name=similar_docs``, ändern Sie den Wert in ``collapsed_docs``.

Wenn Sie die Einstellung in 15.11 ändern, wird sie als Typname wie ``minhash`` gespeichert. 15.10 liest diese Namen als ausgeschaltet, sodass das Zusammenfassen deaktiviert ist, wenn Sie zu 15.10 zurückkehren.

.. _upgrade-1511-long-address:

Eine zu lange Suchadresse wird mit 414 beantwortet
--------------------------------------------------

Mit dem in 15.11 enthaltenen Tomcat erhält eine Anfragezeile, die länger als ``tomcat.maxHttpHeaderSize`` (standardmäßig 8 KB) ist, ``414 URI Too Long``; 15.10 antwortete mit ``400 Bad Request``. Passen Sie eine Überwachung oder einen Client an, die ``400`` erwarten. Ein zu langer Anfrage-Header wird weiterhin mit ``400`` beantwortet.

.. _upgrade-1511-carried-over-config:

Aus 15.10 übernommene Konfiguration
-----------------------------------

Einer aus 15.10 übernommenen ``fess_config.properties`` (beim ZIP-Verfahren kopiert, oder eine geänderte ``/etc/fess/fess_config.properties``, die ein RPM- oder DEB-Upgrade beibehält) fehlen die folgenden Schlüssel, die 15.11 hinzufügt.

- ``api.summary.rate.limit.per.user.per.minute``, ``api.summary.stream.keepalive.interval.ms``
- ``api.suggest.max.languages``, ``api.suggest.max.terms``
- ``crawler.data.max.bytes``, ``crawler.document.max.content.length``, ``crawler.document.max.content.length.mimetypes``, ``crawler.document.tika.max.compression.ratio``, ``crawler.document.tika.max.text.bytes``, ``crawler.document.tika.max.uncompression.size``, ``crawler.ignore.max.content.length.exception``, ``crawler.ignore.zip.bomb.exception`` (siehe :ref:`upgrade-1511-crawl-limits`)
- ``bot.challenge.enabled``, ``bot.challenge.exempt.ips``, ``bot.challenge.exempt.user.agents``, ``bot.challenge.paths``, ``bot.challenge.pow.difficulty.bits``, ``bot.challenge.secret``, ``bot.challenge.ttl.seconds`` (siehe :doc:`../config/bot-challenge`)
- ``rag.summary.cache.max.entries``, ``rag.summary.cache.ttl.seconds``, ``rag.summary.circuit.breaker.seconds``, ``rag.summary.context.max.chars``, ``rag.summary.context.max.documents``, ``rag.summary.enabled``, ``rag.summary.log.enabled``, ``rag.summary.max.tokens``, ``rag.summary.rate.limit.notice.enabled`` (siehe :ref:`rag-summary`)
- ``theme.api.login.rate.limit.idle.window.seconds``, ``theme.api.login.rate.limit.sweep.interval.seconds``
- ``rank.fusion.mode`` (siehe :ref:`upgrade-1511-rank-fusion-mode`)
- ``rate.limit.ipv6.prefix.length``
- ``search_engine.http.connection_timeout``, ``search_engine.http.socket_timeout``
- ``thumbnail.html.image.max.pixels`` (siehe :doc:`../config/crawler-thumbnail`)

15.11 verwendet für jeden von ihnen den mitgelieferten Wert und schreibt beim ersten Lesen des Schlüssels einmal pro Schlüssel eine Warnung. Die Warnung steht im Log des Prozesses, der den Schlüssel liest: ``fess.log`` für die Webanwendung und zum Beispiel ``fess-crawler.log`` für einen Crawl. Die Funktion wird dadurch nicht beeinträchtigt; um die Warnungen zu beenden, ergänzen Sie die Schlüssel aus der Datei von 15.11.

Außerdem hat sich der mitgelieferte Wert von ``query.collapse.inner.hits.name`` geändert. Eine übernommene Datei behält ``similar_docs``; ändern Sie den Wert in ``collapsed_docs`` (siehe :ref:`upgrade-1511-result-collapsing`).

Auch der mitgelieferte Wert von ``index.export.exclude.fields`` hat sich geändert. Mit einer übernommenen Datei schreibt der Job Index Exporter die Chunk-Vektoren in seine Dateien; ergänzen Sie den Wert um ``content_chunk_vector``.

Auch der mitgelieferte Wert von ``app.encrypt.property.pattern`` hat sich geändert: Er beginnt jetzt mit ``(?i)`` und passt damit auf Parameternamen unabhängig von der Groß- und Kleinschreibung. Eine übernommene Datei behält den alten Wert, und Parameter wie ``client.proxyPassword`` und ``client.secretKey`` werden dann weiterhin unverschlüsselt gespeichert. Setzen Sie ``app.encrypt.property.pattern=(?i).*password|.*passphrase|.*key|.*token|.*secret``, starten Sie |Fess| neu und speichern Sie jede Crawl- oder Authentifizierungseinstellung mit einem solchen Parameter erneut, um die von 15.10 gespeicherten Werte zu verschlüsseln.

.. _upgrade-1511-ai-summary:

KI-Zusammenfassung (experimentell)
----------------------------------

Die KI-Zusammenfassung ist eine neue experimentelle Funktion von 15.11 und standardmäßig deaktiviert. ``POST /api/v2/search/summary`` gibt eine kurze Zusammenfassung der obersten Treffer einer Suche zurück. Anzeigen kann die Zusammenfassung nur ein Theme, das sie unterstützt: Das mitgelieferte Theme ``standard`` tut das nicht, das Theme ``helpdesk`` aus dem Repository `fess-themes <https://github.com/codelibs/fess-themes>`__ (ab 15.11.6) schon. Erforderlich sind ``rag.summary.enabled=true`` und ein LLM-Plugin (``rag.llm.name``), nicht aber ``rag.chat.enabled``. Solange sie deaktiviert ist, antwortet der Endpunkt mit ``400`` ``invalid_request``, und ``features.ai_summary_enabled`` von ``GET /api/v2/ui/config`` ist ``false``. Ist sie aktiviert, wird beim Start eine Warnung in ``fess.log`` geschrieben. Siehe :ref:`rag-summary` und :doc:`../api/api-summary`.

Die KI-Zusammenfassung ist eine vom KI-Suchmodus (dem Chat) getrennte Funktion: Ihre LLM-Aufrufe verwenden die Einstellungen des Prompt-Typs ``searchsummary`` des LLM-Plugins (``rag.llm.<name>.searchsummary.*``), nicht den Prompt-Typ ``summary`` des Chats. Verwenden Sie daher die LLM-Plugins für 15.11, die diesem Prompt-Typ Standardwerte geben. ``rag.chat.permissions`` und ``rag.chat.labels`` gelten für sie nicht. Ihre Nutzung wird aufgezeichnet, sofern nicht ``rag.summary.log.enabled=false`` gesetzt ist, und auf der Registerkarte „KI-Zusammenfassung“ der Suchprotokoll-Seite angezeigt.

Wird die KI-Zusammenfassung durch ein Rate-Limit begrenzt, sei es durch das LLM oder durch ``api.summary.rate.limit.per.user.per.minute``, fordert ``features.ai_summary_rate_limit_notice`` von ``GET /api/v2/ui/config`` das Theme auf, mitzuteilen, dass die Zusammenfassung nicht verfügbar ist, statt sie nur auszublenden. Das Theme ``helpdesk`` tut das. Setzen Sie ``rag.summary.rate.limit.notice.enabled=false``, damit die Zusammenfassung ausgeblendet bleibt. Siehe :doc:`../api/api-uiconfig`.

.. _upgrade-1511-deny-labels:

``(deny)`` blendet Labels und Tags aus
--------------------------------------

Bis 15.10 ignorierten die Label-Liste und die Benutzer-Tags die ``(deny)``-Einträge in ihren Berechtigungen. In 15.11 erhält ein verweigerter Benutzer, eine verweigerte Gruppe oder eine verweigerte Rolle das Label nicht mehr und auch kein Tag, das einem anderen Benutzer gehört (der Besitzer sieht es weiterhin). Wird die Freigaberolle (standardmäßig ``{role}guest``) verweigert, ist ein Tag für alle außer seinem Besitzer ausgeblendet. Solange die Gruppen eines Verzeichnisbenutzers nicht aufgelöst sind, wird ein Label oder Tag mit einem beliebigen ``(deny)``-Eintrag nicht angezeigt. Entfernen Sie den ``(deny)``-Eintrag aus den Berechtigungen des Labels oder Tags, wenn es weiterhin angezeigt werden soll.

.. _upgrade-1511-chat-errors:

Status von LLM-Fehlern in der Chat-API
--------------------------------------

``POST /api/v2/chat`` beantwortet einen Fehler des LLM mit einem eigenen Status. Bis 15.10 war jeder solche Fehler ``500`` ``internal_error``. 15.11 antwortet ``503`` ``service_unavailable``, wenn das LLM ein Rate-Limit meldet, nicht erreichbar oder zu langsam ist, die Anmeldedaten ablehnt, das Modell nicht hat oder nicht verfügbar ist, und ``error.details.error_code`` enthält den Fehlercode des LLM. Ein Client, der ``500`` als einzigen Fehler behandelt hat, muss auch ``503`` behandeln. Siehe :doc:`../api/api-chat`.

.. _upgrade-1511-too-long-search-parameters:

Ein zu langes ``collapse_group`` oder ``track_total_hits`` ist eine ungültige Anfrage
-------------------------------------------------------------------------------------

``GET /api/v2/search`` beantwortet ein ``collapse_group``, das länger als ``api.param.max.length`` ist, und ein ``track_total_hits`` mit mehr als 100 Zeichen mit ``400`` ``invalid_request``. Siehe :doc:`../api/api-search`.

.. _upgrade-1511-badword-length:

Ausschlusswörter sind auf 120 Zeichen begrenzt
----------------------------------------------

Der Bildschirm für Ausschlusswörter (Bad Word) und die Admin-API lehnen ein längeres Wort ab, und ein CSV-Upload überspringt es und schreibt eine Warnung.

Upgrade von 15.9 auf 15.11
==========================

Die Änderungen in diesem Abschnitt betreffen Upgrades auf 15.11 von 15.9 oder früher. Wenn Sie von 15.8 oder früher aktualisieren, lesen Sie im Anschluss auch den Abschnitt „Upgrade von 15.8 auf 15.11“.

.. _upgrade-1510-client-ip:

In den Protokollen erfasste Client-IP-Adresse
---------------------------------------------

Bis 15.9 enthielten das Feld ``ip`` des Audit-Protokolls und das Feld ``clientIp`` des Suchprotokolls den Wert des Request-Headers ``X-Forwarded-For`` unverändert, unabhängig davon, woher die Anfrage kam. Enthielt der Header mehrere Adressen, wurden alle erfasst, und ein Client konnte beliebige Werte senden.
15.11 bestimmt die Adresse nach denselben Regeln wie das Rate-Limiting (:doc:`../config/rate-limiting`). Nur wenn die Quelle der Anfrage in ``rate.limit.trusted.proxies`` (Standardwert ``127.0.0.1,::1``) enthalten ist, werden ``X-Forwarded-For`` (bei mehreren Header-Zeilen alle Zeilen) und ``X-Real-IP`` verwendet. ``X-Forwarded-For`` wird von rechts gelesen, und die erste Adresse, die kein vertrauenswürdiger Proxy ist, wird erfasst. Andernfalls wird die Adresse der Quelle erfasst. Diese Regeln gelten auch, wenn ``rate.limit.enabled`` auf ``false`` steht.

Hinter einem Reverse-Proxy, der nicht in ``rate.limit.trusted.proxies`` steht, werden alle Anfragen mit der Adresse des Proxys erfasst. Um die Adresse des ursprünglichen Clients zu erfassen, fügen Sie die Adresse des Proxys zu ``rate.limit.trusted.proxies`` hinzu.

Trägt eine Anfrage von einer Adresse, die nicht in ``rate.limit.trusted.proxies`` steht, ``X-Forwarded-For`` oder ``X-Real-IP``, schreibt 15.11 eine Warnung in ``fess.log``, die die Adresse der Quelle und ``rate.limit.trusted.proxies`` nennt. Die Warnung wird nach dem Start nur einmal geschrieben, nicht für jede Anfrage; sie nennt daher nur die erste solche Adresse und enthält nicht den Wert des Headers. Der Header wird weiterhin ignoriert, sodass sich außer dem Protokoll nichts ändert. Da das Anmeldeformular dieselben Limits verwendet (siehe „Ratenbegrenzung des Anmeldeformulars“ weiter unten), wird jeder Client hinter einem solchen Proxy als eine Adresse gezählt, und sobald die fehlgeschlagenen Anmeldungen das Limit erreichen, werden Anmeldungen von allen abgelehnt. Erscheint diese Warnung, fügen Sie die Adresse des Proxys zu ``rate.limit.trusted.proxies`` hinzu.

.. _upgrade-1510-cipher-key:

Prüfung von ``app.cipher.key``
------------------------------

Ist ``app.cipher.key`` leer, bricht 15.11 den Start ab und schreibt einen Fehler, der den Schlüssel ``app.cipher.key`` nennt, in ``fess.log``. Legen Sie einen Schlüssel mit 16, 24 oder 32 Zeichen fest oder führen Sie vor dem ersten Start ``bin/fess-setup init`` aus.
Ist er noch der in ``fess_config.properties`` mitgelieferte Wert (``___change__me___``), wird der Start fortgesetzt, und 15.11 schreibt eine Warnung in ``fess.log``. Job-Prozesse wie der Crawler schreiben sie nicht.
Der Schlüssel verschlüsselt Werte wie die in Crawl-Konfigurationen und Datenspeicher-Konfigurationen gespeicherten Passwörter, und der mitgelieferte Wert ist öffentlich bekannt. |Fess| ändert den Schlüssel nicht selbstständig. Nach einer Änderung lassen sich mit dem früheren Schlüssel verschlüsselte Werte nicht mehr entschlüsseln. Legen Sie ihn daher fest, bevor Sie den Betrieb aufnehmen.

15.11 bricht den Start auch ab, wenn der Schlüssel die falsche Länge hat. Bei ``app.cipher.algorithm=aes`` (der mitgelieferte Wert; jeder Wert außer ``blowfish``, ``des`` und ``rsa`` wählt ebenfalls AES) muss der Schlüssel 16, 24 oder 32 Byte lang sein. Der Fehler nennt ``app.cipher.key`` und seine Länge in Byte. Bis 15.9 startete |Fess| mit einem solchen Schlüssel, und Ver- und Entschlüsselung schlugen dann mit Fehlern wie ``Invalid AES key length`` fehl. Startet |Fess| aus diesem Grund nicht:

- Haben Sie einen Schlüssel gültiger Länge durch einen anderen ersetzt, setzen Sie den früheren Schlüssel wieder ein. Die gespeicherten Werte, die mit ``{cipher}`` beginnen, werden wieder lesbar.
- Gibt es keinen solchen Schlüssel (er ging verloren, oder |Fess| lief nie mit einem Schlüssel gültiger Länge), setzen Sie einen neuen Schlüssel aus 16, 24 oder 32 ASCII-Zeichen und geben Sie die verschlüsselten Werte neu ein (siehe die Beschreibung von ``app.cipher.key`` unter :ref:`upgrade-159-carried-over-config`).
- Kürzen Sie den alten Wert nicht und füllen Sie ihn nicht auf eine gültige Länge auf. Das ist ein anderer Schlüssel, der nicht lesen kann, was ein früherer Schlüssel gespeichert hat.

.. _upgrade-1510-carried-over-config:

Aus 15.9 übernommene Konfiguration
----------------------------------

Das ZIP-Verfahren in Schritt 3 kopiert die ``fess_config.properties`` aus der alten Installation, und ein Upgrade des RPM- oder DEB-Pakets behält eine von Ihnen geänderte ``/etc/fess/fess_config.properties``. 15.11 läuft dann mit den Werten von 15.9, auch bei Schlüsseln, deren mitgelieferter Wert sich in 15.11 geändert hat. Die folgenden Schlüssel der ``fess_config.properties`` haben in 15.11 einen anderen Wert als in 15.9.0.

.. list-table::
   :header-rows: 1

   * - Schlüssel
     - 15.9.0
     - 15.11
     - Auswirkung, wenn der Wert von 15.9 beibehalten wird
   * - ``crawler.failure.url.status.codes``
     - ``404,403,410,401``
     - ``404,403,410,401,5xx``
     - Eine Seite, die mit einem HTTP-Status 5xx antwortet, etwa 500, wird nicht als Fehler-URL aufgezeichnet (siehe „Fehler-URLs: HTTP 5xx und vermutete Zip-Bomben“ weiter unten). Ergänzen Sie ``5xx``. Eine Datei aus 15.8.0 enthält ``404,403,410``.
   * - ``crawler.metadata.content.excludes``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,X-FESS.*``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length``
     - Keine. 15.11 entfernt die Namen, die mit ``tk:``, ``X-TIKA:`` oder ``zip:`` beginnen, und fügt ``Content-Length`` dem Inhalt nicht hinzu, unabhängig davon, ob die Liste sie nennt (siehe „Metadatennamen“ und „``Content-Length`` wird dem Inhalt nicht mehr hinzugefügt“ weiter unten).
   * - ``crawler.document.html.pruned.tags``
     - ``noscript,script,style,header,footer,aside,nav,a[rel=nofollow]``
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
     - Mit dem Wert von 15.11 gehört der Inhalt eines ``<template>``-Elements nicht mehr zum indexierten Text einer HTML-Seite. Wird der Wert von 15.9 beibehalten, wird er wie bisher indexiert. Ergänzen Sie ``template``, um das neue Verhalten zu übernehmen; bereits indexierte Dokumente ändern sich erst, wenn sie erneut gecrawlt werden.
   * - ``query.collapse.inner.hits.name``
     - ``similar_docs``
     - ``collapsed_docs``
     - Die Antwortschlüssel bleiben ``similar_docs_*``. Das mitgelieferte Theme liest nur ``collapsed_docs_*``, sodass die Anzahl der zusammengefassten Dokumente nicht angezeigt wird. Ändern Sie den Wert in ``collapsed_docs``.
   * - ``online.help.name.sereq``
     - ``sereq``
     - ``esreq``
     - Das Hilfesymbol des Bildschirms „Anfrage an OpenSearch“ (``/admin/sereq/``) öffnet ``sereq-guide.html``, das nicht existiert. Verwenden Sie ``esreq``, den Namen der Anleitung dieses Bildschirms.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*passphrase|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - Ein Parameter wie ``client.proxyPassword`` oder ``client.secretKey`` wird unverschlüsselt gespeichert. Setzen Sie den Wert von 15.11 und speichern Sie die Einstellung mit dem Parameter erneut.
   * - ``index.export.exclude.fields``
     - ``cache,tag``
     - ``cache,tag,content_chunk_vector``
     - Die vom Job Index Exporter geschriebenen Dateien enthalten die Chunk-Vektoren (``content_chunk_vector``). Ergänzen Sie den Wert um ``content_chunk_vector``.

Nach 15.9 kamen in ``fess_config.properties`` außerdem die folgenden Schlüssel hinzu. 15.10 fügte ``api.search.similar``, ``api.search.similar.rate.limit.per.minute``, ``authentication.local.username.policy``, ``crawler.document.ocr.pdf.max.size``, ``crawler.metadata.content.image.includes``, ``crawler.progress.interval``, ``job.stop.processes.on.shutdown``, ``passkey.enabled``, ``passkey.origins``, ``passkey.rp.id``, ``passkey.rp.name``, ``password.changed.check.interval``, ``query.boost.fuzzy.cjk.enabled``, ``query.boost.fuzzy.digit.enabled``, ``search.result.link.schemes`` und ``thumbnail.fetch.other.host.enabled`` hinzu. Die von 15.11 hinzugefügten Schlüssel sind unter :ref:`upgrade-1511-carried-over-config` aufgeführt. In einer aus 15.9 übernommenen Datei fehlen sie alle, daher verwendet 15.11 für jeden von ihnen den mitgelieferten Wert und schreibt beim ersten Lesen des Schlüssels einmal pro Schlüssel eine Warnung. Die Warnung steht im Log des Prozesses, der den Schlüssel liest: ``fess.log`` für die Webanwendung und zum Beispiel ``fess-crawler.log`` für einen Crawl. Ein Schlüssel, den Ihre Konfiguration nicht verwendet (zum Beispiel ``passkey.rp.id``, ``passkey.origins`` und ``passkey.rp.name``, solange Passkeys deaktiviert sind), erzeugt keine Warnung. Die Funktion wird dadurch nicht beeinträchtigt; übernehmen Sie die Schlüssel aus der Datei von 15.11, um die Warnungen zu beenden.

.. _upgrade-1510-failure-url:

Fehler-URLs: HTTP 5xx und vermutete Zip-Bomben
----------------------------------------------

Bis 15.9 wurde eine Seite, die mit HTTP 500 antwortete, weder indexiert noch als Fehler-URL aufgezeichnet, weil der Standardwert von ``crawler.failure.url.status.codes`` ``404,403,410,401`` lautete. 15.10 ergänzt ``5xx``, das für alle Status von 500 bis 599 steht, sodass eine solche URL unter „Systeminformationen“ → „Fehler-URL“ angezeigt wird (siehe :doc:`../admin/failureurl-guide` und :doc:`../config/crawler-advanced`). Ein 503 wird aufgezeichnet, nachdem der Crawler die Wiederholungsversuche aufgegeben hat.

Eine aus 15.9 übernommene ``fess_config.properties`` enthält noch die alte Liste, und dann wird eine Seite, die mit HTTP 500 antwortet, weiterhin nicht aufgezeichnet. Ergänzen Sie ``5xx`` in der Liste oder vergleichen Sie die Datei mit der von 15.11, und starten Sie |Fess| neu. Eine Liste, die Sie selbst festgelegt haben, ändert das Upgrade nicht; ergänzen Sie ``5xx`` auch dort, wenn diese Seiten aufgezeichnet werden sollen. 15.9 und früher lesen jeden Eintrag der Liste als Zahl und können ``5xx`` nicht lesen; entfernen Sie den Eintrag daher, bevor Sie zurückrollen (siehe die Warnung unter :ref:`Rollback-Verfahren <upgrade-1510-rollback-5xx>`).

15.10 machte außerdem ein Dokument, das der Tika-Extraktor als vermutete Zip-Bombe ablehnte, zu einer Fehler-URL, die nicht indexiert wird. In 15.11 ist das nicht so: Mit den Standardeinstellungen wird ein solches Dokument mit den ersten 1.000.000 Zeichen seines Textes indexiert, oder ohne Inhalt, wenn diese keinen Text enthalten, es wird keine Fehler-URL aufgezeichnet, und eine Warnung wird in das Crawler-Log geschrieben. Mit ``crawler.ignore.zip.bomb.exception=false`` oder ``crawler.ignore.content.exception=false`` wird es als Fehler-URL aufgezeichnet und nicht indexiert. Der Extraktor hält ein Dokument für eine Zip-Bombe, wenn sein extrahierter Text länger als ``crawler.document.tika.max.uncompression.size`` (10.000.000 Zeichen) und zugleich mehr als ``crawler.document.tika.max.compression.ratio``-mal (2) so lang wie die Dateigröße in Byte ist. Die beiden Grenzen sind jetzt Schlüssel in ``fess_config.properties`` und keine Eigenschaften in ``crawler/extractor+tikaExtractor.xml``; siehe :ref:`upgrade-1511-crawl-limits`.

.. _upgrade-1510-robots-txt:

Request-rate und Visit-time in robots.txt
-----------------------------------------

Bis 15.9 wurden die Zeilen ``Request-rate`` und ``Visit-time`` einer robots.txt ignoriert. 15.11 beachtet sie, solange die robots.txt-Verarbeitung aktiv ist (``crawler.ignore.robots.txt`` ist ``false``, der Standard). Eine Website, die ``Request-rate`` angibt, wird nun getaktet: |Fess| wartet den Abstand, den die Rate ergibt (höchstens 60 Sekunden), bevor es die nächste URL dieses Origin abruft; der Crawl dieser Website kann dadurch länger dauern. Eine Website, die ``Visit-time`` angibt, wird nur in dieser Tageszeit (UTC) gecrawlt: Eine URL dieses Origin, die außerhalb des Fensters aus der Warteschlange genommen wird, wird übersprungen, im selben Crawl nicht erneut versucht und nicht als Fehler-URL erfasst. Ein Crawl-Job, der nie innerhalb des Fensters läuft, aktualisiert die Dokumente dieser Website nicht; mit der Standardeinstellung „Alte Dokumente löschen“ (``day.for.cleanup``, 3 Tage) laufen sie etwa 3 Tage nach dem letzten Crawl ab, der sie erreicht hat. Planen Sie den Crawl-Job innerhalb des Fensters. Es gibt keine Einstellung, die nur ``Request-rate`` oder nur ``Visit-time`` abschaltet; ``crawler.ignore.robots.txt=true`` schaltet die gesamte robots.txt-Verarbeitung ab. Einzelheiten finden Sie unter :doc:`../config/rate-limiting`.

.. _upgrade-1510-removed-pages-robots:

Entfernte Seiten und Robots-Direktiven
--------------------------------------

- Eine Seite, die bei einem erneuten Crawl ``410 Gone`` antwortet, wird aus dem Index entfernt, wie eine Seite, die ``404`` antwortet. Bis 15.9 blieb ihr Dokument im Index, bis es ablief („Alte Dokumente löschen“), und die URL wurde als Fehler-URL erfasst.
- Ein Dokument ohne Änderungsdatum (die Site sendet keinen ``Last-Modified``-Header) wird aus dem Index entfernt, wenn seine Seite bei einem erneuten Crawl ``404`` oder ``410`` antwortet. Bis 15.9 blieb ein solches Dokument auffindbar, bis es ablief. Dasselbe gilt jetzt, wenn die HEAD-Anfrage keine Entscheidung erlaubt, etwa wenn der Server darauf ``405`` antwortet.
- Eine Antwort ``404`` oder ``410``, die ein Dokument entfernt, wird nicht als Fehler-URL erfasst. Eine Antwort ``404`` oder ``410`` für eine URL ohne Dokument im Index wird weiterhin erfasst.

Diese drei Änderungen gelten für HTTP/HTTPS-URLs, solange „Letzte Änderung prüfen“ aktiviert ist (Standard; siehe :doc:`../admin/general-guide`).

- Ein Dokument, das kein HTML ist, etwa eine PDF- oder Office-Datei, wird nicht indexiert, wenn sein Antwort-Header ``X-Robots-Tag`` ``noindex`` oder ``none`` angibt. Bis 15.9 wurden nur HTML-Seiten geprüft. Eine früher indexierte Kopie wird beim Crawl nicht gelöscht; löschen Sie sie in der Verwaltungsoberfläche unter „Systeminformationen“ → „Suche“.
- Das Robots-Meta-Tag und der Header ``X-Robots-Tag`` werden Direktive für Direktive gelesen. Bis 15.9 wurde der Wert als Text nach ``none``, ``noindex`` und ``nofollow`` durchsucht: Eine Seite mit ``max-image-preview:none`` wurde nicht indexiert und ihren Links wurde nicht gefolgt, und eine Regel für einen anderen Crawler wie ``googlebot: noindex`` galt auch für |Fess|. Beides wird jetzt ignoriert.

``crawler.ignore.robots.tags=true`` oder ``config.ignore.robots.tags=true`` im „Konfigurationsparameter“ einer Crawl-Konfiguration schaltet beide Robots-Änderungen ab, wie bei HTML. Wie der Wert gelesen wird, beschreibt :doc:`../config/crawler-basic`.

.. _upgrade-1510-user-agent:

Vom Bildschirm „Allgemein“ gespeicherter User-Agent
---------------------------------------------------

Der Standard-User-Agent des Crawlers enthält die Version von |Fess| (``Mozilla/5.0 (compatible; Fess/<version>; +http://fess.codelibs.org/bot.html)``). Wenn Sie in 15.8 oder 15.9 in der Verwaltungsoberfläche „System“ → „Allgemein“ gespeichert haben, wurde die im Feld „User Agent“ angezeigte Zeichenfolge als ``crawling.user.agent`` in ``system.properties`` gespeichert, und ein gespeicherter Wert hat Vorrang vor dem Standardwert. Nach dem Upgrade meldet sich der Crawler deshalb weiterhin mit der Version, mit der die Einstellung gespeichert wurde, nicht mit 15.11.

Um den neuen Standardwert zu verwenden, löschen Sie die Zeile ``crawling.user.agent`` aus ``system.properties`` (``app/WEB-INF/conf/`` beim ZIP-Paket, ``/etc/fess/`` beim RPM/DEB-Paket), oder leeren Sie das Feld „User Agent“ des Bildschirms „Allgemein“ und speichern Sie ihn (ein leeres Feld entfernt den Schlüssel). Speichern Sie den Bildschirm, ohne das Feld zu leeren, wird der alte Wert erneut geschrieben. Das gilt überall dort, wo ``system.properties`` nach 15.11 übernommen wird, etwa bei den Verfahren für ZIP, RPM/DEB und Docker, wenn Sie die Datei behalten.

.. _upgrade-1510-link-schemes:

Schemata von Suchergebnis-Links
-------------------------------

15.11 legt die Schemata, die ein Suchergebnis-Link und eine ``/go/``-Weiterleitung verwenden dürfen, mit ``search.result.link.schemes`` in ``fess_config.properties`` fest. Der Standardwert entspricht den Schemata, die die mitgelieferte Suchoberfläche (das Theme ``bootstrap``) bis 15.9 in einer festen Liste zuließ.

::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

Ein Suchergebnis, dessen URL ein Schema hat, das nicht in der Liste steht, wird nicht zum Link. ``/go/`` antwortet für ein Dokument, dessen URL nach den Pfadzuordnungen für „Anzeige“ ein Schema hat, das nicht in der Liste steht, mit ``404`` (eine Warnung wird in ``fess.log`` geschrieben). Bis 15.9 leitete ``/go/`` auf ein eigenes Schema (etwa ``hammerspoon://``) weiter, das eine Pfadzuordnung für „Anzeige“ erzeugt hatte. Wenn Sie ein solches Schema verwenden, ergänzen Sie es ohne Doppelpunkt in ``search.result.link.schemes``. Führen Sie ``javascript``, ``data`` und ``vbscript`` nicht auf. Ein leerer Wert lässt kein Schema zu. Zum Format und zum Verhalten siehe :ref:`search-result-link-schemes`.

.. _upgrade-1510-session-index:

Der Index ``fess_config.session`` für Sitzungen
-----------------------------------------------

15.10 fügt einen optionalen Speicher hinzu, der die HTTP-Sitzungen in der Suchmaschine ablegt, sodass mehrere |Fess|-Knoten sie gemeinsam nutzen können. Er ist nur aktiv, wenn die Umgebungsvariable ``FESS_SESSION_STORE`` auf dem Knoten ``opensearch`` ist; ohne sie behält jeder Knoten seine Sitzungen wie bisher im Arbeitsspeicher (siehe :doc:`../config/session-store`).

Auch bei ausgeschaltetem Speicher legt |Fess| beim Start den Index ``fess_config.session`` an, falls er fehlt. 15.11 legt ihn außerhalb des Alias ``fess_config`` an, sodass der Alias wie in 15.9 26 Indizes hat. Ein von 15.10 angelegter Index bleibt im Alias, der dann 27 Indizes hat. In beiden Fällen ist der Index vom Backup-Export ausgenommen, sodass ``fess_config.bulk`` keinen Sitzungsdatensatz enthält, auch wenn Sitzungen gespeichert werden.

.. _upgrade-1510-passkey:

Der Index ``fess_user.passkey`` für Passkeys
--------------------------------------------

15.10 fügt die Anmeldung eines lokalen Benutzers mit einem Passkey (WebAuthn) hinzu. Sie ist standardmäßig deaktiviert; zu den Einstellungen siehe :doc:`../config/security-passkey`.

Auch bei deaktivierter Funktion legt |Fess| beim Start den neuen Index ``fess_user.passkey`` an, weil das Löschen, Anlegen und Umbenennen eines Benutzers sowie die Benutzerdetailseite der Verwaltungsoberfläche ihn verwenden. Darf |Fess| keine Indizes anlegen, legen Sie ``fess_user.passkey`` vor dem Upgrade aus ``fess_indices/fess_user.passkey.json`` und ``fess_indices/fess_user.passkey/passkey.json`` an (das Präfix ist ``index.user.index``, standardmäßig ``fess_user``). Der Index gehört nicht zum Alias ``fess_user``, daher sind Passkeys nicht in der Sicherung ``fess_user.bulk`` enthalten. Nach einer Wiederherstellung registrieren die Benutzer ihre Passkeys erneut.

.. _upgrade-1510-libraries:

Bibliotheken der Verwaltungsoberfläche und der Themes
-----------------------------------------------------

Die Verwaltungsoberfläche von 15.11 liefert Bootstrap, AdminLTE, jQuery, Popper, moment.js, die Datums- und Uhrzeitauswahl und die Formularvalidierung nicht mehr mit. Sie verwendet ein eigenes ``css/admin/admin.css`` und ``js/admin/admin.js`` (reines JavaScript) sowie Font Awesome 7 Free und folgt der Dunkel- oder Hell-Einstellung des Betriebssystems. An den Daten und Einstellungen ändert sich nichts. Haben Sie eine Seite der Verwaltungsoberfläche, eine Theme-Anpassung oder ein Skript hinzugefügt, die sich auf eine entfernte Bibliothek stützen, ändern Sie diese: ``$``, ``jQuery``, ``moment``, ``.modal()``, ``.tooltip()``, ``.daterangepicker()`` und ``.timepicker()`` sind auf Seiten der Verwaltungsoberfläche nicht definiert. Die Bootstrap-Attribute ``data-toggle`` (``modal``, ``collapse``, ``tab``), ``data-target`` und ``data-dismiss="modal"`` funktionieren weiterhin, ein Tooltip ist der ``title``-Text des Browsers, und eine Bootstrap-Klasse, die ``admin.css`` nicht definiert, hat keine Wirkung. Die Seite „Suchprotokoll“ übernimmt ihren Zeitraum aus zwei Datum-Uhrzeit-Feldern des Browsers; der an den Server gesendete Wert ist unverändert.

Ein Such-Theme erhält Bootstrap, Popper und Font Awesome nicht mehr aus dem Stammverzeichnis der Webanwendung. ``css/bootstrap.min.css``, ``css/font-awesome.min.css``, ``css/fonts/``, ``js/bootstrap.min.js`` und ``js/popper.min.js`` sind entfernt und liefern ``404``. Das mitgelieferte Theme ``standard`` bringt eigene Kopien unter ``themes/standard/assets/vendor/`` mit (Bootstrap 5.3.9, Popper 2.11.8, Font Awesome Free 7.3.1), ebenso die Themes des Repositorys ``fess-themes``, die Icons anzeigen. Font Awesome 7 behält die Icon-Namen der Versionen 5 und 6 und mit ``v4-shims.min.css`` auch die alten ``-o``-Namen (``fa fa-star-o``); ausgeliefert werden nur ``woff2``-Schriften.

Ein Theme, das weiterhin eine entfernte Datei verlinkt, verliert seine Stile, Skripte oder Icons. Das gilt auch für ein Theme, das Sie unter 15.9 selbst erstellt oder hochgeladen haben und wie im Upgrade-Verfahren beschrieben nach 15.11 kopieren (siehe :doc:`../dev/theme-development`):

- Für ein vom |Fess|-Projekt veröffentlichtes Theme installieren Sie einen Build für 15.11, der Font Awesome 7 enthält (``bin/fess-setup install theme <name>`` oder „System“ → „Theme“ → „Installieren“ mit der neuesten Version in der Liste).
- Für ein eigenes Theme kopieren Sie die Bibliotheken in das Theme (zum Beispiel unter ``assets/vendor/``) und verlinken sie in ``index.html`` als ``{{themePath}}/assets/vendor/...``.

.. _upgrade-1510-suggest-candidates:

Vorschlagskandidaten aus Dokumenten
-----------------------------------

15.10 fügt den Vorschlagskandidaten eine Folge benachbarter Substantive eines japanischen Dokuments hinzu (ein Kompositum wie ``新型コロナ`` oder ``健康診断``) und macht ein bedeutungsloses Fragment nicht mehr zum Kandidaten: ein Wort, das nur aus dem kleinen tsu und dem Langvokalzeichen besteht, ein Wort ohne Buchstaben oder Ziffer, eine flektierte Form eines Adjektivs wie ``なかっ`` sowie, in einem Dokument, dessen Sprache ``ja`` oder nicht festgelegt ist, einen einzelnen ASCII-Buchstaben, eine einzelne Ziffer oder ein einzelnes Hiragana- oder Katakana-Zeichen. Einzelheiten finden Sie unter :doc:`../admin/suggest-guide`.

Beim Upgrade ist nichts zu tun. Der von 15.9 erstellte Vorschlagsindex wird unverändert verwendet, bis der Job „Suggest Indexer“ das nächste Mal läuft (standardmäßig täglich um 12:00 Uhr; er kann auch unter [System > Scheduler] sofort gestartet werden). Der Job baut einen neuen Index mit den neuen Kandidaten auf und schaltet auf ihn um. Die Ausschlusswörter und die Elevate-Wörter werden wie bisher aus ihren Konfigurationen in den neuen Index registriert und bleiben so erhalten. Die Vorschlagsdaten müssen nicht gelöscht werden.

Um die Kandidaten von 15.9 zurückzuerhalten, fügen Sie die folgenden drei Optionen zu ``FESS_JAVA_OPTS`` hinzu, starten Sie |Fess| neu und führen Sie den Job „Suggest Indexer“ aus.

::

    -Dfess.suggest.compound.enabled=false -Dfess.suggest.fragment.filter.enabled=false -Dfess.suggest.fragment.inflection.enabled=false

``fess.suggest.fragment.inflection.enabled`` hängt nicht von ``fess.suggest.fragment.filter.enabled`` ab, daher bleiben die flektierten Formen ausgeschlossen, solange sie nicht ebenfalls gesetzt ist. Die Optionen werden von der Webanwendung, die die Kandidaten aus den Suchprotokollen hinzufügt, und vom Prozess des Jobs „Suggest Indexer“ verwendet; |Fess| gibt die Optionen ``-Dfess.suggest.*`` der Webanwendung an diesen Prozess weiter.

Weitere Verhaltensänderungen
----------------------------

- „Alle löschen“ in den Bildschirmen „Suche“ und „Crawling-Informationen“ der Verwaltungsoberfläche erfordert die Bearbeitungsrolle (``admin-searchlist``, ``admin-crawlinginfo``). Bis 15.9 war nur die Schaltfläche ausgeblendet: Anfragen von Benutzern, die nur eine Leserolle (eine Rolle mit der Endung ``-view``) hatten, wurden dennoch angenommen.
- Der Zieltext (``output``) eines Eintrags im Zuordnungswörterbuch ist erforderlich. Bis 15.9 nahmen die Verwaltungsoberfläche und die Admin-API einen Eintrag ohne ihn an und speicherten nichts.
- Bei der Suche trifft ein einzelnes Wort in doppelten Anführungszeichen (etwa ``"less"``) nur auf dieses Wort zu. Bis 15.9 erhielt ein Wort mit mindestens ``query.boost.fuzzy.min.length`` (Standardwert ``4``) Zeichen zusätzlich Bedingungen für unscharfe Treffer, sodass Dokumente mit ``fess`` auch auf ``"less"`` passten. Wörter ohne Anführungszeichen und Wörter mit angegebenem Feld (etwa ``content:"less"``) sind unverändert.
- Bei einer Suche wird der Wert eines Parameters ``fields.<name>`` (zum Beispiel ``fields.label=a"b``) als ein einzelner Wert in die Abfrage übernommen: |Fess| maskiert darin ``\`` und ``"``. Ein Client, der das Anführungszeichen selbst maskiert hatte (``fields.label=a\"b``), erhielt es bisher zurück, weil der Abfrageparser den Backslash entfernte; in 15.11 bleibt der Backslash als Zeichen des Werts erhalten, senden Sie also den unmaskierten Wert. Ein Wert wie ``x" OR label:"other`` ist ein einzelner Wert und kann keine Bedingung hinzufügen. Ein ``"`` ohne Gegenstück in der Suchabfrage ``q`` (zum Beispiel ``5" pipe``) führt nicht mehr zur Fehlerseite: Die Suche wird mit maskierten Anführungszeichen wiederholt. ``ex_q`` ist Abfragesyntax und wird nicht maskiert.
- Ein angemeldeter Benutzer wird anhand der Sitzung erkannt, nicht anhand eines ``userCode``-Parameters oder -Cookies, den die Anfrage mitbringt (zum Beispiel bei der Favoriten-API). Eine anonyme Anfrage verwendet weiterhin den ``userCode``-Parameter oder das Cookie, das sie mitbringt; ein Code, der zu einem angemeldeten Benutzer gehört, wird jedoch ignoriert, und der Client erhält eine eigene ID.
- ``suggest.popular.word.cache.expire`` wird in Sekunden gelesen, wie es ``fess_config.properties`` und :doc:`../config/properties` beschreiben. Bis 15.9 wurde der Wert als Minuten verwendet, sodass der Standardwert ``60`` beliebte Wörter 60 Minuten lang zwischenspeicherte; in 15.11 sind es 60 Sekunden. Um den längeren Cache beizubehalten, setzen Sie einen größeren Wert in Sekunden (``3600`` für 60 Minuten). Der Cache wird außerdem nach jedem Lauf des Suggest-Jobs geleert.
- Der Abruf eines Dokuments über seine Dokument-ID wendet jetzt wie eine Suche den Filter des virtuellen Hosts an. Bis 15.9 wendeten ``/api/v2/cache/{docId}``, die Weiterleitung ``/go/``, Vorschaubilder, die Favoriten-Endpunkte und die übrigen Abrufe über die Dokument-ID nur den Rollenfilter an und antworteten daher bei passenden Rollen auch für ein Dokument eines anderen virtuellen Hosts. In 15.11 gilt ein solches Dokument als nicht gefunden. Wie bei einer Suche wird ein Dokument ohne Wert für den virtuellen Host nicht zurückgegeben, wenn für die Anfrage ein virtueller Host bestimmt wird. Bei einer Anfrage ohne bestimmten virtuellen Host (Standard-Host) ändert sich nichts.
- Der Suggest-Job übernimmt keine Wörter mehr aus Dokumenten, die die Suche ausblendet. Ein Dokument ohne ``role``-Wert und ein Dokument mit einem Verweigerungseintrag (ein Wert, der mit ``role.search.denied.prefix`` (Standardwert ``D``) beginnt und auf den das Präfix eines Benutzers, einer Gruppe oder einer Rolle folgt, standardmäßig also ``D1``, ``D2`` oder ``DR``) werden übersprungen. Bis 15.9 wurden die Wörter solcher Dokumente allen Benutzern vorgeschlagen. Ein Dokument mit Erlaubnis- und Verweigerungseinträgen wird als Ganzes übersprungen, weil eine Suggest-Anfrage keine Verweigerung für einen einzelnen Benutzer ausdrücken kann. Suggest-Einträge, die bereits aus solchen Dokumenten entstanden sind, laufen über die übliche Bereinigung alter Suggest-Daten ab.
- Das Anmeldelimit unterscheidet im Benutzernamen nicht mehr zwischen Groß- und Kleinschreibung. Bis 15.9 wurden ``Admin`` und ``admin`` als verschiedene Benutzernamen gezählt, sodass auf verschiedene Schreibweisen verteilte Fehlversuche das Limit je Konto (5 Fehlversuche) nie erreichten. 15.11 zählt die Schreibweisen als dasselbe Konto, sowohl beim Anmeldeformular (``/login/``) als auch bei ``/api/v2/auth/login``.
- Der Aufruf von ``POST /login/changePassword`` ohne das alte Passwort lieferte bis 15.9 HTTP 500. 15.11 liefert einen Validierungsfehler, und das Passwort bleibt unverändert.
- Ein POST an ein Formular der Verwaltungsoberfläche ohne ``crudMode`` (zum Beispiel aus einem Skript) lieferte in 15.9 HTTP 500 (15.8 und früher liefern kein 500). 15.11 liefert einen Validierungsfehler.
- Das Löschen eines Plugins betrifft nur Dateien direkt im Plugin-Verzeichnis. Ein Name oder eine Version mit ``../`` löscht keine Datei außerhalb des Verzeichnisses mehr; stattdessen wird eine Warnung in ``fess.log`` geschrieben. Bis 15.9 konnte ein solcher Name Dateien außerhalb des Verzeichnisses löschen. Das Löschen läuft im Hintergrund, daher liefert ``DELETE /api/admin/plugin`` ``status`` ``0``, unabhängig davon, ob das Löschen gelingt. Prüfen Sie das Ergebnis in ``fess.log``.
- Wird das Passwort eines lokalen Benutzers geändert, werden die Rollen oder die Gruppen des Benutzers geändert oder wird der Benutzer gelöscht, enden die übrigen Anmeldesitzungen dieses Benutzers bei ihrer nächsten Prüfung (siehe unten). Bis 15.9 blieben die übrigen Sitzungen geöffnet; nur die Sitzung, die die Änderung vorgenommen hatte, wurde beendet (und nur bei einer Passwortänderung über ``/api/v2``); eine Änderung von Rollen oder Gruppen und ein Löschen beendeten keine Sitzung. Das gilt für eine Änderung durch den Benutzer und für eine Änderung durch einen Administrator (Benutzerverwaltungsseite und Admin-API). Jede Sitzung liest die Änderung höchstens einmal je ``password.changed.check.interval`` Sekunden aus dem Benutzerindex (Standard ``60``; siehe :doc:`security`), sodass die übrigen Sitzungen innerhalb dieser Zeit enden. Benutzer von LDAP und SSO werden nicht geprüft. Eine vor dem Upgrade begonnene Sitzung (nur bei persistierten oder replizierten Sitzungen; die Standardkonfiguration behält Sitzungen über einen Neustart nicht) endet, wenn das Passwort nach der Erstellung ihrer HTTP-Sitzung geändert wird; für ein vor dem Upgrade geändertes Passwort ist keine Änderungszeit gespeichert, daher bleibt eine solche Sitzung geöffnet. Das Feld ``password_changed_at`` wird beim Start zum Benutzerindex hinzugefügt, eine Neuindizierung ist daher nicht nötig.
- Bei der LDAP-Anmeldung werden Leerzeichen vor und nach dem eingegebenen Benutzernamen entfernt, bevor der Name verwendet wird. Bis 15.9 wurde der Name unverändert (zum Beispiel mit einem Leerzeichen davor) für die Benutzer-ID der Sitzung, das Audit-Protokoll und die Begrenzung der Anmeldeversuche verwendet und zählte dadurch als zweite Schreibweise desselben Kontos. Ebenso wurde das Kürzen durch ``ldap.max.username.length`` bis 15.9 nur auf den Bind angewendet, während der Benutzername, die Rollensuche, die Berechtigungsnamen und die Sitzung den ungekürzten Namen behielten. 15.11 verwendet für alle diese den gekürzten Namen (siehe :doc:`../config/ldap-integration`).
- Ein Passwort, das in UTF-8 länger als 72 Byte ist, wird beim Festlegen oder Ändern abgelehnt (Benutzerverwaltung, erzwungene Passwortänderung im Anmeldeformular, ``/api/v2/auth/password`` und Admin-API), unabhängig davon, was ``password.max.length`` (Standard ``100``) erlaubt. BCrypt liest nur die ersten 72 Byte; bis 15.9 wurde ein längeres Passwort daher akzeptiert und nur anhand seiner ersten 72 Byte geprüft: Jedes beliebige Ende führte zur Anmeldung. Zeichen außerhalb von ASCII belegen mehr als ein Byte (3 Byte bei den meisten japanischen, chinesischen und koreanischen Zeichen). Die Ablehnung lautet „Das Passwort darf höchstens 72 Bytes lang sein.“ (``errors.password_too_long``), und ``/api/v2/auth/password`` gibt diesen Schlüssel zusammen mit ``max_bytes`` als ``reason`` zurück. Bestehende Konten sind nicht betroffen: Die Anmeldung prüft die Länge nicht, daher funktioniert ein vor dem Upgrade festgelegtes Passwort mit mehr als 72 Byte weiterhin. Es wird aber nur anhand seiner ersten 72 Byte geprüft; ändern Sie es daher.
- Die Einträge in ``audit.log`` unterscheiden sich in 15.11 auf drei Arten von 15.9 (siehe :doc:`security`). ``ACCESS``-Einträge haben die neuen Felder ``method`` (HTTP-Methode) und ``id`` (der Anfrageparameter ``id``, falls vorhanden). Eine neue Aktion ``UPDATE_PASSWORD`` zeichnet eine Passwortänderung mit dem handelnden Benutzer (``user``) und dem Benutzer, dessen Passwort geändert wurde (``target``), auf. Anfragen an die Admin-REST-API, die die Prüfung des Zugriffstokens ablehnt, werden jetzt als ``ACCESS_DENIED`` aufgezeichnet. Prüfen Sie ein Programm, das ``audit.log`` auswertet, auf diese Änderungen.
- Ein Link auf einer anderen Website auf ``/logout/`` beendet die Sitzung nicht mehr. Ein Browser, der einem solchen Link folgt, meldet das im Header ``Sec-Fetch-Site`` (``cross-site``, oder ``same-site`` bei einem anderen Hostnamen derselben Site), und |Fess| beantwortet die Anfrage mit der Weiterleitung zur Anmeldeseite, ohne die Sitzung zu beenden und ohne einen Abmeldeeintrag zu schreiben. Eine eingetippte Adresse, ein Lesezeichen, ein Link innerhalb von |Fess| sowie die Abmeldung auf der Suchseite und in der Verwaltungsoberfläche bleiben unverändert. Ein Abmelde-Link, den ein eigenes Portal für |Fess| anbietet, funktioniert daher nicht mehr; Benutzer melden sich in |Fess| selbst ab. Browser senden den Header nur an HTTPS-Adressen und ``localhost``, daher bleibt ein über einfaches HTTP von einem anderen Host ausgeliefertes |Fess| unverändert.
- Eine veraltete Bearbeitung eines Benutzers wird abgelehnt. Das Bearbeitungsformular der Benutzerverwaltung trägt die Version des gespeicherten Benutzers, ebenso ``version_no`` im Body von ``PUT /api/admin/user/setting``. Wurde der Benutzer nach dem Lesen geändert (durch einen anderen Administrator, durch den Benutzer selbst oder durch das Löschen einer Rolle oder Gruppe des Benutzers), wird nichts geschrieben: Die Seite zeigt „Der Benutzer wurde von einer anderen Person geändert. Laden Sie ihn neu und versuchen Sie es erneut.“, und die Admin-API antwortet mit HTTP 400, ``status`` ``1`` und derselben Meldung. Bis 15.9 wurden das Formular und jede beliebige ``version_no`` der API über die Änderung hinweg gespeichert. Die Benutzerliste liefert die tatsächliche ``version_no`` jedes Benutzers, sodass ein mit ``GET /api/admin/user/settings`` oder ``GET /api/admin/user/setting/{id}`` gelesener Wert zurückgesendet werden kann. Lesen Sie den Benutzer nach einer Ablehnung erneut. Die Version ändert sich auch, wenn |Fess| selbst den Benutzer schreibt (eine Anmeldung, die das Passwort neu hasht, das Beenden der anderen Sitzungen des Benutzers beim Entfernen eines Passkeys, eine Passwortänderung); ein Client, der einen Benutzer liest und über einen solchen Schreibvorgang hinweg wartet, wird daher ebenfalls abgelehnt (:doc:`../api/admin/api-admin-user`).
- Zwei ``POST /api/v2/auth/password``-Anfragen desselben lokalen Benutzers mit demselben ``current_password``, die gleichzeitig eintreffen, sind nicht mehr beide erfolgreich. Das Passwort wird nur geschrieben, solange das gespeicherte noch das geprüfte ``current_password`` ist; die spätere Anfrage antwortet daher mit ``409`` (``conflict``) und ändert nichts. Der Client muss das aktuelle Passwort bestätigen und es erneut versuchen. Bis 15.9 antworteten beide mit ``200``, und der letzte Schreibvorgang gewann (:doc:`../api/api-auth`). Das gilt nur für lokale Benutzer: Das Passwort eines Benutzers, der sich über das Verzeichnis (LDAP) anmeldet, wird im Verzeichnis geändert, das aktuelle Passwort wird nicht mit einem lokalen Hash verglichen, und gleichzeitige Anfragen können weiterhin beide erfolgreich sein.
- Der Passwort-Hash-Algorithmus ist jetzt eine Komponente. Die ID in einem gespeicherten Wert ``{id}hash`` und in ``app.password.algorithm`` wird als DI-Komponente ``<id>PasswordEncoder`` aufgelöst (|Fess| registriert ``bcryptPasswordEncoder``), sodass ein Plugin einen anderen Algorithmus mit eigener Längenbegrenzung bereitstellen kann (siehe :ref:`webapp-plugin-password-encoder`). Solange ``app.password.algorithm`` den Wert ``bcrypt`` hat, ändert sich nichts. Nennt die Einstellung eine ID ohne Komponente (zum Beispiel nach dem Entfernen der Plugin-JAR), startet |Fess| trotzdem, und Benutzer, deren Hash eine andere ID hat, können sich weiterhin anmelden; Benutzer, deren Hash diese ID hat, können sich nicht anmelden, und das Festlegen eines Passworts schlägt mit einem Fehler fehl, der ``app.password.algorithm`` nennt. Eine Neuinstallation, deren ``index.user.initial_password`` länger ist, als der Algorithmus akzeptiert (72 Bytes bei BCrypt), startet nicht: Sie bricht vor dem Anlegen des Benutzerindex mit einer Meldung ab, die die Eigenschaft nennt. Eine Installation, in der der Benutzer ``admin`` bereits existiert, protokolliert nur eine Warnung.
- Neue Einstellung ``authentication.local.username.policy`` (Standard ``preserved``). |Fess| vergleicht die Namen lokaler Benutzer weiterhin genau wie eingegeben, wie in 15.9; ``Alice`` und ``alice`` sind also zwei Benutzer. Mit ``mapped`` wird das Anlegen oder Umbenennen eines lokalen Benutzers in der Benutzerverwaltung oder mit der Admin-API abgelehnt, wenn der Name bei Nichtbeachtung von Zeichenbreite, Groß-/Kleinschreibung und Unicode-Zusammensetzung mit dem Namen eines anderen Benutzers übereinstimmt oder eine andere Schreibweise eines Eintrags von ``authentication.admin.users`` ist. Anmeldung, Benutzer-IDs, gespeicherte Namen, Berechtigungen und indexierte Dokumente ändern sich nicht. Einzelheiten und Grenzen finden Sie unter :ref:`local-username-policy`.
- Skripte, Stylesheets und SVG-Dateien ab 1 KB werden standardmäßig mit gzip komprimiert gesendet; 15.9 komprimierte nichts. Seiten und JSON werden nicht komprimiert. ``tomcat.compression`` (``on`` oder ``off``) und ``tomcat.compression.mime`` (der Liste hinzugefügte Typen, durch Komma getrennt) in ``tomcat_config.properties`` steuern dies. Eine aus 15.9 übernommene ``tomcat_config.properties`` hat keinen der beiden Schlüssel, daher ist die Komprimierung aktiv. Setzen Sie ``tomcat.compression=off``, wenn ein Reverse-Proxy vor |Fess| die Antworten selbst komprimiert.
- Die Dateien des mitgelieferten Themes ``standard`` werden mit ``Cache-Control: no-cache`` und einem ``ETag`` gesendet, und ein Browser fragt mit ``If-None-Match`` erneut an und erhält ``304``, solange die Datei unverändert ist. Bis 15.9 trugen sie ``max-age=86400``, sodass ein Browser eine aktualisierte Datei bis zu 24 Stunden lang behielt.
- Eine Einstellung kann statt als ``-D``-Option als Umgebungsvariable angegeben werden: ``FESS_CONFIG_<KEY>`` für einen Schlüssel der ``fess_config.properties`` und ``FESS_SYSTEM_<KEY>`` für einen Schlüssel der ``system.properties`` (der Schlüssel in Großbuchstaben, jedes Zeichen außer Buchstaben und Ziffern durch ``_`` ersetzt; ``search_engine.password`` ist ``FESS_CONFIG_SEARCH_ENGINE_PASSWORD``). Eine ``-D``-Option mit einem Wert hat Vorrang vor der Variablen, und die Variable hat Vorrang vor der ``fess_config.properties``; ein Schlüssel, den die ``system.properties`` bereits enthält, wird nicht überschrieben. Eine Variable wird im Gegensatz zu einer ``-D``-Option nicht von ``ps`` oder ``docker top`` angezeigt, und die Systeminformationen maskieren ihren Wert. In 15.9.0 schrieb das Speichern des Bildschirms „Allgemein“ die Einstellungen von „Allgemein“ in ``system.properties``, auch Werte, die auf dem Standardwert standen, und ein dort gespeicherter Schlüssel hat Vorrang vor ``FESS_SYSTEM_<KEY>``. Nach dem Upgrade wirkt eine ``FESS_SYSTEM_*``-Variable deshalb für keinen Schlüssel, den ein Speichern des Bildschirms „Allgemein“ in 15.9.0 gespeichert hat, bis diese Zeile aus ``system.properties`` entfernt wird. Beim Speichern des Bildschirms „Allgemein“ schreibt 15.11 ein Feld nicht, das auf dem Wert aus ``-Dfess.system.<key>`` oder ``FESS_SYSTEM_<KEY>`` belassen wurde, sofern ``system.properties`` den Schlüssel noch nicht enthält; ein auf dem Bildschirm geänderter Wert wird gespeichert und hat von da an Vorrang.
- Wird ein Geheimnis (ein Passwort, ein API-Schlüssel oder ein geheimer Schlüssel) als Option ``-Dfess.config.<key>`` oder ``-Dfess.system.<key>`` angegeben, schreibt 15.11 beim Start eine Warnung in ``fess.log``, die den Schlüssel und die stattdessen zu verwendende Variable nennt, niemals den Wert.
- Die Umgebungsvariable ``FESS_SESSION_STORE=opensearch`` legt die HTTP-Sitzungen in der Suchmaschine ab, sodass mehrere Knoten sie gemeinsam nutzen. Sie ist standardmäßig aus (siehe :ref:`Der Index fess_config.session für Sitzungen <upgrade-1510-session-index>` und :doc:`../config/session-store`).
- ``PUT /api/admin/<name>/setting`` von 19 weiteren Admin-APIs (zum Beispiel ``webconfig``, ``fileconfig``, ``dataconfig``, ``role``, ``group``, ``labeltype``, ``pathmap`` und ``scheduler``; nicht ``tagtype``, ``general``, ``theme`` oder ``dict``) lehnt ein veraltetes ``version_no`` wie die oben genannte Benutzer-API mit HTTP 400 und ``status`` ``1`` ab. Bis 15.9 wurde der Wert nie verglichen, und die Listen lieferten ``-1``, sodass ein Skript, das ein konstantes ``version_no`` sendet, jetzt fehlschlägt: Senden Sie den Wert aus ``GET /api/admin/<name>/setting/{id}`` und lesen Sie die Einstellung nach einer Ablehnung erneut. Gleichzeitige Aktualisierungen derselben Einstellung werden ebenfalls abgelehnt: Von 5 gleichzeitig gesendeten ``PUT``-Anfragen mit demselben ``version_no`` wird 1 angewendet, und die anderen 4 erhalten HTTP 400 mit ``status`` ``1``. Senden Sie die Aktualisierung mit dem aktuellen ``version_no`` erneut.
- ``POST /api/admin/webconfig/setting``, ``/api/admin/fileconfig/setting`` und ``/api/admin/dataconfig/setting`` ohne ``permissions`` speichern ``{role}guest``. Bis 15.9 speicherten sie keine Berechtigung. ``PUT`` ohne ``permissions`` behält den gespeicherten Wert; in 15.9 ließ es das Feld leer.
- Das Anmeldeformular, das Formular zur Passwortänderung und die Passwortfelder der Benutzerverwaltung entfernen keine Leerzeichen mehr am Anfang und am Ende eines Passworts. Bis 15.9 taten sie es, während ``/api/v2/auth/login`` und die Admin-API es nicht taten, sodass ein über die API festgelegtes Passwort mit umgebenden Leerzeichen sich nicht über das Formular anmelden konnte. Jetzt übernehmen alle Zugänge das Passwort wie eingegeben. Ein Benutzer, bei dem die Leerzeichen beim Speichern des Passworts in 15.9 entfernt wurden, muss es ohne sie eingeben.
- Ein regulärer Ausdruck, der sich nicht kompilieren lässt, wird beim Speichern abgelehnt: die Include- und Exclude-Muster von Web- und Datei-Crawl-Konfigurationen, die Pfade eines Label-Typs und der reguläre Ausdruck einer Pfadzuordnung. Ein früher gespeicherter Wert bleibt bestehen und lässt sich unverändert nicht erneut speichern, bis er korrigiert ist. In 15.9 führt eine gespeicherte Pfadzuordnung mit ungültigem regulärem Ausdruck dazu, dass jede Suche keine Treffer liefert (``fess.log`` zeigt ``PatternSyntaxException`` von ``PathMapping``). 15.11 überspringt eine solche Zuordnung: Suchen liefern Treffer, die anderen Pfadzuordnungen gelten weiter, und ``fess.log`` erhält einmalig eine Warnung wie ``The regex of the path mapping "(" is not valid, so the mapping is skipped``. Korrigieren oder löschen Sie die Zuordnung.
- Das Label-Menü der Suchseite, die Label-Auswahl in den Formularen der Verwaltungsoberfläche und die Kennzeichnung gecrawlter Dokumente verwenden alle Label-Typen. Bis 15.9 wurden nur die ersten ``page.labeltype.max.fetch.size`` (1.000) Label-Typen gelesen, sodass ein Label-Typ darüber hinaus im Menü und in den Formularen fehlte und die Dokumente, die er kennzeichnen sollte, kein Label erhielten. Die Einstellung bestimmt jetzt nur noch die Seitengröße der Label-Typ-Liste in der Verwaltungsoberfläche. Bei mehr als 1.000 Label-Typen ist ``/api/v2/ui/config`` größer (etwa 45 Byte pro Label-Typ).
- Ein Berechtigungseintrag in Vollbreitenzeichen, etwa ``（deny）{user}name`` oder ``(deny)｛user｝name`` (wie eine japanische Tastatur sie eingibt), wird in den Berechtigungsfeldern der Verwaltungsoberfläche und von der Admin-API abgelehnt; die Meldung bittet um die Schreibweise in halber Breite wie ``(deny){user}name``. Bis 15.9 wurde er als Wert gespeichert, der auf niemanden zutrifft, oder verworfen, sodass ein Deny-Eintrag, der ein Dokument verbergen sollte, wirkungslos blieb. Der Name nach der Markierung wird nicht verändert, daher werden Rollennamen auf Japanisch oder mit Vollbreitenbuchstaben weiterhin akzeptiert.
- Ein Berechtigungseintrag mit einem unsichtbaren Zeichen (einem Leerzeichen der Breite null, einer Bytereihenfolge-Markierung oder einem Steuerzeichen) dort, wo das Präfix ``(allow)`` / ``(deny)`` oder der Name beginnt, etwa ``(deny)<U+200B>{user}name``, wird mit einer Meldung abgelehnt, die bittet, das Zeichen zu löschen. Ein solches Zeichen gelangt meist beim Einfügen zusammen mit dem Text hinein. Bis 15.9 wurde der Eintrag als Wert gespeichert, der auf niemanden zutrifft, oder verworfen. Ein solches Zeichen innerhalb eines Namens oder an dessen Ende wird nicht abgelehnt. Ein geschütztes Leerzeichen (U+00A0), ein Ziffernleerzeichen (U+2007) oder ein schmales geschütztes Leerzeichen (U+202F) zählt als Leerzeichen: Es wird am Anfang und am Ende eines Eintrags entfernt (bis 15.9 wurde es mit dem Eintrag gespeichert, der dann niemandem entsprach), ein Eintrag mit einem solchen Zeichen direkt nach dem Präfix ``(allow)`` / ``(deny)`` oder am Anfang des Namens, etwa ``(deny)<U+00A0>{user}name``, wird wie mit einem ASCII-Leerzeichen abgelehnt, und ein von 15.9 in dieser Form gespeicherter Wert bleibt bestehen, bis er korrigiert wird. Ein ``POST`` einer Crawl-Konfiguration über die Admin-API, dessen ``permissions`` nur solche Leerzeichen enthält, erhält ``{role}guest``, wie ein leerer Wert.
- Ein bereits angemeldeter Benutzer, der ``/login/`` öffnet, wird auf die Seite weitergeleitet, zu der eine Anmeldung führen würde: für einen Administrator das Dashboard, für einen Benutzer mit einer Administrationsrolle die erste Verwaltungsseite, die seine Rollen erlauben, und für alle anderen die Suchseite. Ein anonymer Besucher erhält weiterhin das Anmeldeformular. Um sich mit einem anderen Konto anzumelden, melden Sie sich zuerst ab. Ein Link auf einer anderen Website auf ``/logout/`` (siehe oben) behält die Sitzung und endet daher ebenfalls auf dieser Seite.
- Ein gespeicherter ``{bcrypt}``-Hash mit dem Präfix ``$2b$`` (bcrypt für Python und viele andere Systeme) oder ``$2y$`` (PHP, ``htpasswd -B``) wird jetzt wie ein ``$2a$``-Hash verifiziert. Bis 15.9 schlug die Anmeldung eines solchen Benutzers immer fehl. Neue Hashes werden weiterhin als ``$2a$`` geschrieben.
- Solange die Suchmaschine nicht erreichbar ist, antwortet die Verwaltungsoberfläche mit ``503`` (bis 15.9 mit 500), und das Anmeldeformular zeigt statt einer Fehlerseite einen Hinweis, dass die Suchmaschine nicht verfügbar ist. Auch ``/go/`` (der Link eines Suchergebnisses) antwortet mit ``503``, solange die Suchmaschine nicht verfügbar ist (bis 15.9 mit ``404``). Diese ``503``-Antworten enthalten ``Retry-After: 5``. Eine von der Suchmaschine zurückgesetzte Verbindung gilt ebenfalls als nicht verfügbar, sodass die Antwort ``503`` statt ``500`` lautet.
- ``engine.status`` von ``GET /api/v2/health`` ist ``YELLOW``, solange ein |Fess|-Index Schreibzugriffe ablehnt (er hat eine Schreibsperre); bis 15.9 war er ``GREEN``. Eine Schreibsperre auf einem Index, der nicht zu |Fess| gehört, wird ignoriert.
- Das SAML-Plugin (``fess-sso-saml``) von 15.11 verwendet saml4j statt java-saml. Eine ``saml.*``-Eigenschaft, die die alte Bibliothek hatte und die neue nicht verwendet, wie ``saml.security.digest_algorithm`` oder ``saml.sp.contact``, wird ignoriert; eine Warnung, die sie nennt, wird einmalig in ``fess.log`` geschrieben. Das OpenID-Connect-Plugin (``fess-sso-oidc``) von 15.11 verwendet standardmäßig PKCE (S256). Setzen Sie ``oic.pkce=false`` in ``system.properties`` für einen OpenID-Provider, der es ablehnt (siehe :doc:`../config/sso-oidc`).
- Mit ``entraid.use.ds=true`` (Standard) fügt das Entra-ID-Plugin (``fess-sso-entraid``) von 15.11 den lokalen Teil des Namens des angemeldeten Benutzers (``name`` von ``name@domain``) nur noch bei einem Mitgliedskonto des Mandanten (``userType`` ist in Microsoft Graph ``Member``) als benutzerbezogene Berechtigung hinzu. Bis 15.9 wurde er auch bei Gastkonten hinzugefügt. Ein Dokument, das ein Gast nur über diese Berechtigung finden konnte, erscheint für ihn nicht mehr; der vollständige Benutzername und die Objekt-ID bleiben Berechtigungen. Direkt nach der Anmeldung, bis Microsoft Graph geantwortet hat, hat auch ein Mitglied diese Berechtigung noch nicht. Unabhängig von ``entraid.use.ds`` teilt die Suchseite dem Benutzer mit, dass seine Gruppen- und Rollenberechtigungen nicht vollständig geladen werden konnten, wenn die Abfrage, ob das Konto ein Mitglied ist, fehlschlägt, bevor sie beantwortet wurde (siehe :doc:`../config/sso-entraid`).
- Das Entra-ID-Plugin (``fess-sso-entraid``) von 15.11 beendet die Anmeldesitzung bei der nächsten Anfrage, wenn Entra ID die Erneuerung der Token des Benutzers verweigert: Das Aktualisierungstoken wurde widerrufen, das Konto wurde deaktiviert, sein Passwort wurde zurückgesetzt, seine Anmeldung wurde blockiert, oder Entra ID verlangt aus einem Richtliniengrund wie bedingtem Zugriff oder einer Richtlinie zur Anmeldehäufigkeit eine erneute Anmeldung. Das gilt für die Suchseite, ``/api/v2`` und die Verwaltungsoberfläche gleichermaßen, und der Benutzer meldet sich erneut über Entra ID an. Bis 15.9 lief die Sitzung mit den Gruppen weiter, die sie bei der Anmeldung hatte. Die Erneuerung wird versucht, wenn das Zugriffstoken kurz vor dem Ablauf steht. Mit ``FESS_SESSION_STORE=opensearch`` wird eine Sitzung, die auf einem anderen Knoten als dem verwendet wird, der die Anmeldung verarbeitet hat, auf diesem Knoten nicht beendet (siehe :doc:`../config/sso-entraid`).
- Das OpenID-Connect-Plugin (``fess-sso-oidc``) und das SAML-Plugin (``fess-sso-saml``) von 15.11 lesen einen ``oic.*``- oder ``saml.*``-Schlüssel, den ``system.properties`` nicht enthält, aus der Option ``-Dfess.system.<key>`` und aus der Umgebungsvariable ``FESS_SYSTEM_<KEY>``. Bis 15.9 ignorierten die Plugins einen solchen Wert bei den meisten dieser Schlüssel. Prüfen Sie vor dem Upgrade die JVM-Optionen und die Umgebung des Servers auf ``oic.*``- und ``saml.*``-Werte, die Sie nicht verwenden wollen, insbesondere ``oic.pkce``, ``oic.jwks.uri``, ``saml.idp.x509cert*`` und ``saml.security.*``. Eine Option, die keinen ``saml.*``-Schlüssel benennt, lässt nun jede SAML-Anmeldung fehlschlagen, und eine leere Option wie ``-Dfess.system.oic.token.server.url=`` ersetzt bei nicht gesetzter Variable den Standardwert durch einen leeren Wert. Ein in ``system.properties`` gespeicherter Wert hat weiterhin Vorrang. Einzelheiten finden Sie unter :doc:`../config/sso-oidc` und :doc:`../config/sso-saml`.
- Das SPNEGO-Plugin (``fess-sso-spnego``) von 15.11 liest einen ``spnego.*``-Schlüssel, den ``system.properties`` nicht enthält, aus der Option ``-Dfess.system.<key>`` und der Umgebungsvariable ``FESS_SYSTEM_<KEY>``. Bis 15.9 hat das Plugin einen solchen Wert ignoriert. Prüfen Sie vor dem Upgrade die JVM-Optionen und die Umgebung des Servers auf ``spnego.*``-Werte, die Sie nicht verwenden wollen, insbesondere ``spnego.allow.localhost`` und ``spnego.allow.unsecure.basic``. Ein in ``system.properties`` gespeicherter Wert hat weiterhin Vorrang. Einzelheiten finden Sie unter :doc:`../config/sso-spnego`.
- Mit dem SPNEGO-Plugin (``fess-sso-spnego``) von 15.11 benötigt eine Basic-Anmeldung zusätzlich ein Service-Ticket für den Principal des Servers. In Active Directory benötigt das Konto des Server-Principals einen Dienstprinzipalnamen, und ein Benutzer aus einer anderen Realm benötigt eine Vertrauensstellung, die zur Realm des Servers führt. Eine aus diesem Grund abgelehnte Anmeldung wird wie ein falsches Passwort mit 401 beantwortet; der Grund wird in ``logs/server_0.log`` (ZIP-Distribution) als ``Basic Auth refused: ...`` protokolliert. Einzelheiten finden Sie unter :doc:`../config/sso-spnego`.
- Ein Aufruf der Admin-API legt keine HTTP-Sitzung mehr an: Für einen Aufruf mit gültigem oder ungültigem Zugriffstoken, auch für einen mit HTTP 401 abgelehnten, wird kein ``JSESSIONID``-Cookie gesetzt. Bis 15.9 legte jeder solche Aufruf eine Sitzung an. Eine Anmeldung über ``/api/v2/auth/login`` legt ihre Sitzung weiterhin an.
- Hat eine Anfrage keinen ``Accept-Language``-Header, ist die Meldung einer Ablehnung durch die API auf Englisch, auch wenn das Standard-Locale des Servers eine andere Sprache ist; der Fehlercode ändert sich nicht. Bis 15.9 folgte die Meldung dem Standard-Locale des Servers. Senden Sie ``Accept-Language``, um die Meldung in einer anderen Sprache zu erhalten.
- Eine Anfrage mit ``Accept-Language`` ``zh-Hans`` erhält vereinfachtes Chinesisch, und eine mit ``Accept-Language`` ``zh-Hant``, ``zh-HK`` oder ``zh-MO`` erhält traditionelles Chinesisch. Bis 15.9 fielen diese auf Englisch zurück.
- Eine HTML-Seite, die ISO-8859-1 deklariert, wird als ``windows-1252`` dekodiert, sodass Zeichen im Bereich 0x80-0x9F wie typografische Anführungszeichen und das Euro-Zeichen indexiert statt verworfen werden. Ein vor dem Upgrade gecrawltes Dokument behält seinen alten Text, bis es erneut gecrawlt wird.
- Die Bildschirme der Web- und Datei-Authentifizierung zeigen das gespeicherte Passwort nie an: Das Feld ist leer, und wird es leer gespeichert, bleibt das gespeicherte Passwort erhalten. Ein ``PUT`` der Admin-API ``webauth`` oder ``fileauth`` ohne Passwort wird mit HTTP 400 abgelehnt, wenn sich das gespeicherte Passwort nicht entschlüsseln lässt.
- Die Rollenauswahl des Benutzerformulars auf dem Bildschirm der Benutzerverwaltung listet jede Rolle auf. Bis 15.9 wurden nur die ersten 1.000 Rollen angeboten.
- Die Verwaltungsoberfläche für Zugriffstoken zeigt das Token als Maske fester Länge statt seines Werts. Kopieren Sie den Wert von der Seite, statt ihn abzulesen.
- Beim Herunterfahren von |Fess| werden jetzt auch die Prozesse der laufenden Jobs beendet (Crawler, Suggest Indexer, Thumbnail-Generator, Chunk-Vektor-Indexer und Python-Jobs). Bis 15.9 wurden sie nicht beendet: Nach einem ``SIGTERM`` an den |Fess|-Prozess crawlte ein laufender Crawler zum Beispiel weiter. Ein so abgebrochener Job wird nicht abgeschlossen; führen Sie ihn erneut aus. Sollen die Prozesse weiterlaufen, setzen Sie ``job.stop.processes.on.shutdown=false`` in ``fess_config.properties``. Die Einstellung kann sie nicht am Laufen halten, wenn das, was |Fess| stoppt, auch sie beendet, etwa die systemd-Unit der DEB-/RPM-Pakete oder das Stoppen eines Containers.

.. _upgrade-1510-experimental:

Experimentelle Funktionen
---------------------------

Ab 15.10 sind einige Funktionen als experimentell gekennzeichnet (siehe :doc:`../config/experimental-features`): die Anmeldung mit Passkey (WebAuthn), der OpenSearch-Sitzungsspeicher, die API für ähnliche Dokumente, Benutzer-Tags, Rank Fusion in der Suchmaschine, die semantische Suche, das Content-Chunking und der KI-Suchmodus.

Benutzer-Tags, Rank Fusion in der Suchmaschine, die semantische Suche, das Content-Chunking und den KI-Suchmodus gab es bereits in früheren Versionen; die Kennzeichnung selbst ändert weder ihr Verhalten noch ihre Einstellungen. |Fess| schreibt beim Start für jede aktivierte experimentelle Funktion eine Warnung in ``fess.log``.

Seit 15.11 ist Rank Fusion in der Suchmaschine nicht mehr experimentell, und die Einstellung der semantischen Suche hat sich geändert (siehe :ref:`upgrade-1511-rank-fusion-mode`).

.. _upgrade-1510-new-api:

In 15.10 hinzugefügte APIs
--------------------------

15.10 fügt die folgenden APIs hinzu. Die Änderungen an OpenAPI sind reine Ergänzungen, bestehende Clients funktionieren daher unverändert weiter.

- ``GET /api/v2/documents/{docId}/similar``: listet Dokumente mit demselben Inhalt auf (:doc:`../api/api-similar`). Aufrufe werden durch ``api.search.similar.rate.limit.per.minute`` begrenzt (Standard ``30``). Verfügbar ist sie mit ``api.search.similar=true`` (standardmäßig deaktiviert); ``features.similar_documents`` von ``GET /api/v2/ui/config`` gibt darüber Auskunft.
- ``theme_settings`` in ``GET /api/v2/ui/config``: der Inhalt der „Theme-Einstellungen“ unter System > Allgemein in der Verwaltungsoberfläche (:doc:`../api/api-uiconfig`).
- ``GET /api/admin/crawlinginfo/progress``: der Fortschritt jeder laufenden Crawl-Konfiguration (:doc:`../api/admin/api-admin-crawlinginfo`).
- ``mime_type``, ``http_status_code`` und ``content_length`` in ``/api/admin/failureurl``: Informationen zur Antwort der Fehler-URL (:doc:`../api/admin/api-admin-failureurl`).
- ``/api/v2/auth/passkey``: Anmeldung mit einem Passkey (WebAuthn) sowie Registrieren, Auflisten und Löschen von Passkeys. Standardmäßig deaktiviert; solange sie deaktiviert ist, antwortet jeder Endpunkt mit ``404`` (:doc:`../config/security-passkey`).
- ``result_link_schemes`` und ``features.passkey_enabled`` in ``GET /api/v2/ui/config``: die Schemata, auf die ein Suchergebnis verlinken darf, und ob Passkeys verfügbar sind (:doc:`../api/api-uiconfig`).

.. _upgrade-1510-implicit-fuzzy:

Implizite unscharfe Suche nutzt den analysierten Begriff
--------------------------------------------------------

Zu einem einfachen Suchbegriff ohne ``~`` fügt |Fess| mit geringem Gewicht eine implizite unscharfe Bedingung hinzu, wenn der Begriff mindestens ``query.boost.fuzzy.min.length`` Zeichen lang ist (Standardwert ``4``; siehe den Hinweis in :doc:`../user/search-fuzzy`). Bis 15.9 verglich diese Bedingung den eingegebenen Text unverändert mit den Begriffen im Index, die in analysierter Form (unter anderem in Kleinbuchstaben) gespeichert sind. Ein Begriff mit Großbuchstaben oder ein Wort in gestemmter Form wurde daher als weiter vom indexierten Begriff entfernt gemessen, als er tatsächlich ist, und führte kaum zu Treffern.

15.11 analysiert den eingegebenen Text vor dem Vergleich mit dem Such-Analyzer. Schreibweisenunterschiede, die bis 15.9 nicht zu einem Treffer führten, treffen jetzt. Dagegen erhält ein Suchbegriff mit einer Ziffer, etwa eine Bestellnummer, eine Modellnummer oder eine Ticket-ID (zum Beispiel ``ZQFZ15`` oder ``zqfz15``), überhaupt keine implizite unscharfe Bedingung mehr. Ein Begriff mit Ziffer ist meist ein Bezeichner, und eine unscharfe Übereinstimmung würde auch einen ähnlich geschriebenen Bezeichner (etwa ``ZQFZ14``) treffen. Das ist eine Änderung gegenüber 15.9: Dort traf ein nur aus Kleinbuchstaben und Ziffern eingegebener Bezeichner (etwa ``zqfz15``) auf ähnliche Bezeichner, in 15.11 trifft er nur noch sich selbst. Ein Bezeichner nur aus Buchstaben (etwa ``ABCE`` zu ``ABCD``) kann weiterhin auf einen ähnlich geschriebenen Bezeichner treffen. Ein Dokument, das den eingegebenen Begriff selbst enthält, steht in der Regel weiter oben, aber auch ein Dokument, das nur den ähnlichen Bezeichner enthält, kommt zu den Ergebnissen hinzu.

Um das bei einem Bezeichner nur aus Buchstaben zu vermeiden, gehen Sie auf eine der folgenden Arten vor.

- Setzen Sie den Begriff in doppelte Anführungszeichen (``"ABCD"``). Ein einzelnes Wort in Anführungszeichen wird als Phrase behandelt und trifft nur auf dieses Wort (siehe „Weitere Verhaltensänderungen“ oben).
- Um die implizite unscharfe Bedingung für alle Suchen zu entfernen, setzen Sie ``query.boost.fuzzy.min.length=-1`` in ``fess_config.properties`` und starten Sie |Fess| neu.

Soll die implizite unscharfe Bedingung auch für Begriffe mit einer Ziffer gelten (ein Bezeichner trifft dann wieder auf ähnlich geschriebene Bezeichner), setzen Sie ``query.boost.fuzzy.digit.enabled`` auf ``true`` (Standardwert ``false``). Die oben genannten Maßnahmen gelten dann auch für solche Bezeichner.

Für Text mit Han-, Hiragana-, Katakana- oder Hangul-Zeichen wird standardmäßig keine implizite unscharfe Bedingung hinzugefügt: Der mitgelieferte ``standard_analyzer`` zerlegt ihn in Token aus zwei Zeichen, für die die Fuzziness ``AUTO`` keine Änderung erlaubt. Auch die Bedingung in 15.9 traf bei einem Tippfehler in solchem Text nicht, daher ändern sich die Ergebnisse normalerweise nicht. Wenn Sie für ``title`` und ``content`` einen Analyzer verwenden, der solche Token nicht erzeugt (zum Beispiel einen morphologischen Analyzer), setzen Sie ``query.boost.fuzzy.cjk.enabled`` auf ``true`` (Standardwert ``false``), damit die Bedingung auch für solchen Text gilt.

.. _upgrade-1510-tika:

Apache Tika 4 und ``tika.xml``
------------------------------

15.9.0 verwendete Apache Tika 3.3.2, 15.11 verwendet Apache Tika 4.3.0.
Tika 4 hat keine XML-Konfigurationsdatei. |Fess| 15.11 baut den Tika-Parser deshalb im Code auf und liest ``tika.xml`` nicht mehr.
Die ZIP- und RPM/DEB-Pakete sowie die Docker-Images von 15.11 enthalten die Datei nicht.

Einstellungen, die Sie in ``tika.xml`` vorgenommen haben, etwa ``parser-exclude``, werden nicht mehr angewendet: Ein dort ausgeschlossener Parser läuft wieder.
Liegt im Konfigurationsverzeichnis noch eine ``tika.xml`` aus einer früheren Version, ignoriert |Fess| sie und schreibt beim Start eine Warnung in ``fess.log``. Löschen Sie die Datei, wenn sie nach dem Upgrade noch vorhanden ist.

- ZIP-Paket: Im ZIP von 15.9 und früher liegt die Datei unter ``app/WEB-INF/classes/tika.xml``. Die Startwarnung von 15.11 prüft sowohl ``app/WEB-INF/classes`` als auch ``app/WEB-INF/conf``. Löschen Sie die Datei von Hand.
- RPM/DEB-Paket: Die Datei ist ``/etc/fess/tika.xml``; das Upgrade entfernt sie, wenn Sie sie nicht bearbeitet haben. Haben Sie sie bearbeitet, behält das Upgrade Ihre Kopie als ``/etc/fess/tika.xml.rpmsave`` (RPM) oder ``/etc/fess/tika.xml.dpkg-bak`` (DEB). |Fess| liest diese Kopien nicht und warnt auch nicht davor. Löschen Sie sie, wenn Sie sie nicht mehr brauchen. Wenn Sie auf das alte Paket zurückrollen, wird die alte ``tika.xml`` wieder installiert.

.. _upgrade-1510-tika-metadata:

Metadatennamen
--------------

Tika 4 hat viele Metadatennamen umbenannt. So heißt ``pdf:charsPerPage`` jetzt ``pdf:chars-per-page``, ``access_permission:*`` jetzt ``access-permission:*`` und ``Message:*`` jetzt ``message:*``.
Namen, die der ``LegacyKeyMigrationFilter`` von Tika kennt, setzt |Fess| auf die Namen von Tika 3 zurück. Ein Eintrag in ``crawler.metadata.name.mapping``, der einen dieser Namen verwendet, funktioniert daher weiter.
Einen Namen, den der Filter nicht umsetzt, gibt |Fess| mit dem Namen von Tika 4 weiter. So heißt ``protected`` einer Excel-Datei jetzt ``msoffice:excel:protected-worksheet``. Verwendet ein Eintrag in ``crawler.metadata.name.mapping`` einen solchen Namen, ändern Sie ihn auf den Namen von Tika 4.

Metadaten, die Tika 4 neu hinzufügt, werden wie alle anderen Metadaten behandelt: Sie werden zum Inhalt hinzugefügt, sofern ``crawler.metadata.content.excludes`` ihren Namen nicht erfasst.

Die Ausnahme sind Namen, die mit ``tk:``, ``X-TIKA:`` oder ``zip:`` beginnen und die Tika für die interne Verwaltung nutzt (``X-TIKA:Parsed-By`` von Tika 3 heißt jetzt ``tk:parsed-by``). |Fess| entfernt sie, bevor sie das Dokument erreichen. Sie werden nicht auf die Namen von Tika 3 zurückgesetzt und auch nicht zum Inhalt hinzugefügt, unabhängig davon, ob ``crawler.metadata.content.excludes`` sie aufführt. Wenn Sie Namen wie ``X-TIKA:*`` oder ``tk:*`` in ``crawler.metadata.name.mapping`` zuordnen oder in einem Skript verwenden, erhalten Sie diese Werte nicht mehr.

Metadaten von Bildern im Inhalt
-------------------------------

Bis 15.9 wurden alle Metadaten einer Bilddatei (PNG, JPEG, TIFF, GIF, BMP usw.) dem Inhalt hinzugefügt, sodass der Inhalt eines Bildes eine Liste von Werten zu Pixeln, Farbprofil und Kameraeinstellungen war.
In 15.11 werden dem Inhalt eines Dokuments mit dem MIME-Typ ``image/*`` nur die Metadaten hinzugefügt, deren Name zu ``crawler.metadata.content.image.includes`` passt. Standardmäßig sind das Titel, Beschreibung, Urheber, Schlüsselwörter, Kommentare, Copyright und Ortsnamen aus EXIF, XMP und IPTC, die Eigenschaften des Windows-Explorers und die Textblöcke einer PNG-Datei.
Die übrigen Metadaten werden weiterhin extrahiert und können daher in ``crawler.metadata.name.mapping`` und in Skripten verwendet werden. ``crawler.metadata.content.excludes`` gilt auch für die Namen, auf die die Liste passt.

Der Inhalt eines Bildes, das vor dem Upgrade indexiert wurde, ändert sich erst, wenn das Bild erneut gecrawlt wird. Bei aktiviertem „Letzte Änderung prüfen“ (:doc:`../admin/general-guide`; Standard) überspringt ein erneutes Crawlen ein unverändertes Bild, sodass der Inhalt bleibt, wie er war. Um ihn zu aktualisieren, deaktivieren Sie „Letzte Änderung prüfen“ für einen Crawl, oder löschen Sie die Dokumente aus dem Index und crawlen Sie erneut.

Tesseract- und PDF-Properties-Dateien einer Crawl-Konfiguration
---------------------------------------------------------------

Wenn eine Crawl-Konfiguration ``config.tika.tesseract.config`` oder ``config.tika.pdf.config`` setzt, prüfen Sie die Properties-Dateien, da Tika 4 einige Eigenschaften umbenannt oder entfernt hat.
Für jeden Schlüssel, den |Fess| nicht anwenden kann, schreibt es eine Warnung in ``fess-crawler.log`` und ignoriert den Schlüssel.

- ``timeoutSeconds`` der Tesseract-Datei heißt jetzt ``timeoutMillis``. |Fess| wandelt ``timeoutSeconds`` in ``timeoutMillis`` um (Wert mal 1000); schreiben Sie künftig aber ``timeoutMillis`` in Millisekunden. ``crawler.document.ocr.timeout`` bleibt in Sekunden.
- Eigenschaften der PDF-Datei wie ``ocrStrategy``, ``ocrDPI``, ``ocrImageType``, ``ocrImageFormatName``, ``ocrImageQuality``, ``ocrRenderingStrategy``, ``accessChecker`` und ``renderer`` wurden aus ``PDFParserConfig`` von Tika 4 entfernt. |Fess| ignoriert sie und schreibt eine Warnung in ``fess-crawler.log``. OCR bei PDFs folgt dann dem Standard von Tika 4: automatisch, das heißt, Seiten mit wenig Text werden per OCR verarbeitet, wenn ``tesseract`` verfügbar und OCR in |Fess| aktiviert ist.
- Den Ort von ``tesseract`` können Sie nicht mehr in ``tika.xml`` festlegen, und ``tesseractPath``, ``tessdataPath`` und ``imageMagickPath`` in der Tesseract-Datei haben keine Wirkung. ``tesseract`` (und ImageMagick, falls Sie es verwenden) muss im ``PATH`` des Crawler-Prozesses gefunden werden.

Erkennung der Zeichenkodierung
------------------------------

Die Namen der Zeichenkodierung, die Tika 4 für Textdateien meldet, können von 15.9 abweichen. So meldet Tika 4 Shift_JIS als ``windows-31j``, ISO-8859-1 als ``windows-1252`` und EUC-JP als ``x-eucJP-Open``.

``Content-Length`` wird dem Inhalt nicht mehr hinzugefügt
---------------------------------------------------------

15.8.0 und 15.9.0 haben den Wert des Metadatums ``Content-Length`` dem Inhalt eines Dokuments hinzugefügt. Bei einer Nur-Text-Datei war der Wert ``0``, sodass der indexierte Inhalt mit einem Leerzeichen und ``0`` endete.
15.11 fügt ``Content-Length`` dem Inhalt nicht hinzu, unabhängig davon, ob ``crawler.metadata.content.excludes`` es aufführt. Der Wert wird weiterhin extrahiert und kann daher in ``crawler.metadata.name.mapping`` und in Skripten verwendet werden.
Der Inhalt eines Dokuments, das vor dem Upgrade indexiert wurde, ändert sich erst, wenn das Dokument erneut gecrawlt wird. Wie bei Bildern (siehe „Metadaten von Bildern im Inhalt“ weiter oben) überspringt ein erneutes Crawlen ein unverändertes Dokument; deaktivieren Sie daher „Letzte Änderung prüfen“ für einen Crawl, oder löschen Sie die Dokumente und crawlen Sie erneut.

Ratenbegrenzung des Anmeldeformulars
------------------------------------

In 15.9 galten die Grenzen von ``theme.api.login.rate.limit.*`` nur für ``/api/v2/auth/login``, nicht für das Anmeldeformular der Anmeldeseite (``/login/``).
In 15.11 verwendet das Anmeldeformular dieselben Grenzen und dieselben Zähler. Erreichen fehlgeschlagene Anmeldungen von derselben IP-Adresse 10 pro Minute oder wird das Passwort desselben Benutzernamens 5-mal von derselben IP-Adresse abgelehnt, werden Anmeldungen von dieser IP-Adresse bzw. von dieser Kombination aus IP-Adresse und Benutzername für ``theme.api.login.lockout.seconds`` (standardmäßig 900 Sekunden) abgelehnt.
Beim Zählen der Anmeldungen wird die Groß- und Kleinschreibung des Benutzernamens nicht beachtet; ``alice`` und ``Alice`` von derselben IP-Adresse teilen sich also einen Zähler. Der Benutzername, der für die Authentifizierung verwendet und in die Protokolle geschrieben wird, bleibt so, wie er eingegeben wurde.
Während der Sperre führt auch das richtige Passwort nicht zur Anmeldung, und die Seite zeigt dieselbe Meldung wie bei einem falschen Passwort. Eine erfolgreiche Anmeldung gibt den Platz zurück, den der Versuch verbraucht hat.
Berücksichtigen Sie die Grenze bei Skripten, die ein falsches Passwort senden können, und bei Umgebungen, in denen viele Benutzer eine IP-Adresse teilen.

Fügt ein Reverse-Proxy ``X-Forwarded-For`` als eigene Header-Zeile hinzu (zum Beispiel ``option forwardfor`` von HAProxy), liest 15.11 alle Zeilen und verwendet die erste Adresse von rechts, die kein vertrauenswürdiger Proxy ist, als Client-IP (siehe :doc:`../config/rate-limiting`). Bis 15.9 wurde nur die erste Zeile gelesen, also die vom Client gesendete, sodass ein Client die Adresse wählen konnte, die die Ratenbegrenzung verwendete.

(deny) im Berechtigungsfeld einer Crawl-Konfiguration
-----------------------------------------------------

Wenn Sie im Berechtigungsfeld einer Crawl-Konfiguration oder einer ähnlichen Einstellung ``(deny)`` gefolgt von einem Leerzeichen schreiben, etwa ``(deny) {user}name``, hat 15.9 dies nicht als Verweigerung gespeichert, sondern den Text mit dem Leerzeichen unverändert. Wurde eine solche Konfiguration in der Verwaltungsoberfläche geöffnet und gespeichert, wurde daraus eine Erlaubnis (``{user}name``).
15.11 wandelt einen solchen Eintrag nicht um. Die Verwaltungsoberfläche und die Admin-API lehnen einen Berechtigungseintrag mit einem Leerzeichen nach ``(deny)`` oder ``(allow)`` oder vor ``{user}``, ``{group}`` oder ``{role}`` ab und melden einen Fehler am Berechtigungsfeld. Schreiben Sie den Eintrag ohne Leerzeichen, als ``(deny){user}name`` oder ``(allow){user}name``. Eine ``(deny)``-Zeile ohne ``{user}``, ``{group}`` oder ``{role}`` wird nicht gespeichert.

Eine in 15.9 oder früher gespeicherte Einstellung wird nicht automatisch repariert, und die Verwaltungsoberfläche zeigt den Eintrag so an, wie er gespeichert wurde, mit einem führenden Leerzeichen. Unverändert gespeichert, wird er mit dem obigen Fehler abgelehnt. Prüfen Sie das Berechtigungsfeld jeder Crawl-Konfiguration, die ``(deny)`` verwendet, geben Sie jede solche Zeile in der Form ``(deny){user}name`` (oder ``(allow){user}name``) erneut ein, speichern Sie sie und crawlen Sie erneut.

Steuerzeichen in audit.log
--------------------------

Im LTSV-Format wird jedes Steuerzeichen sowie die Unicode-Zeilentrenner NEL, LS und PS in einem Feld durch ein Leerzeichen ersetzt (ein Tabulator durch einen Unterstrich), sodass ein eingegebener Benutzername keinen zweiten Datensatz beginnen kann. 15.9 ersetzte nur CR und LF.

Rollen von Dateien aus ACLs
---------------------------

Beim Crawling eines lokalen Dateisystems (``file:``-URLs), dessen Dateien ACLs haben (etwa NTFS), und mit ``file.role.from.file`` auf dem Standardwert ``true`` machte 15.9 jeden ACL-Eintrag einer Datei zu einer Rolle, die das Dokument lesen darf, unabhängig von Typ und Berechtigungen des Eintrags. Ein Benutzer, dem das Lesen verweigert wurde oder der nur Schreibzugriff erhielt, wurde dadurch zum Leser des indexierten Dokuments.

15.11 prüft Typ und Berechtigungen jedes Eintrags:

- Ein ALLOW-Eintrag, der das Lesen von Daten (``READ_DATA``) einschließt, gibt dem Benutzer oder der Gruppe wie bisher die Rolle.
- Ein DENY-Eintrag, der ``READ_DATA`` einschließt, ergibt eine verweigerte Rolle: die Rolle mit vorangestelltem ``role.search.denied.prefix`` (Standardwert ``D``), demselben Präfix, das SMB-Crawls verwenden. Die Suche blendet das Dokument für diesen Benutzer oder diese Gruppe aus.
- AUDIT- und ALARM-Einträge sowie Einträge ohne ``READ_DATA`` werden ignoriert.

Auf einem Dateisystem mit POSIX-Berechtigungen erhielten bis 15.10 der Eigentümer und die Gruppe einer Datei eine Rolle, unabhängig davon, ob sie die Datei lesen konnten. 15.11 gibt dem Eigentümer nur mit der Leseberechtigung des Eigentümers eine Rolle und der Gruppe nur mit der Leseberechtigung der Gruppe. Die Berechtigung für andere ergibt wie bisher keine Rolle.

Ein Dokument behält die Rollen, mit denen es indexiert wurde, bis es erneut gecrawlt wird. Um die neuen Regeln auf vorhandene Dokumente anzuwenden, führen Sie den Dateicrawl erneut aus. Ein differenzieller Crawl ruft jede Datei, deren Rollen sich ändern, erneut ab; „Letzte Änderung prüfen“ kann daher aktiviert bleiben.

LDAP: Organisationseinheiten für Rollen und verschachtelte Gruppen
------------------------------------------------------------------

Wenn |Fess| die Berechtigungen eines LDAP-/Active-Directory-Benutzers auflöst (siehe :doc:`../config/ldap-integration`), entscheidet der DN eines Gruppeneintrags, ob er eine Rolle (Berechtigungspräfix ``role.search.role.prefix``, Standardwert ``R``) oder eine Gruppe (``role.search.group.prefix``, Standardwert ``2``) ist. Bis 15.9 war ein Eintrag eine Rolle, wenn sein DN irgendwo den Text ``ou=role`` enthielt; auch ein Eintrag unter ``OU=Roles-Requests`` oder ``OU=RoleOwners`` war daher eine Rolle.

15.11 zerlegt den DN und behandelt einen Eintrag nur dann als Rolle, wenn eine seiner ``ou``-Komponenten genau ``Role`` oder ``Roles`` lautet (ohne Beachtung der Groß- und Kleinschreibung). Jeder andere Eintrag ist eine Gruppe, ebenso ein Eintrag, dessen DN sich nicht zerlegen lässt.

Die Einträge unter einer OU wie ``OU=Roles-Requests`` erhalten daher den Berechtigungsnamen einer Gruppe statt den einer Rolle (``2name`` statt ``Rname``), und Dokumente, deren Berechtigungen den alten Namen enthalten, treffen für die Benutzer dieser Gruppen nicht mehr zu. Haben Sie sich auf eine solche OU verlassen, verschieben Sie die Einträge nach ``OU=Role`` oder ``OU=Roles`` oder aktualisieren Sie die Berechtigungseinstellungen, die die alten Namen verwenden, und crawlen (oder indexieren) Sie erneut.

Ist ``ldap.group.filter`` gesetzt (standardmäßig ist er leer), sucht |Fess| mit diesem Filter die Gruppen, die die Gruppen des Benutzers enthalten (verschachtelte Gruppen). Bis 15.9 wurden die DNs der Gruppen des Benutzers ohne Maskierung in diesen Filter eingesetzt. Ein DN mit einem maskierten Zeichen, etwa dem Komma in ``CN=Sales\, EMEA,...``, passte nicht, sodass die verschachtelten Gruppen einer solchen Gruppe ohne Fehlermeldung fehlten, und ein DN mit für LDAP-Filter besonderen Zeichen veränderte den Filter. 15.11 maskiert die DNs (RFC 4515). Die verschachtelten Gruppen solcher Gruppen werden nun gefunden, sodass die betroffenen Benutzer auch die Berechtigungen dieser Gruppen erhalten.

Rollen in Anfragen ohne Cipher
------------------------------

|Fess| kann die Rollen eines Benutzers aus einem Anfrageparameter, einem Header oder einem Cookie lesen, wenn die Komponente ``roleQueryHelper`` in ``fess.xml`` ``parameterKey``, ``headerKey`` oder ``cookieKey`` setzt. Jeder Wert gilt als verschlüsselt, solange ``encryptedParameterValue``, ``encryptedHeaderValue`` oder ``encryptedCookieValue`` nicht auf ``false`` steht (alle drei haben den Standardwert ``true``).

Bis 15.9 wurde ein Wert, der verschlüsselt sein sollte, als Klartext gelesen, wenn kein ``cipher`` gesetzt war; jeder Client konnte daher eine Rollenliste senden. 15.11 ignoriert einen solchen Wert und schreibt nach dem Start einmalig eine Warnung in ``fess.log``. Ein Wert, dessen Flag ``false`` ist, wird weiterhin unverändert gelesen, und mit gesetztem ``cipher`` wird ein Wert weiterhin entschlüsselt.

Setzt Ihr ``roleQueryHelper`` einen der Schlüssel ohne ``cipher``, setzen Sie einen ``cipher`` und senden Sie verschlüsselte Werte, oder setzen Sie das Flag für unverschlüsselt gesendete Werte auf ``false``. In der mitgelieferten ``fess.xml`` sind diese Einstellungen auskommentiert, sodass eine Standardinstallation nicht betroffen ist.

Änderungen für Plugin-Entwickler
--------------------------------

Die folgenden Änderungen betreffen Plugins, die Klassen von ``fess-crawler`` verwenden. Erstellen Sie ein solches Plugin für 15.11 neu (siehe :ref:`upgrade-plugin-versions`).

- ``ExtractData`` implementiert die Tika-Schnittstellen (``TikaCoreProperties``, ``HttpHeaders`` usw.) nicht mehr. Die String-Konstanten ``CONTENT_TYPE`` und ``CONTENT_ENCODING`` deklariert ``ExtractData`` selbst. ``RESOURCE_NAME_KEY`` ist weiterhin ``"resourceName"``.
- ``TikaExtractor.setTikaConfig`` und die Komponente ``tikaConfig`` in ``fess.xml`` wurden entfernt.
- Bei der Protokollebene ``debug`` übergibt ``CrawlJob`` dem Crawler nicht mehr ``-Dorg.apache.tika.service.error.warn=true``, weil Tika 4 diese Eigenschaft nicht liest.

Das ``WEB-INF/lib`` von 15.11 enthält außerdem die folgenden Bibliotheken nicht mehr, die 15.9 noch auslieferte. Die Tika-3-Module hatten sie eingebunden; die Tika-4-Module, die 15.11 verwendet, hängen nicht von ihnen ab. Keine Klasse der 15.11-WAR verweist auf sie.

- Entfernt wurden JAXB (``jakarta.xml.bind-api``, ``jaxb-core``, ``jaxb-runtime``, ``txw2`` und ``istack-commons-runtime``), ``jempbox``, ``xmpbox`` und ``juniversalchardet``. ``jakarta.activation-api`` und ``angus-activation`` sind weiterhin enthalten.
- Verwendet Ihr Plugin Klassen dieser Bibliotheken, nehmen Sie die Bibliotheken in die Plugin-JAR auf (zum Beispiel mit dem Maven Shade Plugin). Ein Plugin kann sich auf Klassen verlassen, die die WAR bereitstellt, aber nicht auf Klassen eines anderen Plugins, und die 15.11-WAR stellt diese nicht mehr bereit. Klassen in ``WEB-INF/lib`` werden vor denen in ``WEB-INF/plugin`` aufgelöst, daher entstehen keine Duplikate, wenn Sie eine Bibliothek aufnehmen, die die WAR nicht enthält.
- Ob ein Plugin betroffen ist, prüfen Sie, indem Sie nachsehen, ob die benötigten Klassen in den JARs des ``WEB-INF/lib`` von 15.11 enthalten sind. Ein Codepfad, der eine entfernte Klasse verwendet, schlägt zur Laufzeit fehl, zum Beispiel mit ``NoClassDefFoundError``; Codepfade, die diese Klassen nicht verwenden, sind nicht betroffen.

Ein Plugin oder eine Anpassung, die ``PasswordHashHelper`` erweitert, muss angepasst werden. Die öffentlichen Konstanten ``BCRYPT_PREFIX`` und ``BCRYPT_MAX_PASSWORD_BYTES`` sowie die geschützten Member ``getEncoders``, ``ID_BCRYPT``, ``parseBcryptCost``, ``resolveBcryptCost`` und ``getDummyBcryptHash`` wurden entfernt. Die BCrypt-Besonderheiten sind in ``BcryptPasswordEncoder`` (mit ``MAX_PASSWORD_BYTES``) aufgegangen, und das innere Interface ``PasswordEncoder`` ist jetzt das öffentliche ``org.codelibs.fess.crypto.password.PasswordEncoder`` (siehe :ref:`webapp-plugin-password-encoder`).

Für 15.9 gebaute Plugins
------------------------

Für 15.9.0 gebaute Plugins ließen sich mit der 15.10-WAR-Datei ohne Neubau installieren, starten und für das Crawling verwenden. Das ist das Ergebnis einer Prüfung, keine Kompatibilitätsgarantie, und ein Plugin, das Klassen von ``fess-crawler`` verwendet, muss weiterhin neu gebaut werden, wie unter „Änderungen für Plugin-Entwickler“ beschrieben.

Ersetzen Sie die Plugins trotzdem durch die Versionen von 15.11 (siehe :ref:`upgrade-plugin-versions`). ``bin/fess-setup check`` meldet eine Plugin-JAR von 15.9.0 als FAIL („für ein anderes Release gebaut“) und verweist auf ``upgrade plugins``.

Behalten Sie insbesondere nicht die 15.9.0-JARs von ``fess-storage-s3`` und ``fess-storage-gcs``. Diese Plugins von 15.9.0 geben keinen Fehler zurück, wenn das Auflisten des Speichers fehlschlägt. Ist der Speicher nicht erreichbar, sind die Zugangsdaten falsch oder existiert der Bucket nicht, antwortet ``/api/admin/storage/list`` der Admin-API daher weiterhin mit einer erfolgreichen, leeren Liste, ``{"items":[],"status":0}``. Die Plugins von 15.11 lösen den Fehler als Ausnahme aus, und 15.11 macht daraus eine Fehlerantwort. Bleiben die alten JARs installiert, greift diese Verbesserung von 15.11 nicht.

Upgrade von 15.8 auf 15.11
==========================

Wenn Sie von 15.8 aktualisieren, sind die folgenden Änderungen nicht abwärtskompatibel. Wenn Sie von
15.7 oder früher aktualisieren, gelten sie ebenfalls für Sie: Lesen Sie alle Abschnitte von
„Entfernung des eingebetteten OpenSearch“ bis „Neue Felder und Kana-Normalisierung auf einen
vorhandenen Dokumentindex anwenden“ (das eingebettete OpenSearch, die Skript-Engine, die S3- und
SSO-Plugins, der Job Index Exporter und so weiter) und danach „Migrationsaufgaben je nach Funktion“
am Ende dieser Seite.

Entfernung des eingebetteten OpenSearch
---------------------------------------

Bis 15.8 startete |Fess| einen OpenSearch-Knoten in der eigenen JVM, wenn ``bin/fess`` ohne
gesetzte ``SEARCH_ENGINE_HTTP_URL`` aufgerufen wurde. Diese Konfiguration entfällt in 15.11: Die
Suchmaschine ist immer ein eigener Server.

``bin/fess.in.sh`` setzt jetzt standardmäßig ``SEARCH_ENGINE_HTTP_URL=http://localhost:9200``.
Ist kein OpenSearch erreichbar, startet |Fess| nicht. ``bin/fess-setup install opensearch``
richtet einen ein (nur Linux und Windows; für macOS gibt es keine offizielle
OpenSearch-Distribution, verwenden Sie dort Homebrew oder Docker).

|Fess| benötigt außerdem einen ``FESS_DICTIONARY_PATH``, der mit ``configsync.config_path`` in der
``opensearch.yml`` dieses OpenSearch übereinstimmt; ohne ihn kann |Fess| seine Indizes nicht
anlegen. Das ``bin/fess.in.sh`` von 15.11 (unter Windows ``bin\fess.in.bat``) setzt ihn selbst, wenn
``opensearch/`` im |Fess|-Verzeichnis genau ein von ``bin/fess-setup install opensearch``
installiertes OpenSearch enthält. Für jedes andere OpenSearch setzen Sie ihn wie in
:doc:`install-linux` oder :doc:`install-windows` beschrieben.

Ebenfalls entfallen:

- das Verzeichnis ``es/`` (``es/modules``, ``es/plugins`` und ``es/data``)
- ``-Dfess.es.dir`` und ``SEARCH_ENGINE_HOME``
- ``bin/module.xml`` und ``bin/plugin.xml``
- die Rückfalloptionen auf die alten ``elasticsearch.*``-Konfigurationsschlüssel

Eine ältere Version als OpenSearch 3 verhindert nun ebenfalls den Start, während 15.8 nur einen
Fehler protokollierte und fortfuhr. Diese Versionen implementieren die ``_shard_doc``-Sortierung
nicht, auf die alle Operationen über vollständige Ergebnismengen angewiesen sind, und über HTTP
hängt eine solche Anfrage, statt fehlzuschlagen.

.. warning::

   Indexdaten aus einer eingebetteten Installation lassen sich nicht übernehmen. Richten Sie
   einen neuen externen OpenSearch-Server ein, übertragen Sie die Einstellungen über die
   Sicherungsseite der Verwaltungsoberfläche und crawlen Sie erneut. Die Sicherung umfasst
   Crawl-Einstellungen, Benutzer und Protokolle, **nicht** die gecrawlten Dokumente.

.. note::

   Zwei Dinge sind zu beachten, wenn Sie eine 15.8-Sicherung auf dem neuen 15.11-Server
   wiederherstellen:

   - Jobs werden nur wiederhergestellt, wenn sie neuer sind als die auf dem Server. Die mitgelieferten
     Jobs, die Sie unter 15.8 nie bearbeitet haben, behalten daher ihre JavaScript-Fassung aus 15.11.
     Ein Job, den Sie unter 15.8 bearbeitet oder angelegt haben, kommt mit der gespeicherten
     Skript-Engine zurück, bei einem mitgelieferten Job ist das ``groovy``, und ohne das Plugin
     ``fess-script-groovy`` schlägt er mit ``groovy is not found`` fehl. Installieren Sie das Plugin
     oder stellen Sie solche Jobs auf JavaScript um; beides beschreibt :ref:`upgrade-159-script-engine`.
   - Passwörter und Geheimnisse, die in den Einstellungen der Web-Authentifizierung, der
     Crawl-Konfiguration und der Datenspeicher-Konfiguration gespeichert sind, werden mit
     ``app.cipher.key`` verschlüsselt. Setzen Sie in der ``fess_config.properties`` des neuen
     Servers den Wert der alten Installation, wie unter :ref:`upgrade-159-carried-over-config`
     beschrieben; andernfalls lassen sie sich nicht entschlüsseln.

Playwright-Crawler wird als Plugin ausgeliefert
-----------------------------------------------

Der Playwright-Crawler und die Node.js-Programmdateien, die er ausführt, sind nicht mehr Teil
der Distribution. In ``fess-15.8.0.zip`` (457,1 MiB) belegte das Playwright-Treiberpaket mit den
Node.js-Programmdateien 204,3 MiB.

Wenn eine Crawl-Konfiguration den Playwright-Client benennt, etwa mit
``client.crawlerClients=playwright:http://.*`` in ihren Konfigurationsparametern, installieren
Sie sowohl das Plugin als auch Node.js. Das Plugin lässt sich auch über die Seite
„System“ → „Plugin“ in der Verwaltungsoberfläche installieren. ``bin/fess.in.sh`` findet Node.js
und setzt ``PLAYWRIGHT_NODEJS_PATH``.

::

    $ bin/fess-setup install plugin fess-crawler-playwright
    $ bin/fess-setup install nodejs

Ohne das Plugin wird eine solche Konfiguration trotzdem gecrawlt, allerdings mit dem normalen
HTTP-Client, sodass Text, der erst durch JavaScript entsteht, nicht indexiert wird. Der Crawl-Job
endet dennoch erfolgreich, und es wird keine Fehler-URL erfasst. Bei jedem Crawl
protokolliert ``fess-crawler.log`` pro Crawl-Konfiguration eine Warnung, die das Plugin und die
beiden obigen Befehle nennt.

Das Plugin ``fess-thumbnail-playwright``, das mit Playwright Thumbnails von HTML-Seiten erzeugt,
läuft ebenfalls auf Node.js. Wenn Sie es verwenden, installieren Sie Node.js mit
``bin/fess-setup install nodejs``; dieselbe Installation dient beiden Plugins.

Wenn Sie weder den Playwright-Crawler noch das Plugin ``fess-thumbnail-playwright`` verwenden, ist
nichts zu tun.

Google Cloud Storage wird als Plugin ausgeliefert
-------------------------------------------------

Das Google-Cloud-Storage-SDK ist nicht mehr Teil der Distribution; ``gcs://``-Crawls und der
Speichertyp ``gcs`` kommen jetzt aus dem Plugin ``fess-storage-gcs``. Installieren Sie es über
die Seite „System“ → „Plugin“ in der Verwaltungsoberfläche oder mit dem folgenden Befehl.

::

    $ bin/fess-setup install plugin fess-storage-gcs

``gcs`` ist auch aus dem ausgelieferten ``crawler.file.protocols`` verschwunden, das nun
``file,smb,smb1,ftp`` lautet; das Plugin fügt es bei der Installation wieder hinzu. Bis dahin
wird eine Datei-Crawl-Konfiguration, deren Pfad mit ``gcs:`` beginnt, als Warnung
protokolliert und liefert nichts. Eine aktualisierte Installation behält ihr eigenes
``crawler.file.protocols``, der Pfad wird also weiterhin akzeptiert, aber kein Crawler-Client
verarbeitet ihn; in einer neuen Installation ist ``gcs:`` kein konfiguriertes Protokoll,
sodass die Verwaltungsoberfläche das Speichern des Pfades ablehnt und ein früher
gespeicherter Pfad als lokaler Dateipfad gelesen wird. Auch die Speicherseite protokolliert
eine Warnung und zeigt den Fehler mit dem Namen des zu installierenden Plugins an, wo sie
vorher nur eine leere Dateiliste anzeigte.

Ohne Google Cloud Storage ist nichts zu tun. Amazon S3 und S3-kompatible Speicher
sind auf dieselbe Weise als Plugin ausgeliefert; siehe den nächsten Abschnitt.

Amazon S3 wird als Plugin ausgeliefert
--------------------------------------

Das AWS-SDK ist nicht mehr Teil der Distribution; ``s3://``-Crawls und die Speichertypen
``s3`` und ``s3_compat`` kommen jetzt aus dem Plugin ``fess-storage-s3``. Installieren Sie es
über die Seite „System“ → „Plugin“ in der Verwaltungsoberfläche oder mit dem folgenden
Befehl.

::

    $ bin/fess-setup install plugin fess-storage-s3

``s3`` ist auch aus dem ausgelieferten ``crawler.file.protocols`` verschwunden, das nun
``file,smb,smb1,ftp`` lautet; das Plugin fügt es bei der Installation wieder hinzu.
``storage.type`` hat weiterhin den Standardwert ``auto``, der ohne gesetzten Endpunkt zu S3
aufgelöst wird; die Speicherseite in der Verwaltungsoberfläche funktioniert daher erst
nach der Installation des Plugins, auch wenn Sie ``s3`` nie selbst angegeben haben. Ihre
``storage.*``-Werte bleiben erhalten, weil sie in ``WEB-INF/conf/system.properties`` liegen,
und ein vorhandenes ``crawler.file.protocols`` wird durch das Upgrade ebenfalls nicht ersetzt.

Ohne Amazon S3 oder S3-kompatible Speicher ist nichts zu tun.

Die SSO-Authentifizierung wird als Plugins ausgeliefert
-------------------------------------------------------

Keiner der vier SSO-Authentifikatoren ist mehr Teil der Distribution; jeder Wert von
``sso.type`` kommt jetzt aus einem eigenen Plugin, das auch die benötigte
Identitätsbibliothek mitbringt: ``saml`` aus ``fess-sso-saml``, ``spnego`` aus
``fess-sso-spnego``, ``entraid`` (und das alte ``aad``) aus ``fess-sso-entraid`` und ``oic``
aus ``fess-sso-oidc``. Beachten Sie das letzte Paar: das Plugin heißt ``fess-sso-oidc``,
während der Wert von ``sso.type`` weiterhin ``oic`` lautet; das ist die einzige Stelle, an der
sich beide unterscheiden. Installieren Sie das benötigte Plugin über die Seite
„System“ → „Plugin“ in der Verwaltungsoberfläche oder mit dem folgenden Befehl.

::

    $ bin/fess-setup install plugin fess-sso-saml

Ihre Einstellungen bleiben erhalten, weil ``sso.type`` und die Schlüssel ``saml.*``,
``spnego.*``, ``entraid.*``, ``aad.*`` und ``oic.*`` in ``WEB-INF/conf/system.properties``
liegen. Auch „System“ → „Allgemein“ in der Verwaltungsoberfläche bietet weiterhin alle vier Typen
an und zeigt weiterhin deren Einstellungen, weil ein Plugin keine JSP bereitstellen kann; auf
dieser Seite weist also nichts auf ein fehlendes Plugin hin.

Bis das Plugin installiert ist, wird eine Anfrage an ``/sso/`` zur Anmeldeseite
zurückgeleitet, die die fehlgeschlagene SSO-Anmeldung meldet, und niemand kann sich über SSO
anmelden. 15.11 protokolliert in ``fess.log`` eine Warnung mit dem Namen der gesuchten
Komponente und des Plugins, das sie bereitstellt, wo bis 15.8 auf keiner Protokollebene etwas
ausgegeben wurde.

Das ``oic``-Plugin ist strenger als der Authentifikator von 15.8. ``oic.token.server.url`` muss
HTTPS verwenden (``http`` nur für ``localhost``, ``127.x.x.x`` und ``::1``), die Claims ``aud``
und ``exp`` des ID-Tokens werden geprüft, und ``iss`` wird geprüft, wenn der neue Schlüssel
``oic.issuer`` gesetzt ist. Einzelheiten finden Sie unter :doc:`../config/sso-oidc`.

In 15.8 konnte für ``oic.token.server.url`` eine ``http``-URL mit beliebigem Host angegeben werden. In 15.11 wird ``http`` zu einem Docker-Compose-Servicenamen (z. B. ``http://keycloak:8080/...``) oder einem internen Hostnamen abgelehnt, auch wenn dieser auf denselben Rechner zeigt. Die Anmeldung schlägt dann fehl, und ``fess.log`` enthält eine Warnung, die mit ``Failed to process the OpenID Connect callback: oic.token.server.url must be https`` beginnt. Stellen Sie den Token-Endpunkt vor dem Update auf eine HTTPS-URL um.

Setzen Sie außerdem ``oic.issuer`` auf den ``issuer``-Wert aus dem Discovery-Dokument des OP. Ohne diesen Wert wird ``iss`` nicht geprüft, und bei der ersten Anmeldung nach dem Start wird eine Warnung protokolliert. Das Setzen von ``oic.issuer`` lockert die HTTPS-Regel nicht.

15.11 prüft außerdem den ``nonce`` des ID-Tokens. Mit jeder Autorisierungsanfrage wird ein ``nonce`` gesendet, und die Anmeldung wird abgelehnt, wenn das ID-Token keinen ``nonce``-Claim mit demselben Wert enthält. OpenID Connect Core verlangt, dass der OP den ``nonce`` zurückgibt; ein OP, der das nicht tut, kann jedoch nicht mehr für die Anmeldung verwendet werden, und es gibt keine Einstellung, die diese Prüfung abschaltet. Stellen Sie vor dem Update sicher, dass der verwendete OP den ``nonce``-Claim zurückgibt. Eine Anmeldung, die vor dem Update des Plugins begonnen wurde, schlägt einmal fehl; wiederholen Sie sie.

Ohne SSO ist nichts zu tun, also wenn ``sso.type`` den Wert ``none`` hat oder nicht gesetzt ist.

.. _upgrade-159-script-engine:

Die eingebaute Skript-Engine wechselt von Groovy zu JavaScript
--------------------------------------------------------------

Bis 15.8 war die eingebaute Skript-Engine Groovy, und ``job.default.script`` hatte den
Standardwert ``groovy``. In 15.11 ist die eingebaute Engine JavaScript und der Standardwert
``javascript``. Groovy ist nicht mehr fest eingebaut, sondern wird vom Plugin
``fess-script-groovy`` bereitgestellt, das installiert sein muss, damit der ``scriptType``
``groovy`` aufgelöst werden kann.

Ein Upgrade ändert die mit einer Einstellung gespeicherte Engine nicht, und eine vor 15.9
gespeicherte Einstellung ohne Engine gilt als ``groovy``. Ohne das Plugin funktioniert Folgendes
nicht mehr:

- Als ``groovy`` gespeicherte geplante Jobs. **Das gilt auch für die Jobs, die 15.8 selbst angelegt
  hat:** Default Crawler, Suggest Indexer, Config Reloader, Log Aggregator, Doc Purger und die
  übrigen mitgelieferten Jobs sind alle als ``groovy`` gespeichert, und 15.11 legt beim Start nur
  die mitgelieferten Jobs an, die noch nicht existieren, lässt diese also unverändert. Jeder dieser
  Jobs schlägt bei jeder planmäßigen Ausführung fehl, sodass Default Crawler nicht mehr crawlt. Bei
  den meisten mitgelieferten Jobs ist „Protokollierung“ ausgeschaltet; ihre Fehler erscheinen dann
  nicht im Jobprotokoll, sondern nur als Warnungen ``Failed to execute job`` in ``fess.log``.
- Web- und Datei-Crawl-Konfigurationen mit Feldskripten (``field.script.<Feldname>``) in
  „Konfigurationsparameter“. Jedes Dokument einer solchen Konfiguration schlägt mit einer
  ``ScriptEngineException`` fehl und wird als Fehler-URL erfasst, während der Crawl-Job
  selbst erfolgreich endet.
- Datenspeicher-Konfigurationen mit einem „Skript“. Werte, die nicht nur aus einem Parameternamen
  bestehen, können nicht ausgewertet werden; siehe :doc:`../config/datastore/ds-overview`.
- Dokument-Boost-Regeln. Eine solche Regel boostet nichts.
- Pfadzuordnungen, deren „Ersetzung“ mit ``groovy:`` beginnt. Eine solche Pfadzuordnung wird nicht
  angewendet, und URLs bleiben unverändert.

Suchen Sie nach dem ersten Start in ``fess.log`` nach einer Warnung, die mit
``Settings use the script engine groovy, which is not registered`` beginnt. |Fess| prüft die
obigen Einstellungen einmal beim Start und gibt für jede Art an, wie viele davon eine Engine
verwenden, die kein Plugin bereitstellt. Die Warnung nennt außerdem ``job.default.script``, wenn
eine aus 15.8 übernommene ``fess_config.properties`` noch ``groovy`` setzt; dann verwenden auch
nach dem Upgrade angelegte Jobs Groovy (siehe :ref:`upgrade-159-carried-over-config`). Es gibt zwei
Wege:

- Installieren Sie das Plugin und starten Sie |Fess| neu. Die gespeicherten Groovy-Skripte laufen
  dann unverändert, und die Warnung wird nicht mehr protokolliert. Das Plugin lässt sich auch über
  die Verwaltungsoberfläche unter „System“ → „Plugin“ installieren.

  ::

      $ bin/fess-setup install plugin fess-script-groovy

- Stellen Sie jede Einstellung auf JavaScript um. Schreiben Sie zuerst jede Syntax um, die nur
  Groovy akzeptiert, und wählen Sie dann JavaScript:

  - Geplante Jobs: Stellen Sie unter „System“ → „Scheduler“ die „Ausführungsmethode“ auf
    ``javascript``. Die Skripte der mitgelieferten Jobs sind unverändert gültiges JavaScript, mit
    zwei Ausnahmen: Thumbnail Purger verwendet das Groovy-``long``-Literal ``1000L``, das
    JavaScript ablehnt (schreiben Sie ``1000``), und Index Exporter benötigt die in
    :ref:`upgrade-159-index-exporter` beschriebene Änderung. Ein JavaScript-Array-Literal wird
    automatisch in ein Java-``String[]`` umgewandelt, sodass die Umwandlungen ``as String[]`` der
    Groovy-Schreibweise entfallen:

    ::

        return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

  - Web- und Datei-Crawl-Konfigurationen: Ergänzen Sie ``config.script.type=javascript`` in
    „Konfigurationsparameter“.
  - Datenspeicher-Konfigurationen: Ergänzen Sie ``script_type=javascript`` in „Parameter“.
  - Dokument-Boost-Regeln: Stellen Sie „Skripttyp“ auf ``javascript``.
  - Pfadzuordnungen: Beginnen Sie die „Ersetzung“ mit ``javascript:`` statt mit ``groovy:``.
  - ``job.default.script``: Setzen Sie den Wert in einer aus 15.8 übernommenen
    ``fess_config.properties`` auf ``javascript``.

``crawler.default.script`` wurde entfernt
-----------------------------------------

``crawler.default.script`` gibt es in ``fess_config.properties`` nicht mehr. Entfernen Sie die
Einstellung; ein unter diesem Namen verbliebener Wert hat keine Wirkung.

Das Crawl-Protokoll ``storage`` wurde entfernt
----------------------------------------------

``storage`` wird in ``crawler.file.protocols`` nicht mehr akzeptiert; der mitgelieferte Wert
lautet ``file,smb,smb1,ftp``. Verwenden Sie stattdessen ``s3`` und stellen Sie jede
Datei-Crawl-Konfiguration, deren Pfad mit ``storage:`` beginnt, auf einen ``s3:``-Pfad um.
``s3`` benötigt das Plugin ``fess-storage-s3``.

.. _upgrade-159-index-exporter:

Der Job Index Exporter verweist auf ein entferntes Paket
--------------------------------------------------------

15.11 enthält die ``org.opensearch``-Klassen nicht mehr; die Query-Builder, die Job-Skripte
verwenden, liegen jetzt unter ``org.codelibs.fesen.opensearch``. Das Skript, das 15.8 für den Job
Index Exporter gespeichert hat, verweist auf ``org.opensearch.index.query.QueryBuilders``, und das
Upgrade ersetzt es nicht. Der Job schlägt daher auch mit installiertem ``fess-script-groovy`` fehl.
Er wird deaktiviert und ohne Zeitplan ausgeliefert, betrifft Sie also nur, wenn Sie ihn
ausführen. Öffnen Sie ihn unter „System“ → „Scheduler“ und ändern Sie das Paket in seinem Skript
auf das von 15.11:

::

    return new org.codelibs.fess.job.IndexExportJob().query(org.codelibs.fesen.opensearch.index.query.QueryBuilders.matchAllQuery()).execute()

Ändern Sie eigene Skripte, die ``org.opensearch.index.query`` verwenden, auf dieselbe Weise.
Weitere Abfragebeispiele finden Sie unter :doc:`../config/admin-index-export`.

.. _upgrade-159-carried-over-config:

Aus 15.8 übernommene Konfigurationsdateien
------------------------------------------

Das ZIP-Verfahren in Schritt 3 kopiert ``fess_config.properties`` und ``bin/fess.in.sh`` aus der
alten Installation, und ein RPM-Upgrade behält eine von Ihnen geänderte
``/etc/fess/fess_config.properties`` (die Datei von 15.11 wird daneben als
``fess_config.properties.rpmnew`` abgelegt). Ein DEB-Upgrade verhält sich ebenso, wenn Sie bei der
Rückfrage Ihre Version behalten (die Datei von 15.11 wird daneben als
``fess_config.properties.dpkg-dist`` abgelegt). In jedem Fall läuft 15.11 anschließend mit den
Werten von 15.8, auch dort, wo sich der ausgelieferte Wert in 15.11 geändert hat. Prüfen Sie
mindestens die folgenden Schlüssel.

.. list-table::
   :header-rows: 1

   * - Schlüssel
     - 15.8.0
     - 15.11
     - Folge, wenn der Wert von 15.8 bleibt
   * - ``job.default.script``
     - ``groovy``
     - ``javascript``
     - Unter „System“ → „Scheduler“ angelegte Jobs verwenden standardmäßig ``groovy`` und schlagen
       ohne das Plugin ``fess-script-groovy`` fehl.
   * - ``job.template.script``
     - Groovy-Schreibweise mit ``as String[]``
     - JavaScript-Schreibweise
     - Ein aus einer Crawl-Konfiguration angelegter Job erhält ein Groovy-Skript.
   * - ``crawler.file.protocols``
     - ``file,smb,smb1,ftp,storage,s3,gcs``
     - ``file,smb,smb1,ftp``
     - Ein Pfad, der mit ``s3:`` oder ``gcs:`` beginnt, wird auch ohne das zugehörige Plugin
       akzeptiert und beim Crawling mit einer Warnung übersprungen. ``storage`` wird nicht mehr
       unterstützt.
   * - ``search_engine.http.url``
     - ``http://localhost:9201``
     - ``http://localhost:9200``
     - Wird verwendet, wenn ``SEARCH_ENGINE_HTTP_URL`` nicht gesetzt ist, etwa in einer aus 15.8
       kopierten ``bin/fess.in.sh``, in der Sie es nicht gesetzt haben. |Fess| sucht OpenSearch
       dann auf Port 9201, dem Port des in 15.11 entfernten eingebetteten OpenSearch.
   * - ``jvm.crawler.options``, ``jvm.thumbnail.options``
     - ``-Djcifs.smb.client.*``, ``-Djcifs.smb1.smb.client.*``
     - ``-Djcifs.client.*``
     - Die SMB-Timeouts bleiben auf den Standardwerten von jcifs; siehe :ref:`upgrade-159-jcifs`.
   * - ``response.headers``
     - Enthält die Zeile ``text/html=Content-Security-Policy: reflected-xss block``
     - Zeile entfernt
     - Die Anmeldeseite, die Verwaltungsoberfläche und die übrigen von |Fess| selbst gerenderten
       Seiten werden mit einem Header ``Content-Security-Policy: reflected-xss block`` ausgeliefert,
       den kein Browser kennt, und die Browser-Konsole meldet
       ``Unrecognized Content-Security-Policy directive 'reflected-xss'``. Der Header schränkt nichts
       ein. Entfernen Sie die Zeile, wie unten beschrieben.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - Ein Parameter, dessen Name auf ``passphrase`` endet (zum Beispiel ``ssh.passphrase`` einer
       Datenspeicher-Konfiguration), wird im Klartext gespeichert. Dasselbe gilt für Parameter wie ``client.proxyPassword`` oder ``client.secretKey``, weil das alte Muster Groß- und Kleinschreibung unterscheidet. Ein früher gespeicherter Wert
       bleibt im Klartext, bis die Einstellung mit dem Muster von 15.11 erneut gespeichert wird.
   * - ``index.backup.log.targets``
     - ``click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - ``chat_log.ndjson,click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - Die Seite „Systeminformationen“ → „Sicherung“ bietet ``chat_log.ndjson`` nicht an.
   * - ``index.export.exclude.fields``
     - ``cache``
     - ``cache,tag,content_chunk_vector``
     - Das Feld ``tag`` mit den Benutzer-Tags und das Feld ``content_chunk_vector`` mit den Chunk-Vektoren
       werden nicht aus den Dateien ausgeschlossen, die der Job Index Exporter schreibt.
   * - ``crawler.default.script``, ``theme.allowed.archive.extensions``,
       ``theme.assets.cache.max.age``, ``theme.assets.precompressed``,
       ``rag.chat.message.max.length``, ``supported.uploaded.js.extentions``,
       ``supported.uploaded.css.extentions``, ``supported.uploaded.media.extentions``,
       ``supported.uploaded.files``, ``online.help.name.design``
     - Vorhanden
     - Entfernt
     - Keine Wirkung; entfernen Sie sie.

Der mitgelieferte Wert von ``response.headers`` enthält in 15.0 bis 15.8 die Zeile
``text/html=Content-Security-Policy: reflected-xss block``. ``reflected-xss`` war eine Direktive eines
frühen Entwurfs von Content-Security-Policy, die Browser nicht mehr kennen; der Header schränkt daher
nichts ein und erzeugt nur den Fehler in der Konsole. 15.11 liefert die Zeile nicht mehr mit (die Zeilen
``X-XSS-Protection`` und ``X-Frame-Options`` bleiben unverändert), aber ein aus 15.8 übernommenes
``response.headers`` behält sie. Entfernen Sie in ``fess_config.properties`` nur diese Zeile aus
``response.headers``. Das ``\n\`` am Ende jeder Zeile setzt den Wert in der nächsten Zeile fort; wenn
Sie die ganze Zeile löschen, bleiben die übrigen unverändert::

    text/html=Content-Security-Policy: reflected-xss block\n\

Wenn Sie ``response.headers`` stattdessen mit ``-Dfess.config.response.headers`` setzen, entfernen Sie
denselben Eintrag aus diesem Wert.

Einer aus 15.8 kopierten ``bin/fess.in.sh`` fehlen außerdem zwei Dinge, die die Datei von 15.11
enthält. Sie lässt ``SEARCH_ENGINE_HTTP_URL`` ungesetzt, sofern Sie es nicht selbst gesetzt haben,
während 15.11 ``http://localhost:9200`` setzt, und sie sucht nicht nach dem mit
``bin/fess-setup install nodejs`` installierten Node.js. Die Playwright-Plugins finden Node.js dann
nur, wenn Sie ``PLAYWRIGHT_NODEJS_PATH`` selbst setzen.

Kopieren Sie keine der beiden Dateien vollständig, sondern gehen Sie von der mit 15.11
ausgelieferten Datei aus und übertragen Sie die Werte, die Sie geändert haben. ``diff`` zeigt sie
an::

    $ diff /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/fess_config.properties
    $ diff /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/fess.in.sh

Vergleichen Sie bei einem RPM-Upgrade auf dieselbe Weise ``/etc/fess/fess_config.properties`` mit
``/etc/fess/fess_config.properties.rpmnew`` und bei einem DEB-Upgrade mit
``/etc/fess/fess_config.properties.dpkg-dist``. Eine ``fess_config.properties``, die Sie nie
bearbeitet haben, wird bei einem DEB-Upgrade durch die Datei von 15.11 ersetzt (siehe Schritt 3);
dort beginnen Sie also mit den Werten von 15.11.

``app.cipher.key`` ist der eine Wert, den Sie übernehmen müssen, obwohl 15.11 ihn nicht geändert hat.
Es ist der Schlüssel, der die Passwörter und Geheimnisse verschlüsselt, die in den Parametern der
Web-Authentifizierung, der Crawl-Konfigurationen und der Datenspeicher-Konfigurationen gespeichert
sind. Die Installation, auf die Sie aktualisieren oder in die Sie wiederherstellen, muss denselben
``app.cipher.key`` verwenden wie die Installation, die die Daten gespeichert hat: Übernehmen Sie den
Schlüssel zusammen mit der Sicherung.

Läuft die Installation mit einem anderen Schlüssel, etwa weil Sie die ausgelieferte
``fess_config.properties`` übernommen oder eine Sicherung auf einem Server mit einem anderen Schlüssel
wiederhergestellt haben, lassen sich die gespeicherten Werte nicht entschlüsseln: ``fess-crawler.log``
protokolliert eine ``CipherFailureException``, und eine solche Konfiguration wird nicht gecrawlt.

Übersprungen werden nur die Konfigurationen mit einem Wert, der sich nicht entschlüsseln lässt; die anderen Konfigurationen desselben Crawls
werden indexiert. Wird eine Web- oder Datei-Crawl-Konfiguration übersprungen, schlägt der Crawl-Job fehl, nachdem die anderen gecrawlt wurden.
Eine übersprungene Datenspeicher-Konfiguration lässt den Job nicht fehlschlagen. In beiden Fällen nennt das Jobprotokoll die Namen und IDs der
übersprungenen Konfigurationen. Die Meldung der
``CipherFailureException`` nennt Typ, Name und ID der Konfiguration sowie den Schlüssel des Parameters, der sich nicht entschlüsseln ließ,
und weist darauf hin, dass ``app.cipher.key`` möglicherweise vom Schlüssel abweicht, mit dem gespeichert wurde (der verschlüsselte Wert und der Schlüssel selbst
werden nicht ausgegeben). Setzen Sie ``app.cipher.key`` auf den ursprünglichen Wert zurück.

Um ``app.cipher.key`` absichtlich zu ändern, geben Sie die gespeicherten Geheimnisse nach der Änderung
erneut ein. Öffnen Sie jede Web- oder Datei-Crawl-Konfiguration, Web- oder Datei-Authentifizierung und
Datenspeicher-Konfiguration, die verschlüsselte Werte enthält, über ihren Bearbeitungsbildschirm, und
ersetzen Sie jeden Parameterwert, der mit ``{cipher}`` beginnt, durch seinen Klartextwert. Solange einer
übrig ist, schlägt das Speichern mit „Fehler beim Aktualisieren der Daten.“ und
``Failed to decrypt a parameter: key=...`` fehl, das den Schlüssel nennt. Geben Sie bei einer Web- oder
Datei-Authentifizierung auch das Passwort erneut ein: Der Bildschirm zeigt das Feld leer mit „Das
gespeicherte Passwort konnte mit dem aktuellen app.cipher.key nicht entschlüsselt werden. Geben Sie das
Passwort erneut ein.“ Geben Sie auch das Passwort des LDAP-Administrators (das Bind-DN-Passwort) auf dem
Bildschirm „Allgemein“ erneut ein: Es ist als ``{cipher}``-Wert verschlüsselt in ``system.properties``
gespeichert. Öffnen Sie nach einem fehlgeschlagenen Speichern den Bearbeitungsbildschirm erneut,
statt die Fehlerseite erneut abzusenden. |Fess| verschlüsselt die Werte beim Speichern mit dem neuen
Schlüssel, und der nächste Crawl entschlüsselt sie. Der Benutzercode eines angemeldeten Benutzers ist die mit
``app.cipher.key`` verschlüsselte Benutzer-ID, sodass angemeldete Benutzer nach der Änderung neue
Benutzercodes erhalten; Daten, die unter den alten Benutzercodes erfasst wurden, etwa Favoriten und
Suchprotokolle, sind nicht mit den neuen verknüpft.

Bearbeiten Sie die Einstellungen an Ort und Stelle, statt sie zu löschen und neu anzulegen. Eine neu
angelegte Crawl-Konfiguration erhält eine neue ID, während ihre Web- oder Datei-Authentifizierungen und
Anfrage-Header, die geplanten Jobs, die die ID nennen, und die indexierten Dokumente (ihr ``config_id``)
auf die alte ID verweisen. Das Löschen einer Web-Crawl-Konfiguration löscht auch ihre
Authentifizierungen und Anfrage-Header.

.. note::

   |Fess| 15.9 speichert auch das ``password`` der Web- und Datei-Authentifizierung mit ``app.cipher.key``
   verschlüsselt, sodass ``fess_basic_config.bulk`` und ``fess_config.bulk`` einer Sicherung die verschlüsselten Werte
   enthalten. Stellen Sie eine solche Sicherung in einer Installation wieder her, die denselben ``app.cipher.key``
   verwendet; mit einem anderen Schlüssel schlagen Crawls, die diese Zugangsdaten verwenden, mit einem Fehler fehl,
   bis der ursprüngliche Schlüssel gesetzt ist. Eine Sicherung, die vor 15.9 erstellt wurde, enthält sie im Klartext
   und funktioniert weiterhin (siehe :doc:`../admin/backup-guide`).

.. _upgrade-159-jcifs:

SMB-Timeouts verwenden die Eigenschaftsnamen von jcifs 3
--------------------------------------------------------

jcifs, die Bibliothek, mit der |Fess| SMB-Dateiserver crawlt, hat ihre Eigenschaften in Version 3
umbenannt: Aus ``jcifs.smb.client.*`` wurde ``jcifs.client.*``, und die separaten Namen
``jcifs.smb1.smb.client.*`` für SMB1 gingen in denselben Eigenschaften auf. Bis 15.8 übergaben
``jvm.crawler.options`` und ``jvm.thumbnail.options`` noch die alten Namen, die jcifs ignoriert;
SMB-Crawls liefen daher mit den Standardwerten von jcifs. 15.11 übergibt die neuen Namen:

::

    -Djcifs.client.responseTimeout=30000
    -Djcifs.client.soTimeout=35000
    -Djcifs.client.connTimeout=60000
    -Djcifs.client.sessionTimeout=60000

Verbindungs- und Sitzungs-Timeout wirken damit zum ersten Mal und steigen vom jcifs-Standardwert
von 35 Sekunden auf 60 Sekunden: Ein Crawl wartet jetzt bis zu 60 Sekunden auf einen SMB-Server,
der nicht antwortet. Antwort- und Socket-Timeout entsprechen den Standardwerten von jcifs und
ändern sich daher nicht.

Wenn Sie diese Timeouts geändert haben, benennen Sie sie in beiden Optionen um. Unter den alten
Namen hatten sie auch in 15.8 keine Wirkung. Eine aus 15.8 übernommene ``fess_config.properties``
behält die alten Namen und damit die Standardwerte von jcifs.

Vier wirkungslose Eigenschaften wurden entfernt
-----------------------------------------------

Die folgenden Schlüssel gibt es in ``fess_config.properties`` nicht mehr. |Fess| hat sie nie aus
dieser Datei gelesen; ein unter diesen Namen verbliebener Wert hat also wie bisher keine Wirkung.

- ``theme.allowed.archive.extensions``
- ``theme.assets.cache.max.age``
- ``theme.assets.precompressed``
- ``rag.chat.message.max.length``

Die Grenze, die ``rag.chat.message.max.length`` festlegt, gilt weiterhin, wird aber als
Systemeigenschaft gelesen: Setzen Sie sie in ``app/WEB-INF/conf/system.properties`` oder mit
``-Dfess.system.rag.chat.message.max.length``, wie in :doc:`../config/rag-chat` beschrieben.

.. _upgrade-159-static-theme:

Die Suchoberfläche ist jetzt ein Theme
-------------------------------------------------

Die Suchoberfläche wird vom Theme ``standard`` ausgeliefert, das mit |Fess| mitgeliefert
wird, sofern kein anderes Theme ausgewählt ist. Das gilt für ``/``, ``/search``, ``/advance``,
``/help``, ``/profile``, ``/cache``, ``/chat`` und die Fehlerseiten. Bis 15.8 waren diese Seiten
JSPs, sofern kein Standard-Theme festgelegt war.

Die Umstellung erfolgt auch beim Upgrade. Eine 15.8-Installation, die nie ein Standard-Theme
festgelegt hat, hat kein ``theme.default`` in ``system.properties`` und zeigt daher nach dem Upgrade
das Theme; dabei wird nichts in die Konfiguration geschrieben und nichts protokolliert. Es
gibt keine Einstellung, die die JSP-Suchoberfläche zurückbringt. Wenn Sie in 15.8 ein Standard-Theme
festgelegt hatten, bleibt diese Einstellung erhalten; installieren Sie die 15.11-Version des Themes
(``bin/fess-setup install theme <name>``), denn ein Standard, der ein nicht installiertes Theme nennt,
fällt mit einer Warnung in ``fess.log`` auf ``standard`` zurück.

Wenn Sie die JSPs, CSS oder Bilder der Suchoberfläche geändert haben, über „Seitengestaltung“ in der
Verwaltungsoberfläche oder in einem JAR-Theme-Plugin, sind diese Änderungen nicht mehr sichtbar.
Nehmen Sie sie in einem Theme vor: Kopieren Sie das mitgelieferte Theme und ändern Sie
die Kopie, wie unter :ref:`theme-customize-bundled` beschrieben, oder installieren Sie ein
veröffentlichtes Theme über „System“ → „Theme“ in der Verwaltungsoberfläche oder mit
``bin/fess-setup install theme <name>``. Ein eigenes Aussehen pro virtuellem Host ist jetzt ein
Theme, das nach dem virtuellen Host benannt ist; siehe
:doc:`../config/security-virtual-host`.

Zwei weitere Dinge entfallen:

- Die Anmeldeseite pro virtuellem Host. Bis 15.8 kopierte das Speichern von „System“ → „Allgemein“
  JSPs einschließlich der Anmeldeseite nach ``WEB-INF/view/<Name des virtuellen Hosts>/``, wo jeder
  virtuelle Host seine eigene Kopie bearbeiten konnte. 15.11 erstellt diese Kopien nicht mehr. Die
  Anmeldeseite (``/login/``) ist weiterhin eine JSP, aber alle virtuellen Hosts erhalten dieselbe aus
  ``WEB-INF/view/admin/login/``. Früher kopierte JSPs werden nicht verwendet.
- JAR-Theme-Plugins (``fess-theme-*``). Bei der Installation wird ein solches nur als allgemeines JAR
  vom Typ ``jar`` abgelegt; kein Bildschirm ändert sich. Ein verbliebenes JAR löschen Sie auf der
  Seite „System“ → „Plugin“ oder mit ``bin/fess-setup remove plugin <name>`` (siehe
  :doc:`../dev/theme-development`).

Wenn die JSP-Suchergebnisse in 15.8 ein eigenes Feld anzeigten, fügen Sie dieses Feld zusätzlich zu
``query.additional.response.fields`` auch zu ``query.additional.api.response.fields`` hinzu. Das
Theme bezieht seine Ergebnisse von ``/api/v2/search``. ``query.additional.response.fields``
fügt ein Feld nur zu den aus der Suchmaschine abgerufenen Feldern hinzu; die API gibt nur die Felder
zurück, die in ``query.additional.api.response.fields`` aufgeführt sind (siehe
:doc:`../config/search-advanced`). Ändern Sie außerdem das Theme so, dass es das Feld anzeigt.

Was Clients sehen
~~~~~~~~~~~~~~~~~

Fehler werden jetzt direkt dargestellt, unter der angeforderten URL und mit dem tatsächlichen
HTTP-Status. Ein Browser (eine Anfrage, deren ``Accept``-Header ``text/html`` enthält) erhält die
Fehlerseite des Themes; jeder andere Client erhält einen einzeiligen ``text/plain``-Body (zum
Beispiel ``Not Found.`` für ``404``). Bis 15.8 antworteten die meisten Fehler mit einer
``302``-Weiterleitung auf eine ``/error/...``-Seite, die selbst ``200`` zurückgab. Überprüfen Sie
Monitoring, Health-Checks und Clients, die ``Location``-Headern folgen oder ``/error/``-URLs
erwarten.

.. list-table::
   :header-rows: 1

   * - Anfrage
     - Bis 15.8
     - 15.11
   * - ``/go/`` mit fehlendem Parameter oder für ein nicht vorhandenes Dokument
     - ``200`` oder ``302`` auf ``/error/``
     - ``400`` oder ``404``
   * - ``/thumbnail/`` mit fehlendem Parameter, für ein unbekanntes Dokument oder ohne Thumbnail
     - ``200`` oder ``302``
     - ``400`` oder ``404``
   * - ``/sso/metadata`` und ``/sso/logout``, wenn der konfigurierte SSO-Typ sie nicht verarbeitet
     - ``302`` auf ``/error/badrequest/``
     - ``400``
   * - ``/api/v1/*``, ``/json`` und jede unbekannte URL
     - ``302`` auf ``/error/notfound/``
     - ``404``
   * - Eine nicht abgefangene Ausnahme, auch in der Admin-API
     - ``302`` auf ``/error/systemerror/``
     - ``500`` mit dem Body ``System Error.`` (kein JSON)
   * - ``/error/notfound/``, ``/error/badrequest/``, ``/error/systemerror/`` selbst
     - ``200``
     - ``404``, ``400``, ``500``

Mit ``login.required=true`` leiten die Suchseiten einen anonymen Benutzer nicht mehr weiter. Sie
geben ``200`` mit dem Theme zurück, das den Benutzer zur Anmeldung auffordert, und stattdessen werden
die dahinterliegenden Daten verweigert: Jeder ``/api/v2/``-Endpunkt außer ``/health``, ``/auth/*``
und ``/ui/config``, einschließlich ``/api/v2/search``, antwortet mit ``401``, bis sich der Benutzer
anmeldet. ``/go/``, ``/thumbnail/`` und ``/osdd`` leiten weiterhin zur Anmeldung weiter. Eine
Prüfung, die für eine anonyme Anfrage an ``/`` eine Weiterleitung erwartet, muss stattdessen
``/api/v2/search`` auf ``401`` testen.

Die Suchoberfläche sucht außerdem über ``/api/v2/search``, sodass eine Suche protokolliert wird,
wenn diese API aufgerufen wird, nicht wenn ``/search`` angefordert wird. Ein Client, der kein
JavaScript ausführt, erhält die Seite ohne Ergebnisse.

Das HTML der Suchoberfläche enthält ``X-Frame-Options: DENY`` und eine ``Content-Security-Policy`` mit
``frame-ancestors 'none'``, sodass keine andere Seite es in einem Frame anzeigen kann. Die
JSP-Suchoberfläche von 15.8 sendete ``X-Frame-Options: SAMEORIGIN`` (Standardwert von ``response.headers``)
und ließ sich in einem ``iframe`` auf einer Seite desselben Origins anzeigen. Wenn Sie die Suchoberfläche in
einem ``iframe`` desselben Origins eingebettet haben, setzen Sie ``theme.index.frame.ancestors`` in
``fess_config.properties`` (Standard: ``'none'``) auf ``'self'``. Für die Einbettung von einem anderen
Origin geben Sie stattdessen diesen Origin an (siehe :doc:`../dev/theme-development`).

Die Seitengestaltung wurde entfernt
-----------------------------------

[System > Seitengestaltung] ist nicht mehr Teil der Verwaltungsoberfläche. JSP-, CSS- und
Bilddateien der Suchoberfläche lassen sich dort nicht mehr bearbeiten. Um das Aussehen der
Suchoberfläche zu ändern, verwenden Sie ein Theme (siehe :ref:`theme-customize-bundled`).

Außerdem wurden die folgenden Schlüssel aus ``fess_config.properties`` entfernt. Ein unter diesen
Namen verbliebener Wert wird nicht verwendet.

- ``supported.uploaded.js.extentions``
- ``supported.uploaded.css.extentions``
- ``supported.uploaded.media.extentions``
- ``supported.uploaded.files``
- ``online.help.name.design``

Die Rollen ``admin-design`` und ``admin-design-view`` gewähren keine Rechte mehr. Ein Benutzer, der
nur diese Rollen hat, gelangt nach der Anmeldung zur Suchoberfläche statt zur Verwaltungsoberfläche.

``api.access.token.required`` wurde entfernt
--------------------------------------------

``api.access.token.required`` gibt es in ``fess_config.properties`` nicht mehr. Ein unter diesem
Namen verbliebener Wert hat keine Wirkung, auch in einer aus 15.8 übernommenen
``fess_config.properties``. Mit ``true`` lehnte die Einstellung jede API-Anfrage eines nicht
angemeldeten Benutzers ab. Da die Suchoberfläche jetzt über ``/api/v2/search`` sucht, hätte sie
anonymen Benutzern zudem eine Suchoberfläche ohne Ergebnisse gezeigt.

Eine Installation, die sie auf ``true`` gesetzt hatte, beantwortet API-Anfragen anonymer Benutzer
jetzt wie die Suchoberfläche mit den Gastrollen. Um anonyme Benutzer von der Suche auszuschließen,
setzen Sie ``login.required=true``. Zugriffstoken funktionieren wie bisher: Eine Anfrage mit einem
registrierten Zugriffstoken erhält dessen Berechtigungen, eine Anfrage mit einem nicht registrierten
oder abgelaufenen Token wird abgelehnt.

.. _upgrade-159-api-requests:

Anfragen, die die API jetzt ablehnt
-----------------------------------

15.11 lehnt die folgenden Anfragen ab, die 15.8 noch akzeptiert hat. Prüfen Sie die Clients und Skripte, die
Sie für 15.8 geschrieben haben. Die Admin-API beantwortet eine Ablehnung mit HTTP ``400`` und ``status``
``1`` im Body.

.. list-table::
   :header-rows: 1

   * - Anfrage
     - Bis 15.8
     - 15.11
   * - ``/api/v2/search`` mit ``facet.field`` oder ``facet.query`` und einem ``facet.size`` von ``0`` oder weniger oder einem ``facet.size`` bzw. ``facet.minDocCount``, der keine ganze Zahl ist
     - ``200``, aber ein leeres Ergebnis: ``record_count`` ist ``0`` und ``partial`` ist ``true``
     - ``400`` (``invalid_request``). ``facet.size`` muss ``1`` oder größer sein
   * - ``track_total_hits=false``. Ist ``query.track.total.hits`` auf ``false`` gesetzt, ist jede Suche betroffen
     - ``200``, aber ohne Ergebnisse
     - Die Suche wird abgelehnt (``/api/v2/search`` antwortet mit ``400`` und ``invalid_request``). ``true`` und positive ganze Zahlen funktionieren wie bisher
   * - Ein Eintrag im Wörterbuch ``mapping`` oder ``kuromoji``, der einen vorhandenen Eintrag wiederholt und über die Admin-API angelegt oder geändert wird
     - Wird gespeichert. Das Laden des Wörterbuchs schlägt danach fehl, wodurch die Suche ausfallen kann
     - ``400``
   * - Ein Eintrag im Wörterbuch ``kuromoji``, dessen ``token`` ein Leerzeichen enthält oder dessen ``segmentation`` und ``reading`` eine unterschiedliche Anzahl durch Leerzeichen getrennter Teile haben und der über die Admin-API angelegt oder geändert wird
     - Wird gespeichert. Das Laden des Wörterbuchs schlägt auf dieselbe Weise fehl
     - ``400``
   * - ``DELETE /api/admin/searchlist/doc/{doc_id}``, das nichts löscht: eine ``doc_id``, die nicht existiert, oder ein Wert, der keine ``doc_id`` ist, etwa die ``_id`` aus der Dokumentliste
     - ``200`` (``status`` ``0``); das Dokument wird nicht gelöscht
     - ``400``
   * - Ein Rollen- oder Gruppenname in ``roles`` oder ``groups`` eines Benutzers in der Admin-API
     - Wird gespeichert, aber der Name wirkt nicht als Rolle. Bei manchen Namen schlägt das Lesen des Benutzers fehl
     - ``400``. Geben Sie die ID der Rolle bzw. Gruppe an (das ``id`` aus ``GET /api/admin/role/settings`` und ``GET /api/admin/group/settings``)
   * - Ein Benutzer in der Admin-API, dessen Passwort die Passwortrichtlinie verletzt (etwa ``password.min.length``, Standard ``8``); eine Anfrage zum Anlegen ohne Passwort; ein ``confirm_password``, das von ``password`` abweicht
     - Wird gespeichert; der Benutzer kann sich mit diesem Passwort anmelden
     - ``400``
   * - ``GET /api/admin/log/file/{id}`` mit einem Namen, der für eine Protokolldatei nicht zulässig ist (etwa ohne die Endung ``.log`` oder ``.log.gz``), oder mit einer Datei, die nicht im Protokollverzeichnis liegt
     - Nicht zulässiger Name: ``200`` mit leerer Antwort
     - ``400``
   * - Ein Eintrag im Wörterbuch ``mapping`` ohne ``output``, über die Admin-API angelegt oder aktualisiert
     - ``200`` (``id`` ist ``0``); es wird nichts gespeichert
     - ``400``
   * - ``GET /api/admin/storage/list``, wenn auf den Speicher nicht zugegriffen werden kann, auch wenn kein Plugin für den Speicher-Client installiert ist
     - ``200`` (``status`` ``0``) mit leerer Liste
     - ``400``. ``message`` nennt die Ursache und, falls das Plugin fehlt, das zu installierende Plugin
   * - Wiederholte fehlgeschlagene Anmeldungen am Anmeldeformular (``POST /login/login``) innerhalb kurzer Zeit von einer IP-Adresse oder für einen Benutzer von einer IP-Adresse
     - Keine Begrenzung
     - Oberhalb des Limits pro Adresse oder pro Benutzer (``theme.api.login.rate.limit.per.ip.per.minute``, ``theme.api.login.rate.limit.per.user.per.minute``) werden weitere Anmeldungen von dieser Adresse (beim Limit pro Benutzer: für diesen Benutzer von dieser Adresse) ``theme.api.login.lockout.seconds`` Sekunden lang abgelehnt, auch mit korrekten Anmeldedaten. Die Antwort ist dieselbe Anmeldefehlermeldung wie bei falschen Anmeldedaten. Limits und Sperrung werden mit ``/api/v2/auth/login`` geteilt (siehe :doc:`../api/api-auth`). Hinter einem Reverse-Proxy, dessen Adresse nicht in ``rate.limit.trusted.proxies`` steht, werden alle Clients als eine Adresse gezählt, sodass wiederholte Fehlversuche alle Benutzer aussperren können. Tragen Sie die Adresse des Proxys in ``rate.limit.trusted.proxies`` ein (kommt ``X-Forwarded-For`` von einem nicht vertrauenswürdigen Peer, wird einmalig eine Warnung in ``fess.log`` geschrieben).

Die Zeilen von ``/api/v2/documents/all`` enthalten kein ``score`` mehr. Bis 15.8 hatte jedes Dokument seinen
Suchscore; 15.11 durchläuft das gesamte Ergebnis mit einem Point in Time und ``search_after``, wodurch kein
Score entsteht. ``/json?type=scroll`` und ``/api/v1/documents/all`` der Plugins für die alten APIs verhalten
sich genauso. Ein Skript, das ``score`` liest, muss damit umgehen können, dass der Wert fehlt.

Datei-Uploads der Admin-API (die sechs Wörterbücher, ``badword``, ``elevateword`` und ``storage``) werden
per ``POST`` entgegengenommen. Die Dokumentation von 15.8 empfahl ``PUT``, doch ein ``PUT`` mit
``multipart/form-data`` liefert die Datei nie an, sodass es in 15.8 wie in 15.11 mit dem Validierungsfehler
fehlschlägt, dass die Datei erforderlich ist. Die ``PUT``-Endpunkte bleiben bestehen; verwenden Sie für
Uploads ``POST``.

Die folgenden Änderungen sind keine Ablehnungen, können aber Skripte und Clients der API und der Verwaltungsoberfläche betreffen.

- Die ``GET``-Anfragen der Admin-APIs ``webauth`` und ``fileauth`` (``/api/admin/webauth/settings``, ``/api/admin/webauth/setting/{id}`` und dieselben Endpunkte unter ``fileauth``) liefern das gespeicherte Passwort nicht mehr zurück. Ein ``PUT`` ohne Passwort oder mit leerem Passwort behält das gespeicherte Passwort; ein nicht leeres Passwort ersetzt es.
- Ein angemeldeter Benutzer wird anhand der Sitzung erkannt, nicht anhand eines ``userCode``-Parameters oder -Cookies, den die Anfrage mitbringt (zum Beispiel bei der Favoriten-API). Eine anonyme Anfrage verwendet weiterhin den ``userCode``-Parameter oder das Cookie, das sie mitbringt; ein Code, der zu einem angemeldeten Benutzer gehört, wird jedoch ignoriert, und der Client erhält eine eigene ID.
- „Alle löschen“ in den Bildschirmen „Suche“ und „Crawling-Informationen“ der Verwaltungsoberfläche erfordert die Bearbeitungsrolle (``admin-searchlist``, ``admin-crawlinginfo``). Die Anfrage eines Benutzers, der nur die Leserolle besitzt (die Rolle mit dem Suffix ``-view``), wird abgelehnt.
- Haben Sie in der Komponente ``roleQueryHelper`` der Datei ``fess.xml`` ``parameterKey``, ``headerKey`` oder ``cookieKey`` aktiviert, aber keinen ``cipher`` gesetzt, und steht das Verschlüsselungs-Flag (``encryptedParameterValue``, ``encryptedHeaderValue`` oder ``encryptedCookieValue``) noch auf dem Standardwert ``true``, hat 15.8 den Wert als unverschlüsselte Rolleninformation gelesen. 15.11 ignoriert den Wert und schreibt einmalig eine Warnung ins Protokoll. Setzen Sie einen ``cipher``, wenn die Werte verschlüsselt sind, oder setzen Sie das Flag auf ``false``, wenn sie unverschlüsselt eintreffen sollen.
- Eine Anfrage, deren ``Content-Type`` einen der JVM unbekannten Zeichensatz nennt (zum Beispiel ``charset=nope``), wird wie eine Anfrage ohne Zeichensatz behandelt. ``/api/v2/search`` antwortete darauf bisher mit ``500`` (``internal_error``).
- Schlägt ein Upload oder Download über die Admin-API für das Wörterbuch ``kuromoji``, ``mapping``, ``stemmeroverride`` oder ``synonym`` fehl, nennt die Meldung jetzt dieses Wörterbuch. In 15.8 stand bei allen „Protwords-Datei“.

``search_engine.type=cloud`` ist veraltet
-----------------------------------------

Mit 15.9 erhält ``search_engine.type`` den Wert ``vanilla`` für ein reines OpenSearch ohne die CodeLibs-Plugins (siehe :doc:`../config/search-engine-type`). ``cloud`` ist jetzt ein veralteter Alias für ``vanilla``: Er funktioniert weiterhin, aber |Fess| schreibt beim Start eine Warnung ins Protokoll. Ändern Sie den Wert auf ``vanilla``, sobald die Installation mit 15.11 läuft. ``aws`` funktioniert unverändert weiter.

* ``vanilla`` erfordert 15.9. |Fess| 15.8 und früher kennen den Wert nicht; behalten Sie daher ``cloud`` bei, solange Sie noch auf 15.8 zurückgehen können.
* Die Indexdefinitionen von ``aws`` und ``cloud`` stammen jetzt aus ``fess_indices/_vanilla/``. Die mitgelieferten Verzeichnisse ``fess_indices/_aws/`` und ``fess_indices/_cloud/`` gibt es nicht mehr, und ein von Ihnen selbst angelegtes Verzeichnis ``fess_indices/_aws/`` oder ``fess_indices/_cloud/`` wird nicht mehr gelesen. Übernehmen Sie Ihre Änderungen nach ``fess_indices/_vanilla/``. Bereits vorhandene Indizes werden nicht verändert.
* Die Suggest-Einstellungen, die 15.8 in der Suchmaschine gespeichert hat, werden automatisch migriert; Sie müssen nichts tun.

Der CSV-Datenspeicher verarbeitet Felder in Anführungszeichen
-------------------------------------------------------------

Das Plugin ``fess-ds-csv`` von 15.11 wertet Anführungszeichen standardmäßig aus. Ein Feld wie
``"Yamada, Taro"`` ist eine einzige Spalte, während das Plugin von 15.8.0 es am Komma trennte.
Prüfen Sie nach ``bin/fess-setup upgrade plugins`` die Datenspeicher-Konfigurationen, die
CSV-Dateien mit Feldern in Anführungszeichen lesen. Um das Verhalten von 15.8 beizubehalten,
ergänzen Sie ``quote_disabled=true`` in „Parameter“; siehe :doc:`../config/datastore/ds-csv`, wo auch
beschrieben ist, was ein nicht geschlossenes Anführungszeichen bewirkt.

.. _upgrade-reindex-new-fields:

Neue Felder und Kana-Normalisierung auf einen vorhandenen Dokumentindex anwenden
--------------------------------------------------------------------------------

Beim Start fügt 15.11 den Konfigurations-, Protokoll- und Benutzerindizes neue Felder hinzu. Im
Dokumentindex ergänzt es nur das Feld ``tag`` (``keyword``), das die Benutzer-Tags enthält; das
übrige Mapping und die Analyseeinstellungen werden nicht geändert. Wenn Sie einen mit 15.8 oder
älter erstellten Dokumentindex weiterverwenden, wirken die folgenden Änderungen von 15.11 nicht.

- **Eigentümer und letzter Bearbeiter einer Datei** (``owner``, ``last_modifier``): neue Felder, die
  beim Crawling von Dateisystem, SMB und FTP indexiert werden. Der vorhandene Dokumentindex enthält
  keine Definition dafür, daher werden sie anhand des ersten gecrawlten Werts dynamisch als ``text``
  gemappt, und Suchen wie ``owner:alice`` oder ``facet.field=owner`` funktionieren nicht wie vorgesehen.
- **ETag** (``etag``): das Feld, in dem der Crawler den ETag einer gecrawlten Seite speichert und
  das 15.11 als ``If-None-Match`` zurücksendet, damit eine unveränderte Seite nicht erneut abgerufen
  wird. Auch dafür enthält der vorhandene Dokumentindex keine Definition, daher wird es dynamisch
  als ``text`` gemappt statt als das mitgelieferte nicht indexierte ``keyword``. Bedingte Anfragen
  funktionieren mit diesem Mapping weiterhin.
- **Normalisierung von Kana-Varianten und von Strichen anstelle des Dehnungszeichens** (zum Beispiel
  wird ``サ―バ－`` als dasselbe Wort wie ``サーバー`` behandelt): Die Regeln stehen in den
  Analyseeinstellungen des Dokumentindex und im Wörterbuch ``mapping.txt``, ein vorhandener Index
  erhält sie daher nicht.

Um beides anzuwenden, aktivieren Sie unter „Systeminformationen“ → „Wartung“ in der
Verwaltungsoberfläche „Aliase ersetzen“ und „Wörterbücher zurücksetzen“ und führen die „Neuindizierung“
aus. Die Neuindizierung kopiert die vorhandenen Dokumente in einen neuen Index; ein erneuter Crawl
ist nicht nötig.

.. warning::

   „Wörterbücher zurücksetzen“ überschreibt die Wörterbücher auf der OpenSearch-Seite mit den
   mitgelieferten Wörterbuchdateien. Wenn Sie Synonyme oder andere Wörterbücher unter „Wörterbuch“
   in der Verwaltungsoberfläche bearbeitet haben, laden Sie sie vorher herunter und übernehmen Sie sie
   nach der Neuindizierung erneut: Entfernen Sie doppelte oder ungültige Einträge aus den
   heruntergeladenen Dateien (siehe Schritt 7), laden Sie sie hoch und klicken Sie dann unter
   „Dokumentenindex neu laden“ in „Systeminformationen“ → „Wartung“ auf „Neu laden“. Bis dahin
   verwenden die Analyzer des Dokumentindex weiterhin die mitgelieferten Wörterbücher, und ein
   wiederhergestelltes Synonym greift nicht, wie lange Sie auch warten. Ein Wörterbuch, das beim
   Indexieren wirkt, erfordert zusätzlich, dass die Dokumente erneut gecrawlt werden; siehe
   :ref:`dict-apply-changes`.

.. note::

   Dateien, die mit 15.8 oder älter indexiert wurden, haben keine Werte für Eigentümer und letzten
   Bearbeiter. Beim inkrementellen Crawlen werden unveränderte Dateien nicht erneut abgerufen.
   Deaktivieren Sie daher vorübergehend „Letzte Änderung prüfen“ unter „System“ → „Allgemein“ und
   crawlen Sie, um die Werte zu ergänzen.


Migrationsaufgaben je nach Funktion
===================================

Wenn Sie von 15.7 oder früher auf 15.11 aktualisieren, sind je nach genutzten Funktionen die
folgenden Arbeiten erforderlich.

Falls Sie die semantische Suche genutzt haben
---------------------------------------------

Das Plugin ``fess-webapp-semantic-search``, das bis 15.7 die semantische Suche bereitstellte, wurde
in 15.8 in den Kern integriert und ist daher nicht mehr erforderlich (veraltet). Sie müssen das
Plugin entfernen, ``-Dfess.semantic_search.*`` sowie ``-Drank.fusion.searchers=default,semantic``
löschen und die alte Ingest-Pipeline lösen (detach). Das Vorgehen ist unter
:ref:`semantic-search-migration` (:doc:`../config/search-semantic`) beschrieben.

Falls Sie den KI-Suchmodus (RAG-Chat) genutzt haben
---------------------------------------------------

Ab 15.6 wurde die Funktion des KI-Suchmodus (RAG-Chat) in separate Plugins wie ``fess-llm-ollama``,
``fess-llm-openai`` und ``fess-llm-gemini`` ausgelagert. Installieren Sie das zu Ihrem verwendeten
Anbieter passende Plugin über die Verwaltungsoberfläche unter „System“ → „Plugin“. 15.9 fügt außerdem
``fess-llm-bedrock`` für Amazon Bedrock hinzu.

Falls Sie SPNEGO (Windows-integrierte Authentifizierung) genutzt haben
----------------------------------------------------------------------

Ab 15.8 wird eine SPNEGO-Anmeldung abgelehnt, wenn sich die Kerberos-Realm des Client-Principals
von der Realm des Servers unterscheidet. Melden sich Ihre Benutzer aus einer untergeordneten
Domäne einer AD-Domänenstruktur oder aus einer vertrauenswürdigen Gesamtstruktur an, tragen Sie diese
Realms kommagetrennt in ``spnego.allowed.realms`` ein, entweder über die Verwaltungsoberfläche unter
„System“ → „Allgemein“ oder in ``app/WEB-INF/conf/system.properties``. Andernfalls werden
Benutzer, die sich bis 15.7 anmelden konnten, mit ``Kerberos realm is not allowed`` abgewiesen.
Einzelheiten finden Sie unter :doc:`../config/sso-spnego`.

Außerdem wurden in 15.8 die im Code hinterlegten Standardwerte von
``spnego.allow.unsecure.basic`` und ``spnego.allow.localhost`` von ``true`` auf ``false``
geändert. Eine Installation, in der diese Schlüssel in ``app/WEB-INF/conf/system.properties``
fehlen, übernimmt mit dem Upgrade das strengere Verhalten. Insbesondere bietet die
SPNEGO-Bibliothek bei ``spnego.allow.unsecure.basic=false`` die Basic-Authentifizierung nur noch
für Anfragen an, bei denen ``HttpServletRequest#isSecure()`` ``true`` zurückgibt. Hinter einem
Reverse-Proxy, der TLS terminiert und die Anfrage per HTTP weiterleitet, können sich Clients, die
bisher auf die Basic-Authentifizierung zurückgefallen sind, dann nicht mehr anmelden. Setzen Sie
in diesem Fall ``tomcat.secure=true`` in ``tomcat_config.properties``; Einzelheiten finden Sie
unter :doc:`../config/sso-spnego`.

.. warning::

   Ein im Code hinterlegter Standardwert greift nur, solange der Schlüssel fehlt, und
   „System“ → „Allgemein“ in der Verwaltungsoberfläche schreibt bei jedem Speichern sämtliche
   ``spnego.*``-Schlüssel. In einer Installation, in der unter 15.7 auf dieser Seite jemals
   „Aktualisieren“ gedrückt wurde, sind daher weiterhin
   ``spnego.allow.unsecure.basic=true`` und ``spnego.allow.localhost=true`` gespeichert. Das
   Upgrade auf 15.11 härtet eine solche Installation nicht: Sie behält das freizügige Verhalten
   stillschweigend bei, und 15.11 protokolliert beim Initialisieren von SPNEGO lediglich eine
   Warnung in ``fess.log``. Öffnen Sie „System“ → „Allgemein“ (oder bearbeiten Sie
   ``system.properties``) und schalten Sie beide Einstellungen bewusst ab.
   ``spnego.allow.localhost=true`` ist dabei die gefährlichere der beiden Optionen: Die
   SPNEGO-Bibliothek authentifiziert Anfragen vom selben Host dann als Betriebssystembenutzer des
   Servers, ganz ohne Kerberos-Prüfung, was hinter einem Reverse-Proxy auf demselben Host unsicher
   ist.

.. _upgrade-159-saml:

Falls Sie SAML-Authentifizierung (SSO) genutzt haben
----------------------------------------------------

Ab 15.8 bindet |Fess| jede SAML-Antwort an die ID der von ihm gesendeten AuthnRequest, sodass
IdP-initiiertes (unaufgefordertes) SSO nicht mehr funktioniert. Eine Anmeldung, die von einer
|Fess|-Kachel in einem IdP-Portal wie dem Okta-Dashboard oder dem Portal „Meine Apps“ von
Microsoft Entra ID aus gestartet wird, hat keine zugehörige AuthnRequest und wird abgelehnt. Bis
15.7 funktionierte dies, weil |Fess| die nicht zuordenbare Antwort an den IdP zurückschickte und
der IdP sofort eine angeforderte Assertion lieferte. Wenn Sie auf der IdP-Seite eine Kachel
anlegen, lassen Sie diese auf den |Fess|-Endpunkt ``/sso/`` verweisen, damit die Anmeldung
SP-initiiert erfolgt.

Zudem sendet der IdP die Assertion als websiteübergreifenden POST zurück, weshalb
``tomcat.sameSiteCookies`` in ``tomcat_config.properties`` auf ``none`` gesetzt werden muss. Mit
dem ausgelieferten Standardwert ``lax`` wird das Sitzungs-Cookie bei dieser Anfrage nicht
mitgesendet und die SAML-Anmeldung kann nicht abgeschlossen werden. Diese Datei liegt beim
ZIP-Paket unter ``lib/classes/`` und bei den DEB-/RPM-Paketen unter ``/etc/fess/``; nach der
Änderung muss |Fess| neu gestartet werden. Browser akzeptieren ``none`` nur bei einem Cookie, das
auch das Attribut ``Secure`` trägt, sodass |Fess| über HTTPS bereitgestellt werden muss. Bis 15.7
führte dieselbe Fehlkonfiguration nicht zu einem klaren Fehler, sondern zu einer endlosen
Weiterleitungsschleife zum IdP; prüfen Sie die Einstellung daher auch bei einer Installation, die
zu funktionieren schien. In 15.11 schlägt die Anmeldung einmalig fehl, statt in einer Schleife zu
laufen. Einzelheiten finden Sie unter :doc:`../config/sso-saml`.

Falls Sie Microsoft Entra ID (Azure AD) genutzt haben
-----------------------------------------------------

Ab 15.8 lautet der Standardwert des beim Autorisierungsendpunkt angeforderten Response-Modus
``query`` statt ``form_post``. Bis 15.7 wurde der Callback als websiteübergreifender POST
zurückgegeben, und beim |Fess|-Standardwert ``tomcat.sameSiteCookies = lax`` wird das
Sitzungs-Cookie dabei nicht mitgesendet, sodass ``tomcat.sameSiteCookies = none`` erforderlich
war. Wenn Sie ``none`` nur aus diesem Grund gesetzt haben, können Sie zum Standardwert
zurückkehren. Um das bisherige Verhalten beizubehalten, setzen Sie
``entraid.response.mode=form_post`` und belassen ``tomcat.sameSiteCookies = none``. Browser
akzeptieren ``none`` nur bei einem Cookie, das auch das Attribut ``Secure`` trägt; auch dieser Weg
setzt daher voraus, dass |Fess| über HTTPS bereitgestellt wird.

Ab 15.8 löst |Fess| außerdem die Gruppen- und Rollenmitgliedschaft des Benutzers im Hintergrund
auf, nachdem die Anmeldung abgeschlossen ist, statt die Anmeldung auf Microsoft Graph warten zu
lassen. Bis die Auflösung abgeschlossen ist — oder wenn sie nicht vollständig gelingt — besitzt
der Benutzer nur seine eigene benutzerbezogene Berechtigung sowie das, was
``entraid.default.groups`` und ``entraid.default.roles`` beisteuern. Ist beides nicht gesetzt —
der ausgelieferte Standard —, liefert eine Suche in diesem Zeitfenster überhaupt keine Dokumente,
denn eine mit den ausgelieferten Standardwerten angelegte Crawl-Konfiguration vergibt
``{role}guest``, und diese Rolle besitzt ein angemeldeter Benutzer nicht. Während die Auflösung
läuft, weist die Suchoberfläche darauf hin, und bei einer nicht vollständig gelungenen Auflösung zeigt
sie einen anderen Hinweis — die Auflösung gilt nur dann als erfolgreich, wenn sowohl die Abfrage
der direkten Mitgliedschaften als auch der Durchlauf der verschachtelten Gruppen gelungen ist. Die
Auflösung wird bei jeder Erneuerung des Zugriffstokens erneut angestoßen, und ein späterer Erfolg
lässt den Hinweis verschwinden; für eine Sitzung, die länger als die Gültigkeitsdauer des Tokens
besteht, ist ein Fehlschlag daher nicht endgültig. Um es sofort erneut zu versuchen, melden Sie
sich ab und anschließend wieder an. Einzelheiten finden Sie unter :doc:`../config/sso-entraid`.

Eine Folge der Auflösung im Hintergrund: Bis die Auflösung eintrifft, sind die aufgelösten Rollen
des Benutzers noch nicht bekannt. Ein Administrator wird deshalb zur Suchoberfläche statt zum Dashboard
der Verwaltungsoberfläche weitergeleitet, und wer in diesem Zeitfenster eine Seite der Verwaltungsoberfläche
öffnet, landet wieder auf der Suchoberfläche. Das Zeitfenster umfasst bis zu etwa eine Sekunde
Planungsverzögerung zuzüglich der Aufrufe von Microsoft Graph selbst — einer für die direkten
Mitgliedschaften, dann je ein weiterer für jede dieser Gruppen für den Durchlauf der verschachtelten Gruppen,
nacheinander und bei kaltem Cache abgesetzt —, es wächst also mit der Anzahl der Gruppen des
Benutzers. In diesem Zeitfenster wird der Zugriff immer nur verweigert, niemals gewährt, und es
ist keine Konfiguration nötig, um es zu überbrücken: Die Autorisierung wird bei jeder Anfrage
derselben Sitzung erneut ausgewertet, sodass sich die Seiten der Verwaltungsoberfläche nach Abschluss der
Auflösung ohne erneute Anmeldung normal öffnen lassen.

.. warning::

   Verkürzen Sie dieses Zeitfenster nicht, indem Sie die |Fess|-Administratorrolle in
   ``entraid.default.roles`` eintragen. Diese Eigenschaft ist ein einzelner globaler Wert, den
   |Fess| bei der Anmeldung auf jeden Entra-ID-Benutzer anwendet und bei jeder späteren Auflösung
   erneut anwendet; sie würde jedem Benutzer im Mandanten dauerhafte
   |Fess|-Administratorrechte verleihen.

Falls Sie LDAP / Active Directory genutzt haben
-----------------------------------------------

Ab 15.8 ist der Berechtigungsname einer Gruppe oder Rolle der Wert des RDN des Eintrags und nicht
mehr ein Ausschnitt des DN-Textes. Eine Gruppe, deren CN ein im DN maskiertes Zeichen enthält —
üblicherweise ein Komma —, erhält daher einen anderen Berechtigungsnamen als in 15.7.

.. list-table::
   :header-rows: 1

   * - DN des Gruppeneintrags
     - Berechtigungsname bis 15.7
     - Berechtigungsname in 15.11
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

Bis 15.7 fielen mehrere Gruppen, die bis zum Komma übereinstimmen, auf denselben Berechtigungsnamen
zusammen. Mitglieder von ``Sales, EMEA`` und ``Sales, APAC`` konnten daher die Dokumente der jeweils
anderen Gruppe und der Gruppe ``Sales`` lesen. In 15.11 erhält jede Gruppe ihren eigenen
Berechtigungsnamen, und dieser gruppenübergreifende Zugriff tritt nicht mehr auf.

Im Gegenzug sind **Dokumente, die unter dem alten Berechtigungsnamen indexiert wurden, für
Mitglieder dieser Gruppe nicht mehr sichtbar**. Haben Sie unter „Berechtigungen“ einer
Crawl-Konfiguration einen alten Berechtigungsnamen eingetragen, aktualisieren Sie ihn auf den neuen
und crawlen Sie erneut (oder indexieren Sie neu). Wenn Sie keine Gruppe verwenden, deren CN ein Komma oder ein anderes
maskiertes Zeichen enthält, ändert sich kein Berechtigungsname.

Änderung an ``ldap.role.search.user.enabled``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Bis 15.7 wurde die aus dem Benutzernamen abgeleitete Berechtigung (``role.search.user.prefix``
gefolgt vom Benutzernamen) auch bei ``ldap.role.search.user.enabled=false`` vergeben. Ab 15.8 wird
die Einstellung wirksam, und die Berechtigung wird bei ``false`` nicht mehr vergeben.

In einer Installation, die sie auf ``false`` setzt, verlieren Benutzer nach dem Upgrade die nach
ihnen benannte Berechtigung. Dokumente, die einzelnen Benutzern zugewiesen sind, werden für diese
Benutzer dann nicht mehr gefunden. Um das bisherige Verhalten beizubehalten, stellen Sie den
mitgelieferten Standardwert ``true`` wieder her.

Falls Sie die /api/v2-Konfigurationsschlüssel geändert haben
------------------------------------------------------------

In 15.8.0 haben vier Konfigurationsschlüssel ihr Präfix ``api.v2.`` verloren. Werte, Standardwerte
und Verhalten bleiben unverändert, **es gibt jedoch keinen abwärtskompatiblen Aliasnamen**: Eine
unter dem alten Namen belassene Einstellung wird ohne Warnung ignoriert, und stattdessen greift
der mitgelieferte Standardwert.

.. list-table::
   :header-rows: 1

   * - Bis 15.7
     - 15.8.0 und später
     - Standardwert
   * - ``api.v2.chat.stream.keepalive.interval.ms``
     - ``api.chat.stream.keepalive.interval.ms``
     - ``15000``
   * - ``api.v2.param.max.length``
     - ``api.param.max.length``
     - ``1000``
   * - ``api.v2.param.max.array.size``
     - ``api.param.max.array.size``
     - ``100``
   * - ``api.v2.click.max.rt``
     - ``api.click.max.timestamp``
     - ``9999999999999``

Wenn Sie einen dieser Schlüssel in ``fess_config.properties`` oder als JVM-Argument
``-Dfess.config.<Schlüssel>`` gesetzt haben, benennen Sie ihn um. Betroffen sind nur explizit
gesetzte Werte; eine Installation, die sie nie geändert hat, erfordert keine Maßnahme.

Der erste Schlüssel bestimmt, wie oft ein Keep-alive-Frame gesendet wird, während
``POST /api/v2/chat/stream`` auf das Modell wartet — eine verlorene Einstellung fällt daher im
KI-Suchmodus auf. Der letzte Schlüssel wurde auch aus Gründen der Genauigkeit umbenannt: Er
begrenzt den Wert ``rt`` eines Klickprotokolls, der ein Zeitstempel und keine Antwortzeit ist.


.. _upgrade-plugin-versions:

Aktualisierung der Plugin-Versionen
-----------------------------------

Die unter ``app/WEB-INF/plugin/`` installierten Plugins müssen durch die zur |Fess|-Version
passenden Versionen ersetzt werden. ``bin/fess-setup upgrade plugins`` erledigt das für alle
installierten Plugins: Es installiert die für dieses |Fess| gebaute Version und löscht die alte.
Starten Sie |Fess| anschließend neu. ``bin/fess-setup check`` meldet danach den Zustand von
OpenSearch, seinen Plugins und den installierten |Fess|-Plugins und endet mit dem Exit-Code 1,
wenn etwas nicht stimmt. Es liest weder ``bin/fess.in.sh`` noch ``/etc/sysconfig/fess`` oder
``/etc/default/fess``; wenn OpenSearch nicht unter ``http://localhost:9200`` erreichbar ist,
übergeben Sie daher ``--url`` oder setzen Sie ``SEARCH_ENGINE_HTTP_URL`` in der Shell, die es
ausführt, sonst meldet es die Suchmaschine als nicht erreichbar.

::

    $ bin/fess-setup upgrade plugins
    $ bin/fess-setup check

``upgrade plugins`` berücksichtigt nur bereits installierte Plugins. Plugins, die in 15.9 aus der
Distribution entfernte Teile ersetzen, etwa ``fess-script-groovy``, installieren Sie wie in den
obigen Abschnitten beschrieben mit ``bin/fess-setup install plugin``.

Wenn Sie bei der Docker-Version ``FESS_PLUGINS`` angeben, aktualisieren Sie den Versionsanteil
entsprechend, z. B. ``fess-ds-wikipedia:15.11.0``.

Rollback-Verfahren
==================

Bei fehlgeschlagenem Upgrade können Sie mit folgenden Schritten ein Rollback durchführen.

Schritt 1: Stopp der neuen Version
-----------------------------------

RPM/DEB-Version::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

ZIP-Version (Linux / macOS)::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

Beim Windows-ZIP-Paket drücken Sie ``Ctrl+C`` in den Konsolen, in denen ``fess.bat`` und OpenSearch laufen. Wenn Sie die neue Version als Windows-Dienst registriert haben, führen Sie im neuen Verzeichnis ``bin\service.bat stop`` und ``bin\service.bat remove`` aus.

Schritt 2: Wiederherstellung der alten Version
-----------------------------------------------

Stellen Sie Konfigurationsdateien und Daten aus dem Backup wieder her.

Bei der ZIP-Version verwenden Sie das Verzeichnis von vor dem Upgrade unverändert. Die Konfigurationsdateien wurden nur in das neue Verzeichnis kopiert, daher sind die Dateien im alten Verzeichnis weiterhin verwendbar (zu OpenSearch siehe Schritt 3).
Falls Sie das alte Verzeichnis gelöscht haben, entpacken Sie das ZIP-Paket der alten Version erneut unter demselben Pfad und spielen die in Schritt 1 gesicherten Konfigurationsdateien wieder ein. Falls Sie Plugins oder Themes hinzugefügt hatten, installieren Sie diese erneut in der Version für das alte Release.
Wenn Sie einen Windows-Dienst verwenden, registrieren Sie ihn erneut, indem Sie im alten Verzeichnis ``bin\service.bat install`` ausführen.

Bei RPM/DEB-Version::

    $ sudo rpm -Uvh --oldpackage --nodeps fess-<old-version>.rpm

oder::

    $ sudo dpkg -i fess-<old-version>.deb

.. note::

   Bei RPM ist ``--nodeps`` erforderlich. Das Paket 15.8.0 verlangt die Benutzer und Gruppen ``fess``
   und ``opensearch``, und ohne die Option lehnt ``rpm`` das Downgrade mit ``Failed dependencies:
   group(fess) is needed by fess-15.8.0`` ab.

.. warning::

   Das DEB-Paket 15.8.0 registriert ``/etc/fess/*`` nicht als Conffile, sodass ``dpkg -i`` die von
   Ihnen bearbeiteten Dateien wie ``/etc/fess/fess_config.properties`` ohne Sicherungskopie
   überschreibt. Stellen Sie sie aus dem Backup wieder her, das Sie in Schritt 1 erstellt haben.

Bei der RPM/DEB-Version bleiben beim erneuten Installieren des alten Pakets die Plugin-JARs von 15.11 in ``/usr/share/fess/app/WEB-INF/plugin`` liegen, und das alte |Fess| funktioniert mit ihnen nicht (``/api/v1`` antwortet zum Beispiel mit ``500``). Führen Sie für 15.9 oder 15.10 vor dem Start von |Fess| ``sudo /usr/share/fess/bin/fess-setup upgrade plugins`` aus; damit werden wieder die Versionen für dieses Release installiert. Der Befehl bricht bei einem Plugin ab, für das es kein Release für die alte Version gibt, und lässt die nachfolgenden auf 15.11; löschen Sie deshalb die JARs solcher Plugins vorher. Ältere Releases haben kein ``fess-setup``: Löschen Sie die 15.11-JARs und installieren Sie die Plugins erneut.

.. _upgrade-1510-rollback-5xx:

.. warning::

   **Entfernen Sie 5xx aus der Liste der Statuscodes für Fehler-URLs, bevor Sie die alte Version starten.**
   15.11 liefert ``crawler.failure.url.status.codes`` mit ``404,403,410,401,5xx`` aus. |Fess| 15.9.0 und
   früher lesen jeden Eintrag dieser Liste als Zahl; enthält die ``fess_config.properties`` ``5xx``, lösen
   sie für jede gecrawlte Seite eine ``NumberFormatException`` aus, und jede Seite, auch eine erfolgreich
   abgerufene, wird als Fehler-URL aufgezeichnet (im Protokoll steht die ``NumberFormatException``). Öffnen Sie die
   ``fess_config.properties``, die die alte Version verwendet (``/etc/fess/fess_config.properties`` bei
   RPM/DEB, ``app/WEB-INF/classes/fess_config.properties`` bei ZIP), entfernen Sie ``5xx``, sodass die Zeile
   ``crawler.failure.url.status.codes=404,403,410,401`` lautet (der Wert von 15.9), und entfernen Sie den
   Eintrag auch aus dem JVM-Argument ``-Dfess.config.crawler.failure.url.status.codes``, falls Sie eines
   gesetzt haben. Tun Sie das, bevor Sie |Fess| starten; eine Änderung wirkt erst nach einem Neustart. Eine
   Datei, die Sie aus der Sicherung vor dem Upgrade wiederherstellen, enthält den Wert von 15.9 und muss
   nicht geändert werden.

.. _upgrade-1510-rollback-opensearch:

Schritt 3: Datenwiederherstellung
----------------------------------

.. warning::

   **Lag das Wörterbuchverzeichnis vor dem Upgrade außerhalb des Konfigurationsverzeichnisses von OpenSearch, kehren Sie zur zuvor verwendeten OpenSearch-Version zurück, nicht zu 3.8.0 oder neuer.** Die Anleitungen für 15.7 und früher legten ``configsync.config_path`` unter das Datenverzeichnis; dies betrifft also nach ihnen eingerichtete Installationen und hat dann Vorrang vor jeder anderen OpenSearch-Version, die in diesem Ablauf genannt wird. OpenSearch ab 3.8.0 lehnt Dateien außerhalb seines Konfigurationsverzeichnisses ab, sodass die Indizes, die die Wörterbücher verwenden, nach einer Wiederherstellung dort rot bleiben (``Resource path must be inside config directory``).

   Haben Sie das alte OpenSearch samt Datenverzeichnis unverändert aufbewahrt, starten Sie es wieder; eine Wiederherstellung ist dann nicht nötig. Andernfalls geben Sie dem älteren OpenSearch, mit den Plugins seiner Version, ein leeres Datenverzeichnis und setzen ``configsync.config_path`` auf den alten Wert. Beim Leeren des Datenverzeichnisses gehen die Wörterbuchdateien verloren, und ein ohne sie wiederhergestellter Index bleibt rot. Kopieren Sie sie deshalb vor der Wiederherstellung von dort zurück, wohin das Upgrade sie verschoben hat. Haben Sie nach dem Upgrade Wörterbücher geändert, nehmen Sie die Dateien stattdessen aus einer vor dem Upgrade erstellten Sicherung. Für die RPM/DEB-Version::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   Für die ZIP-Version kopieren Sie ``config/dictionary/`` des neueren OpenSearch. Stellen Sie dann wie unten beschrieben wieder her.

.. warning::

   **Nach einem Upgrade von 15.10.x behalten Sie OpenSearch 3.10.1 bei**, denn auch 15.10 läuft damit:
   Lassen Sie es bestehen und stellen Sie die vor dem Upgrade erstellte Sicherung wie unten beschrieben
   wieder her.

   **Nach einem Upgrade von 15.9 oder älter kehren Sie auch zu OpenSearch 3.9.x zurück; die Daten von
   OpenSearch 3.10.1 lassen sich nicht zurückführen.** OpenSearch 3.9.0 startet nicht auf einem Datenverzeichnis, das ein Knoten 3.10.1
   geöffnet hat (es endet mit ``IndexFormatTooNewException``), und ein mit 3.10.1 erstellter Snapshot
   lässt sich nicht in 3.9.x wiederherstellen (``the snapshot was created with OpenSearch version [3.10.1] which is higher than the version of
   this node``). Gehen Sie so auf den Zustand vor dem Upgrade zurück:

   1. Stoppen Sie OpenSearch 3.10.1.
   2. Installieren Sie OpenSearch 3.9.x, die Version, die Ihr altes |Fess| verwendet hat (3.9.0 für
      15.9.0), und seine vier für dieselbe Version gebauten Plugins (die URLs in :ref:`Schritt 4: Upgrade von OpenSearch <upgrade-opensearch>` mit ``3.9.0``
      anstelle von ``3.10.1``; entfernen Sie Plugins einer anderen Version zuvor) mit einem **leeren
      Datenverzeichnis**. Kopieren Sie die Daten von 3.10.1 nicht. Belassen Sie das Wörterbuchverzeichnis und
      ``configsync.config_path`` wie sie waren, unter demselben absoluten Pfad.
   3. Starten Sie OpenSearch 3.9.x und stellen Sie den vor dem Upgrade erstellten Snapshot wieder her
      (siehe „Schritt 1: Daten-Backup“) wie unten beschrieben, einschließlich des Löschens der Indizes, die
      das Plugin beim Start angelegt hat (``configsync``).

   |Fess| 15.9.0 startete und suchte nachweislich auch gegen ein zurückgelassenes OpenSearch 3.10.1,
   nachdem der Snapshot darauf wiederhergestellt worden war; es ist aber keine unterstützte
   Kombination.

   Bei einem Upgrade von 15.9 oder älter gilt für die Docker-Version dasselbe: Die Volumes, die OpenSearch 3.10.1 beschrieben hat, lassen sich
   mit 3.9.0 nicht weiterverwenden. Starten Sie einen neuen Knoten 3.9.0 auf leeren Volumes und stellen
   Sie den Snapshot wieder her, oder stellen Sie das vor dem Upgrade erstellte Archiv der Volumes wieder
   her, wie unten gezeigt.

.. note::

   Wenn Sie bei der ZIP-Version das alte OpenSearch-Home mit dem Verfahren „OpenSearch-Home am alten Pfad belassen“ aus Schritt 4 beiseitegeschoben haben, gelangen Sie zum OpenSearch und zu den Daten von vor dem Upgrade zurück, indem Sie es wieder an seinen ursprünglichen Pfad verschieben (eine Wiederherstellung aus dem Snapshot ist dann nicht nötig).
   Stoppen Sie OpenSearch 3.10.1 und führen Sie dann Folgendes aus::

       $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
       $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
       $ mv $OLD /path/to/opensearch-3.10.1
       $ mv /path/to/opensearch-3.9.0-orig $OLD

Wiederherstellung aus Snapshot. OpenSearch muss laufen und |Fess| gestoppt sein:

1. Starten Sie OpenSearch::

       $ sudo systemctl start opensearch.service

   Bei der ZIP-Version starten Sie es mit ``bin/opensearch -d`` im OpenSearch-Verzeichnis (unter Windows mit ``bin\opensearch.bat``).

   Prüfen Sie vor dem Löschen, dass der Snapshot vorhanden ist und sein ``state`` ``SUCCESS`` lautet. Auf einem OpenSearch, auf dem das Repository nicht registriert ist (zum Beispiel mit leerem Datenverzeichnis), registrieren Sie es zuerst (siehe „Schritt 1: Daten-Backup“)::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. Ein Snapshot lässt sich nicht über einen vorhandenen Index wiederherstellen. Löschen Sie daher
   zuerst jeden |Fess|-Index, auch die nach dem Upgrade (zum Beispiel durch eine Neuindizierung)
   erstellten, sowie den Index ``configsync``, den das OpenSearch-Plugin anlegt. Löschen Sie nur die
   Indizes, die im Snapshot enthalten sind, bleibt ein durch die Neuindizierung erstellter Index
   zurück, ``fess.search`` zeigt auf zwei Indizes, und 15.8.0 startet nicht::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   Führen Sie den zweiten Befehl für jeden Index aus, den der erste auflistet.

3. Stellen Sie den Snapshot wieder her und geben Sie dabei die wiederherzustellenden Indizes an::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   Ein Snapshot, der wie in Schritt 1 erstellt wurde, enthält alle Indizes des Clusters, auch Systemindizes von OpenSearch-Plugins wie ``.plugins-ml-config`` oder ``.opensearch-sap-log-types-config``. Ein solcher Index ist im laufenden Cluster geöffnet, daher wird eine Wiederherstellung ohne die Einstellung ``indices`` mit ``cannot restore index [<index>] because an open index with same name already exists`` abgelehnt. Mit der Einstellung werden nur die |Fess|-Indizes und der Index ``configsync`` wiederhergestellt.

.. note::

   Das Wörterbuchverzeichnis muss wie zuvor vorhanden sein (``configsync.config_path``, mit den
   Wörterbuchdateien). Auf einem Rechner, auf dem es verloren gegangen ist, wird die
   Wiederherstellung abgeschlossen, aber die Indizes, die die Wörterbücher verwenden, bleiben rot.

Oder Wiederherstellung des Verzeichnisses aus dem Backup (verwenden Sie den Namen des Archivs, das Sie in Schritt 1 erstellt haben). Prüfen Sie zuerst das Archiv und fahren Sie nur fort, wenn dieser Befehl einen Pfad ausgibt, der mit ``var/lib/opensearch/nodes/`` beginnt (verwenden Sie Ihre eigenen Pfade, falls sie abweichen)::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

Stellen Sie es dann wieder her::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

``old-opensearch`` bezeichnet unten das OpenSearch der Version, von der die Sicherung stammt. Wenn Sie das alte OpenSearch-Home beiseitegeschoben haben, folgen Sie stattdessen dem Hinweis oben und überspringen diese Verzeichniswiederherstellung.

Bei der ZIP-Version (Linux / macOS) stoppen Sie OpenSearch und stellen die Verzeichnisse wie folgt wieder her::

    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ rm -rf /path/to/old-opensearch/data /path/to/old-opensearch/config/dictionary
    $ tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /path/to/old-opensearch

Beim Windows-ZIP-Paket stoppen Sie OpenSearch und stellen die Verzeichnisse wie folgt wieder her::

    C:\> robocopy C:\backup\opensearch-data-<YYYYMMDD> C:\path\to\old-opensearch\data /MIR
    C:\> robocopy C:\backup\opensearch-dictionary-<YYYYMMDD> C:\path\to\old-opensearch\config\dictionary /MIR

Setzen Sie bei der Docker-Version zunächst die Compose-Dateien der alten Version wieder ein und
stellen Sie dann den Inhalt der Volumes wieder her::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Die über die Verwaltungsoberfläche heruntergeladenen Konfigurationsdaten können nach dem Start von
   |Fess| über die Upload-Funktion auf der Seite „Systeminformationen“ → „Sicherung“ erneut
   importiert und wiederhergestellt werden. Hochgeladen werden können ausschließlich ``*.bulk``,
   ``*.properties``-Dateien, die mit ``system`` beginnen, ``*.xml``-Dateien, die mit ``gsa``
   beginnen, sowie ``*.json``-Dateien, die mit ``fess`` oder ``doc`` beginnen — jeweils eine Datei
   pro Vorgang. ``*.ndjson``-Dateien wie Suchprotokolle werden nicht akzeptiert und führen zu einem
   Fehler.

.. warning::

   Das Hochladen von ``fess.json`` und ``doc.json`` überschreibt die in |Fess| enthaltenen
   Indexdefinitionsdateien selbst. Wenn Sie nach einem Upgrade die ``fess.json`` oder ``doc.json``
   einer älteren Version hochladen, gehen die Indexeinstellungen und das Mapping der neuen Version
   verloren. Laden Sie diese Dateien nur zum Zweck eines Rollbacks hoch.

.. note::

   Eine hochgeladene ``system.properties`` wird nur in den Arbeitsspeicher geladen und nicht in eine
   Datei geschrieben. Der Inhalt von ``system.properties`` geht daher bei einem Neustart von |Fess|
   verloren. Um eine zuverlässige Wiederherstellung zu gewährleisten, platzieren Sie die gesicherte
   Datei vor dem Start direkt am vorgesehenen Ort (ZIP-Version: ``app/WEB-INF/conf/``,
   RPM/DEB-Version: ``/etc/fess/``).

.. note::

   Der Import wird asynchron ausgeführt, und auf dem Bildschirm wird lediglich angezeigt, dass er
   gestartet wurde. Ob der Import tatsächlich erfolgreich war, überprüfen Sie anhand von
   ``fess.log``.

.. warning::

   15.11 schreibt beim Anlegen eines Benutzers und bei der Änderung seines Passworts ein numerisches Feld ``password_changed_at`` (den Zeitpunkt der Passwortänderung) in das Benutzerdokument (Index ``fess_user``). 15.9 und früher, einschließlich der veröffentlichten Version 15.9.0, können dieses Feld nicht lesen. Starten Sie diese Versionen mit einem Index, der noch einen in 15.11 angelegten oder mit neuem Passwort versehenen Benutzer enthält, schlagen die Anmeldung dieses Benutzers und die Benutzerliste der Admin-API mit HTTP 500 (``ClassCastException``) fehl. Ein vor dem Upgrade erstellter Snapshot, der in Schritt 3 wiederhergestellt wird, enthält solche Benutzer nicht. Andernfalls löschen Sie die in 15.11 angelegten oder geänderten Benutzer und legen sie neu an, oder entfernen Sie vor dem Rollback ``password_changed_at`` aus dem Benutzerindex.

Schritt 4: Start und Überprüfung des Dienstes
----------------------------------------------

RPM/DEB-Version::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Bei der ZIP-Version (Linux / macOS) starten Sie zuerst OpenSearch und dann |Fess| im alten Verzeichnis::

    $ /path/to/old-opensearch/bin/opensearch -d
    $ /path/to/old-fess/bin/fess -d

Beim Windows-ZIP-Paket führen Sie zuerst ``bin\opensearch.bat`` von OpenSearch und dann ``bin\fess.bat`` im alten Verzeichnis aus (bei einem Windows-Dienst ``bin\service.bat start``).

Überprüfen Sie den Betrieb und stellen Sie sicher, dass alles wieder normal läuft.

Häufig gestellte Fragen
=======================

F: Ist ein Upgrade ohne Ausfallzeit möglich?
---------------------------------------------

A: Ein Upgrade von |Fess| erfordert einen Dienststopp. Um die Ausfallzeit zu minimieren, sollten Sie Folgendes in Betracht ziehen:

- Überprüfen Sie die Vorgehensweise im Voraus in der Testumgebung
- Erstellen Sie im Voraus ein Backup
- Planen Sie ausreichend Wartungszeit ein

F: Muss auch OpenSearch aktualisiert werden?
---------------------------------------------

A: Für jede |Fess|-Version ist eine bestimmte OpenSearch-Version vorgesehen.
|Fess| 15.11 unterstützt OpenSearch 3.10.1. Es prüft beim Start nicht, auf welcher
OpenSearch-3.x-Version es läuft, aber jede andere Version, zum Beispiel 3.9.0, wird nicht unterstützt.
Da die |Fess|-spezifischen OpenSearch-Plugins wie ``opensearch-analysis-fess`` exakt mit der
OpenSearch-Version übereinstimmen müssen, aktualisieren Sie beim Upgrade von OpenSearch die Plugins
auf die entsprechende Version (3.10.1).

|Fess| 15.11 setzt außerdem zwingend das k-NN-Plugin voraus und sendet in den Indexeinstellungen
stets ``knn.derived_source.enabled``. Mit einem älteren OpenSearch schlägt die Erstellung neuer
Indizes fehl, sodass ein Upgrade von OpenSearch faktisch erforderlich ist. Details finden Sie in
Schritt 4.

F: Muss der Index neu erstellt werden?
---------------------------------------

A: Bei einem Minor-Version-Upgrade von |Fess| (15.x → 15.11) ist dies normalerweise nicht
erforderlich, sofern Sie die Chunk-Vektor-Suche nicht nutzen. Der bestehende Index kann unverändert
weiterverwendet werden, und da Optionen wie ``content_chunker.enabled`` standardmäßig deaktiviert
sind, ändert sich das Verhalten nicht.

In folgenden Fällen ist eine Neuerstellung bzw. Neuindizierung erforderlich:

- **Wenn Sie die Chunk-Vektor-Suche (semantische Suche) erstmals aktivieren**: Da das neue Mapping bei
  bestehenden Indizes nicht übernommen wird, ist eine Neuindizierung zwingend erforderlich. Details
  finden Sie unter :ref:`semantic-search-migration` (:doc:`../config/search-semantic`).
- **Beim Upgrade von 14.x**: Da OpenSearch dabei ein Major-Version-Upgrade von 2.x auf 3.x
  durchläuft, wird die Neuerstellung des Index empfohlen.
- **Suche nach Eigentümer oder Kana-Normalisierung mit einem unter 15.8 oder älter erstellten
  Dokumentindex**: Eine Neuindizierung ist erforderlich. Siehe :ref:`upgrade-reindex-new-fields`.

.. warning::

   Vorgänge, die einen Index neu anlegen (einschließlich der Neuindizierung), schlagen bei
   OpenSearch ohne k-NN-Plugin fehl. Beachten Sie die Hinweise in Schritt 4.

F: Nach dem Upgrade werden keine Suchergebnisse angezeigt
----------------------------------------------------------

A: Überprüfen Sie Folgendes:

1. Überprüfen Sie, ob OpenSearch läuft
2. Überprüfen Sie, ob Indizes vorhanden sind (``curl http://localhost:9200/_cat/indices``)
3. Führen Sie den Crawl erneut aus

Nächste Schritte
================

Nach Abschluss des Upgrades:

- :doc:`run` - Überprüfung von Start und Erstkonfiguration
- :doc:`security` - Überprüfung der Sicherheitseinstellungen
- :doc:`../config/search-semantic` - Konfiguration und Migrationsschritte für die
  Chunk-Vektor-Suche (semantische Suche)
- Überprüfung neuer Funktionen in den Release Notes
