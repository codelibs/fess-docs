==============================================
AI Search (RAG) and LLM Integration Overview
==============================================

.. note::

   This feature is experimental. It may change incompatibly or be removed in a future release (see :doc:`experimental-features`). If you notice any issue, please let us know on the forum or elsewhere.

Overview
========

|Fess| supports AI search mode (RAG: Retrieval-Augmented Generation) functionality powered by Large Language Models (LLM).
This feature allows users to retrieve information through conversational AI assistance based on search results, answering natural-language questions directly from your enterprise search index with cited sources.

LLM integration is provided as ``fess-llm-*`` plugins. Install the plugin corresponding to the LLM provider you wish to use.

AI search mode retrieves documents through the standard |Fess| search pipeline (rank fusion), not a separate vector index — by default this is keyword (BM25) search. Because it reuses that pipeline, if you enable the core-integrated semantic search (content chunking + vector search), its semantic searcher participates in rank fusion for all searches, including the retrieval step of AI search mode; no AI-search-specific configuration is required to make the semantic searcher participate. You can, however, tune the number of chunks passed to answer generation with ``content_chunker.chat.top_k``. See :doc:`rank-fusion` and :doc:`search-semantic`.

Supported Providers
===================

|Fess| supports the following LLM providers.

.. list-table::
   :header-rows: 1
   :widths: 20 20 30 30

   * - Provider
     - Configuration Value
     - Plugin
     - Description
   * - Ollama
     - ``ollama``
     - ``fess-llm-ollama``
     - An open-source LLM server that runs in local environments. Supports models such as Llama, Mistral, and Gemma. Default setting.
   * - OpenAI
     - ``openai``
     - ``fess-llm-openai``
     - OpenAI's cloud API. Enables use of models such as GPT-5.
   * - Google Gemini
     - ``gemini``
     - ``fess-llm-gemini``
     - Google's cloud API. Enables use of Gemini models.
   * - Amazon Bedrock
     - ``bedrock``
     - ``fess-llm-bedrock``
     - AWS's managed model service. Enables use of models such as Amazon Nova and Anthropic Claude.
   * - Anthropic Claude
     - ``claude``
     - ``fess-llm-claude``
     - Anthropic's cloud API. Enables use of Claude models.

Provider Comparison
--------------------

.. list-table::
   :header-rows: 1

   * - Provider (``rag.llm.name``)
     - Default model
     - Endpoint
     - Authentication
     - Data location
   * - Ollama (``ollama``)
     - ``gemma4:e4b``
     - ``http://localhost:11434``
     - None (local)
     - Local / self-hosted — questions and documents stay on your host
   * - OpenAI (``openai``)
     - ``gpt-6-luna``
     - ``https://api.openai.com/v1``
     - ``Authorization: Bearer`` (``rag.llm.openai.api.key``)
     - Cloud — the question and retrieved documents are sent to OpenAI
   * - Google Gemini (``gemini``)
     - ``gemini-3.5-flash-lite``
     - ``https://generativelanguage.googleapis.com/v1beta``
     - ``x-goog-api-key`` (``rag.llm.gemini.api.key``), or ADC for Vertex AI (``rag.llm.gemini.auth.type=adc``)
     - Cloud — the question and retrieved documents are sent to Google
   * - Amazon Bedrock (``bedrock``)
     - ``us.amazon.nova-2-lite-v1:0``
     - ``https://bedrock-runtime.<region>.amazonaws.com``
     - ``Authorization: Bearer`` (``rag.llm.bedrock.api.key``) or AWS SigV4 (AWS credentials)
     - Cloud — the question and retrieved documents are sent to Amazon Bedrock in the configured AWS region
   * - Anthropic Claude (``claude``)
     - ``claude-haiku-5-5``
     - ``https://api.anthropic.com``
     - ``x-api-key`` (``rag.llm.claude.api.key``)
     - Cloud — the question and retrieved documents are sent to Anthropic

.. note::

   The default value of ``rag.llm.name`` is ``ollama``. This value is used to determine the DI component name to load (``{rag.llm.name}LlmClient``).
   As a result, if you leave ``rag.llm.name`` at its default and install only a plugin other than ``fess-llm-ollama``, no LLM client will be active.
   In this case, a warning ``[LLM] LlmClient not found. componentName=ollamaLlmClient`` is logged, and AI search mode becomes unavailable.
   Be sure to set ``rag.llm.name`` to match the plugin you installed. Specify ``none`` to explicitly disable LLM integration.

Plugin Installation
===================

LLM functionality is provided as plugins. Install the ``fess-llm-{provider}`` plugin corresponding to the provider you want to use.

You can install it from the System > Plugin page in the administration screen. ``fess-llm-*`` plugins appear in the list of installable plugins.

To install manually, place the corresponding JAR file (for example, ``fess-llm-openai-15.11.0.jar`` for the OpenAI provider) in the following directory.

::

    app/WEB-INF/plugin/

Either way, restart |Fess| after installation to load the plugin.

Architecture
============

The AI search mode feature operates with the following flow.

1. **User Input**: User enters a question in the chat interface
2. **Intent Analysis (intent)**: LLM analyzes the user's question and extracts search keywords
3. **Search Execution (search)**: |Fess| search engine retrieves relevant documents
4. **Result Evaluation (evaluate)**: LLM evaluates the relevance of search results and selects the most suitable documents
5. **Query Regeneration (when needed)**: If no search results are found, or if no relevant documents are identified during evaluation, the LLM regenerates the query and retries the search
6. **Content Fetching (fetch)**: Retrieves the body text of the selected documents
7. **Answer Generation (answer)**: LLM generates a response based on the retrieved documents (Markdown rendering supported)
8. **Source Citation**: The response includes links to the referenced source documents

.. note::

   The internal processing consists of five phases — ``intent``, ``search``, ``evaluate``, ``fetch``, and ``answer`` — and the progress of each phase is reported to the client via streaming (SSE).
   Query regeneration is not a separate phase; it is reported as a fallback within the ``search`` phase, after which ``search`` is re-executed.

.. note::

   The flow above applies when the streaming API classifies the intent as "search". The path taken depends on the intent classification result.
   If the question is judged to be unclear, a response is generated without performing a search; if a URL summary is requested, a URL search is performed and the evaluation phase is not executed.
   In addition, the non-streaming ``POST /api/v2/chat`` does not execute the evaluation phase and does not report per-phase progress.

Basic Configuration
===================

LLM functionality is configured in the following two locations.

Administration Screen General Settings / system.properties
----------------------------------------------------------

Configure in the administration screen general settings or in ``system.properties``. Used for selecting the LLM provider.

::

    # Specify LLM provider (ollama, openai, gemini, bedrock, claude)
    rag.llm.name=ollama

fess_config.properties
----------------------

Configure in ``app/WEB-INF/classes/fess_config.properties`` (``/etc/fess/fess_config.properties`` for package installations).
In addition to enabling AI search mode and configuring session and history-related settings, provider-specific settings such as the connection URL, API key, and generation parameters are also specified in this file.

::

    # Enable AI search mode functionality (default: false)
    rag.chat.enabled=true

    # Example of provider-specific settings (for OpenAI)
    rag.llm.openai.api.key=sk-...
    rag.llm.openai.answer.temperature=0.7

For detailed configuration of each provider, please refer to the following documentation.

- :doc:`llm-ollama` - Ollama configuration
- :doc:`llm-openai` - OpenAI configuration
- :doc:`llm-gemini` - Google Gemini configuration
- :doc:`llm-bedrock` - Amazon Bedrock configuration
- :doc:`llm-claude` - Anthropic Claude configuration

Common Settings
===============

Configuration items used across all LLM providers. These are configured in ``fess_config.properties``.

Context Settings
----------------

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``rag.chat.context.max.documents``
     - Maximum number of documents to include in context
     - ``5``
   * - ``rag.chat.content.fields``
     - Fields to retrieve from documents
     - ``title,url,content,doc_id,content_title,content_description``

.. note::

   The maximum number of characters in context (``context.max.chars``) has been changed to a per-provider and per-prompt-type setting. Configure it as ``rag.llm.{provider}.{promptType}.context.max.chars`` in ``fess_config.properties``.

System Prompt
-------------

System prompts are managed in the DI XML files of each plugin rather than in properties files.

The system prompt is defined in the ``fess_llm++.xml`` file bundled inside the JAR of each ``fess-llm-*`` plugin.
You do not need to extract and re-edit the JAR file to customize a prompt. Thanks to LastaDi's component redefinition mechanism,
placing a file named ``fess_llm+{component name}.xml`` in ``app/WEB-INF/classes/`` overrides the plugin's component definition.

The component names for each provider are as follows.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Provider
     - Component Name
   * - Ollama
     - ``ollamaLlmClient``
   * - OpenAI
     - ``openaiLlmClient``
   * - Google Gemini
     - ``geminiLlmClient``
   * - Amazon Bedrock
     - ``bedrockLlmClient``
   * - Anthropic Claude
     - ``claudeLlmClient``

For example, to change the answer generation prompt for the OpenAI provider, create ``app/WEB-INF/classes/fess_llm+openaiLlmClient.xml``.

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
        "http://dbflute.org/meta/lastadi10.dtd">
    <components>
        <component name="openaiLlmClient" class="org.codelibs.fess.llm.openai.OpenAiLlmClient">
            <postConstruct name="register"/>
            <postConstruct name="init"/>
            <preDestroy name="destroy"/>
            <property name="answerGenerationSystemPrompt">"your custom answer generation prompt"</property>
            <!-- List every prompt property you are not changing as well -->
        </component>
    </components>

.. warning::

   A redefinition file replaces the entire component definition. Therefore, be sure to include everything defined in the original ``fess_llm++.xml`` (the class name, ``postConstruct``,
   ``preDestroy``, and any prompt properties you are not changing). Any property you omit reverts to unset.

.. warning::

   Do not copy ``fess_llm++.xml`` itself and place it in ``app/WEB-INF/classes/``.
   Because DI XML files whose name ends in ``++`` are all loaded as "additions" on the classpath, this registers a component with the same name twice,
   causing a ``TooManyRegistrationComponentException`` and preventing |Fess| from starting.

Availability Check
------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``rag.llm.{provider}.availability.check.interval``
     - Interval (in seconds) at which LLM availability is periodically checked
     - ``60``

This setting is configured in ``fess_config.properties``. |Fess| periodically verifies the connection status with the LLM provider.

.. note::

   If this property is set to a value of ``0`` or less, or to a non-numeric value, the value is ignored and the default (``60``) is used.
   This property cannot be used to disable the availability check.
   The availability check is not performed when both ``rag.chat.enabled`` and ``rag.summary.enabled`` (the AI summary, see :ref:`rag-summary`) are ``false``, or for providers not selected by ``rag.llm.name``.

Session Management
==================

Settings for chat sessions. These are configured in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Property
     - Description
     - Default
   * - ``rag.chat.session.timeout.minutes``
     - Session timeout duration (in minutes)
     - ``30``
   * - ``rag.chat.session.max.size``
     - Maximum number of sessions
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - Maximum number of messages to retain in conversation history
     - ``30``

Concurrency Control
===================

Settings for controlling the number of concurrent requests to the LLM. Configure in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``rag.llm.{provider}.max.concurrent.requests``
     - Maximum number of concurrent requests to the provider
     - ``5``
   * - ``rag.llm.{provider}.concurrency.wait.timeout``
     - Maximum time (in milliseconds) to wait for an available slot when the concurrency limit is reached. If no slot becomes available within this time, a rate-limit error is returned.
     - ``30000``

For example, to configure the concurrency for the OpenAI provider:

::

    rag.llm.openai.max.concurrent.requests=10

Evaluation Settings
===================

Settings for search result evaluation. Configure in ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``rag.llm.{provider}.chat.evaluation.max.relevant.docs``
     - Maximum number of relevant documents to select in the evaluation phase
     - ``3``

Per-Prompt-Type Settings
========================

Generation parameters can be configured per prompt type, allowing fine-grained tuning for each use case. Configure in ``fess_config.properties``.

Prompt Type List
----------------

.. list-table::
   :header-rows: 1
   :widths: 20 20 60

   * - Prompt Type
     - Configuration Value
     - Description
   * - Intent Analysis
     - ``intent``
     - Analyzes the user's question and extracts search keywords
   * - Evaluation
     - ``evaluation``
     - Evaluates the relevance of search results
   * - Unclear Question
     - ``unclear``
     - Generates a response when the question is unclear
   * - No Results
     - ``noresults``
     - Generates a response when no search results are found
   * - Document Not Found
     - ``docnotfound``
     - Generates a response when the corresponding document does not exist
   * - Answer Generation
     - ``answer``
     - Generates an answer based on search results
   * - Summary
     - ``summary``
     - Generates a summary of documents
   * - AI summary
     - ``searchsummary``
     - Writes the AI summary shown above the search results (see :ref:`rag-summary`)
   * - FAQ
     - ``faq``
     - Generates FAQ-style answers
   * - Direct Answer
     - ``direct``
     - Generates a direct answer without going through search (not invoked in the current version)
   * - Query Regeneration
     - ``queryregeneration``
     - Regenerates the query when no search results are found

Configuration Pattern
---------------------

Per-prompt-type settings are specified using the following pattern.

::

    rag.llm.{provider}.{promptType}.temperature
    rag.llm.{provider}.{promptType}.max.tokens
    rag.llm.{provider}.{promptType}.context.max.chars

Configuration examples (for the OpenAI provider):

::

    # Set answer generation temperature lower
    rag.llm.openai.answer.temperature=0.5
    # Maximum tokens for answer generation
    rag.llm.openai.answer.max.tokens=4096
    # Intent analysis requires only short responses, so set lower
    rag.llm.openai.intent.max.tokens=256
    # Maximum context characters for summary
    rag.llm.openai.summary.context.max.chars=8000

.. note::

   ``temperature``, ``max.tokens``, and ``context.max.chars`` are available across all providers. However, their default values differ by provider and by prompt type.

In addition, each provider supports its own provider-specific parameters. Support status is as follows.

.. list-table::
   :header-rows: 1
   :widths: 30 14 14 14 14 14

   * - Parameter
     - Ollama
     - OpenAI
     - Gemini
     - Bedrock
     - Claude
   * - ``thinking.budget``
     - Supported
     - Not supported
     - Supported
     - Not supported
     - Not supported
   * - ``thinking.level``
     - Supported
     - Not supported
     - Not supported
     - Not supported
     - Not supported
   * - ``top.p``
     - Supported
     - Supported
     - Not supported
     - Not supported
     - Not supported
   * - ``top.k``, ``num.ctx``
     - Supported
     - Not supported
     - Not supported
     - Not supported
     - Not supported
   * - ``reasoning.effort``
     - Not supported
     - Supported
     - Not supported
     - Not supported
     - Not supported
   * - ``frequency.penalty``, ``presence.penalty``
     - Not supported
     - Supported
     - Not supported
     - Not supported
     - Not supported
   * - ``additional.model.request.fields``
     - Not supported
     - Not supported
     - Not supported
     - Supported
     - Not supported

.. note::

   Specifying a "Not supported" parameter does not cause an error; it is simply ignored. For details on the meaning of each parameter and its allowed values, refer to the documentation for each provider. Claude's thinking setting (``rag.llm.claude.thinking.type``) is not per prompt type; one value applies to all (see :doc:`llm-claude`).

.. note::

   Only the Ollama provider has a fallback that references ``rag.llm.ollama.default.{parameter}`` when no per-prompt-type setting exists
   (except for ``context.max.chars``). The OpenAI, Gemini, Bedrock and Claude providers have no such fallback; when no per-prompt-type setting exists,
   the plugin's built-in default value is used instead.

Next Steps
==========

- :doc:`llm-ollama` - Detailed Ollama configuration
- :doc:`llm-openai` - Detailed OpenAI configuration
- :doc:`llm-gemini` - Detailed Google Gemini configuration
- :doc:`llm-bedrock` - Detailed Amazon Bedrock configuration
- :doc:`llm-claude` - Detailed Anthropic Claude configuration
- :doc:`rag-chat` - Detailed AI search mode configuration
- :doc:`rank-fusion` - Rank Fusion settings (hybrid search result merging)
- :doc:`../user/chat-search` - How to use AI search mode
- :doc:`../api/api-chat` - Chat API reference
