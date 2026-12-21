=======
失败URL
=======

概述
====

本节介绍失败URL。
爬取时无法获取的URL会被记录，可以作为失败URL查看。

失败URL是历史记录。即使修复了原因、该URL的爬取已经成功，记录也不会被自动删除。
不再需要的记录，请在管理界面（详细页面的删除按钮，或列表的删除全部按钮）或通过 Admin API 删除。

管理方法
========

显示方法
--------

要打开用于查看失败URL的列表页面，请点击左侧菜单中的 [系统信息 > 失败URL]。

|image0|

可以通过搜索表单（URL、错误数和类型）和搜索按钮缩小列表范围，重置按钮用于清除条件。
点击列表中的某一行将显示详细信息。
点击列表下方的删除全部按钮可删除所有失败URL，此时会显示确认对话框。

列表中的项目
------------

列表显示 URL、类型、MIME 类型、HTTP 状态、大小（字节）和上次访问时间。

MIME 类型、HTTP 状态和大小仅在爬虫已知时记录，未知时为空白。

- 记录的情况：获取文档之后处理失败时，以及服务器返回了 ``crawler.failure.url.status.codes`` 中所列的 HTTP 状态时。当超过最大大小的文件或页面在获取之前就被拒绝时（ ``crawler.ignore.max.content.length.exception=false`` 时），只记录大小。
- 不记录的情况：超时、连接错误等未能获得响应时，以及数据存储爬取的失败。文本提取失败（例如无法读取的 PDF）在默认的 ``crawler.ignore.content.exception=true`` 下同样不会记录，该文档会在没有正文的情况下被索引；只有该键为 ``false`` 时才会记录。疑似 zip 炸弹的文档在 ``crawler.ignore.zip.bomb.exception`` 为 ``true`` （默认）时按相同方式处理；该键为 ``false`` 时，会记录为失败 URL，并且不会被索引。超过最大大小的文件或页面在 ``crawler.ignore.max.content.length.exception`` 为 ``true`` （默认）时会不含内容编入索引，且不记录。
- HTTP 状态仅记录 ``http`` / ``https`` 的 URL。文件、SMB 等其他协议为空白。
- |Fess| 15.10 之前记录的失败URL，在该URL再次失败之前，这些项目一直为空白。
- ``crawler.failure.url.status.codes`` 中的 ``5xx`` 只有 |Fess| 15.10 及更高版本能够读取。15.9 及更早版本无法读取，会把所有页面都记录为失败URL，因此回滚之前请将其删除（请参阅 :ref:`回滚步骤 <upgrade-1510-rollback-5xx>` ）。

CSV下载
-------

通过列表中的 [下载 CSV] 按钮，可以将与搜索表单中输入的条件（URL、错误数和类型）匹配的失败URL以 CSV 文件下载。文件名为 ``failureurl_yyyyMMddHHmmss.csv`` 。

- 第一行是列名，依次为 ``url`` 、 ``errorName`` 、 ``errorCount`` 、 ``lastAccessTime`` 、 ``httpStatusCode`` 、 ``mimeType`` 、 ``contentLength`` 。不包含日志（堆栈跟踪）。
- 输出所有匹配的行，按上次访问时间从新到旧排列。不受分页影响，也没有行数上限。
- ``lastAccessTime`` 为 UTC 的 ISO 8601 格式（例如 ``2026-01-01T00:00:00.000Z`` ）。
- 字符编码遵循 [系统 > 通用] 中的“CSV文件编码”，UTF-8 时会加上 BOM。
- 为避免电子表格将值当作公式执行，以 ``=`` 、 ``+`` 、 ``-`` 、 ``@`` 、制表符或回车符开头的值前会加上 ``'`` 。

失败URL详情
===========

失败URL详情中记录了爬取时发生的异常。

|image1|

详情内容
--------

ID
::::

失败URL的ID。

URL
::::

发生异常的URL。

线程名称
::::::::

执行爬取的线程名称。
可在查看日志文件时使用。

类型
::::

异常的类型。

HTTP 状态
:::::::::

获取文档时的 HTTP 状态。仅在 ``http`` / ``https`` 的 URL 且爬虫已知时记录。

MIME 类型
:::::::::

文档的 MIME 类型。仅在爬虫已知时记录。

大小（字节）
::::::::::::

文档的大小。仅在爬虫已知时记录。

日志
::::

异常的内容。

错误数
::::::::

此异常发生的次数。

上次访问时间
::::::::::::

此异常发生的时间。

点击详细页面中的删除按钮可删除该失败URL，此时会显示确认对话框。


.. |image0| image:: ../../../resources/images/zh-cn/15.11/admin/failureurl-1.png
.. |image1| image:: ../../../resources/images/zh-cn/15.11/admin/failureurl-2.png
