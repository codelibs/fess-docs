=======
Général
=======

Présentation
============

Cette page d'administration vous permet de gérer les paramètres de |Fess|.
Vous pouvez modifier divers paramètres de |Fess| sans redémarrer |Fess|.
Les paramètres sont répartis en onglets (Système, Robot d'exploration, Journalisation, Suggestions, LDAP, OpenID Connect, SAML, SPNEGO, Entra ID, Avis, Notification et Stockage). Les paramètres de tous les onglets sont enregistrés ensemble avec le bouton [Mettre à jour] au bas du formulaire.

Contenu de la configuration
===========================

Système
-------

|image0|

Réponse JSON
::::::::::::

Spécifie s'il faut activer l'API JSON.

Connexion requise
:::::::::::::::::

Spécifie si la connexion est requise pour la fonction de recherche.

Afficher le lien de connexion
::::::::::::::::::::::::::::::

Configure l'affichage du lien vers la page de connexion sur l'écran de recherche.

Réduire les résultats en double
::::::::::::::::::::::::::::::::

Indique selon quel critère les résultats de recherche sont réduits. Une recherche réduite renvoie un résultat pour chaque groupe de documents.

* ``Aucun`` : les résultats ne sont pas réduits.
* ``Contenu similaire`` : les documents au contenu similaire (quasi-doublons) sont réduits en un seul résultat.
* ``Même hôte`` : les documents d'un même hôte sont réduits en un seul résultat.

Le paramètre (``result.collapsed``) et l'API d'administration les expriment par ``none``, ``minhash`` et ``host``. Parmi les valeurs de l'ancien interrupteur, ``true`` et ``on`` sont lues comme ``minhash`` et ``false`` comme ``none``.

Si ``search_engine.type`` vaut ``vanilla`` ou ``aws``, « Contenu similaire » n'est pas proposé et une valeur ``minhash`` enregistrée est traitée comme ``none``. « Même hôte » ne nécessite aucun plugin et peut être choisi (voir :doc:`../config/search-engine-type`).

Lorsque la réduction se fait par « Même hôte », le nombre de résultats et le nombre de pages comptent les hôtes, et non les documents.

Afficher la miniature
:::::::::::::::::::::

Configure l'activation de l'affichage des miniatures.

Propriété système
:::::::::::::::::

Configure les propriétés système de |Fess|.
Spécifiez au format ``key=value``, une par ligne.

ID de mesure Google Analytics 4
:::::::::::::::::::::::::::::::

Spécifie l'ID de mesure Google Analytics 4 (``G-XXXXXXXXXX``).
Tant qu'un ID est défini, les pages de recherche chargent la balise Google et envoient à Google les termes recherchés et les ID des documents cliqués.
Laissez ce champ et l'ID de conteneur Google Tag Manager vides pour ne rien envoyer.

ID de conteneur Google Tag Manager
::::::::::::::::::::::::::::::::::

Spécifie l'ID du conteneur Google Tag Manager (``GTM-XXXXXXX``).
Les mêmes règles que pour l'ID de mesure Google Analytics 4 s'appliquent : tant qu'un ID est défini, les pages de recherche chargent la balise Google.

Valeur d'étiquette par défaut
::::::::::::::::::::::::::::::

Décrit la valeur d'étiquette à ajouter aux critères de recherche par défaut.
Pour spécifier par rôle ou groupe, ajoutez « role: » ou « group: » comme « role:admin=label1 ».

Valeur de tri par défaut
:::::::::::::::::::::::::

Décrit la valeur de tri à ajouter aux critères de recherche par défaut.
Pour spécifier par rôle ou groupe, ajoutez « role: » ou « group: » comme « role:admin=content_length.desc ».

Hôte virtuel
::::::::::::

Configure l'hôte virtuel.
Pour plus de détails, consultez :doc:`Configuration de l'hôte virtuel dans le guide de configuration <../config/security-virtual-host>`.

Réponse de mot populaire
::::::::::::::::::::::::

Spécifie s'il faut activer l'API des mots populaires.

Encodage du fichier CSV
::::::::::::::::::::::::

Spécifie l'encodage des fichiers CSV à télécharger.

Ajouter des paramètres de recherche
::::::::::::::::::::::::::::::::::::

Active le passage de paramètres à l'affichage des résultats de recherche.

Proxy de fichiers de recherche
::::::::::::::::::::::::::::::

Spécifie s'il faut activer le proxy de fichier pour les résultats de recherche.

Utiliser les paramètres régionaux du navigateur
::::::::::::::::::::::::::::::::::::::::::::::::

Lorsque l'option est activée, une recherche dont la requête ne contient pas de paramètre ``lang`` porte aussi sur les champs de langue correspondant à la langue du navigateur, par exemple ``title_ja``. Elle est activée par défaut.
Lorsqu'elle est désactivée, une telle recherche ne porte sur aucun champ de langue. Elle n'a pas d'effet sur les suggestions.
Si ``query.default.languages`` est défini, il est prioritaire (voir :doc:`../config/search-advanced`).

Type de SSO
:::::::::::

Spécifie le type d'authentification unique (Single Sign-On).

- **Aucun** : Ne pas utiliser le SSO
- **OpenID Connect** : Utiliser OpenID Connect (nécessite le plugin ``fess-sso-oidc``)
- **SAML** : Utiliser SAML (nécessite le plugin ``fess-sso-saml``)
- **SPNEGO** : Utiliser SPNEGO (nécessite le plugin ``fess-sso-spnego``)
- **Entra ID** : Utiliser Microsoft Entra ID (nécessite le plugin ``fess-sso-entraid``)

Paramètres du thème
:::::::::::::::::::

Indique les paramètres transmis au thème, un ``key=value`` par ligne. |Fess| ne les interprète pas : c'est le thème qui définit les clés et leur signification (voir :ref:`theme-settings`). Les paramètres parviennent au thème sous le nom ``theme_settings`` dans l'API de l'interface de recherche (``GET /api/v2/ui/config``).

- Une clé commence par une lettre ou un chiffre et se compose de lettres, de chiffres, de tirets bas, de points et de traits d'union (64 caractères au maximum). ``__proto__``, ``constructor`` et ``prototype`` sont interdits.
- Une valeur compte 1000 caractères au maximum et ne contient pas de caractères de contrôle.
- 100 paramètres au maximum peuvent être enregistrés. Lorsqu'une clé apparaît sur plusieurs lignes, la dernière ligne l'emporte.
- Une ligne qui ne respecte pas ces règles, ou plus de 100 paramètres, est refusée à l'enregistrement. Enregistrer avec le champ vide supprime les paramètres.
- Une modification est prise en compte sans redémarrer |Fess|.

.. warning::

   Les valeurs sont visibles de tous les utilisateurs de l'interface de recherche. Ne saisissez pas de secrets tels que des mots de passe. Lorsque « Connexion requise » est activé, rien n'est transmis aux utilisateurs non connectés.

Robot d'exploration
-------------------

|image1|

Vérifier la dernière modification
::::::::::::::::::::::::::::::::::

Active l'exploration incrémentale.

Pour les URL HTTP/HTTPS, quand le ``Last-Modified`` de la réponse HEAD ne permet pas de décider
(aucune date de modification dans l'index, pas de ``Last-Modified`` dans la réponse HEAD, ou un statut
HEAD autre que 200/404/410), le GET est envoyé comme GET conditionnel avec ``If-None-Match`` (l'``ETag``
indexé) et/ou ``If-Modified-Since``. Une page qui répond ``304 Not Modified`` est traitée comme une
page inchangée et n'est pas récupérée à nouveau. Pour tout récupérer à nouveau, par exemple après
avoir modifié les paramètres d'exploration, désactivez ce réglage le temps d'une exploration.

Lorsqu'une page HTTP/HTTPS dont le document est dans l'index répond ``404`` ou ``410`` à la requête HEAD ou au GET, le document est supprimé de l'index et l'URL n'est pas enregistrée comme URL en échec. Un ``404`` ou ``410`` pour une URL qui n'a pas de document dans l'index est toujours enregistré comme URL en échec. Lorsque ce réglage est désactivé, un ``404`` ou ``410`` ne supprime pas le document.

Une page dont le ``Last-Modified`` de la réponse HEAD est inférieur ou égal à la date de dernière modification enregistrée dans l'index est considérée comme non modifiée et n'est pas récupérée à nouveau. Si le serveur a déjà renvoyé un ``Last-Modified`` plus récent que la date de modification réelle (par exemple l'heure de la réponse), cette valeur est enregistrée dans l'index ; par la suite, les modifications dont le ``Last-Modified`` reste inférieur ou égal à cette valeur ne sont plus détectées. La date d'expiration d'un document considéré comme non modifié est prolongée à chaque exploration. Tant que l'exploration se poursuit, le document n'est donc pas récupéré à nouveau, même lorsque l'échéance définie par « Supprimer les anciens documents » est atteinte. Pour que la modification soit prise en compte, supprimez le document concerné de l'index avant de relancer l'exploration, ou désactivez ce réglage le temps d'une exploration.

Configuration du robot d'exploration simultané
::::::::::::::::::::::::::::::::::::::::::::::

Spécifie le nombre de configurations d'exploration à exécuter simultanément.

Agent utilisateur (User Agent)
::::::::::::::::::::::::::::::

Spécifie le nom de l'agent utilisateur utilisé par le robot d'exploration.

Supprimer les anciens documents
::::::::::::::::::::::::::::::::

Spécifie la durée de validité des documents, en jours. Un document enregistré ou mis à jour par une exploration expire ce nombre de jours après le début de l'exploration, et un document retrouvé lors de l'exploration suivante voit sa validité prolongée. La tâche Doc Purger du planificateur de tâches (exécutée chaque minute par défaut) supprime de l'index les documents expirés.

La valeur par défaut est ``3`` et les valeurs autorisées vont de ``-1`` à ``1000``. Avec ``-1``, aucune expiration n'est définie pour les documents enregistrés ou mis à jour par les explorations suivantes (une expiration déjà définie n'est pas prolongée).

Ignorer les types d'échec
:::::::::::::::::::::::::

Les URL en échec qui dépassent le seuil sont exclues des cibles d'exploration, mais les noms d'exception spécifiés ici seront des cibles d'exploration même si elles dépassent le seuil.

Seuil de nombre d'échecs
::::::::::::::::::::::::

Si le document cible d'exploration est enregistré dans les URL en échec au moins le nombre de fois spécifié ici, il sera exclu de la prochaine exploration.

Journalisation
--------------

|image2|

Journal de recherche
::::::::::::::::::::

Spécifie s'il faut activer l'enregistrement du journal de recherche.

Journal utilisateur
:::::::::::::::::::

Spécifie s'il faut activer l'enregistrement du journal utilisateur.

Journal des favoris
:::::::::::::::::::

Spécifie s'il faut activer l'enregistrement du journal des favoris.

Supprimer les anciens journaux de recherche
:::::::::::::::::::::::::::::::::::::::::::

Supprime les journaux de recherche antérieurs au nombre de jours spécifié. La valeur par défaut est ``-1`` ; avec ``-1``, les journaux ne sont pas supprimés et sont conservés indéfiniment.
Les journaux de clics, de favoris et de chat sont supprimés selon le même nombre de jours.

Supprimer les anciens journaux de tâches
::::::::::::::::::::::::::::::::::::::::

Supprime les journaux de tâches antérieurs au nombre de jours spécifié. La valeur par défaut est ``-1`` ; avec ``-1``, ils ne sont pas supprimés.

Supprimer les anciens journaux utilisateur
::::::::::::::::::::::::::::::::::::::::::

Supprime les journaux utilisateur antérieurs au nombre de jours spécifié. La valeur par défaut est ``-1`` ; avec ``-1``, ils ne sont pas supprimés.

Noms de robots pour supprimer les journaux
:::::::::::::::::::::::::::::::::::::::::::

Spécifie le nom du bot à exclure des journaux de recherche.

Niveau de journalisation
:::::::::::::::::::::::::

Spécifie le niveau de journalisation de fess.log.

Suggestions
-----------

|image3|

Suggérer à partir des termes de recherche
::::::::::::::::::::::::::::::::::::::::::

Spécifie s'il faut générer des candidats de suggestion à partir des journaux de recherche.

Suggérer à partir des documents
::::::::::::::::::::::::::::::::

Spécifie s'il faut générer des candidats de suggestion à partir des documents indexés.

Supprimer les anciennes informations de suggestion
:::::::::::::::::::::::::::::::::::::::::::::::::::

Supprime les données de suggestion antérieures au nombre de jours spécifié.

LDAP
----

|image4|

URL LDAP
::::::::

Spécifie l'URL du serveur LDAP.

DN de base
::::::::::

Spécifie le nom distinctif de base pour se connecter à l'écran de recherche.

DN de liaison
:::::::::::::

Spécifie le DN de liaison de l'administrateur.

Mot de passe
::::::::::::

Spécifie le mot de passe du DN de liaison.

DN de l'utilisateur
:::::::::::::::::::

Spécifie le nom distinctif de l'utilisateur.

Filtre de compte
::::::::::::::::

Spécifie le nom commun de l'utilisateur, l'uid, etc.

Filtre de groupe
::::::::::::::::

Spécifie les conditions de filtre pour les groupes à récupérer.

Attribut memberOf
:::::::::::::::::

Spécifie le nom de l'attribut memberOf disponible sur le serveur LDAP.
Pour Active Directory, c'est memberOf.
Pour d'autres serveurs LDAP, cela peut être isMemberOf.

Authentification de sécurité (Security Authentication)
::::::::::::::::::::::::::::::::::::::::::::::::::::::

Spécifie la méthode d'authentification de sécurité LDAP (ex. : simple).

Fabrique de contexte initial (Initial Context Factory)
::::::::::::::::::::::::::::::::::::::::::::::::::::::

Spécifie la classe de fabrique de contexte initial LDAP (ex. : com.sun.jndi.ldap.LdapCtxFactory).

OpenID Connect
--------------

|image5|

ID client
:::::::::

Spécifie l'ID client du fournisseur OpenID Connect.

Clé secrète client
::::::::::::::::::

Spécifie la clé secrète client du fournisseur OpenID Connect.

URL du serveur d'autorisation
::::::::::::::::::::::::::::::

Spécifie l'URL du serveur d'autorisation pour OpenID Connect.

URL du serveur de jetons
::::::::::::::::::::::::

Spécifie l'URL du serveur de jetons pour OpenID Connect.

URL de redirection
::::::::::::::::::

Spécifie l'URL de redirection pour OpenID Connect.

Portée (Scope)
::::::::::::::

Spécifie la portée pour OpenID Connect.

URL de base
:::::::::::

Spécifie l'URL de base pour OpenID Connect.

Groupes par défaut
::::::::::::::::::

Spécifie les groupes par défaut à attribuer aux utilisateurs lors de l'authentification OpenID Connect.

Rôles par défaut
::::::::::::::::

Spécifie les rôles par défaut à attribuer aux utilisateurs lors de l'authentification OpenID Connect.

SAML
----

|image6|

ID d'entité IdP (IdP Entity ID)
:::::::::::::::::::::::::::::::

Spécifie l'ID d'entité de l'IdP (Identity Provider).

URL SSO IdP (IdP SSO URL)
:::::::::::::::::::::::::

Spécifie l'URL du service d'authentification unique de l'IdP.

URL SLO IdP (IdP SLO URL)
:::::::::::::::::::::::::

Spécifie l'URL du service de déconnexion unique de l'IdP.

Certificat X.509 de l'IdP
:::::::::::::::::::::::::

Spécifie le certificat de clé publique X.509 pour la vérification de signature d'assertion SAML de l'IdP.
Spécifiez uniquement le contenu encodé en Base64 sans les lignes ``-----BEGIN CERTIFICATE-----`` et ``-----END CERTIFICATE-----``.

URL de base du SP
:::::::::::::::::

Spécifie l'URL de base du fournisseur de services SAML.

ID d'entité SP (SP Entity ID)
:::::::::::::::::::::::::::::

Spécifie l'ID d'entité du SP (Service Provider).
Configuré automatiquement lorsque l'``URL de base du SP`` est définie.

URL ACS du SP (SP ACS URL)
::::::::::::::::::::::::::

Spécifie l'URL du service consommateur d'assertions (ACS) qui reçoit les assertions SAML.
Configuré automatiquement lorsque l'``URL de base du SP`` est définie.

URL SLO du SP (SP SLO URL)
::::::::::::::::::::::::::

Spécifie l'URL du service de déconnexion unique du SP.
Configuré automatiquement lorsque l'``URL de base du SP`` est définie.

Format NameID du SP
:::::::::::::::::::

Spécifie le format NameID utilisé dans les assertions SAML.

Nom de l'attribut de groupe
:::::::::::::::::::::::::::

Spécifie le nom d'attribut pour récupérer les groupes de la réponse SAML.

Nom de l'attribut de rôle
:::::::::::::::::::::::::

Spécifie le nom d'attribut pour récupérer les rôles de la réponse SAML.

Groupes par défaut
::::::::::::::::::

Spécifie les groupes par défaut à attribuer aux utilisateurs lors de l'authentification SAML.

Rôles par défaut
::::::::::::::::

Spécifie les rôles par défaut à attribuer aux utilisateurs lors de l'authentification SAML.

SPNEGO
------

|image7|

.. note::
   Les paramètres SPNEGO sont partagés au niveau du processus au sein de la bibliothèque sous-jacente ; un redémarrage de |Fess| est donc nécessaire pour appliquer les modifications qui leur sont apportées.

Configuration Krb5
:::::::::::::::::::

Spécifie le chemin vers le fichier de configuration Kerberos 5.

Configuration de connexion
::::::::::::::::::::::::::

Spécifie le chemin vers le fichier de configuration de connexion JAAS (Java Authentication and Authorization Service).

Module client de connexion
::::::::::::::::::::::::::

Spécifie le nom du module de connexion client JAAS.

Module serveur de connexion
:::::::::::::::::::::::::::

Spécifie le nom du module de connexion serveur JAAS.

Nom d'utilisateur de préauthentification
:::::::::::::::::::::::::::::::::::::::::

Spécifie le nom d'utilisateur pour la préauthentification SPNEGO.
Laisser le nom d'utilisateur et le mot de passe vides active la connexion du serveur basée sur un keytab.

Mot de passe de préauthentification
::::::::::::::::::::::::::::::::::::

Spécifie le mot de passe pour la préauthentification SPNEGO.

Autoriser l'authentification Basic
:::::::::::::::::::::::::::::::::::

Spécifie s'il faut autoriser l'authentification Basic comme solution de repli.

Autoriser l'authentification Basic non sécurisée
:::::::::::::::::::::::::::::::::::::::::::::::::

Spécifie s'il faut autoriser l'authentification Basic sur les connexions non sécurisées (HTTP).
Ceci est désactivé par défaut afin d'éviter que les identifiants ne soient transmis en clair (l'authentification Basic reste proposée sur les connexions HTTPS).

Invite NTLM (Prompt NTLM)
:::::::::::::::::::::::::

Spécifie s'il faut activer l'invite NTLM.

Autoriser localhost
:::::::::::::::::::

Spécifie s'il faut autoriser l'accès depuis localhost.
Ceci est désactivé par défaut pour des raisons de sécurité, car lorsqu'il est activé, les requêtes provenant du même hôte sont authentifiées en tant qu'utilisateur du système d'exploitation du serveur sans vérification Kerberos.

Autoriser la délégation
:::::::::::::::::::::::

Spécifie s'il faut autoriser la délégation Kerberos.

Domaines autorisés
::::::::::::::::::

Spécifie les domaines (realms) Kerberos acceptés en plus du domaine du serveur, séparés par des virgules.
Pour plus de détails, consultez :doc:`../config/sso-spnego`.

Niveau de journalisation
::::::::::::::::::::::::

Spécifie le niveau de sortie du journal pour l'authentification SPNEGO sous forme de valeur numérique de 0 à 7.
Si ce champ est laissé vide ou défini sur une valeur non numérique, le niveau de journalisation est détecté automatiquement.

Entra ID
--------

|image8|

Locataire (ID ou domaine)
:::::::::::::::::::::::::

Spécifie l'ID ou le domaine du locataire pour Microsoft Entra ID.

Autorité (Authority)
::::::::::::::::::::

Spécifie l'URL de l'autorité pour Microsoft Entra ID.

ID client
:::::::::

Spécifie l'ID d'application (client) pour Microsoft Entra ID.

Clé secrète client
::::::::::::::::::

Spécifie la clé secrète client pour Microsoft Entra ID.

URL de réponse
::::::::::::::

Spécifie l'URL de réponse (redirection) pour Microsoft Entra ID.

Mode de réponse
:::::::::::::::

Spécifie comment la réponse d'autorisation est renvoyée : ``query`` ou ``form_post``. La valeur par défaut est ``query``.
Pour connaître les conditions dans lesquelles ``form_post`` fonctionne, consultez :doc:`../config/sso-entraid`.

TTL de l'état (State TTL)
:::::::::::::::::::::::::

Spécifie la durée de vie (TTL) de l'état d'authentification.

Champs d'autorisation
:::::::::::::::::::::

Spécifie les champs pour récupérer les informations d'autorisation depuis Entra ID.

Groupes par défaut
::::::::::::::::::

Spécifie les groupes par défaut à attribuer aux utilisateurs lors de l'authentification Entra ID.

Rôles par défaut
::::::::::::::::

Spécifie les rôles par défaut à attribuer aux utilisateurs lors de l'authentification Entra ID.

Utiliser les services de domaine
::::::::::::::::::::::::::::::::

Spécifie s'il faut utiliser les services de domaine Entra ID.

Avis
----

|image9|

.. note::

   Les avis acceptent le HTML. Lorsqu'un thème de recherche affiche un avis, seules les balises et les attributs d'une liste d'autorisation sont conservés : les éléments ``<script>`` et ``<style>``, ``<iframe>``, les attributs de gestionnaire d'événements tels que ``onclick`` et les liens ``javascript:`` sont supprimés, et toute autre balise absente de la liste, telle que ``<form>``, perd son balisage mais conserve son texte. Le HTML étant affiché à tous les visiteurs de la page, n'autorisez que des administrateurs de confiance à modifier ces champs.

.. note::

   L'avis de la page de connexion est affiché dans la boîte de dialogue de connexion du thème et filtré de la même manière. La page de connexion standard de l'interface d'administration (``/login/``) ne l'affiche pas.

Page de connexion
:::::::::::::::::

Décrit le message à afficher sur l'écran de connexion.

Page d'accueil de la recherche
::::::::::::::::::::::::::::::

Décrit le message à afficher sur l'écran d'accueil de recherche.

Page de recherche avancée
:::::::::::::::::::::::::

Décrit le message à afficher sur l'écran de recherche avancée.

Notification
------------

|image10|

E-mail de notification
::::::::::::::::::::::

Spécifie l'adresse e-mail pour la notification à la fin de l'exploration.
Plusieurs adresses peuvent être spécifiées séparées par des virgules. Un serveur de messagerie est requis pour l'utilisation.
Cliquez sur le bouton « Envoyer un e-mail de test » à côté du champ pour envoyer un e-mail de test aux adresses spécifiées. Les adresses sont également enregistrées lors de l'envoi de l'e-mail de test.

Le ``Status`` de l'e-mail de notification indique si le traitement de l'exploration ou l'enregistrement dans l'index a échoué à cause d'une exception. L'impossibilité d'obtenir une URL donnée n'est pas reflétée dans ``Status`` (même si l'obtention de toutes les URL échoue, il vaut ``ok``) ; elle est enregistrée dans les URL en échec. Vérifiez les échecs d'obtention dans [Informations système > URL d'échec] de l'interface d'administration.

URL de webhook Slack (Slack Webhook URLs)
:::::::::::::::::::::::::::::::::::::::::

Spécifie l'URL du webhook pour les notifications Slack.

URL de webhook Google Chat (Google Chat Webhook URLs)
:::::::::::::::::::::::::::::::::::::::::::::::::::::

Spécifie l'URL du webhook pour les notifications Google Chat.

Notification des journaux
:::::::::::::::::::::::::

Spécifie s'il faut activer la fonction de notification des journaux qui capture automatiquement les événements de niveau ERROR et WARN et envoie des notifications.
Pour plus de détails, consultez :doc:`Configuration des notifications de journaux <../config/admin-log-notification>`.

Niveau de notification des journaux
:::::::::::::::::::::::::::::::::::

Spécifie le niveau de journalisation pour les notifications.
Les événements de journalisation au niveau sélectionné et au-dessus seront notifiés.

- **ERROR** : Notifier uniquement les erreurs (par défaut)
- **WARN** : Notifier les avertissements et au-dessus
- **INFO** : Notifier les informations et au-dessus
- **DEBUG** : Notifier le débogage et au-dessus
- **TRACE** : Notifier tous les journaux

Stockage
--------

|image11|

Après avoir configuré chaque élément, un menu [Système > Stockage] apparaîtra dans le menu de gauche.
Pour la gestion des fichiers, consultez :doc:`Stockage <../admin/storage-guide>`.

Type
::::

Spécifie le type de stockage.
Lorsque « Auto » est sélectionné, le type de stockage est automatiquement déterminé à partir du point de terminaison.

- **Auto** : Détection automatique à partir du point de terminaison
- **S3** : Amazon S3 (nécessite le plugin ``fess-storage-s3``)
- **GCS** : Google Cloud Storage (nécessite le plugin ``fess-storage-gcs``)

Compartiment
::::::::::::

Spécifie le nom du compartiment à gérer.

Point de terminaison
::::::::::::::::::::

Spécifie l'URL du point de terminaison du serveur de stockage.

- S3 : Utilise le point de terminaison AWS par défaut si vide
- GCS : Utilise le point de terminaison Google Cloud par défaut si vide
- Stockage compatible S3 (comme shelfgate) : L'URL du point de terminaison du serveur de stockage

Clé d'accès
:::::::::::

Spécifie la clé d'accès pour S3 ou le stockage compatible S3.

Clé secrète
:::::::::::

Spécifie la clé secrète pour S3 ou le stockage compatible S3.

Région
::::::

Spécifie la région S3 (ex. : ap-northeast-1).

ID du projet
::::::::::::

Spécifie l'ID de projet Google Cloud pour GCS.

Chemin des identifiants
:::::::::::::::::::::::

Spécifie le chemin vers le fichier JSON d'identifiants du compte de service pour GCS.

LLM
---

Cette section n'est affichée que lorsque ``rag.chat.enabled`` ou ``rag.summary.enabled`` vaut ``true`` et qu'un plugin LLM est installé.
Le LLM sélectionné ici est utilisé par le mode de recherche IA et par le résumé IA (voir :ref:`rag-summary`).

Fournisseur LLM
:::::::::::::::

Sélectionne le fournisseur LLM à utiliser (``rag.llm.name``).

Niveau de journalisation
::::::::::::::::::::::::

Sélectionne le niveau de journalisation des packages liés au LLM (OFF, ERROR, WARN, INFO, DEBUG, TRACE).

Recherche IA
------------

Cette section n'est affichée que lorsque ``rag.chat.enabled`` vaut ``true`` et qu'un plugin LLM est installé.
Pour les détails du mode IA, consultez :doc:`Configuration du mode de recherche IA <../config/rag-chat>`.

Autorisations du chat
:::::::::::::::::::::

Spécifie, séparées par des virgules, les autorisations autorisées à utiliser le chat, avec la même notation que les autorisations d'une configuration d'exploration.
Ajoutez le rôle invité pour autoriser les utilisateurs anonymes. Si ce champ est vide, tous les utilisateurs peuvent utiliser le chat.
Les autorisations transmises dans une requête au moyen du nom de paramètre d'un jeton d'accès (voir :doc:`accesstoken-guide`) sont également prises en compte dans cette vérification.

Libellés du chat
::::::::::::::::

Spécifie, séparées par des virgules, les valeurs de libellé à partir desquelles le chat peut récupérer des documents.
Si ce champ est vide, tous les documents que l'utilisateur peut voir sont utilisés.

Exemples
========

Exemples de configuration LDAP
------------------------------

.. tabularcolumns:: |p{4cm}|p{4cm}|p{4cm}|
.. list-table:: Configuration LDAP/Active Directory
   :header-rows: 1

   * - Nom
     - Valeur (LDAP)
     - Valeur (Active Directory)
   * - URL LDAP
     - ldap://SERVERNAME:389
     - ldap://SERVERNAME:389
   * - DN de base
     - dc=fess,dc=codelibs,dc=org
     - dc=fess,dc=codelibs,dc=org
   * - DN de liaison
     - cn=Directory Manager
     - manager@fess.codelibs.org
   * - DN de l'utilisateur
     - uid=%s,ou=People,dc=fess,dc=codelibs,dc=org
     - %s@fess.codelibs.org
   * - Filtre de compte
     - cn=%s ou uid=%s
     - (&(objectClass=user)(sAMAccountName=%s))
   * - Filtre de groupe
     -
     - (member:1.2.840.113556.1.4.1941:=%s)
   * - memberOf
     - isMemberOf
     - memberOf


.. |image0| image:: ../../../resources/images/fr/15.11/admin/general-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/general-2.png
.. |image2| image:: ../../../resources/images/fr/15.11/admin/general-3.png
.. |image3| image:: ../../../resources/images/fr/15.11/admin/general-4.png
.. |image4| image:: ../../../resources/images/fr/15.11/admin/general-5.png
.. |image5| image:: ../../../resources/images/fr/15.11/admin/general-6.png
.. |image6| image:: ../../../resources/images/fr/15.11/admin/general-7.png
.. |image7| image:: ../../../resources/images/fr/15.11/admin/general-8.png
.. |image8| image:: ../../../resources/images/fr/15.11/admin/general-9.png
.. |image9| image:: ../../../resources/images/fr/15.11/admin/general-10.png
.. |image10| image:: ../../../resources/images/fr/15.11/admin/general-11.png
.. |image11| image:: ../../../resources/images/fr/15.11/admin/general-12.png
.. pdf            :height: 940 px
