.. _experimental-features:

============================
实验性（Experimental）功能
============================

实验性（Experimental）功能是今后可能进行不兼容变更或被删除的功能。不保证对该功能所创建的索引或字段中的数据进行迁移。变更、删除以及转为正式功能会在发行说明和 ``UPGRADING.md`` 中公布。如发现任何问题，请通过论坛等方式告知我们。

处理方式
==========

- 所有实验性功能默认均为禁用。只要不启用，行为就不会改变。
- 功能转为正式功能时，会去除实验性标记，并在发行说明中说明。
- 删除功能时会在发行说明和 ``UPGRADING.md`` 中记载。删除前可能没有弃用过渡期。

适用的功能
============

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - 功能
     - 引入版本
     - 启用设置
     - 文档
   * - 通行密钥（WebAuthn）登录
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - OpenSearch 会话存储
     - 15.10
     - 环境变量 ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - 相似文档 API
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - AI 摘要
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary`、 :doc:`../api/api-summary`
   * - 机器人挑战
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - 用户标签
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide`、 :doc:`../api/api-tag`
   * - 语义搜索
     - 15.8
     - ``keyword`` 以外的 ``rank.fusion.mode``
     - :doc:`search-semantic`
   * - Rank Fusion 的 ``fusion`` 模式
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - 内容分块
     - 15.8
     - ``content_chunker.enabled=true`` （``system.properties``）
     - :doc:`search-semantic`
   * - AI 搜索模式（RAG）
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`、 :doc:`../api/api-chat`

使用语义搜索的插件（如 ``fess-webapp-multimodal`` ）会用到实验性功能。

部分数据存储连接器也是实验性功能，请参阅 :doc:`datastore/ds-support-matrix` 表格中的“Experimental”列。 :doc:`datastore/ds-salesforce` 的 ``auth_type=oauth_client_credentials`` 以及 :doc:`datastore/ds-atlassian` 的权限同步也是实验性功能。启动时不会输出警告。

在搜索引擎中执行 Rank Fusion（ ``rank.fusion.engine.enabled`` ）在 15.10 及以前是实验性功能，现在不再是实验性功能：它即 ``rank.fusion.mode=hybrid`` （请参阅 :ref:`rank-fusion-mode` ）。

启动时的日志
==============

如果启用了实验性功能，|Fess| 启动时会针对每个功能向 ``fess.log`` 输出一行警告::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

联系方式
==========

- 论坛：https://discuss.codelibs.org/c/FessEN/
- GitHub Issues：https://github.com/codelibs/fess/issues
