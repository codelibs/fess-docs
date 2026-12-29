=======================================
设置 MCP 的用户认证（fess_oauth 模式）
=======================================

前言
====

在 ``fess-webapp-mcp`` 插件的 ``fess_oauth`` 模式下，|Fess| 作为 OAuth 2.1 的授权服务器运行。
MCP 客户端的用户登录 |Fess| 并许可连接，客户端则以该用户的权限进行搜索。

本文介绍 ``fess_oauth`` 模式的要求、配置项、需要公开的路径以及许可的管理方法。
插件的安装方法和 ``/mcp`` 提供的工具请参阅 :doc:`guide-20`。

认证模式的选择
==============

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - 搜索时使用的权限
     - 用途
   * - ``none`` （默认值）
     - 访客
     - 无认证。在本地确认工作情况
   * - ``fess_token``
     - 访问令牌中设置的权限
     - 批处理，或不区分用户的代理
   * - ``oauth``
     - 由外部授权服务器签发的 JWT 决定的权限
     - 使用现有授权服务器的环境
   * - ``fess_oauth``
     - 已登录用户的权限
     - 按用户区分搜索范围的环境。不需要外部授权服务器

要求
====

- |Fess| 15.10 和 ``fess-webapp-mcp`` 15.10.1 及以上版本
- 用户账户（|Fess| 的用户、LDAP 或已设置的 SSO）
- ``https`` 的公开 URL。可以使用 ``http`` 的只有 ``localhost``、``127.0.0.1``、``[::1]``

.. warning::

   ``fess-webapp-mcp`` 15.10.0 不支持 ``fess_oauth``。
   如果在 15.10.0 上设置 ``mcp.auth.mode=fess_oauth``，``/mcp`` 会在无认证状态下工作。
   如果由多个节点构成，请先更新所有节点的插件，再进行设置。

启用
====

在 ``system.properties`` 中添加以下两行。
文件位置：ZIP 版为 ``app/WEB-INF/conf/system.properties``，RPM/DEB 版为 ``/etc/fess/system.properties``。

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

在 ``mcp.oauth.server.issuer`` 中指定用户访问的 |Fess| 的 URL。
如果有上下文路径，也要包含在内。
更改在几秒内生效，无需重启。

Docker 版中，在 ``compose.yaml`` 的 ``fess01`` 中以环境变量指定，并重新创建容器。

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

确认设置
--------

获取授权服务器的元数据。
确认返回 HTTP 200，且 ``issuer`` 与设置的 URL 一致。

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

接着，不附带认证信息调用 ``/mcp``。
如果返回 HTTP 401，说明认证已生效。

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

允许来自 Web 服务的连接
=======================

默认设置下可以注册的，只有在用户的计算机上接收授权结果的客户端（如 Claude Code）。
使用 claude.ai 这样的 Web 服务时，需要注册该服务的重定向 URI。

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 服务
     - 重定向 URI
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT（Experimental）
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

多个 URI 用逗号分隔。
请以完整形式指定 ``https`` 的 URL。不能使用通配符。

.. warning::

   用户的搜索结果和文档正文会被发送到所允许的服务。
   请先确定可以发送的文档范围，再进行注册。

在客户端中注册
==============

在任何客户端中都注册 ``https://fess.example.com/mcp``。
客户端通过动态客户端注册（RFC 7591）自动注册，因此无需签发客户端 ID 和密钥。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 客户端
     - 注册方法
   * - Claude Code
     - 执行 ``claude mcp add --transport http fess https://fess.example.com/mcp``，并从 ``/mcp`` 进行认证
   * - Claude（claude.ai）
     - 作为自定义连接器添加。登录方式为 OAuth，OAuth 客户端为自动注册（DCR）。在 Team 套餐和 Enterprise 套餐中，由组织的所有者添加
   * - ChatGPT（Experimental）
     - 作为使用 OAuth 的自定义 MCP 服务器添加。适用于 Business、Enterprise、Edu 的工作区

.. warning::

   请告知用户，只批准自己发起的连接。
   如果批准了他人发来的链接，对方可能会以该用户的权限进行搜索。
   授权页面上也会显示此提醒。

配置反向代理
============

|Fess| 的设置
-------------

在反向代理后面运行时，请在 ``fess_config.properties`` 中设置以下值。

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 键
     - 设置值
   * - ``rate.limit.trusted.proxies``
     - 将代理的 IP 地址添加到默认值 ``127.0.0.1,::1`` 中。不添加的话，按 IP 地址统计的登录上限（客户端注册和令牌请求）将由所有用户共享
   * - ``session.cookie.secure``
     - ``true``

需要公开的路径
--------------

Web 服务从服务方的服务器连接到 |Fess|。
需要向互联网公开的只有以下路径。

- ``/mcp``
- ``/mcp-oauth/register``、``/mcp-oauth/token``、``/mcp-oauth/revoke``、``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``、``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

登录页面和许可页面由用户的浏览器打开，因此也可以采用仅向公司内部网络公开的配置。

请以完全匹配的方式允许路径。
如果添加 ``/css/`` 这样的前缀匹配规则，限制可能会被 ``/css/..;/admin/`` 这样的路径绕过。
使用前缀匹配时，请拒绝路径中包含 ``;``、``%``、``\``、``//``、``/..`` 的请求。

使用上下文路径时
----------------

客户端在主机的根路径下查找元数据。
如果以 ``https://fess.example.com/fess`` 公开 |Fess|，请在代理中设置以下转发。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 请求
     - 转发目标
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

管理许可
========

有效期限
--------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - 用户
     - 许可的期限
     - 到期前终止的条件
   * - |Fess| 的用户
     - 7 天
     - 撤销，密码、角色、组的变更，用户的删除
   * - LDAP、SSO 的用户
     - 8 小时
     - 撤销

访问令牌的有效期限为 1 小时，在许可有效期间由客户端更新。
对于 LDAP 和 SSO 的用户，登录时的权限会一直使用到许可结束。
即使在认证基础设施中停用了账户，在撤销许可或期限届满之前仍然可以搜索。

撤销
----

打开 ``https://fess.example.com/mcp-oauth/grants``，可以查看并撤销许可列表。
用户看到的是自己的许可，管理员看到的是所有用户的许可。

以下操作不会撤销许可。

- 从 |Fess| 注销
- 更改 ``mcp.auth.mode``
- 从 ``mcp.oauth.server.allowed.redirect.uris`` 中删除 URI（只会停止新的许可）

即使在客户端一侧删除了连接，|Fess| 中的许可仍可能保留。
使用结束后，请在列表中确认它已被撤销。

审计日志
--------

许可和撤销会记录在审计日志（``audit.log``）中，记录名为 ``MCP_OAUTH_GRANT``、``MCP_OAUTH_REVOKE``。

配置项
======

以下项目在 ``system.properties`` 中指定。

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - 键
     - 默认值
     - 内容
   * - ``mcp.oauth.server.issuer``
     - （空）
     - |Fess| 的公开 URL。必填
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - （空）
     - 允许连接的 Web 服务的重定向 URI
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - 访问令牌的有效期限（秒）
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - |Fess| 用户的许可的有效期限（秒）
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - LDAP、SSO 用户的许可的有效期限（秒）

``mcp.oauth.issuer`` 等不含 ``server`` 的键是 ``oauth`` 模式的设置。

故障排除
========

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 症状
     - 原因与处理
   * - ``/mcp`` 在无认证状态下响应
     - 插件版本低于 15.10.1，或 ``mcp.auth.mode`` 未生效。在管理界面的 [系统] > [插件] 中确认版本
   * - ``/mcp`` 返回 HTTP 503
     - ``mcp.oauth.server.issuer`` 为空，或是不符合“要求”一节的 ``http`` URL。``mcp.auth.mode`` 的值有误时也会发生
   * - 客户端注册因 ``invalid_redirect_uri`` 失败
     - 服务的重定向 URI 不在 ``mcp.oauth.server.allowed.redirect.uris`` 中
   * - 以其他用户身份连接
     - 浏览器中仍保留着 |Fess| 的登录状态。打开 ``/logout/`` 后重新连接
   * - 搜索不到特定文档
     - 用户的权限中不包含该文档的角色。以同一用户在搜索页面上搜索，比较结果

试用环境
========

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ 是已设置好 ``fess_oauth`` 模式的 Docker Compose 环境。
其中包含示例文档和 2 个用户。
即使是没有公开 URL 的计算机，也可以用附带的 ``bin/tunnel.py`` 创建临时的 ``https`` URL，从 claude.ai 进行连接。
步骤和限制事项请参阅仓库的 README。

延伸阅读
========

- ``/mcp`` 的工具以及使用访问令牌的连接：:doc:`guide-20`
- 文档权限的设计：:doc:`guide-05`
- LDAP 和 SSO 的设置：:doc:`guide-15`

参考资料
========

- `fess-webapp-mcp README（15.10.1） <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Claude 的自定义连接器 <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
