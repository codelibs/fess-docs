============
UI 配置 API
============

概述
====

UI 配置 API 返回单页应用程序（SPA）所需的初始配置（主题、功能开关、分页上限，以及在需要 CSRF 时返回新的 CSRF 令牌）。
本端点在登录前以匿名方式调用。

有关公共响应信封及错误模型，请参阅 :doc:`api-overview`。

获取 UI 配置
============

请求
----

==================  ====================================================
HTTP 方法            GET
端点                 ``/api/v2/ui/config``
==================  ====================================================

返回 SPA 所需的初始配置。

响应
----

成功时（HTTP 200，UiConfigResponse），返回如下公共信封格式的响应（部分摘录）。

.. code-block:: json

    {
      "response": {
        "status": 0,
        "site_name": "Fess",
        "login_required": false,
        "locales": ["en", "ja"],
        "ui_locale": "ja",
        "default_label_values": [],
        "default_sort": "",
        "theme": {
          "name": "default",
          "display_name": "Default Theme",
          "version": "1.0.0",
          "supported_locales": ["en", "ja"]
        },
        "theme_settings": {},
        "features": {
          "user_favorite": false,
          "search_history": true,
          "search_export": false,
          "similar_documents": false,
          "collapse_type": "none",
          "user_tag": false,
          "popular_word": true,
          "suggest_search_log": true,
          "suggest_documents": true,
          "login_required": false,
          "eoled": false,
          "development_mode": false,
          "search_log_enabled": true,
          "thumbnail_enabled": true,
          "display_label_type": false,
          "clipboard_copy_icon": true,
          "eol_link": "",
          "installation_link": "https://fess.codelibs.org/15.11/install/",
          "login_link": true,
          "sso_enabled": false,
          "osdd_link": true,
          "rag_chat_enabled": false,
          "ai_summary_enabled": false,
          "ai_summary_rate_limit_notice": true,
          "passkey_enabled": false
        },
        "result_link_schemes": ["http", "https", "ftp", "ftps", "file", "smb", "smb1", "storage", "s3", "gcs"],
        "page_size_default": 20,
        "page_size_max": 100,
        "sort_options": [
          {"value": "", "label_key": "labels.search_result_sort_score_desc"}
        ],
        "num_options": [10, 20, 30, 40, 50, 100],
        "lang_options": [
          {"value": "all", "label_key": "labels.searchoptions_all_langs"},
          {"value": "ja", "label_key": "labels.lang_ja"}
        ],
        "label_options": [],
        "notifications": {
          "search_top": "",
          "advance_search": "",
          "login": ""
        },
        "facet_views": [],
        "facet_fields": ["label"],
        "filetype_options": [
          {"value": "html", "label_key": "labels.facet_filetype_html"}
        ],
        "csrf_required": true,
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f"
      }
    }

``response`` 各元素说明如下。所有字段均为必填。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: 响应信息
   :header-rows: 1
   :widths: 25 15 60

   * - 字段
     - 类型
     - 说明
   * - ``site_name``
     - string
     - 站点名称。当活动主题包含清单时为其显示名称（\ ``display_name``\ ），否则为 ``Fess``\ 。
   * - ``login_required``
     - boolean
     - 是否需要登录。
   * - ``locales``
     - string[]
     - 可用的语言区域数组。
   * - ``ui_locale``
     - string
     - 以 BCP 47 标签（例如 ``ja`` 、 ``pt-BR`` ）表示的搜索界面显示语言。按请求参数 ``browser_lang`` （指定后会记在会话中）、会话、 ``Accept-Language`` 请求头的顺序确定。无法确定时为空字符串。它与列出搜索语言的 ``locales`` 不同。没有请求参数、会话和 ``Accept-Language`` 请求头时，为服务器的默认区域设置。
   * - ``default_label_values``
     - string[]
     - 搜索界面预先选中的标签值。针对当前用户，取自管理界面“系统”→“通用”中的“默认标签值”（包含按角色或组指定的值）。 ``label_options`` 为空时为空数组。 ``/api/v2/search`` 不会应用这些值。
   * - ``default_sort``
     - string
     - 搜索界面预先选中的排序值。针对当前用户，取自管理界面“系统”→“通用”中的“默认排序值”。没有适用的值时为空字符串。 ``/api/v2/search`` 不会应用该值。
   * - ``theme``
     - object
     - 当前活动主题描述符。详见下方表格。
   * - ``theme_settings``
     - object
     - 管理界面“系统”→“通用”中“主题设置”的内容。以键到字符串值的扁平对象表示，未设置时为 ``{}`` 。详见下文的 ``theme_settings`` 。
   * - ``features``
     - object
     - 功能开关。详见下方表格。
   * - ``result_link_schemes``
     - string[]
     - 搜索结果链接和 ``/go/`` 重定向可以使用的 URL 协议（小写，不带冒号）。其值为 ``fess_config.properties`` 中 ``search.result.link.schemes`` 的值，值为空时是空数组（参见 :ref:`search-result-link-schemes` ）。
   * - ``page_size_default``
     - integer
     - 默认每页条数。
   * - ``page_size_max``
     - integer
     - 每页条数的最大值。
   * - ``sort_options``
     - object[]
     - 搜索 UI 的排序选项。详见下方表格。
   * - ``num_options``
     - integer[]
     - 可选的每页条数数组。限定在不超过 ``page_size_max`` 的值。
   * - ``lang_options``
     - object[]
     - 语言过滤器选项。详见下方表格。
   * - ``label_options``
     - object[]
     - 已配置标签的选项。详见下方表格。
   * - ``notifications``
     - object
     - 在特定视图顶部显示的 HTML 通知片段。详见下方表格。
   * - ``facet_views``
     - object[]
     - 已配置的分面查询视图组。详见下方表格。
   * - ``facet_fields``
     - string[]
     - ``query.facet.fields`` 中指定的、搜索时可用于分面的字段数组。非内置字段还需要在 ``query.additional.facet.fields`` 中指定。最多 ``api.param.max.array.size`` 个（默认 100）。如果没有则为空数组。
   * - ``filetype_options``
     - object[]
     - 高级搜索表单用的文件类型分面选项。详见下方表格。
   * - ``csrf_required``
     - boolean
     - 是否需要 CSRF 令牌。
   * - ``csrf_token``
     - string
     - 当 ``csrf_required`` 为 ``false`` 时为空字符串，否则为与当前会话绑定的新令牌。

theme
~~~~~

``theme`` 始终存在，但当请求未关联自定义主题时为空对象。
来自清单的键（\ ``display_name`` / ``version`` / ``supported_locales``\ ）仅在活动主题包含清单时存在。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: theme
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``name``
     - string
     - 主题名称。
   * - ``display_name``
     - string
     - 主题显示名称。
   * - ``version``
     - string
     - 主题版本。
   * - ``supported_locales``
     - string[]
     - 主题支持的语言区域数组。

theme_settings
~~~~~~~~~~~~~~

以键到字符串值的扁平对象返回管理员在管理界面“系统”→“通用”的“主题设置”（系统属性 ``theme.settings`` ）中输入的设置。 |Fess| 不解释其内容，键及其含义由当前使用的主题决定。未设置时为空对象。

.. code-block:: json

    "theme_settings": {
      "filesearch.roots": "smb://server/share/Documents/|file:/data/docs/"
    }

- 键匹配 ``[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`` ，且不是 ``__proto__`` 、 ``constructor`` 或 ``prototype`` 。
- 值最多 1000 个字符，不含控制字符。
- 只返回有效的项目，按保存顺序最多 100 项。同一个键出现多次时，使用后面一行的值。
- 即使启用了“需要登录”，也可以不登录调用此端点。此时未登录的调用方会得到空对象。
- 这些值对搜索界面的所有用户可见，因此不得包含机密信息。主题必须仅将这些值当作数据处理：不得将其作为 HTML 插入，也不得用作链接或重定向的目标。

features
~~~~~~~~

所有字段均为必填。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: features
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``user_favorite``
     - boolean
     - 用户收藏功能是否启用。
   * - ``search_history``
     - boolean
     - 搜索历史（ ``GET /api/v2/search-history`` ）是否可用（ ``search.history.enabled`` 和搜索日志都启用时为 ``true`` ）。
   * - ``search_export``
     - boolean
     - 搜索结果导出（ ``GET /api/v2/documents/export`` ）是否启用（ ``api.search.export`` ）。
   * - ``similar_documents``
     - boolean
     - 相似文档 API（ ``GET /api/v2/documents/{docId}/similar`` ）是否启用（ ``api.search.similar`` ）。当 ``search_engine.type`` 为 ``vanilla``\ 、\ ``aws`` 或 ``cloud`` 时，始终为 ``false``\ 。
   * - ``collapse_type``
     - string
     - 按什么折叠搜索结果（ ``result.collapsed`` ）：``none`` 、 ``minhash`` （相似内容）或 ``host`` 。
   * - ``user_tag``
     - boolean
     - 是否启用了按用户管理的用户标签（ ``user.tag.enabled`` ）。启用时，用户标签端点（ ``/api/v2/tags`` 、 ``/api/v2/documents/{docId}/tags`` ）可用，搜索命中中包含 ``tags`` 。
   * - ``popular_word``
     - boolean
     - 热门词功能是否启用。
   * - ``suggest_search_log``
     - boolean
     - 基于搜索日志的建议功能是否启用。
   * - ``suggest_documents``
     - boolean
     - 基于文档的建议功能是否启用。
   * - ``login_required``
     - boolean
     - 是否需要登录。
   * - ``eoled``
     - boolean
     - 此 |Fess| 构建版本是否已达到 EOL。
   * - ``development_mode``
     - boolean
     - 始终为 ``false``\ 。该字段原本表示正在使用内置（开发用）搜索引擎，而该配置已在 15.9 中移除。
   * - ``search_log_enabled``
     - boolean
     - 搜索日志是否启用。
   * - ``thumbnail_enabled``
     - boolean
     - 缩略图是否启用。
   * - ``display_label_type``
     - boolean
     - 配置了一个或多个标签时为 ``true``\ 。
   * - ``clipboard_copy_icon``
     - boolean
     - 是否显示剪贴板复制图标。
   * - ``eol_link``
     - string
     - 已解析的 EOL 信息 URL。未到 EOL 或无法解析时为空字符串。
   * - ``installation_link``
     - string
     - 已解析的安装指南 URL。无法解析时为空字符串。
   * - ``login_link``
     - boolean 或 string
     - 是否应显示登录链接（管理界面“系统”→“通用”中的“显示登录链接”）。该链接有效且通过 SSO 登录时（下面的 ``sso_enabled`` 为 ``true`` ），返回的不是布尔值，而是字符串 ``"sso/"`` （相对于页面基准 URL 的相对 URL）。
   * - ``sso_enabled``
     - boolean
     - 设置了 ``sso.type`` 且已安装处理它的 ``fess-sso-*`` 插件时为 ``true`` 。
   * - ``osdd_link``
     - boolean
     - 提供 OpenSearch 描述文档（ ``osdd`` ）时为 ``true`` （ ``osdd.link.enabled`` ；设为 ``auto`` 时，使用 SSO 则不提供）。
   * - ``rag_chat_enabled``
     - boolean
     - RAG 聊天功能是否可用。
   * - ``ai_summary_enabled``
     - boolean
     - AI 摘要（ ``POST /api/v2/search/summary`` ）是否可用：当 ``rag.summary.enabled`` 为 ``true`` 且 LLM 可用时为 ``true`` 。它不依赖于 ``rag.chat.enabled`` （请参阅 :doc:`api-summary` ）。
   * - ``ai_summary_rate_limit_notice``
     - boolean
     - AI 摘要受到速率限制（由 LLM 限制，或由 ``api.summary.rate.limit.per.user.per.minute`` 限制）时，主题是否提示摘要不可用，而不是仅仅隐藏摘要。由 ``rag.summary.rate.limit.notice.enabled`` （默认为 ``true`` ）设置（请参阅 :doc:`api-summary` ）。
   * - ``passkey_enabled``
     - boolean
     - 是否可以使用通行密钥（WebAuthn）登录：``passkey.enabled`` 为 ``true`` ，且 ``passkey.rp.id`` 和 ``passkey.origins`` 有可用的值时为 ``true`` 。为 ``false`` 时，``/api/v2/auth/passkey`` 下的所有端点都返回 ``404`` （参见 :doc:`../config/security-passkey` ）。

sort_options
~~~~~~~~~~~~

搜索 UI 的排序选项数组。
每个元素包含 ``value`` 和 ``label_key``\ 。
``click_count.*`` 项仅在搜索日志启用时存在，\ ``favorite_count.*`` 项仅在用户收藏启用时存在。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: sort_options 的元素
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``value``
     - string
     - 排序值。
   * - ``label_key``
     - string
     - 标签键。

num_options
~~~~~~~~~~~

可选的每页条数整数数组。限定在不超过 ``page_size_max`` 的值。

lang_options
~~~~~~~~~~~~

语言过滤器选项的数组。
每个元素包含 ``value`` 和 ``label_key``\ 。
首项为 ``all`` 哨兵，之后每种支持的语言代码各对应一项。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: lang_options 的元素
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``value``
     - string
     - 语言值。
   * - ``label_key``
     - string
     - 标签键。

label_options
~~~~~~~~~~~~~

已配置标签选项的数组。未定义标签时为空数组。
每个元素包含 ``value`` 和 ``name``\ 。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: label_options 的元素
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``value``
     - string
     - 标签值。
   * - ``name``
     - string
     - 标签名称。

notifications
~~~~~~~~~~~~~

在特定视图顶部显示的 HTML 通知片段。空字符串表示该视图无通知。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: notifications
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``search_top``
     - string
     - 在搜索顶部显示的通知。
   * - ``advance_search``
     - string
     - 在高级搜索中显示的通知。
   * - ``login``
     - string
     - 在登录界面显示的通知。

facet_views
~~~~~~~~~~~

已配置的分面查询视图组数组。未定义时为空数组。
每个元素包含 ``group_name`` 和 ``queries``\ 。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: facet_views 的元素
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``group_name``
     - string
     - 组名称。
   * - ``queries``
     - object[]
     - 该组的分面查询数组。每个元素包含 ``label_key``\ （string）和 ``value``\ （string）。

filetype_options
~~~~~~~~~~~~~~~~

高级搜索表单用的文件类型分面选项数组。
每个元素包含 ``value`` 和 ``label_key``\ 。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: filetype_options 的元素
   :header-rows: 1
   :widths: 28 15 57

   * - 字段
     - 类型
     - 说明
   * - ``value``
     - string
     - 文件类型值。
   * - ``label_key``
     - string
     - 标签键。

错误响应
--------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 错误响应
   :header-rows: 1
   :widths: 25 75

   * - 状态码
     - 说明
   * - 400 Bad Request
     - 指定了无法解码的请求参数（例如 ``?q=%ff`` ）时。 ``error.code`` 为 ``invalid_request`` 。
   * - 405 Method Not Allowed
     - 指定了不支持的 HTTP 方法时。
   * - 500 Internal Server Error
     - 发生服务器内部错误时。
