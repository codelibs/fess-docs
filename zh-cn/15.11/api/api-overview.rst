============
API 概述
============


|Fess| 提供的 API
==================

本文档介绍 |Fess| 提供的 Web API（v2）。
通过使用 API，您可以在现有的 Web 系统或单页应用程序（SPA）等中，将 |Fess| 作为搜索服务器使用。

.. note::

   |Fess| 15.7 中，API 已升级为 **v2** 版本。原有的 ``/api/v1`` JSON 搜索 API
   和聊天 API 已废弃，统一整合至 ``/api/v2``\ 。
   使用 ``/api/v1`` 的客户端请迁移至 ``/api/v2``\ 。

基础 URL
========

|Fess| v2 API 端点的基础 URL 如下：

::

    http://<Server Name>/api/v2/

例如，在本地环境中运行时，URL 如下：

::

    http://localhost:8080/api/v2/

响应信封
========

v2 的所有 JSON 响应均以公共信封结构返回。

::

    {
      "response": {
        "status": 0,
        ...
      }
    }

``response.status`` 表示处理结果，沿用了 v1 的约定。

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: status 的取值

   * - 0
     - 成功
   * - 1
     - 客户端错误
   * - 9
     - 系统错误

表：status 的取值

注意，\ ``response.status >= 1`` 与 HTTP 状态码 ``400`` 以上始终一致。

字段名
------

包括请求体、响应体及 SSE 事件数据在内，所有 JSON 的键均统一使用 ``snake_case``\ 。

错误响应
========

发生错误时，信封中会附加 ``error`` 对象。

::

    {
      "response": {
        "status": 1,
        "error": {
          "code": "invalid_request",
          "message": "..."
        }
      }
    }

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: error 的元素

   * - code
     - 稳定的错误码（\ ``snake_case``\ ）。建议客户端基于此值进行本地化处理。
   * - message
     - 人类可读的错误消息。拒绝搜索参数或标签 API 输入等已有翻译的消息，会以 ``Accept-Language`` 请求头的语言返回（请求中没有 ``Accept-Language`` 请求头时以英文返回）；其他消息（例如 ``internal error`` 、 ``invalid access token`` ）在任何语言下都是相同的英文文本。 ``code`` 和 HTTP 状态码不随语言变化，因此请根据 ``code`` 而不是 ``message`` 的文本进行判断。如需以用户的语言显示所有消息，请由客户端根据 ``code`` 进行本地化。
   * - details
     - 包含附加结构化信息的可选对象（可能省略）。仅部分端点包含此字段。例如，:doc:`api-health` 会在 ``error.details.engine`` 下嵌入搜索引擎集群快照。

表：error 的元素

错误码与 HTTP 状态码
--------------------

``error.code`` 对应的默认 HTTP 状态码如下。

.. tabularcolumns:: |p{5cm}|p{3cm}|p{7cm}|
.. list-table:: 错误码列表

   * - error.code
     - HTTP 状态码
     - 说明
   * - ``invalid_request``
     - 400
     - 请求不合法。
   * - ``auth_required``
     - 401
     - 需要认证，或认证信息不正确。
   * - ``forbidden``
     - 403
     - 操作不被允许（如缺少或过期的 CSRF 令牌等）。
   * - ``password_change_required``
     - 403
     - 该登录会话必须先修改密码（参见 :ref:`api-password-change-required` ）。
   * - ``not_found``
     - 404
     - 找不到资源。
   * - ``method_not_allowed``
     - 405
     - 不允许使用该 HTTP 方法。响应的 ``Allow`` 响应头中会列举支持的方法。
   * - ``not_acceptable``
     - 406
     - 无法接受的请求。这是保留的错误码，目前没有任何端点返回它（不会因 ``Accept`` 请求头的值而拒绝请求）。
   * - ``conflict``
     - 409
     - 发生了资源冲突。
   * - ``payload_too_large``
     - 413
     - 请求体超过大小限制。
   * - ``unsupported_media_type``
     - 415
     - 不支持的 ``Content-Type``\ （大多数端点要求 ``application/json``\ ）。
   * - ``rate_limited``
     - 429
     - 超过了登录、密码更改、聊天等各端点的尝试次数上限。\ ``Retry-After`` 响应头中会指示需要等待的秒数。
   * - ``internal_error``
     - 500
     - 服务器内部发生了错误。
   * - ``service_unavailable``
     - 503
     - 服务暂时不可用。

表：错误码列表

.. note::

   ``method_not_allowed`` 的响应中，会附带列举了支持 HTTP 方法的
   ``Allow`` 响应头。

.. note::

   服务器整体的 HTTP 请求速率限制（ ``rate.limit.enabled=true`` ，参见 :doc:`../config/rate-limiting` ）在 v2 API 之前的阶段应用，因此其响应不是上述的信封格式。
   超过限制的请求会返回 HTTP 429 并附带 ``Retry-After`` 响应头（ ``rate.limit.retry.after.seconds`` ，默认 ``60`` ），响应体如下。

   ::

       {"error":"rate_limit_exceeded","message":"Too many requests. Please retry after 60 seconds.","retry_after":60}

   超过限制的 IP 地址会在 ``rate.limit.block.duration.ms`` 期间被阻止，在此期间的请求（来自 ``rate.limit.blocked.ips`` 中所列 IP 地址的请求也一样）会返回 HTTP 403 和以下响应体。
   该响应不附带 ``Retry-After`` 响应头。

   ::

       {"error":"ip_blocked","message":"Access denied."}

认证与会话
==========

v2 API 采用基于会话的认证方式。
登录通过 ``POST /auth/login`` 完成，成功后将建立会话并颁发 CSRF 令牌。
当前认证状态可通过 ``GET /auth/me`` 查询。详情请参阅 :doc:`api-auth`。

无需登录的搜索等端点可以匿名使用（取决于系统设置中的“需要登录”选项）。

.. _api-password-change-required:

必须修改密码的会话
------------------

当本地用户使用 ``password.invalid.admin.passwords`` 中列出的密码（默认为 ``admin`` ）登录时，在修改密码之前，该会话只能修改密码。通过登录界面（ ``/login/`` ）和 ``POST /auth/login`` 的登录都适用。在此期间，除以下端点外，v2 API 返回 ``403 password_change_required`` 。

- ``/auth/password``
- ``/auth/me`` 、 ``/auth/login`` 、 ``/auth/logout``
- 通行密钥登录（ ``/auth/passkey/login/options`` 、 ``/auth/passkey/login/verify`` ）
- ``/ui/config`` 、 ``/health``

使用 ``POST /auth/password`` 修改密码后即解除限制。修改成功后会话失效，请使用新密码重新登录。LDAP 和 SSO 用户不受影响（使用列表中的密码调用 ``POST /auth/login`` 的 LDAP 用户，只会在响应中得到 ``password_change_required`` ）。将 ``password.invalid.admin.passwords`` 留空即可关闭此检查。

插件提供的 Web API（如 ``/api/v1`` 、 ``/json`` 、 ``/suggest`` 、 ``/mcp`` ）对这样的会话同样返回 ``403 password_change_required`` 。没有会话的请求（例如 Admin API 调用等仅使用访问令牌的请求）不受影响。

认证信息
--------

v2 API 的 OpenAPI 定义（ ``openapi-user.yaml`` ）在每个操作的 ``security`` 条目中列出了该操作接受的认证信息。认证信息有两种：

- ``sessionCookie`` ：由 ``POST /auth/login`` （或通行密钥登录）的响应设置的会话 Cookie ``JSESSIONID`` 。登录后请在每个请求中发送它。登录会更新会话 ID，因此请继续使用登录响应中的 Cookie。该 Cookie 带有 ``HttpOnly`` ；启用 ``tomcat.sessionCookieSecure`` 时会添加 ``Secure`` 属性，``SameSite`` 默认为 ``Lax`` （ ``tomcat.sameSiteCookies`` ）。即使会话保存在搜索引擎中（ ``FESS_SESSION_STORE`` ），其名称也不会改变。名称可以用 ``tomcat.sessionCookieName`` 修改（请参阅 :ref:`session-cookie-name` ）。
- ``accessToken`` ：由管理员创建的访问令牌，以 ``Authorization: Bearer <令牌>`` 的形式发送（也接受仅有 ``Authorization: <令牌>`` 的形式）。只有搜索类操作列出了它：``/search`` 、 ``/documents/all`` 、 ``/documents/export`` 、 ``/documents/{docId}/similar`` 、 ``/suggest-words`` 、 ``/labels`` 和 ``/popular-words`` 。令牌决定这些操作返回哪些文档，并且在“需要登录”启用期间可代替登录。在其他端点（收藏、标签、搜索历史、修改密码、通行密钥、聊天、AI 摘要、点击、缓存）上，它不能代替登录。格式不正确、未注册或已过期的令牌会得到 ``401 auth_required`` 响应。

``security`` 中有空条目的操作，在没有认证信息时也可使用，但这仅在“需要登录”被禁用期间成立。 ``X-Fess-CSRF-Token`` 请求头不是认证信息，而是一个独立的要求（见下文）。

CSRF 令牌
---------

修改状态的请求（\ ``POST`` / ``PUT`` / ``DELETE``\ ）需要携带 ``X-Fess-CSRF-Token`` 请求头。
CSRF 令牌可通过以下方式获取：

- ``POST /auth/login`` 响应中的 ``csrf_token`` 字段
- ``GET /ui/config`` 响应（当 ``csrf_required=true`` 时的 ``csrf_token`` 字段）

令牌会在每次登录、注销或修改密码时轮换。

.. note::

   CSRF 验证在认证 **之前** 执行。因此，既没有有效会话也没有有效 CSRF 令牌的修改状态的请求，会收到 ``403 forbidden``\ ，而非 ``401 auth_required``\ 。
   ``/auth/login`` 因为在登录前令牌不存在，所以不在 CSRF 验证范围之内。

流式响应格式
============

部分端点以流式格式（而非普通 JSON）返回响应。

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: 流式响应格式

   * - 端点
     - Content-Type
     - 说明
   * - ``/chat/stream``
     - ``text/event-stream``
     - Server-Sent Events（SSE）。详情请参阅 :doc:`api-chat`。
   * - ``/search/summary``
     - ``text/event-stream``
     - Server-Sent Events（SSE）。详情请参阅 :doc:`api-summary`。
   * - ``/documents/all``
     - ``application/x-ndjson``
     - NDJSON（每行为 ``{"data":{...}}`` 格式的一条文档。仅当流中途失败时，最后一行为 ``{"error":{...}}``\ ）。详情请参阅 :doc:`api-search`。

表：流式响应格式

API 种类
========

|Fess| 提供以下 v2 API。

.. tabularcolumns:: |p{3cm}|p{4cm}|p{8cm}|
.. list-table::

   * - 种类
     - 主要端点
     - 说明
   * - :doc:`search <api-search>`
     - ``/search`` , ``/documents/all``
     - 用于搜索文档及全量获取（滚动）的 API。
   * - :doc:`label <api-label>`
     - ``/labels``
     - 用于获取已配置标签列表的 API。
   * - :doc:`suggest <api-suggest>`
     - ``/suggest-words``
     - 用于获取建议词的 API。
   * - :doc:`popularword <api-popularword>`
     - ``/popular-words``
     - 用于获取热门词的 API。
   * - :doc:`related <api-related>`
     - ``/related-queries`` , ``/related-content``
     - 用于获取相关查询及相关内容的 API。
   * - :doc:`health <api-health>`
     - ``/health``
     - 用于获取搜索引擎集群状态的 API。
   * - :doc:`auth <api-auth>`
     - ``/auth/login`` , ``/auth/logout`` , ``/auth/me`` , ``/auth/password``
     - 用于认证与会话操作（登录、注销、获取认证状态、修改密码）的 API。
   * - :doc:`ui <api-uiconfig>`
     - ``/ui/config``
     - 用于获取 SPA 所需初始配置（UI 配置）的 API。
   * - :doc:`favorite <api-favorite>`
     - ``/favorites`` , ``/documents/{docId}/favorite``
     - 用于操作收藏文档的 API。
   * - :doc:`click <api-click>`
     - ``/click``
     - 用于记录搜索结果点击的 API。
   * - :doc:`cache <api-cache>`
     - ``/cache/{docId}``
     - 用于获取缓存文档正文的 API。
   * - :doc:`similar <api-similar>`
     - ``/documents/{docId}/similar``
     - 用于获取与某个文档内容相同的文档的 API。
   * - :doc:`summary <api-summary>`
     - ``/search/summary``
     - 用于获取搜索结果的 AI 摘要的 API（实验性）。
   * - :doc:`chat <api-chat>`
     - ``/chat`` , ``/chat/stream``
     - 用于使用 AI 搜索模式（RAG 聊天）功能的 API。

表：API 种类
