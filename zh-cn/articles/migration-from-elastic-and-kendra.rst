===========================================
从 Elastic Enterprise Search 或 Kendra 迁移
===========================================

前言
====

如果您在使用 Elastic Enterprise Search（App Search、Workplace Search 或托管的Web 爬虫）或 Amazon Kendra 提供网站搜索或企业内部搜索，这两家供应商都已公布了这些产品在供应方面的变更。
本页面向需要决定将这些搜索迁移到何处，并想了解 |Fess| 能够接手哪些部分、哪些部分必须重建的读者。
本页列出供应商公布的日期及其来源链接，将这些产品的各个组成部分对应到相应的 |Fess| 功能，并说明迁移的工作顺序。

关于 |Fess| 的描述以 15.10 为准。
供应商的信息已于 2026年12月，在“供应商公布的内容”一节所列的页面上确认。
供应商的页面可能发生变化，因此请在做出决定之前重新确认。
本页不对各产品作优劣排序，只说明 |Fess| 能做什么，以及需要重建什么。

供应商公布的内容
================

下表只包含各供应商自己的页面上所写的内容。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 产品
     - 供应商页面的记载
   * - Elastic Enterprise Search
     - 产品线为 Enterprise Search 8.x，包括 App Search、Workplace Search、托管的爬虫（App Search Web Crawler 和 Elastic Web Crawler）以及托管的连接器。停止服务的通知日期为 2025年4月15日。8.x 版本维护至 2027年1月15日，支持至 2027年7月15日。Elastic 表示，无法提供超出官方支持期限的延长支持。Elastic 推荐 Elasticsearch（Elastic Cloud Serverless 或托管的 9.0 版本），对于托管的爬虫，则推荐自行管理的 Open Crawler
   * - Amazon Kendra
     - AWS 自 2026年6月30日起将 Amazon Kendra 置于维护模式（Maintenance Mode），并自 2026年7月30日起不再向新客户开放该服务。在维护模式期间，该服务仍受到全面支持，现有客户可获得缺陷修复和安全更新，但不再开发新功能。AWS 推荐 Amazon Bedrock Managed Knowledge Base。无论是可用性变更页面，还是在“End of Support Notice”标题下刊登新客户停止开放通知的产品页面，都没有给出支持终止日期

来源（2026年12月最后确认）:

- `Enterprise Search FAQ（Elastic） <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change（AWS 文档） <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra（AWS） <https://aws.amazon.com/kendra/>`__

|Fess| 只是可能的迁移目标之一。
供应商推荐的迁移路径仍然可以继续选择。
如果您希望自行运维搜索，并且希望其源代码是公开的，那么 |Fess| 可以作为候选。

迁移到 |Fess| 后会有哪些变化
============================

- |Fess| 是遵循 Apache License 2.0 的开源软件，需要与 OpenSearch 一起由您自行运维。|Fess| 将索引保存在 OpenSearch 中，不使用 Elasticsearch 作为搜索引擎
- |Fess| 不会导入现有的 Elasticsearch 索引、App Search 引擎或 Kendra 索引。您需要重新构建索引，方法是爬取原始数据，或通过 API 注册文档
- 配置和 API 都不相同。爬取设置、权限设置以及调用搜索 API 的客户端代码，都需要针对 |Fess| 重新编写
- 功能并非一一对应。请按下文所述，用自己的文档和查询词运行 |Fess| 并比较结果

构成要素的对应关系
==================

下表列出了供应商页面中出现的构成要素，以及与之对应、可以使用的 |Fess| 功能。
它表示的是角色上的对应，而不是功能上的对等。

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - Elastic Enterprise Search 或 Kendra 中的构成要素
     - |Fess| 中的对应功能
     - 参考页面
   * - Web 爬虫（App Search Web Crawler、Elastic Web Crawler、Open Crawler）
     - [爬虫] > [Web] 下的 Web 爬取配置：起始 URL、要包含和排除的 URL 模式，以及 Web 认证（BASIC、DIGEST、NTLM 和表单）
     - :doc:`guide-04`
   * - 文件和共享文件夹；作为数据源的 Amazon S3
     - [爬虫] > [文件系统] 下的文件爬取配置。支持 ``file:``\ 、\ ``smb:``\ 、\ ``smb1:`` 和 ``ftp:`` 路径，配合 ``fess-storage-s3`` 和 ``fess-storage-gcs`` 插件还支持 ``s3://`` 和 ``gcs://``
     - :doc:`file-server-search`
   * - 托管的连接器；Kendra 数据源连接器
     - 数据存储插件（``fess-ds-*``）。请参阅下一节的列表
     - :doc:`datastore-basics`
   * - Kendra 索引；App Search 的引擎和文档
     - 由 |Fess| 在 OpenSearch 中创建和管理的索引，因此无需按引擎设计索引。可使用标签让用户按来源缩小结果范围，并使用角色控制谁能看到什么。若要用一个 |Fess| 为不同的组织提供服务，请参阅虚拟主机的文章
     - :doc:`guide-13`
   * - 通过 API 发送的文档（例如 Kendra 的 ``BatchPutDocument``）
     - Admin API 的 ``PUT /api/admin/documents/bulk``
     - :doc:`guide-11`
   * - 搜索 API（Kendra 的 Query 和 Retrieve、App Search 的搜索）
     - 返回 JSON 的 ``GET /api/v2/search``。请求参数和响应字段都不相同，因此必须修改客户端代码
     - :doc:`guide-11`
   * - 分面
     - ``/api/v2/search`` 的 ``facet.field`` 和 ``facet.query`` 参数
     - `搜索 API <https://fess.codelibs.org/zh-cn/stable/api/api-search.html>`__
   * - 查询建议
     - ``GET /api/v2/suggest-words``。建议词来自已爬取的文档、搜索词以及管理员注册的词
     - `建议词 API <https://fess.codelibs.org/zh-cn/stable/api/api-suggest.html>`__
   * - 同义词（Kendra 的同义词库）
     - [系统] > [字典] 下的同义词词典。数据需要按 |Fess| 的格式重新输入
     - `同义词词典 <https://fess.codelibs.org/zh-cn/stable/admin/synonym-guide.html>`__
   * - 按用户和组进行的访问控制
     - 爬取配置和文档上的角色、组和用户；LDAP 和单点登录
     - :doc:`guide-05`\ 、\ :doc:`guide-15`
   * - 基于搜索结果生成的回答
     - AI 搜索模式（实验性，默认禁用）。请参阅下文的“AI 搜索功能”
     - :doc:`guide-19`

|Fess| 可以收集的数据源
-----------------------

除 Web 爬取和文件爬取之外，15.10 还发布了以下数据存储插件。
如果您使用的数据源不在此列表中，可以编写数据存储插件（:doc:`guide-17`），或通过 Admin API 注册文档。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 类别
     - 插件（对象）
   * - 云存储
     - ``fess-ds-box``\ （Box）、\ ``fess-ds-dropbox``\ （Dropbox）、\ ``fess-ds-gsuite``\ （Google Drive）、\ ``fess-ds-microsoft365``\ （OneDrive、SharePoint Online、Teams 等）
   * - 协作
     - ``fess-ds-atlassian``\ （Confluence、Jira）、\ ``fess-ds-slack``\ （Slack）、\ ``fess-ds-notion``\ （Notion）、\ ``fess-ds-backlog``\ （Backlog）、\ ``fess-ds-sharepoint``\ （本地部署的 SharePoint Server）
   * - 开发和业务系统
     - ``fess-ds-git``\ （Git 仓库）、\ ``fess-ds-salesforce``\ （Salesforce）
   * - 数据
     - ``fess-ds-db``\ （可通过 JDBC 访问的数据库）、\ ``fess-ds-csv``\ （CSV）、\ ``fess-ds-json``\ （JSON）、\ ``fess-ds-wikipedia``\ （Wikipedia 转储）

请将此列表与您目前使用的连接器进行比较。
请不要假定您目前使用的每个连接器在这里都有对等的插件，并请阅读所需各个插件的页面，了解它收集的内容。

访问控制
========

|Fess| 可以按角色过滤搜索结果。
文档会从爬取配置的「权限」栏，或从注册这些文档的数据中，获得 ``{role}name``\ 、\ ``{group}name`` 或 ``{user}name`` 这样的权限，搜索时只返回权限与搜索用户相匹配的文档（未登录的访问者被视为访客）。
角色、组和用户可以来自 |Fess| 自身、LDAP（包括 Active Directory），也可以来自使用 OpenID Connect、SAML、SPNEGO（Kerberos）或 Microsoft Entra ID 的单点登录。
爬取 SMB 或本地文件时，也可以将文件权限作为角色导入（请参阅 :doc:`file-server-search`）；具体能获取哪些内容因文件系统而异。

如何从数据源获取权限取决于数据存储插件，有些插件不会导入任何权限。
在管理界面中，新建配置的「权限」栏中预先填入了 ``{role}guest``，而且在许多连接器和文件爬取中，导入的权限是追加到该栏中而不是替换它，因此请首先检查这一栏。
请查阅您所使用的各个插件的文档，并且在依赖它之前，分别以不应看到某文档的已登录用户身份，以及不登录的方式进行测试。

搜索页面与客户端
================

|Fess| 提供由主题渲染的搜索页面，因此您可以直接使用，也可以更改其外观。
如果要保留自己的应用程序或网站搜索页面，请从中调用 ``/api/v2/search`` 及相关的 ``/api/v2`` 端点。
``/api/v1`` 和较旧的 JSON API 仅在使用 ``fess-webapp-v1-api`` 和 ``fess-webapp-classic-api`` 插件时才可用。

AI 搜索功能
===========

AI 搜索模式（RAG）和语义搜索是实验性（Experimental）功能，默认禁用。
今后它们可能进行不兼容的变更，或在后续版本中被删除（请参阅 `实验性（Experimental）功能 <https://fess.codelibs.org/zh-cn/stable/config/experimental-features.html>`__）。
AI 搜索模式需要 ``fess-llm-ollama``\ 、\ ``fess-llm-openai``\ 、\ ``fess-llm-gemini`` 或 ``fess-llm-bedrock`` 插件之一，并且问题以及所找到文档的内容会被发送给您选择的 LLM。
关于 AI 搜索模式请参阅 :doc:`guide-19`，关于语义搜索请参阅 :doc:`guide-18`。

工作顺序
========

1. **列出您目前使用的内容。** 写下数据源、哪些人可以查看哪些文档、调用搜索 API 的页面和应用程序，以及您调优过的词（同义词、建议词）
2. **运行** |Fess| **并爬取一部分数据。** 请按照 :doc:`guide-02` 操作
3. **重建收集。** 为每个数据源创建 Web、文件和数据存储配置，并设置计划。通过 Admin API 注册来自自有系统的文档
4. **重建权限。** 在每个配置上设置权限，并以不同角色的用户登录，确认各自看到的内容
5. **迁移客户端。** 将调用旧搜索 API 的应用程序或页面改为调用 ``/api/v2/search``，或者切换到 |Fess| 的搜索页面
6. **比较。** 在两个系统上运行用户最常输入的查询词并检查结果。:doc:`guide-08` 介绍了如何找出零命中的搜索，并用同义词和关键词匹配加以修正
7. **切换并停用。** 将入口切换到 |Fess|，在您满意之前保留旧系统，然后将其停用。对于 Elastic Enterprise Search，请在上述支持终止日期之前做好这一规划

在决定迁移之前，请确认以下几点。

- 您所使用的数据源是否在 |Fess| 的爬取和数据存储插件覆盖范围内，或者能否通过插件或 API 覆盖
- 您是否能够自行运维 |Fess| 和 OpenSearch（:doc:`guide-10` 和 :doc:`guide-14`）
- 您所依赖的权限能否在 |Fess| 中重现

若想了解 |Fess| 与其他类型的搜索解决方案相比如何，请阅读 :doc:`comparison`。

参考资料
========

- `Enterprise Search FAQ（Elastic） <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change（AWS 文档） <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `数据存储连接器概述 <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-overview.html>`__
- `基于角色的搜索配置 <https://fess.codelibs.org/zh-cn/stable/config/security-role.html>`__
- `API 概述 <https://fess.codelibs.org/zh-cn/stable/api/api-overview.html>`__
- `Documents API <https://fess.codelibs.org/zh-cn/stable/api/admin/api-admin-documents.html>`__
- `搜索引擎类型 <https://fess.codelibs.org/zh-cn/stable/config/search-engine-type.html>`__
