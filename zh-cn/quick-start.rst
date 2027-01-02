==============
快速构建指南
==============

概述
========

|Fess| 是一款开源全文检索服务器，可对网站和文件服务器进行爬取（巡回），并对收集的内容进行跨文档搜索。

本说明面向希望快速体验 |Fess| 的用户，描述使用 |Fess| 的最小步骤。

使用哪种方式？
==============

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Docker（推荐）
     - ZIP 包
   * - 事前准备
     - Docker 和 Docker Compose
     - Java 21（OpenSearch 通过 ``fess-setup`` 命令安装）
   * - 启动便捷性
     - ◎ 仅需几条命令
     - △ 安装 Java 后，执行几条设置命令
   * - 适合人群
     - 想先试试的用户
     - 无法使用 Docker 环境的用户

无论使用哪种方式，运行的都是 |Fess| 和 OpenSearch，试用时至少需要 4 GB 内存和 10 GB 可用磁盘空间
（使用 Docker Desktop 时，指分配给 Docker 的可用内存）。生产环境建议使用 8 GB 或以上内存。
请参阅 :doc:`系统要求 <15.10/install/prerequisites>`\ 。

使用 Docker 快速开始（推荐）
============================

所需时间目标：**首次 5〜10 分钟左右**\ （包含 Docker 镜像下载时间）

Docker 提供了最快、最可靠的 |Fess| 运行方式。所有依赖都已打包，无需额外安装。

**一条命令启动**

安装脚本会启动 |Fess| 和 OpenSearch，为 |Fess| 文档的页面建立索引（最多 50 页）以便试用搜索，并输出 URL 和管理员密码：

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh |
        FESS_SAMPLE_URL=https://fess.codelibs.org/zh-cn/stable/admin/index.html bash -s -- --sample

需要 Docker Compose 2.24.4 或更高版本。如需在运行前查看脚本内容或了解其选项，请参阅 `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__。如需分步启动，请按照以下步骤操作。

**1. 下载配置文件**

.. code-block:: bash

    mkdir fess-docker && cd fess-docker
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

**2. 启动容器**

在 Linux 上，OpenSearch 要求 ``vm.max_map_count`` 为 262144 或更大。请用 ``sysctl vm.max_map_count`` 查看当前值，如果较小，请在启动容器之前调大::

    $ sudo sysctl -w vm.max_map_count=262144

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**3. 验证启动**

等待几分钟让服务初始化完成，然后在浏览器中打开：

- 搜索界面: http://localhost:8080/
- 管理控制台: http://localhost:8080/admin （使用 admin/admin 登录）

.. warning::

   首次登录时，|Fess| 会要求您设置新的管理员密码（8 个字符以上）。

**4. 停止**

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

关于高级 Docker 配置（自定义设置、外部 OpenSearch、Kubernetes），
请参阅 :doc:`Docker 安装指南 <15.10/install/install-docker>`。

----

使用 ZIP 包启动
================

所需时间目标：**首次 20〜30 分钟左右**\ （包含 Java 安装和 OpenSearch 下载时间）

如果您不使用 Docker，可以通过 ZIP 包直接运行 |Fess|。
|Fess| 不内置搜索引擎，ZIP 包中附带的 ``fess-setup`` 命令会下载 OpenSearch，
并安装 |Fess| 所需的插件。

.. note::

   以下步骤是用于试用 |Fess| 的简易启动方法：OpenSearch 在无认证状态下运行，也不会注册为服务。
   ZIP 包本身也可以用于生产环境。构建生产环境时，请参阅
   :doc:`在 Windows 上安装 <15.10/install/install-windows>` 或
   :doc:`在 Linux 上安装 <15.10/install/install-linux>` （在 Linux 上推荐使用 RPM/DEB 包），以及
   :doc:`安全配置 <15.10/install/security>` 。

前期准备
--------

启动前请先安装 Java 21。推荐使用 `Eclipse Temurin <https://adoptium.net/temurin>`__ 的 Java 21。
在 Windows 上，还请设置环境变量 ``JAVA_HOME``：如果未设置，``bin\fess.bat`` 会报错退出。
无需事先安装 OpenSearch：步骤 2 会进行安装。

.. note::

   OpenSearch 仅为 Linux 和 Windows 提供官方构建。在 macOS 上，
   ``fess-setup install opensearch`` 会以错误退出；请使用 Docker，或参阅
   :doc:`15.10/install/install-linux` 了解使用 Homebrew 安装 OpenSearch 的方法。

步骤 1：下载并解压
------------------

从 `GitHub 发布站点 <https://github.com/codelibs/fess/releases>`__ 下载最新的 |Fess| ZIP 包，
解压后进入该目录。

::

    $ unzip fess-x.y.z.zip
    $ cd fess-x.y.z

步骤 2：安装 OpenSearch
-----------------------

请以普通用户而非 ``root`` 身份执行 ``fess-setup``：OpenSearch 无法以 ``root`` 身份启动。

::

    # Linux
    $ bin/fess-setup install opensearch

    # Windows
    > bin\fess-setup.bat install opensearch

该命令会将此 |Fess| 所支持版本的 OpenSearch 下载到 |Fess| 目录下的 ``opensearch/``，
安装 |Fess| 所需的四个插件，并将 |Fess| 需要的设置添加到 ``config/opensearch.yml`` 中。
``bin/fess`` 会自动找到该 OpenSearch，因此只要 OpenSearch 运行在同一主机上，
就无需编辑任何配置文件。

.. warning::

   该命令会设置 ``plugins.security.disabled: true``，因此 OpenSearch 无需认证即可接受请求。
   默认情况下它仅监听回环地址；请勿将其暴露到网络中。
   有关生产环境的设置，请参阅 :doc:`15.10/install/security`。

有关所有命令（安装 Node.js 和插件、``check``），请参阅 :doc:`15.10/install/fess-setup`。

步骤 3：启动 OpenSearch 和 |Fess|
---------------------------------

请先启动 OpenSearch，再启动 |Fess|：

::

    # Linux
    $ opensearch/opensearch-3.10.1/bin/opensearch -d
    $ bin/fess

.. code-block:: bat

    :: Windows（请分别在各自的命令提示符中执行）
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

访问管理界面
------------

等待约 30 秒待 |Fess| 启动，然后访问：

- \http://localhost:8080/ （搜索）
- \http://localhost:8080/admin （管理 - 登录账户：admin/admin）

如需确认安装情况，请执行 ``bin/fess-setup check``\ （在 Windows 上为 ``bin\fess-setup.bat check``）。
它会报告 OpenSearch 是否可以连接，以及是否已安装 |Fess| 所需的插件。

.. warning::

   首次登录时，|Fess| 会要求您设置新的管理员密码（8 个字符以上）。

停止 |Fess|\ （ZIP 版）
------------------------

使用 Ctrl-C 或 kill 命令等停止 fess 进程。
然后以同样的方式停止 OpenSearch（使用 ``kill`` 终止其进程，如果它在前台运行，则使用 ``Ctrl+C``）。

----

爬取配置与搜索
==============

**1. 创建爬取配置**

登录管理控制台（\http://localhost:8080/admin），然后点击左侧菜单的「爬虫」>「Web」。
点击「新建」按钮，创建网页爬取的配置信息。

请输入以下信息：

- **名称**: 爬取配置的名称（例：公司网站）
- **URL**: 爬取目标的 URL（例：https://fess.codelibs.org/zh-cn/）
- **要包含在爬网中的URL**: ``https://fess.codelibs.org/zh-cn/.*``\ （将爬取范围限制在该网站内）
- **最大访问数**: 爬取页面数的上限（初次建议设置 ``10`` 左右的小值）
- **间隔**: 爬取间隔（毫秒）（推荐默认值 ``10000`` 毫秒）

填写完成后，点击「创建」保存。

输入项分布在多个标签页中：「名称」和「URL」在「基本」，「要包含在爬网中的URL」在「包含与排除」，「最大访问数」和「间隔」在「爬取设置」。

.. warning::

   最大访问数设置过大可能会对目标网站造成过度负担。
   验证功能时，请务必从小值（10～100左右）开始。
   爬取您不管理的网站时，请遵循 robots.txt 的设置。

**2. 执行爬取**

点击左侧菜单的「系统」>「调度器」。
点击「Default Crawler」作业的「立即开始」按钮，即可立即开始爬取。

如需定时执行，选择「Default Crawler」并设置定时计划。
如果开始时间为上午 10:35，则设置为 ``35 10 * * *``\ （格式为「分 时 日 月 星期」）。
更新后，将在该时间之后开始爬取。

可以在「系统信息」>「爬网信息」中确认是否已开始。
爬取完成后，在「爬网信息」中打开会话，通过「索引大小 (Web/文件)」确认已登记的件数。

**3. 搜索**

爬取完成后，访问 \http://localhost:8080/ 并搜索 ``Fess`` 等词语，即可显示搜索结果。

后续步骤
========

首次搜索成功后，请使用您自己的数据和用户来试用 |Fess|。
使用 Docker 时，要添加下文提到的数据存储、AI 和 MCP 插件，请在 ``compose.yaml`` 的 ``FESS_PLUGINS`` 中列出它们，
全部写在一行中并以空格分隔；从管理控制台安装的插件会在容器重新创建时丢失。
如果您还使用 ``compose-openai.yaml`` 之类设置了 ``FESS_PLUGINS`` 的文件，请在该文件中列出所有插件，因为它的这一行会替换 ``compose.yaml`` 中的那一行。
单点登录插件已包含在镜像中。
使用 ZIP、RPM 或 DEB 包时，请从 **系统** → **插件** 添加插件（添加后请重启 |Fess|）。
请使用与您的 |Fess| 版本相匹配的插件版本。

按权限搜索您自己的文件服务器
----------------------------

|Fess| 通过 SMB 爬取 Windows 文件共享和 NAS 设备，并读取每个文件的访问控制列表（ACL）。
请参阅 :doc:`articles/file-server-search`\ 。

.. warning::

   新建的爬取配置在 **权限** 中填有 ``{role}guest``\ ，因此未登录的用户可以搜到它爬取的
   所有文档，包括 ACL 限制访问的文件。
   要根据文件权限限制搜索结果，请从 **权限** 中删除 ``{role}guest`` 并重新执行爬取，
   或者在 **系统** → **通用** 中启用 **需要登录**\ ，使任何人都无法在未登录的情况下搜索。

要让用户搜到他们有权读取的文件，|Fess| 还需要通过 Active Directory 或 LDAP 集成获知他们所属的组。
请参阅 :doc:`articles/guide-05`\ 。
使用 Docker 时，在 **通用** 页面中保存的设置（包括 **需要登录**\ ）会在 |Fess| 容器重新创建时丢失；
请参阅 :doc:`articles/guide-15`\ 。
要让 **需要登录** 保持启用，请在 ``fess01`` 的 ``environment`` 下添加 ``FESS_SYSTEM_LOGIN_REQUIRED=true``\ 。

连接您的数据源
--------------

数据存储插件可以从 Microsoft 365、SharePoint、Google Workspace、Slack、Confluence 和 Jira、
Box、Dropbox、Notion、Salesforce、数据库等导入内容。
请从 :doc:`articles/datastore-basics` 开始，各插件的说明请参阅 :doc:`连接器参考 <15.10/config/datastore/index>`\ 。
在默认设置下，导入的文档无需登录即可被搜索到。

设置单点登录
------------

插件使用户可以通过 Microsoft Entra ID、OpenID Connect、SAML 或 SPNEGO（Windows 集成认证）登录。
请参阅 :doc:`articles/guide-15`\ 。

试用 AI 搜索模式（实验性）
--------------------------

在 AI 搜索模式中，用户提出问题后，会得到一个附有依据文档链接的回答。
LLM 由您选择：您用 Ollama 自行运行的模型，或云服务。
问题和搜索到的文档内容会发送给该 LLM。
该模式默认处于禁用状态，并且作为实验性功能，今后可能进行不兼容的变更或被删除。
请参阅 :doc:`articles/guide-19`\ 。

从 AI 代理使用 |Fess|\ （MCP）
------------------------------

安装 ``fess-webapp-mcp`` 插件后，|Fess| 就成为一个 Model Context Protocol（MCP）服务器：
Claude Code 等 AI 代理可以搜索并读取您已建立索引的文档。
搜索结果与搜索页面一样按角色过滤，并且无需在 |Fess| 中配置 LLM。

在上述 Docker 配置中，请在 ``compose.yaml`` 的 ``fess01`` 的 ``environment`` 下添加以下一行
（如果已有 ``FESS_PLUGINS`` 行，请将该插件添加到其中）：

.. code-block:: yaml

    - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"

再次运行 ``up -d`` 命令，并等待 |Fess| 启动。
这会重新创建 |Fess| 容器，从而重置在 **通用** 页面中保存的设置：
如果您启用了 **需要登录**\ ，请按照 :doc:`articles/guide-15` 中的说明恢复，
或者在上面那一行旁边添加 ``FESS_SYSTEM_LOGIN_REQUIRED=true``\ 。
启用 **需要登录** 期间，在您将 ``/mcp`` 切换为访问令牌认证之前，它会拒绝所有请求（:doc:`articles/guide-20`）。

然后在您的代理中注册该端点。以 Claude Code 为例：

.. code-block:: bash

    claude mcp add --transport http fess http://localhost:8080/mcp

.. warning::

   默认情况下，``/mcp`` 不需要认证：任何能够访问它的人，都可以搜索和读取
   未登录用户所能看到的一切内容。Compose 文件会在所有网络接口上发布端口 8080，
   因此请仅在他人无法访问的机器上执行这些步骤，并在向他人共享 |Fess| 之前要求使用访问令牌。

有关认证、权限和其他 AI 代理，请参阅 :doc:`articles/guide-20`\ 。

了解更多
--------

- :doc:`完整文档 <documentation>` - 全面的参考指南
- :doc:`刊登文章 <articles>` - 用例和实践指南系列
- :doc:`安装指南 <15.10/install/index>` - 生产部署方式
- :doc:`管理指南 <15.10/admin/index>` - 配置与管理
- :doc:`API 参考 <15.10/api/index>` - 将搜索集成到您的应用程序中
- `讨论论坛 <https://discuss.codelibs.org/c/fessen/>`__ - 提问、分享经验
- `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - 报告缺陷、提出功能需求
- `[连载] 简单导入！ OSS全文检索服务器Fess入门（日语） <https://news.mynavi.jp/techplus/series/_ossfess/>`__
- :doc:`开发者信息 <development>`
