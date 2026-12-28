==================
Upgrade Procedure
==================

This page describes the procedures for upgrading |Fess| from a previous version to the latest release.

.. warning::

   **Important Notes Before Upgrade**

   - Always create a backup before upgrading
   - It is strongly recommended to validate the upgrade in a test environment first
   - Services will be stopped during the upgrade, so schedule appropriate maintenance time
   - Configuration file formats may have changed depending on the version

Supported Versions
==================

This upgrade procedure supports upgrades between the following versions:

- |Fess| 14.x → |Fess| 15.8
- |Fess| 15.x → |Fess| 15.8

.. important::

   |Fess| 14.x supports the OpenSearch 2.x series, while |Fess| 15.8 supports OpenSearch 3.8.0.
   Because the OpenSearch plugins for |Fess| must exactly match the OpenSearch version, upgrading
   from 14.x also requires a major version upgrade of OpenSearch.
   See :ref:`upgrade-opensearch` for details.

.. note::

   When upgrading from older versions (13.x or earlier), a phased upgrade may be necessary.
   For details, check the release notes.

Pre-Upgrade Preparation
=======================

Verify Version Compatibility
-----------------------------

Verify the compatibility between the upgrade target version and the current version.

- `Release Notes <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - |Fess| 15.8 system requirements (Java and OpenSearch versions)

Plan Downtime
-------------

The upgrade process requires system shutdown. Plan downtime considering the following:

- Backup time: 10 minutes to several hours (depending on data volume)
- Upgrade time: 10 to 30 minutes
- Verification time: 30 minutes to 1 hour
- Reserve time: 30 minutes

**Recommended Maintenance Time**: Total 2 to 4 hours

Step 1: Data Backup
===================

Back up all data before upgrading.

Configuration Data Backup
--------------------------

1. **Backup from Admin Screen**

   Log in to the admin screen and click "System Info" → "Backup".

   The backup page lists the following configuration data as individual items.
   Click each row to download it (these are individual files per item, not a single ZIP; there is
   no bulk-download feature, so download the items you need one at a time).

   - ``fess_basic_config.bulk`` - Configuration indices (19 indices covering crawl settings,
     scheduler, labels, key matches, roles, web/file authentication, and so on)
   - ``fess_config.bulk`` - The same 19 indices plus runtime data such as crawling information,
     failure URLs, job logs, and the thumbnail queue (25 indices in total)
   - ``fess_user.bulk`` - Users, roles, and groups
   - ``system.properties`` - System settings, including general configuration
   - ``fess.json`` - Index settings (shard count, ``index.knn``, and so on)
   - ``doc.json`` - Document mapping (field definitions)

   .. note::

      ``fess_config.bulk`` already includes everything in ``fess_basic_config.bulk``. For a
      configuration backup before upgrading, ``fess_basic_config.bulk``, ``fess_user.bulk``, and
      ``system.properties`` are sufficient.

   .. note::

      Log data such as search logs and click logs (``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson``) can also be downloaded from the same page.
      They are not needed if you only want to back up the configuration. Note that these
      ``*.ndjson`` files cannot be restored by uploading them on the backup page (see "Rollback
      Procedure").

2. **Configuration File Backup**

   TAR.GZ/ZIP version::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   RPM version::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   DEB version::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess`` (RPM version) and ``/etc/default/fess`` (DEB version) are
      environment variable files that set values such as ``FESS_PORT``, ``FESS_HEAP_SIZE``,
      ``SEARCH_ENGINE_HTTP_URL``, and ``FESS_DICTIONARY_PATH``. For the TAR.GZ/ZIP version, the
      equivalent settings are in ``bin/fess.in.sh``.

3. **Customized Configuration Files**

   If you have customized configuration files, back up those as well::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` is the log configuration for the |Fess| main (web)
      process. Child processes such as the crawler use separate files (for example,
      ``app/WEB-INF/env/crawler/resources/log4j2.xml``, one each for ``crawler``, ``suggest``,
      ``thumbnail``, and ``chunk`` — four in total), so back those up too if you have customized
      them.

Index Data Backup
-----------------

Back up OpenSearch index data.

Method 1: Use Snapshot Feature (Recommended)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Back up the index using OpenSearch snapshot feature.

.. note::

   To register a filesystem (``fs``) repository, you must first specify the backup destination
   directory in ``path.repo`` in OpenSearch's ``opensearch.yml`` and restart OpenSearch.

1. Configure repository::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. Create snapshot::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. Verify snapshot::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

Also save the dictionary directory, the one that ``configsync.config_path`` names. A rollback needs its files.

Method 2: Backup Entire Directory
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Stop OpenSearch and back up the data directory.

RPM/DEB version::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

The third command checks the archive: if it prints no path that starts with ``var/lib/opensearch/nodes/``, make the archive again.

The packages keep the data directly in ``/var/lib/opensearch``, so an archive made with the command that this guide gave before (``/var/lib/opensearch/data``) holds no index data. Use your own path if ``path.data`` differs. If ``configsync.config_path`` is outside ``/var/lib/opensearch``, add that directory to the command.

Docker Version Backup
---------------------

OpenSearch data is stored in Docker volumes. ``compose-opensearch3.yaml`` defines two volumes:
``search01_data`` for index data and ``search01_dictionary`` for dictionary files.

.. note::

   The actual volume names are prefixed with the Compose project name (by default, the name of
   the directory containing the Compose files). Check the exact names with::

       $ docker volume ls

Stop the containers, then back up the volumes. Specify the actual volume name, including the
prefix, for ``-v`` in ``docker run``::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   If you specify ``-v`` with the unprefixed name ``search01_data``, Docker does not reference the
   existing volume — it creates a new, empty volume with the same name instead. The command does
   not report an error, and an archive with empty contents is created, so it can look as though
   the backup succeeded.

.. note::

   The |Fess| main container (``fess01``) has no dedicated volume of its own, so the two volumes
   above are the only backup targets. However, general settings changed from the admin UI and
   plugins installed from the admin UI are stored only inside the container and are lost when the
   container is recreated. Persist these instead by specifying them via ``FESS_JAVA_OPTS`` or
   ``FESS_PLUGINS`` in the Compose file.

Step 2: Stop Current Version
=============================

.. _upgrade-dictionary-paths:

**Before you stop OpenSearch: dictionary files outside its configuration directory**

Skip this unless you use the TAR.GZ/ZIP or RPM/DEB version and ``configsync.config_path`` points outside the configuration directory of OpenSearch, as the installation instructions up to 15.7 described (``/var/lib/opensearch/data/config/``, or ``data/config/`` of OpenSearch). The Docker version keeps the dictionary files in the configuration directory.

The settings of an existing index hold the path of each dictionary file. OpenSearch 3.8.0 and later cannot open an index whose paths are outside the configuration directory: the index stays red with ``Resource path must be inside config directory``. Change the paths on the old OpenSearch while it is still running, because the new one refuses to change them.

1. Stop |Fess| with the commands below, and leave OpenSearch running.

2. Copy the dictionary files into ``dictionary/`` under the configuration directory of OpenSearch. For the RPM/DEB version::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   For the ZIP version::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. List the indices that use the old directory. Set ``OLD`` to the old directory: the value that ``FESS_DICTIONARY_PATH`` had when the indices were created, with the trailing slash. On Windows, that value is on the ``-Dfess.dictionary.path`` line of ``bin\fess.in.bat``. ``NEW`` is relative to the configuration directory of OpenSearch. The commands need a bash or zsh shell, ``curl`` and ``jq``::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. Change the paths. Each index is closed, updated and opened again, and each request answers ``"acknowledged":true``::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   Run the commands of item 3 again: they must print nothing. If a settings request is refused, the index is opened again with its old paths: fix the cause and repeat item 4. Should ``GET /_cat/indices`` show an index as ``close``, send ``POST /<index>/_open``.

5. Stop OpenSearch and go on with the upgrade. Do not change dictionaries until the new |Fess| runs, because the old settings still write them to the old directory, which these indices no longer read. With the ZIP version, after you install the new OpenSearch, copy ``config/dictionary/`` of the old one to the same place in the new one. If you go back to the old OpenSearch without restoring the data, set ``configsync.config_path`` and ``FESS_DICTIONARY_PATH`` to the new directory, because the indices now read the files there.

**If OpenSearch 3.8.0 or later is already running and these indices are red**

Their paths cannot be changed there. Restore them with new paths from the snapshot that you took in Step 1 (Method 1). Keep |Fess| stopped, and move the dictionary directory first (item 3 of Step 4): the files must be in ``dictionary/`` under the configuration directory, ``configsync.config_path`` must point to it, and OpenSearch must be restarted after that change. The snapshot repository ``fess_backup`` must be registered. Run the commands of item 3 above with ``OLD`` still set to the old directory, not to the new one, then::

    $ while read -r index; do
        curl -s "http://localhost:9200/_snapshot/fess_backup/snapshot_1" \
          | jq -e --arg index "$index" '.snapshots[0] | .state == "SUCCESS" and ((.indices | index($index)) != null)' > /dev/null \
          || { echo "$index: not in the snapshot"; continue; }
        curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
          | jq -c --arg old "$OLD" --arg new "$NEW" --arg index "$index" \
            'select($old != "" and $new != "") | {indices: $index, include_global_state: false, index_settings: (.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old)))} | select(.index_settings != {})' > restore.tmp
        [ -s restore.tmp ] || { echo "$index: skipped"; continue; }
        mv restore.tmp "restore-$index.json"
        curl -X DELETE "http://localhost:9200/$index"
        curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-$index.json"
      done < indices.txt

For each index, the commands save the request in ``restore-<index>.json``, delete the index and restore it from the snapshot. An index that the snapshot does not hold is not deleted. Documents indexed after the snapshot are not restored, so crawl them again. Without such a snapshot, go back to the old version with the rollback procedure of this guide and follow the steps above.

Each restore must answer ``"failed":0``, and ``GET /_cluster/health`` must not be ``red`` afterwards. If not, fix the cause, such as a dictionary file that is missing from ``dictionary/``, and restore that index again with its saved request::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**Stop the current version**

Stop |Fess| and OpenSearch.

The TAR.GZ/ZIP version does not include a stop script. If you started ``bin/fess`` with the
``-p`` option, stop it using the PID file::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

If you started it without ``-p``, find the process ID and ``kill`` it manually (``-d`` alone does
not create a PID file).

RPM/DEB version (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

Step 3: Install New Version
============================

The procedure varies depending on the installation method.

TAR.GZ/ZIP Version
------------------

1. Download and extract the new version::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.8.0/fess-15.8.0.zip
       $ unzip fess-15.8.0.zip

   .. note::

      |Fess| archives are distributed only in ZIP format (``fess-15.8.0.tar.gz`` is not
      provided).

2. Copy configuration from the old version::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.8.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.8.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.8.0/bin/

3. If you have customizations, also copy the following::

       # Log configuration
       $ cp /path/to/old-fess/app/WEB-INF/classes/log4j2.xml /path/to/fess-15.8.0/app/WEB-INF/classes/
       # Installed plugins
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.8.0/app/WEB-INF/plugin/
       # Theme
       $ cp -r /path/to/old-fess/app/themes/. /path/to/fess-15.8.0/app/themes/

   .. warning::

      Do not copy JSPs (``app/WEB-INF/view/``) edited via "Design" in the admin UI as-is. If
      their structure differs from the JSPs in the new version, pages may not render correctly.
      Reapply your changes to the new version's JSPs instead.

4. If you are using the embedded OpenSearch (starting ``bin/fess`` without setting
   ``SEARCH_ENGINE_HTTP_URL``), also copy the index data::

       $ cp -r /path/to/old-fess/es/data/. /path/to/fess-15.8.0/es/data/

5. Verify configuration differences and adjust as necessary

RPM/DEB Version
---------------

Install the new version package::

    # RPM
    $ sudo rpm -Uvh fess-15.8.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.8.0.deb

.. note::

   For the RPM version, the configuration files under ``/etc/fess/*`` are registered as
   ``%config(noreplace)``, so they are retained across upgrades (the new default files are placed
   alongside them with a ``.rpmnew`` suffix). If new configuration options have been added,
   manual adjustment may be necessary.

.. warning::

   For the DEB version, ``/etc/fess/*`` is not registered as a conffile (the only conffiles are
   ``/etc/default/fess``, ``/etc/init.d/fess``, and ``/usr/lib/systemd/system/fess.service``).
   As a result, running ``dpkg -i`` overwrites files such as ``/etc/fess/fess_config.properties``
   with the new version's files. Reapply the configuration you backed up in Step 1 after
   upgrading. Note that ``/etc/fess/system.properties`` is a runtime-generated file not included
   in the package, so it is not overwritten.

Docker Version
--------------

1. Obtain Compose files for the new version::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.8.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.8.0/compose/compose-opensearch3.yaml

2. Pull new images::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

Step 4: Upgrade OpenSearch
==========================

|Fess| 15.8 supports OpenSearch 3.8.0. If the OpenSearch you connect to is older than that,
upgrade it using the following procedure.

.. note::

   This procedure applies when you are managing OpenSearch manually on a TAR.GZ/ZIP or RPM/DEB
   installation. For the Docker version, pulling the new image in Step 3 updates OpenSearch and
   its plugins together, so this step is not required.

.. important::

   Regardless of whether you use chunk-vector search (semantic search), |Fess| 15.8 always
   includes ``index.knn`` in the search index settings and ``content_chunk_vector`` (a
   ``knn_vector`` type) in the mapping. Because of this, the OpenSearch you connect to **must
   have the k-NN plugin installed**.

   - It is bundled with the standard OpenSearch distribution and the Docker version's image.
   - **It is not included in the minimal distribution, so creating a new index fails and** |Fess|
     **cannot start.**
   - The index settings also always send ``knn.derived_source.enabled``. An older OpenSearch
     that does not recognize this setting fails to create the index regardless of whether the
     k-NN plugin is present.

   See "Prerequisites" in :doc:`../config/search-semantic` for details.

.. warning::

   Be careful when performing major version upgrades of OpenSearch.
   Index compatibility issues may occur.
   |Fess| 14.x uses the OpenSearch 2.x series, so upgrading from 14.x always falls into this
   case.

1. Install the new version of OpenSearch

2. Reinstall plugins::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-analysis-fess:3.8.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-analysis-extension:3.8.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-minhash:3.8.0
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install org.codelibs.opensearch:opensearch-configsync:3.8.0

   .. note::

      The version of these plugins must match the version of OpenSearch you use. |Fess| 15.8
      supports OpenSearch 3.8.0. Installation fails if the versions do not match.

3. Move the dictionary directory under the OpenSearch configuration directory

   OpenSearch 3.8.0 and later refuse to create an index when dictionary files are outside the OpenSearch configuration directory.
   If, following the earlier instructions, ``configsync.config_path`` points outside the configuration directory, such as ``/var/lib/opensearch/data/config/`` (``/path/to/opensearch/data/config/`` for the ZIP version),
   |Fess| cannot create its indices and does not start.
   For the RPM/DEB version, copy the dictionary files to ``/etc/opensearch/dictionary/`` as follows::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   Then change both ``configsync.config_path`` in ``/etc/opensearch/opensearch.yml`` and ``FESS_DICTIONARY_PATH`` of |Fess| (``/etc/sysconfig/fess`` for the RPM version, ``/etc/default/fess`` for the DEB version) to ``/etc/opensearch/dictionary/``.
   For the ZIP version, use ``config/dictionary/`` of OpenSearch. For details, see :doc:`install-linux`.

   Indices that exist already keep the old paths. Change them before Step 2: see :ref:`dictionary paths of existing indices <upgrade-dictionary-paths>`.

4. Start OpenSearch::

       $ sudo systemctl start opensearch.service

Step 5: Start New Version
==========================

TAR.GZ/ZIP version::

    $ cd /path/to/fess-15.8.0
    $ ./bin/fess -d -p /path/to/fess-15.8.0/fess.pid

.. note::

   Specifying ``-p`` creates a PID file, which lets you stop |Fess| the next time with
   ``kill $(cat /path/to/fess-15.8.0/fess.pid)``.

RPM/DEB version::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker version::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Step 6: Verify Operation
=========================

1. **Check Logs**

   Verify there are no errors.

   TAR.GZ/ZIP version::

       $ tail -f /path/to/fess/logs/fess.log

   RPM/DEB version::

       $ sudo tail -f /var/log/fess/fess.log

   Docker version::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      The same log directory also contains ``fess-crawler.log`` for crawl processing,
      ``audit.log`` for authentication and admin operations, and ``searchlog.log`` for search
      requests.

2. **Access Web Interface**

   Access http://localhost:8080/ in a browser.

3. **Log in to Admin Screen**

   Access http://localhost:8080/admin and log in with the administrator account.

4. **Check the Version**

   In the admin UI, click "System Info" → "Config Info" and confirm that ``fess.version``
   shown under "System Properties" reflects the new version.

5. **Verify Search Operation**

   Execute a search on the search screen and verify results are returned normally.

Step 7: Recreate Index (Recommended)
=====================================

For major version upgrades, it is recommended to recreate the index.

.. note::

   The steps below re-run the crawl; they do not update the index mapping (field definitions).
   If you need a re-index that updates the mapping — for example, to newly enable chunk-vector
   search (semantic search) — separately run "Re-indexing" under "System Info" → "Maintenance" in
   the admin UI. See :ref:`semantic-search-migration` (in :doc:`../config/search-semantic`) for
   details.

1. Verify existing crawl schedules
2. Execute "Default Crawler" from "System" → "Scheduler"
3. Wait for crawl to complete
4. Verify search results

.. warning::

   Re-indexing rebuilds the index with the new mapping, so it fails on an OpenSearch without the
   k-NN plugin. Review the notes in Step 4.

15.8-Specific Migration Tasks
=============================

If you are upgrading from 15.7 or earlier to 15.8, the following tasks may be required depending
on which features you use.

If You Were Using Semantic Search
---------------------------------

The ``fess-webapp-semantic-search`` plugin, which provided semantic search in 15.7 and earlier,
is no longer needed (deprecated) because this functionality is now integrated into the core in
15.8. You need to remove the plugin, remove ``-Dfess.semantic_search.*`` and
``-Drank.fusion.searchers=default,semantic``, and detach the old ingest pipeline. For the
procedure, see :ref:`semantic-search-migration` (in :doc:`../config/search-semantic`).

If You Were Using AI Search Mode (RAG)
--------------------------------------

Starting with 15.8, AI search mode (RAG) functionality has been split out into plugins such as
``fess-llm-ollama``, ``fess-llm-openai``, and ``fess-llm-gemini``. Install the plugin that
corresponds to the provider you use from "System" → "Plugins" in the admin UI.

If You Were Using SPNEGO (Windows Integrated Authentication)
------------------------------------------------------------

Starting with 15.8, a SPNEGO login is rejected when the Kerberos realm of the client principal
differs from the server realm. If your users log in from a child domain of an AD domain tree or
from a trusted forest, list those realms in ``spnego.allowed.realms``, separated by commas, from
"System" → "General" in the admin UI or in ``app/WEB-INF/conf/system.properties``. Otherwise
users who could log in up to 15.7 are rejected with ``Kerberos realm is not allowed``. For
details, see :doc:`../config/sso-spnego`.

The coded defaults of ``spnego.allow.unsecure.basic`` and ``spnego.allow.localhost`` also changed
from ``true`` to ``false`` in 15.8. An installation where these keys are absent from
``app/WEB-INF/conf/system.properties`` inherits the stricter behavior on upgrade. In particular,
with ``spnego.allow.unsecure.basic=false`` the SPNEGO library only offers Basic authentication for
requests where ``HttpServletRequest#isSecure()`` returns ``true``, so behind a reverse proxy that
terminates TLS and forwards plain HTTP, clients that used to fall back to Basic authentication can
no longer log in. Set ``tomcat.secure=true`` in ``tomcat_config.properties`` in that case; see
:doc:`../config/sso-spnego` for details.

.. warning::

   A coded default only applies while the key is absent, and "System" → "General" in the admin UI
   writes every ``spnego.*`` key each time you save. An installation that ever pressed Update on
   that screen under 15.7 therefore still has ``spnego.allow.unsecure.basic=true`` and
   ``spnego.allow.localhost=true`` stored, so upgrading to 15.8 does not harden it: the permissive
   behavior is kept silently, and 15.8 only records a warning in ``fess.log`` when SPNEGO is
   initialized. Open "System" → "General" in the admin UI (or edit ``system.properties``) and
   turn both off deliberately. ``spnego.allow.localhost=true`` is the more dangerous of the two,
   because the SPNEGO library then authenticates same-host requests as the server OS user with no
   Kerberos verification at all, which is unsafe behind a same-host reverse proxy.

If You Were Using SAML Authentication (SSO)
-------------------------------------------

Starting with 15.8, |Fess| binds every SAML response to the ID of the AuthnRequest it sent, so
IdP-initiated (unsolicited) SSO no longer works. A login started from a |Fess| tile in an IdP
portal, such as the Okta dashboard or the Microsoft Entra ID "My Apps" portal, has no AuthnRequest
to match against and is rejected. It worked up to 15.7 because |Fess| bounced the unmatched
response back to the IdP and the IdP immediately returned a solicited assertion. If you place a
tile on the IdP side, point it at the |Fess| ``/sso/`` endpoint so that the login is SP-initiated.

The IdP also returns the assertion as a cross-site POST, so ``tomcat.sameSiteCookies`` in
``tomcat_config.properties`` must be set to ``none``. With the shipped default ``lax`` the session
cookie is not sent on that request and the SAML login cannot complete. This file is located in
``lib/classes/`` for the ZIP package and in ``/etc/fess/`` for the DEB/RPM packages, and |Fess|
must be restarted after the change. Browsers only accept ``none`` on a cookie that also carries
the ``Secure`` attribute, so |Fess| must be served over HTTPS. Up to 15.7 the same
misconfiguration did not produce a clean error but an endless redirect loop back to the IdP, so
check the setting even on a site that appeared to work; 15.8 fails once instead of looping. For
details, see :doc:`../config/sso-saml`.

If You Were Using Microsoft Entra ID (Azure AD)
-----------------------------------------------

Starting with 15.8, the response mode requested from the authorization endpoint defaults to
``query`` instead of ``form_post``. Up to 15.7 the callback was returned as a cross-site POST,
and the |Fess| default ``tomcat.sameSiteCookies = lax`` does not send the session cookie with
such a request, so ``tomcat.sameSiteCookies = none`` was required. If you set ``none`` only for
that reason, you can restore the default. To keep the previous behaviour, set
``entraid.response.mode=form_post`` and leave ``tomcat.sameSiteCookies = none`` in place.
Browsers only accept ``none`` on a cookie that also carries the ``Secure`` attribute, so that
path requires |Fess| to be served over HTTPS as well.

Starting with 15.8, |Fess| also resolves the user's group and role membership in the background
after login completes, instead of blocking the login on Microsoft Graph. Until resolution
finishes — or if it does not fully succeed — the user holds only their own user-level permission
and whatever ``entraid.default.groups`` and ``entraid.default.roles`` provide. With neither of
those set, which is the shipped default, a search made in that window returns no documents at all,
because a crawling configuration created with the shipped defaults grants ``{role}guest`` and a
logged-in user does not hold that role. The search screen says so while resolution is in progress,
and says something different if it did not fully succeed — the resolution counts as failed unless
both the direct membership lookup and the nested group walk succeeded. Resolution is retried
whenever the access token is renewed, and a later success clears the message, so a failure is not
final for a session that outlives the token; to retry straight away, log out and log in again. For
details, see :doc:`../config/sso-entraid`.

One consequence of resolving in the background: until it lands, the user's resolved roles are not
yet known. An administrator is therefore redirected to the search screen instead of the admin
dashboard, and opening an administration page during that window returns them to the search
screen. The window is up to about a second of scheduling delay plus the Microsoft Graph calls
themselves — one for the direct memberships, then one more for each of those groups to walk the
nested groups, issued one after another on a cold cache — so it grows with the number of groups
the user belongs to. Access is only ever refused, never granted, in that window, and it needs no
configuration to get past: authorization is evaluated again on every request of the same session,
so once resolution has landed the administration screens open normally, without logging in again.

.. warning::

   Do not shorten that window by putting the |Fess| administrator role in
   ``entraid.default.roles``. That property is a single global value that |Fess| applies to every
   Entra ID user at login and re-applies on every later resolution, so it would give every user in
   the tenant permanent |Fess| administrator rights.

If You Use LDAP / Active Directory
----------------------------------

From 15.8, the permission name of a group or role is the value of the entry's RDN rather than a
slice of the DN text. A group whose CN contains a character the DN escapes -- a comma is the
common one -- therefore gets a different permission name than it did in 15.7.

.. list-table::
   :header-rows: 1

   * - Group entry DN
     - Permission name up to 15.7
     - Permission name in 15.8
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

Up to 15.7 several groups agreeing up to the comma collapsed onto one permission name, so members
of ``Sales, EMEA`` and ``Sales, APAC`` could read each other's documents and those of the ``Sales``
group. In 15.8 each gets its own permission name and that cross-group access does not happen.

In exchange, **documents indexed under the old permission name are no longer visible to members of
that group**. If a crawling configuration's permission setting holds an old permission name, update
it to the new one and crawl (or reindex) again. If you use no group whose CN contains a comma or
another escaped character, no permission name changes.

Change to ``ldap.role.search.user.enabled``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Up to 15.7 the permission derived from the user name (``role.search.user.prefix`` followed by the
user name) was granted even with ``ldap.role.search.user.enabled=false``. From 15.8 the setting
takes effect and the permission is not granted when it is off.

In a deployment that sets it to ``false``, users lose the permission named after themselves after
the upgrade, so documents permissioned to an individual user stop matching for that user. To keep
the previous behaviour, restore the shipped default of ``true``.

If You Changed the /api/v2 Configuration Keys
------------------------------------------------

In 15.8, four configuration keys lost their ``api.v2.`` prefix. Their values, defaults and
behaviour are unchanged, but **no backward-compatible alias is kept**: a setting left under its
old name is ignored without any warning, and the shipped default takes effect instead.

.. list-table::
   :header-rows: 1

   * - Up to 15.7
     - 15.8
     - Default
   * - ``api.v2.chat.stream.keepalive.interval.ms``
     - ``api.chat.stream.keepalive.interval.ms``
     - ``15000``
   * - ``api.v2.param.max.length``
     - ``api.param.max.length``
     - ``1000``
   * - ``api.v2.param.max.array.size``
     - ``api.param.max.array.size``
     - ``100``
   * - ``api.v2.click.max.rt``
     - ``api.click.max.timestamp``
     - ``9999999999999``

If you set any of these in ``fess_config.properties`` or as a ``-Dfess.config.<key>`` JVM
argument, rename them. Only an explicit setting is affected; an installation that never changed
them needs no action.

The first key controls how often a keep-alive frame is sent while ``POST /api/v2/chat/stream``
is waiting for the model, so AI search mode is where a lost setting becomes visible. The last
key was renamed for accuracy as well: it bounds the ``rt`` value a click log may carry, which is
a timestamp rather than a response time.


Updating Plugin Versions
------------------------

Plugins installed under ``app/WEB-INF/plugin/`` need to be replaced with versions matching your
|Fess| version. If you specify ``FESS_PLUGINS`` in the Docker version, update the version part,
for example to ``fess-ds-wikipedia:15.8.0``.

Rollback Procedure
==================

If the upgrade fails, you can rollback with the following procedure.

Step 1: Stop New Version
-------------------------

::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Step 2: Restore Old Version
----------------------------

Restore configuration files and data from backup.

For RPM/DEB version::

    $ sudo rpm -Uvh --oldpackage fess-<old-version>.rpm

Or::

    $ sudo dpkg -i fess-<old-version>.deb

Step 3: Restore Data
---------------------

.. warning::

   **If the dictionary directory was outside the OpenSearch configuration directory before the upgrade, go back to the OpenSearch version you used before, not to 3.8.0 or later.** The guides for 15.7 and earlier put ``configsync.config_path`` under the data directory, so this applies to installations made as they describe, and it then overrides any other OpenSearch version that this procedure names. OpenSearch 3.8.0 and later refuse files outside their configuration directory, so the indices that use the dictionaries stay red after a restore there (``Resource path must be inside config directory``).

   If you kept the old OpenSearch as it was, data directory included, start it again: no restore is needed. Otherwise give the older OpenSearch, with the plugins of its own version, an empty data directory and set ``configsync.config_path`` to its old value. Emptying the data directory removes the dictionary files, and an index restored without them stays red, so before you restore, copy them back from where the upgrade moved them. If you changed dictionaries after the upgrade, take the files from a backup made before it instead. For the RPM/DEB version::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   For the ZIP version, copy ``config/dictionary/`` of the newer OpenSearch. Then restore as described below.

Restore from snapshot. OpenSearch must be running and |Fess| stopped:

1. Start OpenSearch::

       $ sudo systemctl start opensearch.service

   With the TAR.GZ/ZIP version, start it with ``bin/opensearch -d`` in the OpenSearch directory (``bin\opensearch.bat`` on Windows).

   Before you delete anything, check that the snapshot is there and that its ``state`` is ``SUCCESS``. On an OpenSearch where the repository is not registered, such as one with an empty data directory, register it first (see "Step 1: Data Backup")::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. A snapshot cannot be restored over an index that exists, so delete every |Fess| index first,
   including the ones created after the upgrade (for example by re-indexing), and the ``configsync``
   index that the OpenSearch plugin creates. If you delete only the indices that are in the
   snapshot, an index created by re-indexing stays behind, ``fess.search`` points at two indices,
   and the old |Fess| does not start::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   Run the second command for each index that the first one lists.

3. Restore the snapshot, naming the indices to restore::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   A snapshot taken as in Step 1 holds every index of the cluster, including system indices of OpenSearch plugins such as ``.plugins-ml-config`` or ``.opensearch-sap-log-types-config``. Such an index is open on the running cluster, so a restore without the ``indices`` setting is refused with ``cannot restore index [<index>] because an open index with same name already exists``. The setting restores only the |Fess| indices and the ``configsync`` index.

Or restore directory from backup (use the name of the archive you created in Step 1). First check the archive, and go on only if this command prints a path that starts with ``var/lib/opensearch/nodes/`` (use your own paths if they differ)::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

Then restore it::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

For the Docker version, revert to the old version's Compose files, then restore the volume
contents::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Configuration data downloaded from the admin screen can be re-imported after starting |Fess|
   via the upload feature on the "System Info" → "Backup" page. You can upload ``*.bulk`` files,
   ``*.properties`` files starting with ``system``, ``*.xml`` files starting with ``gsa``,
   ``*.json`` files starting with ``fess``, and ``*.json`` files starting with ``doc`` — one file
   per operation. ``*.ndjson`` files such as search logs are not accepted and result in an error.

.. warning::

   Uploading ``fess.json`` or ``doc.json`` overwrites the index definition files bundled with
   |Fess| itself. If you upload the ``fess.json`` or ``doc.json`` from an older version after
   upgrading, you lose the new version's index settings and mapping. Do not upload these files
   except for rollback purposes.

.. note::

   The uploaded ``system.properties`` is loaded into memory only and is not written back to a
   file, so its contents are lost when |Fess| is restarted. To restore it reliably, place the
   backed-up file directly in its proper location before starting |Fess| (``app/WEB-INF/conf/``
   for the TAR.GZ/ZIP version, ``/etc/fess/`` for the RPM/DEB version).

.. note::

   The import runs asynchronously; the screen only shows that it has started. Check
   ``fess.log`` to confirm whether it actually succeeded.

Step 4: Start and Verify Service
---------------------------------

::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Verify operation and confirm it has returned to normal.

Frequently Asked Questions
===========================

Q: Can I upgrade without downtime?
-----------------------------------

A: Upgrading |Fess| requires service shutdown. To minimize downtime, consider the following:

- Verify procedures in a test environment first
- Create backups in advance
- Secure sufficient maintenance time

Q: Do I need to upgrade OpenSearch too?
----------------------------------------

A: Each version of |Fess| requires a specific version of OpenSearch.
|Fess| 15.8 requires OpenSearch 3.8.0.
The |Fess| OpenSearch plugins such as ``opensearch-analysis-fess`` must exactly match the
OpenSearch version, so if you upgrade OpenSearch, also update the plugins to the corresponding
version (3.8.0).

Also, |Fess| 15.8 requires the k-NN plugin and always sends ``knn.derived_source.enabled`` in the
index settings. With an older OpenSearch, creating a new index fails, so upgrading OpenSearch is
effectively required. See Step 4 for details.

Q: Do I need to recreate the index?
------------------------------------

A: For a |Fess| minor version upgrade (15.x → 15.8) where you do not use chunk-vector search, it
is usually not necessary. The existing index can continue to be used as-is, and settings such as
``content_chunker.enabled`` remain disabled by default, so behavior does not change.

Recreation and re-indexing are required in the following cases:

- **Newly enabling chunk-vector search (semantic search)**: The existing index does not pick up
  the new mapping, so re-indexing is required. See :ref:`semantic-search-migration` (in
  :doc:`../config/search-semantic`) for details.
- **Upgrading from 14.x**: Because OpenSearch undergoes a major version upgrade from 2.x to 3.x,
  recreating the index is recommended.

.. warning::

   Operations that create a new index (including re-indexing) fail on an OpenSearch without the
   k-NN plugin. Review the notes in Step 4.

Q: Search results are not displayed after upgrade
--------------------------------------------------

A: Verify the following:

1. Verify OpenSearch is running
2. Verify indexes exist (``curl http://localhost:9200/_cat/indices``)
3. Re-run crawl

Next Steps
==========

After the upgrade is complete:

- :doc:`run` - Verify startup and initial configuration
- :doc:`security` - Review security configuration
- :doc:`../config/search-semantic` - Chunk-vector search (semantic search) configuration and migration steps
- Check release notes for new features
