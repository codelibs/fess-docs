========
Speicher
========

Übersicht
=========

Auf der Speicherseite können Sie Dateien auf Amazon S3, Google Cloud Storage oder S3-kompatiblem Speicher (wie shelfgate) verwalten.

Verwaltung
==========

Konfiguration des Objektspeicher-Servers
-----------------------------------------

Öffnen Sie die Registerkarte [Speicher] unter [System > Allgemein] und konfigurieren Sie die folgenden Elemente entsprechend Ihrem Speichertyp.
Das Menü [System > Speicher] wird angezeigt, sobald ein Bucket und ein Endpunkt festgelegt sind (oder der Typ GCS ist).

|image0|

Allgemeine Einstellungen
~~~~~~~~~~~~~~~~~~~~~~~~

- Typ: Speichertyp (Auto/S3/GCS)
- Bucket: Name des zu verwaltenden Buckets

S3-Einstellungen
~~~~~~~~~~~~~~~~

- Endpunkt: S3-Endpunkt (verwendet AWS-Standard, wenn leer)
- Zugriffsschlüssel: AWS-Zugriffsschlüssel
- Geheimer Schlüssel: AWS-Geheimschlüssel
- Region: AWS-Region

.. note::
   Die Unterstützung für Amazon S3 und S3-kompatible Speicher kommt aus dem Plugin
   ``fess-storage-s3``, das nicht Teil der Distribution ist. Installieren Sie es über die
   Seite **System > Plugin** in der Administrationsoberfläche oder mit
   ``bin/fess-setup install plugin fess-storage-s3``.
   Bei Auswahl von „Auto" wird bei leerem Endpunkt ebenfalls S3 verwendet.

GCS-Einstellungen
~~~~~~~~~~~~~~~~~

- Endpunkt: GCS-Endpunkt (verwendet Google Cloud-Standard, wenn leer)
- Projekt-ID: Google Cloud-Projekt-ID
- Anmeldedaten-Pfad: Pfad zur Dienstkonto-Anmeldedaten-JSON-Datei

.. note::
   Die Unterstützung für Google Cloud Storage kommt aus dem Plugin ``fess-storage-gcs``, das
   nicht Teil der Distribution ist. Installieren Sie es über die Seite **System > Plugin** in
   der Administrationsoberfläche oder mit ``bin/fess-setup install plugin fess-storage-gcs``.

Einstellungen für S3-kompatiblen Speicher
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Endpunkt: Endpunkt-URL des Speicherservers (z. B. ``http://shelfgate01:9000``)
- Zugriffsschlüssel: Zugriffsschlüssel des Speicherservers
- Geheimer Schlüssel: Geheimer Schlüssel des Speicherservers

`shelfgate <https://github.com/codelibs/shelfgate>`__ ist ein S3-kompatibler
Speicherserver, der Objekte als gewöhnliche Dateien ablegt. Mit Docker startet
``compose-shelfgate.yaml`` ihn zusammen mit |Fess|; diese Einstellungen sind dann bereits
gesetzt. Siehe :doc:`../install/install-docker`.


Anzeige
-------

Um die Objektübersichtsseite zu öffnen, klicken Sie im linken Menü auf [System > Speicher].

|image1|


Name
~~~~

Der Dateiname des Objekts


Größe
~~~~~

Die Größe des Objekts


Letzte Änderung
~~~~~~~~~~~~~~~

Das letzte Änderungsdatum des Objekts

Download
--------

Durch Klicken auf die Schaltfläche „Download" können Sie das Objekt herunterladen.


Löschen
-------

Durch Klicken auf die Schaltfläche „Löschen" können Sie das Objekt löschen.


Upload
------

Klicken Sie oben rechts auf die Schaltfläche „Hochladen", um das Datei-Upload-Fenster zu öffnen.


Ordner erstellen
----------------

Klicken Sie auf das Ordnersymbol rechts neben der Pfadanzeige, um das Ordnererstellungsfenster zu öffnen. Beachten Sie, dass leere Ordner nicht erstellt werden können.


.. |image0| image:: ../../../resources/images/de/15.10/admin/general-12.png
.. |image1| image:: ../../../resources/images/de/15.10/admin/storage-1.png
