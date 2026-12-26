====================================================
|Fess| unter Windows mit Docker Desktop ausprobieren
====================================================

Über diese Seite
================

Diese Seite zeigt Schritt für Schritt, wie Sie |Fess| unter **Windows mit Docker Desktop** ausprobieren, von der Installation von Docker Desktop bis zur ersten Anmeldung.
Es handelt sich um eine Einrichtung zur Evaluierung, nicht für den Produktivbetrieb oder für Lasttests.

Informationen zu anderen Plattformen, anderen Paketen und Produktionsumgebungen finden Sie in der Installationsanleitung:

- :doc:`Installationsanleitung <15.10/install/index>` — Übersicht über alle Installationsmethoden
- :doc:`Docker <15.10/install/install-docker>` — Docker und Docker Compose im Detail
- :doc:`Linux <15.10/install/install-linux>` — ZIP-, RPM- und DEB-Pakete
- :doc:`Windows <15.10/install/install-windows>` — ZIP-Paket ohne Docker
- :doc:`Systemanforderungen <15.10/install/prerequisites>`

Um |Fess| auszuprobieren, stellen Sie Docker mindestens 4 GB Arbeitsspeicher zur Verfügung und halten Sie mindestens 10 GB freien Speicherplatz bereit.

Setup-Übersicht
---------------

Gehen Sie die folgenden Schritte der Reihe nach durch:

1. Docker Desktop installieren
2. Betriebssystem konfigurieren (vm.max_map_count anpassen)
3. |Fess|-Startdateien herunterladen
4. |Fess| starten und Betrieb überprüfen

Installation von Docker Desktop
================================

Wenn Docker Desktop nicht installiert ist, folgen Sie bitte den folgenden Schritten zur Installation.

Download
--------

Laden Sie das Installationsprogramm für Ihr Betriebssystem von `Docker Desktop <https://www.docker.com/products/docker-desktop/>`__ herunter.

Ausführen des Installationsprogramms
-------------------------------------

Doppelklicken Sie auf das heruntergeladene Installationsprogramm, um die Installation zu starten.

Vergewissern Sie sich, dass „Install required Windows components for WSL 2" oder
„Install required Enable Hyper-V Windows Features" ausgewählt ist,
und klicken Sie auf OK.

|image0|

Wenn die Installation abgeschlossen ist, klicken Sie auf die Schaltfläche „close", um das Fenster zu schließen.

|image1|

Starten von Docker Desktop
---------------------------

Klicken Sie im Windows-Menü auf „Docker Desktop", um es zu starten.

Nach dem Start von Docker Desktop werden die Nutzungsbedingungen angezeigt. Aktivieren Sie „I accept the terms" und klicken Sie auf „Accept".

Es erscheint eine Aufforderung zum Start des Tutorials, aber hier klicken wir auf „Skip tutorial", um es zu überspringen.
Wenn Sie auf „Skip tutorial" klicken, wird das Dashboard angezeigt.

|image3|

Konfiguration
=============

OpenSearch benötigt für die Kernel-Einstellung ``vm.max_map_count`` mindestens den Wert 262144.
Öffnen Sie beim WSL-2-Backend von Docker Desktop eine Eingabeaufforderung und setzen Sie den Wert in der Distribution ``docker-desktop``:

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

Wenn OpenSearch nach einem Neustart von Windows oder Docker Desktop nicht mehr startet, prüfen Sie diesen Wert erneut.
Informationen zu Linux und anderen Umgebungen finden Sie unter `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__ in der OpenSearch-Dokumentation.

Einrichten von |Fess|
=====================

Erstellen der Startdatei
-------------------------

Erstellen Sie einen geeigneten Ordner und laden Sie `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ und `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_ herunter.

.. note::

   ``compose-opensearch3.yaml`` ist eine zusätzliche Konfigurationsdatei für die Verwendung von OpenSearch 3.x.
   Sie wird in Kombination mit ``compose.yaml`` verwendet.

Sie können sie auch mit dem curl-Befehl wie folgt abrufen:

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

Starten von |Fess|
------------------

Starten Sie |Fess| mit dem docker compose-Befehl.

Öffnen Sie die Eingabeaufforderung, navigieren Sie zu dem Ordner, in dem sich die Datei compose.yaml befindet, und führen Sie den folgenden Befehl aus:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Der Start kann einige Minuten dauern.
   Sie können die Logs mit folgendem Befehl überprüfen:

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   Mit ``Ctrl+C`` können Sie die Protokollanzeige beenden.


Funktionsüberprüfung
====================

.. note::

   Nach dem Start können Sie den Betrieb in Ihrem Browser unter folgenden URLs überprüfen:

   - **Suche:** http://localhost:8080/
   - **Administrationsoberfläche:** http://localhost:8080/admin/

Der Standard-Benutzername/das Passwort für das Administratorkonto ist admin/admin.

.. warning::

   Bei der ersten Anmeldung verlangt |Fess| ein neues Administratorpasswort (mindestens 8 Zeichen).

Benutzer, Rollen und Gruppen werden von |Fess| selbst verwaltet, unter **Benutzer** im linken Menü der Administrationsoberfläche.
Standardmäßig sind Benutzer mit der Rolle ``admin`` Administratoren (Einstellung ``authentication.admin.roles``).

Die Suchseite findet nichts, solange Sie noch nichts gecrawlt haben.
Um eine erste Website zu crawlen und zu durchsuchen, fahren Sie mit :doc:`Crawl-Konfiguration und Suche <quick-start>` in der Schnellstart-Anleitung fort.

Sonstiges
=========

Stoppen von |Fess|
------------------

Um |Fess| zu stoppen, führen Sie den folgenden Befehl im Ordner aus, in dem Sie |Fess| gestartet haben:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

Um Container zu stoppen und zu entfernen:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Um auch Volumes mit dem ``down``-Befehl zu entfernen, fügen Sie die Option ``-v`` hinzu.
   In diesem Fall werden alle Daten gelöscht, seien Sie also vorsichtig.

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

Ändern des Administrator-Passworts
-----------------------------------

So ändern Sie das Passwort nach der ersten Anmeldung erneut:

1. Rufen Sie http://localhost:8080/admin/ auf und melden Sie sich an.
2. Wählen Sie im linken Menü **Benutzer** → **Benutzer**.
3. Klicken Sie auf den Benutzer ``admin`` und dann auf **Bearbeiten**.
4. Geben Sie das neue Passwort in **Passwort** und **Passwort (bestätigen)** ein und klicken Sie auf **Aktualisieren**.

Nächste Schritte
================

Nach dem Einrichten von |Fess| können Sie mit folgender Dokumentation weiterarbeiten:

- :doc:`quick-start` — Crawlen Sie Ihre erste Website und probieren Sie anschließend Ihre eigenen Daten aus
- :doc:`15.10/install/run` — Detaillierte Anleitung zum Starten, Stoppen und Konfigurieren
- :doc:`15.10/admin/index` — Administratorhandbuch (Crawl-Einstellungen, Benutzerverwaltung usw.)
- :doc:`15.10/user/index` — Benutzerhandbuch (Suche verwenden)

Bei Problemen lesen Sie bitte :doc:`15.10/install/troubleshooting`.

.. |image0| image:: ../resources/images/de/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/de/install/dockerdesktop-2.png
.. |image3| image:: ../resources/images/de/install/dockerdesktop-4.png
