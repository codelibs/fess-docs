======================
Glean 的自托管替代方案
======================

前言
====

本页面向正在寻找可以自行托管和运维的 Glean 替代方案的读者。
|Fess| 是遵循 Apache License 2.0 的开源企业搜索服务器。
本页说明 Glean 官方页面的记载、可满足相同需求的 |Fess| 功能，以及 |Fess| 不提供的内容。

关于 |Fess| 的描述以 15.10 为准。
Glean 的相关信息已于 2026年12月在“参考资料”所列的页面上确认。
供应商的页面可能发生变化，因此请在做出决定之前重新确认。
本页不对各产品进行排名。Glean 是其权利人的商标，|Fess| 项目与 Glean 无关联关系。

Glean 官方页面的记载
====================

下表只包含 Glean 官方页面上所写的内容。

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - 方面
     - Glean 页面的记载
   * - 部署方式
     - 有两种方式。在“Glean Hosted”中，由 Glean 在 GCP 上运行该服务。在“Customer Hosted”中，服务运行在客户自己的 GCP 或 AWS 环境中，仍由 Glean 作为托管服务进行运维
   * - 连接器
     - 275 个以上的开箱即用连接器，另外还有自定义连接器、MCP 服务器等其他添加数据源的方式
   * - 权限
     - 连接器从各数据源获取权限，搜索结果遵循所连接应用程序中设置的权限
   * - LLM
     - 使用 OpenAI、Google、Anthropic、Amazon 等提供商的模型，可使用自己的密钥或 Glean 的密钥。是否可用取决于部署方式

|Fess| 的不同之处
=================

- |Fess| 是需要您与 OpenSearch 一起自行安装和运维的软件。它运行在您自己的服务器或云账户中，可以通过 Docker、Linux（ZIP、RPM、DEB）或 Windows（ZIP）安装
- 源代码公开，没有许可证费用。费用为服务器和运维工时
- 索引存放在您运维的 OpenSearch 中。如果使用外部的 LLM 或嵌入服务，问题和文档内容会被发送到该服务

构成要素的对应关系
==================

下表表示的是角色上的对应，而不是功能上的对等。

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - 需求
     - 在 |Fess| 中
     - 参考页面
   * - 网站和文件服务器
     - Web 爬取和文件爬取（HTTP/HTTPS、\ ``file``\ 、\ ``smb``\ 、\ ``smb1``\ 、\ ``ftp``），使用存储插件还支持 ``s3://`` 和 ``gcs://``
     - :doc:`file-server-search`
   * - SaaS 和数据库
     - 数据存储插件（``fess-ds-*``），列表见下文
     - :doc:`datastore-basics`
   * - 按权限返回的搜索结果
     - 按角色、组和用户控制，支持 LDAP 和单点登录（OpenID Connect、SAML、SPNEGO、Microsoft Entra ID）
     - :doc:`guide-05`\ 、\ :doc:`guide-15`
   * - 基于搜索结果生成的回答
     - 使用 Ollama、OpenAI、Gemini 或 Amazon Bedrock 的 AI 搜索模式（RAG）。实验性功能，默认禁用
     - :doc:`guide-19`
   * - 从 AI 代理进行搜索
     - 通过 MCP 服务器插件（``fess-webapp-mcp``），AI 代理可以搜索 |Fess|
     - :doc:`guide-20`
   * - 搜索页面和 API
     - 基于主题的搜索页面和 ``/api/v2`` API
     - :doc:`guide-11`

面向 15.10 发布了以下数据存储插件。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 分类
     - 插件（对象）
   * - 云存储
     - ``fess-ds-box``\ （Box）、\ ``fess-ds-dropbox``\ （Dropbox）、\ ``fess-ds-gsuite``\ （Google 云端硬盘）、\ ``fess-ds-microsoft365``\ （OneDrive、SharePoint Online、Teams 等）
   * - 协作
     - ``fess-ds-atlassian``\ （Confluence、Jira）、\ ``fess-ds-slack``\ （Slack）、\ ``fess-ds-notion``\ （Notion）、\ ``fess-ds-backlog``\ （Backlog）、\ ``fess-ds-sharepoint``\ （本地部署的 SharePoint Server）
   * - 开发与业务系统
     - ``fess-ds-git``\ （Git 仓库）、\ ``fess-ds-salesforce``\ （Salesforce）
   * - 数据
     - ``fess-ds-db``\ （可通过 JDBC 连接的数据库）、\ ``fess-ds-csv``\ （CSV）、\ ``fess-ds-json``\ （JSON）、\ ``fess-ds-wikipedia``\ （Wikipedia 转储）

|Fess| 不提供的内容
===================

在选择 |Fess| 作为替代方案之前，请确认以下几点。

- **同等范围的连接器。** 上面的列表远少于 Glean 所声明的数量。对于未列出的数据源，需要编写数据存储插件（:doc:`guide-17`），或通过管理用 API 注册文档
- **代理构建功能。** |Fess| 提供搜索和 AI 搜索模式。它不会将业务工作流构建或运行为代理
- **对数据源的实时查询。** |Fess| 搜索的是它自己构建的索引，因此变更会在下一次爬取之后体现
- **由项目为您代为运行的服务。** |Fess| 和 OpenSearch 由您自行运维。商业支持请参见 `商业支持 <https://fess.codelibs.org/zh-cn/support-services.html>`__
- **所有数据源的权限自动映射。** 权限的获取方式取决于数据存储插件，有些插件不会导入任何权限。新建配置的「权限」栏中预先填入了 ``{role}guest``\ ，因此请检查该栏，并使用不应看到某文档的用户进行测试

|Fess| 可以作为候选的情况
=========================

符合以下情况时，|Fess| 可以作为候选。

- 希望自行运维搜索系统，并将索引保留在自己的环境中
- 数据主要位于网站和文件服务器上，或位于数据存储插件覆盖的数据源中
- 需要的是搜索本身，生成回答只是可选的附加功能

如果需要无需开发即可使用的大量 SaaS 连接器和代理功能，并希望将运维交给供应商，那么托管产品更合适。

用自己的数据试用
================

按照 :doc:`guide-02` 的步骤用 Docker 启动 |Fess|，爬取一部分数据，然后确认以下几点。

- 您预期的文档是否已被索引
- 用户搜索的词语能否将正确的文档排在前面
- 没有权限的用户是否无法找到受限文档

若想了解 |Fess| 与其他类型的搜索解决方案相比如何，请阅读 :doc:`comparison`\ 。

参考资料
========

- `Glean 的部署方式（英文） <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `Glean 连接器概述（英文） <https://docs.glean.com/connectors/about>`__
- `Glean 连接器列表（英文） <https://www.glean.com/platform/connectors>`__
- `Glean 中的 LLM（英文） <https://docs.glean.com/administration/llms>`__
- `数据存储连接器概述 <https://fess.codelibs.org/zh-cn/stable/config/datastore/ds-overview.html>`__
- `基于角色的搜索配置 <https://fess.codelibs.org/zh-cn/stable/config/security-role.html>`__
- `实验性（Experimental）功能 <https://fess.codelibs.org/zh-cn/stable/config/experimental-features.html>`__
