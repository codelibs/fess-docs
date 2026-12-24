================================================
Anthropic Claude Configuration (AI Search / RAG)
================================================

Overview
========

This page explains how to configure the ``fess-llm-claude`` plugin so |Fess| can use Anthropic Claude for its **AI search mode (RAG: Retrieval-Augmented Generation)** and :ref:`AI summary <rag-summary>`. The plugin calls Anthropic's Messages API. It does not provide embeddings (semantic search).

Supported Models
----------------

Specify the model ID in ``rag.llm.claude.model``. For example:

- ``claude-haiku-5-5`` - default
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   Check Anthropic's model list for the available models. A model other than the default may need a different :ref:`thinking setting <claude-thinking>`.

Prerequisites
=============

Before using Claude, prepare the following.

1. **Anthropic account**: Create an account on the `Claude Developer Platform <https://platform.claude.com/>`__
2. **API key**: Create a key as described in `Get your API key <https://platform.claude.com/docs/en/get-api-key>`__

.. warning::
   The API key is confidential. Do not commit it to version control, and store it securely.

Plugin Installation
===================

The Claude integration is provided as a plugin.

1. Download ``fess-llm-claude-15.11.0.jar``
2. Place the JAR file in the ``app/WEB-INF/plugin/`` directory of |Fess|::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. Restart |Fess|

.. note::
   The plugin version should match your |Fess| version.

Basic Configuration
===================

``system.properties`` (also configurable under Administration > System > General):

::

    # Set the LLM provider to Claude
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # Enable AI search mode
    rag.chat.enabled=true

    # Claude API key
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # Model to use
    rag.llm.claude.model=claude-haiku-5-5

Configuration Options
=====================

All settings except ``rag.llm.name`` are set in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``rag.llm.claude.api.key``
     - Claude API key (required)
     - ``""``
   * - ``rag.llm.claude.api.url``
     - API base URL (``/v1/messages`` and so on are appended)
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - Model ID to use
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - Request timeout (milliseconds)
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - Value of the ``anthropic-version`` header. With ``2026-10-21`` or later the API does not accept ``temperature``, so do not set ``temperature``
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - Value used for a request that has no maximum number of tokens
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - Value of ``thinking.type`` (see :ref:`claude-thinking`)
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - Maximum number of HTTP request attempts (including the first)
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - Base delay of the exponential backoff (milliseconds)
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - Availability check interval (seconds)
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - Maximum number of concurrent requests
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - Timeout for waiting for a concurrent request slot (milliseconds)
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - Maximum number of relevant documents at evaluation
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - Maximum characters of a document description at evaluation
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - Maximum characters of the conversation history
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - Maximum characters of an assistant message
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - Maximum characters of an assistant summary
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - Maximum history messages for intent detection
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - Maximum history characters for intent detection
     - ``5000``

Per-Prompt-Type Settings
========================

The following can be set for each prompt type in ``fess_config.properties``.

- ``rag.llm.claude.{promptType}.temperature`` - Sent only when set. Current Claude models reject non-default values, so normally leave it unset
- ``rag.llm.claude.{promptType}.max.tokens`` - Maximum number of tokens
- ``rag.llm.claude.{promptType}.context.max.chars`` - Maximum characters of the context (default: ``16000`` for ``answer`` and ``summary``, ``10000`` for the others)

The default values of ``max.tokens`` are as follows.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Prompt type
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

``searchsummary`` is used by :ref:`AI summary <rag-summary>`. The maximum number of tokens of AI summary is capped by ``rag.summary.max.tokens`` of |Fess| (``2048`` by default).

.. _claude-thinking:

Thinking Settings
=================

Recent Claude models think by default, and thinking tokens count against the maximum number of tokens. By default, the plugin sends ``thinking: {"type": "disabled"}``. A model that does not accept ``disabled`` returns HTTP 400, so set the value to match the model. The value applies to all prompt types.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Model
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` (default)
   * - ``claude-sonnet-5-5``
     - ``between_tools`` (turns thinking off; only this model accepts it)
   * - ``claude-sonnet-5-6``, ``claude-opus-5-6``, ``claude-opus-5-5``, ``claude-fable-5-2`` and other models that do not accept ``disabled``
     - ``adaptive``, or empty (no ``thinking`` field is sent)

When the model thinks, raise ``{promptType}.max.tokens`` (and ``rag.summary.max.tokens`` for AI summary) so that answers are not cut off. Thinking content is not shown to users.

Retry Behavior
==============

Responses with ``429``, ``500``, ``502``, ``503``, ``504`` or ``529`` are retried with exponential backoff (with jitter), up to ``rag.llm.claude.retry.max`` attempts including the first. A ``Retry-After`` header (seconds) takes precedence (60 seconds at most). Connection errors and timeouts are not retried. For streaming, only failures before the response body starts are retried.

Configuration via JVM Options
=============================

We recommend setting the API key with the ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` environment variable rather than in a file. For how environment variable names are formed, see :ref:`config-env-override`.

Docker Environment
------------------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

There is no Compose overlay file for Claude, so add the settings above to your ``compose.yaml``. ``-Dfess.system.rag.llm.name=claude`` is the default used on the first start, before a value has been saved. After that you can also change it under Administration > System > General.

systemd Environment
-------------------

Add the following to ``/etc/sysconfig/fess`` (or ``/etc/default/fess``). Write the API key line without ``export``.

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

Using HTTP Proxy
================

The Claude client uses the |Fess|-wide HTTP proxy settings (``http.proxy.host``, ``http.proxy.port``, ``http.proxy.username``, ``http.proxy.password``). In Docker environments, specify them in ``FESS_JAVA_OPTS`` as follows::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

Troubleshooting
===============

AI Search Mode Is Not Available
-------------------------------

Check the following.

1. The ``fess-llm-claude`` plugin is installed
2. ``rag.llm.name=claude`` is set
3. ``rag.chat.enabled=true`` is set
4. ``rag.llm.claude.api.key`` is set

API Errors
----------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Error (HTTP status)
     - What to check
   * - ``auth_error`` (401, 403)
     - The API key is correct and valid
   * - ``model_not_found`` (404)
     - The model ID in ``rag.llm.claude.model``
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` suits the model, and ``temperature`` is not set
   * - ``rate_limit`` (429)
     - Lower ``rag.llm.claude.max.concurrent.requests``
   * - ``timeout``
     - Raise ``rag.llm.claude.timeout``

See ``[LLM:CLAUDE] API error.`` in the log for details.

Answers Are Cut Off
-------------------

If the log shows ``[LLM:CLAUDE] Stream finished abnormally`` or ``Chat finished abnormally`` with ``stopReason=max_tokens``, raise ``{promptType}.max.tokens`` for that prompt type.

Debug Settings
--------------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

Security Notes
==============

1. **Data privacy**: Questions, conversation history and search result contents are sent to Anthropic's servers
2. **API key management**: A leaked key leads to unauthorized use
3. **Compliance**: If the data is confidential, check your organization's policy

References
==========

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - LLM integration overview
- :doc:`rag-chat` - AI search mode in detail
- :doc:`../user/chat-search` - How to use AI search mode
