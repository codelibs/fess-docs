==================================
Groovy脚本指南
==================================

概述
====

Groovy是 |Fess| 中可用的脚本语言之一。
它运行在Java虚拟机（JVM）上，与Java高度兼容，
同时可以使用更简洁的语法编写脚本。

.. important::
   自 |Fess| 15.9 起，Groovy 以 ``fess-script-groovy`` 插件形式提供，且 **该插件不
   随发行包分发**。请从管理界面的「系统 > 插件」页面安装该插件，或执行
   ``bin/fess-setup install plugin fess-script-groovy`` 。如需手动安装，请将对应的
   JAR 文件（例如 ``fess-script-groovy-15.10.0.jar``）放置到 ``app/WEB-INF/plugin/``
   目录下，安装后重启 |Fess| 。

   自 |Fess| 15.9 起，默认脚本语言为 JavaScript。未记录脚本类型的脚本配置将被视为
   Groovy，因此 15.9 之前创建的配置在升级后仍会保留其 Groovy 语法脚本并保持原样
   运行。若在 15.9 及以后新建需要使用 Groovy 的配置，请将脚本类型显式设置为
   ``groovy`` 。关于 JavaScript，请参阅 :doc:`scripting-javascript` 。

基本语法
========

变量声明
--------

::

    // 类型推断（def）
    def name = "Fess"
    def count = 100

    // 显式类型指定
    String title = "Document Title"
    int pageNum = 1

字符串操作
----------

::

    // 字符串插值（GString）
    def id = 123
    def url = "https://example.com/doc/${id}"

    // 多行字符串
    def content = """
    This is a
    multi-line string
    """

    // 替换
    title.replace("old", "new")
    title.replaceAll(/\s+/, " ")  // 正则表达式

    // 分割与连接
    def tags = "tag1,tag2,tag3".split(",")
    def joined = tags.join(", ")

    // 大小写转换
    title.toUpperCase()
    title.toLowerCase()

集合操作
----------------

::

    // 列表
    def list = [1, 2, 3, 4, 5]
    list.each { println it }
    def doubled = list.collect { it * 2 }
    def filtered = list.findAll { it > 3 }

    // 映射
    def map = [name: "Fess", version: "15.10"]
    println map.name
    println map["version"]

条件分支
--------

::

    // if-else
    if (data.status == "active") {
        return "有效"
    } else {
        return "无效"
    }

    // 三元运算符
    def result = data.count > 0 ? "有" : "无"

    // Elvis运算符（null合并运算符）
    def value = data.title ?: "无标题"

    // 安全导航运算符
    def length = data.content?.length() ?: 0

循环处理
----------

::

    // for-each
    for (item in items) {
        println item
    }

    // 闭包
    items.each { item ->
        println item
    }

    // 范围
    (1..10).each { println it }

数据存储脚本
======================

数据存储设置中的脚本示例。

.. note::
   在数据存储脚本中，每行 ``字段名=表达式`` 均作为独立的单一表达式求值。
   因此，不能使用 ``import`` 语句、跨多行的 ``def`` 变量声明，以及一次性设置多个字段的多行控制结构（如 ``if`` 块）。
   使用Java类时，请以完全限定类名（FQCN）写成单一表达式，条件分支则在各字段中使用三元运算符（例如： ``url=data.published ? data.url : null`` ）。
   此外，这里使用的变量名 ``data`` 仅为示例，实际变量名取决于所使用的数据存储连接器。详情请参阅 :doc:`../admin/dataconfig-guide` 。

基本映射
------------------

::

    url=data.url
    title=data.title
    content=data.content
    last_modified=data.updated_at

URL生成
---------

::

    // 基于ID的URL生成
    url="https://example.com/article/" + data.id

    // 组合多个字段
    url="https://example.com/" + data.category + "/" + data.slug + ".html"

    // 条件URL
    url=data.external_url ?: "https://example.com/default/" + data.id

内容加工
----------------

::

    // 移除HTML标签
    content=data.html_content.replaceAll(/<[^>]+>/, "")

    // 合并多个字段
    content=data.title + "\n" + data.description + "\n" + data.body

    // 限制长度
    content=data.content.length() > 10000 ? data.content.substring(0, 10000) : data.content

日期处理
----------

::

    // 解析日期（使用FQCN的单一表达式）
    last_modified=new java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss").parse(data.date_string)

    // 从epoch秒转换
    last_modified=new Date(data.timestamp * 1000L)

可用对象
========

脚本中可用的对象因执行上下文而异。

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 上下文
     - 对象
     - 说明
   * - 所有上下文
     - ``container``
     - DI容器。通过 ``container.getComponent("...")`` 访问组件
   * - 计划任务
     - ``executor``
     - 任务执行控制（ ``JobExecutor`` ）。任务停止支持所必需
   * - 数据存储
     - （连接器特定）
     - 各数据存储提供的数据记录变量。变量名取决于连接器
   * - 路径映射
     - ``url`` , ``matcher``
     - 待转换的URL字符串及正则表达式匹配结果（ ``Matcher`` ）。可在带 ``groovy:`` 前缀的替换设置中使用
   * - 文档权重
     - （文档字段）
     - 目标文档的各字段均可作为变量使用（用于条件表达式和权重值表达式）

计划任务脚本
============================

计划任务中使用的Groovy脚本示例。
在计划任务中，``container`` 和 ``executor`` 可用。
将 ``executor`` 传递给任务的 ``execute()`` 方法可启用任务停止控制。

.. note::
   计划任务脚本作为一个完整的Groovy脚本整体求值。
   因此，与数据存储脚本不同，可以使用 ``import`` 语句、多行的 ``def`` 声明及多行控制结构。
   以下「使用Java类」「访问\ |Fess|\ 组件」「错误处理」「调试与日志输出」的示例均基于此完整脚本的上下文。

执行爬取任务
--------------------

::

    return container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor);

条件爬取
----------------

::

    import java.util.Calendar

    def cal = Calendar.getInstance()
    def hour = cal.get(Calendar.HOUR_OF_DAY)

    // 仅在非工作时间爬取
    if (hour < 9 || hour >= 18) {
        return container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor)
    }
    return "Skipped during business hours"

顺序执行多个任务
------------------------

::

    def results = []

    // 更新建议词
    results << container.getComponent("suggestJob").logLevel("info").sessionId("SUGGEST").execute(executor)

    // 执行爬取
    results << container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor)

    return results.join("\n")

使用Java类
================

在Groovy脚本中，可以使用Java标准库和\ |Fess|\ 的类。

日期与时间
----------

::

    import java.time.LocalDateTime
    import java.time.format.DateTimeFormatter

    def now = LocalDateTime.now()
    def formatted = now.format(DateTimeFormatter.ISO_LOCAL_DATE_TIME)

文件操作
------------

::

    import java.nio.file.Files
    import java.nio.file.Paths

    def content = new String(Files.readAllBytes(Paths.get("/path/to/file.txt")))

HTTP通信
--------

::

    import java.net.URL

    def url = new URL("https://api.example.com/data")
    def response = url.text

.. warning::
   访问外部资源会影响性能，
   请将其控制在最小限度。

访问\ |Fess|\ 组件
====================================

可以使用 ``container`` 访问\ |Fess|\ 的组件。

系统帮助器
----------------

::

    def systemHelper = container.getComponent("systemHelper")
    def currentTime = systemHelper.getCurrentTimeAsLong()

获取配置值
------------

::

    def fessConfig = container.getComponent("fessConfig")
    def indexName = fessConfig.getIndexDocumentUpdateIndex()

执行搜索
----------

::

    def searchHelper = container.getComponent("searchHelper")
    // 设置搜索参数并执行搜索

错误处理
==================

``import`` 语句必须放在脚本顶部（不能放在 ``try-catch`` 等块内部）。
可以使用 ``try-catch`` 捕获异常，控制任务的错误行为。

::

    import org.apache.logging.log4j.LogManager

    def logger = LogManager.getLogger("script")

    try {
        return container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor)
    } catch (Exception e) {
        logger.error("Failed to execute crawl job: {}", e.message, e)
        return "Error: " + e.message
    }

调试与日志输出
==================

日志输出
--------

::

    import org.apache.logging.log4j.LogManager

    def logger = LogManager.getLogger("script")

    logger.debug("Debug message: {}", value)
    logger.info("Processing: {}", title)
    logger.warn("Warning: {}", message)
    logger.error("Error: {}", e.message, e)

调试输出
----------------

::

    // 控制台输出（仅限开发时）
    println "data.id = ${data.id}"
    println "data.title = ${data.title}"

最佳实践
==================

1. **保持简单**: 避免复杂逻辑，编写易读的代码
2. **null检查**: 活用 ``?.`` 运算符和 ``?:`` 运算符
3. **异常处理**: 使用适当的try-catch处理意外错误
4. **日志输出**: 输出日志以便于调试
5. **性能**: 最小化外部资源访问

参考信息
========

- `Groovy官方文档 <https://groovy-lang.org/documentation.html>`__
- :doc:`scripting-overview` - 脚本概述
- :doc:`scripting-javascript` - JavaScript 脚本指南（默认脚本语言）
- :doc:`../admin/dataconfig-guide` - 数据存储配置指南
- :doc:`../admin/scheduler-guide` - 调度器配置指南
