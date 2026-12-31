========================================
Linux Installation (Detailed Procedure)
========================================

This page describes the installation procedure for |Fess| on Linux environments.
It covers the ZIP, RPM, and DEB package formats.

.. note::

   |Fess| does not bundle a search engine. An OpenSearch server is required, and the
   steps below set one up.

Prerequisites
=============

- The system requirements described in :doc:`prerequisites` are met
- Java 21 is installed
- OpenSearch 3.10.1 is available for use (or is newly installed)

Choosing an Installation Method
================================

For Linux environments, you can choose from the following installation methods:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Method
     - Recommended Environments
     - Features
   * - ZIP
     - Environments that run |Fess| from a directory of your choice, without a package manager
     - Can be extracted to any directory (no systemd unit included)
   * - RPM
     - RHEL, CentOS, Fedora systems
     - Service management via systemd possible
   * - DEB
     - Debian, Ubuntu systems
     - Service management via systemd possible

System Configuration for Running OpenSearch
============================================

To run OpenSearch stably on Linux, configure the following kernel parameters and resource limits.
These are mainly required for the TAR.GZ version (when installing OpenSearch manually).
For the RPM / DEB versions, the OpenSearch and |Fess| packages configure settings such as the file descriptor limit via systemd, but since ``vm.max_map_count`` is a host-level kernel setting, be sure to check it regardless of which installation method you use.

Maximum Map Count for Virtual Memory
-------------------------------------

Because OpenSearch uses a large number of memory maps, set ``vm.max_map_count`` to ``262144`` or higher.

To set this temporarily::

    $ sudo sysctl -w vm.max_map_count=262144

To set this persistently::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

File Descriptor Limit
-----------------------

When running OpenSearch manually (TAR.GZ version), set the file descriptor limit for the user running OpenSearch to ``65535`` or higher.

Add the following to ``/etc/security/limits.conf`` (replace ``opensearch`` with the username that runs OpenSearch)::

    opensearch  -  nofile  65535

.. note::

   For the RPM / DEB versions, this setting is not necessary because the file descriptor limit is configured in the systemd service definition.

Installation with ZIP Version
=================================

Step 1: Install OpenSearch
---------------------------

.. important::

   Install and run OpenSearch as a regular user, not as ``root``: OpenSearch refuses to start as
   ``root``. Run ``bin/fess-setup`` below as that user as well, so that the files it extracts belong
   to that user. See :doc:`run` if a start as ``root`` has already been refused.

.. tip::

   ``bin/fess-setup``, included with |Fess|, performs steps 1 to 3 below in one command. It
   downloads and extracts OpenSearch into ``opensearch/`` in the |Fess| directory, installs the
   required plugins, and adds ``configsync.config_path`` and ``plugins.security.disabled: true``
   to its ``config/opensearch.yml``. Extract the |Fess| ZIP first, as described in Step 2.

   ::

       $ cd /path/to/fess-15.11.0
       $ bin/fess-setup install opensearch

   ``bin/fess.in.sh`` finds an OpenSearch installed this way and sets ``FESS_DICTIONARY_PATH`` on
   its own, so "Configure |Fess|" in Step 2 needs no change as long as OpenSearch runs on the same
   host. The command prints the settings it added and whether ``bin/fess.in.sh`` finds the
   installation. Read the warning in step 3 before OpenSearch listens on any address other than
   ``localhost``.

   Follow the steps below to work through them individually, or when using an OpenSearch you
   already have. To install only the plugins into an existing OpenSearch, use
   ``bin/fess-setup install opensearch-plugins --opensearch-home /path/to/opensearch``.
   See :doc:`fess-setup` for all commands.

.. note::

   OpenSearch publishes no macOS build, so on macOS ``bin/fess-setup install opensearch`` exits
   with an error. Install OpenSearch with Homebrew and add the plugins with
   ``bin/fess-setup install opensearch-plugins``, or use :doc:`install-docker` instead::

       $ brew install opensearch
       $ bin/fess-setup install opensearch-plugins --opensearch-home $(brew --prefix opensearch)

   Then configure that OpenSearch as in step 3, and set ``FESS_DICTIONARY_PATH`` as described in
   "Configure |Fess|" in Step 2.

1. Download OpenSearch

   Download the TAR.GZ version from `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.tar.gz
       $ tar -xzf opensearch-3.10.1-linux-x64.tar.gz
       $ cd opensearch-3.10.1

   On an arm64 (aarch64) machine, replace ``linux-x64`` with ``linux-arm64`` in the file names above (for example, ``opensearch-3.10.1-linux-arm64.tar.gz``).

   .. note::

      This example uses OpenSearch 3.10.1.
      |Fess| 15.11 supports OpenSearch 3.10.1.

2. Install OpenSearch Plugins

   Install the plugins required by |Fess|.

   ::

       $ cd /path/to/opensearch-3.10.1
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   When no terminal is attached (for example, in a script, a container build or an automation tool), nobody can answer the confirmation ``Continue with installation?`` that ``opensearch-plugin install`` asks for a plugin that requests additional permissions, and such a plugin is not installed: with input from ``/dev/null`` (or ``sudo`` without a terminal), the command exits with code ``1`` after a few seconds with ``IllegalStateException: unable to read from standard input``, and with an input that stays open but never answers, it waits and does not finish. Add ``--batch`` (``-b``) to the command to skip the confirmation.

   .. important::

      Plugin versions must match the OpenSearch version.
      In the example above, all are specified as 3.10.1.

      The four |Fess| plugins are published on maven.codelibs.org, so they are installed by URL. The
      ``groupId:artifactId:version`` form of ``opensearch-plugin install`` looks only at Maven
      Central.

3. Configure OpenSearch

   Add the following settings to ``config/opensearch.yml``.

   ::

       # Path for configuration synchronization (specify an absolute path)
       configsync.config_path: /path/to/opensearch-3.10.1/config/dictionary/

       # Disable the security plugin (development environments only)
       plugins.security.disabled: true

   .. important::

      Set ``configsync.config_path`` to a directory under the OpenSearch configuration directory (``/path/to/opensearch-3.10.1/config/`` in this example).
      OpenSearch 3.8.0 and later refuse to create an index when dictionary files are outside the configuration directory.
      If you specify a directory outside the configuration directory, such as ``/path/to/opensearch-3.10.1/data/config/``, |Fess| cannot create its indices and does not start.

   .. warning::

      **Important Security Notice**

      Use ``plugins.security.disabled: true`` only in development or test environments.
      In production environments, enable the OpenSearch security plugin and configure appropriate authentication and authorization.
      When enabling the security plugin on OpenSearch 2.12 or later, you must set the administrator password (environment variable ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``) at the first startup.
      For details, refer to :doc:`security`.

   .. tip::

      Adjust other settings, such as the cluster name and network settings, according to your environment.
      Example configuration::

          cluster.name: fess-cluster
          node.name: fess-node-1
          network.host: 0.0.0.0
          discovery.type: single-node

   .. tip::

      The OpenSearch heap size is configured with ``-Xms`` / ``-Xmx`` in ``config/jvm.options``.
      As a guideline, use no more than half of the available physical memory and less than 32GB, and it is recommended to specify the same value for ``-Xms`` and ``-Xmx``.

Step 2: Install |Fess|
-----------------------

1. Download and Extract |Fess|

   Download the ZIP version from the `download site <https://fess.codelibs.org/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip
       $ cd fess-15.11.0

   .. note::

      Select a directory that does not contain spaces in the path, on macOS as well. ``bin/fess`` starts even if the path contains a space, but a value that you pass to ``bin/fess`` as an argument, such as with ``-p`` or ``-D``, or write into ``FESS_JAVA_OPTS`` yourself is still split at a space.

2. Configure |Fess|

   The connection information to OpenSearch is in ``bin/fess.in.sh``. With an OpenSearch that
   ``bin/fess-setup install opensearch`` installed into ``opensearch/`` in the |Fess| directory and
   that runs on the same host, this file needs no change: ``SEARCH_ENGINE_HTTP_URL`` defaults to
   ``http://localhost:9200``, and ``FESS_DICTIONARY_PATH`` is set to ``dictionary/``.
   OpenSearch resolves this relative path against its own configuration directory, so it names the
   ``config/dictionary`` directory of that OpenSearch. |Fess| writes the value into the analyzer
   settings of each index it creates, so a relative path keeps the index working when the
   OpenSearch directory moves, for example on an upgrade into a sibling directory. An absolute path
   can still be set, as described below.

   .. note::

      An index created with an absolute ``FESS_DICTIONARY_PATH``, for example by |Fess| 15.9.0,
      keeps that absolute path. Only indices created afterwards get the relative one.

   Edit ``bin/fess.in.sh`` in any of the following cases:

   - OpenSearch was installed another way, such as by steps 1 to 3 above or with Homebrew, or with
     ``--dest`` outside the |Fess| directory.
   - ``opensearch/`` in the |Fess| directory holds more than one OpenSearch installed by
     ``bin/fess-setup``, for example two versions. ``bin/fess.in.sh`` cannot tell which one is in
     use, so it prints a warning and leaves ``FESS_DICTIONARY_PATH`` unset.
   - OpenSearch runs on another host or port.

   ::

       $ vi bin/fess.in.sh

   Near the top of the file, remove the leading ``#`` from the ``FESS_DICTIONARY_PATH`` line and set
   the path, and change the URL in the ``SEARCH_ENGINE_HTTP_URL`` line if needed.

   Before (default state, comment lines omitted)::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       #FESS_DICTIONARY_PATH=/var/lib/opensearch/config/

   After::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       FESS_DICTIONARY_PATH=/path/to/opensearch-3.10.1/config/dictionary/

   .. note::

      - Set ``FESS_DICTIONARY_PATH`` to the same path specified for ``configsync.config_path`` in OpenSearch's ``opensearch.yml``. Without it, |Fess| cannot create its indices and does not start.
      - If ``configsync.config_path`` is the ``config/dictionary`` directory of that OpenSearch, as ``bin/fess-setup`` writes it, ``FESS_DICTIONARY_PATH=dictionary/`` can be set instead of the absolute path.
      - If OpenSearch is running on a different host, change the URL in the ``SEARCH_ENGINE_HTTP_URL`` line to that host. Example: ``SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://192.168.1.100:9200}``. ``FESS_DICTIONARY_PATH`` is then the ``configsync.config_path`` of that server.
      - Instead of editing the file, both variables can be exported in the environment |Fess| is started from. An exported ``SEARCH_ENGINE_HTTP_URL`` takes precedence over the URL in the file, and an exported ``FESS_DICTIONARY_PATH`` is used as long as its line in the file stays commented out.
      - Rather than adding a new ``SEARCH_ENGINE_HTTP_URL=...`` line, edit the existing one.

   .. tip::

      To change the |Fess| heap size, edit ``FESS_MIN_MEM`` (default: ``256m``) and ``FESS_MAX_MEM`` (default: ``2g``) in ``bin/fess.in.sh``, or set the environment variable ``FESS_HEAP_SIZE``.

3. Verify Installation

   Verify that the configuration file has been edited correctly::

       $ grep "SEARCH_ENGINE_HTTP_URL" bin/fess.in.sh
       $ grep "FESS_DICTIONARY_PATH" bin/fess.in.sh

   Once OpenSearch is running, ``bin/fess-setup check`` reports whether it is reachable, whether it
   has the plugins |Fess| requires, and whether ``configsync`` responds. It exits with code ``0``
   when no check failed. Pass ``--url`` when OpenSearch is not at ``http://localhost:9200``.

Step 3: Startup
-----------------

For startup procedures, refer to :doc:`run`.

Installation with RPM Version
==============================

The RPM version is used on RPM-based Linux distributions such as Red Hat Enterprise Linux, CentOS, and Fedora.

Step 1: Install OpenSearch
---------------------------

1. Download and Install OpenSearch RPM

   Download the RPM package from `Download OpenSearch <https://opensearch.org/downloads.html>`__ and install it.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.rpm
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> rpm -ivh opensearch-3.10.1-linux-x64.rpm

   On an arm64 (aarch64) machine, replace ``linux-x64`` with ``linux-arm64`` in the file names above (for example, ``opensearch-3.10.1-linux-arm64.rpm``).

   .. note::

      Since OpenSearch 2.12, installing the package also sets up the demo security configuration, which requires an administrator password for OpenSearch (not the ``admin`` account of |Fess|). Pass it in the ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` environment variable as shown above. Without it, the setup in the package fails: rpm reports ``%post scriptlet failed``, but it still exits with 0 and leaves the package installed. In that case, remove the package with ``sudo rpm -e opensearch`` and install it again with the variable.

      Replace ``<password>`` with a strong password: 8 to 100 characters, with at least one uppercase letter, one lowercase letter, one digit and one special character, and rated ``strong`` or higher by the ``zxcvbn`` strength check of OpenSearch. If the password contains characters that the shell interprets, enclose it in single quotes. The same applies when you install from a repository.

      This is needed only to install the package. ``plugins.security.disabled: true`` in item 3 below still turns the security plugin off for development. For the security configuration of production environments, see :doc:`security`.

   Alternatively, you can add a repository and install from it.
   For details, refer to `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/rpm/>`__.

2. Install OpenSearch Plugins

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   When no terminal is attached (for example, in a script, a container build or an automation tool), nobody can answer the confirmation ``Continue with installation?`` that ``opensearch-plugin install`` asks for a plugin that requests additional permissions, and such a plugin is not installed: with input from ``/dev/null`` (or ``sudo`` without a terminal), the command exits with code ``1`` after a few seconds with ``IllegalStateException: unable to read from standard input``, and with an input that stays open but never answers, it waits and does not finish. Add ``--batch`` (``-b``) to the command to skip the confirmation.

3. Configure OpenSearch

   Add the following settings to ``/etc/opensearch/opensearch.yml``.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Settings to add::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Create the directory for dictionary files::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Set ``configsync.config_path`` to a directory under the OpenSearch configuration directory ``/etc/opensearch/``.
      OpenSearch 3.8.0 and later refuse to create an index when dictionary files are outside the configuration directory.
      If you specify a directory outside the configuration directory, such as ``/var/lib/opensearch/data/config/``, |Fess| cannot create its indices and does not start.

   .. warning::

      Do not use ``plugins.security.disabled: true`` in production environments.
      Refer to :doc:`security` for appropriate security configuration.

Step 2: Install |Fess|
-----------------------

1. Install |Fess| RPM

   Download the RPM package from the `download site <https://fess.codelibs.org/downloads.html>`__ and install it.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.rpm
       $ sudo rpm -ivh fess-15.11.0.rpm

2. Configure |Fess|

   For the RPM version, edit the environment variable configuration file ``/etc/sysconfig/fess``.
   This file is preserved across package upgrades (do not edit ``/usr/share/fess/bin/fess.in.sh`` directly, since it is overwritten during upgrades).

   ::

       $ sudo vi /etc/sysconfig/fess

   Configure the connection information to OpenSearch. The default value of ``FESS_DICTIONARY_PATH``, ``/var/lib/opensearch/config/``, differs from ``configsync.config_path`` in step 3, so change it as follows. Change ``SEARCH_ENGINE_HTTP_URL`` as needed::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Set ``FESS_DICTIONARY_PATH`` to the same path as ``configsync.config_path`` in ``opensearch.yml``.

3. Register and Enable the Service

   Enable the services using systemd (systemd is the standard on RHEL 8 and later, and CentOS 8 and later)::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      Because the |Fess| service depends on the OpenSearch service, OpenSearch must be started first.

   .. note::

      On legacy environments that do not use systemd, you can register |Fess| with ``chkconfig``::

          $ sudo /sbin/chkconfig --add fess

Step 3: Startup
-----------------

For startup procedures, refer to :doc:`run`.

Installation with DEB Version
==============================

The DEB version is used on DEB-based Linux distributions such as Debian and Ubuntu.

Step 1: Install OpenSearch
---------------------------

1. Download and Install OpenSearch DEB

   Download the DEB package from `Download OpenSearch <https://opensearch.org/downloads.html>`__ and install it.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.deb
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> dpkg -i opensearch-3.10.1-linux-x64.deb

   On an arm64 (aarch64) machine, replace ``linux-x64`` with ``linux-arm64`` in the file names above (for example, ``opensearch-3.10.1-linux-arm64.deb``).

   .. note::

      Since OpenSearch 2.12, installing the package also sets up the demo security configuration, which requires an administrator password for OpenSearch (not the ``admin`` account of |Fess|). Pass it in the ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` environment variable as shown above. Without it, the installation fails (dpkg reports ``error processing package opensearch``).

      Replace ``<password>`` with a strong password: 8 to 100 characters, with at least one uppercase letter, one lowercase letter, one digit and one special character, and rated ``strong`` or higher by the ``zxcvbn`` strength check of OpenSearch. If the password contains characters that the shell interprets, enclose it in single quotes. The same applies when you install from a repository.

      This is needed only to install the package. ``plugins.security.disabled: true`` in item 3 below still turns the security plugin off for development. For the security configuration of production environments, see :doc:`security`.

   Alternatively, you can add a repository and install from it.
   For details, refer to `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/>`__.

2. Install OpenSearch Plugins

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   When no terminal is attached (for example, in a script, a container build or an automation tool), nobody can answer the confirmation ``Continue with installation?`` that ``opensearch-plugin install`` asks for a plugin that requests additional permissions, and such a plugin is not installed: with input from ``/dev/null`` (or ``sudo`` without a terminal), the command exits with code ``1`` after a few seconds with ``IllegalStateException: unable to read from standard input``, and with an input that stays open but never answers, it waits and does not finish. Add ``--batch`` (``-b``) to the command to skip the confirmation.

3. Configure OpenSearch

   Add the following settings to ``/etc/opensearch/opensearch.yml``.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Settings to add::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Create the directory for dictionary files::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Set ``configsync.config_path`` to a directory under the OpenSearch configuration directory ``/etc/opensearch/``.
      OpenSearch 3.8.0 and later refuse to create an index when dictionary files are outside the configuration directory.
      If you specify a directory outside the configuration directory, such as ``/var/lib/opensearch/data/config/``, |Fess| cannot create its indices and does not start.

   .. warning::

      Do not use ``plugins.security.disabled: true`` in production environments.
      Refer to :doc:`security` for appropriate security configuration.

Step 2: Install |Fess|
-----------------------

1. Install |Fess| DEB

   Download the DEB package from the `download site <https://fess.codelibs.org/downloads.html>`__ and install it.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.deb
       $ sudo dpkg -i fess-15.11.0.deb

2. Configure |Fess|

   For the DEB version, edit the environment variable configuration file ``/etc/default/fess``.
   This file is preserved across package upgrades (do not edit ``/usr/share/fess/bin/fess.in.sh`` directly, since it is overwritten during upgrades).

   ::

       $ sudo vi /etc/default/fess

   Configure the connection information to OpenSearch. The default value of ``FESS_DICTIONARY_PATH``, ``/var/lib/opensearch/config/``, differs from ``configsync.config_path`` in step 3, so change it as follows. Change ``SEARCH_ENGINE_HTTP_URL`` as needed::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Set ``FESS_DICTIONARY_PATH`` to the same path as ``configsync.config_path`` in ``opensearch.yml``.

3. Register and Enable the Service

   Enable the services using systemd::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      Because the |Fess| service depends on the OpenSearch service, OpenSearch must be started first.

Step 3: Startup
-----------------

For startup procedures, refer to :doc:`run`.

Post-Installation Verification
================================

After the installation is complete, verify the following:

1. **Verify Configuration Files**

   - OpenSearch configuration file (opensearch.yml)
   - |Fess| configuration file

     - ZIP version: ``bin/fess.in.sh``
     - RPM version: ``/etc/sysconfig/fess``
     - DEB version: ``/etc/default/fess``

2. **Directory Permissions**

   Verify that the directories specified in the configuration (``configsync.config_path`` / ``FESS_DICTIONARY_PATH``) exist and have appropriate permissions set.

   For the ZIP version::

       $ ls -ld /path/to/opensearch-3.10.1/config/dictionary/

   For the RPM/DEB versions::

       $ sudo ls -ld /etc/opensearch/dictionary/

3. **Verify Kernel Parameters**

   ::

       $ sysctl vm.max_map_count

   Verify that the value is ``262144`` or higher.

4. **Verify Java Version**

   ::

       $ java -version

   Verify that Java 21 is installed.

Next Steps
==========

After installation is complete, refer to the following documentation:

- :doc:`run` - Starting |Fess| and initial setup
- :doc:`security` - Security configuration for production environments
- :doc:`troubleshooting` - Troubleshooting

Frequently Asked Questions
============================

Q: Will other versions of OpenSearch work?
---------------------------------------------

A: |Fess| depends on a specific version of OpenSearch.
To ensure plugin compatibility, it is strongly recommended to use the recommended version (3.10.1).
If you use a different version, you must also adjust the plugin versions appropriately.

Q: Can multiple |Fess| instances share the same OpenSearch?
---------------------------------------------------------------

A: It is possible, but not recommended. We recommend providing a dedicated OpenSearch cluster for each |Fess| instance.
If you share OpenSearch among multiple |Fess| instances, be careful of index name conflicts.

Q: How do I configure OpenSearch as a cluster?
---------------------------------------------------

A: Refer to the official OpenSearch documentation `Cluster formation <https://opensearch.org/docs/latest/tuning-your-cluster/cluster/>`__.
For a cluster configuration, you must remove the ``discovery.type: single-node`` setting and add appropriate cluster settings.
