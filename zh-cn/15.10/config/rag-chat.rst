==========================
AI搜索模式功能配置
==========================

.. note::

   此功能为实验性（Experimental）功能，今后可能进行不兼容的变更或被删除（请参阅 :doc:`experimental-features` ）。如发现任何问题，请通过论坛等方式告知我们。

概述
====

AI搜索模式（RAG：检索增强生成）是通过LLM（大型语言模型）扩展 |Fess| 搜索结果，
以对话形式提供信息的功能。用户可以用自然语言提问，
获得基于搜索结果的详细回答。

|Fess| 15.6 中，LLM功能已作为 ``fess-llm-*`` 插件分离提供。
核心配置及LLM提供商专属配置在 ``fess_config.properties`` 中进行，LLM提供商名称（ ``rag.llm.name`` ）
在 ``system.properties`` 或管理界面中进行。

检索流水线
==========

AI搜索模式并非通过专用的向量索引，而是通过标准的 |Fess| 搜索流水线（Rank Fusion）获取源文档，
同时适用 |Fess| 常规的基于角色和标签的访问控制。
默认使用关键词（BM25）检索，LLM本身不会执行文档的检索、排名或嵌入（embedding）。

不同的请求类型所执行的流水线略有差异：

- ``POST /api/v2/chat/stream`` （由Web界面使用）执行完整流程：**意图检测 → 搜索 → LLM关联度评估 → 内容获取 → 回答生成**\ （流式）。
- ``POST /api/v2/chat`` （非流式）执行较短的流程：**意图检测 → 搜索 → 回答生成**\ （不含关联度评估及独立的内容获取阶段）。

在流式流程中，会额外调用一次LLM来\ **评估搜索结果**，仅保留其判断为相关的文档，然后再生成回答。

AI搜索模式的工作原理
================

AI搜索模式通过以下多阶段流程运行。

1. **意图分析阶段**: 分析用户的问题，提取最适合搜索的关键词
2. **搜索阶段**: 使用提取的关键词通过 |Fess| 搜索引擎搜索文档
3. **查询再生成回退**: 当没有搜索结果时，LLM重新生成查询并重试搜索
4. **评估阶段**: 评估搜索结果的相关性，选择最合适的文档
5. **生成阶段**: LLM基于选择的文档生成回答
6. **输出阶段**: 向用户返回回答和来源信息（支持Markdown渲染）

通过此流程，可以提供比简单关键词搜索更理解上下文的高质量回答。
查询再生成可以在初始搜索查询不够理想时提高回答的覆盖范围。

基本配置
========

AI搜索模式功能的配置分为核心配置和提供商配置两部分。

核心配置 (fess_config.properties)
----------------------------------

启用AI搜索模式功能的基本配置。
在 ``app/WEB-INF/conf/fess_config.properties`` 中进行设置。

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

提供商配置 (system.properties / 管理界面)
-------------------------------------------------

LLM提供商的选择在管理界面或系统属性中进行。

**从管理界面配置时**:

在管理界面 > 系统 > 通用的设置画面中，选择要使用的LLM提供商。

**在system.properties中配置时**:

::

    # 选择LLM提供商（ollama, openai, gemini, bedrock）
    rag.llm.name=ollama

有关LLM提供商的详细配置，请参阅以下内容:

- :doc:`llm-ollama` - Ollama配置
- :doc:`llm-openai` - OpenAI配置
- :doc:`llm-gemini` - Google Gemini配置
- :doc:`llm-bedrock` - Amazon Bedrock配置

配置路径快速参考
================

|Fess| 15.10 中，配置项分为两个系列：FessConfig 系列（ ``fess_config.properties`` ）和
SystemProperty 系列（ ``system.properties`` ，持久化在 OpenSearch 中）。两者的配置路径不同，
请勿混淆。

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
   * - ``rag.llm.name``
     - SystemProperty
     - ``-Dfess.system.rag.llm.name=gemini`` （仅作为初始默认值）
     - 有（全局设置）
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

.. note::

   API 密钥（``rag.llm.*.api.key``）请通过 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 之类的环境变量传递，而不要作为 ``-D`` 选项传递（参见 :ref:`config-env-override`）。如果像上表中的 ``-Dfess.config.rag.llm.gemini.api.key=...`` 这样指定，该值会显示在进程列表中，并且启动时会写入警告。

.. note::

   ``rag.llm.type`` 是 |Fess| 15.5 及以前的旧属性名。15.6 及以后已改为 ``rag.llm.name``，
   写入 ``rag.llm.type`` 的值不会被读取。

核心配置一览
============

可在 ``fess_config.properties`` 中设置的核心配置一览。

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

|Fess| 15.10 中，生成参数（最大token数、temperature等）按提供商
和提示词类型分别进行设置。这些配置不是核心配置，而是作为各 ``fess-llm-*``
插件的配置进行管理。

详情请参阅各提供商的文档:

- :doc:`llm-ollama` - Ollama生成参数配置
- :doc:`llm-openai` - OpenAI生成参数配置
- :doc:`llm-gemini` - Google Gemini生成参数配置
- :doc:`llm-bedrock` - Amazon Bedrock生成参数配置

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

``{provider}`` 处填入 ``ollama``、``openai``、``gemini``、``bedrock`` 等提供商名称。
``{promptType}`` 处填入 ``intent``、``evaluation``、``answer``、``summary``、``faq``、``queryregeneration``、
``unclear``、``noresults``、``docnotfound``、``direct`` 等提示词类型。
支持的提示词类型列表在各插件的 ``*LlmClient`` 实现中定义。

详情请参阅各提供商的文档。

内容字段
--------------------

``rag.chat.content.fields`` 可指定的字段:

- ``title`` - 文档标题
- ``url`` - 文档URL
- ``content`` - 文档正文
- ``doc_id`` - 文档ID
- ``content_title`` - 内容标题
- ``content_description`` - 内容描述

系统提示词
==================

|Fess| 15.10 中，系统提示词不在属性文件中定义，而是在各 ``fess-llm-*``
插件的DI XML（``fess_llm++.xml``）中定义。

自定义提示词
-------------------------

如需自定义系统提示词，请覆盖插件JAR中的 ``fess_llm++.xml``\ 。

1. 从正在使用的插件JAR文件中获取 ``fess_llm++.xml``
2. 进行必要的修改
3. 放置到 ``app/WEB-INF/`` 以下适当位置以进行覆盖

每种提示词类型（意图分析、评估、生成）都定义了不同的系统提示词，
并针对各自用途进行了优化。

详情请参阅各提供商的文档:

- :doc:`llm-ollama` - Ollama提示词配置
- :doc:`llm-openai` - OpenAI提示词配置
- :doc:`llm-gemini` - Google Gemini提示词配置
- :doc:`llm-bedrock` - Amazon Bedrock提示词配置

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

并发控制
============

对LLM的请求并发数按提供商在 ``fess_config.properties`` 中控制。

::

    # 各提供商的最大并发请求数（默认: 5）
    rag.llm.ollama.max.concurrent.requests=5
    rag.llm.openai.max.concurrent.requests=5
    rag.llm.gemini.max.concurrent.requests=5

    # 获取并发许可的等待超时（毫秒，默认: 30000）
    rag.llm.ollama.concurrency.wait.timeout=30000

并发控制的注意事项
-----------------------

- 请同时考虑LLM提供商端的速率限制进行设置
- 高负载环境中建议设置更小的值
- 达到并发数上限时，请求将进入队列依次处理
- 等待获取许可超过 ``concurrency.wait.timeout`` 时，请求将以超时错误失败

对话历史模式
============

``rag.chat.history.assistant.content`` 可以设置助手响应在对话历史中的存储方式。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 模式
     - 说明
   * - ``smart_summary``
     - （默认）省略助手响应的正文，每轮仅保留过去的搜索查询和参照文档的标题（最多 ``rag.chat.history.titles.max.count`` 条）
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
状态变更请求（ ``POST`` / ``DELETE`` ）需要 CSRF 令牌（ ``X-Fess-CSRF-Token`` 头）。
响应存储在公共信封 ``response`` 中。

.. note::

   |Fess| 15.5 及以前提供的 ``/api/v1/chat`` 系列表单参数形式的端点已废弃。
   15.10 中请使用 ``/api/v2/`` 下基于 JSON 的 API。

非流式API
---------

端点: ``POST /api/v2/chat``

请求体（JSON）:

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
     - 检索步骤用的任意过滤字段（object）
   * - ``fields.label``
     - 否
     - 按标签过滤搜索
   * - ``extra_queries``
     - 否
     - 分面过滤用的附加查询表达式

请求示例:

.. code-block:: bash

    # 获取 CSRF 令牌（response.csrf_token）和会话 Cookie，并将令牌填入 <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"请告诉我Fess的安装方法"}'

响应示例:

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

端点: ``POST /api/v2/chat/stream``

请求体与 ``POST /api/v2/chat`` 相同（JSON）。
响应以 Server-Sent Events（SSE）格式流式返回。

请求示例:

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

SSE事件:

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

端点: ``DELETE /api/v2/chat/sessions/{session_id}``

清除指定会话的对话历史。成功时返回 ``cleared: true``\ 。

详细的API文档（认证、CSRF、速率限制、HTTP状态码）请参阅 :doc:`../api/api-chat`。

Web界面
===================

在 |Fess| 的Web界面中，可以从搜索画面使用AI搜索模式功能。

开始聊天
--------------

1. 访问 |Fess| 搜索画面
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
- 点击「新聊天」可重置会话

故障排除
======================

搜索界面未显示AI模式按钮
------------------------

**症状**: 搜索结果页面的标题栏未显示 AI 模式按钮，访问 ``/chat`` 会被重定向到首页。

**检查清单**: 按以下顺序逐项确认。

1. 是否设置了 ``rag.chat.enabled=true``

   - Docker: ``FESS_JAVA_OPTS`` 中是否包含 ``-Dfess.config.rag.chat.enabled=true``
   - 软件包安装: ``app/WEB-INF/conf/fess_config.properties`` 中是否填写

2. 对应的 ``fess-llm-*`` 插件是否已安装

   - Docker: 是否指定了 ``FESS_PLUGINS=fess-llm-gemini:15.10.0`` （或 ``fess-llm-openai`` / ``fess-llm-ollama`` / ``fess-llm-bedrock`` ）
   - 软件包安装: 对应的 JAR 文件是否放置在 ``app/WEB-INF/plugin/``
   - 启动日志中是否输出 ``Installing fess-llm-XXX-15.10.0.jar``

3. ``rag.llm.name`` 的值是否与已安装的插件一致

   - 默认值是 ``ollama``\ 。如仅安装 Gemini 插件等情况下，需要显式改为 ``gemini`` （或 ``openai``）
   - 设置方法 (a)：在管理界面 > 系统 > 全局 的 RAG 区段中编辑 ``rag.llm.name`` 并保存
   - 设置方法 (b)：在启动时的 ``FESS_JAVA_OPTS`` 中包含 ``-Dfess.system.rag.llm.name=gemini`` （仅在 OpenSearch 尚未保存值的首次启动时作为默认值生效）

4. 启动日志中是否持续出现 ``[LLM] LlmClient not found. componentName=ollamaLlmClient`` 类似的 WARN

   - 这是 ``rag.llm.name`` 仍为 ``ollama`` 但 Ollama 插件未安装时的典型症状
   - 将 ``rag.llm.name`` 改为实际使用的提供商名即可消除
   - 同样地，出现 ``componentName=geminiLlmClient`` 的 WARN 表示 ``rag.llm.name=gemini`` 已设置但 ``fess-llm-gemini`` 插件未导入

5. 提供商专属的 API 密钥是否正确配置

   - 当 ``rag.llm.gemini.api.key`` / ``rag.llm.openai.api.key`` 为空时，``checkAvailabilityNow`` 返回 ``false``，AI 模式不可用
   - 在 ``log4j2.xml`` 中将 ``org.codelibs.fess.llm.gemini`` 设为 ``DEBUG`` 后，可以看到 ``[LLM:GEMINI] Gemini is not available. apiKey is blank`` 类似日志
   - 对于 ``bedrock`` ，必须提供 ``rag.llm.bedrock.api.key`` 或 AWS 凭据；对 ``org.codelibs.fess.llm.bedrock`` 启用 DEBUG 后，可以看到无法解析凭据的原因

6. 是否能连接到 LLM 提供商

   - 对于云端 API（Gemini / OpenAI / Bedrock），容器需要能访问外网
   - 如需经代理，请在 ``fess_config.properties`` 中设置 ``http.proxy.host`` / ``http.proxy.port`` （必要时设置 ``http.proxy.username`` / ``http.proxy.password`` ）。在Docker环境中，于 ``FESS_JAVA_OPTS`` 中追加 ``-Dfess.config.http.proxy.host=... -Dfess.config.http.proxy.port=...`` （自 |Fess| 15.10 起，LLM客户端会引用 |Fess| 通用的代理配置）

.. note::

   管理界面"全局设置"中没有 ``rag.chat.enabled`` 的复选框（设计如此）。
   该值属于 FessConfig 系列属性，只能通过 ``fess_config.properties`` 或
   ``-Dfess.config.rag.chat.enabled=true`` 进行设置。

AI搜索模式无法启用
------------------------

**确认事项**:

1. 是否设置了 ``rag.chat.enabled=true``
2. 是否通过 ``rag.llm.name`` 正确配置了LLM提供商
3. 对应的 ``fess-llm-*`` 插件是否已安装
4. 是否可以连接到LLM提供商

回答质量低
----------------

**改进方法**:

1. 使用更高性能的LLM模型
2. 增加 ``rag.chat.context.max.documents``
3. 在DI XML中自定义系统提示词
4. 调整提供商专属的temperature设置（请参阅各 ``fess-llm-*`` 插件的文档）

响应慢
----------------

**改进方法**:

1. 使用更快的LLM模型（例: Gemini Flash）
2. 减少提供商专属的max.tokens设置（请参阅各 ``fess-llm-*`` 插件的文档）
3. 减少 ``rag.chat.context.max.documents``

会话无法保持
------------------------

**确认事项**:

1. 客户端是否正确发送 ``session_id``
2. ``rag.chat.session.timeout.minutes`` 的设置
3. 会话存储的容量

调试设置
------------

调查问题时，可调整日志级别输出详细日志。

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm" level="DEBUG"/>
    <Logger name="org.codelibs.fess.api.v2.handlers" level="DEBUG"/>
    <Logger name="org.codelibs.fess.chat" level="DEBUG"/>

主要日志消息带有 ``[RAG]`` 前缀，
各阶段使用 ``[RAG:INTENT]``、``[RAG:EVAL]``、``[RAG:ANSWER]`` 等子前缀。
INFO级别输出聊天完成日志（耗时、来源数），DEBUG级别输出token使用量、
并发控制、历史打包的详细信息。

搜索日志与访问类型
------------------

通过AI搜索模式进行的搜索，会在搜索日志中以LLM提供商名称（如 ``ollama``、``openai``、``gemini``、``bedrock`` ）作为访问类型记录。
这样可以在分析中区分AI搜索模式的搜索与普通Web搜索或API搜索。

参考信息
========

- :doc:`llm-overview` - LLM集成概述
- :doc:`llm-ollama` - Ollama配置
- :doc:`llm-openai` - OpenAI配置
- :doc:`llm-gemini` - Google Gemini配置
- :doc:`llm-bedrock` - Amazon Bedrock配置
- :doc:`../api/api-chat` - Chat API参考
- :doc:`../user/chat-search` - 终端用户聊天搜索指南
