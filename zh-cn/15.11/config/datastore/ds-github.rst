==================================
GitHub连接器
==================================

概述
====

GitHub连接器提供从GitHub仓库获取Issue、拉取请求和文本文件并注册到 |Fess| 索引的功能。它使用GitHub的API，并通过个人访问令牌或GitHub App进行认证。可以将每个文档限制为只有能够查看其所属仓库的用户才能搜索（参见下文的“权限”）。

此功能需要 ``fess-ds-github`` 插件。

.. note::

   该插件是新插件，定位为实验性（Experimental）。今后参数和行为可能会发生变化。问题报告和功能需求请提交到该仓库的 `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__ 。

支持的内容
==========

- Issue（包含评论）
- 拉取请求（包含评论和审查评论）
- 默认分支的文本文件（扩展名用 ``file_suffixes`` 指定）

每次爬取都是完整爬取。

与Git连接器的区别使用
---------------------

:doc:`ds-git` 同样读取仓库。两者重叠的只有默认分支的文本文件。

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - 项目
     - Git连接器
     - GitHub连接器
   * - 对象
     - 任意Git仓库的文件（通过提取器，也包括二进制格式）
     - GitHub的Issue、拉取请求、评论和文本文件
   * - 读取方式
     - 克隆仓库，读取上次爬取以来的变更
     - 调用GitHub的API，每次读取全部内容
   * - 权限
     - 在数据存储配置中指定
     - 可以从能够查看仓库的用户中获取

源代码以及GitHub以外的Git服务器请使用Git连接器；Issue、拉取请求以及按仓库进行权限控制请使用GitHub连接器。对同一仓库同时使用两者时，请在GitHub连接器中指定 ``content=issues,pulls`` ，这样文件就不会被重复建立索引。

前提条件
========

1. 需要 |Fess| 15.11或更高版本
2. 需要安装插件
3. 需要GitHub的认证信息（GitHub App的安装，或个人访问令牌）

插件安装
--------

从管理界面的“系统”→“插件”进行安装，或执行 ``bin/fess-setup install plugin fess-ds-github`` 后重启 |Fess| 。详情请参阅 :doc:`../../admin/plugin-guide`。

GitHub端设置
------------

使用以下任一方式进行认证。如果指定了 ``token`` ，则使用 ``token`` ，不使用GitHub App的参数。

**GitHub App**

1. 创建GitHub App，并授予其对仓库权限Metadata、Contents、Issues、Pull requests的读取权限。如果 ``user_name`` 使用 ``saml`` 或 ``verified_email`` ，还需授予对Organization成员的读取权限。
2. 将App安装到目标组织或账户。
3. 将App ID（或客户端ID）、安装ID和私钥指定到 ``app_id`` 、 ``installation_id`` 和 ``private_key`` 。私钥是未加密的PEM（PKCS#1或PKCS#8），需将换行替换为 ``\n`` 后在一行中指定。

**个人访问令牌**

将令牌指定到 ``token`` 。使用 ``github.roles`` 时，由于GitHub只向对仓库拥有足够权限的认证信息返回协作者列表，因此令牌需要拥有对仓库的推送权限。如果令牌还能访问没有推送权限的仓库，请在 ``repositories`` 中列出拥有推送权限的仓库。

``token`` 和 ``private_key`` 在保存时会被加密，并且不会传递给脚本。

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
     - Company GitHub
   * - 处理程序名称
     - GitHubDataStore
   * - 权限
     - （使用 ``role=github.roles`` 时留空。参见“权限”）
   * - 状态
     - 启用

参数设置
--------

使用GitHub App认证的示例：

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

使用个人访问令牌认证的示例：

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

参数列表
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``token``
     - 视条件而定
     - 个人访问令牌。不使用GitHub App时为必需
   * - ``app_id``
     - 视条件而定
     - GitHub App的App ID或客户端ID。没有 ``token`` 时为必需
   * - ``private_key``
     - 视条件而定
     - GitHub App的私钥（将换行写为 ``\n`` 的单行PEM）。没有 ``token`` 时为必需
   * - ``installation_id``
     - 视条件而定
     - GitHub App的安装ID。没有 ``token`` 时为必需
   * - ``api_url``
     - 否
     - API的基础URL。GitHub Enterprise Server请指定 ``https://主机名/api/v3`` （默认： ``https://api.github.com`` ）
   * - ``repositories``
     - 否
     - 要爬取的 ``owner/name`` 列表，以逗号分隔。为空时，使用GitHub App则以安装目标的所有仓库为对象，使用令牌则以该令牌可访问的所有仓库为对象
   * - ``include_archived``
     - 否
     - 从列表获取的仓库中，已归档的仓库也进行爬取（默认： ``false`` ）。在 ``repositories`` 中指定的仓库始终会爬取
   * - ``content``
     - 否
     - ``issues`` 、 ``pulls`` 、 ``files`` 的列表，以逗号分隔（默认： ``issues,pulls,files`` ）
   * - ``file_suffixes``
     - 否
     - 要建立索引的文件扩展名列表，以逗号分隔（不区分大小写。默认： ``.md,.txt,.rst,.adoc`` ）
   * - ``max_file_size``
     - 否
     - 超过此字节数的文件会被跳过（默认： ``10485760`` ）
   * - ``user_name``
     - 视条件而定
     - 与 |Fess| 用户名相对应的名称种类。 ``login`` 、 ``verified_email`` 、 ``saml`` 之一。脚本使用 ``github.roles`` 时为必需
   * - ``default_permissions``
     - 否
     - 添加到 ``github.roles`` 的权限列表，以逗号分隔（ ``{user}name`` 、 ``{group}name`` 、 ``{role}name`` ）
   * - ``public_permissions``
     - 否
     - 添加到公共仓库的 ``github.roles`` 的权限列表，以逗号分隔
   * - ``max_retry_count``
     - 否
     - 连接失败和HTTP 5xx的重试次数（默认： ``3`` ）
   * - ``max_rate_limit_wait``
     - 否
     - 一次爬取中等待速率限制解除的总时间上限（秒，默认： ``14400`` ）
   * - ``connection_timeout``
     - 否
     - 连接超时（毫秒，默认： ``10000`` ）
   * - ``read_timeout``
     - 否
     - 读取超时（毫秒，默认： ``30000`` ）

.. note::

   当 ``content`` 、 ``repositories`` 、 ``user_name`` 、数值或权限的指定无效时，爬取会失败。

脚本设置
--------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

可用字段
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 字段
     - 类型
     - 说明
   * - ``github.type``
     - 全部
     - ``issue`` 、 ``pull_request`` 、 ``file`` 之一
   * - ``github.repository``
     - 全部
     - ``owner/name``
   * - ``github.url``
     - 全部
     - GitHub上页面的URL（文件为默认分支的 ``/blob/`` URL）
   * - ``github.title``
     - 全部
     - Issue和拉取请求为标题，文件为路径
   * - ``github.content``
     - 全部
     - Issue和拉取请求为正文和评论（拉取请求还包含审查评论），文件为文件内容
   * - ``github.number`` 、 ``github.author`` 、 ``github.labels`` 、 ``github.state``
     - Issue、拉取请求
     - 编号、创建者的登录名、标签名称列表、状态
   * - ``github.created`` 、 ``github.updated``
     - Issue、拉取请求
     - 创建时间和更新时间。文件没有该值
   * - ``github.path``
     - 文件
     - 仓库内的路径
   * - ``github.roles``
     - 全部
     - 搜索角色（参见“权限”）。仅当脚本引用时才会设置

权限
====

“权限”字段与脚本的关系
----------------------

- 脚本中没有 ``role=`` 行时，文档的角色只有数据存储配置的“权限”字段的值。不获取协作者，不需要 ``user_name`` ， ``default_permissions`` 和 ``public_permissions`` 不起作用。私有仓库的内容也可以被“权限”字段中指定的用户搜索到。
- 指定了 ``role=github.roles`` 时，文档的角色会被替换为 ``github.roles`` 的值。由于连接器会将“权限”字段的值包含到 ``github.roles`` 中，因此“权限”字段的值仍然适用。
- 没有任何角色的文档不会被搜索到。

``github.roles`` 包含以下内容：

- 能够读取仓库的协作者（包括通过团队、Organization的基础权限以及作为所有者的访问权限）
- ``default_permissions`` 的值
- 数据存储配置的“权限”字段的值
- 对于公共仓库， ``public_permissions`` 的值

没有团队或组的角色。

.. warning::

   使用 ``github.roles`` 时，请从“权限”字段中删除 ``{role}guest`` 。新建界面会在该字段中预先填入 ``{role}guest`` （授予未登录的匿名搜索用户的角色）。如果保留，它会被添加到 ``github.roles`` 中，使私有内容无需登录即可搜索。当“权限”字段或 ``default_permissions`` 中包含访客角色时，连接器每次爬取都会向日志输出警告。

用户名的对应
------------

``user_name`` 指定GitHub用户的哪个名称与 |Fess| 的用户名一致。

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - 使用的名称
     - 注意事项
   * - ``saml``
     - Organization内SAML身份的NameID
     - Organization必须使用SAML单点登录
   * - ``verified_email``
     - Organization已验证域名的邮件地址
     - 仅适用于Organization的成员。不会为外部协作者授予角色
   * - ``login``
     - GitHub的登录名
     - 仅在登录名由目录发放的环境（Enterprise Managed Users、GitHub Enterprise Server）中使用。除此之外，登录名可由本人选择，因此可能与 |Fess| 中另一个人的名称一致

``saml`` 和 ``verified_email`` 以Organization拥有的仓库为对象。

名称按 GitHub 返回的原样使用。 |Fess| 匹配角色时区分大小写，因此名称必须与 |Fess| 的用户名完全一致（包括大小写）。没有名称的协作者，以及名称无法作为角色的协作者（如访客用户名），会被排除并输出到日志。

公共仓库
--------

只想授予公共仓库的权限，请指定到 ``public_permissions`` 而不是 ``default_permissions`` 。 ``internal`` 仓库与私有仓库同样处理。

``{role}guest`` 只适用于匿名搜索，已登录的 |Fess| 用户没有访客角色。若要让已登录的用户也能看到公共仓库，请在 ``public_permissions`` 中添加所有人都拥有的权限（例如： ``{role}guest,{group}staff`` ）。

已删除的内容与已撤销的访问权限
==============================

当脚本使用 ``github.roles`` 时，只要数据存储配置中未指定，即为 ``keep_expires_docs=false`` 。爬取成功后，该次爬取未读取到的文档会被删除。带有已被撤销访问权限的用户角色的旧文档也会被删除。

不使用 ``github.roles`` 时，采用 |Fess| 的默认行为，在GitHub上删除的内容在文档有效期（通用设置中的“删除以前的文档”，默认3天）过期之前仍可搜索。

.. warning::

   在爬取失败期间，旧文档不会被删除，在有效期过期之前仍可搜索。带有已撤销访问权限的文档也是如此。请监视“系统信息”→“失败URL”。

错误处理
========

- 当获取仓库列表、获取权限、获取文件等操作失败时，会中止该仓库的处理并继续处理下一个仓库。当文档无法建立索引时，会继续处理下一个文档。
- 只要有一次失败，最后就会将爬取判定为失败，并且不删除以前爬取的文档。爬虫作业本身的状态仍为 ``ok`` ，因此请检查“系统信息”→“失败URL”和爬虫日志。
- 受到GitHub的速率限制时，会等待到限制解除。如果总等待时间超过 ``max_rate_limit_wait`` ，则失败。
- 每个文件需要一次请求。在大规模环境中因速率限制而失败时，请增大 ``max_rate_limit_wait`` ，或使用 ``repositories`` 、 ``content`` 、 ``file_suffixes`` 缩小对象范围。
- 禁用了Issue的仓库和空仓库不视为失败。

限制事项
========

- 没有增量爬取。仓库的评论在爬取该仓库期间保存在内存中。
- 不为Discussions、Wiki、附件、文件历史记录以及默认分支以外的分支建立索引。
- 不为写在拉取请求审查正文中的总结评论建立索引（对代码行的审查评论会建立索引）。
- 不为符号链接、子模块和非文本文件（包含NUL字符的文件）建立索引。文件以UTF-8读取。

故障排除
========

爬取在开始时失败
----------------

1. 确认是否指定了 ``token`` ，或 ``app_id`` 、 ``private_key`` 、 ``installation_id`` 这三项
2. 确认 ``private_key`` 是未加密的PEM，且换行已写为 ``\n``
3. 指定了 ``role=github.roles`` 时，确认是否指定了 ``user_name``

仓库处理失败
------------

1. 确认认证信息能够访问该仓库，并拥有所需的权限
2. 确认仓库名称是否已更改。连接器不会跟随HTTP重定向，因此请指定当前的名称
3. ``user_name=saml`` 时，确认认证信息能否访问Organization的SAML设置

搜索结果中不显示
----------------

1. 脚本为 ``role=github.roles`` 时，确认 |Fess| 的用户名与 ``user_name`` 指定的名称（包括大小写）是否一致
2. 查看日志，确认协作者是否因为没有名称而被排除
3. 没有 ``role=`` 行时，确认“权限”字段是否为空

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-git` - Git连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储配置指南
- :doc:`../../admin/failureurl-guide` - 失败URL
- :doc:`../../admin/plugin-guide` - 插件管理指南
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
