=======================================================
Démarrage rapide de la recherche IA avec Docker
=======================================================

.. note::

   Cette fonctionnalité est expérimentale. Elle pourra changer de manière incompatible ou être supprimée dans une version future (voir :doc:`experimental-features`). Si vous remarquez un problème, signalez-le-nous, par exemple sur le forum.

Aperçu
======

Cette page présente le chemin le plus court pour activer le mode de recherche IA (RAG) sur un |Fess| exécuté avec Docker Compose.
Elle utilise les fichiers Compose overlay que `docker-fess <https://github.com/codelibs/docker-fess>`__ fournit pour Ollama, OpenAI et Google Gemini.
Le mode de recherche IA est désactivé par défaut (``rag.chat.enabled=false``) ; les fichiers overlay l'activent.

Cette page ne liste que ce dont vous avez besoin pour démarrer.
Pour le détail de chaque paramètre, voir :doc:`llm-overview`, :doc:`llm-ollama`, :doc:`llm-openai` et :doc:`llm-gemini`.
Pour une installation sans Docker, voir :doc:`llm-overview`.
Pour le contrôle d'accès, voir :doc:`rag-chat`.

Prérequis
=========

- Un |Fess| démarré avec Docker Compose, avec au moins une exploration terminée (:doc:`../install/install-docker`)
- Une clé API OpenAI, une clé API Gemini, ou un hôte capable d'exécuter Ollama (le fichier Ollama fourni suppose un GPU NVIDIA)
- Un réseau qui peut joindre ``maven.codelibs.org``, depuis lequel le conteneur télécharge le plugin à son démarrage

Étape 1 : choisir un fichier overlay
====================================

Chaque fichier overlay ajoute un plugin ``fess-llm-*`` à ``fess01`` et définit la connexion à ce LLM.

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - Fichier overlay
     - Plugin (``FESS_PLUGINS``)
     - ``rag.llm.name``
     - Ce que vous fournissez
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai`` (défini par le fichier)
     - La variable d'environnement ``OPENAI_API_KEY``. ``OPENAI_MODEL`` est facultative
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini`` (défini par le fichier)
     - La variable d'environnement ``GEMINI_API_KEY``. ``GEMINI_MODEL`` est facultative
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama`` (valeur par défaut ; non définie par le fichier)
     - Un modèle téléchargé dans le conteneur ``ollama01`` (étape 2)

Amazon Bedrock et Anthropic Claude n'ont pas de fichier overlay. Voir :doc:`llm-bedrock` ou :doc:`llm-claude`.

Chaque fichier overlay définit aussi ``-Dfess.config.rag.chat.enabled=true`` dans ``FESS_JAVA_OPTS``.
Pour OpenAI et Gemini, la clé API est transmise par la variable d'environnement ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` ou ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` (|Fess| 15.10 ou ultérieur), ce qui évite que la clé n'apparaisse dans la liste des processus.
Pour Ollama, le fichier définit ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434``, car ``localhost`` à l'intérieur du conteneur ``fess01`` désigne le conteneur lui-même.

Origine du plugin
-----------------

Le nom du plugin est le nom de l'artefact, et ``FESS_PLUGINS`` accepte ``<artifact name>:<version>``, par exemple ``fess-llm-openai:15.11.0``.
Au démarrage du conteneur, le point d'entrée de docker-fess télécharge
``https://maven.codelibs.org/release/org/codelibs/fess/<artifact name>/<version>/<artifact name>-<version>.jar``,
vérifie sa somme de contrôle SHA-1 et l'installe avant le démarrage de |Fess|.
Utilisez la même version mineure que |Fess|.

Sans Docker, l'écran [Système] > [Plugin] liste les plugins trouvés dans les dépôts de ``plugin.repositories`` (par défaut ``maven.codelibs.org``, Maven Central et ``https://fess.codelibs.org/plugin/artifacts.yaml``).
Un plugin dont le nom commence par ``fess-llm`` est traité comme un plugin LLM.

Étape 2 : démarrer
==================

OpenAI (identique pour Gemini avec ``compose-gemini.yaml`` et ``GEMINI_API_KEY``) :

::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama :

::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` ne définit aucun modèle ; |Fess| utilise donc le modèle par défaut ``gemma4:e4b``.
Le client Ollama ne se déclare disponible que lorsque le modèle configuré figure dans la liste renvoyée par Ollama (``/api/tags``), et il vérifie toutes les 60 secondes par défaut (``rag.llm.ollama.availability.check.interval``).
Le mode de recherche IA devient donc utilisable environ une minute après la fin du téléchargement.
Pour utiliser un autre modèle, téléchargez-le et ajoutez ``-Dfess.config.rag.llm.ollama.model=<model name>`` à ``FESS_JAVA_OPTS``.
Le service ``ollama01`` du fichier demande un GPU NVIDIA. Pour un environnement sans GPU, voir :doc:`../install/install-docker`.

Utilisez les mêmes trois fichiers pour les commandes suivantes telles que ``ps``, ``logs`` et ``down``.

Étape 3 : vérifier
==================

1. Ouvrez ``http://localhost:8080/``. « Recherche IA » apparaît dans la barre de navigation et ouvre la page de chat (``/chat``)
2. Posez une question à laquelle vos documents explorés peuvent répondre. La réponse est accompagnée des documents sur lesquels elle s'appuie

Pour vérifier sans passer par la page, ``GET /api/v2/ui/config`` renvoie ``response.features.rag_chat_enabled``, qui vaut ``true`` lorsque le chat est disponible pour cet utilisateur.

Pour vérifier que le plugin a été installé, recherchez dans le journal du conteneur :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` signifie que le plugin est installé.
Si ``[LLM] LlmClient not found`` continue d'apparaître, ``rag.llm.name`` ne correspond pas au plugin installé.
La valeur par défaut de ``rag.llm.name`` est ``ollama`` ; tout autre fournisseur nécessite donc de définir ``rag.llm.name`` (les fichiers overlay OpenAI et Gemini le font).

Utiliser un serveur compatible OpenAI
=====================================

Le plugin ``fess-llm-openai`` peut communiquer avec un serveur autre qu'OpenAI qui fournit une API compatible OpenAI.
Faites pointer ``rag.llm.openai.api.url`` vers l'URL de base de ce serveur.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Paramètre
     - Signification
   * - ``rag.llm.openai.api.url``
     - URL de base. La valeur par défaut est ``https://api.openai.com/v1``. Incluez le chemin de version (tel que ``/v1``) si le serveur l'attend, et ne terminez pas l'URL par ``/``, car le plugin ajoute directement le chemin
   * - ``rag.llm.openai.api.key``
     - Ne doit pas être vide. Si elle est vide, le plugin se déclare indisponible. La valeur est envoyée sous la forme ``Authorization: Bearer <key>``
   * - ``rag.llm.openai.model``
     - Le nom de modèle attendu par le serveur. Définissez-le explicitement, car la valeur par défaut est un nom de modèle OpenAI
   * - ``rag.llm.name``
     - ``openai``

Pour le mode de recherche IA, le plugin appelle ces deux chemins sous ``rag.llm.openai.api.url``.

- ``GET /models`` pour la vérification de disponibilité. Le serveur doit répondre avec un statut ``2xx``
- ``POST /chat/completions`` pour les réponses, avec et sans streaming

L'URL ne doit pas contenir d'identifiants sous la forme ``user:password@host``.
Le plugin refuse une telle URL et consigne une erreur dans le journal.
Transmettez la clé avec ``rag.llm.openai.api.key``, ou configurez ``http.proxy.*`` si un proxy avec authentification se trouve sur le chemin.

Si le serveur rejette le champ ``stream_options`` dans les requêtes en streaming, définissez ``rag.llm.openai.stream.include.usage=false`` (voir :doc:`llm-openai`).

Dans Docker Compose, une variable telle que ``FESS_JAVA_OPTS`` ou ``FESS_PLUGINS`` qu'un fichier overlay définit est remplacée, et non fusionnée, par un fichier ultérieur qui définit la même variable.
Enregistrez ce qui suit dans un fichier (nommé ici ``compose-compatible.yaml``) qui contient toutes les options.
La clé API doit être une chaîne non vide.
Si votre serveur ne vérifie pas la clé, n'importe quelle valeur de substitution suffit, mais la valeur doit tout de même être définie.

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

Utilisez-le à la place de ``compose-openai.yaml`` :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

Si le serveur s'exécute sur le même hôte que Docker, ``localhost`` dans l'URL désigne le conteneur ``fess01`` et non l'hôte.

Désactiver
==========

Le mode de recherche IA est désactivé sauf si ``rag.chat.enabled=true`` ; démarrer sans le fichier overlay le laisse donc désactivé.
Pour savoir ce qu'il advient des paramètres modifiés dans l'écran [Système] > [Général] lorsque le conteneur est recréé, voir :doc:`../install/install-docker`.

Pour aller plus loin
====================

- :doc:`llm-overview` - Fournisseurs, installation des plugins et paramètres communs
- :doc:`rag-chat` - Fonctionnement du mode de recherche IA et contrôle d'accès du chat
- :doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini`, :doc:`llm-bedrock`, :doc:`llm-claude` - Paramètres de chaque fournisseur
- :doc:`experimental-features` - Ce que signifie « expérimental » et les autres fonctionnalités expérimentales
- :doc:`../install/install-docker` - Installation avec Docker Compose
