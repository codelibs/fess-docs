=====================================
Guide d'intégration LDAP
=====================================

Aperçu
======

|Fess| prend en charge l'intégration avec les serveurs LDAP (Lightweight Directory Access Protocol),
permettant l'authentification et la gestion des utilisateurs dans les environnements d'entreprise.

L'intégration LDAP permet :

- L'authentification des utilisateurs via Active Directory ou OpenLDAP (connexion)
- Le contrôle d'accès basé sur les groupes et les rôles
- La gestion des utilisateurs/rôles/groupes LDAP depuis l'interface d'administration (optionnel)

Serveurs LDAP pris en charge
=============================

|Fess| prend en charge l'intégration avec les serveurs LDAP suivants :

- Microsoft Active Directory
- OpenLDAP
- 389 Directory Server
- Apache Directory Server
- Autres serveurs compatibles LDAP v3

Prérequis
=========

- Accès réseau au serveur LDAP
- Compte de service pour les recherches LDAP (Bind DN)
- Compréhension de la structure LDAP (Base DN, noms d'attributs, etc.)

Vue d'ensemble de la configuration
====================================

La configuration LDAP de |Fess| est gérée à deux endroits distincts selon l'usage.

Paramètres de connexion et d'authentification (interface d'administration / ``system.properties``)
   Ces paramètres concernent la connexion au serveur LDAP et l'authentification lors de la connexion.
   Ils peuvent être configurés depuis la section « LDAP » de la page **« Système > Général »** de la
   interface d'administration et sont enregistrés dans ``app/WEB-INF/conf/system.properties``.

Paramètres de gestion LDAP et de comportement (``fess_config.properties``)
   Ces paramètres concernent les fonctionnalités de gestion des utilisateurs/rôles/groupes LDAP
   depuis l'interface d'administration, ainsi que les comportements tels que la résolution des rôles.
   Ils sont définis dans ``app/WEB-INF/classes/fess_config.properties`` ; pour les modifier,
   éditez ce fichier directement.

.. note::

   Si vous utilisez uniquement l'authentification lors de la connexion, les « Paramètres de connexion
   et d'authentification » suffisent. La « Gestion LDAP » (``ldap.admin.enabled``) n'est nécessaire
   que si vous souhaitez créer, mettre à jour ou supprimer des utilisateurs/rôles/groupes LDAP
   depuis l'interface d'administration.

Paramètres de connexion et d'authentification
==============================================

Ces paramètres peuvent être configurés depuis la section LDAP de l'interface d'administration
« Système > Général » et sont enregistrés dans ``app/WEB-INF/conf/system.properties``.
Vous pouvez également modifier ce fichier directement.

.. list-table:: Propriétés de connexion et d'authentification
   :header-rows: 1
   :widths: 30 15 55

   * - Propriété
     - Valeur par défaut
     - Description
   * - ``ldap.provider.url``
     - (aucune)
     - URL du serveur LDAP. Exemple : ``ldap://ldap.example.com:389``. Pour LDAPS : ``ldaps://ldap.example.com:636``. Plusieurs URL séparées par des espaces permettent le basculement (failover).
   * - ``ldap.base.dn``
     - (aucune)
     - Base DN pour les recherches LDAP. Exemple : ``dc=example,dc=com``
   * - ``ldap.security.principal``
     - (aucune)
     - Modèle de DN de liaison pour l'authentification des utilisateurs. ``%s`` est remplacé par le nom d'utilisateur. Exemple : ``uid=%s,ou=People,dc=example,dc=com``
   * - ``ldap.security.authentication``
     - ``simple``
     - Méthode d'authentification LDAP (``java.naming.security.authentication`` de JNDI). Généralement ``simple``.
   * - ``ldap.initial.context.factory``
     - ``com.sun.jndi.ldap.LdapCtxFactory``
     - Classe de fabrique de contexte initial JNDI. Généralement aucune modification requise.
   * - ``ldap.admin.security.principal``
     - (aucune)
     - Bind DN du compte de service pour les recherches LDAP. Exemple : ``cn=fess,ou=services,dc=example,dc=com``
   * - ``ldap.admin.security.credentials``
     - (aucune)
     - Mot de passe du compte de service ci-dessus.
   * - ``ldap.account.filter``
     - (aucune)
     - Filtre utilisé pour rechercher l'entrée de l'utilisateur lors de la résolution de ses rôles. ``%s`` est remplacé par le nom d'utilisateur. Exemple : ``uid=%s``
   * - ``ldap.group.filter``
     - (vide)
     - Filtre de recherche utilisé lors de la résolution des groupes. ``%s`` est remplacé par le DN de l'utilisateur, etc. Exemple : ``(member=%s)``
   * - ``ldap.memberof.attribute``
     - ``memberOf``
     - Nom de l'attribut représentant l'appartenance à un groupe. Utilisé pour résoudre les rôles sur Active Directory et les serveurs disposant de cet attribut.

Exemple de configuration (édition directe de ``system.properties``) :

::

    # URL du serveur LDAP
    ldap.provider.url=ldap://ldap.example.com:389

    # Base DN
    ldap.base.dn=dc=example,dc=com

    # Modèle de DN de liaison pour l'authentification utilisateur (%s est remplacé par le nom d'utilisateur)
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # Bind DN et mot de passe du compte de service pour les recherches
    ldap.admin.security.principal=cn=fess,ou=services,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # Filtres pour la résolution des rôles
    ldap.account.filter=uid=%s
    ldap.group.filter=(member=%s)

.. note::

   Le paramètre fictif ``%s`` est traité par ``String.format()`` de Java.
   ``ldap.security.principal``, ``ldap.account.filter``, ``ldap.group.filter`` et
   les filtres d'administration utilisent tous le format ``%s`` (et non le format ``{0}``).
   Le nom d'utilisateur transmis aux filtres est automatiquement échappé en interne par
   |Fess| pour se prémunir contre les injections LDAP.

Paramètres de gestion LDAP et de comportement
===============================================

Les propriétés suivantes sont définies dans ``app/WEB-INF/classes/fess_config.properties``.
Pour les modifier, éditez ce fichier.

Activation des fonctionnalités d'administration
------------------------------------------------

.. list-table:: Propriétés des fonctionnalités d'administration
   :header-rows: 1
   :widths: 35 15 50

   * - Propriété
     - Valeur par défaut
     - Description
   * - ``ldap.admin.enabled``
     - ``false``
     - Active la fonctionnalité de création, mise à jour et suppression des utilisateurs/rôles/groupes LDAP depuis l'interface d'administration. **Non requis pour l'authentification lors de la connexion** ; la connexion via LDAP fonctionne même sans activer cette option.
   * - ``ldap.admin.sync.password``
     - ``true``
     - Synchronise le mot de passe côté |Fess| avec LDAP lors de la mise à jour d'un utilisateur depuis l'interface d'administration.
   * - ``ldap.auth.validation``
     - ``true``
     - Effectue la validation de l'authentification LDAP lors de la connexion.

Filtres et Base DN pour la gestion des utilisateurs/rôles/groupes
------------------------------------------------------------------

Utilisés pour manipuler les entrées LDAP depuis l'interface d'administration lorsque
``ldap.admin.enabled=true``.

.. list-table:: Filtres et Base DN d'administration
   :header-rows: 1
   :widths: 38 47 15

   * - Propriété
     - Description
     - Valeur par défaut
   * - ``ldap.admin.user.filter``
     - Filtre de recherche des utilisateurs (``%s`` est remplacé par le nom d'utilisateur)
     - ``uid=%s``
   * - ``ldap.admin.user.base.dn``
     - Base DN de recherche des utilisateurs
     - ``ou=People,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.user.object.classes``
     - objectClass lors de la création d'un utilisateur
     - ``organizationalPerson,top,person,inetOrgPerson``
   * - ``ldap.admin.role.filter``
     - Filtre de recherche des rôles
     - ``cn=%s``
   * - ``ldap.admin.role.base.dn``
     - Base DN de recherche des rôles
     - ``ou=Role,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.role.object.classes``
     - objectClass lors de la création d'un rôle
     - ``groupOfNames``
   * - ``ldap.admin.group.filter``
     - Filtre de recherche des groupes
     - ``cn=%s``
   * - ``ldap.admin.group.base.dn``
     - Base DN de recherche des groupes
     - ``ou=Group,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.group.object.classes``
     - objectClass lors de la création d'un groupe
     - ``groupOfNames``

Contrôle de la résolution des rôles et du comportement
-------------------------------------------------------

Contrôle le comportement de la résolution des rôles/groupes après la connexion.

.. list-table:: Propriétés de contrôle du comportement
   :header-rows: 1
   :widths: 40 15 45

   * - Propriété
     - Valeur par défaut
     - Description
   * - ``ldap.role.search.user.enabled``
     - ``true``
     - Attribue des rôles basés sur le nom d'utilisateur.
   * - ``ldap.role.search.group.enabled``
     - ``true``
     - Attribue des rôles basés sur les groupes.
   * - ``ldap.role.search.role.enabled``
     - ``true``
     - Attribue des rôles basés sur les rôles.
   * - ``ldap.allow.empty.permission``
     - ``true``
     - Autorise la connexion des utilisateurs sans groupe ni rôle.
   * - ``ldap.ignore.netbios.name``
     - ``true``
     - Supprime le nom NetBIOS (préfixe de la forme ``DOMAIN\``) des noms de groupes, etc.
   * - ``ldap.group.name.with.underscores``
     - ``false``
     - Autorise les caractères de soulignement dans les noms de groupes.
   * - ``ldap.lowercase.permission.name``
     - ``false``
     - Convertit les noms de permissions en minuscules.
   * - ``ldap.samaccountname.group``
     - ``false``
     - Accorde la permission de chaque groupe sous son attribut ``sAMAccountName`` en plus de son nom (CN) (pour Active Directory). Le compte d'administration (``ldap.admin.security.principal``) doit pouvoir lire le ``sAMAccountName`` des groupes. Si l'annuaire ne renvoie pas l'entrée ou l'attribut d'un groupe, la résolution se termine sans ce nom et un refus (deny) écrit avec lui ne s'applique pas.
   * - ``ldap.max.username.length``
     - ``-1``
     - Si le nom d'utilisateur saisi est plus long, il est tronqué à ce nombre de caractères, les premiers étant conservés (prévu pour le nom d'ouverture de session de 20 caractères d'un ancien Active Directory). Le nom tronqué est utilisé pour le bind, le nom d'utilisateur, la recherche de rôles, les noms de permission et la session, et la connexion n'est jamais refusée à cause de la longueur. Une valeur négative (``-1`` par défaut) ne tronque pas.

.. note::
   Lors d'une connexion avec un nom d'utilisateur et un mot de passe LDAP, les espaces avant et après le nom d'utilisateur saisi sont supprimés (les espaces à l'intérieur du nom sont conservés). La troncature est effectuée ensuite, et un espace restant à la fin du nom tronqué est également supprimé.

LDAP : unités d'organisation des rôles et groupes imbriqués
-----------------------------------------------------------

Le DN d'une entrée de groupe détermine si elle donne un rôle (préfixe de permission ``role.search.role.prefix``, ``R`` par défaut) ou un groupe (``role.search.group.prefix``, ``2`` par défaut). Pour les changements depuis la 15.9, voir :doc:`../install/upgrade`.

La 15.11 analyse le DN et ne traite une entrée comme un rôle que si l'un de ses composants ``ou`` est exactement ``Role`` ou ``Roles`` (sans distinction de casse). Toute autre entrée est un groupe, de même qu'une entrée dont le DN ne peut pas être analysé.

Lorsque ``ldap.group.filter`` est défini (il est vide par défaut), |Fess| l'utilise pour rechercher les groupes qui contiennent les groupes de l'utilisateur (groupes imbriqués). Jusqu'à la 15.9, les DN des groupes de l'utilisateur étaient insérés dans ce filtre sans être échappés. Un DN contenant un caractère échappé, comme la virgule de ``CN=Sales\, EMEA,...``, ne correspondait pas : les groupes imbriqués d'un tel groupe manquaient donc sans aucune erreur, et un DN contenant des caractères spéciaux des filtres LDAP modifiait le filtre. La 15.11 échappe les DN (RFC 4515). Les groupes imbriqués de ces groupes sont désormais trouvés, et les utilisateurs concernés obtiennent aussi les permissions de ces groupes.

Noms d'utilisateur administrateur réservés
------------------------------------------

Les noms énumérés dans ``authentication.admin.users`` sont réservés par |Fess| pour lui-même. Pour le
SSO, ils forment une liste de blocage : ``SpnegoAuthenticator`` ne résout aucune identité pour un nom
qui y correspond, et la connexion par formulaire ne dirige pas non plus un tel nom vers LDAP.

Un annuaire ne distingue pas la casse dans un nom de compte -- Active Directory délivre un ticket
pour n'importe quelle graphie --, si bien qu'une comparaison exacte laisse entrer le même compte par
un simple changement de graphie. ``authentication.admin.users.ignore.case`` décide de la comparaison.

.. list-table:: Comparaison des noms réservés
   :header-rows: 1
   :widths: 40 15 45

   * - Propriété
     - Valeur par défaut
     - Description
   * - ``authentication.admin.users``
     - ``admin``
     - Noms d'utilisateur administrateur réservés, séparés par des virgules.
   * - ``authentication.admin.users.ignore.case``
     - ``auto``
     - Manière de comparer les noms réservés. ``auto`` ignore la casse uniquement lorsque ``ldap.provider.url`` est défini, et compare exactement sinon. ``true`` et ``false`` le décident explicitement.

.. note::
   Lorsque ``ldap.provider.url`` est défini, ``auto`` ignore la casse. Un compte de l'annuaire dont le nom ne diffère d'un nom réservé que par la casse ne peut alors plus se connecter et n'est plus synchronisé vers l'annuaire depuis l'interface d'administration. Définissez ``authentication.admin.users.ignore.case=false`` pour continuer à comparer exactement.

.. _local-username-policy:

Politique des noms d'utilisateurs locaux
----------------------------------------

|Fess| compare les noms des utilisateurs locaux (les utilisateurs de l'écran de gestion des utilisateurs, et non ceux de LDAP ou du SSO) exactement tels qu'ils sont saisis. ``Alice``, ``alice`` et ``ＡＬＩＣＥ`` (lettres pleine chasse) sont trois utilisateurs, chacun avec sa propre connexion. ``authentication.local.username.policy`` détermine si la création ou le renommage d'un utilisateur local refuse aussi un nom qui ne diffère du nom d'un autre utilisateur que par la casse, la largeur des caractères ou la composition Unicode.

.. list-table:: Politique des noms d'utilisateurs locaux
   :header-rows: 1
   :widths: 40 15 45

   * - Propriété
     - Valeur par défaut
     - Description
   * - ``authentication.local.username.policy``
     - ``preserved``
     - ``preserved`` compare les noms exactement tels qu'ils sont saisis, comme en 15.9. ``mapped`` refuse un nom nouveau ou renommé qui, une fois transformé (voir ci-dessous), est identique au nom d'un autre utilisateur. La valeur est comparée sans tenir compte de la casse. Une valeur inconnue est traitée comme ``preserved`` et consignée une fois sous forme d'avertissement.

Avec ``mapped``, la création ou le renommage d'un utilisateur sur l'écran de gestion des utilisateurs ou avec l'API d'administration (``POST`` et ``PUT`` de ``/api/admin/user/setting``) est refusé dans deux cas :

- Le nom transformé est le nom transformé d'un autre utilisateur. La transformation est celle de ``UsernameCaseMapped`` de la RFC 8265 : les formes pleine chasse et demi-chasse (comme les katakana demi-chasse) et l'espace idéographique sont remplacés par leur correspondance de décomposition, le texte est converti en minuscules avec la locale racine, et le résultat est normalisé en forme Unicode C (NFC, et non NFKC). ``Alice``, ``alice`` et ``ＡＬＩＣＥ`` forment le même nom une fois transformés.
- Le nom est une autre graphie d'une entrée de ``authentication.admin.users`` (voir plus haut). ``admin`` peut toujours être recréé, car il s'agit de l'entrée telle qu'elle est écrite, alors que ``Admin``, ``ADMIN`` et la graphie pleine chasse sont refusés.

Un utilisateur enregistré sous le nom qu'il porte déjà n'est jamais refusé ; les utilisateurs qui entrent déjà en collision peuvent donc toujours être modifiés. Lorsque |Fess| démarre avec ``mapped``, il écrit dans ``fess.log`` un avertissement qui énumère jusqu'à 20 groupes de noms stockés identiques une fois transformés et jusqu'à 20 noms stockés contenant des espaces ou des caractères de contrôle. Rien n'est modifié : ces utilisateurs peuvent toujours se connecter et être modifiés.

.. note::

   La politique décide uniquement si un nom est accepté. Elle ne modifie ni la connexion, qui recherche un utilisateur par son nom exactement tel qu'il est saisi, ni l'ID d'utilisateur, ni le nom stocké. Elle ne modifie pas non plus les chaînes de permissions construites à partir d'un nom (``{user}Alice`` et ``{user}alice`` dans un filtre de rôles, dans les permissions d'une configuration d'exploration ou dans un document), ni les documents déjà indexés. Elle n'impose pas non plus les règles de caractères de la RFC 8265 : un nom contenant des espaces, des symboles ou des caractères de contrôle est toujours accepté.

   La vérification n'est pas appliquée lors d'une restauration de sauvegarde, lors de la création de l'utilisateur ``admin`` initial au premier démarrage ni lors d'une écriture directe dans l'index des utilisateurs. Si deux administrateurs créent ``Alice`` et ``alice`` au même instant, les deux peuvent réussir, car aucun nom transformé n'est stocké. Uniformiser les noms à la connexion et dans les permissions exigerait une migration des utilisateurs, des rôles et des documents indexés stockés ; cela ne fait pas partie de ce paramètre.

Correspondance des attributs
-----------------------------

La correspondance entre les attributs LDAP et les attributs utilisateur de |Fess| est définie
par les propriétés ``ldap.attr.*``. En général, aucune modification n'est nécessaire, mais
vous pouvez les ajuster si le schéma diffère. Exemples représentatifs :

::

    ldap.attr.surname=sn
    ldap.attr.givenName=givenName
    ldap.attr.mail=mail
    ldap.attr.displayName=displayName
    ldap.attr.telephoneNumber=telephoneNumber

.. note::

   Certaines propriétés ne correspondent pas au nom de l'attribut LDAP, par exemple
   ``ldap.attr.state`` est mappé sur ``st`` et ``ldap.attr.city`` sur ``l``.
   Pour la liste complète, consultez les lignes commençant par ``ldap.attr.``
   dans ``fess_config.properties``.

Configuration Active Directory
===============================

Exemple de configuration pour Microsoft Active Directory (``system.properties`` ou interface d'administration).

::

    ldap.provider.url=ldap://ad.example.com:389
    ldap.base.dn=dc=example,dc=com

    # Modèle de DN de liaison pour l'authentification utilisateur (format UPN)
    ldap.security.principal=%s@example.com

    # Compte de service pour les recherches
    ldap.admin.security.principal=cn=fess,cn=Users,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # Filtre de compte
    ldap.account.filter=sAMAccountName=%s

    # Utilisation de l'attribut memberOf
    ldap.memberof.attribute=memberOf

    # Filtre de groupe
    ldap.group.filter=(member=%s)

Pour résoudre les groupes imbriqués, vous pouvez utiliser la règle de correspondance
``LDAP_MATCHING_RULE_IN_CHAIN`` spécifique à Active Directory.

::

    ldap.group.filter=(member:1.2.840.113556.1.4.1941:=%s)

Configuration OpenLDAP
=======================

Exemple de configuration pour OpenLDAP.

::

    ldap.provider.url=ldap://openldap.example.com:389
    ldap.base.dn=dc=example,dc=com

    # Modèle de DN de liaison pour l'authentification utilisateur
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # Compte de service pour les recherches
    ldap.admin.security.principal=cn=admin,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # Filtre de compte
    ldap.account.filter=uid=%s

    # Filtre de groupe (pour posixGroup)
    ldap.group.filter=(memberUid=%s)

.. note::

   OpenLDAP standard ne possède pas l'attribut ``memberOf`` ; les groupes sont donc
   résolus via ``ldap.group.filter``. Si l'overlay ``memberof`` est activé,
   ``ldap.memberof.attribute`` peut également être utilisé.

Paramètres de sécurité
=======================

LDAPS (SSL/TLS)
---------------

Utiliser une connexion chiffrée :

::

    # Utiliser LDAPS
    ldap.provider.url=ldaps://ldap.example.com:636

Pour les certificats auto-signés, importez le certificat dans le truststore Java.

::

    keytool -import -alias ldap-server -keystore $JAVA_HOME/lib/security/cacerts \
            -file ldap-server.crt

Protection du mot de passe
---------------------------

``ldap.admin.security.credentials`` est enregistré dans ``system.properties``.
Les informations d'identification configurées depuis l'interface d'administration
sont stockées chiffrées en interne. Veillez à restreindre les droits d'accès
au fichier de manière appropriée.

Lorsque la gestion LDAP (``ldap.admin.enabled``) crée ou met à jour un utilisateur, ou change un mot de passe, |Fess| écrit le mot de passe dans l'attribut ``userPassword`` sans le hacher. Configurez le hachage et les politiques de mots de passe sur le serveur d'annuaire. Par exemple, avec la directive ``ppolicy_hash_cleartext`` de l'overlay ppolicy d'OpenLDAP, les mots de passe en clair des requêtes d'ajout et de modification sont hachés avant d'être enregistrés. Pour protéger la connexion, utilisez ``ldaps://`` (voir « LDAPS (SSL/TLS) » ci-dessus).

Basculement (Failover)
=======================

Pour basculer vers plusieurs serveurs LDAP, spécifiez plusieurs URL séparées par
des espaces dans ``ldap.provider.url``.

::

    ldap.provider.url=ldap://ldap1.example.com:389 ldap://ldap2.example.com:389

Dépannage
==========

Erreur de connexion
--------------------

**Symptôme** : Échec de la connexion au serveur LDAP

**Points à vérifier** :

1. Le serveur LDAP est-il démarré ?
2. Le port est-il ouvert dans le pare-feu (389 ou 636) ?
3. ``ldap.provider.url`` est-il correct (``ldap://`` ou ``ldaps://``) ?
4. ``ldap.admin.security.principal`` et le mot de passe sont-ils corrects ?

Erreur d'authentification
--------------------------

**Symptôme** : Échec de l'authentification utilisateur

**Points à vérifier** :

1. Le modèle de ``ldap.security.principal`` est-il correct (contient-il ``%s``) ?
2. L'utilisateur existe-t-il dans le Base DN spécifié ?
3. ``ldap.account.filter`` est-il correct ?

Impossibilité de récupérer les groupes/rôles
---------------------------------------------

**Symptôme** : Les groupes et rôles de l'utilisateur ne peuvent pas être récupérés

**Points à vérifier** :

1. ``ldap.group.filter`` est-il correct ?
2. ``ldap.memberof.attribute`` est-il correct (pour Active Directory) ?
3. Les groupes existent-ils dans le Base DN de recherche ?
4. Les propriétés ``ldap.role.search.*.enabled`` sont-elles activées ?

Impossibilité de gérer les utilisateurs depuis l'interface d'administration
---------------------------------------------------------------------------

**Symptôme** : Impossible de créer, modifier ou supprimer des utilisateurs LDAP depuis l'interface d'administration

**Points à vérifier** :

1. ``ldap.admin.enabled`` est-il défini à ``true`` ?
2. Les Base DN d'administration tels que ``ldap.admin.user.base.dn`` sont-ils corrects ?
3. Le compte de service ``ldap.admin.security.principal`` dispose-t-il des droits en écriture ?

Configuration du débogage
--------------------------

Pour afficher des journaux détaillés, ajoutez un logger dans ``app/WEB-INF/classes/log4j2.xml``.

::

    <Logger name="org.codelibs.fess.ldap" level="DEBUG"/>

Informations de référence
==========================

- :doc:`security-role` - Contrôle d'accès basé sur les rôles
- :doc:`sso-spnego` - Authentification SPNEGO (Kerberos)
- :doc:`../admin/user-guide` - Guide de gestion des utilisateurs
