==================================
kintone-Konnektor
==================================

Übersicht
=========

Der kintone-Konnektor bietet die Funktionalität, Datensätze von kintone-Apps abzurufen und im |Fess|-Index zu registrieren. Er meldet sich mit dem Anmeldenamen und dem Passwort eines kintone-Benutzers an. Jedes Dokument kann so eingeschränkt werden, dass nur Benutzer, die es in kintone ansehen können, danach suchen können (siehe „Berechtigungen“ weiter unten).

Für diese Funktion ist das Plugin ``fess-ds-kintone`` erforderlich.

.. note::

   Dieses Plugin ist neu und als experimentell (Experimental) eingestuft. Parameter und Verhalten können sich künftig ändern. Bitte senden Sie Problemberichte und Funktionswünsche an die `GitHub Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__ des Repositories.

Unterstützte Inhalte
====================

Für jeden Datensatz der angegebenen Apps wird ein Dokument erstellt. Es besteht aus den Feldern des Datensatzes, einschließlich der Felder in Tabellen. Rich-Text wird ohne Formatierung indexiert, ein Dateifeld mit den Namen seiner Dateien.

Kommentare zu Datensätzen, die Inhalte angehängter Dateien, Listen verknüpfter Datensätze und die Threads von Bereichen (Spaces) werden nicht indexiert.

Jeder Crawl ist ein vollständiger Crawl.

Voraussetzungen
===============

1. |Fess| 15.11 oder höher ist erforderlich
2. Die Installation des Plugins ist erforderlich
3. Ein kintone-Benutzer für das Crawling ist erforderlich, für den die Passwortauthentifizierung verfügbar ist

Plugin-Installation
-------------------

Installieren Sie das Plugin in der Administrationsoberfläche unter „System“ -> „Plugins“, oder führen Sie ``bin/fess-setup install plugin fess-ds-kintone`` aus und starten Sie |Fess| neu. Einzelheiten finden Sie unter :doc:`../../admin/plugin-guide`.

Einrichtung in kintone
----------------------

Legen Sie für das Crawling einen Benutzer an und geben Sie ihm Folgendes:

- das Recht, alle Datensätze und Felder jeder zu indexierenden App anzusehen
- bei Verwendung von ``kintone.roles`` das Recht, jede dieser Apps zu verwalten (zum Lesen ihrer Berechtigungen erforderlich)
- die Mitgliedschaft in jedem privaten Bereich, der eine der Apps enthält

.. warning::

   Ein solcher Benutzer ist ein mächtiges Konto. Dieses Plugin liest nur.

Beachten Sie bei der Authentifizierung Folgendes:

- Die Passwortauthentifizierung funktioniert nicht für einen Benutzer mit Zwei-Faktor-Authentifizierung
- Wenn cybozu.com nur die Anmeldung über SAML erlaubt, können nur cybozu.com-Administratoren die Passwortauthentifizierung verwenden
- Basic-Authentifizierung und Client-Zertifikate werden nicht unterstützt
- Eine IP-Adressbeschränkung muss den |Fess|-Server zulassen

``password`` wird beim Speichern verschlüsselt und nicht an das Skript übergeben.

Konfiguration
=============

Konfigurieren Sie in der Administrationsoberfläche unter „Crawler“ -> „Datenspeicher“ -> „Neu erstellen“.

Grundeinstellungen
------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Einstellung
     - Beispiel
   * - Name
     - Company kintone
   * - Handler-Name
     - KintoneDataStore
   * - Berechtigungen
     - (bei Verwendung von ``role=kintone.roles`` leer lassen; siehe „Berechtigungen“)
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

::

    url=https://example.cybozu.com
    login_name=fess-crawler
    password=********
    apps=1,2
    user_name=code

Parameterliste
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Erforderlich
     - Beschreibung
   * - ``url``
     - Ja
     - URL Ihrer kintone-Domain (``http`` oder ``https``). Sie ist auch die Basis der Dokument-URLs
   * - ``login_name``
     - Ja
     - Anmeldename des crawlenden Benutzers
   * - ``password``
     - Ja
     - Passwort dieses Benutzers
   * - ``apps``
     - Ja
     - Kommagetrennte Liste von App-IDs: die Zahl in der URL einer App, ``/k/<App-ID>/``
   * - ``user_name``
     - Bedingt
     - Die Art des Namens, die dem |Fess|-Benutzernamen entspricht: ``code`` (der Anmeldename) oder ``email``. Erforderlich, wenn das Skript ``kintone.roles`` verwendet
   * - ``default_permissions``
     - Nein
     - Kommagetrennte Liste von Berechtigungen, die zu ``kintone.roles`` hinzugefügt werden (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``max_retry_count``
     - Nein
     - Anzahl der Wiederholungen bei HTTP 429, 5xx und Verbindungsfehlern (Standard: ``3``)
   * - ``connection_timeout``
     - Nein
     - Verbindungs-Timeout (Millisekunden; Standard: ``10000``)
   * - ``read_timeout``
     - Nein
     - Lese-Timeout (Millisekunden; Standard: ``30000``)

.. note::

   Der Crawl schlägt fehl, wenn ``url``, ``login_name``, ``password``, ``apps``, ``user_name``, ein Zahlenwert oder eine Berechtigungsangabe ungültig ist.

Skript-Einstellungen
--------------------

::

    url=kintone.url
    title=kintone.title
    content=kintone.content
    digest=kintone.content
    last_modified=kintone.updated
    role=kintone.roles

Verfügbare Felder
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Feld
     - Beschreibung
   * - ``kintone.url``
     - URL des Datensatzes
   * - ``kintone.title``
     - Wert des Titelfelds der App oder ``<App-Name> #<Datensatz-ID>``
   * - ``kintone.content``
     - Werte der Felder des Datensatzes, einer pro Zeile
   * - ``kintone.app_id``, ``kintone.app_name``
     - ID und Name der App
   * - ``kintone.record_id``
     - Datensatz-ID
   * - ``kintone.creator``, ``kintone.modifier``
     - Namen der Personen, die den Datensatz erstellt und zuletzt geändert haben
   * - ``kintone.created``, ``kintone.updated``
     - Erstellungs- und Aktualisierungszeitpunkt
   * - ``kintone.roles``
     - Die Suchrollen (siehe „Berechtigungen“). Wird nur gesetzt, wenn das Skript darauf verweist

Berechtigungen
==============

Zusammenhang zwischen dem Feld „Berechtigungen“ und dem Skript
--------------------------------------------------------------

Der Konnektor stellt als ``kintone.roles`` bereit, wer ein Dokument sehen darf, und das Skript entscheidet, ob es verwendet wird.

- Wenn ``role=kintone.roles`` angegeben ist, werden die Rollen eines Dokuments durch den Wert von ``kintone.roles`` ersetzt. Der Konnektor nimmt den Wert des Felds „Berechtigungen“ in ``kintone.roles`` auf, sodass er weiterhin gilt.
- Wenn kein Skriptwert auf ``kintone.roles`` verweist, hat ein Dokument nur den Wert des Felds „Berechtigungen“, und **es wird keine Berechtigung von kintone gelesen oder angewendet**. Jedes Feld jedes Datensatzes der angegebenen Apps wird indexiert, auch bei Apps mit Datensatz- oder Feldberechtigungen, und wird von allen gefunden, die dieses Feld nennt. ``user_name`` ist nicht erforderlich, und ``default_permissions`` hat keine Wirkung.

``kintone.roles`` enthält Folgendes:

- die Benutzer, die die Datensätze der App ansehen dürfen (siehe unten)
- den Wert von ``default_permissions``
- den Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration

Rollen für Gruppen gibt es nicht. Ein Datensatz, für den diese Liste leer ist, wird nicht indexiert.

.. warning::

   Entfernen Sie bei Verwendung von ``kintone.roles`` ``{role}guest`` aus dem Feld „Berechtigungen“. Die Maske „Neu erstellen“ füllt dieses Feld mit ``{role}guest`` vor (der Rolle für anonyme, nicht angemeldete Suchende). Bleibt sie stehen, wird sie zu ``kintone.roles`` hinzugefügt, und die Datensätze können von allen ohne Anmeldung gesucht werden. Wenn das Feld „Berechtigungen“ oder ``default_permissions`` die Gastrolle enthält, schreibt der Konnektor bei jedem Crawl eine Warnung in das Protokoll.

Wer eine Rolle erhält
---------------------

- Benutzer, die aktiv sind und kintone verwenden. Gastbenutzer und gesperrte (suspendierte) Benutzer erhalten keine Rolle
- App-Berechtigungen: Die erste Zeile, die auf einen Benutzer zutrifft, entscheidet, ob er Datensätze ansehen darf. Ein Benutzer, auf den keine Zeile zutrifft, darf es nicht. Ausgewertet werden Zeilen, die Benutzer, Gruppen, alle, Organisationen (mit oder ohne untergeordnete) und den Ersteller der App nennen
- Private Bereiche: Eine App in einem privaten Bereich ist auf die Mitglieder des Bereichs beschränkt. Apps in Gastbereichen werden nicht unterstützt und lassen den Crawl fehlschlagen
- Datensatzberechtigungen: Eine App mit Datensatzberechtigungen wird mit einer Warnung vollständig übersprungen, und ihre Dokumente früherer Crawls werden gelöscht
- Feldberechtigungen: Ein Feld mit Berechtigungen wird für alle weggelassen, ebenso die Felder einer Feldgruppe mit Berechtigungen

Änderungen an Berechtigungen werden beim nächsten Crawl wirksam.

Zuordnung der Benutzernamen
---------------------------

``user_name`` legt fest, welcher Name eines kintone-Benutzers mit dem |Fess|-Benutzernamen übereinstimmt. Der Name muss einschließlich Groß- und Kleinschreibung übereinstimmen.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Verwendeter Name
     - Hinweise
   * - ``code``
     - Anmeldename
     - Verwenden, wenn die |Fess|-Benutzer mit ihrem cybozu.com-Anmeldenamen benannt sind, z. B. aus demselben Verzeichnis
   * - ``email``
     - E-Mail-Adresse des Benutzers
     - Ein Benutzer ohne Adresse oder mit derselben Adresse wie ein anderer aktiver Benutzer erhält keine Rolle

Was Sie prüfen müssen
---------------------

Die API teilt dem Konnektor Folgendes nicht mit, daher kann er es nicht anwenden:

- **App-Gruppen**: Die kintone-Systemverwaltung kann einzelnen Benutzern die Nutzung aller Apps einer App-Gruppe verweigern. Geben Sie keine App an, deren App-Gruppe jemandem den Zugriff verweigert, da diese Benutzer ihre Datensätze sonst in |Fess| finden würden
- **Zugriff zwischen Organisationen**: „Block access between organizations“ von cybozu.com muss ausgeschaltet sein. Ist es eingeschaltet, sieht der crawlende Benutzer möglicherweise nur einen Teil der Mitglieder einer Organisation oder Gruppe, und ein Benutzer, der in einer verweigernden Zeile fehlt, könnte durch eine spätere Zeile zugelassen werden
- **Dynamische Gruppen**: Wenn die Berechtigungen einer App eine Gruppe ausschließen, deren Mitglieder durch Bedingungen bestimmt werden, prüfen Sie, dass diese Benutzer die Datensätze der App nicht in |Fess| finden

Gelöschte Inhalte und entzogene Zugriffsrechte
==============================================

Wenn ein Skript ``kintone.roles`` verwendet, gilt ``keep_expires_docs=false``, sofern es in der Datenspeicher-Konfiguration nicht angegeben ist. Ist ein Crawl erfolgreich, werden die Dokumente gelöscht, die der Crawl nicht gelesen hat. Auch alte Dokumente mit der Rolle eines Benutzers, dem der Zugriff entzogen wurde, werden gelöscht.

Wenn ``kintone.roles`` nicht verwendet wird, gilt das Standardverhalten von |Fess|, und in kintone gelöschte Inhalte bleiben durchsuchbar, bis das Dokument abläuft (Einstellung „Alte Dokumente löschen“ auf der Seite „Allgemein“, standardmäßig drei Tage).

.. warning::

   Solange Crawls fehlschlagen, werden alte Dokumente nicht gelöscht und bleiben bis zu ihrem Ablauf durchsuchbar. Das gilt auch für Dokumente mit entzogenen Zugriffsrechten. Überwachen Sie „Systeminfo“ -> „Fehler-URL“.

Fehlerbehandlung
================

- Wenn eine App, eine Berechtigung, ein Bereich, eine Benutzerliste oder eine Datensatzliste nicht gelesen oder ein Dokument nicht indexiert werden kann, gilt der Crawl als fehlgeschlagen, und die Dokumente früherer Crawls werden nicht gelöscht. Der Status des Crawler-Jobs selbst bleibt ``ok``; prüfen Sie daher „Systeminfo“ -> „Fehler-URL“ und das Crawler-Protokoll.
- HTTP 429 und 5xx sowie Verbindungsfehler werden bis zu ``max_retry_count`` Mal wiederholt. Gibt es einen ``Retry-After``-Header, wartet der Konnektor diese Zeit (höchstens 600 Sekunden).

Einschränkungen
===============

- Datensätze sind möglicherweise für weniger Personen auffindbar als in kintone: Die Datensätze einer App mit Datensatzberechtigungen und der Inhalt eines Felds mit Berechtigungen werden bei Verwendung von ``kintone.roles`` von niemandem gefunden, auch nicht von Personen, denen kintone dies erlaubt.
- Das Konto ``Administrator`` von cybozu.com erhält keine Rolle. Verwenden Sie für Administratoren ``default_permissions``.
- Es gibt kein inkrementelles Crawling.
- kintone begrenzt die Anzahl der API-Anfragen jeder App pro Tag. Ein Crawl benötigt einige Anfragen pro App und eine je 500 Datensätze.

Fehlerbehebung
==============

Der Crawl schlägt fehl
----------------------

1. Prüfen Sie, ob der Benutzer die Datensätze und Felder der Apps ansehen und bei Verwendung von ``kintone.roles`` die Apps verwalten kann
2. Prüfen Sie, ob der Benutzer keine Zwei-Faktor-Authentifizierung verwendet und die Passwortauthentifizierung nutzen darf
3. Prüfen Sie, ob in ``apps`` keine App eines Gastbereichs angegeben ist
4. Prüfen Sie, ob ``url`` die endgültige URL ist, die nicht umgeleitet wird. Der Konnektor folgt keinen HTTP-Weiterleitungen

Dokumente erscheinen nicht in den Suchergebnissen
-------------------------------------------------

1. Enthält das Skript ``role=kintone.roles``, prüfen Sie, ob der |Fess|-Benutzername (einschließlich Groß- und Kleinschreibung) mit dem durch ``user_name`` festgelegten Namen übereinstimmt
2. Prüfen Sie die App-Berechtigungen und dass die App keine Datensatzberechtigungen hat
3. Wenn es keine Zeile ``role=`` gibt, prüfen Sie, ob das Feld „Berechtigungen“ leer ist

Weiterführende Informationen
============================

- :doc:`ds-overview` - Überblick über Datenspeicher-Konnektoren
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- :doc:`../../admin/failureurl-guide` - Fehler-URL
- :doc:`../../admin/plugin-guide` - Leitfaden zur Plugin-Verwaltung
- `fess-ds-kintone <https://github.com/codelibs/fess-ds-kintone>`__
