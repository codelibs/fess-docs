================================
Microsoft Entra ID SSO配置
================================

概述
====

|Fess| 支持使用Microsoft Entra ID（前Azure AD）进行单点登录（SSO）认证。
通过使用Entra ID认证，您可以将Microsoft 365环境中的用户信息和组信息与 |Fess| 的基于角色的搜索集成。

.. note::
   Entra ID认证的支持由 ``fess-sso-entraid`` 插件提供，该插件不随发行包分发。请从管理
   界面的「系统 > 插件」页面安装，或执行 ``bin/fess-setup install plugin fess-sso-entraid`` 。
   在安装之前，即使设置 ``sso.type=entraid``\ （旧名 ``aad`` 亦同），对 ``/sso/`` 的请求也
   只会重定向回登录页面。

Entra ID认证的工作原理
----------------------

在Entra ID认证中，|Fess| 作为OAuth 2.0/OpenID Connect客户端运行，并与Microsoft Entra ID协作进行认证。

1. 用户访问 |Fess| 的SSO端点（``/sso/``）
2. |Fess| 将请求重定向到Entra ID的授权端点
3. 用户在Entra ID进行认证（Microsoft登录）
4. Entra ID将授权码重定向到 |Fess|
5. |Fess| 使用授权码获取访问令牌
6. 用户登录
7. |Fess| 在后台使用Microsoft Graph API获取用户的组和角色信息，解析完成后应用于基于角色的搜索

.. note::
   |Fess| 15.8 及以后版本会向授权端点请求 ``response_mode=query``\ ，因此步骤4的授权响应以GET方式返回。
   15.7 及之前版本以跨站POST方式返回，而 |Fess| 的默认值 ``tomcat.sameSiteCookies = lax``
   在该情况下不会发送会话Cookie，因此需要将其改为 ``tomcat.sameSiteCookies = none`` 作为规避方法。
   如果您仅出于该原因设置了 ``none``\ ，现在可以恢复为默认值。

有关基于角色的搜索集成，请参阅 :doc:`security-role`。

.. note::
   即使 Entra ID 签发的令牌过期，|Fess| 的登录会话也不会结束。登录会一直持续到用户退出登录、达到会话超时或 Entra ID 拒绝续订令牌为止。SAML 则不同：其会话随 IdP 会话一起结束（参见 :doc:`sso-saml` ）。

   访问令牌即将过期时，|Fess| 会续订令牌。如果 Entra ID 拒绝续订（刷新令牌已被吊销、帐户已被禁用、其密码已被重置、其登录已被阻止，或 Entra ID 出于条件访问、登录频率策略等策略原因要求重新登录），|Fess| 会在下一次请求时结束登录会话。搜索界面、 ``/api/v2`` 和管理界面都是如此，用户需要通过 Entra ID 重新登录。因超时或无法连接端点等其他原因导致续订失败时，会话不会结束。

.. note::
   运行多个节点时，请设置环境变量 ``FESS_SESSION_STORE=opensearch`` 以在节点之间共享HTTP会话；这样在一个节点上发起的登录就可以在另一个节点上完成。启用之前，请将每个节点上的插件更新到15.10：15.9.0的插件不会共享登录状态，返回到另一个节点的用户会保持匿名。未共享会话时，请在负载均衡器上将每个会话固定到一个节点。此外，在处理登录的节点以外的节点上使用的会话，无法在该节点上得知Entra ID拒绝了令牌续订，因此不会在该节点上结束。即使共享会话，也只有在组和角色的成员关系解析完成（或查询失败）之后，用户才会保存到共享会话中；在此之前，其他节点会将该会话视为未登录，因此请仍然在负载均衡器上配置会话亲和性（基于 ``JSESSIONID`` Cookie 的粘性会话）。

   设置了 ``FESS_SESSION_STORE=opensearch`` 时，添加或删除 SSO 插件（ ``fess-sso-saml`` 、 ``fess-sso-oidc`` 、 ``fess-sso-entraid`` ）会改变已存储会话的格式版本。这样一来，所有已存储的会话都会失效，所有用户都必须重新登录。请在所有节点上安装或删除这些插件：这些插件的组合与其他节点不同的节点，无法读取其他节点存储的会话，其他节点也无法读取它的会话。存储、脚本、SPNEGO 等其他插件不会改变该格式。

前提条件
========

在配置Entra ID认证之前，请验证以下前提条件：

- 已安装 |Fess| 15.10或更高版本
- Microsoft Entra ID（Azure AD）租户可用
- |Fess| 可通过HTTPS访问（生产环境必需）
- 您有权在Entra ID中注册应用程序

基本配置
========

启用SSO
-------

要启用Entra ID认证，请在 ``app/WEB-INF/conf/system.properties`` 中添加以下设置：

::

    sso.type=entraid

必需设置
--------

配置从Entra ID获取的信息。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 描述
     - 默认值
   * - ``entraid.tenant``
     - 租户ID（例如：``xxx.onmicrosoft.com``）
     - （必需）
   * - ``entraid.client.id``
     - 应用程序（客户端）ID
     - （必需）
   * - ``entraid.client.secret``
     - 客户端密钥值
     - （必需）
   * - ``entraid.reply.url``
     - 重定向URI（回调URL）
     - 使用请求URL

.. note::
   除了 ``entraid.*`` 前缀外，您还可以使用旧版 ``aad.*`` 前缀以保持向后兼容性。

可选设置
--------

可根据需要添加以下设置。

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 属性
     - 描述
     - 默认值
   * - ``entraid.authority``
     - 认证服务器URL
     - ``https://login.microsoftonline.com/``
   * - ``entraid.state.ttl``
     - State有效期（秒）
     - ``3600``
   * - ``entraid.response.mode``
     - 授权响应的返回方式。可指定 ``query`` 或 ``form_post``\ 。
     - ``query``
   * - ``entraid.default.groups``
     - 默认组（逗号分隔）。会应用于每一个Entra ID用户。
     - （无）
   * - ``entraid.default.roles``
     - 默认角色（逗号分隔）。会应用于每一个Entra ID用户。
     - （无）
   * - ``entraid.permission.fields``
     - 额外用作权限值的组/角色字段（逗号分隔）。组/角色的ID（GUID）始终作为权限使用，此处指定的字段（例如 ``mail``）的值将被追加添加。只能指定值为字符串的字段。Microsoft Graph会将 ``securityEnabled`` 返回为布尔值、将 ``groupTypes`` 返回为数组，二者均无法作为权限值，因此指定这类字段时会被忽略，并在日志中输出指明该字段名的警告。
     - ``mail``
   * - ``entraid.use.ds``
     - 域服务集成。设为 ``true`` 时，对于 ``name@domain`` 格式的权限值，会同时将去除域部分后的本地部分（``name``）也添加为权限。这不仅适用于组和角色，也适用于已登录的用户本人：用户主体名称（UPN）的本地部分会作为用户级权限被添加，但对用户而言，仅限租户的成员帐户（Microsoft Graph中 ``userType`` 为 ``Member``），来宾帐户不会添加。因此设为 ``false`` 时，不仅是组的权限，该用户级权限也不会再被添加。帐户是否为成员，是在登录后与组成员身份一起在后台从Microsoft Graph获取的，使用的是组查询本已需要的 ``User.Read`` 权限。在Microsoft Graph作出响应之前，本地部分尚不会成为权限；完整的用户主体名称和对象ID始终是权限。如果该查询在得到响应之前失败，搜索界面会像组查询失败时一样，提示用户无法完整加载其组和角色权限。
     - ``true``

.. note::

   组/角色的ID（GUID）始终作为权限使用，但只有启用邮件的组才具有 ``mail`` 值。
   Microsoft 365组启用了邮件，因此组名也会注册为权限。
   而 **安全组未启用邮件，保持默认值时只有GUID会成为权限**\ 。
   如果文件系统的访问权限指定的是安全组名称，则权限不匹配，这些文档不会出现在搜索结果中。

   此时请添加所有组都具有的 ``displayName``\ ：

   .. code-block:: properties

      entraid.permission.fields=mail,displayName

   ``displayName`` 不带域限定且不唯一，因此未包含在默认值中。
   例如，如果Entra ID中存在名为 ``Administrators`` 的组，它也会匹配访问权限指定了Windows内置组
   ``Administrators`` 的文档。添加前请确认这些名称不会与访问权限中已使用的名称冲突。

.. note::

   设为 ``entraid.use.ds=true`` 时，组的 ``mail`` 的本地部分也会添加为权限。
   Microsoft 365组的邮件地址在创建组时确定，而默认情况下租户中的任何用户都可以创建这种组，
   因此其本地部分可能与文件系统访问权限中某个无关组的名称一致。
   如果租户中的用户可以创建Microsoft 365组，请检查访问权限中使用的名称，或设置 ``entraid.use.ds=false``
   （上文所述的用户级本地部分也将不再添加）。

.. note::
   使用默认值 ``query`` 时，授权码会包含在回调URL的查询字符串中。
   指定 ``form_post`` 后，授权码不会出现在URL中，因此也不会留在浏览器历史记录以及前端代理或WAF的访问日志中。
   但 ``form_post`` 会使回调成为跨站POST，因此需要 ``tomcat.sameSiteCookies = none``\ 。
   未进行该设置时，会话Cookie不会被发送，登录将失败。
   此外，浏览器仅对同时带有 ``Secure`` 属性的Cookie接受 ``none``\ ，
   因此使用 ``form_post`` 时必须通过HTTPS提供 |Fess| 。
   在普通HTTP下，即使设置了 ``none``\ ，浏览器也根本不会保存会话Cookie，登录同样会失败。
   因此大多数环境应保持默认值。
   指定其他值时，将输出警告并按 ``query`` 处理。

.. warning::

   ``entraid.default.groups`` 和 ``entraid.default.roles`` 是无法按用户区分的单个全局设置。
   |Fess| 会在登录时将它们应用于每一个Entra ID用户，并在之后每次解析时重新应用，
   因此Microsoft Graph的结果绝不会将其收回。尤其不要把 |Fess| 的管理员角色
   （在附带的 ``authentication.admin.roles`` 中为 ``admin``\ ）配置到 ``entraid.default.roles``\ ：
   这会让租户中的所有用户永久获得管理界面的访问权限。

Entra ID侧配置
==============

在Azure Portal中注册应用
------------------------

1. 登录 `Azure Portal <https://portal.azure.com/>`_

2. 选择 **Microsoft Entra ID**

3. 转到 **管理** → **应用注册** → **新注册**

4. 注册应用程序：

   .. list-table::
      :header-rows: 1
      :widths: 30 70

      * - 设置
        - 值
      * - 名称
        - 任意名称（例如：|Fess| SSO）
      * - 支持的帐户类型
        - "仅此组织目录中的帐户"
      * - 平台
        - Web
      * - 重定向URI
        - ``https://<Fess主机>/sso/``

5. 点击 **注册**

创建客户端密钥
--------------

1. 在应用详情页面，点击 **证书和密码**

2. 点击 **新客户端密钥**

3. 设置描述和过期时间，然后点击 **添加**

4. 复制并保存生成的 **值**\ （此值不会再次显示）

.. warning::
   客户端密钥值仅在创建后立即显示。
   请务必在离开页面之前记录它。

配置API权限
-----------

1. 点击左侧菜单中的 **API权限**

2. 点击 **添加权限**

3. 选择 **Microsoft Graph**

4. 选择 **委托的权限**

5. 添加以下权限：

   - ``User.Read`` - 获取已登录用户的组成员关系（``/me/memberOf``）所需。创建应用注册时默认授予
   - ``GroupMember.Read.All`` - 读取组名等组属性以及解析嵌套组所需

6. 点击 **添加权限**

7. 点击 **为<租户名称>授予管理员同意**

.. note::
   管理员同意需要租户管理员权限。

.. note::
   也可以授予 ``Group.Read.All`` 或 ``Directory.Read.All`` 来代替 ``GroupMember.Read.All``\ ，
   组属性的获取与嵌套组的解析同样可以正常工作。但 ``/me/memberOf`` 无法通过 ``Group.Read.All``
   授权，因此无论采用哪种方式都需要 ``User.Read``\ 。

.. note::
   上述权限不包含目录角色的 ``displayName``\ ，Microsoft Graph 会将其返回为 null。
   因此，即使在 ``entraid.permission.fields`` 中指定 ``displayName``\ ，
   目录角色也只有角色的 ID（GUID）会成为权限。
   若要将角色名称用作权限值，请同时授予 ``RoleManagement.Read.Directory``\ （或 ``Directory.Read.All``\ ）。

.. note::
   |Fess| 在获取令牌时会请求 ``https://graph.microsoft.com/.default`` 作用域。
   15.8 及以后版本还会向授权端点发送 ``openid profile offline_access https://graph.microsoft.com/.default``\ ，以便针对同一组权限请求同意。
   这意味着将使用在应用注册中配置并已授予同意的所有访问权限。
   因此，若要获取组信息，必须将上述权限添加到应用注册中，并授予管理员同意。

需要获取的信息
--------------

以下信息用于\ |Fess|\ 配置：

- **应用程序（客户端）ID**：在概述页面上，显示为"应用程序(客户端) ID"
- **租户ID**：在概述页面上，显示为"目录(租户) ID"或 ``xxx.onmicrosoft.com`` 格式
- **客户端密钥值**：在证书和密码中创建的值

组和角色映射
============

通过Entra ID认证，|Fess| 使用Microsoft Graph API自动获取用户所属的组和角色。
获取的组ID和组名可用于 |Fess| 的基于角色的搜索。

嵌套组
------

|Fess| 不仅获取用户直接所属的组，还会获取这些组所属的父组（嵌套组）。
直接所属关系的查找与父组的查找都在登录后的同一个后台任务中执行，因此登录本身不会被Microsoft Graph拖慢。
父组的查找使用Microsoft Graph的 ``getMemberGroups`` 操作，该操作以传递方式解析：每个直接所属的组只需调用一次，即可返回其上层的所有父组，无论嵌套有多深。获取结果将被缓存一段时间。该后台任务完成后，用户的权限将被重新计算。

默认组设置
----------

要为所有Entra ID用户分配通用组：

::

    entraid.default.groups=authenticated_users,entra_users

配置示例
========

最小配置（用于测试）
--------------------

以下是在测试环境中进行验证的最小配置示例。

::

    # 启用SSO
    sso.type=entraid

    # Entra ID设置
    entraid.tenant=yourcompany.onmicrosoft.com
    entraid.client.id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    entraid.client.secret=your-client-secret-value
    entraid.reply.url=http://localhost:8080/sso/

推荐配置（用于生产）
--------------------

以下是生产环境的推荐配置示例。

::

    # 启用SSO
    sso.type=entraid

    # Entra ID设置
    entraid.tenant=yourcompany.onmicrosoft.com
    entraid.client.id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    entraid.client.secret=your-client-secret-value
    entraid.reply.url=https://fess.example.com/sso/

    # 默认组（可选）
    entraid.default.groups=authenticated_users

旧版配置（向后兼容）
--------------------

为了与以前的版本兼容，也可以使用 ``aad.*`` 前缀。
当各 ``entraid.*`` 属性未设置时，将使用对应 ``aad.*`` 属性的值。此外，``sso.type=aad`` 与 ``sso.type=entraid`` 的处理方式相同。

::

    # 启用SSO（也可使用 sso.type=aad）
    sso.type=entraid

    # 旧版配置键
    aad.tenant=yourcompany.onmicrosoft.com
    aad.client.id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    aad.client.secret=your-client-secret-value
    aad.reply.url=https://fess.example.com/sso/

故障排除
========

常见问题和解决方案
------------------

认证后无法返回\ |Fess|
~~~~~~~~~~~~~~~~~~~~~~

- 验证Azure Portal应用注册中的重定向URI是否正确配置
- 确保 ``entraid.reply.url`` 的值与Azure Portal配置完全匹配
- 验证协议（HTTP/HTTPS）是否匹配
- 验证重定向URI是否以 ``/`` 结尾
- 如果将 ``entraid.response.mode`` 设置为 ``form_post``\ ，请同时确认已配置
  ``tomcat.sameSiteCookies = none``\ ，并且 |Fess| 通过 HTTPS 提供服务。使用默认值 ``lax`` 时，
  浏览器不会在回调的跨站 POST 中发送会话 Cookie；设置为 ``none`` 但仍使用普通 HTTP 时，
  由于 ``none`` 要求 ``Secure`` 属性，浏览器根本不会保存该 Cookie。
  两种情况下登录都会当场失败一次，浏览器返回登录页面并显示“SSO登录处理失败。”，
  日志中会输出 ``Failed to process SSO login: could not validate state`` 警告

发生认证错误
~~~~~~~~~~~~

- 验证租户ID、客户端ID和客户端密钥是否正确配置
- 检查客户端密钥是否已过期
- 验证是否已为API权限授予管理员同意

无法获取组信息
~~~~~~~~~~~~~~

- 验证是否已授予 ``User.Read`` 和 ``GroupMember.Read.All`` 权限
  （``GroupMember.Read.All`` 可以用 ``Group.Read.All`` 或 ``Directory.Read.All`` 代替，
  但 ``/me/memberOf`` 仍然需要 ``User.Read``\ ）
- 验证是否已授予管理员同意
- 检查用户是否在Entra ID中属于组
- 如果无法解析嵌套的父组，日志中会输出 ``Not allowed to read the parent groups of ...`` 警告。
  此时请授予 ``GroupMember.Read.All``
- |Fess| 会在登录完成后于后台解析用户所属的组和角色，因此登录本身不会等待Microsoft Graph的响应。
  在解析完成之前，用户拥有的仅有其自身的用户级权限，以及在 ``entraid.default.groups`` 和
  ``entraid.default.roles`` 中配置的组和角色。若两者都未配置（即附带的默认值），
  这段时间内的搜索将一条文档都搜不到：\ ``role.search.default.permissions`` 出厂时为空，
  而按附带的 ``role.search.default.display.permissions`` 创建的爬取配置会授予 ``{role}guest``\ ，
  已登录用户并不持有该角色。这段时间为最多约1秒的调度延迟，加上Microsoft Graph调用本身
  （直接所属查询1次，再为每个直接所属的组各1次以遍历嵌套组，依次串行执行，且缓存为空时），
  因此会随用户所属组的数量增加而变长。在此期间，搜索界面会提示用户组和角色权限仍在加载中，
  并请其稍后重新搜索
- 如果解析未能完全成功，搜索界面会提示用户无法完整加载其组和角色权限，请其注销后重新登录，
  并在问题反复出现时联系管理员。「完全」是特意的措辞：只有直接所属查询和嵌套组遍历都成功，
  解析才算成功，因此已取得直接所属的组、但未能取得父组的用户也会看到该提示。此外，如果无法确定该帐户是租户成员还是来宾，也会显示该提示。
  但有一个例外，即上一条所描述的情况：当因未授予 ``GroupMember.Read.All`` 而导致
  Microsoft Graph以 ``Authorization_RequestDenied`` 拒绝嵌套组查询时，\ |Fess| 不会将其视为失败，
  而是视为「该组没有父组」的回答。此时即使缺少父组的权限，解析也会被视为成功，\ **不会显示该提示**\ 。
  唯一的线索是日志中输出的 ``Not allowed to read the parent groups of ...`` 警告，
  因此在使用嵌套组时，请确认是否出现了该警告。
  部分解析失败最常见的原因是限流：Microsoft Graph只要返回一次HTTP 429或503，\ |Fess| 就会按
  ``Retry-After`` 标头要求的时间（无可用值时为60秒，最长60分钟）退避，在此期间即使直接所属查询仍能成功，
  整个 |Fess| 实例也会跳过嵌套组查询。但失败并不一定就是最终结果：
  每次刷新访问令牌时都会重新解析，之后一旦成功，提示即会消失，缺少的权限也会恢复。
  先注销再重新登录即可立即重试——在保持登录状态下打开SSO登录URL，只会重定向回搜索界面

调试设置
--------

要调查问题，您可以通过调整 |Fess| 的日志级别来输出详细的Entra ID相关日志。

在 ``app/WEB-INF/classes/log4j2.xml`` 中，您可以添加以下日志记录器来更改日志级别：

::

    <Logger name="org.codelibs.fess.sso.entraid" level="DEBUG"/>

参考
====

- :doc:`security-role` - 基于角色的搜索配置
- :doc:`sso-saml` - SAML认证SSO配置
- :doc:`sso-oidc` - OpenID Connect认证SSO配置
