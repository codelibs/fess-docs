==============================
Advanced Crawler Configuration
==============================

Overview
========

This guide explains advanced configuration for the |Fess| crawler.
For basic crawler configuration, refer to :doc:`crawler-basic`.

.. warning::
   The settings on this page can affect the entire system.
   Thoroughly test any changes before applying them to production environments.

General Settings
================

Configuration File Locations
-----------------------------

Detailed crawler settings are configured in the following files:

- **Main configuration**: ``/etc/fess/fess_config.properties`` (or ``app/WEB-INF/classes/fess_config.properties``)
- **Content length configuration**: ``app/WEB-INF/classes/crawler/contentlength.xml``
- **Component configuration**: ``app/WEB-INF/classes/crawler/container.xml``

.. _config-env-override:

Overriding Settings (JVM Options and Environment Variables)
-----------------------------------------------------------

A setting of ``fess_config.properties`` can be overridden at startup with a JVM option or an environment variable, without editing the file. A setting of ``system.properties`` can be given the same way.

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Target
     - JVM option
     - Environment variable
   * - A key of ``fess_config.properties``
     - ``-Dfess.config.<key>=value``
     - ``FESS_CONFIG_<KEY>``
   * - A key of ``system.properties``
     - ``-Dfess.system.<key>=value``
     - ``FESS_SYSTEM_<KEY>``
   * - A key ``tomcat.<name>`` of ``tomcat_config.properties``
     - ``-Dfess.tomcat.<name>=value``
     - ``FESS_TOMCAT_<NAME>``

The name of the variable is the prefix (``FESS_CONFIG_`` or ``FESS_SYSTEM_``) followed by the key in upper case, with every character other than a letter or a digit replaced by ``_``. For example, ``http.proxy.password`` is ``FESS_CONFIG_HTTP_PROXY_PASSWORD``, ``rag.llm.gemini.api.key`` is ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` and ``rag.llm.name`` is ``FESS_SYSTEM_RAG_LLM_NAME``.

- A key of ``fess_config.properties`` is read from the ``-D`` option, then the environment variable, then ``fess_config.properties``, then the default shipped with |Fess|.
- For a key of ``system.properties``, a value in ``system.properties`` (including one set on Administration > System > General) is used when there is one. The ``-D`` option and the environment variable apply only when ``system.properties`` has no value, and the ``-D`` option takes precedence.
- A key of ``tomcat_config.properties`` is read from the ``-D`` option, then the environment variable, then the file. The variable of ``tomcat.sessionTimeout`` is ``FESS_TOMCAT_SESSIONTIMEOUT``. These options are not repeated on the command line of the processes that |Fess| starts.
- An empty environment variable counts as not set. A ``-D`` option with an empty value does not hide an environment variable that is set.
- The variables are inherited by the processes that |Fess| starts, such as the crawler.
- A setting for which the ``-D`` option is not honoured does not honour the environment variable either.

Pass a secret such as a password or an API key by an environment variable. A ``-D`` option is part of the command line that ``ps`` and ``docker top`` show, and it is repeated on the command line of the crawler, suggest, thumbnail and chunk processes that |Fess| starts. When a secret is passed as a ``-Dfess.config.*`` or ``-Dfess.system.*`` option, |Fess| writes a warning to ``fess.log`` at startup. The warning names the key and the variable, never the value. It covers the keys whose values are masked on Administration > System Info as secrets (for example ``search_engine.password``, ``app.cipher.key`` and ``rag.llm.*.api.key``), and not an option with an empty value. An SSO client ID (``*.client.id``) is sent in the URL of the login redirect and is not a secret, so it is not warned about. The values of the ``FESS_CONFIG_*`` and ``FESS_SYSTEM_*`` variables are masked on Administration > System Info.

Where to set the variable depends on how |Fess| is started:

- Docker: pass it with ``environment:`` in ``compose.yaml`` or ``docker run -e``. ``docker inspect`` shows the value to anyone who can use the Docker socket.
- RPM / DEB packages (systemd): ``/etc/sysconfig/fess`` (``/etc/default/fess`` for DEB) is read as a systemd ``EnvironmentFile``, so add a line ``FESS_CONFIG_<KEY>=value`` without ``export``. The SysV init script passes only a fixed list of variables to |Fess|, so write ``export FESS_CONFIG_<KEY>=value`` there. Make the file readable by ``root`` only.

Default Script
--------------

``crawler.default.script`` was removed in |Fess| 15.9; each document boost rule now selects its own script type on the :doc:`../admin/boostdoc-guide` screen.

HTTP Thread Pool
----------------

HTTP crawler thread pool settings.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.http.thread_pool.size``
     - HTTP thread pool size
     - ``0``

::

    # 0 means auto-configuration
    crawler.http.thread_pool.size=0

Document Processing Settings
=============================

Basic Settings
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.max.site.length``
     - Maximum character length for site name field
     - ``100``
   * - ``crawler.document.site.encoding``
     - Document site encoding
     - ``UTF-8``
   * - ``crawler.document.unknown.hostname``
     - Alternative value for unknown hostname
     - ``unknown``
   * - ``crawler.document.use.site.encoding.on.english``
     - Use site encoding for English documents
     - ``false``
   * - ``crawler.document.append.data``
     - Append data to document
     - ``true``
   * - ``crawler.document.append.filename``
     - Append filename to document
     - ``false``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.max.site.length=100
    crawler.document.site.encoding=UTF-8
    crawler.document.unknown.hostname=unknown
    crawler.document.use.site.encoding.on.english=false
    crawler.document.append.data=true
    crawler.document.append.filename=false

Word Processing Settings
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.max.alphanum.term.size``
     - Maximum alphanumeric word length
     - ``20``
   * - ``crawler.document.max.symbol.term.size``
     - Maximum symbol word length
     - ``10``
   * - ``crawler.document.duplicate.term.removed``
     - Remove duplicate words
     - ``false``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Change maximum alphanumeric length to 50 characters
    crawler.document.max.alphanum.term.size=50

    # Change maximum symbol length to 20 characters
    crawler.document.max.symbol.term.size=20

    # Remove duplicate words
    crawler.document.duplicate.term.removed=true

.. note::
   Increasing ``max.alphanum.term.size`` allows indexing long IDs, tokens, URLs, etc.
   in their complete form, but increases index size.

Character Processing Settings
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.space.chars``
     - Whitespace character definition
     - ``u0009u000A...``
   * - ``crawler.document.fullstop.chars``
     - Period character definition
     - ``u002eu06d4...``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Default values (includes Unicode characters)
    crawler.document.space.chars=u0009u000Au000Bu000Cu000Du001Cu001Du001Eu001Fu0020u00A0u1680u180Eu2000u2001u2002u2003u2004u2005u2006u2007u2008u2009u200Au200Bu200Cu202Fu205Fu3000uFEFFuFFFDu00B6

    crawler.document.fullstop.chars=u002eu06d4u2e3cu3002

Protocol Settings
=================

Supported Protocols
-------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.web.protocols``
     - Web crawl protocols
     - ``http,https``
   * - ``crawler.file.protocols``
     - File crawl protocols
     - ``file,smb,smb1,ftp``
   * - ``crawler.crawling.data.encoding``
     - Crawling data encoding
     - ``UTF-8``

A web crawl follows only the protocols in ``crawler.web.protocols``, and a file crawl follows only the protocols in ``crawler.file.protocols``; in both cases, protocols added by plugins are included. This applies to the start URLs and paths, and also to the URLs that the crawler finds during a crawl and adds to its queue, such as links in documents, sitemap URLs, and redirect destinations. URLs of other protocols that are found during a crawl are skipped, and this is logged only at the DEBUG level. Data store crawls are not affected.

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    crawler.web.protocols=http,https
    crawler.file.protocols=file,smb,smb1,ftp
    crawler.crawling.data.encoding=UTF-8

Environment Variable Parameters
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.data.env.param.key.pattern``
     - Environment variable parameter key pattern
     - ``^FESS_ENV_.*``

::

    # Environment variables starting with FESS_ENV_ can be used in crawl configuration
    crawler.data.env.param.key.pattern=^FESS_ENV_.*

Data Serializer
---------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.data.serializer``
     - Serialization method for crawl data
     - ``kryo``

::

    crawler.data.serializer=kryo

robots.txt Settings
===================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.ignore.robots.txt``
     - Ignore robots.txt
     - ``false``
   * - ``crawler.ignore.robots.tags``
     - Ignore robots meta tags
     - ``false``
   * - ``crawler.ignore.content.exception``
     - Ignore content exceptions
     - ``true``
   * - ``crawler.ignore.zip.bomb.exception``
     - Index a suspected zip bomb with the beginning of its text
     - ``true``
   * - ``crawler.ignore.max.content.length.exception``
     - Index a file or page over the maximum size without its content
     - ``true``

Configuration Example
---------------------

::

    # Ignore robots.txt (not recommended)
    crawler.ignore.robots.txt=false

    # Ignore robots meta tags (including X-Robots-Tag)
    crawler.ignore.robots.tags=false

    # Ignore content exceptions
    crawler.ignore.content.exception=true

.. note::
   A document that the Tika extractor takes for a zip bomb is indexed with the first 1,000,000 characters of its text, or without content when they hold none, and a warning is written to the crawler log. With ``crawler.ignore.zip.bomb.exception=false``, or with ``crawler.ignore.content.exception=false``, it is recorded as a failure URL and is not indexed. The extractor takes a document for a zip bomb when its text is longer than ``crawler.document.tika.max.uncompression.size`` (default: ``10000000``) characters and also longer than ``crawler.document.tika.max.compression.ratio`` (default: ``2``) times the size of the file in bytes.

   A file or page over the maximum size is also indexed without its content. With ``crawler.ignore.max.content.length.exception=false``, it is recorded as a failure URL and is not indexed (see :doc:`crawler-basic`).

.. warning::
   Setting ``crawler.ignore.robots.txt=true`` may violate site terms of service.
   Exercise caution when crawling external sites.

Error Handling Settings
=======================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.failure.url.status.codes``
     - HTTP status codes considered failures (comma-separated)
     - ``404,403,410,401,5xx``

A class such as ``5xx`` stands for all status codes from 500 to 599.

Configuration Example
---------------------

::

    # To stop treating 5xx (500-599) as failure URLs, remove 5xx
    crawler.failure.url.status.codes=404,403,410,401

System Monitoring Settings
===========================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.system.monitor.interval``
     - System monitoring interval (seconds)
     - ``60``

::

    # Monitor system every 30 seconds
    crawler.system.monitor.interval=30

Hot Thread Settings
-------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.hotthread.ignore_idle_threads``
     - Ignore idle threads
     - ``true``
   * - ``crawler.hotthread.interval``
     - Snapshot interval
     - ``500ms``
   * - ``crawler.hotthread.snapshots``
     - Number of snapshots
     - ``10``
   * - ``crawler.hotthread.threads``
     - Number of threads to monitor
     - ``3``
   * - ``crawler.hotthread.timeout``
     - Timeout
     - ``30s``
   * - ``crawler.hotthread.type``
     - Monitoring type
     - ``cpu``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    crawler.hotthread.ignore_idle_threads=true
    crawler.hotthread.interval=500ms
    crawler.hotthread.snapshots=10
    crawler.hotthread.threads=3
    crawler.hotthread.timeout=30s
    crawler.hotthread.type=cpu

Metadata Settings
=================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.metadata.content.excludes``
     - Metadata to exclude
     - ``resourceName,X-Parsed-By...``
   * - ``crawler.metadata.content.image.includes``
     - Metadata to add to the content of an image
     - ``dc:title,dc:description...``
   * - ``crawler.metadata.name.mapping``
     - Metadata name mapping
     - ``title=title:string...``

Configuration Example
---------------------

::

    # Metadata to exclude
    crawler.metadata.content.excludes=resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length

    # Metadata to add to the content of an image (image/*)
    crawler.metadata.content.image.includes=dc:title,dc:description,dc:creator,dc:subject,dc:rights,w:Comments,Exif IFD0:Image Description,Exif IFD0:Artist,Exif IFD0:Copyright,Exif IFD0:Windows XP .*,Exif SubIFD:User Comment,Object Name,Headline,Caption/Abstract,By-line,By-line Title,Credit,Source,Copyright Notice,Sub-location,City,Province/State,Country/Primary Location Name,Special Instructions,tEXt tEXtEntry,iTXt iTXtEntry,zTXt zTXtEntry

    # Metadata name mapping
    crawler.metadata.name.mapping=\
        title=title:string\n\
        Title=title:string\n\
        dc:title=title:string

Metadata names that start with ``tk:``, ``X-TIKA:`` or ``zip:`` are removed by |Fess| before they reach the document, whether or not they are listed in ``crawler.metadata.content.excludes``. They therefore cannot be used in ``crawler.metadata.name.mapping`` or in scripts. Tika 4 also renamed many other metadata names; for the effect on ``crawler.metadata.name.mapping``, see :ref:`upgrade-1510-tika-metadata`.

The metadata of a document whose MIME type is ``image/*`` is added to the content only if its name matches ``crawler.metadata.content.image.includes``, because the other metadata of an image (its size, color profile and camera settings) is of no use for a search. By default, these are the title, description, creator, keywords, comments, copyright and place names of EXIF, XMP and IPTC, the Windows Explorer properties, and the text chunks of a PNG. The other metadata is still extracted, so it can be used in ``crawler.metadata.name.mapping`` and in scripts. ``crawler.metadata.content.excludes`` also applies to the names that the list matches.

HTML Crawler Settings
=====================

XPath Settings
--------------

XPath settings for extracting HTML elements.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.html.content.xpath``
     - Content XPath
     - ``//BODY``
   * - ``crawler.document.html.lang.xpath``
     - Language XPath
     - ``//HTML/@lang``
   * - ``crawler.document.html.digest.xpath``
     - Digest XPath
     - ``//META[@name='description']/@content``
   * - ``crawler.document.html.canonical.xpath``
     - Canonical URL XPath
     - ``//LINK[@rel='canonical'][1]/@href``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Default settings
    crawler.document.html.content.xpath=//BODY
    crawler.document.html.lang.xpath=//HTML/@lang
    crawler.document.html.digest.xpath=//META[@name='description']/@content
    crawler.document.html.canonical.xpath=//LINK[@rel='canonical'][1]/@href

Custom XPath Examples
~~~~~~~~~~~~~~~~~~~~~~

::

    # Extract only specific div element as content
    crawler.document.html.content.xpath=//DIV[@id='main-content']

    # Include meta keywords in digest
    crawler.document.html.digest.xpath=//META[@name='description']/@content|//META[@name='keywords']/@content

These are system-wide settings and apply to every web crawl configuration.

.. note::

   A change applies to documents from the next time they are crawled and indexed.
   When "Check Last Modified" (incremental crawling) is enabled in the General settings, a document
   that has not changed since the last crawl (its ``Last-Modified`` is not newer than the last-modified
   time in the index) is not fetched again on a recrawl, and keeps the content extracted with the old
   XPath. To apply the change to documents already crawled, rebuild the index, for example by deleting
   those documents from the index and crawling again.

To use a different XPath for one crawl configuration, set it in "Configuration Parameters" of the web
crawl configuration as follows. For that crawl configuration, it takes precedence over
``crawler.document.html.*.xpath``. The language and digest can be set the same way with
``field.xpath.default.lang`` and ``field.xpath.default.digest``.

::

    field.xpath.default.content=//DIV[@id='main-content']

HTML Tag Processing
-------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.html.pruned.tags``
     - HTML tags to remove
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
   * - ``crawler.document.html.max.digest.length``
     - Maximum digest length
     - ``120``
   * - ``crawler.document.html.default.lang``
     - Default language
     - (empty)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Add tags to remove
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form

    # Set digest length to 200 characters
    crawler.document.html.max.digest.length=200

    # Set default language to Japanese
    crawler.document.html.default.lang=ja

URL Pattern Filters
-------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.html.default.include.index.patterns``
     - URL patterns to include in index
     - (empty)
   * - ``crawler.document.html.default.exclude.index.patterns``
     - URL patterns to exclude from index
     - ``(?i).*(css|js|jpeg...)``
   * - ``crawler.document.html.default.include.search.patterns``
     - URL patterns to include in search results
     - (empty)
   * - ``crawler.document.html.default.exclude.search.patterns``
     - URL patterns to exclude from search results
     - (empty)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Default exclusion patterns
    crawler.document.html.default.exclude.index.patterns=(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)

    # Index only specific paths
    crawler.document.html.default.include.index.patterns=https://example\\.com/docs/.*

File Crawler Settings
=====================

Basic Settings
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.file.name.encoding``
     - Filename encoding
     - (empty)
   * - ``crawler.document.file.no.title.label``
     - Label for files without title
     - ``No title.``
   * - ``crawler.document.file.ignore.empty.content``
     - Ignore empty content
     - ``false``
   * - ``crawler.document.file.max.title.length``
     - Maximum title length
     - ``100``
   * - ``crawler.document.file.max.digest.length``
     - Maximum digest length
     - ``200``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Process Windows-31J filenames
    crawler.document.file.name.encoding=Windows-31J

    # Label for files without title
    crawler.document.file.no.title.label=No Title

    # Ignore empty files
    crawler.document.file.ignore.empty.content=true

    # Title and digest lengths
    crawler.document.file.max.title.length=200
    crawler.document.file.max.digest.length=500

Content Processing
------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.file.append.meta.content``
     - Append metadata to content
     - ``true``
   * - ``crawler.document.file.append.body.content``
     - Append body to content
     - ``true``
   * - ``crawler.document.file.default.lang``
     - Default language
     - (empty)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.file.append.meta.content=true
    crawler.document.file.append.body.content=true
    crawler.document.file.default.lang=ja

File URL Pattern Filters
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.file.default.include.index.patterns``
     - Patterns to include in index
     - (empty)
   * - ``crawler.document.file.default.exclude.index.patterns``
     - Patterns to exclude from index
     - (empty)
   * - ``crawler.document.file.default.include.search.patterns``
     - Patterns to include in search results
     - (empty)
   * - ``crawler.document.file.default.exclude.search.patterns``
     - Patterns to exclude from search results
     - (empty)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Index only specific extensions
    crawler.document.file.default.include.index.patterns=.*\\.(pdf|docx|xlsx|pptx)$

    # Exclude temp folders
    crawler.document.file.default.exclude.index.patterns=.*/temp/.*

MIME Type Detection Override
----------------------------

By default, |Fess| uses Apache Tika for content-based MIME type detection.
In some cases, content-based detection can produce incorrect results.
For example, Oracle SQL files starting with ``REM`` comments may be misdetected
as batch files (``application/x-bat``) because the ``REM`` keyword matches
the batch file magic pattern.

The ``crawler.document.mimetype.extension.overrides`` property allows you to
override MIME type detection based on file extensions, bypassing content-based detection
for specific file types.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.mimetype.extension.overrides``
     - Extension-to-MIME-type override mappings (one per line, format: ``.ext=mime/type``)
     - (empty)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Override MIME type detection for SQL files
    crawler.document.mimetype.extension.overrides=\
    .sql=text/x-sql\n\
    .plsql=text/x-plsql\n\
    .pls=text/x-plsql

Each line contains a mapping in the format ``.ext=mime/type``.
Multiple mappings are separated by ``\n`` (newline).
The extension matching is case-insensitive (``.SQL`` and ``.sql`` are treated the same).

.. note::
   When a file extension matches an entry in this map, the configured MIME type
   is returned immediately without performing content-based detection.
   Files with extensions not in the map continue to use normal Tika detection.

Cache Settings
==============

Document Cache
--------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``crawler.document.cache.enabled``
     - Enable document cache
     - ``true``
   * - ``crawler.document.cache.max.size``
     - Maximum cache size (bytes)
     - ``2621440`` (2.5MB)
   * - ``crawler.document.cache.supported.mimetypes``
     - MIME types to cache
     - ``text/html``
   * - ``crawler.document.cache.html.mimetypes``
     - MIME types to treat as HTML
     - ``text/html``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    # Enable document cache
    crawler.document.cache.enabled=true

    # Set cache size to 5MB
    crawler.document.cache.max.size=5242880

    # MIME types to cache
    crawler.document.cache.supported.mimetypes=text/html,application/xhtml+xml

    # MIME types to treat as HTML
    crawler.document.cache.html.mimetypes=text/html,application/xhtml+xml

.. note::
   Enabling cache displays cache links in search results,
   allowing users to reference content as it was at crawl time.

JVM Options
===========

You can configure JVM options for the crawler process.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``jvm.crawler.options``
     - Crawler JVM options
     - ``-Xms128m``, ``-Xmx512m``, ...

Default Settings
----------------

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
   The above shows only the main options. The actual defaults include approximately 40 options covering jcifs SMB timeouts, Netty settings, Log4j configuration, detailed G1GC settings, PDFBox settings, etc.
   See ``fess_config.properties`` for the complete default values.
   When customizing, change only the required options and keep the other defaults.

.. note::
   Write one option per line and end each line with ``\n\``. ``\n`` is the separator and the trailing ``\`` continues the value on the next line. ``...`` stands for lines left out here.
   |Fess| splits the value at ``\n`` and passes each element to the JVM as a single argument. If you separate options with spaces, as in ``-Xms128m -Xmx512m``, the whole text becomes one argument, the JVM does not start and the crawl does not run.
   Setting this property replaces all of the default options, so keep the defaults from ``fess_config.properties`` and rewrite only the lines you want to change.

Key Options Explained
----------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``-Xms128m``
     - Initial heap size (128MB)
   * - ``-Xmx512m``
     - Maximum heap size (512MB)
   * - ``-XX:MaxMetaspaceSize=128m``
     - Maximum Metaspace size (128MB)
   * - ``-XX:+UseG1GC``
     - Use G1 garbage collector
   * - ``-XX:MaxGCPauseMillis=60000``
     - GC pause time goal (60 seconds)
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - Disable heap dump on OutOfMemory

Custom Configuration Examples
------------------------------

The examples below show only the lines of the default value that you rewrite. Leave all other lines unchanged.

**For crawling large files:**

::

    -Xms256m\n\
    -Xmx2g\n\
    -XX:MaxMetaspaceSize=256m\n\

**For debugging:**

::

    -XX:+HeapDumpOnOutOfMemoryError\n\
    -XX:HeapDumpPath=/tmp/crawler_dump.hprof\n\

Replace the default ``-XX:-HeapDumpOnOutOfMemoryError`` line with these two lines.

For details, see :doc:`setup-memory`.

.. _crawler-smb-encryption:

SMB Client Settings
-------------------

The SMB client of the crawler (``smb://``) reads its ``jcifs.*`` settings only from the JVM system properties of the crawler process. Set them as ``-D`` options in ``jvm.crawler.options``, as the default value does for the SMB timeouts. A ``jcifs.*`` line in the "Config Parameters" of a file crawl configuration does not reach the SMB client.

**For a server that requires SMB3 encryption:**

With the default settings the client does not offer encryption, so a share that requires it, because the whole server requires encryption (for example Samba with ``server smb encrypt = required``) or because the share itself does, cannot be crawled: the crawl fails with ``SmbAuthException: Access is denied.`` and nothing of it is indexed. Add the following line to the value of ``jvm.crawler.options`` and keep the other lines:

::

    -Djcifs.client.encryptionEnabled=true\n\

The client then offers encryption. It encrypts the sessions and shares for which the server asks for it, including a server that only prefers it (Samba with ``server smb encrypt = desired``), and reads the other servers without encryption as before. The option applies to every file crawl configuration.

With this option, access without an account (no file authentication) to a server with ``server smb encrypt = desired`` fails: a guest share that can be read this way without the option then fails with ``Encryption is required but no session key is available``. Set a file authentication with an account for such a server.

To encrypt every SMB connection from the start, use the following line instead:

::

    -Djcifs.client.encryptionRequired=true\n\

A connection that cannot be encrypted then fails instead of falling back to cleartext: a server or a protocol version without SMB3 encryption, and an anonymous session.

The thumbnail job reads the files in a process of its own, started with ``jvm.thumbnail.options``. If thumbnails are generated for files on such a share, add the line you added to ``jvm.crawler.options`` to that option, too.

A file downloaded from the search results is read by the process of the |Fess| server itself. For files on a share that requires encryption, also add the option you chose, without ``\n\``, to ``FESS_JAVA_OPTS``: in ``bin/fess.in.sh`` (``bin\fess.in.bat`` on Windows), or, for Docker, in the ``FESS_JAVA_OPTS`` environment variable of the container.

``smb1://`` uses SMB1, which has no encryption.

Performance Tuning
==================

Optimizing Crawl Speed
----------------------

**1. Adjust Thread Count**

Increase parallel crawl count to improve crawl speed.

::

    # Adjust thread count in crawl configuration on admin console
    Thread Count: 10

However, be mindful of load on target servers.

**2. Adjust Timeouts**

For slow-responding sites, adjust timeouts.

::

    # Add to "Configuration Parameters" in crawl configuration
    client.connectionTimeout=10000
    client.soTimeout=30000

**3. Exclude Unnecessary Content**

Excluding images, CSS, JavaScript files, etc. improves crawl speed.

::

    # Exclude URL patterns
    .*\.(jpg|jpeg|png|gif|css|js|ico)$

**4. Retry Settings**

The HTTP crawl retry count (default 5) and retry interval (default 500 ms) are built-in fixed values and cannot be changed via the "Config Parameters" field of a crawl configuration. To reduce time spent waiting on unresponsive URLs, adjust the timeouts described above or exclude unnecessary URLs.

Optimizing Memory Usage
------------------------

**1. Adjust Heap Size**

Rewrite the ``-Xms128m`` and ``-Xmx512m`` lines of the default value as follows.

::

    -Xms256m\n\
    -Xmx1g\n\

**2. Adjust Cache Size**

::

    # 1MB
    crawler.document.cache.max.size=1048576

**3. Skip the Content of Large Files**

::

    # Add to "Configuration Parameters" in crawl configuration
    client.maxContentLength=10485760

A larger file is indexed by its name, without its content (see :doc:`crawler-basic`).

For details, see :doc:`setup-memory`.

Improving Index Quality
------------------------

**1. Optimize XPath**

Exclude unnecessary elements (navigation, ads, etc.).

::

    crawler.document.html.content.xpath=//DIV[@id='main-content']
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form,iframe

**2. Optimize Digest**

::

    crawler.document.html.max.digest.length=200

**3. Metadata Mapping**

::

    crawler.metadata.name.mapping=\
        title=title:string\n\
        description=digest:string\n\
        keywords=label:string

Troubleshooting
===============

Memory Shortage
---------------

**Symptoms:**

- ``OutOfMemoryError`` recorded in ``fess-crawler.log``
- Crawling stops midway

**Solutions:**

1. Increase crawler heap size by rewriting the ``-Xms`` and ``-Xmx`` lines of the default value of ``jvm.crawler.options``

   ::

       -Xms256m\n\
       -Xmx2g\n\

2. Reduce parallel thread count

3. Exclude large files

For details, see :doc:`setup-memory`.

Slow Crawling
-------------

**Symptoms:**

- Crawling takes too long
- Frequent timeouts

**Solutions:**

1. Increase thread count (be mindful of target server load)

2. Adjust timeouts

   ::

       client.connectionTimeout=5000
       client.soTimeout=10000

3. Exclude unnecessary URLs

Specific Content Cannot Be Extracted
-------------------------------------

**Symptoms:**

- Page text not extracted correctly
- Important information not included in search results

**Solutions:**

1. Check and adjust XPath

   ::

       crawler.document.html.content.xpath=//DIV[@class='content']

2. Check pruned tags

   ::

       crawler.document.html.pruned.tags=script,style

3. For content dynamically generated by JavaScript, consider alternative methods (API crawling, etc.)

Character Encoding Issues
--------------------------

**Symptoms:**

- Character encoding issues in search results
- Specific languages not displayed correctly

**Solutions:**

1. Check encoding settings

   ::

       crawler.document.site.encoding=UTF-8
       crawler.crawling.data.encoding=UTF-8

2. Configure filename encoding

   ::

       crawler.document.file.name.encoding=Windows-31J

3. Check logs for encoding errors

   ::

       grep -i "encoding" /var/log/fess/fess-crawler.log

Best Practices
==============

1. **Verify in Test Environment**

   Thoroughly test in a test environment before applying to production.

2. **Gradual Adjustments**

   Don't change settings drastically at once; adjust gradually and verify effectiveness.

3. **Monitor Logs**

   After changing settings, monitor logs to check for errors or performance issues.

   ::

       tail -f /var/log/fess/fess-crawler.log

4. **Backups**

   Always back up configuration files before making changes.

   ::

       cp /etc/fess/fess_config.properties /etc/fess/fess_config.properties.bak

5. **Documentation**

   Document the settings you changed and the reasons why.

S3/GCS Crawler Configuration
============================

S3 Crawler
----------

.. note::
   Amazon S3 and S3-compatible storage support comes from the ``fess-storage-s3`` plugin, which
   is not part of the distribution. Install it from the System > Plugin page in the
   admin console, or with ``bin/fess-setup install plugin fess-storage-s3``.

Configuration for crawling S3 and S3-compatible storage (such as shelfgate).
Add the following to "Configuration Parameters" in the file crawl settings.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parameter
     - Description
     - Default
   * - ``client.endpoint``
     - S3 endpoint URL
     - (Required)
   * - ``client.accessKey``
     - Access key
     - (Required)
   * - ``client.secretKey``
     - Secret key
     - (Required)
   * - ``client.region``
     - AWS region
     - ``us-east-1``
   * - ``client.maxContentLength``
     - Maximum size (bytes) of objects to fetch. A larger object is indexed without its content (see ``crawler.ignore.max.content.length.exception``)
     - (unlimited)
   * - ``client.maxCachedContentSize``
     - Maximum size (bytes) cached in memory; larger content uses a temporary file
     - ``1048576`` (1MB)
   * - ``client.accessTimeout``
     - Access timeout (seconds). Disabled when not set
     - (unlimited)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=AKIAIOSFODNN7EXAMPLE
    client.secretKey=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client.region=ap-northeast-1

GCS Crawler
-----------

.. note::
   Google Cloud Storage support comes from the ``fess-storage-gcs`` plugin, which is not part of
   the distribution. Install it from the System > Plugin page in the admin console,
   or with ``bin/fess-setup install plugin fess-storage-gcs``.

Configuration for crawling Google Cloud Storage.
Add the following to "Configuration Parameters" in the file crawl settings.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parameter
     - Description
     - Default
   * - ``client.projectId``
     - Google Cloud project ID
     - (Required)
   * - ``client.credentialsFile``
     - Service account JSON file path
     - (Optional)
   * - ``client.endpoint``
     - Custom endpoint
     - (Optional)
   * - ``client.maxContentLength``
     - Maximum size (bytes) of objects to fetch. A larger object is indexed without its content (see ``crawler.ignore.max.content.length.exception``)
     - (unlimited)
   * - ``client.maxCachedContentSize``
     - Maximum size (bytes) cached in memory; larger content uses a temporary file
     - ``1048576`` (1MB)
   * - ``client.accessTimeout``
     - Access timeout (seconds). Disabled when not set
     - (unlimited)

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    client.projectId=my-gcp-project
    client.credentialsFile=/etc/fess/gcs-credentials.json

.. note::
   If ``credentialsFile`` is omitted, the ``GOOGLE_APPLICATION_CREDENTIALS`` environment variable is used.

Crawling Dynamic Content (Playwright)
=====================================

Pages rendered by JavaScript (such as SPAs) return only the pre-rendered HTML to
the ordinary HTTP crawler, so their body text is never indexed. The Playwright
crawler renders the page in a headless browser first and then retrieves the
content.

Enabling
--------

Add the following to the "Configuration Parameters" of a web crawling
configuration.

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*

The part after ``playwright:`` is a regular expression for the URLs to retrieve
with Playwright. In the example above, every HTTP/HTTPS URL is retrieved with
Playwright. To use Playwright for specific sites only, specify them as follows.

::

    client.crawlerClients=playwright:https://example\.com/app/.*

.. note::
   The Playwright browser binaries are not included in the |Fess| package.
   They are downloaded on the first crawl, so in an environment without
   external network access, install them in advance as the OS user that runs
   the crawler.

   ::

       npx playwright install --with-deps

.. note::
   From 15.9, the Node.js executable that Playwright runs is no longer part of the
   |Fess| package either. Install it with the command below; ``bin/fess.in.sh``
   discovers it and passes ``PLAYWRIGHT_NODEJS_PATH`` to the crawler process.

   ::

       $ bin/fess-setup install nodejs

   To use a Node.js from elsewhere, set ``PLAYWRIGHT_NODEJS_PATH`` in
   ``bin/fess.in.sh`` to the full path of the executable. Playwright does not
   consult ``PATH``.

Configuration Parameters
------------------------

The following parameters are written in the "Configuration Parameters" of a
crawling configuration with the ``client.`` prefix.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parameter
     - Description
     - Default
   * - ``client.renderedState``
     - The load state to wait for before retrieving the content. Specify ``LOAD``, ``DOMCONTENTLOADED`` or ``NETWORKIDLE`` in uppercase
     - ``NETWORKIDLE``
   * - ``client.renderedStateTimeout``
     - The limit for waiting for ``renderedState`` (milliseconds). Zero or less uses the Playwright default (30000)
     - ``0``
   * - ``client.navigationTimeout``
     - The limit for a navigation (milliseconds). Zero or less uses the Playwright default (30000)
     - (not set)
   * - ``client.contentWaitDuration``
     - Additional wait after reaching ``renderedState`` and before retrieving the content (milliseconds)
     - ``0``
   * - ``client.sharedClient``
     - Share the Playwright worker (browser) across all clients
     - ``false``
   * - ``client.blockedResourceTypes``
     - Resource types the browser must not fetch (comma-separated)
     - (empty)
   * - ``client.ignoreHttpsErrors``
     - Ignore HTTPS certificate validation errors
     - ``false``
   * - ``client.proxyBypass``
     - Hosts that bypass the proxy (comma-separated)
     - (empty)

.. note::
   A page that moves itself to another page with ``location.replace(...)`` or ``<meta http-equiv="refresh" content="0;url=...">`` is handled like a redirect: the destination is checked against the URL filters of the crawling configuration and indexed under its own URL, and a destination outside the crawl is skipped without a failure URL. A redirect that fires after ``client.renderedState`` has been reached (for example a timer of a few seconds with ``NETWORKIDLE``) indexes the page as it was before the redirect; ``client.contentWaitDuration`` can cover that.

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*
    client.renderedState=NETWORKIDLE
    client.renderedStateTimeout=20000
    client.navigationTimeout=60000
    client.contentWaitDuration=1000
    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

.. note::
   The user agent and the request headers configured in the crawling
   configuration are used as they are. Common parameters such as
   ``client.proxyHost``, ``client.proxyPort`` and ``client.maxContentLength``
   are applied to the browser as well.
   Web authentication is handled differently in part; see :doc:`../admin/webauth-guide`.

.. note::
   One Playwright client uses one browser page, and requests to it are
   processed serially. Increasing the number of threads in the crawling
   configuration does not make retrieval with Playwright proportionally faster.

Items Configurable Only in the DI Definition
--------------------------------------------

The following items cannot be changed from the "Configuration Parameters". To
change them, create
``app/WEB-INF/classes/crawler/client+playwrightClient.xml`` and redefine the
``playwrightClient`` component.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Property
     - Description
     - Default
   * - ``browserName``
     - The browser to use: ``chromium``, ``firefox`` or ``webkit``
     - ``chromium``
   * - ``launchOptions``
     - Browser launch options (``BrowserType.LaunchOptions``)
     - ``headless=true``
   * - ``newContextOptions``
     - Browser context options (``Browser.NewContextOptions``)
     - (none)
   * - ``downloadTimeout``
     - The limit for waiting for a file download (seconds)
     - ``15``
   * - ``closeTimeout``
     - The limit for waiting for the browser teardown (seconds)
     - ``15``

Configuration Example
~~~~~~~~~~~~~~~~~~~~~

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
   Redefining ``playwrightClient`` replaces the component definition from the
   plugin's ``crawler/client++.xml`` entirely. Properties you do not write
   revert to their defaults, so write every property you need, as in the
   example above. Do not simply copy ``crawler/client++.xml`` into place
   either: the same component would be registered twice and startup would
   fail.

.. warning::
   ``downloadTimeout`` and ``closeTimeout`` are in seconds, whereas
   ``navigationTimeout``, ``renderedStateTimeout`` and ``contentWaitDuration``
   are in milliseconds. Take care not to confuse them.

Blocking Unnecessary Resources
------------------------------

``client.blockedResourceTypes`` takes a comma-separated list of the resource
types the browser must not fetch. The values are Playwright resource types
(``stylesheet``, ``image``, ``media``, ``font``, ``script``, ``texttrack``,
``xhr``, ``fetch``, ``eventsource``, ``websocket``, ``manifest``, ``other``,
``ping``, ``cspreport`` and ``beacon``). By default nothing is blocked.

``image``, ``media``, ``font``, ``ping``, ``beacon`` and ``cspreport`` are the
safe set. The last three are beacon-style tracker traffic that nothing on the
page reads back.

::

    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

Specify only the types a crawl does not read. Fetching fewer of the resources
that a page needs only for display (such as images and fonts) reduces both the time a crawl takes and the
amount of data transferred.

.. warning::
   Do not specify ``document``. Retrieving the page itself would be blocked and
   the crawl could not proceed, so it is ignored with a warning.

.. note::
   A type that is not in the list above is also warned about. A plural typo such
   as ``images`` matches no request, so it blocks nothing. The list is the union
   of what the three browser engines report, so some types are never reported by
   the browser in use: ``texttrack`` is reported by Chromium only, and WebKit
   reports neither ``media`` nor ``manifest``. Specifying a type that is not
   reported simply blocks nothing.

.. note::
   Blocking ``script`` or ``xhr`` stops JavaScript from rendering the page,
   which defeats the purpose of using Playwright. It is useful for a crawl that
   targets server-side rendered pages only, but normally choose from the safe
   set listed above.

Changes in 15.8
---------------

When upgrading from 15.7 or earlier, the behavior of the Playwright crawler has
changed as follows.

- **User agent**: The user agent of the crawling configuration is now actually
  sent by the browser. In 15.7 and earlier, the browser default
  ``HeadlessChrome/...`` was sent. On sites that vary their response by user
  agent, the retrieved content may change.

- **Request headers**: The request headers of the crawling configuration are
  now applied to the browser. When the same header name appears more than once,
  the values are joined into a single comma-separated value.

- **Downloads via a redirect**: The recorded URL is now the redirect target
  (the URL that actually returned the file). If the redirect target is a URL
  outside the crawling scope, it is excluded as out of scope.

- **Waiting for** ``renderedState``: A timeout while waiting is no longer
  treated as a failure; the content that had been loaded at that point is used
  as it is. Pages that never reach ``NETWORKIDLE`` can also be indexed.

- **Specifying timeouts**: ``client.navigationTimeout`` and
  ``client.renderedStateTimeout``, which limit the time to load the whole page,
  have been added. ``client.connectionTimeout`` and ``client.soTimeout`` are
  per-socket timeouts and are not applied to the browser.

References
==========

- :doc:`crawler-basic` - Basic Crawler Configuration
- :doc:`crawler-thumbnail` - Thumbnail Configuration
- :doc:`setup-memory` - Memory Configuration
- :doc:`admin-logging` - Log Configuration
- :doc:`search-advanced` - Advanced Search Settings
