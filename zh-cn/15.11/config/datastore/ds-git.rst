==================================
Git连接器
==================================

概述
====

Git连接器提供从Git仓库获取文件并注册到
|Fess| 索引的功能。

此功能需要 ``fess-ds-git`` 插件。

支持的仓库
==============

- GitHub（公共/私有）
- GitLab（公共/私有）
- Bitbucket（公共/私有）
- 本地Git仓库
- 其他Git托管服务

前提条件
========

1. 需要安装插件
2. 私有仓库需要认证信息
3. 需要仓库的读取访问权限

插件安装
------------------------

从管理界面的“系统”→“插件”进行安装。

或者，详情请参阅 :doc:`../../admin/plugin-guide`。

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
     - Project Git Repository
   * - 处理程序名称
     - GitDataStore
   * - 状态
     - 启用

参数设置
----------------

公共仓库示例：

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,
    prev_commit_id=

私有仓库示例（带认证）：

::

    uri=https://github.com/company/private-repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN
    base_url=https://github.com/company/private-repo/blob/master/
    extractors=text/.*:textExtractor,application/xml:textExtractor,
    prev_commit_id=

参数列表
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 参数
     - 必需
     - 说明
   * - ``uri``
     - 是
     - Git仓库URI（用于clone）。请勿在URI中包含凭据（用户名、密码、令牌），而应使用 ``username`` 和 ``password`` 指定。 ``uri`` 不会被加密
   * - ``base_url``
     - 否
     - 文件显示用的基础URL。如未设置，URL将为空，且已删除文件的自动删除也将被禁用
   * - ``username``
     - 否
     - Git认证用户名。与 ``password`` 一起使用
   * - ``password``
     - 否
     - Git认证密码或令牌。与 ``username`` 一起使用。保存时会被加密
   * - ``extractors``
     - 否
     - 按MIME类型的提取器设置。不会限制哪些文件被索引
   * - ``default_extractor``
     - 否
     - 当没有MIME模式匹配时的回退提取器（默认：``tikaExtractor``）
   * - ``prev_commit_id``
     - 否
     - 上次提交ID（用于增量爬取）。爬取成功后自动更新
   * - ``commit_id``
     - 否
     - 目标提交ID（默认：HEAD）。可以指定分支或标签（指定标签时，另请参阅下文“指定分支”）
   * - ``ref_specs``
     - 否
     - Git ref specs（默认：``+refs/heads/*:refs/heads/*``）。要获取标签，请指定 ``+refs/tags/*:refs/tags/*`` （参阅下文“指定分支”）
   * - ``repository_path``
     - 否
     - 本地仓库路径。如未设置，将创建临时目录并在爬取后删除
   * - ``include_pattern``
     - 否
     - 文件路径包含过滤器（正则表达式）
   * - ``exclude_pattern``
     - 否
     - 文件路径排除过滤器（正则表达式）
   * - ``max_size``
     - 否
     - 索引的最大文件大小（字节，默认：``10000000``）
   * - ``cache_threshold``
     - 否
     - 内存和磁盘缓冲切换阈值（字节，默认：``1000000``）
   * - ``readInterval``
     - 否
     - 某个文件处理因意外错误失败后的等待时间（毫秒）。正常处理的文件之间不会等待（默认： ``0`` ）

脚本设置
--------------

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    cache=""
    digest=author.toExternalString()
    anchor=
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

可用字段
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 字段
     - 说明
   * - ``url``
     - 文件的URL
   * - ``path``
     - 仓库内的文件路径
   * - ``name``
     - 文件名
   * - ``content``
     - 文件的文本内容
   * - ``contentLength``
     - 内容长度
   * - ``timestamp``
     - 最后更新时间
   * - ``mimetype``
     - 文件的MIME类型
   * - ``author``
     - 最后提交作者信息（PersonIdent）
   * - ``committer``
     - 提交者信息（PersonIdent）。可能与author不同
   * - ``uri``
     - Git仓库URI

Git仓库认证
===================

GitHub Personal Access Token
-----------------------------

1. 在GitHub生成Personal Access Token
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

访问 https://github.com/settings/tokens:

1. 点击“Generate new token”→“Generate new token (classic)”
2. 输入令牌名称（例：|Fess| Crawler）
3. 在范围中勾选“repo”
4. 点击“Generate token”
5. 复制生成的令牌

2. 将令牌设置为用户名和密码
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN

GitLab Private Token
--------------------

1. 在GitLab生成Access Token
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

GitLab的User Settings → Access Tokens：

1. 输入令牌名称
2. 在范围中勾选“read_repository”
3. 点击“Create personal access token”
4. 复制生成的令牌

2. 将令牌设置为用户名和密码
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://gitlab.com/company/repo.git
    username=your_username
    password=YOUR_GITLAB_TOKEN

使用用户名和密码进行认证
------------------------

请使用 ``username`` 和 ``password`` 参数指定凭据，而不要将其嵌入 ``uri`` 中：

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN

仅当同时指定 ``username`` 和 ``password`` 时，凭据才会生效。

.. warning::
   请勿在 ``uri`` 中包含凭据（如 ``https://<令牌>@github.com/...`` 的形式）。 ``uri`` 不会被加密，会原样显示在管理界面的数据存储设置和管理API中。 ``password`` 在保存时会被加密。在URI中嵌入凭据的配置仍可使用，但请将其拆分为 ``username`` 和 ``password`` 。

.. note::
   Git连接器仅支持HTTP/HTTPS认证（用户名和密码，或访问令牌）。不支持SSH密钥认证（``git@...`` 形式的URI）。请使用HTTPS形式的URI。

提取器设置
============

按MIME类型的提取器
--------------------

使用 ``extractors`` 参数指定按文件类型的提取器：

::

    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,application/json:textExtractor,

格式：``<MIME类型正则表达式>:<提取器名>,``

默认提取器
~~~~~~~~~~~~~~~~~~

- ``textExtractor`` - 用于文本文件
- ``tikaExtractor`` - 用于二进制文件（PDF、Word等）

只爬取文本文件
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

若只爬取文本文件，请使用 ``include_pattern`` （必须匹配整个文件路径的正则表达式）按扩展名过滤：

::

    include_pattern=.*\.(txt|md|rst|csv|html?|xml|json|ya?ml)

爬取所有文件
~~~~~~~~~~~~~~~~~~~~~~~~~~

默认会爬取所有文件。以下设置不会改变爬取的文件范围，只是让所有文件都用Tika提取：

::

    extractors=.*:tikaExtractor,

只爬取特定文件类型
~~~~~~~~~~~~~~~~~~~~~~~~

若只爬取特定文件类型，请使用 ``include_pattern`` 按扩展名过滤：

::

    # 只爬取Markdown、YAML、JSON
    include_pattern=.*\.(md|ya?ml|json)

增量爬取
============

只爬取上次提交以来的变更
------------------------------------

初次爬取后，将上次的提交ID设置到 ``prev_commit_id``:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    prev_commit_id=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0

.. note::
   ``prev_commit_id`` 在爬取成功后会自动更新为最新的提交ID。
   初次爬取时留空即可处理所有文件，之后的爬取只会处理变更内容。

已删除文件的处理
------------------------

当设置了 ``base_url`` 时，通过Git DiffEntry检测到的已删除文件（``ChangeType.DELETE``）将自动从索引中删除。

当文件被重命名（``ChangeType.RENAME``）时，旧路径的文档将被删除，新路径的文件将重新建立索引。

.. note::
   已删除文件的自动删除仅在设置了 ``base_url`` 时有效。如果未设置 ``base_url``，文档URL为空，因此不会执行删除操作。

如果删除失败，会记录失败URL，且不更新 ``prev_commit_id``\ ，下次运行时会再次处理同一差异。

使用示例
========

GitHub公共仓库
--------------------------

参数：

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,

脚本：

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    last_modified=timestamp
    mimetype=mimetype

GitHub私有仓库
----------------------------

参数：

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN
    base_url=https://github.com/company/repo/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,

脚本：

::

    url=url
    title=name
    content=content
    digest=author.toExternalString()
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

GitLab（自托管）
----------------------

参数：

::

    uri=https://gitlab.company.com/team/project.git
    username=your_username
    password=glpat-abc123
    base_url=https://gitlab.company.com/team/project/-/blob/main/
    extractors=text/.*:textExtractor,
    prev_commit_id=

脚本：

::

    url=url
    host="gitlab.company.com"
    site="gitlab.company.com/team/project/" + path
    title=name
    content=content
    last_modified=timestamp

只爬取文档（Markdown文件）
--------------------------------------------

参数：

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/markdown:textExtractor,text/plain:textExtractor,
    include_pattern=.*\.(md|txt)

脚本：

::

    url=url
    title=name
    content=content
    last_modified=timestamp

只爬取特定目录
------------------------------

使用 ``include_pattern`` 过滤（必须匹配整个文件路径的正则表达式）：

::

    include_pattern=docs/.*|README.*

故障排除
======================

认证错误
----------

**症状**：``Authentication failed`` 或 ``Not authorized``

**确认事项**：

1. 确认Personal Access Token是否正确
2. 确认令牌是否有适当的权限（``repo`` 范围）
3. 确认URI格式是否正确：

   ::

       # 正确
       uri=https://github.com/company/repo.git
       username=your_username
       password=YOUR_TOKEN

       # 错误
       uri=https://github.com/company/repo.git?token=...

4. 确认令牌的有效期

找不到仓库
------------------------

**症状**：``Repository not found``

**确认事项**：

1. 确认仓库URL是否正确
2. 确认仓库是否存在且未被删除
3. 确认认证信息是否正确
4. 确认是否有仓库访问权限

无法获取文件
----------------------

**症状**：爬取成功但文件数为0

**确认事项**：

1. 确认文件未被 ``include_pattern`` / ``exclude_pattern`` 过滤掉
2. 确认仓库中是否存在文件
3. 确认脚本设置是否正确
4. 确认目标分支中是否存在文件
5. 增量爬取时，如果自 ``prev_commit_id`` 以来没有变更，则处理的文件数为0

特定文件未被爬取
----------------

**症状**：特定文件未被爬取

**解决方法**：

``extractors`` 不会限制哪些文件被索引，因此向其中添加 MIME 类型不会增加文件。请确认以下事项：

- 文件路径匹配 ``include_pattern`` （如已设置），且不匹配 ``exclude_pattern``。两者都是必须匹配仓库内整个路径的正则表达式
- 文件大小未超过 ``max_size`` （默认：``10000000`` 字节）

大型仓库
----------------

**症状**：爬取耗时长或内存不足

**解决方法**：

1. 使用 ``exclude_pattern`` 排除不需要的文件
2. 使用 ``include_pattern`` 只过滤特定目录
3. 使用增量爬取（设置 ``prev_commit_id``）
4. 调整爬取间隔

分支指定
--------------

要爬取默认分支以外的分支，请使用 ``commit_id`` 参数指定分支名称或标签：

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/develop/
    commit_id=develop

要爬取标签，必须先获取该标签。如果默认的 ``ref_specs`` 不会获取标签，请指定 ``ref_specs=+refs/tags/*:refs/tags/*`` （仅获取标签，不获取分支）：

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/v1.0/
    commit_id=v1.0
    ref_specs=+refs/tags/*:refs/tags/*

URL生成
=========

base_url设置模式
----------------------

**GitHub**：

::

    base_url=https://github.com/user/repo/blob/master/

**GitLab**：

::

    base_url=https://gitlab.com/user/repo/-/blob/main/

**Bitbucket**：

::

    base_url=https://bitbucket.org/user/repo/src/master/

URL通过直接拼接 ``base_url`` 和文件路径生成（不插入分隔符）。因此，``base_url`` 必须以 ``/`` 结尾。

文件路径中仅 ``%``、``#`` 和 ``?`` 会被百分号编码（``%`` 变为 ``%25``，``#`` 变为 ``%23``，``?`` 变为 ``%3F``），以避免包含这些字符的文件名被解释为转义序列、片段或查询。例如 ``100%.txt`` 会变为 ``100%25.txt``。包括 ``/``、空格和非ASCII字符在内的其他字符保持不变，``base_url`` 也不会被修改。编码只进行一次，因此文件名中已有的 ``%23`` 会变为 ``%2523``。删除已移除的文件时也使用相同的URL。``path`` 字段不会被编码，因此在脚本中拼接的URL（``"https://..." + path``）同样不会被编码。

在脚本中生成URL
---------------------

::

    url=url
    title=name
    content=content

或者，自定义URL：

::

    url="https://github.com/mycompany/repo/blob/main/" + path
    title=name
    content=content

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-database` - 数据库连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储配置指南
- `GitHub Personal Access Tokens <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token>`_
- `GitLab Personal Access Tokens <https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html>`_
