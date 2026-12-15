==================
Ausschlusswörter
==================

Übersicht
=========

Hier wird die Konfiguration von Ausschlusswörtern für Vorschläge erläutert.
Vorschläge werden entsprechend den Suchbegriffen angezeigt, aber Sie können konfigurieren, dass bestimmte Wörter nicht in den Vorschlägen erscheinen.


Verwaltung
==========

Anzeige
-------

Um die Konfigurationsübersichtsseite für Ausschlusswörter für Vorschläge zu öffnen, klicken Sie im linken Menü auf [Vorschlagen > Schlechtes Wort].

|image0|

Klicken Sie auf den Konfigurationsnamen, um ihn zu bearbeiten.

Konfiguration erstellen
-----------------------

Um die Erstellungsseite für Ausschlusswörter für Vorschläge zu öffnen, klicken Sie auf die Schaltfläche „Neu erstellen".

|image1|

Konfigurationsparameter
-----------------------

Schlechtes Wort
:::::::::::::::

Registrieren Sie unerwünschte Wörter.
Wörter, die hier registriert sind, werden nicht in den Vorschlägen angezeigt.

.. note::
   Ein registriertes Ausschlusswort wird nicht sofort auf die Vorschläge angewendet. Es wird aus den vorhandenen Vorschlagskandidaten entfernt, wenn der Job „Suggest Indexer" läuft, der den Vorschlagsindex neu aufbaut (standardmäßig täglich um 12:00 Uhr). Um es sofort anzuwenden, klicken Sie unter [System > Scheduler] auf „Suggest Indexer" und dann auf die Schaltfläche „Jetzt starten". Dasselbe gilt für Wörter, die per CSV-Upload registriert wurden.

Konfiguration löschen
---------------------

Klicken Sie auf den Konfigurationsnamen auf der Übersichtsseite und dann auf die Schaltfläche „Löschen". Es wird ein Bestätigungsdialog angezeigt.
Klicken Sie auf die Schaltfläche „Löschen", um die Konfiguration zu löschen.

Download
========

Laden Sie registrierte Wörter im CSV-Format herunter.
Klicken Sie oben rechts auf der Seite auf „Herunterladen", um die Download-Seite zu öffnen, und klicken Sie dann auf die Schaltfläche „Herunterladen".

|image2|

CSV-Inhalt
----------

Zeile 1 ist die Kopfzeile.
Ab Zeile 2 werden die Ausschlusswörter aufgeführt.

::

    "BadWord"
    "Suchmaschine"

Upload
======

Registrieren Sie Wörter im CSV-Format.
Klicken Sie oben rechts auf der Seite auf „Hochladen", um die Upload-Seite zu öffnen, wählen Sie die CSV-Datei unter „Schlechte-Wort-Datei" aus und klicken Sie auf die Schaltfläche „Hochladen".

|image3|

CSV-Inhalt
----------

Zeile 1 ist die Kopfzeile.
Ab Zeile 2 beschreiben Sie die Ausschlusswörter.

::

    "BadWord"
    "Suchmaschine"

Die Datei wird als CSV nach RFC 4180 gelesen, im selben Format wie eine heruntergeladene Datei. Schließen Sie einen Wert, der ein Komma (``,``) oder ein doppeltes Anführungszeichen (``"``) enthält, in doppelte Anführungszeichen ein, und schreiben Sie ein doppeltes Anführungszeichen innerhalb eines Werts doppelt (``"a""b"`` ergibt ``a"b``). Zum Beispiel wird ``"search,engine"`` als ein Ausschlusswort registriert, das ein Komma enthält.

.. |image0| image:: ../../../resources/images/de/15.11/admin/badword-1.png
.. |image1| image:: ../../../resources/images/de/15.11/admin/badword-2.png
.. |image2| image:: ../../../resources/images/de/15.11/admin/badword-3.png
.. |image3| image:: ../../../resources/images/de/15.11/admin/badword-4.png
