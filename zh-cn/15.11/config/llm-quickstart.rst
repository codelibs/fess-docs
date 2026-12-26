============================
使用 Docker 快速开始 AI 搜索
============================

.. note::

   此功能为实验性（Experimental）功能，今后可能进行不兼容的变更或被删除（请参阅 :doc:`experimental-features` ）。如发现任何问题，请通过论坛等方式告知我们。

概述
====

本页介绍在使用 Docker Compose 运行的 |Fess| 上启用 AI 搜索模式（RAG）的最短路径。
这里使用 `docker-fess <https://github.com/codelibs/docker-fess>`__ 为 Ollama、OpenAI 和 Google Gemini 提供的 overlay Compose 文件。
AI 搜索模式默认禁用（``rag.chat.enabled=false``），overlay 文件会将其启用。

本页只列出启动所需的内容。
各项设置的详细信息，请参阅 :doc:`llm-overview`\ 、\ :doc:`llm-ollama`\ 、\ :doc:`llm-openai` 和 :doc:`llm-gemini`。
不使用 Docker 进行安装的情况，请参阅 :doc:`llm-overview`。
关于访问控制，请参阅 :doc:`rag-chat`。

所需准备
========

- 已使用 Docker Compose 启动的 |Fess|，且至少完成一次爬取（:doc:`../install/install-docker`）
- OpenAI API 密钥、Gemini API 密钥，或可运行 Ollama 的主机（随附的 Ollama 文件以 NVIDIA GPU 为前提）
- 可以访问 ``maven.codelibs.org`` 的网络，容器在启动时会从该地址下载插件

步骤 1: 选择 overlay 文件
=========================

每个 overlay 文件都会向 ``fess01`` 添加一个 ``fess-llm-*`` 插件，并设置到该 LLM 的连接。

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - overlay 文件
     - 插件（\ ``FESS_PLUGINS``\ ）
     - ``rag.llm.name``
     - 需要提供的内容
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai``\ （由文件设置）
     - 环境变量 ``OPENAI_API_KEY``。``OPENAI_MODEL`` 为可选项
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini``\ （由文件设置）
     - 环境变量 ``GEMINI_API_KEY``。``GEMINI_MODEL`` 为可选项
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama``\ （默认值；不由文件设置）
     - 已拉取到 ``ollama01`` 容器中的模型（步骤 2）

Amazon Bedrock 和 Anthropic Claude 没有 overlay 文件。请参阅 :doc:`llm-bedrock` 或 :doc:`llm-claude` 。

所有 overlay 文件还会在 ``FESS_JAVA_OPTS`` 中设置 ``-Dfess.config.rag.chat.enabled=true``。
对于 OpenAI 和 Gemini，API 密钥通过环境变量 ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` 或 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` 传递（|Fess| 15.10 或更高版本），这样密钥就不会出现在进程列表中。
对于 Ollama，文件会设置 ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434``，因为 ``fess01`` 容器内的 ``localhost`` 指的是容器自身。

插件的获取来源
--------------

插件名称即构件（artifact）名称，``FESS_PLUGINS`` 接受 ``<artifact name>:<version>`` 的形式，例如 ``fess-llm-openai:15.11.0``。
容器启动时，docker-fess 的入口脚本会下载
``https://maven.codelibs.org/release/org/codelibs/fess/<artifact name>/<version>/<artifact name>-<version>.jar``，
校验其 SHA-1 校验和，并在 |Fess| 启动之前完成安装。
请使用与 |Fess| 相同的次版本。

不使用 Docker 时，[系统] > [插件] 页面会列出在 ``plugin.repositories`` 的仓库（默认为 ``maven.codelibs.org``\ 、Maven Central 和 ``https://fess.codelibs.org/plugin/artifacts.yaml``\ ）中找到的插件。
名称以 ``fess-llm`` 开头的插件会被视为 LLM 插件。

步骤 2: 启动
============

OpenAI（Gemini 同理，使用 ``compose-gemini.yaml`` 和 ``GEMINI_API_KEY``\ ）::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` 不设置模型，因此 |Fess| 使用默认的 ``gemma4:e4b``。
只有当所配置的模型在 Ollama 返回的列表（``/api/tags``）中时，Ollama 客户端才会报告自己可用，并且默认每 60 秒检查一次（``rag.llm.ollama.availability.check.interval``）。
因此，在拉取完成后大约一分钟，AI 搜索模式才会变得可用。
如需使用其他模型，请拉取该模型，并在 ``FESS_JAVA_OPTS`` 中添加 ``-Dfess.config.rag.llm.ollama.model=<model name>``。
该文件中的 ``ollama01`` 服务会请求一块 NVIDIA GPU。对于没有 GPU 的环境，请参阅 :doc:`../install/install-docker`。

之后执行 ``ps``\ 、\ ``logs`` 和 ``down`` 等命令时，请使用同样的三个文件。

步骤 3: 确认
============

1. 打开 ``http://localhost:8080/``。导航栏中会出现 [AI搜索]，点击它会打开聊天页面（\ ``/chat``\ ）
2. 提出一个已爬取的文档可以回答的问题。回答会附带其所依据的文档

如果不通过页面确认，``GET /api/v2/ui/config`` 会返回 ``response.features.rag_chat_enabled``，当该用户可以使用聊天时，其值为 ``true``。

要确认插件是否已安装，请在容器日志中搜索::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` 表示插件已安装。
如果 ``[LLM] LlmClient not found`` 持续出现，说明 ``rag.llm.name`` 与已安装的插件不一致。
``rag.llm.name`` 的默认值为 ``ollama``，因此使用其他提供商时需要设置 ``rag.llm.name``\ （OpenAI 和 Gemini 的 overlay 文件会完成这一设置）。

使用兼容 OpenAI 的服务器
========================

``fess-llm-openai`` 插件可以与 OpenAI 以外、提供兼容 OpenAI 的 API 的服务器通信。
请将 ``rag.llm.openai.api.url`` 指向该服务器的基础 URL。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 设置
     - 含义
   * - ``rag.llm.openai.api.url``
     - 基础 URL。默认值为 ``https://api.openai.com/v1``。如果服务器需要版本路径（如 ``/v1``\ ），请包含它；URL 不要以 ``/`` 结尾，因为插件会直接追加路径
   * - ``rag.llm.openai.api.key``
     - 不能为空。如果为空，插件会报告自己不可用。该值以 ``Authorization: Bearer <key>`` 的形式发送
   * - ``rag.llm.openai.model``
     - 服务器所期望的模型名称。请明确设置，因为默认值是 OpenAI 的模型名称
   * - ``rag.llm.name``
     - ``openai``

对于 AI 搜索模式，插件会调用 ``rag.llm.openai.api.url`` 下的以下两个路径。

- ``GET /models``，用于可用性检查。服务器必须以 ``2xx`` 状态码响应
- ``POST /chat/completions``，用于生成回答，支持流式和非流式

URL 中不得包含 ``user:password@host`` 形式的凭据。
插件会拒绝这样的 URL 并记录错误日志。
请通过 ``rag.llm.openai.api.key`` 传递密钥；如果中间有需要认证的代理，请配置 ``http.proxy.*``。

如果服务器拒绝流式请求中的 ``stream_options`` 字段，请设置 ``rag.llm.openai.stream.include.usage=false``\ （请参阅 :doc:`llm-openai`）。

在 Docker Compose 中，overlay 文件设置的 ``FESS_JAVA_OPTS`` 或 ``FESS_PLUGINS`` 等变量，会被后面设置了同一变量的文件替换，而不是合并。
请将以下内容保存为一个包含所有选项的文件（此处命名为 ``compose-compatible.yaml``）。
API 密钥必须是非空字符串。
如果您的服务器不检查密钥，任意占位值即可，但仍必须设置该值。

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

用它来代替 ``compose-openai.yaml``::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

如果服务器与 Docker 运行在同一台主机上，URL 中的 ``localhost`` 指的是 ``fess01`` 容器，而不是该主机。

禁用 AI 搜索模式
================

除非 ``rag.chat.enabled=true``，否则 AI 搜索模式处于关闭状态，因此不使用 overlay 文件启动时，它会保持关闭。
关于重新创建容器时在 [系统] > [通用] 页面中更改的设置会如何处理，请参阅 :doc:`../install/install-docker`。

后续阅读
========

- :doc:`llm-overview` - 提供商、插件安装和通用设置
- :doc:`rag-chat` - AI 搜索模式的工作机制，以及聊天的访问控制
- :doc:`llm-ollama`\ 、\ :doc:`llm-openai`\ 、\ :doc:`llm-gemini`\ 、\ :doc:`llm-bedrock`\ 、\ :doc:`llm-claude` - 各提供商的设置
- :doc:`experimental-features` - 实验性（Experimental）的含义，以及其他实验性功能
- :doc:`../install/install-docker` - 使用 Docker Compose 安装
