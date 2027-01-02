==================
Log Configuration
==================

Overview
========

|Fess| outputs multiple log files to record system operation status and error information.
Proper log configuration facilitates troubleshooting and system monitoring.

Log File Types
==============

Main Log Files
--------------

The main log files output by |Fess| are as follows:

.. list-table:: Log File List
   :header-rows: 1
   :widths: 25 75

   * - File Name
     - Contents
   * - ``fess.log``
     - Administration and search screen operation logs, application errors, system events
   * - ``fess-crawler.log``
     - Crawl execution logs, crawl target URLs, retrieved document information, errors
   * - ``fess-suggest.log``
     - Suggest (search suggestions) generation logs, index update information
   * - ``fess-thumbnail.log``
     - Log of the thumbnail generation process
   * - ``fess-chunk.log``
     - Log of the chunk processing process
   * - ``fess-llm.log``
     - LLM/RAG chat related logs
   * - ``searchlog.log``
     - Search logs
   * - ``fess-urls.log``
     - Crawler URL statistics log (output by crawl process)
   * - ``server_?.log``
     - Application server system logs such as Tomcat
   * - ``audit.log``
     - User authentication, login/logout, important operation audit logs

Log File Locations
------------------

**For ZIP installation:**

::

    {FESS_HOME}/logs/

**For RPM/DEB packages:**

::

    /var/log/fess/

Checking Logs During Troubleshooting
-------------------------------------

When problems occur, check logs using the following procedure:

1. **Identify Error Type**

   - Application errors → ``fess.log``
   - Crawl errors → ``fess-crawler.log``
   - Authentication errors → ``audit.log``
   - Server errors → ``server_?.log``

2. **Check Latest Errors**

   ::

       tail -f /var/log/fess/fess.log

3. **Search for Specific Errors**

   ::

       grep -i "error" /var/log/fess/fess.log
       grep -i "exception" /var/log/fess/fess.log

4. **Check Error Context**

   Check logs before and after error occurrence to identify causes.

   ::

       grep -B 10 -A 10 "OutOfMemoryError" /var/log/fess/fess.log

Log Level Configuration
=======================

About Log Levels
----------------

Log levels control the detail of logs to output.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Level
     - Description
   * - ``FATAL``
     - Fatal errors (application cannot continue)
   * - ``ERROR``
     - Errors (some functionality does not work)
   * - ``WARN``
     - Warnings (potential issues)
   * - ``INFO``
     - Information (important events)
   * - ``DEBUG``
     - Debug information (detailed operation logs)
   * - ``TRACE``
     - Trace information (most detailed)

Recommended Log Levels
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Environment
     - Recommended Level
     - Reason
   * - Production
     - ``WARN``
     - Prioritize performance and disk space
   * - Staging
     - ``INFO``
     - Record important events
   * - Development
     - ``DEBUG``
     - Need detailed debug information
   * - Problem Investigation
     - ``DEBUG`` or ``TRACE``
     - Temporarily enable detailed logs

Changing from Admin Console
------------------------------------

The easiest method is changing from the admin console.

1. Log in to the admin console.
2. Select "General" from the "System" menu.
3. Select the desired level in "Log Level".
4. Click the "Update" button.

.. note::
   Log level changes in the admin console only apply to the running instance.
   After restart, the log level reverts to the setting in the start script.
   For permanent changes, edit ``FESS_LOG_LEVEL`` in ``fess.in.sh`` on Linux / macOS, or ``-Dfess.log.level`` in ``fess.in.bat`` on Windows (for a Windows service, see "Configuration via Environment Variables").

Changing via Configuration File
--------------------------------

For more detailed log configuration, edit the Log4j2 configuration file.

Configuration File Location
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **ZIP installation**: ``app/WEB-INF/classes/log4j2.xml``
- **RPM/DEB packages**: ``/usr/share/fess/app/WEB-INF/classes/log4j2.xml``

Crawling, suggest, thumbnail generation and chunk processing run as separate processes, which use ``app/WEB-INF/env/{crawler,suggest,thumbnail,chunk}/resources/log4j2.xml``.

Basic Configuration Examples
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Default log level:**

In the default ``log4j2.xml``, the log level is specified by the variable ``${log.level}``. This variable resolves at startup to the value of ``-Dfess.log.level`` (``FESS_LOG_LEVEL``, default ``warn``).

::

    <Logger name="org.codelibs" level="${log.level}"/>

**Example: Change to DEBUG level**

You can also specify a level directly instead of using the variable.

::

    <Logger name="org.codelibs" level="debug"/>

**Example: Change log level for specific package**

::

    <Logger name="org.codelibs.fess.crawler" level="info"/>
    <Logger name="org.codelibs.fess.ds" level="debug"/>
    <Logger name="org.codelibs.fess.app.web" level="warn"/>

.. warning::
   ``DEBUG`` and ``TRACE`` levels output large amounts of logs.
   Do not use in production environments as it affects disk space and performance.

Configuration via Environment Variables
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can also specify the log level at system startup.
On Linux, set ``FESS_LOG_LEVEL`` in ``fess.in.sh``.

::

    FESS_LOG_LEVEL=debug

The default value is ``warn``.

.. note::
   The Windows ``fess.in.bat`` does not read the ``FESS_LOG_LEVEL`` environment variable. Because the value is written directly as ``-Dfess.log.level=warn``, to change the log level on Windows, edit this line in ``fess.in.bat`` directly.

   ::

       set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.log.level=debug

   In a Windows service registered with ``bin\service.bat``, ``-Dfess.log.level=warn`` in ``FESS_PARAMS`` of ``service.bat`` takes precedence. Edit that one and register the service again.

Crawler Log Configuration
==========================

Crawler logs are output at ``INFO`` level by default.

Configuration from Scheduler
-----------------------------

1. Select "Scheduler" from the "System" menu in the admin console.
2. Open the target crawl job (e.g., Default Crawler).
3. Change ``.logLevel("info")`` in the script to the desired level.

::

    return container.getComponent("crawlJob").logLevel("DEBUG")...

Configurable values:

- ``FATAL``
- ``ERROR``
- ``WARN``
- ``INFO``
- ``DEBUG``
- ``TRACE``

Log Rotation
============

Overview
--------

Log files grow over time, so periodic rotation (generation management) is necessary.

Automatic Rotation with Log4j2
-------------------------------

|Fess| automatically performs log rotation using Log4j2's RollingFileAppender.

Default Configuration
~~~~~~~~~~~~~~~~~~~~~

- **File Size**: Rotate when exceeding 100MB
- **Generations to Keep**: Maximum 10 files for the same date
- **Retention Period**: Compressed files (``*.log.gz``) are deleted at rollover once the specified
  number of days has passed since they were last modified

The default retention periods are as follows. You can change them with the values in
``<Properties>`` in ``log4j2.xml``.

.. list-table::
   :header-rows: 1

   * - Log File
     - Retention Period
     - Property
   * - ``fess.log``, ``fess-crawler.log``, ``fess-urls.log``, ``fess-suggest.log``, ``fess-thumbnail.log``, ``fess-chunk.log``, ``fess-llm.log``
     - 90 days
     - ``backup.max.age``
   * - ``searchlog.log``
     - 90 days
     - ``backup.searchlog.max.age``
   * - ``audit.log``
     - 360 days
     - ``backup.audit.max.age``

The logs of the crawler, suggest, thumbnail generation and chunk processing processes are also deleted by the setting in ``app/WEB-INF/classes/log4j2.xml``, when ``fess.log`` is rotated.

Configuration file example (``log4j2.xml``):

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

Daily Rotation Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For daily rotation instead of size-based:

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

Compression Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~

For automatic compression during rotation:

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

Rotation with logrotate
------------------------

In Linux environments, you can also manage log rotation using logrotate.

Example of ``/etc/logrotate.d/fess``:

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

Configuration explanation:

- ``daily``: Daily rotation
- ``rotate 14``: Keep 14 generations
- ``compress``: Compress old logs
- ``delaycompress``: Don't compress one generation back (application may be writing)
- ``missingok``: Don't error if log file is missing
- ``notifempty``: Don't rotate empty log files
- ``create 0644 fess fess``: New log file permissions and owner

Log Monitoring
==============

In production environments, it is recommended to monitor log files for early error detection.

Log Patterns to Monitor
-----------------------

Important Error Patterns
~~~~~~~~~~~~~~~~~~~~~~~~~

- ``ERROR``, ``FATAL`` level logs
- ``OutOfMemoryError``
- ``Connection refused``
- ``Timeout``
- ``Exception``
- ``circuit_breaker_exception``
- ``Too many open files``

Patterns to Warn On
~~~~~~~~~~~~~~~~~~~

- Frequent ``WARN`` level logs
- ``Retrying``
- ``Slow query``
- ``Queue full``

Index Document Count and Crawl Freshness
----------------------------------------

Logs and job results alone may not reveal that documents in the index are being lost, for example when a site returns errors for every request or when documents expire.
A crawl job can end with ``ok``, and the :doc:`Health API <../api/api-health>` reports the state of the search engine cluster (such as ``GREEN``), not the contents of the index.
The ``Status`` of the crawl completion notification mail does not reflect failures to fetch individual URLs either (see "Notification Mail" in :doc:`../admin/general-guide`).

Check the following two points regularly with external monitoring.

- Number of documents in the index: check ``record_count`` of the search API (:doc:`../api/api-search`) and watch for a sudden drop from the recent value. When you need an exact count, specify ``track_total_hits=true`` and confirm that ``record_count_relation`` is ``EQUAL_TO``.
- Time of the last completed crawl: check the job log (``end_time`` of ``GET /api/admin/joblog/logs``; see :doc:`../api/admin/api-admin-joblog`) and raise an alert if it has not been updated within the expected interval.

Real-Time Monitoring
--------------------

Real-time monitoring with tail command:

::

    tail -f /var/log/fess/fess.log | grep -i "error\|exception"

Simultaneous monitoring of multiple log files:

::

    tail -f /var/log/fess/*.log

Monitoring Tool Examples
-------------------------

**Logwatch**

Periodic log file analysis and reporting.

::

    # Install (CentOS/RHEL)
    yum install logwatch

    # Send daily report
    logwatch --service fess --mailto admin@example.com

**Logstash + OpenSearch + OpenSearch Dashboards**

Real-time log analysis and visualization.

**Fluentd**

Log collection and forwarding.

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

Metrics monitoring and alerting.

Alert Configuration
-------------------

Example notification on error detection:

::

    # Simple email notification script
    tail -n 0 -f /var/log/fess/fess.log | while read line; do
        echo "$line" | grep -i "error\|fatal" && \
        echo "$line" | mail -s "Fess Error Alert" admin@example.com
    done

Log Format
==========

Default Format
--------------

|Fess| default log format:

::

    %d [%t] %-5p %msg%n

Explanation of each element:

- ``%d``: Timestamp
- ``[%t]``: Thread name
- ``%-5p``: Log level (5 character width, left-aligned)
- ``%msg``: Message
- ``%n``: Newline

Custom Format Examples
-----------------------

JSON Format Log Output
~~~~~~~~~~~~~~~~~~~~~~

::

    <PatternLayout>
        <pattern>{"timestamp":"%d{ISO8601}","thread":"%t","level":"%-5p","logger":"%c","message":"%m"}%n</pattern>
    </PatternLayout>

Include More Detailed Information
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    <PatternLayout pattern="%d{ISO8601} [%t] %-5p %c{1.} [%F:%L] - %m%n"/>

Additional information:

- ``%c{1.}``: Abbreviated package name
- ``%F``: File name
- ``%L``: Line number

Performance Impact
==================

Log output affects disk I/O and performance.

Best Practices
--------------

1. **Use WARN level or higher in production**

   Avoid outputting unnecessary detailed logs.

2. **Regularly clean up log files**

   Delete or compress old log files.

3. **Use asynchronous log output**

   Use Log4j2's asynchronous appender to reduce log output overhead.

   ::

       <Async name="AsyncFile">
           <AppenderRef ref="AppFile"/>
       </Async>

4. **Ensure adequate disk space**

   Secure sufficient disk space for log files.

5. **Choose appropriate log level**

   Set log level appropriate for the environment.

Performance Measurement
-----------------------

Measure log output impact:

::

    # Check log output volume
    du -sh /var/log/fess/

    # Log increase per hour
    watch -n 3600 'du -sh /var/log/fess/'

Troubleshooting
===============

Logs Not Being Output
---------------------

**Causes and Solutions:**

1. **Log Directory Permissions**

   ::

       ls -ld /var/log/fess/
       # Change permissions if necessary
       sudo chown -R fess:fess /var/log/fess/
       sudo chmod 755 /var/log/fess/

2. **Disk Space**

   ::

       df -h /var/log
       # If insufficient space, delete old logs
       find /var/log/fess/ -name "*.log.*" -mtime +30 -delete

3. **Log4j2 Configuration File**

   ::

       # Check configuration file syntax
       xmllint --noout /usr/share/fess/app/WEB-INF/classes/log4j2.xml

4. **Check SELinux**

   ::

       # If SELinux is enabled
       getenforce
       # Set context if necessary
       restorecon -R /var/log/fess/

Log Files Become Too Large
---------------------------

1. **Adjust Log Level**

   Set to ``WARN`` or higher.

2. **Check Log Rotation Configuration**

   ::

       # Check log4j2.xml configuration
       grep -A 5 "RollingFile" /usr/share/fess/app/WEB-INF/classes/log4j2.xml

3. **Disable Unnecessary Log Output**

   ::

       # Suppress logs for specific packages
       <Logger name="org.apache.http" level="error"/>

4. **Temporary Measures**

   ::

       # Compress old log files
       gzip /var/log/fess/fess.log.[1-9]

       # Delete old log files
       find /var/log/fess/ -name "*.log.*" -mtime +7 -delete

Cannot Find Specific Logs
--------------------------

1. **Check Log Level**

   If log level is too low, logs won't be output.

   ::

       grep "org.codelibs.fess" /usr/share/fess/app/WEB-INF/classes/log4j2.xml

2. **Check Log File Path**

   ::

       # Check actual log output destination
       ps aux | grep fess
       lsof -p <PID> | grep log

3. **Check Timestamp**

   Verify that system time is correct.

   ::

       date
       timedatectl status

4. **Log Buffering**

   Logs may not be written immediately.

   ::

       # Force log flush
       systemctl reload fess

Logs Have Character Encoding Issues
------------------------------------

1. **Encoding Configuration**

   Specify character encoding in ``log4j2.xml``:

   ::

       <PatternLayout pattern="%d [%t] %-5p %msg%n" charset="UTF-8"/>

2. **Environment Variable Configuration**

   ::

       export LANG=ja_JP.UTF-8
       export LC_ALL=ja_JP.UTF-8

References
==========

- :doc:`admin-log-notification` - Log Notification Configuration
- :doc:`setup-memory` - Memory Configuration
- :doc:`crawler-advanced` - Advanced Crawler Configuration
- :doc:`admin-index-backup` - Index Backup
- `Log4j2 Documentation <https://logging.apache.org/log4j/2.x/>`_
