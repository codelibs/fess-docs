======================
在节点之间共享HTTP会话
======================

.. note::

   此功能为实验性（Experimental）功能，今后可能进行不兼容的变更或被删除（请参阅 :doc:`experimental-features`）。如发现任何问题，请通过论坛等方式告知我们。

概述
====

默认情况下，每个 |Fess| 节点将HTTP会话保存在自己的内存中。在负载均衡器之后运行多个 |Fess| 节点时，无论节点之间是否共享会话，都请配置粘性会话，让负载均衡器始终将同一客户端分配到同一节点。如需在某个节点停止、或负载均衡器不得不将客户端分配到其他节点时仍保持登录状态，请在每个节点上设置环境变量 ``FESS_SESSION_STORE=opensearch`` 以共享会话。会话随后保存在搜索引擎的 ``fess_config.session`` 索引中，一个节点可以读取另一个节点创建的会话。其中包括登录状态，以及通行密钥操作或SSO登录在两次请求之间保存在会话中的信息（请参阅 :doc:`security-passkey` 和 :doc:`sso-saml`）。未设置值、值为空或为 ``memory`` 时，会话保留在各节点的内存中。未知的值会输出到标准错误输出，并按 ``memory`` 处理。

关于添加或删除SSO插件会使所有已保存的会话失效，请参阅 :doc:`sso-saml` 中的说明。

设置方法
========

请在所有节点上按如下方式指定 ``FESS_SESSION_STORE=opensearch``，然后重新启动 |Fess| 。

- ZIP版：在启动 ``bin/fess`` 的shell中执行 ``export FESS_SESSION_STORE=opensearch``，或将该行添加到 ``bin/fess.in.sh``。在Windows上启动 ``bin\fess.bat`` 时，请在 ``bin\fess.in.bat`` 中添加 ``set FESS_SESSION_STORE=opensearch``。用 ``service.bat`` 注册的Windows服务不会从 ``fess.in.bat`` 获得 ``FESS_SESSION_STORE``，请将其设置为系统环境变量。设置后请重新启动服务；如果服务仍未读取到该变量，请同时重新启动Windows。
- RPM/DEB版：在环境配置文件（RPM为 ``/etc/sysconfig/fess``，DEB为 ``/etc/default/fess``）中添加 ``FESS_SESSION_STORE=opensearch``。
- Docker：在 ``compose.yaml`` 中 |Fess| 服务的 ``environment`` 里添加::

      services:
        fess01:
          environment:
            - "FESS_SESSION_STORE=opensearch"

修改会话超时时间的方法请参阅 :ref:`session-timeout`。请在所有节点上使用相同的值。会话 Cookie 的名称（:ref:`session-cookie-name` ）在所有节点上也必须相同。

保存时机与故障时的行为
======================

节点在发送响应之前，会将请求所涉及的会话保存到搜索引擎。因此，在登录之后等响应刚结束就向其他节点发送下一次请求的客户端，也能在该节点上找到会话。响应开始发送之后所做的更改，会在请求结束时保存。

无法读取或写入搜索引擎时，请求仍会正常响应，并在日志中记录“Failed to save the session to the session store.”或“Failed to load the session from the session store. The session is kept in memory only.”之类的警告（最多每分钟一次）。此时节点只在自己的内存中保留该会话，在能够再次保存之前，其他节点看不到它。没有该会话副本的节点读取会话失败时，该请求会被视为未登录，但会话Cookie会保留，下一次请求时会重新读取会话。如果该会话持续一分钟读取失败，之后客户端会改为获得新的会话Cookie，以免通过登录表单或SSO的登录受到阻碍。注销时无法删除已保存的会话时，该节点此后会拒绝该会话，但其他节点在会话过期之前仍会接受它。节点只在内存中记录它拒绝的会话（最近的1024个），重新启动后即丢失该记录。

未设置 ``FESS_SESSION_STORE`` 时，每个节点只在自己的内存中保存会话，被分配到其他节点的客户端在该节点上处于未登录状态。

节点之间不共享的内容
====================

- 管理界面列表的搜索条件和页码由各节点分别保存，因此被分配到其他节点的客户端无法沿用它们。
- 多个节点同时处理同一会话的请求时，最后一次保存会替换整个会话，其他节点所做的更改会丢失。

删除会话索引时
==============

在节点运行期间删除 ``fess_config.session`` 索引后，下一次保存会重新创建一个没有正确映射的索引。如需删除，请先停止所有节点，删除索引，然后启动节点，启动时会按正确的定义创建索引。所有用户都需要重新登录。
