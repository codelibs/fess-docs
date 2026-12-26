======================
端口与网络配置
======================

概述
====

本章节介绍 |Fess| 的网络相关配置。
包括端口号变更、代理服务器配置、HTTP通信配置等网络连接相关设置。

使用端口配置
================

默认端口
----------------

|Fess| 默认使用以下端口。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 服务
     - 端口号
   * - |Fess| Web 应用程序
     - 8080
   * - OpenSearch (HTTP)
     - 9200
   * - OpenSearch (Transport)
     - 9300

|Fess| Web 应用程序端口变更
----------------------------------------

Linux 环境配置
~~~~~~~~~~~~~~~~~

在 Linux / macOS 环境中变更端口号时,请设置 ``bin/fess.in.sh`` 开头附近的 ``FESS_PORT``。

::

    FESS_PORT=8080

例如,要使用端口 80:

::

    FESS_PORT=80

.. note::
   使用 1024 以下的端口号时,需要 root 权限或适当的权限设置(CAP_NET_BIND_SERVICE)。

环境变量配置
~~~~~~~~~~~~~~~~~~

也可以通过环境变量指定端口号。

::

    export FESS_PORT=8080

.. warning::
   ``FESS_PORT`` 环境变量仅在 Linux / macOS 环境中可用。在 Windows 环境中，请直接编辑 ``bin\fess.in.bat`` 中的 ``-Dfess.port``\ 。

RPM/DEB 软件包配置
~~~~~~~~~~~~~~~~~~~~~~~~

RPM 软件包请编辑 ``/etc/sysconfig/fess``,DEB 软件包请编辑 ``/etc/default/fess``\ 。

::

    FESS_PORT=8080

Windows 环境配置
~~~~~~~~~~~~~~~~~~~

在 Windows 环境中,请编辑 ``bin\fess.in.bat`` 文件。

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.port=8080

注册为 Windows 服务时
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

在 Windows 环境中作为服务注册使用时,请同时变更 ``bin\service.bat`` 中的端口配置。
详情请参阅 :doc:`setup-windows-service`。

上下文路径配置
----------------------

要在子目录中发布 |Fess|,可以配置上下文路径。

Linux 环境:

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.context.path=/search"

或者使用环境变量:

::

    export FESS_CONTEXT_PATH=/search

Windows 环境:

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.context.path=/search

此配置将使您可以通过 ``http://localhost:8080/search/`` 访问。

.. warning::
   ``FESS_CONTEXT_PATH`` 环境变量仅在 Linux / macOS 环境中可用。在 Windows 环境中，请直接编辑 ``bin\fess.in.bat`` 中的 ``-Dfess.context.path``\ 。
   在通过 ``service.bat`` 注册的 Windows 服务中，``FESS_PARAMS`` 里的 ``-Dfess.context.path`` 优先，因此请同时编辑 ``service.bat`` 并重新注册服务。

.. warning::
   变更上下文路径后,还需要正确配置静态文件的路径。

代理服务器配置
============

概述
----

当从内网爬取外部网站或访问外部 API 时,
通信可能会被防火墙阻止。
在这种环境中,需要配置通过代理服务器进行通信。

爬虫代理服务器配置
--------------------------

基本配置
~~~~~~~~

在管理页面的爬虫配置中,在配置参数中指定如下内容。

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

需要认证的代理服务器配置
~~~~~~~~~~~~~~~~~~~~~~~~~~

如果代理服务器需要认证,请添加如下配置。

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

从代理服务器排除特定主机
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

爬虫的代理设置不支持 nonProxyHosts。
要从代理中排除特定主机,请使用环境变量 ``FESS_NON_PROXY_HOSTS``\ 。
此设置会被转换为 Java 系统属性 ``http.nonProxyHosts``，并应用于 |Fess| 的所有 HTTP 通信。

::

    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

爬虫默认代理配置
------------------------------

当爬虫配置中未单独指定 ``client.proxyHost`` 时，可以在 ``fess_config.properties`` 中设置默认代理。
此设置适用于爬虫的默认代理，以及 LLM 集成的 HTTP 通信和插件下载。但不适用于 SSO 认证等部分 Java 库的通信。若要为整个 |Fess| 应用程序（包括 SSO 认证）应用代理，请使用下文所述的环境变量（``FESS_PROXY_HOST`` 等）。

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

.. warning::
   密码将以未加密形式保存。请设置适当的文件权限。

.. note::
   ``http.proxy.*`` 设置不适用于 SSO 认证等。若要为包括 SSO 认证在内的整个 |Fess| 应用程序（JVM 范围的 HTTP 通信）使用代理，请设置环境变量 ``FESS_PROXY_HOST`` 和 ``FESS_PROXY_PORT``\ 。详情请参阅下文"通过环境变量配置代理"。

通过环境变量配置代理
~~~~~~~~~~~~~~~~~~~~

当 Java 库(如 SSO 认证)需要使用代理时,必须通过环境变量进行配置。
这些环境变量会被转换为 Java 系统属性(``http.proxyHost``、``https.proxyHost`` 等)。

::

    FESS_PROXY_HOST=proxy.example.com
    FESS_PROXY_PORT=8080
    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

对于 RPM 包,在 ``/etc/sysconfig/fess`` 中配置。对于 DEB 包,在 ``/etc/default/fess`` 中配置。

在 Windows 的 ZIP 版中指定从代理排除的主机时，请在 ``bin\fess.in.bat`` 的末尾添加下面这一行。由于值中包含 ``|``，需要用引号括起来。

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|*.local|192.168.*"

如果将 |Fess| 作为 Windows 服务运行，修改后请执行 ``bin\service.bat remove`` 和 ``bin\service.bat install`` 重新注册服务。

.. note::
   ``fess_config.properties`` 中的 ``http.proxy.*`` 设置用于爬虫的默认代理，以及 LLM 集成和插件下载。
   若要为包括 SSO 认证在内的整个 |Fess| 应用程序（JVM 范围的 HTTP 通信）使用代理，请设置上述环境变量。

HTTP 通信配置
============

文件上传限制
--------------------------

可以限制从管理页面上传文件的大小。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 配置项
     - 说明
   * - ``http.fileupload.max.size``
     - 最大文件上传大小(默认: 262144000字节 = 250MB)
   * - ``http.fileupload.threshold.size``
     - 内存保留阈值大小(默认: 262144字节 = 256KB)
   * - ``http.fileupload.max.file.count``
     - 一次可上传的文件数(默认: 10)

``fess_config.properties`` 配置示例:

::

    http.fileupload.max.size=524288000
    http.fileupload.threshold.size=524288
    http.fileupload.max.file.count=20

OpenSearch 连接配置
--------------------

您可以配置 OpenSearch 的连接 URL 和健康检查（心跳）间隔。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 配置项
     - 说明
   * - ``search_engine.http.url``
     - OpenSearch的URL(默认: http://localhost:9200)。环境变量 ``SEARCH_ENGINE_HTTP_URL`` 优先(见下文)。
   * - ``search_engine.heartbeat_interval``
     - 健康检查间隔(毫秒,默认: 10000)

OpenSearch 连接目标变更
----------------------

连接目标的 URL 通过环境变量 ``SEARCH_ENGINE_HTTP_URL`` 指定。该环境变量优先于
``fess_config.properties`` 中的 ``search_engine.http.url`` 。ZIP 版的 ``bin/fess.in.sh``
和 RPM/DEB 版的环境配置文件默认将该环境变量设置为 ``http://localhost:9200`` ，因此即使
修改 ``search_engine.http.url`` ，连接目标也不会改变。Windows 上的 ZIP 版不读取该环境变量。

设置位置因安装方式而异。

- ZIP 版：编辑 ``bin/fess.in.sh`` 中 ``SEARCH_ENGINE_HTTP_URL`` 所在的行，或在启动
  |Fess| 的环境中 export ``SEARCH_ENGINE_HTTP_URL`` （参见 :doc:`../install/install-linux` ）。
- RPM/DEB 版： ``/etc/sysconfig/fess`` （RPM）或 ``/etc/default/fess`` （DEB）中的
  ``SEARCH_ENGINE_HTTP_URL``
- Docker：容器的环境变量 ``SEARCH_ENGINE_HTTP_URL`` （参见 :doc:`../install/install-docker` ）
- Windows 上的 ZIP 版： ``bin\fess.in.bat`` 中 ``-Dfess.search_engine.http_address``
  所在的行（参见 :doc:`../install/install-windows` ）

::

    SEARCH_ENGINE_HTTP_URL=http://opensearch-cluster.example.com:9200

连接多个节点
~~~~~~~~~~~~~~~~~~

连接多个 OpenSearch 节点时，请用逗号分隔各个 URL。即使部分节点已停止， |Fess| 也会
连接到其余节点。

::

    SEARCH_ENGINE_HTTP_URL=http://node1:9200,http://node2:9200,http://node3:9200

SSL/TLS 连接配置
-----------------

通过 HTTPS 连接到 OpenSearch 时，请按与上文相同的方法指定 ``https://`` 的 URL。

::

    SEARCH_ENGINE_HTTP_URL=https://opensearch.example.com:9200

CA 证书和认证信息在 ``fess_config.properties`` 中设置。

::

    search_engine.http.ssl.certificate_authorities=/path/to/ca.crt
    search_engine.username=admin
    search_engine.password=admin_password

.. note::
   进行证书验证时,请在 ``certificate_authorities`` 中指定 CA 证书的路径。

虚拟主机配置
==============

概述
----

可以根据访问 |Fess| 的主机名显示不同的搜索结果。
详情请参阅 :doc:`security-virtual-host`。

基本配置
--------

在管理界面的"系统 > 常规"（``virtual.host.headers``）中配置虚拟主机。每行指定一个虚拟主机，格式为 ``Host:主机名[:端口号]=虚拟主机名``\ 。默认值为空（未设置），虚拟主机功能处于禁用状态。

::

    Host:search1.example.com=site1
    Host:search2.example.com=site2

.. note::
   ``virtual.host.headers`` 的值不是诸如 ``X-Forwarded-Host,Host`` 之类的标头名称列表。每行描述一个 ``标头名称:标头值=虚拟主机名`` 格式的映射。有关详细格式和约束，请参阅 :doc:`security-virtual-host`。

反向代理集成
========================

Nginx 配置示例
--------------

::

    server {
        listen 80;
        server_name search.example.com;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

Apache 配置示例
---------------

::

    <VirtualHost *:80>
        ServerName search.example.com

        ProxyPreserveHost On
        ProxyPass / http://localhost:8080/
        ProxyPassReverse / http://localhost:8080/

        RequestHeader set X-Forwarded-Proto "http"
        RequestHeader set X-Forwarded-Host "search.example.com"
    </VirtualHost>

SSL/TLS 终止
-----------

在反向代理上进行 SSL/TLS 终止的配置示例(Nginx):

::

    server {
        listen 443 ssl http2;
        server_name search.example.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto https;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

.. note::
   传递 ``X-Forwarded-Proto`` 头不会改变 |Fess| 构建绝对 URL(例如 OpenSearch 描述文档和 SAML 目标 URL)时使用的协议。协议由连接器设置决定。请在 ``tomcat_config.properties`` 中设置 ``tomcat.secure=true``、``tomcat.scheme=https`` 和 ``tomcat.proxyPort=443``\ (默认处于注释状态),让反向代理原样传递原始的 ``Host`` 头,然后重启 |Fess|。

防火墙配置
====================

开放必要端口
------------------

要使 |Fess| 可从外部访问,请开放以下端口。

**iptables 配置示例:**

::

    # Fess Web 应用程序
    iptables -A INPUT -p tcp --dport 8080 -j ACCEPT

    # 通过 HTTPS 访问时(经由反向代理)
    iptables -A INPUT -p tcp --dport 443 -j ACCEPT

**firewalld 配置示例:**

::

    # Fess Web 应用程序
    firewall-cmd --permanent --add-port=8080/tcp
    firewall-cmd --reload

安全组配置(云环境)
------------------------------------------

在 AWS、GCP、Azure 等云环境中,请在安全组或网络 ACL 中
开放适当的端口。

推荐配置:
- 入站: 80/443端口(通过 HTTP 反向代理)
- 8080端口仅限从内部访问
- OpenSearch 的 9200/9300 端口仅限从内部访问

故障排除
======================

变更端口后无法访问
------------------------------

1. 请确认是否已重启 |Fess|\ 。
2. 请确认防火墙是否已开放相应端口。
3. 请在日志文件(``fess.log``)中确认错误信息。

无法通过代理服务器爬取
------------------------------

1. 请确认代理服务器的主机名和端口是否正确。
2. 如代理服务器需要认证,请配置用户名和密码。
3. 请在代理服务器日志中确认是否记录了连接尝试。
4. 请确认 ``nonProxyHosts`` 的配置是否正确。

无法连接到 OpenSearch
-------------------------

1. 请确认 OpenSearch 是否已启动。
2. 请确认 ``search_engine.http.url`` 的配置是否正确。
3. 请确认网络连接: ``curl http://localhost:9200``
4. 请在 OpenSearch 日志中确认错误信息。

通过反向代理访问时无法正常工作
----------------------------------------------------

1. 请确认 ``X-Forwarded-Host`` 头是否配置正确。
2. 请确认 ``X-Forwarded-Proto`` 头是否配置正确。此外,仅靠该头不会改变 |Fess| 构建的绝对 URL 的协议,还需要设置 ``tomcat.secure``、``tomcat.scheme`` 和 ``tomcat.proxyPort``\ (参见上面 SSL/TLS 终止一节中的说明)。
3. 请确认上下文路径是否配置正确。
4. 请在反向代理日志中确认错误信息。

参考信息
========

- :doc:`setup-memory` - 内存配置
- :doc:`setup-windows-service` - Windows 服务配置
- :doc:`security-virtual-host` - 虚拟主机配置
- :doc:`crawler-advanced` - 爬虫高级配置
- `OpenSearch Configuration <https://opensearch.org/docs/latest/install-and-configure/configuration/>`_
