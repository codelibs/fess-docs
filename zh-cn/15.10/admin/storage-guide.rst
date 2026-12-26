========
存储
========

概述
====

存储页面可以管理 Amazon S3、Google Cloud Storage 或 S3 兼容存储（如 shelfgate）上的文件。

管理方法
======

对象存储服务器配置
---------------------------

打开[系统 > 通用]的[存储]选项卡,根据存储类型设置以下项目。
设置存储桶和端点后(或类型为 GCS 时),将显示[系统 > 存储]菜单。

|image0|

通用设置
~~~~~~~~

- 类型: 存储类型（自动/S3/GCS）
- 存储桶: 要管理的存储桶名称

S3 设置
~~~~~~~

- 端点: S3 端点（为空时使用 AWS 默认值）
- 访问密钥: AWS 访问密钥
- 密钥: AWS 密钥
- 区域: AWS 区域

.. note::
   Amazon S3 与 S3 兼容存储的支持由 ``fess-storage-s3`` 插件提供，该插件不随发行包分发。请从
   管理界面的「系统 > 插件」页面安装，或执行 ``bin/fess-setup install plugin fess-storage-s3`` 。
   端点为空时，类型"自动"也会解析为 S3 。

GCS 设置
~~~~~~~~

- 端点: GCS 端点（为空时使用 Google Cloud 默认值）
- 项目ID: Google Cloud 项目 ID
- 凭证路径: 服务账户凭据 JSON 文件路径

.. note::
   Google Cloud Storage 支持由 ``fess-storage-gcs`` 插件提供，该插件不随发行包分发。请从管理
   界面的「系统 > 插件」页面安装，或执行 ``bin/fess-setup install plugin fess-storage-gcs`` 。

S3 兼容存储设置
~~~~~~~~~~~~~~~

- 端点：存储服务器的端点 URL（例如 ``http://shelfgate01:9000`` ）
- 访问密钥：存储服务器的访问密钥
- 密钥：存储服务器的密钥

`shelfgate <https://github.com/codelibs/shelfgate>`__ 是将对象保存为普通文件的 S3 兼容存储服务器。
使用 Docker 时，可以通过 ``compose-shelfgate.yaml`` 将其与 |Fess| 一起启动，上述项目会自动设置好。
详情请参阅 :doc:`../install/install-docker` 。


显示方法
------

要打开下图所示的对象列表页面,请单击左侧菜单中的[系统 > 存储]。

|image1|


名称
~~~~

对象的文件名


大小
~~~~~

对象的大小


上次修改时间
~~~~~~~~~

对象的上次修改时间

下载
---------

单击"下载"按钮,即可下载对象。


删除
----

单击"删除"按钮,即可删除对象。


上传
---------

单击右上角的"上传"按钮,即可打开文件上传窗口。


创建文件夹
------------

单击路径显示右侧的文件夹图标,即可打开创建文件夹窗口。请注意,无法创建空文件夹。


.. |image0| image:: ../../../resources/images/zh-cn/15.10/admin/general-12.png
.. |image1| image:: ../../../resources/images/zh-cn/15.10/admin/storage-1.png
