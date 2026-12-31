==================================
ServiceNow连接器
==================================

概述
====

ServiceNow连接器提供获取ServiceNow知识库中已发布的文章并注册到 |Fess| 索引的功能。它使用OAuth客户端凭据令牌读取Table API。可以按照ServiceNow的用户条件（user criteria）将每个文档限制为能够阅读它的用户（参见下文的“权限”）。

此功能需要 ``fess-ds-servicenow`` 插件。

.. note::

   该插件是新插件，定位为实验性（Experimental）。今后参数和行为可能会发生变化。问题报告和功能需求请提交到该仓库的 `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__ 。

.. warning::

   如果自定义访问控制（ACL）、业务规则、IP或SSO限制，或用户条件的自定义字段比用户条件更严格地限制了知识内容，请不要使用本连接器。这些设置无法通过API获知，因此在ServiceNow中无法阅读文章的人可能会搜索到这些文档。域隔离的实例也是如此，除非集成用户能看到所有域。

支持的内容
==========

为每篇已发布、处于启用状态、属于启用的知识库、且“Valid to”日期为今天（UTC）或之后的文章创建一个文档。没有该日期的文章会被ServiceNow从搜索中隐藏，因此不建立索引。

不为附件、评论、文章模板的字段和知识块建立索引。

每次爬取都是完整爬取。

前提条件
========

1. 需要 |Fess| 15.11或更高版本
2. 需要安装插件
3. 需要ServiceNow中的OAuth客户端和集成用户

插件安装
--------

从管理界面的“系统”→“插件”进行安装，或执行 ``bin/fess-setup install plugin fess-ds-servicenow`` 并重启 |Fess| 。详情请参见 :doc:`../../admin/plugin-guide` 。

ServiceNow端设置
----------------

1. 将系统属性 ``glide.oauth.inbound.client.credential.grant_type.enabled`` 设置为 ``true`` 。
2. 为外部客户端创建OAuth API端点（Application Registry），并将其“OAuth Application User”设置为下述集成用户。记下客户端ID和客户端密钥。
3. 如果使用REST API Auth Scopes，请为客户端授予包含Table API的范围。

集成用户
~~~~~~~~

请使用专用用户，并为其分配一个自定义角色，该角色仅授予对以下表及其字段的 **读取** 权限。

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - 表
     - 何时需要
   * - ``kb_knowledge_base`` 、 ``kb_knowledge``
     - 始终需要
   * - ``kb_uc_can_read_mtom`` 、 ``kb_uc_cannot_read_mtom`` 、 ``kb_uc_cannot_contribute_mtom`` 、 ``user_criteria``
     - 使用 ``servicenow.roles`` 时
   * - ``sys_user`` 、 ``sys_user_group`` 、 ``sys_user_grmember`` 、 ``sys_user_role`` 、 ``sys_user_has_role``
     - 使用 ``servicenow.roles`` 时
   * - ``sys_properties`` （``glide.knowman.block_access_with_no_user_criteria``）
     - 使用 ``servicenow.roles`` 时。如果无法读取，没有“Can Read”条件的知识库将按关闭处理
   * - ``m2m_kb_knowledge_to_block``
     - 使用 ``servicenow.roles`` 且启用了知识块时

集成用户还必须能够阅读所爬取知识库中的所有已发布文章，例如将其作为这些知识库“Can Read”的成员。（``knowledge_admin`` 也可以做到，但它会授予写入权限。）

.. warning::

   集成用户必须能看到这些表的所有行。当发现缺少记录或字段时爬取会失败，但ServiceNow在查询之前过滤掉的行（before query业务规则、域隔离、数据过滤）无法被发现，而被隐藏的“Cannot Read”行或组成员关系会扩大访问范围。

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
     - Company ServiceNow
   * - 处理程序名称
     - ServiceNowDataStore
   * - 权限
     - （使用 ``role=servicenow.roles`` 时请留空，参见“权限”）
   * - 状态
     - 启用

参数设置
--------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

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
     - 实例的URL（``http`` 或 ``https``）。同时也是文档URL的基础
   * - ``client_id``
     - 是
     - OAuth客户端的客户端ID
   * - ``client_secret``
     - 是
     - 客户端密钥。保存时会被加密，并且不会传递给脚本
   * - ``knowledge_bases``
     - 否
     - 以逗号分隔的知识库 ``sys_id`` 列表。为空时爬取所有启用的知识库
   * - ``user_name``
     - 视条件而定
     - 与 |Fess| 用户名对应的ServiceNow字段：``user_name`` 或 ``email`` 。当脚本使用 ``servicenow.roles`` 时必需
   * - ``default_permissions``
     - 否
     - 以逗号分隔的、添加到 ``servicenow.roles`` 的权限列表（``{user}name`` 、 ``{group}name`` 、 ``{role}name``）
   * - ``public_permissions``
     - 否
     - 以逗号分隔的、授予在ServiceNow中向所有人开放的文章的权限列表（例如 ``{role}guest``）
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

   如果 ``url`` 、 ``client_id`` 、 ``client_secret`` 、 ``knowledge_bases`` 、 ``user_name`` 、数值或权限的指定无效，爬取会失败。

脚本设置
--------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

可用字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 字段
     - 说明
   * - ``servicenow.url``
     - 文章在ServiceNow上的URL（``kb_view.do``）
   * - ``servicenow.title``
     - 简短描述（short description）
   * - ``servicenow.content``
     - HTML正文的文本，或按原样的Wiki文本
   * - ``servicenow.number``
     - 文章编号
   * - ``servicenow.knowledge_base``
     - 知识库的标题
   * - ``servicenow.language``
     - 文章的语言
   * - ``servicenow.created`` 、 ``servicenow.updated`` 、 ``servicenow.valid_to``
     - 日期
   * - ``servicenow.roles``
     - 搜索角色（参见“权限”）。仅当脚本引用它时才设置

权限
====

“权限”字段与脚本的关系
----------------------

连接器将能够查看文档的人员作为 ``servicenow.roles`` 提供，是否使用由脚本决定。

- 指定 ``role=servicenow.roles`` 时，文档的角色会替换为 ``servicenow.roles`` 的值。连接器会将“权限”字段的值包含在 ``servicenow.roles`` 中，因此“权限”字段的值仍然适用。
- 如果没有任何脚本值引用 ``servicenow.roles`` ，文档的角色只有“权限”字段的值。不会读取用户条件，所有已发布的文章都会建立索引，包括ServiceNow限制访问的文章。

``servicenow.roles`` 包含以下内容：

- 能够阅读该文章的用户（见下文）
- ``default_permissions`` 的值
- 数据存储配置的“权限”字段的值
- ``public_permissions`` 的值（仅限向所有人开放的文章）

没有组的角色：组和ServiceNow角色会展开为其用户。如果一篇文章既没有可阅读的用户，也没有 ``default_permissions`` 和 ``public_permissions`` ，即使“权限”字段有值，也不会建立索引。

.. warning::

   使用 ``servicenow.roles`` 时，请从“权限”字段中删除 ``{role}guest`` 。新建界面会在该字段中预先填入 ``{role}guest`` （授予未登录的匿名搜索用户的角色）。如果保留，它会被添加到 ``servicenow.roles`` 中，任何人都能搜索到受限文章。如果“权限”字段或 ``default_permissions`` 中包含访客角色，连接器每次爬取都会在日志中输出警告。

能够阅读的用户
--------------

能够阅读的用户是处于启用状态且未被锁定的用户中，位于知识库和文章的“Can Read”条件中（各自设置了条件时），并且不在两者的任何“Cannot Read”条件中、也不在知识库的“Cannot Contribute”条件中的用户。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 条件列表
     - 评估的内容
   * - Can Read
     - 用户；组（启用的组的直接成员）；角色（需要提升权限的特权角色除外）。未启用的条件不授予任何权限
   * - Cannot Read、Cannot Contribute
     - 用户；组（包括子组）。未启用的条件和组同样生效

没有“Can Read”条件的知识库，只有当 ``glide.knowman.block_access_with_no_user_criteria`` 为 ``false`` 时才向所有人开放。其中没有“Can Read”条件的文章即为向所有人开放的文章，会被授予 ``public_permissions`` 。指定 ``public_permissions`` 即表示您声明其中包含的所有人都可以阅读这些文章。如果不指定，这些文章只能通过 ``default_permissions`` 搜索到，或者不建立索引。

``{role}guest`` 仅适用于匿名搜索，已登录的 |Fess| 用户不具有访客角色。如果要让已登录用户也能看到开放的文章，请添加所有人都拥有的权限（例如 ``{role}guest,{group}staff``）。

被排除的内容
------------

无法在ServiceNow之外评估的内容会被排除，并在爬虫日志中输出警告，爬取仍然成功。在以下情况下会跳过知识库或文章：

- 某个条件指定了公司、地点或部门，是脚本条件或高级（advanced）条件，没有任何指定，或在“Match All”下包含多种指定
- 某个“Can Read”条件启用了“Match All”且一项指定中有多个值（在“Cannot Read”和“Cannot Contribute”条件中，每个值都会拒绝）
- 某个“Cannot Read”或“Cannot Contribute”条件指定了角色
- 它属于global以外的域

在以下情况下也会跳过文章：

- 其“Roles”字段已填写
- 它包含或曾经包含知识块
- 它向所有人开放，但有条件拒绝了部分用户

不会添加知识库的贡献者、所有者、经理、知识管理员、所有者组以及系统管理员。请使用 ``default_permissions`` 为他们授权。

用户名的对应
------------

``user_name`` 指定ServiceNow用户的哪个字段与 |Fess| 的用户名一致。请选择值与 |Fess| 登录名相同且用户无法自行编辑的字段。

名称保留大小写。如果多个账户拥有忽略大小写后相同的名称，只有当这些账户全部可以阅读时才授予角色。名称 ``guest`` 和包含反斜杠的名称永远不会被授予角色。

.. note::

   首次爬取后，请分别以被拒绝阅读某篇文章的用户和允许阅读的用户进行搜索，并将结果与ServiceNow进行比较。

已删除的内容与已撤销的访问权限
==============================

当脚本使用 ``servicenow.roles`` 时，如果数据存储配置中未指定，则适用 ``keep_expires_docs=false`` 。爬取成功时，本次爬取未读取到的文档会被删除。带有已被撤销访问权限用户角色的旧文档也会被删除。成员关系的变更在下一次成功的爬取时生效。

不使用 ``servicenow.roles`` 时，适用 |Fess| 的默认行为，从ServiceNow中移除的内容在文档过期前（通用设置的“删除以前的文档”，默认3天）仍可搜索。

.. warning::

   爬取失败期间，旧文档及其角色不会被删除，在过期前仍可搜索。请监控“系统信息”→“故障URL”。

错误处理
========

- 当连接器发现无法读取知识库、列表、页面、字段或被引用的记录（例如组成员关系中的用户），或者无法为文档建立索引时，爬取视为失败，之前爬取的文档不会被删除。爬虫作业本身的状态仍为 ``ok`` ，因此请检查“系统信息”→“故障URL”和爬虫日志。
- HTTP 429、5xx和连接失败最多重试 ``max_retry_count`` 次。如果有 ``Retry-After`` 标头，则等待该时间（最长600秒）。

限制事项
========

- 没有增量爬取。
- 可阅读的用户越多，相应的每个文档上的角色列表就越长。
- 读取表的过程中如果有记录被添加或删除，该次爬取可能失败。

故障排除
========

爬取失败
--------

1. 检查 ``client_id`` 和 ``client_secret`` ，并确认已启用客户端凭据授权
2. 确认集成用户可以读取上述表和字段以及所有已发布的文章
3. 确认 ``knowledge_bases`` 指定的是启用的知识库的 ``sys_id``
4. 确认 ``url`` 是不会被重定向的最终URL。连接器不会跟随HTTP重定向

搜索结果中不显示
----------------

1. 在爬虫日志中查看被跳过的知识库和文章
2. 确认文章已发布、处于启用状态，且“Valid to”日期为今天或之后
3. 如果脚本中有 ``role=servicenow.roles`` ，请确认 |Fess| 用户名与 ``user_name`` 指定字段的值一致（区分大小写）。向所有人开放的文章需要 ``public_permissions``
4. 如果没有 ``role=`` 行，请确认“权限”字段不为空

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`../../admin/dataconfig-guide` - 数据存储设置指南
- :doc:`../../admin/failureurl-guide` - 故障URL
- :doc:`../../admin/plugin-guide` - 插件管理指南
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
