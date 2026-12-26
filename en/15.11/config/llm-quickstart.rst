=================================
AI Search Quick Start with Docker
=================================

.. note::

   This feature is experimental. It may change incompatibly or be removed in a future release (see :doc:`experimental-features`). If you notice any issue, please let us know on the forum or elsewhere.

Overview
========

This page is the shortest path to turning on AI search mode (RAG) on a |Fess| that runs with Docker Compose.
It uses the overlay Compose files that `docker-fess <https://github.com/codelibs/docker-fess>`__ provides for Ollama, OpenAI and Google Gemini.
AI search mode is disabled by default (``rag.chat.enabled=false``); the overlay files enable it.

This page lists only what you need to start.
For the details of each setting, see :doc:`llm-overview`, :doc:`llm-ollama`, :doc:`llm-openai` and :doc:`llm-gemini`.
For installing without Docker, see :doc:`llm-overview`.
For access control, see :doc:`rag-chat`.

What You Need
=============

- A |Fess| started with Docker Compose, with at least one crawl finished (:doc:`../install/install-docker`)
- An OpenAI API key, a Gemini API key, or a host that can run Ollama (the bundled Ollama file assumes an NVIDIA GPU)
- A network that can reach ``maven.codelibs.org``, from which the container downloads the plugin when it starts

Step 1: Choose an Overlay File
==============================

Each overlay file adds one ``fess-llm-*`` plugin to ``fess01`` and sets the connection to that LLM.

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - Overlay file
     - Plugin (``FESS_PLUGINS``)
     - ``rag.llm.name``
     - What you provide
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai`` (set by the file)
     - The environment variable ``OPENAI_API_KEY``. ``OPENAI_MODEL`` is optional
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini`` (set by the file)
     - The environment variable ``GEMINI_API_KEY``. ``GEMINI_MODEL`` is optional
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama`` (the default; not set by the file)
     - A model pulled into the ``ollama01`` container (Step 2)

Amazon Bedrock and Anthropic Claude have no overlay file. See :doc:`llm-bedrock` or :doc:`llm-claude`.

Every overlay file also sets ``-Dfess.config.rag.chat.enabled=true`` in ``FESS_JAVA_OPTS``.
For OpenAI and Gemini, the API key is passed as the environment variable ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` or ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` (|Fess| 15.10 or later), which keeps the key out of the process list.
For Ollama, the file sets ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434``, because ``localhost`` inside the ``fess01`` container is the container itself.

Where the Plugin Comes From
---------------------------

The plugin name is the artifact name, and ``FESS_PLUGINS`` takes ``<artifact name>:<version>``, for example ``fess-llm-openai:15.11.0``.
When the container starts, the docker-fess entrypoint downloads
``https://maven.codelibs.org/release/org/codelibs/fess/<artifact name>/<version>/<artifact name>-<version>.jar``,
checks its SHA-1 checksum, and installs it before |Fess| starts.
Use the same minor version as |Fess|.

Without Docker, the [System] > [Plugin] screen lists the plugins found in the repositories of ``plugin.repositories`` (by default ``maven.codelibs.org``, Maven Central and ``https://fess.codelibs.org/plugin/artifacts.yaml``).
A plugin whose name starts with ``fess-llm`` is treated as an LLM plugin.

Step 2: Start
=============

OpenAI (Gemini is the same with ``compose-gemini.yaml`` and ``GEMINI_API_KEY``)::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` does not set a model, so |Fess| uses the default ``gemma4:e4b``.
The Ollama client reports itself as available only when the configured model is in the list returned by Ollama (``/api/tags``), and it checks every 60 seconds by default (``rag.llm.ollama.availability.check.interval``).
AI search mode therefore becomes usable about a minute after the pull finishes.
To use another model, pull it and add ``-Dfess.config.rag.llm.ollama.model=<model name>`` to ``FESS_JAVA_OPTS``.
The ``ollama01`` service in the file requests one NVIDIA GPU. For an environment without a GPU, see :doc:`../install/install-docker`.

Use the same three files for later commands such as ``ps``, ``logs`` and ``down``.

Step 3: Check
=============

1. Open ``http://localhost:8080/``. [AI Search] appears in the navigation bar, and it opens the chat page (``/chat``)
2. Ask a question that your crawled documents can answer. The answer comes with the documents it is based on

To check without the page, ``GET /api/v2/ui/config`` returns ``response.features.rag_chat_enabled``, which is ``true`` when the chat is available to that user.

To check that the plugin was installed, search the container log::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` means the plugin is installed.
If ``[LLM] LlmClient not found`` keeps appearing, ``rag.llm.name`` does not match the installed plugin.
The default of ``rag.llm.name`` is ``ollama``, so any other provider needs ``rag.llm.name`` set (the OpenAI and Gemini overlay files do this).

Use an OpenAI-Compatible Server
===============================

The ``fess-llm-openai`` plugin can talk to a server other than OpenAI that provides an OpenAI-compatible API.
Point ``rag.llm.openai.api.url`` at the base URL of that server.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Setting
     - Meaning
   * - ``rag.llm.openai.api.url``
     - Base URL. The default is ``https://api.openai.com/v1``. Include the version path (such as ``/v1``) if the server expects it, and do not end the URL with ``/``, because the plugin appends the path directly
   * - ``rag.llm.openai.api.key``
     - Must not be empty. If it is empty, the plugin reports itself unavailable. The value is sent as ``Authorization: Bearer <key>``
   * - ``rag.llm.openai.model``
     - The model name the server expects. Set it explicitly, because the default is an OpenAI model name
   * - ``rag.llm.name``
     - ``openai``

For AI search mode, the plugin calls these two paths under ``rag.llm.openai.api.url``.

- ``GET /models`` for the availability check. The server must answer with a ``2xx`` status
- ``POST /chat/completions`` for answers, with and without streaming

The URL must not contain credentials in the form ``user:password@host``.
The plugin refuses such a URL and logs an error.
Pass the key with ``rag.llm.openai.api.key``, or configure ``http.proxy.*`` if an authenticating proxy is in the way.

If the server rejects the ``stream_options`` field in streaming requests, set ``rag.llm.openai.stream.include.usage=false`` (see :doc:`llm-openai`).

In Docker Compose, a variable such as ``FESS_JAVA_OPTS`` or ``FESS_PLUGINS`` that an overlay file sets is replaced, not merged, by a later file that sets the same variable.
Save the following as a file (here named ``compose-compatible.yaml``) that contains all the options.
The API key must be a non-empty string.
If your server does not check the key, any placeholder value is enough, but the value must still be set.

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

Use it in place of ``compose-openai.yaml``::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

If the server runs on the same host as Docker, ``localhost`` in the URL refers to the ``fess01`` container, not to the host.

Turn It Off
===========

AI search mode is off unless ``rag.chat.enabled=true``, so starting without the overlay file leaves it off.
For what happens to settings changed on the [System] > [General] screen when the container is recreated, see :doc:`../install/install-docker`.

What to Read Next
=================

- :doc:`llm-overview` - Providers, plugin installation and common settings
- :doc:`rag-chat` - How AI search mode works, and access control for the chat
- :doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini`, :doc:`llm-bedrock`, :doc:`llm-claude` - Settings for each provider
- :doc:`experimental-features` - What Experimental means and the other Experimental features
- :doc:`../install/install-docker` - Installing with Docker Compose
