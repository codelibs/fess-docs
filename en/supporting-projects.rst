==================
Related Projects
==================

Projects Used by |Fess|
=========================

|Fess| is built on top of many open source projects.
The main ones are listed below by purpose. We are grateful to every community behind them.

Search Engine
---------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - OpenSearch
     - Search and indexing engine
     - https://opensearch.org/
   * - Apache Lucene
     - Full-text search library underlying OpenSearch
     - https://lucene.apache.org/

Application Framework
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - LastaFlute
     - Web application framework
     - https://github.com/lastaflute/lastaflute
   * - Lasta Di
     - DI container
     - https://github.com/lastaflute/lasta-di
   * - Lasta Job
     - Job scheduler
     - https://github.com/lastaflute/lasta-job
   * - DBFlute
     - Data access code generation
     - https://github.com/dbflute/dbflute-core
   * - MailFlute
     - Sending email
     - https://github.com/dbflute-session/mailflute
   * - Apache Tomcat
     - Embedded web application server
     - https://tomcat.apache.org/

Crawling and Text Extraction
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - Apache Tika
     - Document type detection and text extraction
     - https://tika.apache.org/
   * - Apache POI
     - Reading Microsoft Office documents
     - https://poi.apache.org/
   * - Apache PDFBox
     - PDF text extraction
     - https://pdfbox.apache.org/
   * - Apache HttpComponents
     - HTTP client
     - https://hc.apache.org/
   * - Playwright
     - Crawling JavaScript-rendered sites with a browser
     - https://playwright.dev/java/
   * - Tesseract OCR
     - Text recognition for images and scanned PDFs (optional)
     - https://github.com/tesseract-ocr/tesseract
   * - JODConverter
     - Document conversion with LibreOffice
     - https://github.com/jodconverter/jodconverter
   * - CommonMark Java
     - Markdown parsing
     - https://github.com/commonmark/commonmark-java

Common Libraries
------------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - Jackson
     - Reading and writing JSON and YAML
     - https://github.com/FasterXML/jackson
   * - Guava
     - General-purpose utilities
     - https://github.com/google/guava
   * - Apache Commons
     - General-purpose utilities
     - https://commons.apache.org/
   * - Apache Log4j
     - Logging
     - https://logging.apache.org/log4j/2.x/
   * - SLF4J
     - Logging facade
     - https://www.slf4j.org/
   * - Handlebars.java
     - Template engine
     - https://github.com/jknack/handlebars.java
   * - OWASP Java HTML Sanitizer
     - HTML sanitization
     - https://github.com/OWASP/java-html-sanitizer
   * - WebAuthn4J
     - Passkey (WebAuthn) authentication
     - https://github.com/webauthn4j/webauthn4j
   * - Bouncy Castle
     - Cryptography
     - https://www.bouncycastle.org/
   * - ICU4J
     - Unicode text processing
     - https://icu.unicode.org/
   * - OrangeSignal CSV
     - Reading and writing CSV
     - https://github.com/orangesignal/orangesignal-csv
   * - Kryo
     - Object serialization
     - https://github.com/EsotericSoftware/kryo

User Interface
----------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - Bootstrap
     - Styling of the search page
     - https://getbootstrap.com/
   * - Popper
     - Popup positioning
     - https://popper.js.org/
   * - Font Awesome
     - Icons
     - https://fontawesome.com/
   * - Apache ECharts
     - Charts in the admin console
     - https://echarts.apache.org/
   * - Vue.js
     - User interface of Fess KOPF
     - https://vuejs.org/
   * - Naive UI
     - UI components of Fess KOPF
     - https://www.naiveui.com/

External Service Integration
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - AWS SDK for Java
     - Access to Amazon S3
     - https://github.com/aws/aws-sdk-java-v2
   * - Google Cloud Java
     - Access to Google Cloud Storage
     - https://github.com/googleapis/google-cloud-java
   * - Ollama
     - Runtime for local LLMs used by the AI search mode
     - https://ollama.com/

Testing
---------

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - JUnit
     - Unit testing
     - https://junit.org/
   * - Testcontainers
     - Integration testing with containers
     - https://testcontainers.com/
   * - REST Assured
     - API testing
     - https://rest-assured.io/

CodeLibs Projects
-------------------

These projects are developed and maintained by CodeLibs together with |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 22 40 38

   * - Project
     - Purpose
     - URL
   * - Fess Crawler
     - Web and file system crawler
     - https://github.com/codelibs/fess-crawler
   * - Fess Suggest
     - Suggest feature
     - https://github.com/codelibs/fess-suggest
   * - fesen-httpclient
     - HTTP REST client for OpenSearch
     - https://github.com/codelibs/fesen-httpclient
   * - CodeLibs corelib
     - Common utilities
     - https://github.com/codelibs/corelib
   * - curl4j
     - cURL-like HTTP client
     - https://github.com/codelibs/curl4j
   * - jcifs
     - SMB/CIFS client (crawling file shares)
     - https://github.com/codelibs/jcifs
   * - NekoHTML
     - HTML parser
     - https://github.com/codelibs/nekohtml
   * - JHighlight
     - Syntax highlighting for source code
     - https://github.com/codelibs/jhighlight
   * - SPNEGO
     - Integrated Windows Authentication (SPNEGO)
     - https://github.com/codelibs/spnego
   * - saml4j
     - SAML 2.0 service provider
     - https://github.com/codelibs/saml4j
   * - Fess KOPF
     - Admin console for OpenSearch (fork of elasticsearch-kopf)
     - https://github.com/codelibs/fess-kopf
   * - fessctl
     - CLI tool that manages |Fess| through the admin API
     - https://github.com/codelibs/fessctl
   * - docker-fess
     - Docker images and Compose files for |Fess|
     - https://github.com/codelibs/docker-fess
