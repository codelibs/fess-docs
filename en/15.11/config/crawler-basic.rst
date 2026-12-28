==================================================================
Crawler Configuration: Web, File Server, and Database Crawling
==================================================================

Overview
========

The |Fess| crawler automatically collects content from **websites (web crawling)**, **file servers and shared folders (file crawling over SMB/FTP)**, and **databases and other data sources (database crawling via data store connectors)**, then registers it in the search index.
This guide explains the basic concepts and configuration methods for the crawler.

For database and other data-source crawling, see :doc:`datastore/ds-database` and :doc:`datastore/ds-overview`. To improve relevance across crawled content with hybrid (keyword + semantic) search, see :doc:`rank-fusion`.

Basic Crawler Concepts
=======================

What is a Crawler
-----------------

A crawler is a program that automatically collects content by following links starting from specified URLs or file paths.

The |Fess| crawler has the following features:

- **Multi-protocol support**: HTTP/HTTPS, file systems, SMB, FTP, etc.
- **Scheduled execution**: Periodic automatic crawling
- **Incremental crawling**: Updates only changed content
- **Parallel processing**: Simultaneous crawling of multiple URLs
- **Robots.txt compliance**: Respects robots.txt

Crawler Types
-------------

|Fess| provides the following crawler types depending on the target:

.. list-table:: Crawler Types
   :header-rows: 1
   :widths: 20 40 40

   * - Type
     - Target
     - Use Case
   * - **Web Crawler**
     - Websites (HTTP/HTTPS)
     - Public websites, intranet websites
   * - **File Crawler**
     - File systems, SMB, FTP
     - File servers, shared folders
   * - **Data Store Crawler**
     - Databases
     - RDB, CSV, JSON, and other data sources

Creating Crawl Configurations
==============================

Adding Basic Crawl Configuration
---------------------------------

1. **Access the Admin Console**

   Access ``http://localhost:8080/admin`` in your browser and log in as administrator.

2. **Open Crawler Configuration Screen**

   Select "Crawler" → "Web" or "File System" from the left menu.

3. **Create New Configuration**

   Click the "New" button.

4. **Enter Basic Information**

   - **Name**: Identifier for the crawl configuration (e.g., Corporate Wiki)
   - **URL**: Crawl start URL (e.g., ``https://wiki.example.com/``)
   - **Interval**: Access interval per URL in milliseconds (e.g., 10000)
   - **Thread Count**: Number of parallel crawls (e.g., 5)
   - **Depth**: Link traversal depth (e.g., 3)

5. **Save**

   Click the "Create" button to save the configuration.

Web Crawler Configuration Examples
-----------------------------------

Crawling Internal Intranet Site
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: Corporate Portal
    URL: http://intranet.example.com/
    Crawl Interval: Once per day
    Thread Count: 10
    Depth: blank (unlimited)
    Maximum Access Count: 10000

Crawling Public Website
~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: Product Site
    URL: https://www.example.com/products/
    Crawl Interval: Once per week
    Thread Count: 5
    Depth: 5
    Maximum Access Count: 1000

File Crawler Configuration Examples
------------------------------------

Local File System
~~~~~~~~~~~~~~~~~~

::

    Name: Documents Folder
    URL: file:///home/share/documents/
    Crawl Interval: Once per day
    Thread Count: 3
    Depth: blank (unlimited)

SMB/CIFS (Windows File Share)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Name: File Server
    URL: smb://fileserver.example.com/share/
    Crawl Interval: Once per day
    Thread Count: 5
    Depth: blank (unlimited)

.. note::
   For a server that requires SMB3 encryption, see :ref:`crawler-smb-encryption`.

Authentication Configuration
-----------------------------

To access sites or file servers that require authentication, configure authentication credentials.

1. Select "Crawler" → "Web Authentication" (or "File Authentication" for file servers) in the admin console
2. Click "New"
3. Enter authentication information:

   ::

       Hostname: wiki.example.com
       Port: 443
       Scheme: Basic
       Username: crawler_user
       Password: ********

   .. note::
      The Scheme is selected from Basic / Digest / NTLM / Form. You must also select the target crawl
      configuration in the "Web Config" field (or "File System Config" for file authentication);
      credentials are tied to a crawl configuration.

4. Click "Create"

Running Crawls
==============

Manual Execution
----------------

To run a configured crawl immediately, start the crawler job from the Scheduler menu.

1. Open the "Scheduler" menu
2. Select the "Default Crawler" job
3. Click the "Start Now" button
4. Check the job execution status

.. note::
   The crawl config (Web / File System) list pages do NOT have an individual "Start" button;
   crawls run per scheduler job. The "Default Crawler" job runs against all enabled crawl
   configurations.

.. note::
   Within one job run, the Web and File System crawl configurations are started one at a time, at an
   interval of 5 seconds. The Data Store crawl configurations are started the same way, separately from
   them. The number of configurations that can run at the same time is set by "Concurrent Crawler Config"
   under [System > General] (default: 5); it applies to Web and File System together, and to Data Store
   separately. While that number is reached, the next configuration is started only after a running one
   finishes. When there are many configurations, it takes a while until all of them are running.

.. note::
   A job run loads at most 100 crawl configurations for each of Web, File System, and Data
   Store, counted from the top of the sort order (normally by name) (the default of
   ``page.web.config.max.fetch.size``, ``page.file.config.max.fetch.size``, and
   ``page.data.config.max.fetch.size``). These values are not a number of items per page;
   they cap the total number of configurations that are loaded. When the number of configurations reaches the cap, the configurations beyond it are not crawled, and one WARN line is written to the crawler log, ``fess-crawler.log`` (once per key for each crawler process). Because it is written as soon as the number of loaded configurations equals the cap, it also appears when there are exactly 100 configurations. For example: ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.`` If you create more than 100
   configurations, increase these values in ``fess_config.properties`` (a restart of |Fess|
   is required after the change).

Scheduled Execution
-------------------

To run crawls periodically:

1. Open the "Scheduler" menu
2. Select the "Default Crawler" job
3. Set the schedule expression (Cron format)

   ::

       # Run daily at 2 AM
       0 2 * * *

       # Run every hour at 0 minutes
       0 * * * *

       # Run at 6 PM Monday through Friday
       0 18 * * 1-5

4. Click "Update"

.. note::
   The |Fess| scheduler uses cron4j-style expressions with 5 fields (minute hour day-of-month month
   day-of-week). There is no seconds field and no ``?`` character (unlike Quartz). Day-of-week is
   0 (Sunday) to 6 (Saturday).

Checking Crawl Status
----------------------

To check running crawl status:

1. Open the "Scheduler" menu
2. Check running jobs
3. Check details in logs:

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      The above path is for RPM/DEB package installations. For ZIP deployments, logs are located under the ``logs/`` directory.

Basic Configuration Items
==========================

Restricting Crawl Targets
--------------------------

Restrictions by URL Pattern
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can restrict crawling to specific URL patterns or exclude them.

**Include URL patterns (regular expressions):**

::

    # Crawl only under /docs/
    https://example\.com/docs/.*

**Exclude URL patterns (regular expressions):**

::

    # Exclude specific directories
    .*/admin/.*
    .*/private/.*

    # Exclude specific file extensions
    .*\.(jpg|png|gif|css|js)$

Depth Restriction
~~~~~~~~~~~~~~~~~~

Restrict the depth of link traversal:

- **0**: Start URL only
- **1**: Start URL and pages linked from it
- **blank (unset)**: Unlimited (follow all links)

.. note::
   The admin console "Depth" field accepts only integers >= 0; to crawl with unlimited depth, leave the
   field blank (internally treated as -1, meaning unlimited).

Maximum Access Count
~~~~~~~~~~~~~~~~~~~~

Upper limit on the number of pages to crawl:

::

    Maximum Access Count: 1000

Stops after crawling 1000 pages. Leaving the field blank means unlimited (no cap).

Parallel Crawl Count (Thread Count)
------------------------------------

Specifies the number of URLs to crawl simultaneously.

.. list-table:: Recommended Thread Counts
   :header-rows: 1
   :widths: 40 30 30

   * - Environment
     - Recommended Value
     - Description
   * - Small site (up to 10K pages)
     - 3-5
     - Reduce load on target server
   * - Medium site (10K-100K pages)
     - 5-10
     - Well-balanced setting
   * - Large site (100K+ pages)
     - 10-20
     - High-speed crawling needed
   * - File server
     - 3-5
     - Consider file I/O load

.. warning::
   Increasing thread count too much places excessive load on the crawl target server.
   Set an appropriate value.

.. note::
   The default thread count for new configs is 1 for the Web crawler and 5 for the File crawler.
   The default request interval is 10000 ms for the Web crawler and 1000 ms for the File crawler.

   Each thread waits for the interval after it processes one URL. With the Web crawler defaults
   (one thread, 10000 ms), therefore, at most about 360 URLs can be processed per hour. When you
   crawl a site of several thousand pages or more, increase the number of threads or shorten
   the interval, taking the load on the target server into account.

Crawl Interval
--------------

Specifies the frequency of crawl execution.

::

    # Time specification
    Crawl Interval: 3600000  # Milliseconds (1 hour)

    # Or set in scheduler
    0 2 * * *  # Daily at 2 AM

Crawl Order
-----------

Setting ``config.crawl.order`` in the configuration parameters of a crawling config changes the
order in which URLs are taken from the queue. The value is one of the following component
names.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Value
     - Fetch order
   * - ``sequentialUrlQueueOrder``
     - By descending weight, then by discovery order (default)
   * - ``randomUrlQueueOrder``
     - Random, with a seed fixed per session
   * - ``depthFirstUrlQueueOrder``
     - Deepest URLs first
   * - ``newestFirstUrlQueueOrder``
     - Most recently discovered URLs first
   * - ``weightFirstUrlQueueOrder``
     - By descending weight only, leaving ties to the search engine

Weights are uniform unless a custom ``UrlQueueWeigher`` is installed, so out of the box every
entry ties and ``sequentialUrlQueueOrder`` is, in practice, ordered by discovery order. Weight
is its primary sort key, so installing a weigher changes the fetch order without setting
``config.crawl.order`` at all. ``weightFirstUrlQueueOrder`` differs only in what happens
between entries of equal weight: choose it for a large weighted backlog where only the weight
should decide what is crawled next.

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder`` is not a strict depth-first search. The crawler fetches a batch
of URLs and consumes it before fetching the next one, so deeper URLs found while a batch is
being consumed wait for the following batch. A crawl small enough for its whole queue to fit
in one batch therefore proceeds level by level whichever order is selected.

An unresolvable component name is logged as a warning and the default order is used.

.. note::
   The ``config.crawl.order=sequential`` and ``config.crawl.order=random`` values from earlier versions still work.

Case-Insensitive URLs
-----------------------

Some servers return the same page for URLs that differ only in letter case, such as ``/Docs/Index.html`` and ``/docs/index.html``. By default |Fess| treats them as different URLs and indexes each one as a separate document.

From 15.11, adding the following to the "Config Parameters" of a Web or File crawling config makes |Fess| treat them as one URL:

::

    config.url.ignore.case=true

The default is ``false``. When it is ``true``, |Fess| converts the scheme, host and path of every URL it puts into the crawl queue to lower case: the start URLs (paths), the links found in pages, the children of directories, and redirect targets. Variants of a URL are merged into one URL, and therefore into one document. User information, query string and fragment are kept as written. The ``Allow:`` and ``Disallow:`` rules of robots.txt are also matched ignoring case for that crawling config.

.. warning::
   Enable it only for servers that treat URLs case-insensitively, such as Windows file shares or IIS. On a case-sensitive server, the lower-cased URL may not exist and cannot be fetched.

Keep the following in mind:

- URL filters (included/excluded URLs), path mapping, label regular expressions and the ``url`` field all see the lower-cased URL. Write the patterns in lower case.
- Percent-encoded non-ASCII characters are not case-folded. ``s3:`` and ``gcs:`` URLs are left unchanged because object keys are case-sensitive.
- Documents already indexed under mixed-case URLs are not converted. Delete them on the Search page (System Info > Search) of the admin console and crawl again.
- Data store crawling is not covered. To convert the ``url`` of a data store crawl, use the script of the data store configuration.

File Size Configuration
=======================

You can set upper limits for crawled file sizes.

Maximum File Size to Retrieve
------------------------------

Add the following to "Configuration Parameters" in crawler configuration:

::

    client.maxContentLength=10485760

Retrieves the content of files up to 10MB. Default is unlimited, but the limits of the next section apply as well.

.. note::
   When crawling large files, also adjust memory settings.
   See :doc:`setup-memory` for details.

Maximum File Size to Index
---------------------------

You can set upper limits for indexing sizes by file type.

**Default values:**

- HTML files: 2.5MB
- Other files: 10MB

To change them, set the following keys in ``fess_config.properties``. Both are blank by default, which keeps the values of ``app/WEB-INF/classes/crawler/contentlength.xml``, so you do not need to edit that file.

- ``crawler.document.max.content.length``: the maximum size in bytes of a file or page (blank: 10485760). A MIME type that has an entry of its own, such as ``text/html`` (2621440), keeps that one.
- ``crawler.document.max.content.length.mimetypes``: the maximum size in bytes for MIME types, one ``mimetype=bytes`` per line. These override the entries of ``contentlength.xml``.

**Customization example (20MB in general, 5MB for HTML and 50MB for PDF):**

::

    crawler.document.max.content.length=20971520
    crawler.document.max.content.length.mimetypes=\
    text/html=5242880\n\
    application/pdf=52428800

.. note::
   The two keys are read by ``org.codelibs.fess.crawler.helper.FessContentLengthHelper``, which the ``contentlength.xml`` of |Fess| sets as the class of ``contentLengthHelper``. If you keep your own copy of the file with ``ContentLengthHelper``, the keys are ignored.

.. warning::
   When increasing file sizes to handle, also increase crawler memory settings.

.. note::
   If the extracted text of a document exceeds about 37MB (very large Excel files, for example), the default limits cut the text or skip the document.
   See `Raising the Limit for Very Large Extracted Text`_ for how to raise them. Note that the setting is a JVM system property of OpenSearch, not a setting of ``opensearch.yml``.

Files Over the Maximum Size
---------------------------

A web or file crawl indexes a file or page that is over a maximum size without its content, with the permissions it has, so that it can be found by its name. It writes a warning (``The content is over the maximum length``) to the crawler log and records no failure URL. To record such files as failure URLs and leave them out of the index instead, set the following key in ``fess_config.properties``:

::

    crawler.ignore.max.content.length.exception=false

- A sitemap over the maximum size is a failure with either value. Data store crawls do not use this key.
- A document indexed without its content is read again only when the file changes. After you raise a limit, run a crawl once with "Check Last Modified" of the General screen turned off.

Raising the Limit for Very Large Extracted Text
===============================================

Overview
--------

OpenSearch cannot read a string of more than 50,000,000 characters in a JSON document.
The crawler stores the extracted text of a document in the crawl data index as a base64 string, which is 4/3 times the size of the text in UTF-8,
so an extracted text of about 37MB or more (a very large Excel file, for example) reaches the limit.
A multibyte text takes 3 bytes per character in UTF-8, so it reaches the limit with fewer characters.

By default, |Fess| works within the limit:

- The Tika extractor (Office documents, archives and text) cuts the extracted text at 36,000,000 bytes in UTF-8 (``crawler.document.tika.max.text.bytes``). The text up to there is indexed, and a warning is logged.
- A web or file crawl does not store the crawl data over 37,000,000 bytes (``crawler.data.max.bytes``). A warning is logged, and the document is not indexed.
- If crawl data that OpenSearch cannot read is already stored, the index updater deletes it with a warning, so that one document does not stop the crawl.

Raising the Limit
-----------------

To index larger texts, raise the following four settings together. The examples set the limit to 100MB (104857600).

1. **OpenSearch**: add the following line to ``config/jvm.options`` of OpenSearch (or to the ``OPENSEARCH_JAVA_OPTS`` environment variable, for example in the compose file of the container), and restart all the OpenSearch nodes. It is a JVM system property; written in ``opensearch.yml``, it stops OpenSearch from starting (``unknown setting``).

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **Crawler process**: the crawler also reads the data back, so add the same option to ``jvm.crawler.options`` in ``fess_config.properties`` (see :doc:`setup-memory`). Keep the other default options of the value, and raise ``-Xmx`` as well.

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``crawler.data.max.bytes``: set it in ``fess_config.properties``.

   ::

       crawler.data.max.bytes=74000000

4. ``crawler.document.tika.max.text.bytes``: set it in ``fess_config.properties`` too. A very large Excel file, for example, can also be taken for a zip bomb, which is a text of more than 10,000,000 characters that is more than twice the size of the file (see :doc:`crawler-advanced`), and then only the first 1,000,000 characters of its text are indexed. Raise ``crawler.document.tika.max.compression.ratio`` (default: ``2``) as well.

   ::

       crawler.document.tika.max.text.bytes=72000000
       crawler.document.tika.max.compression.ratio=100

Values to choose
----------------

Base64 makes n bytes into 4 * ceil(n / 3) characters, so keep the following order:

``crawler.document.tika.max.text.bytes`` < ``crawler.data.max.bytes`` <= (limit of ``opensearch.xcontent.string.length.max``) * 3/4

For the 100MB example, 104857600 * 3/4 = 78,643,200, so ``crawler.data.max.bytes`` of 74,000,000 and ``crawler.document.tika.max.text.bytes`` of 72,000,000 leave room for the metadata.
The value of ``opensearch.xcontent.string.length.max`` is an integer up to 2,147,483,647.

.. warning::
   OpenSearch holds a string as big as the limit in memory each time it parses such a document, and the crawler does the same, so raise the heap of OpenSearch and the crawler as well.
   The same limit applies when the document is indexed, so the extracted text that is indexed has to fit in it too.
   The upper limit of the size of the file to crawl is a separate setting (see `Maximum File Size to Index`_).

Word Length Restrictions
=========================

Overview
--------

Long alphanumeric strings or consecutive symbols cause index size increases and performance degradation.
Therefore, |Fess| sets the following restrictions by default:

- **Consecutive alphanumeric characters**: Up to 20 characters
- **Consecutive symbols**: Up to 10 characters

Configuration Method
--------------------

Edit ``fess_config.properties``.

**Default settings:**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**Example: Relaxing restrictions**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   Of a run of ASCII alphanumeric characters longer than the limit, only the first characters up to the limit are indexed.
   With the default ``20``, a search for the whole of a 34-character word, for example, may therefore find nothing.
   If you need to search by long alphanumeric strings as a whole (e.g., serial numbers, tokens, long compound words, long class names),
   increase this value and crawl again. However, index size will increase.

Proxy Configuration
===================

Overview
--------

When crawling external sites from within an intranet, they may be blocked by a firewall.
In such cases, crawl via a proxy server.

Configuration Method
--------------------

Add the following to "Configuration Parameters" in the crawl configuration on the admin console.

**Basic proxy configuration:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**Authenticated proxy:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**SOCKS5 proxy (15.10 and later):**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- Set both ``client.socksProxyHost`` and ``client.socksProxyPort``. If only one of them is set, the crawler connects directly without a proxy.
- The SOCKS proxy is used without authentication.
- The crawler resolves the host name of the site itself and gives the proxy an IP address, so a host name that only the proxy side can resolve fails to connect.
- The setting applies to the default HTTP client (HttpClient 5). 15.9 and earlier ignore these keys and connect directly.

**Exclude specific hosts from proxy:**

Hosts to exclude from proxy are not set in the crawl configuration parameters, but via JVM system properties.
On Linux / macOS, set the ``FESS_NON_PROXY_HOSTS`` environment variable, for example in ``fess.in.sh``.

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

On Windows, add the following line at the end of ``bin\fess.in.bat``. The value contains ``|``, so enclose it in quotation marks.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|127.0.0.1|*.example.com"

If you run |Fess| as a Windows service, register it again after the change with ``bin\service.bat remove`` and ``bin\service.bat install``.

Proxy common to all crawl configurations
-----------------------------------------

To apply a proxy to all crawl configurations that do not set their own ``client.proxyHost`` /
``client.proxyPort``, configure the following in ``fess_config.properties``
(per-config values take precedence):

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

System-wide (JVM) proxy
-------------------------

To route ALL |Fess| HTTP traffic (crawler, SSO, LLM) through a proxy, set environment variables
in ``fess.in.sh`` (Linux/Mac) or ``fess.in.bat`` (Windows). These become JVM system properties
(``-Dhttp.proxyHost`` etc.):

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

On Windows, use ``set`` instead of ``export``. If you write them in the start script, add them before the part that sets up the proxy.

.. code-block:: bat

    set FESS_PROXY_HOST=proxy.example.com
    set FESS_PROXY_PORT=8080

For how to specify hosts to exclude from the proxy on Windows, see "Exclude specific hosts from proxy" above.

.. note::
   FESS_PROXY_HOST / FESS_PROXY_PORT apply to both HTTP and HTTPS. The shell ``http_proxy`` /
   ``https_proxy`` / ``no_proxy`` environment variables are NOT read by the JVM and have no effect.

robots.txt Configuration
=========================

Overview
--------

robots.txt is a file that instructs crawlers whether crawling is allowed.
|Fess| respects robots.txt by default.
Besides the ``Allow:`` and ``Disallow:`` rules, it honors the ``Crawl-delay`` line, and from 15.10 the ``Request-rate`` and ``Visit-time`` lines; see :doc:`rate-limiting`.

Configuration Method
--------------------

To ignore robots.txt, edit ``fess_config.properties``.

::

    crawler.ignore.robots.txt=true

The default value of ``crawler.ignore.robots.txt`` is ``false`` (|Fess| obeys robots.txt). Set it
to ``true`` to ignore robots.txt.

.. warning::
   When crawling external sites, respect robots.txt.
   Ignoring it may place excessive load on servers or violate terms of service.

Robots Meta Tag and X-Robots-Tag Header
---------------------------------------

|Fess| also obeys the robots directives of a page, given in the robots meta tag of an HTML page (``<meta name="robots" content="noindex">``) or in the ``X-Robots-Tag`` response header:

- ``noindex``: the document is not indexed.
- ``nofollow``: the links of the page are not followed.
- ``none``: the same as ``noindex`` and ``nofollow``.

For an HTML page, both the meta tag and the header are read. A document that is not HTML, such as a PDF or an Office file, has no meta tag; from 15.10 it is not indexed when its ``X-Robots-Tag`` header gives ``noindex`` or ``none``.

The value is read directive by directive:

- Separate directives with commas, as in ``noindex, nofollow``. Each directive is compared as a whole, ignoring case and the blanks around it, so a directive with a value such as ``max-image-preview:none`` or ``unavailable_after: ...`` does not count as ``none`` or ``noindex``.
- A value that starts with a name and a colon, such as ``googlebot: noindex``, is a rule for a particular crawler, and the whole value is ignored. A rule addressed to |Fess| by name is not read either; write the directives without a name.
- In an HTML page, directives separated by blanks only (``noindex nofollow``) are read as well.

The crawl does not delete a document that was indexed before the page asked not to be indexed. To remove it from the search results, delete it on the Search page (System Info > Search) of the admin console.

To ignore the robots meta tag and the ``X-Robots-Tag`` header, set the following property in ``fess_config.properties`` (default ``false``):

::

    crawler.ignore.robots.tags=true

To ignore them in one crawl configuration only, add ``config.ignore.robots.tags=true`` to its "Config Parameters". A value there takes precedence over the property, so with ``config.ignore.robots.tags=false`` that configuration obeys the directives even when the property is ``true``.

User-Agent Configuration
=========================

You can change the crawler's User-Agent.

For the Web crawler
--------------------

The Web crawler has a dedicated "User Agent" field in the crawl config edit screen. Enter the
desired user-agent string in that field:

::

    User Agent: MyCompanyCrawler/1.0

.. note::
   In Web crawl configs, specifying ``client.userAgent`` in Config Parameters is overridden by the
   dedicated User Agent field. Always use the dedicated field for the Web crawler.

For the file crawler and others
--------------------------------

Crawlers without a dedicated user-agent field use ``client.userAgent`` in Config Parameters:

::

    client.userAgent=MyCompanyCrawler/1.0

Encoding Configuration
======================

Crawl Data Encoding
-------------------

Configure in ``fess_config.properties``:

::

    crawler.crawling.data.encoding=UTF-8

Filename Encoding
-----------------

Filename encoding for file systems:

::

    crawler.document.file.name.encoding=

Document Character Encoding Detection
-------------------------------------

**HTML (web crawling):**

If the page has a character encoding (``charset``) in a ``<meta>`` element, it is used. ``<meta>`` is searched for in the first 2048 bytes (default) of the page.
If there is no ``<meta>`` specification, the encoding is detected from the leading bytes, using the ``charset`` of the HTTP ``Content-Type`` as a hint.
The ``charset`` of ``Content-Type`` is not adopted when it contradicts the bytes.

The ``<meta>`` specification takes precedence over the BOM. If the two contradict each other, for example a page with a UTF-8 BOM whose ``<meta>`` says Shift_JIS,
the page is read with the ``<meta>`` encoding and the text is garbled. Make ``<meta>`` match the actual encoding.

**Markdown:**

Markdown (``.md``) is not subject to encoding detection. If there is a BOM (UTF-8, UTF-16, UTF-32), it is followed; otherwise the file is read with the
``encoding`` of ``markdownExtractor`` (default ``UTF-8``). Markdown files in an encoding other than UTF-8, such as Shift_JIS or EUC-JP, are therefore garbled unless you set ``encoding``
(a ``.txt`` file with the same content is detected and read correctly). Set ``encoding`` by creating ``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml``
with the following content.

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

The same ``encoding`` value is used for all Markdown files. If Markdown files in different encodings are mixed, unify them to UTF-8.

Crawl Troubleshooting
=====================

Crawl Does Not Start
--------------------

**Checks:**

1. Verify scheduler is enabled

   - Check if "Default Crawler" job is enabled in "Scheduler" menu

2. Verify crawl configuration is enabled

   - Check if target configuration is enabled in crawl configuration list

3. Check logs

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

Crawl Stops Midway
-------------------

**Possible causes:**

1. **Memory shortage**

   - Check for ``OutOfMemoryError`` in ``fess-crawler.log``
   - Increase crawler memory (see :doc:`setup-memory`)

2. **Network errors**

   - Adjust timeouts via Config Parameters:

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` is the connection-establishment timeout and ``client.soTimeout``
     is the data-receive timeout, both in milliseconds.

3. **Crawl target errors**

   - Check if 404 errors are occurring frequently
   - Check error details in logs

Specific Page Not Crawled
--------------------------

**Checks:**

1. **Check URL patterns**

   - Verify page is not matched by exclude URL patterns

2. **Check robots.txt**

   - Check target site's ``/robots.txt``

3. **Check authentication**

   - For pages requiring authentication, verify authentication settings

4. **Depth restriction**

   - Verify link depth does not exceed depth restriction

5. **Maximum access count**

   - Verify maximum access count has not been reached

Slow Crawling
-------------

**Countermeasures:**

1. **Increase thread count**

   - Increase parallel crawl count (but be mindful of target server load)

2. **Exclude unnecessary URLs**

   - Add images and CSS files to exclude URL patterns

3. **Adjust timeout settings**

   - For slow-responding sites, shorten timeout

4. **Increase crawler memory**

   - See :doc:`setup-memory`

Best Practices
==============

Crawl Configuration Recommendations
------------------------------------

1. **Set appropriate thread count**

   Set an appropriate thread count to avoid placing excessive load on target servers.

2. **Optimize URL patterns**

   Exclude unnecessary files (images, CSS, JavaScript, etc.) to
   reduce crawl time and improve index quality.

3. **Set depth restrictions**

   Set appropriate depth based on site structure.
   Leave the Depth field blank (unlimited) only when crawling the entire site.

4. **Set maximum access count**

   Set an upper limit to avoid crawling unexpectedly large numbers of pages.

5. **Adjust crawl interval**

   Set appropriate intervals based on update frequency.

   - Frequently updated sites: Every 1 hour to several hours
   - Infrequently updated sites: Once per day to once per week

Schedule Configuration Recommendations
---------------------------------------

1. **Night execution**

   Execute during low server load times (e.g., 2 AM).

2. **Avoid duplicate execution**

   Configure to start next crawl after previous crawl completes.

3. **Error notifications**

   Configure email notifications for crawl failures.

References
==========

- :doc:`crawler-advanced` - Advanced Crawler Configuration
- :doc:`crawler-thumbnail` - Thumbnail Configuration
- :doc:`setup-memory` - Memory Configuration
- :doc:`admin-logging` - Log Configuration
- :doc:`datastore/ds-overview` - Data Store Crawling Overview (databases and other data sources)
- :doc:`datastore/ds-database` - Database Crawling Configuration
- :doc:`rank-fusion` - Hybrid Search and Rank Fusion
