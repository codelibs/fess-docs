==================================
主题开发指南
==================================

概述
====

在 |Fess| 15.9 中，搜索界面始终是主题。主题是使用
``/api/v2/*`` API 的独立 SPA（单页应用程序）。主题以 ZIP 文件的形式分发，从管理界面上传后在管理界面中启用。未选择任何主题时，|Fess|
使用其内置的主题 ``standard``\ 。

要更改搜索界面的外观，可以安装其他主题（参见 :doc:`../admin/theme-guide`\ ），也可以自行制作：最快捷的方法是复制内置主题并修改副本，具体步骤参见
`自定义内置主题`_\ 。

从零编写主题的方法，以及主题需要处理的 API 响应，请参见 :doc:`theme-tutorial`\ 。

.. note::

   以 ZIP 形式分发的主题可在 |Fess| 15.7 及以上版本中使用，并在 15.9 中成为默认的搜索界面。替换搜索界面 JSP 的 JAR 主题插件已在 15.9 中删除；参见 `JAR 主题插件（已在 15.9 中删除）`_\ 。

什么是主题
==========

主题是包含 ``theme.yml`` 清单文件和 ``index.html`` 的一组静态资源。
主题本体作为调用 |Fess| 的 ``/api/v2/*`` API 的前端应用程序来实现。

结构
----

主题采用如下目录结构。

::

    example/
    ├── theme.yml          # 清单文件(必需)
    ├── index.html         # SPA 的入口 HTML
    ├── assets/            # JavaScript、CSS 等静态资源
    │   └── styles.css
    ├── i18n/              # 多语言消息(messages.<locale>.json)
    │   └── messages.en.json
    ├── help/              # 帮助定义(<locale>.json)
    │   └── en.json
    └── thumbnail.png      # 预览图片(可选)

清单文件（theme.yml）
---------------------

``theme.yml`` 是必须放置在 ZIP 根目录下的清单文件。以下是最小配置的示例。

.. code-block:: yaml

    apiVersion: fess.codelibs.org/v1
    kind: StaticTheme
    name: example
    displayName: "Example Theme"
    version: "15.11.0"
    minFessVersion: "15.11"
    entry: index.html
    spaFallback: true

可以指定的字段如下。

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - 字段
     - 必需
     - 说明
   * - ``apiVersion``
     - 必需
     - 固定值 ``fess.codelibs.org/v1``\ 。
   * - ``kind``
     - 必需
     - 固定值 ``StaticTheme``\ 。
   * - ``name``
     - 必需
     - 主题名称。必须匹配 ``^[a-z0-9][a-z0-9_-]{0,63}$``\ 。
       用作展开到 ``themes/`` 下的主题目录名（上传时该名称会根据
       ``name`` 自动确定），以及分发 URL（``/themes/<name>/``）。
   * - ``displayName``
     - 必需
     - 显示在管理界面中的名称。
   * - ``version``
     - 必需
     - 语义化版本格式（例如：``15.11.0``、``15.11.1-beta.1``）。按惯例
       ``major.minor`` 与主题面向的 |Fess| 系列一致，这样仅凭版本就能知道该主题是为哪个 |Fess| 准备的。
   * - ``author``
     - 可选
     - 作者姓名。
   * - ``description``
     - 可选
     - 主题说明。
   * - ``license``
     - 可选
     - 许可证。
   * - ``homepage``
     - 可选
     - 主页 URL。
   * - ``minFessVersion``
     - 可选
     - 主题所支持的 |Fess| 最低版本。请与 ``version`` 的 ``major.minor``
       保持一致。没有 ``maxFessVersion``\ ，参见 `发布`_\ 。
   * - ``supportedLocales``
     - 可选
     - 支持的区域设置列表（例如：``[en, ja, de]``）。
   * - ``entry``
     - 可选
     - SPA 的入口 HTML。默认值为 ``index.html``\ 。
   * - ``spaFallback``
     - 可选
     - 已弃用。为保持兼容仍可指定，但不再读取：自 15.9 起，搜索界面的路径始终返回入口 HTML。

.. note::

   如果从 ZIP 上传，展开目标的目录名会根据 ``name`` 自动确定。如果要在
   ``themes/`` 目录中手动放置主题，请使目录名与 ``name`` 保持一致。
   名称不一致的主题在重新扫描时会被忽略。

.. note::

   用于预览的缩略图，需以 ``thumbnail.png`` 这一固定文件名放置在主题的根目录下（会显示在管理界面的主题列表中）。该图片并非通过清单文件的字段来识别，而是通过文件名来识别。建议大小控制在 512KB 以内、尺寸控制在 512×512 像素以内。

分发与 API
----------

- 主题在 ``/themes/<name>/`` 下分发（``<name>`` 为 ``theme.yml``
  中的 ``name``）。
- 在 ``/``、``/search``、``/advance``、``/help``、``/error``、
  ``/profile``、``/cache``、``/chat`` 各个路径下都会返回入口 HTML
  （默认是 ``index.html``），此后的路由由 SPA 处理。自 15.9 起，无论
  ``spaFallback`` 如何设置都会这样处理；该字段不再被读取。
- 错误也由主题渲染：请求失败时，浏览器会在所请求的 URL 上收到主题的入口 HTML，并附带真实的 HTTP 状态码。
- 管理界面（``/admin/*``）、``/api/*``、登录界面等不属于主题的处理范围，而是由 |Fess| 本体处理。
- 主题的 SPA 会通过 ``/api/v2/*`` API 获取搜索结果、聊天等数据。
- 入口 HTML 中的 ``{{themePath}}`` 在返回时会被替换为 ``themes/<name>``\ 。
  在 ``index.html`` 中引用主题自身的文件时，请写成 ``{{themePath}}/assets/styles.css``
  这样的形式。由于页面中不直接写主题名，无论以什么名称安装，主题都会加载自身的文件。
- 入口 HTML 在返回时附带 ``Content-Security-Policy`` 响应头，仅允许来自
  |Fess| 自身的脚本、样式、图片和连接（允许内联样式，不允许内联脚本）。
  因此，来自外部 CDN 的字体或脚本不会被加载；请将它们包含在主题中。
- 入口 HTML 的 ``Content-Security-Policy`` 中包含 ``frame-ancestors 'none'``\ ，并且还带有 ``X-Frame-Options: DENY`` 响应头，因此页面不会显示在其他页面的框架中。
  ``frame-ancestors`` 的值可以通过 ``fess_config.properties`` 中的
  ``theme.index.frame.ancestors``\ （默认值：``'none'``\ ）更改。设为空值时不再附加
  ``frame-ancestors``\ （\ ``X-Frame-Options: DENY`` 仍会附加）。在 ``frame-ancestors 'none'``
  下，基于 WebKit 的浏览器（如 Safari）会将主题通过 ``blob:`` URL 显示的框架（PDF 等文件的预览）显示为空白。要显示这些内容，请将该值设为空。

读取主题设置
------------

管理员在管理界面 [系统 > 通用] 的“主题设置”中输入的 ``key=value``\ ，会作为 ``GET /api/v2/ui/config`` 的 ``theme_settings``\ （由字符串组成的扁平对象）传递给主题（参见 :doc:`../api/api-uiconfig`\ ）。\ |Fess| 不解释其内容，因此键名、值的格式以及包含多个项目的值如何拆分，均由主题决定。文件搜索主题使用以主题名为前缀的键，例如 ``filesearch.roots``\ （参见 :ref:`theme-settings`\ ）。

- ``theme_settings`` 始终存在，未设置时为 ``{}``\ 。请确保主题在没有任何设置时也能正常工作。
- 启用“需要登录”时，未登录的用户得到 ``{}``\ 。
- ``theme_settings`` 的内容取决于登录状态。用户登录或退出后，请重新获取 ``GET /api/v2/ui/config``\ 。
- 请仅将这些值当作数据处理。不得通过 ``innerHTML`` 作为 HTML 插入，也不得用作导航目标（链接、重定向或 ``href`` 等）。
- 这些值对搜索界面的所有用户可见。

打包
----

使用 `fess-themes <https://github.com/codelibs/fess-themes>`__ 仓库中的
``scripts/package.sh``，可以将主题打包成用于分发的 ZIP 文件。

::

    ./scripts/package.sh example

会生成 ``dist/example-<version>.zip``\ （``<version>`` 为 ``theme.yml`` 中的
``version``）。

.. note::

   ``theme.yml`` 必须放置在 ZIP 的根目录下。如果放在子目录中，上传时将无法被识别。

发布
----

|Fess| 项目开发的主题公开在 https://maven.codelibs.org/release/org/codelibs/fess/themes/ 之下，路径为 ``<name>/<version>/<name>-<version>.zip``\ ，旁边是 ``.sha1``\ ，每个主题还有一份列出已公开版本的 ``maven-metadata.xml``\ 。\ ``bin/fess-setup install theme <name>`` 会读取该元数据，挑选为正在运行的 |Fess| 构建的版本。

请让主题的版本与其面向的 |Fess| 系列一致，并在归档内容发生变化时提升版本。已公开的版本不会被覆盖，因此保持版本不变的修改根本不会被分发。

清单中没有上限字段也是同样的原因。公开的归档不会再改变，因此无法事后为在更新的 |Fess| 上不再可用的主题补加上限；不再为该系列发布该主题，在发现问题时即可达到同样的效果。

.. note::

   查询已公开的版本时，请使用 ``maven-metadata.xml`` 而不是目录列表。目录索引是定期生成的，新公开的主题在出现在列表中之前就已经可以通过元数据读取。

安装与启用
----------

1. 在管理界面打开“系统”→“主题”（``/admin/theme/``）。
2. 上传创建好的 ZIP 文件。已公开的主题也可以在命令行用
   ``bin/fess-setup install theme <name>`` 安装，参见
   :doc:`../install/fess-setup`\ 。
3. 在列表页面的“默认主题”下拉菜单中选择目标主题，点击“设置”按钮启用。

启用机制如下所述。

- 点击“设置”按钮后，所选的主题名称会保存到系统属性 ``theme.default``
  中，成为系统整体的默认主题。
- 如果使主题名称与虚拟主机的键一致，则仅在访问该虚拟主机时才会应用该主题。由此可以按虚拟主机切换主题。
- 如果直接更新了磁盘上的 ``themes/`` 目录，可以通过“重新加载”来重新扫描。

.. note::

   ZIP 上传存在文件大小、展开后总大小、条目数量等方面的上限，可通过
   ``fess_config.properties`` 中的 ``theme.*`` 属性进行调整（例如：
   ``theme.upload.max.size`` 默认为 50MB，``theme.directory.path`` 默认为
   ``themes``）。展开时会执行防止 ZIP Slip 和 zip bomb 的校验。

.. _theme-customize-bundled:

自定义内置主题
--------------

内置主题 ``standard`` 位于 |Fess| 安装目录的 ``app/themes/standard/``
（RPM/DEB 软件包为 ``/usr/share/fess/app/themes/standard/``\ ）。请不要直接编辑它：升级时，或安装名为 ``standard`` 的主题时，它会被替换。该主题无法删除。请以新名称复制后再修改。

直到 15.10，内置主题的名称是 ``bootstrap``\ 。``theme.default=bootstrap``\ 、虚拟主机键 ``bootstrap`` 以及 ``/themes/bootstrap/`` 下的 URL 仍然会选中内置主题。名称 ``bootstrap`` 已被保留：使用该名称的主题既不能上传，也不能安装。

1. 复制该目录，例如复制为 ``mytheme`` ::

       $ cp -r app/themes/standard /tmp/mytheme

2. 在 ``theme.yml`` 中，将 ``name`` 改为 ``mytheme``\ ，并修改
   ``displayName``\ 。\ ``name`` 必须与目录名一致。

3. 无需修改 ``index.html``\ 。内置的 ``index.html`` 以 ``{{themePath}}/assets/...``
   引用样式表、徽标和脚本等自身的文件，|Fess| 在返回页面时会将 ``{{themePath}}``
   替换为 ``themes/<name>``\ （\ ``theme.yml`` 中的 ``name``\ ）。因此只需改名，副本就会加载自身的文件。添加由 ``index.html`` 引用的文件时，也请将其 URL 写成
   ``{{themePath}}/assets/...`` 的形式。

4. 进行修改：

   - 配色和布局：``assets/styles.css``\ 。
   - 徽标：``assets/logo-head.png``\ （页眉）和 ``assets/logo.png``
     （搜索首页）。
   - 浏览器标签页图标：``assets/favicon.svg``\ 。
   - 页脚（\ ``footer.copyright_org``\ ）等文本：每种语言一个的
     ``i18n/messages.<locale>.json`` 文件。
   - 页面结构：``index.html``\ 。

5. 将该目录打包为根目录下包含 ``theme.yml`` 的 ZIP，并在管理界面的
   “系统”→“主题”中上传::

       $ cd /tmp/mytheme && zip -r ../mytheme.zip .

   也可以将该目录放到 ``app/themes/`` 中，然后在同一页面点击“重新加载”。

6. 在该页面将 ``mytheme`` 选为默认主题。

.. note::

   由于内置主题遵循其所属 |Fess| 版本的 ``/api/v2/*`` API，每次升级
   |Fess| 后，请用内置主题的新副本替换原副本，并重新应用您的修改。

JAR 主题插件（已在 15.9 中删除）
================================

将 JSP、CSS、图片放入 ``fess-theme-*`` 的 JAR 中，并作为与虚拟主机的键同名的主题来应用的
JAR 主题插件种类，已在 |Fess| 15.9 中删除。15.9 不会展开 JAR 主题，也不会在任何界面中使用它。

- 即使从管理界面的“系统”→“插件”安装，它也只会作为种类为 ``jar`` 的通用 JAR 放入
  ``app/WEB-INF/plugin/``\ ，界面不会有任何变化。从旧版本遗留下来的 ``fess-theme-*.jar``
  也会以同样的方式显示，可以在该界面或使用 ``bin/fess-setup remove plugin <name>`` 删除。
- ``bin/fess-setup`` 不会在列表中显示 ``fess-theme-*``\ ，也不会安装它。

请将在 JAR 主题中所做的修改迁移到主题。

- 搜索界面的配色、布局和徽标，可以复制内置主题后进行修改（参见 `自定义内置主题`_\ ）。
- 如果曾按虚拟主机更改外观，请安装与虚拟主机名同名的主题（参见 :doc:`../config/security-virtual-host`\ ）。
- 登录界面（``/login/``）是所有虚拟主机共用的界面，无法通过主题更改。

现有主题示例
============

- `fess-themes <https://github.com/codelibs/fess-themes>`__ - 主题集（收录了 ``codesearch``、``docsearch`` 等多个主题）

参考信息
========

- :doc:`plugin-architecture` - 插件架构
- :doc:`../admin/plugin-guide` - 插件安装
