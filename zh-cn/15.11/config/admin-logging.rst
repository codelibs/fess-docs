============
日志配置
============

概述
====

|Fess| 输出多个日志文件以记录系统运行状况和错误信息。
通过适当的日志配置，可以简化故障排除和系统监控。

日志文件类型
==================

主要日志文件
------------------

|Fess| 输出的主要日志文件如下。

.. list-table:: 日志文件列表
   :header-rows: 1
   :widths: 25 75

   * - 文件名
     - 内容
   * - ``fess.log``
     - 管理界面和搜索界面的操作日志、应用程序错误、系统事件
   * - ``fess-crawler.log``
     - 爬取执行时的日志、爬取目标URL、获取的文档信息、错误
   * - ``fess-suggest.log``
     - 建议（搜索候选）生成时的日志、索引更新信息
   * - ``fess-thumbnail.log``
     - 缩略图生成过程的日志
   * - ``fess-chunk.log``
     - 内容分块处理过程的日志
   * - ``fess-llm.log``
     - LLM/RAG聊天相关日志
   * - ``searchlog.log``
     - 搜索日志
   * - ``fess-urls.log``
     - 爬虫URL统计日志（由爬取进程输出）
   * - ``server_?.log``
     - Tomcat等应用服务器的系统日志
   * - ``audit.log``
     - 用户认证、登录/登出、重要操作的审计日志

日志文件位置
------------------

**Zip安装：**

::

    {FESS_HOME}/logs/

**RPM/DEB软件包：**

::

    /var/log/fess/

故障排除时的日志确认
----------------------------------

问题发生时，请按以下步骤确认日志。

1. **识别错误类型**

   - 应用程序错误 → ``fess.log``
   - 爬取错误 → ``fess-crawler.log``
   - 认证错误 → ``audit.log``
   - 服务器错误 → ``server_?.log``

2. **确认最新错误**

   ::

       tail -f /var/log/fess/fess.log

3. **搜索特定错误**

   ::

       grep -i "error" /var/log/fess/fess.log
       grep -i "exception" /var/log/fess/fess.log

4. **确认错误上下文**

   通过确认错误发生前后的日志可以识别原因。

   ::

       grep -B 10 -A 10 "OutOfMemoryError" /var/log/fess/fess.log

日志级别配置
================

什么是日志级别
--------------

日志级别控制输出日志的详细程度。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 级别
     - 说明
   * - ``FATAL``
     - 致命错误（应用程序无法继续）
   * - ``ERROR``
     - 错误（部分功能无法运行）
   * - ``WARN``
     - 警告（潜在问题）
   * - ``INFO``
     - 信息（重要事件）
   * - ``DEBUG``
     - 调试信息（详细的运行日志）
   * - ``TRACE``
     - 跟踪信息（最详细）

推荐日志级别
--------------

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 环境
     - 推荐级别
     - 理由
   * - 生产环境
     - ``WARN``
     - 重视性能和磁盘容量
   * - 预发布环境
     - ``INFO``
     - 记录重要事件
   * - 开发环境
     - ``DEBUG``
     - 需要详细的调试信息
   * - 问题调查时
     - ``DEBUG`` 或 ``TRACE``
     - 临时启用详细日志

从管理界面变更
------------------

最简单的方法是从管理界面变更。

1. 登录管理界面。
2. 从“系统”菜单选择“通用”。
3. 在“日志级别”中选择所需级别。
4. 点击“更新”按钮。

.. note::
   管理界面的日志级别变更仅适用于正在运行的实例。
   重启后将恢复为启动脚本中的设定值。
   要永久变更，请在 Linux / macOS 上编辑 ``fess.in.sh`` 中的 ``FESS_LOG_LEVEL``，在 Windows 上编辑 ``fess.in.bat`` 中的 ``-Dfess.log.level``\ （对于 Windows 服务，请参阅“通过环境变量配置”）。

通过配置文件变更
----------------------

要进行更详细的日志配置，请编辑 Log4j2 的配置文件。

配置文件位置
~~~~~~~~~~~~~~~~~~

- **Zip安装**：``app/WEB-INF/classes/log4j2.xml``
- **RPM/DEB软件包**：``/usr/share/fess/app/WEB-INF/classes/log4j2.xml``

爬取、建议、缩略图生成和内容分块处理作为独立进程运行，这些进程使用 ``app/WEB-INF/env/{crawler,suggest,thumbnail,chunk}/resources/log4j2.xml``。

基本配置示例
~~~~~~~~~~~~~~

**默认日志级别：**

在默认的 ``log4j2.xml`` 中，日志级别由变量 ``${log.level}`` 指定。
该变量在启动时解析为 ``-Dfess.log.level`` （``FESS_LOG_LEVEL``，默认为 ``warn``）的值。

::

    <Logger name="org.codelibs" level="${log.level}"/>

**示例：更改为DEBUG级别**

也可以不使用变量，而直接指定特定的级别。

::

    <Logger name="org.codelibs" level="debug"/>

**示例：更改特定包的日志级别**

::

    <Logger name="org.codelibs.fess.crawler" level="info"/>
    <Logger name="org.codelibs.fess.ds" level="debug"/>
    <Logger name="org.codelibs.fess.app.web" level="warn"/>

.. warning::
   ``DEBUG`` 或 ``TRACE`` 级别会输出大量日志，请勿在生产环境中使用。会影响磁盘容量和性能。

通过环境变量配置
~~~~~~~~~~~~~~~~~~

系统启动时也可以指定日志级别。
在 Linux 环境下，请在 ``fess.in.sh`` 中设置 ``FESS_LOG_LEVEL``\ 。

::

    FESS_LOG_LEVEL=debug

默认值为 ``warn``\ 。

.. note::
   Windows 的 ``fess.in.bat`` 不读取 ``FESS_LOG_LEVEL`` 环境变量。
   由于日志级别以 ``-Dfess.log.level=warn`` 的形式直接写入文件，如需在 Windows 上更改日志级别，请直接编辑 ``fess.in.bat`` 中的该行。

   ::

       set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.log.level=debug

   在通过 ``bin\service.bat`` 注册的 Windows 服务中，``service.bat`` 的 ``FESS_PARAMS`` 里的 ``-Dfess.log.level=warn`` 优先。请编辑该值并重新注册服务。

爬虫日志配置
====================

爬虫日志默认以 ``INFO`` 级别输出。

调度器配置
--------------

1. 从管理界面的“系统”菜单选择“调度器”。
2. 打开目标爬取作业（例如：Default Crawler）。
3. 将脚本中的 ``.logLevel("info")`` 更改为所需级别。

::

    return container.getComponent("crawlJob").logLevel("DEBUG")...

可配置的值：

- ``FATAL``
- ``ERROR``
- ``WARN``
- ``INFO``
- ``DEBUG``
- ``TRACE``

日志轮转
==================

概述
----

日志文件会随时间增大，需要定期轮转（管理历史文件的保留份数）。

Log4j2 自动轮转
-------------------------------

|Fess| 使用 Log4j2 的 RollingFileAppender 自动进行日志轮转。

默认配置
~~~~~~~~~~~~~~~~

- **文件大小**：超过 100MB 时轮转
- **保留份数**：同一日期的文件最多10个
- **保留期限**：压缩后的文件（ ``*.log.gz`` ）自最后修改起超过指定天数后，会在轮转时被删除

保留期限的默认值如下。可以通过 ``log4j2.xml`` 中 ``<Properties>`` 的值进行更改。

.. list-table::
   :header-rows: 1

   * - 日志文件
     - 保留期限
     - 属性
   * - ``fess.log`` 、 ``fess-crawler.log`` 、 ``fess-urls.log`` 、 ``fess-suggest.log`` 、 ``fess-thumbnail.log`` 、 ``fess-chunk.log`` 、 ``fess-llm.log``
     - 90天
     - ``backup.max.age``
   * - ``searchlog.log``
     - 90天
     - ``backup.searchlog.max.age``
   * - ``audit.log``
     - 360天
     - ``backup.audit.max.age``

爬取、建议、缩略图生成和内容分块处理各进程的日志，也按 ``app/WEB-INF/classes/log4j2.xml`` 中的设置，在 ``fess.log`` 轮转时删除。

配置文件示例（``log4j2.xml``）：

::

    <RollingFile name="AppFile"
                 fileName="${log.file.basedir}/${domain.name}.log"
                 filePattern="${log.file.basedir}/${domain.name}${backup.date.suffix}-%i.log.gz">
        <PatternLayout><Pattern>${log.pattern}</Pattern></PatternLayout>
        <Policies>
            <TimeBasedTriggeringPolicy />
            <SizeBasedTriggeringPolicy size="100 MB"/>
        </Policies>
        <DefaultRolloverStrategy fileIndex="max" min="1"
            max="${backup.max.history}" compressionLevel="9">
            <Delete basePath="${log.file.basedir}">
                <!-- the crawler writes fess-urls.log whatever the log name is -->
                <IfAny>
                    <IfFileName glob="${domain.name}*.log.gz" />
                    <IfFileName glob="fess-urls*.log.gz" />
                </IfAny>
                <IfLastModified age="P${backup.max.age}D" />
            </Delete>
        </DefaultRolloverStrategy>
    </RollingFile>

每日轮转配置
~~~~~~~~~~~~~~~~~~~~~~~~

按日而非大小进行轮转：

::

    <RollingFile name="AppFile"
                 fileName="${log.file.basedir}/fess.log"
                 filePattern="${log.file.basedir}/fess.log.%d{yyyy-MM-dd}">
        <PatternLayout pattern="%d [%t] %-5p %msg%n"/>
        <Policies>
            <TimeBasedTriggeringPolicy interval="1" modulate="true"/>
        </Policies>
        <DefaultRolloverStrategy max="30"/>
    </RollingFile>

压缩配置
~~~~~~~~

轮转时自动压缩：

::

    <RollingFile name="AppFile"
                 fileName="${log.file.basedir}/fess.log"
                 filePattern="${log.file.basedir}/fess.log.%d{yyyy-MM-dd}.gz">
        <PatternLayout pattern="%d [%t] %-5p %msg%n"/>
        <Policies>
            <TimeBasedTriggeringPolicy interval="1" modulate="true"/>
        </Policies>
        <DefaultRolloverStrategy max="30"/>
    </RollingFile>

logrotate 轮转
------------------------------

在 Linux 环境中，也可以使用 logrotate 管理日志轮转。

``/etc/logrotate.d/fess`` 示例：

::

    /var/log/fess/*.log {
        daily
        rotate 14
        compress
        delaycompress
        missingok
        notifempty
        create 0644 fess fess
        sharedscripts
        postrotate
            systemctl reload fess > /dev/null 2>&1 || true
        endscript
    }

配置说明：

- ``daily``：每日轮转
- ``rotate 14``：保留14代
- ``compress``：压缩旧日志
- ``delaycompress``：不压缩上一代日志（应用程序可能正在写入）
- ``missingok``：日志文件不存在也不报错
- ``notifempty``：空日志文件不轮转
- ``create 0644 fess fess``：新日志文件的权限和所有者

日志监控
========

生产环境建议监控日志文件以尽早检测错误。

需要监控的日志模式
----------------------

重要错误模式
~~~~~~~~~~~~~~~~~~~~

- ``ERROR``、``FATAL`` 级别日志
- ``OutOfMemoryError``
- ``Connection refused``
- ``Timeout``
- ``Exception``
- ``circuit_breaker_exception``
- ``Too many open files``

应警告的模式
~~~~~~~~~~~~~~~~~~

- ``WARN`` 级别日志频发
- ``Retrying``
- ``Slow query``
- ``Queue full``

索引的文档数与爬取的时效性
--------------------------

仅凭日志和作业结果，有时无法察觉索引中的文档正在不断丢失，例如站点全部返回错误的情况，或文档有效期已过的情况。
这是因为爬取作业可能以 ``ok`` 结束，而且 :doc:`Health API <../api/api-health>` 表示的是搜索引擎集群的状态（例如 ``GREEN`` ），而不是索引的内容。
爬取完成通知邮件中的 ``Status`` 也不会反映个别URL的获取失败（请参阅 :doc:`../admin/general-guide` 中的“通知邮件”）。

请通过外部监控定期确认以下两点。

- 索引的文档数：通过搜索 API（ :doc:`../api/api-search` ）的 ``record_count`` 确认，查看是否较最近的值急剧减少。需要准确的数量时，请指定 ``track_total_hits=true`` ，并确认 ``record_count_relation`` 为 ``EQUAL_TO`` 。
- 最后一次爬取完成的时间：通过作业日志（ ``GET /api/admin/joblog/logs`` 的 ``end_time`` 。请参阅 :doc:`../api/admin/api-admin-joblog` ）确认，如果超过预期间隔仍未更新，则发出警告。

实时监控
----------------

使用 tail 命令实时监控：

::

    tail -f /var/log/fess/fess.log | grep -i "error\|exception"

同时监控多个日志文件：

::

    tail -f /var/log/fess/*.log

监控工具示例
--------------

**Logwatch**

定期分析和报告日志文件。

::

    # 安装（CentOS/RHEL）
    yum install logwatch

    # 每日报告发送
    logwatch --service fess --mailto admin@example.com

**Logstash + OpenSearch + OpenSearch Dashboards**

实时日志分析和可视化。

**Fluentd**

日志收集和转发。

::

    <source>
      @type tail
      path /var/log/fess/fess.log
      pos_file /var/log/fluentd/fess.log.pos
      tag fess.app
      <parse>
        @type multiline
        format_firstline /^\d{4}-\d{2}-\d{2}/
        format1 /^(?<time>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) \[(?<thread>.*?)\] (?<level>\w+)\s+(?<logger>.*?) - (?<message>.*)/
      </parse>
    </source>

**Prometheus + Grafana**

指标监控和告警。

告警配置
------------

错误检测时的通知示例：

::

    # 简单的邮件通知脚本
    tail -n 0 -f /var/log/fess/fess.log | while read line; do
        echo "$line" | grep -i "error\|fatal" && \
        echo "$line" | mail -s "Fess Error Alert" admin@example.com
    done

日志格式
================

默认格式
----------------------

|Fess| 的默认日志格式：

::

    %d [%t] %-5p %msg%n

各元素说明：

- ``%d``：时间戳
- ``[%t]``：线程名
- ``%-5p``：日志级别（5字符宽，左对齐）
- ``%msg``：消息
- ``%n``：换行

自定义格式示例
----------------------

JSON格式输出日志
~~~~~~~~~~~~~~~~~~

::

    <PatternLayout>
        <pattern>{"timestamp":"%d{ISO8601}","thread":"%t","level":"%-5p","logger":"%c","message":"%m"}%n</pattern>
    </PatternLayout>

包含更详细信息
~~~~~~~~~~~~~~~~~~~~~~

::

    <PatternLayout pattern="%d{ISO8601} [%t] %-5p %c{1.} [%F:%L] - %m%n"/>

添加的信息：

- ``%c{1.}``：缩短的包名
- ``%F``：文件名
- ``%L``：行号

性能影响
======================

日志输出会影响磁盘I/O和性能。

最佳实践
------------------

1. **生产环境使用WARN级别以上**

   不输出不必要的详细日志。

2. **定期清理日志文件**

   删除或压缩旧日志文件。

3. **使用异步日志输出**

   使用 Log4j2 的异步附加器减少日志输出开销。

   ::

       <Async name="AsyncFile">
           <AppenderRef ref="AppFile"/>
       </Async>

4. **确保适当的磁盘容量**

   为日志文件确保足够的磁盘容量。

5. **选择适当的日志级别**

   根据环境设置日志级别。

性能测量
------------------

测量日志输出影响：

::

    # 确认日志输出量
    du -sh /var/log/fess/

    # 每小时日志增长量
    watch -n 3600 'du -sh /var/log/fess/'

故障排除
======================

日志未输出
------------------

**原因和对策：**

1. **日志目录权限**

   ::

       ls -ld /var/log/fess/
       # 必要时更改权限
       sudo chown -R fess:fess /var/log/fess/
       sudo chmod 755 /var/log/fess/

2. **磁盘容量**

   ::

       df -h /var/log
       # 容量不足时，删除旧日志
       find /var/log/fess/ -name "*.log.*" -mtime +30 -delete

3. **Log4j2配置文件**

   ::

       # 配置文件语法检查
       xmllint --noout /usr/share/fess/app/WEB-INF/classes/log4j2.xml

4. **SELinux确认**

   ::

       # SELinux启用时
       getenforce
       # 必要时设置上下文
       restorecon -R /var/log/fess/

日志文件过大
------------------------------

1. **调整日志级别**

   请设置为 ``WARN`` 以上。

2. **确认日志轮转配置**

   ::

       # 确认log4j2.xml配置
       grep -A 5 "RollingFile" /usr/share/fess/app/WEB-INF/classes/log4j2.xml

3. **禁用不必要的日志输出**

   ::

       # 抑制特定包的日志
       <Logger name="org.apache.http" level="error"/>

4. **临时处理**

   ::

       # 压缩旧日志文件
       gzip /var/log/fess/fess.log.[1-9]

       # 删除旧日志文件
       find /var/log/fess/ -name "*.log.*" -mtime +7 -delete

找不到特定日志
------------------------

1. **确认日志级别**

   日志级别过低时不会输出。

   ::

       grep "org.codelibs.fess" /usr/share/fess/app/WEB-INF/classes/log4j2.xml

2. **确认日志文件路径**

   ::

       # 确认实际日志输出位置
       ps aux | grep fess
       lsof -p <PID> | grep log

3. **确认时间戳**

   请确认系统时间是否正确。

   ::

       date
       timedatectl status

4. **日志缓冲**

   日志可能不会立即写入。

   ::

       # 强制刷新日志
       systemctl reload fess

日志出现乱码
------------------------

1. **编码配置**

   在 ``log4j2.xml`` 中指定字符编码：

   ::

       <PatternLayout pattern="%d [%t] %-5p %msg%n" charset="UTF-8"/>

2. **环境变量配置**

   ::

       export LANG=ja_JP.UTF-8
       export LC_ALL=ja_JP.UTF-8

参考信息
========

- :doc:`admin-log-notification` - 日志通知配置
- :doc:`setup-memory` - 内存配置
- :doc:`crawler-advanced` - 爬虫高级配置
- :doc:`admin-index-backup` - 索引备份
- `Log4j2 Documentation <https://logging.apache.org/log4j/2.x/>`_
