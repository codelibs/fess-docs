====================================
在 Windows 上安装（详细步骤）
====================================

本页面说明在 Windows 环境中安装 |Fess| 的步骤。
介绍使用 ZIP 包的安装方法。

.. note::

   |Fess| 不包含搜索引擎。需要单独准备 OpenSearch 服务器，
   下面的步骤将进行构建。

前提条件
========

- 满足 :doc:`prerequisites` 中描述的系统要求
- 已安装 Java 21
- OpenSearch 3.10.1 可用（或新安装）
- 已适当设置 Windows 环境变量 ``JAVA_HOME``

确认 Java 安装
==============

打开命令提示符或 PowerShell，使用以下命令确认 Java 版本。

命令提示符的情况::

    C:\> java -version

PowerShell 的情况::

    PS C:\> java -version

请确认显示的是 Java 21。

设置环境变量
============

1. 设置 ``JAVA_HOME`` 环境变量

   将 Java 的安装目录设置为 ``JAVA_HOME``\ 。

   例::

       JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-21.0.1.12-hotspot

2. 添加到 ``PATH`` 环境变量

   将 ``%JAVA_HOME%\bin`` 添加到 ``PATH`` 环境变量。

.. tip::

   设置环境变量的方法：

   1. 从「开始」菜单打开「设置」
   2. 点击「系统」→「关于」→「系统高级设置」
   3. 点击「环境变量」按钮
   4. 在「系统环境变量」中设置（Windows 服务无法读取用户环境变量）

步骤 1: 安装 OpenSearch
=======================

.. tip::

   |Fess| 附带的 ``bin\fess-setup`` 可以一条命令完成下面的步骤：将 OpenSearch 下载并解压到 |Fess| 目录下的 ``opensearch\`` 中，安装所需插件，并向其 ``config\opensearch.yml`` 添加 ``configsync.config_path`` 和 ``plugins.security.disabled: true``\ 。请先按照步骤 2 的说明解压 |Fess| 的 ZIP。

   ::

       > cd C:\fess-15.10.0
       > bin\fess-setup install opensearch

   ``bin\fess.in.bat`` 会找到以这种方式安装的 OpenSearch，并将指向其 ``config\dictionary`` 目录的 ``dictionary/`` 传递给 |Fess|\ ，因此只要 OpenSearch 在同一主机上运行，步骤 2 的「配置 |Fess|」就无需修改。命令会显示它添加的配置，以及 ``bin\fess.in.bat`` 能否找到该安装。在让 OpenSearch 监听 ``localhost`` 以外的地址之前，请阅读「配置 OpenSearch」中的警告。

   如果想逐步确认，或者要使用已有的 OpenSearch，请按照下面的步骤操作。
   若只需向已有的 OpenSearch 安装插件，请使用
   ``bin\fess-setup install opensearch-plugins --opensearch-home C:\opensearch-3.10.1``\ 。
   所有命令请参阅 :doc:`fess-setup`\ 。

下载 OpenSearch
---------------

1. 从 `Download OpenSearch <https://opensearch.org/downloads.html>`__ 下载 Windows 用的 ZIP 包。

2. 将下载的 ZIP 文件解压到任意目录。

   例::

       C:\opensearch-3.10.1

   .. note::

      建议选择路径中不包含日文或空格的目录。

安装 OpenSearch 插件
--------------------

以\ **管理员权限**\ 打开命令提示符，执行以下命令。

::

    C:\> cd C:\opensearch-3.10.1
    C:\opensearch-3.10.1> bin\opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
    C:\opensearch-3.10.1> bin\opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
    C:\opensearch-3.10.1> bin\opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
    C:\opensearch-3.10.1> bin\opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

.. important::

   插件版本必须与 OpenSearch 版本一致。
   在上述示例中，所有版本都指定为 3.10.1。

   |Fess| 的 4 个插件发布在 maven.codelibs.org 上，因此通过 URL 指定。 ``opensearch-plugin install`` 的 ``groupId:artifactId:version`` 形式只查找 Maven Central。

配置 OpenSearch
---------------

使用文本编辑器打开 ``config\opensearch.yml``，添加以下配置。

::

    # 配置同步路径（使用绝对路径指定）
    configsync.config_path: C:/opensearch-3.10.1/config/dictionary/

    # 禁用安全插件（仅限开发环境）
    plugins.security.disabled: true

.. warning::

   **关于安全的重要注意事项**

   ``plugins.security.disabled: true`` 仅应在开发环境或测试环境中使用。
   在生产环境中，应启用 OpenSearch 的安全插件并进行适当的认证和授权配置。
   详情请参阅 :doc:`security`。

.. note::

   在 Windows 中，路径分隔符请使用 ``/`` 而不是 ``\``\ 。
   应写为 ``C:/opensearch-3.10.1/config/dictionary/`` 而不是 ``C:\opensearch-3.10.1\config\dictionary\``\ 。

.. important::

   ``configsync.config_path`` 请指定 OpenSearch 配置目录（本例中为 ``C:/opensearch-3.10.1/config/``\ ）下的目录。
   从 OpenSearch 3.8.0 开始，如果词典文件位于配置目录之外，OpenSearch 会拒绝创建索引。
   如果指定 ``C:/opensearch-3.10.1/data/config/`` 等配置目录之外的位置，|Fess| 将无法创建索引，也无法启动。

.. tip::

   其他推荐配置::

       cluster.name: fess-cluster
       node.name: fess-node-1
       network.host: 0.0.0.0
       discovery.type: single-node

.. tip::

   OpenSearch 的堆大小通过 ``config\jvm.options`` 中的 ``-Xms`` / ``-Xmx`` 进行设置。
   建议将 ``-Xms`` 和 ``-Xmx`` 设置为相同的值，以不超过可用物理内存的一半且低于 32GB 为宜。

步骤 2: 安装 |Fess|
===================

下载 |Fess|
-----------

1. 从 `下载站点 <https://fess.codelibs.org/zh-cn/downloads.html>`__ 下载 |Fess| 的 ZIP 包（``fess-x.y.z.zip``）。Linux、macOS 和 Windows 使用同一个包。

2. 将下载的 ZIP 文件解压到任意目录。

   例::

       C:\fess-15.10.0

   .. note::

      建议选择路径中不包含日文或空格的目录。

配置 |Fess|
-----------

对于通过 ``bin\fess-setup install opensearch`` 安装到 |Fess| 目录下的 ``opensearch\`` 中、并在同一主机上运行的 OpenSearch，此处无需任何配置。否则，例如按照上面的步骤安装了 OpenSearch、OpenSearch 在其他主机上运行，或 ``opensearch\`` 中有多个通过 ``bin\fess-setup`` 安装的 OpenSearch 时，请按以下方式配置连接。

使用文本编辑器打开 ``bin\fess.in.bat``\ 。
该文件末尾附近已预先以注释状态提供了用于连接外部 OpenSearch 集群的配置。

修改前（默认状态）::

    REM External opensearch cluster
    REM set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.search_engine.http_address=http://localhost:9200
    REM set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.dictionary.path=C:/opensearch/config/dictionary

删除下面两行行首的 ``REM`` 以取消注释，并将 ``fess.dictionary.path`` 的值更改为 OpenSearch 配置同步路径。

修改后::

    REM External opensearch cluster
    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.search_engine.http_address=http://localhost:9200
    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.dictionary.path=C:/opensearch-3.10.1/config/dictionary/

.. note::

   - ``fess.dictionary.path`` 请设置与 OpenSearch 的 ``opensearch.yml`` 中指定的 ``configsync.config_path`` 相同的路径。
   - 如果 ``configsync.config_path`` 就是该 OpenSearch 的 ``config\dictionary`` 目录（\ ``bin\fess-setup`` 写入的就是这个值），那么 ``fess.dictionary.path`` 也可以改用相对路径 ``dictionary/``\ ，OpenSearch 会以自己的配置目录为基准解析它。
   - 如果 OpenSearch 在其他主机上运行，请将 ``fess.search_engine.http_address`` 中的主机名或 IP 地址更改为适当的值。
   - 路径分隔符请使用 ``/``\ 。\ |Fess| 会将该路径插入索引设置中，其中的 ``\`` 会丢失，因此用 ``\`` 书写的路径将无法找到。
   - 请勿新增 ``set FESS_JAVA_OPTS=...`` 行，而应取消注释已有的注释行并进行编辑。重复指定相同选项可能导致意外行为。

.. tip::

   |Fess| 的堆大小通过环境变量 ``FESS_HEAP_SIZE`` 设置（也可以分别指定 ``FESS_MIN_MEM`` / ``FESS_MAX_MEM``；默认值为 ``256m`` / ``1g``）。对于 Windows 服务，请在执行 ``bin\service.bat install`` 之前设置。编辑 ``fess.in.bat`` 中的默认值仅在使用 ``bin\fess.bat`` 启动时生效。

确认安装
--------

确认配置文件已正确编辑。

在命令提示符中::

    C:\> findstr "fess.search_engine.http_address" C:\fess-15.10.0\bin\fess.in.bat
    C:\> findstr "fess.dictionary.path" C:\fess-15.10.0\bin\fess.in.bat

步骤 3: 启动
============

关于启动步骤，请参阅 :doc:`run`。

注册为 Windows 服务（可选）
===========================

通过将 |Fess| 注册为 Windows 服务，可以设置为系统启动时自动启动。

|Fess| 内置了用于注册 Windows 服务的 ``bin\service.bat``\ 。
该脚本使用 Apache Commons Daemon (procrun)，无需另行准备 NSSM 等第三方工具。

.. note::

   在运行 ``service.bat`` 之前，请确认环境变量 ``JAVA_HOME`` 已正确设置。

注册 |Fess| 服务
----------------

以\ **管理员权限**\ 打开命令提示符，执行以下命令。

1. 注册服务::

       C:\> cd C:\fess-15.10.0
       C:\fess-15.10.0> bin\service.bat install

   默认情况下，64 位环境下服务 ID 为 ``fess-service-x64``，32 位环境下为 ``fess-service-x86``。
   如需显式指定服务 ID，请以 ``bin\service.bat install <服务ID>`` 的形式通过参数指定。

2. 启动和停止服务::

       C:\fess-15.10.0> bin\service.bat start
       C:\fess-15.10.0> bin\service.bat stop

3. 确认和更改服务配置（GUI）::

       C:\fess-15.10.0> bin\service.bat manager

4. 删除服务::

       C:\fess-15.10.0> bin\service.bat remove

.. note::

   - ``service.bat`` 在注册服务时读取 ``bin\fess.in.bat``，因此在「配置 |Fess|」中设置的外部 OpenSearch 连接配置也会反映到服务中。如果在注册后更改了这些设置，请先 ``remove`` 再重新 ``install`` 服务。
   - ``-Dfess.port`` 等部分选项以 ``service.bat`` 中 ``FESS_PARAMS`` 的值为准（请参阅 :doc:`run`）。
   - ``PLAYWRIGHT_NODEJS_PATH`` 等环境变量不会传递给服务，请将其设置为系统环境变量。
   - 默认启动类型为「手动」。要在系统启动时自动启动，请在注册服务前将环境变量 ``FESS_START_TYPE`` 设置为 ``auto``，或在注册后通过服务管理工具（``services.msc``）将启动类型更改为「自动」。
   - ``service.bat`` 仅能注册 |Fess| 服务。如需将 OpenSearch 注册为服务，请参阅 OpenSearch 提供的相关说明。

防火墙设置
==========

在 Windows Defender 防火墙中开放必要的端口。

1. 打开「控制面板」→「Windows Defender 防火墙」→「高级设置」

2. 在「入站规则」中创建新规则

   - 规则类型: 端口
   - 协议和端口: TCP、8080
   - 操作: 允许连接
   - 名称: |Fess| Web Interface

或者，在 PowerShell 中执行::

    PS C:\> New-NetFirewallRule -DisplayName "Fess Web Interface" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow

故障排除
========

端口号冲突
----------

如果端口 8080 或 9200 已被使用，可以使用以下命令确认::

    C:\> netstat -ano | findstr :8080
    C:\> netstat -ano | findstr :9200

请更改使用中的端口号或停止冲突的进程。

路径长度限制
------------

Windows 对路径长度有限制。建议安装到尽可能短的路径。

例::

    C:\opensearch  (推荐)
    C:\Program Files\opensearch-3.10.1  (不推荐 - 路径过长)

Java 未被识别
-------------

如果 ``java -version`` 命令显示错误：

1. 确认 ``JAVA_HOME`` 环境变量是否正确设置
2. 确认 ``PATH`` 环境变量中是否包含 ``%JAVA_HOME%\bin``
3. 重启命令提示符以反映设置

下一步
======

安装完成后，请参阅以下文档：

- :doc:`run` - |Fess| 的启动和初始设置
- :doc:`security` - 生产环境的安全配置
- :doc:`troubleshooting` - 故障排除

常见问题
========

Q: 推荐在 Windows Server 上运行吗？
------------------------------------

A: 可以在 Windows Server 上运行。
在 Windows Server 上运行时，请注册为 Windows 服务并设置适当的监控。

Q: 64 位版和 32 位版有什么区别？
----------------------------------

A: |Fess| 和 OpenSearch 仅支持 64 位版。
无法在 32 位版的 Windows 上运行。

Q: 路径包含日文时的处理方法？
------------------------------

A: 请尽可能安装到不包含日文或空格的路径。
如果必须使用日文路径，需要在配置文件中适当转义路径。
