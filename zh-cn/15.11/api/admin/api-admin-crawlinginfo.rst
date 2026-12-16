==========================
CrawlingInfo API
==========================

概述
====

CrawlingInfo API是用于查看和管理 |Fess| 爬网信息（爬网会话）的API。
可以执行爬网会话的列表获取、单个获取、删除等操作。

基础URL
=======

::

    /api/admin/crawlinginfo

端点列表
========

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - 方法
     - 路径
     - 说明
   * - GET
     - /logs
     - 获取爬网信息列表
   * - GET
     - /progress
     - 获取正在运行的爬网的进度
   * - GET
     - /log/{id}
     - 获取爬网信息
   * - DELETE
     - /log/{id}
     - 删除爬网信息
   * - DELETE
     - /all
     - 批量删除爬网会话（不含运行中）

获取爬网信息列表
================

请求
----

::

    GET /api/admin/crawlinginfo/logs

参数
~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - 参数
     - 类型
     - 必需
     - 说明
   * - ``size``
     - Integer
     - 否
     - 每页记录数（默认：25。可通过 ``fess_config.properties`` 中的 ``paging.page.size`` 更改）
   * - ``page``
     - Integer
     - 否
     - 页码（从1开始，默认：1）
   * - ``session_id``
     - String
     - 否
     - 会话ID过滤（部分匹配）

这些参数通过 JSON 请求体指定（例如 ``{"size": 50, "page": 1}``\ ）。通过 URL 查询字符串指定的值（例如 ``?size=50``\ ）会被忽略，因此未在请求体中指定时，始终返回前 25 条。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "logs": [
          {
            "id": "crawling_info_id_1",
            "session_id": "20250129100000",
            "name": "Default Crawler",
            "expired_time": "1738200000000",
            "created_time": 1738108800000
          },
          {
            "id": "crawling_info_id_2",
            "session_id": "20250128100000",
            "name": "Default Crawler",
            "expired_time": "1738113600000",
            "created_time": 1738022400000
          }
        ],
        "total": 10
      }
    }

响应字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``id``
     - 爬网信息ID
   * - ``session_id``
     - 会话ID
   * - ``name``
     - 会话名称
   * - ``expired_time``
     - 有效期限（epoch毫秒；以字符串形式返回）
   * - ``created_time``
     - 创建时间（epoch毫秒；以数值形式返回）

.. note::

   响应中每个日志对象还包含一个内部字段 ``crud_mode``
   （表示CRUD操作模式的整数值，在读取操作时始终为 ``0``）。
   客户端可安全忽略此字段。

获取正在运行的爬网的进度
========================

针对每个网站、文件系统或数据存储爬网配置，返回一项当前正在运行的爬网的进度。内容与管理界面爬网信息页面中的“正在运行的爬网”相同（参见 :doc:`../../admin/crawlinginfo-guide` ）。

请求
----

::

    GET /api/admin/crawlinginfo/progress

此端点不接受参数。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "progress": [
          {
            "config_id": "Wabc123",
            "name": "Example Site",
            "count": 4200,
            "last_count": 10000,
            "updated_time": 1738144800000,
            "percent": 42
          },
          {
            "config_id": "Ddef456",
            "name": "Example Database",
            "count": 1500,
            "last_count": 0,
            "updated_time": 1738144795000
          }
        ],
        "total": 2
      }
    }

响应字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``progress``
     - 正在运行的爬网的数组（按爬网配置名称排序）。没有正在运行的爬网时为空数组
   * - ``total``
     - ``progress`` 的元素个数

``progress`` 的每个元素包含以下字段。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``config_id``
     - 爬网配置的 ID（网站以 ``W`` 开头，文件系统以 ``F`` 开头，数据存储以 ``D`` 开头）
   * - ``name``
     - 爬网配置的名称（找不到配置时为 ``config_id`` ）
   * - ``count``
     - 正在运行的爬网到目前为止已处理的文档数
   * - ``last_count``
     - 上一次完成的爬网的文档数（未知时为 ``0`` ）
   * - ``updated_time``
     - 写入 ``count`` 的时间（epoch毫秒，数值）
   * - ``percent``
     - ``count`` 占 ``last_count`` 的百分比（%， ``0`` 到 ``99`` ）。没有上一次完成的爬网时省略

.. note::

   已完成或已停止的爬网不包含在内。如果爬虫未能记录完成状态就已停止（例如进程被强制终止），则该爬网在最后一次更新约 30 秒（默认）后不再包含在内。网站和文件系统爬网的 ``count`` 是访问结果的数量，数据存储爬网的 ``count`` 是该爬网配置已建立索引的文档数。

获取爬网信息
============

请求
----

::

    GET /api/admin/crawlinginfo/log/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "log": {
          "id": "crawling_info_id_1",
          "session_id": "20250129100000",
          "name": "Default Crawler",
          "expired_time": "1738200000000",
          "created_time": 1738108800000
        }
      }
    }

删除爬网信息
============

请求
----

::

    DELETE /api/admin/crawlinginfo/log/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

批量删除爬网会话
==================

删除所有爬网会话（及其参数数据），正在运行的会话除外。不设置任何时间阈值，所有当前未在运行的会话均会被删除。

请求
----

::

    DELETE /api/admin/crawlinginfo/all

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

使用示例
========

获取爬网信息列表
----------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/crawlinginfo/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 50, "page": 1}'

按特定会话过滤
--------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/crawlinginfo/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"session_id": "20250129100000"}'

获取爬网信息
------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/crawlinginfo/log/crawling_info_id_1" \
         -H "Authorization: Bearer YOUR_TOKEN"

删除爬网信息
------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/crawlinginfo/log/crawling_info_id_1" \
         -H "Authorization: Bearer YOUR_TOKEN"

批量删除会话
--------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/crawlinginfo/all" \
         -H "Authorization: Bearer YOUR_TOKEN"

参考信息
========

- :doc:`api-admin-overview` - Admin API概述
- :doc:`api-admin-failureurl` - 失败URL API
- :doc:`api-admin-joblog` - 作业日志API
- :doc:`../../admin/crawlinginfo-guide` - 爬网信息指南
