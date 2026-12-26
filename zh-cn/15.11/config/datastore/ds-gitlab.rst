==================================
GitLab连接器
==================================

概述
====

GitLab连接器提供从自托管（self-managed）的GitLab获取Issue、合并请求、文本文件和项目Wiki页面并注册到 |Fess| 索引的功能。它使用访问令牌进行认证。可以将每个文档限制为只有在其所属项目中能够查看它的成员才能搜索（参见下文的“权限”）。

此功能需要 ``fess-ds-gitlab`` 插件。

.. note::

   该插件是新插件，定位为实验性（Experimental）。今后参数和行为可能会发生变化。问题报告和功能需求请提交到该仓库的 `GitHub Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__ 。

支持的内容
==========

- Issue、事件、任务（包含描述和评论）
- 合并请求（包含描述和评论）
- 默认分支的文本文件（扩展名用 ``file_suffixes`` 指定）
- 项目的Wiki页面

项目中已禁用的功能不会读取。已归档的项目也会建立索引。不为机密Issue、内部备注、系统备注（如“更改了标题”）以及被封禁（banned）用户编写的内容建立索引。

每次爬取都是完整爬取。

前提条件
========

1. 需要 |Fess| 15.11或更高版本
2. 需要安装插件
3. 需要GitLab的访问令牌

插件安装
--------

从管理界面的“系统”→“插件”进行安装，或执行 ``bin/fess-setup install plugin fess-ds-gitlab`` 后重启 |Fess| 。详情请参阅 :doc:`../../admin/plugin-guide`。

GitLab端设置
------------

创建拥有 ``read_api`` 范围的访问令牌。只有管理员的令牌才会返回用户的邮件地址，因此使用 ``user_name=email`` 时需要管理员的令牌。在启用了Admin Mode的环境中使用管理员令牌时，还需要 ``admin_mode`` 范围。

.. warning::

   令牌可以读取其所有者能够访问的所有内容。

不使用 ``user_name=email`` 时，在所有要爬取的项目中至少为Reporter的其他账户也可以工作。这种情况下，请在 ``projects`` 中指定对象。如果令牌无法读取项目的Issue，爬取会失败。

``token`` 在保存时会被加密，并且不会传递给脚本。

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
     - Company GitLab
   * - 处理程序名称
     - GitLabDataStore
   * - 权限
     - （使用 ``role=gitlab.roles`` 时留空。参见“权限”）
   * - 状态
     - 启用

参数设置
--------

::

    url=https://gitlab.example.com
    token=glpat-********************
    user_name=username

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
     - GitLab的URL（ ``http`` 或 ``https`` ）。如果在子路径下运行，请包含子路径
   * - ``token``
     - 是
     - 访问令牌
   * - ``projects``
     - 否
     - 形如 ``group/subgroup/project`` 的项目完整路径列表，以逗号分隔。为空时，以令牌能够列出的所有项目为对象。使用非管理员的令牌时，还包括该账户并非成员的公开项目和内部项目
   * - ``content``
     - 否
     - ``issues`` 、 ``merge_requests`` 、 ``files`` 、 ``wiki`` 的列表，以逗号分隔（默认：全部）
   * - ``file_suffixes``
     - 否
     - 要建立索引的文件扩展名列表，以逗号分隔（不区分大小写。默认： ``.md,.markdown,.txt,.rst,.adoc`` ）
   * - ``max_file_size``
     - 否
     - 超过此字节数的文件会被跳过（默认： ``10485760`` ）
   * - ``user_name``
     - 视条件而定
     - 与 |Fess| 用户名相对应的名称种类。 ``username`` 或 ``email`` 。脚本使用 ``gitlab.roles`` 时为必需
   * - ``default_permissions``
     - 否
     - 添加到 ``gitlab.roles`` 的权限列表，以逗号分隔（ ``{user}name`` 、 ``{group}name`` 、 ``{role}name`` ）
   * - ``public_permissions``
     - 否
     - 对于公共项目中任何人都能查看的内容，添加到其 ``gitlab.roles`` 的权限列表，以逗号分隔
   * - ``internal_permissions``
     - 否
     - 对于内部（internal）项目中所有登录用户都能查看的内容，添加到其 ``gitlab.roles`` 的权限列表，以逗号分隔。不能指定访客角色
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

   当 ``url`` 、 ``token`` 、 ``content`` 、 ``projects`` 、 ``user_name`` 、数值或权限的指定无效时，爬取会失败。

脚本设置
--------

::

    url=gitlab.url
    title=gitlab.title
    content=gitlab.content
    digest=gitlab.content
    last_modified=gitlab.updated
    role=gitlab.roles

可用字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 字段
     - 类型
     - 说明
   * - ``gitlab.type``
     - 全部
     - ``issue`` 、 ``merge_request`` 、 ``file`` 、 ``wiki`` 之一
   * - ``gitlab.project``
     - 全部
     - 项目的完整路径
   * - ``gitlab.url``
     - 全部
     - GitLab上页面的URL
   * - ``gitlab.title``
     - 全部
     - Issue、合并请求和Wiki页面为标题，文件为路径
   * - ``gitlab.content``
     - 全部
     - 描述和评论、文件内容，或Wiki的正文
   * - ``gitlab.path``
     - 文件
     - 仓库内的路径
   * - ``gitlab.number`` 、 ``gitlab.author`` 、 ``gitlab.labels`` 、 ``gitlab.state``
     - Issue、合并请求
     - 项目内的编号、创建者的用户名、标签名称列表、状态
   * - ``gitlab.created`` 、 ``gitlab.updated``
     - Issue、合并请求
     - 创建时间和更新时间。文件和Wiki页面没有该值
   * - ``gitlab.roles``
     - 全部
     - 搜索角色（参见“权限”）。仅当脚本引用时才会设置

权限
====

“权限”字段与脚本的关系
----------------------

- 脚本中没有 ``role=`` 行时，文档的角色只有数据存储配置的“权限”字段的值。不获取成员，不需要 ``user_name`` ， ``default_permissions`` 、 ``public_permissions`` 和 ``internal_permissions`` 不起作用。私有项目的内容也可以被“权限”字段中指定的用户搜索到。
- 指定了 ``role=gitlab.roles`` 时，文档的角色会被替换为 ``gitlab.roles`` 的值。由于连接器会将“权限”字段的值包含到 ``gitlab.roles`` 中，因此“权限”字段的值仍然适用。
- 没有任何角色的文档不会被搜索到。

``gitlab.roles`` 包含以下内容：

- 文档所属项目的成员（直接成员、通过群组、通过受邀群组）中，满足下表条件的用户
- ``default_permissions`` 的值
- 数据存储配置的“权限”字段的值
- 对于公共或内部项目， ``public_permissions`` 或 ``internal_permissions`` 的值

没有群组的角色。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 文档
     - 被授予角色的成员
   * - Issue、Wiki页面
     - Guest及以上
   * - 合并请求、文件
     - Reporter及以上

无论是私有、内部还是公共项目，此条件都相同。不会为被阻止、已停用、被封禁、已锁定的用户，以及有效期在当天或之前的成员关系授予角色。

使用 ``gitlab.roles`` 时，如果某一类内容无论在成员中还是在参数的权限（如 ``default_permissions`` ）中都没有可查看者，则无论“权限”字段的内容如何，都不会为其建立索引。

.. warning::

   使用 ``gitlab.roles`` 时，请从“权限”字段中删除 ``{role}guest`` 。新建界面会在该字段中预先填入 ``{role}guest`` （授予未登录的匿名搜索用户的角色）。如果保留，它会被添加到 ``gitlab.roles`` 中，使私有内容无需登录即可搜索。当“权限”字段或 ``default_permissions`` 中包含访客角色时，连接器每次爬取都会向日志输出警告。

用户名的对应
------------

``user_name`` 指定GitLab用户的哪个名称与 |Fess| 的用户名一致。

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - 使用的名称
     - 注意事项
   * - ``email``
     - 账户的主邮件地址
     - 需要管理员的令牌。不会为未经确认（confirm）的账户授予角色。请确认GitLab是否强制要求确认邮件地址
   * - ``username``
     - GitLab的用户名
     - 仅在GitLab和 |Fess| 的账户由同一目录发放的环境中使用。如果用户名可由本人选择，则可能与 |Fess| 中另一个人的名称一致

名称按 GitLab 返回的原样使用。 |Fess| 匹配角色时区分大小写，因此名称必须与 |Fess| 的用户名完全一致（包括大小写）。不会为名称与 |Fess| 的访客用户名（ ``guest`` ）一致的用户，以及名称中包含反斜杠的用户授予角色。

公共项目与内部项目
------------------

未指定 ``public_permissions`` 和 ``internal_permissions`` 时，即使是公共或内部项目， ``gitlab.roles`` 也只指定与私有项目相同的人员。指定这些参数，意味着使用者自己判断指定的对象可以查看该项目。

- ``public_permissions`` 会添加到公共项目的文档中。指定 ``{role}guest`` 时，这些文档会显示在匿名搜索中。请确认GitLab是否也向未登录的人公开公共项目。
- ``internal_permissions`` 会添加到内部项目的文档中。请不要指定GitLab外部用户（external user）所拥有的权限。外部用户可能无法查看内部项目。

对于设置为“仅限项目成员”的功能的内容，两者都不会添加。

``{role}guest`` 只适用于匿名搜索，已登录的 |Fess| 用户没有访客角色。若要让已登录的用户也能看到公共项目，请添加所有人都拥有的权限（例如： ``{role}guest,{group}staff`` ）。

已删除的内容与已撤销的访问权限
==============================

当脚本使用 ``gitlab.roles`` 时，只要数据存储配置中未指定，即为 ``keep_expires_docs=false`` 。爬取成功后，该次爬取未读取到的文档会被删除。带有已被撤销访问权限的用户角色的旧文档也会被删除。成员、可见性和功能的变更从下一次成功的爬取开始反映。

不使用 ``gitlab.roles`` 时，采用 |Fess| 的默认行为，在GitLab上删除的内容在文档有效期（通用设置中的“删除以前的文档”，默认3天）过期之前仍可搜索。

.. warning::

   在爬取失败期间，旧文档不会被删除，在有效期过期之前仍可搜索。带有已撤销访问权限的文档也是如此。请监视“系统信息”→“失败URL”。

错误处理
========

- 当读取项目、列表、成员、条目或文件失败时，会中止该项目的处理并继续处理下一个项目。当文档无法建立索引时，会继续处理下一个文档。
- 只要有一次失败，最后就会将爬取判定为失败，并且不删除以前爬取的文档。爬虫作业本身的状态仍为 ``ok`` ，因此请检查“系统信息”→“失败URL”和爬虫日志。
- HTTP 429和5xx以及连接失败最多重试 ``max_retry_count`` 次。如果有 ``Retry-After`` 响应头，则按其指定的时间等待（最多600秒）。

限制事项
========

关于权限的限制：

- GitLab在每次请求时检查的限制不会被应用。包括IP地址限制、外部授权、强制群组SAML单点登录、强制双因素认证以及同意使用条款。因这些限制而无法访问GitLab的成员仍可搜索文档。请不要为受影响的项目建立索引。
- 以下人员即使能在GitLab中查看，也无法搜索到：

  - 不是成员的管理员和审计员（请使用 ``default_permissions`` ）
  - 对于合并请求和文件，Planner，以及公共或内部项目的Guest
  - 不是公共或内部项目成员的人（未通过上述权限参数指定时）
  - 使用非管理员的令牌时，所有者无法查看的受邀私有群组的成员
  - 仅通过在较低基础角色上添加权限的自定义角色进行访问的成员

关于内容的限制：

- 不为群组Wiki、史诗、代码片段、提交评论、发布、附件、流水线、作业日志、服务台工单、测试用例、默认分支以外的分支、符号链接和子模块建立索引。由Git LFS管理的文件，建立索引的是指针文件。不为非文本文件（包含NUL字符的文件）建立索引，文件以UTF-8读取。
- 没有增量爬取。Issue、合并请求和文件各自需要一次或多次请求。
- 如果在读取项目期间条目被删除，爬取可能会失败，或者其他条目可能会被跳过直到下一次爬取。

故障排除
========

爬取失败
--------

1. 确认 ``url`` 是不会被重定向的最终URL。连接器不会跟随HTTP重定向
2. 确认 ``token`` 有效，且拥有 ``read_api`` 范围
3. ``user_name=email`` 时，确认是否为管理员的令牌
4. 使用非管理员的令牌时，确认其在 ``projects`` 的所有项目中至少为Reporter

搜索结果中不显示
----------------

1. 脚本为 ``role=gitlab.roles`` 时，确认 |Fess| 的用户名与 ``user_name`` 指定的名称（包括大小写）是否一致
2. 查看日志，确认是否有因没有可查看者而不建立索引的内容，或关于被排除用户的警告
3. 没有 ``role=`` 行时，确认“权限”字段是否为空

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-git` - Git连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储配置指南
- :doc:`../../admin/failureurl-guide` - 失败URL
- :doc:`../../admin/plugin-guide` - 插件管理指南
- `fess-ds-gitlab <https://github.com/codelibs/fess-ds-gitlab>`__
