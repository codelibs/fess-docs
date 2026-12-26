====================
fess-setup 命令
====================

``bin/fess-setup``\ （Windows 上为 ``bin\fess-setup.bat``\ ）随 |Fess| 的 ZIP、RPM、DEB 包提供（下文中的路径示例为 ZIP 包的路径）。它用于安装 |Fess| 需要但发行包中未包含的内容：带有 |Fess| 所需插件的 OpenSearch、Playwright 插件所需的 Node.js、 |Fess| 插件以及主题。它还可以检查安装状态，并设置 ``admin`` 用户的初始密码和加密密钥（``init``）。还可以在更换加密密钥时，将已保存的值迁移到新密钥（ ``rekey`` ）。

请在 |Fess| 目录中运行。不带参数运行时，会显示命令列表。

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   在 RPM / DEB 软件包中， ``/usr/share/fess/bin`` 下的 ``fess`` 、 ``fess-setup`` 、 ``fess.in.sh`` 和 ``generate-thumbnail`` 归 ``fess`` 用户所有，``fess`` 用户可以修改它们。如果管理员用 ``sudo`` 运行 ``fess-setup``，就相当于以 ``root`` 身份执行 ``fess`` 用户可以修改的脚本。执行之前，请确认脚本没有被改动。

退出码
======

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - 退出码
     - 含义
   * - ``0``
     - 命令执行成功。
   * - ``1``
     - 命令执行失败：例如下载失败、指定的版本不存在、OpenSearch 没有面向当前平台的发行版，或 ``check`` 发现了问题。
   * - ``2``
     - 命令行有误：未知的命令，或缺少插件名称等参数。

安装 OpenSearch 和 Node.js
==========================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

将此 |Fess| 支持的 OpenSearch 版本下载到 |Fess| 目录下的 ``opensearch/`` 中，安装 |Fess| 所需的 4 个插件（\ ``opensearch-analysis-fess``\ 、\ ``opensearch-analysis-extension``\ 、\ ``opensearch-minhash`` 和 ``opensearch-configsync``\ ），并向其 ``config/opensearch.yml`` 追加以下配置：

- ``configsync.config_path``\ ，其值为该 OpenSearch 的 ``config/dictionary`` 目录
- ``plugins.security.disabled: true``

此外，还会删除 |Fess| 不使用的内置插件 ``opensearch-security-analytics`` 和 ``opensearch-performance-analyzer``，与 Docker 镜像中的 OpenSearch 配置相同。下载包中不包含的插件会被跳过。

``opensearch.yml`` 中已有的配置不会重复追加；如果该文件中存在任何 ``plugins.security.*`` 配置，则不会追加 ``plugins.security.disabled: true``\ 。OpenSearch 目录已存在时会跳过下载，因此对已有的安装再次运行该命令时，只会追加缺少的配置。

命令会显示追加的每项配置，然后显示 ``bin/fess.in.sh`` 能否自动找到此 OpenSearch。当它是 |Fess| 目录下 ``opensearch/`` 中唯一带有 ``config/dictionary`` 目录的 OpenSearch 时即可找到：此时 ``bin/fess.in.sh``\ （Windows 上为 ``bin\fess.in.bat``\ ）会将 ``FESS_DICTIONARY_PATH`` 设置为 ``dictionary/``\ 。OpenSearch 会以自己的配置目录为基准解析这个相对路径，因此它指向该 OpenSearch 的 ``config/dictionary`` 目录。对于在同一主机上运行的 OpenSearch，无需其他配置。否则，命令会显示需要设置的 ``SEARCH_ENGINE_HTTP_URL`` 和 ``FESS_DICTIONARY_PATH`` 的值，设置方法请参阅 :doc:`install-linux` 或 :doc:`install-windows`\ 。使用相对路径后，即使 OpenSearch 目录发生移动（例如升级到相邻的目录），|Fess| 创建的索引仍可继续使用。也仍然可以设置绝对路径的 ``FESS_DICTIONARY_PATH``\ 。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 选项
     - 说明
   * - ``--dest <dir>``
     - 指定 OpenSearch 的解压目录，以代替 |Fess| 目录下的 ``opensearch/``\ 。\ ``bin/fess.in.sh`` 不会在该目录之外查找 OpenSearch。
   * - ``--version <version>``
     - 要安装的 OpenSearch 版本。插件也会以相同版本安装。
   * - ``--keep-bundled-plugins``
     - 保留内置插件（\ ``opensearch-security-analytics``\ 、\ ``opensearch-performance-analyzer``\ ），不删除，保持下载包原样。

OpenSearch 仅为 Linux 和 Windows 发布官方发行版。在 macOS 等其他平台上，该命令不会下载任何内容，而是以退出码 ``1`` 结束，并建议使用 Homebrew 安装 OpenSearch 后通过 ``install opensearch-plugins`` 添加插件，或者使用 Docker。

.. warning::

   设置了 ``plugins.security.disabled: true`` 的 OpenSearch 会接受未经认证的请求。除非设置了 ``network.host``\ ，OpenSearch 只在回环地址上监听。在让它监听其他地址之前，请改为配置安全插件；详情请参阅 :doc:`security`\ 。

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

向已有的 OpenSearch 安装 |Fess| 所需的 4 个插件，可代替执行 4 次该 OpenSearch 的 ``bin/opensearch-plugin install``\ 。\ ``--opensearch-home`` 为 OpenSearch 的安装目录，必须指定。\ ``--version`` 用于设置插件版本，该版本必须与 OpenSearch 版本一致。

已按请求版本安装的插件会保持原样。如果某个插件安装的是其他版本（例如 OpenSearch 目录中仍留有上一版本的插件），该命令仍会尝试其余插件，然后列出每个这样的插件及其已安装的版本、请求的版本和 ``opensearch-plugin remove`` 命令，并以退出码 ``1`` 结束。请删除这些插件后重新执行该命令（请参阅 :doc:`upgrade`\ ）。

此命令不会修改 ``opensearch.yml``\ 。请按照 :doc:`install-linux` 或 :doc:`install-windows` 的说明，自行添加 ``configsync.config_path`` 等配置。

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

将 Playwright 插件（用于 Playwright 爬虫的 ``fess-crawler-playwright`` 和用于缩略图的 ``fess-thumbnail-playwright``\ ）所需的 Node.js 下载到 |Fess| 目录下的 ``nodejs/`` 中。\ ``bin/fess.in.sh``\ （Windows 上为 ``bin\fess.in.bat``\ ）会在该位置找到它并设置 ``PLAYWRIGHT_NODEJS_PATH``\ 。使用 ``--dest`` 解压到 |Fess| 目录之外时，命令会改为显示需要添加到 ``bin/fess.in.sh`` 中的 ``PLAYWRIGHT_NODEJS_PATH`` 行。\ ``--version`` 用于选择其他版本的 Node.js。关于 Playwright 爬虫，请参阅 :doc:`../config/crawler-advanced`\ 。

Windows 服务不会获得 ``fess.in.bat`` 中设置的环境变量，因此要在服务中使用时，请将 ``PLAYWRIGHT_NODEJS_PATH`` 设置为系统环境变量。

初始设置
========

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

设置 ``fess_config.properties`` 中两个默认值已公开的项目：``admin`` 用户的初始密码（ ``index.user.initial_password`` ，内置的值为 ``admin`` ）和加密密钥（ ``app.cipher.key`` ，内置的值为 ``___change__me___`` ）。请在 |Fess| 首次启动之前运行一次。文件中没有的键会追加到文件末尾，并附带说明由 ``fess-setup`` 添加的注释。

初始密码在 |Fess| 首次启动创建用户索引时读取。此后 ``admin`` 账户已保存在索引中，因此之后再运行 ``init`` 也不会改变 ``admin`` 用户的密码。

加密密钥用于加密 |Fess| 保存在爬取配置和数据存储配置中的密码，用某个密钥保存的值无法用其他密钥读取。因此，只有当加密密钥仍是内置的值（或为空）时， ``init`` 才会替换它。出于这个原因，第二次运行会失败，且不会更改任何一个值；指定 ``--force`` 则会替换。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 选项
     - 说明
   * - ``--admin-password <password>``
     - 初始密码。省略时， ``init`` 会随机生成由 16 个字母和数字组成的密码，并在 ``Password of the admin user:`` 之后仅显示一次。该密码也会以明文写入文件。在命令行中指定的密码，同一台机器上的其他用户可以看到。不能指定 ``admin``、空值、首尾带空白的值，或包含控制字符的值。当 ``app.password.algorithm`` 为 ``bcrypt``\ （默认值）或未设置时，密码按 UTF-8 计算也不能超过 72 字节。
   * - ``--cipher-key <key>``
     - 加密密钥。省略时， ``init`` 会随机生成由 32 个字母和数字组成的密钥。指定的密钥必须是不含空格的 16、24 或 32 个可打印 ASCII 字符（AES 的密钥长度），且不能是内置的值。请妥善保管密钥：用某个密钥保存的值无法用其他密钥读取。
   * - ``--config <file>``
     - 要修改的 ``fess_config.properties`` 。默认为 |Fess| 目录下的 ``app/WEB-INF/classes/fess_config.properties`` 。没有该文件时（如 RPM / DEB 包），为 ``/etc/fess/fess_config.properties`` 。
   * - ``--force``
     - 替换已不是内置值的加密密钥。用旧密钥保存的值在用 ``rekey`` 转换之前将无法读取。

在值不被接受（参见上面的选项）、 ``--config`` 指定的文件不存在、加密密钥已被更改且未指定 ``--force``，或文件中的 ``app.cipher.algorithm`` 设置为 ``aes`` 以外的值（ ``init`` 只设置 ``aes`` 的密钥）时， ``init`` 不做任何更改，并以退出码 ``1`` 结束。未知的选项或没有值的选项以退出码 ``2`` 结束。

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

更改 ``app.cipher.key`` 后，用旧密钥保存的值将无法读取。 ``rekey`` 会用当前使用的密钥重新加密这些值。转换对象如下：

- Web / 文件认证、爬取设置和数据存储设置中保存的密码以及 ``{cipher}`` 值
- ``system.properties`` 中的 ``{cipher}`` 值（例如 LDAP 管理员密码）
- 登录用户的收藏（用户代码由加密密钥生成）

搜索日志、点击日志和聊天日志不会改写，因此在分析中，更换密钥前后的同一用户会被算作两个用户。

步骤如下。

#. 备份搜索引擎的数据和 ``system.properties`` 。
#. 停止 |Fess| 。搜索引擎保持运行。
#. 在 ``fess_config.properties`` 的 ``app.cipher.key`` 或环境变量 ``FESS_CONFIG_APP_CIPHER_KEY`` 中设置新密钥（16、24 或 32 个 ASCII 字符）。
#. 运行 ``bin/fess-setup rekey`` 查看将要转换的内容。此时不写入任何数据。
#. 运行 ``bin/fess-setup rekey --apply`` 进行转换。
#. 启动 |Fess| 。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 选项
     - 说明
   * - ``--apply``
     - 执行转换。不指定时只显示转换对象。
   * - ``--old-key <key>``
     - 保存这些值时使用的密钥。默认为随发行版提供的值 ``___change__me___`` 。在命令行中指定的密钥对同一台机器上的其他用户可见。
   * - ``--config <file>``
     - 要读取的 ``fess_config.properties`` 。默认与 ``init`` 相同。
   * - ``--system-properties <file>``
     - 要转换的 ``system.properties`` 。默认情况下，如果设置了 ``FESS_CONF_PATH`` ，则为该目录中的文件；否则 ZIP 软件包为 ``app/WEB-INF/conf`` ，RPM / DEB 软件包为 ``/etc/fess`` 中的文件。
   * - ``--url <engine url>``
     - 搜索引擎的 URL。省略时依次使用环境变量 ``SEARCH_ENGINE_HTTP_URL`` 和 ``search_engine.http.url`` 。

密钥和搜索引擎的连接设置从 ``fess_config.properties`` 以及运行命令的 shell 中的 ``FESS_CONFIG_*`` 环境变量读取。不会读取 ``/etc/sysconfig/fess`` 、 ``/etc/default/fess`` 和 ``bin/fess.in.sh`` ，因此请先 export 在其中设置的值。 ``system.properties`` 是每台服务器各自的文件，请在所有保存了密码的服务器上运行。 ``sudo`` 可能会丢弃已 export 的环境变量，请确认命令输出的文件和 URL。

使用 Docker 时，请在 |Fess| 服务的环境变量中添加 ``FESS_CONFIG_APP_CIPHER_KEY`` ，并在 |Fess| 停止的状态下用新容器运行。与镜像相同，如果 ``/opt/fess`` 中有 ``fess_config.properties`` 或 ``system.properties`` ，命令会读取它们。

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

新容器看不到未放在 volume 上的 ``system.properties`` ，重新创建容器后该文件也会丢失，因此请之后重新输入 LDAP 管理员密码。

两个密钥都无法读取的值保持不变并列出，命令以状态码 ``1`` 退出。再次运行不会改变已转换的值。如果搜索引擎中没有 |Fess| 的配置索引，则不做任何更改。更换密钥之前生成的备份或配置导出中包含旧密钥的值，恢复后请再次运行。

管理插件
========

以下命令操作 |Fess| 安装中的插件目录 ``app/WEB-INF/plugin``\ 。安装、升级或删除插件后，请重启 |Fess|\ 。也可以在管理界面的“系统 > 插件”页面管理插件；请参阅 :doc:`../admin/plugin-guide`\ 。

``install plugin``\ 、\ ``list plugins``\ 、\ ``list installed``\ 、\ ``upgrade plugins``\ 、\ ``remove plugin`` 和 ``check`` 可以指定 ``--dest <dir>``\ 。它指定用来代替 ``app/WEB-INF/plugin`` 的插件目录，即存放插件 jar 的目录本身，而不是它的上级目录。相对路径相对于执行命令时的当前目录，而不是 |Fess| 目录。 ``install opensearch`` 和 ``install nodejs`` 的 ``--dest`` 则是解压归档的目录。

``install plugin``\ 、\ ``list plugins`` 和 ``upgrade plugins`` 可以指定 ``--repository <url>``\ 。指定后，版本列表、jar 及其校验和都从该单个 Maven 仓库（例如内部镜像）获取，而不使用默认的发布仓库、快照仓库和 GitHub。

``--repository`` 也可以指定以 ``file:///`` 开头的 URL。在无法连接互联网的服务器上，可以将 Maven 仓库的副本放到服务器上，并指定该目录。应指定包含各插件目录（ ``<name>/maven-metadata.xml`` 等）的目录，即与默认仓库的 ``https://maven.codelibs.org/release/org/codelibs/fess/`` 相对应的位置。版本解析和校验和验证与 HTTP 仓库相同。

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

``http``\ 、\ ``https``\ 、\ ``file`` 以外的协议，或没有协议的 URL，会以一行错误信息被拒绝。

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

安装一个或多个 |Fess| 插件，例如 ``fess-script-groovy`` 或 ``fess-ds-git``\ 。未指定版本的名称会安装为此 |Fess| 构建的最新版本。\ ``<name>:<version>`` 用于固定该插件的版本，\ ``--version`` 则作为所有未指定版本的名称的版本。新版本安装完成后，将删除同一插件之前安装的版本。

jar 从插件的 GitHub 发布获取；发布中没有对应文件时，则从 Maven 仓库获取。两种来源都使用 Maven 仓库公布的 SHA-1 校验和进行校验。\ |Fess| 的开发版还会安装其同一版本系列的快照构建，并优先使用快照构建。

使用示例请参阅 :doc:`../admin/plugin-guide`\ 。

只能安装 |Fess| 会加载的插件类型，即名称以 ``fess-ds-``\ 、\ ``fess-ingest-``\ 、\ ``fess-script-``\ 、\ ``fess-webapp-``\ 、\ ``fess-thumbnail-``\ 、\ ``fess-crawler-``\ 、\ ``fess-llm-``\ 、\ ``fess-storage-`` 或 ``fess-sso-`` 开头的插件，与 ``list plugins`` 显示的相同。指定其他名称（ ``fess-theme-*``\ ，或 ``fess``\ 、\ ``fess-crawler`` 等库）时，不会下载任何内容，而是显示一行错误并以退出码 2 结束。多个名称中只要有一个被拒绝，就不会安装任何插件。主题请使用 ``install theme`` 安装。

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

列出为此 |Fess| 发布的插件，并用 ``(installed: <version>)`` 标记已安装的插件。已安装但未在仓库中发布的插件（例如本地构建的 jar）会单独列出。\ |Fess| 的开发版还会列出快照仓库中的插件。

如果插件已在仓库中发布，但没有适用于此 |Fess| 版本系列的构建，则会标记 ``(no build for <line>)`` （例如 ``(no build for 15.11)`` ）。 ``install plugin`` 不会安装这样的插件。无法读取插件的已发布版本时，不会添加任何标记。

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

列出已安装的插件及其版本，不访问仓库。

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

将所有已安装的插件以适合此 |Fess| 的版本重新安装。已经是该版本的插件保持不变。\ ``app/WEB-INF/plugin`` 中的插件是为特定的 |Fess| 发布版本构建的，因此请在升级 |Fess| 后运行此命令。

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

删除指定插件已安装的 jar。未安装的名称只会给出提示，不影响退出码。

.. _fess-setup-offline:

无法连接互联网的环境
--------------------

``install plugin`` 、 ``list plugins`` 、 ``upgrade plugins`` 从互联网上的仓库获取插件。管理界面“系统 > 插件”的安装页面也从仓库（ ``plugin.repositories`` ）获取可安装插件的列表，因此在无法连接外部的环境中无法显示该列表。

在这种环境中，请带入插件的 jar 进行安装。

1. 在可以连接互联网的环境中，下载 |Fess| 的 ZIP 包和所需插件的 jar。jar 可以从 ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar`` 获取。请选择与此 |Fess| 对应的版本（ |Fess| 15.11 则为 15.11.x）。
2. 在目标环境中解压 ZIP，并将 jar 放入 ``app/WEB-INF/plugin/``\ 。也可以在 |Fess| 启动后，从管理界面插件安装页面的“本地”选项卡上传（参见 :doc:`../admin/plugin-guide` ）。
3. 启动 |Fess|\ 。如果在运行中放入了 jar，请重启。

也可以不逐个带入插件的 jar，而是复制 Maven 仓库中所需的部分（ ``org/codelibs/fess/<name>/`` 目录）带入服务器，然后指定 ``--repository file:///...`` 使用 ``install plugin`` 安装。这种情况下同样会验证校验和。

管理主题
========

这些命令作用于 |Fess| 安装目录下的 ``app/themes``\ 。安装或删除主题后，请重启 |Fess|\ ，或在 [系统 > 主题] 页面点击 [重新加载]。主题也可以从该页面上传，参见 :doc:`../admin/theme-guide`\ 。

``install theme``\ 、\ ``list themes`` 和 ``remove theme`` 也可以同样指定 ``--dest <dir>``\ ，用来指定代替 ``app/themes`` 的主题目录。

主题的版本表示该主题面向的 |Fess| 系列，即 ``15.11.0`` 是面向 |Fess| 15.11 的主题。因此只指定名称而不带版本时，与插件一样会选择为当前 |Fess| 构建的主题。

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

安装一个或多个主题，例如 ``docuforge`` 或 ``voicebox``\ 。不带版本的名称会安装为当前 |Fess| 构建的最新版本。 ``<name>:<version>`` 固定该主题的版本， ``--version`` 适用于所有未单独指定版本的名称。

归档会与 Maven 仓库公开的 SHA-1 校验和比对，并解压到 ``app/themes/<name>``\ 。同名主题若已安装，会作为备份保留，保留期与从管理界面替换时相同（默认 7 天， ``theme.upload.attic.retention.days``\ ）。

下载、解压和清单检查都在触碰已安装内容之前完成，因此即使安装失败，已有的主题也会原样保留。 ``theme.yml`` 中名称不符的归档会被拒绝。

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

列出为当前 |Fess| 公开的主题，并为已安装的主题标注 ``(installed: <version>)``\ 。已安装但未出现在仓库列表中的主题会单独显示。

该列表读取自仓库的目录索引，索引是定期生成的，因此可能无法读取。此时命令会报告尝试过的 URL，并继续显示已安装的主题：无论索引中是否列出，只要指定名称就可以安装主题。

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

从 ``app/themes`` 中删除指定的主题，每个都会在保留期内作为备份保留。未安装的名称会被报告，但不会改变退出码。

如果被删除的主题是默认主题，在选择其他主题之前， |Fess| 会回退到内置的 ``bootstrap`` 主题。

检查安装状态
============

list
----

::

    $ bin/fess-setup list

显示 ``install`` 下载的组件（\ ``opensearch`` 和 ``nodejs``\ ）及各自的版本。

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

检查安装状态，每个检查项输出一行，并标记为 ``OK``\ 、\ ``WARN`` 或 ``FAIL``\ ：

- 搜索引擎：能否连接、版本（各节点报告的版本不一致时为警告）、是否安装了 |Fess| 所需的 4 个插件，以及 ``configsync`` 是否响应。
- |Fess|\ ：插件目录是否存在且可写、每个已安装的插件（为其他 |Fess| 发布版本构建的插件，以及安装了两个版本的插件，均为失败），以及 |Fess| 目录下的 ``nodejs/`` 中是否安装了 Node.js。

当搜索引擎的版本与 ``install opensearch-plugins`` 在不带 ``--version`` 时所安装插件的版本不同时，版本项也会是警告。要在这样的引擎中安装插件，请向该命令指定 ``--version <引擎版本>``\ 。

当 ``search_engine.type`` 为 ``vanilla`` 或 ``aws`` 时，该命令不检查 4 个插件和 ``configsync``\ ，而是检查是否安装了 ``analysis-kuromoji``\ 、\ ``analysis-nori``\ 、\ ``analysis-smartcn`` 和 k-NN 插件，并且不比较引擎版本与插件版本。类型的读取顺序为：Docker 镜像中的环境变量 ``SEARCH_ENGINE_TYPE``\ ，其次是 ``FESS_CONFIG_SEARCH_ENGINE_TYPE``\ ，最后是 ``fess_config.properties``\ 。该命令读取不到添加到 ``FESS_JAVA_OPTS`` 中的 ``-Dfess.config.search_engine.type``\ ，因此如果要使用 ``check``\ ，请在 ``fess_config.properties`` 中指定类型（参见 :doc:`../config/search-engine-type`\ ）。
使用 ``aws`` 时，缺少插件是警告而不是失败。无法读取 ``fess_config.properties`` 时，该命令会发出警告并按 ``default`` 进行检查。

搜索引擎的 URL 为 ``--url``\ ，未指定时为环境变量 ``SEARCH_ENGINE_HTTP_URL``\ ，仍未设置时为 ``fess_config.properties`` 中的 ``search_engine.http.url``\ （默认为 ``http://localhost:9200``\ ）。该命令使用 ``search_engine.username`` 和 ``search_engine.password`` 登录，并信任 ``search_engine.http.ssl.certificate_authorities`` 中的证书；与 ``rekey`` 一样，也可以通过 ``FESS_CONFIG_*`` 环境变量指定。\ ``bin/fess-setup`` 不读取 ``bin/fess.in.sh``\ ，因此当 OpenSearch 位于其他位置时，请指定 ``--url``\ 。缺少 Node.js 时只会报告，但指定 ``--playwright`` 后会视为失败。
另外，通过 ``bin/fess`` 启动的 |Fess| 会优先使用 ``bin/fess.in.sh`` 中的 ``SEARCH_ENGINE_HTTP_URL``\ ，而不是 ``search_engine.http.url``\ ，因此请确认 ``Engine`` 行显示的 URL。

没有检查项失败时，即使有警告，命令也以退出码 ``0`` 结束；否则以退出码 ``1`` 结束。
