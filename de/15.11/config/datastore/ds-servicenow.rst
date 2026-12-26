==================================
ServiceNow-Konnektor
==================================

Übersicht
=========

Der ServiceNow-Konnektor bietet die Funktionalität, die veröffentlichten Artikel von ServiceNow-Wissensdatenbanken abzurufen und im |Fess|-Index zu registrieren. Er liest die Table API mit einem OAuth-Token nach dem Client-Credentials-Verfahren. Jedes Dokument kann auf die Benutzer beschränkt werden, die es nach den Benutzerkriterien (user criteria) von ServiceNow lesen dürfen (siehe „Berechtigungen“ weiter unten).

Für diese Funktion ist das Plugin ``fess-ds-servicenow`` erforderlich.

.. note::

   Dieses Plugin ist neu und als experimentell (Experimental) eingestuft. Parameter und Verhalten können sich künftig ändern. Bitte senden Sie Problemberichte und Funktionswünsche an die `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__ des Repositories.

.. warning::

   Verwenden Sie diesen Konnektor nicht, wenn eigene Zugriffsregeln (ACLs), Business Rules, IP- oder SSO-Beschränkungen oder eigene Felder der Benutzerkriterien das Wissen stärker einschränken als die Benutzerkriterien. Diese sind über die API nicht erkennbar, sodass die Dokumente von Personen gefunden werden könnten, die die Artikel in ServiceNow nicht lesen dürfen. Dasselbe gilt für eine domänengetrennte Instanz, sofern der Integrationsbenutzer nicht alle Domänen sieht.

Unterstützte Inhalte
====================

Für jeden Artikel, der veröffentlicht und aktiv ist, zu einer aktiven Wissensdatenbank gehört und dessen Datum „Valid to“ heute (UTC) oder später ist, wird ein Dokument erstellt. Ein Artikel ohne dieses Datum wird nicht indexiert, weil ServiceNow ihn in der Suche ausblendet.

Anhänge, Kommentare, die Felder von Artikelvorlagen und Wissensblöcke werden nicht indexiert.

Jeder Crawl ist ein vollständiger Crawl.

Voraussetzungen
===============

1. |Fess| 15.11 oder höher ist erforderlich
2. Die Installation des Plugins ist erforderlich
3. Ein OAuth-Client und ein Integrationsbenutzer in ServiceNow sind erforderlich

Plugin-Installation
-------------------

Installieren Sie das Plugin in der Administrationsoberfläche unter „System“ -> „Plugins“, oder führen Sie ``bin/fess-setup install plugin fess-ds-servicenow`` aus und starten Sie |Fess| neu. Einzelheiten finden Sie unter :doc:`../../admin/plugin-guide`.

Einrichtung in ServiceNow
-------------------------

1. Setzen Sie die Systemeigenschaft ``glide.oauth.inbound.client.credential.grant_type.enabled`` auf ``true``.
2. Erstellen Sie einen OAuth-API-Endpunkt für externe Clients (Application Registry) und legen Sie als dessen „OAuth Application User“ den unten beschriebenen Integrationsbenutzer fest. Notieren Sie Client-ID und Client-Secret.
3. Wenn Sie REST API Auth Scopes verwenden, geben Sie dem Client einen Scope, der die Table API umfasst.

Integrationsbenutzer
~~~~~~~~~~~~~~~~~~~~

Verwenden Sie einen eigenen Benutzer mit einer eigenen Rolle, die **Lesezugriff** und sonst nichts auf diese Tabellen und ihre Felder gewährt.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Tabelle
     - Erforderlich
   * - ``kb_knowledge_base``, ``kb_knowledge``
     - Immer
   * - ``kb_uc_can_read_mtom``, ``kb_uc_cannot_read_mtom``, ``kb_uc_cannot_contribute_mtom``, ``user_criteria``
     - Für ``servicenow.roles``
   * - ``sys_user``, ``sys_user_group``, ``sys_user_grmember``, ``sys_user_role``, ``sys_user_has_role``
     - Für ``servicenow.roles``
   * - ``sys_properties`` (``glide.knowman.block_access_with_no_user_criteria``)
     - Für ``servicenow.roles``. Kann sie nicht gelesen werden, gilt eine Wissensdatenbank ohne Kriterium „Can Read“ als geschlossen
   * - ``m2m_kb_knowledge_to_block``
     - Für ``servicenow.roles``, wenn Wissensblöcke aktiv sind

Der Integrationsbenutzer muss außerdem jeden veröffentlichten Artikel der gecrawlten Wissensdatenbanken lesen können, zum Beispiel als Mitglied ihres „Can Read“. (``knowledge_admin`` kann das auch, gewährt aber Schreibzugriff.)

.. warning::

   Der Integrationsbenutzer muss jede Zeile dieser Tabellen sehen. Der Crawl schlägt fehl, wenn er einen fehlenden Datensatz oder ein fehlendes Feld bemerkt; Zeilen, die ServiceNow vor der Abfrage herausfiltert (Before-Query-Business-Rules, Domänentrennung, Datenfilterung), können jedoch nicht bemerkt werden, und eine verborgene Zeile „Cannot Read“ oder Gruppenmitgliedschaft würde den Zugriff erweitern.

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
     - Company ServiceNow
   * - Handler-Name
     - ServiceNowDataStore
   * - Berechtigungen
     - (bei Verwendung von ``role=servicenow.roles`` leer lassen; siehe „Berechtigungen“)
   * - Aktiviert
     - Ein

Parameter-Einstellungen
-----------------------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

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
     - URL der Instanz (``http`` oder ``https``). Sie ist auch die Basis der Dokument-URLs
   * - ``client_id``
     - Ja
     - Client-ID des OAuth-Clients
   * - ``client_secret``
     - Ja
     - Client-Secret. Es wird beim Speichern verschlüsselt und nicht an das Skript übergeben
   * - ``knowledge_bases``
     - Nein
     - Kommagetrennte Liste von ``sys_id``-Werten der Wissensdatenbanken. Wenn leer, werden alle aktiven Wissensdatenbanken gecrawlt
   * - ``user_name``
     - Bedingt
     - Das ServiceNow-Feld, das dem |Fess|-Benutzernamen entspricht: ``user_name`` oder ``email``. Erforderlich, wenn das Skript ``servicenow.roles`` verwendet
   * - ``default_permissions``
     - Nein
     - Kommagetrennte Liste von Berechtigungen, die zu ``servicenow.roles`` hinzugefügt werden (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - Nein
     - Kommagetrennte Liste von Berechtigungen für die Artikel, die in ServiceNow für alle offen sind, z. B. ``{role}guest``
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

   Der Crawl schlägt fehl, wenn ``url``, ``client_id``, ``client_secret``, ``knowledge_bases``, ``user_name``, ein Zahlenwert oder eine Berechtigungsangabe ungültig ist.

Skript-Einstellungen
--------------------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

Verfügbare Felder
~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Feld
     - Beschreibung
   * - ``servicenow.url``
     - URL des Artikels in ServiceNow (``kb_view.do``)
   * - ``servicenow.title``
     - Kurzbeschreibung
   * - ``servicenow.content``
     - Text des HTML-Inhalts oder der Wiki-Text wie geschrieben
   * - ``servicenow.number``
     - Artikelnummer
   * - ``servicenow.knowledge_base``
     - Titel der Wissensdatenbank
   * - ``servicenow.language``
     - Sprache des Artikels
   * - ``servicenow.created``, ``servicenow.updated``, ``servicenow.valid_to``
     - Datumswerte
   * - ``servicenow.roles``
     - Die Suchrollen (siehe „Berechtigungen“). Wird nur gesetzt, wenn das Skript darauf verweist

Berechtigungen
==============

Zusammenhang zwischen dem Feld „Berechtigungen“ und dem Skript
--------------------------------------------------------------

Der Konnektor stellt als ``servicenow.roles`` bereit, wer ein Dokument sehen darf, und das Skript entscheidet, ob es verwendet wird.

- Wenn ``role=servicenow.roles`` angegeben ist, werden die Rollen eines Dokuments durch den Wert von ``servicenow.roles`` ersetzt. Der Konnektor nimmt den Wert des Felds „Berechtigungen“ in ``servicenow.roles`` auf, sodass er weiterhin gilt.
- Wenn kein Skriptwert auf ``servicenow.roles`` verweist, hat ein Dokument nur den Wert des Felds „Berechtigungen“. Es werden keine Benutzerkriterien gelesen, und jeder veröffentlichte Artikel wird indexiert, auch diejenigen, die ServiceNow einschränkt.

``servicenow.roles`` enthält Folgendes:

- die Benutzer, die den Artikel lesen dürfen (siehe unten)
- den Wert von ``default_permissions``
- den Wert des Felds „Berechtigungen“ der Datenspeicher-Konfiguration
- den Wert von ``public_permissions``, nur bei einem Artikel, der für alle offen ist

Rollen für Gruppen gibt es nicht: Gruppen und ServiceNow-Rollen werden in ihre Benutzer aufgelöst. Ein Artikel, für den es weder einen Leser noch ``default_permissions`` oder ``public_permissions`` gibt, wird nicht indexiert, auch wenn das Feld „Berechtigungen“ einen Wert hat.

.. warning::

   Entfernen Sie bei Verwendung von ``servicenow.roles`` ``{role}guest`` aus dem Feld „Berechtigungen“. Die Maske „Neu erstellen“ füllt dieses Feld mit ``{role}guest`` vor (der Rolle für anonyme, nicht angemeldete Suchende). Bleibt sie stehen, wird sie zu ``servicenow.roles`` hinzugefügt, und eingeschränkte Artikel können von allen gesucht werden. Wenn das Feld „Berechtigungen“ oder ``default_permissions`` die Gastrolle enthält, schreibt der Konnektor bei jedem Crawl eine Warnung in das Protokoll.

Wer lesen darf
--------------

Leser sind die aktiven, nicht gesperrten Benutzer, die in den Kriterien „Can Read“ der Wissensdatenbank und des Artikels stehen (jeweils sofern vorhanden) und in keinem der Kriterien „Cannot Read“ der beiden und auch nicht in den Kriterien „Cannot Contribute“ der Wissensdatenbank.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Kriterienliste
     - Ausgewertete Bedingungen
   * - Can Read
     - Benutzer; Gruppen (direkte Mitglieder aktiver Gruppen); Rollen (außer Rollen mit erhöhten Rechten). Ein inaktives Kriterium gewährt nichts
   * - Cannot Read, Cannot Contribute
     - Benutzer; Gruppen mit ihren Untergruppen. Inaktive Kriterien und Gruppen zählen ebenfalls

Eine Wissensdatenbank ohne Kriterium „Can Read“ ist nur dann für alle offen, wenn ``glide.knowman.block_access_with_no_user_criteria`` den Wert ``false`` hat. Ihre Artikel ohne Kriterium „Can Read“ sind für alle offen und erhalten ``public_permissions``. Mit ``public_permissions`` erklären Sie, dass alle darin Genannten diese Artikel lesen dürfen. Ohne diese Angabe werden sie nur über ``default_permissions`` gefunden oder nicht indexiert.

``{role}guest`` gilt nur für anonyme Suchen; ein angemeldeter |Fess|-Benutzer hat die Gastrolle nicht. Um offene Artikel auch angemeldeten Benutzern anzuzeigen, fügen Sie eine Berechtigung hinzu, die alle haben (z. B. ``{role}guest,{group}staff``).

Was ausgelassen wird
--------------------

Was sich außerhalb von ServiceNow nicht auswerten lässt, wird mit einer Warnung im Crawler-Protokoll ausgelassen, und der Crawl ist erfolgreich. Eine Wissensdatenbank oder ein Artikel wird übersprungen, wenn:

- ein Kriterium eine Bedingung zu Unternehmen, Standort oder Abteilung hat, geskriptet oder erweitert (advanced) ist, keine Bedingung hat oder bei „Match All“ Bedingungen mehrerer Arten enthält
- ein Kriterium „Can Read“ mit „Match All“ in einer Bedingung mehrere Werte hat (in einem Kriterium „Cannot Read“ oder „Cannot Contribute“ verweigert jeder der Werte)
- ein Kriterium „Cannot Read“ oder „Cannot Contribute“ eine Bedingung zu Rollen hat
- sie bzw. er zu einer anderen Domäne als global gehört

Ein Artikel wird außerdem übersprungen, wenn:

- sein Feld „Roles“ ausgefüllt ist
- er Wissensblöcke hat oder hatte
- er für alle offen ist, aber ein Kriterium einige Benutzer ausschließt

Mitwirkende, Eigentümer, Manager, Wissensadministratoren und Eigentümergruppen einer Wissensdatenbank sowie Administratoren werden nicht hinzugefügt. Verwenden Sie für sie ``default_permissions``.

Zuordnung der Benutzernamen
---------------------------

``user_name`` legt fest, welches Feld eines ServiceNow-Benutzers mit dem |Fess|-Benutzernamen übereinstimmt. Wählen Sie ein Feld, dessen Wert dem Anmeldenamen in |Fess| entspricht und das Benutzer nicht selbst ändern können.

Die Groß- und Kleinschreibung der Namen bleibt erhalten. Ein Name, den mehrere Konten ohne Beachtung der Groß- und Kleinschreibung tragen, erhält nur dann eine Rolle, wenn alle diese Konten Leser sind. Der Name ``guest`` und Namen mit einem Backslash erhalten nie eine Rolle.

.. note::

   Suchen Sie nach dem ersten Crawl als ein Benutzer, dem ein Artikel verweigert wird, und als einer, der ihn lesen darf, und vergleichen Sie die Ergebnisse mit ServiceNow.

Gelöschte Inhalte und entzogene Zugriffsrechte
==============================================

Wenn ein Skript ``servicenow.roles`` verwendet, gilt ``keep_expires_docs=false``, sofern es in der Datenspeicher-Konfiguration nicht angegeben ist. Ist ein Crawl erfolgreich, werden die Dokumente gelöscht, die der Crawl nicht gelesen hat. Auch alte Dokumente mit der Rolle eines Benutzers, dem der Zugriff entzogen wurde, werden gelöscht. Eine Änderung einer Mitgliedschaft wird beim nächsten erfolgreichen Crawl wirksam.

Wenn ``servicenow.roles`` nicht verwendet wird, gilt das Standardverhalten von |Fess|, und aus ServiceNow entfernte Inhalte bleiben durchsuchbar, bis das Dokument abläuft (Einstellung „Alte Dokumente löschen“ auf der Seite „Allgemein“, standardmäßig drei Tage).

.. warning::

   Solange Crawls fehlschlagen, werden alte Dokumente und ihre Rollen nicht gelöscht und bleiben bis zu ihrem Ablauf durchsuchbar. Überwachen Sie „Systeminfo“ -> „Fehler-URL“.

Fehlerbehandlung
================

- Wenn der Konnektor bemerkt, dass eine Wissensdatenbank, eine Liste, eine Seite, ein Feld oder ein referenzierter Datensatz (etwa der Benutzer einer Gruppenmitgliedschaft) nicht gelesen oder ein Dokument nicht indexiert werden kann, gilt der Crawl als fehlgeschlagen, und die Dokumente früherer Crawls werden nicht gelöscht. Der Status des Crawler-Jobs selbst bleibt ``ok``; prüfen Sie daher „Systeminfo“ -> „Fehler-URL“ und das Crawler-Protokoll.
- HTTP 429 und 5xx sowie Verbindungsfehler werden bis zu ``max_retry_count`` Mal wiederholt. Gibt es einen ``Retry-After``-Header, wartet der Konnektor diese Zeit (höchstens 600 Sekunden).

Einschränkungen
===============

- Es gibt kein inkrementelles Crawling.
- Ein großer Leserkreis bedeutet eine lange Rollenliste an jedem seiner Dokumente.
- Datensätze, die während des Lesens einer Tabelle hinzugefügt oder gelöscht werden, können den Crawl fehlschlagen lassen.

Fehlerbehebung
==============

Der Crawl schlägt fehl
----------------------

1. Prüfen Sie ``client_id`` und ``client_secret`` und ob das Client-Credentials-Verfahren aktiviert ist
2. Prüfen Sie, ob der Integrationsbenutzer die oben genannten Tabellen und Felder sowie jeden veröffentlichten Artikel lesen kann
3. Prüfen Sie, ob ``knowledge_bases`` die ``sys_id``-Werte aktiver Wissensdatenbanken angibt
4. Prüfen Sie, ob ``url`` die endgültige URL ist, die nicht umgeleitet wird. Der Konnektor folgt keinen HTTP-Weiterleitungen

Dokumente erscheinen nicht in den Suchergebnissen
-------------------------------------------------

1. Prüfen Sie im Crawler-Protokoll, welche Wissensdatenbanken und Artikel übersprungen wurden
2. Prüfen Sie, ob der Artikel veröffentlicht und aktiv ist und sein Datum „Valid to“ heute oder später ist
3. Enthält das Skript ``role=servicenow.roles``, prüfen Sie, ob der |Fess|-Benutzername (einschließlich Groß- und Kleinschreibung) mit dem Wert des durch ``user_name`` festgelegten Felds übereinstimmt. Für alle offene Artikel benötigen ``public_permissions``
4. Wenn es keine Zeile ``role=`` gibt, prüfen Sie, ob das Feld „Berechtigungen“ leer ist

Weiterführende Informationen
============================

- :doc:`ds-overview` - Überblick über Datenspeicher-Konnektoren
- :doc:`../../admin/dataconfig-guide` - Leitfaden zur Datenspeicher-Konfiguration
- :doc:`../../admin/failureurl-guide` - Fehler-URL
- :doc:`../../admin/plugin-guide` - Leitfaden zur Plugin-Verwaltung
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
