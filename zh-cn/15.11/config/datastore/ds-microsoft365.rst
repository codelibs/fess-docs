==================================
Microsoft 365连接器
==================================

概述
====

Microsoft 365连接器提供从Microsoft 365服务（OneDrive、OneNote、Teams、SharePoint、Outlook邮件）获取数据并注册到
|Fess| 索引的功能。

此功能需要 ``fess-ds-microsoft365`` 插件。

.. note::

   本连接器所针对的SharePoint是SharePoint Online（Microsoft 365）。如需爬取本地部署版的
   SharePoint Server（2013、2016、2019、Subscription Edition），请使用
   :doc:`ds-sharepoint`\ 。

支持的服务
==========

- **OneDrive**：用户云端硬盘、组云端硬盘、共享文档
- **OneNote**：笔记本（站点、用户、组）
- **Teams**：频道、消息、聊天
- **SharePoint Document Libraries**：文档库元数据
- **SharePoint Lists**：列表和列表项
- **SharePoint Pages**：站点页面、新闻文章
- **Outlook邮件** （Experimental）：所指定邮箱中邮件的正文（参见下文的“Outlook邮件（Experimental）”）

前提条件
========

1. 需要安装插件
2. 需要Azure AD应用程序注册
3. 需要Microsoft Graph API权限设置和管理员同意
4. Java 21、|Fess| 15.2.0以上

插件安装
--------

方法1：直接放置JAR文件

::

    # 从CodeLibs仓库下载（15.8.0 及以后的版本不在 Maven Central 上）
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # 放置
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # 或者
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

方法2：从源代码构建

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

安装后，请重启 |Fess|\ 。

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
     - Microsoft 365 OneDrive
   * - 处理程序名称
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - 状态
     - 启用

.. warning::

   “新建”界面会在“权限”字段中预先填入 ``{role}guest``。OneDrive、OneNote、Teams、SharePoint 文档库、SharePoint 列表和 SharePoint 页面这些数据存储会把“权限”字段的值添加到每个文档的角色中（``file.roles``、``message.roles`` 等）。如果保留该值，包括个人 OneDrive 中的文件和 Teams 聊天消息在内的所有文档，任何人（包括未登录的用户）都能搜索到。如需应用 Microsoft 365 的权限，请从“权限”字段中删除 ``{role}guest`` 并重新爬取。SharePoint 列表、SharePoint 页面和 OneNote 站点笔记本不会从 Microsoft 365 获得权限：请在 ``default_permissions`` 或“权限”字段中指定读者，否则任何人都搜索不到。Outlook邮件数据存储在存在访客角色时会以错误停止（参见“Outlook邮件（Experimental）”）。

参数设置（通用）
----------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

通用参数列表
~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``tenant``
     - 是
     - Azure AD租户ID
   * - ``client_id``
     - 是
     - 应用注册的客户端ID
   * - ``client_secret``
     - 是（指定 ``username`` 和 ``password`` 时不需要）
     - 应用注册的客户端密钥
   * - ``username``
     - 否
     - 委托身份验证的用户名。 ``OneNoteDataStore`` 必需（参见下文的“各数据存储所需权限”）
   * - ``password``
     - 否
     - 委托身份验证的密码。必须与 ``username`` 一起指定
   * - ``number_of_threads``
     - 否
     - 并行处理线程数（默认：1）
   * - ``ignore_error``
     - 否
     - 出错时继续处理（默认：false）
   * - ``max_content_length``
     - 否
     - 获取内容的最大大小（默认：-1，无限制）
   * - ``cache_size``
     - 否
     - 用户/组信息的缓存大小（默认：10000）
   * - ``proxy_host``
     - 否
     - HTTP代理主机
   * - ``proxy_port``
     - 否
     - HTTP代理端口
   * - ``proxy_username``
     - 否
     - 代理认证用户名
   * - ``proxy_password``
     - 否
     - 代理认证密码

Azure AD应用程序注册
====================

1. 在Azure Portal注册应用程序
------------------------------

在 https://portal.azure.com 打开Azure Active Directory：

1. 点击“应用注册”→“新注册”
2. 输入应用程序名称
3. 选择支持的账户类型
4. 点击“注册”

2. 创建客户端密钥
-----------------

在“证书和密钥”中：

1. 点击“新建客户端密钥”
2. 设置描述和有效期
3. 复制密钥值（之后无法再查看，请注意）

3. 添加API权限
--------------

在“API权限”中：

1. 点击“添加权限”
2. 选择“Microsoft Graph”
3. 选择“应用程序权限”（OneNote选择“委托的权限”；参见下文的OneNoteDataStore）
4. 添加所需权限（参见下文）
5. 点击“授予管理员同意”

各数据存储所需权限
==================

OneDriveDataStore
-----------------

必需权限：

- ``Files.Read.All``

条件权限：

- ``User.Read.All`` - user_drive_crawler=true 时
- ``Group.Read.All`` - group_drive_crawler=true 时
- ``Sites.Read.All`` - shared_documents_drive_crawler=true 时

OneNoteDataStore
----------------

.. note::

   Microsoft已于2025年3月31日停用对Microsoft Graph OneNote API的仅应用访问，因此 ``OneNoteDataStore`` 必须以用户身份登录。请仅在OneNote的数据存储配置参数中指定 ``username`` 和 ``password`` （该配置不需要 ``client_secret`` ）。只指定其中一个会报错。请在应用注册中启用“允许公共客户端流”，并将下列权限作为 **委托的权限** 授予并进行管理员同意。该账户不能受多重身份验证或会阻止此登录的条件访问策略限制（使用的是Microsoft已弃用的资源所有者密码凭据流）。爬取范围仅限于该账户可见的内容：其可读取站点的笔记本、其作为成员所属组的笔记本，个人笔记本仅限所有者已与该账户共享的部分。

必需权限：

- ``Notes.Read.All``

条件权限：

- ``User.Read.All`` - user_note_crawler=true 时
- ``Group.Read.All`` - group_note_crawler=true 时
- ``Sites.Read.All`` - site_note_crawler=true 时

TeamsDataStore
--------------

必需权限：

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

条件权限：

- ``Chat.Read.All`` - 指定chat_id时
- ``Files.Read.All`` - append_attachment=true 时

SharePointDocLibDataStore
-------------------------

必需权限：

- ``Files.Read.All``
- ``Sites.Read.All``

或 ``Sites.Selected``\ （指定site_id时，需要为每个站点设置）

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

必需权限：

- ``Sites.Read.All``

或 ``Sites.Selected``\ （指定site_id时，需要为每个站点设置）

OutlookDataStore
----------------

必需权限：

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read`` 可以限定为所爬取的邮箱：不在Microsoft Entra ID中授予同意，而是指定包含这些邮箱的管理范围，将Exchange Online的RBAC角色 ``Application Mail.Read`` 分配给应用程序（参见 `应用程序的基于角色的访问控制 <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__ ）。请不要同时在Entra ID中同意 ``Mail.Read`` ：两种授权会叠加，应用程序将能读取所有邮箱。``Mail.ReadBasic`` 不返回邮件正文。

脚本设置
========

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

可用字段：

- ``file.name`` - 文件名
- ``file.description`` - 文件描述
- ``file.contents`` - 文本内容
- ``file.mimetype`` - MIME类型
- ``file.filetype`` - 文件类型
- ``file.created`` - 创建时间
- ``file.last_modified`` - 最后更新时间
- ``file.size`` - 文件大小
- ``file.web_url`` - 在浏览器中打开的URL
- ``file.url`` - 文件URL
- ``file.id`` - 云端硬盘项目ID
- ``file.ctag`` - 变更标签（cTag）
- ``file.etag`` - 实体标签（eTag）
- ``file.webdav_url`` - WebDAV URL
- ``file.parent_id`` - 父文件夹的ID
- ``file.parent_name`` - 父文件夹名称
- ``file.parent_path`` - 父文件夹路径
- ``file.roles`` - 访问权限

.. note::

   除上述字段外，还可以使用 ``file.createdby_user`` 、 ``file.last_modifiedby_user`` 、 ``file.image`` 、
   ``file.video`` 、 ``file.special_folder`` 等Microsoft Graph元数据字段。

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

可用字段：

- ``notebook.name`` - 笔记本名称
- ``notebook.contents`` - 节和页面的整合内容（包括节组内的内容）
- ``notebook.size`` - 内容大小（字符数）
- ``notebook.created`` - 创建时间
- ``notebook.last_modified`` - 最后更新时间
- ``notebook.web_url`` - 在浏览器中打开的URL
- ``notebook.roles`` - 访问权限

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

可用字段：

- ``message.title`` - 消息标题
- ``message.content`` - 消息内容
- ``message.body`` - 消息正文（包含HTML的原始数据）
- ``message.subject`` - 消息主题
- ``message.summary`` - 消息摘要
- ``message.importance`` - 重要程度
- ``message.from`` - 发送者信息
- ``message.created_date_time`` - 创建时间
- ``message.last_modified_date_time`` - 最后更新时间
- ``message.last_edited_date_time`` - 最后编辑时间
- ``message.deleted_date_time`` - 删除时间
- ``message.web_url`` - 在浏览器中打开的URL
- ``message.id`` - 消息ID
- ``message.etag`` - 实体标签
- ``message.locale`` - 语言区域
- ``message.chat_id`` - 聊天ID
- ``message.reply_to_id`` - 被回复消息的ID
- ``message.channel_identity`` - 频道标识信息（团队ID、频道ID）
- ``message.mentions`` - 提及信息
- ``message.attachments`` - 附件信息
- ``message.replies`` - 回复消息
- ``message.hosted_contents`` - 内联内容（图像等）
- ``message.roles`` - 访问权限

顶层字段（仅在频道消息时设置）：

- ``team`` - 团队（Microsoft Graph的 ``Group`` 对象）
- ``channel`` - 频道（Microsoft Graph的 ``Channel`` 对象）
- ``parent`` - 父消息（回复消息时设置）

成员与权限：

- 共享频道的角色来自其全部成员（``allMembers``），包括共享到的团队的成员和其他租户的成员。
- 聊天作为一个文档建立索引，因此只有当向成员共享的历史记录（``visibleHistoryStartDateTime``）追溯到第一条消息（系统事件除外）时，该成员才获得角色。仅获得部分历史记录的成员无法搜索到该聊天。

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

可用字段：

- ``doclib.name`` - 文档库名称
- ``doclib.description`` - 库描述
- ``doclib.content`` - 搜索用整合内容
- ``doclib.created`` - 创建时间
- ``doclib.modified`` - 最后更新时间
- ``doclib.url`` - SharePoint URL
- ``doclib.web_url`` - 在浏览器中打开的URL
- ``doclib.id`` - 文档库ID
- ``doclib.type`` - 文档类型
- ``doclib.site_name`` - 站点名称
- ``doclib.site_url`` - 站点URL
- ``doclib.roles`` - 访问权限

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

可用字段：

- ``item.title`` - 列表项标题
- ``item.content`` - 文本内容
- ``item.created`` - 创建时间
- ``item.modified`` - 最后更新时间
- ``item.url`` - SharePoint URL
- ``item.web_url`` - 在浏览器中打开的URL
- ``item.id`` - 列表项ID
- ``item.content_type`` - 内容类型
- ``item.fields`` - 所有字段的映射
- ``item.roles`` - 访问权限

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

可用字段：

- ``page.title`` - 页面标题
- ``page.content`` - 页面内容
- ``page.created`` - 创建时间
- ``page.modified`` - 最后更新时间
- ``page.url`` - SharePoint URL
- ``page.web_url`` - 在浏览器中打开的URL
- ``page.id`` - 页面ID
- ``page.description`` - 页面描述
- ``page.author`` - 创建者
- ``page.type`` - 页面类型（news/article/page）
- ``page.site_name`` - 站点名称
- ``page.site_url`` - 站点URL
- ``page.promotion_state`` - 推广状态
- ``page.roles`` - 访问权限

未发布的页面：只为 ``publishingState.level`` 为 ``published`` 的页面，或Graph未报告级别的页面建立索引。
已签出的页面（草稿，或带有未发布更改的已发布页面）会被跳过，因为Graph返回其最新版本，且无法读取已发布版本。
之前爬取建立索引的文档会保留到过期为止。在参数中指定 ``keep_expires_docs=false`` 时，会在下一次爬取成功后删除。

Outlook邮件
-----------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

可用字段：

- ``mail.title`` - 主题
- ``mail.content`` - 正文（文本）
- ``mail.from`` - 发件人（``名称 <地址>`` 格式）
- ``mail.to`` - 收件人（以逗号分隔）
- ``mail.cc`` - 抄送人（以逗号分隔，不读取密送）
- ``mail.mailbox`` - 邮箱的用户主体名称
- ``mail.id`` - 邮件ID
- ``mail.web_url`` - 在Outlook网页版中打开该邮件的链接
- ``mail.roles`` - 访问权限
- ``mail.received_date_time`` - 接收时间
- ``mail.sent_date_time`` - 发送时间
- ``mail.created_date_time`` - 创建时间
- ``mail.last_modified_date_time`` - 最后修改时间

各数据存储的附加参数
====================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Microsoft 365 组云端硬盘（``group_drive_crawler``）中的每个文件，除了文件自身权限对应的角色外，还会获得该组的角色。因此，仅与组内部分成员共享的文件或文件夹，组内所有成员都能搜索到。如果不希望索引这些文件，请用 ``exclude_pattern`` 排除。它是一个需要匹配文件完整 URL（``file.url``，百分号编码形式）的正则表达式，例如 ``exclude_pattern=.*/Confidential/.*``。该模式适用于此数据存储设置爬取的所有云端硬盘。

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
-----------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

Outlook邮件
-----------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``mailboxes``
     - 是
     - 以逗号分隔的、要爬取的邮箱列表：用户主体名称或对象ID。没有指定全部邮箱的设置
   * - ``default_permissions``
     - 否
     - 添加到本数据存储配置所有邮件的权限。此处指定的人员可以阅读该配置中的所有邮箱

同时需要 ``tenant`` 、 ``client_id`` 和 ``client_secret`` ；不接受 ``username`` 和 ``password`` 。代理参数适用。不使用 ``number_of_threads`` 、 ``ignore_error`` 、 ``include_pattern`` 和 ``exclude_pattern`` ：邮箱逐个读取。

Outlook邮件（Experimental）
===========================

``OutlookDataStore`` 为 ``mailboxes`` 中指定邮箱的邮件正文建立索引，每封邮件与每个邮箱的组合对应一个文档。它包含在 ``fess-ds-microsoft365`` 插件15.11及以后版本中。

.. note::

   该数据存储是新功能，定位为实验性（Experimental）。今后参数和行为可能会发生变化。问题报告和功能需求请提交到该仓库的 `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__ 。

能够阅读邮件的用户
------------------

每封邮件以下列角色建立索引：

- 其所在邮箱的账户（对象ID和用户主体名称。以其他名称登录 |Fess| 的用户，例如Active Directory短名称，不会匹配）
- ``default_permissions``
- 数据存储配置的“权限”字段

不会从Microsoft 365读取代理人、成员和文件夹共享。请在脚本中保留 ``role=mail.roles`` 。如果没有该行，文档只有“权限”字段的角色；若有邮件将在没有任何角色的情况下建立索引，爬取会失败。

.. warning::

   请删除新建界面在“权限”字段中预先填入的 ``{role}guest`` 。如果“权限”或 ``default_permissions`` 中包含访客角色，爬取会在读取任何内容之前以错误停止。

- **个人邮箱**：将“权限”和 ``default_permissions`` 留空，这样只有邮箱所有者能搜索到邮件。
- **共享邮箱**：为其单独创建数据存储配置，并在“权限”中指定可阅读的人员。共享邮箱自身的账户与其他邮箱一样会获得角色；如果按照Microsoft对共享邮箱的建议阻止了该账户登录，则没有人拥有该角色。
- “权限”或 ``default_permissions`` 中指定的人员可以阅读该配置中的所有邮箱，因此请不要在同一配置中混合个人邮箱和共享邮箱。

读取范围
--------

读取每个邮箱的所有邮件文件夹，但不包括草稿以及直接位于垃圾邮件或已删除邮件中的邮件。这两个文件夹的子文件夹中的邮件会建立索引。同一封邮件位于两个邮箱时，会成为两个文档，各有自己的读者。

Outlook邮件的限制事项
---------------------

- 没有日期限制，也没有增量爬取：每次运行都会读取并索引所有邮件，变更和删除在下次运行时反映。
- 某个邮箱或邮件失败的爬取会以错误结束，记录故障URL，并且不删除任何旧文档。在持续失败期间，已删除的邮件、已移除的邮箱和已移除的读者仍可搜索，直到有一次爬取成功或文档过期：请修正或删除该项。
- 读者以最后一次成功爬取时为准。后来分配给他人的用户主体名称，在此之前仍会匹配旧文档。
- 在列出邮箱内容时被移动或删除的邮件，可能导致另一封邮件直到下次运行才被读取。
- 仅为邮件正文建立索引，不包括附件。加密或受权限保护的邮件可能没有可读文本。
- 不爬取日历、联系人、Microsoft 365组邮箱和存档邮箱。
- 如果未指定， ``keep_expires_docs`` 为 ``false`` ，带有过时角色的文档会在下一次成功的爬取时删除。

使用示例
========

爬取OneDrive全部云端硬盘
------------------------

参数：

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

脚本：

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

爬取特定团队的Teams消息
------------------------

参数：

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

脚本：

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

爬取SharePoint列表
------------------

参数：

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

脚本：

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

故障排除
========

认证错误
--------

**症状**：``Authentication failed`` 或 ``Insufficient privileges``

**确认事项**：

1. 确认租户ID、客户端ID、客户端密钥是否正确
2. 确认在Azure Portal中是否授予了所需的API权限
3. 确认是否授予了管理员同意
4. 确认客户端密钥的有效期

API速率限制错误
---------------

**症状**：``429 Too Many Requests``

**解决方法**：

1. 减少 ``number_of_threads``\ （设置为1或2）
2. 增加爬取间隔
3. 设置 ``ignore_error=true`` 继续处理

无法获取数据
------------

**症状**：爬取成功但文档数为0

**确认事项**：

1. 确认目标数据是否存在
2. 确认API权限是否正确设置
3. 确认用户/组云端硬盘爬虫设置
4. 在日志中确认错误信息

确认SharePoint站点ID的方法
--------------------------

使用PowerShell确认：

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

或者，使用Microsoft Graph API：

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

大量数据爬取
------------

**解决方法**：

1. 分割成多个数据存储（按站点、云端硬盘等）
2. 通过计划设置分散负载
3. 调整 ``number_of_threads`` 进行并行处理
4. 只爬取特定文件夹/站点

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-sharepoint` - SharePoint Server连接器（本地部署版）
- :doc:`ds-gsuite` - Google Workspace连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储配置指南
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
