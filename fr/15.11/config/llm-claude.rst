===================================================
Configuration Anthropic Claude (Recherche IA / RAG)
===================================================

Aperçu
======

Cette page explique comment configurer le plugin ``fess-llm-claude`` pour que |Fess| puisse utiliser Anthropic Claude pour le **mode de recherche IA (RAG : Retrieval-Augmented Generation)** et le :ref:`résumé IA <rag-summary>`. Le plugin appelle la Messages API d'Anthropic. Il ne fournit pas d'embeddings (recherche sémantique).

Modèles pris en charge
----------------------

Indiquez l'ID du modèle dans ``rag.llm.claude.model``. Par exemple :

- ``claude-haiku-5-5`` - par défaut
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   Consultez la liste des modèles d'Anthropic pour connaître les modèles disponibles. Un modèle autre que celui par défaut peut nécessiter un autre :ref:`réglage de réflexion <claude-thinking>`.

Prérequis
=========

Avant d'utiliser Claude, préparez les éléments suivants.

1. **Compte Anthropic** : créez un compte sur la `Claude Developer Platform <https://platform.claude.com/>`__
2. **Clé API** : créez une clé comme décrit dans `Get your API key <https://platform.claude.com/docs/en/get-api-key>`__

.. warning::
   La clé API est une information confidentielle. Ne la placez pas sous gestion de versions et conservez-la en lieu sûr.

Installation du plugin
======================

L'intégration de Claude est fournie sous forme de plugin.

1. Téléchargez ``fess-llm-claude-15.11.0.jar``
2. Placez le fichier JAR dans le répertoire ``app/WEB-INF/plugin/`` de |Fess|::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. Redémarrez |Fess|

.. note::
   La version du plugin doit correspondre à celle de |Fess|.

Configuration de base
=====================

``system.properties`` (également réglable dans Administration > Système > Général):

::

    # Choisir Claude comme fournisseur LLM
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # Activer le mode de recherche IA
    rag.chat.enabled=true

    # Clé API Claude
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # Modèle à utiliser
    rag.llm.claude.model=claude-haiku-5-5

Éléments de configuration
=========================

Tous les paramètres sauf ``rag.llm.name`` se définissent dans ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propriété
     - Description
     - Défaut
   * - ``rag.llm.claude.api.key``
     - Clé API Claude (obligatoire)
     - ``""``
   * - ``rag.llm.claude.api.url``
     - URL de base de l'API (``/v1/messages``, etc. y sont ajoutés)
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - ID du modèle à utiliser
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - Délai d'attente de la requête (millisecondes)
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - Valeur de l'en-tête ``anthropic-version``. Avec ``2026-10-21`` ou une date ultérieure, l'API n'accepte pas ``temperature`` : ne définissez pas ``temperature``
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - Valeur utilisée pour une requête sans nombre maximal de tokens
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - Valeur de ``thinking.type`` (voir :ref:`claude-thinking`)
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - Nombre maximal de tentatives de la requête HTTP (la première comprise)
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - Délai de base du backoff exponentiel (millisecondes)
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - Intervalle de vérification de disponibilité (secondes)
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - Nombre maximal de requêtes simultanées
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - Délai d'attente d'une place de requête simultanée (millisecondes)
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - Nombre maximal de documents pertinents lors de l'évaluation
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - Nombre maximal de caractères de la description d'un document lors de l'évaluation
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - Nombre maximal de caractères de l'historique de conversation
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - Nombre maximal de caractères d'un message de l'assistant
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - Nombre maximal de caractères d'un résumé de l'assistant
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - Nombre maximal de messages d'historique pour la détection d'intention
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - Nombre maximal de caractères d'historique pour la détection d'intention
     - ``5000``

Configuration par type de prompt
================================

Les valeurs suivantes peuvent être définies pour chaque type de prompt dans ``fess_config.properties``.

- ``rag.llm.claude.{promptType}.temperature`` - Envoyé seulement s'il est défini. Les modèles Claude actuels rejettent les valeurs autres que celle par défaut ; ne le définissez donc pas en temps normal
- ``rag.llm.claude.{promptType}.max.tokens`` - Nombre maximal de tokens
- ``rag.llm.claude.{promptType}.context.max.chars`` - Nombre maximal de caractères du contexte (par défaut : ``16000`` pour ``answer`` et ``summary``, ``10000`` pour les autres)

Les valeurs par défaut de ``max.tokens`` sont les suivantes.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Type de prompt
     - Max Tokens
   * - ``evaluation``, ``queryregeneration``
     - 256
   * - ``intent``, ``unclear``, ``noresults``, ``docnotfound``
     - 512
   * - ``direct``, ``faq``
     - 2048
   * - ``summary``, ``searchsummary``
     - 4096
   * - ``answer``
     - 8192

``searchsummary`` est utilisé par le :ref:`résumé IA <rag-summary>`. Le nombre maximal de tokens du résumé IA est plafonné par ``rag.summary.max.tokens`` de |Fess| (``2048`` par défaut).

.. _claude-thinking:

Réglages de réflexion
=====================

Les modèles Claude récents réfléchissent par défaut, et les tokens de réflexion comptent dans le nombre maximal de tokens. Par défaut, le plugin envoie ``thinking: {"type": "disabled"}``. Un modèle qui n'accepte pas ``disabled`` renvoie HTTP 400 : adaptez la valeur au modèle. La valeur s'applique à tous les types de prompt.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Modèle
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` (par défaut)
   * - ``claude-sonnet-5-5``
     - ``between_tools`` (désactive la réflexion ; seul ce modèle accepte cette valeur)
   * - ``claude-sonnet-5-6``, ``claude-opus-5-6``, ``claude-opus-5-5``, ``claude-fable-5-2`` et les autres modèles qui n'acceptent pas ``disabled``
     - ``adaptive``, ou vide (aucun champ ``thinking`` n'est envoyé)

Quand le modèle réfléchit, augmentez ``{promptType}.max.tokens`` (et ``rag.summary.max.tokens`` pour le résumé IA) afin que les réponses ne soient pas tronquées. Le contenu de la réflexion n'est pas montré aux utilisateurs.

Comportement de réessai
=======================

Les réponses ``429``, ``500``, ``502``, ``503``, ``504`` ou ``529`` font l'objet de nouvelles tentatives avec un backoff exponentiel (avec gigue), jusqu'à ``rag.llm.claude.retry.max`` tentatives, la première comprise. Un en-tête ``Retry-After`` (secondes) est prioritaire (60 secondes au maximum). Les erreurs de connexion et les délais dépassés ne sont pas réessayés. En streaming, seuls les échecs survenant avant le début du corps de la réponse le sont.

Configuration via options JVM
=============================

Il est recommandé de définir la clé API avec la variable d'environnement ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` plutôt que dans un fichier. Pour la formation des noms de variables d'environnement, voir :ref:`config-env-override`.

Environnement Docker
--------------------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

Il n'existe pas de fichier overlay Compose pour Claude : ajoutez les paramètres ci-dessus à votre ``compose.yaml``. ``-Dfess.system.rag.llm.name=claude`` est la valeur par défaut au premier démarrage, tant qu'aucune valeur n'a été enregistrée. Elle peut ensuite aussi être modifiée dans Administration > Système > Général.

Environnement systemd
---------------------

Ajoutez les lignes suivantes à ``/etc/sysconfig/fess`` (ou ``/etc/default/fess``). Écrivez la ligne de la clé API sans ``export``.

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

Utilisation via un proxy HTTP
=============================

Le client Claude utilise les paramètres de proxy HTTP de |Fess| (``http.proxy.host``, ``http.proxy.port``, ``http.proxy.username``, ``http.proxy.password``). Dans un environnement Docker, indiquez-les dans ``FESS_JAVA_OPTS`` comme suit::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

Dépannage
=========

Le mode de recherche IA n'est pas disponible
--------------------------------------------

Vérifiez les points suivants.

1. Le plugin ``fess-llm-claude`` est installé
2. ``rag.llm.name=claude`` est défini
3. ``rag.chat.enabled=true`` est défini
4. ``rag.llm.claude.api.key`` est défini

Erreurs de l'API
----------------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Erreur (statut HTTP)
     - À vérifier
   * - ``auth_error`` (401, 403)
     - La clé API est correcte et valide
   * - ``model_not_found`` (404)
     - L'ID du modèle dans ``rag.llm.claude.model``
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` convient au modèle et ``temperature`` n'est pas défini
   * - ``rate_limit`` (429)
     - Diminuez ``rag.llm.claude.max.concurrent.requests``
   * - ``timeout``
     - Augmentez ``rag.llm.claude.timeout``

Consultez ``[LLM:CLAUDE] API error.`` dans le journal pour les détails.

Les réponses sont tronquées
---------------------------

Si le journal affiche ``[LLM:CLAUDE] Stream finished abnormally`` ou ``Chat finished abnormally`` avec ``stopReason=max_tokens``, augmentez ``{promptType}.max.tokens`` pour ce type de prompt.

Configuration de débogage
-------------------------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

Notes de sécurité
=================

1. **Confidentialité des données** : les questions, l'historique de conversation et le contenu des résultats de recherche sont envoyés aux serveurs d'Anthropic
2. **Gestion de la clé API** : la fuite d'une clé permet son utilisation frauduleuse
3. **Conformité** : si les données sont confidentielles, vérifiez la politique de votre organisation

Informations de référence
=========================

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - Vue d'ensemble de l'intégration LLM
- :doc:`rag-chat` - Le mode de recherche IA en détail
- :doc:`../user/chat-search` - Utiliser le mode de recherche IA
