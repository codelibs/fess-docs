========================
爬虫高级配置
========================

概述
====

本指南介绍 |Fess| 爬虫的高级配置。
有关基本爬虫配置，请参阅 :doc:`crawler-basic`。

.. warning::
   本页的配置可能会影响整个系统。
   变更配置时，请充分测试后再应用到生产环境。

全局配置
========

配置文件位置
------------------

爬虫的详细配置在以下文件中进行。

- **主配置**：``/etc/fess/fess_config.properties`` （或 ``app/WEB-INF/classes/fess_config.properties``）
- **内容长度配置**：``app/WEB-INF/classes/crawler/contentlength.xml``
- **组件配置**：``app/WEB-INF/classes/crawler/container.xml``

.. _config-env-override:

覆盖设置（JVM 选项和环境变量）
------------------------------

``fess_config.properties`` 中的设置，可以在启动时通过 JVM 选项或环境变量覆盖，无需编辑文件。``system.properties`` 中的设置也可以用同样的方式指定。

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - 适用对象
     - JVM 选项
     - 环境变量
   * - ``fess_config.properties`` 的键
     - ``-Dfess.config.<key>=value``
     - ``FESS_CONFIG_<KEY>``
   * - ``system.properties`` 的键
     - ``-Dfess.system.<key>=value``
     - ``FESS_SYSTEM_<KEY>``
   * - ``tomcat_config.properties`` 的键 ``tomcat.<name>``
     - ``-Dfess.tomcat.<name>=value``
     - ``FESS_TOMCAT_<NAME>``

变量名由前缀（``FESS_CONFIG_`` 或 ``FESS_SYSTEM_``）加上大写的键构成，其中字母和数字以外的每个字符都替换为 ``_``。例如，``http.proxy.password`` 对应 ``FESS_CONFIG_HTTP_PROXY_PASSWORD``，``rag.llm.gemini.api.key`` 对应 ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY``，``rag.llm.name`` 对应 ``FESS_SYSTEM_RAG_LLM_NAME``。

- ``fess_config.properties`` 的键按以下顺序读取：``-D`` 选项、环境变量、``fess_config.properties``、|Fess| 内置的默认值。
- 对于 ``system.properties`` 的键，如果 ``system.properties`` 中有值（包括在管理界面“系统 > 通用”中设置的值），则使用该值。仅当 ``system.properties`` 中没有值时，``-D`` 选项和环境变量才生效，且 ``-D`` 选项优先。
- ``tomcat_config.properties`` 的键按 ``-D`` 选项、环境变量、文件的顺序读取。 ``tomcat.sessionTimeout`` 对应的环境变量是 ``FESS_TOMCAT_SESSIONTIMEOUT`` 。这些选项不会带到 |Fess| 启动的进程的命令行中。
- 空的环境变量视为未设置。值为空的 ``-D`` 选项不会遮盖已设置的环境变量。
- 环境变量会被 |Fess| 启动的子进程（例如爬虫）继承。
- 对于不支持 ``-D`` 选项的设置，环境变量同样不生效。

密码、API 密钥等机密信息请通过环境变量传递。``-D`` 选项会成为 ``ps`` 和 ``docker top`` 所显示命令行的一部分，并且会在 |Fess| 启动的爬虫、搜索建议、缩略图和分块各进程的命令行中重复出现。当机密信息以 ``-Dfess.config.*`` 或 ``-Dfess.system.*`` 选项传递时，|Fess| 会在启动时向 ``fess.log`` 写入警告。警告中会写明键和变量名，但绝不会写入值。警告的对象是在管理界面“系统信息”中作为机密被掩码显示值的键（例如 ``search_engine.password``、``app.cipher.key`` 和 ``rag.llm.*.api.key``），值为空的选项不在其列。SSO 的客户端 ID（``*.client.id``）会出现在登录重定向的 URL 中，不属于机密，因此不会发出警告。``FESS_CONFIG_*`` 和 ``FESS_SYSTEM_*`` 变量的值会在管理界面“系统信息”中被掩码显示。

变量的设置位置取决于 |Fess| 的启动方式：

- Docker：通过 ``compose.yaml`` 中的 ``environment:`` 或 ``docker run -e`` 传递。能够使用 Docker 套接字的人可以通过 ``docker inspect`` 看到该值。
- RPM / DEB 软件包（systemd）：``/etc/sysconfig/fess``\ （DEB 为 ``/etc/default/fess``）会作为 systemd 的 ``EnvironmentFile`` 读取，因此请添加不带 ``export`` 的 ``FESS_CONFIG_<KEY>=value`` 行。SysV init 脚本只会向 |Fess| 传递固定列表中的变量，因此请在其中写成 ``export FESS_CONFIG_<KEY>=value``。请将该文件设置为仅 ``root`` 可读。

默认脚本
--------------------

``crawler.default.script`` 属性已在 |Fess| 15.9 中移除，文档提升的每条规则现在可在 :doc:`../admin/boostdoc-guide` 页面单独选择脚本类型。

HTTP 线程池
------------------

HTTP 爬虫的线程池配置。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.http.thread_pool.size``
     - HTTP 线程池大小
     - ``0``

::

    # 0时为自动配置
    crawler.http.thread_pool.size=0

文档处理配置
====================

基本配置
--------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.max.site.length``
     - 站点名称字段的最大字符数
     - ``100``
   * - ``crawler.document.site.encoding``
     - 文档站点编码
     - ``UTF-8``
   * - ``crawler.document.unknown.hostname``
     - 未知主机名的替代值
     - ``unknown``
   * - ``crawler.document.use.site.encoding.on.english``
     - 英文文档使用站点编码
     - ``false``
   * - ``crawler.document.append.data``
     - 向文档添加数据
     - ``true``
   * - ``crawler.document.append.filename``
     - 向文档添加文件名
     - ``false``

配置示例
~~~~~~~~

::

    crawler.document.max.site.length=100
    crawler.document.site.encoding=UTF-8
    crawler.document.unknown.hostname=unknown
    crawler.document.use.site.encoding.on.english=false
    crawler.document.append.data=true
    crawler.document.append.filename=false

单词处理配置
------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.max.alphanum.term.size``
     - 字母和数字单词最大长度
     - ``20``
   * - ``crawler.document.max.symbol.term.size``
     - 符号单词最大长度
     - ``10``
   * - ``crawler.document.duplicate.term.removed``
     - 删除重复单词
     - ``false``

配置示例
~~~~~~~~

::

    # 将字母和数字单词的最大长度改为50个字符
    crawler.document.max.alphanum.term.size=50

    # 将符号最大长度改为20个字符
    crawler.document.max.symbol.term.size=20

    # 删除重复单词
    crawler.document.duplicate.term.removed=true

.. note::
   增大 ``max.alphanum.term.size`` 可以完整索引长ID、令牌、URL等，但会增加索引大小。

字符处理配置
------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.space.chars``
     - 空白字符定义
     - ``u0009u000A...``
   * - ``crawler.document.fullstop.chars``
     - 句点字符定义
     - ``u002eu06d4...``

配置示例
~~~~~~~~

::

    # 默认值（包含Unicode字符）
    crawler.document.space.chars=u0009u000Au000Bu000Cu000Du001Cu001Du001Eu001Fu0020u00A0u1680u180Eu2000u2001u2002u2003u2004u2005u2006u2007u2008u2009u200Au200Bu200Cu202Fu205Fu3000uFEFFuFFFDu00B6

    crawler.document.fullstop.chars=u002eu06d4u2e3cu3002

协议配置
==============

支持的协议
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.web.protocols``
     - Web爬取协议
     - ``http,https``
   * - ``crawler.file.protocols``
     - 文件爬取协议
     - ``file,smb,smb1,ftp``
   * - ``crawler.crawling.data.encoding``
     - 爬取数据编码
     - ``UTF-8``

Web爬取只跟踪 ``crawler.web.protocols`` 中的协议，文件爬取只跟踪 ``crawler.file.protocols`` 中的协议（两者都包括插件添加的协议）。该限制适用于起始URL和起始路径，也适用于爬取过程中发现并由爬虫加入队列的URL，例如文档中的链接、站点地图中的URL和重定向目标。爬取过程中发现的其他协议的URL会被跳过，且仅记录在 DEBUG 级别的日志中。数据存储爬取不受影响。

配置示例
~~~~~~~~

::

    crawler.web.protocols=http,https
    crawler.file.protocols=file,smb,smb1,ftp
    crawler.crawling.data.encoding=UTF-8

环境变量参数
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.data.env.param.key.pattern``
     - 环境变量参数键模式
     - ``^FESS_ENV_.*``

::

    # 可在爬取配置中使用以 FESS_ENV_ 开头的环境变量
    crawler.data.env.param.key.pattern=^FESS_ENV_.*

数据序列化器
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.data.serializer``
     - 爬取数据的序列化方式
     - ``kryo``

::

    crawler.data.serializer=kryo

robots.txt 配置
===============

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.ignore.robots.txt``
     - 忽略 robots.txt
     - ``false``
   * - ``crawler.ignore.robots.tags``
     - 忽略 robots 元标签
     - ``false``
   * - ``crawler.ignore.content.exception``
     - 忽略内容异常
     - ``true``
   * - ``crawler.ignore.zip.bomb.exception``
     - 将疑似 zip 炸弹的文档以其开头部分的文本编入索引
     - ``true``
   * - ``crawler.ignore.max.content.length.exception``
     - 将超过最大大小的文件或页面不含内容编入索引
     - ``true``

配置示例
--------

::

    # 忽略 robots.txt（不推荐）
    crawler.ignore.robots.txt=false

    # 忽略 robots 元标签（包括 X-Robots-Tag）
    crawler.ignore.robots.tags=false

    # 忽略内容异常
    crawler.ignore.content.exception=true

.. note::
   被 Tika 提取器判定为 zip 炸弹的文档会以其文本的前 1,000,000 个字符编入索引（这部分没有文本时则不含内容），并在爬虫日志中输出警告。当 ``crawler.ignore.zip.bomb.exception=false`` 或 ``crawler.ignore.content.exception=false`` 时，它会被记录为失败 URL，并且不会被索引。当文本长度超过 ``crawler.document.tika.max.uncompression.size`` （默认为 ``10000000``）个字符，且超过文件字节大小的 ``crawler.document.tika.max.compression.ratio`` （默认为 ``2``）倍时，该文档会被判定为 zip 炸弹。

   超过最大大小的文件或页面同样会不含内容编入索引。当 ``crawler.ignore.max.content.length.exception=false`` 时，它会被记录为失败 URL，并且不会被索引（参见 :doc:`crawler-basic` ）。

.. warning::
   设置为 ``crawler.ignore.robots.txt=true`` 可能违反网站的使用条款。
   爬取外部网站时请注意。

错误处理配置
==============

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.failure.url.status.codes``
     - 视为失败的 HTTP 状态码（逗号分隔）
     - ``404,403,410,401,5xx``

像 ``5xx`` 这样按类别指定时，表示 500～599 的所有状态码。

配置示例
--------

::

    # 如果不想将 5xx（500～599）视为失败 URL，请去掉 5xx
    crawler.failure.url.status.codes=404,403,410,401

系统监控配置
================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.system.monitor.interval``
     - 系统监控间隔（秒）
     - ``60``

::

    # 每30秒监控系统
    crawler.system.monitor.interval=30

热线程配置
------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.hotthread.ignore_idle_threads``
     - 忽略空闲线程
     - ``true``
   * - ``crawler.hotthread.interval``
     - 快照间隔
     - ``500ms``
   * - ``crawler.hotthread.snapshots``
     - 快照数
     - ``10``
   * - ``crawler.hotthread.threads``
     - 监控线程数
     - ``3``
   * - ``crawler.hotthread.timeout``
     - 超时时间
     - ``30s``
   * - ``crawler.hotthread.type``
     - 监控类型
     - ``cpu``

配置示例
~~~~~~~~

::

    crawler.hotthread.ignore_idle_threads=true
    crawler.hotthread.interval=500ms
    crawler.hotthread.snapshots=10
    crawler.hotthread.threads=3
    crawler.hotthread.timeout=30s
    crawler.hotthread.type=cpu

元数据配置
==============

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.metadata.content.excludes``
     - 排除的元数据
     - ``resourceName,X-Parsed-By...``
   * - ``crawler.metadata.content.image.includes``
     - 添加到图像内容中的元数据
     - ``dc:title,dc:description...``
   * - ``crawler.metadata.name.mapping``
     - 元数据名称映射
     - ``title=title:string...``

配置示例
--------

::

    # 排除的元数据
    crawler.metadata.content.excludes=resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length

    # 添加到图像（image/*）内容中的元数据
    crawler.metadata.content.image.includes=dc:title,dc:description,dc:creator,dc:subject,dc:rights,w:Comments,Exif IFD0:Image Description,Exif IFD0:Artist,Exif IFD0:Copyright,Exif IFD0:Windows XP .*,Exif SubIFD:User Comment,Object Name,Headline,Caption/Abstract,By-line,By-line Title,Credit,Source,Copyright Notice,Sub-location,City,Province/State,Country/Primary Location Name,Special Instructions,tEXt tEXtEntry,iTXt iTXtEntry,zTXt zTXtEntry

    # 元数据名称映射
    crawler.metadata.name.mapping=\
        title=title:string\n\
        Title=title:string\n\
        dc:title=title:string

以 ``tk:``、``X-TIKA:`` 或 ``zip:`` 开头的元数据名称，无论是否列在 ``crawler.metadata.content.excludes`` 中，都会在到达文档之前被 |Fess| 删除，因此无法在 ``crawler.metadata.name.mapping`` 或脚本中使用。Tika 4 还更改了许多其他元数据名称，对 ``crawler.metadata.name.mapping`` 的影响请参阅 :ref:`upgrade-1510-tika-metadata`。

对于 MIME 类型为 ``image/*`` 的文档，只有名称与 ``crawler.metadata.content.image.includes`` 匹配的元数据才会添加到内容中，因为图像的其他元数据（尺寸、色彩配置文件、相机设置等）对搜索没有用处。默认情况下，包括 EXIF、XMP、IPTC 的标题、说明、作者、关键字、注释、版权和地名，以及 Windows 资源管理器的属性和 PNG 的文本块。其他元数据仍会被提取，因此可以用于 ``crawler.metadata.name.mapping`` 和脚本。``crawler.metadata.content.excludes`` 同样适用于与该列表匹配的名称。

HTML 爬虫配置
===================

XPath 配置
----------

用于提取 HTML 元素的 XPath 配置。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.html.content.xpath``
     - 内容 XPath
     - ``//BODY``
   * - ``crawler.document.html.lang.xpath``
     - 语言 XPath
     - ``//HTML/@lang``
   * - ``crawler.document.html.digest.xpath``
     - 摘要 XPath
     - ``//META[@name='description']/@content``
   * - ``crawler.document.html.canonical.xpath``
     - 规范 URL 的 XPath
     - ``//LINK[@rel='canonical'][1]/@href``

配置示例
~~~~~~~~

::

    # 默认配置
    crawler.document.html.content.xpath=//BODY
    crawler.document.html.lang.xpath=//HTML/@lang
    crawler.document.html.digest.xpath=//META[@name='description']/@content
    crawler.document.html.canonical.xpath=//LINK[@rel='canonical'][1]/@href

自定义 XPath 示例
~~~~~~~~~~~~~~~~~~~

::

    # 仅提取特定 div 元素作为内容
    crawler.document.html.content.xpath=//DIV[@id='main-content']

    # 摘要中也包含 meta keywords
    crawler.document.html.digest.xpath=//META[@name='description']/@content|//META[@name='keywords']/@content

这些是系统整体的设置，会应用于所有 Web 爬取配置。

.. note::

   更改会从下次被爬取并注册到索引的文档开始生效。
   当系统设置的“检查上次修改时间”（差分爬取）启用时，自上次爬取以来未更新（ ``Last-Modified`` 不比索引中的最后修改时间新）的文档即使重新爬取也不会被重新获取，因此仍保留用以前的 XPath 提取的内容。要使更改应用于已爬取的文档，请从索引中删除目标文档后重新爬取等，重建索引。

要按爬取配置更改 XPath，请在 Web 爬取配置的“配置参数”中按如下方式指定。
在指定的爬取配置中，其优先于 ``crawler.document.html.*.xpath`` 的值。
语言和摘要也可以分别通过 ``field.xpath.default.lang`` 、 ``field.xpath.default.digest`` 指定。

::

    field.xpath.default.content=//DIV[@id='main-content']

HTML 标签处理
-------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.html.pruned.tags``
     - 删除的 HTML 标签
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
   * - ``crawler.document.html.max.digest.length``
     - 摘要最大长度
     - ``120``
   * - ``crawler.document.html.default.lang``
     - 默认语言
     - （空）

配置示例
~~~~~~~~

::

    # 添加要删除的标签
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form

    # 摘要长度设为200个字符
    crawler.document.html.max.digest.length=200

    # 默认语言设为日语
    crawler.document.html.default.lang=ja

URL 模式过滤器
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.html.default.include.index.patterns``
     - 包含在索引中的 URL 模式
     - （空）
   * - ``crawler.document.html.default.exclude.index.patterns``
     - 从索引中排除的 URL 模式
     - ``(?i).*(css|js|jpeg...)``
   * - ``crawler.document.html.default.include.search.patterns``
     - 包含在搜索结果中的 URL 模式
     - （空）
   * - ``crawler.document.html.default.exclude.search.patterns``
     - 从搜索结果中排除的 URL 模式
     - （空）

配置示例
~~~~~~~~

::

    # 默认排除模式
    crawler.document.html.default.exclude.index.patterns=(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)

    # 仅索引特定路径
    crawler.document.html.default.include.index.patterns=https://example\\.com/docs/.*

文件爬虫配置
======================

基本配置
--------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.file.name.encoding``
     - 文件名编码
     - （空）
   * - ``crawler.document.file.no.title.label``
     - 无标题文件的标签
     - ``No title.``
   * - ``crawler.document.file.ignore.empty.content``
     - 忽略空内容
     - ``false``
   * - ``crawler.document.file.max.title.length``
     - 标题最大长度
     - ``100``
   * - ``crawler.document.file.max.digest.length``
     - 摘要最大长度
     - ``200``

配置示例
~~~~~~~~

::

    # 处理 Windows-31J 文件名
    crawler.document.file.name.encoding=Windows-31J

    # 无标题文件的标签
    crawler.document.file.no.title.label=无标题

    # 忽略空文件
    crawler.document.file.ignore.empty.content=true

    # 标题和摘要长度
    crawler.document.file.max.title.length=200
    crawler.document.file.max.digest.length=500

内容处理
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.file.append.meta.content``
     - 向内容添加元数据
     - ``true``
   * - ``crawler.document.file.append.body.content``
     - 向内容添加正文
     - ``true``
   * - ``crawler.document.file.default.lang``
     - 默认语言
     - （空）

配置示例
~~~~~~~~

::

    crawler.document.file.append.meta.content=true
    crawler.document.file.append.body.content=true
    crawler.document.file.default.lang=ja

文件 URL 模式过滤器
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.file.default.include.index.patterns``
     - 包含在索引中的模式
     - （空）
   * - ``crawler.document.file.default.exclude.index.patterns``
     - 从索引中排除的模式
     - （空）
   * - ``crawler.document.file.default.include.search.patterns``
     - 包含在搜索结果中的模式
     - （空）
   * - ``crawler.document.file.default.exclude.search.patterns``
     - 从搜索结果中排除的模式
     - （空）

配置示例
~~~~~~~~

::

    # 仅索引特定扩展名
    crawler.document.file.default.include.index.patterns=.*\\.(pdf|docx|xlsx|pptx)$

    # 排除 temp 文件夹
    crawler.document.file.default.exclude.index.patterns=.*/temp/.*

MIME 类型检测覆盖
--------------------

默认情况下，|Fess| 使用 Apache Tika 进行基于内容的 MIME 类型检测。
在某些情况下，基于内容的检测可能会产生错误的结果。
例如，以 ``REM`` 注释开头的 Oracle SQL 文件可能会被错误地检测为批处理文件（``application/x-bat``），因为 ``REM`` 关键字与批处理文件的魔术模式匹配。

``crawler.document.mimetype.extension.overrides`` 属性允许您基于文件扩展名覆盖 MIME 类型检测，从而绕过特定文件类型的基于内容的检测。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.mimetype.extension.overrides``
     - 扩展名到 MIME 类型的覆盖映射（每行一个，格式：``.ext=mime/type``）
     - （空）

配置示例
~~~~~~~~~

::

    # 覆盖 SQL 文件的 MIME 类型检测
    crawler.document.mimetype.extension.overrides=\
    .sql=text/x-sql\n\
    .plsql=text/x-plsql\n\
    .pls=text/x-plsql

每行包含一个 ``.扩展名=MIME类型`` 格式的映射。
多个映射使用 ``\n``\ （换行符）分隔。
扩展名匹配不区分大小写（``.SQL`` 和 ``.sql`` 被视为相同）。

.. note::
   当文件扩展名与此映射中的条目匹配时，将立即返回配置的 MIME 类型，而不执行基于内容的检测。
   扩展名不在映射中的文件将继续使用正常的 Tika 检测。

缓存配置
==============

文档缓存
----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``crawler.document.cache.enabled``
     - 启用文档缓存
     - ``true``
   * - ``crawler.document.cache.max.size``
     - 缓存最大大小（字节）
     - ``2621440`` （2.5MB）
   * - ``crawler.document.cache.supported.mimetypes``
     - 缓存目标 MIME 类型
     - ``text/html``
   * - ``crawler.document.cache.html.mimetypes``
     - 视为 HTML 的 MIME 类型
     - ``text/html``

配置示例
~~~~~~~~

::

    # 启用文档缓存
    crawler.document.cache.enabled=true

    # 缓存大小设为5MB
    crawler.document.cache.max.size=5242880

    # 缓存目标 MIME 类型
    crawler.document.cache.supported.mimetypes=text/html,application/xhtml+xml

    # 视为 HTML 的 MIME 类型
    crawler.document.cache.html.mimetypes=text/html,application/xhtml+xml

.. note::
   启用缓存后，搜索结果中会显示缓存链接，用户可以查看爬取时的内容。

JVM 选项
==============

可以配置爬虫进程的 JVM 选项。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``jvm.crawler.options``
     - 爬虫的 JVM 选项
     - ``-Xms128m``、``-Xmx512m`` 等

默认配置
--------------

::

    jvm.crawler.options=\
    -Djava.awt.headless=true\n\
    ...
    -Xms128m\n\
    -Xmx512m\n\
    -XX:MaxMetaspaceSize=128m\n\
    ...
    -XX:-HeapDumpOnOutOfMemoryError\n\
    ...
    -XX:+UseG1GC\n\
    ...
    -XX:MaxGCPauseMillis=60000\n\
    ...

.. note::
   以上仅为主要选项的摘录。实际默认值包含约40个选项，涵盖jcifs SMB超时、Netty设置、Log4j配置、详细G1GC设置、PDFBox设置等。
   完整的默认值请参阅 ``fess_config.properties``\ 。
   自定义时，仅更改需要的选项，其他默认值请保持不变。

.. note::
   每行写一个选项，每行末尾加 ``\n\``。 ``\n`` 是分隔符，行尾的 ``\`` 用于把值延续到下一行。 ``...`` 表示省略的行。
   |Fess| 会按 ``\n`` 拆分该值，并把每个元素作为一个 JVM 参数传递。如果像 ``-Xms128m -Xmx512m`` 这样用空格分隔，整段文字会成为一个参数，JVM 无法启动，爬取也不会执行。
   设置该属性会替换全部默认选项，因此请保留 ``fess_config.properties`` 中的默认值，只修改需要更改的行。

主要选项说明
----------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 选项
     - 说明
   * - ``-Xms128m``
     - 初始堆大小（128MB）
   * - ``-Xmx512m``
     - 最大堆大小（512MB）
   * - ``-XX:MaxMetaspaceSize=128m``
     - Metaspace 最大大小（128MB）
   * - ``-XX:+UseG1GC``
     - 使用 G1 垃圾收集器
   * - ``-XX:MaxGCPauseMillis=60000``
     - GC 停止时间目标值（60秒）
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - 禁用 OutOfMemory 时的堆转储

自定义配置示例
--------------

以下示例只列出默认值中需要改写的行，其余行请保持不变。

**爬取大型文件时：**

::

    -Xms256m\n\
    -Xmx2g\n\
    -XX:MaxMetaspaceSize=256m\n\

**调试时：**

::

    -XX:+HeapDumpOnOutOfMemoryError\n\
    -XX:HeapDumpPath=/tmp/crawler_dump.hprof\n\

把默认的 ``-XX:-HeapDumpOnOutOfMemoryError`` 行替换为这两行。

详情请参阅 :doc:`setup-memory`。

.. _crawler-smb-encryption:

SMB 客户端设置
--------------

爬虫的 SMB 客户端（ ``smb://`` ）只从爬虫进程的 JVM 系统属性中读取 ``jcifs.*`` 设置。请像默认值设置 SMB 超时那样，在 ``jvm.crawler.options`` 中以 ``-D`` 选项进行设置。在文件爬取配置的“配置参数”中写入的 ``jcifs.*`` 行不会传递到 SMB 客户端。

**对于要求 SMB3 加密的服务器：**

默认设置下客户端不提供加密，因此如果整个服务器要求加密（例如设置了 ``server smb encrypt = required`` 的 Samba）或共享本身要求加密，就无法爬取该共享：爬取会以 ``SmbAuthException: Access is denied.`` 失败，该共享的内容不会被索引。请在 ``jvm.crawler.options`` 的值中添加下面一行，并保留其他行：

::

    -Djcifs.client.encryptionEnabled=true\n\

这样客户端会提供加密。对于服务器要求加密的会话和共享（包括仅倾向于加密的服务器，即设置了 ``server smb encrypt = desired`` 的 Samba），客户端会进行加密；其他服务器仍像以前一样以不加密的方式读取。此选项适用于所有文件爬取配置。

指定此选项后，无法再以无账户方式（不设置文件认证）访问设置了 ``server smb encrypt = desired`` 的服务器：不指定该选项时能够以这种方式读取的访客共享，会以 ``Encryption is required but no session key is available`` 失败。请为此类服务器设置带账户的文件认证。

如果要从一开始就加密所有 SMB 连接，请改用下面一行：

::

    -Djcifs.client.encryptionRequired=true\n\

此时无法加密的连接会直接失败，而不会改用明文：不支持 SMB3 加密的服务器或协议版本，以及匿名会话。

缩略图作业在以 ``jvm.thumbnail.options`` 启动的独立进程中读取文件。如果要为这类共享上的文件生成缩略图，请在该选项中也添加您在 ``jvm.crawler.options`` 中添加的那一行。

从搜索结果下载的文件由 |Fess| 服务器自身的进程读取。对于要求加密的共享上的文件，还需将所选的选项（不带 ``\n\`` ）添加到 ``FESS_JAVA_OPTS``\ ：在 ``bin/fess.in.sh`` （Windows 上为 ``bin\fess.in.bat`` ）中指定；使用 Docker 时，在容器的环境变量 ``FESS_JAVA_OPTS`` 中指定。

``smb1://`` 使用没有加密功能的 SMB1。

性能调优
==========================

爬取速度优化
--------------------

**1. 调整线程数**

通过增加并行爬取数可以提高爬取速度。

::

    # 在管理界面的爬取配置中调整线程数
    线程数: 10

但需注意目标服务器的负载。

**2. 调整超时**

对于响应慢的网站，可调整超时时间。

::

    # 在爬取配置的“配置参数”中添加
    client.connectionTimeout=10000
    client.soTimeout=30000

**3. 排除不需要的内容**

通过排除图片、CSS、JavaScript 文件等可以提高爬取速度。

::

    # 排除 URL 模式
    .*\.(jpg|jpeg|png|gif|css|js|ico)$

**4. 重试配置**

HTTP 爬取的重试次数（默认5次）和重试间隔（默认500毫秒）是内置固定值，无法通过爬取配置的“配置参数”进行更改。若要减少在无响应URL上的等待时间，请调整上述超时设置或排除不必要的URL。

内存使用量优化
--------------------

**1. 调整堆大小**

按如下方式改写默认值中的 ``-Xms128m`` 和 ``-Xmx512m`` 行。

::

    -Xms256m\n\
    -Xmx1g\n\

**2. 调整缓存大小**

::

    # 1MB
    crawler.document.cache.max.size=1048576

**3. 不读取大型文件的内容**

::

    # 在爬取配置的“配置参数”中添加
    client.maxContentLength=10485760

超过该大小的文件会不含内容、按名称编入索引（参见 :doc:`crawler-basic` ）。

详情请参阅 :doc:`setup-memory`。

索引质量提升
----------------------

**1. 优化 XPath**

排除不需要的元素（导航、广告等）。

::

    crawler.document.html.content.xpath=//DIV[@id='main-content']
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form,iframe

**2. 优化摘要**

::

    crawler.document.html.max.digest.length=200

**3. 元数据映射**

::

    crawler.metadata.name.mapping=\
        title=title:string\n\
        description=digest:string\n\
        keywords=label:string

故障排除
======================

内存不足
----------

**症状：**

- ``fess-crawler.log`` 中记录了 ``OutOfMemoryError``
- 爬取中途停止

**对策：**

1. 增加爬虫堆大小（改写 ``jvm.crawler.options`` 默认值中的 ``-Xms`` 和 ``-Xmx`` 行）

   ::

       -Xms256m\n\
       -Xmx2g\n\

2. 减少并行线程数

3. 排除大型文件

详情请参阅 :doc:`setup-memory`。

爬取缓慢
--------------

**症状：**

- 爬取耗时过长
- 频繁发生超时

**对策：**

1. 增加线程数（注意目标服务器负载）

2. 调整超时

   ::

       client.connectionTimeout=5000
       client.soTimeout=10000

3. 排除不需要的 URL

无法提取特定内容
------------------------------

**症状：**

- 页面文本未正确提取
- 重要信息未包含在搜索结果中

**对策：**

1. 确认并调整 XPath

   ::

       crawler.document.html.content.xpath=//DIV[@class='content']

2. 确认删除标签

   ::

       crawler.document.html.pruned.tags=script,style

3. 对于由 JavaScript 动态生成的内容，请考虑其他方法（如 API 爬取）

发生乱码
------------------

**症状：**

- 搜索结果中出现乱码
- 特定语言未正确显示

**对策：**

1. 确认编码配置

   ::

       crawler.document.site.encoding=UTF-8
       crawler.crawling.data.encoding=UTF-8

2. 设置文件名编码

   ::

       crawler.document.file.name.encoding=Windows-31J

3. 在日志中确认编码错误

   ::

       grep -i "encoding" /var/log/fess/fess-crawler.log

最佳实践
==================

1. **在测试环境中验证**

   应用到生产环境前，请在测试环境中充分验证。

2. **逐步调整**

   不要一次大幅变更配置，应逐步调整并确认效果。

3. **监控日志**

   变更配置后，请监控日志以确认没有错误或性能问题。

   ::

       tail -f /var/log/fess/fess-crawler.log

4. **备份**

   变更配置文件前，请务必进行备份。

   ::

       cp /etc/fess/fess_config.properties /etc/fess/fess_config.properties.bak

5. **文档化**

   请记录变更的配置及其原因。

S3/GCS 爬虫配置
==================

S3 爬虫
-------

.. note::
   Amazon S3 与 S3 兼容存储的支持由 ``fess-storage-s3`` 插件提供，该插件不随发行包分发。请从管理界面的“系统 > 插件”页面安装，或执行 ``bin/fess-setup install plugin fess-storage-s3`` 。

用于爬取 Amazon S3 和 S3 兼容存储（shelfgate 等）的配置。
在文件爬取配置的“配置参数”中添加以下内容。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 参数
     - 说明
     - 默认值
   * - ``client.endpoint``
     - S3 端点 URL
     - （必须）
   * - ``client.accessKey``
     - 访问密钥
     - （必须）
   * - ``client.secretKey``
     - 私密密钥
     - （必须）
   * - ``client.region``
     - AWS 区域
     - ``us-east-1``
   * - ``client.maxContentLength``
     - 获取对象的最大大小（字节）；超过此大小的对象不含内容编入索引（参见 ``crawler.ignore.max.content.length.exception`` ）
     - （无限制）
   * - ``client.maxCachedContentSize``
     - 在内存中缓存的最大大小（字节）；超过此大小的内容将使用临时文件
     - ``1048576`` （1MB）
   * - ``client.accessTimeout``
     - 访问超时（秒）。未设置时禁用
     - （无限制）

配置示例
~~~~~~~~

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=AKIAIOSFODNN7EXAMPLE
    client.secretKey=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client.region=ap-northeast-1

GCS 爬虫
--------

.. note::
   Google Cloud Storage 支持由 ``fess-storage-gcs`` 插件提供，该插件不随发行包分发。请从管理界面的“系统 > 插件”页面安装，或执行 ``bin/fess-setup install plugin fess-storage-gcs`` 。

用于爬取 Google Cloud Storage 的配置。
在文件爬取配置的“配置参数”中添加以下内容。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 参数
     - 说明
     - 默认值
   * - ``client.projectId``
     - Google Cloud 项目 ID
     - （必须）
   * - ``client.credentialsFile``
     - 服务账户 JSON 文件路径
     - （可选）
   * - ``client.endpoint``
     - 自定义端点
     - （可选）
   * - ``client.maxContentLength``
     - 获取对象的最大大小（字节）；超过此大小的对象不含内容编入索引（参见 ``crawler.ignore.max.content.length.exception`` ）
     - （无限制）
   * - ``client.maxCachedContentSize``
     - 在内存中缓存的最大大小（字节）；超过此大小的内容将使用临时文件
     - ``1048576`` （1MB）
   * - ``client.accessTimeout``
     - 访问超时（秒）。未设置时禁用
     - （无限制）

配置示例
~~~~~~~~

::

    client.projectId=my-gcp-project
    client.credentialsFile=/etc/fess/gcs-credentials.json

.. note::
   省略 ``credentialsFile`` 时，将使用环境变量 ``GOOGLE_APPLICATION_CREDENTIALS``\ 。

动态内容爬取（Playwright）
==========================

由 JavaScript 渲染的页面（例如 SPA）在通常的 HTTP 爬虫中只能获取渲染前的
HTML，因此正文不会被索引。使用 Playwright 爬虫可以先用无头浏览器渲染页面，然后再获取内容。

启用
----

在 Web 爬取配置的“配置参数”中添加以下内容。

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*

``playwright:`` 之后的部分是使用 Playwright 获取的 URL 的正则表达式。
在上面的示例中，所有 HTTP/HTTPS 的 URL 都将使用 Playwright 获取。
如果只对特定网站使用 Playwright 获取，请按如下方式指定。

::

    client.crawlerClients=playwright:https://example\.com/app/.*

.. note::
   Playwright 的浏览器本体不包含在 |Fess| 的软件包中。
   由于会在首次爬取时下载，在无法连接外部网络的环境中，请预先以运行爬虫的操作系统用户身份进行安装。

   ::

       npx playwright install --with-deps

.. note::
   从 15.9 起，Playwright 使用的 Node.js 可执行文件同样不再包含在 |Fess| 的软件包中。
   请使用以下命令安装。``bin/fess.in.sh`` 会检测安装位置，并将
   ``PLAYWRIGHT_NODEJS_PATH`` 传递给爬虫进程。

   ::

       $ bin/fess-setup install nodejs

   如果要使用其他位置的 Node.js，请在 ``bin/fess.in.sh`` 中将
   ``PLAYWRIGHT_NODEJS_PATH`` 设置为可执行文件的完整路径。Playwright 不会参照
   ``PATH``\ 。

配置参数
--------

以下参数需要加上 ``client.`` 前缀，写入爬取配置的“配置参数”中。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 参数
     - 说明
     - 默认值
   * - ``client.renderedState``
     - 获取内容前等待的加载状态。以大写指定 ``LOAD``\ 、``DOMCONTENTLOADED``\ 、``NETWORKIDLE`` 中的一个
     - ``NETWORKIDLE``
   * - ``client.renderedStateTimeout``
     - 等待 ``renderedState`` 的上限（毫秒）。为 0 以下时使用 Playwright 的默认值（30000）
     - ``0``
   * - ``client.navigationTimeout``
     - 页面跳转的上限（毫秒）。为 0 以下时使用 Playwright 的默认值（30000）
     - （未设置）
   * - ``client.contentWaitDuration``
     - 到达 ``renderedState`` 后至获取内容之前的额外等待时间（毫秒）
     - ``0``
   * - ``client.sharedClient``
     - 在所有客户端之间共享 Playwright 的工作进程（浏览器）
     - ``false``
   * - ``client.blockedResourceTypes``
     - 浏览器不获取的资源类型（逗号分隔）
     - （空）
   * - ``client.ignoreHttpsErrors``
     - 忽略 HTTPS 证书的验证错误
     - ``false``
   * - ``client.proxyBypass``
     - 不经过代理的主机（逗号分隔）
     - （空）

.. note::
   通过 ``location.replace(...)`` 或 ``<meta http-equiv="refresh" content="0;url=...">`` 自行跳转到其他页面的页面，按重定向处理：跳转目标按爬取配置的 URL 过滤器判断，并以目标自身的 URL 建立索引；爬取范围之外的目标会被跳过，且不会成为失败 URL。在到达 ``client.renderedState`` 之后才触发的重定向（例如 ``NETWORKIDLE`` 下数秒后的计时器）会以重定向之前的内容建立索引，此时可以用 ``client.contentWaitDuration`` 补足等待时间。

配置示例
~~~~~~~~

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*
    client.renderedState=NETWORKIDLE
    client.renderedStateTimeout=20000
    client.navigationTimeout=60000
    client.contentWaitDuration=1000
    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

.. note::
   用户代理和请求头将直接使用爬取配置中的“用户代理”以及请求头的设置。
   ``client.proxyHost``\ 、``client.proxyPort``\ 、``client.maxContentLength``
   等通用参数也会应用到浏览器。
   Web 认证的处理方式部分不同，请参阅 :doc:`../admin/webauth-guide`\ 。

.. note::
   一个 Playwright 客户端使用一个浏览器页面，请求将串行处理。
   即使增加爬取配置的线程数，使用 Playwright 的获取速度也不会相应变快。

仅可在 DI 定义中配置的项目
--------------------------

以下项目无法在“配置参数”中更改。若要更改，请创建
``app/WEB-INF/classes/crawler/client+playwrightClient.xml``\ ，重新定义 ``playwrightClient`` 组件。

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - 属性
     - 说明
     - 默认值
   * - ``browserName``
     - 使用的浏览器。``chromium``\ 、``firefox``\ 、``webkit``
     - ``chromium``
   * - ``launchOptions``
     - 浏览器的启动选项（``BrowserType.LaunchOptions``）
     - ``headless=true``
   * - ``newContextOptions``
     - 浏览器上下文的选项（``Browser.NewContextOptions``）
     - （无）
   * - ``downloadTimeout``
     - 等待文件下载的上限（秒）
     - ``15``
   * - ``closeTimeout``
     - 等待浏览器结束处理的上限（秒）
     - ``15``

配置示例
~~~~~~~~

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
        "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
        <include path="crawler/container.xml" />
        <component name="playwrightClient"
            class="org.codelibs.fess.crawler.client.http.PlaywrightClient"
            instance="prototype">
            <property name="downloadTimeout">60</property>
            <property name="closeTimeout">30</property>
            <property name="launchOptions">
                <component
                    class="com.microsoft.playwright.BrowserType$LaunchOptions"
                    instance="prototype">
                    <property name="headless">true</property>
                </component>
            </property>
        </component>
    </components>

.. note::
   重新定义 ``playwrightClient`` 后，插件所持有的
   ``crawler/client++.xml`` 的组件定义将被完全替换。
   未写明的属性会恢复为默认值，因此请像上面的示例那样，将需要的属性全部写明。另外，如果将 ``crawler/client++.xml`` 原样复制放置，同一个组件将被重复注册，从而导致启动失败。

.. warning::
   ``downloadTimeout`` 和 ``closeTimeout`` 的单位是秒。
   ``navigationTimeout``\ 、``renderedStateTimeout``\ 、``contentWaitDuration``
   的单位是毫秒，请注意不要混淆。

屏蔽不需要的资源
----------------

``client.blockedResourceTypes`` 中以逗号分隔指定浏览器不获取的资源类型。
可指定的是 Playwright 的资源类型（``stylesheet``\ 、``image``\ 、``media``\ 、
``font``\ 、``script``\ 、``texttrack``\ 、``xhr``\ 、``fetch``\ 、
``eventsource``\ 、``websocket``\ 、``manifest``\ 、``other``\ 、``ping``\ 、
``cspreport``\ 、``beacon``\ ）。默认情况下不屏蔽任何内容。

``image``\ 、``media``\ 、``font``\ 、``ping``\ 、``beacon``\ 、``cspreport``
是可以安全指定的一组。后面 3 个是信标类的跟踪通信，页面一侧不会读取它们。

::

    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

请仅指定爬取不会读取的类型。通过减少获取仅用于页面显示的资源（如图片和字体），可以缩短爬取所需的时间并减少传输量。

.. warning::
   请不要指定 ``document``\ 。页面本体的获取会被屏蔽，导致爬取无法成立，因此会输出警告并忽略该指定。

.. note::
   指定了不在上述列表中的类型时同样会输出警告。像 ``images`` 这样的复数形式拼写错误不会与任何请求匹配，因此不会屏蔽任何内容。
   另外，上述列表是 3 个浏览器引擎所报告的类型的并集，因此根据所使用的浏览器，有些类型不会被报告。``texttrack`` 仅由 Chromium 报告，
   WebKit 不报告 ``media`` 和 ``manifest``\ 。
   即使指定了不会被报告的类型，也只是不屏蔽任何内容而已。

.. note::
   如果屏蔽 ``script`` 或 ``xhr``\ ，JavaScript 将不再进行渲染，使用 Playwright 也就失去了意义。如果爬取的仅是服务器端渲染的页面，这样做虽然有效，但通常请从上述可以安全指定的类型中选择。

15.8 中的变更
-------------

从 15.7 及更早版本升级时，Playwright 爬虫的行为发生了以下变化。

- **用户代理**：爬取配置的“用户代理”现在会实际由浏览器发送。
  15.7 及更早版本发送的是浏览器默认的 ``HeadlessChrome/...``\ 。
  对于根据用户代理返回不同响应的网站，获取的内容可能会发生变化。

- **请求头**：爬取配置的请求头现在会应用到浏览器。
  存在多个同名的请求头时，会合并为一个以逗号分隔的值。

- **经由重定向的下载**：记录的 URL 现在是重定向目标（实际返回文件的 URL）。如果重定向目标是爬取范围之外的 URL，则会被排除。

- ``renderedState`` **的等待**：等待超时也不再被视为失败，此时已加载的内容将被直接使用。未到达 ``NETWORKIDLE`` 的页面也可以被索引。

- **超时设置**：新增了用于限制整个页面加载时间的
  ``client.navigationTimeout`` 和 ``client.renderedStateTimeout``\ 。
  ``client.connectionTimeout`` 和 ``client.soTimeout`` 是套接字级别的超时，不会应用到浏览器。

参考信息
========

- :doc:`crawler-basic` - 爬虫基本配置
- :doc:`crawler-thumbnail` - 缩略图配置
- :doc:`setup-memory` - 内存配置
- :doc:`admin-logging` - 日志配置
- :doc:`search-advanced` - 高级搜索配置
