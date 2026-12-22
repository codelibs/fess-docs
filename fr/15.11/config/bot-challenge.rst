==============================
Configuration du défi anti-bot
==============================

.. note::

   Le défi anti-bot est une :doc:`fonctionnalité expérimentale <experimental-features>`. Il est désactivé par défaut et pourra changer de manière incompatible ou être supprimé dans une version future.

Vue d'ensemble
==============

Le défi anti-bot exige un « pass (Cookie) » pour les requêtes qui effectuent une recherche. Un client sans pass reçoit une page qui fait résoudre au navigateur un petit calcul (proof-of-work), et seuls les clients qui le résolvent se voient délivrer un pass. Il sert à réduire la charge due aux scrapers qui envoient un grand nombre de requêtes à la page de recherche et à l'API de recherche.

Fonctionnement
==============

1. Lorsqu'un client sans pass accède à un chemin ciblé (par défaut la page de recherche, la page de chat, l'API de recherche et l'API de chat), HTTP 403 est renvoyé. Pour l'accès aux pages, la page de défi est renvoyée ; pour l'accès à l'API, du JSON (``{"error":"challenge_required",...}``) est renvoyé.
2. Le script de la page de défi résout un proof-of-work SHA-256 et envoie la solution à |Fess| avec la valeur de ``navigator.webdriver`` du navigateur.
3. |Fess| vérifie la solution et rejette les clients dont ``webdriver`` vaut ``true`` ainsi que ceux dont le User-Agent ou ``Sec-CH-UA`` contient ``HeadlessChrome``.
4. Un client qui réussit reçoit un Cookie de pass signé (``fess_bot_pass``, HttpOnly, SameSite=Lax). La page se recharge automatiquement et les résultats de recherche s'affichent.
5. Pendant la durée de validité du pass, le client peut effectuer des recherches sans défi.

Le pass et le défi sont des chaînes signées par HMAC qui incluent une date d'expiration, et ils sont liés au User-Agent (et non à l'adresse IP). |Fess| ne les stocke pas.

Configuration
=============

La configuration se fait dans ``app/WEB-INF/classes/fess_config.properties``.

::

    # Activer le défi anti-bot (défaut : false)
    bot.challenge.enabled=true

    # Clé utilisée pour la signature. Avec plusieurs nœuds, définissez la même valeur sur tous les nœuds
    bot.challenge.secret=<chaîne aléatoire>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - Paramètre
     - Valeur par défaut
     - Description
   * - ``bot.challenge.enabled``
     - ``false``
     - Active le défi anti-bot.
   * - ``bot.challenge.secret``
     - (vide)
     - Clé de signature du pass et du défi. Si elle est vide, une clé aléatoire est générée pour chaque processus.
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - Durée de validité du pass (en secondes).
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - Nombre de bits zéro de tête que doit avoir le hachage du proof-of-work. Chaque incrément de 1 double la quantité moyenne de calcul. Si la valeur est 0, aucun proof-of-work n'est effectué et seule la déclaration du navigateur est vérifiée.
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - Chemins qui exigent un pass (hors chemin de contexte). Les chemins indiqués et tout ce qui se trouve en dessous (pour ``/search``, ``/search/...``) sont concernés. Les contrôles d'état (``/api/v1/health``, ``/api/v2/health``) ne sont jamais concernés.
   * - ``bot.challenge.exempt.ips``
     - (vide)
     - IP de clients exemptées du défi. Indiquez par exemple les IP utilisées pour la supervision. Derrière un reverse proxy qui n'envoie pas ``X-Forwarded-For``, tous les clients apparaissent avec l'IP du proxy ; n'indiquez donc pas ``127.0.0.1``.
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - Sous-chaînes de User-Agent exemptées du défi (sans distinction de casse).

Après avoir modifié les paramètres, redémarrez |Fess|.

Exemptions
==========

Aucun pass n'est exigé pour les requêtes suivantes.

- Les requêtes provenant d'une adresse IP incluse dans ``bot.challenge.exempt.ips``
- Les requêtes dont le User-Agent contient l'une des valeurs de ``bot.challenge.exempt.user.agents``
- Les requêtes vers l'API qui portent un jeton d'accès enregistré et encore valide (voir :doc:`../admin/accesstoken-guide`)

Si votre supervision appelle ``/json?type=ping``, indiquez son adresse IP dans ``bot.challenge.exempt.ips`` ou envoyez un jeton d'accès. Les contrôles d'état (``/api/v1/health``, ``/api/v2/health``) n'exigent pas de pass et n'ont donc besoin d'aucune exemption.

Si vous souhaitez que les moteurs de recherche indexent une instance publique, conservez la valeur par défaut ``Googlebot,bingbot``. Le User-Agent pouvant être usurpé, cette exemption signifie que l'ensemble de la vérification peut être contourné avec un seul en-tête.

Utilisation avec plusieurs nœuds
================================

Si ``bot.challenge.secret`` est vide, chaque processus utilise une clé différente. Si vous placez plusieurs nœuds derrière un répartiteur de charge, définissez la même valeur sur tous les nœuds. Sinon, un nœud rejette le pass délivré par un autre nœud.

Utilisez pour ``bot.challenge.secret`` une valeur différente de ``app.cipher.key``. La valeur par défaut de ``app.cipher.key`` est publique.

Thèmes
======

Le thème ``bootstrap`` fourni recharge la page pour passer le défi lorsque l'API de recherche renvoie ``challenge_required`` (au plus une fois toutes les 10 secondes).

Si vous utilisez votre propre thème SPA, le même traitement est nécessaire. Lorsque la réponse de l'API de recherche (y compris l'API de chat) est HTTP 403 et que son corps est ``{"error":"challenge_required","challenge_url":"..."}``, rechargez la page en laissant ouverte l'adresse de la page de recherche, ou naviguez vers ``challenge_url``.

Limites
=======

- Le défi anti-bot sert à arrêter les clients qui n'ont pas été conçus en tenant compte de ce mécanisme. Les clients HTTP qui n'exécutent pas JS et les clients qui automatisent un navigateur avec les paramètres par défaut sont arrêtés.
- Les scrapers conçus en tenant compte de ce mécanisme ne peuvent pas être arrêtés. Un client qui récupère le défi, résout lui-même le proof-of-work et envoie ``webdriver=false`` ainsi qu'un User-Agent normal peut obtenir un pass. Il en va de même pour un navigateur qui masque les indices d'automatisation.
- Comme un pass peut être réutilisé jusqu'à son expiration, le calcul du proof-of-work est effectué une fois par pass, et non une fois par requête.
- Les clients qui appellent l'API depuis un navigateur d'une autre origine (comme les widgets qui utilisent CORS) sont toujours rejetés, car le Cookie ``SameSite=Lax`` n'est pas envoyé.
- La page de défi affiche de courts textes (pendant le calcul, en cas d'échec de la vérification et pour un navigateur sans JavaScript) dans la langue de plus haute priorité de l'en-tête ``Accept-Language`` du navigateur, si elle fait partie des 16 langues de la console. Seule cette première langue est lue : avec ``sr, ja;q=0.9``, la page est en anglais, pas en japonais. Une langue sans fichier de messages, ou une requête sans cet en-tête, est servie en anglais.
- Les chemins suivants ne sont pas concernés par défaut.

  - ``/api/v2/suggest-words`` et ``/api/v2/popular-words`` : le thème fourni les appelle depuis la page d'accueil. La page d'accueil n'est pas concernée, un visiteur n'y a donc pas de pass lors de son premier accès ; si vous ajoutez ces chemins, les suggestions et les mots populaires ne s'affichent plus.
  - ``/api/v2/labels`` : certains thèmes l'appellent depuis la page d'accueil.
  - ``/mcp`` (plugin serveur MCP) : les clients MCP ne peuvent pas exécuter le défi. Pour le protéger, définissez ``mcp.auth.mode`` sur ``fess_token`` afin qu'un jeton d'accès soit exigé. L'ajout de ``/mcp`` à ``bot.challenge.paths`` n'est pas pris en charge : la page de défi HTML est renvoyée même avec un jeton d'accès.
  - ``/go/`` et les miniatures : ajoutez-les à ``bot.challenge.paths`` si nécessaire.

- Si vous avez besoin d'un blocage fiable, utilisez un reverse proxy ou un WAF placé en amont (limitation de débit, services de protection contre les bots, etc.).

Journaux
========

- Lorsqu'il est activé, une ligne d'avertissement indiquant qu'une fonctionnalité Experimental est activée est écrite dans ``fess.log`` au démarrage.
- Lorsque ``bot.challenge.secret`` est vide, une ligne INFO indiquant qu'une clé a été générée est écrite.
- Les requêtes rejetées ne sont enregistrées qu'au niveau DEBUG.
