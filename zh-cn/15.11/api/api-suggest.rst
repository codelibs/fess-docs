===========
建议词 API
===========

获取建议词列表
==============

请求
----

==================  ====================================================
HTTP 方法            GET
端点                 ``/api/v2/suggest-words``
==================  ====================================================

向 |Fess| 发送 ``http://<Server Name>/api/v2/suggest-words?q=fes`` 等形式的请求，可以获取与输入前缀匹配的建议词列表（JSON 格式）。

建议词有以下三个来源：

- **文档** — 由已爬取的文档生成。要获取此类建议词，需在管理界面的“系统 > 通用”中启用“按文档建议”。
- **搜索词（搜索日志）** — 由用户的搜索日志生成。要获取此类建议词，需在管理界面的“系统 > 通用”中启用“按搜索词建议”。
- **用户词典** — 由管理员注册的建议词。无论以上设置如何，始终返回。

即使“按文档建议”和“按搜索词建议”均未启用，API 也不会报错，仅是相应的建议词不会出现在结果中。
此外，建议词会根据请求用户的角色自动进行过滤。

有关公共响应信封及错误模型，请参阅 :doc:`api-overview`。

请求参数
--------

可用的请求参数如下。

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: 请求参数

   * - q
     - 用于建议的搜索词（前缀）。如果省略，则不进行前缀过滤，直接返回建议词。最大长度为 ``api.param.max.length``\ （默认值 1000）个字符，以半角或全角空格分隔的词数上限为 ``api.suggest.max.terms``\ （默认值 20）。超过时返回 ``invalid_request`` 错误（HTTP 400）。（例）\ ``q=fes``
   * - num
     - 建议词的最大数量（1 以上的整数）。默认值 ``10``\ 。小于等于 0 时返回 ``invalid_request``\ （HTTP 400）。超过 ``paging.search.page.max.size``\ （默认值 ``100``\ ）的值会被限制为该值。如果指定了非数值，则使用默认值。（例）\ ``num=20``
   * - fn
     - 限定建议范围的字段名。可重复指定，以数组形式处理。最多 ``api.param.max.array.size``\ （默认值 100）个值，每个值最长 ``api.param.max.length``\ （默认值 1000）个字符。超过时返回 ``invalid_request`` 错误（HTTP 400）。（例）\ ``fn=content&fn=title``
   * - lang
     - 搜索语言。可重复指定，以数组形式处理。值按照 ``query.language.mapping`` 转换为语言代码（例如 ``en-US`` 转换为 ``en``\ ），不支持的值和重复的值会被去除。按指定顺序使用前 ``api.suggest.max.languages``\ （默认值 5）个，其余的会被忽略且不报错。值的个数和长度上限与 ``fn`` 相同。（例）\ ``lang=en``
   * - label
     - 用于过滤的标签名。可重复指定，以数组形式处理。指定的值将与各建议词的 ``types`` 进行匹配。值的个数和长度上限与 ``fn`` 相同。（例）\ ``label=java``

.. note::

   在 v2 中，指定字段名的参数为 ``fn``\ （而非 v1 的 ``fields``\ ）。
   ``fn`` 不使用逗号分隔，而是通过重复指定参数来传递多个值。

响应
----

成功时，返回如下公共信封格式的响应。

::

    {
      "response": {
        "status": 0,
        "q": "fes",
        "page_size": 10,
        "record_count": 355,
        "query_time": 18,
        "suggest_words": [
          {
            "text": "fess",
            "types": [
              "label1"
            ]
          }
        ]
      }
    }

``response`` 各元素说明如下。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 响应信息

   * - q
     - 请求的搜索词（字符串）。省略 ``q`` 时返回空字符串。
   * - page_size
     - 实际返回的建议词数量（\ ``suggest_words`` 的元素个数，整数）。它不是 ``num`` 的值，可能小于 ``num``\ 。
   * - record_count
     - 建议词的匹配总数（64 位整数）。
   * - query_time
     - 查询处理时间，单位毫秒（64 位整数）。
   * - suggest_words
     - 建议词的数组。每个元素包含 ``text`` 和 ``types``\ 。
   * - text
     - 建议词（字符串）。
   * - types
     - 与建议词关联的标签数组（字符串数组）。各标签来源于文档的 ``label`` 或 ``virtual_host`` 字段的值，或从搜索日志中提取的过滤条件。没有标签时返回空数组。

.. note::

   ``types`` 中存储的是标签值，而非建议词的类型（如 ``document`` 或 ``query`` 等类型值）。该数组对应 v1 建议词条目中的 ``labels`` 字段。
   ``label`` 请求参数会对这些 ``types`` 值进行过滤。

使用示例
========

使用 curl 命令的请求示例：

::

    curl "http://localhost:8080/api/v2/suggest-words?q=fes"

错误响应
========

建议词 API 失败时，将返回公共错误信封。错误模型详情请参阅 :doc:`api-overview`。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 错误响应

   * - 状态码
     - 说明
   * - 400 Bad Request
     - ``num`` 小于等于 ``0``\ ，\ ``q``\ 、\ ``fn``\ 、\ ``lang``\ 、\ ``label`` 超过 ``api.param.max.length`` 或 ``api.param.max.array.size``\ ，或者 ``q`` 的词数超过 ``api.suggest.max.terms`` 时。\ ``error.code`` 为 ``invalid_request``\ 。
   * - 401 Unauthorized
     - 需要认证时（“需要登录”设置已启用且调用方为匿名，或请求携带了未注册或已过期的访问令牌）。
   * - 403 Forbidden
     - 登录会话必须先修改密码时。 ``error.code`` 为 ``password_change_required`` （参见 :ref:`api-password-change-required` ）。
   * - 405 Method Not Allowed
     - 指定了不支持的 HTTP 方法时。\ ``Allow`` 响应头中会指示 ``GET``\ 。
   * - 500 Internal Server Error
     - 发生服务器内部错误时。
   * - 503 Service Unavailable
     - 搜索引擎无法处理该请求时（无法连接，或因处理能力不足而拒绝了请求）。 ``error.code`` 为 ``service_unavailable`` ，并附带指示等待秒数（ ``5`` ）的 ``Retry-After`` 响应头。请求本身没有问题，请稍等片刻后重试。
