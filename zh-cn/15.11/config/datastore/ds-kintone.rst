==================================
kintone连接器
==================================

概述
====

kintone连接器提供获取kintone应用的记录并注册到 |Fess| 索引的功能。它使用kintone用户的登录名和密码登录。可以将每个文档限制为只有在kintone中能够查看它的用户才能搜索（参见下文的“权限”）。

此功能需要 ``fess-ds-kintone`` 插件。

.. note::

   该插件是新插件，定位为实验性（Experimental）。今后参数和行为可能会发生变化。问题报告和功能需求请提交到该仓库的 `GitHub Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__ 。

支持的内容
==========

为所指定应用的每条记录创建一个文档。文档由记录的字段组成，包括表格内的字段。富文本会去除格式后建立索引，附件字段以文件名建立索引。

不为记录评论、附件的内容、关联记录列表和空间的话题建立索引。

每次爬取都是完整爬取。

前提条件
========

1. 需要 |Fess| 15.11或更高版本
2. 需要安装插件
3. 需要一个可以使用密码认证的、用于爬取的kintone用户

插件安装
--------

从管理界面的“系统”→“插件”进行安装，或执行 ``bin/fess-setup install plugin fess-ds-kintone`` 并重启 |Fess| 。详情请参见 :doc:`../../admin/plugin-guide` 。

kintone端设置
-------------

创建用于爬取的用户，并授予以下内容：

- 查看要建立索引的每个应用的所有记录和字段的权限
- 使用 ``kintone.roles`` 时，对这些应用的管理权限（读取应用的访问权限时需要）
- 加入包含这些应用的每个非公开空间

.. warning::

   这样的用户是权限很大的账户。本插件只进行读取。

关于认证，请注意以下几点：

- 启用了双重认证的用户无法使用密码认证
- 当cybozu.com只允许使用SAML登录时，只有cybozu.com管理员可以使用密码认证
- 不支持Basic认证和客户端证书
- 如果有IP地址限制，需要允许 |Fess| 服务器访问

``password`` 在保存时会被加密，并且不会传递给脚本。

配置方法
========

从管理界面的“爬虫”→“数据存储”→“新建”进行配置。

基本设置
--------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 项目
     - 设置示例
   * - 名称
     - Company kintone
   * - 处理程序名称
     - KintoneDataStore
   * - 权限
     - （使用 ``role=kintone.roles`` 时请留空，参见“权限”）
   * - 状态
     - 启用

参数设置
--------

::

    url=https://example.cybozu.com
    login_name=fess-crawler
    password=********
    apps=1,2
    user_name=code

参数列表
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``url``
     - 是
     - kintone域名的URL（``http`` 或 ``https``）。同时也是文档URL的基础
   * - ``login_name``
     - 是
     - 执行爬取的用户的登录名
   * - ``password``
     - 是
     - 该用户的密码
   * - ``apps``
     - 是
     - 以逗号分隔的应用ID列表。应用ID是应用URL ``/k/<应用ID>/`` 中的数字
   * - ``user_name``
     - 视条件而定
     - 与 |Fess| 用户名对应的名称类型：``code`` （登录名）或 ``email`` 。当脚本使用 ``kintone.roles`` 时必需
   * - ``default_permissions``
     - 否
     - 以逗号分隔的、添加到 ``kintone.roles`` 的权限列表（``{user}name`` 、 ``{group}name`` 、 ``{role}name``）
   * - ``max_retry_count``
     - 否
     - HTTP 429、5xx和连接失败时的重试次数（默认值： ``3``）
   * - ``connection_timeout``
     - 否
     - 连接超时时间（毫秒，默认值： ``10000``）
   * - ``read_timeout``
     - 否
     - 读取超时时间（毫秒，默认值： ``30000``）

.. note::

   如果 ``url`` 、 ``login_name`` 、 ``password`` 、 ``apps`` 、 ``user_name`` 、数值或权限的指定无效，爬取会失败。

脚本设置
--------

::

    url=kintone.url
    title=kintone.title
    content=kintone.content
    digest=kintone.content
    last_modified=kintone.updated
    role=kintone.roles

可用字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 字段
     - 说明
   * - ``kintone.url``
     - 记录的URL
   * - ``kintone.title``
     - 应用的标题字段的值，或 ``<应用名称> #<记录ID>``
   * - ``kintone.content``
     - 记录各字段的值（每行一个）
   * - ``kintone.app_id`` 、 ``kintone.app_name``
     - 应用的ID和名称
   * - ``kintone.record_id``
     - 记录ID
   * - ``kintone.creator`` 、 ``kintone.modifier``
     - 记录的创建者和最后修改者的名称
   * - ``kintone.created`` 、 ``kintone.updated``
     - 创建时间和更新时间
   * - ``kintone.roles``
     - 搜索角色（参见“权限”）。仅当脚本引用它时才设置

权限
====

“权限”字段与脚本的关系
----------------------

连接器将能够查看文档的人员作为 ``kintone.roles`` 提供，是否使用由脚本决定。

- 指定 ``role=kintone.roles`` 时，文档的角色会替换为 ``kintone.roles`` 的值。连接器会将“权限”字段的值包含在 ``kintone.roles`` 中，因此“权限”字段的值仍然适用。
- 如果没有任何脚本值引用 ``kintone.roles`` ，文档的角色只有“权限”字段的值，并且 **不会读取也不会应用kintone的任何访问权限** 。指定应用的所有记录的所有字段都会建立索引（包括设置了记录或字段访问权限的应用），“权限”字段指定的人员都能搜索到。此时不需要 ``user_name`` ， ``default_permissions`` 不起作用。

``kintone.roles`` 包含以下内容：

- 能够查看应用记录的用户（见下文）
- ``default_permissions`` 的值
- 数据存储配置的“权限”字段的值

没有组的角色。该列表为空的记录不会建立索引。

.. warning::

   使用 ``kintone.roles`` 时，请从“权限”字段中删除 ``{role}guest`` 。新建界面会在该字段中预先填入 ``{role}guest`` （授予未登录的匿名搜索用户的角色）。如果保留，它会被添加到 ``kintone.roles`` 中，任何人无需登录即可搜索到记录。如果“权限”字段或 ``default_permissions`` 中包含访客角色，连接器每次爬取都会在日志中输出警告。

获得角色的用户
--------------

- 处于使用状态且使用kintone的用户。访客用户和已停用的用户不会获得角色
- 应用的访问权限：由第一个与用户匹配的行决定该用户能否查看记录。没有任何行匹配的用户不能查看。会评估指定了用户、组、所有人、组织（包含或不包含下级组织）以及应用创建者的行
- 非公开空间：非公开空间中的应用仅限空间成员。不支持访客空间中的应用，爬取会失败
- 记录访问权限：设置了记录访问权限的应用会被整个跳过并输出警告，之前爬取的文档会被删除
- 字段访问权限：设置了访问权限的字段对所有人都排除，设置了访问权限的字段组内的字段也是如此

访问权限的变更在下次爬取时生效。

用户名的对应
------------

``user_name`` 指定kintone用户的哪个名称与 |Fess| 的用户名一致。名称必须区分大小写地完全一致。

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - 使用的名称
     - 备注
   * - ``code``
     - 登录名
     - 当 |Fess| 用户以cybozu.com登录名命名时使用（例如来自同一目录）
   * - ``email``
     - 用户的电子邮件地址
     - 没有邮件地址的用户，或与其他使用中用户邮件地址相同的用户，不会获得角色

需要您确认的事项
----------------

以下设置无法从API得知，因此连接器无法应用：

- **应用组**：kintone系统管理可以禁止部分用户使用某个应用组中的所有应用。请不要指定其应用组禁止了某些人的应用，否则这些用户仍能在 |Fess| 中搜索到记录
- **组织间访问限制**：必须关闭cybozu.com的“Block access between organizations”。启用时，执行爬取的用户可能只能看到组织或组的部分成员，从拒绝访问的行中遗漏的用户可能会被后面的行允许
- **动态组**：如果应用的访问权限拒绝了成员由条件决定的组，请确认这些用户无法在 |Fess| 中搜索到该应用的记录

已删除的内容与已撤销的访问权限
==============================

当脚本使用 ``kintone.roles`` 时，如果数据存储配置中未指定，则适用 ``keep_expires_docs=false`` 。爬取成功时，本次爬取未读取到的文档会被删除。带有已被撤销访问权限用户角色的旧文档也会被删除。

不使用 ``kintone.roles`` 时，适用 |Fess| 的默认行为，在kintone中删除的内容在文档过期前（通用设置的“删除以前的文档”，默认3天）仍可搜索。

.. warning::

   爬取失败期间，旧文档不会被删除，在过期前仍可搜索。带有已撤销访问权限的文档同样如此。请监控“系统信息”→“故障URL”。

错误处理
========

- 如果无法读取应用、访问权限、空间、用户列表或记录列表，或者无法为文档建立索引，则爬取视为失败，之前爬取的文档不会被删除。爬虫作业本身的状态仍为 ``ok`` ，因此请检查“系统信息”→“故障URL”和爬虫日志。
- HTTP 429、5xx和连接失败最多重试 ``max_retry_count`` 次。如果有 ``Retry-After`` 标头，则等待该时间（最长600秒）。

限制事项
========

- 能搜索到记录的人可能比kintone中少。使用 ``kintone.roles`` 时，设置了记录访问权限的应用的记录，以及设置了访问权限的字段的内容，即使是kintone允许的人也无法搜索到。
- cybozu.com的 ``Administrator`` 账户不会获得角色。请使用 ``default_permissions`` 为管理员授权。
- 没有增量爬取。
- kintone限制每个应用每天的API请求数。一次爬取对每个应用发出几次请求，并且每500条记录发出一次请求。

故障排除
========

爬取失败
--------

1. 确认该用户可以查看应用的记录和字段；使用 ``kintone.roles`` 时，确认可以管理应用
2. 确认该用户未启用双重认证，且允许使用密码认证
3. 确认 ``apps`` 中没有指定访客空间中的应用
4. 确认 ``url`` 是不会被重定向的最终URL。连接器不会跟随HTTP重定向

搜索结果中不显示
----------------

1. 如果脚本中有 ``role=kintone.roles`` ，请确认 |Fess| 用户名与 ``user_name`` 指定的名称一致（区分大小写）
2. 检查应用的访问权限，并确认应用没有记录访问权限
3. 如果没有 ``role=`` 行，请确认“权限”字段不为空

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`../../admin/dataconfig-guide` - 数据存储设置指南
- :doc:`../../admin/failureurl-guide` - 故障URL
- :doc:`../../admin/plugin-guide` - 插件管理指南
- `fess-ds-kintone <https://github.com/codelibs/fess-ds-kintone>`__
