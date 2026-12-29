======================================
连接器支持情况（权限、增量爬取与删除）
======================================

本页列出 |Fess| 15.11 的数据存储连接器如何处理数据源的权限、增量爬取和删除。
参数和详细条件请点击表中的连接器名称，参阅相应页面。

“权限”栏与 role= 的关系
=======================

- 数据存储设置的“权限”栏中指定的权限，即为该设置所索引文档的权限。
  新建页面中预先填有 ``{role}guest`` ，它使文档显示在未登录用户的搜索中。
- 要反映数据源的权限，请在脚本中添加 ``role=`` 行（例如 ``role=file.roles`` ）。
  指定 ``role=`` 后，文档的权限是该行的值，而不是“权限”栏的值。
- 下表“权限栏”为“合并”时，连接器会把“权限”栏的值加入数据源的权限。
  如果只按数据源的权限进行限制，请删除 ``{role}guest`` 。若保留，在数据源中不公开的文档也会显示在未登录用户的搜索中。
- 为“替换”时，指定 ``role=`` 后不再使用“权限”栏的值。
- 没有 ``role=`` 行时，只使用“权限”栏的值（变量为“自动”的连接器除外）。
- 用户名和组名必须与登录 |Fess| 的用户的名称和所属组一致。

数据源权限的反映
================

以下连接器可以把数据源的权限反映到文档。

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - 连接器
     - 变量
     - 反映的权限
     - 不反映的内容
     - 权限栏
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - 所有者，以及文件及其上级文件夹的协作者（已接受，上传者除外）。指定 ``company_shared_link_role`` 时也反映公司内共享链接
     - 组成员展开、组名（组以 ID 和登录名指定）、公司内链接以外的共享链接
     - 合并
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - 成员的文件归该成员。团队文件夹默认归文件夹成员（组会展开），指定 ``use_team_folder_members=false`` 时归全体团队成员。 ``basic_plan`` 只使用 ``default_permissions``
     - 共享链接与共享设置、团队文件夹内子文件夹的限制、团队外的用户
     - 替换
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - 所有者、用户、组（邮箱地址）、域，以及可通过搜索找到的公开访问（访客）。没有权限的文件使用 ``default_permissions`` ，未指定时不索引。没有任何爬取用户可以共享的“我的云端硬盘”文件，只赋予所有者和列出过它的爬取用户
     - 组成员展开、仅持有链接者可打开的共享
     - 替换
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - 每个文件的用户和组、云端硬盘的所有者（组的硬盘中所有文件都包含该组）、组织内链接（组 ``EVERYONE_IN_TENANT`` ）
     - SharePoint 网站组、匿名链接、授予应用的权限
     - 合并
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - 笔记本的所有者（用户或组）。网站笔记本只使用 ``default_permissions``
     - 笔记本和分区的共享设置
     - 合并
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - 频道成员（共享频道包括共享到的团队的成员）。 ``chat_id`` 时为能查看全部被索引历史的聊天成员
     - 附件自身的权限（使用消息的权限）
     - 合并
   * - :doc:`SharePoint 文档库 <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - 文档库根目录的用户和组（索引的是文档库信息）
     - SharePoint 网站组
     - 合并
   * - :doc:`SharePoint 列表与页面 <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - 仅 ``default_permissions`` 中指定的内容
     - 网站、列表、项目和页面上设置的权限
     - 合并
   * - :doc:`Outlook 邮件 <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - 邮箱的所有者
     - 代理人和文件夹共享。指定了访客权限时会中止爬取
     - 合并
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - 自动（无需 ``role=`` ）
     - 每个列表项和文件的用户和组（SharePoint 组会展开）。包含“查看项目”的自定义权限级别也会反映
     - 仅有无法读取项目的权限级别的分配（如仅受限访问）、Windows 和 ``membership`` 以外的声明
     - 合并
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       需要 ``permission_sync=true``
     - 私有频道的成员（邮箱地址）。指定 ``include_private=true`` 时爬取私有频道
     - 公开频道的成员（公开频道只使用“权限”栏和 ``default_permissions`` ）、用户组、没有邮箱地址的成员
     - 合并
   * - :doc:`Confluence 与 Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental；Confluence仅Cloud
     - Jira为浏览项目的权限（Cloud还反映安全级别），Confluence Cloud为空间查看权限和查看限制
     - 未使用 ``issue.roles``、``content.roles`` 时的所有权限、Confluence Data Center的权限、空间角色和匿名访问、Jira中授予自定义字段和门户客户的权限。Data Center中带安全级别的问题和团队管理型项目的问题不建立索引
     - 合并
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - 项目成员（邮箱地址和用户 ID）
     - 单个课题或 Wiki 页面的限制、按功能划分的权限、非成员的管理员
     - 合并
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - 应用访问权限和非公开空间的成员（组和组织展开为用户）
     - 记录访问权限（设置了该权限的应用不索引）、字段访问权限（相关字段不索引）、应用组的限制
     - 合并
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - 知识库和文章的用户条件（用户、组、角色）
     - 使用脚本或公司、地点、部门的条件、文章的 ``roles`` 字段、知识块（相关文章不索引）、ACL 和业务规则
     - 合并
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - 可读取仓库的协作者（按用户）
     - 以团队名和组织名作为角色（经由团队和组织的权限会展开为用户后反映）、SSO 和 IP 地址限制
     - 合并
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - 项目成员（按用户）。机密 Issue 和内部备注不索引
     - 以群组名作为角色（经由群组的成员会展开为用户后反映）、IP 地址限制等 GitLab 在每次访问时检查的限制
     - 合并
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - 项目成员（组会展开）、问题的可见范围、私有问题。私有备注不索引
     - 角色的跟踪标签限制（受限角色也按可查看所有跟踪标签处理）、非成员和匿名用户的角色
     - 合并
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - 用 ``role.user_pointer`` 和 ``role.group_pointer`` 指定的记录内用户名和组名（模板中没有，需添加 ``role=json.roles`` ）
     - 拒绝指定、组成员展开
     - 合并
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - 任意列（ ``role=列名`` ）
     - 直接使用列的值。值的格式为 ``1用户名`` 、 ``2组名`` 、 ``R角色名`` （多个值请在脚本中拆分为数组）
     - 值的转换（值为空的文档不会显示在搜索中）
     - 替换
   * - :doc:`数据库 <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - 任意列（ ``role=列名`` ）
     - 直接使用列的值。值的格式为 ``1用户名`` 、 ``2组名`` 、 ``R角色名`` （多个值请在脚本中拆分为数组）
     - 值的转换（值为空的文档不会显示在搜索中）
     - 替换
   * - :doc:`CSV 列表 <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - 自动（无需 ``role=`` ）
     - 所爬取文件的 ACL（文件、SMB、FTP）
     - HTTP 和 S3 URL 的权限（仅“权限”栏）、脚本中的 ``role=``
     - 合并

以下连接器不反映数据源的权限，文档的权限为“权限”栏的值。请在“权限”栏中指定可以查看的范围。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 连接器
     - 不反映的内容
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - 页面的共享设置
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - 仓库的访问权限
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - 共享规则、对象和字段的权限
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - 无（转储文件不含权限信息）

增量爬取与删除的反映
====================

表中“有效期限”和“爬取成功时”的含义如下。

- **有效期限**：文档带有有效期限（通用设置中的“删除以前的文档”，默认 3 天），每次重新爬取时更新。
  在数据源中已删除或无法读取的文档不会更新，因此在期限到期后删除。
- **爬取成功时**：连接器设置 ``keep_expires_docs=false`` ，爬取成功后删除本次爬取未读取的文档。

在 15.11 中，失败或停止的爬取不会删除未读取的文档。权限变更在文档被重新爬取时生效。

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - 连接器
     - 增量爬取
     - 删除与权限撤销的反映
     - Experimental
   * - :doc:`Confluence 与 Jira <ds-atlassian>`
     - 无（每次全量）
     - 脚本中任意一个值引用 ``issue.roles`` 或 ``content.roles`` 时为爬取成功时，否则为有效期限
     - —
   * - :doc:`Microsoft 365（Outlook 除外） <ds-microsoft365>`、:doc:`SharePoint Server <ds-sharepoint>`、:doc:`Slack <ds-slack>`、:doc:`Salesforce <ds-salesforce>`、:doc:`数据库 <ds-database>`、:doc:`CSV <ds-csv>`、:doc:`Wikipedia <ds-wikipedia>`
     - 无（每次全量）
     - 有效期限
     - —
   * - :doc:`Box <ds-box>`、:doc:`Dropbox <ds-dropbox>`、:doc:`Notion <ds-notion>`、:doc:`Backlog <ds-backlog>`
     - 无（每次全量）
     - 有效期限
     - Experimental
   * - :doc:`Outlook 邮件 <ds-microsoft365>`
     - 无（每次全量）
     - 爬取成功时
     - Experimental
   * - :doc:`kintone <ds-kintone>`、:doc:`ServiceNow <ds-servicenow>`、:doc:`GitHub <ds-github>`、:doc:`GitLab <ds-gitlab>`、:doc:`Redmine <ds-redmine>`
     - 无（每次全量）
     - 脚本的 ``role=`` 使用连接器的权限变量时为爬取成功时，否则为有效期限
     - Experimental
   * - :doc:`JSON <ds-json>`
     - 无（每次全量）
     - 仅以 ``urls`` 为数据源并使用 ``role=json.roles`` 时为爬取成功时，否则为有效期限
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - 支持（ ``incremental=true`` ）
     - 增量爬取时，删除和移入回收站在下次爬取时反映，文档不带有效期限。上级文件夹等的权限变更在定期全量遍历（ ``full_walk_interval_hours`` ，默认 23 小时）时反映。权限解析结果为空的文件，或 Drive 拒绝列出其自身权限的文件，会在被爬取时从索引中删除（全量爬取时也一样）。删除了共享云端硬盘时，文档会残留，以 ``incremental=false`` 执行一次即可删除。当爬取账号无权获取共享云端硬盘的权限且未指定 ``default_permissions`` 时，文档也会残留。不使用增量爬取时为有效期限
     - —
   * - :doc:`Git <ds-git>`
     - 支持（与上次提交的差异）
     - 已删除或重命名的文件在下次爬取时删除（需指定 ``base_url`` ）。文档不带有效期限
     - —
   * - :doc:`CSV 列表 <ds-csv>`
     - 处理 CSV 行（ ``create`` 、 ``modify`` 、 ``delete`` ）指定的 URL
     - 用 ``delete`` 行删除。 ``delete_processed_file=true`` （默认）时，文档不带有效期限，除非指定了 ``time_to_live`` 或脚本设置了 ``expires`` ，否则会一直保留到被 ``delete`` 行删除。 ``delete_processed_file=false`` 时为有效期限
     - —

即使是“有效期限”的连接器，在参数中指定 ``keep_expires_docs=false`` 后，也会在爬取成功时删除。
但对于部分项目读取失败而爬取仍然成功的连接器，读取失败的文档也会被删除。
爬取间隔应短于有效期限。

功能请求
========

如果需要尚未支持的功能，例如反映某项权限或增量爬取，请通过表中的“Issues”链接在相应仓库提交功能请求。
