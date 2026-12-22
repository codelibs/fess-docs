===========================
Bot Challenge Configuration
===========================

.. note::

   The bot challenge is an :doc:`experimental feature <experimental-features>`. It is disabled by default, and it may change incompatibly or be removed in a future release.

Overview
========

The bot challenge requires a "pass (Cookie)" for requests that perform a search. A client without a pass is served a page that makes the browser solve a small computation (proof-of-work), and only clients that solve it are issued a pass. Use it to reduce the load from scrapers that send a large number of requests to the search page and the search API.

How It Works
============

1. When a client without a pass accesses a target path (by default the search page, the chat page, the search API and the chat API), HTTP 403 is returned. Page requests receive the challenge page, and API requests receive JSON (``{"error":"challenge_required",...}``).
2. The script on the challenge page solves a SHA-256 proof-of-work and sends the solution to |Fess| together with the value of the browser's ``navigator.webdriver``.
3. |Fess| verifies the solution and rejects clients whose ``webdriver`` is ``true`` and clients whose User-Agent or ``Sec-CH-UA`` contains ``HeadlessChrome``.
4. A client that passes is issued a signed pass Cookie (``fess_bot_pass``, HttpOnly, SameSite=Lax). The page reloads automatically and the search results are displayed.
5. While the pass is valid, the client can search without a challenge.

The pass and the challenge are HMAC-signed strings that include an expiry time, and they are bound to the User-Agent (not to the IP address). |Fess| does not store them.

Configuration
=============

Configure it in ``app/WEB-INF/classes/fess_config.properties``.

::

    # Enable the bot challenge (default: false)
    bot.challenge.enabled=true

    # Key used for signing. On multiple nodes, set the same value on all nodes
    bot.challenge.secret=<random string>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - Setting
     - Default
     - Description
   * - ``bot.challenge.enabled``
     - ``false``
     - Enables the bot challenge.
   * - ``bot.challenge.secret``
     - (empty)
     - Signing key for the pass and the challenge. If empty, a random key is generated for each process.
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - Validity period of the pass (in seconds).
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - Number of leading zero bits that the proof-of-work hash must have. Each increment of 1 doubles the average amount of computation. If set to 0, no proof-of-work is performed and only the browser's self-report is checked.
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - Paths that require a pass (excluding the context path). The specified paths and everything under them (for ``/search``, ``/search/...``) are targeted. The health checks (``/api/v1/health``, ``/api/v2/health``) are never targeted.
   * - ``bot.challenge.exempt.ips``
     - (empty)
     - Client IPs exempt from the challenge. Specify IPs such as those used for monitoring. Behind a reverse proxy that does not send ``X-Forwarded-For``, every client appears as the proxy's IP, so do not list ``127.0.0.1``.
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - Substrings of User-Agent values exempt from the challenge (case-insensitive).

After changing the settings, restart |Fess|.

Exemptions
==========

A pass is not required for the following requests.

- Requests from an IP address included in ``bot.challenge.exempt.ips``
- Requests whose User-Agent contains any of the values in ``bot.challenge.exempt.user.agents``
- API requests that carry a registered access token within its validity period (see :doc:`../admin/accesstoken-guide`)

If your monitoring calls ``/json?type=ping``, list its IP address in ``bot.challenge.exempt.ips`` or send an access token. The health checks (``/api/v1/health``, ``/api/v2/health``) need no pass, so no exemption is needed for them.

If you want search engines to index a public instance, keep the default ``Googlebot,bingbot``. Because the User-Agent can be spoofed, this exemption means that the whole check can be bypassed with a single header.

Using Multiple Nodes
====================

If ``bot.challenge.secret`` is empty, each process uses a different key. When you place multiple nodes behind a load balancer, set the same value on all nodes. Otherwise, a pass issued by one node is rejected by another node.

Use a value for ``bot.challenge.secret`` that is different from ``app.cipher.key``. The default value of ``app.cipher.key`` is public.

Themes
======

When the search API returns ``challenge_required``, the bundled ``bootstrap`` theme reloads the page to pass the challenge (at most once every 10 seconds).

If you use your own SPA theme, you need the same handling. When a response from the search API (including the chat API) is HTTP 403 and its body is ``{"error":"challenge_required","challenge_url":"..."}``, reload the page while keeping the address of the search page open, or navigate to ``challenge_url``.

Limitations
===========

- The bot challenge is meant to stop clients that do not anticipate this mechanism. HTTP clients that do not run JS, and clients that automate a browser with the default settings, are stopped.
- Scrapers built with this mechanism in mind cannot be stopped. A client that fetches the challenge, solves the proof-of-work on its own, and sends ``webdriver=false`` and a normal User-Agent can obtain a pass. The same applies to a browser that hides the signs of automation.
- Because a pass can be reused until it expires, the proof-of-work computation is done once per pass, not once per request.
- A client that calls the API from a browser of a different origin (such as a widget that uses CORS) is always rejected, because the ``SameSite=Lax`` Cookie is not sent.
- The challenge page shows short texts (while it computes, when the check fails, and for a browser without JavaScript) in the highest-priority language of the browser's ``Accept-Language`` header, if it is one of the 16 languages of the console. Only that first language is read: with ``sr, ja;q=0.9`` the page is in English, not Japanese. A language without a bundle, and a request without the header, get English.
- The following paths are not targeted by default.

  - ``/api/v2/suggest-words`` and ``/api/v2/popular-words``: the bundled theme calls them from the top page. The top page is not targeted, so a first-time visitor has no pass there, and suggestions and popular words stop appearing if you add these paths.
  - ``/api/v2/labels``: some themes call it from the top page.
  - ``/mcp`` (MCP server plugin): MCP clients cannot run the challenge. To protect it, set ``mcp.auth.mode`` to ``fess_token`` so that an access token is required. Adding ``/mcp`` to ``bot.challenge.paths`` is not supported: it answers the HTML challenge page even with an access token.
  - ``/go/`` and thumbnails: add them to ``bot.challenge.paths`` if you need to.

- If you need to block reliably, use a reverse proxy or WAF in front (rate limiting, a bot protection service, and so on).

Logs
====

- When enabled, one warning line is written to ``fess.log`` at startup, stating that an Experimental feature is enabled.
- When ``bot.challenge.secret`` is empty, one INFO line is written, stating that a key was generated.
- Rejected requests are recorded only at the DEBUG level.
