===========
Failure URL
===========

Overview
========

Failure URL page display URLs/paths which are not correctly crawled.

A failure URL is a history record. Even if you fix the cause and the URL is crawled successfully afterwards, the record is not deleted automatically.
Delete records you no longer need in the admin console (the Delete button on the details page, or the Delete All button of the list) or with the Admin API.


Management Operations
=====================

Display Failure URL
-------------------

Select System Info > Failure URL in the left menu to display a list page of failure URLs, as below.

|image0|

Narrow the list down with the search form (URL, Error Count and Type) and the Search button; the Reset button clears the conditions.
Click a row of the list to display the details.
Click the Delete All button below the list to delete all failure URLs. A confirmation dialog will appear.

Items in the List
-----------------

The list shows the URL, type, MIME type, HTTP status, size (bytes) and last access time.

The MIME type, HTTP status and size are recorded only when the crawler knew them; otherwise they are blank.

- Recorded when: processing failed after the document was fetched, or the server returned an HTTP status listed in ``crawler.failure.url.status.codes``. When a file or page over the maximum size is rejected before it is fetched (with ``crawler.ignore.max.content.length.exception=false``), only the size is recorded.
- Not recorded when: no response was obtained, such as a timeout or a connection error, and for failures of data store crawls. A failure to extract the text (for example an unreadable PDF) is not recorded either while ``crawler.ignore.content.exception`` is ``true`` (the default): the document is indexed without a body. It is recorded only when this key is ``false``. A suspected zip bomb is not recorded either while ``crawler.ignore.zip.bomb.exception`` is also ``true`` (the default): it is indexed with the first 1,000,000 characters of its text, or without a body when they hold none. When that key is ``false``, it is recorded as a failure URL and is not indexed. A file or page over the maximum size is indexed without its content and is not recorded while ``crawler.ignore.max.content.length.exception`` is ``true`` (the default).
- The HTTP status is recorded only for ``http`` / ``https`` URLs. It is blank for files, SMB and other protocols.
- For a failure URL recorded before |Fess| 15.10, these items stay blank until the URL fails again.
- ``5xx`` in ``crawler.failure.url.status.codes`` can be read only by |Fess| 15.10 and later. 15.9 and earlier cannot read it and record every page as a failure URL, so remove it before you roll back (see :ref:`Rollback Procedure <upgrade-1510-rollback-5xx>`).

CSV Download
------------

The [Download CSV] button on the list downloads the failure URLs that match the conditions entered in the search form (URL, error count and type) as a CSV file. The file name is ``failureurl_yyyyMMddHHmmss.csv``.

- The first row holds the column names, in this order: ``url``, ``errorName``, ``errorCount``, ``lastAccessTime``, ``httpStatusCode``, ``mimeType`` and ``contentLength``. The log (stack trace) is not included.
- Every matching row is written, latest last access time first. Paging does not apply and there is no limit on the number of rows.
- ``lastAccessTime`` is in ISO 8601 format in UTC (for example ``2026-01-01T00:00:00.000Z``).
- The character encoding follows "CSV File Encoding" in [System > General]; a UTF-8 file starts with a byte order mark.
- So that a spreadsheet does not run a value as a formula, a value that starts with ``=``, ``+``, ``-``, ``@``, a tab or a carriage return gets a leading ``'``.

Failure URL Details
===================

Failure URL details record exceptions that occurred during crawling.

|image1|

Details Content
---------------

ID
::::

The ID of the failure URL.

URL
::::

The URL where the exception occurred.

Thread Name
:::::::::::

The thread name that was executing the crawl.
Can be used when checking log files.

Type
::::

The type of exception.

HTTP Status
:::::::::::

The HTTP status of the response for the document. Recorded only for ``http`` / ``https`` URLs, and only when the crawler knew it.

MIME Type
:::::::::

The MIME type of the document. Recorded only when the crawler knew it.

Size (bytes)
::::::::::::

The size of the document. Recorded only when the crawler knew it.

Log
::::

The content of the exception.

Error Count
:::::::::::

The number of times this exception occurred.

Last Access Time
::::::::::::::::

The time when this exception occurred.

Click the Delete button on the details page to delete the failure URL. A confirmation dialog will appear.


.. |image0| image:: ../../../resources/images/en/15.11/admin/failureurl-1.png
.. |image1| image:: ../../../resources/images/en/15.11/admin/failureurl-2.png
