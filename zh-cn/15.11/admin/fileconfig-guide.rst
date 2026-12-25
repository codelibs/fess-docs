==============================
文件爬取（文件服务器搜索）
==============================

概述
====

文件爬取是将企业内部文件服务器、Windows 共享文件夹、云存储中的文档注册到 |Fess| 索引，实现全文搜索（文件服务器搜索）的功能。支持 Word、Excel、PowerPoint、PDF 等多种文件格式。

在文件爬取配置页面中，您可以管理对文件系统或共享网络文件夹中的文件进行爬取的配置。

爬取对象由“路径”中指定的协议决定：

- ``file:/`` … 本地或已挂载的文件系统
- ``smb://`` … Windows 文件服务器/共享文件夹（SMB/CIFS）
- ``smb1://`` … 使用旧版 SMB1 协议的 Windows 文件服务器/共享文件夹
- ``ftp://`` … FTP 服务器
- ``s3://`` … Amazon S3 存储桶（需要 ``fess-storage-s3`` 插件）
- ``gcs://`` … Google Cloud Storage 存储桶（需要 ``fess-storage-gcs`` 插件）

管理方式
========

显示方式
--------

要打开文件爬取配置的列表页面，请点击左侧菜单中的 [爬虫 > 文件系统]。

|image0|

点击配置名称即可进行编辑。

创建配置
--------

点击新建按钮即可打开文件爬取配置页面。
页面分为四个选项卡：“基本”、“包含与排除”、“爬取设置”和“访问与状态”。点击选项卡名称即可切换。如果某项输入有错误，包含该项的选项卡会自动打开。各选项卡的项目说明如下。

基本选项卡
----------

|image1|

名称
::::

配置的名称。

路径
::::

在此路径中，指定开始爬取的位置（例如：file:/、smb://、s3://、gcs://）。每行指定一个路径。

只爬取 ``crawler.file.protocols`` 中的协议（默认为 ``file,smb,smb1,ftp``）以及插件添加的协议（如 ``s3``、``gcs``）。爬取过程中发现的URL也是如此。不爬取 ``http:`` 和 ``https:`` 的URL，网站请使用网页爬取配置进行爬取。

包含与排除选项卡
----------------

|image2|

要包含在爬网中的路径
::::::::::::::::::::

与此项中指定的正则表达式（Java格式）匹配的路径将成为 |Fess| 爬虫的爬取对象。

.. note::
   该模式会对爬虫访问的所有路径（包括起始路径和子目录）的完整路径进行匹配。如果只指定 ``.*\.(md|rst|adoc)$`` 这样的扩展名，起始路径和子目录就不会匹配该模式，爬虫无法到达文件，因此不会爬取任何内容。要按扩展名筛选时，请将相同的模式指定到“要包含在搜索中的路径”（目录仍会被遍历，只有匹配的文件会成为搜索对象）。“要包含在爬网中的路径”只能指定同时匹配起始路径和子目录的模式。

要从爬网中排除的路径
:::::::::::::::::::::

与此项中指定的正则表达式（Java格式）匹配的路径将不会成为 |Fess| 爬虫的爬取对象。

要包含在搜索中的路径
::::::::::::::::::::

与此项中指定的正则表达式（Java格式）匹配的路径将成为搜索对象。

要从搜索中排除的路径
::::::::::::::::::::

与此项中指定的正则表达式（Java格式）匹配的路径将不会成为搜索对象。

.. note::
   此设置仅对之后的爬取中索引的文档生效（匹配的文档不会被索引）。已经在索引中的文档，即使添加了此设置也不会被删除，仍会出现在搜索结果中。在通用设置的“检查上次修改时间”启用（默认）的情况下，未更新的文档在每次爬取时有效期都会被延长（请参阅 :doc:`general-guide` 中的“检查上次修改时间”），因此即使“删除以前的文档”所指定的期限已到，这些文档也不一定会消失。若要确保从搜索结果中消失，请在搜索列表（管理界面）中删除这些文档。已删除的文档只要仍匹配此设置，就不会在下次爬取时被重新索引。

爬取设置选项卡
--------------

|image3|

配置参数
::::::::::::

可以指定爬取配置信息。

爬取以 ``file:`` 开头的路径（本地或已挂载的文件系统）时，可以通过 ``client.followSymlink`` 指定是否跟踪符号链接。默认值为 ``true``\ （跟踪）。指定 ``false`` 时，符号链接将被跳过，链接指向的文件不会通过该链接被爬取（被跳过的链接会以 INFO 级别记录到 ``fess-crawler.log`` 中）。跟踪链接会使链接指向的文件以包含该链接的配置的权限再次被登记，因此在爬取的共享比其链接指向的目录树拥有更多读取用户时，请考虑设置为 ``false``\ 。

::

    client.followSymlink=false

要爬取 FTPS 服务器，请指定 ``ftp://`` 路径并设置 ``client.isImplicit``\ ：隐式 FTPS 设为 ``true``\ ，
显式 FTPS（\ ``AUTH TLS``\ ）设为 ``false``\ 。未设置时使用普通 FTP。
不带端口的路径使用 21 端口，因此隐式 FTPS 请指定端口，例如 ``ftp://server:990/``\ 。

::

    client.isImplicit=false

服务器证书使用 JVM 的信任库进行验证，并且必须包含路径中的主机名。使用私有 CA 的证书时，请将 CA 证书导入
|Fess| 的 JVM（爬虫、缩略图生成进程，以及读取从搜索结果中打开的文件的 Web 应用程序）的信任库。
若要在不检查主机名的情况下接受任何证书（例如自签名证书），请添加 ``client.trustManager=all``\ 。
爬取文件的数据存储使用 ``crawler.param.isImplicit`` 和 ``crawler.param.trustManager`` 指定这些设置。

目录列表和文件通过 TLS 传输。要求数据连接复用 TLS 会话的服务器（如默认设置 ``require_ssl_reuse=YES`` 的 vsftpd）
无法爬取，请在服务器端关闭该要求。

深度
::::

指定要爬取的文件系统结构的深度。

最大访问数
:::::::::::

指定要索引的路径数量。

线程数
::::::::

指定用于此配置的线程数量。

间隔
::::

指定线程每次爬取路径时的等待时间（毫秒）。

提升值
::::::

提升值是指通过此配置索引的文档的优先级。

访问与状态选项卡
----------------

|image4|

权限
:::::::::::

指定此配置的权限。
权限的指定方法为，例如，要向属于developer组的用户显示搜索结果，需指定为{group}developer。
按用户指定为{user}用户名，按角色指定为{role}角色名，按组指定为{group}组名。
在权限项前加上 ``(deny)`` 前缀，例如 ``(deny){role}角色名``，即可拒绝访问。从 15.10 起，以下写法在保存时会报错：紧跟在 ``(allow)`` / ``(deny)`` 之后的空白（包括全角空格和不换行空格），或位于行首、``{user}`` / ``{group}`` / ``{role}`` 之前的空白；以全角字符输入的 ``(deny)``、``{role}`` 等；位于权限项开头或紧跟在 ``(allow)`` / ``(deny)`` 之后的不可见字符（如零宽空格、字节顺序标记）。如果以旧版本保存的值含有上述写法，请重新输入。详情请参见 :doc:`../config/security-role`。

虚拟主机
::::::::

指定虚拟主机的主机名，每行一个。
详细信息请参阅 :doc:`配置指南的虚拟主机 <../config/security-virtual-host>`。

状态
::::

当此配置启用时，默认爬虫作业将包含此配置进行爬取。

描述
::::

可以输入说明。

删除配置
--------

点击列表页面中的配置名称，然后点击删除按钮将显示确认对话框。点击删除按钮后配置将被删除。

.. note::

   删除配置时，该配置已注册到索引中的文档不会被删除。这些文档在过期之前仍可被搜索。文档从最后一次注册或更新它的爬取开始时刻起，经过 :doc:`general-guide` 中“删除以前的文档”（ ``day.for.cleanup``，默认为 ``3``）所指定的天数后过期，随后由Doc Purger作业从索引中删除。指定 ``-1`` 时，注册时未设置过期时间的文档不会通过这种方式被删除。

   要立即删除这些文档，请自行从索引中删除。在搜索界面（ :doc:`searchlist-guide`）中搜索该配置的文档（例如用 ``url:`` 或 ``host:`` 缩小范围），确认命中的文档后，点击“删除此查询的所有内容”按钮。也可以使用 ``DELETE /api/admin/searchlist/query`` 完成同样的操作（请参阅 :doc:`../api/admin/api-admin-searchlist`）。

   更改配置的权限并重新爬取的情况则不同：文档ID取决于权限，爬虫在注册文档时，会删除同一配置之前注册的、URL相同但ID不同的文档。

示例
====

爬取本地文件
--------------------

如果要爬取 /home/share 下的文件，配置如下所示。

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - 名称
     - 值
   * - 名称
     - Share 目录
   * - 路径
     - file:/home/share

其他参数使用默认设置即可。

爬取Windows共享文件夹
---------------------------

如果要爬取 ``\\SERVER\SharedFolder`` 下的文件，配置如下所示。

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - 名称
     - 值
   * - 名称
     - 共享文件夹
   * - 路径
     - smb://SERVER/SharedFolder/

如果访问共享文件夹需要用户名/密码，则需要从左侧菜单中的 [爬虫 > 文件认证] 创建文件认证配置。
此时的配置如下所示。

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - 名称
     - 值
   * - 主机名
     - SERVER
   * - 方案
     - Samba
   * - 用户名
     - （请输入）
   * - 密码
     - （请输入）

爬取 Amazon S3 存储桶
---------------------

如果要爬取 my-bucket 存储桶中的文件，配置如下所示。

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - 名称
     - 值
   * - 名称
     - S3 存储桶
   * - 路径
     - s3://my-bucket/

访问 S3 需要认证凭据。在“配置参数”中添加以下内容：

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=YOUR_ACCESS_KEY
    client.secretKey=YOUR_SECRET_KEY
    client.region=ap-northeast-1

.. note::
   Amazon S3 与 S3 兼容存储的支持由 ``fess-storage-s3`` 插件提供，该插件不随发行包分发。请从管理界面的“系统 > 插件”页面安装，或执行 ``bin/fess-setup install plugin fess-storage-s3`` 。

爬取 Google Cloud Storage 存储桶
---------------------------------

如果要爬取 my-gcs-bucket 存储桶中的文件，配置如下所示。

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - 名称
     - 值
   * - 名称
     - GCS 存储桶
   * - 路径
     - gcs://my-gcs-bucket/

访问 GCS 需要认证凭据。在“配置参数”中添加以下内容：

::

    client.projectId=your-project-id
    client.credentialsFile=/path/to/service-account.json

.. note::
   Google Cloud Storage 支持由 ``fess-storage-gcs`` 插件提供，该插件不随发行包分发。请从管理界面的“系统 > 插件”页面安装，或执行 ``bin/fess-setup install plugin fess-storage-gcs`` 。

相关页面
========

- :doc:`../config/crawler-basic`
- :doc:`fileauth-guide`
- :doc:`../config/datastore/ds-overview`
- :doc:`../config/search-basic`
- :doc:`../user/index`


.. |image0| image:: ../../../resources/images/zh-cn/15.11/admin/fileconfig-1.png
.. |image1| image:: ../../../resources/images/zh-cn/15.11/admin/fileconfig-2.png
.. |image2| image:: ../../../resources/images/zh-cn/15.11/admin/fileconfig-3.png
.. |image3| image:: ../../../resources/images/zh-cn/15.11/admin/fileconfig-4.png
.. |image4| image:: ../../../resources/images/zh-cn/15.11/admin/fileconfig-5.png
.. pdf            :height: 940 px
