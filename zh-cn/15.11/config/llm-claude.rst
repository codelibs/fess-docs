====================================
Anthropic Claude配置（AI搜索 / RAG）
====================================

概述
====

本页介绍如何配置 ``fess-llm-claude`` 插件，使 |Fess| 能够将 Anthropic Claude 用于 **AI搜索模式（RAG: Retrieval-Augmented Generation）** 和 :ref:`AI摘要 <rag-summary>` 。该插件调用 Anthropic 的 Messages API，不提供嵌入（语义搜索）功能。

支持的模型
----------

在 ``rag.llm.claude.model`` 中以模型 ID 指定要使用的模型。例如：

- ``claude-haiku-5-5`` - 默认
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   可用模型请查看 Anthropic 的模型列表。使用默认以外的模型时，可能需要修改 :ref:`思考设置 <claude-thinking>` 。

前提条件
========

使用 Claude 之前，请准备以下内容。

1. **Anthropic 账号**：在 `Claude Developer Platform <https://platform.claude.com/>`__ 创建账号
2. **API 密钥**：按照 `Get your API key <https://platform.claude.com/docs/en/get-api-key>`__ 的步骤创建密钥

.. warning::
   API 密钥属于机密信息。请勿提交到版本控制系统，并妥善保管。

插件安装
========

Claude 集成功能以插件形式提供。

1. 下载 ``fess-llm-claude-15.11.0.jar``
2. 将 JAR 文件放入 |Fess| 的 ``app/WEB-INF/plugin/`` 目录::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. 重启 |Fess|

.. note::
   插件版本应与 |Fess| 本体的版本一致。

基本配置
========

``system.properties``\ （也可在管理画面 > 系统 > 常规 中设置）:

::

    # 将 LLM 提供商设置为 Claude
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # 启用 AI 搜索模式功能
    rag.chat.enabled=true

    # Claude API 密钥
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # 使用的模型
    rag.llm.claude.model=claude-haiku-5-5

配置项
======

除 ``rag.llm.name`` 外的设置均在 ``fess_config.properties`` 中指定。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 说明
     - 默认值
   * - ``rag.llm.claude.api.key``
     - Claude API 密钥（必填）
     - ``""``
   * - ``rag.llm.claude.api.url``
     - API 的基础 URL（会在其后追加 ``/v1/messages`` 等）
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - 使用的模型 ID
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - 请求超时时间（毫秒）
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - ``anthropic-version`` 请求头的值。指定 ``2026-10-21`` 或更新版本时，API 不接受 ``temperature`` ，请勿设置 ``temperature``
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - 请求未指定最大令牌数时使用的值
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - ``thinking.type`` 的值（ :ref:`claude-thinking` ）
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - HTTP 请求的最大尝试次数（含首次）
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - 指数退避的基准延迟时间（毫秒）
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - 可用性检查间隔（秒）
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - 最大并发请求数
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - 并发请求等待超时（毫秒）
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - 评估时的最大相关文档数
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - 评估时文档描述的最大字符数
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - 对话历史的最大字符数
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - 助手消息的最大字符数
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - 助手摘要的最大字符数
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - 意图判定时的最大历史消息数
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - 意图判定时的最大历史字符数
     - ``5000``

按提示词类型配置
================

可以在 ``fess_config.properties`` 中按提示词类型设置以下值。

- ``rag.llm.claude.{promptType}.temperature`` - 仅在设置后发送。当前的 Claude 模型不接受默认值以外的值，通常请勿设置
- ``rag.llm.claude.{promptType}.max.tokens`` - 最大令牌数
- ``rag.llm.claude.{promptType}.context.max.chars`` - 上下文的最大字符数（默认值： ``answer`` 和 ``summary`` 为 ``16000`` ，其他为 ``10000`` ）

``max.tokens`` 的默认值如下。

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - 提示词类型
     - Max Tokens
   * - ``evaluation``, ``queryregeneration``
     - 256
   * - ``intent``, ``unclear``, ``noresults``, ``docnotfound``
     - 512
   * - ``direct``, ``faq``
     - 2048
   * - ``summary``, ``searchsummary``
     - 4096
   * - ``answer``
     - 8192

``searchsummary`` 用于 :ref:`AI摘要 <rag-summary>` 。AI摘要的最大令牌数以 |Fess| 本体的 ``rag.summary.max.tokens`` （默认 ``2048`` ）为上限。

.. _claude-thinking:

思考（thinking）设置
====================

较新的 Claude 模型默认进行思考，思考所用的令牌计入最大令牌数。插件默认发送 ``thinking: {"type": "disabled"}`` 。不接受 ``disabled`` 的模型会返回 HTTP 400，请根据模型进行设置。该值适用于所有提示词类型。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 模型
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` （默认）
   * - ``claude-sonnet-5-5``
     - ``between_tools`` （关闭思考。仅该模型接受此值）
   * - ``claude-sonnet-5-6`` 、 ``claude-opus-5-6`` 、 ``claude-opus-5-5`` 、 ``claude-fable-5-2`` 等不接受 ``disabled`` 的模型
     - ``adaptive`` ，或留空（不发送 ``thinking`` ）

当模型进行思考时，请增大 ``{promptType}.max.tokens`` （AI摘要还需增大 ``rag.summary.max.tokens`` ），以免回答被截断。思考内容不会显示给用户。

重试行为
========

对于 ``429`` 、 ``500`` 、 ``502`` 、 ``503`` 、 ``504`` 、 ``529`` 响应，按指数退避（带抖动）进行重试，含首次在内最多 ``rag.llm.claude.retry.max`` 次。如有 ``Retry-After`` 响应头（秒），则优先使用该值（最多 60 秒）。连接错误和超时不会重试。流式请求仅在开始接收响应体之前重试。

通过 JVM 选项配置
=================

建议使用环境变量 ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` 设置 API 密钥，而不是写在文件中。环境变量的命名方式请参阅 :ref:`config-env-override` 。

Docker环境
----------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

没有用于 Claude 的 Compose overlay 文件，请将上述设置添加到 ``compose.yaml`` 中。 ``-Dfess.system.rag.llm.name=claude`` 是尚未保存任何值的首次启动时使用的默认值。启动后也可在管理画面“系统 > 常规”中修改。

systemd环境
-----------

在 ``/etc/sysconfig/fess`` （或 ``/etc/default/fess`` ）中追加以下内容。API 密钥所在行不要加 ``export`` 。

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

通过 HTTP 代理使用
==================

Claude 客户端使用 |Fess| 全局的 HTTP 代理设置（ ``http.proxy.host`` 、 ``http.proxy.port`` 、 ``http.proxy.username`` 、 ``http.proxy.password`` ）。在 Docker 环境中，请在 ``FESS_JAVA_OPTS`` 中按如下方式指定::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

故障排除
========

无法使用AI搜索模式
------------------

请确认以下事项。

1. 已安装 ``fess-llm-claude`` 插件
2. 已设置 ``rag.llm.name=claude``
3. 已设置 ``rag.chat.enabled=true``
4. 已设置 ``rag.llm.claude.api.key``

API错误
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 错误（HTTP状态）
     - 确认事项
   * - ``auth_error`` (401, 403)
     - API 密钥正确且有效
   * - ``model_not_found`` (404)
     - ``rag.llm.claude.model`` 中的模型 ID
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` 与模型匹配，且未设置 ``temperature``
   * - ``rate_limit`` (429)
     - 调小 ``rag.llm.claude.max.concurrent.requests``
   * - ``timeout``
     - 调大 ``rag.llm.claude.timeout``

详细信息请查看日志中的 ``[LLM:CLAUDE] API error.`` 。

回答被截断
----------

如果日志中出现 ``[LLM:CLAUDE] Stream finished abnormally`` 或 ``Chat finished abnormally`` 且 ``stopReason=max_tokens`` ，请增大相应提示词类型的 ``{promptType}.max.tokens`` 。

调试设置
--------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

安全注意事项
============

1. **数据隐私**：问题、对话历史和搜索结果内容会发送到 Anthropic 的服务器
2. **API 密钥管理**：密钥泄露会导致被盗用
3. **合规性**：如包含机密数据，请确认组织的政策

参考信息
========

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - LLM 集成概述
- :doc:`rag-chat` - AI搜索模式功能详解
- :doc:`../user/chat-search` - AI搜索模式的使用方法
