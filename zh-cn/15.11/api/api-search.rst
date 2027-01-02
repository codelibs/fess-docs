========
搜索 API
========

本文档介绍 |Fess| v2 搜索 API。
公共响应信封、错误模型及 CSRF 相关内容，请参阅 :doc:`api-overview`。

基础 URL 为 ``http://<Server Name>/api/v2/``\ （本地环境示例：\ ``http://localhost:8080/api/v2``\ ）。

``q`` 参数可以使用与常规搜索界面相同的搜索语法，包括 AND/OR/NOT 搜索、字段指定搜索、通配符搜索、模糊搜索等。搜索语法的详细说明请参阅 :doc:`../user/index`。

搜索文档
========

请求
----

==================  ====================================================
HTTP 方法            GET
端点                 ``/api/v2/search``
==================  ====================================================

搜索匹配查询的文档，并以公共信封格式返回结果。
载荷中的所有字段名均使用 ``snake_case``\ 。

请求参数
--------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 请求参数

   * - ``q``
     - 搜索词（URL 编码）。最大长度由 ``api.param.max.length``\ （默认值 1000）限制，超过时返回 ``invalid_request`` 错误（HTTP 400）。该限制与搜索引擎自身的限制无关。
   * - ``start``
     - 从 0 开始的起始位置（integer，\ ``>=0``\ ，默认值 ``0``\ ）。
   * - ``offset``
     - 请求 ``start`` 落在 ``rank.fusion.window_size`` （默认 ``200`` ）及其之后的页面时，原样发送上一页响应中的 ``offset`` （integer，\ ``>=0``\ ，默认值 ``0``\ ）。由 |Fess| 执行排名融合时（ ``rank.fusion.mode=legacy`` ，插件添加了搜索器的 ``keyword`` ，或搜索引擎无法融合的搜索），前面的页面是融合后的结果，后面的页面是关键词结果。 ``offset`` 是融合后靠前的结果中不在关键词结果范围内的条数，会把 ``start`` 相应往回移，使后面的页面与融合结果衔接，既无遗漏也无重复。由搜索引擎执行融合时，所有页面都会被融合， ``offset`` 为 ``0`` 。省略时为 ``0`` 。
   * - ``num``
     - 每页条数（integer，\ ``>=1``\ ，默认值 ``10``\ ）。\ ``<= 0`` 会返回 ``invalid_request``\ 。超过配置最大值的数值会被静默截断。是否被截断可通过比较请求中的 ``num`` 与响应中的 ``page_size`` 来判断。
   * - ``sort``
     - 排序方式（例：\ ``score``\ ）。
   * - ``lang``
     - 搜索语言。可重复指定（数组）。例：\ ``en``\ 。
   * - ``ex_q``
     - 附加查询表达式。可重复指定。
   * - ``collapse_group``
     - 列出一个折叠分组中的文档：指定某个结果的 ``collapsed_docs_group`` 。此时搜索不会折叠。在不折叠结果期间，按内容签名过滤（需要 CodeLibs 插件，没有插件时会被忽略）。
   * - ``fields.label``
     - 按标签名过滤。可重复指定。这是通用 ``fields.<name>`` 系列参数中最常用的情形，任意 ``fields.<name>`` 查询参数都会将结果限定为文档字段 ``<name>`` 与指定值匹配的文档。
   * - ``as.*``
     - 高级搜索条件。任意 ``as.<name>``\ （例：\ ``as.q``\ 、\ ``as.filetype``\ ）均会传递给高级搜索条件构建器。每个 name 可重复指定。
   * - ``track_total_hits``
     - 转发给搜索引擎，用于控制精确命中数统计（例：\ ``true`` 或整数阈值）。影响 ``record_count_relation`` 是 ``EQUAL_TO`` 还是 ``GREATER_THAN_OR_EQUAL_TO``\ 。不能指定 ``false`` ，否则会返回 ``invalid_request`` 。
   * - ``facet.field``
     - 分面字段。可重复指定（数组）。
   * - ``facet.query``
     - 分面查询。可重复指定（数组）。
   * - ``facet.size``
     - 返回的分面词最大数量（integer，``>=1`` ）。与 ``facet.field`` 或 ``facet.query`` 一起指定时，小于等于 ``0`` 的值和不是整数的值会返回 ``invalid_request`` （HTTP 400）。超过 ``query.facet.fields.size.max`` （默认值 ``1000`` ）的值会被静默截断。
   * - ``facet.minDocCount``
     - 分面词所包含的最小文档数（integer）。与 ``facet.field`` 或 ``facet.query`` 一起指定时，不是整数的值会返回 ``invalid_request`` 。
   * - ``facet.sort``
     - 分面排序方式。
   * - ``facet.missing``
     - 对无值文档的分面处理方式。
   * - ``geo.location.point``
     - 地理坐标中心点（例：\ ``35.0,139.0``\ ）。
   * - ``geo.location.distance``
     - 距中心点的距离（例：\ ``10km``\ ）。

表：请求参数

响应
----

成功时（200），以下字段会在公共信封的 ``response`` 下直接返回。

::

    {
      "response": {
        "status": 0,
        "q": "Fess",
        "query_id": "f8b1c2d3e4a5",
        "exec_time": 0.012,
        "query_time": 8,
        "page_size": 20,
        "page_number": 1,
        "record_count": 42,
        "record_count_relation": "EQUAL_TO",
        "page_count": 3,
        "offset": 0,
        "highlight_params": "&hq=Fess",
        "next_page": true,
        "prev_page": false,
        "start_record_number": 1,
        "end_record_number": 20,
        "page_numbers": ["1", "2", "3"],
        "partial": false,
        "timed_out": false,
        "shard_failed": false,
        "search_query": "title:Fess OR content:Fess",
        "requested_time": 1717142400000,
        "related_query": ["enterprise search"],
        "related_contents": [],
        "data": [
          {
            "doc_id": "a1b2c3d4e5f6",
            "url": "https://example.com/",
            "title": "Example",
            "content_description": "An example document about Fess.",
            "score": 1.2345
          }
        ],
        "facet_field": [
          {
            "name": "label",
            "result": [
              { "value": "news", "count": 12 }
            ]
          }
        ],
        "facet_query": [
          { "value": "filetype:html", "count": 30 }
        ],
        "permission_state": "RESOLVED"
      }
    }

各字段说明如下。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 响应字段

   * - ``q``
     - 搜索词（可为 null）。
   * - ``query_id``
     - 查询标识符。
   * - ``exec_time``
     - 执行时间（double，单位秒）。
   * - ``query_time``
     - 搜索引擎查询时间（int64，单位毫秒）。
   * - ``page_size``
     - 每页条数。
   * - ``page_number``
     - 当前页码。
   * - ``record_count``
     - 命中数量（int64）。精确计数仅到 ``query.track.total.hits``\ （默认：``10000``\ ）为止；命中数超过该值时，此值为上限数量，``record_count_relation`` 为 ``GREATER_THAN_OR_EQUAL_TO``\ 。可以通过请求的 ``track_total_hits`` 更改上限。
   * - ``record_count_relation``
     - ``EQUAL_TO`` 表示精确计数，\ ``GREATER_THAN_OR_EQUAL_TO`` 表示仅知下限。
   * - ``page_count``
     - 总页数。
   * - ``offset``
     - 请求后面的页面时要发送的请求参数 ``offset`` 的值（integer，\ ``>=0``\ ）。请参见请求参数中的 ``offset`` 。 |Fess| 未融合结果时为 ``0`` 。
   * - ``highlight_params``
     - 用于高亮的查询参数字符串。
   * - ``next_page``
     - 是否存在下一页（bool）。
   * - ``prev_page``
     - 是否存在上一页（bool）。
   * - ``start_record_number``
     - 本页起始记录编号。
   * - ``end_record_number``
     - 本页末尾记录编号。
   * - ``page_numbers``
     - 分页器中显示的页码数组（字符串）。
   * - ``partial``
     - 结果是否可能不完整（bool）。\ ``timed_out`` 或 ``shard_failed`` 为 ``true`` 时始终为 ``true``\ ；两者均为 ``false`` 时，也可能因无法执行搜索，或混合搜索中无法执行语义搜索（例如无法连接到嵌入提供商，此时仅返回关键词搜索的结果）等原因而为 ``true``\ 。
   * - ``timed_out``
     - 是否超过了搜索超时值 ``query.timeout``\ ，导致搜索引擎停止收集结果，或混合搜索中语义搜索未在 ``rank.fusion.timeout`` 内响应而被排除（bool）。
   * - ``shard_failed``
     - 是否有一个或多个分片搜索失败（bool）。
   * - ``search_query``
     - 实际执行的搜索查询。
   * - ``requested_time``
     - 请求时间（int64，epoch 毫秒）。
   * - ``related_query``
     - 相关查询的数组（字符串）。
   * - ``related_contents``
     - 相关内容的数组（字符串）。
   * - ``data``
     - 搜索结果数组，每条文档对应一个元素。仅包含 ``QueryFieldConfig#isApiResponseField`` 允许的字段，null 及空键会被排除。
   * - ``facet_field``
     - 仅在请求了分面字段时存在的数组。每个元素为 ``{name, result:[{value, count}]}``\ 。
   * - ``facet_query``
     - 仅在请求了分面查询时存在的数组。每个元素为 ``{value, count}``\ 。
   * - ``permission_state``
     - 执行搜索的用户的组和角色权限是否已解析完毕（ ``RESOLVED`` 、 ``PENDING`` 、 ``FAILED`` ）。 ``PENDING`` （解析中）和 ``FAILED`` （失败，或仅部分解析）表示该用户拥有的权限少于应有的权限，搜索结果中可能缺少本应可见的文档。访客为 ``RESOLVED`` 。

表：响应字段

.. note::

   当插件将搜索转到别处而不是执行搜索时（例如 DuckDuckGo 风格的 ``!g`` 等 bang），成功响应中只包含 ``q`` 和 ``redirect_url`` 。客户端应跳转到 ``redirect_url`` 。

.. note::

   ``partial`` 为 ``true``、 ``record_count`` 为 ``0`` 且 ``data`` 为空的结果，并不表示没有匹配的文档。当搜索引擎无法执行搜索时（例如已停止或无法连接），|Fess| 会以HTTP状态码200返回这种形式的响应；内置主题的搜索界面会将其显示为不完整的搜索，而不是错误。客户端在将0条命中视为“无搜索结果”之前，请先检查 ``partial``，并通过 :doc:`api-health` 确认搜索引擎是否可用：不可用期间，``/api/v2/health`` 返回503。当搜索引擎因容量不足拒绝搜索、索引已关闭，或搜索引擎未在 ``index.search.timeout`` 内响应搜索时，返回的是下表中说明的503，而不是这种响应。

错误响应
--------

错误模型详情请参阅 :doc:`api-overview`。该端点返回的 HTTP 状态码如下。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 错误响应

   * - 状态码
     - 说明
   * - 400 Bad Request
     - 请求不合法时（例如查询不正确、 ``num`` 小于等于 ``0`` 、 ``facet.*`` 参数不正确、 ``track_total_hits=false`` 等）。
   * - 401 Unauthorized
     - 需要认证时（“需要登录”设置已启用且调用方为匿名，或请求携带了未注册或已过期的访问令牌）。
   * - 403 Forbidden
     - 登录会话必须先修改密码时。 ``error.code`` 为 ``password_change_required`` （参见 :ref:`api-password-change-required` ）。
   * - 405 Method Not Allowed
     - 不允许使用该 HTTP 方法时。
   * - 500 Internal Server Error
     - 发生服务器内部错误时。
   * - 503 Service Unavailable
     - 搜索引擎因处理能力不足而拒绝了此次搜索时（搜索引擎返回了 429 或 503），或未在 ``index.search.timeout`` （默认: ``3m`` ）内响应时。 ``error.code`` 为 ``service_unavailable`` ，并附带指示等待秒数（ ``5`` ）的 ``Retry-After`` 响应头。查询本身没有问题，请稍等片刻后重试。

表：错误响应

全量文档获取（滚动搜索、NDJSON）
================================

请求
----

==================  ====================================================
HTTP 方法            GET
端点                 ``/api/v2/documents/all``
==================  ====================================================

以 NDJSON（\ ``application/x-ndjson``\ ）流式传输所有匹配查询的文档。
每行为 ``{"data":{...}}`` 对象，包含 ``QueryFieldConfig#isApiResponseField`` 允许的字段。但与 ``GET /search`` 不同，不包含搜索得分 ``score`` 。

当流中途失败时（包括搜索未在 ``index.search.timeout`` 内得到响应），状态码仍为 ``200`` ，最后一行会输出并刷新以下内容：

::

    {"error":{"code":"internal_error","message":"stream error"}}

因此，客户端必须检查最后一行的第一个键，以区分正常完成（\ ``data``\ ）还是服务器异常（\ ``error``\ ）。

查询由 ``q`` 、 ``sort`` 、 ``lang`` 、 ``ex_q`` 、 ``fields.*`` 、 ``as.*`` 构建。 ``num`` 是每批从搜索引擎读取的条数，并不是整个流的上限。结果不会折叠，``collapse_group`` 、 ``start`` 、 ``offset`` 、 ``track_total_hits`` 、 ``facet.*`` 、 ``geo.*`` 会被忽略。
滚动搜索默认是禁用的（``api.search.scroll=false``\ ）。禁用时返回 ``invalid_request``\ （400）。要启用它，请在 ``fess_config.properties`` 中设置 ``api.search.scroll=true``\ （参见 :doc:`../config/search-scroll`\ ）。

请求参数
--------

规范中明确列出的参数如下。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 请求参数

   * - ``q``
     - 搜索词。
   * - ``sort``
     - 排序方式。
   * - ``num``
     - 每页（滚动批次）条数（integer，\ ``>=1``\ ）。\ ``<= 0`` 会返回 ``invalid_request``\ 。
   * - ``lang``
     - 搜索语言。可重复指定（数组）。
   * - ``ex_q``
     - 附加查询表达式。可重复指定（数组）。
   * - ``fields.label``
     - 按标签名过滤。可重复指定（数组）。属于通用 ``fields.<name>`` 系列参数（参见 ``GET /search``\ ）。

表：请求参数

响应
----

成功时（200），Content-Type 为 ``application/x-ndjson``\ ，每行返回一条文档，格式如下。

::

    {"data":{"url":"https://example.com/","title":"Example"}}
    {"data":{"url":"https://example.org/","title":"Example Org"}}

错误响应
--------

错误模型详情请参阅 :doc:`api-overview`。该端点返回的 HTTP 状态码如下。

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 错误响应

   * - 状态码
     - 说明
   * - 400 Bad Request
     - 查询不合法、\ ``num <= 0``\ ，或 ``api.search.scroll=false`` 禁用了滚动搜索时。
   * - 401 Unauthorized
     - 需要认证时（“需要登录”设置已启用且调用方为匿名，或请求携带了未注册或已过期的访问令牌）。
   * - 403 Forbidden
     - 登录会话必须先修改密码时。 ``error.code`` 为 ``password_change_required`` （参见 :ref:`api-password-change-required` ）。
   * - 405 Method Not Allowed
     - 不允许使用该 HTTP 方法时。
   * - 500 Internal Server Error
     - 发生服务器内部错误时。
   * - 503 Service Unavailable
     - 搜索引擎无法处理该请求时（无法连接、因处理能力不足而拒绝了请求，或在发送第一个文档之前未在 ``index.search.timeout`` 内响应搜索）。 ``error.code`` 为 ``service_unavailable`` ，并附带指示等待秒数（ ``5`` ）的 ``Retry-After`` 响应头。请求本身没有问题，请稍等片刻后重试。

表：错误响应

相关主题
========

- :doc:`../user/search-field` - 字段指定搜索
- :doc:`../user/special-char` - 特殊字符与转义
- :doc:`../user/search-wildcard` - 通配符搜索
- :doc:`api-similar` - 相似文档 API
