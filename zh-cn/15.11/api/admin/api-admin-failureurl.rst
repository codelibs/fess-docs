==========================
FailureUrl API
==========================

概述
====

FailureUrl API是用于管理 |Fess| 爬取失败URL的API。
可以执行爬取过程中发生错误的URL的列表获取、单个获取、删除等操作。

基础URL
=======

::

    /api/admin/failureurl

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
     - 获取失败URL列表
   * - GET
     - /log/{id}
     - 获取失败URL
   * - DELETE
     - /log/{id}
     - 删除失败URL
   * - DELETE
     - /all
     - 删除所有失败URL

获取失败URL列表
===============

请求
----

::

    GET /api/admin/failureurl/logs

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
   * - ``url``
     - String
     - 否
     - URL过滤（支持通配符 ``*`` ``?``）
   * - ``error_count_min``
     - Integer
     - 否
     - 错误次数的下限（大于等于指定值）
   * - ``error_count_max``
     - Integer
     - 否
     - 错误次数的上限（小于等于指定值）
   * - ``error_name``
     - String
     - 否
     - 错误名称过滤（对存储的完全限定类名进行通配符匹配；支持 ``*`` ``?``）

这些参数通过 JSON 请求体指定（例如 ``{"size": 50, "page": 1}``\ ）。通过 URL 查询字符串指定的值（例如 ``?size=50``\ ）会被忽略，因此未在请求体中指定时，始终返回前 25 条。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "logs": [
          {
            "id": "failure_id_1",
            "url": "https://example.com/broken-page",
            "thread_name": "Crawler-1",
            "error_name": "java.net.ConnectException",
            "error_log": "Connection refused: connect",
            "error_count": "3",
            "last_access_time": "1738144800000",
            "config_id": "webConfig_id_1"
          },
          {
            "id": "failure_id_2",
            "url": "https://example.com/not-found",
            "thread_name": "Crawler-2",
            "error_name": "org.codelibs.fess.exception.ContentNotFoundException",
            "error_log": "Not found: https://example.com/not-found",
            "error_count": "1",
            "last_access_time": "1738143000000",
            "content_length": "512",
            "mime_type": "text/html",
            "http_status_code": "404",
            "config_id": "webConfig_id_1"
          }
        ],
        "total": 45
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
     - 失败URL ID
   * - ``url``
     - 失败的URL
   * - ``thread_name``
     - 线程名称
   * - ``error_name``
     - 错误名称（发生的异常的完全限定类名；例如 ``java.net.ConnectException``）
   * - ``error_log``
     - 错误日志（异常消息或堆栈跟踪）
   * - ``error_count``
     - 错误发生次数（以字符串形式返回的数值）
   * - ``last_access_time``
     - 最后访问时间（以字符串形式返回的epoch毫秒值）
   * - ``content_length``
     - 文档的大小（字节，以字符串表示的数值）
   * - ``mime_type``
     - 文档的 MIME 类型
   * - ``http_status_code``
     - HTTP 状态（以字符串表示的数值，仅限 ``http`` / ``https`` 的 URL）
   * - ``config_id``
     - 爬取配置ID

.. note::

   所有响应字段均以字符串形式返回（JSON string）。\ ``error_count`` 是以字符串表示的数值，``last_access_time`` 是以字符串表示的epoch毫秒值。

.. note::

   ``content_length`` 、 ``mime_type`` 和 ``http_status_code`` 仅在爬虫已知时包含，未知时整个字段会被省略。有哪些失败会记录这些信息，请参阅 :doc:`../../admin/failureurl-guide` 。

获取失败URL
===========

请求
----

::

    GET /api/admin/failureurl/log/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "log": {
          "id": "failure_id_1",
          "url": "https://example.com/broken-page",
          "thread_name": "Crawler-1",
          "error_name": "java.net.ConnectException",
          "error_log": "Connection refused: connect",
          "error_count": "3",
          "last_access_time": "1738144800000",
          "config_id": "webConfig_id_1"
        }
      }
    }

删除失败URL
===========

请求
----

::

    DELETE /api/admin/failureurl/log/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

删除所有失败URL
===============

删除所有失败URL。没有参数。

请求
----

::

    DELETE /api/admin/failureurl/all

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

错误类型
========

``error_name`` 存储爬取过程中发生的异常的完全限定类名，与捕获时的内容完全一致。它不是固定的枚举值；根据实际抛出的异常，可能出现任意类名。以下是一些典型示例。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 错误名称（示例）
     - 说明
   * - ``java.net.ConnectException``
     - 连接被拒绝（无法连接到服务器）
   * - ``java.net.UnknownHostException``
     - 主机名无法解析（DNS错误）
   * - ``java.net.SocketTimeoutException``
     - 连接或读取超时
   * - ``javax.net.ssl.SSLException``
     - SSL/TLS握手或证书错误
   * - ``java.io.IOException``
     - I/O错误
   * - ``org.codelibs.fess.exception.ContentNotFoundException``
     - 返回了 ``crawler.failure.url.status.codes`` 中配置的HTTP状态码（默认：404、403、410、401、5xx。``5xx`` 表示 500～599）的URL
   * - ``org.codelibs.fess.crawler.exception.MaxLengthExceededException``
     - 内容超过最大长度限制。主要在站点地图，以及 ``crawler.ignore.max.content.length.exception=false`` 时超过最大大小的文件或页面上记录。``crawler.ignore.content.exception=false`` 时，超过提取器自身的上限（如归档文件的大小或条目数、EML 邮件的大小）也会记录。默认情况下，超过最大大小的文件或页面会不含内容地编入索引

使用示例
========

获取失败URL列表
---------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 100, "page": 1}'

按错误次数过滤
--------------

.. code-block:: bash

    # 仅获取发生3次以上错误的URL
    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"error_count_min": 3}'

按错误名称过滤
--------------

.. code-block:: bash

    # error_name存储完全限定类名，请使用通配符指定
    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"error_name": "*ConnectException"}'

获取失败URL
-----------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/failureurl/log/failure_id_1" \
         -H "Authorization: Bearer YOUR_TOKEN"

删除失败URL
-----------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/failureurl/log/failure_id_1" \
         -H "Authorization: Bearer YOUR_TOKEN"

删除所有失败URL
---------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/failureurl/all" \
         -H "Authorization: Bearer YOUR_TOKEN"

按错误类型统计
--------------

.. code-block:: bash

    # 按错误类型计数
    curl -X GET "http://localhost:8080/api/admin/failureurl/logs" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 1000}' | \
         jq '[.response.logs[].error_name] | group_by(.) | map({error: .[0], count: length})'

参考信息
========

- :doc:`api-admin-overview` - Admin API概述
- :doc:`api-admin-crawlinginfo` - 爬网信息API
- :doc:`api-admin-joblog` - 作业日志API
- :doc:`../../admin/failureurl-guide` - 失败URL管理指南
