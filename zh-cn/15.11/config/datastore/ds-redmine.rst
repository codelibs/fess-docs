==================================
Redmine连接器
==================================

概述
====

Redmine连接器提供获取Redmine项目的问题和Wiki页面并注册到 |Fess| 索引的功能。它使用REST API的API密钥进行认证。可以将每个文档限制为只有在其所属项目中能够查看它的成员才能搜索（参见下文的“权限”）。

此功能需要 ``fess-ds-redmine`` 插件。

.. note::

   该插件是新插件，定位为实验性（Experimental）。今后参数和行为可能会发生变化。问题报告和功能需求请提交到该仓库的 `GitHub Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__ 。

支持的内容
==========

- 问题（主题、描述、备注）。不为私有备注建立索引
- Wiki页面（按原样为当前正文建立索引。不展开 ``{{include}}`` 等宏）

以启用了问题跟踪或Wiki模块的项目为对象。已关闭的项目也会建立索引，但已归档的项目不会建立索引。

每次爬取都是完整爬取。

前提条件
========

1. 需要 |Fess| 15.11或更高版本
2. 需要安装插件
3. 需要启用Redmine的REST API，并准备管理员的API密钥

插件安装
--------

从管理界面的“系统”→“插件”进行安装，或执行 ``bin/fess-setup install plugin fess-ds-redmine`` 后重启 |Fess| 。详情请参阅 :doc:`../../admin/plugin-guide`。

Redmine端设置
-------------

1. 在“管理”→“配置”→“API”中启用REST API。
2. 从管理员账户的页面获取API密钥。

.. warning::

   管理员的API密钥拥有管理员的全部权限，包括写入权限。本插件只进行读取。

``api_key`` 在保存时会被加密，并且不会传递给脚本。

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
     - Company Redmine
   * - 处理程序名称
     - RedmineDataStore
   * - 权限
     - （使用 ``role=redmine.roles`` 时留空。参见“权限”）
   * - 状态
     - 启用

参数设置
--------

::

    url=https://redmine.example.com
    api_key=****************************************
    user_name=login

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
     - Redmine的URL（ ``http`` 或 ``https`` ）。如果在子路径下运行，请包含子路径。它也是文档URL的基础
   * - ``api_key``
     - 是
     - 管理员的API密钥
   * - ``projects``
     - 否
     - 项目标识列表，以逗号分隔。为空时，以所有未归档的项目为对象。子项目不会自动包含，需要单独指定
   * - ``content``
     - 否
     - ``issues`` 、 ``wiki`` 的列表，以逗号分隔（默认： ``issues,wiki`` ）
   * - ``user_name``
     - 视条件而定
     - 与 |Fess| 用户名相对应的名称种类。 ``login`` 或 ``mail`` 。脚本使用 ``redmine.roles`` 时为必需
   * - ``default_permissions``
     - 否
     - 添加到 ``redmine.roles`` 的权限列表，以逗号分隔（ ``{user}name`` 、 ``{group}name`` 、 ``{role}name`` ）
   * - ``public_permissions``
     - 否
     - 添加到公开项目的 ``redmine.roles`` 的权限列表，以逗号分隔
   * - ``max_retry_count``
     - 否
     - HTTP 429、5xx和连接失败的重试次数（默认： ``3`` ）
   * - ``connection_timeout``
     - 否
     - 连接超时（毫秒，默认： ``10000`` ）
   * - ``read_timeout``
     - 否
     - 读取超时（毫秒，默认： ``30000`` ）

.. note::

   当 ``url`` 、 ``api_key`` 、 ``content`` 、 ``projects`` 、 ``user_name`` 、数值或权限的指定无效时，爬取会失败。

脚本设置
--------

::

    url=redmine.url
    title=redmine.title
    content=redmine.content
    digest=redmine.content
    last_modified=redmine.updated
    role=redmine.roles

可用字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 字段
     - 类型
     - 说明
   * - ``redmine.type``
     - 全部
     - ``issue`` 或 ``wiki``
   * - ``redmine.project``
     - 全部
     - 项目标识
   * - ``redmine.url``
     - 全部
     - Redmine上页面的URL
   * - ``redmine.title``
     - 全部
     - 问题的主题，或Wiki页面的标题
   * - ``redmine.content``
     - 全部
     - 问题为描述和备注，Wiki页面为Wiki的正文
   * - ``redmine.author``
     - 全部
     - 创建者的名称
   * - ``redmine.created`` 、 ``redmine.updated``
     - 全部
     - 创建时间和更新时间
   * - ``redmine.number`` 、 ``redmine.tracker`` 、 ``redmine.state``
     - 问题
     - 问题编号、跟踪标签名称、状态名称
   * - ``redmine.roles``
     - 全部
     - 搜索角色（参见“权限”）。仅当脚本引用时才会设置

权限
====

“权限”字段与脚本的关系
----------------------

- 脚本中没有 ``role=`` 行时，文档的角色只有数据存储配置的“权限”字段的值。不获取成员，不需要 ``user_name`` ， ``default_permissions`` 和 ``public_permissions`` 不起作用。私有问题也可以被“权限”字段中指定的用户搜索到。
- 指定了 ``role=redmine.roles`` 时，文档的角色会被替换为 ``redmine.roles`` 的值。由于连接器会将“权限”字段的值包含到 ``redmine.roles`` 中，因此“权限”字段的值仍然适用。
- 没有任何角色的文档不会被搜索到。

``redmine.roles`` 包含以下内容：

- 文档所属项目的成员中，按其角色被允许查看的用户
- ``default_permissions`` 的值
- 数据存储配置的“权限”字段的值
- 对于公开项目， ``public_permissions`` 的值（见下文）

没有组的角色。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 文档
     - 被授予角色的成员
   * - Wiki页面
     - 角色拥有“查看Wiki”权限的成员
   * - 问题
     - 角色拥有“查看问题”权限，且符合以下任一条件的成员：角色的问题可见范围为“全部问题”；可见范围为“全部非私有问题”且问题不是私有的；成员本人是问题的创建者或指派人；成员所属的组是指派人

不会为已锁定的用户授予角色。

.. warning::

   使用 ``redmine.roles`` 时，请从“权限”字段中删除 ``{role}guest`` 。新建界面会在该字段中预先填入 ``{role}guest`` （授予未登录的匿名搜索用户的角色）。如果保留，它会被添加到 ``redmine.roles`` 中，使包括私有问题在内的私有内容无需登录即可搜索。当“权限”字段或 ``default_permissions`` 中包含访客角色时，连接器每次爬取都会向日志输出警告。

用户名的对应
------------

``user_name`` 指定Redmine用户的哪个名称与 |Fess| 的用户名一致。

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - 使用的名称
     - 注意事项
   * - ``mail``
     - 账户的邮件地址
     - 在 |Fess| 的用户名为邮件地址的环境中使用
   * - ``login``
     - Redmine的登录ID
     - 仅在Redmine和 |Fess| 的账户由同一目录发放的环境中使用。在允许用户自行注册的Redmine中，登录ID可由本人选择，因此可能与 |Fess| 中另一个人的名称一致

名称按 Redmine 返回的原样使用。 |Fess| 匹配角色时区分大小写，因此名称必须与 |Fess| 的用户名完全一致（包括大小写）。名称无法作为角色的用户（如访客用户名、包含反斜杠的名称等）会被排除并输出到日志。

公开项目
--------

未指定 ``public_permissions`` 时，即使是公开项目， ``redmine.roles`` 也只指定与非公开项目相同的人员。指定该参数，意味着使用者自己判断指定的对象全员都可以查看公开项目的问题和Wiki。连接器不会确认Redmine的“非成员”角色和“匿名用户”角色允许什么操作。 ``public_permissions`` 不会添加到私有问题，也不会添加到以“非成员”或“匿名用户”组作为成员的项目。只想授予公开项目的权限，请指定到这里而不是 ``default_permissions`` 。

``{role}guest`` 只适用于匿名搜索，已登录的 |Fess| 用户没有访客角色。若要让已登录的用户也能看到公开项目，请添加所有人都拥有的权限（例如： ``{role}guest,{group}staff`` ）。

已删除的内容与已撤销的访问权限
==============================

当脚本使用 ``redmine.roles`` 时，只要数据存储配置中未指定，即为 ``keep_expires_docs=false`` 。爬取成功后，该次爬取未读取到的文档会被删除。带有已被撤销访问权限的用户角色的旧文档也会被删除。

不使用 ``redmine.roles`` 时，采用 |Fess| 的默认行为，在Redmine中删除的内容在文档有效期（通用设置中的“删除以前的文档”，默认3天）过期之前仍可搜索。

.. warning::

   在爬取失败期间，旧文档不会被删除，在有效期过期之前仍可搜索。带有已撤销访问权限的文档也是如此。请监视“系统信息”→“失败URL”。

错误处理
========

- 当读取项目、列表、成员、问题或Wiki页面失败时，会中止该项目的处理并继续处理下一个项目。当文档无法建立索引时，会继续处理下一个文档。
- 只要有一次失败，最后就会将爬取判定为失败，并且不删除以前爬取的文档。爬虫作业本身的状态仍为 ``ok`` ，因此请检查“系统信息”→“失败URL”和爬虫日志。
- HTTP 429和5xx以及连接失败最多重试 ``max_retry_count`` 次。如果有 ``Retry-After`` 响应头，则按其指定的时间等待（最多600秒）。

限制事项
========

- 角色的跟踪标签限制不会被应用。只显示部分跟踪标签的问题的角色，会被视为显示所有跟踪标签的问题（因为REST API不返回此限制）。请不要为受影响的项目建立索引。
- 在公开项目中，对于角色可见范围比“非成员”更窄的成员，只要 ``public_permissions`` 指定了该成员拥有的权限，文档也会显示给他们。
- 以下人员即使能在Redmine中查看，也无法搜索到：不是成员的管理员（请使用 ``default_permissions`` ）、作为创建者或指派人能够查看问题的非成员、通过“非成员”或“匿名用户”的成员设置能够查看项目的人。
- 不为自定义字段、附件、论坛、新闻、文档、文件以及Wiki页面的历史记录建立索引。
- 没有增量爬取。问题和Wiki页面各自需要一次请求。
- 如果在读取列表期间问题被删除，其他问题可能会被跳过直到下一次爬取。如果问题在被读取之前被删除，该次爬取会失败。

故障排除
========

爬取失败
--------

1. 确认Redmine的REST API已启用，且 ``api_key`` 是管理员的密钥
2. 确认 ``url`` 是不会被重定向的最终URL。连接器不会跟随HTTP重定向
3. 确认 ``projects`` 中指定的是项目标识而不是项目名称，且没有指定已归档的项目

搜索结果中不显示
----------------

1. 脚本为 ``role=redmine.roles`` 时，确认 |Fess| 的用户名与 ``user_name`` 指定的名称（包括大小写）是否一致
2. 确认项目成员的角色是否允许查看
3. 没有 ``role=`` 行时，确认“权限”字段是否为空

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`../../admin/dataconfig-guide` - 数据存储配置指南
- :doc:`../../admin/failureurl-guide` - 失败URL
- :doc:`../../admin/plugin-guide` - 插件管理指南
- `fess-ds-redmine <https://github.com/codelibs/fess-ds-redmine>`__
