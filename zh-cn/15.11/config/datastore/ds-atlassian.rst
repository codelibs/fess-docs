==================================
Atlassian连接器
==================================

概述
====

Atlassian连接器提供从Atlassian产品（Jira、Confluence）获取数据并注册到 |Fess| 索引的功能。

此功能需要 ``fess-ds-atlassian`` 插件。

支持的产品
==========

- Jira（Cloud / Server / Data Center）
- Confluence（Cloud / Server / Data Center）

前提条件
========

1. 需要安装插件
2. 需要Atlassian产品的适当认证信息
3. Cloud版可使用OAuth 2.0，Server版可使用OAuth 1.0a或Basic认证

插件安装
------------------------

从管理界面的“系统”→“插件”安装：

1. 从 `CodeLibs仓库 <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ 下载 ``fess-ds-atlassian-X.X.X.jar``\ （15.8.0及以后版本不在Maven Central上）
2. 从插件管理界面上传并安装
3. 重启 |Fess|

设置方法
========

从管理界面的“爬虫”→“数据存储”→“新建”进行设置。

基本设置
--------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 项目
     - 设置示例
   * - 名称
     - Company Jira/Confluence
   * - 处理程序名称
     - JiraDataStore 或 ConfluenceDataStore
   * - 状态
     - 启用

参数设置
----------------

Cloud版（OAuth 2.0）示例：

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Server版（Basic认证）示例：

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Server版（OAuth 1.0a）示例：

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

参数列表
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必须
     - 说明
   * - ``home``
     - 是
     - Atlassian实例的URL
   * - ``deployment``
     - 否
     - Atlassian Cloud设为 ``cloud``，Data Center或Server设为 ``datacenter``\ （也可指定 ``data_center``、``dc``）。省略时，主机名以 ``.atlassian.net`` 结尾的URL视为Cloud，其他视为Data Center
   * - ``is_cloud``
     - 否
     - 已弃用（请使用 ``deployment``）。Cloud版设为 ``true``，Data Center / Server版设为 ``false``。目前仍然有效，使用时日志中会输出警告，但同时指定两者时以 ``deployment`` 为准。计划在16.0中删除
   * - ``auth_type``
     - 是
     - 认证类型：``oauth``、``oauth2``、``basic``、``pat``
   * - ``oauth.consumer_key``
     - OAuth 1.0a时
     - Consumer Key（通常为 ``OauthKey``）
   * - ``oauth.private_key``
     - OAuth 1.0a时
     - RSA私钥（PEM格式）
   * - ``oauth.secret``
     - OAuth 1.0a时
     - 验证码
   * - ``oauth.access_token``
     - OAuth 1.0a时
     - 访问令牌
   * - ``oauth2.client_id``
     - OAuth 2.0时
     - 客户端ID
   * - ``oauth2.client_secret``
     - OAuth 2.0时
     - 客户端密钥
   * - ``oauth2.access_token``
     - OAuth 2.0时
     - 访问令牌
   * - ``oauth2.refresh_token``
     - 否
     - 刷新令牌（OAuth 2.0）
   * - ``oauth2.token_url``
     - 否
     - 令牌URL（OAuth 2.0，默认值：``https://auth.atlassian.com/oauth/token``）
   * - ``oauth2.grant_type``
     - 否
     - OAuth 2.0的授权类型：``authorization_code``\ （默认）或 ``client_credentials``。使用 ``client_credentials`` 时仅需 ``oauth2.client_id`` 和 ``oauth2.client_secret``，获取的令牌不会写回数据存储配置
   * - ``basic.username``
     - Basic认证时
     - 用户名
   * - ``basic.password``
     - Basic认证时
     - 密码
   * - ``pat.token``
     - PAT认证时
     - 个人访问令牌（``auth_type=pat``，仅Data Center）
   * - ``user_name``
     - 权限同步时
     - 用什么值表示 |Fess| 用户。Cloud为 ``email`` 或 ``account_id``，Data Center为 ``username`` 或 ``email``。请参阅“权限同步（Experimental）”
   * - ``default_permissions``
     - 否
     - 权限同步时添加到所有文档的权限（例如 ``{role}admin``）
   * - ``public_permissions``
     - 否
     - Jira权限同步时，添加到包括匿名用户在内任何人都可浏览的问题文档上的权限（例如 ``{role}guest``）
   * - ``max_permissions``
     - 否
     - Cloud权限同步时，带安全级别的问题或受查看限制的内容最多可带的用户和组数量（默认：``1000``）
   * - ``jira.jql``
     - 否
     - JQL（仅Jira，高级搜索条件）。未指定时，以所有问题（``created is not empty``）为处理对象。
   * - ``jira.max_results``
     - 否
     - Jira API每次请求的最大结果数（默认值：``50``，仅Jira）
   * - ``confluence.limit``
     - 否
     - Confluence API每次请求的最大内容数（默认值：``25``，仅Confluence）
   * - ``issue.jql``
     - 否
     - 已弃用（请使用 ``jira.jql``）。目前仍然有效，日志中会输出警告，但同时指定两者时以新名称为准。计划在16.0中删除
   * - ``issue_max_results``
     - 否
     - 已弃用（请使用 ``jira.max_results``）。处理方式同上
   * - ``content_limit``
     - 否
     - 已弃用（请使用 ``confluence.limit``）。处理方式同上
   * - ``ignore_error``
     - 否
     - 出错时是否继续处理（默认值：``true``）
   * - ``include_pattern``
     - 否
     - URL包含模式（正则表达式）
   * - ``exclude_pattern``
     - 否
     - URL排除模式（正则表达式）
   * - ``number_of_threads``
     - 否
     - 并行处理的线程数（默认值：``1``）
   * - ``proxy_host``
     - 否
     - HTTP代理主机名
   * - ``proxy_port``
     - 否
     - HTTP代理端口号
   * - ``connection_timeout``
     - 否
     - HTTP连接超时（毫秒，默认值：``20000``）
   * - ``read_timeout``
     - 否
     - HTTP读取超时（毫秒，默认值：``60000``）
   * - ``read_interval``
     - 否
     - API请求之间的最小间隔（毫秒，默认值：``0``）。该间隔由所有线程共享，因此 ``number_of_threads`` 大于 ``1`` 时也会保持

脚本设置
--------------

Jira的情况
~~~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

可用字段：

- ``issue.view_url`` - 问题的URL
- ``issue.summary`` - 问题摘要
- ``issue.description`` - 问题描述
- ``issue.comments`` - 问题评论
- ``issue.last_modified`` - 最后更新时间
- ``issue.roles`` - 可阅读该问题的用户的角色（请参阅“权限同步（Experimental）”）

Confluence的情况
~~~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

可用字段：

- ``content.view_url`` - 页面URL
- ``content.title`` - 页面标题
- ``content.body`` - 页面正文
- ``content.comments`` - 页面评论
- ``content.last_modified`` - 最后更新时间
- ``content.roles`` - 可阅读该内容的用户的角色（仅Cloud；请参阅“权限同步（Experimental）”）

.. note::
   Confluence连接器会同时获取普通页面（page）和博客文章（blogpost）。

权限同步（Experimental）
========================

``JiraDataStore`` 可以把问题的权限赋给文档，``ConfluenceDataStore`` 可以把页面或博客文章的查看权限赋给文档。
当脚本引用 ``issue.roles`` 或 ``content.roles`` 时启用，没有用于开启的参数。
未引用时行为不变。
Confluence的权限同步仅支持Cloud：在Data Center上，脚本使用 ``content.roles`` 时爬取失败。

参数：

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

脚本（Jira；Confluence为 ``role=content.roles``）：

::

    role=issue.roles

``public_permissions`` 仅用于Jira。

.. warning::

   请从数据存储配置的“权限”字段中删除 ``{role}guest``。新建的配置会预先填入该值；
   如果保留，所有问题和内容也会出现在未登录用户的搜索结果中。

``default_permissions`` 和“权限”字段的值会附加到来源权限上。
组名按Atlassian中的名称原样使用，因此 |Fess| 用户需要有同名的组（例如来自LDAP或SSO提供方）。
Atlassian Cloud经常隐藏邮箱地址。使用 ``user_name=email`` 时，无法读取地址的用户会被排除并记录到日志；
``account_id`` 不依赖邮箱地址。

权限以爬取时为准，请定期爬取以反映变更。
脚本引用角色时，除非设置了该参数，否则 ``keep_expires_docs=false``，爬取成功后会删除本次爬取中未读取到的文档。

Jira权限
--------

``issue.roles`` 包含在项目权限方案中拥有 **浏览项目** （Browse Projects）权限的对象。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 权限持有者
     - 添加到文档的内容
   * - 组
     - 该组
   * - 用户、项目负责人、报告人、当前经办人
     - 该用户
   * - 项目角色
     - 项目中该角色的用户和组
   * - 应用程序访问权限
     - 应用程序的组（“任何已登录用户”为所有应用程序的组）
   * - 任何人（anyone）
     - ``public_permissions``
   * - 自定义字段、服务项目客户（门户）
     - 无

在Cloud上，带安全级别的问题只有既能浏览项目又属于该级别的用户可以阅读。
文档会带上两者都指定的组，以及将组展开为成员后同时属于两者的用户。
仅当任何人都能同时满足两者时才添加 ``public_permissions``。
同时出现在两者中的组，其成员也会作为用户列出，因此大型组可能超过 ``max_permissions``。
超过 ``max_permissions`` 或爬取用户看不到安全级别的问题，视为权限无法读取的问题。

以下内容不建立索引；如果之前的爬取已建立索引，则删除：

- Data Center中带安全级别的问题
- 团队管理型（next-gen）项目的问题（无法读取权限）。每个项目记录一次日志
- ``default_permissions`` 和“权限”字段为空时，任何人都无法阅读的问题

当Jira拒绝返回项目或问题的权限（如403、404）或返回意外的响应时，其文档只带 ``default_permissions``；若该值为空则不建立索引。
临时性失败（网络错误，或重试后的401、408、429、5xx），以及问题、组成员或安全级别成员的列表被截断时，爬取失败，因此不会为此删除任何文档。
限定给组或角色的评论，以及服务项目的内部评论，不会包含在 ``issue.comments`` 中。
在Data Center上，服务项目的评论仅在标记为公开时包含。

爬取用户需要 **管理Jira** （Administer Jira）全局权限，并能浏览问题。
使用OAuth 2.0时需要范围 ``read:jira-work``、``read:jira-user`` 和 ``manage:jira-configuration``。
当权限接口被拒绝或无法读取安全级别的成员时，爬取在保存任何内容之前失败。

Confluence权限（Cloud）
-----------------------

能够查看内容所在空间，并且被适用于该内容的所有查看限制指定的用户可以阅读。
限制包括内容自身的限制，对页面还包括其上层所有页面、文件夹、白板和数据库的限制。博客文章不继承任何限制。
查看限制指定可以查看和可以编辑的用户；仅有编辑限制不会缩小可查看的范围。
只有一层限制时，文档带该层的用户和组。
有多层时，带所有层都指定的组，以及将组展开为成员后属于所有层的用户。

- 只读取拥有空间查看权限的用户和组。授予其他对象（如空间角色或用户类别：所有许可用户、匿名用户）的访问权限不产生任何角色，因此无法检测匿名访问，也不使用 ``public_permissions``。
- 某一层无法读取时（例如位于嵌入内容（Smart Link）之下），或受限内容的用户和组超过 ``max_permissions`` 时，文档只带 ``default_permissions``。
- 没有任何角色的内容不建立索引；如果之前的爬取已建立索引，则删除。
- 内容、限制、上层内容、空间权限或组成员的列表被截断，或读取权限发生临时性失败（网络错误，或重试后的401、408、429、5xx）时，爬取失败，因此不会为此删除任何文档。
- 正文和评论由存储格式而非渲染后的页面生成，因此 *Include Page*、*Excerpt Include* 等宏从其他内容引入的文本不会建立索引。
- 评论无法单独设置限制，因此全部包含。

爬取用户需要能够查看要建立索引的空间和内容。
使用OAuth 2.0时，除内容搜索所需的范围外，还需要 ``read:space:confluence``、``read:page:confluence``、
``read:content.metadata:confluence``、``read:folder:confluence``、``read:whiteboard:confluence``、``read:database:confluence``、
``read:confluence-groups`` 和 ``read:confluence-user``。
完全无法读取权限时，爬取在保存任何内容之前失败。

OAuth 2.0认证设置
===================

Cloud版的情况（推荐）
---------------------

1. 在Atlassian Developer Console创建应用程序
2. 获取OAuth 2.0认证信息
3. 设置所需范围：

   - Jira：``read:jira-work``、``read:jira-user``
   - Confluence：``search:confluence``、``read:confluence-content.all``、``read:confluence-user``
   - 使用权限同步需要额外的范围（请参阅“权限同步（Experimental）”）

4. 获取访问令牌和刷新令牌

OAuth 1.0a认证设置
====================

Server版的情况
--------------

1. 在Jira或Confluence中创建Application Link
2. 生成RSA密钥对：

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. 将公钥注册到Application Link
4. 将私钥设置到参数中

Basic认证设置
===============

Server版的简单设置
------------------------

.. warning::
   Basic认证在安全方面不推荐使用。请尽可能使用OAuth认证。

使用Basic认证时：

1. 准备具有管理员权限的用户账户
2. 将用户名和密码设置到参数中
3. 使用HTTPS确保安全连接

JQL高级搜索
===================

用JQL筛选Jira问题
--------------------------

仅爬取符合特定条件的问题：

::

    # 仅特定项目
    jira.jql=project = "MYPROJECT"

    # 排除特定状态
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # 指定时间段
    jira.jql=updated >= -30d

    # 组合多个条件
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

有关JQL的详细信息，请参阅 `Atlassian JQL文档 <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_\ 。

使用示例
========

Jira Cloud爬取
--------------------

参数：

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

脚本：

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n评论：\n" + issue.comments
    last_modified=issue.last_modified

Confluence Server爬取
---------------------------

参数：

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

脚本：

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n评论：\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

故障排除
======================

认证错误
----------

**症状**：``401 Unauthorized`` 或 ``403 Forbidden``

**检查项**：

1. 确认认证信息是否正确
2. Cloud版时，确认是否设置了适当的范围
3. Server版时，确认用户是否有适当权限
4. OAuth 2.0时，确认令牌的有效期

连接错误
----------

**症状**：``Connection refused`` 或连接超时

**检查项**：

1. 确认 ``home`` URL是否正确
2. 检查防火墙设置
3. 确认Atlassian实例是否正在运行
4. 确认 ``deployment`` 参数是否正确设置（省略时，确认 ``home`` 的主机名是否与环境一致）

无法获取数据
--------------------

**症状**：爬取成功但文档数为0

**检查项**：

1. 确认JQL是否过滤得过于严格
2. 确认是否为用户拥有读取权限的项目/空间
3. 确认脚本设置是否正确
4. 检查日志中是否有错误

OAuth 2.0令牌更新
-----------------------

**症状**：过一段时间后出现认证错误

**解决方法**：

OAuth 2.0访问令牌有有效期。通过设置刷新令牌可以自动更新：

::

    oauth2.refresh_token=your_refresh_token

令牌更新后，新的访问令牌和刷新令牌将自动保存回数据存储配置中，后续爬取将使用更新后的令牌，无需手动更新。

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-database` - 数据库连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储设置指南
- `Atlassian Developer <https://developer.atlassian.com/>`_
