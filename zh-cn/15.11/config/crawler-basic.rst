========================================
爬虫配置：Web、文件服务器与数据库爬取
========================================

概述
====

|Fess| 的爬虫会从网站或文件系统等自动收集内容，并注册到搜索索引中。
借助Web爬虫实现的网站搜索、文件爬虫实现的文件服务器搜索，以及数据存储爬虫实现的数据库等多种数据源搜索，您可以用一个 |Fess| 构建跨数据源的全文搜索。
本指南介绍爬虫的基本概念和配置方法。

有关数据库等其他数据源的爬取，请参阅 :doc:`datastore/ds-database` 和 :doc:`datastore/ds-overview`。如需通过混合（关键词 + 语义）搜索提升跨爬取内容的相关性，请参阅 :doc:`rank-fusion`。

爬虫的基本概念
====================

什么是爬虫
--------------

爬虫（Crawler）是以指定的URL或文件路径为起点，自动收集内容并追踪链接的程序。

|Fess| 的爬虫具有以下特点：

- **支持多种协议**：HTTP/HTTPS、文件系统、SMB、FTP等
- **计划执行**：定期自动爬取
- **增量爬取**：仅更新变更的内容
- **并行处理**：同时爬取多个URL
- **遵守 robots 协议**：遵守 robots.txt

爬虫类型
----------------

|Fess| 根据目标提供以下爬虫类型。

.. list-table:: 爬虫类型
   :header-rows: 1
   :widths: 20 40 40

   * - 类型
     - 目标
     - 用途
   * - **Web爬虫**
     - 网站（HTTP/HTTPS）
     - 公开网站、内网网站
   * - **文件爬虫**
     - 文件系统、SMB、FTP
     - 文件服务器、共享文件夹
   * - **数据存储爬虫**
     - 数据库
     - RDB、CSV、JSON等数据源

创建爬取配置
==================

添加基本爬取配置
--------------------------

1. **访问管理界面**

   在浏览器中访问 ``http://localhost:8080/admin`` 并以管理员身份登录。

2. **打开爬虫配置页面**

   从左侧菜单选择“爬虫”→“Web”或“文件系统”。

3. **创建新配置**

   点击“新建”按钮。

4. **输入基本信息**

   - **名称**：爬取配置的标识名称（例：公司Wiki）
   - **URL**：爬取起始URL（例： ``https://wiki.example.com/``）
   - **间隔**：每个URL的访问间隔（毫秒）（例：10000）
   - **线程数**：并行爬取数（例：5）
   - **深度**：追踪链接的层级深度（例：3）

5. **保存**

   点击“创建”按钮保存配置。

Web爬虫配置示例
---------------------

公司内网网站爬取
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    名称: 公司门户
    URL: http://intranet.example.com/
    爬取间隔: 每天1次
    线程数: 10
    深度: 空白(无限制)
    最大访问数: 10000

公开网站爬取
~~~~~~~~~~~~~~~~~~~~~~~

::

    名称: 产品网站
    URL: https://www.example.com/products/
    爬取间隔: 每周1次
    线程数: 5
    深度: 5
    最大访问数: 1000

文件爬虫配置示例
--------------------------

本地文件系统
~~~~~~~~~~~~~~~~~~~~~~~~

::

    名称: 文档文件夹
    URL: file:///home/share/documents/
    爬取间隔: 每天1次
    线程数: 3
    深度: 空白(无限制)

SMB/CIFS（Windows文件共享）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    名称: 文件服务器
    URL: smb://fileserver.example.com/share/
    爬取间隔: 每天1次
    线程数: 5
    深度: 空白(无限制)

.. note::
   对于要求 SMB3 加密的服务器，请参阅 :ref:`crawler-smb-encryption`\ 。

认证信息配置
--------------

访问需要认证的网站或文件服务器时，需要配置认证信息。

1. 在管理界面选择“爬虫”→“Web认证”（文件服务器则选择“文件认证”）
2. 点击“新建”
3. 输入认证信息：

   ::

       主机名: wiki.example.com
       端口: 443
       方案: Basic
       用户名: crawler_user
       密码: ********

   .. note::
      “方案”从 Basic / Digest / NTLM / Form 中选择。
      此外，请务必在“Web配置”（文件认证时为“文件爬网配置”）中选择目标爬取配置。
      认证信息与爬取配置绑定使用。

4. 点击“创建”

执行爬取
==============

手动执行
--------

如需立即执行已配置的爬取，请从“调度器”菜单启动爬取作业。

1. 打开“调度器”菜单
2. 选择“Default Crawler”作业
3. 点击“立即开始”按钮
4. 确认作业执行状态

.. note::
   爬取配置（Web/文件系统）的列表页面没有单独的“启动”按钮。
   爬取以调度器作业为单位执行。
   “Default Crawler”作业会针对所有已启用的爬取配置执行。

.. note::
   在一次作业执行中，Web 和文件系统的爬取配置会逐个启动，每次间隔 5 秒；数据存储的爬取配置也会与之分开，以相同方式逐个启动。可同时运行的配置数量在 [系统 > 通用] 的“同时爬虫设置”中指定（默认：5），分别适用于 Web 与文件系统合计，以及数据存储。在达到该数量期间，会等待运行中的配置结束后再启动下一个配置。配置较多时，所有配置都开始运行需要一些时间。

.. note::
   一次作业执行加载的爬取配置，在 Web、文件系统和数据存储中各自从排序（通常为按名称）的开头起最多 100 个（ ``page.web.config.max.fetch.size`` 、 ``page.file.config.max.fetch.size`` 、 ``page.data.config.max.fetch.size`` 的默认值）。
   这些值不是每页的条数，而是加载的配置总数的上限。
   当配置数量达到上限时，超出的配置不会被爬取，并且爬取日志 ``fess-crawler.log`` 中会输出一行 WARN（每个爬取进程中每个键输出一次）。由于在加载的配置数量与上限相同时就会输出，因此配置正好为 100 个时也会输出。输出示例： ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.``
   如果要创建超过 100 个配置，请在 ``fess_config.properties`` 中增大这些值（修改后需要重启 |Fess|\ ）。

计划执行
----------------

定期执行爬取：

1. 打开“调度器”菜单
2. 选择“Default Crawler”作业
3. 设置计划表达式（Cron格式）

   ::

       # 每天凌晨2点执行
       0 2 * * *

       # 每小时0分执行
       0 * * * *

       # 周一至周五下午6点执行
       0 18 * * 1-5

4. 点击“更新”

.. note::
   |Fess| 的调度器使用 cron4j 格式的计划表达式。
   字段为“分 时 日 月 星期”共5个字段，不使用 Quartz 那样的秒字段或 ``?``\ 。
   星期以 ``0`` （周日） 到 ``6`` （周六） 表示。

确认爬取状态
------------------

确认正在执行的爬取状态：

1. 打开“调度器”菜单
2. 确认正在执行的作业
3. 在日志中确认详细信息：

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      以上路径适用于RPM/DEB软件包安装。对于ZIP部署，日志位于 ``logs/`` 目录下。

基本配置项
================

爬取目标限制
------------------

URL模式限制
~~~~~~~~~~~~~~~~~~~~~

可以将特定的URL模式作为爬取目标，或将其排除。

**包含的URL模式（正则表达式）：**

::

    # 仅爬取 /docs/ 下的内容
    https://example\.com/docs/.*

**排除的URL模式（正则表达式）：**

::

    # 排除特定目录
    .*/admin/.*
    .*/private/.*

    # 排除特定文件扩展名
    .*\.(jpg|png|gif|css|js)$

深度限制
~~~~~~~~~~

限制追踪链接的层级深度：

- **0**：仅起始URL
- **1**：起始URL及其链接页面
- **空白（未设置）**：无限制（追踪所有链接）

.. note::
   管理界面的“深度”字段只能输入 ``0`` 以上的整数。
   如需无限制，请将字段留空（内部视为 ``-1``，表示无限制）。

最大访问数
~~~~~~~~~~~~~~

爬取页面数的上限：

::

    最大访问数: 1000

爬取到1000个页面后停止。将字段留空则表示无限制（无上限）。

并行爬取数（线程数）
--------------------------

指定同时爬取的URL数量。

.. list-table:: 推荐线程数
   :header-rows: 1
   :widths: 40 30 30

   * - 环境
     - 推荐值
     - 说明
   * - 小规模网站（～1万页）
     - 3～5
     - 降低目标服务器负载
   * - 中规模网站（1万～10万页）
     - 5～10
     - 平衡配置
   * - 大规模网站（10万页以上）
     - 10～20
     - 需要快速爬取
   * - 文件服务器
     - 3～5
     - 考虑文件I/O负载

.. warning::
   线程数过多会对爬取目标服务器造成过大负载。
   请设置适当的值。

.. note::
   新建时的默认线程数为：Web爬虫 ``1``、文件爬虫 ``5``\ 。
   请求间隔（间隔）的默认值为：Web爬虫 ``10000`` 毫秒、文件爬虫 ``1000`` 毫秒。

   每个线程在处理完一个 URL 后都会等待间隔所设定的时间。因此，在 Web 爬虫的默认值（1 个线程、10000 毫秒）下，每小时最多只能处理约 360 个 URL。爬取数千页以上的站点时，请在考虑目标服务器负载的前提下，增加线程数或缩短间隔。

爬取间隔
------------

指定爬取执行频率。

::

    # 时间指定
    爬取间隔: 3600000  # 毫秒(1小时)

    # 或在调度器中设置
    0 2 * * *  # 每天凌晨2点

爬取顺序
--------

在爬取配置的配置参数中指定 ``config.crawl.order``，可以更改从队列中取出 URL 的顺序。值为以下组件名称之一。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 值
     - 取出顺序
   * - ``sequentialUrlQueueOrder``
     - 权重降序，然后按发现顺序（默认）
   * - ``randomUrlQueueOrder``
     - 随机（种子按会话固定）
   * - ``depthFirstUrlQueueOrder``
     - 最深的 URL 优先
   * - ``newestFirstUrlQueueOrder``
     - 最近发现的 URL 优先
   * - ``weightFirstUrlQueueOrder``
     - 仅按权重降序，同分时交由搜索引擎决定

默认情况下权重是统一的，除非安装了自定义的 ``UrlQueueWeigher``，因此所有条目都同分，
``sequentialUrlQueueOrder`` 实际上按发现顺序排序。由于权重是它的第一排序键，安装 weigher 后，即使不设置 ``config.crawl.order`` 取出顺序也会改变。``weightFirstUrlQueueOrder`` 的差别仅在于同分条目的处理：当队列中积压了大量已加权的 URL、且希望只由权重决定下一个爬取对象时选用它。

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder`` 并非严格的深度优先搜索。爬虫会批量取出 URL 并处理完毕后再取下一批，因此处理过程中发现的更深的 URL 会推迟到下一批。如果整个队列都能装进一批，那么无论选择哪种顺序，爬取都会按层级逐层进行。

指定无法解析的组件名称时会记录警告日志，并使用默认顺序。

.. note::
   早期版本的 ``config.crawl.order=sequential`` 和 ``config.crawl.order=random`` 值仍然有效。

URL 不区分大小写
------------------

有些服务器会对仅大小写不同的 URL（如 ``/Docs/Index.html`` 和 ``/docs/index.html``\ ）返回同一个页面。默认情况下，|Fess| 将它们视为不同的 URL，并分别作为独立的文档建立索引。

从 15.11 开始，在 Web 爬取配置或文件爬取配置的“配置参数”中指定以下内容，即可将它们视为同一个 URL：

::

    config.url.ignore.case=true

默认值为 ``false``\ 。设为 ``true`` 后，|Fess| 会将加入爬取队列的所有 URL（起始 URL（路径）、页面中的链接、目录的子项、重定向目标）的协议、主机和路径转换为小写。仅大小写不同的 URL 会合并为一个 URL，因而成为一个文档。用户信息、查询字符串和片段保持原样。此外，该爬取配置也会在不区分大小写的情况下匹配 robots.txt 的 ``Allow:`` 和 ``Disallow:``\ 。

.. warning::
   仅对不区分 URL 大小写的服务器（如 Windows 文件共享或 IIS）启用。在区分大小写的服务器上，转换为小写后的 URL 可能不存在，导致无法获取。

请注意以下几点：

- URL 过滤器（包含/排除的 URL）、路径映射、标签的正则表达式以及 ``url`` 字段接收的都是转换为小写后的 URL。请用小写编写模式。
- 百分号编码的非 ASCII 字符不会转换。``s3:`` 和 ``gcs:`` 的 URL 因对象键区分大小写而不会转换。
- 已以大小写混合的 URL 建立索引的文档不会被转换。请在管理界面的搜索界面（系统信息 > 搜索）中删除后重新爬取。
- 数据存储爬取不在此范围内。如需转换数据存储爬取的 ``url``\ ，请使用数据存储配置中的脚本。

文件大小配置
====================

可以设置爬取文件大小的上限。

获取文件大小上限
----------------------------

在爬虫配置的“配置参数”中添加：

::

    client.maxContentLength=10485760

获取不超过 10MB 的文件内容。默认无限制，但下一节的上限同样适用。

.. note::
   爬取大型文件时，请同时调整内存配置。
   详情请参阅 :doc:`setup-memory`。

索引文件大小上限
------------------------------------

可以为每种文件类型设置索引大小上限。

**默认值：**

- HTML文件：2.5MB
- 其他文件：10MB

要更改这些值，请在 ``fess_config.properties`` 中设置以下键。两者默认留空，此时使用 ``app/WEB-INF/classes/crawler/contentlength.xml`` 中的值，因此无需编辑该文件。

- ``crawler.document.max.content.length``：文件或页面的最大大小（字节；留空表示 10485760）。有单独条目的 MIME 类型，例如 ``text/html`` （2621440），仍使用其条目。
- ``crawler.document.max.content.length.mimetypes``：按 MIME 类型设置的最大大小（字节），每行一个 ``mimetype=bytes``。它们优先于 ``contentlength.xml`` 中的条目。

**自定义示例（整体 20MB，HTML 5MB，PDF 50MB）：**

::

    crawler.document.max.content.length=20971520
    crawler.document.max.content.length.mimetypes=\
    text/html=5242880\n\
    application/pdf=52428800

.. note::
   读取这两个键的是 ``org.codelibs.fess.crawler.helper.FessContentLengthHelper`` 类，|Fess| 的 ``contentlength.xml`` 将它指定给 ``contentLengthHelper``。如果使用指定了 ``ContentLengthHelper`` 的自定义副本，这两个键会被忽略。

.. warning::
   增加处理文件大小时，也需要增加爬虫的内存配置。

.. note::
   如果从文档中提取的文本超过约 37MB（例如非常大的 Excel 文件），默认上限会截断文本或跳过该文档。
   提高上限的方法请参见 `提高超大提取文本的上限`_ 。该设置是 OpenSearch 的 JVM 系统属性，而不是 ``opensearch.yml`` 的设置。

超过最大大小的文件
------------------

网页爬取和文件爬取会将超过最大大小的文件或页面在不含内容的情况下连同其权限编入索引，因此可以按名称搜索到它。爬虫日志中会输出警告（ ``The content is over the maximum length`` ），并且不记录失败 URL。如果希望将此类文件记录为失败 URL 且不编入索引，请在 ``fess_config.properties`` 中设置以下键：

::

    crawler.ignore.max.content.length.exception=false

- 超过最大大小的站点地图，无论该键取何值都视为失败。数据存储爬取不使用此键。
- 不含内容编入索引的文档，在文件发生变化之前不会被重新读取。提高上限后，请在禁用“通用”页面的“检查上次修改时间”的情况下爬取一次。

提高超大提取文本的上限
======================

概述
----

OpenSearch 无法读取 JSON 文档中超过 50,000,000 个字符的字符串。
爬虫会将文档提取的文本作为 base64 字符串（大小为 UTF-8 文本的 4/3 倍）保存到爬取数据索引中，因此提取文本达到约 37MB 以上（例如非常大的 Excel 文件）时就会触及该上限。
多字节文本在 UTF-8 中每个字符占 3 个字节，因此用更少的字符数就会触及上限。

默认情况下，|Fess| 在上限范围内工作：

- Tika 提取器（Office 文档、压缩包和文本）将提取的文本在 UTF-8 的 36,000,000 字节处截断（ ``crawler.document.tika.max.text.bytes`` ）。截断点之前的文本会被索引，并记录警告日志。
- 网页爬取和文件爬取不保存超过 37,000,000 字节的爬取数据（ ``crawler.data.max.bytes`` ）。会记录警告日志，该文档不会被索引。
- 如果已经保存了 OpenSearch 无法读取的爬取数据，索引更新处理会在记录警告后将其删除，避免一个文档使爬取停滞。

提高上限
--------

要索引更大的文本，请同时提高以下四项设置。示例将上限设置为 100MB（104857600）。

1. **OpenSearch**：将以下行添加到 OpenSearch 的 ``config/jvm.options`` （或环境变量 ``OPENSEARCH_JAVA_OPTS`` ，容器环境中例如 compose 文件），并重启所有 OpenSearch 节点。这是 JVM 系统属性，写入 ``opensearch.yml`` 会导致 OpenSearch 因 ``unknown setting`` 错误而无法启动。

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **爬虫进程**：爬虫也会回读数据，因此请将相同的选项添加到 ``fess_config.properties`` 的 ``jvm.crawler.options`` 中（参见 :doc:`setup-memory` ）。保留该值中的其他默认选项，并同时提高 ``-Xmx`` 。

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``crawler.data.max.bytes``：在 ``fess_config.properties`` 中设置。

   ::

       crawler.data.max.bytes=74000000

4. ``crawler.document.tika.max.text.bytes``：同样在 ``fess_config.properties`` 中设置。例如，非常大的 Excel 文件还可能被判定为 zip 炸弹（文本超过 10,000,000 个字符，且超过文件字节大小的 2 倍，参见 :doc:`crawler-advanced` ），此时只有其文本的前 1,000,000 个字符会被索引。因此请同时提高 ``crawler.document.tika.max.compression.ratio`` （默认为 ``2``）。

   ::

       crawler.document.tika.max.text.bytes=72000000
       crawler.document.tika.max.compression.ratio=100

取值方法
--------

base64 会将 n 字节变为 4 * ceil(n / 3) 个字符，因此请保持以下大小关系：

``crawler.document.tika.max.text.bytes`` < ``crawler.data.max.bytes`` <= （ ``opensearch.xcontent.string.length.max`` 的值） * 3/4

在 100MB 的示例中，104857600 * 3/4 = 78,643,200，因此将 ``crawler.data.max.bytes`` 设为 74,000,000、 ``crawler.document.tika.max.text.bytes`` 设为 72,000,000，即可为元数据留出余量。
``opensearch.xcontent.string.length.max`` 的值是不超过 2,147,483,647 的整数。

.. warning::
   OpenSearch 每次解析此类文档时都会在内存中保留与上限同样大小的字符串，爬虫也是如此，因此请同时增大 OpenSearch 和爬虫的堆内存。
   索引文档时也适用同样的上限，因此被索引的提取文本也必须在该范围内。
   要爬取的文件大小上限是另一项设置（参见 `索引文件大小上限`_ ）。

单词长度限制
==============

概述
----

仅由字母和数字组成的长字符串或连续符号会导致索引大小增加和性能下降。
因此，\ |Fess| 默认设置了以下限制：

- **连续字母和数字**：最多20个字符
- **连续符号**：最多10个字符

配置方法
--------

编辑 ``fess_config.properties``\ 。

**默认配置：**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**示例：放宽限制**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   超过上限的半角字母和数字连续串，只有从开头到上限字符数的部分会被索引。因此，在默认值 ``20`` 下，例如以完整的 34 个字符的单词进行搜索，可能无法命中。如需以完整形式搜索长字母数字字符串（例：序列号、令牌、长复合词、长类名等），请增大此值并重新爬取。但索引大小会增加。

代理服务器配置
==============

概述
----

从内网爬取外部网站时，可能会被防火墙阻止。
这种情况下需要通过代理服务器进行爬取。

配置方法
--------

在管理界面的爬取配置中，在“配置参数”中添加以下内容。

**基本代理配置：**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**需要认证的代理：**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**SOCKS5 代理（15.10 及以后）：**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- 请同时指定 ``client.socksProxyHost`` 和 ``client.socksProxyPort``。只指定其中一个时，爬虫不使用代理而直接连接。
- SOCKS 代理不使用认证。
- 站点的主机名由爬虫自行解析，向代理传递的是 IP 地址，因此只有代理一侧才能解析的主机名会连接失败。
- 该设置适用于默认的 HTTP 客户端（HttpClient 5）。15.9 及更早版本会忽略这些键并直接连接。

**从代理服务器排除特定主机：**

从代理排除的主机不在爬取配置的配置参数中设置，而是通过JVM系统属性配置。
在 Linux / macOS 上，请在 ``fess.in.sh`` 等文件中设置环境变量 ``FESS_NON_PROXY_HOSTS``\ 。

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

在 Windows 上，请在 ``bin\fess.in.bat`` 的末尾添加下面这一行。由于值中包含 ``|``，需要用引号括起来。

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|127.0.0.1|*.example.com"

如果将 |Fess| 作为 Windows 服务运行，修改后请执行 ``bin\service.bat remove`` 和 ``bin\service.bat install`` 重新注册服务。

所有爬取配置共用的代理配置
--------------------------

可以在 ``fess_config.properties`` 中设置适用于所有爬取配置的公共代理。
当各爬取配置未单独指定代理时，此设置生效。

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

此设置适用于爬虫所有爬取配置（若爬取配置侧指定了 ``client.proxyHost`` / ``client.proxyPort``，则以爬取配置的值优先）。

系统全局（JVM）代理配置
--------------------------

如需让 |Fess| 的所有HTTP通信（不限于爬虫，还包括 SSO、LLM集成等）都通过代理，请在 ``fess.in.sh`` （Linux/Mac）或 ``fess.in.bat`` （Windows） 中设置环境变量。
这些环境变量会被转换为JVM系统属性（``-Dhttp.proxyHost`` 等）。

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

在 Windows 上，请使用 ``set`` 代替 ``export``。如果写在启动脚本中，请添加在设置代理的部分之前。

.. code-block:: bat

    set FESS_PROXY_HOST=proxy.example.com
    set FESS_PROXY_PORT=8080

关于在 Windows 上指定从代理排除的主机的方法，请参阅上文的“从代理服务器排除特定主机”。

.. note::
   ``FESS_PROXY_HOST`` / ``FESS_PROXY_PORT`` 同时适用于HTTP和HTTPS。
   Shell的 ``http_proxy`` / ``https_proxy`` / ``no_proxy`` 环境变量不会被JVM读取，设置这些变量不会生效。

robots.txt 配置
=================

概述
----

robots.txt 是向爬虫指示是否允许爬取的文件。
|Fess| 默认遵守 robots.txt。除 ``Allow:`` 和 ``Disallow:`` 规则外，它还会遵守 ``Crawl-delay`` 行，从 15.10 起还会遵守 ``Request-rate`` 行和 ``Visit-time`` 行（请参阅 :doc:`rate-limiting` ）。

配置方法
--------

忽略 robots.txt 时，请编辑 ``fess_config.properties``\ 。

::

    crawler.ignore.robots.txt=true

此属性的默认值为 ``false``，\ |Fess| 遵守 robots.txt。
设置为 ``true`` 则忽略 robots.txt。

.. warning::
   爬取外部网站时，请遵守 robots.txt。
   忽略可能会对服务器造成过大负载或违反使用条款。

robots 元标签与 X-Robots-Tag 响应头
-----------------------------------

|Fess| 也遵守页面的 robots 指令，即 HTML 页面的 robots 元标签（ ``<meta name="robots" content="noindex">`` ）或 ``X-Robots-Tag`` 响应头中指定的指令：

- ``noindex``\ ：不索引该文档。
- ``nofollow``\ ：不跟踪页面中的链接。
- ``none``\ ：等同于同时指定 ``noindex`` 和 ``nofollow``\ 。

对于 HTML 页面，元标签和响应头都会读取。PDF、Office 文件等非 HTML 文档没有元标签，从 15.10 起，如果其 ``X-Robots-Tag`` 响应头中有 ``noindex`` 或 ``none``\ ，则不索引该文档。

值按指令逐个读取：

- 指令之间用逗号分隔，例如 ``noindex, nofollow``\ 。每个指令作为整体比较，不区分大小写，也忽略前后的空白。因此 ``max-image-preview:none`` 或 ``unavailable_after: ...`` 这类带值的指令不会被视为 ``none`` 或 ``noindex``\ 。
- 以名称加冒号开头的值（例如 ``googlebot: noindex``\ ）被视为针对特定爬虫的规则，整个值都会被忽略。以 |Fess| 的名称指定的规则也不会被读取，请不加名称直接书写指令。
- 对于 HTML 页面，仅用空白分隔的指令（ ``noindex nofollow`` ）也会被读取。

在页面要求不被索引之前已经索引的文档，不会因爬取而被删除。若要将其从搜索结果中移除，请在搜索列表（管理界面）中删除。

如需忽略 robots 元标签和 ``X-Robots-Tag`` 响应头，请在 ``fess_config.properties`` 中设置以下属性（默认值为 ``false``\ ）：

::

    crawler.ignore.robots.tags=true

如只需在某个爬取配置中忽略，请在该配置的“配置参数”中添加 ``config.ignore.robots.tags=true``\ 。该值优先于属性，因此即使属性为 ``true``\ ，指定了 ``config.ignore.robots.tags=false`` 的爬取配置也会遵守这些指令。

User-Agent 配置
=================

可以更改爬虫的User-Agent。

Web爬虫的情况
----------------

Web爬虫有专用的“用户代理”字段。
请在爬取配置的编辑页面的“用户代理”字段中输入值。

::

    用户代理: MyCompanyCrawler/1.0

.. note::
   在Web爬取配置中，即使在“配置参数”中指定了 ``client.userAgent``，也会被专用的“用户代理”字段的值覆盖。
   Web爬虫请务必使用专用字段。

文件爬虫等的情况
----------------------------

对于没有专用用户代理字段的爬虫，请在爬取配置的“配置参数”中添加指定。

::

    client.userAgent=MyCompanyCrawler/1.0

编码配置
====================

爬取数据编码
--------------------------------

在 ``fess_config.properties`` 中配置：

::

    crawler.crawling.data.encoding=UTF-8

文件名编码
----------------------------

文件系统文件名的编码：

::

    crawler.document.file.name.encoding=

文档字符编码的判定
----------------------------

**HTML（网页爬取）：**

如果页面的 ``<meta>`` 中指定了字符编码（ ``charset`` ），则使用该编码。 ``<meta>`` 从页面开头的 2048 字节（默认值）中查找。
没有 ``<meta>`` 指定时，以 HTTP ``Content-Type`` 的 ``charset`` 为线索，根据开头的字节序列判定字符编码。
``Content-Type`` 的 ``charset`` 与字节序列不一致时不会被采用。

``<meta>`` 的指定优先于 BOM。如果两者不一致，例如带有 UTF-8 BOM 的页面中写有 Shift_JIS 的 ``<meta>`` ，则会按 ``<meta>`` 的字符编码读取，从而出现乱码。请使 ``<meta>`` 与实际的字符编码一致。

**Markdown：**

Markdown（ ``.md`` ）不会判定字符编码。如果有 BOM（UTF-8、UTF-16、UTF-32）则按其读取，没有则按 ``markdownExtractor`` 的
``encoding`` （默认为 ``UTF-8`` ）读取。因此，Shift_JIS 或 EUC-JP 等非 UTF-8 的 Markdown，如果不设置 ``encoding`` 就会出现乱码（内容相同的 ``.txt`` 文件会被判定并正常读取）。 ``encoding`` 通过以下内容创建 ``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml`` 来设置。

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
            "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
            <include path="crawler/container.xml" />
            <component name="markdownExtractor"
                    class="org.codelibs.fess.crawler.extractor.impl.MarkdownExtractor">
                    <property name="encoding">Shift_JIS</property>
            </component>
    </components>

``encoding`` 对所有 Markdown 使用同一个值。如果混有不同字符编码的 Markdown，请统一为 UTF-8。

爬取故障排除
================================

爬取未启动
----------------------

**确认事项：**

1. 确认调度器是否已启用

   - 在“调度器”菜单中确认“Default Crawler”作业是否已启用

2. 确认爬取配置是否已启用

   - 在爬取配置列表中确认目标配置是否已启用

3. 确认日志

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

爬取中途停止
------------------------

**可能的原因：**

1. **内存不足**

   - 确认 ``fess-crawler.log`` 中是否有 ``OutOfMemoryError``
   - 增加爬虫内存（详情参阅 :doc:`setup-memory`）

2. **网络错误**

   - 通过爬取配置的“配置参数”调整超时设置：

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` 为连接建立超时，
     ``client.soTimeout`` 为数据接收超时，单位均为毫秒。

3. **爬取目标错误**

   - 确认是否频繁出现404错误
   - 在日志中确认错误详情

特定页面未被爬取
------------------------------

**确认事项：**

1. **确认URL模式**

   - 确认是否匹配排除URL模式

2. **确认 robots.txt**

   - 确认目标网站的 ``/robots.txt``

3. **确认认证**

   - 如需认证的页面，请确认认证配置

4. **深度限制**

   - 确认链接层级是否超过深度限制

5. **最大访问数**

   - 确认是否达到最大访问数

爬取缓慢
--------------

**对策：**

1. **增加线程数**

   - 增加并行爬取数（但需注意目标服务器负载）

2. **排除不需要的URL**

   - 将图片或CSS文件等添加到排除URL模式

3. **调整超时配置**

   - 响应慢的网站，可缩短超时时间

4. **增加爬虫内存**

   - 详情参阅 :doc:`setup-memory`

最佳实践
==================

爬取配置推荐事项
----------------------

1. **设置适当的线程数**

   设置适当的线程数，避免对目标服务器造成过大负载。

2. **优化URL模式**

   通过排除不需要的文件（图片、CSS、JavaScript等），可缩短爬取时间并提高索引质量。

3. **设置深度限制**

   根据网站结构设置适当的深度。
   仅在需要爬取整个网站时将深度字段留空（无限制）。

4. **设置最大访问数**

   设置上限，防止意外爬取大量页面。

5. **调整爬取间隔**

   根据更新频率设置适当的间隔。

   - 频繁更新的网站：每1小时～数小时
   - 不常更新的网站：每1天～1周

计划配置推荐事项
--------------------------

1. **夜间执行**

   在服务器负载较低的时段（例：深夜2点）执行。

2. **避免重复执行**

   配置为在上次爬取完成后再启动下次爬取。

3. **错误通知**

   配置爬取失败时的邮件通知。

参考信息
========

- :doc:`crawler-advanced` - 爬虫高级配置
- :doc:`crawler-thumbnail` - 缩略图配置
- :doc:`setup-memory` - 内存配置
- :doc:`admin-logging` - 日志配置
- :doc:`datastore/ds-overview` - 数据存储爬取概述（数据库及其他数据源）
- :doc:`datastore/ds-database` - 数据库爬取配置
- :doc:`rank-fusion` - 混合搜索与 Rank Fusion
- :doc:`../admin/webconfig-guide`
- :doc:`../admin/fileconfig-guide`
- :doc:`../admin/dataconfig-guide`
- :doc:`datastore/index`
- :doc:`search-basic`
