====================
选择安装方法
====================

本页面说明 |Fess| 安装方法的概述。
请根据您的环境选择适当的安装方法。

.. note::

   |Fess| 不包含搜索引擎。以下任何一种安装方式都需要单独的
   OpenSearch 服务器。

确认前提条件
============

开始安装之前，请确认系统要求。

详情请参阅 :doc:`prerequisites`。

安装方法对比
====================

|Fess| 可以通过以下方法安装。请根据您的环境和用途进行选择。

.. list-table::
   :header-rows: 1
   :widths: 15 25 30 30

   * - 方法
     - 目标操作系统
     - 推荐用途
     - 详细文档
   * - Docker
     - Linux, Windows, macOS
     - 开发・评估环境、快速设置
     - :doc:`install-docker`
   * - ZIP
     - Linux, macOS
     - 需要定制化的环境
     - :doc:`install-linux`
   * - RPM
     - RHEL, CentOS, Fedora
     - 生产环境（基于 RPM）
     - :doc:`install-linux`
   * - DEB
     - Debian, Ubuntu
     - 生产环境（基于 DEB）
     - :doc:`install-linux`
   * - ZIP
     - Windows
     - Windows 环境的开发・生产
     - :doc:`install-windows`

各安装方法的特点
======================

Docker 版
--------

**优点:**

- 设置最快速
- 无需管理依赖关系
- 最适合开发环境的构建
- 容器启动・停止简便

**缺点:**

- 需要 Docker 知识

**推荐环境:** 开发环境、评估环境、POC、生产环境

详情: :doc:`install-docker`

Linux 包版 (ZIP/RPM/DEB)
---------------------------------

**优点:**

- 原生环境的高性能
- 可作为系统服务管理（RPM/DEB）
- 可进行细致的定制化

**缺点:**

- 需要另行安装 Java 并配置 OpenSearch（ZIP 版在 Linux / Windows 上可以使用 ``bin/fess-setup install opensearch``）
- 配置较为繁琐

**推荐环境:** 生产环境（推荐使用可作为系统服务管理的 RPM/DEB）、需要定制化的环境

详情: :doc:`install-linux`

Windows 版 (ZIP)
---------------

**优点:**

- 在 Windows 原生环境中运行
- 无需安装程序

**缺点:**

- 需要另行安装 Java 并配置 OpenSearch（ZIP 版在 Linux / Windows 上可以使用 ``bin/fess-setup install opensearch``）
- 配置较为繁琐

**推荐环境:** Windows 环境的开发・评估、Windows Server 的生产运维

详情: :doc:`install-windows`

安装的基本流程
========================

所有安装方法的基本流程相同。

1. **确认系统要求**

   参阅 :doc:`prerequisites`，确认满足系统要求。

2. **下载软件**

   从 `下载站点 <https://fess.codelibs.org/zh-cn/downloads.html>`__ 下载 |Fess|\ 。

   Docker 版的情况下，获取 Docker Compose 文件。

3. **设置 OpenSearch**

   Docker 版以外的情况下，需要单独设置 OpenSearch。

   - 安装 OpenSearch 3.10.1
   - 安装必需插件
   - 编辑配置文件

4. **设置** |Fess|

   - 安装 |Fess|
   - 编辑配置文件（OpenSearch 的连接信息等）

5. **启动和确认**

   - 启动服务
   - 在浏览器中访问并确认运行

   详情请参阅 :doc:`run`。

必需组件
==================

运行 |Fess| 需要以下组件。

|Fess| 本体
-----------

全文搜索系统的主体。提供 Web 界面、爬虫、索引器等功能。

OpenSearch
----------

使用 OpenSearch 作为搜索引擎。

- **支持版本**: OpenSearch 3.10.1
- **必需插件**:

  - opensearch-analysis-fess
  - opensearch-analysis-extension
  - opensearch-minhash
  - opensearch-configsync
  - analysis-nori
  - analysis-smartcn

.. note::

   ``analysis-nori`` 和 ``analysis-smartcn`` 是 OpenSearch 的官方插件， ``opensearch-analysis-fess`` 用它们进行韩语和中文的按语言分析。没有它们时， ``opensearch-analysis-fess`` 的韩语和中文分词器不会输出词（返回空的分词器），韩语、中文的按语言分析将无法得到词。日语不受影响。 |Fess| 的 Docker 版所使用的 OpenSearch 镜像（ ``ghcr.io/codelibs/fess-opensearch`` ）从 3.10.1 开始包含这两个插件。对于非 Docker 环境（ZIP 版、RPM / DEB 版）以及 3.10.1 之前的镜像，请在 OpenSearch 目录中执行 ``bin/opensearch-plugin install analysis-nori`` 和 ``bin/opensearch-plugin install analysis-smartcn`` 进行安装。 ``bin/fess-setup install opensearch`` 安装的插件只有 |Fess| 专用的 4 个。

.. important::

   OpenSearch 的版本与插件的版本必须一致。
   版本不一致可能导致启动错误或意外行为。

``bin/fess-setup install opensearch`` 会在 Linux 和 Windows 上连同 |Fess| 专用的 4 个插件（不含 ``analysis-nori`` 和 ``analysis-smartcn``\ ）一起准备 OpenSearch。详情请参阅 :doc:`install-linux`\ （其中也包括必须用其他方式安装 OpenSearch 的 macOS），所有命令请参阅 :doc:`fess-setup`\ 。

.. note::

   如果使用的 OpenSearch 无法安装这些插件（例如托管服务），请将 ``search_engine.type`` 指定为 ``vanilla`` （\ |Fess| 15.9 及更高版本）。此时词典管理等部分功能不可用。详情请参阅 :doc:`../config/search-engine-type` 。

Java (Docker 版除外)
-------------------

ZIP/RPM/DEB 版需要 Java 21。

- 推荐: `Eclipse Temurin <https://adoptium.net/temurin>`__
- 也可使用 OpenJDK 21

.. note::

   Docker 版的情况下，Java 已包含在 Docker 镜像中，无需单独安装。

下一步
==========

确认系统要求后，请选择适当的安装方法。

1. :doc:`prerequisites` - 确认系统要求
2. 选择安装方法:

   - :doc:`install-docker` - 使用 Docker 安装
   - :doc:`install-linux` - 在 Linux 上安装
   - :doc:`install-windows` - 在 Windows 上安装

3. :doc:`run` - |Fess| 的启动和初始设置
4. :doc:`security` - 安全配置（生产环境）

常见问题
==========

Q: OpenSearch 是必需的吗？
--------------------------

A: 是的，是必需的。\ |Fess| 使用 OpenSearch 作为搜索引擎。
Docker 版会自动设置。使用 ZIP 版时，在 Linux 和 Windows 上可以通过 ``bin/fess-setup install opensearch`` 进行设置。其他情况需要手动安装。

Q: 可以从旧版本升级吗？
----------------------------------------------

A: 可以。详情请参阅 :doc:`upgrade`。

Q: 可以使用多个服务器构成吗？
---------------------------------

A: 可以。|Fess| 和 OpenSearch 可以在不同的服务器上运行。
此外，通过将 OpenSearch 配置为集群，可以提高可用性和性能。

下载
==========

|Fess| 及相关组件可从以下位置下载：

- |Fess|: `下载站点 <https://fess.codelibs.org/zh-cn/downloads.html>`__
- **OpenSearch**: `Download OpenSearch <https://opensearch.org/downloads.html>`__
- **Java (Adoptium)**: `Adoptium <https://adoptium.net/>`__
- **Docker**: `Get Docker <https://docs.docker.com/get-docker/>`__

版本信息
============

本文档适用于以下版本：

- |Fess|: 15.10.0
- **OpenSearch**: 3.10.1
- **Java**: 21
- **Docker**: 20.10 或更高版本
- **Docker Compose**: 2.0 或更高版本

关于旧版本的文档，请参阅各版本的文档。
