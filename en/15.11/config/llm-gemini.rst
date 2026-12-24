===============================================
Google Gemini Configuration (AI Search / RAG)
===============================================

Overview
========

This page explains how to configure the ``fess-llm-gemini`` plugin so |Fess| can use Google Gemini for its **AI search mode (RAG: Retrieval-Augmented Generation)** — answering natural-language questions from your enterprise search index with cited sources. |Fess| calls the Google AI API (Generative Language API) to run RAG over your crawled documents with Gemini models. With ADC authentication, it calls Vertex AI instead (see :ref:`gemini-vertex-adc`).

Google Gemini is a state-of-the-art Large Language Model (LLM) provided by Google.
|Fess| can use the Google AI API (Generative Language API) to implement AI search mode functionality with Gemini models.

Using Gemini enables high-quality response generation leveraging Google's latest AI technology.

Key Features
------------

- **Multimodal Support**: Can process not only text but also images
- **Long Context**: Long context window capable of processing large amounts of documents at once
- **Cost Efficiency**: Flash models are fast and low-cost
- **Google Integration**: Easy integration with Google Cloud services

Supported Models
----------------

Main models available with Gemini:

- ``gemini-3.5-flash-lite`` - Lightweight, low-cost fast model (default)
- ``gemini-3-flash-preview`` - Standard Flash model
- ``gemini-3.1-pro`` / ``gemini-3-pro`` - High reasoning models
- ``gemini-2.5-flash`` - Stable fast model
- ``gemini-2.5-pro`` - Stable high reasoning model

.. note::
   For the latest information on available models, see `Google AI for Developers <https://ai.google.dev/models/gemini>`__.

Prerequisites
=============

Before using Gemini, prepare the following.

1. **Google Account**: A Google account is required
2. **Google AI Studio Access**: Access `https://aistudio.google.com/ <https://aistudio.google.com/>`__
3. **API Key**: Generate an API key in Google AI Studio

Instead of using an API key, you can also authenticate with ADC and use Vertex AI (see :ref:`gemini-vertex-adc`).

Obtaining an API Key
--------------------

1. Access `Google AI Studio <https://aistudio.google.com/>`__
2. Click "Get API key"
3. Select "Create API key"
4. Select an existing project or create a new one
5. Securely save the generated API key

.. warning::
   API keys are confidential information. Please note the following:

   - Do not commit to version control systems
   - Do not output to logs
   - Manage using environment variables or secure configuration files

Plugin Installation
===================

Gemini integration is provided as the ``fess-llm-gemini`` plugin.
To use Gemini, you must install the plugin.

1. Download `fess-llm-gemini-15.11.0.jar`
2. Place it in the ``app/WEB-INF/plugin/`` directory of |Fess|
3. Restart |Fess|

::

    # Example of placing the plugin
    cp fess-llm-gemini-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

.. note::
   The plugin version should match the version of |Fess|.

Basic Configuration
===================

The LLM provider (``rag.llm.name``) is selected from the administration screen or in ``system.properties``, while enabling AI search mode functionality and Gemini-specific settings are done in ``fess_config.properties``.

fess_config.properties Settings
--------------------------------

Add the AI search mode enable setting to ``app/WEB-INF/classes/fess_config.properties``.

::

    # Enable AI search mode functionality
    rag.chat.enabled=true

LLM Provider Settings
---------------------

The LLM provider name (``rag.llm.name``) is configured from the administration screen (Administration > System > General) or in ``system.properties``. Gemini-specific settings are specified in ``fess_config.properties``.

Minimal Configuration
~~~~~~~~~~~~~~~~~~~~~

``system.properties`` (also configurable from Administration > System > General):

::

    # Set LLM provider to Gemini
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    # Enable AI search mode functionality
    rag.chat.enabled=true

    # Gemini API key
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # Model to use
    rag.llm.gemini.model=gemini-3.5-flash-lite

Recommended Configuration (Production)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``system.properties`` (also configurable from Administration > System > General):

::

    # Set LLM provider to Gemini
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    # Enable AI search mode functionality
    rag.chat.enabled=true

    # Gemini API key
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # Model setting (use fast model)
    rag.llm.gemini.model=gemini-3-flash-preview

    # API endpoint (usually no change needed)
    rag.llm.gemini.api.url=https://generativelanguage.googleapis.com/v1beta

    # Timeout setting
    rag.llm.gemini.timeout=60000

Configuration Options
=====================

All configuration options available for the Gemini client. All settings except ``rag.llm.name`` are configured in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``rag.llm.gemini.api.key``
     - Google AI API key (must be set to use the Gemini API)
     - ``""``
   * - ``rag.llm.gemini.model``
     - Model name to use
     - ``gemini-3.5-flash-lite``
   * - ``rag.llm.gemini.api.url``
     - API base URL (with ``auth.type=api_key``)
     - ``https://generativelanguage.googleapis.com/v1beta``
   * - ``rag.llm.gemini.auth.type``
     - Authentication mode: ``api_key`` (Gemini API) or ``adc`` (Vertex AI)
     - ``api_key``
   * - ``rag.llm.gemini.vertex.project``
     - Google Cloud project for ``adc``
     - ``""``
   * - ``rag.llm.gemini.vertex.location``
     - Vertex AI location for ``adc``
     - ``global``
   * - ``rag.llm.gemini.vertex.api.url``
     - Base URL for ``adc``, including the API version. Derived from the location when blank
     - ``""``
   * - ``rag.llm.gemini.adc.credentials.file``
     - Path of the credentials file for ``adc``
     - ``""``
   * - ``rag.llm.gemini.timeout``
     - Request timeout (in milliseconds)
     - ``60000``
   * - ``rag.llm.gemini.availability.check.interval``
     - Availability check interval (in seconds)
     - ``60``
   * - ``rag.llm.gemini.max.concurrent.requests``
     - Maximum number of concurrent requests
     - ``5``
   * - ``rag.llm.gemini.chat.evaluation.max.relevant.docs``
     - Maximum number of relevant documents during evaluation
     - ``3``
   * - ``rag.llm.gemini.chat.evaluation.description.max.chars``
     - Maximum characters for document description during evaluation
     - ``500``
   * - ``rag.llm.gemini.concurrency.wait.timeout``
     - Concurrent request wait timeout (milliseconds)
     - ``30000``
   * - ``rag.llm.gemini.history.max.chars``
     - Maximum characters for chat history
     - ``10000``
   * - ``rag.llm.gemini.intent.history.max.messages``
     - Maximum history messages for intent determination
     - ``10``
   * - ``rag.llm.gemini.intent.history.max.chars``
     - Maximum history characters for intent determination
     - ``5000``
   * - ``rag.llm.gemini.history.assistant.max.chars``
     - Maximum characters for assistant history
     - ``1000``
   * - ``rag.llm.gemini.history.assistant.summary.max.chars``
     - Maximum characters for assistant summary history
     - ``1000``
   * - ``rag.llm.gemini.retry.max``
     - Maximum number of HTTP attempts, including the first (on ``429`` and ``5xx`` errors)
     - ``10``
   * - ``rag.llm.gemini.retry.base.delay.ms``
     - Base delay for exponential backoff (in milliseconds)
     - ``2000``
   * - ``rag.llm.gemini.retry.max.delay.ms``
     - Upper bound of one retry wait (in milliseconds). A zero, negative or non-numeric value is read as the default
     - ``60000``

Authentication
==============

``rag.llm.gemini.auth.type`` selects the authentication mode. ``api_key`` (default) calls the Gemini API with an API key, and ``adc`` calls Vertex AI with Application Default Credentials (see :ref:`gemini-vertex-adc`). Any other value is reported with a warning and treated as ``api_key``.

The API key is sent in the ``x-goog-api-key`` HTTP request header (Google's recommended method).
It is no longer appended to the URL as a ``?key=...`` query parameter, so the API key will not appear in access logs.

Retry Behavior
==============

Requests to the Gemini API are automatically retried on the following HTTP status codes:

- ``429`` Resource Exhausted (quota exceeded / rate limit)
- ``500`` Internal Server Error
- ``503`` Service Unavailable
- ``504`` Gateway Timeout

Retries wait using exponential backoff (base ``rag.llm.gemini.retry.base.delay.ms`` milliseconds, up to ``rag.llm.gemini.retry.max`` attempts, with a jitter of +/-20%).
One wait never exceeds ``rag.llm.gemini.retry.max.delay.ms`` (default ``60000`` milliseconds, 60 seconds). The Gemini client does not read the ``Retry-After`` header.
For streaming requests, only the initial connection is eligible for retry; any error that occurs after the response body has started streaming is propagated immediately.

.. note::
   With the default settings (10 attempts, 2-second base, at most 60 seconds per wait), the waits of one model call add up to ``2 + 4 + 8 + 16 + 32 + 4 x 60 = 302 seconds (about 5 minutes)`` for the 9 retries, jitter not included. Up to 15.10.0 a wait had no upper bound, and the same settings added up to ``1022 seconds (about 17 minutes)``. These are waits only; each attempt also takes up to ``rag.llm.gemini.timeout``. One question in AI mode makes several model calls in sequence (intent analysis, evaluation and answer generation), and each call has its own waits. If you need tighter latency control, lower ``rag.llm.gemini.retry.max`` or ``rag.llm.gemini.retry.max.delay.ms``.

Per-Prompt-Type Settings
========================

In |Fess|, LLM parameters can be configured in detail per prompt type.
Configure per-prompt-type settings in ``fess_config.properties``.

Configuration Format
--------------------

::

    rag.llm.gemini.{promptType}.temperature
    rag.llm.gemini.{promptType}.max.tokens
    rag.llm.gemini.{promptType}.thinking.budget
    rag.llm.gemini.{promptType}.context.max.chars

Available Prompt Types
----------------------

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Prompt Type
     - Description
   * - ``intent``
     - Prompt for determining user intent
   * - ``evaluation``
     - Prompt for evaluating document relevance
   * - ``unclear``
     - Prompt for when the question is unclear
   * - ``noresults``
     - Prompt for when no results are found
   * - ``docnotfound``
     - Prompt for when documents are not found
   * - ``answer``
     - Answer generation prompt
   * - ``summary``
     - Summary generation prompt
   * - ``searchsummary``
     - AI summary (see :ref:`rag-summary`)
   * - ``faq``
     - FAQ generation prompt
   * - ``direct``
     - Direct response prompt
   * - ``queryregeneration``
     - Query regeneration prompt

Prompt Type Default Values
--------------------------

Default values for each prompt type. These values are used when not explicitly configured.

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20

   * - Prompt Type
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

Configuration Examples
----------------------

::

    # Temperature setting for answer generation
    rag.llm.gemini.answer.temperature=0.7

    # Maximum tokens for summary generation
    rag.llm.gemini.summary.max.tokens=2048

    # Maximum context characters for answer generation
    rag.llm.gemini.answer.context.max.chars=16000

    # Maximum context characters for summary generation
    rag.llm.gemini.summary.context.max.chars=16000

    # Maximum context characters for FAQ generation
    rag.llm.gemini.faq.context.max.chars=10000

.. note::
   The default value of ``context.max.chars`` varies by prompt type.
   ``answer`` and ``summary`` are 16000, ``faq`` is 10000, and other prompt types are 10000.

Thinking Model Support
======================

Gemini supports thinking models. Using a thinking model, the model executes an internal reasoning process before generating a response, enabling more accurate answers.

The thinking budget is configured per prompt type in ``fess_config.properties``. At request time, |Fess| automatically converts the integer value (token count) of ``rag.llm.gemini.{promptType}.thinking.budget`` into the appropriate API field for the resolved model generation.

::

    # Thinking budget for answer generation
    rag.llm.gemini.answer.thinking.budget=1024

    # Thinking budget for summary generation
    rag.llm.gemini.summary.thinking.budget=1024

Mapping by Model Generation
----------------------------

- **Gemini 2.x** (e.g. ``gemini-2.5-flash``): the configured integer is sent as-is in ``thinkingConfig.thinkingBudget``. Setting ``0`` disables thinking entirely.
- **Gemini 3.x** (e.g. ``gemini-3.1-flash-lite-preview``): the integer is bucketed into one of the ``thinkingConfig.thinkingLevel`` enum values (``MINIMAL`` / ``LOW`` / ``MEDIUM`` / ``HIGH``).

The bucket mapping for Gemini 3.x is as follows:

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - Budget value
     - thinkingLevel
     - Notes
   * - ``<=0``
     - ``MINIMAL`` or ``LOW``
     - ``MINIMAL`` on Flash / Flash-Lite models, ``LOW`` on Pro-class models that do not support ``MINIMAL`` (``gemini-3-pro`` / ``gemini-3.1-pro``)
   * - ``<=4096``
     - ``MEDIUM``
     -
   * - ``>4096``
     - ``HIGH``
     -

.. note::
   Gemini 3.x always consumes some thinking tokens regardless of the bucket (``thinkingLevel=MINIMAL`` may still consume several hundred tokens).
   For this reason, |Fess| automatically adds extra headroom (1024 tokens) on top of the default ``maxOutputTokens`` when a Gemini 3.x model is in use, to prevent answer truncation due to ``finishReason=MAX_TOKENS``.
   With Gemini 2.x, ``thinkingBudget=0`` disables thinking entirely, so no headroom is added.

.. note::
   Setting a large thinking budget may increase response time.
   Set an appropriate value based on your use case.

Configuration via JVM Options
==============================

For security reasons, it is recommended to configure the API key by the ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` environment variable rather than in configuration files. If it is passed as the ``-Dfess.config.rag.llm.gemini.api.key`` JVM option, the value is shown in the process list (``ps`` and ``docker top``) and a warning is written at startup. See :ref:`config-env-override` for how the variable is named.

Docker Environment
------------------

The official |Fess| `docker-fess <https://github.com/codelibs/docker-fess>`__ repository ships a Gemini overlay (``compose-gemini.yaml``). The minimum steps are:

::

    export GEMINI_API_KEY="AIzaSy..."
    docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-gemini.yaml up -d

``compose-gemini.yaml`` rewritten to pass the API key by an environment variable (use as a reference if you build your own equivalent):

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-gemini:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.gemini.model=${GEMINI_MODEL:-gemini-3.1-flash-lite-preview} -Dfess.system.rag.llm.name=gemini"
          - "FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=${GEMINI_API_KEY:-}"

Key points:

- ``FESS_PLUGINS=fess-llm-gemini:15.11.0`` makes ``run.sh`` automatically download and install the plugin JAR into ``app/WEB-INF/plugin/``
- ``-Dfess.config.rag.chat.enabled=true`` enables AI search mode
- The ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` environment variable sets the API key; ``-Dfess.config.rag.llm.gemini.model=...`` selects the model
- ``-Dfess.system.rag.llm.name=gemini`` acts as the initial default when no value has yet been persisted in OpenSearch on first startup. After startup, you can also change it from Administration > System > General (LLM section)

If outbound Internet access goes through a proxy, configure |Fess|'s ``http.proxy.*`` settings via ``FESS_JAVA_OPTS`` (see "Using HTTP Proxy" below).

systemd Environment
-------------------

Append to ``/etc/sysconfig/fess`` (or ``/etc/default/fess``). Write the API key line without ``export`` (see :ref:`config-env-override` for the SysV init script and other notes):

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=gemini"
    FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=AIzaSy...

Using HTTP Proxy
================

The Gemini client shares the |Fess|-wide HTTP proxy configuration. Configure the following properties in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``http.proxy.host``
     - Proxy hostname (an empty string disables the proxy)
     - ``""``
   * - ``http.proxy.port``
     - Proxy port number
     - ``8080``
   * - ``http.proxy.username``
     - Username for proxy authentication (optional; enables Basic auth when set)
     - ``""``
   * - ``http.proxy.password``
     - Password for proxy authentication
     - ``""``

In Docker environments, specify them via ``FESS_JAVA_OPTS`` like so::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

.. note::
   This configuration also affects |Fess|-wide HTTP access (such as the crawler).
   The legacy Java system properties (``-Dhttps.proxyHost`` and friends) are not consulted by the Gemini client.

.. _gemini-vertex-adc:

Using Vertex AI with ADC Authentication
=======================================

When your organization's policy does not allow API keys, for example, set ``rag.llm.gemini.auth.type=adc`` to authenticate with Application Default Credentials (ADC) and call Gemini on Vertex AI. Prompts, thinking settings and streaming work as with an API key.

.. note::
   This feature follows Google's documentation, but it has not been verified against the live Google Cloud service.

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

Credentials
-----------

Credentials are looked up in the following order, and the first one found is used.

1. The file named by ``rag.llm.gemini.adc.credentials.file``
2. The file named by the ``GOOGLE_APPLICATION_CREDENTIALS`` environment variable
3. The file created by ``gcloud auth application-default login`` (for the OS user that runs |Fess|)
4. The metadata server (the service account attached on Compute Engine, GKE or Cloud Run)

``service_account`` and ``authorized_user`` files are supported. ``external_account`` (Workload Identity Federation) and ``impersonated_service_account`` are not. A file that is named but missing or unusable is an error; the next source is not tried. With Docker, mount the file read-only and set ``GOOGLE_APPLICATION_CREDENTIALS`` to its path inside the container.

The project is taken from ``rag.llm.gemini.vertex.project``, then the ``GOOGLE_CLOUD_PROJECT`` environment variable, then the credentials. The location is taken from ``rag.llm.gemini.vertex.location``, then the ``GOOGLE_CLOUD_LOCATION`` environment variable, and is ``global`` if neither is set.

Setup on Google Cloud
---------------------

- Enable the Vertex AI API (``aiplatform.googleapis.com``) in the project
- Grant the Vertex AI User role (``roles/aiplatform.user``) to the account used for authentication
- If the credentials file has a ``quota_project_id``, the account also needs ``serviceusage.services.use`` on that project

Behavior
--------

- The endpoint host is ``aiplatform.googleapis.com`` for the ``global`` location, ``aiplatform.<location>.rep.googleapis.com`` for ``us`` and ``eu``, and ``<location>-aiplatform.googleapis.com`` otherwise. Check that the model you use is served in that location
- The availability check calls neither Vertex AI nor the token endpoint. It checks that a credential source, a project and a location are present, asking the metadata server when there is no credentials file. Wrong credentials or missing permissions show up as ``auth_error`` on the first request
- ``auth.type`` does not apply to content chunk embedding, which needs an API key

Model Selection Guide
=====================

Guidelines for selecting models based on intended use.

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - Model
     - Speed
     - Quality
     - Use Case
   * - ``gemini-3.5-flash-lite``
     - Fast
     - High
     - Lightweight, low cost (default; supports ``thinkingLevel=MINIMAL``)
   * - ``gemini-3-flash-preview``
     - Fast
     - Highest
     - General use (supports ``thinkingLevel=MINIMAL``)
   * - ``gemini-3.1-pro`` / ``gemini-3-pro``
     - Medium
     - Highest
     - Complex reasoning (does not support ``MINIMAL``; minimum is ``LOW``)
   * - ``gemini-2.5-flash``
     - Fast
     - High
     - Stable version, cost-focused
   * - ``gemini-2.5-pro``
     - Medium
     - High
     - Stable version, long context

Context Window
--------------

Gemini models support very long context windows:

- **Gemini 3 Flash / 2.5 Flash**: Up to 1 million tokens
- **Gemini 3.1 Pro / 2.5 Pro**: Up to 1 million tokens (3.1 Pro) / 2 million tokens (2.5 Pro)

You can leverage this feature to include more search results in the context.

::

    # Include more documents in context (configure in fess_config.properties)
    rag.llm.gemini.answer.context.max.chars=20000

Cost Reference
--------------

Google AI API is billed based on usage (free tier available).

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Model
     - Input (per 1M characters)
     - Output (per 1M characters)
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
   For the latest pricing and free tier information, see `Google AI Pricing <https://ai.google.dev/pricing>`__.

Concurrency Control
===================

In |Fess|, the number of concurrent requests to Gemini can be controlled.
Configure the following property in ``fess_config.properties``.

::

    # Maximum concurrent requests (default: 5)
    rag.llm.gemini.max.concurrent.requests=5

This setting prevents excessive requests to the Google AI API and helps avoid rate limit errors.

Free Tier Limits (Reference)
-----------------------------

Google AI API has a free tier with the following limits:

- Requests/minute: 15 RPM
- Tokens/minute: 1 million TPM
- Requests/day: 1,500 RPD

When using the free tier, it is recommended to set ``rag.llm.gemini.max.concurrent.requests`` to a lower value.

Troubleshooting
===============

Authentication Errors
---------------------

**Symptom**: API key-related errors occur

**Check the following**:

1. Verify API key is correctly configured
2. Verify API key is valid in Google AI Studio
3. Verify API key has necessary permissions
4. Verify the API is enabled for the project
5. With ``auth.type=adc``, verify the credentials, the IAM role and ``vertex.project`` (the log shows ``[LLM:GEMINI] Could not obtain a Google access token.``)

Rate Limit Errors
-----------------

**Symptom**: "429 Resource has been exhausted" error occurs

**Solutions**:

1. Reduce the number of concurrent requests in ``fess_config.properties``::

    rag.llm.gemini.max.concurrent.requests=3

2. Wait a few minutes before retrying
3. Request quota increase if necessary

Region Restrictions
-------------------

**Symptom**: Service unavailable error

**Check the following**:

Google AI API is only available in certain regions. Please check
Google's documentation for supported regions.

Timeout
-------

**Symptom**: Requests time out

**Solutions**:

1. Extend timeout duration::

    rag.llm.gemini.timeout=120000

2. Consider using Flash models (faster)

Debug Settings
--------------

When investigating issues, adjust |Fess| log levels to output detailed Gemini-related logs.

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.gemini" level="DEBUG"/>

Security Notes
==============

When using Google AI API, please note the following security considerations.

1. **Data Privacy**: Search result contents are sent to Google servers
2. **API Key Management**: Key leakage can lead to unauthorized use
3. **Compliance**: If handling confidential data, verify your organization's policies
4. **Terms of Service**: Comply with Google's Terms of Service and Acceptable Use Policy

References
==========

- `Google AI for Developers <https://ai.google.dev/>`__
- `Google AI Studio <https://aistudio.google.com/>`__
- `Gemini API Documentation <https://ai.google.dev/docs>`__
- `Google AI Pricing <https://ai.google.dev/pricing>`__
- :doc:`llm-overview` - LLM Integration Overview
- :doc:`rag-chat` - AI Search Mode Details
- :doc:`rank-fusion` - Hybrid search: combine keyword and semantic (vector) search
- :doc:`../user/chat-search` - Using AI search mode (end-user guide)
