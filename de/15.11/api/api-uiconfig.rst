=====================
UI-Konfigurations-API
=====================

Übersicht
=========

Die UI-Konfigurations-API gibt die Anfangskonfiguration zurück, die eine Single-Page-Anwendung (SPA) benötigt (Theme, Feature-Flags, Paginierungslimits sowie, wenn CSRF erforderlich ist, ein neues CSRF-Token).
Dieser Endpunkt wird anonym vor der Anmeldung aufgerufen.

Informationen zum gemeinsamen Antwort-Envelope und zum Fehlermodell finden Sie unter :doc:`api-overview`.

UI-Konfiguration abrufen
========================

Anfrage
-------

==================  ====================================================
HTTP-Methode         GET
Endpunkt             ``/api/v2/ui/config``
==================  ====================================================

Gibt die von der SPA benötigte Anfangskonfiguration zurück.

Antwort
-------

Bei Erfolg (HTTP 200, UiConfigResponse) wird eine Antwort im gemeinsamen Envelope-Format zurückgegeben (Auszug):

.. code-block:: json

    {
      "response": {
        "status": 0,
        "site_name": "Fess",
        "login_required": false,
        "locales": ["en", "ja"],
        "ui_locale": "ja",
        "default_label_values": [],
        "default_sort": "",
        "theme": {
          "name": "default",
          "display_name": "Default Theme",
          "version": "1.0.0",
          "supported_locales": ["en", "ja"]
        },
        "theme_settings": {},
        "features": {
          "user_favorite": false,
          "search_history": true,
          "search_export": false,
          "similar_documents": false,
          "collapse_type": "none",
          "user_tag": false,
          "popular_word": true,
          "suggest_search_log": true,
          "suggest_documents": true,
          "login_required": false,
          "eoled": false,
          "development_mode": false,
          "search_log_enabled": true,
          "thumbnail_enabled": true,
          "display_label_type": false,
          "clipboard_copy_icon": true,
          "eol_link": "",
          "installation_link": "https://fess.codelibs.org/15.11/install/",
          "login_link": true,
          "sso_enabled": false,
          "osdd_link": true,
          "rag_chat_enabled": false,
          "ai_summary_enabled": false,
          "ai_summary_rate_limit_notice": true,
          "passkey_enabled": false
        },
        "result_link_schemes": ["http", "https", "ftp", "ftps", "file", "smb", "smb1", "storage", "s3", "gcs"],
        "page_size_default": 20,
        "page_size_max": 100,
        "sort_options": [
          {"value": "", "label_key": "labels.search_result_sort_score_desc"}
        ],
        "num_options": [10, 20, 30, 40, 50, 100],
        "lang_options": [
          {"value": "all", "label_key": "labels.searchoptions_all_langs"},
          {"value": "ja", "label_key": "labels.lang_ja"}
        ],
        "label_options": [],
        "notifications": {
          "search_top": "",
          "advance_search": "",
          "login": ""
        },
        "facet_views": [],
        "facet_fields": ["label"],
        "filetype_options": [
          {"value": "html", "label_key": "labels.facet_filetype_html"}
        ],
        "csrf_required": true,
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f"
      }
    }

Die einzelnen Elemente von ``response`` sind wie folgt beschrieben. Alle Felder sind Pflichtfelder.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: Antwortinformationen
   :header-rows: 1
   :widths: 25 15 60

   * - Feld
     - Typ
     - Beschreibung
   * - ``site_name``
     - string
     - Seitenname. Wenn das aktive Theme ein Manifest enthält, ist dies dessen Anzeigename (``display_name``); andernfalls ``Fess``.
   * - ``login_required``
     - boolean
     - Gibt an, ob eine Anmeldung erforderlich ist.
   * - ``locales``
     - string[]
     - Array der verfügbaren Gebietsschemas.
   * - ``ui_locale``
     - string
     - Die Anzeigesprache der Suchoberfläche als BCP-47-Tag (zum Beispiel ``ja`` oder ``pt-BR``). Sie wird aus dem Anfrageparameter ``browser_lang`` (einmal angegeben, wird er in der Sitzung gemerkt), dann aus der Sitzung und dann aus dem Header ``Accept-Language`` bestimmt. Leer, wenn sie sich nicht bestimmen lässt. Nicht zu verwechseln mit ``locales``, das die Suchsprachen auflistet. Ohne Anfrageparameter, ohne Sitzung und ohne ``Accept-Language``-Header ist es die Standardsprache des Servers.
   * - ``default_label_values``
     - string[]
     - Labelwerte, die die Suchoberfläche vorauswählt. Für den aktuellen Benutzer stammen sie aus „Standard-Labelwert“ unter System > Allgemein der Verwaltungsoberfläche, einschließlich der Werte je Rolle oder Gruppe. Ein leeres Array, wenn ``label_options`` leer ist. ``/api/v2/search`` wendet sie nicht an.
   * - ``default_sort``
     - string
     - Sortierwert, den die Suchoberfläche vorauswählt. Für den aktuellen Benutzer stammt er aus „Standard-Sortierwert“ an derselben Stelle. Leer, wenn keiner zutrifft. ``/api/v2/search`` wendet ihn nicht an.
   * - ``theme``
     - object
     - Aktiver Theme-Deskriptor. Siehe nachfolgende Tabelle.
   * - ``theme_settings``
     - object
     - Inhalt von „Theme-Einstellungen“ unter System > Allgemein in der Verwaltungsoberfläche, als flaches Objekt mit Zeichenfolgenwerten je Schlüssel; ``{}``, wenn nichts gesetzt ist. Siehe ``theme_settings`` weiter unten.
   * - ``features``
     - object
     - Feature-Flags. Siehe nachfolgende Tabelle.
   * - ``result_link_schemes``
     - string[]
     - Die URL-Schemata (in Kleinbuchstaben, ohne Doppelpunkt), die ein Suchergebnis-Link und eine ``/go/``-Weiterleitung verwenden dürfen. Es ist der Wert von ``search.result.link.schemes`` in ``fess_config.properties``, und ein leeres Array, wenn der Wert leer ist (siehe :ref:`search-result-link-schemes`).
   * - ``page_size_default``
     - integer
     - Standard-Seitengröße.
   * - ``page_size_max``
     - integer
     - Maximale Seitengröße.
   * - ``sort_options``
     - object[]
     - Sortieroptionen für die Suchoberfläche. Siehe nachfolgende Tabelle.
   * - ``num_options``
     - integer[]
     - Array der wählbaren Seitengrößen. Auf Werte begrenzt, die ``page_size_max`` nicht überschreiten.
   * - ``lang_options``
     - object[]
     - Optionen für den Sprachfilter. Siehe nachfolgende Tabelle.
   * - ``label_options``
     - object[]
     - Optionen für konfigurierte Labels. Siehe nachfolgende Tabelle.
   * - ``notifications``
     - object
     - HTML-Benachrichtigungsschnipsel, die oben in bestimmten Ansichten angezeigt werden. Siehe nachfolgende Tabelle.
   * - ``facet_views``
     - object[]
     - Konfigurierte Facettenabfrage-Ansichtsgruppen. Siehe nachfolgende Tabelle.
   * - ``facet_fields``
     - string[]
     - Die in ``query.facet.fields`` angegebenen Felder, nach denen eine Suche facettieren kann. Nicht integrierte Felder müssen zusätzlich in ``query.additional.facet.fields`` angegeben werden. Höchstens ``api.param.max.array.size`` Einträge (standardmäßig 100). Leer, wenn es keine gibt.
   * - ``filetype_options``
     - object[]
     - Dateitypfacetten-Optionen für das erweiterte Suchformular. Siehe nachfolgende Tabelle.
   * - ``csrf_required``
     - boolean
     - Gibt an, ob ein CSRF-Token erforderlich ist.
   * - ``csrf_token``
     - string
     - Leere Zeichenkette, wenn ``csrf_required`` ``false`` ist; andernfalls das neue, mit der aktuellen Sitzung verknüpfte Token.

theme
~~~~~

``theme`` ist stets vorhanden, aber ein leeres Objekt, wenn kein benutzerdefiniertes Theme mit der Anfrage verknüpft ist.
Aus dem Manifest abgeleitete Schlüssel (``display_name`` / ``version`` / ``supported_locales``) sind nur vorhanden, wenn das aktive Theme ein Manifest enthält.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: theme
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``name``
     - string
     - Theme-Name.
   * - ``display_name``
     - string
     - Angezeigter Theme-Name.
   * - ``version``
     - string
     - Theme-Version.
   * - ``supported_locales``
     - string[]
     - Array der vom Theme unterstützten Gebietsschemas.

theme_settings
~~~~~~~~~~~~~~

Gibt die Einstellungen zurück, die ein Administrator unter „Theme-Einstellungen“ in System > Allgemein der Verwaltungsoberfläche eingetragen hat (Systemeigenschaft ``theme.settings``), als flaches Objekt mit Zeichenfolgenwerten je Schlüssel. |Fess| interpretiert sie nicht; das aktive Theme bestimmt die Schlüssel und ihre Bedeutung. Ist nichts gesetzt, ist das Objekt leer.

.. code-block:: json

    "theme_settings": {
      "filesearch.roots": "smb://server/share/Documents/|file:/data/docs/"
    }

- Ein Schlüssel entspricht ``[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`` und ist weder ``__proto__`` noch ``constructor`` noch ``prototype``.
- Ein Wert hat höchstens 1000 Zeichen und enthält keine Steuerzeichen.
- Zurückgegeben werden nur gültige Einträge, höchstens 100, in der gespeicherten Reihenfolge. Kommt ein Schlüssel mehrfach vor, gilt der Wert der späteren Zeile.
- Dieser Endpunkt kann auch bei aktivierter Option „Anmeldung erforderlich“ ohne Anmeldung aufgerufen werden. In diesem Fall erhält ein anonymer Aufrufer ein leeres Objekt.
- Die Werte sind für alle Benutzer der Suchoberfläche sichtbar und dürfen daher keine geheimen Daten enthalten. Ein Theme muss die Werte ausschließlich als Daten behandeln: niemals als HTML einfügen und niemals als Ziel eines Links oder einer Weiterleitung verwenden.

features
~~~~~~~~

Alle Felder sind Pflichtfelder.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: features
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``user_favorite``
     - boolean
     - Gibt an, ob die Benutzerfavoriten-Funktion aktiviert ist.
   * - ``search_history``
     - boolean
     - Ob der Suchverlauf (``GET /api/v2/search-history``) verfügbar ist (``true``, wenn ``search.history.enabled`` und das Suchprotokoll aktiviert sind).
   * - ``search_export``
     - boolean
     - Ob der Export von Suchergebnissen (``GET /api/v2/documents/export``) aktiviert ist (``api.search.export``).
   * - ``similar_documents``
     - boolean
     - Ob die API für ähnliche Dokumente (``GET /api/v2/documents/{docId}/similar``) aktiviert ist (``api.search.similar``). Immer ``false``, wenn ``search_engine.type`` auf ``vanilla``, ``aws`` oder ``cloud`` gesetzt ist.
   * - ``collapse_type``
     - string
     - Wonach die Suchergebnisse zusammengefasst werden (``result.collapsed``): ``none``, ``minhash`` (ähnlicher Inhalt) oder ``host``.
   * - ``user_tag``
     - boolean
     - Ob benutzereigene Tags aktiviert sind (``user.tag.enabled``): Die Tag-Endpunkte (``/api/v2/tags``, ``/api/v2/documents/{docId}/tags``) antworten, und Suchtreffer enthalten ``tags``.
   * - ``popular_word``
     - boolean
     - Gibt an, ob die Beliebte-Wörter-Funktion aktiviert ist.
   * - ``suggest_search_log``
     - boolean
     - Gibt an, ob Vorschläge aus dem Suchprotokoll aktiviert sind.
   * - ``suggest_documents``
     - boolean
     - Gibt an, ob Vorschläge aus Dokumenten aktiviert sind.
   * - ``login_required``
     - boolean
     - Gibt an, ob eine Anmeldung erforderlich ist.
   * - ``eoled``
     - boolean
     - Gibt an, ob dieser |Fess|-Build das End-of-Life-Datum erreicht hat.
   * - ``development_mode``
     - boolean
     - Immer ``false``. Das Feld zeigte an, dass die eingebettete (Entwicklungs-)Suchmaschine verwendet wurde – eine Konfiguration, die in 15.9 entfallen ist.
   * - ``search_log_enabled``
     - boolean
     - Gibt an, ob das Suchprotokoll aktiviert ist.
   * - ``thumbnail_enabled``
     - boolean
     - Gibt an, ob Vorschaubilder aktiviert sind.
   * - ``display_label_type``
     - boolean
     - Wird ``true``, wenn mindestens ein Label konfiguriert ist.
   * - ``clipboard_copy_icon``
     - boolean
     - Gibt an, ob das Zwischenablage-Kopiersymbol angezeigt wird.
   * - ``eol_link``
     - string
     - Aufgelöste EOL-Informations-URL. Leere Zeichenkette, wenn kein EOL vorliegt oder die URL nicht aufgelöst werden konnte.
   * - ``installation_link``
     - string
     - Aufgelöste Installationsanleitungs-URL. Leere Zeichenkette, wenn die URL nicht aufgelöst werden konnte.
   * - ``login_link``
     - boolean oder string
     - Ob der Anmeldelink angezeigt werden soll („Anmeldelink anzeigen“ unter System > Allgemein der Verwaltungsoberfläche). Ist der Link aktiviert und erfolgt die Anmeldung über SSO (``sso_enabled`` unten ist ``true``), wird statt eines booleschen Werts der String ``"sso/"`` zurückgegeben, eine URL relativ zur Basis-URL der Seite.
   * - ``sso_enabled``
     - boolean
     - ``true``, wenn ``sso.type`` gesetzt und das zuständige ``fess-sso-*``-Plugin installiert ist.
   * - ``osdd_link``
     - boolean
     - ``true``, wenn das OpenSearch-Beschreibungsdokument (``osdd``) bereitgestellt wird (``osdd.link.enabled``; bei ``auto`` wird es unter SSO nicht bereitgestellt).
   * - ``rag_chat_enabled``
     - boolean
     - Gibt an, ob die RAG-Chat-Funktion verfügbar ist.
   * - ``ai_summary_enabled``
     - boolean
     - Gibt an, ob die KI-Zusammenfassung (``POST /api/v2/search/summary``) verfügbar ist: ``true``, wenn ``rag.summary.enabled`` ``true`` ist und ein LLM verfügbar ist. Sie hängt nicht von ``rag.chat.enabled`` ab (siehe :doc:`api-summary`).
   * - ``ai_summary_rate_limit_notice``
     - boolean
     - Gibt an, ob das Theme mitteilt, dass die KI-Zusammenfassung nicht verfügbar ist, wenn sie durch ein Rate-Limit begrenzt wird (das des LLM oder ``api.summary.rate.limit.per.user.per.minute``), statt sie nur auszublenden. ``rag.summary.rate.limit.notice.enabled`` (standardmäßig ``true``) legt es fest (siehe :doc:`api-summary`).
   * - ``passkey_enabled``
     - boolean
     - Gibt an, ob die Anmeldung mit Passkey (WebAuthn) verfügbar ist: ``true``, wenn ``passkey.enabled`` ``true`` ist und ``passkey.rp.id`` und ``passkey.origins`` verwendbare Werte enthalten. Solange es ``false`` ist, antwortet jeder Endpunkt unter ``/api/v2/auth/passkey`` mit ``404`` (siehe :doc:`../config/security-passkey`).

sort_options
~~~~~~~~~~~~

Array der Sortieroptionen für die Suchoberfläche.
Jedes Element enthält ``value`` und ``label_key``.
Elemente mit ``click_count.*`` sind nur vorhanden, wenn das Suchprotokoll aktiviert ist; Elemente mit ``favorite_count.*`` sind nur vorhanden, wenn Benutzerfavoriten aktiviert sind.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elemente von sort_options
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``value``
     - string
     - Sortierwert.
   * - ``label_key``
     - string
     - Label-Schlüssel.

num_options
~~~~~~~~~~~

Integer-Array der wählbaren Seitengrößen. Auf Werte begrenzt, die ``page_size_max`` nicht überschreiten.

lang_options
~~~~~~~~~~~~

Array der Sprachfilteroptionen.
Jedes Element enthält ``value`` und ``label_key``.
Das erste Element ist das ``all``-Sentinel, gefolgt von einem Element pro unterstütztem Sprachcode.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elemente von lang_options
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``value``
     - string
     - Sprachwert.
   * - ``label_key``
     - string
     - Label-Schlüssel.

label_options
~~~~~~~~~~~~~

Array der Optionen für konfigurierte Labels. Leeres Array, wenn keine Labels definiert sind.
Jedes Element enthält ``value`` und ``name``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elemente von label_options
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``value``
     - string
     - Label-Wert.
   * - ``name``
     - string
     - Label-Name.

notifications
~~~~~~~~~~~~~

HTML-Benachrichtigungsschnipsel, die oben in bestimmten Ansichten angezeigt werden. Eine leere Zeichenkette bedeutet, dass keine Benachrichtigung für diese Ansicht vorhanden ist.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: notifications
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``search_top``
     - string
     - Benachrichtigung für die Such-Startseite.
   * - ``advance_search``
     - string
     - Benachrichtigung für die erweiterte Suche.
   * - ``login``
     - string
     - Benachrichtigung für die Anmeldeseite.

facet_views
~~~~~~~~~~~

Array der konfigurierten Facettenabfrage-Ansichtsgruppen. Leeres Array, wenn keine konfiguriert sind.
Jedes Element enthält ``group_name`` und ``queries``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elemente von facet_views
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``group_name``
     - string
     - Gruppenname.
   * - ``queries``
     - object[]
     - Array der Facettenabfragen dieser Gruppe. Jedes Element enthält ``label_key`` (string) und ``value`` (string).

filetype_options
~~~~~~~~~~~~~~~~

Array der Dateitypfacetten-Optionen für das erweiterte Suchformular.
Jedes Element enthält ``value`` und ``label_key``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elemente von filetype_options
   :header-rows: 1
   :widths: 28 15 57

   * - Feld
     - Typ
     - Beschreibung
   * - ``value``
     - string
     - Dateityp-Wert.
   * - ``label_key``
     - string
     - Label-Schlüssel.

Fehlerantwort
-------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Fehlerantwort
   :header-rows: 1
   :widths: 25 75

   * - Statuscode
     - Beschreibung
   * - 400 Bad Request
     - Wenn ein Anfrageparameter angegeben wurde, der sich nicht dekodieren lässt (zum Beispiel ``?q=%ff``). ``error.code`` ist ``invalid_request``.
   * - 405 Method Not Allowed
     - Wenn eine nicht unterstützte HTTP-Methode angegeben wurde.
   * - 500 Internal Server Error
     - Wenn ein interner Serverfehler auftritt.
