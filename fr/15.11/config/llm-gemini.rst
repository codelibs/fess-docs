====================================================
Configuration de Google Gemini (Recherche IA / RAG)
====================================================

Aperçu
======

Cette page explique comment configurer le plugin ``fess-llm-gemini`` afin que |Fess| puisse utiliser Google Gemini pour son **mode de recherche IA (RAG : Retrieval-Augmented Generation)** — qui répond à des questions en langage naturel à partir de votre index de recherche d'entreprise, avec citation des sources. |Fess| appelle l'API Google AI (Generative Language API) pour exécuter le RAG sur vos documents explorés avec les modèles Gemini. Avec l'authentification ADC, il appelle Vertex AI à la place (voir :ref:`gemini-vertex-adc`).

Google Gemini est un grand modèle de langage (LLM) de pointe fourni par Google.
|Fess| peut utiliser l'API Google AI (Generative Language API) pour réaliser la fonctionnalité de mode de recherche IA avec les modèles Gemini.

L'utilisation de Gemini permet de générer des réponses de haute qualité en tirant parti de la dernière technologie IA de Google.

Caractéristiques principales
-----------------------------

- **Prise en charge multimodale** : Peut traiter les images en plus du texte
- **Long contexte** : Fenêtre de contexte longue permettant de traiter de grandes quantités de documents à la fois
- **Maîtrise des coûts** : Le modèle Flash est rapide et peu coûteux
- **Intégration Google** : Intégration facile avec les services Google Cloud

Modèles pris en charge
-----------------------

Principaux modèles disponibles avec Gemini :

- ``gemini-3.5-flash-lite`` - Modèle rapide léger et à faible coût (par défaut)
- ``gemini-3-flash-preview`` - Modèle Flash standard
- ``gemini-3.1-pro`` / ``gemini-3-pro`` - Modèles de raisonnement avancé
- ``gemini-2.5-flash`` - Version stable du modèle rapide
- ``gemini-2.5-pro`` - Version stable du modèle de raisonnement

.. note::
   Pour les derniers modèles disponibles, consultez `Google AI for Developers <https://ai.google.dev/models/gemini>`__.

Prérequis
=========

Avant d'utiliser Gemini, préparez les éléments suivants.

1. **Compte Google** : Un compte Google est requis
2. **Accès Google AI Studio** : Accédez à `https://aistudio.google.com/ <https://aistudio.google.com/>`__
3. **Clé API** : Générez une clé API dans Google AI Studio

Au lieu d'utiliser une clé API, vous pouvez aussi vous authentifier avec ADC et utiliser Vertex AI (voir :ref:`gemini-vertex-adc`).

Obtention de la clé API
------------------------

1. Accédez à `Google AI Studio <https://aistudio.google.com/>`__
2. Cliquez sur « Get API key »
3. Sélectionnez « Create API key »
4. Sélectionnez ou créez un projet
5. Enregistrez la clé API générée en lieu sûr

.. warning::
   La clé API est une information confidentielle. Faites attention aux points suivants :

   - Ne pas la commiter dans un système de gestion de versions
   - Ne pas l'afficher dans les journaux
   - La gérer via des variables d'environnement ou des fichiers de configuration sécurisés

Installation du plugin
======================

La fonctionnalité d'intégration Gemini est fournie sous forme de plugin ``fess-llm-gemini``.
Pour utiliser Gemini, l'installation du plugin est nécessaire.

1. Téléchargez `fess-llm-gemini-15.11.0.jar`
2. Placez-le dans le répertoire ``app/WEB-INF/plugin/`` de |Fess|
3. Redémarrez |Fess|

::

    # Exemple de placement du plugin
    cp fess-llm-gemini-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

.. note::
   La version du plugin doit correspondre à la version de |Fess|.

Configuration de base
=====================

La sélection du fournisseur LLM ( ``rag.llm.name`` ) s'effectue via l'administration ou dans ``system.properties``, et l'activation de la fonctionnalité de mode de recherche IA ainsi que les paramètres spécifiques à Gemini s'effectuent dans ``fess_config.properties``.

Configuration de fess_config.properties
-----------------------------------------

Ajoutez la configuration d'activation de la fonctionnalité de mode de recherche IA dans ``app/WEB-INF/classes/fess_config.properties``.

::

    # Activer la fonctionnalité de mode de recherche IA
    rag.chat.enabled=true

Configuration du fournisseur LLM
----------------------------------

Le nom du fournisseur LLM ( ``rag.llm.name`` ) se configure via l'administration (Administration > Système > Général) ou dans ``system.properties``. Les paramètres spécifiques à Gemini se décrivent dans ``fess_config.properties``.

Configuration minimale
~~~~~~~~~~~~~~~~~~~~~~~

``system.properties`` (configurable également via Administration > Système > Général) :

::

    # Définir le fournisseur LLM sur Gemini
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties`` :

::

    # Activer la fonctionnalité de mode de recherche IA
    rag.chat.enabled=true

    # Clé API Gemini
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # Modèle à utiliser
    rag.llm.gemini.model=gemini-3.5-flash-lite

Configuration recommandée (environnement de production)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``system.properties`` (configurable également via Administration > Système > Général) :

::

    # Définir le fournisseur LLM sur Gemini
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties`` :

::

    # Activer la fonctionnalité de mode de recherche IA
    rag.chat.enabled=true

    # Clé API Gemini
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # Configuration du modèle (utiliser le modèle rapide)
    rag.llm.gemini.model=gemini-3-flash-preview

    # Point de terminaison API (généralement pas besoin de modifier)
    rag.llm.gemini.api.url=https://generativelanguage.googleapis.com/v1beta

    # Configuration du délai d'attente
    rag.llm.gemini.timeout=60000

Éléments de configuration
=========================

Tous les éléments de configuration disponibles pour le client Gemini. Tous sauf ``rag.llm.name`` se configurent dans ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Valeur par défaut
   * - ``rag.llm.gemini.api.key``
     - Clé API Google AI (doit être définie pour utiliser l'API Gemini)
     - ``""``
   * - ``rag.llm.gemini.model``
     - Nom du modèle à utiliser
     - ``gemini-3.5-flash-lite``
   * - ``rag.llm.gemini.api.url``
     - URL de base de l'API (avec ``auth.type=api_key``)
     - ``https://generativelanguage.googleapis.com/v1beta``
   * - ``rag.llm.gemini.auth.type``
     - Mode d'authentification : ``api_key`` (Gemini API) ou ``adc`` (Vertex AI)
     - ``api_key``
   * - ``rag.llm.gemini.vertex.project``
     - Projet Google Cloud avec ``adc``
     - ``""``
   * - ``rag.llm.gemini.vertex.location``
     - Emplacement Vertex AI avec ``adc``
     - ``global``
   * - ``rag.llm.gemini.vertex.api.url``
     - URL de base avec ``adc``, version de l'API comprise. Déduite de l'emplacement si elle est vide
     - ``""``
   * - ``rag.llm.gemini.adc.credentials.file``
     - Chemin du fichier d'identifiants avec ``adc``
     - ``""``
   * - ``rag.llm.gemini.timeout``
     - Délai d'attente de la requête (millisecondes)
     - ``60000``
   * - ``rag.llm.gemini.availability.check.interval``
     - Intervalle de vérification de disponibilité (secondes)
     - ``60``
   * - ``rag.llm.gemini.max.concurrent.requests``
     - Nombre maximum de requêtes simultanées
     - ``5``
   * - ``rag.llm.gemini.chat.evaluation.max.relevant.docs``
     - Nombre maximum de documents pertinents lors de l'évaluation
     - ``3``
   * - ``rag.llm.gemini.chat.evaluation.description.max.chars``
     - Nombre maximum de caractères pour la description du document lors de l'évaluation
     - ``500``
   * - ``rag.llm.gemini.concurrency.wait.timeout``
     - Délai d'attente des requêtes simultanées (millisecondes)
     - ``30000``
   * - ``rag.llm.gemini.history.max.chars``
     - Nombre maximum de caractères de l'historique de chat
     - ``10000``
   * - ``rag.llm.gemini.intent.history.max.messages``
     - Nombre maximum de messages d'historique pour la détermination d'intention
     - ``10``
   * - ``rag.llm.gemini.intent.history.max.chars``
     - Nombre maximum de caractères d'historique pour la détermination d'intention
     - ``5000``
   * - ``rag.llm.gemini.history.assistant.max.chars``
     - Nombre maximum de caractères de l'historique de l'assistant
     - ``1000``
   * - ``rag.llm.gemini.history.assistant.summary.max.chars``
     - Nombre maximum de caractères du résumé de l'historique de l'assistant
     - ``1000``
   * - ``rag.llm.gemini.retry.max``
     - Nombre maximum de tentatives HTTP (lors d'erreurs ``429`` et ``5xx``)
     - ``10``
   * - ``rag.llm.gemini.retry.base.delay.ms``
     - Délai de base du backoff exponentiel (millisecondes)
     - ``2000``
   * - ``rag.llm.gemini.retry.max.delay.ms``
     - Borne supérieure d'une attente entre deux tentatives (en millisecondes). Une valeur nulle, négative ou non numérique est lue comme la valeur par défaut
     - ``60000``

Méthode d'authentification
===========================

``rag.llm.gemini.auth.type`` choisit le mode d'authentification. ``api_key`` (par défaut) appelle la Gemini API avec une clé API, et ``adc`` appelle Vertex AI avec les Application Default Credentials (voir :ref:`gemini-vertex-adc`). Toute autre valeur donne lieu à un avertissement et est traitée comme ``api_key``.

La clé API est transmise via l'en-tête HTTP ``x-goog-api-key`` (méthode recommandée par Google).
Elle n'est plus ajoutée à l'URL en tant que paramètre de requête ``?key=...`` comme auparavant ; la clé API ne reste donc plus dans les journaux d'accès.

Comportement de réessai
========================

Les requêtes vers l'API Gemini sont automatiquement réessayées pour les codes de statut HTTP suivants :

- ``429`` Resource Exhausted (dépassement de quota / limitation de débit)
- ``500`` Internal Server Error
- ``503`` Service Unavailable
- ``504`` Gateway Timeout

Lors d'un réessai, |Fess| attend selon un backoff exponentiel (valeur de base ``rag.llm.gemini.retry.base.delay.ms`` millisecondes, jusqu'à ``rag.llm.gemini.retry.max`` tentatives, avec une gigue de ±20 %).
Une attente ne dépasse jamais ``rag.llm.gemini.retry.max.delay.ms`` (par défaut ``60000`` millisecondes, soit 60 secondes). Le client Gemini ne lit pas l'en-tête ``Retry-After``.
Pour les requêtes en streaming, seule la connexion initiale est sujette aux réessais ; les erreurs survenant après le début de la réception du corps de la réponse sont propagées immédiatement.

.. note::
   Avec les valeurs par défaut (10 tentatives, base de 2 secondes, au plus 60 secondes par attente), les attentes d'un appel au modèle totalisent, pour les 9 réessais, ``2 + 4 + 8 + 16 + 32 + 4 × 60 = 302 secondes (environ 5 minutes)``, gigue non comprise. Jusqu'à la version 15.10.0, une attente n'avait pas de borne supérieure ; avec les mêmes réglages, le total atteignait ``1022 secondes (environ 17 minutes)``. Il ne s'agit que des attentes ; chaque tentative prend en outre jusqu'à ``rag.llm.gemini.timeout``. Une question en mode de recherche IA effectue plusieurs appels au modèle à la suite (analyse d'intention, évaluation et génération de la réponse), et chaque appel a ses propres attentes. Pour un contrôle plus strict de la latence, réduisez ``rag.llm.gemini.retry.max`` ou ``rag.llm.gemini.retry.max.delay.ms``.

Configuration par type de prompt
==================================

Dans |Fess|, les paramètres du LLM peuvent être configurés finement par type de prompt.
La configuration par type de prompt s'écrit dans ``fess_config.properties``.

Format de configuration
------------------------

::

    rag.llm.gemini.{promptType}.temperature
    rag.llm.gemini.{promptType}.max.tokens
    rag.llm.gemini.{promptType}.thinking.budget
    rag.llm.gemini.{promptType}.context.max.chars

Types de prompt disponibles
-----------------------------

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Type de prompt
     - Description
   * - ``intent``
     - Prompt pour déterminer l'intention de l'utilisateur
   * - ``evaluation``
     - Prompt pour évaluer la pertinence des documents
   * - ``unclear``
     - Prompt pour le cas où la question est peu claire
   * - ``noresults``
     - Prompt pour le cas où il n'y a pas de résultats de recherche
   * - ``docnotfound``
     - Prompt pour le cas où le document n'est pas trouvé
   * - ``answer``
     - Prompt de génération de réponse
   * - ``summary``
     - Prompt de génération de résumé
   * - ``searchsummary``
     - Résumé IA (voir :ref:`rag-summary`)
   * - ``faq``
     - Prompt de génération de FAQ
   * - ``direct``
     - Prompt de réponse directe
   * - ``queryregeneration``
     - Prompt de régénération de requête

Valeurs par défaut par type de prompt
---------------------------------------

Valeurs par défaut pour chaque type de prompt. Ces valeurs sont utilisées lorsqu'aucune configuration explicite n'est définie.

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20

   * - Type de prompt
     - temperature
     - max.tokens
     - thinking.budget
   * - ``intent``
     - ``0.1``
     - ``512``
     - ``0``
   * - ``evaluation``
     - ``0.1``
     - ``256``
     - ``0``
   * - ``unclear``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``noresults``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``docnotfound``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``direct``
     - ``0.7``
     - ``2048``
     - ``0``
   * - ``faq``
     - ``0.7``
     - ``2048``
     - ``0``
   * - ``answer``
     - ``0.5``
     - ``8192``
     - ``0``
   * - ``summary``
     - ``0.3``
     - ``4096``
     - ``0``
   * - ``searchsummary``
     - ``0.3``
     - ``4096``
     - ``0``
   * - ``queryregeneration``
     - ``0.3``
     - ``256``
     - ``0``

Exemple de configuration
-------------------------

::

    # Configuration de la température pour la génération de réponse
    rag.llm.gemini.answer.temperature=0.7

    # Nombre maximum de jetons pour la génération de résumé
    rag.llm.gemini.summary.max.tokens=2048

    # Nombre maximum de caractères du contexte pour la génération de réponse
    rag.llm.gemini.answer.context.max.chars=16000

    # Nombre maximum de caractères du contexte pour la génération de résumé
    rag.llm.gemini.summary.context.max.chars=16000

    # Nombre maximum de caractères du contexte pour la génération de FAQ
    rag.llm.gemini.faq.context.max.chars=10000

.. note::
   La valeur par défaut de ``context.max.chars`` varie selon le type de prompt.
   ``answer`` et ``summary`` sont à 16000, ``faq`` est à 10000, et les autres types de prompt sont à 10000.

Prise en charge des modèles de réflexion
==========================================

Gemini prend en charge les modèles de réflexion (Thinking Model).
L'utilisation de modèles de réflexion permet au modèle d'exécuter un processus de raisonnement interne avant de générer une réponse, produisant ainsi des réponses plus précises.

Le budget de réflexion se configure par type de prompt dans ``fess_config.properties``. |Fess| convertit automatiquement la valeur entière (nombre de jetons) de ``rag.llm.gemini.{promptType}.thinking.budget`` vers le champ d'API approprié en fonction de la génération du modèle résolue lors de la requête.

::

    # Budget de réflexion pour la génération de réponse
    rag.llm.gemini.answer.thinking.budget=1024

    # Budget de réflexion pour la génération de résumé
    rag.llm.gemini.summary.thinking.budget=1024

Mappage selon la génération du modèle
---------------------------------------

- **Gemini 2.x** (par exemple ``gemini-2.5-flash``) : la valeur entière configurée est envoyée telle quelle en tant que ``thinkingConfig.thinkingBudget``. Spécifier ``0`` désactive complètement la réflexion.
- **Gemini 3.x** (par exemple ``gemini-3.1-flash-lite-preview``) : la valeur entière est regroupée en compartiments et envoyée comme valeur énumérée de ``thinkingConfig.thinkingLevel`` (``MINIMAL`` / ``LOW`` / ``MEDIUM`` / ``HIGH``).

Le mappage des compartiments pour Gemini 3.x est le suivant :

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - Valeur du budget
     - thinkingLevel
     - Remarques
   * - ``<=0``
     - ``MINIMAL`` ou ``LOW``
     - ``MINIMAL`` pour les modèles Flash / Flash-Lite ; ``LOW`` pour les modèles de la famille Pro qui ne prennent pas en charge ``MINIMAL`` (``gemini-3-pro`` / ``gemini-3.1-pro``)
   * - ``<=4096``
     - ``MEDIUM``
     -
   * - ``>4096``
     - ``HIGH``
     -

.. note::
   Gemini 3.x consomme toujours un certain nombre de jetons de réflexion, quel que soit le compartiment (même avec ``thinkingLevel=MINIMAL``, plusieurs centaines de jetons peuvent être consommés).
   Pour cette raison, lors de l'utilisation d'un modèle Gemini 3.x, |Fess| ajoute automatiquement une marge supplémentaire (1024 jetons) à la valeur ``maxOutputTokens`` par défaut, afin d'éviter une troncature de la réponse due à ``finishReason=MAX_TOKENS``.
   Avec Gemini 2.x, ``thinkingBudget=0`` désactive la réflexion elle-même, donc aucune marge supplémentaire n'est ajoutée.

.. note::
   Configurer un budget de réflexion élevé peut allonger le temps de réponse.
   Configurez une valeur appropriée selon l'usage.

Configuration via options JVM
==============================

Pour des raisons de sécurité, il est recommandé de configurer la clé API par la variable d'environnement ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` plutôt que dans des fichiers de configuration. Si elle est transmise par l'option JVM ``-Dfess.config.rag.llm.gemini.api.key``, la valeur apparaît dans la liste des processus (``ps`` et ``docker top``) et un avertissement est écrit au démarrage. Voir :ref:`config-env-override` pour le nommage de la variable.

Environnement Docker
---------------------

Le dépôt officiel `docker-fess <https://github.com/codelibs/docker-fess>`__
inclut un overlay Gemini (``compose-gemini.yaml``). Étapes minimales :

::

    export GEMINI_API_KEY="AIzaSy..."
    docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-gemini.yaml up -d

Exemple basé sur ``compose-gemini.yaml``, réécrit pour transmettre la clé API par une variable d'environnement (à titre de référence si vous écrivez vous-même une configuration équivalente) :

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-gemini:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.gemini.model=${GEMINI_MODEL:-gemini-3.1-flash-lite-preview} -Dfess.system.rag.llm.name=gemini"
          - "FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=${GEMINI_API_KEY:-}"

Points clés :

- ``FESS_PLUGINS=fess-llm-gemini:15.11.0`` fait que ``run.sh`` télécharge automatiquement le plugin JAR et le place dans ``app/WEB-INF/plugin/``
- ``-Dfess.config.rag.chat.enabled=true`` active le mode de recherche IA
- La variable d'environnement ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` définit la clé API, ``-Dfess.config.rag.llm.gemini.model=...`` choisit le modèle
- ``-Dfess.system.rag.llm.name=gemini`` n'agit que comme valeur par défaut initiale avant qu'une valeur ne soit persistée dans OpenSearch. Après démarrage, le paramètre peut aussi être modifié sous Administration > Système > Général (section « LLM »)

Si l'accès Internet passe par un proxy, spécifiez la configuration ``http.proxy.*`` de |Fess| via ``FESS_JAVA_OPTS`` (voir la section « Utilisation via un proxy HTTP » ci-dessous).

Environnement systemd
----------------------

Ajouter à ``/etc/sysconfig/fess`` (ou ``/etc/default/fess``). Écrivez la ligne de la clé API sans ``export`` (voir :ref:`config-env-override` pour le script d'init SysV et d'autres remarques) :

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=gemini"
    FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=AIzaSy...

Utilisation via un proxy HTTP
==============================

Le client Gemini partage la configuration de proxy HTTP commune à |Fess|. Spécifiez les propriétés suivantes dans ``fess_config.properties``.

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

Dans un environnement Docker, spécifiez ce qui suit dans ``FESS_JAVA_OPTS`` :

::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

.. note::
   Cette configuration s'applique également à tous les accès HTTP de |Fess|, notamment ceux du robot d'exploration.
   Les propriétés système Java traditionnelles (``-Dhttps.proxyHost``, etc.) ne sont pas prises en compte par le client Gemini.

.. _gemini-vertex-adc:

Utiliser Vertex AI avec l'authentification ADC
==============================================

Lorsque, par exemple, la politique de votre organisation n'autorise pas les clés API, définissez ``rag.llm.gemini.auth.type=adc`` pour vous authentifier avec les Application Default Credentials (ADC) et appeler Gemini sur Vertex AI. Les prompts, les réglages de réflexion et le streaming fonctionnent comme avec une clé API.

.. note::
   Cette fonction suit la documentation de Google, mais elle n'a pas été vérifiée sur le service Google Cloud réel.

``system.properties``:

::

    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    rag.chat.enabled=true
    rag.llm.gemini.auth.type=adc
    rag.llm.gemini.vertex.project=my-project
    rag.llm.gemini.vertex.location=global
    rag.llm.gemini.model=gemini-3.5-flash-lite

Identifiants
------------

Les identifiants sont recherchés dans l'ordre suivant ; les premiers trouvés sont utilisés.

1. Le fichier indiqué par ``rag.llm.gemini.adc.credentials.file``
2. Le fichier indiqué par la variable d'environnement ``GOOGLE_APPLICATION_CREDENTIALS``
3. Le fichier créé par ``gcloud auth application-default login`` (pour l'utilisateur système qui exécute |Fess|)
4. Le serveur de métadonnées (le compte de service associé sur Compute Engine, GKE ou Cloud Run)

Les fichiers ``service_account`` et ``authorized_user`` sont pris en charge ; ``external_account`` (Workload Identity Federation) et ``impersonated_service_account`` ne le sont pas. Un fichier indiqué mais absent ou inutilisable provoque une erreur, sans essayer la source suivante. Avec Docker, montez le fichier en lecture seule et donnez à ``GOOGLE_APPLICATION_CREDENTIALS`` son chemin dans le conteneur.

Le projet est pris dans ``rag.llm.gemini.vertex.project``, puis dans la variable d'environnement ``GOOGLE_CLOUD_PROJECT``, puis dans les identifiants. L'emplacement est pris dans ``rag.llm.gemini.vertex.location``, puis dans la variable d'environnement ``GOOGLE_CLOUD_LOCATION`` ; si aucune n'est définie, c'est ``global``.

Préparation côté Google Cloud
-----------------------------

- Activez la Vertex AI API (``aiplatform.googleapis.com``) dans le projet
- Attribuez le rôle Utilisateur Vertex AI (``roles/aiplatform.user``) au compte utilisé pour l'authentification
- Si le fichier d'identifiants contient un ``quota_project_id``, le compte a aussi besoin de ``serviceusage.services.use`` sur ce projet

Comportement
------------

- L'hôte du point de terminaison est ``aiplatform.googleapis.com`` pour l'emplacement ``global``, ``aiplatform.<location>.rep.googleapis.com`` pour ``us`` et ``eu``, et ``<location>-aiplatform.googleapis.com`` sinon. Vérifiez que le modèle utilisé est proposé à cet emplacement
- La vérification de disponibilité n'appelle ni Vertex AI ni le point de terminaison des jetons. Elle vérifie qu'une source d'identifiants, un projet et un emplacement sont présents, en interrogeant le serveur de métadonnées s'il n'y a pas de fichier d'identifiants. Des identifiants erronés ou des droits manquants apparaissent comme ``auth_error`` à la première requête
- ``auth.type`` ne s'applique pas à l'embedding des fragments de contenu, qui nécessite une clé API

Guide de sélection des modèles
================================

Guide pour la sélection du modèle selon l'usage.

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - Modèle
     - Vitesse
     - Qualité
     - Usage
   * - ``gemini-3.5-flash-lite``
     - Rapide
     - Élevée
     - Léger et à faible coût (par défaut, prend en charge ``thinkingLevel=MINIMAL``)
   * - ``gemini-3-flash-preview``
     - Rapide
     - Maximale
     - Usage général (prend en charge ``thinkingLevel=MINIMAL``)
   * - ``gemini-3.1-pro`` / ``gemini-3-pro``
     - Moyenne
     - Maximale
     - Raisonnement complexe (``MINIMAL`` non pris en charge ; au minimum ``LOW``)
   * - ``gemini-2.5-flash``
     - Rapide
     - Élevée
     - Version stable, priorité au coût
   * - ``gemini-2.5-pro``
     - Moyenne
     - Élevée
     - Version stable, long contexte

Fenêtre de contexte
--------------------

Les modèles Gemini prennent en charge des fenêtres de contexte très longues :

- **Gemini 3 Flash / 2.5 Flash** : Maximum 1 million de jetons
- **Gemini 3.1 Pro / 2.5 Pro** : Maximum 1 million de jetons (3.1 Pro) / 2 millions de jetons (2.5 Pro)

Cette caractéristique permet d'inclure davantage de résultats de recherche dans le contexte.

::

    # Inclure davantage de documents dans le contexte (à configurer dans fess_config.properties)
    rag.llm.gemini.answer.context.max.chars=20000

Estimation des coûts
---------------------

L'API Google AI est facturée à l'usage (avec une offre gratuite).

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Modèle
     - Entrée (1M caractères)
     - Sortie (1M caractères)
   * - Gemini 3 Flash Preview
     - $0.50
     - $3.00
   * - Gemini 3.1 Pro Preview
     - $2.00
     - $12.00
   * - Gemini 2.5 Flash
     - $0.075
     - $0.30
   * - Gemini 2.5 Pro
     - $1.25
     - $5.00

.. note::
   Pour les derniers prix et informations sur l'offre gratuite, consultez `Google AI Pricing <https://ai.google.dev/pricing>`__.

Contrôle des requêtes simultanées
===================================

Dans |Fess|, le nombre de requêtes simultanées vers Gemini peut être contrôlé.
Configurez la propriété suivante dans ``fess_config.properties``.

::

    # Nombre maximum de requêtes simultanées (par défaut : 5)
    rag.llm.gemini.max.concurrent.requests=5

Cette configuration permet d'éviter les requêtes excessives vers l'API Google AI et de prévenir les erreurs de limitation de débit.

Limites de l'offre gratuite (à titre indicatif)
-------------------------------------------------

L'API Google AI dispose d'une offre gratuite avec les limites suivantes :

- Requêtes/minute : 15 RPM
- Jetons/minute : 1 million TPM
- Requêtes/jour : 1 500 RPD

Lors de l'utilisation de l'offre gratuite, il est recommandé de configurer ``rag.llm.gemini.max.concurrent.requests`` à une valeur basse.

Dépannage
==========

Erreur d'authentification
--------------------------

**Symptôme** : Erreur liée à la clé API

**Points à vérifier** :

1. Vérifier si la clé API est correctement configurée
2. Vérifier si la clé API est valide dans Google AI Studio
3. Vérifier si la clé API a les permissions nécessaires
4. Vérifier si l'API est activée dans le projet
5. Avec ``auth.type=adc``, vérifiez les identifiants, le rôle IAM et ``vertex.project`` (le journal affiche ``[LLM:GEMINI] Could not obtain a Google access token.``)

Erreur de limitation de débit
-------------------------------

**Symptôme** : Erreur « 429 Resource has been exhausted »

**Solution** :

1. Réduire le nombre de requêtes simultanées dans ``fess_config.properties`` :

   ::

    rag.llm.gemini.max.concurrent.requests=3

2. Attendre quelques minutes avant de réessayer
3. Demander une augmentation de quota si nécessaire

Restriction de région
----------------------

**Symptôme** : Erreur indiquant que le service n'est pas disponible

**Points à vérifier** :

L'API Google AI n'est disponible que dans certaines régions. Consultez la documentation Google
pour les régions prises en charge.

Délai d'attente
---------------

**Symptôme** : La requête expire

**Solution** :

1. Augmenter le délai d'attente :

   ::

    rag.llm.gemini.timeout=120000

2. Envisager l'utilisation du modèle Flash (plus rapide)

Configuration de débogage
--------------------------

Pour investiguer les problèmes, ajustez le niveau de journalisation de |Fess| pour afficher des journaux détaillés liés à Gemini.

``app/WEB-INF/classes/log4j2.xml`` :

::

    <Logger name="org.codelibs.fess.llm.gemini" level="DEBUG"/>

Notes de sécurité
==================

Lors de l'utilisation de l'API Google AI, faites attention aux points de sécurité suivants.

1. **Confidentialité des données** : Le contenu des résultats de recherche est envoyé aux serveurs Google
2. **Gestion des clés API** : La fuite de clés peut entraîner une utilisation non autorisée
3. **Conformité** : Si les données contiennent des informations confidentielles, vérifiez les politiques de votre organisation
4. **Conditions d'utilisation** : Respectez les conditions d'utilisation et la Politique d'utilisation acceptable de Google

Informations de référence
==========================

- `Google AI for Developers <https://ai.google.dev/>`__
- `Google AI Studio <https://aistudio.google.com/>`__
- `Gemini API Documentation <https://ai.google.dev/docs>`__
- `Google AI Pricing <https://ai.google.dev/pricing>`__
- :doc:`llm-overview` - Aperçu de l'intégration LLM
- :doc:`rag-chat` - Détails de la fonctionnalité de mode de recherche IA
- :doc:`rank-fusion` - Recherche hybride : combiner recherche par mots-clés et recherche sémantique (vectorielle)
- :doc:`../user/chat-search` - Utilisation du mode de recherche IA (guide utilisateur)
