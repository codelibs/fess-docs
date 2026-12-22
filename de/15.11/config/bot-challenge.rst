===========================
Bot-Challenge-Konfiguration
===========================

.. note::

   Die Bot-Challenge ist eine :doc:`experimentelle Funktion <experimental-features>`. Sie ist standardmäßig deaktiviert und kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden.

Übersicht
=========

Die Bot-Challenge verlangt für Anfragen, die eine Suche ausführen, einen „Pass (Cookie)“. Clients ohne Pass erhalten eine Seite, auf der der Browser eine kleine Berechnung (proof-of-work) lösen muss, und nur Clients, die sie lösen, erhalten einen Pass. Sie dient dazu, die Last durch Scraper zu verringern, die große Mengen an Anfragen an die Suchseite und die Such-API senden.

Funktionsweise
==============

1. Greift ein Client ohne Pass auf einen Zielpfad zu (standardmäßig die Suchseite, die Chat-Seite, die Such-API und die Chat-API), wird HTTP 403 zurückgegeben. Bei Seitenzugriffen wird die Challenge-Seite, bei API-Zugriffen JSON (``{"error":"challenge_required",...}``) zurückgegeben.
2. Das Skript auf der Challenge-Seite löst einen SHA-256-proof-of-work und sendet die Lösung zusammen mit dem Wert von ``navigator.webdriver`` des Browsers an |Fess|.
3. |Fess| überprüft die Lösung und weist Clients ab, bei denen ``webdriver`` den Wert ``true`` hat, sowie Clients, deren User-Agent oder ``Sec-CH-UA`` ``HeadlessChrome`` enthält.
4. Clients, die bestehen, erhalten ein signiertes Pass-Cookie (``fess_bot_pass``, HttpOnly, SameSite=Lax). Die Seite wird automatisch neu geladen und die Suchergebnisse werden angezeigt.
5. Solange der Pass gültig ist, kann der Client ohne Challenge suchen.

Pass und Challenge sind HMAC-signierte Zeichenfolgen, die ein Ablaufdatum enthalten, und sind an den User-Agent gebunden (nicht an die IP-Adresse). |Fess| speichert sie nicht.

Konfiguration
=============

Die Konfiguration erfolgt in ``app/WEB-INF/classes/fess_config.properties``.

::

    # Bot-Challenge aktivieren (Standard: false)
    bot.challenge.enabled=true

    # Schlüssel für die Signatur. Bei mehreren Knoten auf allen Knoten denselben Wert setzen
    bot.challenge.secret=<zufällige Zeichenfolge>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - Einstellung
     - Standardwert
     - Beschreibung
   * - ``bot.challenge.enabled``
     - ``false``
     - Aktiviert die Bot-Challenge.
   * - ``bot.challenge.secret``
     - (leer)
     - Signaturschlüssel für Pass und Challenge. Ist er leer, wird pro Prozess ein zufälliger Schlüssel erzeugt.
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - Gültigkeitsdauer des Passes (in Sekunden).
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - Anzahl der führenden Nullbits, die der proof-of-work-Hash haben muss. Mit jedem zusätzlichen Bit verdoppelt sich der durchschnittliche Rechenaufwand. Bei 0 wird kein proof-of-work durchgeführt und nur die Angabe des Browsers geprüft.
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - Pfade, für die ein Pass verlangt wird (ohne Kontextpfad). Die angegebenen Pfade und alles darunter (bei ``/search`` also ``/search/...``) sind betroffen. Die Health-Checks (``/api/v1/health``, ``/api/v2/health``) sind nie betroffen.
   * - ``bot.challenge.exempt.ips``
     - (leer)
     - Client-IPs, die von der Challenge ausgenommen sind. Geben Sie hier z. B. IPs für das Monitoring an. Hinter einem Reverse-Proxy, der ``X-Forwarded-For`` nicht sendet, erscheint jeder Client mit der IP des Proxys; tragen Sie ``127.0.0.1`` daher nicht ein.
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - Teilzeichenfolgen von User-Agents, die von der Challenge ausgenommen sind (ohne Unterscheidung von Groß- und Kleinschreibung).

Starten Sie |Fess| nach einer Änderung der Einstellungen neu.

Ausnahmen
=========

Für die folgenden Anfragen wird kein Pass verlangt.

- Anfragen von IP-Adressen, die in ``bot.challenge.exempt.ips`` enthalten sind
- Anfragen, deren User-Agent einen der Werte in ``bot.challenge.exempt.user.agents`` enthält
- API-Anfragen mit einem registrierten, noch gültigen Zugriffstoken (siehe :doc:`../admin/accesstoken-guide`)

Wenn Ihr Monitoring ``/json?type=ping`` aufruft, tragen Sie dessen IP-Adresse in ``bot.challenge.exempt.ips`` ein oder senden Sie ein Zugriffstoken mit. Die Health-Checks (``/api/v1/health``, ``/api/v2/health``) benötigen keinen Pass, für sie ist daher keine Ausnahme nötig.

Wenn Suchmaschinen eine öffentliche Instanz indizieren sollen, belassen Sie den Standardwert ``Googlebot,bingbot``. Da sich der User-Agent fälschen lässt, bedeutet diese Ausnahme, dass die gesamte Prüfung mit einem einzigen Header umgangen werden kann.

Betrieb mit mehreren Knoten
===========================

Ist ``bot.challenge.secret`` leer, verwendet jeder Prozess einen anderen Schlüssel. Wenn Sie mehrere Knoten hinter einem Load Balancer betreiben, setzen Sie auf allen Knoten denselben Wert. Andernfalls weist ein Knoten einen Pass ab, der von einem anderen Knoten ausgestellt wurde.

Verwenden Sie für ``bot.challenge.secret`` einen anderen Wert als für ``app.cipher.key``. Der Standardwert von ``app.cipher.key`` ist öffentlich bekannt.

Themes
======

Das mitgelieferte Theme ``bootstrap`` lädt die Seite neu und besteht damit die Challenge, wenn die Such-API ``challenge_required`` zurückgibt (höchstens einmal alle 10 Sekunden).

Wenn Sie ein eigenes SPA-Theme verwenden, ist dieselbe Behandlung erforderlich. Wenn die Antwort der Such-API (einschließlich der Chat-API) HTTP 403 ist und der Body ``{"error":"challenge_required","challenge_url":"..."}`` lautet, laden Sie die Seite neu, während die Adresse der Suchseite geöffnet bleibt, oder navigieren Sie zu ``challenge_url``.

Einschränkungen
===============

- Die Bot-Challenge soll Clients stoppen, die mit diesem Mechanismus nicht rechnen. HTTP-Clients, die kein JS ausführen, und Clients, die einen Browser mit den Standardeinstellungen automatisieren, werden gestoppt.
- Scraper, die im Hinblick auf diesen Mechanismus entwickelt wurden, lassen sich nicht stoppen. Ein Client, der die Challenge abruft, den proof-of-work selbst löst und ``webdriver=false`` sowie einen normalen User-Agent sendet, kann einen Pass erhalten. Dasselbe gilt für einen Browser, der die Anzeichen der Automatisierung verbirgt.
- Da ein Pass bis zu seinem Ablauf wiederverwendet werden kann, wird die proof-of-work-Berechnung einmal pro Pass durchgeführt, nicht pro Anfrage.
- Clients, die die API aus einem Browser eines anderen Origins aufrufen (z. B. Widgets, die CORS verwenden), werden immer abgewiesen, da das ``SameSite=Lax``-Cookie nicht gesendet wird.
- Die Challenge-Seite zeigt kurze Texte (während der Berechnung, bei fehlgeschlagener Prüfung und für einen Browser ohne JavaScript) in der Sprache mit der höchsten Priorität im ``Accept-Language``-Header des Browsers, sofern sie zu den 16 Sprachen der Konsole gehört. Nur diese erste Sprache wird ausgewertet: Bei ``sr, ja;q=0.9`` erscheint die Seite auf Englisch, nicht auf Japanisch. Für eine Sprache ohne Bundle und für eine Anfrage ohne Header wird Englisch verwendet.
- Die folgenden Pfade sind standardmäßig nicht betroffen.

  - ``/api/v2/suggest-words`` und ``/api/v2/popular-words``: Das mitgelieferte Theme ruft sie von der Startseite aus auf. Die Startseite ist nicht betroffen, sodass Besucher beim ersten Zugriff dort keinen Pass haben. Wenn Sie diese Pfade hinzufügen, werden Suchvorschläge und beliebte Suchwörter nicht mehr angezeigt.
  - ``/api/v2/labels``: Manche Themes rufen ihn von der Startseite aus auf.
  - ``/mcp`` (MCP-Server-Plugin): MCP-Clients können die Challenge nicht ausführen. Um den Pfad zu schützen, setzen Sie ``mcp.auth.mode`` auf ``fess_token``, sodass ein Zugriffstoken erforderlich ist. Das Hinzufügen von ``/mcp`` zu ``bot.challenge.paths`` wird nicht unterstützt: Auch mit Zugriffstoken wird die HTML-Challenge-Seite zurückgegeben.
  - ``/go/`` und Thumbnails: Fügen Sie sie bei Bedarf zu ``bot.challenge.paths`` hinzu.

- Wenn Sie zuverlässig blockieren möchten, verwenden Sie einen vorgeschalteten Reverse-Proxy oder eine WAF (Rate-Limiting, Bot-Schutzdienste usw.).

Protokoll
=========

- Bei Aktivierung wird beim Start eine Warnzeile in ``fess.log`` ausgegeben, dass eine experimentelle Funktion aktiviert ist.
- Ist ``bot.challenge.secret`` leer, wird eine INFO-Zeile ausgegeben, dass ein Schlüssel erzeugt wurde.
- Abgewiesene Anfragen werden nur auf DEBUG-Ebene protokolliert.
