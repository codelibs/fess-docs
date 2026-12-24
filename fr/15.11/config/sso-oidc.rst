======================================
Configuration SSO avec OpenID Connect
======================================

Vue d'ensemble
==============

|Fess| prend en charge l'authentification Single Sign-On (SSO) utilisant OpenID Connect (OIDC).
OpenID Connect est un protocole d'authentification basé sur OAuth 2.0 qui utilise des ID Tokens (JWT) pour l'authentification des utilisateurs.
En utilisant l'authentification OpenID Connect, les informations utilisateur authentifiées par un OpenID Provider (OP) peuvent être intégrées avec |Fess|.

.. note::
   La prise en charge de l'authentification OpenID Connect provient du plugin
   ``fess-sso-oidc``, qui ne fait pas partie de la distribution. Installez-le depuis la page
   « Système > Plugin » de l'interface d'administration ou avec
   ``bin/fess-setup install plugin fess-sso-oidc``. Le plugin s'appelle ``fess-sso-oidc`` alors
   que la valeur de ``sso.type`` reste ``oic``.
   Jusque-là, avec ``sso.type=oic``, toute requête vers ``/sso/`` est simplement redirigée vers
   la page de connexion.

Fonctionnement de l'authentification OpenID Connect
----------------------------------------------------

Dans l'authentification OpenID Connect, |Fess| fonctionne comme une Relying Party (RP) et collabore avec un OpenID Provider (OP) externe pour l'authentification.

1. L'utilisateur accède au point de terminaison SSO de |Fess| (``/sso/``)
2. |Fess| redirige vers le point de terminaison d'autorisation de l'OP
3. L'utilisateur s'authentifie auprès de l'OP
4. L'OP redirige le code d'autorisation vers |Fess|
5. |Fess| utilise le code d'autorisation pour obtenir un ID Token depuis le point de terminaison de jeton
6. |Fess| vérifie les claims de l'ID Token (JWT), en extrait les informations utilisateur et connecte l'utilisateur

.. note::
   |Fess| utilise le flux de code d'autorisation (Authorization Code Flow). L'ID Token est obtenu directement depuis le point de terminaison de jeton via un canal arrière (communication serveur à serveur) entre |Fess| et l'OP, sans passer par le navigateur.
   |Fess| décode l'ID Token pour extraire les claims (``email``, ``groups``, etc.) et constituer les informations utilisateur, mais ne procède pas à la vérification cryptographique de la signature JWT. OpenID Connect Core l'autorise, car le jeton est reçu directement depuis le point de terminaison de jeton via TLS ; l'URL du point de terminaison de jeton (``oic.token.server.url``) doit donc être en HTTPS. ``http`` n'est accepté que pour ``localhost``, ``127.x.x.x`` et ``::1``.
   |Fess| vérifie en revanche les claims : ``aud`` doit contenir ``oic.client.id`` (et ``azp``, lorsqu'il est présent, doit lui être égal), ``exp`` doit être présent et ne pas être dépassé (un décalage d'horloge pouvant atteindre 300 secondes est toléré), et ``iss`` doit être égal à ``oic.issuer`` lorsque cette clé est définie. Sans ``oic.issuer``, ``iss`` n'est pas vérifié et un avertissement est journalisé lors de la première connexion après chaque démarrage. Un ``nonce`` est envoyé avec chaque requête d'autorisation, et le claim ``nonce`` de l'ID Token doit lui être égal ; un jeton sans ce claim, ou avec une autre valeur, est refusé. Un OP qui ne renvoie pas le ``nonce`` ne peut pas être utilisé, et aucun paramètre ne permet de désactiver cette vérification. PKCE (S256) est utilisé par défaut : chaque requête d'autorisation comporte un ``code_challenge``, et la requête de jeton envoie le ``code_verifier``. Définissez ``oic.pkce=false`` dans ``system.properties`` uniquement pour un OP qui rejette PKCE (l'interface d'administration n'a pas de champ pour cela ; la clé est lue à chaque connexion, aucun redémarrage n'est donc nécessaire). ``iat`` et ``nbf`` ne sont pas vérifiés.

Pour l'intégration avec la recherche basée sur les rôles, voir :doc:`security-role`.

.. note::
   La session de connexion de |Fess| ne prend pas fin lorsque les jetons émis par l'OP expirent. |Fess| ne vérifie ``exp`` de l'ID Token que lorsque l'utilisateur se connecte, et la durée de vie du jeton n'est pas utilisée pour la session. Lorsque ``oic.jwks.uri`` n'est pas défini, la connexion dure jusqu'à ce que l'utilisateur se déconnecte ou que le délai d'expiration de la session soit atteint. Pour mettre fin à la session |Fess| lorsque l'utilisateur se déconnecte auprès de l'OP, configurez la `Déconnexion par canal arrière (back-channel logout)`_. SAML est différent : sa session prend fin avec celle de l'IdP (voir :doc:`sso-saml`).

.. note::
   Lorsque vous exécutez plusieurs nœuds, définissez la variable d'environnement ``FESS_SESSION_STORE=opensearch`` pour partager la session HTTP entre eux ; une connexion commencée sur un nœud peut alors être terminée sur un autre. Mettez à jour le plugin sur chaque nœud en 15.11 avant de l'activer : un plugin 15.9.0 ne partage pas l'état de la connexion, et un utilisateur qui revient sur un autre nœud reste anonyme. Configurez des sessions persistantes (sticky sessions) sur le répartiteur de charge, que les sessions soient partagées ou non.

   Avec ``FESS_SESSION_STORE=opensearch``, ajouter ou retirer un plugin SSO (``fess-sso-saml``, ``fess-sso-oidc`` ou ``fess-sso-entraid``) change la version de format des sessions stockées. Toutes les sessions stockées deviennent alors invalides et tous les utilisateurs doivent se reconnecter. Installez ou retirez ces plugins sur tous les nœuds : un nœud dont l'ensemble de ces plugins diffère de celui des autres nœuds ne peut pas lire les sessions que ceux-ci ont stockées, et ils ne peuvent pas lire les siennes. Les autres plugins, tels que les plugins de stockage, de scripts et SPNEGO, ne changent pas le format.

Prérequis
=========

Avant de configurer l'authentification OpenID Connect, vérifiez les prérequis suivants :

- |Fess| 15.11 ou supérieur est installé
- Un fournisseur compatible OpenID Connect (OP) est disponible
- |Fess| est accessible via HTTPS (requis pour les environnements de production)
- Vous avez la permission d'enregistrer |Fess| comme client (RP) côté OP

Exemples de fournisseurs pris en charge :

- Microsoft Entra ID (Azure AD)
- Google Workspace / Google Cloud Identity
- Okta
- Keycloak
- Auth0
- Autres fournisseurs compatibles OpenID Connect

Configuration de base
=====================

Activation du SSO
-----------------

Pour activer l'authentification OpenID Connect, ajoutez le paramètre suivant dans ``app/WEB-INF/conf/system.properties`` :

::

    sso.type=oic

.. note::
   ``sso.type`` ainsi que les paramètres ``oic.*`` décrits ci-après, à l'exception de ``oic.issuer``, ``oic.jwks.uri`` et ``oic.email.verified.required``, peuvent également être configurés et modifiés depuis la page « Système > Général » de l'interface d'administration.
   Les paramètres modifiés dans l'interface d'administration sont enregistrés dans ``system.properties`` et sont conservés après redémarrage.
   L'interface d'administration n'a pas de champ pour ``oic.issuer``, ``oic.jwks.uri`` ni ``oic.email.verified.required`` ; écrivez-les dans ``system.properties`` ou indiquez-les comme décrit ci-dessous.

.. note::
   Une clé ``oic.*`` absente de ``system.properties`` est également lue dans l'option ``-Dfess.system.<key>`` et dans
   la variable d'environnement ``FESS_SYSTEM_<KEY>`` (``oic.client.secret`` correspond à
   ``FESS_SYSTEM_OIC_CLIENT_SECRET``). Une valeur enregistrée dans ``system.properties`` est prioritaire, puis une
   option ayant une valeur, puis la variable. Indiquez le secret client au moyen de la variable : une option est visible
   dans la liste des processus. Pour plus de détails, consultez :ref:`config-env-override`.

Configuration du fournisseur
----------------------------

Configurez les informations obtenues de votre OP.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Par défaut
   * - ``oic.auth.server.url``
     - URL du point de terminaison d'autorisation
     - ``https://accounts.google.com/o/oauth2/auth``
   * - ``oic.token.server.url``
     - URL du point de terminaison de jeton
     - ``https://accounts.google.com/o/oauth2/token``
   * - ``oic.issuer``
     - Identifiant de l'émetteur (optionnel). Lorsqu'il est défini, le claim ``iss`` de l'ID Token doit lui être strictement égal (une barre oblique finale compte)
     - (vide : ``iss`` n'est pas vérifié)
   * - ``oic.jwks.uri``
     - Le ``jwks_uri`` de l'OP (optionnel). Le définir active le back-channel logout (voir `Déconnexion par canal arrière (back-channel logout)`_)
     - (vide : pas de back-channel logout)

.. note::
   Ces URL et l'émetteur peuvent être obtenus depuis le point de terminaison Discovery de l'OP (``/.well-known/openid-configuration``) ; l'émetteur correspond à sa valeur ``issuer``.

   L'URL du point de terminaison de jeton (``oic.token.server.url``) doit être en HTTPS. ``http`` n'est accepté que si l'hôte est ``localhost`` (sans distinction de casse), une adresse IPv4 de la forme ``127.x.x.x`` ou ``::1``. L'hôte est comparé tel qu'il est écrit et n'est jamais résolu ; un nom de service Docker Compose (par exemple ``http://keycloak:8080/...``) ou un nom d'hôte interne est donc refusé en ``http``, même s'il désigne la même machine.

   Seul le point de terminaison de jeton est contrôlé, pas le point de terminaison d'autorisation (``oic.auth.server.url``). Le contrôle a lieu à la connexion, pas au démarrage. Définir ``oic.issuer`` n'assouplit pas cette règle ; cela active seulement la vérification du claim ``iss``.

Configuration du client
-----------------------

Configurez les informations client enregistrées auprès de l'OP.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Par défaut
   * - ``oic.client.id``
     - ID client
     - (vide)
   * - ``oic.client.secret``
     - Secret client
     - (vide)
   * - ``oic.scope``
     - Scopes demandés
     - (vide)

.. note::
   Le scope doit inclure au moins ``openid``.
   Pour récupérer l'adresse e-mail de l'utilisateur, spécifiez ``openid email``.

Configuration de l'URL de redirection
--------------------------------------

Configurez l'URL de callback après l'authentification.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Par défaut
   * - ``oic.redirect.url``
     - URL de redirection (URL de callback)
     - ``{oic.base.url}/sso/``
   * - ``oic.base.url``
     - URL de base de |Fess|
     - ``http://localhost:8080``

.. note::
   Si ``oic.redirect.url`` est omis, il est automatiquement construit à partir de ``oic.base.url``.
   Pour les environnements de production, définissez ``oic.base.url`` sur une URL HTTPS.

.. warning::
   « Omis » signifie que la clé n'existe pas du tout. Si vous enregistrez ``oic.redirect.url`` vide dans la page « Système > Général » de l'interface d'administration, la clé est supprimée et ``{oic.base.url}/sso/`` est utilisé.
   En revanche, une ligne ``oic.redirect.url=`` (seule la valeur est vide) écrite à la main dans ``system.properties`` n'est pas un paramètre omis mais une valeur vide : la requête d'autorisation porte alors un paramètre ``redirect_uri`` sans valeur.
   Il ne correspond pas à l'URI de redirection enregistré auprès de l'OP, qui le refuse ; la connexion échoue.
   Indiquez une valeur ou supprimez la ligne.
   Une option vide ``-Dfess.system.oic.redirect.url=`` alors que la variable n'est pas définie a le même effet.

Configuration des attributs utilisateur
----------------------------------------

Configurez les groupes et rôles par défaut à attribuer aux utilisateurs authentifiés via OIDC.
L'identifiant utilisateur, les groupes et les rôles sont déterminés comme suit :

- **Identifiant utilisateur** : extrait du claim ``email`` de l'ID Token (JWT). Pour cette raison, le scope doit en pratique inclure ``email`` (si le claim ``email`` ne peut pas être obtenu, la connexion ne s'effectuera pas correctement).
- **Groupes** : extraits du claim ``groups`` de l'ID Token. Si le claim ``groups`` est absent, la valeur de ``oic.default.groups`` est utilisée. Un tableau ``groups`` vide est considéré comme présent : ``oic.default.groups`` n'est alors pas utilisé et l'utilisateur est traité comme n'ayant aucun groupe.
- **Rôles** : la valeur de ``oic.default.roles`` est toujours utilisée (il n'existe pas de mécanisme permettant d'extraire les rôles depuis les claims de l'ID Token).

.. note::
   |Fess| utilise telles quelles les valeurs du claim ``groups`` : aucune interrogation de
   l'annuaire n'est effectuée et les groupes imbriqués (transitifs) ne sont pas développés.
   La présence des groupes parents dépend donc uniquement de la configuration des claims de l'OP,
   contrairement à :doc:`sso-entraid`, où |Fess| résout les groupes parents en utilisant l'API
   Microsoft Graph.
   La valeur du claim devient telle quelle la permission de recherche. Si l'OP est configuré pour
   émettre les chemins de groupe complets, il envoie des valeurs comme ``/parent/enfant``, qui ne
   correspondent pas aux documents étiquetés avec le seul nom du groupe.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Par défaut
   * - ``oic.default.groups``
     - Groupes par défaut (séparés par des virgules)
     - (vide)
   * - ``oic.default.roles``
     - Rôles par défaut (séparés par des virgules)
     - (vide)
   * - ``oic.email.verified.required``
     - Avec ``true``, une connexion est refusée si le claim ``email_verified`` de l'ID Token n'est pas true. La clé est lue à chaque connexion, aucun redémarrage n'est donc nécessaire
     - ``false``

.. note::
   Par défaut, |Fess| ne vérifie pas si l'OP a validé l'adresse du claim ``email``.
   Si les utilisateurs peuvent définir ou modifier eux-mêmes leur adresse auprès de l'OP, définissez ``oic.email.verified.required=true``.
   Une connexion dont le claim ``email_verified`` est false ou absent est alors refusée ; vérifiez donc au préalable que l'OP envoie ce claim avec la valeur true pour vos utilisateurs.
   Keycloak, par exemple, envoie ``false`` pour un utilisateur créé par un administrateur sans activer « Email verified ».

.. note::
   Pour utiliser la recherche basée sur les rôles, vous devez attribuer des groupes ou des rôles appropriés aux utilisateurs.
   Pour plus de détails, voir :doc:`security-role`.

Configuration côté OP
=====================

Lors de l'enregistrement de |Fess| comme client (RP) côté OP, configurez les informations suivantes :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Paramètre
     - Valeur
   * - Type d'application
     - Application web
   * - URI de redirection / URL de callback
     - ``https://<Hôte Fess>/sso/``
   * - Scopes autorisés
     - ``openid`` et les scopes requis (``email``, ``profile``, etc.)

Informations à obtenir de l'OP
-------------------------------

Obtenez les informations suivantes depuis l'écran de configuration ou le point de terminaison Discovery de l'OP pour la configuration de |Fess| :

- **Point de terminaison d'autorisation (Authorization Endpoint)** : URL pour initier l'authentification utilisateur
- **Point de terminaison de jeton (Token Endpoint)** : URL pour obtenir les jetons
- **Émetteur (Issuer)** (optionnel) : valeur ``issuer`` du document Discovery, utilisée pour ``oic.issuer``
- **ID client** : Identifiant client émis par l'OP
- **Secret client** : Clé secrète utilisée pour l'authentification du client

.. note::
   La plupart des OP vous permettent de vérifier les URL des points de terminaison d'autorisation et de jeton depuis le
   point de terminaison Discovery (``https://<OP>/.well-known/openid-configuration``).

Déconnexion par canal arrière (back-channel logout)
===================================================

Avec `OpenID Connect Back-Channel Logout 1.0 <https://openid.net/specs/openid-connect-backchannel-1_0.html>`__, l'OP signale à |Fess|, de serveur à serveur, qu'une connexion a pris fin auprès de l'OP, et |Fess| met fin à la session de cette connexion.
Sans cette fonction, une session |Fess| se poursuit après la déconnexion auprès de l'OP.

Activation
----------

Définissez le ``jwks_uri`` de l'OP dans ``app/WEB-INF/conf/system.properties``. Le définir active le back-channel logout ; aucun autre paramètre n'est à modifier.

::

    oic.jwks.uri=https://op.example.com/jwks

- L'interface d'administration n'a pas de champ pour ``oic.jwks.uri``.
- ``oic.issuer`` et ``oic.client.id`` doivent aussi être définis, car le jeton de déconnexion est vérifié par rapport à eux. Si l'un d'eux est vide, toutes les requêtes de déconnexion sont refusées.
- ``oic.jwks.uri`` doit être en HTTPS. Comme pour le point de terminaison de jeton, ``http`` n'est accepté que lorsque l'hôte est ``localhost``, ``127.x.x.x`` ou ``::1``. Le contrôle a lieu lorsque les clés sont récupérées pour une requête de déconnexion, et une URL qui ne le respecte pas fait refuser la requête.
- ``jwks_uri`` et ``issuer`` peuvent être obtenus depuis le point de terminaison Discovery de l'OP (``/.well-known/openid-configuration``), où ``backchannel_logout_supported`` indique si l'OP prend en charge cette fonction.

Enregistrement auprès de l'OP
-----------------------------

- Dans les paramètres du client de l'OP, enregistrez ``https://<Hôte Fess>/sso/logout`` comme URL de back-channel logout.
- Si l'OP propose l'option (``backchannel_logout_session_required``), faites-lui inclure l'identifiant de session (``sid``) dans le jeton de déconnexion. Avec ``sid``, seule la session correspondante prend fin, et non toutes les sessions de l'utilisateur. L'ID Token émis à la connexion doit contenir le même ``sid``.

Comportement
------------

- L'OP envoie par POST un paramètre ``logout_token`` à ``/sso/logout``. |Fess| répond ``200`` lorsque la déconnexion a été enregistrée et ``400`` sinon, avec ``Cache-Control: no-store`` dans les deux cas.
- Sont vérifiés : la signature du jeton de déconnexion (RS256, RS384, RS512, ES256, ES384 ou ES512, avec une clé du document ``jwks_uri``), ``iss`` (``oic.issuer``), ``aud`` (``oic.client.id``), ``iat`` et ``exp`` (avec le même décalage d'horloge de 300 secondes que pour l'ID Token ; un jeton émis il y a plus d'une heure est refusé), ``jti``, ``events``, l'absence de ``nonce`` et la présence de ``sid`` ou ``sub``. Un jeton qui échoue à une vérification et un jeton déjà accepté (même ``jti``) sont refusés avec ``400``, et aucune session ne prend fin. Lorsque ``oic.jwks.uri`` n'est pas défini, toutes les requêtes de déconnexion sont également refusées avec ``400``.
- Avec ``sid`` dans le jeton, seule la session de la connexion qui porte ce ``sid`` prend fin. Avec ``sub`` seul, toutes les sessions de cet utilisateur ouvertes avant que |Fess| reçoive la requête prennent fin. Une connexion dont l'ID Token ne contenait pas de ``sid`` n'est pas terminée par un jeton qui contient ``sid``.
- Une session prend fin lors de sa prochaine utilisation, et cette requête est traitée comme anonyme. Aucune déconnexion n'est renvoyée à l'OP ; seule la session |Fess| prend fin. Le journal d'audit enregistre ``SESSION_END`` avec le ``reason`` ``idp_session_ended`` (voir :doc:`../install/security`).
- La déconnexion est enregistrée dans l'index coordinateur du moteur de recherche (``fess_config.coordinator``), que tous les nœuds lisent ; elle fonctionne donc avec plusieurs nœuds, que les sessions HTTP soient partagées avec ``FESS_SESSION_STORE=opensearch`` ou non. Sur le nœud qui a reçu la requête, la session prend fin sans délai à sa requête suivante. Un autre nœud vérifie l'enregistrement au plus toutes les 30 secondes ; une session peut donc s'y poursuivre jusqu'à 30 secondes après la requête.
- Si l'index coordinateur ne peut pas être lu, aucune session ne prend fin (un avertissement est journalisé une seule fois). Avec ``sub`` seul, l'heure d'une connexion peut être comparée à l'heure à laquelle un autre nœud a reçu la requête ; gardez donc les horloges des nœuds synchronisées.
- La première requête refusée de chaque type est journalisée comme avertissement, et les suivantes au niveau DEBUG. Ni le jeton, ni ``sid``, ni ``sub`` ne sont journalisés.
- Les jetons de déconnexion chiffrés (JWE) et le front-channel logout ne sont pas pris en charge.

Exemples de configuration
=========================

Configuration minimale (pour les tests)
----------------------------------------

Voici un exemple de configuration minimale pour la vérification dans un environnement de test.

::

    # Activer SSO
    sso.type=oic

    # Configuration du fournisseur (définir les valeurs obtenues de l'OP)
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # Configuration du client
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email

    # URL de redirection (environnement de test)
    oic.redirect.url=http://localhost:8080/sso/

Configuration recommandée (pour la production)
-----------------------------------------------

Voici un exemple de configuration recommandée pour les environnements de production.

::

    # Activer SSO
    sso.type=oic

    # Configuration du fournisseur
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # Émetteur (la valeur « issuer » du document Discovery)
    oic.issuer=https://op.example.com

    # Configuration du client
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email profile

    # URL de base (utiliser HTTPS pour la production)
    oic.base.url=https://fess.example.com

Dépannage
=========

Problèmes courants et solutions
--------------------------------

Impossible de retourner à |Fess| après l'authentification
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Vérifiez que l'URI de redirection est correctement configurée côté OP
- Assurez-vous que la valeur de ``oic.redirect.url`` ou ``oic.base.url`` correspond à la configuration de l'OP
- Vérifiez que le protocole (HTTP/HTTPS) correspond

Des erreurs d'authentification se produisent
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Vérifiez que l'ID client et le secret client sont correctement configurés
- Assurez-vous que le scope inclut ``openid``
- Vérifiez que l'URL du point de terminaison d'autorisation et l'URL du point de terminaison de jeton sont correctes
- Si la connexion échoue, ``fess.log`` contient un avertissement ``Failed to process the OpenID Connect callback:`` suivi du motif
- ``The ID token was not issued for this client`` : le claim ``aud`` de l'ID Token n'est pas ``oic.client.id`` ; vérifiez l'ID client
- ``The ID token has expired`` : les horloges de l'hôte |Fess| et de l'OP diffèrent de plus de 300 secondes ; synchronisez l'heure (NTP)
- ``The ID token was not issued by the configured issuer`` : ``oic.issuer`` diffère du ``iss`` indiqué dans le message ; copiez exactement la valeur ``issuer`` du document Discovery
- ``oic.token.server.url must be https`` : utilisez une URL de point de terminaison de jeton en HTTPS (``http`` ne fonctionne que pour ``localhost``, ``127.x.x.x`` et ``::1`` ; ``http`` vers un nom de service Docker Compose ou un nom d'hôte interne est également refusé)
- ``The email_verified claim of the ID token is absent or not true`` : ``oic.email.verified.required`` vaut ``true``, mais l'OP n'a pas envoyé ``email_verified`` avec la valeur true ; validez l'adresse de l'utilisateur auprès de l'OP ou vérifiez que l'OP envoie ce claim

Impossible de récupérer les informations utilisateur
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Assurez-vous que le scope inclut les permissions requises (``email``, ``profile``, etc.)
- Vérifiez que les scopes requis sont autorisés pour le client côté OP
- Avec Microsoft Entra ID, le claim ``groups`` contient les ``ObjectId`` (GUID) des groupes, sauf
  si un autre attribut source est sélectionné ; les valeurs ne correspondent donc pas aux noms de
  groupe
- Microsoft Entra ID omet entièrement le claim ``groups`` lorsque l'utilisateur appartient à plus
  de 200 groupes (les groupes imbriqués comptent dans cette limite) ; |Fess| se rabat alors sur
  ``oic.default.groups``

Configuration de débogage
--------------------------

Pour examiner les problèmes, vous pouvez afficher des journaux détaillés liés à OpenID Connect en ajustant le niveau de journalisation de |Fess|.

Dans ``app/WEB-INF/classes/log4j2.xml``, vous pouvez ajouter le logger suivant pour changer le niveau de journalisation :

::

    <Logger name="org.codelibs.fess.sso.oic" level="DEBUG"/>

.. warning::
   Avec ce logger en DEBUG, les claims de l'ID Token (``email``, ``groups``, etc.) sont écrits dans
   le fichier journal. Rétablissez le niveau de journalisation une fois l'investigation terminée et traitez la
   sortie de journal en conséquence.

Référence
=========

- :doc:`security-role` - Configuration de la recherche basée sur les rôles
- :doc:`sso-saml` - Configuration SSO avec authentification SAML
- :doc:`sso-entraid` - Configuration SSO dédiée à Microsoft Entra ID (si vous utilisez Entra ID, vous pouvez opter pour cette configuration dédiée plutôt que la configuration OpenID Connect générique)
