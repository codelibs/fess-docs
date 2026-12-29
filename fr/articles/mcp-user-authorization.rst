====================================================================
Configurer l'authentification des utilisateurs MCP (mode fess_oauth)
====================================================================

Introduction
============

Lorsque le plugin ``fess-webapp-mcp`` est en mode ``fess_oauth``, |Fess| fonctionne comme serveur d'autorisation OAuth 2.1.
L'utilisateur du client MCP se connecte à |Fess| et donne son consentement à la connexion ; le client effectue alors les recherches avec les autorisations de cet utilisateur.

Cette page décrit les prérequis du mode ``fess_oauth``, ses paramètres, les chemins à exposer et la gestion des consentements.
Pour l'installation du plugin et les outils fournis par ``/mcp``, consultez :doc:`guide-20`.

Choisir le mode d'authentification
==================================

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - Autorisations utilisées pour la recherche
     - Usage
   * - ``none`` (valeur initiale)
     - Invité
     - Sans authentification. Vérifications en local
   * - ``fess_token``
     - Celles définies sur le jeton d'accès
     - Traitements par lots ou agents qui ne distinguent pas les utilisateurs
   * - ``oauth``
     - Celles déterminées à partir du JWT émis par un serveur d'autorisation externe
     - Environnements utilisant un serveur d'autorisation existant
   * - ``fess_oauth``
     - Celles de l'utilisateur connecté
     - Environnements qui séparent le périmètre de recherche par utilisateur. Aucun serveur d'autorisation externe n'est nécessaire

Prérequis
=========

- |Fess| 15.10 et ``fess-webapp-mcp`` 15.10.1 ou version ultérieure
- Des comptes pour les utilisateurs (utilisateurs |Fess|, LDAP ou SSO déjà configuré)
- Une URL publique en ``https``. ``http`` n'est utilisable qu'avec ``localhost``, ``127.0.0.1`` et ``[::1]``

.. warning::

   ``fess-webapp-mcp`` 15.10.0 ne prend pas en charge ``fess_oauth``.
   Si vous définissez ``mcp.auth.mode=fess_oauth`` en restant en 15.10.0, ``/mcp`` fonctionne sans authentification.
   Dans une configuration à plusieurs nœuds, mettez à jour le plugin sur tous les nœuds avant d'appliquer ce paramètre.

Activer le mode
===============

Ajoutez les deux lignes suivantes à ``system.properties``.
Le fichier se trouve dans ``app/WEB-INF/conf/system.properties`` pour la version ZIP et dans ``/etc/fess/system.properties`` pour les versions RPM/DEB.

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

Dans ``mcp.oauth.server.issuer``, indiquez l'URL de |Fess| à laquelle les utilisateurs accèdent.
S'il existe un chemin de contexte, incluez-le également.
La modification prend effet en quelques secondes, sans redémarrage.

Avec la version Docker, indiquez les paramètres dans ``compose.yaml``, comme variables d'environnement de ``fess01``, puis recréez le conteneur.

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

Vérifier la configuration
-------------------------

Récupérez les métadonnées du serveur d'autorisation.
Vérifiez que HTTP 200 est renvoyé et que ``issuer`` correspond à l'URL configurée.

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

Appelez ensuite ``/mcp`` sans joindre d'informations d'authentification.
Si HTTP 401 est renvoyé, l'authentification est active.

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

Autoriser les connexions depuis des services web
================================================

Avec la configuration initiale, seuls les clients qui reçoivent le résultat de l'autorisation sur l'ordinateur de l'utilisateur (comme Claude Code) peuvent s'enregistrer.
Si vous utilisez un service web tel que claude.ai, enregistrez l'URI de redirection de ce service.

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Service
     - URI de redirection
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT (Experimental)
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

Séparez plusieurs URI par des virgules.
Indiquez des URL ``https`` complètes. Les caractères génériques ne sont pas utilisables.

.. warning::

   Les résultats de recherche de l'utilisateur et le contenu des documents sont envoyés au service autorisé.
   Déterminez quels documents peuvent être envoyés avant de l'enregistrer.

Enregistrer le serveur dans le client
=====================================

Dans tous les clients, enregistrez ``https://fess.example.com/mcp``.
Le client s'enregistre automatiquement par l'enregistrement dynamique de clients (RFC 7591) ; il n'est donc pas nécessaire d'émettre un identifiant client ni un secret.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Client
     - Méthode d'enregistrement
   * - Claude Code
     - Exécutez ``claude mcp add --transport http fess https://fess.example.com/mcp``, puis authentifiez-vous depuis ``/mcp``
   * - Claude (claude.ai)
     - Ajoutez-le comme connecteur personnalisé. La méthode de connexion est OAuth et le client OAuth est enregistré automatiquement (DCR). Avec les offres Team et Enterprise, c'est le propriétaire de l'organisation qui l'ajoute
   * - ChatGPT (Experimental)
     - Ajoutez-le comme serveur MCP personnalisé utilisant OAuth. Les espaces de travail Business, Enterprise et Edu sont concernés

.. warning::

   Demandez aux utilisateurs de n'autoriser qu'une connexion qu'ils ont eux-mêmes lancée.
   Autoriser un lien envoyé par quelqu'un d'autre pourrait permettre à cette personne de rechercher avec les autorisations de l'utilisateur.
   L'écran de consentement affiche également cet avertissement.

Configurer un proxy inverse
===========================

Paramètres de |Fess|
--------------------

Si |Fess| fonctionne derrière un proxy inverse, définissez les valeurs suivantes dans ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Clé
     - Valeur
   * - ``rate.limit.trusted.proxies``
     - Ajoutez l'adresse IP du proxy à la valeur initiale ``127.0.0.1,::1``. Sinon, tous les utilisateurs partagent les limites de connexion (enregistrement des clients et demandes de jetons), comptées par adresse IP
   * - ``session.cookie.secure``
     - ``true``

Chemins à exposer
-----------------

Les services web se connectent à |Fess| depuis les serveurs du service.
Les seuls chemins qui doivent être exposés sur Internet sont les suivants.

- ``/mcp``
- ``/mcp-oauth/register``, ``/mcp-oauth/token``, ``/mcp-oauth/revoke``, ``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``, ``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

L'écran de connexion et l'écran de consentement sont ouverts par le navigateur de l'utilisateur ; vous pouvez donc aussi ne les exposer qu'au réseau interne.

Autorisez les chemins par correspondance exacte.
Si vous ajoutez une règle de correspondance par préfixe comme ``/css/``, les restrictions risquent d'être contournées avec des chemins tels que ``/css/..;/admin/``.
Si vous utilisez la correspondance par préfixe, rejetez les requêtes dont le chemin contient ``;``, ``%``, ``\``, ``//`` ou ``/..``.

Si vous utilisez un chemin de contexte
--------------------------------------

Les clients recherchent les métadonnées directement à la racine de l'hôte.
Si |Fess| est publié à l'adresse ``https://fess.example.com/fess``, configurez les transferts suivants dans le proxy.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Requête
     - Destination
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

Gérer les consentements
=======================

Durée de validité
-----------------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Utilisateur
     - Durée du consentement
     - Conditions qui y mettent fin avant l'échéance
   * - Utilisateurs |Fess|
     - 7 jours
     - Révocation, changement de mot de passe, de rôles ou de groupes, suppression de l'utilisateur
   * - Utilisateurs LDAP et SSO
     - 8 heures
     - Révocation

Le jeton d'accès est valable 1 heure ; le client le renouvelle tant que le consentement est valide.
Pour les utilisateurs LDAP et SSO, les autorisations détenues au moment de la connexion sont utilisées jusqu'à la fin du consentement.
Même si le compte est désactivé dans le système d'authentification, la recherche reste possible jusqu'à la révocation du consentement ou son expiration.

Révocation
----------

En ouvrant ``https://fess.example.com/mcp-oauth/grants``, vous pouvez consulter la liste des consentements et les révoquer.
Les utilisateurs voient leurs propres consentements, et les administrateurs ceux de tous les utilisateurs.

Les opérations suivantes ne révoquent pas les consentements.

- La déconnexion de |Fess|
- La modification de ``mcp.auth.mode``
- La suppression d'un URI de ``mcp.oauth.server.allowed.redirect.uris`` (seuls les nouveaux consentements sont bloqués)

Même si vous supprimez la connexion côté client, le consentement peut subsister dans |Fess|.
Lorsque vous n'en avez plus besoin, vérifiez dans la liste qu'il a bien été révoqué.

Journal d'audit
---------------

Les consentements et les révocations sont consignés dans le journal d'audit (``audit.log``) sous ``MCP_OAUTH_GRANT`` et ``MCP_OAUTH_REVOKE``.

Paramètres
==========

Les paramètres suivants se définissent dans ``system.properties``.

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - Clé
     - Valeur initiale
     - Description
   * - ``mcp.oauth.server.issuer``
     - (vide)
     - URL publique de |Fess|. Obligatoire
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - (vide)
     - URI de redirection des services web autorisés à se connecter
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - Durée de validité du jeton d'accès (secondes)
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - Durée de validité du consentement des utilisateurs |Fess| (secondes)
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - Durée de validité du consentement des utilisateurs LDAP et SSO (secondes)

Les clés comme ``mcp.oauth.issuer``, qui ne contiennent pas ``server``, sont des paramètres du mode ``oauth``.

Dépannage
=========

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Symptôme
     - Cause et solution
   * - ``/mcp`` répond sans authentification
     - Le plugin est antérieur à la version 15.10.1 ou ``mcp.auth.mode`` n'est pas pris en compte. Vérifiez la version dans [Système] > [Plugin] de la console d'administration
   * - ``/mcp`` renvoie HTTP 503
     - ``mcp.oauth.server.issuer`` est vide ou est une URL ``http`` qui ne respecte pas les prérequis ci-dessus. Cela se produit aussi si la valeur de ``mcp.auth.mode`` est erronée
   * - L'enregistrement du client échoue avec ``invalid_redirect_uri``
     - L'URI de redirection du service ne figure pas dans ``mcp.oauth.server.allowed.redirect.uris``
   * - La connexion s'établit sous un autre utilisateur
     - Une session |Fess| reste ouverte dans le navigateur. Ouvrez ``/logout/``, puis reconnectez-vous
   * - Un document précis n'apparaît pas dans les recherches
     - Les autorisations de l'utilisateur ne contiennent pas le rôle du document. Effectuez la recherche depuis la page de recherche avec le même utilisateur et comparez les résultats

Environnement d'essai
=====================

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ est un environnement Docker Compose dans lequel le mode ``fess_oauth`` est déjà configuré.
Il comprend des documents d'exemple et deux utilisateurs.
Même sur un ordinateur sans URL publique, vous pouvez utiliser le script fourni ``bin/tunnel.py`` pour créer une URL ``https`` temporaire et vous connecter depuis claude.ai.
Pour la procédure et les limitations, consultez le README du dépôt.

Pour aller plus loin
====================

- Les outils de ``/mcp`` et la connexion avec des jetons d'accès : :doc:`guide-20`
- La conception des autorisations des documents : :doc:`guide-05`
- La configuration de LDAP et du SSO : :doc:`guide-15`

Références
==========

- `fess-webapp-mcp README (15.10.1) <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Connecteurs personnalisés de Claude <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
