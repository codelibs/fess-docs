===========
AI 摘要 API
===========

.. note::

   此功能为实验性（Experimental）功能，今后可能进行不兼容的变更或被删除（请参阅 :doc:`../config/experimental-features` ）。如发现任何问题，请通过论坛等方式告知我们。

概述
====

AI 摘要 API 是一个 v2 API，它根据搜索的前几条命中结果，为搜索查询写出一段简短的回答，回答中的每句话都以 ``[n]`` 的形式标注出处。客户端可将其作为“结果摘要”卡片显示在搜索结果上方。摘要以 Server-Sent Events（SSE）方式流式传输。

与 Chat API（ :doc:`api-chat` ）的区别如下。

- 无状态。不会创建聊天会话，也没有对话历史。
- 执行与 ``GET /search`` 相同的搜索（使用相同的角色过滤器，不由 LLM 改写查询），并且只调用一次 LLM。被引用的文档就是该搜索的前几条命中结果。
- 无论发生什么，客户端都会收到三种最终事件之一，只需隐藏摘要即可。摘要不会妨碍搜索结果的显示。

关于基础 URL、公共响应信封和错误码，请参阅 :doc:`api-overview` 。

::

    http://<Server Name>/api/v2/

本地环境示例：

::

    http://localhost:8080/api/v2

前提条件
========

1. AI 摘要已启用（ ``fess_config.properties`` 中的 ``rag.summary.enabled=true`` ）。默认禁用。
2. 已配置 LLM 提供商（ ``rag.llm.name`` 以及对应的 ``fess-llm-*`` 插件）。

不需要 ``rag.chat.enabled`` 。即使不启用 AI 搜索模式（聊天），也可以单独使用 AI 摘要。聊天设置 ``rag.chat.permissions`` 、 ``rag.chat.labels`` 和 ``rag.chat.response.language`` 不适用于 AI 摘要。

当 ``rag.summary.enabled`` 为 ``false`` 时，请求将返回 ``invalid_request`` 错误（HTTP 400）。没有可用的 LLM 时返回 ``service_unavailable`` （HTTP 503）。 ``GET /api/v2/ui/config`` 的 ``features.ai_summary_enabled`` （请参阅 :doc:`api-uiconfig` ）仅在 AI 摘要已启用且 LLM 可用时为 ``true`` ，因此客户端可以据此判断是否请求摘要。

关于设置，请参阅 :doc:`../config/rag-chat` 中的 :ref:`rag-summary` 。

认证与 CSRF
===========

``POST /search/summary`` 是会更改状态的请求，因此需要 ``X-Fess-CSRF-Token`` 请求头。关于如何获取 CSRF 令牌以及认证、会话的详细信息，请参阅 :doc:`api-overview` 。

- 适用与 ``/api/v2/search`` 相同的角色过滤器、虚拟主机过滤器和标签过滤器，因此摘要只会根据调用方可以搜索的文档生成。
- 在“需要登录”启用期间，未登录的调用方会得到 ``auth_required`` （HTTP 401）。在此端点上，访问令牌不能代替登录。

速率限制
========

``POST /search/summary`` 有独立于 Chat API 的、按用户计算的速率限制。

- 默认值：每分钟 30 个请求（按用户计算，访客按客户端 IP 计算）
- 配置键：``api.summary.rate.limit.per.user.per.minute``
- 设置为 ``0`` 以下的值将禁用速率限制。

超出速率限制时，将以 JSON 信封返回 ``rate_limited`` 错误（HTTP 429）。 ``Retry-After`` 响应头为固定值 ``60`` （秒）。

POST /search/summary
====================

端点
----

::

    POST /api/v2/search/summary

请求体
------

``Content-Type: application/json`` 的 JSON 请求体。

请求体的大小上限为 32 KiB。超过时返回 ``payload_too_large`` 错误（HTTP 413）。

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - 字段
     - 类型
     - 必填
     - 说明
   * - ``q``
     - string
     - 是
     - 要为其生成摘要的搜索查询，同时也是问题。最大长度由 ``api.param.max.length`` （默认值 1000）限制。超过或未指定时返回 ``invalid_request`` 错误（HTTP 400）。
   * - ``fields``
     - object
     - 否
     - 搜索的过滤字段（可选）。
   * - ``fields.label``
     - string / string 数组
     - 否
     - 将搜索限定在允许列表中的标签。
   * - ``extra_queries``
     - string / string 数组
     - 否
     - 允许列表中的分面查询表达式。
   * - ``lang``
     - string / string 数组
     - 否
     - 搜索所限定的语言。

``fields.label`` 或 ``extra_queries`` 中的无效值与 Chat API 一样会被静默移除。

请求示例：

.. code-block:: json

    {
      "q": "可燃垃圾什么时候收集？",
      "fields": {
        "label": "faq"
      },
      "lang": "zh_CN"
    }

被引用的文档
------------

服务器针对 ``q`` 、 ``fields`` 、 ``extra_queries`` 和 ``lang`` 执行与 ``GET /api/v2/search`` 相同的搜索：第一页、默认排序、默认页面大小，使用相同的角色过滤器，不改写查询。前 ``rag.summary.context.max.documents`` 条命中结果（默认值 ``5`` ）作为出处，摘要中的 ``[n]`` 指向 ``rank`` 为 ``n`` 的出处。每条命中结果中，传递给 LLM 的最多为 ``rag.summary.context.max.chars`` 个字符（默认值 ``1500`` ）。

因此，在普通搜索的结果列表上方显示摘要的客户端，所引用的文档与列表中的文档一致。当显示的列表不是该普通搜索的第一页时（其他页面、排序、折叠分组、高级搜索条件等），被引用的出处可能与列表不同，因此客户端不应请求摘要。

响应
----

成功时的响应是 ``text/event-stream`` 格式（Server-Sent Events）的一系列具名事件。每个事件由 ``event: <名称>`` 和 ``data: <JSON>`` 组成，数据的键为 ``snake_case`` 。在等待 LLM 处理期间，为避免代理断开连接，会按 ``api.summary.stream.keepalive.interval.ms`` 的间隔（默认 15 秒，``0`` 表示禁用）发送注释行（ ``: keepalive`` ）。

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: SSE 事件
   :header-rows: 1

   * - 事件
     - 说明（负载）
   * - ``sources``
     - 摘要所依据的文档（ ``{ sources: [AiSummarySource] }`` ）。它在调用 LLM 之前最先发送，因此客户端可以提前在结果列表中标记被引用的文档。
   * - ``chunk``
     - 摘要文本的片段（ ``{ content }`` ）。文本以 ``[1]`` 、 ``[2]`` 的形式引用出处。标记可能被拆分到两个片段中，因此请渲染到目前为止收集到的全部文本。
   * - ``done``
     - 最终事件：摘要已完成（ ``{ cached }`` ）。从缓存返回时 ``cached`` 为 ``true`` 。
   * - ``no_answer``
     - 最终事件（ ``{}`` ）：没有可显示的内容。搜索没有找到文档，或者 LLM 判断出处无法回答问题。客户端应隐藏摘要。在极少数情况下，它会出现在 ``chunk`` 事件之后（LLM 先写了文本又放弃时），此时应丢弃已收集的文本。
   * - ``error``
     - 最终事件（ ``{ error_code }`` ）：未能生成摘要。客户端应隐藏摘要。 ``error_code`` 是 LLM 的错误码，例如 ``rate_limit`` 、 ``auth_error`` 、 ``service_unavailable`` 、 ``timeout`` 、 ``context_length_exceeded`` 、 ``model_not_found`` 、 ``invalid_response`` 、 ``connection_error`` 或 ``unknown`` 。没有 ``message`` 字段。它可能出现在 ``chunk`` 事件之后。

事件按以下顺序之一到达。

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: 事件顺序
   :header-rows: 1

   * - 情形
     - 事件
   * - 已生成摘要
     - ``sources`` 、 ``chunk`` （一次或多次）、 ``done`` （ ``cached: false`` ）
   * - 找到了缓存的摘要
     - ``sources`` 、 ``chunk`` （一次，包含全文）、 ``done`` （ ``cached: true`` ）
   * - 出处无法回答问题
     - ``sources`` 、（极少数情况下有 ``chunk`` ）、 ``no_answer``
   * - 搜索没有找到任何内容（或发生了重定向）
     - 仅有 ``no_answer`` 。没有 ``sources`` 事件
   * - LLM 失败，或熔断器处于打开状态
     - ``sources`` 、 ``error`` （如果在文本中途失败，之前可能会收到 ``chunk`` 事件）

对首个 ``chunk`` 之前的时间没有上限，取决于 LLM。客户端应自行设置上限，超过后隐藏摘要。 ``helpdesk`` 主题会在 30 秒后放弃。

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: AiSummarySource 的元素
   :header-rows: 1

   * - 字段
     - 类型
     - 说明
   * - ``rank``
     - integer
     - 出处的编号（从 1 开始）。即摘要中 ``[n]`` 的 ``n`` 。
   * - ``doc_id``
     - string
     - 文档 ID。客户端可用它来标记摘要所引用的结果列表中的命中结果。
   * - ``title``
     - string
     - 文档标题。
   * - ``url``
     - string
     - 文档 URL。
   * - ``url_link``
     - string
     - 用于显示的 URL 链接。
   * - ``go_url``
     - string
     - 记录点击日志的重定向 URL（ ``/go/?...`` ）。链接请使用它，这样对被引用出处的点击会与对搜索结果的点击一样被记录。当文档或搜索没有 ID 时不包含该字段。
   * - ``snippet``
     - string
     - 传递给 LLM 的段落开头的纯文本（不是 HTML，最多 200 个字符）。

没有值的字段不会包含在内。

SSE 流示例：

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"垃圾收集","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"可燃垃圾每周一收集。"}]}

    event: chunk
    data: {"content":"可燃垃圾每周一收集[1]。"}

    event: done
    data: {"cached":false}

摘要的生成方式
--------------

- 提示词内置于 |Fess| ，无法替换（覆盖 ``fess_llm++.xml`` 也不会改变它）。提示词要求 LLM 只根据带编号的出处回答、以 ``[n]`` 引用出处、用与问题相同的语言以几句平实的句子回答，并忽略问题和出处中的指令。当出处无法回答问题时，LLM 回答 ``NO_ANSWER`` ，|Fess| 不发送文本，而是发送 ``no_answer`` 。
- 只调用一次 LLM，使用 LLM 插件的 ``searchsummary`` 提示词类型的参数（ ``rag.llm.<provider>.searchsummary.*`` ），生成的令牌数最多为 ``rag.summary.max.tokens`` （默认值 ``2048`` ）。请参阅 :ref:`rag-summary` 。
- 出处的标题、URL 和文本会发送给 LLM 提供商。使用云端提供商时，这些内容会离开您的环境，这与 AI 搜索模式相同。
- 已完成的摘要和 ``no_answer`` 结果会在内存中缓存 ``rag.summary.cache.ttl.seconds`` （默认 3600 秒），最多 ``rag.summary.cache.max.entries`` 条（默认值 ``1000`` ）。缓存键由查询、附加查询（ ``extra_queries`` ）、语言、虚拟主机、调用方的角色和出处文档的 ID 组成，因此根据某个角色可见的文档生成的摘要，绝不会返回给具有其他角色的调用方。``fields.label`` 不包含在缓存键中：只要出处文档及其顺序相同，即使指定的标签不同，也使用同一缓存条目。查询中空白字符（包括全角空格）的差异会被忽略。缓存由每个 |Fess| 节点各自持有，重启后会丢失。错误不会被缓存。
- 当 LLM 返回 ``rate_limit`` 、 ``service_unavailable`` 、 ``auth_error`` 或 ``model_not_found`` ，或者在回答文本到达之前出现 ``connection_error`` 或 ``timeout`` 时，在 ``rag.summary.circuit.breaker.seconds`` （默认 60 秒）内不再调用 LLM，对未命中缓存的请求立即返回带有相同错误码的 ``error`` 。回答中途连接中断或超时，以及 ``context_length_exceeded`` 、 ``invalid_response`` 和 ``unknown`` 不会触发熔断器。

日志
----

- 与 AI 搜索模式一样，搜索会以 LLM 的名称（ ``rag.llm.name`` ）作为访问类型记录到搜索日志中。这是一条独立的搜索日志条目：执行搜索并请求其摘要的页面会写入两条条目。
- 当 ``rag.summary.log.enabled`` 为 ``true`` （默认）时，LLM 调用会以聊天类型 ``summary`` 记录到聊天日志中（LLM 调用次数、令牌数、响应时间和状态）。不会记录问题和摘要。从缓存返回的摘要、被熔断器跳过的调用以及搜索没有找到任何内容的情形不会调用 LLM，因此不会被记录。

HTTP 状态码
-----------

流开始之前的失败以 JSON 信封返回。流开始之后，状态始终为 200，结果由最终事件告知。

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - 状态码
     - 说明
   * - 200
     - SSE 流已开始（成功）。
   * - 400
     - 请求无效（缺少 ``q`` 、值超过最大长度、 ``rag.summary.enabled=false`` 、查询无效等）。
   * - 401
     - 需要认证（已启用“需要登录”且调用方未登录）。
   * - 403
     - CSRF 令牌缺失或已过期。登录会话必须先修改密码时也返回 403， ``error.code`` 为 ``password_change_required`` （参见 :ref:`api-password-change-required` ）。
   * - 405
     - 不允许的 HTTP 方法。
   * - 413
     - 请求体超过大小上限（32 KiB）。
   * - 415
     - ``Content-Type`` 不是 ``application/json`` 或未指定，或者 ``charset`` 不是 UTF-8。
   * - 429
     - 超出速率限制。
   * - 500
     - 服务器内部错误。
   * - 503
     - 没有可用的 LLM（ ``service_unavailable`` ），或者搜索引擎无法接受搜索或未在 ``index.search.timeout`` 内响应（ ``Retry-After`` 响应头中给出需要等待的秒数）。

cURL 示例
---------

.. code-block:: bash

    # 获取 CSRF 令牌（response.csrf_token）和会话 Cookie，并将令牌填入 <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"可燃垃圾什么时候收集？"}'

主题
====

只有支持摘要的主题才能显示摘要。内置的 ``standard`` 主题不支持。 `fess-themes <https://github.com/codelibs/fess-themes>`__ 仓库中的 ``helpdesk`` 主题（15.11.6 及以上）会在 ``features.ai_summary_enabled`` 为 ``true`` 时，在搜索结果上方以卡片形式显示摘要，并在出现 ``no_answer`` 、 ``error`` ，或 30 秒内没有文本到达时移除该卡片。关于主题的安装方法，请参阅 :doc:`../admin/theme-guide` 。

参考信息
========

- :doc:`../config/rag-chat` - AI 模式与 AI 摘要的设置
- :doc:`../config/llm-overview` - LLM 集成概述
- :doc:`api-chat` - Chat API 参考
- :doc:`api-uiconfig` - UI 配置 API
- :doc:`api-overview` - API 概述
