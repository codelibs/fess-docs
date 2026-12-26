===========
Dashboard
===========

Übersicht
=========

Das Dashboard bietet ein Web-Verwaltungstool zur Verwaltung der OpenSearch-Cluster und -Indizes, auf die |Fess| zugreift.

|image0|

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table:: Von |Fess| verwaltete Indizes
   :header-rows: 1

   * - Indexname
     - Beschreibung
   * - fess.yyyyMMddHHmmssSSS
     - Indizierte Dokumente
   * - fess_log
     - Zugriffsprotokolle
   * - fess.suggest.yyyyMMddHHmmssSSS
     - Vorschlagswörter
   * - fess_config
     - Konfiguration von |Fess|
   * - fess_user
     - Benutzer-/Rollen-/Gruppendaten
   * - configsync
     - Wörterbuchkonfiguration
   * - fess_suggest
     - Vorschlags-Metadaten
   * - fess_suggest_array
     - Vorschlags-Metadaten
   * - fess_suggest_badword
     - Ausschlusswörter für Vorschläge
   * - fess_suggest_analyzer
     - Vorschlags-Metadaten
   * - fess_crawler
     - Crawling-Informationen

Der Teil nach ``fess.`` und ``fess.suggest.`` ist der Zeitpunkt, zu dem der Index erstellt wurde (17 Ziffern, ``yyyyMMddHHmmssSSS``).

Indexnamen, die mit einem Punkt (.) beginnen, sind Systemindizes und werden daher nicht angezeigt.
Um Systemindizes anzuzeigen, aktivieren Sie das Kontrollkästchen „Spezial“.

Anzahl indizierter Dokumente überprüfen
========================================

Die Anzahl der indizierten Dokumente wird im Kopfbereich des |Fess|-Index angezeigt. Um den Index zu finden, geben Sie wie in der Abbildung unten ``fess.2`` in den Indexfilter („Indizes nach Namen filtern …“) ein.

|image1|

Wenn Sie auf den Namen eines Index klicken, wird ein Aktionsmenü für den Index angezeigt.
Um indizierte Dokumente zu löschen, löschen Sie sie über die Suchseite der Verwaltungsoberfläche. Achten Sie darauf, NICHT „Index löschen“ zu verwenden.

.. |image0| image:: ../../../resources/images/de/15.11/admin/dashboard-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/dashboard-2.png
.. pdf            :width: 400 px
