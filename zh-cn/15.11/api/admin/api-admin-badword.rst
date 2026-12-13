==========================
BadWord API
==========================

概述
====

BadWord API是用于管理 |Fess| 屏蔽词（不适当的建议词排除）的API。
您可以设置不希望在建议功能中显示的关键词。

基础URL
=======

::

    /api/admin/badword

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
     - 获取屏蔽词列表
   * - GET
     - /setting/{id}
     - 获取屏蔽词
   * - POST
     - /setting
     - 创建屏蔽词
   * - PUT
     - /setting
     - 更新屏蔽词
   * - DELETE
     - /setting/{id}
     - 删除屏蔽词
   * - POST
     - /upload
     - 上传屏蔽词CSV
   * - GET
     - /download
     - 下载屏蔽词CSV

获取屏蔽词列表
==============

请求
----

::

    GET /api/admin/badword/settings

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
     - 仅筛选指定ID的屏蔽词

这些参数通过 JSON 请求体指定（例如 ``{"size": 50, "page": 1}``\ ）。通过 URL 查询字符串指定的值（例如 ``?size=50``\ ）会被忽略，因此未在请求体中指定时，始终返回前 25 条。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "settings": [
          {
            "id": "badword_id_1",
            "suggest_word": "inappropriate_word"
          }
        ],
        "total": 5
      }
    }

获取屏蔽词
==========

请求
----

::

    GET /api/admin/badword/setting/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "setting": {
          "id": "badword_id_1",
          "suggest_word": "inappropriate_word"
        }
      }
    }

创建屏蔽词
==========

请求
----

::

    POST /api/admin/badword/setting
    Content-Type: application/json

请求体
~~~~~~

.. code-block:: json

    {
      "suggest_word": "spam_keyword"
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
     - 要排除的关键词（不能包含空白字符；最多 120 个字符）

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "new_badword_id",
        "created": true
      }
    }

更新屏蔽词
==========

请求
----

::

    PUT /api/admin/badword/setting
    Content-Type: application/json

请求体
~~~~~~

.. code-block:: json

    {
      "id": "existing_badword_id",
      "suggest_word": "updated_spam_keyword",
      "version_no": 1
    }

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "existing_badword_id",
        "created": false
      }
    }

删除屏蔽词
==========

请求
----

::

    DELETE /api/admin/badword/setting/{id}

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0,
        "id": "deleted_badword_id",
        "created": false
      }
    }

上传屏蔽词CSV
=============

从CSV文件批量注册屏蔽词。文件以 ``multipart/form-data`` 发送。导入在服务器端异步执行。

请求
----

::

    POST /api/admin/badword/upload
    Content-Type: multipart/form-data

参数
~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``badWordFile``
     - 是
     - 要上传的屏蔽词CSV文件

CSV格式
~~~~~~~

- 第一行作为标题行被跳过（列名可任意指定，下载时会输出 ``BadWord``）。
- 从第二行开始，每行将一个屏蔽词作为 ``suggest_word`` 写入。
- 超过 120 个字符的单词不会登记而是被跳过，并向 ``fess.log`` 输出警告（使用 ``--`` 删除不受此限制）。
- 值为空白的行将被忽略。
- 在单词前加上 ``--`` 即可删除该单词（例如：``--spam`` 会删除 ``spam``）。
- 指定已注册的单词时，将被视为更新（更新者和更新时间会被重置）。

.. note::

   由于导入在服务器端异步执行，响应中的 ``status: 0`` 仅表示请求已被接受，
   并不保证导入已完成。

响应
----

.. code-block:: json

    {
      "response": {
        "status": 0
      }
    }

下载屏蔽词CSV
=============

将已注册的屏蔽词作为CSV文件（``badword.csv``）下载。响应为 ``application/octet-stream`` 流。
该CSV在第一行包含 ``BadWord`` 标题行，从第二行开始每行输出一个已注册的屏蔽词。

请求
----

::

    GET /api/admin/badword/download

使用示例
========

获取屏蔽词列表
--------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/badword/settings" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"size": 50, "page": 1}'

排除垃圾关键词
--------------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/badword/setting" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{
           "suggest_word": "spam"
         }'

上传CSV文件
-----------

.. code-block:: bash

    curl -X POST "http://localhost:8080/api/admin/badword/upload" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -F "badWordFile=@badword.csv"

下载CSV文件
-----------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/badword/download" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o badword.csv

参考信息
========

- :doc:`api-admin-overview` - Admin API概述
- :doc:`api-admin-suggest` - 建议管理API
- :doc:`api-admin-elevateword` - 提升词API
- :doc:`../../admin/badword-guide` - 屏蔽词管理指南

