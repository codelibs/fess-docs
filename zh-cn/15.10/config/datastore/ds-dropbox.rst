==================================
Dropbox连接器
==================================

概述
====

Dropbox连接器提供从Dropbox云存储获取文件并
注册到 |Fess| 索引的功能。

此功能需要 ``fess-ds-dropbox`` 插件。

支持的服务
==========

- Dropbox（文件存储）
- Dropbox Paper（文档）

前提条件
========

1. 需要安装插件
2. 需要Dropbox开发者账户和应用程序创建
3. 需要获取访问令牌或刷新令牌（刷新令牌需要插件15.10.2及以上）

插件安装
--------

从管理界面的"系统"→"插件"安装：

1. 从 `CodeLibs仓库 <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-dropbox/>`__ 下载 ``fess-ds-dropbox-X.X.X.jar``\ （15.8.0及以后的版本不在Maven Central上）
2. 从插件管理界面上传并安装
3. 重启 |Fess|

或者，详情请参阅 :doc:`../../admin/plugin-guide`。

.. note::

   插件15.10.2及更早版本所包含的Dropbox SDK与Dropbox API的TLS握手会失败（ ``SSLHandshakeException`` ），因此无法爬取。请使用插件15.10.3或更高版本。

设置方法
========

从管理界面的"爬虫"→"数据存储"→"新建"进行设置。

基本设置
--------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 项目
     - 设置示例
   * - 名称
     - Company Dropbox
   * - 处理器名
     - DropboxDataStore 或 DropboxPaperDataStore
   * - 启用
     - 开

参数设置
--------

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

参数列表
~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必须
     - 说明
   * - ``access_token``
     - 未使用 ``refresh_token`` 时
     - Dropbox的访问令牌（在App Console中生成）。约4小时后失效，定期爬取请使用 ``refresh_token``\ （插件15.10.2及以上）。指定了 ``refresh_token`` 时不使用
   * - ``refresh_token``
     - 否
     - 插件15.10.2及以上。Dropbox的刷新令牌。用于在需要时自动获取访问令牌（请参阅“刷新令牌认证”）
   * - ``app_key``
     - 指定 ``refresh_token`` 时
     - 插件15.10.2及以上。Dropbox应用的App key
   * - ``app_secret``
     - 指定 ``refresh_token`` 时
     - 插件15.10.2及以上。Dropbox应用的App secret
   * - ``basic_plan``
     - 否
     - 个人账户时为 ``true``，团队账户时为 ``false``\ （默认：``false``）
   * - ``use_team_folder_members``
     - 否
     - 插件15.10.1及以上。团队文件夹中的文件只授予直接或通过群组加入该文件夹的成员的角色。设为 ``false`` 时授予全体团队成员的角色（默认： ``true`` ）。请参阅“团队文件夹成员”
   * - ``proxy_host``
     - 否
     - 连接Dropbox时所经过的HTTP代理的主机名。未设置时直接连接Dropbox。Dropbox SDK不使用JVM的代理设置（如 ``-Dhttps.proxyHost``），因此在只能通过代理连接外部的环境中请设置此参数。它同时适用于Dropbox和Dropbox Paper数据存储。没有用于代理认证的参数
   * - ``proxy_port``
     - 设置 ``proxy_host`` 时
     - HTTP代理的端口号。设置了 ``proxy_host`` 但缺少此值或其不是数字时，数据存储会报错失败
   * - ``max_size``
     - 否
     - 索引对象的最大文件大小（字节）（默认：``10000000``）
   * - ``number_of_threads``
     - 否
     - 抓取使用的线程数（默认：``1``）
   * - ``ignore_folder``
     - 否
     - 是否跳过文件夹元数据（默认：``true``）
   * - ``ignore_error``
     - 否
     - 是否忽略内容提取中的错误（默认：``true``）
   * - ``supported_mimetypes``
     - 否
     - 允许的MIME类型正则表达式模式（逗号分隔）（默认：``.*``）
   * - ``include_pattern``
     - 否
     - 抓取中包含的URL模式
   * - ``exclude_pattern``
     - 否
     - 抓取中排除的URL模式
   * - ``default_permissions``
     - 否
     - 索引文档的默认权限（逗号分隔）
   * - ``max_cached_content_size``
     - 否
     - 内存中缓存的最大内容大小（字节）。超出此大小的内容将写入临时文件（默认：``1048576``）

脚本设置
--------

Dropbox文件的情况
~~~~~~~~~~~~~~~~~

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

可用字段：

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``file.url``
     - 文件预览链接
   * - ``file.contents``
     - 文件的文本内容
   * - ``file.mimetype``
     - 文件的MIME类型
   * - ``file.filetype``
     - 文件类型
   * - ``file.name``
     - 文件名
   * - ``file.path_display``
     - 文件路径
   * - ``file.size``
     - 文件大小（字节）
   * - ``file.client_modified``
     - 客户端最后更新日期时间
   * - ``file.server_modified``
     - 服务器端最后更新日期时间
   * - ``file.roles``
     - 文件访问权限
   * - ``file.id``
     - Dropbox文件ID
   * - ``file.path_lower``
     - 小写文件路径
   * - ``file.parent_shared_folder_id``
     - 父共享文件夹ID
   * - ``file.content_hash``
     - 内容哈希
   * - ``file.rev``
     - 文件修订版本

Dropbox Paper的情况
~~~~~~~~~~~~~~~~~~~

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

可用字段：

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``paper.url``
     - Paper文档预览链接
   * - ``paper.contents``
     - Paper文档的文本内容
   * - ``paper.mimetype``
     - MIME类型
   * - ``paper.filetype``
     - 文件类型
   * - ``paper.title``
     - Paper文档标题
   * - ``paper.owner``
     - Paper文档所有者
   * - ``paper.roles``
     - 文档访问权限
   * - ``paper.revision``
     - Paper文档修订版本

Dropbox认证设置
===============

账户类型与访问令牌
------------------

此连接器通过 ``basic_plan`` 参数切换两种运行模式。
由于需要创建的应用和访问令牌类型不同，请先确认以下内容。

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - 模式
     - ``basic_plan``
     - 说明
   * - 团队账户（默认）
     - ``false``
     - 适用于Dropbox Business（团队）账户。需要具有团队管理员权限的访问令牌，可跨团队成员文件和团队文件夹进行抓取。
   * - 个人账户
     - ``true``
     - 适用于个人（非团队）账户。使用普通的带范围访问令牌，直接抓取该账户内的文件。

.. note::
   默认模式（``basic_plan=false``）使用团队管理API（团队成员列表、按成员访问文件、团队文件夹），
   因此必须使用Dropbox Business账户和具有团队管理员权限的令牌。如果使用个人账户，请务必设置 ``basic_plan=true``\ 。

访问令牌获取步骤
----------------

1. 在Dropbox App Console创建应用
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

访问 https://www.dropbox.com/developers/apps：

1. 点击"Create app"
2. 在API类型中选择"Scoped access"
3. 选择访问类型（跨团队账户抓取时推荐选择"Full Dropbox"）
4. 输入应用名称并创建

2. 权限设置
~~~~~~~~~~~

在"Permissions"标签页选择所需权限：

**抓取文件和Paper所需的权限**：

- ``files.metadata.read`` - 读取文件元数据
- ``files.content.read`` - 读取文件及Paper文档的内容
- ``sharing.read`` - 读取共享信息

**团队账户**\ （``basic_plan=false``）\ **额外所需的权限**：

- ``members.read`` - 读取团队成员列表
- ``groups.read`` - 读取群组成员（成员中包含群组的团队文件夹）
- 团队数据/团队空间的访问权限（按成员抓取文件和团队文件夹所需）

.. note::
   在团队账户模式下，将以团队管理员身份访问各成员和团队文件夹。
   请在Permissions标签页启用上述团队相关权限，并生成团队管理员令牌。

3. 生成访问令牌
~~~~~~~~~~~~~~~

在"Settings"标签页：

1. 滚动到"Generated access token"部分
2. 点击"Generate"按钮
3. 复制生成的令牌（此令牌只显示一次）

在App Console中生成的令牌是短期令牌，约4小时后失效。定期爬取请使用刷新令牌（插件15.10.2及以上，请参阅“刷新令牌认证”）。以前作为长期令牌签发的令牌仍可继续使用。

.. warning::
   请安全保管访问令牌。有了此令牌就可以访问
   Dropbox账户。

4. 设置令牌
~~~~~~~~~~~

将获取的令牌设置到参数中：

::

    access_token=sl.your-dropbox-token-here

刷新令牌认证
------------

.. note::
   刷新令牌认证是新功能，其参数和行为今后可能会变化。如果运行结果与预期不符，请在 `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__ 中反馈。

指定 ``refresh_token``\ 、``app_key``\ 、``app_secret`` 后，数据存储会自动获取访问令牌。这三个参数必须同时指定，且无法在脚本中引用。

::

    refresh_token=<REFRESH_TOKEN>
    app_key=<APP_KEY>
    app_secret=<APP_SECRET>

按以下步骤获取刷新令牌（另请参阅Dropbox的 `OAuth Guide <https://developers.dropbox.com/oauth-guide>`__\ ）。

1. 在 `App Console <https://www.dropbox.com/developers/apps>`__ 中打开应用，在“Permissions”标签页中选择爬取所需的权限，并记下App key和App secret。
2. 在浏览器中打开以下URL（填入您的App key）并允许访问。指定 ``token_access_type=offline`` 后Dropbox才会签发刷新令牌。随后会显示授权码。

   ::

       https://www.dropbox.com/oauth2/authorize?client_id=<APP_KEY>&response_type=code&token_access_type=offline

3. 用授权码（只能使用一次）换取令牌。

   ::

       curl https://api.dropboxapi.com/oauth2/token \
           -d grant_type=authorization_code \
           -d code=<AUTHORIZATION_CODE> \
           -d client_id=<APP_KEY> \
           -d client_secret=<APP_SECRET>

4. 将响应中 ``refresh_token`` 的值设置到 ``refresh_token`` 参数。

修改应用的权限后，请重新获取刷新令牌。

需要插件15.10.2或更高版本。升级时请注意：只指定这三个参数中的一部分现在会报错。例如，在 ``access_token`` 之外只指定 ``app_key`` 或 ``app_secret`` 的设置，以前因为这两个参数被忽略而可以运行，现在会出错。

个人账户设置
============

个人账户的使用
--------------

对于个人账户（非团队账户），
请将 ``basic_plan`` 参数设置为 ``true``：

::

    access_token=sl.your-dropbox-token-here
    basic_plan=true

``false``\ （默认）时作为团队账户运行，抓取团队成员和团队文件夹的文件。
``true`` 时作为个人账户运行，直接抓取账户中的文件。

使用示例
========

抓取整个Dropbox文件
-------------------

参数：

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

脚本：

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

抓取Dropbox Paper文档
---------------------

参数：

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

脚本：

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

带权限抓取
----------

参数：

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    default_permissions={role}admin

脚本（Dropbox文件）：

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

脚本（Dropbox Paper）：

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

仅抓取特定文件类型
------------------

若要仅对特定MIME类型建立索引，请在 ``supported_mimetypes`` 参数中
以逗号分隔指定允许的MIME类型正则表达式。

.. note::
   数据存储脚本中每一行均作为 ``字段名=表达式`` 的独立表达式进行求值。
   因此，无法在跨多行的 ``if`` 块中同时赋值多个字段。
   按MIME类型筛选请使用 ``supported_mimetypes`` 参数，而非脚本。

参数（仅PDF和Word文件）：

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    supported_mimetypes=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

脚本：

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified
    role=file.roles

故障排除
========

认证错误
--------

**症状**：``Invalid access token`` 或 ``401 Unauthorized``

**检查项**：

1. 确认访问令牌是否正确复制
2. 确认令牌的有效期是否已过（访问令牌约4小时后失效，定期爬取请使用 ``refresh_token``\ ，需要插件15.10.2及以上）
3. 确认在Dropbox App Console中是否授予了所需权限
4. 确认应用是否被禁用

无法获取文件
------------

**症状**：抓取成功但文件数为0

**检查项**：

1. 确认应用的"Access type"是否适当：

   - "Full Dropbox"：可访问整个Dropbox
   - "App folder"：只能访问特定文件夹

2. 确认是否授予了所需权限：

   - ``files.metadata.read``
   - ``files.content.read``
   - ``sharing.read``

3. 确认Dropbox账户中是否存在文件

API速率限制错误
---------------

**症状**：``429 Too Many Requests`` 错误

**解决方法**：

1. 减小 ``number_of_threads`` 以降低并发请求数
2. 将数据存储按文件夹等单位拆分为多个，并错开调度时间执行

.. note::
   ``basic_plan`` 是切换账户类型（团队/个人）的参数，
   不影响速率限制的调整。请根据账户类型正确设置。

无法获取Paper文档
-----------------

**症状**：Paper文档未被抓取

**检查项**：

1. 确认处理器名为 ``DropboxPaperDataStore``
2. 确认权限中包含 ``files.content.read``
3. 确认Paper文档确实存在

文件数量较多时
--------------

**症状**：抓取耗时很长或超时

**解决方法**：

1. 将数据存储拆分为多个（按文件夹等）
2. 通过计划设置分散负载
3. Basic计划时注意API速率限制

权限和访问控制
==============

反映Dropbox访问权限
-------------------

在脚本中指定 ``role=file.roles``\ （Paper为 ``role=paper.roles``\ ）后，爬取时确定的角色会授予文档：

参数：

::

    access_token=sl.your-dropbox-token-here
    default_permissions={role}dropbox-users

脚本：

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified

对于团队账户（``basic_plan=false``\ ），``file.roles`` 和 ``paper.roles`` 包含从其账户中获取到该文件的团队成员
（团队文件夹中的文件默认为该文件夹的成员）的邮箱地址对应的角色，以及 ``default_permissions`` 的值。
当 ``basic_plan=true`` 时，只包含 ``default_permissions`` 的值；如果未指定，文档不会出现在任何人的
搜索结果中。除团队文件夹的成员外，Dropbox的共享设置不会被反映。

团队文件夹成员
--------------

默认情况下，团队文件夹中的文件只授予直接或通过群组加入该文件夹的成员的角色。指定 ``use_team_folder_members=false`` 后，授予全体团队成员的角色（仅限团队账户的 ``DropboxDataStore`` ）。

- 需要插件15.10.1或更高版本。使用15.10.0时，全体团队成员都能搜索到团队文件夹中的文件。
- 使用插件15.10.3或更高版本时，不会爬取已归档或正在归档的团队文件夹。以前登记的文档会保留到有效期结束。
- 获取文件夹和群组的成员需要 ``sharing.read`` 和 ``groups.read`` 权限。没有这些权限时爬取会失败。令牌签发之后添加到应用的权限不会生效于该令牌，因此请获取新的令牌。
- 脚本中需要 ``role=file.roles`` 。否则成员角色和 ``default_permissions`` 都不会赋予文档。
- 无法获取成员的团队文件夹不会被索引，且爬取失败。之前爬取登记的文档会保留到有效期结束。但是，如果文档没有有效期（通用设置中的“删除以前的文档”为 ``-1`` ）或指定了 ``keep_expires_docs=false`` ，即使爬取失败， |Fess| 15.10也会删除它们。
- 如果团队文件夹本身没有任何团队成员（例如只向其内部的文件夹添加了成员），其中的文件不会获得成员角色，只能通过 ``default_permissions`` 的权限搜索到。日志中会输出警告。
- 成员取自团队文件夹本身。内部文件夹的成员不会被使用，因此仅添加到内部文件夹的成员不会获得团队文件夹中文档的角色。拥有自己成员的内部文件夹也适用团队文件夹的成员。
- 从15.10.0更新后，角色发生变化的文档不会替换旧文档，因此全体团队成员都能搜索到的文档会保留到有效期结束（默认设置下约3天）。如果在此之前不允许被搜索到，请删除它们。

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-box` - Box连接器
- :doc:`ds-gsuite` - Google Workspace连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储设置指南
- `Dropbox Developers <https://www.dropbox.com/developers>`_
- `Dropbox API Documentation <https://www.dropbox.com/developers/documentation>`_
