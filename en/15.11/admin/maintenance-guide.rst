===========
Maintenance
===========

Overview
========

Maintenance page provides system tools for managing |Fess|.

|image0|

To display this page, select System Info > Maintenance in a left menu.


Operations
==========

.. note::

   Except for the diagnostics download, the operations on this page are not started while a job is running on any instance, and the screen names the running jobs. Wait for them to finish, or stop them, and try again. Jobs that run every minute, such as ``Thumbnail Generator``, also count while they run; if one of them is named, try again after a few seconds. A job that was running on an instance that has stopped or restarted counts for up to ``coordinator.heartbeat.ttl`` (3 minutes by default).

Re-indexing
-----------

Create new fess.YYMMDD index and copy documents from old fess index.

.. note::

   While a reindex is running, jobs that write documents fail: the crawl jobs (such as ``Default Crawler``), ``Content Chunk Vector Indexer``, ``Tag Updater``, ``Label Updater``, and ``Score Updater`` when a score booster is configured. Run them again after the reindex, or wait for their next schedule.

Replace Aliases
:::::::::::::::

Switch fess.search and fess.update aliases after reindexing if enabled.

Reset Dictionaries
::::::::::::::::::

Select Enabled if using factory default dictionaries.

This item is not shown when ``search_engine.type`` is ``vanilla`` or ``aws``.

Number of Shards
::::::::::::::::

Specify the number of shards(index.number_of_shards).

Auto-expand Replicas
::::::::::::::::::::

Specify auto-expand the number of replicas(index.auto_expand_replicas).

Rebuild Config Index
--------------------

You can rebuild configuration indices (fess_config, fess_user, fess_log) with the latest mappings.
This operation runs in the background. Please back up your configuration before executing.

While fess_config or fess_user is being rebuilt, changes to settings and users are not accepted. Changes on the admin screens and through the Admin API are rejected (the Admin API returns HTTP 503), except stopping a job and the maintenance operations. Password, passkey, favorite and tag changes through the v2 API also get 503. The password change that the login screen asks for is refused too. Jobs are not started during this time. Search, chat and signing in with a password keep working; a passkey sign-in can fail. Make the change again after the rebuild has finished.

Target Indices
::::::::::::::

Select the indices to rebuild. You can choose from fess_config, fess_user, and fess_log.

Load Default Data
:::::::::::::::::

If enabled, default data will be loaded during the rebuild. Existing documents will not be overwritten.

If a Rebuild Fails
::::::::::::::::::

A rebuild copies the original index into an index named ``<index name>.backup.<timestamp>``, recreates the original, and copies the documents back. If the number of restored documents does not match, or the index cannot be recreated, the backup is not deleted and ``fess.log`` shows a message such as the following. Follow these steps when the log names a backup in this way (``Keeping backup:``).

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

A rebuild that is interrupted, for example because the process is killed, can leave a backup without writing such a message. The backup may then be the only complete copy of the documents. Follow the same steps, taking the index and backup names from the list in step 1. If step 1 lists no backup, there is nothing to copy back: run the rebuild again with the same target indices.

.. warning::

   Do not run the rebuild again until you have recovered. The incomplete index would become the source of the new rebuild, so the missing documents would not come back even if that rebuild succeeds. If you have already run it again and there are several backups of one index, use the backup and the log message of the first failed run.

   Block external access until the documents are copied back if the log says ``Failed to recreate index`` (or the rebuild was interrupted) and ``fess_user.user`` is not listed or was created after the backup, or if you recreate ``fess_user.user`` in step 3. It may be created with the default data when |Fess| starts, or by a job run by |Fess| without a restart, so that the ``admin`` user can log in with the initial password.

You may not be able to log in to the admin console when the user information could not be restored, so the following steps access OpenSearch directly. Replace ``http://localhost:9200`` with your endpoint, and add options such as curl's ``-u`` if authentication is required. Use the index and backup names shown in the log.

The rebuild copies documents with tasks that run in OpenSearch, and such a task can go on after |Fess| has stopped. Before step 1, wait until no copy is running, that is, until ``nodes`` is empty in the response of the following request. Document counts compared earlier can mislead, and an index deleted while a copy is still writing to it can be created again with automatically generated mappings.

.. code-block:: bash

    curl "http://localhost:9200/_tasks?actions=*reindex&pretty"

1. Check the document counts and creation dates of the indices.

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. In the list, compare the creation date and document count of the index with those of its backup. In any of the following cases the index already has the documents. Skip steps 3 and 4 and go to step 5.

   - The log says ``Failed to recreate index``, or has no ``Keeping backup:`` message for this backup (as after an interrupted rebuild), and the index was created before the backup. It is the original index, which was never deleted.
   - The log says ``Document count mismatch``, and the index is listed. The documents have been restored.
   - The log has no ``Keeping backup:`` message for this backup, the index was created after the backup, it has at least as many documents as the backup, and your own data from before the rebuild, such as your settings and users, is in it, not just the default data. It has been restored. The default data can have the same count as the backup (for ``fess_user.user`` it is the ``admin`` user only), so the count alone does not show this.

   If none of them applies, or you are not sure, go to step 3.

3. If the index is not listed, restart |Fess|. The index is created at startup with the correct mappings and the default data. If the index exists, check its mappings.

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   If the mappings are empty, or a field that is ``keyword`` in the backup is ``text``, stop |Fess|, delete that index, and start |Fess| again. Deleting it loses what was written to it since the rebuild, so copy it into an index with another name first if you need that. If the mappings are correct, keep the index, even when documents are missing: step 4 adds them.

   Do not run step 4 while the index does not exist. Mappings would be generated automatically and |Fess| would not work correctly.

4. Copy the documents back from the backup, and check that ``failures`` in the response is empty. Use the first request below for an index that holds only the default data, such as one that |Fess| created again at startup: it has not been restored. Use the second request for an index that has your own data but fewer documents than the backup, or if you are not sure: some documents may be missing.

   The first request overwrites documents with the same ID with those of the backup, and documents deleted after the rebuild come back. Default data that is not in the backup, such as an ``admin`` user you had deleted, remains after the copy. Adjust these if necessary. If the index has been changed since the backup was created, save it first, for example by copying it into an index with another name, or use the second request.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   The second request adds only the documents that are missing. Documents that are already in the index stay as they are, including the default data that |Fess| loads at startup: the ``admin`` user, the ``admin`` and ``guest`` roles and the default scheduled jobs. Your changes to those remain only in the backup, so compare them before you delete it. Deleted documents still come back.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"conflicts":"proceed","source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user","op_type":"create"}}'

   If you copied back ``fess_config.scheduled_job``, restart |Fess| on every instance afterwards. A job whose scheduled time comes while it is missing from the index is unregistered, and copying it back into the index is not enough to run it on schedule again.

5. Check the document count, the login, and your settings, then delete the backup. Keep it if the index has fewer documents than the backup and you did not delete them yourself.

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

   If the rebuild was interrupted, run it again once every listed backup has been dealt with, selecting the same target indices (rebuilding only ``fess_config``, for example, does not unblock a ``fess_user`` index). A user index can be left rejecting writes, so that saving a user, role or group fails. Rebuilding fixes this. For up to ``coordinator.heartbeat.ttl`` (3 minutes by default) after |Fess| stopped, the request can be refused because the rebuild still counts as running; try again later.

Reload Document Index
---------------------

Reload(Close/Open) fess index to apply index settings.
This is also how dictionary changes are applied to searches: the saved dictionaries are written
to their files in OpenSearch, then the index that the ``fess.update`` alias points to is closed
and opened. The index cannot be searched while it is closed. See :ref:`dict-apply-changes`.

This section is not shown when ``search_engine.type`` is ``vanilla`` or ``aws``.

Crawler Index
-------------

Remove Crawler index to clear crawling data.
Do not execute this task when Crawler is running.

Diagnostics
-----------

You can download a diagnostic zip file. The zip contains the following files under the ``log<yyyyMMddHHmm>/`` directory.

- ``*.log`` and ``*.log.gz`` files in the log directory (``fess.log``, ``fess-crawler.log``, ``audit.log``, ``searchlog.log``, and so on)
- ``system.properties`` (system settings) and ``fess_config.properties`` (application settings)
- ``fess_basic_config.bulk`` (the contents of the configuration indexes, such as crawl settings, authentication settings, and labels; the access tokens of the admin API are not included)
- ``es_cat_*.txt`` and ``es_*.json`` (the output of the OpenSearch ``_cat`` APIs and the state of the cluster, nodes, and tasks)

Uploading the ``fess_basic_config.bulk`` of this zip restores nothing; to move your settings, use the files that you download on the :doc:`backup-guide` page.

In ``system.properties`` and ``fess_config.properties``, secret values are replaced with ``XXXXXXXX`` by the same rule as the System Info screen. This covers, for example, the storage secret key, webhook URLs (Slack and Google Chat), SSO client secrets, LLM and embedding API keys, and the application cipher key (``app.cipher.key``). The keys are kept, so you can still see which settings exist.

.. note::

   Log files are not masked. In ``fess_basic_config.bulk``, the following are replaced with ``XXXXXXXX``: the values of request headers, the passwords of web and file authentication, the values of the ``name=value`` lines of parameters and data store scripts (a line of another form as a whole), the scripts of scheduled jobs, a script used as a path mapping replacement (after the engine name), and the query parameter values in the URLs and paths of crawl settings, path mappings and labels. The user information (``user:password@``) in those URLs and paths is removed. Access tokens are left out of the file. Everything else is written as stored. Check the contents before you send the zip outside your organization.

.. |image0| image:: ../../../resources/images/en/15.11/admin/maintenance-1.png
