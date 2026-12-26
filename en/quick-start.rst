=================
Quick Start Guide
=================

Introduction
============

|Fess| is an open-source full-text search server that crawls websites and file servers, enabling cross-document search of collected content.

This guide is intended for those who want to quickly try out |Fess|, describing the minimum steps to get it up and running.

Which Method Should You Use?
============================

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Docker (Recommended)
     - ZIP Package
   * - Prerequisites
     - Docker and Docker Compose
     - Java 21 (OpenSearch is installed with the ``fess-setup`` command)
   * - Ease of Setup
     - ◎ Just a few commands
     - △ Install Java, then run a few setup commands
   * - Best For
     - Those who want to try it first
     - Those in environments where Docker is unavailable

Either method runs |Fess| and OpenSearch, which need at least 4 GB of memory and 10 GB of free disk space to try out
(with Docker Desktop, that is the memory available to Docker). For production, 8 GB of memory or more is recommended.
See :doc:`System Requirements <15.10/install/prerequisites>`.

Method 1: Docker (Recommended)
===============================

Estimated time: **5–10 minutes on first run** (including Docker image download)

Docker provides the fastest and most reliable way to run |Fess|. All dependencies
are bundled, so there's nothing else to install.

**One command**

The install script starts |Fess| and OpenSearch, indexes pages of the |Fess| documentation so that there is something to search (at most 50), and prints the URL and the administrator password:

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh | bash -s -- --sample

It needs Docker Compose 2.24.4 or later. To read the script before running it, and for its options, see `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__. To start |Fess| step by step instead, follow the steps below.

**Step 1: Download the configuration files**

.. code-block:: bash

    mkdir fess-docker && cd fess-docker
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

**Step 2: Start the containers**

On Linux, OpenSearch needs ``vm.max_map_count`` to be 262144 or higher. Check the current value with ``sysctl vm.max_map_count``, and if it is lower, raise it before you start the containers::

    $ sudo sysctl -w vm.max_map_count=262144

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**Step 3: Access** |Fess|

Wait a couple of minutes for the services to initialize, then open your browser:

- **Search Interface:** http://localhost:8080/
- **Admin Console:** http://localhost:8080/admin
- **Default credentials:** admin / admin

.. warning::

   At the first login, |Fess| asks you to set a new administrator password (8 characters or more).

**Step 4: Stop** |Fess|

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

For advanced Docker configuration (custom settings, external OpenSearch, Kubernetes),
see the :doc:`Docker Installation Guide <15.10/install/install-docker>`.

----

Method 2: ZIP Package
=====================

Estimated time: **20–30 minutes on first run** (including Java installation and the OpenSearch download)

If you prefer not to use Docker, you can run |Fess| directly from the ZIP package.
|Fess| does not bundle a search engine, so the ``fess-setup`` command included in the ZIP package
downloads OpenSearch and installs the plugins |Fess| requires.

.. note::

   The steps below are a quick setup for trying |Fess| out: OpenSearch runs without authentication,
   and nothing is registered as a service. The ZIP package itself can also be used in production.
   For a production setup, see :doc:`Installing on Windows <15.10/install/install-windows>` or
   :doc:`Installing on Linux <15.10/install/install-linux>` (on Linux, the RPM/DEB packages are recommended),
   and :doc:`Security Configuration <15.10/install/security>`.

Prerequisites
-------------

Install Java 21 before starting. We recommend `Eclipse Temurin <https://adoptium.net/temurin>`__ Java 21.
On Windows, also set the ``JAVA_HOME`` environment variable: ``bin\fess.bat`` exits with an error without it.
OpenSearch does not need to be installed in advance: Step 2 installs it.

.. note::

   OpenSearch publishes official builds for Linux and Windows only. On macOS,
   ``fess-setup install opensearch`` exits with an error; use Docker (Method 1), or see
   :doc:`15.10/install/install-linux` for installing OpenSearch with Homebrew.

Step 1: Download and Extract
----------------------------

Download the latest ZIP package from `GitHub Releases <https://github.com/codelibs/fess/releases>`__,
extract it, and enter the directory:

.. code-block:: bash

    unzip fess-x.y.z.zip
    cd fess-x.y.z

Step 2: Install OpenSearch
--------------------------

Run ``fess-setup`` as a regular user, not as ``root``: OpenSearch refuses to start as ``root``.

.. code-block:: bash

    # Linux
    bin/fess-setup install opensearch

    # Windows
    bin\fess-setup.bat install opensearch

This downloads the OpenSearch version this |Fess| supports into ``opensearch/`` in the |Fess|
directory, installs the four plugins |Fess| requires, and adds the settings |Fess| needs to its
``config/opensearch.yml``. ``bin/fess`` finds this OpenSearch on its own, so no configuration file
needs to be edited as long as OpenSearch runs on the same host.

.. warning::

   The command sets ``plugins.security.disabled: true``, so OpenSearch accepts requests without
   authentication. It listens only on the loopback address by default; do not expose it to a
   network. See :doc:`15.10/install/security` for production settings.

For all commands (installing Node.js and plugins, ``check``), see :doc:`15.10/install/fess-setup`.

Step 3: Start OpenSearch and |Fess|
-----------------------------------

Start OpenSearch first, then |Fess|:

.. code-block:: bash

    # Linux
    opensearch/opensearch-3.10.1/bin/opensearch -d
    bin/fess

.. code-block:: bat

    :: Windows (run each in its own Command Prompt)
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

Wait about 30 seconds for |Fess| to start, then access:

- http://localhost:8080/ (Search)
- http://localhost:8080/admin (Admin - login: admin/admin)

To check the installation, run ``bin/fess-setup check`` (``bin\fess-setup.bat check`` on Windows).
It reports whether OpenSearch is reachable and has the plugins |Fess| requires.

.. warning::

   At the first login, |Fess| asks you to set a new administrator password (8 characters or more).

Stop |Fess| (ZIP)
-----------------

Press ``Ctrl+C`` in the terminal, or use ``kill`` to stop the fess process.
Then stop OpenSearch the same way (``kill`` its process, or ``Ctrl+C`` if it runs in the foreground).

----

Crawl Configuration and Search
================================

**1. Create a Web Crawl Configuration**

1. Log in to the admin console (http://localhost:8080/admin)
2. Navigate to **Crawler** → **Web** in the left menu
3. Click **Create New** to create a new configuration
4. Fill in the required fields:

   - **Name:** My First Crawl
   - **URLs:** https://fess.codelibs.org/ (URL of the site to crawl)
   - **Included URLs for Crawling:** ``https://fess.codelibs.org/.*`` (keeps the crawl on this site)
   - **Excluded URLs for Crawling:** ``https://fess.codelibs.org/(ja|de|es|fr|ko|zh-cn)/.*`` (skips the pages in other languages; add it on a new line and keep the pattern already in the field)
   - **Max Access Count:** 10 (for initial testing, a small value is recommended)
   - **Interval:** 10000 (milliseconds between requests; the default 10000 ms is recommended)

5. Click **Create** to save

The fields are on different tabs: **Name** and **URLs** are on **Basic**, the included and excluded URLs on **Include and Exclude**, and **Max Access Count** and **Interval** on **Crawl Settings**.

.. warning::

   Setting the Max Access Count too high may put excessive load on the target site.
   Always start with a small value (around 10–100) for testing.
   When crawling sites you do not manage, please follow the robots.txt settings.

**2. Run the Crawler**

1. Go to **System** → **Scheduler**
2. Find **Default Crawler** in the list
3. Click **Start Now**
4. Monitor progress in **System Info** → **Crawling Info**

For scheduled execution, select **Default Crawler** and set the schedule.
If the start time is 10:35 am, enter ``35 10 * * *`` (format: ``minute hour day month weekday``).

**3. Search**

When the crawl has finished, open the session in **System Info** → **Crawling Info** and check **Index Size (Web/File)**.

Visit http://localhost:8080/ and search for a word such as ``Fess``.

----

Next Steps
==========

Once your first search works, try |Fess| with your own data and your own users.
With Docker, add the data store, AI and MCP plugins named below by listing them in ``FESS_PLUGINS`` in ``compose.yaml``,
all in one line separated by spaces; plugins installed from the admin console are lost when the container is re-created.
If you also use a file such as ``compose-openai.yaml`` that sets ``FESS_PLUGINS``, list all plugins in that file, because its line replaces the one in ``compose.yaml``.
The single sign-on plugins are already in the image.
With the ZIP, RPM, or DEB packages, add plugins from **System** → **Plugin** (restart |Fess| afterwards).
Use the plugin version that matches your |Fess| version.

Search Your Own File Server, with Permissions
---------------------------------------------

|Fess| crawls Windows file shares and NAS devices over SMB and reads the access control list (ACL) of each file.
See :doc:`articles/file-server-search`.

.. warning::

   A new crawl configuration has ``{role}guest`` in **Permissions**, so users who are not logged in can find
   every document it crawls, including files that the ACL restricts.
   To restrict results by file permissions, delete ``{role}guest`` from **Permissions** and run the crawl again,
   or turn on **Login Required** in **System** → **General** so that nobody can search without logging in.

For users to find the files they are allowed to read, |Fess| also has to know their groups,
through Active Directory or LDAP integration. See :doc:`articles/guide-05`.
With Docker, settings saved on the **General** page, including **Login Required**, are lost when the |Fess| container
is re-created; see :doc:`articles/guide-15`.
To keep **Login Required** on, add ``FESS_SYSTEM_LOGIN_REQUIRED=true`` under ``environment`` of ``fess01``.

Connect Your Data Sources
-------------------------

Data store plugins import content from Microsoft 365, SharePoint, Google Workspace, Slack, Confluence and Jira,
Box, Dropbox, Notion, Salesforce, databases, and more.
Start with :doc:`articles/datastore-basics`, and see the :doc:`connector reference <15.10/config/datastore/index>`
for each plugin. With the default settings, imported documents can be searched without logging in.

Set Up Single Sign-On
---------------------

Plugins let users log in with Microsoft Entra ID, OpenID Connect, SAML, or SPNEGO (Windows integrated authentication).
See :doc:`articles/guide-15`.

Try AI Search Mode (Experimental)
---------------------------------

In AI search mode, users ask a question and get an answer with links to the documents it is based on.
You choose the LLM: a model you run yourself with Ollama, or a cloud service.
The question and the content of the documents found are sent to that LLM.
The mode is disabled by default, and as an experimental feature it may change incompatibly or be removed.
See :doc:`articles/guide-19`.

Use |Fess| from AI Agents (MCP)
-------------------------------

With the ``fess-webapp-mcp`` plugin, |Fess| becomes a server for the Model Context Protocol (MCP):
AI agents such as Claude Code can search your indexed documents and read them.
Search results are filtered by role as on the search page, and you do not need to configure an LLM in |Fess|.

With the Docker setup above, add this line under ``environment`` of ``fess01`` in ``compose.yaml``
(if you already have a ``FESS_PLUGINS`` line, add the plugin to it):

.. code-block:: yaml

    - "FESS_PLUGINS=fess-webapp-mcp:15.10.0"

Run the ``up -d`` command again and wait for |Fess| to start.
This re-creates the |Fess| container, which resets the settings saved on the **General** page:
if you turned on **Login Required**, restore it as described in :doc:`articles/guide-15`,
or add ``FESS_SYSTEM_LOGIN_REQUIRED=true`` next to the line above.
While it is on, ``/mcp`` rejects every request until you switch it to access-token authentication (:doc:`articles/guide-20`).

Then register the endpoint in your agent. For Claude Code:

.. code-block:: bash

    claude mcp add --transport http fess http://localhost:8080/mcp

.. warning::

   By default, ``/mcp`` requires no authentication: anyone who can reach it can search and read
   whatever a user who is not logged in can see. The Compose file publishes port 8080 on all interfaces,
   so use these steps only on a machine that others cannot reach, and require an access token before you share |Fess|.

:doc:`articles/guide-20` covers authentication, permissions, and other AI agents.

Learn More
----------

- :doc:`Full Documentation <documentation>` - Complete reference guide
- :doc:`Articles <articles>` - Use cases and a practical guide series
- :doc:`Installation Guide <15.10/install/index>` - Production deployment options
- :doc:`Admin Guide <15.10/admin/index>` - Configuration and management
- :doc:`API Reference <15.10/api/index>` - Integrate search into your applications
- `Discussion Forum <https://discuss.codelibs.org/c/fessen/>`__ - Ask questions, share tips
- `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - Report bugs, request features
