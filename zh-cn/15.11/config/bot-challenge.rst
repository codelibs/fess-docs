==============
机器人挑战配置
==============

.. note::

   机器人挑战是 :doc:`实验性功能 <experimental-features>`。默认禁用，今后可能进行不兼容的变更或被删除。

概述
====

机器人挑战是一项要求执行搜索的请求携带“通行证（Cookie）”的功能。对于没有通行证的客户端，会返回一个让浏览器解决小型计算（proof-of-work）的页面，只向解决成功的客户端签发通行证。用于减轻爬虫程序对搜索页面和搜索 API 的大量访问所带来的负载。

工作原理
========

1. 没有通行证的客户端访问目标路径（默认为搜索页面、聊天页面、搜索 API、聊天 API）时，返回 HTTP 403。对页面的访问返回挑战页面，对 API 的访问返回 JSON（ ``{"error":"challenge_required",...}`` ）。
2. 挑战页面的脚本解决 SHA-256 的 proof-of-work，并将解答与浏览器的 ``navigator.webdriver`` 的值一起发送到 |Fess| 。
3. |Fess| 验证解答，并拒绝 ``webdriver`` 为 ``true`` 的客户端，以及 User-Agent 或 ``Sec-CH-UA`` 中包含 ``HeadlessChrome`` 的客户端。
4. 对通过的客户端，签发带签名的通行证 Cookie（ ``fess_bot_pass`` ，HttpOnly，SameSite=Lax）。页面会自动重新加载，并显示搜索结果。
5. 在通行证的有效期内，无需挑战即可搜索。

通行证和挑战是包含有效期的、带 HMAC 签名的字符串，并与 User-Agent 绑定（不与 IP 地址绑定）。 |Fess| 不保存它们。

配置
====

在 ``app/WEB-INF/classes/fess_config.properties`` 中进行设置。

::

    # 启用机器人挑战（默认：false）
    bot.challenge.enabled=true

    # 用于签名的密钥。多个节点时，所有节点设置相同的值
    bot.challenge.secret=<随机字符串>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - 设置
     - 默认值
     - 说明
   * - ``bot.challenge.enabled``
     - ``false``
     - 启用机器人挑战。
   * - ``bot.challenge.secret``
     - （空）
     - 通行证和挑战的签名密钥。为空时，每个进程生成随机密钥。
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - 通行证的有效期（秒）。
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - proof-of-work 的哈希值必须具有的前导零比特数。每增加 1，平均计算量翻倍。设为 0 时不进行 proof-of-work，仅确认浏览器的自我申报。
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - 要求通行证的路径（不含上下文路径）。指定的路径及其下级（ ``/search`` 则包括 ``/search/...`` ）均在适用范围内。健康检查（ ``/api/v1/health`` 、 ``/api/v2/health`` ）不在适用范围内。
   * - ``bot.challenge.exempt.ips``
     - （空）
     - 免除挑战的客户端 IP。指定监控用 IP 等。在不发送 ``X-Forwarded-For`` 的反向代理之后，所有客户端都显示为代理的 IP，因此请不要指定 ``127.0.0.1``。
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - 免除挑战的 User-Agent 的子字符串（不区分大小写）。

更改设置后，请重启 |Fess| 。

免除
====

以下请求不要求通行证。

- 来自 ``bot.challenge.exempt.ips`` 所含 IP 地址的请求
- User-Agent 包含 ``bot.challenge.exempt.user.agents`` 中任一项的请求
- 对 API 的请求中，持有已注册且在有效期内的访问令牌的请求（请参阅 :doc:`../admin/accesstoken-guide` ）

如果监控使用 ``/json?type=ping`` ，请将监控端的 IP 地址指定到 ``bot.challenge.exempt.ips`` ，或附带访问令牌。健康检查（ ``/api/v1/health`` 、 ``/api/v2/health`` ）不需要通行证，因此无需设置免除。

如果希望搜索引擎对公开实例建立索引，请保留默认的 ``Googlebot,bingbot`` 。由于 User-Agent 可以伪造，这一免除意味着整个检查可以通过一个请求头绕过。

在多个节点上使用时
==================

如果 ``bot.challenge.secret`` 为空，每个进程使用不同的密钥。在负载均衡器后面部署多个节点时，请在所有节点上设置相同的值。否则，某个节点签发的通行证会被其他节点拒绝。

``bot.challenge.secret`` 请使用与 ``app.cipher.key`` 不同的值。 ``app.cipher.key`` 的默认值是公开的。

主题
====

内置的 ``bootstrap`` 主题在搜索 API 返回 ``challenge_required`` 时，会重新加载页面以通过挑战（最多每 10 秒 1 次）。

使用自己的 SPA 主题时，需要同样的处理。当搜索 API（包括聊天 API）的响应为 HTTP 403 且正文为 ``{"error":"challenge_required","challenge_url":"..."}`` 时，请在保持打开搜索页面地址的状态下重新加载页面，或跳转到 ``challenge_url`` 。

限制
====

- 机器人挑战用于拦截未预料到此机制的客户端。不执行 JS 的 HTTP 客户端，以及保持默认设置自动操作浏览器的客户端会被拦截。
- 针对此机制而编写的爬虫程序无法拦截。获取挑战、自行解决 proof-of-work，并发送 ``webdriver=false`` 和普通 User-Agent，即可获得通行证。隐藏了自动化标记的浏览器也是如此。
- 通行证在到期前可以重复使用，因此 proof-of-work 的计算是每个通行证 1 次，而不是每个请求 1 次。
- 从其他源的浏览器调用 API 的客户端（使用 CORS 的小部件等），由于不会发送 ``SameSite=Lax`` 的 Cookie，因此始终会被拒绝。
- 挑战页面会用浏览器 ``Accept-Language`` 请求头中优先级最高的语言（须是控制台的 16 种语言之一）显示简短文案（计算中、验证失败时，以及不支持 JavaScript 的浏览器用的提示）。只读取这第一种语言：``sr, ja;q=0.9`` 时显示英文，而不是日文。没有对应语言，或请求没有该请求头时，显示英文。
- 以下路径默认不在适用范围内。

  - ``/api/v2/suggest-words`` 和 ``/api/v2/popular-words`` ：内置的主题会从首页调用它们。首页不在适用范围内，首次访问的用户在首页没有通行证，因此添加这些路径后，将不再显示搜索建议和热门词。
  - ``/api/v2/labels`` ：部分主题会从首页调用。
  - ``/mcp`` （MCP 服务器插件）：MCP 客户端无法执行挑战。如需保护，请将 ``mcp.auth.mode`` 设置为 ``fess_token`` ，使访问令牌成为必需。不支持将 ``/mcp`` 添加到 ``bot.challenge.paths``：即使带有访问令牌也会返回 HTML 挑战页面。
  - ``/go/`` 和缩略图：如有需要，请添加到 ``bot.challenge.paths``。

- 如需可靠拦截，请使用前端的反向代理或 WAF（速率限制、机器人防护服务等）。

日志
====

- 启用后，启动时会向 ``fess.log`` 输出 1 行警告，说明已启用 Experimental 功能。
- ``bot.challenge.secret`` 为空时，会以 INFO 级别输出 1 行，说明已生成密钥。
- 被拒绝的请求仅在 DEBUG 级别记录。
