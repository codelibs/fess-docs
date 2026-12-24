==========================
AI搜索模式功能配置
==========================

.. note::

   此功能为实验性（Experimental）功能，今后可能进行不兼容的变更或被删除（请参阅 :doc:`experimental-features` ）。如发现任何问题，请通过论坛等方式告知我们。

概述
====

AI搜索模式（RAG：检索增强生成）是通过LLM（大型语言模型）扩展 |Fess| 搜索结果，以对话形式提供信息的功能。用户可以用自然语言提问，获得基于搜索结果的详细回答。

|Fess| 15.6 中，LLM功能已作为 ``fess-llm-*`` 插件分离提供。
核心配置及LLM提供商专属配置在 ``fess_config.properties`` 中进行，LLM提供商的选择（ ``rag.llm.name`` ）仅在 ``system.properties`` 或管理界面中进行。

搜索流水线
==========

AI搜索模式并非通过专用的向量索引，而是通过标准的 |Fess| 搜索流水线（Rank Fusion）获取源文档，同时适用 |Fess| 常规的基于角色和标签的访问控制。
默认使用关键词（BM25）搜索，LLM本身不会执行文档的搜索、排名或嵌入（embedding）。

不同的请求类型所执行的流水线略有差异：

- ``POST /api/v2/chat/stream`` （由Web界面使用）执行完整流程：**意图检测 → 搜索 → LLM关联度评估 → 内容获取 → 回答生成**\ （流式）。
- ``POST /api/v2/chat`` （非流式）执行较短的流程：**意图检测 → 搜索 → 回答生成**\ （不含关联度评估及独立的内容获取阶段）。

在流式流程中，会额外调用一次LLM来\ **评估搜索结果**\ ，仅保留其判断为相关的文档，然后再生成回答。

AI搜索模式的工作原理
====================

AI搜索模式通过以下多阶段流程运行。

1. **意图分析阶段**：分析用户的问题，提取最适合搜索的关键词
2. **搜索阶段**：使用提取的关键词通过 |Fess| 搜索引擎搜索文档
3. **查询再生成回退**：当没有搜索结果时，LLM重新生成查询并重试搜索
4. **评估阶段**：评估搜索结果的相关性，选择最合适的文档
5. **生成阶段**：LLM基于选择的文档生成回答
6. **输出阶段**：向用户返回回答和来源信息（支持Markdown渲染）

通过此流程，可以提供比简单关键词搜索更理解上下文的高质量回答。
查询再生成可以在初始搜索查询不够理想时提高回答的覆盖范围。

基本配置
========

AI搜索模式功能的配置分为核心配置和提供商配置两部分。

核心配置（fess_config.properties）
----------------------------------

启用AI搜索模式功能的基本配置。
在 ``app/WEB-INF/classes/fess_config.properties`` 中进行设置。

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

提供商配置（system.properties / 管理界面）
-------------------------------------------------

LLM提供商的选择在管理界面或系统属性中进行。

**从管理界面配置时**：

在管理界面 > 系统 > 通用的设置页面中，选择要使用的LLM提供商。

**在system.properties中配置时**：

::

    # 选择LLM提供商（ollama, openai, gemini, bedrock, claude）
    rag.llm.name=ollama

有关LLM提供商的详细配置，请参阅以下内容：

- :doc:`llm-ollama` - Ollama配置
- :doc:`llm-openai` - OpenAI配置
- :doc:`llm-gemini` - Google Gemini配置
- :doc:`llm-bedrock` - Amazon Bedrock配置
- :doc:`llm-claude` - Anthropic Claude配置

配置路径快速参考
================

|Fess| 15.11 中，配置项分为两个系列：FessConfig 系列（ ``fess_config.properties`` ）和
SystemProperty 系列（ ``system.properties`` ，持久化在 OpenSearch 中）。两者的配置路径不同，请勿混淆。

.. list-table::
   :header-rows: 1
   :widths: 35 18 32 15

   * - 属性
     - 系列
     - 通过 Docker / JVM 选项传递的方式
     - 管理界面
   * - ``rag.chat.enabled``
     - FessConfig
     - ``-Dfess.config.rag.chat.enabled=true``
     - 无
   * - ``rag.summary.enabled``
     - FessConfig
     - ``-Dfess.config.rag.summary.enabled=true``
     - 无
   * - ``rag.llm.name``
     - SystemProperty
     - ``-Dfess.system.rag.llm.name=gemini`` （仅作为初始默认值）
     - 有（通用设置）
   * - ``rag.llm.gemini.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.gemini.api.key=...``
     - 无
   * - ``rag.llm.gemini.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.gemini.model=...``
     - 无
   * - ``rag.llm.openai.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.openai.api.key=...``
     - 无
   * - ``rag.llm.openai.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.openai.model=...``
     - 无
   * - ``rag.llm.ollama.api.url``
     - FessConfig
     - ``-Dfess.config.rag.llm.ollama.api.url=...``
     - 无
   * - ``rag.llm.bedrock.region``
     - FessConfig
     - ``-Dfess.config.rag.llm.bedrock.region=...``
     - 无
   * - ``rag.llm.bedrock.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.bedrock.model=...``
     - 无
   * - ``rag.llm.claude.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.claude.api.key=...``
     - 无
   * - ``rag.llm.claude.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.claude.model=...``
     - 无

.. note::

   API 密钥（``rag.llm.*.api.key``）请通过 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 之类的环境变量传递，而不要作为 ``-D`` 选项传递（参见 :ref:`config-env-override`）。如果像上表中的 ``-Dfess.config.rag.llm.gemini.api.key=...`` 这样指定，该值会显示在进程列表中，并且启动时会输出警告。

.. note::

   ``rag.llm.type`` 是 |Fess| 15.5 及以前的旧属性名。15.6 及以后已改为 ``rag.llm.name``，写入 ``rag.llm.type`` 的值不会被读取。

核心配置列表
============

可在 ``fess_config.properties`` 中设置的核心配置列表。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.chat.enabled``
     - 启用AI搜索模式功能
     - ``false``
   * - ``rag.chat.context.max.documents``
     - 上下文中包含的最大文档数
     - ``5``
   * - ``rag.chat.session.timeout.minutes``
     - 会话超时时间（分钟）
     - ``30``
   * - ``rag.chat.session.max.size``
     - 可同时保持的最大会话数
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - 对话历史中保留的最大消息数
     - ``30``
   * - ``rag.chat.content.fields``
     - 从文档获取的字段
     - ``title,url,content,doc_id,content_title,content_description``
   * - ``rag.chat.message.max.length``
     - 用户消息的最大字符数。此值以 System Property 形式读取。请通过 System Properties 或 ``-Dfess.system.rag.chat.message.max.length`` 进行设置。
     - ``4000``
   * - ``rag.chat.highlight.fragment.size``
     - 搜索高亮的片段大小
     - ``500``
   * - ``rag.chat.highlight.number.of.fragments``
     - 搜索高亮的片段数
     - ``3``
   * - ``rag.chat.content.fulltext.max.length``
     - ``content_length`` 超过此值的文档，在回答上下文中使用高亮摘要而非全文的阈值
     - ``3000``
   * - ``rag.chat.answer.highlight.fragment.size``
     - 从大型文档提取回答上下文摘要时的高亮片段大小
     - ``1000``
   * - ``rag.chat.answer.highlight.number.of.fragments``
     - 从大型文档提取回答上下文摘要时的高亮片段数
     - ``5``
   * - ``rag.chat.history.assistant.content``
     - 助手历史中包含的内容类型（ ``full`` / ``smart_summary`` / ``source_titles`` / ``source_titles_and_urls`` / ``truncated`` / ``none`` ）
     - ``smart_summary``
   * - ``rag.chat.history.titles.max.count``
     - ``smart_summary`` 模式下每轮保留的参照文档标题最大数
     - ``5``

生成参数
================

|Fess| 15.11 中，生成参数（最大token数、temperature等）按提供商和提示词类型分别进行设置。这些配置不是核心配置，而是作为各 ``fess-llm-*``
插件的配置进行管理。

详情请参阅各提供商的文档：

- :doc:`llm-ollama` - Ollama生成参数配置
- :doc:`llm-openai` - OpenAI生成参数配置
- :doc:`llm-gemini` - Google Gemini生成参数配置
- :doc:`llm-bedrock` - Amazon Bedrock生成参数配置
- :doc:`llm-claude` - Anthropic Claude生成参数配置

上下文配置
================

从搜索结果传递给LLM的上下文配置。

核心配置
--------

以下配置在 ``fess_config.properties`` 中进行。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.chat.context.max.documents``
     - 上下文中包含的最大文档数
     - ``5``
   * - ``rag.chat.content.fields``
     - 从文档获取的字段
     - ``title,url,content,doc_id,content_title,content_description``

提供商专属配置
-----------------------

以下配置按提供商在 ``fess_config.properties`` 中进行。

- ``rag.llm.{provider}.{promptType}.context.max.chars`` - 上下文最大字符数
- ``rag.llm.{provider}.chat.evaluation.max.relevant.docs`` - 评估阶段选择的最大相关文档数

``{provider}`` 处填入 ``ollama``、``openai``、``gemini``、``bedrock``、``claude`` 等提供商名称。
``{promptType}`` 处填入 ``intent``、``evaluation``、``answer``、``summary``、``faq``、``queryregeneration``、
``unclear``、``noresults``、``docnotfound``、``direct`` 等提示词类型。
支持的提示词类型列表在各插件的 ``*LlmClient`` 实现中定义。

详情请参阅各提供商的文档。

内容字段
--------------------

``rag.chat.content.fields`` 可指定的字段：

- ``title`` - 文档标题
- ``url`` - 文档URL
- ``content`` - 文档正文
- ``doc_id`` - 文档ID
- ``content_title`` - 内容标题
- ``content_description`` - 内容描述

系统提示词
==================

|Fess| 15.11 中，系统提示词不在属性文件中定义，而是在各 ``fess-llm-*``
插件的DI XML（``fess_llm++.xml``）中定义。

自定义提示词
-------------------------

如需自定义系统提示词，请重新定义插件的组件。

1. 从正在使用的插件JAR文件中获取 ``fess_llm++.xml``
2. 将包含所需修改的完整组件定义，以 ``fess_llm+<组件名>.xml`` （例如 ``fess_llm+openaiLlmClient.xml`` ）为名创建在 ``app/WEB-INF/classes/`` 中
3. 不要将 ``fess_llm++.xml`` 本身的副本放入 ``app/WEB-INF/classes/`` 。这会导致组件被重复注册， |Fess| 无法启动

详情请参阅 :doc:`llm-overview` 。

每种提示词类型（意图分析、评估、生成）都定义了不同的系统提示词，并针对各自用途进行了优化。

详情请参阅各提供商的文档：

- :doc:`llm-ollama` - Ollama提示词配置
- :doc:`llm-openai` - OpenAI提示词配置
- :doc:`llm-gemini` - Google Gemini提示词配置
- :doc:`llm-bedrock` - Amazon Bedrock提示词配置
- :doc:`llm-claude` - Anthropic Claude提示词配置

会话管理
==============

聊天会话管理相关配置。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.chat.session.timeout.minutes``
     - 会话超时时间（分钟）
     - ``30``
   * - ``rag.chat.session.max.size``
     - 可同时保持的最大会话数
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - 对话历史中保留的最大消息数
     - ``30``

会话行为
----------------

- 用户开始新聊天时，创建新会话
- 会话中保存对话历史，可进行保持上下文的对话
- 超过超时时间后，会话自动删除
- 对话历史超过最大消息数时，从旧消息开始删除
- 会话（对话历史）保存在每个 |Fess| 节点的内存中。 |Fess| 重启后会丢失，此时指定之前的 ``session_id`` 进行聊天将开始一个新会话
- 节点之间不共享聊天会话（ ``FESS_SESSION_STORE=opensearch`` 不包含聊天会话）。使用多个节点时，请在负载均衡器上配置粘性会话

并发控制
============

对LLM的请求并发数按提供商在 ``fess_config.properties`` 中控制。

::

    # 各提供商的最大并发请求数（默认：5）
    rag.llm.ollama.max.concurrent.requests=5
    rag.llm.openai.max.concurrent.requests=5
    rag.llm.gemini.max.concurrent.requests=5

    # 获取并发许可的等待超时（毫秒，默认：30000）
    rag.llm.ollama.concurrency.wait.timeout=30000

并发控制的注意事项
-----------------------

- 请同时考虑LLM提供商端的速率限制进行设置
- 高负载环境中建议设置更小的值
- 达到并发数上限时，请求将进入队列依次处理
- 等待获取许可超过 ``concurrency.wait.timeout`` 时，请求将以超时错误失败

按调用方的限制
--------------

上述设置限制的是发往 LLM 的请求。此外，Chat API 还对每个调用方进行限制（已登录用户按用户，访客按客户端 IP）。以下设置在 ``system.properties`` 中进行。

.. list-table::
   :header-rows: 1
   :widths: 45 40 15

   * - 属性
     - 说明
     - 默认值
   * - ``api.chat.rate.limit.per.user.per.minute``
     - 每分钟请求数上限。 ``0`` 或更小时禁用
     - ``30``
   * - ``api.chat.max.concurrent.requests.per.user``
     - 可同时执行的请求数上限。 ``0`` 或更小时禁用
     - ``3``

详情请参阅 :doc:`../api/api-chat` 。

对话历史模式
============

``rag.chat.history.assistant.content`` 可以设置助手响应在对话历史中的存储方式。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 模式
     - 说明
   * - ``smart_summary``
     - （默认）省略助手响应的正文，每轮仅保留过去的搜索查询和参照文档的标题（从开头起最多 ``rag.chat.history.titles.max.count`` 条）
   * - ``full``
     - 完整保留响应原文
   * - ``source_titles``
     - 仅保留来源标题
   * - ``source_titles_and_urls``
     - 保留来源标题和URL
   * - ``truncated``
     - 将响应截断到最大字符数
   * - ``none``
     - 不保留历史

.. note::

   ``smart_summary`` 模式通过将响应正文替换为搜索查询和参照标题，可在高效保留上下文的同时减少 token 使用量。
   用户和助手的消息对按轮次分组，在字符预算内进行最优打包。
   历史的最大字符数和摘要的最大字符数由各 ``fess-llm-*`` 插件的 ``LlmClient`` 实现控制。

查询再生成
==========

当没有搜索结果或未找到相关结果时，LLM会自动重新生成查询并重试搜索。

- 搜索结果为零时：以原因 ``no_results`` 执行查询再生成
- 未找到相关文档时：以原因 ``no_relevant_results`` 执行查询再生成
- 再生成失败时回退到原始查询

此功能默认启用，并集成到同步和流式RAG流程中。
查询再生成提示词在各 ``fess-llm-*`` 插件中定义。

Markdown渲染
=============

AI搜索模式的响应以Markdown格式渲染。

- LLM的响应被解析为Markdown并转换为HTML
- 转换后的HTML经过清理，仅允许安全的标签和属性
- 支持标题、列表、代码块、表格、链接等Markdown语法
- 客户端使用 ``marked.js`` 和 ``DOMPurify``，服务端使用OWASP清理器

API使用
=========

AI搜索模式功能可通过REST API（v2 API）使用。
基础URL为 ``http://<服务器名称>/api/v2/``\ 。

Chat API 提供以下3个端点。

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 端点
     - 说明
   * - ``POST /api/v2/chat``
     - 批量（非流式）RAG 聊天补全
   * - ``POST /api/v2/chat/stream``
     - 流式 RAG 聊天补全（Server-Sent Events）
   * - ``DELETE /api/v2/chat/sessions/{session_id}``
     - 清除聊天会话的对话历史

请求以 ``Content-Type: application/json`` 的 JSON 请求体发送。
状态变更请求（ ``POST`` / ``DELETE`` ）需要 CSRF 令牌（ ``X-Fess-CSRF-Token`` 请求头）。
响应存储在公共信封 ``response`` 中。

.. note::

   |Fess| 15.5 及以前提供的 ``/api/v1/chat`` 系列表单参数形式的端点已废弃。
   15.11 中请使用 ``/api/v2/`` 下基于 JSON 的 API。

非流式API
---------

端点： ``POST /api/v2/chat``

请求体（JSON）：

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 字段
     - 必需
     - 说明
   * - ``message``
     - 是
     - 用户消息
   * - ``session_id``
     - 否
     - 会话 ID（继续对话时）。省略时由服务器创建并在响应中返回
   * - ``fields``
     - 否
     - 搜索步骤用的任意过滤字段（object）
   * - ``fields.label``
     - 否
     - 按标签过滤搜索
   * - ``extra_queries``
     - 否
     - 分面过滤用的附加查询表达式

请求示例：

.. code-block:: bash

    # 获取 CSRF 令牌（response.csrf_token）和会话 Cookie，并将令牌填入 <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"请告诉我Fess的安装方法"}'

响应示例：

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123",
        "content": "Fess的安装方法是...",
        "sources": [
          {
            "rank": 1,
            "title": "安装指南",
            "url": "https://...",
            "doc_id": "...",
            "snippet": "..."
          }
        ]
      }
    }

流式API
-------

端点： ``POST /api/v2/chat/stream``

请求体与 ``POST /api/v2/chat`` 相同（JSON）。
响应以 Server-Sent Events（SSE）格式流式返回。

请求示例：

.. code-block:: bash

    # 获取 CSRF 令牌（response.csrf_token）和会话 Cookie，并将令牌填入 <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat/stream" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"message":"请告诉我Fess的特点"}'

SSE事件：

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 事件
     - 说明（载荷）
   * - ``phase``
     - 处理阶段的开始/完成（ ``intent`` , ``search`` , ``evaluate`` , ``fetch`` , ``answer`` ）。 ``{ phase, status, message?, keywords?, hit_count?, ... }``
   * - ``chunk``
     - 生成的文本片段（ ``{ content }`` ）
   * - ``retry``
     - LLM 请求被重试时通知（ ``{ phase, operation, attempt, max_attempts, sleep_ms, cause? }`` ）
   * - ``waiting``
     - 等待并发许可获取等长时间阶段的进度（ ``{ phase, reason, elapsed_ms, timeout_ms }`` ）
   * - ``fallback``
     - 因搜索结果为零等原因导致查询被再生成时通知（ ``{ phase, reason, original_query?, new_query? }`` ，原因为 ``no_results`` 或 ``no_relevant_results`` ）
   * - ``warning``
     - 发生可恢复警告时通知（ ``{ phase, code, detail? }`` 。如推理模型 token 耗尽等）
   * - ``sources``
     - 参照来源文档信息（ ``{ sources: [...] }`` ）
   * - ``done``
     - 处理完成（ ``{ session_id, html_content? }`` ）。 ``html_content`` 包含 Markdown 渲染后的 HTML 字符串
   * - ``error``
     - 流终止的中途失败（ ``{ phase?, message, error_code }`` ）。超时、上下文长度超出、模型未找到、无效响应、连接错误等

清除会话
--------

端点： ``DELETE /api/v2/chat/sessions/{session_id}``

清除指定会话的对话历史。成功时返回 ``cleared: true``\ 。

详细的API文档（认证、CSRF、速率限制、HTTP状态码）请参阅 :doc:`../api/api-chat`。

Web界面
===================

在 |Fess| 的Web界面中，可以从搜索界面使用AI搜索模式功能。

开始聊天
--------------

1. 访问 |Fess| 搜索界面
2. 点击聊天图标
3. 显示聊天面板

使用聊天
--------------

1. 在文本框中输入问题
2. 点击发送按钮或按Enter键
3. 显示AI助手的回答
4. 回答中包含参考来源的链接

继续对话
----------

- 可以在同一聊天会话内继续对话
- 可以获得考虑前一个问题上下文的回答
- 点击“新对话”可重置会话

.. _rag-summary:

AI 摘要
=======

.. note::

   与 AI 搜索模式一样，AI 摘要也是实验性（Experimental）功能（请参阅 :doc:`experimental-features` ）。

AI 摘要根据搜索的前几条命中结果写出一段简短的回答，并标注 ``[1]`` 这样的出处，主题可以将其显示在搜索结果上方。它是独立于聊天的功能：不创建会话，只调用一次 LLM，也不需要 ``rag.chat.enabled`` 。通过 ``POST /api/v2/search/summary`` 使用（请参阅 :doc:`../api/api-summary` ）。主题必须支持它：内置的 ``bootstrap`` 主题不支持， `fess-themes <https://github.com/codelibs/fess-themes>`__ 仓库中的 ``helpdesk`` 主题（15.11.6 及以上）支持。

启用 AI 摘要
------------

1. 安装 LLM 提供商的 ``fess-llm-*`` 插件，并通过 ``rag.llm.name`` 选择它（请参阅 :doc:`llm-overview` ）。
2. 在 ``app/WEB-INF/classes/fess_config.properties`` 中进行如下设置，然后重启 |Fess| （在 Docker 中，在 ``FESS_JAVA_OPTS`` 中加入 ``-Dfess.config.rag.summary.enabled=true`` ，或设置环境变量 ``FESS_CONFIG_RAG_SUMMARY_ENABLED=true`` ）。

   ::

       rag.summary.enabled=true

3. 使用支持它的主题，并确认 ``GET /api/v2/ui/config`` 的 ``features.ai_summary_enabled`` 为 ``true`` 。

``rag.summary.enabled`` 是 FessConfig 系列的属性，无法在管理界面中设置。启用期间， |Fess| 会在启动时向 ``fess.log`` 输出警告（请参阅 :doc:`experimental-features` ）。即使 ``rag.chat.enabled`` 为 ``false`` ，也会执行 LLM 的可用性检查。此外，启用期间只要安装了 LLM 插件，就可以在管理界面“系统 > 通用”的“LLM”区段中设置 LLM 提供商和日志级别。

AI 摘要的设置
-------------

以下设置在 ``fess_config.properties`` 中进行。

.. list-table::
   :header-rows: 1
   :widths: 40 45 15

   * - 属性
     - 说明
     - 默认值
   * - ``rag.summary.enabled``
     - 启用 AI 摘要（ ``POST /api/v2/search/summary`` ）。必须通过 ``rag.llm.name`` 配置 LLM。不需要 ``rag.chat.enabled`` 。
     - ``false``
   * - ``rag.summary.context.max.documents``
     - 摘要所依据并以 ``[1]`` 、 ``[2]`` ... 引用的搜索前几条命中结果的数量。
     - ``5``
   * - ``rag.summary.context.max.chars``
     - 每条命中结果中传递给 LLM 的最大字符数。
     - ``1500``
   * - ``rag.summary.log.enabled``
     - 在聊天日志中记录 AI 摘要的使用情况。 ``rag.chat.log.enabled`` 仅针对聊天。
     - ``true``
   * - ``rag.summary.circuit.breaker.seconds``
     - LLM 返回 ``rate_limit`` 、 ``service_unavailable`` 、 ``auth_error`` 或 ``model_not_found`` 之后，或在回答文本到达之前出现 ``connection_error`` 或 ``timeout`` 之后，不调用 LLM 的秒数。在此期间，对未命中缓存的请求立即返回 ``error`` 事件。设置为 ``0`` 以下的值将禁用熔断器。
     - ``60``
   * - ``rag.summary.rate.limit.notice.enabled``
     - 当摘要受到速率限制（由 LLM 限制，或由 ``api.summary.rate.limit.per.user.per.minute`` 限制）时，让主题提示摘要不可用，而不是仅仅隐藏摘要。它作为 ``GET /api/v2/ui/config`` 的 ``features.ai_summary_rate_limit_notice`` 返回。
     - ``true``
   * - ``rag.summary.cache.max.entries``
     - 每个 |Fess| 节点缓存的摘要的最大数量。超过时从最久未使用的开始删除。设置为 ``0`` 以下的值将禁用缓存。
     - ``1000``
   * - ``rag.summary.cache.ttl.seconds``
     - 提供已缓存摘要的秒数。设置为 ``0`` 以下的值将禁用缓存。
     - ``3600``
   * - ``rag.summary.max.tokens``
     - LLM 为一条摘要可生成的 token 数的上限，在应用下述 ``searchsummary`` 提示词类型的设置之后再施加。设置为 ``0`` 以下的值时，保持 LLM 插件为 ``searchsummary`` 提示词类型所设置的值。
     - ``2048``
   * - ``api.summary.rate.limit.per.user.per.minute``
     - 每个用户（访客为每个客户端 IP）每分钟的摘要请求数上限。设置为 ``0`` 以下的值将禁用该限制。
     - ``30``
   * - ``api.summary.stream.keepalive.interval.ms``
     - 流式传输摘要期间发送 SSE keep-alive 注释的间隔（毫秒）。设置为 ``0`` 以下的值将禁用。它与聊天的 ``api.chat.stream.keepalive.interval.ms`` 相互独立。
     - ``15000``

提示词类型的设置
----------------

AI 摘要的提示词内置于 |Fess| 。它不会从插件的 ``fess_llm++.xml`` 中读取，因此覆盖该文件不会改变它。对 LLM 的请求会使用 LLM 插件的 ``searchsummary`` 提示词类型的参数。该提示词类型仅用于 AI 摘要，与聊天（AI 搜索模式）的 ``summary`` 提示词类型分开调整。以下键适用于 AI 摘要：

- ``rag.llm.{provider}.searchsummary.temperature``
- ``rag.llm.{provider}.searchsummary.max.tokens``
- ``rag.llm.{provider}.searchsummary.thinking.budget``
- ``searchsummary`` 提示词类型中各提供商特有的键（例如 ``rag.llm.ollama.searchsummary.thinking.level`` 、 ``rag.llm.openai.searchsummary.reasoning.effort`` 、 ``rag.llm.bedrock.searchsummary.additional.model.request.fields`` ）

``{provider}`` 替换为提供商名称。取值和默认值请参阅各提供商的页面（ :doc:`llm-ollama` 、 :doc:`llm-openai` 、 :doc:`llm-gemini` 、 :doc:`llm-bedrock` 、 :doc:`llm-claude` ）。15.11 版的 LLM 插件为 ``searchsummary`` 提供与 ``summary`` 相同的生成参数（temperature、max.tokens 等）默认值。此外，openai 插件会将 ``searchsummary`` 的 ``reasoning.effort`` 设为 ``low`` 。AI 摘要不使用 ``rag.llm.{provider}.searchsummary.context.max.chars`` ，而使用 ``rag.summary.context.max.chars`` 。提供商的并发数限制（ ``rag.llm.{provider}.max.concurrent.requests`` ）与聊天共用。

注意事项
--------

- 用户可以搜索到的前几条命中结果的标题、URL 和文本会发送给 LLM 提供商。使用云端提供商时，这些内容会离开您的环境。
- 摘要仅根据搜索的命中结果生成，使用与搜索相同的角色过滤器。 ``rag.chat.permissions`` 、 ``rag.chat.labels`` 、 ``rag.chat.response.language`` 等聊天设置不适用，摘要使用与问题相同的语言。
- 当 ``rag.summary.log.enabled`` 为 ``true`` （默认）时，每次 LLM 调用的使用情况会记录到聊天日志（聊天类型 ``summary`` ）中，并显示在搜索日志页面的“AI 摘要”标签页中。不会记录问题和摘要。搜索会以 LLM 名称作为访问类型记录到搜索日志中。
- 关于 API、事件和缓存，请参阅 :doc:`../api/api-summary` 。

故障排除
======================

搜索界面未显示AI模式按钮
------------------------

**症状**：搜索结果页面的标题栏未显示 AI 模式按钮，访问 ``/chat`` 会被重定向到首页。

**检查清单**：按以下顺序逐项确认。

1. 是否设置了 ``rag.chat.enabled=true``

   - Docker：``FESS_JAVA_OPTS`` 中是否包含 ``-Dfess.config.rag.chat.enabled=true``
   - 软件包安装： ``app/WEB-INF/classes/fess_config.properties`` 中是否填写

2. 对应的 ``fess-llm-*`` 插件是否已安装

   - Docker：是否指定了 ``FESS_PLUGINS=fess-llm-gemini:15.11.0`` （或 ``fess-llm-openai`` / ``fess-llm-ollama`` / ``fess-llm-bedrock`` / ``fess-llm-claude`` ）
   - 软件包安装：对应的 JAR 文件是否放置在 ``app/WEB-INF/plugin/``
   - 启动日志中是否输出 ``Installing fess-llm-XXX-15.11.0.jar``

3. ``rag.llm.name`` 的值是否与已安装的插件一致

   - 默认值是 ``ollama``\ 。如仅安装 Gemini 插件等情况下，需要显式改为 ``gemini`` （或 ``openai``）
   - 设置方法（a）：在管理界面 > 系统 > 通用 的“LLM”区段中编辑 ``rag.llm.name`` 并保存
   - 设置方法（b）：在启动时的 ``FESS_JAVA_OPTS`` 中包含 ``-Dfess.system.rag.llm.name=gemini`` （仅在 OpenSearch 尚未保存值的首次启动时作为默认值生效）

4. 启动日志中是否持续出现 ``[LLM] LlmClient not found. componentName=ollamaLlmClient`` 类似的 WARN

   - 这是 ``rag.llm.name`` 仍为 ``ollama`` 但 Ollama 插件未安装时的典型症状
   - 将 ``rag.llm.name`` 改为实际使用的提供商名即可消除
   - 同样地，出现 ``componentName=geminiLlmClient`` 的 WARN 表示 ``rag.llm.name=gemini`` 已设置但 ``fess-llm-gemini`` 插件未导入

5. 提供商专属的 API 密钥是否正确配置

   - 当 ``rag.llm.gemini.api.key`` / ``rag.llm.openai.api.key`` 为空时，``checkAvailabilityNow`` 返回 ``false``，AI 模式不可用
   - 以 ``rag.llm.gemini.auth.type=adc`` 使用 Gemini 时不需要 API 密钥（ :ref:`gemini-vertex-adc` ）
   - 在 ``log4j2.xml`` 中将 ``org.codelibs.fess.llm.gemini`` 设为 ``DEBUG`` 后，可以看到 ``[LLM:GEMINI] Gemini is not available. apiKey is blank`` 类似日志
   - 对于 ``bedrock`` ，必须提供 ``rag.llm.bedrock.api.key`` 或 AWS 凭据；对 ``org.codelibs.fess.llm.bedrock`` 启用 DEBUG 后，可以看到无法解析凭据的原因

6. 是否能连接到 LLM 提供商

   - 对于云端 API（Gemini / OpenAI / Bedrock / Claude），容器需要能访问外网
   - 如需经代理，请在 ``fess_config.properties`` 中设置 ``http.proxy.host`` / ``http.proxy.port`` （必要时设置 ``http.proxy.username`` / ``http.proxy.password`` ）。在Docker环境中，于 ``FESS_JAVA_OPTS`` 中追加 ``-Dfess.config.http.proxy.host=... -Dfess.config.http.proxy.port=...`` （自 |Fess| 15.6.1 起，LLM客户端会引用 |Fess| 通用的代理配置）

.. note::

   管理界面“通用设置”中没有 ``rag.chat.enabled`` 的复选框（设计如此）。
   该值属于 FessConfig 系列属性，只能通过 ``fess_config.properties`` 或
   ``-Dfess.config.rag.chat.enabled=true`` 进行设置。

AI搜索模式无法启用
------------------------

**确认事项**：

1. 是否设置了 ``rag.chat.enabled=true``
2. 是否通过 ``rag.llm.name`` 正确配置了LLM提供商
3. 对应的 ``fess-llm-*`` 插件是否已安装
4. 是否可以连接到LLM提供商

回答质量低
----------------

**改进方法**：

1. 使用更高性能的LLM模型
2. 增加 ``rag.chat.context.max.documents``
3. 在DI XML中自定义系统提示词
4. 调整提供商专属的temperature设置（请参阅各 ``fess-llm-*`` 插件的文档）

响应慢
----------------

**改进方法**：

1. 使用更快的LLM模型（例：Gemini Flash）
2. 减少提供商专属的max.tokens设置（请参阅各 ``fess-llm-*`` 插件的文档）
3. 减少 ``rag.chat.context.max.documents``

会话无法保持
------------------------

**确认事项**：

1. 客户端是否正确发送 ``session_id``
2. ``rag.chat.session.timeout.minutes`` 的设置
3. 会话存储的容量

调试设置
------------

调查问题时，可调整日志级别输出详细日志。

``app/WEB-INF/classes/log4j2.xml``：

::

    <Logger name="org.codelibs.fess.llm" level="DEBUG"/>
    <Logger name="org.codelibs.fess.api.v2.handlers" level="DEBUG"/>
    <Logger name="org.codelibs.fess.chat" level="DEBUG"/>

主要日志消息带有 ``[RAG]`` 前缀，各阶段使用 ``[RAG:INTENT]``、``[RAG:EVAL]``、``[RAG:ANSWER]`` 等子前缀。
INFO级别输出聊天完成日志（耗时、来源数），DEBUG级别输出token使用量、并发控制、历史打包的详细信息。

搜索日志与访问类型
------------------

通过AI搜索模式进行的搜索，会在搜索日志中以LLM提供商名称（如 ``ollama``、``openai``、``gemini``、``bedrock``、``claude`` ）作为访问类型记录。
这样可以在分析中区分AI搜索模式的搜索与普通Web搜索或API搜索。

参考信息
========

- :doc:`llm-overview` - LLM集成概述
- :doc:`llm-ollama` - Ollama配置
- :doc:`llm-openai` - OpenAI配置
- :doc:`llm-gemini` - Google Gemini配置
- :doc:`llm-bedrock` - Amazon Bedrock配置
- :doc:`llm-claude` - Anthropic Claude配置
- :doc:`../api/api-chat` - Chat API参考
- :doc:`../api/api-summary` - AI 摘要 API 参考
- :doc:`../user/chat-search` - 终端用户聊天搜索指南
