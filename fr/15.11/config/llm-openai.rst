==========================================
Configuration OpenAI (Recherche IA / RAG)
==========================================

Aperçu
======

Cette page explique comment configurer le plugin ``fess-llm-openai`` afin que |Fess| puisse utiliser OpenAI pour son **mode de recherche IA (RAG : Retrieval-Augmented Generation)** — qui répond à des questions en langage naturel à partir de votre index de recherche d'entreprise, avec citation des sources. |Fess| appelle l'API OpenAI pour exécuter le RAG sur vos documents explorés avec les modèles GPT.

OpenAI est un service cloud fournissant des grands modèles de langage (LLM) haute performance,
dont GPT-4. |Fess| peut utiliser l'API OpenAI pour réaliser la fonctionnalité de mode de recherche IA.

L'utilisation d'OpenAI permet de générer des réponses de haute qualité avec les modèles d'IA les plus avancés.

Caractéristiques principales
-----------------------------

- **Réponses de haute qualité** : Génération de réponses précises avec les derniers modèles GPT
- **Évolutivité** : Mise à l'échelle facile grâce au service cloud
- **Amélioration continue** : Performances améliorées grâce aux mises à jour régulières des modèles
- **Fonctionnalités riches** : Prise en charge de diverses tâches comme la génération de texte, le résumé, la traduction

Modèles pris en charge
------------------------

Principaux modèles disponibles avec OpenAI :

- ``gpt-6-luna`` - Modèle par défaut, efficace pour des tâches ciblées à fort volume
- ``gpt-6.1-terra`` - Modèle plus performant et plus cher
- ``gpt-4o`` - Modèle multimodal haute performance
- ``gpt-4o-mini`` - Version allégée de GPT-4o
- ``o3-mini`` - Modèle léger spécialisé dans le raisonnement
- ``o4-mini`` - Modèle léger de nouvelle génération spécialisé dans le raisonnement

.. note::
   Pour les derniers modèles disponibles, consultez `OpenAI Models <https://platform.openai.com/docs/models>`__.
   OpenAI arrête ``gpt-5``, ``gpt-5-mini`` et ``gpt-5-nano`` le 11/12/2026.

.. note::
   Lors de l'utilisation de modèles de la série o1/o3/o4 ou de la série gpt-5/gpt-6, |Fess| utilise automatiquement le paramètre ``max_completion_tokens`` de l'API OpenAI. Aucune modification de configuration n'est nécessaire.

Prérequis
=========

Avant d'utiliser OpenAI, préparez les éléments suivants.

1. **Compte OpenAI** : Créez un compte sur `https://platform.openai.com/ <https://platform.openai.com/>`__
2. **Clé API** : Générez une clé API dans le tableau de bord OpenAI
3. **Configuration de facturation** : Configurez les informations de facturation car l'utilisation de l'API est payante

Obtention de la clé API
-------------------------

1. Connectez-vous à `OpenAI Platform <https://platform.openai.com/>`__
2. Accédez à la section « API keys »
3. Cliquez sur « Create new secret key »
4. Entrez un nom pour la clé et créez-la
5. Enregistrez la clé affichée en lieu sûr (elle ne sera affichée qu'une seule fois)

.. warning::
   La clé API est une information confidentielle. Faites attention aux points suivants :

   - Ne pas la commiter dans un système de gestion de versions
   - Ne pas l'afficher dans les journaux
   - La gérer via des variables d'environnement ou des fichiers de configuration sécurisés

Installation du plugin
========================

La fonctionnalité d'intégration OpenAI est fournie sous forme de plugin. Pour l'utiliser, l'installation du plugin ``fess-llm-openai`` est nécessaire.

1. Téléchargez `fess-llm-openai-15.11.0.jar`
2. Placez le fichier JAR dans le répertoire ``app/WEB-INF/plugin/`` du répertoire d'installation de |Fess|::

    cp fess-llm-openai-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. Redémarrez |Fess|

.. note::
   La version du plugin doit correspondre à la version de |Fess|.

Configuration de base
=======================

Les éléments de configuration sont répartis dans les deux fichiers suivants selon leur usage.

- ``app/WEB-INF/classes/fess_config.properties`` - Configuration principale de |Fess| et configuration spécifique au fournisseur LLM
- ``system.properties`` - Sélection du fournisseur LLM (``rag.llm.name``), à configurer via l'administration (Administration > Système > Général) ou directement dans le fichier

Configuration minimale
-------------------------

``system.properties`` (configurable également via Administration > Système > Général) :

::

    # Définir le fournisseur LLM sur OpenAI
    rag.llm.name=openai

``app/WEB-INF/classes/fess_config.properties`` :

::

    # Activer la fonctionnalité de mode de recherche IA
    rag.chat.enabled=true

    # Clé API OpenAI
    rag.llm.openai.api.key=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

    # Modèle à utiliser
    rag.llm.openai.model=gpt-6-luna

Configuration recommandée (environnement de production)
-----------------------------------------------------------

``system.properties`` (configurable également via Administration > Système > Général) :

::

    # Configuration du fournisseur LLM
    rag.llm.name=openai

``app/WEB-INF/classes/fess_config.properties`` :

::

    # Activer la fonctionnalité de mode de recherche IA
    rag.chat.enabled=true

    # Clé API OpenAI
    rag.llm.openai.api.key=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

    # Configuration du modèle (utiliser un modèle haute performance)
    rag.llm.openai.model=gpt-6.1-terra

    # Point de terminaison API (généralement pas besoin de modifier)
    rag.llm.openai.api.url=https://api.openai.com/v1

    # Configuration du délai d'attente
    rag.llm.openai.timeout=120000

    # Limite du nombre de requêtes simultanées
    rag.llm.openai.max.concurrent.requests=5

Éléments de configuration
============================

Tous les éléments de configuration disponibles pour le client OpenAI. Sauf ``rag.llm.name``, tous se configurent dans ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 35 15 15

   * - Propriété
     - Description
     - Valeur par défaut
     - Emplacement
   * - ``rag.llm.name``
     - Nom du fournisseur LLM (spécifier ``openai``)
     - ``ollama``
     - system.properties
   * - ``rag.llm.openai.api.key``
     - Clé API OpenAI
     - (Requis)
     - fess_config.properties
   * - ``rag.llm.openai.model``
     - Nom du modèle à utiliser
     - ``gpt-6-luna``
     - fess_config.properties
   * - ``rag.llm.openai.api.url``
     - URL de base de l'API
     - ``https://api.openai.com/v1``
     - fess_config.properties
   * - ``rag.llm.openai.timeout``
     - Délai d'attente de la requête (millisecondes)
     - ``120000``
     - fess_config.properties
   * - ``rag.llm.openai.availability.check.interval``
     - Intervalle de vérification de disponibilité (secondes)
     - ``60``
     - fess_config.properties
   * - ``rag.llm.openai.max.concurrent.requests``
     - Nombre maximum de requêtes simultanées
     - ``5``
     - fess_config.properties
   * - ``rag.llm.openai.chat.evaluation.max.relevant.docs``
     - Nombre maximum de documents pertinents lors de l'évaluation
     - ``3``
     - fess_config.properties
   * - ``rag.llm.openai.concurrency.wait.timeout``
     - Délai d'attente des requêtes simultanées (ms)
     - ``30000``
     - fess_config.properties
   * - ``rag.llm.openai.reasoning.token.multiplier``
     - Multiplicateur du nombre maximal de jetons pour les modèles de raisonnement
     - ``4``
     - fess_config.properties
   * - ``rag.llm.openai.retry.max``
     - Nombre maximum de tentatives HTTP, y compris la première (lors d'erreurs ``429`` et ``5xx``)
     - ``3``
     - fess_config.properties
   * - ``rag.llm.openai.retry.base.delay.ms``
     - Délai de base du backoff exponentiel (millisecondes)
     - ``2000``
     - fess_config.properties
   * - ``rag.llm.openai.retry.max.delay.ms``
     - Borne supérieure d'une attente entre deux tentatives, ``Retry-After`` inclus (en millisecondes). Une valeur nulle, négative ou non numérique est lue comme la valeur par défaut
     - ``60000``
     - fess_config.properties
   * - ``rag.llm.openai.stream.include.usage``
     - Envoyer ``stream_options.include_usage=true`` en streaming et recevoir les informations d'utilisation des jetons dans le dernier chunk
     - ``true``
     - fess_config.properties
   * - ``rag.llm.openai.history.max.chars``
     - Nombre maximum de caractères pour l'historique de conversation
     - ``8000``
     - fess_config.properties
   * - ``rag.llm.openai.intent.history.max.messages``
     - Nombre maximum de messages d'historique pour la détection d'intention
     - ``8``
     - fess_config.properties
   * - ``rag.llm.openai.intent.history.max.chars``
     - Nombre maximum de caractères d'historique pour la détection d'intention
     - ``4000``
     - fess_config.properties
   * - ``rag.llm.openai.history.assistant.max.chars``
     - Nombre maximum de caractères pour les messages de l'assistant
     - ``800``
     - fess_config.properties
   * - ``rag.llm.openai.history.assistant.summary.max.chars``
     - Nombre maximum de caractères pour le résumé de l'assistant
     - ``800``
     - fess_config.properties
   * - ``rag.llm.openai.chat.evaluation.description.max.chars``
     - Nombre maximum de caractères pour la description de document lors de l'évaluation
     - ``500``
     - fess_config.properties
   * - ``rag.chat.enabled``
     - Activation de la fonctionnalité de mode de recherche IA
     - ``false``
     - fess_config.properties

Configuration par type de prompt
===================================

Dans |Fess|, des paramètres individuels peuvent être configurés pour chaque type de prompt. La configuration s'effectue dans ``fess_config.properties``.

Formats de configuration
------------------------

La configuration par type de prompt se spécifie selon les formats suivants :

- ``rag.llm.openai.{promptType}.temperature`` - Caractère aléatoire de la génération (0.0 à 2.0). Ignoré pour les modèles de raisonnement (série o1/o3/o4/gpt-5/gpt-6)
- ``rag.llm.openai.{promptType}.max.tokens`` - Nombre maximum de jetons
- ``rag.llm.openai.{promptType}.context.max.chars`` - Nombre maximum de caractères du contexte (défaut : ``16000`` pour answer/summary, ``10000`` pour les autres)

Types de prompt
----------------

Types de prompt disponibles :

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Type de prompt
     - Description
   * - ``intent``
     - Prompt pour déterminer l'intention de l'utilisateur
   * - ``evaluation``
     - Prompt pour évaluer la pertinence des résultats de recherche
   * - ``unclear``
     - Prompt de réponse pour les requêtes peu claires
   * - ``noresults``
     - Prompt de réponse lorsqu'il n'y a pas de résultats de recherche
   * - ``docnotfound``
     - Prompt de réponse lorsque le document n'est pas trouvé
   * - ``answer``
     - Prompt pour générer une réponse
   * - ``summary``
     - Prompt pour générer un résumé
   * - ``searchsummary``
     - Résumé IA (voir :ref:`rag-summary`)
   * - ``faq``
     - Prompt pour générer une FAQ
   * - ``direct``
     - Prompt pour répondre directement
   * - ``queryregeneration``
     - Prompt de régénération de requêtes

Valeurs par défaut
--------------------

Valeurs par défaut pour chaque type de prompt. La configuration de temperature est ignorée pour les modèles de raisonnement (série o1/o3/o4/gpt-5/gpt-6).

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - Type de prompt
     - Temperature
     - Max Tokens
     - Remarques
   * - ``intent``
     - 0.1
     - 256
     - Détection d'intention déterministe
   * - ``evaluation``
     - 0.1
     - 256
     - Évaluation de pertinence déterministe
   * - ``unclear``
     - 0.7
     - 512
     -
   * - ``noresults``
     - 0.7
     - 512
     -
   * - ``docnotfound``
     - 0.7
     - 256
     -
   * - ``direct``
     - 0.7
     - 1024
     -
   * - ``faq``
     - 0.7
     - 1024
     -
   * - ``answer``
     - 0.5
     - 2048
     - Génération de réponse principale
   * - ``summary``
     - 0.3
     - 2048
     - Génération de résumé
   * - ``searchsummary``
     - 0.3
     - 2048
     - Résumé IA
   * - ``queryregeneration``
     - 0.3
     - 256
     - Régénération de requête

Exemple de configuration
----------------------------

::

    # Configuration de la température pour le prompt answer
    rag.llm.openai.answer.temperature=0.7

    # Nombre maximum de jetons pour le prompt answer
    rag.llm.openai.answer.max.tokens=2048

    # Configuration de la température pour le prompt summary (valeur basse pour le résumé)
    rag.llm.openai.summary.temperature=0.3

    # Configuration de la température pour le prompt intent (valeur basse pour la détermination d'intention)
    rag.llm.openai.intent.temperature=0.1

Comportement de réessai
==========================

Les requêtes vers l'API OpenAI sont automatiquement réessayées pour les codes de statut HTTP suivants :

- ``429`` Too Many Requests (limitation de débit)
- ``500`` Internal Server Error
- ``502`` Bad Gateway (qu'OpenAI peut renvoyer en cas de surcharge en amont)
- ``503`` Service Unavailable
- ``504`` Gateway Timeout

Lors d'un réessai, |Fess| attend selon un backoff exponentiel (valeur de base ``rag.llm.openai.retry.base.delay.ms`` millisecondes, jusqu'à ``rag.llm.openai.retry.max`` tentatives, avec une gigue de ±20%).
Si le serveur renvoie un en-tête ``Retry-After`` (en secondes entières, plafonné à ``600`` secondes), cette valeur prend le pas sur le backoff exponentiel. Cela suit les recommandations officielles d'OpenAI.
Dans les deux cas, une attente ne dépasse jamais ``rag.llm.openai.retry.max.delay.ms`` (par défaut ``60000`` millisecondes, soit 60 secondes).

Notez que les ``IOException`` (dépassements de délai d'attente de connexion, réinitialisations de socket, échecs DNS) ne sont pas réessayées. Si la requête a pu atteindre le serveur, un réessai pourrait entraîner une double facturation.
Pour les requêtes en streaming, seule la connexion initiale est sujette aux réessais ; les erreurs survenant après le début de la réception du corps de la réponse sont propagées immédiatement.

.. note::
   Avec les valeurs par défaut (3 tentatives, base de 2 secondes), les attentes d'un appel au modèle totalisent ``2 + 4 = 6 secondes`` pour les 2 réessais (au plus 6.8 secondes : la gigue atteint 0.4 seconde par attente). Si chaque réponse porte un en-tête ``Retry-After`` de 60 secondes ou plus, la limite est de ``2 × 60 secondes = 2 minutes``. Il ne s'agit que des attentes ; chaque tentative prend en outre jusqu'à ``rag.llm.openai.timeout``. Une question en mode de recherche IA effectue plusieurs appels au modèle à la suite (analyse d'intention, évaluation et génération de la réponse ; la régénération de requête peut en ajouter), et chaque appel a ses propres attentes : multipliez en conséquence.

   La valeur par défaut de ``rag.llm.openai.retry.max`` était ``10`` jusqu'à la version 15.10.0. Augmentez-la pour absorber des pannes plus longues, ou réduisez-la (ou réduisez ``rag.llm.openai.retry.max.delay.ms``) pour un contrôle plus strict de la latence.

Streaming et informations d'utilisation
==========================================

Par défaut, ``stream_options.include_usage=true`` est ajouté aux requêtes, ce qui permet de recevoir l'objet ``usage`` (incluant ``completion_tokens_details.reasoning_tokens`` pour les modèles de raisonnement et ``prompt_tokens_details.cached_tokens`` lorsque la mise en cache du prompt est utilisée) dans le dernier chunk SSE de la réponse en streaming.

Pour les backends qui n'acceptent pas le champ ``stream_options.include_usage`` (par exemple vLLM ou les passerelles compatibles Azure OpenAI), désactivez cette option ainsi::

    rag.llm.openai.stream.include.usage=false

Journaux et détection d'anomalies
=================================

Le client OpenAI émet les journaux structurés suivants. Cela permet de surveiller l'utilisation des jetons et les anomalies de réponse sans activer le niveau ``DEBUG``.

- ``[LLM:OPENAI] Stream completed.`` (INFO) - émis à la fin d'une réponse en streaming, avec le nombre de chunks, le délai jusqu'au premier chunk et les informations d'utilisation des jetons
- ``[LLM:OPENAI] Chat response received.`` (INFO) - émis à la fin d'une réponse non-streaming, avec des informations équivalentes
- ``[LLM:OPENAI] Chat finished abnormally`` / ``Stream finished abnormally`` (WARN) - émis lorsque ``finish_reason`` est autre que ``stop`` (``length`` : troncature par max_tokens ; ``content_filter`` : modération ; ``tool_calls`` / ``function_call`` : configuration d'appel d'outil non intentionnelle, etc.)
- ``[LLM:OPENAI] Stream refusal.`` (WARN) - émis lorsque ``delta.refusal`` est renvoyé par une sortie structurée

Ces journaux WARN peuvent être exploités pour ajuster ``max_tokens``, auditer le filtre de contenu et détecter une mauvaise configuration de ``extra_params``.

Masquage des informations d'authentification dans les URL des journaux
---------------------------------------------------------------------------

Les URL émises dans les journaux voient automatiquement leurs paramètres de requête contenant des informations d'authentification (``api_key``, ``apikey``, ``api-key``, ``key``, ``token``, ``access_token``, ``access-token``, sans distinction de casse) masqués par ``***``.

Le point de terminaison officiel OpenAI (``https://api.openai.com``) s'authentifie via l'en-tête ``Authorization: Bearer`` et n'inclut donc pas d'informations d'authentification dans l'URL. Toutefois, si vous configurez ``rag.llm.openai.api.url`` vers un proxy personnalisé qui accepte les informations d'authentification en tant que paramètres de requête (certains déploiements Azure, passerelles vLLM, etc.), cela empêche également la fuite de la clé API dans les journaux.

Prise en charge des modèles de raisonnement
================================================

Lors de l'utilisation de modèles de raisonnement de la série o1/o3/o4 ou de la série gpt-5/gpt-6, |Fess| utilise automatiquement le paramètre ``max_completion_tokens`` de l'API OpenAI à la place de ``max_tokens``. Aucune modification de configuration supplémentaire n'est nécessaire.

.. note::
   Les modèles de raisonnement (série o1/o3/o4/gpt-5/gpt-6) ignorent le paramètre ``temperature`` et utilisent une valeur fixe (1). De plus, lors de l'utilisation de modèles de raisonnement, le ``max_tokens`` par défaut est multiplié par ``reasoning.token.multiplier`` (défaut : 4).

Paramètres supplémentaires pour les modèles de raisonnement
-------------------------------------------------------------

Lors de l'utilisation de modèles de raisonnement, les paramètres supplémentaires suivants peuvent être configurés dans ``fess_config.properties`` :

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Valeur par défaut
   * - ``rag.llm.openai.{promptType}.reasoning.effort``
     - Paramètre d'effort de raisonnement pour les modèles de raisonnement (``low``, ``medium``, ``high``)
     - ``low`` (intent/evaluation/docnotfound/unclear/noresults/queryregeneration), non défini (autres)
   * - ``rag.llm.openai.{promptType}.top.p``
     - Seuil de probabilité pour la sélection de jetons (0.0 à 1.0)
     - (Non défini)
   * - ``rag.llm.openai.{promptType}.frequency.penalty``
     - Pénalité de fréquence (-2.0 à 2.0)
     - (Non défini)
   * - ``rag.llm.openai.{promptType}.presence.penalty``
     - Pénalité de présence (-2.0 à 2.0)
     - (Non défini)

``{promptType}`` peut être ``intent``, ``evaluation``, ``answer``, ``summary``, etc.

Par défaut, ``top.p``, ``frequency.penalty`` et ``presence.penalty`` ne sont pas envoyés aux modèles de raisonnement.

Exemple de configuration
----------------------------

::

    # Configurer l'effort de raisonnement sur high pour la génération de réponse avec o3-mini
    rag.llm.openai.model=o3-mini
    rag.llm.openai.answer.reasoning.effort=high

    # Configurer top_p et les pénalités pour la génération de réponse avec gpt-4o
    rag.llm.openai.model=gpt-4o
    rag.llm.openai.answer.top.p=0.9
    rag.llm.openai.answer.frequency.penalty=0.5

Configuration via options JVM
=================================

Pour des raisons de sécurité, il est recommandé de configurer la clé API par la variable d'environnement ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` plutôt que dans un fichier. Si elle est transmise par l'option JVM ``-Dfess.config.rag.llm.openai.api.key``, la valeur apparaît dans la liste des processus (``ps`` et ``docker top``) et un avertissement est écrit au démarrage. Voir :ref:`config-env-override` pour le nommage de la variable.

Environnement Docker
------------------------

Le dépôt officiel `docker-fess <https://github.com/codelibs/docker-fess>`__
fournit un overlay OpenAI (``compose-openai.yaml``). Étapes minimales :

::

    export OPENAI_API_KEY="sk-..."
    export OPENAI_MODEL="gpt-6-luna"
    docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

``compose-openai.yaml`` réécrit pour transmettre la clé API par une variable d'environnement (référence pour une configuration équivalente) :

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.model=${OPENAI_MODEL:-gpt-6-luna} -Dfess.system.rag.llm.name=openai"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${OPENAI_API_KEY:-}"

Notes :

- ``FESS_PLUGINS=fess-llm-openai:15.11.0`` fait que ``run.sh`` du conteneur télécharge et installe automatiquement le plugin dans ``app/WEB-INF/plugin/``
- ``-Dfess.config.rag.chat.enabled=true`` active le mode de recherche IA
- La variable d'environnement ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` définit la clé API, ``-Dfess.config.rag.llm.openai.model=...`` choisit le modèle
- ``-Dfess.system.rag.llm.name=openai`` n'agit que comme valeur par défaut initiale avant qu'une valeur ne soit persistée dans OpenSearch. Après démarrage, le paramètre peut aussi être modifié sous Administration > Système > Général (section « LLM »)

Si l'accès Internet passe par un proxy, spécifiez la configuration ``http.proxy.*`` de |Fess| via ``FESS_JAVA_OPTS`` (voir la section « Utilisation via un proxy HTTP » ci-dessous).

Environnement systemd
-------------------------

Ajouter à ``/etc/sysconfig/fess`` (ou ``/etc/default/fess``). Écrivez la ligne de la clé API sans ``export`` (voir :ref:`config-env-override` pour le script d'init SysV et d'autres remarques) :

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=openai"
    FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=sk-...

Utilisation via un proxy HTTP
=================================

Le client OpenAI partage la configuration de proxy HTTP commune à |Fess|. Spécifiez les propriétés suivantes dans ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Valeur par défaut
   * - ``http.proxy.host``
     - Nom d'hôte du proxy (chaîne vide pour ne pas utiliser de proxy)
     - ``""``
   * - ``http.proxy.port``
     - Numéro de port du proxy
     - ``8080``
   * - ``http.proxy.username``
     - Nom d'utilisateur pour l'authentification du proxy (facultatif ; lorsqu'il est renseigné, l'authentification Basic est activée)
     - ``""``
   * - ``http.proxy.password``
     - Mot de passe pour l'authentification du proxy
     - ``""``

Dans un environnement Docker, spécifiez ce qui suit dans ``FESS_JAVA_OPTS``::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

.. note::
   Cette configuration s'applique également à tous les accès HTTP de |Fess|, notamment ceux du robot d'exploration.
   Les propriétés système Java traditionnelles (``-Dhttps.proxyHost``, etc.) ne sont pas prises en compte par le client OpenAI.

Utilisation d'Azure OpenAI
==============================

Pour utiliser les modèles OpenAI via Microsoft Azure, modifiez le point de terminaison API.

::

    # Point de terminaison Azure OpenAI
    rag.llm.openai.api.url=https://your-resource.openai.azure.com/openai/deployments/your-deployment

    # Clé API Azure
    rag.llm.openai.api.key=your-azure-api-key

    # Nom du déploiement (spécifié comme nom de modèle)
    rag.llm.openai.model=your-deployment-name

.. note::
   Lors de l'utilisation d'Azure OpenAI, le format des requêtes API peut différer légèrement.
   Consultez la documentation Azure OpenAI pour plus de détails.

Guide de sélection des modèles
==================================

Guide pour la sélection du modèle selon l'usage.

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - Modèle
     - Coût
     - Qualité
     - Usage
   * - ``gpt-6-luna``
     - Moyen
     - Élevée
     - Usage équilibré (recommandé)
   * - ``gpt-4o-mini``
     - Faible à moyen
     - Élevée
     - Usage prioritaire au coût
   * - ``gpt-6.1-terra``
     - Élevé
     - Maximale
     - Raisonnement complexe, haute qualité requise
   * - ``gpt-4o``
     - Moyen à élevé
     - Maximale
     - Lorsque la prise en charge multimodale est requise
   * - ``o3-mini`` / ``o4-mini``
     - Moyen
     - Maximale
     - Tâches de raisonnement comme les mathématiques et la programmation

Estimation des coûts
------------------------

L'API OpenAI est facturée à l'usage.

.. note::
   Pour les derniers prix, consultez `OpenAI Pricing <https://openai.com/pricing>`__.

Contrôle des requêtes simultanées
=====================================

Dans |Fess|, le nombre de requêtes simultanées vers l'API OpenAI peut être contrôlé via ``rag.llm.openai.max.concurrent.requests`` dans ``fess_config.properties``. La valeur par défaut est ``5``.

::

    # Configurer le nombre maximum de requêtes simultanées
    rag.llm.openai.max.concurrent.requests=5

Cette configuration permet d'éviter les requêtes excessives vers l'API OpenAI et de prévenir les erreurs de limitation de débit.

Limites par niveau OpenAI
------------------------------

Les limites varient selon le niveau de votre compte OpenAI :

- **Free** : 3 RPM (requêtes/minute)
- **Tier 1** : 500 RPM
- **Tier 2** : 5 000 RPM
- **Tier 3+** : Limites plus élevées

Ajustez ``rag.llm.openai.max.concurrent.requests`` de manière appropriée selon le niveau de votre compte OpenAI.

Dépannage
======================

Erreur d'authentification
------------------------------

**Symptôme** : Erreur « 401 Unauthorized »

**Points à vérifier** :

1. Vérifier si la clé API est correctement configurée
2. Vérifier si la clé API est valide (vérifier dans le tableau de bord OpenAI)
3. Vérifier si la clé API a les permissions nécessaires

Erreur de limitation de débit
---------------------------------

**Symptôme** : Erreur « 429 Too Many Requests »

**Solution** :

1. Réduire la valeur de ``rag.llm.openai.max.concurrent.requests``::

    rag.llm.openai.max.concurrent.requests=3

2. Passer à un niveau (Tier) supérieur de votre compte OpenAI

Dépassement de quota
------------------------

**Symptôme** : Erreur « You exceeded your current quota »

**Solution** :

1. Vérifier l'usage dans le tableau de bord OpenAI
2. Vérifier les paramètres de facturation et augmenter la limite si nécessaire

Délai d'attente
---------------

**Symptôme** : La requête expire

**Solution** :

1. Augmenter le délai d'attente::

    rag.llm.openai.timeout=180000

2. Envisager un modèle plus rapide (gpt-6-luna, etc.)

Configuration de débogage
------------------------------

Pour diagnostiquer les problèmes, ajustez le niveau de journalisation de |Fess| pour afficher des journaux détaillés liés à OpenAI.

``app/WEB-INF/classes/log4j2.xml`` :

::

    <Logger name="org.codelibs.fess.llm.openai" level="DEBUG"/>

Notes de sécurité
========================

Lors de l'utilisation de l'API OpenAI, faites attention aux points de sécurité suivants.

1. **Confidentialité des données** : Le contenu des résultats de recherche est envoyé aux serveurs OpenAI
2. **Gestion des clés API** : La fuite de clés peut entraîner une utilisation non autorisée
3. **Conformité** : Si les données contiennent des informations confidentielles, vérifiez les politiques de votre organisation
4. **Politique d'utilisation** : Respectez les conditions d'utilisation d'OpenAI

Informations de référence
=============================

- `OpenAI Platform <https://platform.openai.com/>`__
- `OpenAI API Reference <https://platform.openai.com/docs/api-reference>`__
- `OpenAI Pricing <https://openai.com/pricing>`__
- :doc:`llm-overview` - Aperçu de l'intégration LLM
- :doc:`rag-chat` - Détails de la fonctionnalité de mode de recherche IA
- :doc:`rank-fusion` - Recherche hybride : combiner recherche par mots-clés et recherche sémantique (vectorielle)
- :doc:`../user/chat-search` - Utilisation du mode de recherche IA (guide utilisateur)
