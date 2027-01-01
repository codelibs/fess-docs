==================================
OCR Configuration
==================================

Overview
========

|Fess| extracts text from documents with Apache Tika.
Tika's Tesseract OCR parser is bundled with |Fess|. When you enable it, |Fess| recognizes text in images and scanned PDFs and makes that text searchable.

OCR runs when both of the following conditions are met:

- The ``tesseract`` command is installed on the host where the |Fess| crawler process runs
- OCR is enabled in |Fess|, for all crawl configurations (``crawler.document.ocr.enabled``) or for one crawl configuration (see below)

OCR is disabled by default.
If ``tesseract`` is not installed, |Fess| skips OCR. No error occurs.

What OCR Applies To
===================

When OCR is enabled, it applies to the following:

- Image files (PNG, JPEG, TIFF, GIF, BMP, WebP, etc.)
- Images embedded in documents handled by Tika (such as Office files)
- PDFs whose text layer is empty (scanned PDFs)

Handling of Scanned PDFs
------------------------

|Fess| normally extracts text from PDFs with PDFBox.
When OCR is enabled and PDFBox gets no text at all from a PDF, |Fess| re-extracts the PDF through Tika.
Tika renders the pages as images and runs OCR on them.

.. note::
   PDFs that already contain some text are not OCR'd.
   Mixed PDFs, where only some pages are scanned images, are not covered.

Installing Tesseract
====================

Install Tesseract on the host where |Fess| runs.
To recognize Japanese text, you also need the Japanese trained data (traineddata).

The ``tesseract`` command (and ImageMagick, if you use it) must be found on the ``PATH`` of the |Fess| crawler process. The path of ``tesseract`` can no longer be set in ``tika.xml``, which |Fess| 15.11 does not read.

Debian / Ubuntu::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-jpn

RHEL / Rocky Linux / AlmaLinux (enable EPEL first)::

    $ sudo dnf install tesseract tesseract-langpack-jpn

To check the installed languages, run::

    $ tesseract --list-langs

Enabling OCR
============

Set the following properties in ``fess_config.properties``.

- ZIP package: ``app/WEB-INF/classes/fess_config.properties``
- RPM/DEB package: ``/etc/fess/fess_config.properties``

::

    # Enable OCR (default: false)
    crawler.document.ocr.enabled=true

    # Tesseract language(s), joined with + (default: eng)
    crawler.document.ocr.language=jpn+eng

    # Timeout in seconds for one Tesseract run (default: 120)
    crawler.document.ocr.timeout=120

    # Maximum size in bytes of a PDF to be OCR'd (0 for no limit, default: 0)
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Property
     - Default
     - Description
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - Set to ``true`` to enable OCR.
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Tesseract language(s). Join multiple languages with ``+`` (for example, ``jpn+eng``). The matching traineddata must be installed. Simplified Chinese is ``chi_sim`` and Traditional Chinese is ``chi_tra``.
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Timeout for one Tesseract run (one image or one PDF page), in seconds.
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - A PDF larger than this size in bytes is not OCR'd. ``0`` means no limit. See :ref:`ocr-pdf-max-size`.

You can also set these as JVM system properties.
For example, specify them in ``FESS_JAVA_OPTS``. This is handy in Docker environments.

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng

.. note::
   Restart |Fess| after changing these settings.

.. _ocr-pdf-max-size:

Skipping OCR for Large PDFs
---------------------------

A scanned PDF of a large drawing or map takes much time and memory to OCR.
With ``crawler.document.ocr.pdf.max.size``, a PDF larger than the given size is not OCR'd.
For example, to leave out PDFs larger than 10 MB::

    crawler.document.ocr.pdf.max.size=10485760

A PDF over the size is still indexed and can be found by its file name and so on. The content of a scanned PDF with no text is empty.
Text extraction from a PDF that has text does not change. A skipped OCR is logged in ``fess-crawler.log``.

A PDF over the :doc:`maximum file size to index <crawler-basic>` (10 MB by default) is indexed without its content and is not OCR'd, whatever this property says (with ``crawler.ignore.max.content.length.exception=false``, it is not indexed at all).
To OCR PDFs larger than 10 MB, raise that limit in ``fess_config.properties``. For example, to set the limit for PDFs to 50 MB::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- Only the file size is checked, not the number of pages. A multi-page scanned PDF over the size is not OCR'd either. A PDF within the size is OCR'd even if its pages are large.
- The limit also applies when a crawl config specifies ``config.tika.tesseract.config``.
- The limit applies to PDFs attached to e-mails (EML). It does not apply to PDFs inside ZIP files, to image files, or to images embedded in documents.

Using OCR with Docker
=====================

To use OCR in a Docker environment, add Tesseract to the |Fess| image.
Build an image with Tesseract by using ``compose/tesseract/Dockerfile`` in `docker-fess <https://github.com/codelibs/docker-fess>`__.

Example ``compose/tesseract/Dockerfile``::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

Name the languages to install in the ``TESSERACT_LANGS`` build argument, as space-separated traineddata names (default ``eng jpn``). To read Simplified Chinese, for example, set ``TESSERACT_LANGS`` to ``eng chi_sim`` and ``crawler.document.ocr.language`` to ``eng+chi_sim``.

In ``compose/compose.yaml``, replace the ``image:`` line with the ``build:`` block below and enable the ``FESS_JAVA_OPTS`` line.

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

After the change, rebuild the image and start the containers::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   If you use a non-Alpine base image, such as ``-noble``, add Tesseract with that distribution's package manager instead of ``apk``.
   The standard repositories of Amazon Linux 2023 have no ``tesseract`` package, so use the Alpine or the ``-noble`` image for OCR.

See :doc:`../install/install-docker` for details.

Per-Crawl-Configuration Settings
================================

If you specify ``config.tika.tesseract.config`` in the "Configuration Parameters" of a crawl configuration, you can override the OCR settings for that crawl configuration only.

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties`` is a classpath resource name, not a file system path.
Place the file in the |Fess| configuration directory, which is on the crawler's classpath.

- ZIP package: ``app/WEB-INF/classes/``
- RPM/DEB package: ``/etc/fess/``

In ``tesseract.properties``, write Tika ``TesseractOCRConfig`` properties.
Only simple keys such as ``language`` and ``timeoutMillis`` are reliably applied.

::

    language=jpn
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` is in milliseconds (the global ``crawler.document.ocr.timeout`` is in seconds).
|Fess| converts the ``timeoutSeconds`` key of Tika 3 into ``timeoutMillis`` (the value multiplied by 1000) and writes a warning to ``fess-crawler.log``.
A key that ``TesseractOCRConfig`` cannot set is ignored, with a warning in the same log.
``tesseractPath``, ``tessdataPath`` and ``imageMagickPath`` have no effect in this file.

The file is not merged with the global settings: a property that the file does not set has the default of Tika, not the value of ``crawler.document.ocr.*``. The default of ``language`` is ``eng``, that of ``timeoutMillis`` is ``120000`` and that of ``preserveInterwordSpacing`` is ``false``.
Write ``language`` every time you give this file.
When you recognize Japanese, Chinese or Korean, also write ``preserveInterwordSpacing=true``, which |Fess| sets for the global settings. Without it, Tesseract puts a space between the characters (for example, ``請 求 書``), and a search for ``請求書`` does not find the document.

Giving ``config.tika.tesseract.config`` also switches OCR on or off for that crawl configuration:

- OCR runs for the crawl configuration even when ``crawler.document.ocr.enabled`` is ``false``. This applies to images, to images embedded in documents and to scanned PDFs. The ``tesseract`` command is still required.
- To turn OCR off for the crawl configuration even when ``crawler.document.ocr.enabled`` is ``true``, write ``skipOcr=true`` in the file.

Operational Notes
=================

- OCR is CPU-intensive and slows crawling considerably. Consider reducing the number of crawler threads, or enabling OCR only for the crawl configurations that need it.
- For new web crawl configurations, the default excluded URL pattern excludes image URLs (jpg, png, gif, etc.). To crawl images on a web site, remove these from "Excluded URLs for Crawling". File crawls include images.
- The crawler's size limits also apply. For the indexing size limit per file type (default: 10 MB), see :doc:`crawler-basic`.
- OCR accuracy depends on the quality of the scan. Handwriting is generally not recognized well.
- Tesseract may fail to detect the orientation of an upside-down page that has little text, so scan pages upright.
- Files that were indexed before OCR was enabled are not OCR'd as they are. With incremental crawling ("Check Last Modified" in :doc:`../admin/general-guide`) on, a file whose modification time has not changed is not fetched again by a re-crawl. To OCR those files, turn "Check Last Modified" off for one crawl, or delete the documents from the index and crawl again.

Upgrade Notes
=============

Up to 15.8, the bundled ``tika.xml`` excluded ``org.apache.tika.parser.ocr.TesseractOCRParser``, so OCR stayed off even with ``crawler.document.ocr.enabled=true``.
The ``tika.xml`` of 15.9 no longer excluded it.
15.11 uses Apache Tika 4, which has no XML configuration file. |Fess| no longer ships ``tika.xml`` and does not read it. OCR is enabled by ``crawler.document.ocr.enabled``. It also stays off if the Tesseract properties file of the crawl configuration sets ``skipOcr=true``, if there is no ``tesseract`` command, or if the OCR settings are invalid.

For a ``tika.xml`` left from an earlier version and for the properties file of a crawl configuration, see :ref:`upgrade-1510-tika`.

Verifying OCR
=============

1. Create a file crawl configuration for a folder that contains a scanned image (an image with text in it).
2. Run the crawl.
3. Search for a word that appears in the image and confirm that the image appears in the search results.

If the image does not appear, check the following:

- ``tesseract --list-langs`` lists the language you use
- ``crawler.document.ocr.enabled`` is ``true``
- ``fess-crawler.log`` of the crawl shows ``OCR is enabled`` (a ``Tesseract OCR is not available`` warning means that |Fess| cannot use Tesseract)
