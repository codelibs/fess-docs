============================
Ollama配置（本地 LLM / RAG）
============================

概述
====

本页说明如何配置 ``fess-llm-ollama`` 插件，以便 |Fess| 使用本地部署的 Ollama 模型实现其\ **AI搜索模式（RAG：Retrieval-Augmented Generation）** —— 基于引用来源，直接从您的企业搜索索引回答自然语言问题，且无需将数据发送至外部 API。|Fess| 会调用本地 Ollama API，对已爬取的文档执行 RAG。

Ollama是用于在本地环境运行大型语言模型（LLM）的开源平台。
|Fess| 的Ollama集成功能以插件 ``fess-llm-ollama`` 的形式提供，适合在私有环境中使用。

使用Ollama，可以在不将数据发送到外部的情况下使用AI搜索模式功能。

主要特点
--------

- **本地执行**：数据不发送到外部，确保隐私
- **多种模型**：支持Llama、Mistral、Gemma、CodeLlama等多种模型
- **成本效益**：无API成本（仅硬件成本）
- **可定制**：可使用自行微调的模型

支持的模型
----------

Ollama可用的主要模型：

- ``llama3.3:70b`` - Meta公司的Llama 3.3（700亿参数）
- ``gemma4:e4b`` - Google公司的Gemma 4（E4B参数，默认）
- ``mistral:7b`` - Mistral AI公司的Mistral（70亿参数）
- ``codellama:13b`` - Meta公司的Code Llama（130亿参数）
- ``phi3:3.8b`` - Microsoft公司的Phi-3（38亿参数）

.. note::
   可用模型的最新列表请查阅 `Ollama Library <https://ollama.com/library>`__\ 。

前提条件
========

使用Ollama前，请确认以下内容。

1. **安装Ollama**：从 `https://ollama.com/ <https://ollama.com/>`__ 下载安装
2. **下载模型**：将要使用的模型下载到Ollama
3. **启动Ollama服务器**：确认Ollama正在运行

安装Ollama
----------

Linux/macOS
~~~~~~~~~~~

::

    curl -fsSL https://ollama.com/install.sh | sh

Windows
~~~~~~~

从官网下载安装程序并运行。

Docker
~~~~~~

::

    docker run -d -v ollama:/root/.ollama -p 127.0.0.1:11434:11434 --name ollama ollama/ollama

在此示例中，只能从同一主机访问 11434 端口。如果 |Fess| 运行在其他主机或其他容器中，请将端口公开到其可以访问的地址上。

下载模型
--------

::

    # 下载默认模型（Gemma 4 E4B）
    ollama pull gemma4:e4b

    # 下载Llama 3.3
    ollama pull llama3.3:70b

    # 验证模型运行
    ollama run gemma4:e4b "Hello, how are you?"

插件安装
========

Ollama集成功能以插件的形式提供。
使用Ollama需要安装 ``fess-llm-ollama`` 插件。

1. 下载 `fess-llm-ollama-15.11.0.jar`。
2. 将其放置到 |Fess| 安装目录下的 ``app/WEB-INF/plugin/`` 目录。

::

    cp fess-llm-ollama-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. 重启 |Fess|\ 。

.. note::
   插件版本请与 |Fess| 版本保持一致。

基本配置
========

LLM相关配置分布在多个配置文件中。

最小配置
--------

``system.properties``\ （也可在管理界面 > 系统 > 通用中配置）：

::

    # 将LLM提供商设置为Ollama
    rag.llm.name=ollama

``app/WEB-INF/classes/fess_config.properties``：

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

    # Ollama URL（本地环境时）
    rag.llm.ollama.api.url=http://localhost:11434

    # 使用的模型
    rag.llm.ollama.model=gemma4:e4b

.. note::
   LLM提供商的配置也可以通过管理界面（管理界面 > 系统 > 通用）设置 ``rag.llm.name``\ 。

推荐配置（生产环境）
--------------------

``system.properties``\ （也可在管理界面 > 系统 > 通用中配置）：

::

    # LLM提供商设置
    rag.llm.name=ollama

``app/WEB-INF/classes/fess_config.properties``：

::

    # 启用AI搜索模式功能
    rag.chat.enabled=true

    # Ollama URL
    rag.llm.ollama.api.url=http://localhost:11434

    # 模型设置（使用大型模型）
    rag.llm.ollama.model=llama3.3:70b

    # 超时设置（为大型模型增加）
    rag.llm.ollama.timeout=120000

    # 并发请求数控制
    rag.llm.ollama.max.concurrent.requests=5

配置项
======

Ollama客户端可用的所有配置项。 ``rag.llm.name`` 以外的所有配置均在 ``fess_config.properties`` 中设置。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.llm.ollama.api.url``
     - Ollama服务器的基础URL
     - ``http://localhost:11434``
   * - ``rag.llm.ollama.model``
     - 使用的模型名称（已下载到Ollama的模型）
     - ``gemma4:e4b``
   * - ``rag.llm.ollama.timeout``
     - 响应（读取）超时时间（毫秒）。达到该超时的请求不会重试（详见“重试”）
     - ``60000``
   * - ``rag.llm.ollama.availability.check.interval``
     - 可用性检查间隔（秒）。 ``0`` 及以下的值会被忽略并使用默认值（无法通过此属性禁用可用性检查）
     - ``60``
   * - ``rag.llm.ollama.max.concurrent.requests``
     - 最大并发请求数
     - ``5``
   * - ``rag.llm.ollama.chat.evaluation.max.relevant.docs``
     - 评估最大相关文档数
     - ``3``
   * - ``rag.llm.ollama.concurrency.wait.timeout``
     - 并发控制许可获取的等待超时（毫秒）
     - ``30000``
   * - ``rag.llm.ollama.connect.timeout``
     - TCP连接超时（毫秒）。可独立于 ``rag.llm.ollama.timeout`` 单独指定
     - ``5000``
   * - ``rag.llm.ollama.retry.max``
     - 对Ollama的每个请求的最大尝试次数（含首次。详见“重试”）
     - ``3``
   * - ``rag.llm.ollama.retry.base.delay.ms``
     - 指数退避的基准延迟时间（毫秒）
     - ``2000``

详细配置
--------

与历史记录及上下文大小相关的详细配置项。

.. list-table::
   :header-rows: 1
   :widths: 45 35 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.llm.ollama.chat.evaluation.description.max.chars``
     - 评估时说明的最大字符数
     - ``500``
   * - ``rag.llm.ollama.history.max.chars``
     - 对话历史的最大字符数
     - ``4000``
   * - ``rag.llm.ollama.intent.history.max.messages``
     - 意图判定时历史的最大消息数
     - ``6``
   * - ``rag.llm.ollama.intent.history.max.chars``
     - 意图判定时历史的最大字符数
     - ``3000``
   * - ``rag.llm.ollama.history.assistant.max.chars``
     - 助手响应历史的最大字符数
     - ``500``
   * - ``rag.llm.ollama.history.assistant.summary.max.chars``
     - 助手摘要历史的最大字符数
     - ``500``

并发控制
--------

使用 ``rag.llm.ollama.max.concurrent.requests`` 可以控制对Ollama的并发请求数。
默认值为5。请根据Ollama服务器的资源进行调整。
并发请求数过多时，会给Ollama服务器增加负担，导致响应速度下降。

重试
----

对Ollama的每个请求最多尝试 ``rag.llm.ollama.retry.max`` 次，包含首次尝试（指定 ``1`` 时不重试）。在以下情况下会再次尝试请求：

- Ollama返回HTTP ``429`` 、 ``500`` 、 ``502`` 、 ``503`` 或 ``504``
- 在收到响应之前请求失败，例如连接被拒绝或重置、服务器未响应就关闭了连接，或者在 ``rag.llm.ollama.connect.timeout`` 内未能建立连接

第二次尝试前等待 ``rag.llm.ollama.retry.base.delay.ms`` ，之后每次尝试的等待时间翻倍。等待时间会加上最多为基准延迟时间±20%的随机抖动，单次等待不会超过60秒。

以下失败不会重试：

- 响应超时：Ollama已接受请求，但未在 ``rag.llm.ollama.timeout`` 内响应。再次尝试也只会再等待完整的超时时间
- 其他HTTP错误状态，例如 ``400`` 或 ``404``
- Ollama在流式响应中报告的错误

使用默认值（ ``retry.max`` 为 ``3`` ， ``retry.base.delay.ms`` 为 ``2000`` ， ``connect.timeout`` 为 ``5000`` ， ``timeout`` 为 ``60000`` ）时，尝试之间的等待约为2秒和4秒，因此持续失败的请求会在以下时间后放弃：

- 连接被拒绝时：约6秒（尝试3次）
- 每次连接都超时时：约21秒（5秒×3次加上等待时间）
- 返回可重试的HTTP状态时：约6秒加上Ollama每次返回错误所需的时间（尝试3次）
- 响应超时时：60秒（尝试1次）

这些限制适用于对Ollama的每个请求。AI搜索模式下的一次提问会发送多个请求（例如用于意图判定和回答生成），每个请求都有各自的尝试次数和超时。

如果模型响应较慢（例如首次请求时模型仍在加载），请参照“推荐配置（生产环境）”增大 ``rag.llm.ollama.timeout`` 。由于响应超时不会重试，增大 ``rag.llm.ollama.retry.max`` 并无帮助。

语义搜索使用的Ollama嵌入客户端（ ``content_chunker.embedding.name=ollama`` ）也以相同方式重试。其设置为 ``system.properties`` 中的 ``content_chunker.embedding.ollama.timeout`` 、 ``content_chunker.embedding.ollama.retry.max`` 和 ``content_chunker.embedding.ollama.retry.base.delay.ms`` ，默认值与上述相同（参见 :doc:`search-semantic` ）。

按提示词类型配置
================

|Fess| 中可以按提示词类型自定义LLM参数。
这些配置在 ``fess_config.properties`` 中进行。

按提示词类型可设置以下参数：

- ``rag.llm.ollama.{promptType}.temperature`` - 生成时的temperature
- ``rag.llm.ollama.{promptType}.max.tokens`` - 最大token数（映射到Ollama API的 ``num_predict``）
- ``rag.llm.ollama.{promptType}.context.max.chars`` - 上下文最大字符数
- ``rag.llm.ollama.{promptType}.thinking.budget`` - 思考预算（布尔形式的思考控制。详见“思考模型支持”）
- ``rag.llm.ollama.{promptType}.thinking.level`` - 思考级别（ ``high`` / ``medium`` / ``low`` 字符串形式。详见“思考模型支持”）
- ``rag.llm.ollama.{promptType}.top.p`` - Top-P采样的值
- ``rag.llm.ollama.{promptType}.top.k`` - Top-K采样的值
- ``rag.llm.ollama.{promptType}.num.ctx`` - 上下文窗口大小

各参数按以下顺序解析： ``rag.llm.ollama.{promptType}.<param>`` （按提示词类型的配置）→ ``rag.llm.ollama.default.<param>`` （所有提示词类型通用的回退值）→ 各提示词类型硬编码的默认值。在请求中显式指定的值始终优先。

可用的提示词类型：

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 提示词类型
     - 说明
   * - ``intent``
     - 判定用户意图的提示词
   * - ``evaluation``
     - 评估搜索结果的提示词
   * - ``unclear``
     - 针对不明确查询的响应提示词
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
     - 查询重新生成的提示词

各提示词类型在省略配置时适用硬编码的默认值。

.. list-table::
   :header-rows: 1
   :widths: 25 15 15 15 30

   * - 提示词类型
     - temperature
     - max.tokens
     - thinking.budget
     - context.max.chars
   * - ``intent``
     - ``0.1``
     - ``256``
     - ``0``
     - ``6000``
   * - ``evaluation``
     - ``0.1``
     - ``512``
     - ``0``
     - ``6000``
   * - ``unclear``
     - ``0.7``
     - ``512``
     - ``0``
     - ``6000``
   * - ``noresults``
     - ``0.7``
     - ``512``
     - ``0``
     - ``6000``
   * - ``docnotfound``
     - ``0.7``
     - ``512``
     - ``0``
     - ``6000``
   * - ``answer``
     - ``0.5``
     - ``8192``
     - （未设置）
     - ``10000``
   * - ``summary``
     - ``0.3``
     - ``8192``
     - （未设置）
     - ``10000``
   * - ``faq``
     - ``0.7``
     - ``4096``
     - （未设置）
     - ``6000``
   * - ``direct``
     - ``0.7``
     - ``4096``
     - （未设置）
     - ``6000``
   * - ``queryregeneration``
     - ``0.3``
     - ``256``
     - ``0``
     - ``6000``

``searchsummary`` 的 ``temperature`` 、 ``max.tokens`` 、 ``thinking.budget`` 默认值与 ``summary`` 相同。

配置示例::

    # 设置生成回答时的temperature
    rag.llm.ollama.answer.temperature=0.7

    # 设置生成摘要时的最大token数
    rag.llm.ollama.summary.max.tokens=2048

    # 设置意图判定时的上下文最大字符数
    rag.llm.ollama.intent.context.max.chars=4000

Ollama模型选项
==============

可在 ``fess_config.properties`` 中设置Ollama的模型参数。
以 ``rag.llm.ollama.default.<param>`` 的形式指定时，作为所有提示词类型通用的回退值使用。
``default`` 的回退不仅适用于 ``top.p`` / ``top.k`` / ``num.ctx``，也适用于 ``temperature`` / ``max.tokens`` / ``thinking.budget`` / ``thinking.level``\ 。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.llm.ollama.default.top.p``
     - Top-P采样的值（0.0～1.0）。可通过 ``rag.llm.ollama.{promptType}.top.p`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.default.top.k``
     - Top-K采样的值。可通过 ``rag.llm.ollama.{promptType}.top.k`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.default.num.ctx``
     - 上下文窗口大小。可通过 ``rag.llm.ollama.{promptType}.num.ctx`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.default.temperature``
     - 生成时temperature的回退值。可通过 ``rag.llm.ollama.{promptType}.temperature`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.default.max.tokens``
     - 最大token数的回退值。可通过 ``rag.llm.ollama.{promptType}.max.tokens`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.default.thinking.budget``
     - 思考预算的回退值。可通过 ``rag.llm.ollama.{promptType}.thinking.budget`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.default.thinking.level``
     - 思考级别（ ``high`` / ``medium`` / ``low`` ）的回退值。可通过 ``rag.llm.ollama.{promptType}.thinking.level`` 按提示词类型覆盖
     - （未设置）
   * - ``rag.llm.ollama.options.*``
     - 直接传递给Ollama API的全局选项。后缀作为选项名使用（例： ``rag.llm.ollama.options.repeat_penalty=1.1``）。值会自动转换为Integer、Double、Boolean、String类型
     - （未设置）

配置示例::

    # 默认Top-P采样（所有提示词类型通用）
    rag.llm.ollama.default.top.p=0.9

    # 默认Top-K采样
    rag.llm.ollama.default.top.k=40

    # 默认上下文窗口大小
    rag.llm.ollama.default.num.ctx=4096

    # 仅在生成回答时更改Top-P
    rag.llm.ollama.answer.top.p=0.95

    # 全局选项（直接传递给Ollama API）
    rag.llm.ollama.options.repeat_penalty=1.1

思考模型支持
============

使用gemma4或qwen3等思考模型（thinking model）时， |Fess| 支持设置思考预算（thinking budget）。

思考预算按提示词类型在 ``fess_config.properties`` 中设置：

::

    # 设置生成回答时的思考预算
    rag.llm.ollama.answer.thinking.budget=1024

    # 设置生成摘要时的思考预算
    rag.llm.ollama.summary.thinking.budget=1024

通过设置思考预算，可以控制模型在生成回答前用于“思考”步骤的token数。

.. note::
   在Ollama中，思考预算会被转换为布尔标志（值大于0时为 ``think: true``，等于0时为 ``think: false``）。由于Ollama API的限制，无法按token数进行精细控制。

思考级别（thinking level）
--------------------------

gpt-oss等部分模型会忽略布尔形式的 ``think`` 标志，需要使用 ``high`` / ``medium`` / ``low`` 字符串形式来指定思考级别。
此类模型请使用 ``rag.llm.ollama.{promptType}.thinking.level``\ 。

::

    # 设置生成回答时的思考级别
    rag.llm.ollama.answer.thinking.level=high

    # 设置生成摘要时的思考级别
    rag.llm.ollama.summary.thinking.level=medium

``thinking.level`` 可设置的值为 ``high`` / ``medium`` / ``low`` 之一（不区分大小写）。指定无效值时将被忽略并输出警告日志。

.. note::
   同时设置了 ``thinking.level`` （字符串形式）和 ``thinking.budget`` （布尔形式）时， ``thinking.level`` 优先。GPT-OSS 系列模型请使用 ``thinking.level``，其他思考模型请使用 ``thinking.budget``\ 。

网络配置
========

Docker配置
----------

|Fess| 官方的 `docker-fess <https://github.com/codelibs/docker-fess>`__ 中包含了Ollama用的overlay文件 ``compose-ollama.yaml``\ 。最小步骤如下。

::

    docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` 配置为使用NVIDIA GPU（需要NVIDIA Container Toolkit）。内容如下。

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-ollama:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        ports:
          - "127.0.0.1:11434:11434"
        volumes:
          - ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped
        deploy:
          resources:
            reservations:
              devices:
                - driver: nvidia
                  count: 1
                  capabilities: [gpu]

    volumes:
      ollama-data:
        driver: local

要点：

- ``FESS_PLUGINS=fess-llm-ollama:15.11.0`` 使启动脚本自动获取插件JAR并放置到 ``app/WEB-INF/plugin/``\ （版本请与您使用的 |Fess| 保持一致）
- ``-Dfess.config.rag.chat.enabled=true`` 启用AI搜索模式
- ``-Dfess.config.rag.llm.ollama.api.url=...`` 指定Ollama服务器的URL（在Docker Compose网络内可使用 ``ollama01`` 等服务名进行解析）
- LLM提供商（ ``rag.llm.name`` ）的默认值为 ``ollama``，因此仅使用Ollama时无需显式指定。从其他提供商切换时，可在 ``FESS_JAVA_OPTS`` 中添加 ``-Dfess.system.rag.llm.name=ollama``，或在启动后通过管理界面“系统 > 通用”的“LLM”区段进行设置
- ``deploy.resources.reservations.devices`` 块是使用GPU的配置。不使用GPU（仅CPU运行）时，请删除此块

.. note::
   ``RAG_CHAT_ENABLED`` 或 ``RAG_LLM_NAME`` 等大写蛇形命名的环境变量不会被 |Fess| 直接识别。请在 ``FESS_JAVA_OPTS`` 中以 ``-Dfess.config.<key>`` （ ``fess_config.properties`` 系列）或 ``-Dfess.system.<key>`` （ ``system.properties`` 系列）的形式传递配置值，或者通过名为 ``FESS_CONFIG_<KEY>`` （ ``fess_config.properties`` 系列）或 ``FESS_SYSTEM_<KEY>`` （ ``system.properties`` 系列）的环境变量传递；例如，``rag.chat.enabled`` 对应 ``FESS_CONFIG_RAG_CHAT_ENABLED``。密码、API 密钥等机密信息请通过环境变量传递（参见 :ref:`config-env-override`）。

远程Ollama服务器
----------------

在与\ |Fess|\ 不同的服务器上运行Ollama时：

::

    rag.llm.ollama.api.url=http://ollama-server.example.com:11434

.. warning::
   Ollama默认没有认证功能，如果要从外部访问，请考虑网络级别的安全措施（防火墙、VPN等）。

通过HTTP代理使用
================

Ollama客户端会共享 |Fess| 整体的HTTP代理配置。当连接Ollama服务器需要经过代理时（例如使用远程Ollama服务器时），请在 ``fess_config.properties`` 中指定以下属性。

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

.. note::
   由于Ollama通常运行在本地或内部网络，需要代理配置的情况仅限于特定场景（例如使用仅能通过公司代理到达的远程Ollama服务器等）。
   此配置同样会影响爬虫等 |Fess| 整体的HTTP访问。

模型选择指南
============

根据使用目的的模型选择指南。

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - 模型
     - 大小
     - 所需VRAM
     - 用途
   * - ``phi3:3.8b``
     - 小
     - 4GB以上
     - 轻量环境、简单问答
   * - ``gemma4:e4b``
     - 小~中
     - 8GB以上
     - 平衡的通用用途、支持思考模式（默认）
   * - ``mistral:7b``
     - 中
     - 8GB以上
     - 需要高质量回答
   * - ``llama3.3:70b``
     - 大
     - 48GB以上
     - 最高质量回答、复杂推理

GPU支持
-------

Ollama支持GPU加速。使用NVIDIA GPU可显著提高推理速度。

::

    # 确认GPU支持
    ollama run gemma4:e4b --verbose

故障排除
========

连接错误
--------

**症状**：聊天功能出错、显示LLM不可用

**检查事项**：

1. 确认Ollama正在运行::

    curl http://localhost:11434/api/tags

2. 确认模型已下载::

    ollama list

3. 检查防火墙设置

4. 确认 ``fess-llm-ollama`` 插件已放置到 ``app/WEB-INF/plugin/``

模型未找到
----------

**症状**：日志输出“Configured model not found”

**解决方法**：

1. 确认模型名称正确（可能需要包含 ``:latest`` 标签）::

    # 确认模型列表
    ollama list

2. 下载所需模型::

    ollama pull gemma4:e4b

超时
----

**症状**：请求超时

**解决方法**：

1. 延长超时时间::

    rag.llm.ollama.timeout=120000

2. 考虑使用更小的模型或GPU环境

调试设置
--------

调查问题时，可调整 |Fess| 日志级别输出Ollama相关的详细日志。

``app/WEB-INF/classes/log4j2.xml``：

::

    <Logger name="org.codelibs.fess.llm.ollama" level="DEBUG"/>

参考信息
========

- `Ollama官网 <https://ollama.com/>`__
- `Ollama模型库 <https://ollama.com/library>`__
- `Ollama GitHub <https://github.com/ollama/ollama>`__
- :doc:`llm-overview` - LLM集成概述
- :doc:`rag-chat` - AI搜索模式功能详情
- :doc:`rank-fusion` - 混合搜索：结合关键词与语义（向量）搜索
- :doc:`../user/chat-search` - 使用AI搜索模式（面向普通用户）
