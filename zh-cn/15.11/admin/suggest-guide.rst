============
建议词
============

概述
====

建议词页面用于管理关键词建议中显示的词汇。

管理方法
========

显示方法
--------

要打开下图所示的建议词列表页面，请点击左侧菜单中的 [建议 > 建议词]。

|image0|

如需删除词汇，请点击对应词类型的删除按钮，此时会显示确认对话框。


词类型
::::::

- 全部：所有已注册的词汇
- 文档：从已索引的文档生成的词汇
- 搜索词：从搜索日志生成的词汇

词数
::::

已注册的词汇数量

.. note::
   删除“全部”类型的词汇后，追加词汇仍会保留在建议中：删除后会立即根据追加词汇的配置重新注册。要停止建议某个追加词汇，请在 [建议 > 提升词] 中删除其配置（参见 :doc:`elevateword-guide`）。

从文档生成的建议候选词
======================

“Suggest Indexer”作业会根据已索引文档中的词语生成建议候选词。15.10 新增了以下两个处理：

- 复合词：根据日语分析器返回的词性，将相邻名词的连续序列（ ``新型コロナ`` 、 ``健康診断`` ）作为一个候选词添加。仅使用由 2 到 ``fess.suggest.compound.max.tokens`` 个词元组成、且不超过 ``fess.suggest.compound.max.length`` 个字符的序列，不会生成较长序列的一部分。序列中的各个词语仍然各自作为候选词。对于其分析器不返回词性的语言的文档，不会生成复合词。
- 片段排除：仅由促音和长音符号组成的词（ ``ッ`` 、 ``ー`` ）、不含字母或数字的词（符号、表情符号），以及不构成词语的形容词活用形（ ``なかっ`` 、 ``大き`` ）不会成为候选词。在语言为 ``ja`` 或未设置的文档中，单个 ASCII 字母或数字、单个平假名或片假名也不会成为候选词。来自搜索日志的候选词仅按前两条规则排除，因此会保留 ``ai`` 和 ``月`` 这样的短搜索词。

以下系统属性可以更改此行为。

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - 属性
     - 默认值
     - 说明
   * - ``fess.suggest.compound.enabled``
     - ``true``
     - 生成复合词。``true`` （不区分大小写）以外的值会将其禁用。
   * - ``fess.suggest.compound.max.tokens``
     - ``5``
     - 复合词的最大词元数。小于 2 的值或非数字的值将使用默认值。
   * - ``fess.suggest.compound.max.length``
     - ``20``
     - 复合词的最大字符数。大于 30 的值按 30 处理。0 及以下的值或非数字的值将使用默认值。
   * - ``fess.suggest.compound.break.chars``
     - 括号 ``()[]{}<>`` 及其全角和日文形式（ ``（）［］｛｝＜＞〈〉《》「」『』【】〔〕`` ）
     - 用于分隔复合词的字符，值中的每个字符各为一个分隔字符。包含其中任一字符的词元不会放入复合词，序列会在其前后被分隔。指定的值会替换默认值，而不是追加到默认值。空值表示没有分隔字符。
   * - ``fess.suggest.compound.break.tokens``
     - ``ら``
     - 用于分隔复合词的词元表层形式，以逗号分隔（例如 ``ら,たち,等`` ）。表层形式与其中之一完全一致（区分大小写）的词元，与包含分隔字符的词元同样处理。指定的值会替换默认值。空值表示没有分隔词元。
   * - ``fess.suggest.fragment.filter.enabled``
     - ``true``
     - 排除上述片段。设为 ``false`` （ ``true`` 以外的任何值）时，除形容词活用形的规则外，所有规则都会被禁用，包括后面两个属性的规则。无论此值如何，复合词两端的符号都会被去除。
   * - ``fess.suggest.fragment.inflection.enabled``
     - ``true``
     - 排除不构成词语的形容词活用形（ ``なかっ`` 、 ``大き`` 、 ``難し`` ）。它不依赖于 ``fess.suggest.fragment.filter.enabled``；``true`` 以外的任何值都会将其禁用。
   * - ``fess.suggest.fragment.latin.short.enabled``
     - ``false``
     - 设为 ``true`` 时，也会排除由 2 个 ASCII 字母或数字组成的词（ ``jp``，以及 ``ai`` ）。仅在 ``fess.suggest.fragment.filter.enabled`` 启用时使用。
   * - ``fess.suggest.fragment.single.han.enabled``
     - ``false``
     - 设为 ``true`` 时，也会排除单个汉字（ ``月`` ）。仅在 ``fess.suggest.fragment.filter.enabled`` 启用时使用。

复合词和形容词活用形的判定会针对每个文本块向分析器额外发送一次请求。只有当 ``fess.suggest.compound.enabled`` 和 ``fess.suggest.fragment.inflection.enabled`` 都被禁用时，才不会发送该请求。

请将这些属性作为 JVM 选项添加到 ``FESS_JAVA_OPTS``：在 ``bin/fess.in.sh`` （Windows 上为 ``bin\fess.in.bat`` ）中添加，或者在 Docker 中添加到容器的环境变量 ``FESS_JAVA_OPTS``。

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.suggest.compound.max.length=15"

这些属性在 |Fess| 启动时读取。修改后，请重启 |Fess| 并运行“Suggest Indexer”作业，以更新建议候选词。添加搜索日志候选词的 Web 应用程序，以及作为独立进程运行的“Suggest Indexer”作业都会读取这些属性；|Fess| 会将 Web 应用程序的 ``-Dfess.suggest.*`` 选项传递给该进程。

要恢复 15.9 的候选词，请同时设置 ``-Dfess.suggest.compound.enabled=false`` 、 ``-Dfess.suggest.fragment.filter.enabled=false`` 和 ``-Dfess.suggest.fragment.inflection.enabled=false`` 这三项（参见 :ref:`upgrade-1510-suggest-candidates`）。


.. |image0| image:: ../../../resources/images/zh-cn/15.11/admin/suggest-1.png

