==================================
JSON连接器
==================================

概述
====

JSON连接器提供从本地文件系统上的JSON文件或通过HTTP获取的JSON中
读取数据并注册到 |Fess| 索引的功能。

此功能需要 ``fess-ds-json`` 插件。

支持以下三种格式，默认情况下会根据文件内容自动判断。

- JSON Lines格式（每行一个JSON对象）
- JSON对象数组（无论是格式化后的还是压缩为一行的均可）
- 单个JSON对象

由于记录是逐条读取的，因此即使是较大的数组，也不会将文件全部内容保留在内存中。

.. note::

   通过HTTP获取（ ``urls`` 参数）以及根据记录设置权限，可在15.11及以后版本的 ``fess-ds-json`` 中使用。

前提条件
========

1. 需要安装插件
2. 需要具有JSON文件或API的访问权限
3. 需要了解JSON的结构

插件安装
------------------------

方法1：从管理界面安装

1. 打开“系统”→“插件”
2. 上传JAR文件
3. 重启 |Fess|

方法2：直接放置JAR文件

::

    # 从CodeLibs仓库下载
    wget https://maven.codelibs.org/org/codelibs/fess/fess-ds-json/X.X.X/fess-ds-json-X.X.X.jar

    # 放置
    cp fess-ds-json-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # 或者
    cp fess-ds-json-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

.. note::

   15.8.0及以后版本的JAR文件发布在 `CodeLibs仓库 <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-json/>`_
   ，15.7.0及以前版本位于
   `Maven Central <https://repo1.maven.org/maven2/org/codelibs/fess/fess-ds-json/>`_ 。

配置方法
========

从管理界面的“爬虫”→“数据存储”→“新建”进行配置。

基本设置
--------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 项目
     - 设置示例
   * - 名称
     - Products JSON
   * - 处理程序名称
     - JsonDataStore
   * - 状态
     - 启用

参数设置
----------------

本地文件：

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

多个文件：

::

    files=/var/data/data1.json,/var/data/data2.json
    file_encoding=UTF-8

目录指定：

::

    directories=/var/data/json_dir/
    file_encoding=UTF-8

参数列表
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - 参数
     - 默认值
     - 说明
   * - ``files``
     -
     - 要处理的JSON文件路径（可指定多个：逗号分隔）。将按指定的顺序处理。
   * - ``directories``
     -
     - 包含JSON文件的目录路径（可指定多个：逗号分隔）。
   * - ``recursive``
     - ``false``
     - 是否对 ``directories`` 递归扫描子目录。
   * - ``max_depth``
     - ``10``
     - ``recursive=true`` 时，从各目录向下扫描的层数。指定 ``0`` 时的行为与 ``recursive=false`` 相同。
   * - ``include_pattern``
     -
     - 文件的绝对路径必须完全匹配的正则表达式。
   * - ``exclude_pattern``
     -
     - 文件的绝对路径不得匹配的正则表达式。
   * - ``file_suffixes``
     - ``.json,.jsonl``
     - 作为处理对象的文件后缀（可指定多个：逗号分隔）。不区分大小写。
   * - ``file_encoding``
     - ``UTF-8``
     - 文件的字符编码。
   * - ``format``
     - ``auto``
     - 文档的格式。可选 ``auto``、``jsonl``、``json`` 之一。
   * - ``root_path``
     -
     - 指定读取记录位置的JSON Pointer（例：``/data/items`` ）。

.. note::

   参数名以蛇形命名法（snake_case）书写，但驼峰命名法的拼写（如对应 ``file_encoding`` 的 ``fileEncoding`` 等）同样可以正常使用。

.. note::

   请至少指定 ``files`` 、 ``directories`` 、 ``urls`` 中的一个。
   全部为空时将报错。
   它们并非互斥关系，若指定了多个则全部都会被处理。
   即使同一个文件通过 ``files`` 和 ``directories`` 都能到达，也只会被读取一次。

文件搜索顺序
~~~~~~~~~~~~~~~~~~

- 通过 ``files`` 指定的文件将按指定的顺序处理。
- 在 ``directories`` 下找到的文件将按更新时间从旧到新的顺序处理。
- 通过 ``files`` 指定的文件会先于 ``directories`` 下的文件被处理。

通过 ``file_suffixes`` 进行的筛选也适用于通过 ``files`` 直接指定的文件。
后缀不匹配的文件会在日志中输出原因后被跳过。

当 ``files`` 或 ``directories`` 无法完整读取时，爬取会失败：路径不存在、在 ``files`` 中指定了目录、在 ``directories`` 中指定了文件、无法列出目录内容、无法读取文件，或者文件或记录无法解析。这些情况都会记录到失败URL中，其余内容仍会继续读取。之前爬取登记的文档会保留。空目录不算失败。

``format``
----------

``auto`` 会读取文档开头，并根据其语法判断格式。无论是三种格式中的哪一种，只要文件书写正确，就能通过这种方式判断出来。

需要明确指定 ``format=jsonl`` 的情况，是文件为JSON Lines格式，且开头附近的行可能已损坏时（例如横幅行、进度日志、传输中途中断的记录等）。
这是因为自动判别需要跳过这类行才能做出判断。

此设置还决定了错误记录的影响范围。

- **JSON Lines格式**：由于每行都是独立解析的，因此错误行的代价仅限于该行本身。
  失败会以 ``<文件的绝对路径>@<行号>`` 为键记录到失败URL中，之后会从下一行继续处理。
- **其他格式**：由于是作为令牌流读取的，一次失败可能会连累后续的记录。
  在对象中途中断的文档无法恢复，若连续失败达到一定次数，该文件会输出警告并被中止处理。

``root_path``
-------------

若指定指向嵌套数组的JSON Pointer，则该元素会被注册为记录。

::

    root_path=/data/items

.. code-block:: json

    { "meta": { "count": 2 }, "data": { "items": [ { "id": "1" }, { "id": "2" } ] } }

- 若指向数组，则每个元素对应一条记录。
- 若指向对象，则该对象即为一条记录。
- 若未匹配到任何位置，则不会报错，记录数为0。
- 可以使用JSON Pointer的转义（ ``~1`` 表示 ``/`` 、 ``~0`` 表示 ``~`` ）。

``root_path`` 的优先级高于 ``format`` 。这是因为通过JSON Pointer到达的文档不会按行读取，若与 ``format=jsonl`` 同时指定，日志中会输出相应的警告。

.. warning::

   ``root_path`` 必须以 ``/`` 开头。如果像 ``data/items`` 那样遗漏了开头的 ``/`` ，将无法作为JSON Pointer解析，导致整个数据存储配置报错。
   此时失败URL记录的不是参数名而是数据存储配置本身，因此需要根据日志中的
   ``JSON Pointer expression must start with '/'`` 来判断是哪个参数导致的问题。

.. note::

   如果不指定 ``root_path`` ，而直接读取记录跨多行格式化的文档（即包含元信息和数组的所谓包装器格式），系统会尝试按行解析，导致无法获取预期的记录并记录失败。
   对于此类文档，请务必指定 ``root_path`` 。

从URL获取（ ``urls`` ）
------------------------

指定像REST API这样返回JSON的URL后，将读取响应并进行注册。

::

    urls=https://api.example.com/v1/articles
    auth_type=bearer
    bearer.token=xxxxxxxx
    paging.type=cursor
    paging.next_pointer=/meta/next_cursor
    root_path=/data

各URL使用 ``GET`` 获取。多个URL用逗号分隔（查询字符串中的逗号不作为分隔符）。
``format`` 、 ``root_path`` 、 ``file_encoding`` 同样适用于响应。

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - 参数
     - 默认值
     - 说明
   * - ``urls``
     -
     - ``http`` / ``https`` 的URL（可指定多个：逗号分隔）。URL中不能指定用户名。
   * - ``auth_type``
     - ``none``
     - ``none`` 、 ``bearer`` 、 ``basic`` 、 ``api_key`` 之一。
   * - ``bearer.token``
     -
     - ``bearer`` 使用的令牌。
   * - ``basic.username`` 、 ``basic.password``
     -
     - ``basic`` 使用的用户名和密码。
   * - ``api_key.header`` 、 ``api_key.token``
     -
     - ``api_key`` 使用的请求头名称，以及通过该请求头发送的密钥。
   * - ``header.<名称>``
     -
     - 要添加的请求头。
   * - ``paging.type``
     - ``none``
     - ``none`` 、 ``page`` 、 ``offset`` 、 ``cursor`` 、 ``link`` 之一。
   * - ``paging.page_param`` 、 ``paging.start``
     - ``page`` 、 ``1``
     - ``page`` 方式的查询参数名和起始页码。
   * - ``paging.offset_param`` 、 ``paging.limit_param`` 、 ``paging.limit``
     - ``offset`` 、 ``limit`` 、 ``100``
     - ``offset`` 方式的查询参数名和每页条数。
   * - ``paging.cursor_param``
     - ``cursor``
     - ``cursor`` 方式中传递游标的查询参数名。
   * - ``paging.next_pointer``
     -
     - 指向下一个游标（ ``cursor`` 方式中必填）或下一个URL（ ``link`` 方式）的JSON Pointer。在 ``link`` 方式中省略时，使用 ``rel="next"`` 的 ``Link`` 响应头。
   * - ``paging.max_pages``
     - ``10000``
     - 页数超过此值时视为失败。
   * - ``max_retry_count``
     - ``3``
     - 对 ``429`` 或 ``5xx`` 响应进行重试的次数。按照 ``Retry-After`` 等待（最长60秒）。
   * - ``connection_timeout`` 、 ``read_timeout``
     - ``10000`` 、 ``30000``
     - 超时时间（毫秒）。

- ``page`` 和 ``offset`` 在收到没有记录的响应时结束。
- ``cursor`` 和 ``link`` 在没有下一个值时结束。
- 不会请求协议、主机或端口不同的下一页URL。也不会跟随重定向。
- ``urls`` 中的所有URL都会发送相同的认证信息和 ``header.*`` 。
  请仅指定允许向其发送这些信息的服务器。
- 请将凭据指定在 ``bearer.token`` 、 ``basic.password`` 或 ``api_key.token`` 中。使用这些名称的参数会由
  |Fess| 进行加密。脚本中无法引用 ``urls`` 、 ``header.*`` 、 ``auth_type`` 、 ``basic.*`` 、 ``bearer.*`` 、 ``api_key.*`` 。
- 不支持增量获取、OAuth和 ``POST`` 。也没有代理设置。

获取失败时
~~~~~~~~~~

在以下情况下，该数据存储配置的爬取将失败。

- 响应状态不是 ``2xx``
- 响应为空或无法解析
- ``root_path`` 未匹配到任何内容
- 超过了 ``paging.max_pages``

原因会以去除查询字符串后的URL记录到失败URL中。其他URL的读取会继续进行。
在 |Fess| 15.11及以后版本中，之前的爬取所注册的文档会保留。
在更早的版本中，本次未读取到的文档会被删除。

.. note::

   在 ``page`` 或 ``offset`` 方式中，对于在最后一页之后返回 ``404`` 的API，
   或不再返回 ``root_path`` 的键本身的API，爬取会因此原因而失败。

使用记录中的权限
----------------

如果记录中包含用户或组的名称，可以将其用作文档的权限。
文件和URL均可使用。

::

    role.user_pointer=/acl/users
    role.group_pointer=/acl/groups
    default_permissions={role}admin

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 参数
     - 说明
   * - ``role.user_pointer`` 、 ``role.group_pointer``
     - 指向各记录内（ ``root_path`` 之下）的名称或名称数组的JSON Pointer。
   * - ``default_permissions``
     - 类似 ``{role}admin`` 的权限（逗号分隔）。会添加到 ``json.roles`` 。仅在指定了上述任一参数时使用。

插件本身不设置权限，而是将其作为 ``json.roles`` 提供给脚本。
要应用这些权限，请在脚本中指定以下行。

::

    role=json.roles

``json.roles`` 包含以下内容：

- Pointer所指向的记录中的用户名和组名
- ``default_permissions``
- 数据存储配置的 **权限** 栏

.. warning::

   请从 **权限** 栏中删除 ``{role}guest`` 。新建的数据存储配置默认填有该值，
   它会与该栏的其他值一样被添加到 ``json.roles`` ，因此在删除之前，无需登录即可搜索到所有文档。

如果没有任何脚本值引用 ``json.roles`` ，文档的权限只有 **权限** 栏的值，
Pointer和 ``default_permissions`` 不起作用。

名称必须与 |Fess| 用于识别用户和组的名称一致。
对象以及包含反斜杠的名称会输出警告并被跳过。
没有名称的记录只会设置 ``default_permissions`` 和 **权限** 栏的权限，如果两者都为空，
则该文档不会显示在搜索结果中。如果在 ``default_permissions`` 中指定 ``{role}guest`` ，
无需登录即可搜索到所有文档。

.. warning::

   即使更改了权限，旧版本的文档也未必会立即删除。由于权限是文档ID的一部分，
   发生变更的记录会作为新文档注册，而旧文档在有效期（清理周期，
   默认为3天）届满之前，仍可按以前的权限被搜索到。在首次使用 ``json.roles`` 之前
   注册的文档（通常带有 ``{role}guest`` ）也是如此。

   如果脚本使用 ``json.roles`` ，且数据存储配置只读取 ``urls`` ，
   则在配置中未指定该参数时，会设置 ``keep_expires_docs=false`` 。
   因此，正常结束的爬取会删除本次未重新注册的文档
   （包括在脚本中处理失败的记录的文档）。

   使用 ``files`` 或 ``directories`` 时不会设置该参数。如果自行指定 ``keep_expires_docs=false`` ，效果相同。

脚本设置
--------------

各字段的值通过引用JSON对象各字段的值来构建。
JSON对象的顶层字段在脚本中可作为 **无前缀的变量**
直接引用（不加 ``data.`` 等前缀）。

简单的JSON对象：

::

    url="https://shop.example.com/product/" + id
    title=name
    content=description
    digest=description
    host="shop.example.com"
    site="shop.example.com"

嵌套的对象可作为map引用，嵌套的数组可作为list引用：

::

    url="https://example.com/product/" + id
    title=product.name
    content=product.description
    price=product.pricing.amount
    first_tag=tags[0]

可用字段
~~~~~~~~~~~~~~~~~~~~

- ``<字段名>`` - 通过名称直接引用JSON对象的顶层字段
- ``<父>.<子>`` - 嵌套对象的字段
- ``<数组>[<索引>]`` - 数组元素
- ``<数组>.<方法>`` - 所传入的 ``java.util.List`` 的方法（如 ``size()`` ）。
  ``join()`` 、 ``map()`` 等 JavaScript 数组方法在其上\ **不可用**
  （参见“数组合并”）

.. note::

   若字段的值为 ``null`` ，则该字段不会被注册到文档中。

.. note::

   在 |Fess| 15.9 中，内置脚本引擎变为JavaScript。
   Groovy作为 ``fess-script-groovy`` 插件提供。
   要使用的引擎通过数据存储的参数 ``script_type`` 指定（如 ``script_type=javascript`` ）。省略时使用 ``groovy`` 。
   上述示例中简单的引用和字符串拼接在两种引擎中的行为相同，但除此之外的写法因引擎而异。

注意事项
========

名称与 ``app.encrypt.property.pattern`` 匹配的参数（默认情况下以 ``password`` 、
``passphrase`` 、 ``key`` 、 ``token`` 、 ``secret`` 结尾的参数，不区分大小写），从脚本中引用时会得到 ``null`` 。
这是为了防止写在数据存储参数中的凭据被复制到索引的字段中。

若记录一侧存在同名字段，则与其他参数一样，以记录一侧的值优先。

.. note::

   匹配判定是对参数名区分大小写的完全匹配。
   ``access_token`` 属于匹配对象，但驼峰命名法的 ``accessToken``
   不属于匹配对象。若需要在参数中写入凭据，请使用蛇形命名法（snake_case）书写。

参数错误与报错
==========================

若为 ``format`` 、 ``include_pattern`` 、 ``exclude_pattern`` 指定了无法使用的值，或 ``urls`` 、认证、 ``paging.*`` 、 ``role.*`` 、 ``default_permissions`` 的设置有误，则爬取会在读取数据之前失败，并记录失败URL（例： ``JsonDataStore:format`` ）。
``urls`` 、认证、 ``paging.*`` 的错误记录为 ``JsonDataStore:urls`` ，
``role.*`` 和 ``default_permissions`` 的错误记录为 ``JsonDataStore:role`` 。

若为 ``max_depth`` 指定了非数值，则会在记录到日志后使用默认值。

.. note::

   数据存储的爬取即使一个目标都未能获取到，作为作业也会正常结束。若获取的数量与预期不符，请确认索引中的文档数、失败URL，以及 ``fess-crawler.log`` 。

使用示例
========

产品目录
------------

参数：

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

脚本：

::

    url="https://shop.example.com/product/" + product_id
    title=name
    content=description
    digest=category
    host="shop.example.com"
    site="shop.example.com"

保存API响应的文件
--------------------------------

参数：

::

    files=/var/data/response.json
    root_path=/data/items

脚本：

::

    url="https://example.com/item/" + id
    title=title
    content=body
    host="example.com"
    site="example.com"

递归处理目录
------------------------------

参数：

::

    directories=/var/data/exports
    recursive=true
    max_depth=3
    include_pattern=.*\.jsonl
    file_encoding=UTF-8

脚本的高级使用示例
========================

条件处理
------------

各字段作为独立的表达式进行求值。条件值使用三元运算符：

::

    url=status == "published" ? "https://example.com/product/" + id : null
    title=status == "published" ? name : null
    content=status == "published" ? description : null
    price=status == "published" ? price : null

数组合并
----------

::

    url="https://example.com/article/" + id
    title=title
    content=content
    tags=tags != null ? java.lang.String.join(", ", tags) : ""
    categories=categories != null ? Java.from(categories).map(c => c.name).join(", ") : ""

.. note::

   JSON 数组以 ``java.util.List`` 、嵌套的 JSON 对象以 ``java.util.Map`` 的形式传递给脚本，而不是 JavaScript 的数组或对象。因此其上不存在 JavaScript 的数组方法，
   ``tags.join(", ")`` 会以 ``TypeError: tags.join is not a function`` 失败，该字段不会被注册。
   连接字符串列表时请使用 ``java.lang.String.join()`` ；需要 ``map()`` 等数组方法时，请先用 ``Java.from()`` 转换为 JavaScript 数组。
   索引访问（ ``categories[0]`` ）和嵌套对象的属性访问（ ``.name`` ）由 Java 互操作提供，可按原样使用。

设置默认值
------------------

::

    url="https://example.com/item/" + id
    title=title || "无标题"
    content=description || summary || "无描述"
    price=price || 0

日期格式化
------------------

::

    url="https://example.com/post/" + id
    title=title
    content=body
    created=created_at
    last_modified=updated_at

数值处理
----------

::

    url="https://example.com/product/" + id
    title=name
    content=description
    price=parseFloat(price)
    stock=parseInt(stock_quantity, 10)

``parseFloat`` 和 ``parseInt`` 都会返回浮点数，OpenSearch 会据此创建 ``float`` 类型的字段。请在首次爬取之前，在索引映射中定义 ``price``\ （ ``double`` 类型）和 ``stock``\ （ ``long`` 类型）。步骤请参见 :ref:`search-custom-field-facet-sort-range`\ 。

故障排除
======================

找不到文件
----------------------

**症状**：日志中输出 ``... does not exist.`` 、 ``... is not a file.`` 、
``... is skipped because its suffix is not one of ...``

**确认事项**：

1. 确认文件路径是否正确
2. 确认文件是否存在
3. 确认文件后缀是否与 ``file_suffixes`` （默认为 ``.json`` 或 ``.jsonl`` ）相匹配
4. 确认 |Fess| 的运行用户是否具有读取权限

JSON解析错误
--------------

**症状**：日志中输出 ``Failed to parse ...`` 或 ``Failed to read ...`` ，或记录了失败URL

**确认事项**：

1. 验证文件是否为有效的JSON

   ::

       # 若为JSON Lines格式，验证每行是否为有效的JSON对象
       cat data.jsonl | jq -c .

       # 若为数组或单个对象
       jq . data.json

2. 确认字符编码是否正确
3. 确认文件是否中途被截断
4. 确认是否包含注释（JSON标准不允许注释）

无法获取数据
--------------------

**症状**：爬取成功但文档数为0

**确认事项**：

1. 若指定了 ``root_path`` ，请确认该JSON Pointer是否与文档结构相符（不相符时不会报错，而是文档数为0）
2. 确认是否因 ``include_pattern`` 、 ``exclude_pattern`` 、 ``file_suffixes`` 而将目标全部排除在外。此时日志中会输出 ``No sources to process``
3. 确认脚本设置是否正确（字段引用是否未带 ``data.`` 前缀）
4. 确认字段名是否正确（含大小写）
5. 确认 ``url`` 是否已构建成功。若 ``url`` 为空，则每条记录都会失败

出现乱码
------------

**症状**：注册的文档中字符出现乱码

若在 ``file_encoding`` 中指定了实际存在但错误的编码，不会报错，而是会以乱码状态注册。请确认文件的实际编码。
若指定了不存在的编码名称，则会按文件记录失败URL。

大型JSON文件
------------------

**症状**：内存不足或超时

由于记录是逐条读取的，文件的整体大小不会直接影响内存使用量。
但是，当单条记录极大，或索引注册的负荷较高时，可能会出现问题。

**解决方法**：

1. 将JSON文件分割成多个
2. 增加 |Fess| 的堆大小

参考信息
========

- :doc:`ds-overview` - 数据存储连接器概述
- :doc:`ds-csv` - CSV连接器
- :doc:`ds-database` - 数据库连接器
- :doc:`../../admin/dataconfig-guide` - 数据存储配置指南
- `JSON (JavaScript Object Notation) <https://www.json.org/>`_
- `JSON Lines <https://jsonlines.org/>`_
- `JSON Pointer (RFC 6901) <https://datatracker.ietf.org/doc/html/rfc6901>`_
- `jq - JSON processor <https://stedolan.github.io/jq/>`_
