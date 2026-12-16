==========================
ElevateWord API
==========================

概述
====

ElevateWord API是用于管理 |Fess| 提升词（添加到建议候选项中的词汇）的API。
关键词的建议候选项会根据搜索查询和已索引的内容自动生成，您可以向其中添加词汇。
提升词不会改变搜索结果的排名；调整排名请参阅 :doc:`api-admin-keymatch` 和 :doc:`api-admin-boostdoc`。

基础URL
=======

::

    /api/admin/elevateword

端点列表
========

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - 方法
     - 路径
     - 说明
   * - GET
     - /settings
     - 获取提升词列表
   * - GET
     - /setting/{id}
     - 获取提升词
   * - POST
     - /setting
     - 创建提升词
   * - PUT
     - /setting
     - 更新提升词
   * - DELETE
     - /setting/{id}
     - 删除提升词
   * - POST
     - /upload
     - 上传提升词CSV
   * - GET
     - /download
     - 下载提升词CSV

获取提升词列表
==============

请求
----

::

    GET /api/admin/elevateword/settings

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
   * - ``id``
     - String
     - 否
     - 按提升词ID进行精确匹配过滤

这些参数通过 JSON 请求体指定（例如 ``{"size": 50, "page": 1}``\ ）。通过 URL 查询字符串指定的值（例如 ``?size=50``\ ）会被忽略，因此未在请求体中指定时，始终返回前 25 条。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "settings": [
          {
            "id": "elevate_id_1",
            "suggest_word": "fess",
            "reading": "",
            "permissions": "{role}guest",
            "boost": 100.0,
            "label_type_ids": []
          }
        ],
        "total": 5
      }
    }

获取提升词
==========

请求
----

::

    GET /api/admin/elevateword/setting/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "elevate_id_1",
          "suggest_word": "fess",
          "reading": "",
          "permissions": "{role}guest",
          "boost": 100.0,
          "label_type_ids": []
        }
      }
    }

创建提升词
==========

请求
----

::

    POST /api/admin/elevateword/setting
    Content-Type: application/json

请求体
~~~~~~

.. code-block:: json

    {
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest",
      "boost": 100.0,
      "label_type_ids": ["label1"]
    }

字段说明
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 字段
     - 必需
     - 说明
   * - ``suggest_word``
     - 是
     - 提升目标的关键词
   * - ``reading``
     - 否
     - 读音（日语假名）
   * - ``permissions``
     - 否
     - 访问权限（每行一项的换行分隔字符串。表单初始值：搜索的默认显示权限）
   * - ``boost``
     - 是
     - 提升值（表单初始值：100.0）
   * - ``label_type_ids``
     - 否
     - 目标标签ID（字符串数组）

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_elevate_id",
        "created": true
      }
    }

更新提升词
==========

请求
----

::

    PUT /api/admin/elevateword/setting
    Content-Type: application/json

请求体
~~~~~~

.. code-block:: json

    {
      "id": "existing_elevate_id",
      "suggest_word": "documentation",
      "reading": "",
      "permissions": "{role}guest\n{role}user",
      "boost": 100.0,
      "label_type_ids": ["label1"],
      "version_no": 1
    }

.. note::

   更新时，除创建时所需的字段外，还需要以下字段。

   - ``id`` - 要更新的提升词ID
   - ``version_no`` - 用于乐观锁的版本号。请指定通过 ``GET /setting/{id}`` 获取的值。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_elevate_id",
        "created": false
      }
    }

删除提升词
==========

请求
----

::

    DELETE /api/admin/elevateword/setting/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_elevate_id",
        "created": false
      }
    }

上传提升词CSV
=============

从CSV文件批量注册提升词。文件以 ``multipart/form-data`` 发送。导入在服务器端异步执行。

请求
----

::

    POST /api/admin/elevateword/upload
    Content-Type: multipart/form-data

参数
~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``elevateWordFile``
     - 是
     - 要上传的提升词CSV文件

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

下载提升词CSV
=============

将已注册的提升词作为CSV文件（``elevate.csv``）下载。响应为 ``application/octet-stream`` 流。

请求
----

::

    GET /api/admin/elevateword/download

使用示例
========

产品名称提升
------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "Product X",
           "boost": 100.0,
           "permissions": "{role}guest"
         }'

针对特定标签提升
----------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "API reference",
           "boost": 100.0,
           "label_type_ids": ["technical_docs"],
           "permissions": "{role}guest"
         }'

上传CSV文件
-----------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/elevateword/upload" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -F "elevateWordFile=@elevate.csv"

下载CSV文件
-----------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/elevateword/download" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o elevate.csv

参考信息
========

- :doc:`api-admin-overview` - Admin API概述
- :doc:`api-admin-keymatch` - 关键词匹配API
- :doc:`api-admin-boostdoc` - 文档提升API
- :doc:`../../admin/elevateword-guide` - 提升词管理指南
