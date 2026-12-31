=========
Wartung
=========

Übersicht
=========

Die Wartungsseite wird verwendet, wenn Systemdatenoperationen ausgeführt werden.

|image0|

Bedienung
=========

.. note::

   Mit Ausnahme des Diagnose-Downloads werden die Operationen auf dieser Seite nicht gestartet, solange auf irgendeiner Instanz ein Job läuft; die Meldung nennt die laufenden Jobs. Warten Sie, bis diese beendet sind, oder stoppen Sie sie, und versuchen Sie es erneut. Auch Jobs, die jede Minute ausgeführt werden, wie ``Thumbnail Generator``, zählen, während sie laufen; wird ein solcher genannt, versuchen Sie es nach einigen Sekunden erneut. Ein Job, der auf einer gestoppten oder neu gestarteten Instanz lief, zählt noch bis zu ``coordinator.heartbeat.ttl`` (standardmäßig 3 Minuten) als laufend.

Neuindizierung
--------------

Sie können einen neuen Index aus dem vorhandenen |Fess|-Index neu erstellen.
Führen Sie dies aus, wenn Sie das Index-Mapping ändern möchten.

.. note::

   Während eine Neuindizierung läuft, schlagen Jobs fehl, die Dokumente schreiben: die Crawl-Jobs (etwa ``Default Crawler``), ``Content Chunk Vector Indexer``, ``Tag Updater``, ``Label Updater`` sowie ``Score Updater``, wenn ein Score-Booster konfiguriert ist. Führen Sie sie nach der Neuindizierung erneut aus, oder warten Sie auf den nächsten Zeitplan.


Konfigurationsparameter
-----------------------

Aliase ersetzen
:::::::::::::::

Durch Aktivierung können Sie nach Abschluss der Neuindizierung die Aliasse fess.search und fess.update, die dem vorhandenen Index zugewiesen sind, auf den neuen Index umstellen.


Wörterbücher zurücksetzen
:::::::::::::::::::::::::

Durch Aktivierung können Sie die Wörterbuchkonfiguration zurücksetzen.

Ist ``search_engine.type`` auf ``vanilla`` oder ``aws`` gesetzt, wird dieser Eintrag nicht angezeigt.


Anzahl der Shards
:::::::::::::::::

Sie können die OpenSearch-Shard-Anzahl (index.number_of_shards) angeben.


Replikate automatisch erweitern
:::::::::::::::::::::::::::::::

Sie können die maximale OpenSearch-Replikatanzahl (index.auto_expand_replicas) angeben.


Konfigurationsindex neu erstellen
----------------------------------

Sie können Konfigurationsindizes (fess_config, fess_user, fess_log) mit den neuesten Mappings neu erstellen.
Dieser Vorgang wird im Hintergrund ausgeführt. Bitte erstellen Sie vor der Ausführung eine Sicherungskopie Ihrer Konfiguration.

Während fess_config oder fess_user neu erstellt wird, werden Änderungen an Einstellungen und Benutzern nicht angenommen. Änderungen in der Administrationsoberfläche und über die Admin API werden abgelehnt (die Admin API antwortet mit HTTP 503), ausgenommen das Stoppen eines Jobs und die Wartungsoperationen. Auch Änderungen an Passwort, Passkeys, Favoriten und Tags über die v2 API erhalten 503. Auch die vom Anmeldebildschirm verlangte Passwortänderung wird abgelehnt. In dieser Zeit werden keine Jobs gestartet. Suche, Chat und die Anmeldung mit Passwort funktionieren weiterhin; eine Anmeldung mit Passkey kann fehlschlagen. Nehmen Sie die Änderung nach Abschluss der Neuerstellung erneut vor.

Zielindizes
:::::::::::

Wählen Sie die neu zu erstellenden Indizes aus. Sie können aus fess_config, fess_user und fess_log wählen.

Standarddaten laden
:::::::::::::::::::

Durch Aktivierung werden bei der Neuerstellung Standarddaten geladen. Vorhandene Dokumente werden nicht überschrieben.

Wenn die Neuerstellung fehlschlägt
::::::::::::::::::::::::::::::::::

Bei der Neuerstellung wird der ursprüngliche Index in einen Index namens ``<Indexname>.backup.<Zeitstempel>`` kopiert, neu angelegt und anschließend aus dieser Kopie wiederhergestellt. Stimmt die Anzahl der wiederhergestellten Dokumente nicht überein oder kann der Index nicht neu angelegt werden, wird die Sicherung nicht gelöscht, und ``fess.log`` enthält eine Meldung wie die folgende. Führen Sie die folgenden Schritte aus, wenn das Protokoll auf diese Weise eine Sicherung nennt (``Keeping backup:``).

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

Wird eine Neuerstellung unterbrochen, etwa weil der Prozess zwangsweise beendet wird, kann eine Sicherung zurückbleiben, ohne dass eine solche Meldung geschrieben wird. Sie ist dann unter Umständen die einzige vollständige Kopie der Dokumente. Gehen Sie nach denselben Schritten vor und entnehmen Sie die Index- und Sicherungsnamen der Liste aus Schritt 1. Führt Schritt 1 keine Sicherung auf, gibt es nichts zurückzukopieren: Führen Sie die Neuerstellung mit denselben Zielindizes erneut aus.

.. warning::

   Führen Sie die Neuerstellung erst wieder aus, nachdem Sie die Wiederherstellung abgeschlossen haben. Sonst dient der unvollständige Index als Quelle, und die fehlenden Dokumente kommen auch dann nicht zurück, wenn die Neuerstellung erfolgreich ist. Haben Sie sie bereits erneut ausgeführt und gibt es mehrere Sicherungen eines Index, verwenden Sie die Sicherung und die Protokollmeldung des ersten fehlgeschlagenen Laufs.

   Sperren Sie den externen Zugriff, bis die Dokumente zurückkopiert sind, wenn die Meldung ``Failed to recreate index`` lautet (oder die Neuerstellung unterbrochen wurde) und ``fess_user.user`` in der Liste fehlt oder nach der Sicherung erstellt wurde, oder wenn Sie ``fess_user.user`` in Schritt 3 neu anlegen. Er kann beim Start von |Fess| oder auch ohne Neustart durch einen von |Fess| ausgeführten Job mit den Standarddaten angelegt werden, sodass sich der Benutzer ``admin`` mit dem Initialpasswort anmelden kann.

Wenn die Benutzerdaten nicht wiederhergestellt werden konnten, ist eine Anmeldung an der Administrationsoberfläche unter Umständen nicht möglich. Die folgenden Schritte greifen daher direkt auf OpenSearch zu. Ersetzen Sie ``http://localhost:9200`` durch Ihren Endpunkt und geben Sie bei Bedarf Optionen zur Authentifizierung an, etwa ``-u`` von curl. Verwenden Sie die Index- und Sicherungsnamen aus dem Protokoll.

Die Kopiervorgänge der Neuerstellung laufen in OpenSearch und können weiterlaufen, nachdem |Fess| gestoppt wurde. Warten Sie vor Schritt 1, bis kein Kopiervorgang mehr läuft, also bis ``nodes`` in der Antwort auf die folgende Anfrage leer ist. Früher verglichene Dokumentanzahlen können irreführen, und ein Index, der gelöscht wird, während noch hineinkopiert wird, kann mit automatisch erzeugten Mappings neu entstehen.

.. code-block:: bash

    curl "http://localhost:9200/_tasks?actions=*reindex&pretty"

1. Prüfen Sie die Anzahl der Dokumente und das Erstellungsdatum der Indizes.

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. Vergleichen Sie in der Liste Erstellungsdatum und Dokumentanzahl des Index mit denen seiner Sicherung. In jedem der folgenden Fälle enthält der Index die Dokumente bereits. Überspringen Sie die Schritte 3 und 4 und fahren Sie mit Schritt 5 fort.

   - Die Meldung lautet ``Failed to recreate index``, oder das Protokoll enthält für diese Sicherung keine Meldung mit ``Keeping backup:`` (etwa nach einer unterbrochenen Neuerstellung), und der Index wurde vor der Sicherung erstellt. Es ist der ursprüngliche Index, der nicht gelöscht wurde.
   - Die Meldung lautet ``Document count mismatch``, und der Index steht in der Liste. Die Dokumente sind wiederhergestellt.
   - Das Protokoll enthält für diese Sicherung keine Meldung mit ``Keeping backup:``, der Index wurde nach der Sicherung erstellt, er hat mindestens so viele Dokumente wie die Sicherung, und er enthält Ihre eigenen Daten aus der Zeit vor der Neuerstellung, etwa Ihre Einstellungen und Benutzer, nicht nur die Standarddaten. Er ist wiederhergestellt. Die Standarddaten können dieselbe Anzahl haben wie die Sicherung (bei ``fess_user.user`` ist es nur der Benutzer ``admin``), die Anzahl allein zeigt das also nicht.

   Trifft keiner der Fälle zu oder sind Sie nicht sicher, fahren Sie mit Schritt 3 fort.

3. Fehlt der Index in der Liste, starten Sie |Fess| neu. Beim Start wird der Index mit den richtigen Mappings und den Standarddaten angelegt. Ist der Index vorhanden, prüfen Sie seine Mappings.

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   Sind die Mappings leer oder ist ein Feld, das in der Sicherung ``keyword`` ist, als ``text`` angelegt, stoppen Sie |Fess|, löschen Sie diesen Index und starten Sie |Fess| erneut. Beim Löschen geht verloren, was seit der Neuerstellung in den Index geschrieben wurde; kopieren Sie ihn daher vorher in einen Index mit anderem Namen, falls Sie das benötigen. Sind die Mappings richtig, behalten Sie den Index, auch wenn Dokumente fehlen: Schritt 4 fügt sie hinzu.

   Führen Sie Schritt 4 nicht aus, solange der Index nicht vorhanden ist. Die Mappings würden automatisch erzeugt, und |Fess| würde nicht korrekt funktionieren.

4. Kopieren Sie die Dokumente aus der Sicherung zurück und prüfen Sie, dass ``failures`` in der Antwort leer ist. Verwenden Sie die erste Anfrage unten für einen Index, der nur die Standarddaten enthält, etwa weil |Fess| ihn beim Start neu angelegt hat: Er ist nicht wiederhergestellt. Verwenden Sie die zweite Anfrage für einen Index, der Ihre eigenen Daten, aber weniger Dokumente als die Sicherung enthält, oder wenn Sie nicht sicher sind: Dann können Dokumente fehlen.

   Die erste Anfrage überschreibt Dokumente mit derselben ID mit denen der Sicherung, und nach der Neuerstellung gelöschte Dokumente sind wieder vorhanden. Standarddaten, die nicht in der Sicherung enthalten sind, etwa ein von Ihnen gelöschter Benutzer ``admin``, bleiben nach dem Kopieren erhalten. Passen Sie dies bei Bedarf an. Wurde der Index seit dem Erstellen der Sicherung geändert, sichern Sie ihn zuerst, etwa durch Kopieren in einen Index mit anderem Namen, oder verwenden Sie die zweite Anfrage.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   Die zweite Anfrage fügt nur die fehlenden Dokumente hinzu. Bereits vorhandene Dokumente bleiben unverändert, auch die Standarddaten, die |Fess| beim Start lädt: der Benutzer ``admin``, die Rollen ``admin`` und ``guest`` und die Standard-Jobs des Schedulers. Ihre Änderungen daran stehen dann nur in der Sicherung; vergleichen Sie sie, bevor Sie die Sicherung löschen. Gelöschte Dokumente sind auch hierbei wieder vorhanden.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"conflicts":"proceed","source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user","op_type":"create"}}'

   Wenn Sie ``fess_config.scheduled_job`` zurückkopiert haben, starten Sie |Fess| anschließend auf allen Instanzen neu. Ein Job, dessen geplanter Zeitpunkt eintritt, während er im Index fehlt, wird aus der Zeitplanung entfernt. Das Zurückkopieren in den Index allein genügt nicht, damit er wieder nach Zeitplan ausgeführt wird.

5. Prüfen Sie die Anzahl der Dokumente, die Anmeldung und Ihre Einstellungen und löschen Sie anschließend die Sicherung. Behalten Sie sie, wenn der Index weniger Dokumente als die Sicherung hat und Sie diese nicht selbst gelöscht haben.

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

   Wurde die Neuerstellung unterbrochen, führen Sie sie erneut aus, nachdem Sie alle aufgelisteten Sicherungen abgearbeitet haben, und wählen Sie dabei dieselben Zielindizes (wird zum Beispiel nur ``fess_config`` neu erstellt, bleibt ein ``fess_user``-Index gesperrt). Ein Benutzerindex kann weiterhin Schreibzugriffe ablehnen, sodass das Speichern von Benutzern, Rollen oder Gruppen fehlschlägt. Die erneute Neuerstellung behebt dies. Bis zu ``coordinator.heartbeat.ttl`` (standardmäßig 3 Minuten) nach dem Stopp von |Fess| kann die Anfrage abgelehnt werden, weil die Neuerstellung noch als laufend gilt; versuchen Sie es dann später erneut.

Dokumentenindex neu laden
-------------------------

Sie können den Dokumentenindex neu laden, um die Indexkonfiguration zu übernehmen.
Auf diesem Weg werden auch Wörterbuchänderungen für die Suche übernommen: Die gespeicherten
Wörterbücher werden in ihre Dateien in OpenSearch geschrieben, dann wird der Index, auf den der
Alias ``fess.update`` zeigt, geschlossen und geöffnet. Solange der Index geschlossen ist, kann er
nicht durchsucht werden. Siehe :ref:`dict-apply-changes`.

Ist ``search_engine.type`` auf ``vanilla`` oder ``aws`` gesetzt, wird diese Funktion nicht angezeigt.


Crawler-Index
-------------

Sie können den fess_crawler-Index (Crawling-Informationen) löschen.
Führen Sie dies nicht während der Crawler-Ausführung aus.


Diagnose
--------

Sie können eine ZIP-Datei für die Diagnose herunterladen. Die ZIP-Datei enthält im Verzeichnis ``log<yyyyMMddHHmm>/`` die folgenden Dateien.

- ``*.log`` und ``*.log.gz`` aus dem Protokollverzeichnis (``fess.log``, ``fess-crawler.log``, ``audit.log``, ``searchlog.log`` usw.)
- ``system.properties`` (Systemeinstellungen) und ``fess_config.properties`` (Anwendungseinstellungen)
- ``fess_basic_config.bulk`` (Inhalt der Konfigurationsindizes, etwa Crawl-Einstellungen, Authentifizierungseinstellungen und Labels; die Zugriffstoken der Admin-API sind nicht enthalten)
- ``es_cat_*.txt`` und ``es_*.json`` (Ausgabe der ``_cat``-APIs von OpenSearch sowie der Zustand von Cluster, Knoten und Tasks)

Das Hochladen der ``fess_basic_config.bulk`` aus dieser ZIP-Datei stellt nichts wieder her; verwenden Sie zum Übertragen der Einstellungen die Dateien, die Sie auf der Seite :doc:`backup-guide` herunterladen.

In ``system.properties`` und ``fess_config.properties`` werden geheime Werte nach derselben Regel wie in der Ansicht Systeminformationen durch ``XXXXXXXX`` ersetzt. Dazu gehören zum Beispiel der geheime Speicherschlüssel, Webhook-URLs (Slack und Google Chat), SSO-Client-Secrets, API-Schlüssel für LLM und Embedding sowie der Verschlüsselungsschlüssel der Anwendung (``app.cipher.key``). Die Schlüssel bleiben erhalten, sodass weiterhin erkennbar ist, welche Einstellungen vorhanden sind.

.. note::

   Protokolldateien werden nicht maskiert. In ``fess_basic_config.bulk`` werden die folgenden Werte durch ``XXXXXXXX`` ersetzt: die Werte von Anforderungsheadern, die Passwörter der Web-Authentifizierung und der Datei-Authentifizierung, die Werte der ``name=value``-Zeilen in Parametern und Datenspeicher-Skripten (Zeilen in anderer Form vollständig), die Skripte geplanter Jobs, ein als Ersetzung einer Pfadzuordnung verwendetes Skript (nach dem Namen der Engine) sowie die Werte von Abfrageparametern in den URLs und Pfaden der Crawl-Einstellungen, Pfadzuordnungen und Labels. Die Benutzerinformationen (``user:password@``) in diesen URLs und Pfaden werden entfernt. Zugriffstoken werden nicht ausgegeben. Alles andere wird so ausgegeben, wie es gespeichert ist. Prüfen Sie den Inhalt, bevor Sie die ZIP-Datei an Dritte weitergeben.

.. |image0| image:: ../../../resources/images/de/15.11/admin/maintenance-1.png
