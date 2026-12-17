=========
Wartung
=========

Übersicht
=========

Die Wartungsseite wird verwendet, wenn Systemdatenoperationen ausgeführt werden.

|image0|

Bedienung
=========

Neuindizierung
--------------

Sie können einen neuen Index aus dem vorhandenen Fess-Index neu erstellen.
Führen Sie dies aus, wenn Sie das Index-Mapping ändern möchten.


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

.. warning::

   Führen Sie die Neuerstellung erst wieder aus, nachdem Sie die Wiederherstellung abgeschlossen haben. Sonst dient der unvollständige Index als Quelle, und die fehlenden Dokumente kommen auch dann nicht zurück, wenn die Neuerstellung erfolgreich ist.

   Lautet die Meldung ``Failed to recreate index`` und fehlt ``fess_user.user`` in der Liste oder wurde er nach der Sicherung erstellt, sperren Sie den externen Zugriff, bis die Dokumente zurückkopiert sind. Auch ohne Neustart kann ein von Fess ausgeführter Job den Index mit den Standarddaten anlegen, sodass sich der Benutzer ``admin`` mit dem Initialpasswort anmelden kann.

Wenn die Benutzerdaten nicht wiederhergestellt werden konnten, ist eine Anmeldung an der Administrationsoberfläche unter Umständen nicht möglich. Die folgenden Schritte greifen daher direkt auf OpenSearch zu. Ersetzen Sie ``http://localhost:9200`` durch Ihren Endpunkt und geben Sie bei Bedarf Optionen zur Authentifizierung an, etwa ``-u`` von curl. Verwenden Sie die Index- und Sicherungsnamen aus dem Protokoll.

1. Prüfen Sie die Anzahl der Dokumente und das Erstellungsdatum der Indizes.

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. Vergleichen Sie in der Liste Erstellungsdatum und Dokumentanzahl des Index mit denen seiner Sicherung. In den beiden folgenden Fällen enthält der Index die Dokumente bereits. Überspringen Sie die Schritte 3 und 4 und fahren Sie mit Schritt 5 fort.

   - Die Meldung lautet ``Failed to recreate index``, und der Index wurde vor der Sicherung erstellt. Es ist der ursprüngliche Index, der nicht gelöscht wurde.
   - Die Meldung lautet ``Document count mismatch``, und der Index enthält mindestens so viele Dokumente wie die Sicherung.

   Trifft keiner der Fälle zu, fahren Sie mit Schritt 3 fort.

3. Fehlt der Index in der Liste, starten Sie Fess neu. Beim Start wird der Index mit den richtigen Mappings und den Standarddaten angelegt. Ist der Index vorhanden, prüfen Sie seine Mappings.

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   Sind die Mappings leer oder ist ein Feld, das in der Sicherung ``keyword`` ist, als ``text`` angelegt, stoppen Sie Fess, löschen Sie diesen Index und starten Sie Fess erneut.

   Führen Sie Schritt 4 nicht aus, solange der Index nicht vorhanden ist. Die Mappings würden automatisch erzeugt, und Fess würde nicht korrekt funktionieren.

4. Kopieren Sie die Dokumente aus der Sicherung zurück und prüfen Sie, dass ``failures`` in der Antwort leer ist.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   Dokumente mit derselben ID werden durch die der Sicherung überschrieben, und nach der Neuerstellung gelöschte Dokumente sind wieder vorhanden. Nur wenn die Meldung ``Failed to restore`` lautet und Fess seit der Neuerstellung nicht neu gestartet wurde (auch nicht in Schritt 3), können Sie ``"op_type":"create"`` in ``dest`` und ``"conflicts":"proceed"`` in der Anfrage ergänzen: Dann werden nur fehlende Dokumente kopiert, und nach der Neuerstellung vorgenommene Änderungen bleiben erhalten. In allen anderen Fällen blieben damit die Standarddaten erhalten, statt die Sicherung zu kopieren. Standarddaten, die nicht in der Sicherung enthalten sind, etwa ein von Ihnen gelöschter Benutzer ``admin``, bleiben nach dem Kopieren erhalten. Löschen Sie sie bei Bedarf.

5. Prüfen Sie die Anzahl der Dokumente, die Anmeldung und Ihre Einstellungen und löschen Sie anschließend die Sicherung.

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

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

In ``system.properties`` und ``fess_config.properties`` werden geheime Werte nach derselben Regel wie in der Ansicht Systeminformationen durch ``XXXXXXXX`` ersetzt. Dazu gehören zum Beispiel der geheime Speicherschlüssel, Webhook-URLs (Slack und Google Chat), SSO-Client-Secrets, API-Schlüssel für LLM und Embedding sowie der Verschlüsselungsschlüssel der Anwendung (``app.cipher.key``). Die Schlüssel bleiben erhalten, sodass weiterhin erkennbar ist, welche Einstellungen vorhanden sind.

.. note::

   Protokolldateien werden nicht maskiert. In ``fess_basic_config.bulk`` werden nur die Werte von Anforderungsheadern und die Passwörter der Web-Authentifizierung und der Datei-Authentifizierung durch ``XXXXXXXX`` ersetzt, und Zugriffstoken werden nicht ausgegeben. Alles andere wird so ausgegeben, wie es gespeichert ist. Prüfen Sie den Inhalt, bevor Sie die ZIP-Datei an Dritte weitergeben.

.. |image0| image:: ../../../resources/images/de/15.11/admin/maintenance-1.png
