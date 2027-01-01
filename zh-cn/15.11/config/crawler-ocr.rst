==================================
OCR（图像文字识别）配置
==================================

概述
====

|Fess| 使用 Apache Tika 从文档中提取文本。
Tika 的 Tesseract OCR 解析器已包含在 |Fess| 中。启用后，可以识别图像和扫描版 PDF 中的文字，并将其作为搜索对象。

满足以下两个条件时，将执行 OCR。

- 运行 |Fess| 爬虫进程的主机上已安装 ``tesseract`` 命令
- |Fess| 中已启用 OCR（对所有爬取配置的 ``crawler.document.ocr.enabled``，或对单个爬取配置的指定，见下文）

OCR 默认处于禁用状态。
如果未安装 ``tesseract``，|Fess| 会跳过 OCR，不会报错。

OCR 的对象
==========

启用 OCR 后，以下内容将成为 OCR 的处理对象。

- 图像文件（PNG、JPEG、TIFF、GIF、BMP、WebP 等）
- 由 Tika 处理的文档中嵌入的图像（Office 文件等）
- 文本层为空的 PDF（扫描版 PDF）

扫描版 PDF 的处理
-----------------

|Fess| 通常使用 PDFBox 从 PDF 中提取文本。
启用 OCR 且 PDFBox 完全无法从 PDF 中获取文本时，|Fess| 会通过 Tika 重新提取该 PDF。
此时 Tika 会将页面转换为图像并执行 OCR。

.. note::
   已包含文本的 PDF 不会成为 OCR 的对象。
   只有部分页面是扫描图像的 PDF（混合 PDF）不在对象范围内。

安装 Tesseract
==============

在运行 |Fess| 的主机上安装 Tesseract。
要识别日文文字，还需要日文的训练数据（traineddata）。

``tesseract`` 命令（以及使用时的 ImageMagick）必须能在 |Fess| 爬虫进程的 ``PATH`` 中找到。``tesseract`` 的路径不能再在 ``tika.xml`` 中设置，因为 |Fess| 15.11 不会读取该文件。

Debian / Ubuntu::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-jpn

RHEL / Rocky Linux / AlmaLinux（请先启用 EPEL）::

    $ sudo dnf install tesseract tesseract-langpack-jpn

可以通过以下命令确认已安装的语言::

    $ tesseract --list-langs

启用 OCR
========

在 ``fess_config.properties`` 中设置以下属性。

- ZIP 版： ``app/WEB-INF/classes/fess_config.properties``
- RPM/DEB 版： ``/etc/fess/fess_config.properties``

::

    # 启用 OCR（默认值：false）
    crawler.document.ocr.enabled=true

    # Tesseract 的语言（多个语言用 + 连接，默认值：eng）
    crawler.document.ocr.language=jpn+eng

    # Tesseract 单次运行的超时时间（秒，默认值：120）
    crawler.document.ocr.timeout=120

    # 执行 OCR 的 PDF 的最大大小（字节，0 表示不限制，默认值：0）
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - 属性
     - 默认值
     - 说明
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - 设置为 ``true`` 即启用 OCR。
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Tesseract 的语言。多个语言用 ``+`` 连接（例如 ``jpn+eng``）。必须已安装对应的 traineddata。简体中文为 ``chi_sim``，繁体中文为 ``chi_tra``。
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Tesseract 单次运行（一张图像或 PDF 的一页）的超时时间，单位为秒。
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - 超过该大小（字节）的 PDF 不执行 OCR。``0`` 表示不限制。请参阅 :ref:`ocr-pdf-max-size`。

这些设置也可以作为 JVM 系统属性指定。
例如在 ``FESS_JAVA_OPTS`` 中按如下方式指定。这在 Docker 环境中很方便。

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng

.. note::
   更改设置后，请重启 |Fess|。

.. _ocr-pdf-max-size:

跳过大型 PDF 的 OCR
-------------------

对大幅图纸或地图的扫描 PDF 执行 OCR 需要大量时间和内存。
指定 ``crawler.document.ocr.pdf.max.size`` 后，超过该大小的 PDF 不执行 OCR。
例如，要排除超过 10MB 的 PDF，请按如下方式指定::

    crawler.document.ocr.pdf.max.size=10485760

超过大小的 PDF 仍会写入索引，可以按文件名等进行搜索。没有文本的扫描 PDF 的正文为空。
含有文本的 PDF 的文本提取不受影响。跳过 OCR 的信息会输出到 ``fess-crawler.log``。

超过 :doc:`索引文件大小上限 <crawler-basic>`\ （默认为 10MB）的 PDF，无论该属性如何设置，都会在不含内容的情况下写入索引，且不执行 OCR（当 ``crawler.ignore.max.content.length.exception=false`` 时不写入索引）。
要对超过 10MB 的 PDF 执行 OCR，请在 ``fess_config.properties`` 中提高上限。例如，要将 PDF 的上限设为 50MB::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- 仅根据文件大小判断，不考虑页数。超过大小的多页扫描 PDF 同样不执行 OCR。未超过大小的 PDF，即使页面尺寸很大也会执行 OCR。
- 当爬取配置指定了 ``config.tika.tesseract.config`` 时，该限制同样适用。
- 该限制适用于电子邮件（EML）中附加的 PDF。不适用于 ZIP 文件中的 PDF、图像文件以及文档中嵌入的图像。

在 Docker 中使用
================

要在 Docker 环境中使用 OCR，请在 |Fess| 镜像中添加 Tesseract。
使用 `docker-fess <https://github.com/codelibs/docker-fess>`__ 的 ``compose/tesseract/Dockerfile`` 构建添加了 Tesseract 的镜像。

``compose/tesseract/Dockerfile`` 示例::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

要安装的语言通过构建参数 ``TESSERACT_LANGS`` 指定，取值为用空格分隔的 traineddata 名称（默认为 ``eng jpn``）。例如，要识别简体中文，请将 ``TESSERACT_LANGS`` 设为 ``eng chi_sim``，将 ``crawler.document.ocr.language`` 设为 ``eng+chi_sim``。

在 ``compose/compose.yaml`` 中，将 ``image:`` 行替换为下面的 ``build:`` 配置，并启用 ``FESS_JAVA_OPTS`` 行。

::

    services:
      fess01:
        # image: ghcr.io/codelibs/fess:15.11.0
        build:
          context: ./tesseract
          args:
            TESSERACT_LANGS: "${TESSERACT_LANGS:-eng jpn}"
        container_name: fess01
        environment:
          - "SEARCH_ENGINE_HTTP_URL=http://search01:9200"
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng"

更改后，重新构建镜像并启动容器::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   如果使用 ``-noble`` 等非 Alpine 的基础镜像，请使用该发行版的包管理器代替 ``apk`` 来添加 Tesseract。
   Amazon Linux 2023 的标准软件仓库中没有 ``tesseract`` 软件包，因此如需使用 OCR，请使用 Alpine 或 ``-noble`` 镜像。

详情请参阅 :doc:`../install/install-docker`。

按爬取配置进行设置
==================

在爬取配置的“配置参数”中指定 ``config.tika.tesseract.config``，可以仅针对该爬取配置覆盖 OCR 设置。

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties`` 是类路径上的资源名称，不是文件系统路径。
请将文件放在 |Fess| 的配置目录中，该目录包含在爬虫的类路径中。

- ZIP 版： ``app/WEB-INF/classes/``
- RPM/DEB 版： ``/etc/fess/``

在 ``tesseract.properties`` 中编写 Tika 的 ``TesseractOCRConfig`` 属性。
能够可靠生效的只有 ``language`` 和 ``timeoutMillis`` 等简单的键。

::

    language=jpn
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` 的单位是毫秒（全局设置 ``crawler.document.ocr.timeout`` 的单位是秒）。
Tika 3 的 ``timeoutSeconds`` 键会由 |Fess| 转换为 ``timeoutMillis``\ （数值乘以 1000），并在 ``fess-crawler.log`` 中输出警告。
``TesseractOCRConfig`` 无法设置的键会被忽略，并在同一日志中输出警告。
``tesseractPath``、``tessdataPath`` 和 ``imageMagickPath`` 在此文件中不起作用。

该文件不会与全局设置合并：文件中未写的属性使用 Tika 的默认值，而不是 ``crawler.document.ocr.*`` 的值。``language`` 的默认值是 ``eng``，``timeoutMillis`` 的默认值是 ``120000``，``preserveInterwordSpacing`` 的默认值是 ``false``。
指定该文件时，请务必写上 ``language``。
识别日语、中文或韩语时，还要写上 ``preserveInterwordSpacing=true``，|Fess| 在全局设置中会将其设为 ``true``。不写的话，Tesseract 会在字符之间插入空格（例如 ``請 求 書``），用 ``請求書`` 搜索就找不到该文档。

指定 ``config.tika.tesseract.config`` 后，该爬取配置是否执行 OCR 也会随之改变：

- 即使 ``crawler.document.ocr.enabled`` 为 ``false``，该爬取配置也会执行 OCR。对象包括图像、嵌入文档中的图像以及扫描版 PDF。仍然需要 ``tesseract`` 命令。
- 即使 ``crawler.document.ocr.enabled`` 为 ``true``，如果不希望该爬取配置执行 OCR，请在文件中写上 ``skipOcr=true``。

运维注意事项
============

- OCR 会给 CPU 带来很高的负载，并使爬取的处理时间大幅增加。请考虑减少爬虫的线程数，或仅在需要 OCR 的爬取配置中启用等，以控制负载。
- 在 Web 爬取配置中，新建时的默认设置会将图像 URL（jpg、png、gif 等）从爬取对象中排除。要爬取网站上的图像，请从“要从爬网中排除的URL”中删除这些项。文件爬取会将图像也作为爬取对象。
- 爬虫的大小限制同样适用。关于按文件类型设置的索引大小上限（默认值 10MB），请参阅 :doc:`crawler-basic`。
- OCR 的精度取决于扫描图像的质量。手写文字通常难以被识别。
- 文字较少的页面若上下颠倒，Tesseract 可能无法判断方向，请按正确方向扫描页面。
- 启用 OCR 之前已编入索引的文件不会自动进行 OCR。启用增量爬取（ :doc:`../admin/general-guide` 中的“检查上次修改时间”）时，修改时间未变化的文件在重新爬取时不会被再次获取。要对这些文件应用 OCR，请临时禁用“检查上次修改时间”后爬取一次，或者先从索引中删除这些文档后重新爬取。

升级注意事项
============

15.8 及更早版本中内置的 ``tika.xml`` 排除了 ``org.apache.tika.parser.ocr.TesseractOCRParser``，因此即使指定了 ``crawler.document.ocr.enabled=true``，OCR 仍然保持禁用。
15.9 的 ``tika.xml`` 不再排除该解析器。
15.11 使用没有 XML 配置文件的 Apache Tika 4。|Fess| 不再内置 ``tika.xml``，也不会读取它。OCR 通过 ``crawler.document.ocr.enabled`` 启用。如果爬取配置的 Tesseract 属性文件中指定了 ``skipOcr=true``、不存在 ``tesseract`` 命令，或者 OCR 设置无效，OCR 也会保持禁用。

对于以前版本遗留的 ``tika.xml`` 以及爬取配置中的属性文件，请参阅 :ref:`upgrade-1510-tika`。

确认运行
========

1. 将放有扫描图像（包含文字的图像）的文件夹设为文件爬取的对象。
2. 执行爬取。
3. 使用图像中包含的单词进行搜索，确认该图像显示在搜索结果中。

如果搜索结果中没有显示，请确认以下几点。

- ``tesseract --list-langs`` 中显示所使用的语言
- ``crawler.document.ocr.enabled`` 为 ``true``
- 爬取时的 ``fess-crawler.log`` 中输出了 ``OCR is enabled`` （如果输出 ``Tesseract OCR is not available`` 警告，则表示 |Fess| 无法使用 Tesseract）
