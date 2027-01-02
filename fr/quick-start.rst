============================
Guide de construction rapide
============================

Introduction
============

|Fess| est un serveur de recherche en texte intégral open source qui explore les sites web et les serveurs de fichiers, permettant une recherche transversale du contenu collecté.

Cette explication est destinée aux personnes qui souhaitent rapidement découvrir |Fess|.
Elle décrit les étapes minimales pour utiliser |Fess|.

Quelle méthode utiliser ?
=========================

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Docker (Recommandé)
     - Package ZIP
   * - Prérequis
     - Docker et Docker Compose
     - Java 21 (OpenSearch est installé avec la commande ``fess-setup``)
   * - Facilité de démarrage
     - ◎ Seulement quelques commandes
     - △ Installer Java, puis exécuter quelques commandes de configuration
   * - Idéal pour
     - Ceux qui veulent d'abord essayer
     - Ceux dans des environnements où Docker n'est pas disponible

Les deux méthodes exécutent |Fess| et OpenSearch, qui nécessitent au moins 4 Go de mémoire et 10 Go d'espace disque libre pour un essai
(avec Docker Desktop, il s'agit de la mémoire mise à la disposition de Docker). En production, 8 Go de mémoire ou plus sont recommandés.
Consultez :doc:`Configuration requise <15.10/install/prerequisites>`.

Démarrage rapide avec Docker (recommandé)
==========================================

Temps estimé : **5 à 10 minutes au premier démarrage** (y compris le téléchargement de l'image Docker)

Docker est le moyen le plus rapide et le plus fiable d'exécuter |Fess|. Toutes les dépendances sont incluses ; il n'y a donc rien d'autre à installer.

**En une seule commande**

Le script d'installation démarre |Fess| et OpenSearch, indexe au plus 50 pages de la documentation de |Fess| pour qu'il y ait quelque chose à rechercher, puis affiche l'URL et le mot de passe administrateur :

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh |
        FESS_SAMPLE_URL=https://fess.codelibs.org/fr/stable/admin/index.html bash -s -- --sample

Il nécessite Docker Compose 2.24.4 ou une version ultérieure. Pour lire le script avant de l'exécuter et connaître ses options, consultez `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__. Pour démarrer |Fess| étape par étape, suivez les étapes ci-dessous.

**Étape 1 : Télécharger les fichiers Docker Compose**

.. code-block:: bash

    mkdir fess-docker && cd fess-docker
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

**Étape 2 : Démarrer les conteneurs**

Sous Linux, OpenSearch a besoin que ``vm.max_map_count`` vaille au moins 262144. Vérifiez la valeur actuelle avec ``sysctl vm.max_map_count`` et, si elle est inférieure, augmentez-la avant de démarrer les conteneurs : ::

    $ sudo sysctl -w vm.max_map_count=262144

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**Étape 3 : Vérifier le démarrage**

Attendez quelques minutes que les services s'initialisent, puis accédez à :

- **Interface de recherche :** http://localhost:8080/
- **Console d'administration :** http://localhost:8080/admin
- **Identifiants par défaut :** admin / admin

.. warning::

   À la première connexion, |Fess| vous demande de définir un nouveau mot de passe administrateur (8 caractères minimum).

**Étape 4 : Arrêter**

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

Pour plus de détails sur le déploiement Docker, consultez le :doc:`Guide d'installation Docker <15.10/install/install-docker>`.

----

Démarrage avec le package ZIP
==============================

Temps estimé : **20 à 30 minutes au premier démarrage** (y compris l'installation de Java et le téléchargement d'OpenSearch)

Si vous préférez ne pas utiliser Docker, vous pouvez exécuter |Fess| directement depuis le package ZIP.
|Fess| n'inclut pas de moteur de recherche : la commande ``fess-setup`` fournie dans le package ZIP
télécharge OpenSearch et installe les plugins nécessaires à |Fess|.

.. note::

   Les étapes ci-dessous constituent une mise en route simplifiée pour essayer |Fess| : OpenSearch fonctionne
   sans authentification et aucun service n'est enregistré. Le package ZIP lui-même peut aussi être utilisé
   en production. Pour un environnement de production, consultez :doc:`Installation sous Windows <15.10/install/install-windows>`
   ou :doc:`Installation sous Linux <15.10/install/install-linux>` (sous Linux, les paquets RPM/DEB sont recommandés),
   ainsi que :doc:`Configuration de la sécurité <15.10/install/security>`.

Préparation préalable
---------------------

Installez Java 21 avant de commencer. `Eclipse Temurin <https://adoptium.net/temurin>`__ est recommandé pour Java 21.
Sous Windows, définissez également la variable d'environnement ``JAVA_HOME`` : sans elle, ``bin\fess.bat`` se termine par une erreur.
Il n'est pas nécessaire d'installer OpenSearch au préalable : l'étape 2 s'en charge.

.. note::

   OpenSearch ne publie de versions officielles que pour Linux et Windows. Sur macOS,
   ``fess-setup install opensearch`` se termine par une erreur ; utilisez Docker, ou consultez
   :doc:`15.10/install/install-linux` pour installer OpenSearch avec Homebrew.

Étape 1 : Téléchargement et extraction
--------------------------------------

Téléchargez le package ZIP de la dernière version de |Fess| depuis le `site de version GitHub <https://github.com/codelibs/fess/releases>`__,
extrayez-le, puis placez-vous dans le répertoire :

.. code-block:: bash

    unzip fess-x.y.z.zip
    cd fess-x.y.z

Étape 2 : Installation d'OpenSearch
-----------------------------------

Exécutez ``fess-setup`` en tant qu'utilisateur ordinaire, et non en tant que ``root`` : OpenSearch refuse de démarrer en tant que ``root``.

.. code-block:: bash

    # Linux
    bin/fess-setup install opensearch

    # Windows
    bin\fess-setup.bat install opensearch

Cette commande télécharge la version d'OpenSearch prise en charge par ce |Fess| dans le répertoire ``opensearch/`` de |Fess|,
installe les quatre plugins nécessaires à |Fess| et ajoute à ``config/opensearch.yml`` les paramètres dont |Fess| a besoin.
``bin/fess`` trouve de lui-même cet OpenSearch : aucun fichier de configuration n'a besoin d'être modifié
tant qu'OpenSearch s'exécute sur le même hôte.

.. warning::

   La commande définit ``plugins.security.disabled: true`` ; OpenSearch accepte donc les requêtes sans
   authentification. Par défaut, il n'écoute que sur l'adresse de bouclage (loopback) ; ne l'exposez pas
   sur un réseau. Consultez :doc:`15.10/install/security` pour les paramètres de production.

Pour l'ensemble des commandes (installation de Node.js et des plugins, ``check``), consultez :doc:`15.10/install/fess-setup`.

Étape 3 : Démarrage d'OpenSearch et de |Fess|
---------------------------------------------

Démarrez d'abord OpenSearch, puis |Fess| :

.. code-block:: bash

    # Linux
    opensearch/opensearch-3.10.1/bin/opensearch -d
    bin/fess

.. code-block:: bat

    :: Windows (exécutez chacune dans sa propre invite de commandes)
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

Attendez environ 30 secondes que |Fess| démarre, puis accédez à :

- http://localhost:8080/ (Recherche)
- http://localhost:8080/admin (Administration - identifiants : admin/admin)

Pour vérifier l'installation, exécutez ``bin/fess-setup check`` (``bin\fess-setup.bat check`` sous Windows).
La commande indique si OpenSearch est joignable et dispose des plugins nécessaires à |Fess|.

.. warning::

   À la première connexion, |Fess| vous demande de définir un nouveau mot de passe administrateur (8 caractères minimum).

Arrêt de |Fess| (ZIP)
----------------------

Arrêtez le processus fess avec Ctrl-C ou la commande kill, etc.
Arrêtez ensuite OpenSearch de la même manière (``kill`` sur son processus, ou Ctrl-C s'il s'exécute au premier plan).

----

Configuration du crawl et recherche
=====================================

**1. Création de la configuration de crawl**

Connectez-vous à la console d'administration (http://localhost:8080/admin), puis cliquez sur « Robot d'exploration » > « Web » dans le menu de gauche.
Cliquez sur le bouton « Créer nouveau » pour créer les informations de configuration du crawl web.

Veuillez saisir les informations suivantes :

- **Nom** : Nom de la configuration de crawl (exemple : Site Web de l'entreprise)
- **URL** : URL cible du crawl (exemple : https://fess.codelibs.org/fr/)
- **URL incluses** : ``https://fess.codelibs.org/fr/.*`` (limite l'exploration à ce site)
- **Nombre d'accès maximum** : Limite du nombre de pages à crawler (pour les débutants, une valeur de ``10`` est recommandée)
- **Intervalle** : Intervalle de crawl en millisecondes (la valeur par défaut ``10000`` ms est recommandée)

Cliquez sur le bouton « Créer » pour enregistrer.

Les champs sont répartis sur plusieurs onglets : « Nom » et « URL » se trouvent dans « Général », « URL incluses » dans « Inclusions et exclusions », « Nombre d'accès maximum » et « Intervalle » dans « Paramètres d’exploration ».

.. warning::

   Un nombre maximum d'accès trop élevé peut surcharger le site cible.
   Commencez toujours avec une petite valeur (environ 10 à 100) pour la vérification.
   Lors du crawl de sites que vous ne gérez pas, veuillez respecter les paramètres robots.txt.

**2. Exécution du crawl**

Cliquez sur « Système » > « Planificateur » dans le menu de gauche.
Cliquez sur le bouton « Démarrer maintenant » du job « Default Crawler » pour démarrer immédiatement le crawl.

Pour une exécution planifiée, sélectionnez « Default Crawler » et configurez le planning.
Si l'heure de début est 10:35 am, entrez ``35 10 * * *`` (le format est « minute heure jour mois jour_de_semaine »).
Une fois mis à jour, le crawl démarrera à partir de cette heure.

Vous pouvez vérifier si le crawl a démarré dans « Informations système » > « Informations sur l'exploration ».
Après la fin du crawl, ouvrez la session dans « Informations sur l'exploration » et vérifiez « Taille de l'index (Web/Fichier) ».

**3. Recherche**

Après la fin du crawl, accédez à \http://localhost:8080/ et recherchez par exemple ``Fess`` pour afficher les résultats.

Étapes suivantes
================

Une fois votre première recherche réussie, essayez |Fess| avec vos propres données et vos propres utilisateurs.
Avec Docker, ajoutez les plugins de magasin de données, d'IA et MCP cités ci-dessous en les indiquant dans ``FESS_PLUGINS`` dans ``compose.yaml``,
tous sur une seule ligne, séparés par des espaces ; les plugins installés depuis la console d'administration sont perdus lorsque le conteneur est recréé.
Si vous utilisez aussi un fichier tel que ``compose-openai.yaml`` qui définit ``FESS_PLUGINS``, indiquez tous les plugins dans ce fichier, car sa ligne remplace celle de ``compose.yaml``.
Les plugins d'authentification unique sont déjà dans l'image.
Avec les paquets ZIP, RPM ou DEB, ajoutez les plugins depuis **Système** → **Plugin** (redémarrez |Fess| ensuite).
Utilisez la version de plugin qui correspond à votre version de |Fess|.

Rechercher sur votre propre serveur de fichiers, avec les autorisations
-----------------------------------------------------------------------

|Fess| explore les partages de fichiers Windows et les NAS via SMB et lit la liste de contrôle d'accès (ACL) de chaque fichier.
Consultez :doc:`articles/file-server-search`.

.. warning::

   Une nouvelle configuration d'exploration contient ``{role}guest`` dans **Autorisations** ; les utilisateurs non connectés peuvent donc trouver
   tous les documents qu'elle explore, y compris les fichiers dont l'ACL restreint l'accès.
   Pour restreindre les résultats selon les droits sur les fichiers, supprimez ``{role}guest`` de **Autorisations** et relancez l'exploration,
   ou activez **Connexion requise** dans **Système** → **Général** afin que personne ne puisse effectuer de recherche sans se connecter.

Pour que les utilisateurs trouvent les fichiers qu'ils sont autorisés à lire, |Fess| doit aussi connaître leurs groupes,
grâce à une intégration avec Active Directory ou LDAP. Consultez :doc:`articles/guide-05`.
Avec Docker, les paramètres enregistrés dans la page **Général**, y compris **Connexion requise**, sont perdus lorsque le conteneur |Fess|
est recréé ; consultez :doc:`articles/guide-15`.
Pour que **Connexion requise** reste activé, ajoutez ``FESS_SYSTEM_LOGIN_REQUIRED=true`` sous ``environment`` de ``fess01``.

Connecter vos sources de données
--------------------------------

Les plugins de magasin de données importent des contenus de Microsoft 365, SharePoint, Google Workspace, Slack, Confluence et Jira,
Box, Dropbox, Notion, Salesforce, de bases de données et d'autres sources.
Commencez par :doc:`articles/datastore-basics`, et consultez la :doc:`référence des connecteurs <15.10/config/datastore/index>`
pour chaque plugin. Avec les paramètres par défaut, les documents importés peuvent être trouvés sans se connecter.

Mettre en place l'authentification unique
-----------------------------------------

Des plugins permettent aux utilisateurs de se connecter avec Microsoft Entra ID, OpenID Connect, SAML ou SPNEGO (authentification intégrée Windows).
Consultez :doc:`articles/guide-15`.

Essayer le mode de recherche IA (expérimental)
----------------------------------------------

En mode de recherche IA, les utilisateurs posent une question et obtiennent une réponse accompagnée de liens vers les documents sur lesquels elle s'appuie.
Vous choisissez le LLM : un modèle que vous exécutez vous-même avec Ollama, ou un service cloud.
La question et le contenu des documents trouvés sont envoyés à ce LLM.
Ce mode est désactivé par défaut et, en tant que fonctionnalité expérimentale, il peut être modifié de manière incompatible ou supprimé.
Consultez :doc:`articles/guide-19`.

Utiliser |Fess| depuis des agents IA (MCP)
------------------------------------------

Avec le plugin ``fess-webapp-mcp``, |Fess| devient un serveur pour le Model Context Protocol (MCP) :
des agents IA tels que Claude Code peuvent effectuer des recherches dans vos documents indexés et les lire.
Les résultats de recherche sont filtrés par rôle comme sur la page de recherche, et vous n'avez pas besoin de configurer un LLM dans |Fess|.

Avec la configuration Docker ci-dessus, ajoutez cette ligne sous ``environment`` de ``fess01`` dans ``compose.yaml``
(si vous avez déjà une ligne ``FESS_PLUGINS``, ajoutez-y le plugin) :

.. code-block:: yaml

    - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"

Exécutez de nouveau la commande ``up -d`` et attendez que |Fess| démarre.
Cela recrée le conteneur |Fess|, ce qui réinitialise les paramètres enregistrés dans la page **Général** :
si vous aviez activé **Connexion requise**, rétablissez-le comme décrit dans :doc:`articles/guide-15`,
ou ajoutez ``FESS_SYSTEM_LOGIN_REQUIRED=true`` à côté de la ligne ci-dessus.
Tant que ce paramètre est activé, ``/mcp`` rejette toutes les requêtes jusqu'à ce que vous le passiez à l'authentification par jeton d'accès (:doc:`articles/guide-20`).

Enregistrez ensuite le point de terminaison dans votre agent. Pour Claude Code :

.. code-block:: bash

    claude mcp add --transport http fess http://localhost:8080/mcp

.. warning::

   Par défaut, ``/mcp`` n'exige aucune authentification : toute personne qui peut l'atteindre peut rechercher et lire
   tout ce qu'un utilisateur non connecté peut voir. Le fichier Compose publie le port 8080 sur toutes les interfaces ;
   n'utilisez donc ces étapes que sur une machine que d'autres ne peuvent pas atteindre, et exigez un jeton d'accès avant de partager |Fess|.

:doc:`articles/guide-20` traite de l'authentification, des autorisations et des autres agents IA.

En savoir plus
--------------

- :doc:`Documentation complète <documentation>` - Guide de référence complet
- :doc:`Articles <articles>` - Cas d'utilisation et série de guides pratiques
- :doc:`Guide d'installation <15.10/install/index>` - Options de déploiement en production
- :doc:`Guide d'administration <15.10/admin/index>` - Configuration et gestion
- :doc:`Référence de l'API <15.10/api/index>` - Intégrer la recherche à vos applications
- `Forum de discussion <https://discuss.codelibs.org/c/fessen/>`__ - Poser des questions, partager des astuces
- `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - Signaler des bugs, demander des fonctionnalités
