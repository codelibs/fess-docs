==========================================
无需互联网访问的自托管搜索
==========================================

前言
====

本页面面向数据必须留在组织内部，或者需要在没有互联网访问的网络中运行搜索服务器的读者。
说明使用 |Fess|\ （以 Apache License 2.0 发布的开源企业搜索服务器）时，哪些内容运行在您自己的服务器上、哪些需要网络访问，以及如何提前做好准备。

内容基于 |Fess| 15.10 和 Docker。
我们在标记为 ``internal`` 的 Docker 网络上用容器执行了这些步骤，该网络没有通向外部的路由。
在该网络上，|Fess| 和 OpenSearch 使用空卷启动，|Fess| 爬取了挂载目录中的文件，搜索正常工作，AI 搜索模式使用本地 Ollama 回答了问题。

本页面描述的是软件的行为方式。它不是安全评估，也不对法律或标准的合规性作任何保证。

运行在您服务器上的组件
======================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - 组件
     - 作用
   * - |Fess|
     - 搜索页面、管理控制台、API 和爬虫
   * - OpenSearch
     - 存储索引、设置、用户和日志
   * - Ollama（可选）
     - 为 AI 搜索模式运行语言模型

搜索无需 LLM
============

爬取和搜索无需大语言模型（LLM）即可工作。
AI 搜索模式和语义搜索默认处于禁用状态。

如果启用其中之一，请选择模型运行的位置。
使用 Ollama 时，模型在您自己的服务器上运行。
使用 OpenAI、Gemini 或 Amazon Bedrock 等云服务时，问题和文档内容会发送到该服务。

哪些内容需要网络访问
====================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - 项目
     - 没有互联网访问时
     - 需要提前做什么
   * - 容器镜像
     - 无法拉取
     - 用 ``docker save`` 保存，再用 ``docker load`` 加载
   * - ``FESS_PLUGINS`` 中列出的插件
     - 每次容器启动时都会尝试下载。下载会失败，日志中出现一行 ``ERROR``\ ，并且 |Fess| 在 **没有** 该插件的情况下启动
     - 构建包含这些插件的镜像，并保持 ``FESS_PLUGINS`` 未设置
   * - Ollama 的模型
     - ``ollama pull`` 会失败
     - 在联网的机器上下载模型，并复制模型目录
   * - **系统** → **插件** 中的插件列表
     - 安装页面显示“未找到可用插件。”
     - 将插件添加到镜像中。在该页面上传的 JAR 文件会在容器重新创建时丢失
   * - **系统** → **主题** 中的主题列表
     - 页面显示未找到可安装的主题
     - 上传主题的 ZIP 文件。它会在容器重新创建时丢失
   * - Ollama 向 ``ollama.com`` 发出的请求
     - 请求失败，并在日志中记录警告；AI 搜索模式仍然给出了回答
     - 设置 ``OLLAMA_NO_CLOUD=1``\ ，以关闭 Ollama 的云功能
   * - docker-fess 的可选 Tesseract（OCR）和 Playwright 镜像
     - 构建时需要下载软件包
     - 在联网的机器上构建
   * - 管理控制台中的帮助链接
     - 指向 ``fess.codelibs.org``
     - 保存一份您需要的文档副本

用于 Groovy 脚本、S3 和 GCS 存储以及单点登录的插件已包含在 |Fess| 镜像中。
其他插件（包括数据存储插件和 LLM 插件）则未包含。

在我们的测试中，搜索页面、聊天页面和登录页面的 HTML、JavaScript 和 CSS 没有从其他服务器加载任何文件。

当然，您所配置的内容可能需要网络：爬取网站或云服务时必须能访问该网站或服务，使用外部身份提供方进行单点登录时必须能访问该提供方。

在联网的机器上准备
==================

镜像必须适用于将运行它们的机器的 CPU 架构。
如果两台机器的架构不同，请在执行 ``docker pull`` 和 ``docker build`` 时指定平台，例如 ``--platform linux/amd64``\ 。

1. 获取 Compose 文件
--------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose-opensearch3.yaml

在 ``compose-opensearch3.yaml`` 中修改 OpenSearch 的端口设置，使其只能从服务器本身访问（参见下文的“端口与认证”）。

.. code-block:: yaml

    ports:
      - "127.0.0.1:9200:9200"

2. 构建包含所需插件的镜像
-------------------------

本示例添加 Ollama 插件。请以相同方式列出您的数据存储插件，例如 ``fess-ds-db:15.10.0``\ 。

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. 添加覆盖配置文件
-------------------

将以下内容保存为 ``compose-offline.yaml``\ 。它使用您构建的镜像、添加 Ollama，并启用 AI 搜索模式，该模式是一项 :doc:`实验性功能 <guide-19>`\ 。
如果不需要 AI 搜索模式，在 ``fess01`` 下只保留 ``image`` 一行即可。

.. code-block:: yaml

    services:
      fess01:
        image: fess-offline:15.10.0
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434 -Dfess.config.rag.llm.ollama.model=gemma3:1b"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        environment:
          - "OLLAMA_NO_CLOUD=1"
        volumes:
          - ./ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped

``gemma3:1b`` 是一个小型模型，我们用它来确认这套配置能够工作。它并不能说明回答质量如何，因此请选择适合您硬件和语言的模型（:doc:`guide-19`）。
没有 GPU 时，回答需要更长时间。

4. 下载镜像和模型
-----------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

在我们的测试中，``images.tar`` 约为 5 GB，模型目录约为 800 MB。

将 ``fess-offline`` 目录（包括 ``images.tar``\ 、Compose 文件和 ``ollama-data``\ ）复制到目标机器。

在目标机器上启动
================

在 Linux 上，请按照 :doc:`guide-02` 中的说明为 OpenSearch 设置 ``vm.max_map_count``\ 。
然后在复制过来的目录中执行：

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

在该机器上打开 ``http://localhost:8080/admin/``\ ，并按照 :doc:`guide-02` 登录并设置爬取。

不使用 Docker 时，有关使用 ``fess-setup`` 安装插件的方法，请参阅 `无法连接互联网的环境 <https://fess.codelibs.org/zh-cn/stable/install/fess-setup.html>`__\ 。本页面未对不使用 Docker 的配置进行测试。

请不要在浏览器需要访问的服务器上，通过在网络上设置 ``internal: true`` 来阻止其出站流量：在我们的测试中，Docker 不会发布仅连接到此类网络的容器的端口。
请改用网络防火墙或主机防火墙控制出站流量。

端口与认证
==========

在其他人能够访问服务器之前，请检查以下几点。

- **端口 8080**\ （|Fess|）在主机的所有网络接口上发布。该 Compose 配置使用明文 HTTP 提供服务
- **端口 9200**\ （OpenSearch）在 ``v15.10.0`` 标签的 Compose 文件中发布到所有网络接口，并且其中禁用了 OpenSearch 安全插件。任何能够访问该端口的人都可以无需登录即读取、修改和删除数据。docker-fess 的 ``main`` 分支上的文件将其绑定到 ``127.0.0.1``
- **默认情况下搜索无需登录**\ 。新建的爬取配置在 **权限** 中填有 ``{role}guest``\ ，因此任何能够访问端口 8080 的人都可以搜到其爬取的内容。请在 **系统** → **通用** 中启用 **需要登录**\ ，或者修改权限。启用 **需要登录** 后，普通的已登录用户不拥有 ``guest`` 角色，因此请为文档赋予这些用户拥有的角色（:doc:`guide-05`）
- **管理员账户** 初始为 ``admin``\ ，密码为 ``admin``\ 。首次登录时，|Fess| 会要求您设置新密码
- 用于加密所保存密码的 **加密密钥** 带有一个公开的默认值。请在登记认证信息之前设置您自己的密钥（`安全配置 <https://fess.codelibs.org/zh-cn/stable/install/security.html>`__）。使用 Docker 时，请在 ``fess01`` 的 ``environment`` 下添加 ``FESS_CONFIG_APP_CIPHER_KEY``\ （16、24 或 32 个字符），并从此保持同一个值：使用其他密钥无法解密已保存的密码
- 在此配置中 **Ollama** 没有认证。上面的覆盖配置文件未为其发布端口。docker-fess 的 ``compose-ollama.yaml`` 将端口 11434 发布到所有网络接口

.. warning::

   在 **系统** → **通用** 中保存的设置（包括 **需要登录**\ ）会在 |Fess| 容器重新创建时丢失，例如在您修改 Compose 文件之后。
   请事先从 **系统信息** → **备份** 下载 ``system.properties``\ ，之后再上传，然后在 **系统** → **通用** 中点击 **更新** 进行保存（:doc:`guide-15`）。
   如果只想保留 **需要登录**\ ，也可以在 ``fess01`` 的 ``environment`` 下添加 ``FESS_SYSTEM_LOGIN_REQUIRED=true``\ 。
   存储在 OpenSearch 中的数据（例如爬取配置和管理员密码）保留在其卷中。

延伸阅读
========

- |Fess| 可以爬取什么：:doc:`connectors`
- 引入文件服务器全文搜索：:doc:`file-server-search`
- AI 搜索模式：:doc:`guide-19`
- 运维 |Fess|：:doc:`guide-10`
