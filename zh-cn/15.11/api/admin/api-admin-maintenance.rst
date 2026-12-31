==========================
Maintenance API
==========================

概述
====

Maintenance API用于通过访问令牌执行管理界面 :doc:`../../admin/maintenance-guide` 页面中的操作：启动重新索引、重新加载文档索引、删除爬虫索引、重建配置索引、下载诊断信息，以及获取这些操作的执行状态。

认证
====

访问本API需要通过访问令牌进行认证。请在请求头中指定访问令牌。

::

    Authorization: Bearer <访问令牌>

访问令牌需要具有Admin API的权限（默认为 ``Radmin-api``）。有关访问令牌的获取方式和权限的详细信息，请参阅 :doc:`api-admin-overview`。

基础URL
=======

::

    /api/admin/maintenance

端点列表
========

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - 方法
     - 路径
     - 说明
   * - GET
     - /
     - 获取执行状态
   * - PUT
     - /reindex
     - 启动重新索引
   * - PUT
     - /reload
     - 重新加载文档索引
   * - DELETE
     - /crawler
     - 删除爬虫索引
   * - PUT
     - /rebuild
     - 重建配置索引
   * - GET
     - /diagnostic
     - 下载诊断信息

重新索引、重新加载、删除和重建均以异步方式执行。``status`` 为 ``0`` 的响应表示操作已被受理，并不表示操作已完成或成功。当同一操作正在执行时，请求会被拒绝。

.. note::

   这些操作在任一实例上有作业正在运行时也不会开始，并返回HTTP状态 ``400``。``message`` 中包含正在运行的作业名称。像 ``Thumbnail Generator`` 这样每分钟执行一次的作业，在运行期间也计算在内，因此请求被拒绝时，请等待几秒后重试。在已停止或重新启动的实例上运行过的作业，最多在 ``coordinator.heartbeat.ttl``\ （默认180000毫秒，即3分钟）内仍被视为正在运行。

获取执行状态
============

请求
----

::

    GET /api/admin/maintenance

响应
----

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "operations": [
          {"name": "reindex", "running": false},
          {"name": "reload_doc_index", "running": true, "hostname": "fess-node1", "created_time": 1796431977058},
          {"name": "clear_crawler_index", "running": false},
          {"name": "reindex_config", "running": false}
        ]
      }
    }

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``operations[].name``
     - 操作名称：``reindex``\ （重新索引，``/reindex``）、``reload_doc_index``\ （重新加载，``/reload``）、``clear_crawler_index``\ （删除爬虫索引，``/crawler``）、``reindex_config``\ （重建配置索引，``/rebuild``）
   * - ``operations[].running``
     - 正在执行时为 ``true``
   * - ``operations[].hostname``
     - 执行操作的主机名（仅在执行中时返回）
   * - ``operations[].created_time``
     - 操作开始时间（纪元毫秒，仅在执行中时返回）

.. note::

   查看 ``running`` 时请注意以下事项。

   - ``false`` 并不表示成功。操作失败后同样为 ``false``。失败信息记录在服务器日志中。
   - 重新索引的执行中状态会一直延长到复制结束，``replace_aliases`` 为 ``false`` 时也是如此。如果执行它的实例停止，该状态最迟在 ``coordinator.heartbeat.ttl``\ （默认180000毫秒，即3分钟）后过期。但是，如果无法读取复制任务的状态（例如搜索引擎用户没有 ``cluster:monitor/task/get`` 权限），即使文档仍在复制，执行中状态也会被解除并显示 ``false``。
   - 配置索引重建（``reindex_config``）的执行中状态会一直延长到重建结束。如果执行它的实例停止，该状态最迟在 ``coordinator.heartbeat.ttl`` 后过期。如果重建卡住，该状态会一直保留到您重启该实例为止；这种情况下，请在再次重建之前按照 :doc:`../../admin/maintenance-guide` 的说明确认是否残留备份索引。
   - ``reload_doc_index`` 和 ``clear_crawler_index`` 的执行中状态在 ``coordinator.operation.ttl``\ （默认7200000毫秒，即2小时）后过期，且不会延长。耗时更长的操作即使仍在执行也会显示 ``false``，并且会再次受理同一操作。
   - 无法从搜索引擎读取状态时同样为 ``false``。

启动重新索引
============

将当前文档索引中的文档复制到新索引。所有字段均可省略，也可以不带请求体执行。

请求
----

::

    PUT /api/admin/maintenance/reindex

.. code-block:: json

    {
      "replace_aliases": true,
      "reset_dictionaries": false,
      "number_of_shards_for_doc": "5",
      "auto_expand_replicas_for_doc": "0-1"
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 20 35

   * - 字段
     - 类型
     - 默认值
     - 说明
   * - ``replace_aliases``
     - boolean
     - ``true``
     - 复制完成后，将 ``fess.search`` 和 ``fess.update`` 别名切换到新索引
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - 初始化词典设置。在未安装CodeLibs插件的搜索引擎上不起作用
   * - ``number_of_shards_for_doc``
     - string
     - ``index.number_of_shards`` 的设置值
     - 新索引的分片数（最多10个字符）。为空字符串时使用默认值
   * - ``auto_expand_replicas_for_doc``
     - string
     - ``index.auto_expand_replicas`` 的设置值
     - 新索引的 ``index.auto_expand_replicas``\ （最多10个字符）。为空字符串时使用默认值

无法创建新索引时（例如分片数无效），返回HTTP状态 ``400``。

响应
----

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

重新加载文档索引
================

将已保存的词典写入搜索引擎的文件，然后对 ``fess.update`` 别名指向的索引执行 close 和 open。索引处于 close 状态期间无法搜索。请求没有请求体。

请求
----

::

    PUT /api/admin/maintenance/reload

.. note::

   在未安装CodeLibs插件的搜索引擎（``search_engine.type`` 为 ``vanilla``、``aws``、``cloud``）上无法使用，返回HTTP状态 ``404``。

删除爬虫索引
============

删除爬虫索引（``fess_crawler.queue``、``fess_crawler.data``、``fess_crawler.filter``）。请求没有请求体。

请求
----

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   请勿在爬虫运行期间执行此操作。

重建配置索引
============

使用最新的映射重新创建配置类索引。已保存的数据会保留。

在重建配置索引或用户索引（``rebuild_config_index`` 或 ``rebuild_user_index``）期间，会以 HTTP ``503`` 拒绝 Admin API 的更改请求（``POST``、``PUT``、``DELETE``），本页面的操作和 ``PUT /api/admin/scheduler/{id}/stop`` 除外。管理界面上的更改，以及通过 v2 API 更改密码、通行密钥、收藏和用户标签也会被拒绝。在此期间不会启动作业。仅重建日志索引时不会拒绝更改。

请求
----

::

    PUT /api/admin/maintenance/rebuild

.. code-block:: json

    {
      "rebuild_config_index": true,
      "rebuild_user_index": false,
      "rebuild_log_index": false,
      "load_bulk_data": false
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 40

   * - 字段
     - 类型
     - 默认值
     - 说明
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - 重建配置索引（``fess_config``）
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - 重建用户索引（``fess_user``）
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - 重建日志索引（``fess_log``）
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - 重建时加载默认数据。现有数据不会被覆盖

请将 ``rebuild_config_index``、``rebuild_user_index``、``rebuild_log_index`` 中的至少一项指定为 ``true``。与管理界面不同，默认没有选中任何对象。

.. warning::

   执行之前请备份配置。

   ``rebuild_config_index`` 还会删除并重新创建保存访问令牌的索引（``fess_config.access_token``）。在此期间，API认证可能失败。在数据量较少的测试中，约每秒发送一次的请求没有失败。保存执行状态的索引（``fess_config.coordinator``）不会重新创建。

下载诊断信息
============

获取与管理界面“下载日志”相同的诊断用zip文件。有关其中包含的文件，请参阅 :doc:`../../admin/maintenance-guide`。

请求
----

::

    GET /api/admin/maintenance/diagnostic

响应
----

返回名为 ``log<yyyyMMddHHmm>.zip`` 的 ``application/octet-stream`` 文件。其中不包含Admin API的访问令牌，配置文件中的机密值会替换为 ``XXXXXXXX``。

.. warning::

   日志文件不会被屏蔽。在 ``fess_basic_config.bulk`` 中，以下内容会替换为 ``XXXXXXXX``：请求头的值、Web认证和文件认证的密码、参数和数据存储脚本中 ``name=value`` 格式行的值（其他格式的行整行替换）、计划作业的脚本、用作路径映射替换内容的脚本（引擎名称之后的部分），以及爬取设置、路径映射和标签的URL与路径中的查询参数值。这些URL和路径中的用户信息（ ``user:password@`` ）会被删除。访问令牌不会输出。其他内容按存储的原样输出。将zip文件发送给外部之前，请先检查其内容。

错误响应
========

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - HTTP状态
     - ``status``
     - 原因
   * - 400
     - 1
     - 同一操作正在执行
   * - 400
     - 1
     - 有作业正在运行
   * - 400
     - 1
     - 无法创建重新索引的目标索引
   * - 400
     - 1
     - 未指定要重建的对象
   * - 400
     - 1
     - 字段值无效（例如超过10个字符的字符串）
   * - 401
     - 3
     - 未指定访问令牌、访问令牌无效或权限不足
   * - 404
     - 9
     - 在未安装CodeLibs插件的搜索引擎上执行重新加载

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "操作已在 fess-node1 上运行。"
      }
    }

在boolean字段中指定 ``true``、``false`` 以外的字符串不会报错，而是按 ``false`` 处理。

有关 ``status`` 值和HTTP状态码的详细信息，请参阅 :doc:`api-admin-overview`。

使用示例
========

获取执行状态
------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

启动重新索引
------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

重新加载文档索引
----------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

删除爬虫索引
------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

重建配置索引
------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

下载诊断信息
------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

参考信息
========

- :doc:`api-admin-overview` - Admin API概述
- :doc:`api-admin-backup` - 备份API
- :doc:`../../admin/maintenance-guide` - 维护管理指南
