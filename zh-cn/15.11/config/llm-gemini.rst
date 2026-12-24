======================================
Google Gemini配置（AI搜索 / RAG）
======================================

概述
====

本页说明如何配置 ``fess-llm-gemini`` 插件，以便 |Fess| 使用 Google Gemini 实现其\ **AI搜索模式（RAG：Retrieval-Augmented Generation）** —— 基于引用来源，直接从您的企业搜索索引回答自然语言问题。|Fess| 会调用 Google AI API（Generative Language API），使用 Gemini 模型对已爬取的文档执行 RAG。使用 ADC 认证时，则改为调用 Vertex AI（ :ref:`gemini-vertex-adc` ）。

Google Gemini是Google公司提供的最先进的大型语言模型（LLM）。
|Fess| 可以使用Google AI API（Generative Language API）通过Gemini模型实现AI搜索模式功能。

使用Gemini，可以利用Google最新的AI技术生成高质量的回答。

主要特点
--------

- **多模态支持**：不仅可处理文本，还可处理图像
- **长上下文**：可一次处理大量文档的长上下文窗口
- **成本效益**：Flash模型快速且低成本
- **Google集成**：易于与Google Cloud服务集成

支持的模型
----------

Gemini可用的主要模型：

- ``gemini-3.5-flash-lite`` - 轻量、低成本的高速模型（默认）
- ``gemini-3-flash-preview`` - 标准的Flash模型
- ``gemini-3.1-pro`` / ``gemini-3-pro`` - 高推理模型
- ``gemini-2.5-flash`` - 稳定版高速模型
- ``gemini-2.5-pro`` - 稳定版高推理模型

.. note::
   可用模型的最新信息请查阅 `Google AI for Developers <https://ai.google.dev/models/gemini>`__。

前提条件
========

使用Gemini前，请准备以下内容。

1. **Google账户**：需要Google账户
2. **Google AI Studio访问**：访问 `https://aistudio.google.com/ <https://aistudio.google.com/>`__
3. **API密钥**：在Google AI Studio生成API密钥

也可以不使用 API 密钥，而通过 ADC 认证来使用 Vertex AI（ :ref:`gemini-vertex-adc` ）。

获取API密钥
-----------

1. 访问 `Google AI Studio <https://aistudio.google.com/>`__
2. 点击“Get API key”
3. 选择“Create API key”
4. 选择或新建项目
5. 安全保存生成的API密钥

.. warning::
   API密钥是机密信息。请注意以下几点：

   - 不要提交到版本管理系统
   - 不要在日志中输出
   - 使用环境变量或安全配置文件管理

插件安装
========================

Gemini集成功能以 ``fess-llm-gemini`` 插件的形式提供。
使用Gemini需要安装插件。

1. 下载 `fess-llm-gemini-15.11.0.jar`
2. 将其放置到 |Fess| 的 ``app/WEB-INF/plugin/`` 目录
3. 重启 |Fess|

::

    # 插件放置示例
    cp fess-llm-gemini-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

.. note::
   插件版本请与 |Fess| 版本保持一致。

基本配置
========

AI搜索模式功能的启用及Gemini专属配置在 ``fess_config.properties`` 中进行，LLM提供商名称（ ``rag.llm.name`` ）的选择在管理界面或 ``system.properties`` 中进行。

fess_config.properties配置
----------------------------

在 ``app/WEB-INF/classes/fess_config.properties`` 中添加AI搜索模式功能的启用配置。

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

LLM提供商配置
---------------------

LLM提供商名称（ ``rag.llm.name`` ）可在管理界面（管理界面 > 系统 > 通用）中配置，或在 ``system.properties`` 中设置。Gemini专属配置在 ``fess_config.properties`` 中进行。

最小配置
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``system.properties``\ （也可在管理界面 > 系统 > 通用中配置）：

::

    # 将LLM提供商设置为Gemini
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``：

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

    # Gemini API密钥
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # 使用的模型
    rag.llm.gemini.model=gemini-3.5-flash-lite

推荐配置（生产环境）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``system.properties``\ （也可在管理界面 > 系统 > 通用中配置）：

::

    # 将LLM提供商设置为Gemini
    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``：

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

    # Gemini API密钥
    rag.llm.gemini.api.key=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx

    # 模型设置（使用高速模型）
    rag.llm.gemini.model=gemini-3-flash-preview

    # API端点（通常无需更改）
    rag.llm.gemini.api.url=https://generativelanguage.googleapis.com/v1beta

    # 超时设置
    rag.llm.gemini.timeout=60000

配置项
======

Gemini客户端可用的所有配置项。 ``rag.llm.name`` 在 ``system.properties`` 或管理界面中进行设置，其他配置均在 ``fess_config.properties`` 中进行。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.llm.gemini.api.key``
     - Google AI API密钥（使用Gemini API需要设置）
     - ``""``
   * - ``rag.llm.gemini.model``
     - 使用的模型名称
     - ``gemini-3.5-flash-lite``
   * - ``rag.llm.gemini.api.url``
     - API的基础URL（ ``auth.type=api_key`` 时）
     - ``https://generativelanguage.googleapis.com/v1beta``
   * - ``rag.llm.gemini.auth.type``
     - 认证方式： ``api_key`` （Gemini API）或 ``adc`` （Vertex AI）
     - ``api_key``
   * - ``rag.llm.gemini.vertex.project``
     - ``adc`` 时使用的 Google Cloud 项目
     - ``""``
   * - ``rag.llm.gemini.vertex.location``
     - ``adc`` 时使用的 Vertex AI 区域
     - ``global``
   * - ``rag.llm.gemini.vertex.api.url``
     - ``adc`` 时的基础 URL（包含 API 版本）。为空时根据区域决定
     - ``""``
   * - ``rag.llm.gemini.adc.credentials.file``
     - ``adc`` 时的凭据文件路径
     - ``""``
   * - ``rag.llm.gemini.timeout``
     - 请求超时时间（毫秒）
     - ``60000``
   * - ``rag.llm.gemini.availability.check.interval``
     - 可用性检查间隔（秒）
     - ``60``
   * - ``rag.llm.gemini.max.concurrent.requests``
     - 最大并发请求数
     - ``5``
   * - ``rag.llm.gemini.chat.evaluation.max.relevant.docs``
     - 评估时的最大相关文档数
     - ``3``
   * - ``rag.llm.gemini.chat.evaluation.description.max.chars``
     - 评估时文档描述的最大字符数
     - ``500``
   * - ``rag.llm.gemini.concurrency.wait.timeout``
     - 并发请求等待超时（毫秒）
     - ``30000``
   * - ``rag.llm.gemini.history.max.chars``
     - 聊天历史的最大字符数
     - ``10000``
   * - ``rag.llm.gemini.intent.history.max.messages``
     - 意图判定时的历史最大消息数
     - ``10``
   * - ``rag.llm.gemini.intent.history.max.chars``
     - 意图判定时的历史最大字符数
     - ``5000``
   * - ``rag.llm.gemini.history.assistant.max.chars``
     - 助手历史的最大字符数
     - ``1000``
   * - ``rag.llm.gemini.history.assistant.summary.max.chars``
     - 助手摘要历史的最大字符数
     - ``1000``
   * - ``rag.llm.gemini.retry.max``
     - HTTP重试的最大尝试次数（``429`` 及 ``5xx`` 类错误时）
     - ``10``
   * - ``rag.llm.gemini.retry.base.delay.ms``
     - 指数退避的基准延迟时间（毫秒）
     - ``2000``
   * - ``rag.llm.gemini.retry.max.delay.ms``
     - 单次重试等待的上限（毫秒）。0、负数或非数字的值按默认值处理
     - ``60000``

认证方式
========

认证方式由 ``rag.llm.gemini.auth.type`` 选择。 ``api_key`` （默认）使用 API 密钥调用 Gemini API， ``adc`` 使用 Application Default Credentials 调用 Vertex AI（ :ref:`gemini-vertex-adc` ）。其他值会输出警告，并按 ``api_key`` 处理。

API密钥通过 ``x-goog-api-key`` HTTP请求头发送（Google推荐方式）。
不再像以往那样以 ``?key=...`` 查询参数附加到URL，因此API密钥不会残留在访问日志中。

重试行为
========

对Gemini API的请求会针对以下HTTP状态码自动重试：

- ``429`` Resource Exhausted（配额超限、速率限制）
- ``500`` Internal Server Error
- ``503`` Service Unavailable
- ``504`` Gateway Timeout

重试时采用指数退避（基准值 ``rag.llm.gemini.retry.base.delay.ms`` 毫秒、最多 ``rag.llm.gemini.retry.max`` 次、带±20%抖动）进行等待。
单次等待时间不会超过 ``rag.llm.gemini.retry.max.delay.ms`` （默认 ``60000`` 毫秒，即60秒）。Gemini客户端不读取 ``Retry-After`` 响应头。
对于流式请求，仅初次连接会被重试，响应主体接收开始后发生的错误会立即向上传播。

.. note::
   在默认配置（最多10次、基准2秒、单次等待上限60秒）下，一次模型调用的等待时间合计为9次重试的 ``2 + 4 + 8 + 16 + 32 + 4 × 60 = 302秒（约5分钟）``\ （不含抖动）。15.10.0及之前单次等待没有上限，同样的配置下为 ``1022秒（约17分钟）``\ 。以上仅为等待时间，每次尝试还会额外花费最多 ``rag.llm.gemini.timeout`` 的时间。AI搜索模式下的一次提问会依次进行多次模型调用（意图分析、评估、生成回答等），每次调用都有各自的等待时间。如需更严格地控制延迟，请调小 ``rag.llm.gemini.retry.max`` 或 ``rag.llm.gemini.retry.max.delay.ms``\ 。

按提示词类型配置
======================

|Fess| 中可以按提示词类型精细设置LLM参数。
按提示词类型的配置在 ``fess_config.properties`` 中进行。

配置格式
----------------

::

    rag.llm.gemini.{promptType}.temperature
    rag.llm.gemini.{promptType}.max.tokens
    rag.llm.gemini.{promptType}.thinking.budget
    rag.llm.gemini.{promptType}.context.max.chars

可用的提示词类型
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 提示词类型
     - 说明
   * - ``intent``
     - 判定用户意图的提示词
   * - ``evaluation``
     - 评估文档相关性的提示词
   * - ``unclear``
     - 问题不明确时的提示词
   * - ``noresults``
     - 无搜索结果时的提示词
   * - ``docnotfound``
     - 文档未找到时的提示词
   * - ``answer``
     - 生成回答的提示词
   * - ``summary``
     - 生成摘要的提示词
   * - ``searchsummary``
     - AI 摘要（请参阅 :ref:`rag-summary` ）
   * - ``faq``
     - 生成FAQ的提示词
   * - ``direct``
     - 直接响应的提示词
   * - ``queryregeneration``
     - 查询再生成的提示词

各提示词类型的默认值
------------------------------

各提示词类型的默认值如下。未设置时将使用这些值。

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20

   * - 提示词类型
     - temperature
     - max.tokens
     - thinking.budget
   * - ``intent``
     - ``0.1``
     - ``512``
     - ``0``
   * - ``evaluation``
     - ``0.1``
     - ``256``
     - ``0``
   * - ``unclear``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``noresults``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``docnotfound``
     - ``0.7``
     - ``512``
     - ``0``
   * - ``direct``
     - ``0.7``
     - ``2048``
     - ``0``
   * - ``faq``
     - ``0.7``
     - ``2048``
     - ``0``
   * - ``answer``
     - ``0.5``
     - ``8192``
     - ``0``
   * - ``summary``
     - ``0.3``
     - ``4096``
     - ``0``
   * - ``searchsummary``
     - ``0.3``
     - ``4096``
     - ``0``
   * - ``queryregeneration``
     - ``0.3``
     - ``256``
     - ``0``

配置示例
--------

::

    # 生成回答的temperature设置
    rag.llm.gemini.answer.temperature=0.7

    # 生成摘要的最大token数
    rag.llm.gemini.summary.max.tokens=2048

    # 生成回答的上下文最大字符数
    rag.llm.gemini.answer.context.max.chars=16000

    # 生成摘要的上下文最大字符数
    rag.llm.gemini.summary.context.max.chars=16000

    # 生成FAQ的上下文最大字符数
    rag.llm.gemini.faq.context.max.chars=10000

.. note::
   ``context.max.chars`` 的默认值因提示词类型而异。
   ``answer`` 和 ``summary`` 为16000，``faq`` 为10000，其他提示词类型为10000。

思考模型支持
==============

Gemini支持思考模型（Thinking Model）。
使用思考模型时，模型在生成回答前会执行内部推理过程，从而生成精度更高的回答。

可按提示词类型在 ``fess_config.properties`` 中设置思考预算。 |Fess| 在请求时会将 ``rag.llm.gemini.{promptType}.thinking.budget`` 的整数值（token数）根据解析出的模型代际自动转换为相应的API字段。

::

    # 回答生成时的思考预算设置
    rag.llm.gemini.answer.thinking.budget=1024

    # 摘要生成时的思考预算设置
    rag.llm.gemini.summary.thinking.budget=1024

按模型代际的映射
----------------

- **Gemini 2.x** （例如 ``gemini-2.5-flash`` ）：将设置的整数值原样作为 ``thinkingConfig.thinkingBudget`` 发送。指定 ``0`` 时完全禁用思考。
- **Gemini 3.x** （例如 ``gemini-3.1-flash-lite-preview`` ）：将整数值分桶为 ``thinkingConfig.thinkingLevel`` 的枚举值（ ``MINIMAL`` / ``LOW`` / ``MEDIUM`` / ``HIGH`` ）后发送。

Gemini 3.x 的分桶映射如下：

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - 预算值
     - thinkingLevel
     - 备注
   * - ``<=0``
     - ``MINIMAL`` 或 ``LOW``
     - 在Flash / Flash-Lite模型上为 ``MINIMAL``，在不支持 ``MINIMAL`` 的Pro 系列模型（ ``gemini-3-pro`` / ``gemini-3.1-pro`` ）上为 ``LOW``
   * - ``<=4096``
     - ``MEDIUM``
     -
   * - ``>4096``
     - ``HIGH``
     -

.. note::
   Gemini 3.x在任何分桶下都必定会消耗一定的思考token（即便 ``thinkingLevel=MINIMAL`` 也可能消耗数百token）。
   因此 |Fess| 在使用Gemini 3.x模型时会自动为默认的 ``maxOutputTokens`` 加上额外的余量（1024 token），以防止因 ``finishReason=MAX_TOKENS`` 导致回答被截断。
   Gemini 2.x通过 ``thinkingBudget=0`` 即可禁用思考本身，因此不会追加余量。

.. note::
   将思考预算设置得较大时，响应时间可能会变长。
   请根据用途设置适当的值。

通过 JVM 选项配置
=================

出于安全考虑，建议通过环境变量 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 而非签入文件来配置 API密钥。如果将其作为 JVM 选项 ``-Dfess.config.rag.llm.gemini.api.key`` 传递，该值会显示在进程列表（``ps`` 和 ``docker top``）中，并且启动时会写入警告。变量的命名方式请参见 :ref:`config-env-override`。

Docker环境
----------

官方 `docker-fess <https://github.com/codelibs/docker-fess>`__ 仓库包含了 Gemini 用的
overlay 文件 ``compose-gemini.yaml``\ 。最小步骤：

::

    export GEMINI_API_KEY="AIzaSy..."
    docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-gemini.yaml up -d

改写为通过环境变量传递 API密钥的 ``compose-gemini.yaml`` （自行编写等价配置时的参考）：

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-gemini:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.gemini.model=${GEMINI_MODEL:-gemini-3.1-flash-lite-preview} -Dfess.system.rag.llm.name=gemini"
          - "FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=${GEMINI_API_KEY:-}"

要点：

- ``FESS_PLUGINS=fess-llm-gemini:15.11.0`` 让容器的 ``run.sh`` 自动下载并安装插件到 ``app/WEB-INF/plugin/``
- ``-Dfess.config.rag.chat.enabled=true`` 启用 AI搜索模式
- 环境变量 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 设置 API密钥，``-Dfess.config.rag.llm.gemini.model=...`` 选择模型
- ``-Dfess.system.rag.llm.name=gemini`` 仅在 OpenSearch 尚未保存值的首次启动时作为默认值生效。启动后也可在管理界面“系统 > 通用”的“LLM”区段进行修改

如果通过代理访问互联网，请通过 ``FESS_JAVA_OPTS`` 指定 |Fess| 的 ``http.proxy.*`` 配置（参见后述“通过 HTTP 代理使用”一节）。

systemd环境
-----------

在 ``/etc/sysconfig/fess`` （或 ``/etc/default/fess`` ）中追加。API密钥行请不要带 ``export`` （SysV init 脚本及其他注意事项请参见 :ref:`config-env-override`）：

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=gemini"
    FESS_CONFIG_RAG_LLM_GEMINI_API_KEY=AIzaSy...

通过 HTTP 代理使用
==================

Gemini客户端会共享 |Fess| 整体的HTTP代理配置。请在 ``fess_config.properties`` 中指定以下属性。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 说明
     - 默认值
   * - ``http.proxy.host``
     - 代理主机名（空字符串时不使用代理）
     - ``""``
   * - ``http.proxy.port``
     - 代理端口号
     - ``8080``
   * - ``http.proxy.username``
     - 代理认证的用户名（可选。指定后启用Basic认证）
     - ``""``
   * - ``http.proxy.password``
     - 代理认证的密码
     - ``""``

在Docker环境中，按如下方式在 ``FESS_JAVA_OPTS`` 中指定::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

.. note::
   此配置同样会影响爬虫等 |Fess| 整体的HTTP访问。
   传统的Java系统属性（ ``-Dhttps.proxyHost`` 等）不会被Gemini客户端引用。

.. _gemini-vertex-adc:

使用ADC认证访问Vertex AI
========================

例如当组织策略不允许使用 API 密钥时，设置 ``rag.llm.gemini.auth.type=adc`` ，即可通过 Application Default Credentials（ADC）认证并调用 Vertex AI 上的 Gemini。提示词、思考设置和流式处理与使用 API 密钥时相同。

.. note::
   此功能按照 Google 的文档实现，但尚未在实际的 Google Cloud 服务上验证。

``system.properties``:

::

    rag.llm.name=gemini

``app/WEB-INF/classes/fess_config.properties``:

::

    rag.chat.enabled=true
    rag.llm.gemini.auth.type=adc
    rag.llm.gemini.vertex.project=my-project
    rag.llm.gemini.vertex.location=global
    rag.llm.gemini.model=gemini-3.5-flash-lite

凭据
----

按以下顺序查找凭据，使用最先找到的一个。

1. ``rag.llm.gemini.adc.credentials.file`` 指定的文件
2. 环境变量 ``GOOGLE_APPLICATION_CREDENTIALS`` 指定的文件
3. ``gcloud auth application-default login`` 生成的文件（运行 |Fess| 的操作系统用户的文件）
4. 元数据服务器（Compute Engine、GKE、Cloud Run 上绑定的服务账号）

支持 ``service_account`` 和 ``authorized_user`` 类型的文件，不支持 ``external_account`` （Workload Identity Federation）和 ``impersonated_service_account`` 。指定的文件不存在或无法使用时直接报错，不会尝试下一个来源。使用 Docker 时，请以只读方式挂载该文件，并将 ``GOOGLE_APPLICATION_CREDENTIALS`` 设置为其在容器内的路径。

项目依次取自 ``rag.llm.gemini.vertex.project`` 、环境变量 ``GOOGLE_CLOUD_PROJECT`` 、凭据中的项目。区域依次取自 ``rag.llm.gemini.vertex.location`` 、环境变量 ``GOOGLE_CLOUD_LOCATION`` ，两者都未设置时为 ``global`` 。

Google Cloud端的准备
--------------------

- 在项目中启用 Vertex AI API（ ``aiplatform.googleapis.com`` ）
- 为用于认证的账号授予 Vertex AI User 角色（ ``roles/aiplatform.user`` ）
- 如果凭据文件中包含 ``quota_project_id`` ，该账号还需要对该项目拥有 ``serviceusage.services.use`` 权限

行为
----

- 端点主机名：区域为 ``global`` 时是 ``aiplatform.googleapis.com`` ， ``us`` 和 ``eu`` 时是 ``aiplatform.<location>.rep.googleapis.com`` ，其他区域是 ``<location>-aiplatform.googleapis.com`` 。请确认所用模型在该区域可用
- 可用性检查不会调用 Vertex AI 或令牌端点，只确认凭据来源、项目和区域是否齐备（没有凭据文件时会查询元数据服务器）。凭据错误或权限不足会在第一次请求时表现为 ``auth_error``
- 内容分块的嵌入不受 ``auth.type`` 控制，仍需要 API 密钥

模型选择指南
============

根据使用目的的模型选择指南。

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - 模型
     - 速度
     - 质量
     - 用途
   * - ``gemini-3.5-flash-lite``
     - 高速
     - 高
     - 轻量、低成本（默认，支持 ``thinkingLevel=MINIMAL`` ）
   * - ``gemini-3-flash-preview``
     - 高速
     - 最高
     - 一般用途（支持 ``thinkingLevel=MINIMAL`` ）
   * - ``gemini-3.1-pro`` / ``gemini-3-pro``
     - 中速
     - 最高
     - 复杂推理（不支持 ``MINIMAL``，最低为 ``LOW`` ）
   * - ``gemini-2.5-flash``
     - 高速
     - 高
     - 稳定版、成本优先
   * - ``gemini-2.5-pro``
     - 中速
     - 高
     - 稳定版、长上下文

上下文窗口
----------

Gemini模型支持非常长的上下文窗口：

- **Gemini 3 Flash / 2.5 Flash**：最大100万token
- **Gemini 3.1 Pro / 2.5 Pro**：最大100万token（3.1 Pro）/ 200万token（2.5 Pro）

利用此特性，可以在上下文中包含更多搜索结果。

::

    # 在上下文中包含更多文档（在fess_config.properties中设置）
    rag.llm.gemini.answer.context.max.chars=20000

成本估算
--------

Google AI API按使用量计费（有免费额度）。

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - 模型
     - 输入（100万字符）
     - 输出（100万字符）
   * - Gemini 3 Flash Preview
     - $0.50
     - $3.00
   * - Gemini 3.1 Pro Preview
     - $2.00
     - $12.00
   * - Gemini 2.5 Flash
     - $0.075
     - $0.30
   * - Gemini 2.5 Pro
     - $1.25
     - $5.00

.. note::
   最新价格和免费额度信息请查阅 `Google AI Pricing <https://ai.google.dev/pricing>`__。

并发请求控制
==================

|Fess| 中可以控制对Gemini的并发请求数。
请在 ``fess_config.properties`` 中设置以下属性。

::

    # 最大并发请求数（默认：5）
    rag.llm.gemini.max.concurrent.requests=5

通过此设置，可防止向Google AI API发送过多请求，避免速率限制错误。

免费额度限制（参考）
--------------------

Google AI API有免费额度，但有以下限制：

- 请求/分钟：15 RPM
- token/分钟：100万 TPM
- 请求/日：1,500 RPD

使用免费额度时，建议将 ``rag.llm.gemini.max.concurrent.requests`` 设置得低一些。

故障排除
======================

认证错误
----------

**症状**：发生API密钥相关错误

**检查事项**：

1. 确认API密钥配置正确
2. 确认API密钥在Google AI Studio上有效
3. 确认API密钥具有所需权限
4. 确认API在项目中已启用
5. 使用 ``auth.type=adc`` 时，请确认凭据、IAM 角色和 ``vertex.project`` （日志中会输出 ``[LLM:GEMINI] Could not obtain a Google access token.`` ）

速率限制错误
------------

**症状**：发生“429 Resource has been exhausted”错误

**解决方法**：

1. 在 ``fess_config.properties`` 中减少并发请求数::

    rag.llm.gemini.max.concurrent.requests=3

2. 等待几分钟后重试
3. 必要时申请提高配额

区域限制
--------------

**症状**：服务不可用错误

**检查事项**：

Google AI API仅在部分地区可用。请查阅Google文档确认支持的地区。

超时
------------

**症状**：请求超时

**解决方法**：

1. 延长超时时间::

    rag.llm.gemini.timeout=120000

2. 考虑使用Flash模型（更快）

调试设置
------------

调查问题时，可调整 |Fess| 日志级别输出Gemini相关的详细日志。

``app/WEB-INF/classes/log4j2.xml``：

::

    <Logger name="org.codelibs.fess.llm.gemini" level="DEBUG"/>

安全注意事项
========================

使用Google AI API时，请注意以下安全事项。

1. **数据隐私**：搜索结果内容会发送到Google服务器
2. **API密钥管理**：密钥泄露会导致未授权使用
3. **合规性**：包含机密数据时，请确认组织政策
4. **使用条款**：遵守Google使用条款和可接受使用政策

参考信息
========

- `Google AI for Developers <https://ai.google.dev/>`__
- `Google AI Studio <https://aistudio.google.com/>`__
- `Gemini API Documentation <https://ai.google.dev/docs>`__
- `Google AI Pricing <https://ai.google.dev/pricing>`__
- :doc:`llm-overview` - LLM集成概述
- :doc:`rag-chat` - AI搜索模式功能详情
- :doc:`rank-fusion` - 混合搜索：结合关键词与语义（向量）搜索
- :doc:`../user/chat-search` - 使用 AI搜索模式（面向普通用户）
