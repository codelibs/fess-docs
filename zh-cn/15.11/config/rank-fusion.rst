===========================================
混合搜索与 Rank Fusion（语义 + 关键词）
===========================================

概述
====

**混合搜索**\ 在 |Fess| 中结合了传统的关键词搜索（BM25）与\ **语义（向量）搜索**，并通过 **Rank Fusion** 将两组结果合并，以生成更准确、更相关的排名。Rank Fusion 会将多个搜索器的结果整合为单一的优化排名。

自 |Fess| 15.8 起，语义搜索（内容分块 + 向量搜索）作为核心功能提供。在 15.11 中，当 ``rank.fusion.mode`` 不为 ``keyword`` （默认值）时，语义搜索器会自动注册到 Rank Fusion 中（请参阅 :ref:`rank-fusion-mode` ）。有关如何配置，请参阅 :doc:`search-semantic`。

|Fess| 的 Rank Fusion 功能可以整合多个搜索结果，
提供更精确的搜索结果。

什么是 Rank Fusion
==================

Rank Fusion 是一种将多个搜索算法或评分方法（例如关键词/BM25 与语义/向量搜索）的结果组合起来，生成单一优化排名的技术。

主要优点：

- 结合不同算法的优势
- 提高搜索精度
- 提供多样化的搜索结果

支持的算法
==========

|Fess| 支持 RRF（Reciprocal Rank Fusion）算法进行 Rank Fusion。

RRF (Reciprocal Rank Fusion)
----------------------------

RRF 通过对每个搜索结果中文档排名的倒数求和来计算分数。
当一个文档被多个搜索器搜索到时，其各项分数会被累加。

计算公式::

    score(d) = Σ 1 / (k + rank(d))

- ``k``：调整排名影响程度的常数参数（默认值：20）
- ``rank(d)``：文档 d 在各搜索结果中的排名（从 0 开始）
- ``Σ``：对文档 d 出现的所有搜索器求和

.. note::

   由 |Fess| 执行融合时（ ``rank.fusion.mode=legacy`` ，或搜索引擎无法融合的搜索），融合算法固定为 RRF，也不支持按搜索器设置权重。各搜索器的贡献会以相同的权重进行合计，唯一能够调整排名倾向的设置是 ``rank.fusion.rank_constant``\ 。
   由搜索引擎执行融合时，可以使用其他组合方式，并可按搜索器指定权重（请参阅
   :ref:`rank-fusion-engine`\ ）。

.. _rank-fusion-mode:

搜索模式（rank.fusion.mode）
============================

``fess_config.properties`` 中的 ``rank.fusion.mode`` 用于选择文档搜索如何结合关键词搜索与向量搜索。
更改后需要重启 |Fess| 。使用 Docker 时，请在 ``FESS_JAVA_OPTS`` 中添加
``-Dfess.config.rank.fusion.mode=hybrid`` 。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 值
     - 行为
   * - ``keyword``
     - 默认值。语义搜索器不参与，因此在只有 |Fess| 自带搜索器时即为仅关键词搜索。插件添加的搜索器仍由 |Fess| 进行融合。
   * - ``hybrid``
     - 混合搜索的推荐值。搜索引擎将各搜索器融合为一个请求（请参阅 :ref:`rank-fusion-engine` ）。无法融合的搜索由 |Fess| 融合。
   * - ``legacy``
     - 已弃用。由 |Fess| 运行所有搜索器并自行融合其结果。
   * - ``fusion``
     - 实验性（Experimental）。与 ``hybrid`` 类似，但使用 OpenSearch 3.10 或更高版本的 ``fusion`` 块代替搜索管道进行融合（请参阅 :ref:`rank-fusion-mode-fusion` ）。

空值表示 ``keyword`` 。未知的值同样按 ``keyword`` 处理，并在启动时输出 ERROR 日志。

15.10 及更早版本的 ``content_chunker.search.enabled`` 和 ``rank.fusion.engine.enabled`` 已被移除，会被忽略。
升级时请参阅 :ref:`upgrade-1511-rank-fusion-mode` 。在 ``rank.fusion.searchers`` 中指定的 ``legacy`` 与
``rank.fusion.mode=legacy`` 无关：它表示仅关键词的搜索器，请用 ``rank.fusion.mode=keyword`` 代替。

配置
====

fess_config.properties
----------------------

基本配置::

    # 窗口大小（融合目标的结果数量）
    # 注意：必须 >= paging.search.page.max.size × 2。
    # 如果设定值低于此最小值，将自动使用最小值。
    rank.fusion.window_size=200

    # RRF 的 rank_constant（k 参数）
    rank.fusion.rank_constant=20

    # 并行处理的线程数（0 或以下时，使用可用 CPU 核心数 × 3 ÷ 2 + 1）
    rank.fusion.threads=-1

    # 分数字段名（存储融合后分数的字段）
    rank.fusion.score_field=rf_score

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - 属性
     - 默认值
     - 说明
   * - ``rank.fusion.window_size``
     - ``200``
     - 从各搜索器中获取用于融合的最大结果数量。必须 >= ``paging.search.page.max.size × 2``\ （默认为 ``200``）；若设定值低于此最小值，将自动提升至该最小值（启动时会输出 WARN 日志）。
   * - ``rank.fusion.rank_constant``
     - ``20``
     - RRF 计算公式中的常数 ``k``\ 。值越大，高排名与低排名结果之间的分数差越小。
   * - ``rank.fusion.threads``
     - ``-1``
     - 并行运行多个搜索器的固定线程池的线程数。指定 ``0`` 或以下时，将自动使用 ``可用 CPU 核心数 × 3 ÷ 2 + 1``\ （由于是整数运算，小数部分会被舍去。例如：4 核 → 7，5 核 → 8）。
   * - ``rank.fusion.score_field``
     - ``rf_score``
     - 用于存储融合后分数的结果文档字段名。

.. note::

   **配置的生效时机**

   以上 4 项配置的更改均需要重启 |Fess| 才能生效。从 ``fess_config.properties``
   读取的值会被缓存在 JVM 内，因此在运行过程中改写该文件不会生效。

   另外，``rank.fusion.window_size`` 仅在启动时读取一次，\ ``rank.fusion.threads``
   则在创建线程池时读取。线程池是在注册了 ``default`` 以外的搜索器
   （例如语义搜索器）时创建的，因此在语义搜索未启用的情况下，线程池本身不会被创建。

JVM 系统属性
------------

使用的搜索器通过 JVM 系统属性指定。
在 ``fess.in.sh`` 中添加如下内容::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Drank.fusion.searchers=default,semantic_chunk"

如果是 ``fess.in.bat``\ ，则按如下方式添加::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Drank.fusion.searchers=default,semantic_chunk

此属性的行为如下：

- 以 JVM 选项形式设置，而非在 ``fess_config.properties`` 中配置。键名请直接指定
  ``rank.fusion.searchers`` 本身。其他设置中常用的 ``-Dfess.config.`` 或 ``-Dfess.system.``
  前缀形式（例如 ``-Dfess.config.rank.fusion.searchers``\ ）不会被识别。
- 除了 JVM 选项之外，也可以在管理界面“系统 > 通用”的“系统属性”栏中，以
  ``rank.fusion.searchers=default,semantic_chunk`` 这样的形式写成一行。
  但该栏中的值仅在同名系统属性尚未设置时才会被应用。
  因此，若已通过 ``-D`` 指定，则 JVM 选项优先；而要更改已经应用的值，
  需要重启 |Fess|\ 。
- ``default`` 是执行标准关键词搜索的搜索器，始终可用。
- 搜索器的名称由其实现类名去掉末尾的 ``Searcher``\ ，再转换为小写蛇形命名（snake_case）得来
  （``SemanticChunkSearcher`` → ``semantic_chunk``）。核心内置的语义搜索器
  （:doc:`search-semantic`）注册的名称为 ``semantic_chunk``\ 。
- 若未指定此属性，将使用所有已注册的搜索器。若指定的名称与任何已注册搜索器均不匹配，则仅使用 ``default`` 搜索器。如果您使用核心内置的语义搜索器（:doc:`search-semantic`），通常完全不需要设置此属性。
- 结果融合仅在可用搜索器为 2 个或以上时执行。若只有 1 个搜索器可用，则不进行融合，直接返回普通搜索结果。当 ``rank.fusion.mode=keyword`` （默认值）时，只运行 ``default`` 搜索器。

.. warning::

   如果您此前在 |Fess| 15.7 或更早版本中使用过 ``fess-webapp-semantic-search`` 插件，可能曾被告知要将此属性设置为 ``-Drank.fusion.searchers=default,semantic``\ 。该插件将其搜索器注册为名称 ``semantic``\ ，这与 15.8 中引入的核心集成搜索器名称 ``semantic_chunk`` 是\ **不同的搜索器**\ 。如果您原样将这个 15.7 时代的设置带入 15.11，允许列表中将永远不包含
   ``semantic_chunk``\ ，导致核心内置的语义搜索（内容分块 + 向量搜索）\ **完全无法工作**\ ——|Fess|
   会静默地继续返回普通关键词搜索结果（启动时会记录一条警告日志，但每次请求的排除行为本身仅以
   DEBUG 级别记录）。如果您的配置中指定了 ``default,semantic``\ ，请移除该设置，或为其添加
   ``semantic_chunk``\ 。详情请参阅 :doc:`search-semantic` 中的“从 15.7 及更早版本迁移”一节。

.. _rank-fusion-engine:

在搜索引擎中执行 Rank Fusion
============================

设置 ``rank.fusion.mode=hybrid`` （推荐）后，融合将由 OpenSearch 而非 |Fess| 执行。
各搜索器的查询会合并为一个搜索请求（``hybrid`` 查询），并由 OpenSearch 的搜索管道对分数进行归一化和组合。由于融合在一次请求中完成，总命中数量和分面数量也反映融合后的结果集。

此功能需要 OpenSearch 的 neural-search 插件。标准发行版的 OpenSearch 和
``ghcr.io/codelibs/fess-opensearch`` 镜像中已包含该插件，但 minimal 发行版中不包含。

配置写入 ``fess_config.properties``\ （更改后需要重启 |Fess| 才能生效）::

    rank.fusion.mode=hybrid
    rank.fusion.combination.technique=rrf
    rank.fusion.normalization.technique=min_max
    rank.fusion.combination.weights=
    rank.fusion.pagination_depth=1000

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - 属性
     - 默认值
     - 说明
   * - ``rank.fusion.mode``
     - ``keyword``
     - 设为 ``hybrid`` （或 ``fusion`` ）时由搜索引擎执行融合（请参阅 :ref:`rank-fusion-mode` ）。
   * - ``rank.fusion.combination.technique``
     - ``rrf``
     - 分数的组合方式：\ ``rrf``\ 、\ ``arithmetic_mean``\ 、\ ``geometric_mean`` 或 ``harmonic_mean``\ 。对于 ``rrf``\ ，\ ``rank.fusion.rank_constant`` 会用作常数 ``k``\ ，计算公式与由 |Fess| 执行融合时相同。
   * - ``rank.fusion.normalization.technique``
     - ``min_max``
     - 组合前对分数进行归一化的方式：\ ``min_max``\ 、\ ``l2`` 或 ``z_score``\ 。\ ``rrf`` 不使用此设置。
   * - ``rank.fusion.combination.weights``
     - （空）
     - 各搜索器的权重，以逗号分隔的 ``名称:权重`` 对指定（例如 ``default:0.7,semantic_chunk:0.3``）。每个权重必须在 ``0.0`` 到 ``1.0`` 之间，权重之和必须为 ``1.0``\ ，并且必须指定参与融合的所有搜索器。为空时各搜索器权重相等。不满足这些规则的值会输出 ERROR 日志，该次搜索将由 |Fess| 执行融合。
   * - ``rank.fusion.pagination_depth``
     - ``1000``
     - 每个搜索器在每个分片上提供给融合的结果数量。它限制了客户端可以翻页的深度，以及参与融合的文档范围。由搜索引擎融合的搜索最多可以翻页到这么多条结果。发送给搜索引擎的值不会超过 ``indexer.max.result.window.size``\ 。在 ``fusion`` 模式下还以 1023 为上限。

.. note::

   ``z_score`` 归一化只能与 ``arithmetic_mean`` 组合使用。这是 neural-search 插件的限制。
   如果与 ``geometric_mean`` 或 ``harmonic_mean`` 组合，|Fess| 会拒绝该组合，输出指明这两个设置的
   ERROR 日志，并由 |Fess| 对该次搜索执行融合。

在以下情况下，不会由搜索引擎执行融合，而是改由 |Fess| 融合结果。

- 包含高级搜索参数（``as.*``）的搜索
- 指定了排序、位置信息搜索或相似文档搜索的搜索。这些搜索会完全跳过语义搜索，因此结果仅来自关键词搜索（请参阅 :doc:`search-semantic`\ ）。
- ``rank.fusion.combination.weights`` 的值不满足上述规则时
- ``z_score`` 归一化与 ``geometric_mean`` 或 ``harmonic_mean`` 组合时（会输出指明这两个设置的
  ERROR 日志）
- 搜索引擎完全无法执行融合请求时（无法识别 ``hybrid`` 查询或搜索管道的处理器，例如缺少
  neural-search 插件或其版本过旧）。每次这样的搜索都会输出 WARN 日志。下一次搜索会再次请求
  OpenSearch 执行融合，因此安装或升级插件后，无需重启 |Fess| 即可恢复由 OpenSearch 执行融合。

融合请求因其他原因失败时（无效的查询、已关闭的索引、分片故障等），与不由搜索引擎执行融合时一样，
仅针对该次搜索进行报告，下一次搜索会再次由搜索引擎执行融合。

由搜索引擎执行融合时，请注意以下几点。

- ``rank.fusion.timeout`` 适用于主搜索器以外的搜索器构建查询的时间。语义搜索器在构建查询时会对查询进行嵌入，因此即使嵌入提供商响应缓慢或无响应，搜索最多也只会等待到 ``rank.fusion.timeout``\ 。
  届时仍未构建好查询的搜索器，或构建查询失败的搜索器，会从该次搜索中排除，搜索结果会被标记为部分结果（超时的情况下也会被标记为超时）。
- ``rank.fusion.window_size`` 仅在由 |Fess| 执行融合时使用。由搜索引擎执行融合时，
  ``rank.fusion.threads`` 的线程池用于构建主搜索器以外的搜索器的查询。
- 由搜索引擎融合的搜索最多只能翻页到 ``rank.fusion.pagination_depth`` 条结果（ ``fusion`` 模式下最多 1023 条），因为搜索引擎只融合每个搜索器在每个分片上排名前 ``rank.fusion.pagination_depth`` 的结果。总页数、是否有下一页以及页码都止于此，请求起始位置（``start``\ ）大于等于该上限的页面时，会返回与其他搜索请求超过 ``index.max_result_window`` 的页面时相同的错误（在 v2 搜索 API
  中为 HTTP 400 的 ``invalid_request``\ ）。即使在此范围内，从最后一条融合结果之后开始的页面（例如过时的链接）也会返回空页面。不由搜索引擎融合的搜索仍与以前一样，可以翻页到
  ``index.max_result_window``\ 。
- 在 ``hybrid`` 模式下，总命中数量低于 ``rank.fusion.pagination_depth`` 时是精确的。达到或超过该值时，搜索引擎统计的命中数量可能少于实际匹配的数量，因此会作为下限报告（搜索 API 的 ``record_count_relation`` 为
  ``GREATER_THAN_OR_EQUAL_TO``\ ）。
- 增大 ``rank.fusion.pagination_depth`` 可以翻到更深的页面，但每次融合搜索都会按搜索器和分片收集这么多条结果，因此不仅是深层页面，所有搜索都会变慢。
  在 ``fusion`` 模式下上限仍为 1023，因此大于 1023 的值没有效果。
- 语义搜索器 knn 查询的 ``k``\ （每个分片的近邻数量）为 ``content_chunker.search.knn.k``\ 。
  向量搜索即使在相似度较低时也会返回近邻，因此在未设置
  ``content_chunker.search.min_score`` 的情况下，总命中数量会包含这些向量搜索的命中，在小规模索引中可能涵盖用户可见的大部分文档。若要缩小范围，请设置 ``content_chunker.search.min_score``\ （请参阅
  :doc:`search-semantic`\ ）。
- 搜索结果中照常附加 ``searcher`` 字段，但不会附加 ``rf_score``\ 。

.. _rank-fusion-mode-fusion:

fusion 模式（Experimental）
---------------------------

.. note::

   此模式为实验性（Experimental）功能，今后可能进行不兼容的变更或被删除（请参阅 :doc:`experimental-features`）。如发现任何问题，请通过论坛等方式告知我们。

当 ``rank.fusion.mode=fusion`` 时，各搜索器的查询与 ``hybrid`` 一样被合并，但请求携带的是 ``hybrid``
查询的 ``fusion`` 块，而不是搜索管道，因此排序与 ``hybrid`` 不同。该模式需要已开启混合 fusion 的
OpenSearch 3.10 或更高版本。上述组合方式、归一化和权重设置，以及由 |Fess| 自行融合结果的情况，同样适用。
与 ``hybrid`` 的区别如下。

- 该块的 ``window_size`` 为 ``rank.fusion.pagination_depth`` ，上限为 1023（且不超过
  ``indexer.max.result.window.size`` ），因此最多可翻页浏览 1023 条结果。
- 搜索会统计所有匹配项，因此总命中数量不会仅因达到该深度而按下限值报告。
- 在搜索结果被折叠期间（ ``result.collapsed`` ），按 ``hybrid`` 的方式发送搜索，因为 ``fusion`` 块会在
  结果折叠之前对其范围进行排序。
- 当集群拒绝请求时（例如 OpenSearch 版本低于 3.10、并非所有节点的版本都足够新，或 fusion 被关闭），
  |Fess| 会输出 WARN 日志，并自行融合该次搜索。下一次搜索会再次请求搜索引擎执行融合。
  搜索引擎会为每一条参与排名的结果在请求中添加一个子句。当查询因此超过子句数上限时，
  |Fess| 也会自行融合该次搜索，并输出 WARN 日志。调小 ``rank.fusion.pagination_depth`` ，
  可以为查询本身的子句留出余地。

与混合搜索的集成
================

Rank Fusion 在结合关键词搜索与语义搜索的混合搜索中尤为有效。要使用语义搜索，请在配置内容分块功能之后设置
``rank.fusion.mode=hybrid``\ 。

.. warning::

   ``content_chunker.enabled`` 等 ``content_chunker.*`` 配置属于\ **系统属性**\ ，而不是
   ``fess_config.properties``\ 。请将其写入 ``conf/system.properties``\ ，或以
   ``-Dfess.system.content_chunker.enabled=true`` 这样的形式指定为 JVM 选项。
   即使写入 ``fess_config.properties`` 也不会生效。而 ``rank.fusion.mode`` 是
   ``fess_config.properties`` 中的设置，在启动时读取，因此更改后需要重启 |Fess|\ 。

详情请参阅 :doc:`search-semantic`\ 。

融合结果的确认
==============

要确认 Rank Fusion 是否确实在工作，可以查看搜索结果中附加的以下两个字段。

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 字段
     - 内容
   * - ``searcher``
     - 搜索到该文档的搜索器名称数组（例如 ``["default", "semantic_chunk"]``）。若两者都包含在内，则表示该文档在关键词搜索和语义搜索中均被命中。
   * - ``rf_score``
     - 通过 RRF 计算出的融合后分数。字段名可通过 ``rank.fusion.score_field`` 更改。

这两个字段都是在搜索时动态附加的值，不会保存到索引中。
此外，默认情况下它们不会包含在 ``/api/v2/search`` 的响应中，若要确认，请在
``fess_config.properties`` 中进行以下设置并重启 |Fess|::

    query.additional.api.response.fields=rf_score,searcher

.. note::

   ``query.additional.api.response.fields`` 用于向“允许包含在 v2 搜索 API 响应中的字段”
   许可列表中追加条目。如果追加 ``role`` 或 ``virtual_host`` 等访问控制用字段，
   访问控制信息将暴露在搜索 API 的响应中，因此请勿追加这类字段。

对命中数量的影响
================

由 |Fess| 执行 Rank Fusion 时，返回的总命中数量并非直接使用主搜索器（注册在首位的 ``default``
搜索器）的数量，而是按如下方式进行修正::

    总命中数量 = 主搜索器的总命中数量 + 修正值

修正值是指：在融合后的前 ``window_size ÷ 2`` 条结果中，未包含在主搜索器前
``window_size`` 条结果内的文档数量。也就是说，对于不在主搜索器前 ``window_size`` 条结果中、
因语义搜索的结果而进入前列的文档，命中数量会相应增加。
因此，即使是相同的查询，启用与不启用混合搜索时的命中数量也可能不同。

另外，当主搜索器的总命中数量以概算值（下限值）返回时，不会进行此修正。
另外，分面（标签等）的数量会原样采用主搜索器的搜索结果。

由搜索引擎执行融合时（请参阅 :ref:`rank-fusion-engine`\ ），总命中数量和分面数量统计的是关键词搜索与语义搜索两者命中结果的并集。每个搜索器在每个分片上最多提供 ``rank.fusion.pagination_depth`` 条结果，语义搜索器还额外受 ``content_chunker.search.knn.k`` 的限制。因此，同一个查询在切换
``rank.fusion.mode`` 后，命中数量和分面数量都会不同；在小规模索引中，由搜索引擎执行融合时因为加入了语义搜索的命中，数量往往更大。

.. _rank-fusion-collapse:

结果折叠与 Rank Fusion
======================

“折叠重复结果”（ ``result.collapsed`` 、 ``minhash`` 或 ``host`` ；请参阅 :doc:`../admin/general-guide` ）仅应用于主搜索器的查询。语义搜索器的结果不会被折叠。使用混合搜索时，会产生以下影响。

由 |Fess| 执行融合时（ ``rank.fusion.mode=legacy`` ，或搜索引擎无法融合的搜索）：

- 仅由语义搜索找到的文档，即使其主机或相似文档分组已在命中结果中，也会加入融合结果。因此，同一个结果中可能包含同一主机的多条命中。
- ``record_count`` 、页数和搜索日志的命中数量，是主搜索器的数量加上 `对命中数量的影响`_ 中所述的修正值。因此即使使用 ``host`` ，也不是主机的数量。
- 仅由语义搜索找到的命中不带有 ``collapsed_docs_count`` 和 ``collapsed_docs_group`` 。

由搜索引擎执行融合时（请参阅 :ref:`rank-fusion-engine`\ ），折叠在搜索引擎中进行，命中结果和 ``record_count`` 按分组计算。请注意以下几点。

- 命中的 ``collapsed_docs_count`` 也会统计其分组中由语义搜索找到的文档。 ``collapse_group`` 的列表是关键词搜索（不会运行语义搜索器），因此其中的文档可能比命中所示的数量少，对于仅由语义搜索找到的命中则为空。
- 从最后一个分组之后开始的页面（例如来自过期链接）是上文所述空页面的例外：不会返回空结果。 |Fess| 自行对该搜索执行融合，因此该页面不会被折叠。

如果希望折叠后的结果每个分组只有一条命中，则在该用途中请通过 ``rank.fusion.mode=keyword`` 不使用语义搜索（指定了排序方式的搜索本来就只进行关键词搜索），或者选择由搜索引擎执行融合，并在结果的页面范围内使用。

``minhash`` 与已分块的文档
--------------------------

调度器任务 **Content Chunk Vector Indexer**\ （请参阅 :doc:`search-semantic` ）会将文档的文本以多个分块的形式存入 ``content`` ，每个分块在 ``content_minhash_bits`` 中都有各自的相似内容签名。因此，分块内容不同的文档在该字段中有多个值，而按 ``minhash`` 折叠无法按具有多个值的字段分组。当使用 ``minhash`` 的搜索命中此类文档时，无论是否使用混合搜索，搜索引擎都会拒绝折叠：

- 由 |Fess| 执行融合，或搜索仅为关键词搜索时：只有一个分片，或每个分片都包含匹配的文档时，搜索会失败（在 v2 搜索 API 中为 ``400`` 的 ``invalid_request``）；有多个分片时，包含匹配文档的分片会失败，返回的响应中 ``partial`` 为 ``true`` ，且不含这些分片的命中结果。该错误仅以 DEBUG 级别记录。
- 由搜索引擎执行融合时（请参阅 :ref:`rank-fusion-engine`\ ）：折叠也会涵盖语义搜索找到的近邻文档，因此大多数搜索都会命中此类文档，即使有多个分片，也会以 ``400`` 的 ``invalid_request`` 失败。

未命中此类文档的搜索、仅拆分为一个分块或各分块文本相同的文档，以及 ``host`` 均不受影响。当索引中包含已分块的文档时，请选择 ``host`` 或 ``none`` 。

使用示例
========

基本混合搜索
------------

1. 通过关键词搜索计算 BM25 分数
2. 通过语义搜索计算向量相似度
3. 使用 RRF 融合两种结果
4. 生成最终排名

搜索流程::

    User Query
        ↓
    ┌──────────────────┬──────────────────┐
    │  Keyword Search  │ Semantic Search  │
    │    (BM25)        │  (Vector)        │
    └────────┬─────────┴────────┬─────────┘
             ↓                  ↓
         Rank List 1        Rank List 2
             └────────┬─────────┘
                      ↓
              Rank Fusion (RRF)
                      ↓
              Final Ranking

性能注意事项
============

以下关于内存使用和处理时间的说明针对由 |Fess| 执行的融合（``rank.fusion.mode=legacy``\ ，或搜索引擎无法融合的搜索）。
由搜索引擎执行融合时，
|Fess| 只发送一个搜索请求，并且不使用 ``rank.fusion.window_size``\ （请参阅 :ref:`rank-fusion-engine`\ ）。

内存使用
--------

- 由于需要保留多个搜索结果，内存使用量会增加。
- 可使用 ``rank.fusion.window_size`` 限制融合目标的最大数量。主搜索器（排在首位的 ``default`` 搜索器）最多获取 ``window_size`` 条结果，其他搜索器各获取 ``window_size ÷ 搜索器数量`` 条结果（``搜索器数量`` 是包含主搜索器在内的总数，除法会向下取整）。
- 例如，当有 2 个搜索器（``default`` 和 ``semantic_chunk``）且 ``window_size=200`` 时，主搜索器获取 200 条、语义搜索器获取 100 条，因此最多会保留 300 条文档。

::

    # 融合目标的窗口大小
    rank.fusion.window_size=200

.. warning::

   ``rank.fusion.window_size`` 不能低于 ``paging.search.page.max.size × 2``\ 。
   当 ``paging.search.page.max.size`` 为默认值 ``100`` 时，下限即为 ``200``\ ，这与
   ``rank.fusion.window_size`` 的默认值相同。也就是说，\ **在默认配置下无法将 window_size
   设置为小于默认值**\ 。即使设置了更小的值，启动时也会输出 WARN 日志并将其提升至 ``200``\ 。
   若要实际减小该值，需要先降低 ``paging.search.page.max.size``\ ，但这同时也会降低搜索界面和 API 中每页可请求的最大结果数量。

处理时间
--------

- 由于需要执行多次搜索，响应时间会增加。
- 使用 ``rank.fusion.threads`` 设置并行执行的线程数。

::

    # 并行执行的线程数（0 或以下时，使用可用 CPU 核心数 × 3 ÷ 2 + 1）
    rank.fusion.threads=-1

.. note::

   由 |Fess| 执行融合时，主搜索器以外的搜索器最多等待 ``rank.fusion.timeout`` 毫秒（默认
   ``10000``\ ）。届时仍未响应的搜索器会从该次搜索中排除，搜索结果会被标记为部分结果（超时）。
   主搜索器始终会等待至完成。指定 ``0`` 或以下时将无限制地等待。由搜索引擎执行融合时，此设置适用于主搜索器以外的搜索器构建查询的时间（请参阅 :ref:`rank-fusion-engine`\ ）。

搜索器故障时的行为
==================

当任一搜索器因异常而失败时，该搜索器的结果会被视为空，在输出 WARN 日志之后，
仅使用其余搜索器的结果继续进行融合。搜索请求本身不会变成错误，但搜索结果会被标记为部分结果
（搜索 API 响应中的 ``partial`` 为 ``true``\ ）。

但查询语法错误（``InvalidQueryException``）和分页上限超出
（``ResultOffsetExceededException``）除外，它们会直接作为错误返回。
此外，在不进行融合的深层页面（``start`` 大于等于 ``rank.fusion.window_size`` 加上请求的
``offset`` 的位置），主搜索器中发生的异常会直接作为搜索请求的错误返回。

语义搜索器在无法连接到嵌入提供商或嵌入处理失败时（由 |Fess| 执行融合时，向量搜索请求失败时也是如此），
会返回空结果。这种情况下同样不会产生错误，而是仅返回关键词搜索的结果，搜索结果会被标记为部分结果。
在嵌入提供商被判定为不可用期间，每次搜索都会输出不含堆栈跟踪的 WARN 日志。
语义搜索被禁用、没有需要嵌入的词语等原本就不适用语义搜索的搜索，不会成为部分结果。

故障排除
========

搜索结果与预期不符
------------------

**症状**：Rank Fusion 后的结果与预期不符

**检查事项**：

1. 确认 ``searcher`` 字段（请参阅“融合结果的确认”）。如果所有文档都仅为
   ``["default"]``\ ，则说明语义搜索器没有返回结果。还请确认 ``rank.fusion.mode`` 不是 ``keyword`` （默认值）。
2. 确认语义搜索是否被跳过。除了包含短语等搜索语法的查询之外，在排序搜索、位置信息搜索、
   相似文档搜索时，语义搜索器也不会返回结果，仅返回关键词搜索的结果。
   跳过条件的详细信息请参阅 :doc:`search-semantic`\ 。
3. 分别确认各搜索类型的结果
4. 调整 ``rank.fusion.rank_constant`` 的值
5. 仅前 ``rank.fusion.window_size ÷ 2`` 条结果按融合分数排序，其后（默认情况下为第 101 条起）按主搜索器自身的顺序排列其结果。
   此外，在 ``start`` 大于等于 ``rank.fusion.window_size`` 加上请求的 ``offset`` 的页面（默认且未指定 ``offset`` 时为第 201 条起）不会执行融合，仅使用主搜索器进行搜索。
   若希望融合覆盖更多结果，请增大 ``rank.fusion.window_size``\ 。由搜索引擎执行融合时没有这些分界，
   最多 ``rank.fusion.pagination_depth`` 条结果以内的所有页面都会被融合（ ``fusion`` 模式下为 1023 条；请参阅
   :ref:`rank-fusion-engine`\ ）。

搜索缓慢
--------

**症状**：启用 Rank Fusion 时搜索变慢

**解决方法**：

1. 调整 ``rank.fusion.threads``::

       rank.fusion.threads=4

2. 减小 ``rank.fusion.window_size``\ 。但由于不能低于下限
   （``paging.search.page.max.size × 2``），在默认配置下需要将以下两项成对设置::

       paging.search.page.max.size=50
       rank.fusion.window_size=100

   请注意，每页可请求的最大结果数量也会随之下降。设置后需要重启。

3. 由搜索引擎执行融合时，减小 ``rank.fusion.pagination_depth``\ 。请注意，融合结果可以翻页的深度也会随之变浅。设置后需要重启。
   在 ``fusion`` 模式下，只有小于 1023 的值才有效果。

内存不足
--------

**症状**：发生 OutOfMemoryError

**解决方法**：

1. 由 |Fess| 执行融合时，按照“搜索缓慢”中的相同步骤减小 ``rank.fusion.window_size``
2. 增加 JVM 堆大小

参考信息
========

- :doc:`search-semantic` - 语义搜索（内容分块）的配置
- :doc:`scripting-overview` - 脚本概述
- :doc:`search-advanced` - 高级搜索设置
- :doc:`llm-overview` - LLM 集成指南（语义搜索）
