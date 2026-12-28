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

- |Fess| 14.x → |Fess| 15.8
- |Fess| 15.x → |Fess| 15.8

.. important::

   |Fess| 14.x unterstützt OpenSearch der 2.x-Reihe, |Fess| 15.8 unterstützt OpenSearch 3.8.0.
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

Überprüfen Sie die Kompatibilität zwischen der Zielversion und der aktuellen Version des Upgrades.

- `Release Notes <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - Systemvoraussetzungen für |Fess| 15.8 (Java- und OpenSearch-Version)

Planung der Ausfallzeit
------------------------

Die Upgrade-Arbeiten erfordern einen Systemstopp. Planen Sie die Ausfallzeit unter Berücksichtigung folgender Punkte:

- Backup-Zeit: 10 Minuten ~ mehrere Stunden (abhängig vom Datenvolumen)
- Upgrade-Zeit: 10 ~ 30 Minuten
- Funktionsprüfungszeit: 30 Minuten ~ 1 Stunde
- Pufferzeit: 30 Minuten

**Empfohlene Wartungszeit**: Insgesamt 2 ~ 4 Stunden

Schritt 1: Daten-Backup
========================

Erstellen Sie vor dem Upgrade ein Backup aller Daten.

Backup der Konfigurationsdaten
-------------------------------

1. **Backup über die Verwaltungsseite**

   Melden Sie sich in der Verwaltungsseite an und klicken Sie auf „Systeminformationen" → „Sicherung".

   Auf der Sicherungsseite werden die folgenden Konfigurationsdaten als einzelne Einträge aufgelistet.
   Klicken Sie auf die jeweilige Zeile, um sie herunterzuladen (keine einzelne ZIP-Datei, sondern eine
   individuelle Datei pro Eintrag. Eine Sammel-Download-Funktion gibt es nicht, laden Sie die
   benötigten Einträge daher einzeln herunter).

   - ``fess_basic_config.bulk`` - Konfigurationsindizes (Crawl-Einstellungen, Scheduler, Labels,
     Key-Matches, Rollen, Web-/Datei-Authentifizierung usw., 19 Indizes)
   - ``fess_config.bulk`` - zusätzlich zu den oben genannten 19 Indizes Laufzeitdaten wie
     Crawl-Informationen, fehlgeschlagene URLs, Job-Protokolle und Thumbnail-Warteschlange,
     insgesamt 25 Indizes
   - ``fess_user.bulk`` - Benutzer, Rollen und Gruppen
   - ``system.properties`` - Systemeinstellungen einschließlich der allgemeinen Einstellungen
   - ``fess.json`` - Indexeinstellungen (Anzahl der Shards, ``index.knn`` usw.)
   - ``doc.json`` - Dokumenten-Mapping (Felddefinitionen)

   .. note::

      ``fess_config.bulk`` enthält bereits alle Daten aus ``fess_basic_config.bulk``. Als
      Konfigurationssicherung vor dem Upgrade genügen daher ``fess_basic_config.bulk``,
      ``fess_user.bulk`` und ``system.properties``.

   .. note::

      Protokolldaten wie Suchanfragenprotokolle und Klickprotokolle (``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson``) können ebenfalls von derselben Seite heruntergeladen werden.
      Falls nur die Konfiguration gesichert wird, ist dies nicht erforderlich. Diese ``*.ndjson``-Dateien
      können außerdem nicht über die Sicherungsseite hochgeladen und wiederhergestellt werden
      (siehe „Rollback-Verfahren").

2. **Backup der Konfigurationsdateien**

   TAR.GZ/ZIP-Version::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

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
      Bei der TAR.GZ/ZIP-Version befinden sich die entsprechenden Einstellungen in ``bin/fess.in.sh``.

3. **Angepasste Konfigurationsdateien**

   Falls angepasste Konfigurationsdateien vorhanden sind, erstellen Sie auch von diesen Backups::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` enthält die Protokollkonfiguration für den |Fess|-Hauptprozess
      (Web). Untergeordnete Prozesse wie der Crawler verwenden eigene Dateien
      (u. a. ``app/WEB-INF/env/crawler/resources/log4j2.xml`` für ``crawler``, ``suggest``,
      ``thumbnail`` und ``chunk`` — insgesamt vier). Wenn Sie diese angepasst haben, sichern Sie
      sie ebenfalls.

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

Sichern Sie außerdem das Wörterbuchverzeichnis, also das Verzeichnis, auf das ``configsync.config_path`` verweist. Ein Rollback benötigt dessen Dateien.

Methode 2: Backup des gesamten Verzeichnisses
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Stoppen Sie OpenSearch und erstellen Sie ein Backup des Datenverzeichnisses.

RPM/DEB-Version::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

Der dritte Befehl prüft das Archiv: Gibt er keinen Pfad aus, der mit ``var/lib/opensearch/nodes/`` beginnt, erstellen Sie das Archiv erneut.

Die Pakete legen die Daten direkt in ``/var/lib/opensearch`` ab. Ein Archiv, das mit dem früher in dieser Anleitung angegebenen Befehl (``/var/lib/opensearch/data``) erstellt wurde, enthält daher keine Indexdaten. Verwenden Sie Ihren eigenen Pfad, wenn ``path.data`` abweicht. Liegt ``configsync.config_path`` außerhalb von ``/var/lib/opensearch``, geben Sie dieses Verzeichnis zusätzlich im Befehl an.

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
   beiden oben genannten Volumes zu sichern. Über die Verwaltungsseite geänderte allgemeine
   Einstellungen sowie über die Verwaltungsseite installierte Plugins werden jedoch nur innerhalb des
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

Die TAR.GZ/ZIP-Version enthält kein Skript zum Stoppen. Wenn Sie ``bin/fess`` mit der Option ``-p``
gestartet haben, stoppen Sie den Prozess anhand der PID-Datei::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

Wenn Sie ohne ``-p`` gestartet haben, ermitteln Sie die Prozess-ID und beenden Sie den Prozess mit
``kill`` (mit ``-d`` allein wird keine PID-Datei erstellt).

RPM/DEB-Version (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker-Version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

Schritt 3: Installation der neuen Version
==========================================

Die Vorgehensweise unterscheidet sich je nach Installationsmethode.

TAR.GZ/ZIP-Version
------------------

1. Neue Version herunterladen und entpacken::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.8.0/fess-15.8.0.zip
       $ unzip fess-15.8.0.zip

   .. note::

      Die Archivversion von |Fess| wird ausschließlich im ZIP-Format bereitgestellt
      (``fess-15.8.0.tar.gz`` steht nicht zur Verfügung).

2. Konfiguration der alten Version kopieren::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.8.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.8.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.8.0/bin/

3. Falls Sie Anpassungen vorgenommen haben, kopieren Sie zusätzlich Folgendes::

       # Protokollkonfiguration
       $ cp /path/to/old-fess/app/WEB-INF/classes/log4j2.xml /path/to/fess-15.8.0/app/WEB-INF/classes/
       # Installierte Plugins
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.8.0/app/WEB-INF/plugin/
       # Theme
       $ cp -r /path/to/old-fess/app/themes/. /path/to/fess-15.8.0/app/themes/

   .. warning::

      Kopieren Sie JSPs, die Sie über „Design" in der Verwaltungsseite bearbeitet haben
      (``app/WEB-INF/view/``), nicht unverändert. Wenn sich die Struktur der JSPs in der neuen
      Version geändert hat, wird die Seite nicht mehr korrekt angezeigt. Wenden Sie Ihre Änderungen
      stattdessen erneut auf die JSPs der neuen Version an.

4. Wenn Sie das eingebettete OpenSearch verwenden (Start von ``bin/fess`` ohne gesetzte
   ``SEARCH_ENGINE_HTTP_URL``), kopieren Sie zusätzlich die Indexdaten::

       $ cp -r /path/to/old-fess/es/data/. /path/to/fess-15.8.0/es/data/

5. Überprüfen Sie Konfigurationsdifferenzen und passen Sie diese bei Bedarf an

RPM/DEB-Version
---------------

Installieren Sie das Paket der neuen Version::

    # RPM
    $ sudo rpm -Uvh fess-15.8.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.8.0.deb

.. note::

   Bei der RPM-Version sind die Konfigurationsdateien unter ``/etc/fess/*`` als
   ``%config(noreplace)`` registriert und bleiben daher auch beim Upgrade erhalten (die neuen
   Standarddateien werden zusätzlich als ``.rpmnew`` abgelegt). Bei neuen Konfigurationsoptionen ist
   dennoch eine manuelle Anpassung erforderlich.

.. warning::

   Bei der DEB-Version sind die Dateien unter ``/etc/fess/*`` nicht als Conffile registriert (als
   Conffile sind nur ``/etc/default/fess``, ``/etc/init.d/fess`` und
   ``/usr/lib/systemd/system/fess.service`` eingetragen). Beim Ausführen von ``dpkg -i`` werden daher
   Dateien wie ``/etc/fess/fess_config.properties`` durch die Dateien der neuen Version überschrieben.
   Spielen Sie die in Schritt 1 gesicherte Konfiguration nach dem Upgrade erneut ein.
   ``/etc/fess/system.properties`` wird zur Laufzeit erzeugt und ist nicht Teil des Pakets, sodass
   diese Datei nicht überschrieben wird.

Docker-Version
--------------

1. Neue Version der Compose-Dateien herunterladen::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.8.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.8.0/compose/compose-opensearch3.yaml

2. Neue Images herunterladen::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

Schritt 4: Upgrade von OpenSearch
=================================

|Fess| 15.8 unterstützt OpenSearch 3.8.0. Wenn das verbundene OpenSearch älter ist, aktualisieren
Sie es anhand der folgenden Schritte.

.. note::

   Diese Anleitung gilt für die manuelle Verwaltung von OpenSearch bei der TAR.GZ/ZIP-Version und der RPM/DEB-Version.
   Bei der Docker-Version werden OpenSearch und die Plugins durch das Herunterladen der neuen Images in Schritt 3
   gemeinsam aktualisiert, sodass dieser Schritt nicht erforderlich ist.

.. important::

   |Fess| 15.8 nimmt unabhängig davon, ob die Chunk-Vektor-Suche (semantische Suche) genutzt wird,
   immer ``index.knn`` in die Einstellungen des Suchindex und ``content_chunk_vector`` (Typ
   ``knn_vector``) in das Mapping auf. Daher ist das **k-NN-Plugin im verbundenen OpenSearch
   zwingend erforderlich**.

   - Es ist in der Standarddistribution von OpenSearch sowie im Docker-Image bereits enthalten.
   - **In der Minimal-Distribution ist es nicht enthalten, wodurch die Neuerstellung des Index
     fehlschlägt und** |Fess| **nicht starten kann.**
   - In den Indexeinstellungen wird außerdem stets ``knn.derived_source.enabled`` übermittelt. Bei
     älteren OpenSearch-Versionen, die diese Option nicht kennen, schlägt die Indexerstellung
     unabhängig vom k-NN-Plugin fehl.

   Details finden Sie im Abschnitt „Voraussetzungen" von :doc:`../config/search-semantic`.

.. warning::

   Führen Sie Major-Version-Upgrades von OpenSearch vorsichtig durch.
   Es können Index-Kompatibilitätsprobleme auftreten.
   |Fess| 14.x setzt auf OpenSearch der 2.x-Reihe, daher trifft dies bei einem Upgrade von 14.x
   immer zu.

1. Installieren Sie die neue Version von OpenSearch

2. Plugins neu installieren::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-analysis-fess:3.8.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-analysis-extension:3.8.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-minhash:3.8.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-configsync:3.8.0

   .. note::

      Die Versionen dieser Plugins müssen mit der verwendeten OpenSearch-Version übereinstimmen.
      |Fess| 15.8 ist kompatibel mit OpenSearch 3.8.0. Bei Versionsabweichungen schlägt die
      Plugin-Installation fehl.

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

Schritt 5: Start der neuen Version
====================================

TAR.GZ/ZIP-Version::

    $ cd /path/to/fess-15.8.0
    $ ./bin/fess -d -p /path/to/fess-15.8.0/fess.pid

.. note::

   Mit ``-p`` wird eine PID-Datei erstellt, mit der Sie den Prozess beim nächsten Stoppen über
   ``kill $(cat /path/to/fess-15.8.0/fess.pid)`` beenden können.

RPM/DEB-Version::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker-Version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Schritt 6: Funktionsprüfung
============================

1. **Überprüfung der Protokolle**

   Stellen Sie sicher, dass keine Fehler vorliegen.

   TAR.GZ/ZIP-Version::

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

3. **Anmeldung in der Verwaltungsseite**

   Greifen Sie auf http://localhost:8080/admin zu und melden Sie sich mit dem Administratorkonto an.

4. **Versionsüberprüfung**

   Klicken Sie in der Verwaltungsseite auf „Systeminformationen" → „Konfigurationsinformationen" und überprüfen Sie,
   dass ``fess.version`` unter „Systemeigenschaften" die neue Version anzeigt.

5. **Funktionsprüfung der Suche**

   Führen Sie auf der Suchseite eine Suche durch und überprüfen Sie, dass Ergebnisse korrekt zurückgegeben werden.

Schritt 7: Neuerstellung des Index (empfohlen)
===============================================

Bei Major-Version-Upgrades wird die Neuerstellung des Index empfohlen.

.. note::

   Die folgenden Schritte führen den Crawl erneut aus; sie aktualisieren nicht das Index-Mapping
   (Felddefinitionen). Wenn Sie eine Neuindizierung benötigen, die das Mapping aktualisiert — zum
   Beispiel, um die Chunk-Vektor-Suche (semantische Suche) neu zu aktivieren —, führen Sie separat
   die „Neuindizierung" unter „Systeminformationen" → „Wartung" in der Admin-Oberfläche aus. Siehe
   :ref:`semantic-search-migration` (:doc:`../config/search-semantic`) für Details.

1. Überprüfen Sie bestehende Crawl-Zeitpläne
2. Führen Sie „Default Crawler" unter „System" → „Scheduler" aus
3. Warten Sie, bis der Crawl abgeschlossen ist
4. Überprüfen Sie die Suchergebnisse

.. warning::

   Da bei der Neuindizierung der Index mit dem neuen Mapping neu erstellt wird, schlägt dieser
   Vorgang bei OpenSearch ohne k-NN-Plugin fehl. Beachten Sie die Hinweise in Schritt 4.

Migrationsaufgaben speziell für 15.8
====================================

Wenn Sie von 15.7 oder früher auf 15.8 aktualisieren, sind je nach genutzten Funktionen die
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

Ab 15.8 wurde die Funktion des KI-Suchmodus (RAG-Chat) in separate Plugins wie ``fess-llm-ollama``,
``fess-llm-openai`` und ``fess-llm-gemini`` ausgelagert. Installieren Sie das zu Ihrem verwendeten
Anbieter passende Plugin über die Verwaltungsseite unter „System" → „Plugins".

Falls Sie SPNEGO (Windows-integrierte Authentifizierung) genutzt haben
----------------------------------------------------------------------

Ab 15.8 wird eine SPNEGO-Anmeldung abgelehnt, wenn sich die Kerberos-Realm des Client-Principals
von der Realm des Servers unterscheidet. Melden sich Ihre Benutzer aus einer untergeordneten
Domäne einer AD-Domänenstruktur oder aus einer vertrauten Gesamtstruktur an, tragen Sie diese
Realms kommagetrennt in ``spnego.allowed.realms`` ein, entweder über die Verwaltungsseite unter
„System" → „Allgemein" oder in ``app/WEB-INF/conf/system.properties``. Andernfalls werden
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
   „System" → „Allgemein" auf der Verwaltungsseite schreibt bei jedem Speichern sämtliche
   ``spnego.*``-Schlüssel. In einer Installation, in der unter 15.7 auf dieser Seite jemals
   „Aktualisieren" gedrückt wurde, sind daher weiterhin
   ``spnego.allow.unsecure.basic=true`` und ``spnego.allow.localhost=true`` gespeichert. Das
   Upgrade auf 15.8 härtet eine solche Installation nicht: Sie behält das freizügige Verhalten
   stillschweigend bei, und 15.8 protokolliert beim Initialisieren von SPNEGO lediglich eine
   Warnung in ``fess.log``. Öffnen Sie „System" → „Allgemein" (oder bearbeiten Sie
   ``system.properties``) und schalten Sie beide Einstellungen bewusst ab.
   ``spnego.allow.localhost=true`` ist dabei die gefährlichere der beiden Optionen: Die
   SPNEGO-Bibliothek authentifiziert Anfragen vom selben Host dann als Betriebssystembenutzer des
   Servers, ganz ohne Kerberos-Prüfung, was hinter einem Reverse-Proxy auf demselben Host unsicher
   ist.

Falls Sie SAML-Authentifizierung (SSO) genutzt haben
----------------------------------------------------

Ab 15.8 bindet |Fess| jede SAML-Antwort an die ID der von ihm gesendeten AuthnRequest, sodass
IdP-initiiertes (unaufgefordertes) SSO nicht mehr funktioniert. Eine Anmeldung, die von einer
|Fess|-Kachel in einem IdP-Portal wie dem Okta-Dashboard oder dem Portal „Meine Apps" von
Microsoft Entra ID aus gestartet wird, hat keine zugehörige AuthnRequest und wird abgelehnt. Bis
15.7 funktionierte dies, weil |Fess| die nicht zuordenbare Antwort an den IdP zurückschickte und
der IdP sofort eine angeforderte Assertion lieferte. Wenn Sie auf der IdP-Seite eine Kachel
anlegen, lassen Sie diese auf den |Fess|-Endpunkt ``/sso/`` verweisen, damit die Anmeldung
SP-initiiert erfolgt.

Zudem sendet der IdP die Assertion als seitenübergreifenden POST zurück, weshalb
``tomcat.sameSiteCookies`` in ``tomcat_config.properties`` auf ``none`` gesetzt werden muss. Mit
dem ausgelieferten Standardwert ``lax`` wird das Sitzungs-Cookie bei dieser Anfrage nicht
mitgesendet und die SAML-Anmeldung kann nicht abgeschlossen werden. Diese Datei liegt beim
ZIP-Paket unter ``lib/classes/`` und bei den DEB-/RPM-Paketen unter ``/etc/fess/``; nach der
Änderung muss |Fess| neu gestartet werden. Browser akzeptieren ``none`` nur bei einem Cookie, das
auch das Attribut ``Secure`` trägt, sodass |Fess| über HTTPS bereitgestellt werden muss. Bis 15.7
führte dieselbe Fehlkonfiguration nicht zu einem klaren Fehler, sondern zu einer endlosen
Weiterleitungsschleife zum IdP; prüfen Sie die Einstellung daher auch bei einer Installation, die
zu funktionieren schien. In 15.8 schlägt die Anmeldung einmalig fehl, statt in einer Schleife zu
laufen. Einzelheiten finden Sie unter :doc:`../config/sso-saml`.

Falls Sie Microsoft Entra ID (Azure AD) genutzt haben
-----------------------------------------------------

Ab 15.8 lautet der Standardwert des beim Autorisierungsendpunkt angeforderten Response-Modus
``query`` statt ``form_post``. Bis 15.7 wurde der Callback als websiteübergreifender POST
zurückgegeben, und beim |Fess|-Standardwert ``tomcat.sameSiteCookies = lax`` wird das
Sitzungscookie dabei nicht mitgesendet, sodass ``tomcat.sameSiteCookies = none`` erforderlich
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
läuft, weist die Suchseite darauf hin, und bei einer nicht vollständig gelungenen Auflösung zeigt
sie einen anderen Hinweis — die Auflösung gilt nur dann als erfolgreich, wenn sowohl die Abfrage
der direkten Mitgliedschaften als auch der Durchlauf der verschachtelten Gruppen gelungen ist. Die
Auflösung wird bei jeder Erneuerung des Zugriffstokens erneut angestoßen, und ein späterer Erfolg
lässt den Hinweis verschwinden; für eine Sitzung, die länger als die Gültigkeitsdauer des Tokens
besteht, ist ein Fehlschlag daher nicht endgültig. Um es sofort erneut zu versuchen, melden Sie
sich ab und anschließend wieder an. Einzelheiten finden Sie unter :doc:`../config/sso-entraid`.

Eine Folge der Auflösung im Hintergrund: Bis die Auflösung eintrifft, sind die aufgelösten Rollen
des Benutzers noch nicht bekannt. Ein Administrator wird deshalb zur Suchseite statt zum Dashboard
der Verwaltungsseite weitergeleitet, und wer in diesem Zeitfenster eine Seite der Verwaltungsseite
öffnet, landet wieder auf der Suchseite. Das Zeitfenster umfasst bis zu etwa eine Sekunde
Planungsverzögerung zuzüglich der Aufrufe von Microsoft Graph selbst — einer für die direkten
Mitgliedschaften, dann je einer pro dieser Gruppen für den Durchlauf der verschachtelten Gruppen,
nacheinander und bei kaltem Cache abgesetzt —, es wächst also mit der Anzahl der Gruppen des
Benutzers. In diesem Zeitfenster wird der Zugriff immer nur verweigert, niemals gewährt, und es
ist keine Konfiguration nötig, um es zu überbrücken: Die Autorisierung wird bei jeder Anfrage
derselben Sitzung erneut ausgewertet, sodass sich die Verwaltungsseiten nach Abschluss der
Auflösung ohne erneute Anmeldung normal öffnen lassen.

.. warning::

   Verkürzen Sie dieses Zeitfenster nicht, indem Sie die |Fess|-Administratorrolle in
   ``entraid.default.roles`` eintragen. Diese Eigenschaft ist ein einzelner globaler Wert, den
   |Fess| bei der Anmeldung auf jeden Entra ID-Benutzer anwendet und bei jeder späteren Auflösung
   erneut anwendet; sie würde jedem Benutzer im Mandanten dauerhafte
   |Fess|-Administratorrechte verleihen.

Bei Verwendung von LDAP / Active Directory
------------------------------------------

Ab 15.8 ist der Berechtigungsname einer Gruppe oder Rolle der Wert des RDN des Eintrags und nicht
mehr ein Ausschnitt des DN-Textes. Eine Gruppe, deren CN ein im DN maskiertes Zeichen enthält --
üblicherweise ein Komma --, erhält daher einen anderen Berechtigungsnamen als in 15.7.

.. list-table::
   :header-rows: 1

   * - DN des Gruppeneintrags
     - Berechtigungsname bis 15.7
     - Berechtigungsname in 15.8
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

Bis 15.7 fielen mehrere Gruppen, die bis zum Komma übereinstimmen, auf denselben Berechtigungsnamen
zusammen. Mitglieder von ``Sales, EMEA`` und ``Sales, APAC`` konnten daher die Dokumente der jeweils
anderen Gruppe und der Gruppe ``Sales`` lesen. In 15.8 erhält jede Gruppe ihren eigenen
Berechtigungsnamen, und dieser gruppenübergreifende Zugriff tritt nicht mehr auf.

Im Gegenzug sind **Dokumente, die unter dem alten Berechtigungsnamen indexiert wurden, für
Mitglieder dieser Gruppe nicht mehr sichtbar**. Enthält die Berechtigungseinstellung einer
Crawl-Konfiguration einen alten Berechtigungsnamen, aktualisieren Sie ihn auf den neuen und crawlen
(oder reindexieren) Sie erneut. Wenn Sie keine Gruppe verwenden, deren CN ein Komma oder ein anderes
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

In 15.8 haben vier Konfigurationsschlüssel ihr Präfix ``api.v2.`` verloren. Werte, Standardwerte
und Verhalten bleiben unverändert, **es gibt jedoch keinen abwärtskompatiblen Aliasnamen**: Eine
unter dem alten Namen belassene Einstellung wird ohne Warnung ignoriert, und stattdessen greift
der mitgelieferte Standardwert.

.. list-table::
   :header-rows: 1

   * - Bis 15.7
     - 15.8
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
``POST /api/v2/chat/stream`` auf das Modell wartet - eine verlorene Einstellung fällt daher im
KI-Suchmodus auf. Der letzte Schlüssel wurde auch aus Gründen der Genauigkeit umbenannt: Er
begrenzt den Wert ``rt`` eines Klickprotokolls, der ein Zeitstempel und keine Antwortzeit ist.


Aktualisierung der Plugin-Versionen
-----------------------------------

Die unter ``app/WEB-INF/plugin/`` installierten Plugins müssen durch die zur |Fess|-Version
passenden Versionen ersetzt werden. Wenn Sie bei der Docker-Version ``FESS_PLUGINS`` angeben,
aktualisieren Sie den Versionsanteil entsprechend, z. B. ``fess-ds-wikipedia:15.8.0``.

Rollback-Verfahren
==================

Bei fehlgeschlagenem Upgrade können Sie mit folgenden Schritten ein Rollback durchführen.

Schritt 1: Stopp der neuen Version
-----------------------------------

::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Schritt 2: Wiederherstellung der alten Version
-----------------------------------------------

Stellen Sie Konfigurationsdateien und Daten aus dem Backup wieder her.

Bei RPM/DEB-Version::

    $ sudo rpm -Uvh --oldpackage fess-<old-version>.rpm

oder::

    $ sudo dpkg -i fess-<old-version>.deb

Schritt 3: Datenwiederherstellung
----------------------------------

.. warning::

   **Lag das Wörterbuchverzeichnis vor dem Upgrade außerhalb des Konfigurationsverzeichnisses von OpenSearch, kehren Sie zur zuvor verwendeten OpenSearch-Version zurück, nicht zu 3.8.0 oder neuer.** Die Anleitungen für 15.7 und früher legten ``configsync.config_path`` unter das Datenverzeichnis; dies betrifft also nach ihnen eingerichtete Installationen und hat dann Vorrang vor jeder anderen OpenSearch-Version, die in diesem Ablauf genannt wird. OpenSearch ab 3.8.0 lehnt Dateien außerhalb seines Konfigurationsverzeichnisses ab, sodass die Indizes, die die Wörterbücher verwenden, nach einer Wiederherstellung dort rot bleiben (``Resource path must be inside config directory``).

   Haben Sie das alte OpenSearch samt Datenverzeichnis unverändert aufbewahrt, starten Sie es wieder; eine Wiederherstellung ist dann nicht nötig. Andernfalls geben Sie dem älteren OpenSearch, mit den Plugins seiner Version, ein leeres Datenverzeichnis und setzen ``configsync.config_path`` auf den alten Wert. Beim Leeren des Datenverzeichnisses gehen die Wörterbuchdateien verloren, und ein ohne sie wiederhergestellter Index bleibt rot. Kopieren Sie sie deshalb vor der Wiederherstellung von dort zurück, wohin das Upgrade sie verschoben hat. Haben Sie nach dem Upgrade Wörterbücher geändert, nehmen Sie die Dateien stattdessen aus einer vor dem Upgrade erstellten Sicherung. Für die RPM/DEB-Version::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   Für die ZIP-Version kopieren Sie ``config/dictionary/`` des neueren OpenSearch. Stellen Sie dann wie unten beschrieben wieder her.

Wiederherstellung aus Snapshot. OpenSearch muss laufen und |Fess| gestoppt sein:

1. Starten Sie OpenSearch::

       $ sudo systemctl start opensearch.service

   Bei der TAR.GZ/ZIP-Version starten Sie es mit ``bin/opensearch -d`` im OpenSearch-Verzeichnis (unter Windows mit ``bin\opensearch.bat``).

   Prüfen Sie vor dem Löschen, dass der Snapshot vorhanden ist und sein ``state`` ``SUCCESS`` lautet. Auf einem OpenSearch, auf dem das Repository nicht registriert ist (zum Beispiel mit leerem Datenverzeichnis), registrieren Sie es zuerst (siehe „Schritt 1: Daten-Backup“)::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. Ein Snapshot lässt sich nicht über einen vorhandenen Index wiederherstellen. Löschen Sie daher
   zuerst jeden |Fess|-Index, auch die nach dem Upgrade (zum Beispiel durch eine Neuindizierung)
   erstellten, sowie den Index ``configsync``, den das OpenSearch-Plugin anlegt. Löschen Sie nur die
   Indizes, die im Snapshot enthalten sind, bleibt ein durch die Neuindizierung erstellter Index
   zurück, ``fess.search`` zeigt auf zwei Indizes, und das alte |Fess| startet nicht::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   Führen Sie den zweiten Befehl für jeden Index aus, den der erste auflistet.

3. Stellen Sie den Snapshot wieder her und geben Sie dabei die wiederherzustellenden Indizes an::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   Ein Snapshot, der wie in Schritt 1 erstellt wurde, enthält alle Indizes des Clusters, auch Systemindizes von OpenSearch-Plugins wie ``.plugins-ml-config`` oder ``.opensearch-sap-log-types-config``. Ein solcher Index ist im laufenden Cluster geöffnet, daher wird eine Wiederherstellung ohne die Einstellung ``indices`` mit ``cannot restore index [<index>] because an open index with same name already exists`` abgelehnt. Mit der Einstellung werden nur die |Fess|-Indizes und der Index ``configsync`` wiederhergestellt.

Oder Wiederherstellung des Verzeichnisses aus dem Backup (verwenden Sie den Namen des Archivs, das Sie in Schritt 1 erstellt haben). Prüfen Sie zuerst das Archiv und fahren Sie nur fort, wenn dieser Befehl einen Pfad ausgibt, der mit ``var/lib/opensearch/nodes/`` beginnt (verwenden Sie Ihre eigenen Pfade, falls sie abweichen)::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

Stellen Sie es dann wieder her::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

Setzen Sie bei der Docker-Version zunächst die Compose-Dateien der alten Version wieder ein und
stellen Sie dann den Inhalt der Volumes wieder her::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Die über die Verwaltungsseite heruntergeladenen Konfigurationsdaten können nach dem Start von
   |Fess| über die Upload-Funktion auf der Seite „Systeminformationen" → „Sicherung" erneut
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
   Datei vor dem Start direkt am vorgesehenen Ort (TAR.GZ/ZIP-Version: ``app/WEB-INF/conf/``,
   RPM/DEB-Version: ``/etc/fess/``).

.. note::

   Der Import wird asynchron ausgeführt, und auf dem Bildschirm wird lediglich angezeigt, dass er
   gestartet wurde. Ob der Import tatsächlich erfolgreich war, überprüfen Sie anhand von
   ``fess.log``.

Schritt 4: Start und Überprüfung des Dienstes
----------------------------------------------

::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Überprüfen Sie den Betrieb und stellen Sie sicher, dass alles wieder normal läuft.

Häufig gestellte Fragen
=======================

F: Ist ein Upgrade ohne Ausfallzeit möglich?
---------------------------------------------

A: Ein Upgrade von |Fess| erfordert einen Dienststopp. Um die Ausfallzeit zu minimieren, sollten Sie Folgendes in Betracht ziehen:

- Überprüfung der Vorgehensweise in der Testumgebung im Voraus
- Backup im Voraus erstellen
- Ausreichend Wartungszeit einplanen

F: Muss auch OpenSearch aktualisiert werden?
---------------------------------------------

A: Für jede |Fess|-Version ist eine bestimmte OpenSearch-Version vorgesehen.
|Fess| 15.8 unterstützt OpenSearch 3.8.0.
Da die |Fess|-spezifischen OpenSearch-Plugins wie ``opensearch-analysis-fess`` exakt mit der
OpenSearch-Version übereinstimmen müssen, aktualisieren Sie beim Upgrade von OpenSearch die Plugins
auf die entsprechende Version (3.8.0).

|Fess| 15.8 setzt außerdem zwingend das k-NN-Plugin voraus und sendet in den Indexeinstellungen
stets ``knn.derived_source.enabled``. Mit einem älteren OpenSearch schlägt die Erstellung neuer
Indizes fehl, sodass ein Upgrade von OpenSearch faktisch erforderlich ist. Details finden Sie in
Schritt 4.

F: Muss der Index neu erstellt werden?
---------------------------------------

A: Bei einem Minor-Version-Upgrade von |Fess| (15.x → 15.8) ist dies normalerweise nicht
erforderlich, sofern Sie die Chunk-Vektor-Suche nicht nutzen. Der bestehende Index kann unverändert
weiterverwendet werden, und da Optionen wie ``content_chunker.enabled`` standardmäßig deaktiviert
sind, ändert sich das Verhalten nicht.

In folgenden Fällen ist eine Neuerstellung bzw. Neuindizierung erforderlich:

- **Wenn Sie die Chunk-Vektor-Suche (semantische Suche) neu aktivieren**: Da das neue Mapping bei
  bestehenden Indizes nicht übernommen wird, ist eine Neuindizierung zwingend erforderlich. Details
  finden Sie unter :ref:`semantic-search-migration` (:doc:`../config/search-semantic`).
- **Beim Upgrade von 14.x**: Da OpenSearch dabei ein Major-Version-Upgrade von 2.x auf 3.x
  durchläuft, wird die Neuerstellung des Index empfohlen.

.. warning::

   Vorgänge, die einen Index neu anlegen (einschließlich der Neuindizierung), schlagen bei
   OpenSearch ohne k-NN-Plugin fehl. Beachten Sie die Hinweise in Schritt 4.

F: Nach dem Upgrade werden keine Suchergebnisse angezeigt
----------------------------------------------------------

A: Überprüfen Sie Folgendes:

1. Überprüfen Sie, ob OpenSearch läuft
2. Überprüfen Sie, ob Indizes vorhanden sind (``curl http://localhost:9200/_cat/indices``)
3. Crawl erneut ausführen

Nächste Schritte
================

Nach Abschluss des Upgrades:

- :doc:`run` - Überprüfung von Start und Erstkonfiguration
- :doc:`security` - Überprüfung der Sicherheitseinstellungen
- :doc:`../config/search-semantic` - Konfiguration und Migrationsschritte für die
  Chunk-Vektor-Suche (semantische Suche)
- Überprüfung neuer Funktionen in den Release Notes
