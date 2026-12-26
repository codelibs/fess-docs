==========================================
Self-Hosted Search Without Internet Access
==========================================

Introduction
============

This page is for readers whose data must stay in-house, or who have to run a search server on a network without internet access.
It shows what runs on your own servers, what needs network access, and how to prepare it in advance with |Fess|, an open source enterprise search server under the Apache License 2.0.

The content is based on |Fess| 15.10 and Docker.
We ran the steps with the containers on a Docker network marked ``internal``, which has no route outside.
On that network, |Fess| and OpenSearch started with empty volumes, |Fess| crawled files from a mounted directory, search worked, and AI search mode answered a question with a local Ollama.

This page describes how the software behaves. It is not a security assessment and gives no guarantee about compliance with laws or standards.

What Runs on Your Servers
=========================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Component
     - Role
   * - |Fess|
     - The search page, the admin console, the API, and the crawler
   * - OpenSearch
     - Stores the index, the settings, the users, and the logs
   * - Ollama (optional)
     - Runs the language model for AI search mode

No LLM Is Needed for Search
===========================

Crawling and search work without a large language model (LLM).
AI search mode and semantic search are disabled by default.

If you enable one of them, choose where the model runs.
With Ollama, it runs on your own server.
With a cloud service such as OpenAI, Gemini, or Amazon Bedrock, questions and document content are sent to that service.

What Needs Network Access
=========================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - What
     - Without internet access
     - What to do in advance
   * - Container images
     - They cannot be pulled
     - Save them with ``docker save`` and load them with ``docker load``
   * - Plugins listed in ``FESS_PLUGINS``
     - The download is tried each time the container starts. It fails with an ``ERROR`` line in the log, and |Fess| starts **without** the plugin
     - Build an image that contains the plugins, and leave ``FESS_PLUGINS`` unset
   * - Models for Ollama
     - ``ollama pull`` fails
     - Download them on a connected machine and copy the model directory
   * - The plugin list in **System** → **Plugin**
     - The install screen shows "Could not find available plugins."
     - Add the plugins to the image. A JAR file uploaded on that screen is lost when the container is re-created
   * - The theme list in **System** → **Theme**
     - The screen shows that no installable themes were found
     - Upload the ZIP file of a theme. It is lost when the container is re-created
   * - Ollama's requests to ``ollama.com``
     - They fail with warnings in the log; AI search mode still answered
     - Set ``OLLAMA_NO_CLOUD=1``, which turns off Ollama's cloud features
   * - The optional Tesseract (OCR) and Playwright images of docker-fess
     - Building them downloads packages
     - Build them on a connected machine
   * - Help links in the admin console
     - They point to ``fess.codelibs.org``
     - Keep a copy of the documentation you need

The plugins for Groovy scripts, S3 and GCS storage, and single sign-on are already in the |Fess| image.
Other plugins, including the data store plugins and the LLM plugins, are not.

In our test, the HTML, JavaScript, and CSS of the search page, the chat page, and the login page loaded no files from other servers.

What you configure can of course need the network: a crawl of a web site or a cloud service has to reach that site or service, and single sign-on with an external identity provider has to reach the provider.

Prepare on a Connected Machine
==============================

The images must be for the CPU architecture of the machine that will run them.
If the two machines differ, specify the platform, for example ``--platform linux/amd64``, for ``docker pull`` and ``docker build``.

1. Get the Compose files
------------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose-opensearch3.yaml

In ``compose-opensearch3.yaml``, change the port of OpenSearch so that it is reachable only from the server itself (see "Ports and Authentication" below).

.. code-block:: yaml

    ports:
      - "127.0.0.1:9200:9200"

2. Build an image with your plugins
-----------------------------------

This example adds the Ollama plugin. List your data store plugins in the same way, such as ``fess-ds-db:15.10.0``.

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. Add an overlay file
----------------------

Save the following as ``compose-offline.yaml``. It uses your image, adds Ollama, and enables AI search mode, which is an :doc:`experimental feature <guide-19>`.
If you do not need AI search mode, keep only the ``image`` line under ``fess01``.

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

``gemma3:1b`` is a small model that we used to check that the setup works. It says little about answer quality, so choose a model that fits your hardware and language (:doc:`guide-19`).
Without a GPU, answers take longer.

4. Download the images and the model
------------------------------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

In our test, ``images.tar`` was about 5 GB, and the directory with the model about 800 MB.

Copy the ``fess-offline`` directory, with ``images.tar``, the Compose files, and ``ollama-data``, to the target machine.

Start on the Target Machine
===========================

On Linux, set ``vm.max_map_count`` for OpenSearch as described in :doc:`guide-02`.
Then, in the copied directory:

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

Open ``http://localhost:8080/admin/`` on that machine and follow :doc:`guide-02` to log in and set up a crawl.

Without Docker, see `Without Internet Access <https://fess.codelibs.org/stable/install/fess-setup.html>`__ for installing plugins with ``fess-setup``. We did not test a setup without Docker for this page.

Do not use ``internal: true`` on the network to block outbound traffic of a server that browsers have to reach: in our test, Docker did not publish the ports of containers that were only on such a network.
Control outbound traffic with your network or host firewall instead.

Ports and Authentication
========================

Check these points before other people can reach the server.

- **Port 8080** (|Fess|) is published on all interfaces of the host. The Compose setup serves plain HTTP
- **Port 9200** (OpenSearch) is published on all interfaces by the Compose files of the ``v15.10.0`` tag, and the OpenSearch security plugin is disabled there. Anyone who can reach the port can read, change, and delete the data without logging in. The files on the ``main`` branch of docker-fess bind it to ``127.0.0.1``
- **Search needs no login** by default. A new crawl configuration has ``{role}guest`` in **Permissions**, so anyone who can reach port 8080 can find what it crawls. Turn on **Login Required** in **System** → **General**, or change the permissions. With **Login Required** on, ordinary logged-in users do not have the ``guest`` role, so give the documents roles that those users have (:doc:`guide-05`)
- **The administrator** starts as ``admin`` with the password ``admin``. At the first login, |Fess| asks you to set a new one
- **The cipher key** that encrypts stored passwords has a public default value. Set your own before you register credentials (`Security <https://fess.codelibs.org/stable/install/security.html>`__). With Docker, add ``FESS_CONFIG_APP_CIPHER_KEY`` (16, 24, or 32 characters) under ``environment`` of ``fess01``, and keep the same value from then on: stored passwords cannot be decrypted with another key
- **Ollama** has no authentication in this setup. The overlay above publishes no port for it. The ``compose-ollama.yaml`` of docker-fess publishes port 11434 on all interfaces

.. warning::

   Settings saved in **System** → **General**, including **Login Required**, are lost when the |Fess| container is re-created, for example after you change a Compose file.
   Download ``system.properties`` from **System Info** → **Backup** beforehand, upload it afterwards, and then click **Update** on **System** → **General** to save it (:doc:`guide-15`).
   To keep only **Login Required**, you can instead add ``FESS_SYSTEM_LOGIN_REQUIRED=true`` under ``environment`` of ``fess01``.
   Data stored in OpenSearch, such as crawl configurations and the administrator password, is kept in its volume.

Further Reading
===============

- What |Fess| can crawl: :doc:`connectors`
- Introducing full-text search for file servers: :doc:`file-server-search`
- AI search mode: :doc:`guide-19`
- Operating |Fess|: :doc:`guide-10`
