=====================================
|Fess| 可爬取的数据源：连接器列表
=====================================

前言
====

本页面列出了 |Fess|\ （以 Apache License 2.0 发布的开源企业搜索服务器）能够使其可被搜索的数据源。
针对每个数据源，说明导入哪些内容，以及数据源的权限是否随之一并导入。
内容基于 |Fess| 15.10，这里列出的插件均以 15.10.0 版本发布。

|Fess| 通过两种方式收集内容。

- **爬取**\ ：|Fess| 沿着网站上的链接进行抓取，并遍历文件服务器和对象存储上的目录
- **数据存储插件**\ （``fess-ds-*``）：插件通过服务的 API、数据库或文件读取记录或文件

爬取前请先检查权限
==================

无论是 Web、文件系统还是数据存储，新建的爬取配置在 **权限** 中都填有 ``{role}guest``\ 。
未登录的用户拥有该角色，因此如果保持原样，他们能够搜到该配置登记的所有文档，\ **包括在数据源端受到访问限制的文档**\ 。

要限制谁能看到什么，请在首次爬取之前执行以下任一操作。

- 从 **权限** 中删除 ``{role}guest``\ ，并填写应当能看到这些文档的组或角色，或者让数据源的权限来提供它们
- 在 **系统** → **通用** 中启用 **需要登录**\ ，使任何人都无法在未登录的情况下搜索。已登录的用户除非被分配了 ``guest`` 角色，否则并不拥有该角色，因此他们只能看到自己拥有其他角色的那些文档。这样一来，只带有 ``guest`` 角色的文档对他们是隐藏的

导入数据源的权限只完成了一半的工作：进行搜索的用户必须通过 LDAP、Active Directory 或单点登录，在 |Fess| 中拥有相同的用户名或组名。
权限是在爬取文档时写入索引的，因此数据源端的变更要到该文档被再次爬取后才会在搜索中生效。
内置的 ``admin`` 用户也会被赋予 ``guest`` 角色，因此请使用其他用户进行测试。

网站、文件系统和对象存储
========================

这些数据源通过 **爬虫** → **Web** 或 **爬虫** → **文件系统** 进行爬取。

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 数据源
     - 导入的内容
     - 数据源的权限
   * - `网站（HTTP、HTTPS） <https://fess.codelibs.org/zh-cn/stable/admin/webconfig-guide.html>`__
     - 沿链接访问到的页面和文件
     - 否。仅适用爬取配置的 **权限**
   * - `Windows 文件共享和 NAS（SMB） <https://fess.codelibs.org/zh-cn/stable/admin/fileconfig-guide.html>`__
     - ``smb://`` 和 ``smb1://`` 路径下的文件
     - 是（默认）：每个文件的访问控制列表（ACL）。不读取共享权限
   * - `本地目录和挂载目录 <https://fess.codelibs.org/zh-cn/stable/admin/fileconfig-guide.html>`__
     - |Fess| 服务器上 ``file:`` 路径下的文件
     - 是（默认）：在 Windows 上为 ACL。在 Linux 上仅为文件的所有者和所属组，即使该组没有读取权限也是如此；不读取 POSIX ACL（包括已挂载的 NAS 上的 POSIX ACL）
   * - `FTP 服务器 <https://fess.codelibs.org/zh-cn/stable/admin/fileconfig-guide.html>`__
     - ``ftp://`` 路径下的文件
     - 是（默认）：服务器返回的所有者和组，即使该组没有读取权限也是如此
   * - `Amazon S3 和 S3 兼容存储 <https://fess.codelibs.org/zh-cn/stable/admin/fileconfig-guide.html>`__
     - ``s3://`` 路径下的对象，需要 ``fess-storage-s3`` 插件
     - 否
   * - `Google Cloud Storage <https://fess.codelibs.org/zh-cn/stable/admin/fileconfig-guide.html>`__
     - ``gcs://`` 路径下的对象，需要 ``fess-storage-gcs`` 插件
     - 否

这两个存储插件已包含在 Docker 镜像中。使用 ZIP、RPM 或 DEB 包时，请先安装它们。
有关文件服务器的详细信息，请参阅 :doc:`file-server-search`\ 。
通过 JavaScript 构建内容的页面需要 `Playwright 爬虫插件 <https://fess.codelibs.org/zh-cn/stable/config/crawler-advanced.html>`__\ 。

数据存储插件
============

使用 ZIP、RPM 或 DEB 包时，数据存储插件通过 **系统** → **插件** 添加（添加后请重启 |Fess|）。
使用 Docker 时，请在 ``FESS_PLUGINS`` 中列出它们，例如 ``fess-ds-slack:15.10.0``\ ，因为从管理控制台安装的插件会在容器重新创建时丢失。
之后在 **爬虫** → **数据存储** 中创建配置。

在最后一列中，\ **是** 表示插件会从数据源读取权限。
除非另有说明，只有当数据存储配置的脚本按照该列所示将这些权限映射到 ``role`` 时，它们才会应用到文档上。

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - 数据源和插件
     - 导入的内容
     - 数据源的权限
   * - `Box <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-box.html>`__\ （``fess-ds-box``）
     - 企业中各用户的文件
     - 是：文件和文件夹上的协作关系（collaboration）。映射 ``role=file.roles``
   * - `Dropbox <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-dropbox.html>`__\ （``fess-ds-dropbox``）
     - 文件和 Dropbox Paper 文档
     - 部分（针对团队账户）：成员的文件会赋予该成员。团队文件夹中的文件会赋予 **团队的所有成员**\ ，因为不读取文件夹的成员信息。不读取单个文件的共享设置。映射 ``role=file.roles`` 或 ``role=paper.roles``
   * - `Google Drive <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-gsuite.html>`__\ （``fess-ds-gsuite``）
     - Google Drive 中的文件
     - 是：Drive 的共享设置。仅通过链接的共享不授予任何访问权限。在共享云端硬盘中不读取文件夹权限，因此位于访问受限文件夹中的文件会被视为对该共享云端硬盘的所有成员可见。映射 ``role=file.roles``
   * - `OneDrive <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-microsoft365.html>`__\ （``fess-ds-microsoft365``）
     - OneDrive 及其他 Microsoft 365 驱动器中的文件
     - 是：对每个文件拥有访问权限的用户和组，另加用户 OneDrive 的所有者。Microsoft 365 组的驱动器中的每个文件还会赋予整个组，即使该文件仅限更少的人访问。映射 ``role=file.roles``
   * - `Microsoft Teams <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-microsoft365.html>`__\ （``fess-ds-microsoft365``）
     - 频道消息，以及由 ``chat_id`` 指定的聊天中的消息
     - 是：频道或聊天的成员。映射 ``role=message.roles``
   * - `OneNote <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-microsoft365.html>`__\ （``fess-ds-microsoft365``）
     - 用户、组和站点的笔记本
     - 部分：用户或组笔记本的所有者。站点笔记本：否。映射 ``role=notebook.roles``
   * - `SharePoint Online <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-microsoft365.html>`__\ （``fess-ds-microsoft365``）
     - 列表项和页面。每个文档库作为一个条目（其中的文件由 OneDrive 数据存储导入）
     - 列表和页面：否。文档库条目：文档库根级别的权限，使用 ``role=doclib.roles``
   * - `SharePoint Server <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-sharepoint.html>`__\ （``fess-ds-sharepoint``）
     - 本地部署服务器的文档库文件、列表项和附件
     - 是，无需脚本条目即可应用：SharePoint 用户和组
   * - `Confluence 和 Jira <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-atlassian.html>`__\ （``fess-ds-atlassian``）
     - Confluence 内容和 Jira 问题（Cloud、Server、Data Center）
     - 否
   * - `Slack <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-slack.html>`__\ （``fess-ds-slack``）
     - 频道消息，以及可选的文件。不含私信
     - 是（启用时）：私有频道的成员。设置 ``include_private=true`` 和 ``permission_sync=true``\ ，并映射 ``role=message.roles``\ 。如果没有 ``permission_sync``\ ，私有频道的消息只会获得配置的 **权限**
   * - `Notion <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-notion.html>`__\ （``fess-ds-notion``）
     - 与集成共享的页面和数据库行
     - 否：Notion API 不提供权限信息
   * - `Backlog <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-backlog.html>`__\ （``fess-ds-backlog``）
     - 课题、Wiki 页面、Document 和文件
     - 是：项目成员。映射 ``role=backlog.roles``
   * - `Git 仓库 <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-git.html>`__\ （``fess-ds-git``）
     - 仓库中的文件
     - 否
   * - `Salesforce <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-salesforce.html>`__\ （``fess-ds-salesforce``）
     - 标准对象和自定义对象
     - 否
   * - `数据库 <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-database.html>`__\ （``fess-ds-db``）
     - 通过 JDBC 由您的 SQL 查询返回的行
     - 不会自动应用：您的脚本可以根据某一列设置 ``role``
   * - `CSV 文件 <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-csv.html>`__\ （``fess-ds-csv``）
     - CSV 文件中的行
     - 不会自动应用：您的脚本可以根据某一列设置 ``role``
   * - `JSON 文件 <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-json.html>`__\ （``fess-ds-json``）
     - 服务器上 JSON 和 JSON Lines 文件中的记录
     - 不会自动应用：您的脚本可以根据某个字段设置 ``role``
   * - `Wikipedia <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-wikipedia.html>`__\ （``fess-ds-wikipedia``）
     - Wikipedia 及其他 MediaWiki 站点的转储（dump）中的页面
     - 否

请注意，配置的 **权限** 通常会追加到从数据源获取的角色之上，因此如果其中保留着 ``{role}guest``\ ，未登录的用户就能看到这些文档。
在映射了 ``role`` 的情况下，Google Drive、Dropbox、数据库、CSV 文件和 JSON 文件有所不同：脚本的值会替换 **权限** 栏的内容。
对于数据库、CSV 文件和 JSON 文件，该值必须是角色字符串，例如 ``1alice``\ （用户）、``2sales``\ （组）或 ``Rguest``\ ，而不是普通的名称。
每个插件都有各自的条件，例如用户名的格式以及共享链接如何处理。请阅读其配置页面，并使用一个不应看到某个文档的用户进行测试。

如果列表中没有您的数据源
========================

您可以编写数据存储插件（:doc:`guide-17`），或者通过 API 登记文档（:doc:`guide-11`）。

后续步骤
========

- 数据存储的设置、脚本、标签和计划如何工作：:doc:`datastore-basics`
- 按用户和组限制搜索结果：:doc:`guide-05`
- 在没有互联网访问的环境中运行 |Fess|：:doc:`self-hosted-offline-search`
