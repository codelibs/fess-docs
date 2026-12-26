==================================================
Recherche auto-hébergée sans accès à Internet
==================================================

Introduction
============

Cette page s'adresse aux lecteurs dont les données doivent rester en interne, ou qui doivent faire fonctionner un serveur de recherche sur un réseau sans accès à Internet.
Elle montre ce qui s'exécute sur vos propres serveurs, ce qui nécessite un accès au réseau et comment le préparer à l'avance avec |Fess|, un serveur de recherche d'entreprise open source sous licence Apache License 2.0.

Le contenu correspond à |Fess| 15.10 et Docker.
Nous avons exécuté les étapes avec les conteneurs placés sur un réseau Docker marqué ``internal``, qui n'a aucune route vers l'extérieur.
Sur ce réseau, |Fess| et OpenSearch ont démarré avec des volumes vides, |Fess| a exploré des fichiers d'un répertoire monté, la recherche a fonctionné et le mode de recherche IA a répondu à une question avec un Ollama local.

Cette page décrit le comportement du logiciel. Il ne s'agit pas d'une évaluation de sécurité et elle n'offre aucune garantie de conformité aux lois ou aux normes.

Ce qui s'exécute sur vos serveurs
=================================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Composant
     - Rôle
   * - |Fess|
     - La page de recherche, la console d'administration, l'API et le robot d'exploration
   * - OpenSearch
     - Stocke l'index, les paramètres, les utilisateurs et les journaux
   * - Ollama (facultatif)
     - Exécute le modèle de langage pour le mode de recherche IA

Aucun LLM n'est nécessaire pour la recherche
============================================

L'exploration et la recherche fonctionnent sans grand modèle de langage (LLM).
Le mode de recherche IA et la recherche sémantique sont désactivés par défaut.

Si vous activez l'un d'eux, choisissez l'endroit où s'exécute le modèle.
Avec Ollama, il s'exécute sur votre propre serveur.
Avec un service cloud tel qu'OpenAI, Gemini ou Amazon Bedrock, les questions et le contenu des documents sont envoyés à ce service.

Ce qui nécessite un accès au réseau
===================================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - Élément
     - Sans accès à Internet
     - À faire à l'avance
   * - Images de conteneurs
     - Elles ne peuvent pas être téléchargées
     - Enregistrez-les avec ``docker save`` et chargez-les avec ``docker load``
   * - Plugins indiqués dans ``FESS_PLUGINS``
     - Le téléchargement est tenté à chaque démarrage du conteneur. Il échoue avec une ligne ``ERROR`` dans le journal, et |Fess| démarre **sans** le plugin
     - Construisez une image contenant les plugins et ne définissez pas ``FESS_PLUGINS``
   * - Modèles pour Ollama
     - ``ollama pull`` échoue
     - Téléchargez-les sur une machine connectée et copiez le répertoire des modèles
   * - La liste des plugins dans **Système** → **Plugin**
     - L'écran d'installation affiche « Impossible de trouver les plugins disponibles. »
     - Ajoutez les plugins à l'image. Un fichier JAR téléversé sur cet écran est perdu lorsque le conteneur est recréé
   * - La liste des thèmes dans **Système** → **Thème**
     - L'écran indique qu'aucun thème installable n'a été trouvé
     - Téléversez le fichier ZIP d'un thème. Il est perdu lorsque le conteneur est recréé
   * - Les requêtes d'Ollama vers ``ollama.com``
     - Elles échouent avec des avertissements dans le journal ; le mode de recherche IA a tout de même répondu
     - Définissez ``OLLAMA_NO_CLOUD=1``, qui désactive les fonctionnalités cloud d'Ollama
   * - Les images facultatives Tesseract (OCR) et Playwright de docker-fess
     - Leur construction télécharge des paquets
     - Construisez-les sur une machine connectée
   * - Les liens d'aide de la console d'administration
     - Ils pointent vers ``fess.codelibs.org``
     - Conservez une copie de la documentation dont vous avez besoin

Les plugins pour les scripts Groovy, le stockage S3 et GCS et l'authentification unique sont déjà dans l'image |Fess|.
Les autres plugins, y compris les plugins de magasin de données et les plugins LLM, n'y sont pas.

Lors de notre test, le HTML, le JavaScript et le CSS de la page de recherche, de la page de discussion et de la page de connexion n'ont chargé aucun fichier depuis d'autres serveurs.

Ce que vous configurez peut bien sûr nécessiter le réseau : l'exploration d'un site web ou d'un service cloud doit atteindre ce site ou ce service, et l'authentification unique avec un fournisseur d'identité externe doit atteindre ce fournisseur.

Préparer sur une machine connectée
==================================

Les images doivent correspondre à l'architecture du processeur de la machine qui les exécutera.
Si les deux machines diffèrent, précisez la plateforme, par exemple ``--platform linux/amd64``, pour ``docker pull`` et ``docker build``.

1. Récupérer les fichiers Compose
---------------------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose-opensearch3.yaml

Dans ``compose-opensearch3.yaml``, modifiez le port d'OpenSearch afin qu'il ne soit accessible que depuis le serveur lui-même (voir « Ports et authentification » ci-dessous).

.. code-block:: yaml

    ports:
      - "127.0.0.1:9200:9200"

2. Construire une image avec vos plugins
----------------------------------------

Cet exemple ajoute le plugin Ollama. Indiquez vos plugins de magasin de données de la même manière, par exemple ``fess-ds-db:15.10.0``.

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. Ajouter un fichier de surcharge
----------------------------------

Enregistrez ce qui suit sous le nom ``compose-offline.yaml``. Il utilise votre image, ajoute Ollama et active le mode de recherche IA, qui est une :doc:`fonctionnalité expérimentale <guide-19>`.
Si vous n'avez pas besoin du mode de recherche IA, ne conservez que la ligne ``image`` sous ``fess01``.

.. code-block:: yaml

    services:
      fess01:
        image: fess-offline:15.10.0
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434 -Dfess.config.rag.llm.ollama.model=gemma3:1b"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        environment:
          - "OLLAMA_NO_CLOUD=1"
        volumes:
          - ./ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped

``gemma3:1b`` est un petit modèle que nous avons utilisé pour vérifier que la configuration fonctionne. Il renseigne peu sur la qualité des réponses ; choisissez donc un modèle adapté à votre matériel et à votre langue (:doc:`guide-19`).
Sans GPU, les réponses prennent plus de temps.

4. Télécharger les images et le modèle
--------------------------------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

Lors de notre test, ``images.tar`` occupait environ 5 Go et le répertoire contenant le modèle environ 800 Mo.

Copiez le répertoire ``fess-offline``, avec ``images.tar``, les fichiers Compose et ``ollama-data``, sur la machine cible.

Démarrer sur la machine cible
=============================

Sous Linux, définissez ``vm.max_map_count`` pour OpenSearch comme décrit dans :doc:`guide-02`.
Ensuite, dans le répertoire copié :

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

Ouvrez ``http://localhost:8080/admin/`` sur cette machine et suivez :doc:`guide-02` pour vous connecter et configurer une exploration.

Sans Docker, consultez `Environnements sans accès à Internet <https://fess.codelibs.org/fr/stable/install/fess-setup.html>`__ pour installer des plugins avec ``fess-setup``. Nous n'avons pas testé d'installation sans Docker pour cette page.

N'utilisez pas ``internal: true`` sur le réseau pour bloquer le trafic sortant d'un serveur que des navigateurs doivent atteindre : lors de notre test, Docker n'a pas publié les ports des conteneurs qui se trouvaient uniquement sur un tel réseau.
Contrôlez plutôt le trafic sortant avec le pare-feu de votre réseau ou de l'hôte.

Ports et authentification
=========================

Vérifiez ces points avant que d'autres personnes puissent atteindre le serveur.

- **Le port 8080** (|Fess|) est publié sur toutes les interfaces de l'hôte. La configuration Compose sert en HTTP non chiffré
- **Le port 9200** (OpenSearch) est publié sur toutes les interfaces par les fichiers Compose du tag ``v15.10.0``, et le plugin de sécurité d'OpenSearch y est désactivé. Toute personne qui peut atteindre le port peut lire, modifier et supprimer les données sans se connecter. Les fichiers de la branche ``main`` de docker-fess le lient à ``127.0.0.1``
- **La recherche ne demande pas de connexion** par défaut. Une nouvelle configuration d'exploration contient ``{role}guest`` dans **Autorisations** ; toute personne qui peut atteindre le port 8080 peut donc trouver ce qu'elle explore. Activez **Connexion requise** dans **Système** → **Général**, ou modifiez les autorisations. Lorsque **Connexion requise** est activé, les utilisateurs connectés ordinaires n'ont pas le rôle ``guest`` ; attribuez donc aux documents des rôles que ces utilisateurs possèdent (:doc:`guide-05`)
- **L'administrateur** est au départ ``admin`` avec le mot de passe ``admin``. À la première connexion, |Fess| vous demande d'en définir un nouveau
- **La clé de chiffrement** qui chiffre les mots de passe enregistrés a une valeur par défaut publique. Définissez la vôtre avant d'enregistrer des identifiants (`Configuration de la sécurité <https://fess.codelibs.org/fr/stable/install/security.html>`__). Avec Docker, ajoutez ``FESS_CONFIG_APP_CIPHER_KEY`` (16, 24 ou 32 caractères) sous ``environment`` de ``fess01``, et conservez ensuite la même valeur : les mots de passe enregistrés ne peuvent pas être déchiffrés avec une autre clé
- **Ollama** n'a pas d'authentification dans cette configuration. La surcharge ci-dessus ne publie aucun port pour lui. Le fichier ``compose-ollama.yaml`` de docker-fess publie le port 11434 sur toutes les interfaces

.. warning::

   Les paramètres enregistrés dans **Système** → **Général**, y compris **Connexion requise**, sont perdus lorsque le conteneur |Fess| est recréé, par exemple après la modification d'un fichier Compose.
   Téléchargez au préalable ``system.properties`` depuis **Informations système** → **Sauvegarde**, téléversez-le ensuite, puis cliquez sur **Mettre à jour** dans **Système** → **Général** pour l'enregistrer (:doc:`guide-15`).
   Pour ne conserver que **Connexion requise**, vous pouvez à la place ajouter ``FESS_SYSTEM_LOGIN_REQUIRED=true`` sous ``environment`` de ``fess01``.
   Les données stockées dans OpenSearch, comme les configurations d'exploration et le mot de passe administrateur, sont conservées dans son volume.

Pour aller plus loin
====================

- Ce que |Fess| peut explorer : :doc:`connectors`
- Mettre en place la recherche plein texte sur des serveurs de fichiers : :doc:`file-server-search`
- Mode de recherche IA : :doc:`guide-19`
- Exploitation de |Fess| : :doc:`guide-10`
