==============================================
在 Windows 上使用 Docker Desktop 试用 |Fess|
==============================================

关于本页面
==========

本页面介绍在 **Windows 上使用 Docker Desktop** 试用 |Fess| 的步骤，内容从安装 Docker Desktop 开始，到首次登录为止。
这是用于评估的配置，不适用于生产环境或负载测试。

其他平台、其他安装包以及生产环境，请参阅安装指南：

- :doc:`安装指南 <15.10/install/index>` — 所有安装方法概述
- :doc:`Docker <15.10/install/install-docker>` — Docker 和 Docker Compose 的详细说明
- :doc:`Linux <15.10/install/install-linux>` — ZIP、RPM 和 DEB 包
- :doc:`Windows <15.10/install/install-windows>` — 不使用 Docker 的 ZIP 包
- :doc:`系统要求 <15.10/install/prerequisites>`

试用 |Fess| 时，请为 Docker 分配至少 4 GB 内存，并确保至少有 10 GB 可用磁盘空间。

设置流程概述
------------

按照以下顺序进行操作：

1. 安装 Docker Desktop
2. 配置操作系统（调整 vm.max_map_count）
3. 下载 |Fess| 启动文件
4. 启动 |Fess| 并验证运行

安装 Docker Desktop
============================

如果未安装 Docker Desktop，请按以下步骤安装。

下载
------------

在 `Docker Desktop <https://www.docker.com/products/docker-desktop/>`__ 下载对应操作系统的安装程序。

运行安装程序
--------------------

双击下载的安装程序，开始安装。

确认已选中"Install required Windows components for WSL 2"或
"Install required Enable Hyper-V Windows Features"，
然后点击 OK 按钮。

|image0|

安装完成后，点击"close"按钮关闭画面。

|image1|

启动 Docker Desktop
---------------------

点击 Windows 菜单中的"Docker Desktop"启动。

启动 Docker Desktop 后，会显示使用条款，勾选"I accept the terms"后点击"Accept"按钮。

会出现开始教程的提示，这里点击"Skip tutorial"跳过。
点击"Skip tutorial"后会显示 Dashboard。

|image3|

设置
====

OpenSearch 要求内核参数 ``vm.max_map_count`` 的值为 262144 或更高。
使用 Docker Desktop 的 WSL 2 后端时，请打开命令提示符，在 ``docker-desktop`` 发行版中设置该值：

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

如果在重启 Windows 或 Docker Desktop 之后 OpenSearch 无法启动，请再次检查该值。
Linux 及其他环境请参阅 OpenSearch 文档中的 `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__\ 。

设置 |Fess|
====================

创建启动文件
------------------

创建一个合适的文件夹，下载 `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ 和 `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_\ 。

.. note::

   ``compose-opensearch3.yaml`` 是用于使用 OpenSearch 3.x 的附加配置文件。
   与 ``compose.yaml`` 组合使用。

也可以使用 curl 命令获取，如下所示：

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

启动 |Fess|
------------

使用 docker compose 命令启动 |Fess|。

打开命令提示符，移动到 compose.yaml 文件所在的文件夹，执行以下命令：

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   启动可能需要几分钟时间。
   可以使用以下命令查看日志：

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   使用 ``Ctrl+C`` 可以结束日志显示。


操作确认
========

.. note::

   启动完成后，在浏览器中访问以下 URL 确认运行状态：

   - **搜索页面：** http://localhost:8080/
   - **管理控制台：** http://localhost:8080/admin/

默认管理员账户的用户名/密码为 admin/admin。

.. warning::

   首次登录时，|Fess| 会要求您设置新的管理员密码（8 个字符以上）。

用户、角色和组由 |Fess| 自身管理，位于管理控制台左侧菜单的 **用户** 下。
默认情况下，拥有 ``admin`` 角色的用户为管理员（由 ``authentication.admin.roles`` 设置决定）。

在爬取内容之前，搜索页面中没有任何可以搜到的内容。
要爬取第一个网站并进行搜索，请继续阅读快速构建指南中的 :doc:`爬取配置与搜索 <quick-start>`\ 。

其他
======

停止 |Fess|
------------

要停止 |Fess|，在启动 |Fess| 的文件夹中执行以下命令：

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

要停止并删除容器：

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   使用 ``down`` 命令同时删除卷时，需要添加 ``-v`` 选项。
   在这种情况下，所有数据都会被删除，请注意。

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

更改管理员密码
----------------------

首次登录后如需再次更改密码，请按以下步骤操作：

1. 访问 http://localhost:8080/admin/ 并登录。
2. 在左侧菜单中选择 **用户** → **用户**\ 。
3. 点击 ``admin`` 用户，然后点击 **编辑**\ 。
4. 在 **密码** 和 **密码 (确认)** 中输入新密码，然后点击 **更新**\ 。

下一步
======

|Fess| 设置完成后，请参考以下文档进一步使用 |Fess|：

- :doc:`quick-start` — 爬取第一个网站，然后尝试您自己的数据
- :doc:`15.10/install/run` — |Fess| 启动·停止·配置详情
- :doc:`15.10/admin/index` — 管理员指南（爬虫设置、用户管理等）
- :doc:`15.10/user/index` — 用户指南（如何搜索）

如果遇到问题，请参考 :doc:`15.10/install/troubleshooting`。

.. |image0| image:: ../resources/images/zh-cn/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/zh-cn/install/dockerdesktop-2.png
.. |image3| image:: ../resources/images/zh-cn/install/dockerdesktop-4.png
