====
通用
====

概述
====

在此管理界面，可以管理 |Fess| 的配置。
可以在不重启 |Fess| 的情况下更改各种 |Fess| 配置。
各项设置分为多个选项卡（系统、爬虫、日志记录、建议、LDAP、OpenID Connect、SAML、SPNEGO、Entra ID、显示通知、通知和存储）。各选项卡的内容将通过表单底部的[更新]按钮一并保存。

配置内容
========

系统
------

|image0|

JSON响应
::::::::::::

指定是否启用 JSON API。

需要登录
:::::::::::

指定搜索功能是否需要登录。

显示登录链接
::::::::::::::

设置是否在搜索界面显示登录页面的链接。

折叠重复结果
::::::::::::::

设置按什么折叠搜索结果。折叠后，每个分组只返回一条搜索结果。

* ``无``：不折叠搜索结果。
* ``相似内容``：将内容相似（几乎重复）的文档折叠为一条。
* ``相同主机``：将同一主机的文档折叠为一条。

设置值（ ``result.collapsed`` ）和管理 API 分别用 ``none`` 、 ``minhash`` 、 ``host`` 表示。以前的开/关值中，``true`` 和 ``on`` 视为 ``minhash`` ，``false`` 视为 ``none`` 。

当 ``search_engine.type`` 为 ``vanilla`` 或 ``aws`` 时，无法选择“相似内容”，已保存的 ``minhash`` 视为 ``none`` 。“相同主机”不需要插件，因此可以选择（请参阅 :doc:`../config/search-engine-type` ）。

按“相同主机”折叠时，搜索结果的数量和页数统计的是主机的数量，而不是文档的数量。

显示缩略图
:::::::::::

设置是否启用缩略图显示。

系统属性
::::::::

配置 |Fess| 的系统属性。
以 ``key=value`` 格式指定，每行一个。

Google Analytics 4 衡量 ID
::::::::::::::::::::::::::

指定 Google Analytics 4 的衡量 ID（ ``G-XXXXXXXXXX`` ）。
设置了 ID 期间，搜索界面会加载 Google 代码，并将搜索词和所点击文档的 ID 发送给 Google。
如不发送任何数据，请将此项和 Google Tag Manager 容器 ID 都留空。

Google Tag Manager 容器 ID
::::::::::::::::::::::::::

指定 Google Tag Manager 的容器 ID（ ``GTM-XXXXXXX`` ）。
与 Google Analytics 4 衡量 ID 相同，设置了 ID 期间，搜索界面会加载 Google 代码。

默认标签值
:::::::::::::::

描述默认添加到搜索条件的标签值。
按角色或组指定时，请加上 role: 或 group: 前缀，如“role:admin=label1”。

默认排序值
:::::::::::::::

描述默认添加到搜索条件的排序值。
按角色或组指定时，请加上 role: 或 group: 前缀，如“role:admin=content_length.desc”。

虚拟主机
::::::::

设置虚拟主机。
详情请参考 :doc:`配置指南的虚拟主机 <../config/security-virtual-host>`。

热门词响应
:::::::::::::::::

指定是否启用热门词 API。

CSV文件编码
::::::::::::::::::

指定下载 CSV 文件的编码。

添加搜索参数
:::::::::::::::::

在搜索结果显示中传递参数时启用。

搜索文件代理
::::::::::::

指定是否启用搜索结果的文件代理。

使用浏览器区域设置
::::::::::::::::::

启用后，当请求中没有 ``lang`` 参数时，搜索还会检索与浏览器语言对应的语言字段（如 ``title_ja`` ）。默认启用。
禁用后，此类搜索不会检索任何语言字段。该选项不影响搜索建议。
如果设置了 ``query.default.languages`` ，则以该设置为准（参见 :doc:`../config/search-advanced` ）。

SSO 类型
::::::::

指定单点登录（Single Sign-On）类型。

- **None**: 不使用SSO
- **OpenID Connect**: 使用OpenID Connect（需要 ``fess-sso-oidc`` 插件）
- **SAML**: 使用SAML（需要 ``fess-sso-saml`` 插件）
- **SPNEGO**: 使用SPNEGO（需要 ``fess-sso-spnego`` 插件）
- **Entra ID**: 使用Microsoft Entra ID（需要 ``fess-sso-entraid`` 插件）

主题设置
::::::::

指定传递给主题的设置，每行一个 ``key=value``。 |Fess| 不解释其内容，键及其含义由所使用的主题决定（参见 :ref:`theme-settings` ）。设置通过搜索界面的 API（ ``GET /api/v2/ui/config`` 的 ``theme_settings`` ）传递给主题。

- 键以字母或数字开头，由字母、数字、下划线、点和连字符组成，最多 64 个字符。不能使用 ``__proto__`` 、 ``constructor`` 和 ``prototype`` 。
- 值最多 1000 个字符，不能包含控制字符。
- 最多可保存 100 项设置。同一个键出现在多行时，以后面的行为准。
- 存在不符合上述规则的行或设置超过 100 项时，保存会出错。留空保存将删除这些设置。
- 保存后的内容无需重启 |Fess| 即可生效。

.. warning::

   这些值对搜索界面的所有用户可见。请勿输入密码等机密信息。启用“需要登录”时，不会向未登录的用户传递任何内容。

爬虫
--------

|image1|

检查上次修改时间
::::::::::::::::

执行差分爬取时启用。

对于 HTTP/HTTPS 的 URL，当无法通过 HEAD 响应的 ``Last-Modified`` 判断时（索引中没有最后修改时间、HEAD 响应中没有 ``Last-Modified``\ 、或 HEAD 返回 200/404/410 以外的状态），会在 GET 中附加 ``If-None-Match`` （索引中保存的 ``ETag`` ）或 ``If-Modified-Since``\ ，进行条件 GET。服务器返回 ``304 Not Modified`` 的页面与未更新的页面一样，不会被重新获取。修改设置后等需要重新获取全部内容时，请禁用此设置后再爬取。

对于索引中有文档的 HTTP/HTTPS 页面，如果 HEAD 或 GET 返回 ``404`` 或 ``410``\ ，该文档会从索引中删除，且该 URL 不会被记录为失败 URL。索引中没有文档的 URL 返回 ``404`` 或 ``410`` 时，仍会被记录为失败 URL。禁用此设置时，即使返回 ``404`` 或 ``410``\ ，文档也不会被删除。

HEAD 响应的 ``Last-Modified`` 小于等于索引中记录的最后修改时间的页面，会被判断为未更新，不会被重新获取。如果服务器曾经返回过比实际更新时间更新的 ``Last-Modified`` （例如响应的时刻），该值会被记录到索引中，此后 ``Last-Modified`` 仍小于等于该值的更新将无法被检测到。被判断为未更新的文档，在每次爬取时有效期都会被延长。因此，在持续爬取期间，即使“删除以前的文档”所决定的期限已到，也不会被重新获取。若要使其生效，请先将对应文档从索引中删除后再爬取，或者禁用此设置后再爬取。

同时爬虫设置
::::::::::::::

指定同时执行的爬取配置数。

用户代理（User Agent）
::::::::::::::::::::::

指定爬虫使用的用户代理名称。

删除以前的文档
::::::::::::::::::

以天数指定文档的有效期。通过爬取注册或更新的文档，会将爬取开始时刻起经过该天数后设为过期时间，在下一次爬取中再次发现的文档，其过期时间会被延长。已过期的文档由调度器的 Doc Purger 作业（默认每分钟运行一次）从索引中删除。

默认值为 ``3`` ，可指定的值为 ``-1`` 到 ``1000`` 。指定 ``-1`` 时，之后的爬取中注册或更新的文档不会设置过期时间（已设置的过期时间不会被延长）。

要忽略的错误类型
::::::::::::::::

超过阈值的失败 URL 将被排除在爬取对象之外，但此处指定的异常名称等即使超过阈值也会作为爬取对象。

失败次数阈值
::::::::::::

如果爬取对象的文档被记录为失败 URL 的次数至少达到此处指定的次数，则在下次爬取时将被排除。

日志记录
--------

|image2|

搜索日志
::::::::

指定是否启用搜索日志记录。

用户日志
::::::::

指定是否启用用户日志记录。

收藏日志
:::::::::::

指定是否启用收藏日志记录。

删除以前的搜索日志
::::::::::::::::::

删除指定天数之前的搜索日志。默认值为 ``-1``\ ，为 ``-1`` 时不会删除日志，而是一直保留。
点击日志、收藏日志和聊天日志也按此天数删除。

删除以前的作业日志
::::::::::::::::::

删除指定天数之前的作业日志。默认值为 ``-1``\ ，为 ``-1`` 时不会删除。

删除以前的用户日志
::::::::::::::::::

删除指定天数之前的用户日志。默认值为 ``-1``\ ，为 ``-1`` 时不会删除。

要删除日志的机器人名称
::::::::::::::::::::::

指定要从搜索日志中排除的机器人名称。

日志级别
::::::::

指定 fess.log 的日志级别。

建议
--------

|image3|

按搜索词建议
::::::::::::::

指定是否从搜索日志生成建议候选。

按文档建议
::::::::::::::::::

指定是否从已索引的文档生成建议候选。

删除以前的建议信息
::::::::::::::::::::

删除指定天数之前的建议数据。

LDAP
----

|image4|

LDAP URL
::::::::

指定 LDAP 服务器的 URL。

基本DN
:::::::

指定登录搜索界面的基本识别名。

绑定DN
:::::::

指定管理员的绑定DN。

密码
::::::::

指定绑定DN的密码。

用户DN
:::::::

指定用户的识别名。

帐户过滤器
:::::::::::::::

指定用户的 Common Name 或 uid 等。

组过滤器
::::::::::::::

指定要获取的组的过滤条件。

memberOf属性
::::::::::::

指定 LDAP 服务器可用的 memberOf 属性名。
对于 Active Directory，为 memberOf。
对于其他 LDAP 服务器，也可能是 isMemberOf。

安全认证（Security Authentication）
:::::::::::::::::::::::::::::::::::

指定 LDAP 的安全认证方式（例如：simple）。

初始上下文工厂（Initial Context Factory）
:::::::::::::::::::::::::::::::::::::::::

指定 LDAP 的初始上下文工厂类（例如：com.sun.jndi.ldap.LdapCtxFactory）。

OpenID Connect
--------------

|image5|

客户端ID
::::::::

指定 OpenID Connect 提供商的客户端 ID。

客户端密码
::::::::::

指定 OpenID Connect 提供商的客户端密码。

授权服务器URL
:::::::::::::

指定 OpenID Connect 的授权服务器 URL。

令牌服务器URL
:::::::::::::

指定 OpenID Connect 的令牌服务器 URL。

重定向URL
:::::::::

指定 OpenID Connect 的重定向 URL。

范围
::::

指定 OpenID Connect 的范围。

基本URL
:::::::

指定 OpenID Connect 的基本 URL。

默认组
::::::

指定 OpenID Connect 认证时分配给用户的默认组。

默认角色
::::::::

指定 OpenID Connect 认证时分配给用户的默认角色。

SAML
----

|image6|

IdP实体ID
:::::::::

指定 IdP（Identity Provider）的实体 ID。

IdP SSO URL
:::::::::::

指定 IdP 的单点登录服务 URL。

IdP SLO URL
:::::::::::

指定 IdP 的单点注销服务 URL。

IdP X.509证书
:::::::::::::

指定用于 IdP 的 SAML 断言签名验证的 X.509 公钥证书。
仅指定 Base64 编码的内容，不含 ``-----BEGIN CERTIFICATE-----`` 和 ``-----END CERTIFICATE-----`` 行。

SP基本URL
:::::::::

指定 SAML Service Provider 的基本 URL。

SP实体ID
::::::::

指定 SP（Service Provider）的实体 ID。
设置 ``SP基本URL`` 时自动配置。

SP ACS URL
::::::::::

指定接收 SAML 断言的 Assertion Consumer Service（ACS）URL。
设置 ``SP基本URL`` 时自动配置。

SP SLO URL
::::::::::

指定 SP 的单点注销服务 URL。
设置 ``SP基本URL`` 时自动配置。

SP NameID格式
:::::::::::::

指定 SAML 断言中使用的 NameID 格式。

组属性名称
::::::::::

指定从 SAML 响应中获取组的属性名。

角色属性名称
::::::::::::

指定从 SAML 响应中获取角色的属性名。

默认组
::::::

指定 SAML 认证时分配给用户的默认组。

默认角色
::::::::

指定 SAML 认证时分配给用户的默认角色。

SPNEGO
------

|image7|

.. note::
   SPNEGO 相关设置在底层库中以进程级别共享，因此更改这些设置后需要重启 |Fess| 才能生效。

Krb5配置
::::::::

指定 Kerberos 5 配置文件的路径。

登录配置
::::::::

指定 JAAS（Java Authentication and Authorization Service）登录配置文件的路径。

登录客户端模块
::::::::::::::

指定 JAAS 的客户端登录模块名称。

登录服务器模块
::::::::::::::

指定 JAAS 的服务器登录模块名称。

预认证用户名
::::::::::::

指定 SPNEGO 预认证使用的用户名。
将用户名和密码留空时，将使用基于 keytab 的服务器登录。

预认证密码
::::::::::

指定 SPNEGO 预认证使用的密码。

允许Basic认证
:::::::::::::

指定是否允许 Basic 认证回退。

允许不安全的Basic认证
:::::::::::::::::::::

指定是否允许在非安全（HTTP）连接上使用 Basic 认证。
为防止凭据以明文形式发送，默认情况下此项处于禁用状态（HTTPS 连接仍会提供 Basic 认证）。

NTLM 提示（Prompt NTLM）
::::::::::::::::::::::::

指定是否启用 NTLM 提示。

允许本地主机
::::::::::::

指定是否允许从本地主机访问。
出于安全考虑，默认情况下此项处于禁用状态，因为启用后，来自同一主机的请求将在不进行 Kerberos 验证的情况下以服务器操作系统用户身份进行认证。

允许委派
::::::::

指定是否允许 Kerberos 委托。

允许的领域
::::::::::

指定除服务器领域之外允许使用的 Kerberos 领域，多个领域以逗号分隔。
详情请参阅 :doc:`../config/sso-spnego`。

日志记录器级别
::::::::::::::

以 0 到 7 之间的数值指定 SPNEGO 认证的日志输出级别。
如果留空或指定非数值，则会自动判定日志级别。

Entra ID
--------

|image8|

租户 (ID或域)
::::::::::::::

指定 Microsoft Entra ID 的租户 ID 或域。

认证机构（Authority）
:::::::::::::::::::::

指定 Microsoft Entra ID 的认证机构 URL。

客户端ID
::::::::

指定 Microsoft Entra ID 的应用程序（客户端）ID。

客户端密码
::::::::::

指定 Microsoft Entra ID 的客户端密码。

回复URL
:::::::

指定 Microsoft Entra ID 的回复（重定向）URL。

响应模式
::::::::

指定授权响应的返回方式：``query`` 或 ``form_post`` 。默认值为 ``query`` 。
关于 ``form_post`` 可用的条件，请参阅 :doc:`../config/sso-entraid`。

状态 TTL（State TTL）
:::::::::::::::::::::

指定认证状态的有效期（TTL）。

权限字段
::::::::

指定从 Entra ID 获取权限信息的字段。

默认组
::::::

指定 Entra ID 认证时分配给用户的默认组。

默认角色
::::::::

指定 Entra ID 认证时分配给用户的默认角色。

使用域服务
::::::::::

指定是否使用 Entra ID 域服务。

显示通知
---------

|image9|

.. note::

   通知中可以使用 HTML。搜索主题显示通知时，只会保留允许列表中的标签和属性：``<script>`` 元素和 ``<style>`` 元素、``<iframe>``、``onclick`` 等事件处理程序属性以及 ``javascript:`` 链接会被移除，不在列表中的其他标签（例如 ``<form>``）只会去掉标记而保留文本。由于该 HTML 会显示给页面的所有访问者，请仅允许受信任的管理员编辑这些项目。

.. note::

   登录页面的通知显示在主题的登录对话框中，并经过同样的过滤。管理控制台内置的登录页面（``/login/``）不显示该通知。

登录页面
:::::::::::

描述在登录界面显示的消息。

搜索首页
::::::::::::

描述在搜索首页界面显示的消息。

高级搜索页面
::::::::::::

描述在高级搜索界面显示的消息。

通知
----

|image10|

通知邮件
::::::::

指定爬取完成时通知的邮箱地址。
可以用逗号分隔指定多个地址。使用此功能需要邮件服务器。
单击输入框旁边的“发送测试邮件”按钮，会向指定的地址发送测试邮件。发送测试邮件时，这些地址也会被保存。

通知邮件中的 ``Status`` 表示爬取处理或索引注册是否因异常而失败。个别URL未能获取不会反映在 ``Status`` 中（即使所有URL的获取都失败，也是 ``ok`` ），而是记录在失败URL中。获取失败请在管理界面的 [配置信息 > 失败URL] 中确认。

Slack Webhook 地址（Slack Webhook URLs）
::::::::::::::::::::::::::::::::::::::::

指定用于 Slack 通知的 Webhook URL。

Google Chat Webhook 地址（Google Chat Webhook URLs）
::::::::::::::::::::::::::::::::::::::::::::::::::::

指定用于 Google Chat 通知的 Webhook URL。

日志通知
::::::::

指定是否启用日志通知功能，该功能会自动捕获 ERROR 和 WARN 级别的日志事件并发送通知。
详情请参阅 :doc:`日志通知配置 <../config/admin-log-notification>` 。

日志通知级别
::::::::::::

指定日志通知的日志级别。
所选级别及以上的日志事件将被通知。

- **ERROR**: 仅通知错误（默认）
- **WARN**: 通知警告及以上
- **INFO**: 通知信息及以上
- **DEBUG**: 通知调试及以上
- **TRACE**: 通知所有日志

存储
--------

|image11|

配置各项后，左侧菜单将显示[系统 > 存储]菜单。
有关文件管理，请参考 :doc:`存储 <../admin/storage-guide>`。

类型
::::

指定存储类型。
选择“自动”时，将根据端点自动判断存储类型。

- **自动**: 根据端点自动判断
- **S3**: Amazon S3（需要 ``fess-storage-s3`` 插件）
- **GCS**: Google Cloud Storage（需要 ``fess-storage-gcs`` 插件）

存储桶
::::::

指定要管理的存储桶名称。

端点
:::::::::::

指定存储服务器的端点 URL。

- S3：为空时使用 AWS 默认端点
- GCS：为空时使用 Google Cloud 默认端点
- S3 兼容存储（如 shelfgate）：存储服务器的端点 URL

访问密钥
::::::::::

指定 S3 或 S3 兼容存储的访问密钥。

密钥
:::::::::::::

指定 S3 或 S3 兼容存储的密钥。

区域
::::

指定 S3 的区域（例如：ap-northeast-1）。

项目ID
::::::

指定 GCS 的 Google Cloud 项目 ID。

凭证路径
::::::::

指定 GCS 用服务账户凭证 JSON 文件的路径。

LLM
---

仅当 ``rag.chat.enabled`` 或 ``rag.summary.enabled`` 为 ``true`` 且已安装 LLM 插件时才会显示。
此处选择的 LLM 由 AI 搜索模式和 AI 摘要（请参阅 :ref:`rag-summary` ）使用。

LLM提供商
:::::::::

指定要使用的 LLM 提供商（ ``rag.llm.name`` ）。

日志级别
::::::::

选择 LLM 相关包的日志级别（OFF、ERROR、WARN、INFO、DEBUG、TRACE）。

AI搜索
------

仅当 ``rag.chat.enabled`` 为 ``true`` 且已安装 LLM 插件时才会显示。
有关 AI 搜索模式，请参阅 :doc:`../config/rag-chat` 。

聊天权限
::::::::

以逗号分隔指定允许使用聊天的权限，写法与爬取配置的权限相同。
如需允许匿名用户，请包含访客角色。留空则允许所有用户使用。
通过访问令牌的参数名称（ :doc:`accesstoken-guide` ）在请求中指定的权限也会用于此判定。

聊天标签
::::::::

以逗号分隔指定聊天可从中搜索文档的标签值。
留空则使用用户可查看的所有文档。

示例
====

LDAP配置示例
------------

.. tabularcolumns:: |p{4cm}|p{4cm}|p{4cm}|
.. list-table:: LDAP/Active Directory 的配置
   :header-rows: 1

   * - 名称
     - 值 (LDAP)
     - 值 (Active Directory)
   * - LDAP URL
     - ldap://SERVERNAME:389
     - ldap://SERVERNAME:389
   * - 基本DN
     - dc=fess,dc=codelibs,dc=org
     - dc=fess,dc=codelibs,dc=org
   * - 绑定DN
     - cn=Directory Manager
     - manager@fess.codelibs.org
   * - 用户DN
     - uid=%s,ou=People,dc=fess,dc=codelibs,dc=org
     - %s@fess.codelibs.org
   * - 帐户过滤器
     - cn=%s 或 uid=%s
     - (&(objectClass=user)(sAMAccountName=%s))
   * - 组过滤器
     -
     - (member:1.2.840.113556.1.4.1941:=%s)
   * - memberOf
     - isMemberOf
     - memberOf


.. |image0| image:: ../../../resources/images/zh-cn/15.11/admin/general-1.png
.. |image1| image:: ../../../resources/images/zh-cn/15.11/admin/general-2.png
.. |image2| image:: ../../../resources/images/zh-cn/15.11/admin/general-3.png
.. |image3| image:: ../../../resources/images/zh-cn/15.11/admin/general-4.png
.. |image4| image:: ../../../resources/images/zh-cn/15.11/admin/general-5.png
.. |image5| image:: ../../../resources/images/zh-cn/15.11/admin/general-6.png
.. |image6| image:: ../../../resources/images/zh-cn/15.11/admin/general-7.png
.. |image7| image:: ../../../resources/images/zh-cn/15.11/admin/general-8.png
.. |image8| image:: ../../../resources/images/zh-cn/15.11/admin/general-9.png
.. |image9| image:: ../../../resources/images/zh-cn/15.11/admin/general-10.png
.. |image10| image:: ../../../resources/images/zh-cn/15.11/admin/general-11.png
.. |image11| image:: ../../../resources/images/zh-cn/15.11/admin/general-12.png
.. pdf            :height: 940 px