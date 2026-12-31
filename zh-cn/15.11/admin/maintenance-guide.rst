=========
维护
=========

概述
====

维护页面用于执行系统数据操作。

|image0|

操作方法
========

.. note::

   除下载诊断信息外，当任一实例上有作业正在运行时，本页面的操作不会开始，画面上会显示正在运行的作业名称。请等待作业完成或将其停止，然后重试。像 ``Thumbnail Generator`` 这样每分钟执行一次的作业，在运行期间也计算在内；如果显示了它的名称，请等待几秒后重试。在已停止或重新启动的实例上运行过的作业，最多在 ``coordinator.heartbeat.ttl``\ （默认3分钟）内仍被视为正在运行。

重新索引
------------

可以从现有的 fess 索引重新创建新索引。
在需要更改索引映射等情况下执行。

.. note::

   重新索引执行期间，写入文档的作业会失败：爬取作业（``Default Crawler`` 等）、``Content Chunk Vector Indexer``、``Tag Updater``、``Label Updater``，以及配置了评分提升器时的 ``Score Updater``。请在重新索引结束后重新执行，或等待下一次计划执行。


配置项
------

更新别名
::::::::::::

启用后，可以在重新索引完成后，将分配给现有索引的 fess.search 和 fess.update 别名重新指向新索引。


重置字典
:::::::::

启用后，可以重置字典配置。

当 ``search_engine.type`` 为 ``vanilla`` 或 ``aws`` 时，不显示此项。


分片数
::::::::

可以指定 OpenSearch 的分片数（index.number_of_shards）。


最大副本数
:::::::::::

可以指定 OpenSearch 的最大副本数（index.auto_expand_replicas）。


重建配置索引
--------------------------

可以使用最新的映射重建配置索引（fess_config、fess_user、fess_log）。
此操作在后台运行。请在执行前备份配置等数据。

在重建 fess_config 或 fess_user 期间，不接受对设置和用户的更改。通过管理界面和管理 API 进行的更改会被拒绝（管理 API 返回 HTTP 503），停止作业和维护操作除外。通过 v2 API 更改密码、通行密钥、收藏和用户标签也会返回 503。登录页面要求的密码修改也会被拒绝。在此期间不会启动作业。搜索、聊天和密码登录仍可使用；通行密钥登录可能失败。请在重建完成后重新进行更改。


目标索引
::::::::::::

选择要重建的索引。可以从 fess_config、fess_user、fess_log 中选择。


加载默认数据
::::::::::::::::

启用后，重建时将加载默认数据。现有文档不会被覆盖。


重建失败时
::::::::::

重建时，先将原索引复制到名为 ``<索引名>.backup.<日期时间>`` 的索引，然后重新创建原索引，再将文档写回。如果写回的文档数不一致，或者无法重新创建索引，备份不会被删除，并且 ``fess.log`` 中会输出如下消息。当日志像这样输出了备份名称（``Keeping backup:``）时，请执行以下步骤。

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

如果重建被中断（例如进程被强制终止），备份可能在没有输出此类消息的情况下残留。此时备份可能是唯一完整的文档副本。请从步骤 1 的列表中确认索引名和备份名，并执行同样的步骤。如果步骤 1 的列表中没有任何备份，就没有需要写回的内容：请选择相同的目标索引再次执行重建。

.. warning::

   恢复完成之前，请不要再次执行重建。缺少文档的索引会成为重建的数据来源，即使重建成功，缺失的文档也不会恢复。如果已经再次执行过，同一索引有多个备份，请使用第一次失败时的备份和日志消息。

   如果日志为 ``Failed to recreate index`` （或重建被中断），并且列表中没有 ``fess_user.user`` 或其创建时间晚于备份，或者在步骤 3 中要重新创建 ``fess_user.user`` ，请在写回文档之前阻止外部访问。该索引可能在 |Fess| 启动时，或者即使不重新启动也由 |Fess| 执行的作业以默认数据创建，使 ``admin`` 用户可以用初始密码登录。

如果用户信息未能写回，可能无法登录管理页面，因此以下步骤直接访问 OpenSearch 进行操作。请将 ``http://localhost:9200`` 替换为实际的连接地址；如果需要认证，请指定 curl 的 ``-u`` 等选项。索引名和备份名请使用日志中输出的名称。

重建时的复制在 OpenSearch 中执行，|Fess| 停止后仍可能继续。请在步骤 1 之前等待所有复制结束，即等到下面请求的响应中 ``nodes`` 为空。在此之前比较文档数可能导致误判；如果删除仍在被写入的索引，该索引可能会以自动生成的映射重新创建。

.. code-block:: bash

    curl "http://localhost:9200/_tasks?actions=*reindex&pretty"

1. 确认各索引的文档数和创建时间。

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. 在列表中比较索引与其备份的创建时间和文档数。符合以下任一情况时，索引中已经有全部文档。请不要执行步骤 3 和 4，直接进入步骤 5。

   - 日志为 ``Failed to recreate index`` ，或者日志中没有该备份的 ``Keeping backup:`` 消息（例如重建被中断时），并且索引的创建时间早于备份。这是没有被删除的原索引。
   - 日志为 ``Document count mismatch`` ，并且列表中有该索引。写回已经完成。
   - 日志中没有该备份的 ``Keeping backup:`` 消息，索引的创建时间晚于备份，文档数不少于备份，并且其中有您在重建之前的数据（例如设置和用户），而不只是默认数据。写回已经完成。默认数据的文档数也可能与备份相同（``fess_user.user`` 的默认数据只有 ``admin`` 用户），因此仅凭文档数无法判断。

   如果都不符合，或者您无法确定，请进入步骤 3。

3. 如果列表中没有该索引，请重新启动 |Fess|。启动时会以正确的映射和默认数据创建索引。如果索引存在，请检查其映射。

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   如果映射为空，或者备份中为 ``keyword`` 的字段变成了 ``text`` ，请停止 |Fess|，删除该索引后重新启动。删除该索引会丢失重建之后写入其中的内容，如有需要，请先将其复制到另一个名称的索引。如果映射正确，即使缺少文档也请保留该索引：步骤 4 会补充这些文档。

   请不要在索引不存在时执行步骤 4。否则映射会被自动生成，|Fess| 将无法正常工作。

4. 从备份写回文档，并确认响应中的 ``failures`` 为空。对于只有默认数据的索引（例如 |Fess| 启动时重新创建的索引），说明尚未写回，请使用下面的第一个请求。对于有您自己的数据但文档数少于备份的索引，或者您无法确定时，可能缺少文档，请使用第二个请求。

   第一个请求会用备份的内容覆盖 ID 相同的文档，重建之后删除的文档会恢复出来。备份中没有的默认数据（例如您已删除的 ``admin`` 用户）在写回后仍会保留。请根据需要重新调整。如果在创建备份之后修改过该索引，请先将其保存（例如复制到另一个名称的索引），或者使用第二个请求。

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   第二个请求只添加缺失的文档。索引中已有的文档保持不变，包括 |Fess| 启动时加载的默认数据：``admin`` 用户、``admin`` 和 ``guest`` 角色以及默认作业。您对这些内容所做的修改只保留在备份中，删除备份之前请进行比较。在这种情况下，已删除的文档仍会恢复出来。

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"conflicts":"proceed","source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user","op_type":"create"}}'

   如果写回了 ``fess_config.scheduled_job``，请随后重新启动所有实例上的 |Fess|。作业在索引中缺失期间如果到了执行时间，其注册会被解除。仅将其写回索引，并不能使其按计划执行。

5. 确认文档数、登录和设置内容没有问题后，删除备份。如果索引的文档数少于备份，并且不是您自己删除的，请保留备份。

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

   如果重建曾被中断，请在处理完列表中的所有备份之后，选择相同的目标索引再次执行重建（例如只重建 ``fess_config`` 并不能解除 ``fess_user`` 索引的写入限制）。用户索引可能仍处于拒绝写入的状态，导致用户、角色或组保存失败。再次重建即可解决此问题。在 |Fess| 停止后的最长 ``coordinator.heartbeat.ttl``\ （默认3分钟）内，重建可能仍被视为执行中而遭到拒绝，请稍后再试。

重新加载文档索引
--------------------------

为了反映索引配置，可以重新加载文档索引。
使词典的更改在搜索中生效时也使用此功能：先将已保存的词典写入 OpenSearch 中的文件，然后关闭并重新打开
``fess.update`` 别名所指向的索引。索引关闭期间无法搜索该索引。详情请参见
:ref:`dict-apply-changes`\ 。

当 ``search_engine.type`` 为 ``vanilla`` 或 ``aws`` 时，不显示此功能。


爬虫索引
----------------

可以删除 fess_crawler 索引（爬网信息）。
请勿在爬虫运行期间执行。


诊断
----

可以下载诊断用的 zip 文件。zip 的 ``log<yyyyMMddHHmm>/`` 目录下包含以下文件。

- 日志目录中的 ``*.log`` 和 ``*.log.gz`` （ ``fess.log`` 、 ``fess-crawler.log`` 、 ``audit.log`` 、 ``searchlog.log`` 等）
- ``system.properties`` （系统设置）和 ``fess_config.properties`` （应用程序设置）
- ``fess_basic_config.bulk`` （爬取设置、认证设置、标签等配置索引的内容。不包含管理 API 的访问令牌）
- ``es_cat_*.txt`` 和 ``es_*.json`` （OpenSearch ``_cat`` API 的输出，以及集群、节点、任务等的状态）

此 zip 中的 ``fess_basic_config.bulk`` 即使上传也不会恢复任何内容，因此迁移设置时请使用在 :doc:`backup-guide` 页面下载的文件。

在 ``system.properties`` 和 ``fess_config.properties`` 中，会按照与系统信息页面相同的规则，将机密值替换为 ``XXXXXXXX`` 。例如存储的密钥、Webhook URL（Slack 和 Google Chat）、SSO 客户端密钥、LLM 和嵌入的 API 密钥、应用程序的加密密钥（ ``app.cipher.key`` ）等。键会保留，因此仍可看出存在哪些设置。

.. note::

   日志文件不会被屏蔽。在 ``fess_basic_config.bulk`` 中，以下内容会替换为 ``XXXXXXXX``：请求头的值、Web认证和文件认证的密码、参数和数据存储脚本中 ``name=value`` 格式行的值（其他格式的行整行替换）、计划作业的脚本、用作路径映射替换内容的脚本（引擎名称之后的部分），以及爬取设置、路径映射和标签的URL与路径中的查询参数值。这些URL和路径中的用户信息（ ``user:password@`` ）会被删除。访问令牌不会输出。其他内容按存储的原样输出。将 zip 发送到外部之前，请先确认其内容。

.. |image0| image:: ../../../resources/images/zh-cn/15.11/admin/maintenance-1.png
