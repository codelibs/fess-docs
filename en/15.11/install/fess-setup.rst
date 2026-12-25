==================
fess-setup Command
==================

``bin/fess-setup`` (``bin\fess-setup.bat`` on Windows) is included with the |Fess| ZIP, RPM and DEB packages (the example paths below are those of the ZIP package).
It installs what |Fess| needs but does not bundle: OpenSearch with the plugins |Fess| requires,
Node.js for the Playwright plugins, |Fess| plugins, and themes. It also reports on an
installation. It can also set the initial password of the ``admin`` user and the cipher key (``init``). It can also move saved values to a new cipher key (``rekey``).

Run it from the |Fess| directory. Without arguments, it prints the list of commands.

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   In the RPM / DEB packages, ``fess``, ``fess-setup``, ``fess.in.sh`` and ``generate-thumbnail`` in ``/usr/share/fess/bin`` are owned by the ``fess`` user, and the ``fess`` user can modify them. If an administrator runs ``fess-setup`` with ``sudo``, a script that the ``fess`` user can modify is run as ``root``. Before running it, verify that the script has not been modified.

Exit Codes
==========

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Code
     - Meaning
   * - ``0``
     - The command succeeded.
   * - ``1``
     - The command failed: for example, a download failed, the requested version does not exist,
       OpenSearch publishes no build for this platform, or ``check`` found a problem.
   * - ``2``
     - The command line is wrong: an unknown command, or a missing argument such as a plugin name.

Installing OpenSearch and Node.js
=================================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

Downloads the OpenSearch version this |Fess| supports into ``opensearch/`` in the |Fess| directory,
installs the four plugins |Fess| requires (``opensearch-analysis-fess``,
``opensearch-analysis-extension``, ``opensearch-minhash`` and ``opensearch-configsync``), and
appends the following settings to its ``config/opensearch.yml``:

- ``configsync.config_path``, set to the ``config/dictionary`` directory of that OpenSearch
- ``plugins.security.disabled: true``

It also removes ``opensearch-security-analytics`` and ``opensearch-performance-analyzer``,
bundled plugins that |Fess| does not use, as the OpenSearch in the Docker image does not have them
either. A plugin the download does not include is skipped.

A setting that ``opensearch.yml`` already has is not added again, and
``plugins.security.disabled: true`` is not added when the file has any ``plugins.security.*``
setting. When the OpenSearch directory already exists, the download is skipped, so running the
command again on an existing installation only adds the settings that are missing.

The command prints each setting it added, and then whether ``bin/fess.in.sh`` finds this OpenSearch
on its own. It does when this is the only OpenSearch with a ``config/dictionary`` directory under
``opensearch/`` in the |Fess| directory: ``bin/fess.in.sh`` (``bin\fess.in.bat`` on Windows) then
sets ``FESS_DICTIONARY_PATH`` to ``dictionary/``, which OpenSearch resolves against its own
configuration directory, so it names the ``config/dictionary`` directory of that OpenSearch. Nothing
else needs to be configured for an OpenSearch on the same host. Otherwise the command prints the
``SEARCH_ENGINE_HTTP_URL`` and ``FESS_DICTIONARY_PATH`` values to set, as described in
:doc:`install-linux` or :doc:`install-windows`. A relative path keeps the indices |Fess| creates
working when the OpenSearch directory moves, for example on an upgrade into a sibling directory. An
absolute ``FESS_DICTIONARY_PATH`` can still be set.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``--dest <dir>``
     - The directory to extract OpenSearch into, instead of ``opensearch/`` in the |Fess|
       directory. ``bin/fess.in.sh`` does not look for OpenSearch outside that directory.
   * - ``--version <version>``
     - The OpenSearch version to install. The plugins are installed at the same version.
   * - ``--keep-bundled-plugins``
     - Keeps the bundled plugins (``opensearch-security-analytics`` and ``opensearch-performance-analyzer``) instead of removing them, leaving the download as shipped.

OpenSearch publishes official builds for Linux and Windows only. On other platforms, such as macOS,
the command exits with code ``1`` before downloading anything and suggests installing OpenSearch
with Homebrew and adding the plugins with ``install opensearch-plugins``, or using Docker.

.. warning::

   With ``plugins.security.disabled: true``, OpenSearch accepts requests without authentication.
   OpenSearch listens only on the loopback address unless ``network.host`` is set. Before it listens
   on any other address, configure the security plugin instead; see :doc:`security`.

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

Installs the four plugins |Fess| requires into an OpenSearch you already have, in place of running
its ``bin/opensearch-plugin install`` four times. ``--opensearch-home`` is the OpenSearch
installation directory and is required. ``--version`` sets the plugin version, which must match the
OpenSearch version.

A plugin that is already installed at the requested version is left as it is. When a plugin is installed at another version, for example on an OpenSearch home that still has the plugins of the previous release, the command still tries the other plugins, then names each such plugin with the installed and the requested version and the ``opensearch-plugin remove`` command, and exits with code ``1``. Remove those plugins and run the command again (see :doc:`upgrade`).

This command does not change ``opensearch.yml``. Add ``configsync.config_path`` and the other
settings yourself, as described in :doc:`install-linux` or :doc:`install-windows`.

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

Downloads Node.js, which the Playwright plugins need (``fess-crawler-playwright`` for the Playwright
crawler and ``fess-thumbnail-playwright`` for thumbnails), into ``nodejs/`` in the |Fess| directory.
``bin/fess.in.sh`` (``bin\fess.in.bat`` on Windows) finds it there and sets
``PLAYWRIGHT_NODEJS_PATH``. With ``--dest`` outside the |Fess| directory, the command prints the
``PLAYWRIGHT_NODEJS_PATH`` line to add to ``bin/fess.in.sh`` instead. ``--version`` selects another
Node.js version. See :doc:`../config/crawler-advanced` for the Playwright crawler.

A Windows service does not get the environment variables that ``fess.in.bat`` sets, so set ``PLAYWRIGHT_NODEJS_PATH`` as a system environment variable to use it in a service.

Initial Settings
================

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

Sets two values in ``fess_config.properties`` that ship with well-known defaults: the initial password of the ``admin`` user (``index.user.initial_password``, shipped as ``admin``) and the cipher key (``app.cipher.key``, shipped as ``___change__me___``). Run it once, before |Fess| starts for the first time. A key that the file does not contain is appended, with a comment saying that ``fess-setup`` added it.

The initial password is read when |Fess| creates the user index, at its first start. After that the ``admin`` account is stored in the index, so running ``init`` later does not change the password of the ``admin`` user.

The cipher key encrypts the passwords that |Fess| saves in the crawl and data store configurations, and a value saved under one key cannot be read under another. ``init`` therefore replaces the cipher key only while it is still the shipped value (or empty). A second run fails for that reason, without changing either value, unless you pass ``--force``.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``--admin-password <password>``
     - The initial password. Without it, ``init`` generates a random password of 16 letters and digits and prints it once, after ``Password of the admin user:``. The password is also written to the file in plain text. A password given on the command line is visible to other users of the machine. It must not be ``admin``, must not be empty, must not start or end with whitespace, and must not contain a control character. When ``app.password.algorithm`` is ``bcrypt`` (the default) or not set, it must also be no longer than 72 bytes in UTF-8.
   * - ``--cipher-key <key>``
     - The cipher key. Without it, ``init`` generates a random key of 32 letters and digits. A key you give must be 16, 24 or 32 characters of printable ASCII without spaces (the AES key lengths), and must not be the shipped value. Keep the key: values |Fess| saves under it cannot be read under another one.
   * - ``--config <file>``
     - The ``fess_config.properties`` to change. The default is ``app/WEB-INF/classes/fess_config.properties`` in the |Fess| directory; if the installation has no such file, as with the RPM and DEB packages, ``/etc/fess/fess_config.properties``.
   * - ``--force``
     - Replaces a cipher key that is no longer the shipped value. Values |Fess| saved under the old key cannot be read until ``rekey`` converts them.

``init`` exits with ``1`` and changes nothing when a value is not acceptable (see the options above), when the file named by ``--config`` does not exist, when the cipher key has already been changed and ``--force`` is not given, or when ``app.cipher.algorithm`` in the file is set to anything other than ``aes`` (``init`` sets a key for ``aes`` only). An unknown option, or an option without a value, exits with ``2``.

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

After ``app.cipher.key`` changes, values saved under the earlier key cannot be read. ``rekey`` encrypts them again with the key in use now. It converts:

- the passwords and ``{cipher}`` values of web and file authentications, crawl configurations and data store configurations
- the ``{cipher}`` values in ``system.properties``, such as the LDAP administrator password
- the favorites of logged-in users (the user code is made with the cipher key)

Search, click and chat logs are not rewritten, so analytics count a user as two across the key change.

Proceed as follows.

#. Back up the search engine data and ``system.properties``.
#. Stop |Fess|. Leave the search engine running.
#. Set a new key of 16, 24 or 32 ASCII characters as ``app.cipher.key`` in ``fess_config.properties``, or in the environment variable ``FESS_CONFIG_APP_CIPHER_KEY``.
#. Run ``bin/fess-setup rekey`` to see what would be converted. Nothing is written.
#. Run ``bin/fess-setup rekey --apply`` to convert.
#. Start |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``--apply``
     - Converts. Without it the command only reports.
   * - ``--old-key <key>``
     - The key the values were saved under. The default is the shipped value ``___change__me___``. A key given on the command line is visible to other users of the machine.
   * - ``--config <file>``
     - The ``fess_config.properties`` to read. The default is that of ``init``.
   * - ``--system-properties <file>``
     - The ``system.properties`` to convert. By default it is the one in ``FESS_CONF_PATH`` when that is set, else in ``app/WEB-INF/conf`` for the ZIP package and in ``/etc/fess`` for the RPM and DEB packages.
   * - ``--url <engine url>``
     - The URL of the search engine. Without it the environment variable ``SEARCH_ENGINE_HTTP_URL``, then ``search_engine.http.url``, is used.

The key and the connection settings of the search engine are read from ``fess_config.properties`` and from the ``FESS_CONFIG_*`` environment variables of the shell that runs the command. ``/etc/sysconfig/fess``, ``/etc/default/fess`` and ``bin/fess.in.sh`` are not read, so export what you set there first. ``system.properties`` belongs to each server: run the command on every server that keeps a password there. ``sudo`` may drop exported variables, so check the files and the URL the command prints.

With Docker, add ``FESS_CONFIG_APP_CIPHER_KEY`` to the environment of the |Fess| service and run the command in a new container while |Fess| is stopped. As the image does, the command reads ``fess_config.properties`` and ``system.properties`` from ``/opt/fess`` when they are there.

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

The new container does not see a ``system.properties`` that is not on a volume, and recreating the container loses that file, so enter the LDAP administrator password again afterwards.

A value neither key reads is left as it is and listed, and the command exits with status ``1``. Running it again does not change converted values. When the search engine has no |Fess| configuration index, nothing is changed. A backup or configuration export taken before the change holds values under the old key; run the command again after restoring one.

Managing Plugins
================

These commands work on the plugin directory ``app/WEB-INF/plugin`` of the |Fess| installation.
Restart |Fess| after installing, upgrading or removing plugins. Plugins can also be managed from
the System > Plugin page in the admin console; see :doc:`../admin/plugin-guide`.

``install plugin``, ``list plugins``, ``list installed``, ``upgrade plugins``, ``remove plugin`` and ``check`` accept ``--dest <dir>``. It names the plugin directory to use instead of ``app/WEB-INF/plugin``: the directory that holds the plugin jars itself, not its parent. A relative path is resolved from the current directory, not from the |Fess| directory. For ``install opensearch`` and ``install nodejs``, ``--dest`` is instead the directory the archive is extracted into.

``install plugin``, ``list plugins`` and ``upgrade plugins`` accept ``--repository <url>``. It takes
the version list, the jars and their checksums from that one Maven repository, such as an internal
mirror, instead of the default release and snapshot repositories and GitHub.

``--repository`` also accepts a URL that starts with ``file:///``. On a server with no route to the
Internet, put a copy of the Maven repository on the server and name that directory. Name the directory
that contains the directory of each plugin (``<name>/maven-metadata.xml`` and so on), the place that
corresponds to ``https://maven.codelibs.org/release/org/codelibs/fess/`` of the default repository.
Versions are resolved and checksums are verified the same way as with an HTTP repository.

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

A scheme other than ``http``, ``https`` and ``file``, or a URL without a scheme, is refused with a
one-line error.

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Installs one or more |Fess| plugins, for example ``fess-script-groovy`` or ``fess-ds-git``. A name
without a version installs the newest version built for this |Fess|. ``<name>:<version>`` pins the
version of that plugin, and ``--version`` is the version for every name that has none of its own.
The previously installed version of a plugin is deleted once the new one has been installed.

A jar comes from the plugin's GitHub release, or from the Maven repository when the release has no
such asset, and is checked against the SHA-1 checksum the Maven repository publishes. A development
build of |Fess| also installs the snapshot builds of its own line, and prefers them.

See :doc:`../admin/plugin-guide` for examples.

Only the plugin types that |Fess| loads can be installed: names that start with ``fess-ds-``,
``fess-ingest-``, ``fess-script-``, ``fess-webapp-``, ``fess-thumbnail-``, ``fess-crawler-``,
``fess-llm-``, ``fess-storage-`` or ``fess-sso-``, the same ones ``list plugins`` shows. Any other name
(``fess-theme-*``, or a library such as ``fess`` or ``fess-crawler``) is refused with a one-line error
and exit code 2 before anything is downloaded. If one of several names is refused, none of them is
installed. Install a theme with ``install theme``.

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

Lists the plugins published for this |Fess|, and marks the installed ones with
``(installed: <version>)``. Plugins that are installed but not published in the repository, such as
a locally built jar, are listed separately. A development build of |Fess| lists the snapshot
repository as well.

A plugin that the repository publishes but has no build for this |Fess| line is marked ``(no build for <line>)``, for example ``(no build for 15.11)``. ``install plugin`` refuses such a plugin. Nothing is marked when the published versions of a plugin cannot be read.

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

Lists the installed plugins and their versions, without contacting the repository.

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

Reinstalls every installed plugin at the version that fits this |Fess|. A plugin that is already at
that version is left as it is. The plugins in ``app/WEB-INF/plugin`` are built for one |Fess|
release, so run this command after upgrading |Fess|.

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

Deletes the installed jars of the named plugins. A name that is not installed is reported, and does
not change the exit code.

.. _fess-setup-offline:

Without Internet Access
-----------------------

``install plugin``, ``list plugins`` and ``upgrade plugins`` get plugins from repositories on the
Internet. The install page under System > Plugin in the admin console also gets the list of
installable plugins from the repositories (``plugin.repositories``), so it cannot show the list where
there is no outside access.

In such an environment, bring in the plugin jars:

1. Where there is Internet access, download the |Fess| ZIP package and the jars of the plugins you need.
   A jar can be downloaded from
   ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar``.
   Choose the version for this |Fess| (15.11.x for |Fess| 15.11).
2. In the target environment, extract the ZIP and put the jars in ``app/WEB-INF/plugin/``. After |Fess|
   starts, you can also upload them on the "Local" tab of the plugin install page in the administration
   screen; see :doc:`../admin/plugin-guide`.
3. Start |Fess|. If you put the jars there while it was running, restart it.

Instead of bringing in each jar, you can also copy the needed part of the Maven repository (the
``org/codelibs/fess/<name>/`` directories) to the server and install with ``install plugin`` and
``--repository file:///...``. The checksums are verified in this case too.

Managing Themes
===============

These commands work on the theme directory ``app/themes`` of the |Fess| installation. Restart
|Fess| after installing or removing a theme, or click [Reload] on the System > Theme page. Themes
can also be uploaded from that page; see :doc:`../admin/theme-guide`.

``install theme``, ``list themes`` and ``remove theme`` accept ``--dest <dir>`` in the same way, naming the theme directory to use instead of ``app/themes``.

A theme's version is the |Fess| line it targets, so ``15.11.0`` is a theme for |Fess| 15.11. A name
without a version therefore resolves to the theme built for this |Fess|, the same way a plugin
version does.

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Installs one or more themes, for example ``docuforge`` or ``voicebox``. A name without a
version installs the newest one built for this |Fess|. ``<name>:<version>`` pins the version of
that theme, and ``--version`` is the version for every name that has none of its own.

The archive is checked against the SHA-1 checksum the Maven repository publishes, and extracted
into ``app/themes/<name>``. A theme already installed under that name is kept as a backup for the
same period as one replaced from the admin console (default 7 days,
``theme.upload.attic.retention.days``).

The download, the extraction and the manifest check all happen before anything installed is
touched, so a theme that is already there survives a failed install. An archive whose
``theme.yml`` names a different theme is rejected.

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

Lists the themes published for this |Fess|, and marks the installed ones with
``(installed: <version>)``. Themes that are installed but not listed by the repository are shown
separately.

The list is read from the repository's directory index, which is generated periodically. When it
cannot be read, the command reports the URL it tried and still lists the installed themes: a theme
can be installed by naming it whether or not the index lists it.

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

Deletes the named themes from ``app/themes``, keeping each as a backup for the retention period. A
name that is not installed is reported, and does not change the exit code.

If a removed theme was the default, |Fess| falls back to the bundled ``bootstrap`` theme until
another one is chosen.

Checking an Installation
========================

list
----

::

    $ bin/fess-setup list

Shows the components that ``install`` downloads, ``opensearch`` and ``nodejs``, with the version of
each.

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

Reports on the installation, one line per check, each marked ``OK``, ``WARN`` or ``FAIL``:

- The search engine: whether it is reachable, its version (a warning when the nodes report
  different versions), whether the four plugins |Fess| requires are installed in it, and whether
  ``configsync`` responds.
- |Fess|: whether the plugin directory exists and is writable, each installed plugin (a failure for
  a plugin built for another |Fess| release and for a plugin installed in two versions), and
  whether Node.js is installed in ``nodejs/`` in the |Fess| directory.

The version is also a warning when the engine runs another version than the one whose plugins
``install opensearch-plugins`` installs without ``--version``. To install the plugins into such an
engine, pass ``--version <engine version>`` to that command.

With ``search_engine.type`` set to ``vanilla`` or ``aws``, the
command checks for the ``analysis-kuromoji``, ``analysis-nori``, ``analysis-smartcn`` and k-NN
plugins instead of the four plugins and ``configsync``, and does not compare the engine version with a plugin version. It
reads the type from the ``SEARCH_ENGINE_TYPE`` environment variable in the Docker image, then from
``FESS_CONFIG_SEARCH_ENGINE_TYPE``, then from ``fess_config.properties``. It does not see a
``-Dfess.config.search_engine.type`` added to ``FESS_JAVA_OPTS``, so set the type in
``fess_config.properties`` if you use ``check`` (see :doc:`../config/search-engine-type`).
With ``aws``, a missing plugin is a warning rather than a failure. When ``fess_config.properties``
cannot be read, the command warns and checks as ``default``.

The engine URL is ``--url``, otherwise the ``SEARCH_ENGINE_HTTP_URL`` environment variable,
otherwise ``search_engine.http.url`` in ``fess_config.properties`` (``http://localhost:9200`` by
default). It signs in with ``search_engine.username`` and ``search_engine.password`` and trusts the
certificates of ``search_engine.http.ssl.certificate_authorities``; as with ``rekey``, the
``FESS_CONFIG_*`` environment variables work too. ``bin/fess-setup`` does not read ``bin/fess.in.sh``, so pass
``--url`` when OpenSearch is somewhere else. A missing Node.js is only reported, unless
``--playwright`` is given, which makes it a failure.
A |Fess| started by ``bin/fess`` prefers the ``SEARCH_ENGINE_HTTP_URL`` of ``bin/fess.in.sh`` to
``search_engine.http.url``, so check the URL on the ``Engine`` line.

The command exits with code ``0`` when no check failed, even if some produced warnings, and with
code ``1`` otherwise.
