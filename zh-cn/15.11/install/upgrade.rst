====================
升级步骤
====================

本页面说明将 |Fess| 从旧版本升级到最新版的步骤。

.. warning::

   **升级前的重要注意事项**

   - 升级前必须获取备份
   - 强烈建议在测试环境提前验证升级
   - 升级期间服务会停止，请设置适当的维护时间
   - 根据版本不同，配置文件的格式可能已更改

支持版本
============

本升级步骤支持以下版本之间的升级：

- |Fess| 14.x → |Fess| 15.11
- |Fess| 15.x → |Fess| 15.11

.. important::

   |Fess| 14.x 对应 OpenSearch 2.x 系列，\ |Fess| 15.11 对应 OpenSearch 3.10.1。由于 |Fess| 专用的 OpenSearch 插件必须与 OpenSearch 版本完全一致，因此从 14.x 升级时，也必须同时对 OpenSearch 进行主版本升级。请参阅 :ref:`upgrade-opensearch`。

.. note::

   如果从更旧的版本（13.x 及更早）升级，可能需要逐步升级。详情请确认发布说明。

升级前的准备
====================

确认版本兼容性
--------------------

请确认升级目标版本与当前版本的兼容性。

- `发布说明 <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - |Fess| 15.11 的系统要求（Java、OpenSearch 版本）

计划停机时间
----------------

升级工作需要停止系统。请考虑以下因素计划停机时间：

- 备份时间：10分钟 ~ 数小时（取决于数据量）
- 升级时间：10 ~ 30分钟
- 运行确认时间：30分钟 ~ 1小时
- 预留时间：30分钟

**推荐维护时间**：总计 2 ~ 4小时

步骤 1：数据备份
==============================

升级前，请备份所有数据。

备份配置数据
----------------------

1. **从管理界面备份**

   登录管理界面，点击“系统信息”→“备份”。

   备份页面按条目列出以下配置数据。点击各行下载（不是单个 ZIP 文件，而是按条目分别下载的独立文件。由于没有批量下载功能，需要将所需项目逐一下载）。

   - ``fess_basic_config.bulk`` - 配置索引（爬取设置、调度器、标签、关键词匹配、角色、Web/文件认证等 19 个索引）
   - ``fess_config.bulk`` - 除上述 19 个索引外，还包含爬取信息、失败 URL、作业日志、缩略图队列等运行时数据，共 25 个索引（15.8 及之前；15.9 增加了保存用户标签的
     ``tag_type`` 索引，共 26 个；15.10 增加了 ``session`` 索引，``fess_config`` 别名下共 27 个；15.11 在别名之外创建该索引，共 26 个；文件中不含任何会话记录，请参阅 :ref:`用于会话的 fess_config.session 索引 <upgrade-1510-session-index>`）
   - ``fess_user.bulk`` - 用户、角色、群组
   - ``system.properties`` - 包含通用设置的系统设置
   - ``fess.json`` - 索引设置（分片数、\ ``index.knn`` 等）
   - ``doc.json`` - 文档映射（字段定义）

   .. note::

      ``fess_config.bulk`` 包含 ``fess_basic_config.bulk``。作为升级前的配置备份，\ ``fess_basic_config.bulk``、\ ``fess_user.bulk``、
      ``system.properties`` 这 3 个文件就已足够。但是，如果备份来源为 15.9 或更高版本且使用了用户标签，由于保存用户标签的 ``tag_type`` 索引不包含在 ``fess_basic_config.bulk`` 中，请同时下载 ``fess_config.bulk``\ （参见 :doc:`../admin/tagtype-guide`）。

   .. note::

      搜索日志、点击日志等日志数据（``search_log.ndjson``、``click_log.ndjson``、
      ``favorite_log.ndjson``、``user_info.ndjson``；15.9 中还会显示 ``chat_log.ndjson``）也可从同一页面下载。如果仅备份配置，则不需要下载这些文件。另外，这些 ``*.ndjson`` 文件无法通过备份页面的上传功能重新导入恢复（请参阅“回滚步骤”）。

2. **备份配置文件**

   ZIP 版::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   使用 Windows ZIP 版时，请复制 ``app\WEB-INF\conf\system.properties``、``app\WEB-INF\classes\fess_config.properties`` 和 ``bin\fess.in.bat``\ （如果编辑过 ``bin\service.bat``，也请一并复制）。

   RPM 版::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   DEB 版::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess``\ （RPM 版）和 ``/etc/default/fess``\ （DEB 版）是用于指定 ``FESS_PORT``、\ ``FESS_HEAP_SIZE``、\ ``SEARCH_ENGINE_HTTP_URL``、
      ``FESS_DICTIONARY_PATH`` 等内容的环境变量文件。
      ZIP 版中与之对应的设置位于 ``bin/fess.in.sh``\ （Windows 上为 ``bin\fess.in.bat``）。

3. **定制的配置文件**

   如有定制的配置文件，也请备份::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/
       $ cp /path/to/fess/lib/classes/tomcat_config.properties /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` 是 |Fess| 本体（Web）进程的日志配置。爬虫等子进程使用各自独立的文件（例如 ``app/WEB-INF/env/crawler/resources/log4j2.xml`` 等，\ ``crawler``、\ ``suggest``、
      ``thumbnail``、\ ``chunk`` 共 4 个），如果修改过这些文件，请一并备份。

   RPM/DEB 版::

       $ sudo cp /etc/fess/tomcat_config.properties /etc/fess/logging.properties /backup/
       $ sudo cp /usr/share/fess/app/WEB-INF/classes/log4j2.xml /backup/log4j2.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/crawler/resources/log4j2.xml /backup/log4j2-crawler.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/suggest/resources/log4j2.xml /backup/log4j2-suggest.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/thumbnail/resources/log4j2.xml /backup/log4j2-thumbnail.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/chunk/resources/log4j2.xml /backup/log4j2-chunk.xml

   软件包升级会替换这些 ``log4j2.xml``，且不保留副本。

备份索引数据
------------------------------

备份 OpenSearch 的索引数据。

方法 1：使用快照功能（推荐）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

使用 OpenSearch 的快照功能备份索引。

.. note::

   要注册文件系统仓库（``fs``），需要事先在 OpenSearch 的 ``opensearch.yml`` 的
   ``path.repo`` 中指定备份目标目录，并重启 OpenSearch。

1. 配置仓库::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. 创建快照::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. 确认快照::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

RPM/DEB 版还请保存恢复时需要的词典目录（``configsync.config_path``）：``sudo cp -a /etc/opensearch/dictionary /backup/``。如果 ``configsync.config_path`` 指向其他目录，请复制该目录。

方法 2：整体备份目录
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

停止 OpenSearch 后，备份数据目录。

RPM/DEB 版::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch /etc/opensearch/dictionary
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

第三条命令用于检查归档文件：如果没有输出以 ``var/lib/opensearch/nodes/`` 开头的路径，请重新创建归档文件。

软件包版的 OpenSearch 直接把数据存放在 ``/var/lib/opensearch`` 中，因此用本指南以前给出的命令（``/var/lib/opensearch/data``）创建的归档文件不包含任何索引数据。如果 ``path.data`` 或 ``configsync.config_path`` 不同，请替换为实际路径。如果 ``/etc/opensearch/dictionary`` 不存在（例如按照 15.7 或更早版本的指南安装时），请从命令中去掉该路径。

使用 ZIP 版时，请保存 OpenSearch 目录中的 ``data`` （如果是通过 ``bin/fess-setup`` 安装的，该目录位于 |Fess| 的 ``opensearch/`` 下）以及词典目录（``configsync.config_path``；通过 ``bin/fess-setup`` 安装时为 ``config/dictionary``）。

ZIP 版（Linux / macOS）::

    $ kill <opensearch_pid>
    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz -C /path/to/opensearch data config/dictionary
    $ /path/to/opensearch/bin/opensearch -d

使用 Windows ZIP 版时，请停止 OpenSearch 后按如下方式复制::

    C:\> robocopy C:\path\to\opensearch\data C:\backup\opensearch-data-<YYYYMMDD> /E
    C:\> robocopy C:\path\to\opensearch\config\dictionary C:\backup\opensearch-dictionary-<YYYYMMDD> /E

Docker 版的备份
---------------------

OpenSearch 的数据保存在 Docker 卷中。\ ``compose-opensearch3.yaml`` 中定义了用于索引数据的 ``search01_data`` 和用于词典文件的 ``search01_dictionary``
共 2 个卷。

.. note::

   实际的卷名会附加 Compose 项目名称（默认为放置 Compose 文件的目录名）作为前缀。请使用以下命令确认准确的卷名::

       $ docker volume ls

停止容器后，备份卷。\ ``docker run`` 的 ``-v`` 需要指定包含前缀的实际卷名::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   如果在 ``-v`` 中指定不带前缀的 ``search01_data``，Docker 不会引用现有卷，而是会新建一个同名的空卷。命令不会报错，且会生成内容为空的归档文件，看起来就像是已经完成了备份。

.. note::

   |Fess| 本体（``fess01``）的容器没有专用卷，因此备份对象仅为上述 2 个卷。但是，从管理界面更改的通用设置以及从管理界面安装的插件仅保存在容器内部，重新创建容器后会丢失。请通过 Compose 文件的 ``FESS_JAVA_OPTS`` 或 ``FESS_PLUGINS`` 指定这些内容以实现持久化。

步骤 2：停止当前版本
================================

.. _upgrade-dictionary-paths:

**停止 OpenSearch 之前：词典文件位于配置目录之外的情况**

仅当您使用 TAR.GZ/ZIP 版或 RPM/DEB 版，且按照 15.7 及以前的安装步骤将 ``configsync.config_path`` 指向了 OpenSearch 配置目录之外（ ``/var/lib/opensearch/data/config/`` 或 OpenSearch 的 ``data/config/`` ）时，才需要执行本节。Docker 版将词典文件放在配置目录中，不受影响。

现有索引的设置中保存了每个词典文件的路径。OpenSearch 3.8.0 及以上版本无法打开路径位于配置目录之外的索引，索引会因 ``Resource path must be inside config directory`` 错误一直处于 red 状态。由于新的 OpenSearch 也拒绝修改这些路径，请在旧的 OpenSearch 仍在运行时修改。

1. 使用下面的命令停止 |Fess| ，保持 OpenSearch 运行。

2. 将词典文件复制到 OpenSearch 配置目录下的 ``dictionary/`` 。RPM/DEB 版::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   ZIP 版::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. 列出使用旧目录的索引。将 ``OLD`` 设置为旧目录，即创建这些索引时 ``FESS_DICTIONARY_PATH`` 的值（包含末尾的斜杠）。在 Windows 上，该值位于 ``bin\fess.in.bat`` 的 ``-Dfess.dictionary.path`` 行。 ``NEW`` 是相对于 OpenSearch 配置目录的路径。这些命令需要 bash 或 zsh shell 以及 ``curl`` 和 ``jq`` ::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. 修改路径。每个索引会依次关闭、更新并重新打开，每个请求都返回 ``"acknowledged":true`` ::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   再次执行第 3 项的命令，应当没有任何输出。如果设置修改请求被拒绝，索引会以旧路径重新打开，请排除原因后重新执行第 4 项。如果 ``GET /_cat/indices`` 显示某个索引为 ``close`` ，请发送 ``POST /<index>/_open`` 。

5. 停止 OpenSearch，继续升级。在新的 |Fess| 运行之前请不要修改词典，因为按旧的设置，修改内容仍会写入旧目录，而这些索引已不再读取该目录。ZIP 版请在安装新的 OpenSearch 之后，将旧 OpenSearch 的 ``config/dictionary/`` 复制到新 OpenSearch 的相同位置。如果不恢复数据就回到旧的 OpenSearch，由于索引现在读取新目录中的文件，请将 ``configsync.config_path`` 和 ``FESS_DICTIONARY_PATH`` 设置为新目录。

**如果已经启动了 OpenSearch 3.8.0 及以上版本，且这些索引处于 red 状态**

在该状态下无法修改路径。请从步骤 1（方法 1）创建的快照中指定新路径进行恢复。保持 |Fess| 停止，并先移动词典目录（步骤 4 的第 3 项）：词典文件必须位于配置目录下的 ``dictionary/`` ， ``configsync.config_path`` 必须指向该目录，并且在修改后已重启 OpenSearch。快照仓库 ``fess_backup`` 必须已注册。在 ``OLD`` 仍设置为旧目录（而不是新目录）的情况下执行上面第 3 项的命令，然后执行::

    $ while read -r index; do
        curl -s "http://localhost:9200/_snapshot/fess_backup/snapshot_1" \
          | jq -e --arg index "$index" '.snapshots[0] | .state == "SUCCESS" and ((.indices | index($index)) != null)' > /dev/null \
          || { echo "$index: not in the snapshot"; continue; }
        curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
          | jq -c --arg old "$OLD" --arg new "$NEW" --arg index "$index" \
            'select($old != "" and $new != "") | {indices: $index, include_global_state: false, index_settings: (.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old)))} | select(.index_settings != {})' > restore.tmp
        [ -s restore.tmp ] || { echo "$index: skipped"; continue; }
        mv restore.tmp "restore-$index.json"
        curl -X DELETE "http://localhost:9200/$index"
        curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-$index.json"
      done < indices.txt

这些命令会对每个索引将请求保存到 ``restore-<index>.json`` ，删除该索引并从快照中恢复。快照中不包含的索引不会被删除。快照之后登记的文档不会被恢复，请重新抓取。如果没有这样的快照，请按本指南的回滚步骤回到旧版本，然后执行上述步骤。

每次恢复的响应都应为 ``"failed":0`` ，之后 ``GET /_cluster/health`` 不应为 ``red`` 。否则请排除原因（例如 ``dictionary/`` 中缺少词典文件），并使用保存的请求重新恢复该索引::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**停止当前版本**

停止 |Fess| 和 OpenSearch。

ZIP 版没有附带用于 Linux / macOS 的停止脚本。\ ``bin/fess`` 如果是使用 ``-p`` 选项启动的，可以使用 PID 文件停止::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

如果启动时未指定 ``-p``，请确认进程 ID 后使用 ``kill`` 停止（仅使用 ``-d`` 不会创建 PID 文件）。

使用 Windows ZIP 版时，请在运行 ``fess.bat`` 的控制台中按 ``Ctrl+C``。如果 |Fess| 已注册为 Windows 服务，请执行 ``bin\service.bat stop``。同时请停止 OpenSearch。

RPM/DEB 版 (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker 版::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   开始步骤 3 之前，请确认 |Fess| 已经停止，不要替换仍在运行的 |Fess| 的软件包或文件。在运行中的 15.8 的 |Fess| 上将 DEB 软件包替换为 15.9 的软件包后，直到重启 |Fess|，搜索页面一直返回 ``404``。软件包版可以通过 ``systemctl status fess.service`` 确认。

步骤 3：安装新版本
======================================

根据安装方法，步骤有所不同。

ZIP 版
-------------

1. 下载并解压新版本::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip

   .. note::

      |Fess| 的归档版仅以 ZIP 格式发布（不提供
      ``fess-15.11.0.tar.gz``）。

2. 复制旧版本的配置::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.11.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/

   .. warning::

      如果原样复制 ``fess_config.properties`` 与 ``fess.in.sh``，旧版本的值会被沿用，其中也包括
      15.9 中默认值已变更的项。例如，升级后新建的作业默认将使用 Groovy。执行最后两条命令之前，请将各文件与 ``fess-15.11.0`` 中的文件进行比较，只迁移自己修改过的值。需要确认的项目请参阅
      :ref:`upgrade-159-carried-over-config` （从 15.8 升级）、 :ref:`upgrade-1510-carried-over-config` （从 15.9 升级）和 :ref:`upgrade-1511-carried-over-config` （从 15.10 升级）。

   使用 Windows ZIP 版时，请用 ``copy`` 代替 ``cp``。另外，请将 ``bin\fess.in.bat``\ （而不是 ``bin/fess.in.sh``）与新文件进行比较，只迁移自己修改过的值（如果编辑过 ``service.bat``，也同样处理）。第 3 项中的目录请使用 ``robocopy <源目录> <目标目录> /E`` 复制。

3. 如有定制内容，请同时复制以下文件::

       # Tomcat 设置（SAML 所需的 tomcat.sameSiteCookies=none 也在此文件中）
       $ cp /path/to/old-fess/lib/classes/tomcat_config.properties /path/to/fess-15.11.0/lib/classes/
       # 已安装的插件
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.11.0/app/WEB-INF/plugin/
       # 自己上传的主题（每个主题一个目录；不要复制 bootstrap）
       $ cp -r /path/to/old-fess/app/themes/<your-theme> /path/to/fess-15.11.0/app/themes/

   .. warning::

      如果不复制旧版本的 ``tomcat_config.properties``，``tomcat.sameSiteCookies`` 会在没有任何提示的情况下恢复为默认值 ``lax``，SAML 登录将无法使用（参阅 :ref:`upgrade-159-saml`）。
      15.11 随附的该文件与 15.8.0 和 15.9.0 的文件相比，只有注释行不同（包括被注释掉的
      ``tomcat.sessionTimeout``、``tomcat.sessionCookieName``、``tomcat.sessionCookieSecure``、
      ``tomcat.sessionTrackingModes``、``tomcat.compression`` 和 ``tomcat.compression.mime`` 行），
      因此旧文件仍可原样复制。

   .. warning::

      请不要将 ``log4j2.xml`` 复制并覆盖 15.11 的文件。15.11 的文件将 ``RequestLoggingFilter`` 的日志记录器固定为 ``warn``，而复制 15.8 的文件会丢失这一设置：将日志级别设为 DEBUG 时，请求头（包括 ``Authorization``）和请求参数（包括在登录表单中输入的密码）会被写入日志。请用 ``diff`` 比较这两个文件，只将自己修改过的内容重新应用到 15.11 的文件中。

   .. warning::

      请不要复制整个 ``app/themes/`` 目录。其中还包含旧版本 |Fess| 内置的主题 ``bootstrap``，而 15.11 内置的主题是 ``standard``。只复制自己创建的主题目录；名为 ``standard`` 的主题请先改名，以免覆盖内置主题（参阅 :ref:`upgrade-1511-bundled-theme-name`）。对于 |Fess| 项目发布的主题，请改为使用
      ``bin/fess-setup install theme <name>`` 安装面向 15.11 的构建（参阅 :doc:`fess-setup`）。

   .. warning::

      请不要复制在管理界面“页面设计”中编辑过的 JSP（``app/WEB-INF/view/``）。15.11 的搜索界面是主题，不再使用这些 JSP；此类修改现在应放在何处，请参阅
      :ref:`upgrade-159-static-theme`。

   .. note::

      从 ``app/WEB-INF/plugin/`` 复制的插件是为旧版本构建的。复制后，请在 ``fess-15.11.0`` 中执行
      ``bin/fess-setup upgrade plugins``，将各插件替换为针对 15.11 构建的版本（参阅
      :ref:`upgrade-plugin-versions`）。

4. 确认配置差异，根据需要进行调整

5. 如果注册过 Windows 服务，请用新版本重新注册。服务会记录注册时所在的目录，如果不重新注册，仍会继续启动旧版本。
   请在旧目录中执行 ``bin\service.bat remove``\ 。新版本请在词典目录等设置完成后，于步骤 5 注册（服务使用注册时的设置）。

6. 通过 ``bin/fess-setup install opensearch`` 安装的 OpenSearch 及其索引数据位于旧目录下的 ``opensearch/`` 中。请不要删除旧目录。
   从 15.10 升级时，如需继续使用该 OpenSearch 3.10.1，请设置环境变量 ``FESS_DICTIONARY_PATH=dictionary/`` \ （新版 |Fess| 的启动脚本只查找自身目录下的 ``opensearch/``）。在 Windows 上，请改为去掉新的 ``bin\fess.in.bat`` 中 ``-Dfess.dictionary.path`` 行的 ``REM``\ ，并将其值设置为 ``dictionary/``\ 。从 15.9 或更早版本升级时，请按照步骤 4 升级 OpenSearch。

RPM/DEB 版
----------

安装新版本的包::

    # RPM
    $ sudo rpm -Uvh fess-15.11.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.11.0.deb

.. note::

   RPM 版中，``/etc/fess/*`` 的配置文件被注册为 ``%config(noreplace)``，因此在升级时会被保留（新的默认文件会以 ``.rpmnew`` 的形式并存）。如果添加了新的配置选项，需要手动调整。修改过的 ``/etc/fess/fess_config.properties`` 与 ZIP 版步骤中复制的文件一样，在 15.11 中仍使用旧值。请参阅 :ref:`upgrade-159-carried-over-config`、 :ref:`upgrade-1510-carried-over-config` 和 :ref:`upgrade-1511-carried-over-config`。

.. warning::

   DEB 版中，``/etc/fess`` 下的文件（如 ``fess_config.properties`` 和
   ``tomcat_config.properties``）与 ``/etc/default/fess``、\ ``/etc/init.d/fess``、
   ``/usr/lib/systemd/system/fess.service`` 一样，被注册为 conffile。从 15.8 首次升级时，
   ``dpkg`` 的处理方式如下。

   - 从未编辑过的文件，会不经询问直接替换为 15.11 的文件。
   - 对于编辑过的文件，``dpkg`` 会询问。如果保留自己的文件（默认回答，或 ``--force-confold``），
     15.11 的文件会以 ``<文件名>.dpkg-dist`` 的形式并存。如果安装新文件（``Y`` 或
     ``--force-confnew``），自己的文件会保存为 ``<文件名>.dpkg-old``。
   - 无人可以回答时，``dpkg -i`` 和 ``apt-get install -y`` 会在第一个询问处停止。无人值守升级时，请指定 ``--force-confold`` （``--force-confdef`` 同样可以避免询问），例如
     ``sudo dpkg --force-confold -i fess-15.11.0.deb`` 或
     ``sudo apt-get install -y -o Dpkg::Options::=--force-confold ./fess-15.11.0.deb``。

   无论哪种情况，都请事先备份 ``/etc/fess`` （步骤 1）。保留下来的文件仍是 15.8 的值，因此不要原样使用，请与 ``.dpkg-dist`` 文件比较（参阅 :ref:`upgrade-159-carried-over-config`）。另外，``/etc/fess/system.properties`` 是不包含在软件包中的运行时生成文件，因此不会被覆盖。

Docker 版
---------

1. 获取新版本的 Compose 文件::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

2. 获取新镜像::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

步骤 4：升级 OpenSearch
====================================

|Fess| 15.11 对应 OpenSearch 3.10.1。如果所连接的 OpenSearch 版本比这更旧，请按照以下步骤升级。

.. note::

   本步骤适用于 ZIP 版及 RPM/DEB 版中手动运维 OpenSearch 的情况。对于 Docker 版，在步骤 3 中获取新镜像时，OpenSearch 和插件也会一并更新，因此无需执行本步骤，前提是 Compose 文件来自 15.11 标签（与步骤 3 相同，为 ``v15.11.0``）。如果 Compose 文件仍停留在 15.9 标签，镜像会保持为 |Fess| 15.9.0 和 OpenSearch 3.9.0；请同时更改两者的镜像标签（或使用 15.11 的文件），因为不同版本的 |Fess| 和 OpenSearch
   不是受支持的组合。卷名不会改变，因此 OpenSearch 3.9.0 的卷无需任何迁移步骤即可在 3.10.1 下启动。此变更是单向的：回退请参阅“回滚步骤”。

.. important::

   无论是否使用分块向量搜索（语义搜索），\ |Fess| 15.11 都会在搜索索引的设置中始终包含 ``index.knn``，并在映射中始终包含 ``content_chunk_vector``\ （\ ``knn_vector``
   类型）。因此，所连接的 OpenSearch **必须安装 k-NN 插件**。

   - 标准发行版的 OpenSearch 以及 Docker 版镜像中已包含该插件。
   - **minimal 发行版不包含该插件，会导致索引新建失败，**\ |Fess|\ **无法启动。**
   - 索引设置中还会始终发送 ``knn.derived_source.enabled``。无法识别该配置的旧版本 OpenSearch，无论是否安装 k-NN 插件，索引创建都会失败。

   详情请参阅 :doc:`../config/search-semantic` 中的“前提条件”。

.. warning::

   OpenSearch 的主版本升级需要谨慎进行。可能会出现索引兼容性问题。
   |Fess| 14.x 对应 OpenSearch 2.x 系列，因此从 14.x 升级时必然属于这种情况。

   在 OpenSearch 3.10.1 上创建的快照无法恢复到 OpenSearch 3.9.x 及更早版本，并且 OpenSearch 3.9.x 无法在已被 3.10.1 节点打开过的数据目录上启动。请保留升级前创建的快照，以备回滚（请参阅“回滚步骤”）。

   |Fess| 15.11 不会检查所运行的 OpenSearch 3.x 版本：据观察，15.10 可以在未升级的 OpenSearch 3.9.0
   上启动并搜索，而 ``bin/fess-setup check`` 只在集群中的节点运行不同版本时才发出警告。该组合不受支持。OpenSearch 的 |Fess| 插件必须针对其所运行的 OpenSearch 版本构建（|Fess| 15.11 对应 3.10.1）。

1. 安装新版本的 OpenSearch

   对于 ZIP 版，OpenSearch 主目录最终必须位于与旧版本相同的绝对路径；在移动任何数据之前，请先阅读下文的 :ref:`ZIP 版：将 OpenSearch 主目录保持在旧路径 <upgrade-opensearch-zip-path>`。
   RPM/DEB 软件包的词典目录保持在 ``/etc/opensearch/dictionary``，升级前后路径相同，因此无需特别处理。只有全新安装该软件包时才需要 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``，升级 OpenSearch 的 RPM/DEB 软件包时不需要。

2. 重新安装插件。如果 OpenSearch 目录中已有旧版本的 4 个插件，请先将其删除（``bin/fess-setup install opensearch`` 也会安装这 4 个插件）::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-fess
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-extension
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove minhash
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove configsync

   然后安装新版本的插件::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   .. note::

      这些插件的版本必须与所使用的 OpenSearch 版本一致。
      |Fess| 15.11 对应 OpenSearch 3.10.1。如果版本不一致，插件安装将会失败。

      |Fess| 的 4 个插件发布在 maven.codelibs.org 上，因此通过 URL 指定。``opensearch-plugin install`` 的 ``groupId:artifactId:version`` 形式只查找 Maven Central。

   .. warning::

      如果插件目录已经存在，\ ``opensearch-plugin install`` 会以 ``plugin directory [...] already exists`` 失败，旧插件保持原样。之后 OpenSearch 3.10.1 会拒绝启动，并提示 ``Plugin [...] was built for OpenSearch version 3.9.0 but version 3.10.1 is running``。\ ``bin/fess-setup install opensearch-plugins`` 会保留已按请求版本安装的插件；对于其他版本的插件，会显示插件名称、已安装的版本和请求的版本，以及需要执行的 ``opensearch-plugin remove`` 命令，并以退出码 ``1`` 退出。请先按上文所示删除旧插件，再安装新插件。

      对于请求额外权限的插件，``opensearch-plugin install`` 会请求确认（``Continue with installation?``）。在无人可以应答的环境中，这样的插件不会被安装：输入来自 ``/dev/null`` 时（没有终端的 ``sudo`` 也一样），命令会在几秒后输出 ``IllegalStateException: unable to read from standard input`` 并以退出码 ``1`` 退出；输入保持打开却始终没有应答时，命令会一直等待而不会结束。请回答 ``y``，或传入 ``--batch`` （``-b``）跳过该提问。

3. 将词典目录移至 OpenSearch 配置目录下

   从 OpenSearch 3.8.0 开始，如果词典文件位于 OpenSearch 配置目录之外，OpenSearch 会拒绝创建索引。如果按照以前的步骤在 ``configsync.config_path`` 中指定了 ``/var/lib/opensearch/data/config/``\ （ZIP 版为 ``/path/to/opensearch/data/config/``）等配置目录之外的位置，
   |Fess| 将无法创建索引，也无法启动。对于 RPM/DEB 版，请按如下方式将词典文件复制到 ``/etc/opensearch/dictionary/``::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   然后，将 ``/etc/opensearch/opensearch.yml`` 中的 ``configsync.config_path`` 和 |Fess| 的 ``FESS_DICTIONARY_PATH``\ （RPM 版为 ``/etc/sysconfig/fess``，DEB 版为 ``/etc/default/fess``）都更改为 ``/etc/opensearch/dictionary/``。对于 ZIP 版，请使用 OpenSearch 的 ``config/dictionary/``。详情请参阅 :doc:`install-linux`。

   现有索引会保留旧路径。请在步骤 2 之前修改，参见 :ref:`现有索引的词典路径 <upgrade-dictionary-paths>` 。

4. 启动 OpenSearch::

       $ sudo systemctl start opensearch.service

.. _upgrade-opensearch-zip-path:

**ZIP 版：将 OpenSearch 主目录保持在旧路径**

.. warning::

   现有索引的分析器设置（``*_path`` 设置）中保存的是词典文件的绝对路径，例如
   ``/path/to/fess-15.9.0/opensearch/opensearch-3.9.0/config/dictionary/ja/mapping.txt``。只有当该路径位于 OpenSearch 自己的配置目录之内时，OpenSearch 才会打开这样的索引。如果像 ``bin/fess-setup install opensearch`` 那样将 OpenSearch 3.10.1 安装到另一个目录（它会在 ``opensearch-3.9.0`` 旁边创建 ``opensearch-3.10.1``），然后手动将 ``data/`` 和词典文件移到那里，文档索引以及同样保留 15.9.0 的绝对路径 ``*_path`` 设置的 ``fess_suggest_analyzer``
   会保持未分配状态（分配说明中为 ``Resource path must
   be inside config directory``），集群变为红色。把 ``data/`` 复制到已启动过一次的主目录中，也会出现同样的情况。把在 15.9.0 上创建的快照恢复到 OpenSearch 主目录位于其他路径的新 15.11 环境中时，也会出现同样的情况：恢复后的文档索引为红色，并显示 ``Resource path must be inside config directory``。请将这样的快照恢复到位于旧路径的引擎中。下面的步骤会把新引擎放在创建索引时使用的路径上：

   1. 在 OpenSearch 已停止的状态下（步骤 2），将 OpenSearch 3.10.1 及其插件安装到另一个目录（例如在 ``fess-15.11.0`` 中执行 ``bin/fess-setup install opensearch``），并且不要启动它。将旧主目录的 ``data/`` 和 ``config/dictionary/`` 复制到其中::

          $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
          $ NEW=/path/to/fess-15.11.0/opensearch/opensearch-3.10.1
          $ mkdir -p $NEW/data $NEW/config/dictionary
          $ cp -a $OLD/data/. $NEW/data/
          $ cp -a $OLD/config/dictionary/. $NEW/config/dictionary/

   2. 将旧主目录移到 ``opensearch/`` 目录之外（升级完成之前请保留；``opensearch/`` 下有两个
      OpenSearch 目录时，``bin/fess.in.sh`` 中的 ``FESS_DICTIONARY_PATH`` 将保持未设置），并把新主目录放在旧路径上。目录名沿用旧版本号::

          $ mv $OLD /path/to/opensearch-3.9.0-orig
          $ mv $NEW $OLD

   3. 在移动后的主目录的 ``config/opensearch.yml`` 中，将 ``configsync.config_path`` 改回旧的绝对路径（``$OLD/config/dictionary`` 的完整路径，而不是变量）。|Fess| 的 ``FESS_DICTIONARY_PATH``
      请不要使用旧的绝对路径，而是设置为以 OpenSearch 配置目录为基准的相对路径 ``FESS_DICTIONARY_PATH=dictionary/``
      （带末尾的斜杠）。如果保持旧的绝对路径，步骤 7 的“重新索引”重新创建的每个索引都会再次记录绝对路径的 ``*_path`` 设置；使用 ``dictionary/`` 时，新索引记录的是相对路径，与旧索引并存时为绿色且可以搜索。用 15.11 的 ``bin/fess-setup install opensearch`` 全新安装时也会设置 ``dictionary/``。请显式设置它（环境变量或 ``bin/fess.in.sh``），因为 ``bin/fess.in.sh``
      只会对位于 |Fess| 目录下 ``opensearch/`` 中的 OpenSearch 自行设置它：如果在步骤 3（ZIP 版的第 2 步）中复制了 15.9.0 的
      ``bin/fess.in.sh`` 且没有进行任何设置，在这种布局下 ``FESS_DICTIONARY_PATH`` 不会被设置，步骤 7 的“重新索引”会记录 ``Failed to create index`` 且不创建任何索引。

      在 Windows 上，请去掉新版 |Fess| 的 ``bin\fess.in.bat`` 中 ``-Dfess.dictionary.path`` 行的 ``REM``\ ，并将其值设置为 ``dictionary/``\ 。``fess.bat`` 以及之后注册的 Windows 服务都会使用该值。

      步骤 7 的“重新索引”不会重新创建 ``fess_suggest_analyzer``，因此它会保留 15.9.0 的绝对路径 ``*_path`` 设置。要以相对路径重新创建它，请停止 |Fess|，删除 ``fess_suggest_analyzer``，然后以 ``FESS_DICTIONARY_PATH=dictionary/`` 启动 |Fess|：
      |Fess| 会在启动时以相对路径重新创建它，在下一次运行“Suggest Indexer”作业之后，建议词功能即可正常工作。

   4. 从 ``$OLD`` 启动 OpenSearch，让它重试分配失败的分片（当集群因 OpenSearch 之前在其他路径下启动而为红色时需要这样做），然后确认健康状态::

          $ curl -X POST "http://localhost:9200/_cluster/reroute?retry_failed=true"
          $ curl "http://localhost:9200/_cluster/health"

步骤 5：启动新版本
================================

使用 ZIP 版时，如果 OpenSearch 未运行，请先在 OpenSearch 目录中执行 ``bin/opensearch -d``\ （Windows 上为 ``bin\opensearch.bat``）启动。

ZIP 版::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess -d -p /path/to/fess-15.11.0/fess.pid

.. note::

   指定 ``-p`` 后会创建 PID 文件，下次停止时可以使用
   ``kill $(cat /path/to/fess-15.11.0/fess.pid)`` 来停止。

ZIP 版（Windows）::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

如果要将 |Fess| 作为 Windows 服务运行，请改为设置 ``FESS_START_TYPE`` 等环境变量后，在新目录中执行 ``bin\service.bat install`` 和 ``bin\service.bat start``\ 。

RPM/DEB 版::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker 版::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

步骤 6：运行确认
==================

1. **确认日志**

   确认没有错误。

   ZIP 版::

       $ tail -f /path/to/fess/logs/fess.log

   RPM/DEB 版::

       $ sudo tail -f /var/log/fess/fess.log

   Docker 版::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      同一日志目录下，还会输出爬取处理的 ``fess-crawler.log``、认证与管理操作的
      ``audit.log``、以及搜索请求的 ``searchlog.log``。

2. **访问 Web 界面**

   在浏览器中访问 http://localhost:8080/。

3. **登录管理界面**

   访问 http://localhost:8080/admin 并使用管理员账号登录。

4. **确认版本**

   在管理界面点击“系统信息”→“配置信息”，确认“系统属性”中显示的
   ``fess.version`` 已更新为新版本。

5. **确认搜索运行**

   在搜索页面执行搜索，确认正常返回结果。

步骤 7：重建索引（推荐）
====================================

对于主版本升级，建议重建索引。

.. note::

   以下步骤只是重新执行爬取，并不会更新索引映射（字段定义）。如果需要进行会更新映射的重新索引——例如要新启用分块向量搜索（语义搜索）时——请在管理界面的“系统信息”→“维护”中单独运行“重新索引”。详情请参阅 :ref:`semantic-search-migration`\ （:doc:`../config/search-semantic`）。

   如果继续使用由 15.8 或更早版本创建的文档索引，另请参阅 :ref:`upgrade-reindex-new-fields`。

.. warning::

   OpenSearch 3.9.0 及更高版本（包括 15.11 使用的 3.10.1）会拒绝 15.8 曾接受的字典条目，例如重复保存的同一条 ``mapping`` 条目，或含有空格的 ``kuromoji`` 词元。存在此类条目时，“重新索引”不会创建新的文档索引：``fess.log``
   中只会输出 ``Failed to create index``，旧索引继续提供搜索。请在“系统”→“字典”下载字典，删除重复或无效的行后重新上传，然后再次运行“重新索引”。15.11 不再保存的条目请参阅
   :ref:`upgrade-159-api-requests`。

1. 确认现有爬取计划
2. 从“系统”→“调度器”执行“Default Crawler”
3. 等待爬取完成
4. 确认搜索结果

.. warning::

   由于重新索引会以新的映射重建索引，在没有 k-NN 插件的 OpenSearch 中会失败。请确认步骤 4 中的注意事项。

从 15.10 升级到 15.11
=====================

本节的变更适用于所有升级到 15.11 的情况。如果从 15.9 或更早版本升级，请同时阅读后续各节。

.. _upgrade-1511-plugins:

插件需与 |Fess| 一起升级
------------------------

|Fess| 的 ZIP、RPM 和 DEB 发行包中不包含插件 JAR，因此升级 |Fess| 不会替换 ``app/WEB-INF/plugin`` 中的 JAR。保留 15.10 版的 ``fess-webapp-v1-api`` （``/api/v1``）、``fess-webapp-classic-api`` （``/json``）或 ``fess-webapp-mcp`` （``/mcp`` 的 ``search`` 工具）时，|Fess| 15.11 可以启动，但它们的搜索会以 ``AbstractMethodError`` 失败。``/api/v1`` 和 ``/json`` 返回 ``500``，错误写入 ``logs/server_0.log``。保留 15.10 版的 ``fess-ds-git`` 时，爬取作业显示成功，但新增和修改的文件不会被索引（``NoSuchMethodError``），重命名的文件会从索引中删除，而保存的提交 ID 仍会前进，因此请在下一次爬取之前更换该插件。使用 15.11 版 JAR 的第一次爬取会重新索引所有文件，包括之前漏掉的文件。保留 15.10 版的 ``fess-storage-gcs`` 时，设置了 ``endpoint`` 的 ``gcs://`` 爬取不会索引任何内容，并将 ``NoSuchMethodError`` 记录为失败URL，但作业仍正常结束。

升级后请执行 ``bin/fess-setup upgrade plugins`` （使用 Docker 时，请修改 ``FESS_PLUGINS`` 中指定的版本。请参阅 :ref:`upgrade-plugin-versions`）。继承 ``SearchRequestParams`` 的自定义插件需要重新构建。``bin/fess-setup check`` 会报告为其他版本构建的 JAR。

.. _upgrade-1511-rank-fusion-mode:

要继续使用向量搜索，请设置 ``rank.fusion.mode``
-----------------------------------------------

15.11 移除了 ``content_chunker.search.enabled`` （系统属性）和 ``rank.fusion.engine.enabled``
（ ``fess_config.properties`` ），两者都会被忽略。取而代之的是 ``fess_config.properties`` 中的
``rank.fusion.mode`` 。其默认值为 ``keyword`` ，因此\ **此前启用了语义搜索的环境，在设置该模式之前只会进行关键词搜索**。
需要重启才能生效。使用 Docker 时，请在 ``FESS_JAVA_OPTS`` 中添加
``-Dfess.config.rank.fusion.mode=hybrid`` 。

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 15.10 的 ``content_chunker.search.enabled``
     - 15.10 的 ``rank.fusion.engine.enabled``
     - 15.11 的 ``rank.fusion.mode``
   * - ``false`` （默认）
     - 任意
     - ``keyword`` （默认）
   * - ``true``
     - ``false`` （默认）
     - ``hybrid`` （推荐）；若要保持相同的排序则用 ``legacy``
   * - ``true``
     - ``true``
     - ``hybrid``

如果已移除的设置仍为 ``true`` ，或设置了已弃用的 ``rank.fusion.mode=legacy`` ，启动时会输出警告日志。
各值的说明请参阅 :ref:`rank-fusion-mode` 。

.. _upgrade-1511-bundled-theme-name:

内置搜索主题现在名为 ``standard``
---------------------------------

内置搜索主题的名称已由 ``bootstrap`` 改为 ``standard``\ 。它位于 ``app/themes/standard/``\ ，``GET /api/v2/ui/config`` 返回的 ``theme.name`` 为 ``standard``\ ，``theme.display_name`` 和 ``site_name`` 为 ``Fess Standard``\ 。``theme.default=bootstrap``\ 、虚拟主机键 ``bootstrap`` 以及 ``/themes/bootstrap/`` 下的 URL 仍然有效：它们会选中 ``standard`` 主题。名称 ``bootstrap`` 已被保留，因此使用该名称的主题既不能上传，也不能安装。只要存在 ``standard`` 主题，安装目录中残留的 ``themes/bootstrap/`` 目录就不会被加载，可以将其删除（如果其中仍有 ``theme.yml``\ ，``fess.log`` 会就此输出警告）。升级前请确认以下事项。

- 如果您直接修改过内置主题的文件，或在容器中将自己的目录或文件挂载到 ``themes/bootstrap/`` 上，这些更改将不再生效。请以自己的名称复制该主题，或将更改应用到 ``themes/standard/``\ 。RPM 或 DEB 升级会删除软件包自带的文件（无论是否修改过），因此请在升级前先复制。
- 如果您有自己的名为 ``standard`` 的主题，请先备份并改名：内置主题会使用该目录，RPM 或 DEB 升级会覆盖同名文件。
- 如果您将 ``standard`` 用作虚拟主机键，即使 ``theme.default`` 指定了其他主题，该主机也会显示内置主题。该键还决定该主机搜索和显示的内容，因此如果要改名，请在指定了该键的爬取配置、标签、用户标签、关键词匹配、相关内容和相关查询中一并修改，然后重新爬取。
- 如果 ``app/themes`` 是保留了旧版本文件的卷，则其中没有 ``standard`` 主题，15.10 的 ``bootstrap`` 主题会继续使用。请将 15.11 发行包中的 ``themes/standard/`` 复制到该卷中。
- 当 15.10 和 15.11 节点在同一个负载均衡器之后同时运行时，如果 15.11 节点返回的页面的文件被请求到 15.10 节点，由于 15.10 节点没有 ``/themes/standard/``\ ，页面会一直空白。请将每个客户端固定到同一节点（粘性会话），或同时升级所有节点。

.. _upgrade-1511-themes:

重新安装主题
------------

升级 |Fess| 不会更新您安装的主题（例如 `fess-themes <https://github.com/codelibs/fess-themes>`__ 中的主题），发行包中只包含内置主题 ``standard``。请为每个这样的主题安装面向 15.11 的构建（``bin/fess-setup install theme <name>``，或在“系统”→“主题”→“安装”中选择列表里最新的版本）。保留 15.10 版主题时的表现如下。

- 启用折叠搜索结果时，不显示指向同组其余文档的链接。当 ``query.collapse.inner.hits.name`` 仍为 ``similar_docs`` 时，链接会显示，但不会缩小搜索范围（请参阅 :ref:`upgrade-1511-result-collapsing`）。
- 不处理必须修改密码的会话：关闭新密码输入步骤或重新加载页面后，页面看起来仍处于登录状态，但搜索会失败（请参阅 :ref:`upgrade-1511-password-change`）。
- 启用机器人挑战时，从首页发起的第一次搜索会以错误结束（请参阅 :doc:`../config/bot-challenge`）。

.. _upgrade-1511-theme-yml:

``theme.yml`` 的每个字段只接受一个值
------------------------------------

如果 ``theme.yml`` 为 ``author`` 等字段指定了列表或映射，或者通过 YAML 别名重复使用了列表或映射，该主题将不再被加载。``fess.log`` 中会输出 ``Skipping malformed theme``，如果被跳过的主题是默认主题，则使用 ``standard`` 主题。包含此类 ``theme.yml`` 的 ZIP 文件无法在“主题”页面中安装。请将该字段改为单个值。只有 ``supportedLocales`` 是列表。

.. _upgrade-1511-plugin-catalog:

插件目录不能指向本地文件
------------------------

在 YAML 格式的插件目录（``plugin.repositories`` 中以 ``.yaml`` 结尾的条目）中，每个构件的 ``url`` 必须以 ``http://`` 或 ``https://`` 开头。15.10 及之前版本会把其他值当作 |Fess| 服务器上文件的路径读取。15.11 会拒绝此类 URL，但插件页面和 ``POST /api/admin/plugin`` 仍返回成功，仅在 ``fess.log`` 中输出 ``Failed to install`` 警告。 ``bin/fess-setup`` 不使用这些目录，通过 ``--repository`` 指定 ``file:`` URL 的方式与以前相同。

请通过 HTTP 或 HTTPS 提供 JAR 文件，或在插件安装页面的“本地”选项卡的“Jar文件”中上传 JAR 文件，上传方式与以前相同（请从已安装插件列表中删除旧版本的插件）。

.. _upgrade-1511-crawl-protocols:

爬取只跟踪其配置类型对应的协议
------------------------------

直到 15.10，``crawler.web.protocols`` （默认为 ``http,https``）和 ``crawler.file.protocols`` （默认为 ``file,smb,smb1,ftp``）仅适用于起始URL和起始路径，因此网页爬取也可能跟踪指向 ``file:``、``smb:``、``smb1:``、``ftp:`` 的链接或重定向。在 15.11 中，网页爬取只跟踪 ``crawler.web.protocols`` 中的协议，文件爬取只跟踪 ``crawler.file.protocols`` 中的协议（两者都包括插件添加的协议）。其他协议的链接会被跳过，且仅记录在 DEBUG 级别的日志中。数据存储爬取不受影响。请确认以下事项。

- 如果您此前通过网站上的链接索引文件，请为这些文件创建文件爬取配置。
- 向 ``crawler.web.protocols`` 添加协议后，网页爬取配置的起始URL中也可以使用该协议。
- 如果您已从 ``crawler.file.protocols`` 中删除 ``file``，本地路径（作为 ``file:`` URL爬取）现在会被跳过。

.. _upgrade-1511-playwright-auth:

Playwright 爬虫仅向配置的服务器发送 Web 认证信息
------------------------------------------------

在 15.10 及之前版本中，Playwright 爬虫会将第一个 BASIC、DIGEST 或 NTLM Web 认证的用户名和密码发送给任何提出要求的服务器。
使用 15.11 的 ``fess-crawler-playwright`` 插件时，每个 Web 认证仅发送给其主机名和端口所指定的服务器，
并且所有已注册的 Web 认证都会生效。如果爬取时还需要登录其他主机或端口，请为其添加 Web 认证。
详情请参阅 :doc:`../admin/webauth-guide`\ 。

.. _upgrade-1511-ftps:

FTPS 会验证服务器证书并通过 TLS 传输数据
----------------------------------------

本项针对设置了 ``client.isImplicit`` 的 ``ftp://`` 路径的文件爬取，普通 FTP 没有变化。
在 15.10 及之前版本中，默认只检查证书的有效期，目录列表和文件以未加密方式传输。
15.11 会使用 JVM 的信任库验证证书链，要求证书包含路径中的主机名，并保护数据连接（\ ``PROT P``\ ）。
无法通过这些检查的服务器（例如使用自签名证书），或要求数据连接复用 TLS 会话的服务器，在不修改设置的情况下将无法再爬取。
请参阅 :doc:`../admin/fileconfig-guide` 中的“配置参数”。

.. _upgrade-1511-playwright-headers:

Playwright 爬虫仅向被爬取的站点发送请求头
-----------------------------------------

使用 Chromium（默认）和 15.11 的 ``fess-crawler-playwright`` 插件时，Web 爬取的请求头
（\ :doc:`../admin/reqheader-guide`\ ）仅添加到协议、主机和端口与正在爬取的 URL 相同的请求中；
对于 80 端口的 ``http`` URL，也会添加到同一主机 443 端口的 ``https``\ 。
在 15.10 及之前版本中，浏览器会将其随所有请求发送，包括对其他服务器的图片、脚本和框架的请求。

- 重定向到其他主机（包括子域名）时不再添加。如果 ``example.com`` 重定向到 ``www.example.com``\ ，请爬取 ``www`` 的 URL。
- 被爬取站点之外的重定向目标的 robots.txt 在不带请求头的情况下获取；如果返回 401 或 403，
  则在本次爬取的剩余时间内允许该源的所有 URL。
- 页面打开的窗口和 WebSocket 连接不会添加请求头；配置了请求头时，Service Worker 会被绕过。

爬虫自身获取的每个 URL 仍会添加请求头，与主机无关。Firefox 和 WebKit 仍随所有请求发送请求头，并且现在会记录一条警告。

.. _upgrade-1511-crawl-limits:

大型文件和疑似 zip 炸弹的文档会编入索引
---------------------------------------

15.10 会把超过最大内容长度的文件或页面，以及被 Tika 提取器判定为 zip 炸弹的文档记录为失败 URL，且不编入索引。15.11 会连同各自的权限将它们编入索引：超过长度上限的文件或页面不含内容，因此可以按名称搜索到；疑似 zip 炸弹的文档则以其文本的前 1,000,000 个字符编入索引（这部分没有文本时则不含内容）。爬虫日志中会输出警告（前者为 ``The content is over the maximum length`` ，后者为 ``The extracted text is truncated because of a suspected zip bomb`` ，不保留任何文本时为 ``Could not extract a text`` ）。超过上限的站点地图仍视为失败。大小上限的变更不影响数据存储爬取。下面所述更严格的 zip 炸弹判定同样适用于数据存储爬取，数据存储爬取也以相同方式保留文本的开头部分。当 ``crawler.ignore.zip.bomb.exception=false`` 或 ``crawler.ignore.content.exception=false`` 时，疑似 zip 炸弹的文档按插件处理提取失败的方式处理。

- 要让网页爬取和文件爬取像以前一样将它们记录为失败 URL，请在 ``fess_config.properties`` 中设置 ``crawler.ignore.max.content.length.exception=false`` 或 ``crawler.ignore.zip.bomb.exception=false``。
- zip 炸弹的判定更严格了。15.10 仅当超过 10,000,000 个字符的文本同时超过文件大小的 100 倍时才判定为 zip 炸弹；15.11 超过 2 倍即作此判定，因此较大的普通压缩包或 Office 文档可能只以文本的开头部分编入索引。如需像 15.10 那样提取其全部文本，请设置 ``crawler.document.tika.max.compression.ratio=100`` （这需要更多的爬虫堆内存）。
- 现在可以在 ``fess_config.properties`` 中设置这些上限（参见 :doc:`../config/crawler-basic` ）。如果在 ``app/WEB-INF/classes`` 中保留了自己的 ``crawler/contentlength.xml``、``crawler_opensearch+dataService.xml`` 或 ``crawler/extractor+tikaExtractor.xml`` 副本，请改用 15.11 的文件，并通过这些键设置数值：为 15.10 制作的副本不会读取这些键。
- 已达到“通用”页面的“失败次数阈值”的 URL 仍会被跳过。要重新爬取这些文件，请删除其失败 URL。
- 已编入索引的文档在文件发生变化之前不会被重新读取。更改上限后，请在禁用“通用”页面的“检查上次修改时间”的情况下爬取一次。

.. _upgrade-1511-password-change:

使用初始密码登录后只能修改密码
------------------------------

直到 15.10，使用 ``password.invalid.admin.passwords`` 中列出的密码（默认为 ``admin`` 用户的 ``admin``）登录时会要求设置新密码，但登录已经成立，不修改也可以使用管理界面和 ``/api/v2``。在 15.11 中，本地用户通过登录页面或 ``POST /api/v2/auth/login`` 使用此类密码打开的会话，在修改密码之前只能修改密码。管理界面等页面会跳转到修改密码页面，``/api/v2`` 返回 ``403 password_change_required`` （仍可使用的端点请参见 :ref:`api-password-change-required`）。插件提供的 Web API（如 ``/api/v1``、``/json``、``/suggest``、``/mcp``）对这样的会话同样返回 ``403 password_change_required``。没有会话的请求（例如 Admin API 调用等仅使用访问令牌的请求）不受影响。LDAP 和 SSO 用户不受影响。将 ``password.invalid.admin.passwords`` 留空即可关闭此检查。

如果有脚本使用以初始密码登录的会话，请先修改密码。新安装时，也可以在创建 ``admin`` 用户的首次启动之前运行 ``bin/fess-setup init``，或设置 ``index.user.initial_password`` （也可以通过环境变量 ``FESS_CONFIG_INDEX_USER_INITIAL_PASSWORD`` 指定）。

如果 ``admin`` 用户的密码仍在该列表中，|Fess| 会在启动时向 ``fess.log`` 输出警告。请以 ``admin`` 登录并设置新密码，或使用其他管理员账户在用户页面中修改。

升级之前打开的登录会话不受限制，即使它是用此类密码打开的。在 15.10 和 15.11 节点同时运行期间，15.10 节点不施加此限制，由 15.10 节点保存过的会话也不再受限制。请在升级后修改此类账户的密码。

.. _upgrade-1511-classic-login:

classic API 插件遵循 login.required
-----------------------------------

在 ``login.required`` 启用期间，classic API 插件（``fess-webapp-classic-api``）的 ``/json`` 和 ``/suggest`` 会像 ``/api/v1`` 和 ``/api/v2`` 一样，对未登录的调用返回 ``401`` （ping 仍照常响应）。持有有效的访问令牌时，搜索、滚动搜索、标签、热门词和建议仍可使用；收藏功能需要已登录的用户。要获得此行为，请将插件更新到 15.11 版本。

.. _upgrade-1511-result-collapsing:

折叠搜索结果：新增主机，名称变更
--------------------------------------

“通用”页面的“折叠重复结果”（``result.collapsed``）不再是开/关选项，而是从 ``none``、``minhash`` （相似内容，即以前的“开”）、``host`` 中选择。已保存的 ``true`` 和 ``on`` 视为 ``minhash``，``false`` 视为 ``none``，因此无需修改。``host`` 不需要插件，因此当 ``search_engine.type`` 为 ``vanilla`` 或 ``aws`` 时也可以选择（不能使用 ``minhash``）。使用 ``host`` 时，``record_count``、页数和搜索日志的命中数统计的是主机的数量，而不是文档数。管理 API（``/api/admin/general`` 的 ``result_collapsed``）返回类型名称而不是 ``true`` / ``false`` （两种形式都可以作为输入）。

如果您有自己的客户端或主题，请修改以下名称。旧名称不再读取。内置的主题使用新名称。

.. list-table::
   :header-rows: 1

   * - 15.10 及以前
     - 15.11
   * - 响应中的 ``similar_docs_count``
     - ``collapsed_docs_count``
   * - 响应中的 ``similar_docs_hash``
     - ``collapsed_docs_group``
   * - 搜索参数 ``sdh``
     - ``collapse_group``

这些响应键的前缀 ``query.collapse.inner.hits.name``，其默认值由 ``similar_docs`` 改为 ``collapsed_docs``。``fess_config.properties`` 中设置的值会保留，键也沿用该前缀。内置的主题只读取 ``collapsed_docs_*``，因此如果仍留有 ``query.collapse.inner.hits.name=similar_docs``，请改为 ``collapsed_docs``。

在 15.11 中修改折叠设置后，值会以 ``minhash`` 等类型名称保存。15.10 将这些名称视为关闭，因此退回 15.10 后折叠会被禁用。

.. _upgrade-1511-long-address:

过长的搜索地址返回 414
----------------------

使用 15.11 附带的 Tomcat 时，长度超过 ``tomcat.maxHttpHeaderSize`` （默认 8 KB）的请求行会收到 ``414 URI Too Long`` ；15.10 返回的是 ``400 Bad Request`` 。请修改预期返回 ``400`` 的监控或客户端。过长的请求头仍然返回 ``400`` 。

.. _upgrade-1511-carried-over-config:

沿用自 15.10 的配置
-------------------

沿用自 15.10 的 ``fess_config.properties`` （在 ZIP 步骤中复制的文件，或 RPM/DEB 升级时保留的、修改过的 ``/etc/fess/fess_config.properties``）中没有 15.11 新增的下列键。

- ``api.summary.rate.limit.per.user.per.minute``、``api.summary.stream.keepalive.interval.ms``
- ``api.suggest.max.languages``、``api.suggest.max.terms``
- ``crawler.data.max.bytes``、``crawler.document.max.content.length``、``crawler.document.max.content.length.mimetypes``、``crawler.document.tika.max.compression.ratio``、``crawler.document.tika.max.text.bytes``、``crawler.document.tika.max.uncompression.size``、``crawler.ignore.max.content.length.exception``、``crawler.ignore.zip.bomb.exception`` （请参阅 :ref:`upgrade-1511-crawl-limits`）
- ``bot.challenge.enabled``、``bot.challenge.exempt.ips``、``bot.challenge.exempt.user.agents``、``bot.challenge.paths``、``bot.challenge.pow.difficulty.bits``、``bot.challenge.secret``、``bot.challenge.ttl.seconds`` （请参阅 :doc:`../config/bot-challenge`）
- ``rag.summary.cache.max.entries``、``rag.summary.cache.ttl.seconds``、``rag.summary.circuit.breaker.seconds``、``rag.summary.context.max.chars``、``rag.summary.context.max.documents``、``rag.summary.enabled``、``rag.summary.log.enabled``、``rag.summary.max.tokens``、``rag.summary.rate.limit.notice.enabled`` （请参阅 :ref:`rag-summary`）
- ``theme.api.login.rate.limit.idle.window.seconds``、``theme.api.login.rate.limit.sweep.interval.seconds``
- ``rank.fusion.mode`` （请参阅 :ref:`upgrade-1511-rank-fusion-mode` ）
- ``rate.limit.ipv6.prefix.length``
- ``search_engine.http.connection_timeout``、``search_engine.http.socket_timeout``
- ``thumbnail.html.image.max.pixels`` （请参阅 :doc:`../config/crawler-thumbnail`）

15.11 对每个键使用其内置值，并在首次读取该键时输出一次警告（每个键一次）。警告写入读取该键的进程的日志：Web 应用为 ``fess.log``，爬取时例如为 ``fess-crawler.log``。不会出现故障；如需消除警告，请从 15.11 的文件中添加这些键。

此外，``query.collapse.inner.hits.name`` 的内置值也已更改。沿用的文件仍为 ``similar_docs``，请改为 ``collapsed_docs`` （请参阅 :ref:`upgrade-1511-result-collapsing`）。

此外，``index.export.exclude.fields`` 的内置值也已更改。使用沿用的文件时，Index Export 作业会将分块向量写入其文件，请在该值中添加 ``content_chunk_vector``。

``app.encrypt.property.pattern`` 的内置值也已更改：它现在以 ``(?i)`` 开头，因此匹配参数名时不区分大小写。沿用的文件仍为旧值，``client.proxyPassword``、``client.secretKey`` 等参数会继续以未加密的形式保存。请设置 ``app.encrypt.property.pattern=(?i).*password|.*passphrase|.*key|.*token|.*secret``，重新启动 |Fess|，然后重新保存包含此类参数的爬取配置和认证配置，以便将 15.10 保存的值加密。

.. _upgrade-1511-ai-summary:

AI 摘要（Experimental）
-----------------------

AI 摘要是 15.11 新增的 Experimental 功能，默认禁用。``POST /api/v2/search/summary`` 返回搜索排名靠前结果的简短摘要。只有支持该功能的主题才能显示摘要：内置的 ``standard`` 主题不支持，`fess-themes <https://github.com/codelibs/fess-themes>`__ 仓库中的 ``helpdesk`` 主题（15.11.6 及以上）支持。启用它需要 ``rag.summary.enabled=true`` 和 LLM 插件（``rag.llm.name``），不需要 ``rag.chat.enabled``。禁用期间，该端点返回 ``400`` ``invalid_request``，``GET /api/v2/ui/config`` 的 ``features.ai_summary_enabled`` 为 ``false``。启用后，启动时会向 ``fess.log`` 输出警告。详情请参阅 :ref:`rag-summary` 和 :doc:`../api/api-summary`。

AI 摘要是独立于 AI 搜索模式（聊天）的功能：调用 LLM 时使用 LLM 插件的 ``searchsummary`` 提示词类型的设置（ ``rag.llm.<name>.searchsummary.*`` ），而不是聊天的 ``summary`` 提示词类型，因此请使用为其提供默认值的 15.11 版 LLM 插件。 ``rag.chat.permissions`` 和 ``rag.chat.labels`` 不适用于它。除非设置 ``rag.summary.log.enabled=false`` ，否则其使用情况会被记录，并显示在搜索日志页面的“AI 摘要”标签页中。

当 AI 摘要受到速率限制（由 LLM 限制，或由 ``api.summary.rate.limit.per.user.per.minute`` 限制）时，``GET /api/v2/ui/config`` 的 ``features.ai_summary_rate_limit_notice`` 会请求主题提示摘要不可用，而不是仅仅隐藏摘要。``helpdesk`` 主题会这样提示。设置 ``rag.summary.rate.limit.notice.enabled=false`` 可保持摘要隐藏。请参阅 :doc:`../api/api-uiconfig`。

.. _upgrade-1511-deny-labels:

``(deny)`` 会隐藏标签和用户标签
-------------------------------

直到 15.10，标签列表和用户标签会忽略其权限中的 ``(deny)`` 条目。在 15.11 中，被拒绝的用户、组或角色将不再获得该标签，也看不到其他用户拥有的用户标签（所有者仍可看到）。拒绝共享角色（默认为 ``{role}guest``）会使用户标签对所有者以外的所有人隐藏。在目录用户的组尚未解析期间，带有任何 ``(deny)`` 条目的标签或用户标签不会显示。如果仍希望显示该标签或用户标签，请从其权限中删除 ``(deny)`` 条目。

.. _upgrade-1511-chat-errors:

聊天 API 中 LLM 错误的状态码
----------------------------

``POST /api/v2/chat`` 对 LLM 的失败返回专用的状态码。直到 15.10，这类失败全部为 ``500`` ``internal_error``。在 15.11 中，LLM 受到速率限制、无法连接、响应过慢、拒绝认证信息、缺少模型或不可用时返回 ``503`` ``service_unavailable``，``error.details.error_code`` 中是 LLM 的错误码。只把 ``500`` 当作失败处理的客户端，也需要处理 ``503``。请参阅 :doc:`../api/api-chat`。

.. _upgrade-1511-too-long-search-parameters:

过长的 ``collapse_group`` 和 ``track_total_hits`` 为无效请求
------------------------------------------------------------

``GET /api/v2/search`` 对超过 ``api.param.max.length`` 的 ``collapse_group`` 和超过 100 个字符的 ``track_total_hits`` 返回 ``400`` ``invalid_request``。请参阅 :doc:`../api/api-search`。

.. _upgrade-1511-badword-length:

排除词汇最长为 120 个字符
-------------------------

排除词汇页面和管理 API 不接受更长的词，CSV 上传时会跳过该词并输出警告。

从 15.9 升级到 15.11
====================

本节的变更适用于从 15.9 或更早版本升级到 15.11 的情况。如果从 15.8 或更早版本升级，请在阅读本节之后，继续阅读下一节“从 15.8 升级到 15.11”。

.. _upgrade-1510-client-ip:

日志中记录的客户端 IP 地址
--------------------------

直到 15.9，审计日志的 ``ip`` 和搜索日志的 ``clientIp`` 都会原样记录请求的 ``X-Forwarded-For`` 头的值，而不论请求来自何处。如果包含多个地址，则全部记录，客户端也可以发送任意值。
15.11 按与速率限制（:doc:`../config/rate-limiting`）相同的规则确定地址。只有当请求的来源包含在 ``rate.limit.trusted.proxies`` （默认值为 ``127.0.0.1,::1``）中时，才会使用 ``X-Forwarded-For`` （如果分为多行，则使用所有行）和 ``X-Real-IP``，并且 ``X-Forwarded-For`` 从右端开始读取，记录第一个不是信任代理的地址。不包含时，记录来源的地址。即使 ``rate.limit.enabled`` 为 ``false``，此规则也同样适用。

在不包含于 ``rate.limit.trusted.proxies`` 的反向代理之后，所有请求都会以代理的地址记录。要记录原始客户端的地址，请将代理的地址添加到 ``rate.limit.trusted.proxies`` 中。

如果来自不包含在 ``rate.limit.trusted.proxies`` 中的地址的请求带有 ``X-Forwarded-For`` 或 ``X-Real-IP``，15.11 会向 ``fess.log`` 输出一条警告，其中包含来源的地址和 ``rate.limit.trusted.proxies``。该警告在启动后只输出一次，而不是每个请求都输出，因此只会显示第一个这样的地址，并且不包含该请求头的值。该请求头仍会被忽略，所以除日志外没有任何变化。由于登录表单使用相同的限制（参见下文的“登录表单的次数限制”），这类代理之后的所有客户端都会被算作同一个地址，一旦登录失败次数达到限制，这些客户端的登录都会被拒绝。如果看到该警告，请将代理的地址添加到 ``rate.limit.trusted.proxies`` 中。

.. _upgrade-1510-cipher-key:

``app.cipher.key`` 检查
-----------------------

如果 ``app.cipher.key`` 为空，15.11 会中止启动，并向 ``fess.log`` 输出指明键 ``app.cipher.key`` 的错误。请设置 16、24 或 32 个字符的密钥，或在首次启动之前运行 ``bin/fess-setup init``。如果它仍是 ``fess_config.properties`` 中内置的值（``___change__me___``），启动会继续，15.11 会向 ``fess.log`` 输出警告。爬虫等作业进程不会输出。该密钥用于加密爬取设置和数据存储设置中保存的密码等，而内置的值是公开的。|Fess| 不会自动更改密钥。更改后，用旧密钥加密的值将无法解密，因此请在开始运维之前设置。

密钥长度不正确时，15.11 同样会中止启动。当 ``app.cipher.algorithm=aes``\ （内置的值；``blowfish``、\ ``des`` 和 ``rsa`` 以外的任何值也会选择 AES）时，密钥必须为 16、24 或 32 字节。错误信息会指明 ``app.cipher.key`` 及其字节长度。直到 15.9，|Fess| 使用这样的密钥也能启动，之后加密和解密会因 ``Invalid AES key length`` 等错误而失败。如果 |Fess| 因此无法启动：

- 如果您是从长度有效的密钥改过来的，请重新设置该密钥。以 ``{cipher}`` 开头的已保存值即可重新读取。
- 如果没有这样的密钥（已丢失，或 |Fess| 从未使用长度有效的密钥运行过），请设置由 16、24 或 32 个 ASCII 字符组成的新密钥，并重新输入加密保存的值（参见 :ref:`upgrade-159-carried-over-config` 中关于 ``app.cipher.key`` 的说明）。
- 请勿将旧值截短或补足到有效长度。那是另一个密钥，无法读取旧密钥保存的内容。

.. _upgrade-1510-carried-over-config:

从 15.9 沿用的配置文件
----------------------

步骤 3 的 ZIP 版步骤会从旧安装中复制 ``fess_config.properties``，RPM/DEB 版升级则会保留您修改过的 ``/etc/fess/fess_config.properties``。无论哪种方式，15.11 都会沿用 15.9 的值运行，15.11 中内置值已变更的键也不例外。下列 ``fess_config.properties`` 的键在 15.11 中的值与 15.9.0 不同。

.. list-table::
   :header-rows: 1

   * - 键
     - 15.9.0
     - 15.11
     - 保留 15.9 的值时的影响
   * - ``crawler.failure.url.status.codes``
     - ``404,403,410,401``
     - ``404,403,410,401,5xx``
     - 返回 HTTP 5xx 状态（如 500）的页面不会被记录为失败 URL（请参阅下文的“失败 URL：HTTP 5xx 与疑似 zip 炸弹”）。请添加 ``5xx``。15.8.0 的文件中为 ``404,403,410``。
   * - ``crawler.metadata.content.excludes``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,X-FESS.*``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length``
     - 无。无论列表中是否包含，15.11 都会删除以 ``tk:``、``X-TIKA:`` 或 ``zip:`` 开头的名称，并且不会把 ``Content-Length`` 添加到内容中（请参阅下文的“元数据名称”和“``Content-Length`` 不再被添加到内容中”）。
   * - ``crawler.document.html.pruned.tags``
     - ``noscript,script,style,header,footer,aside,nav,a[rel=nofollow]``
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
     - 使用 15.11 的值时，``<template>`` 元素的内容不再属于 HTML 页面的索引文本。保留 15.9 的值时，仍像以前一样被索引。添加 ``template`` 即可采用新行为；已建立索引的文档只有在重新爬取后才会改变。
   * - ``query.collapse.inner.hits.name``
     - ``similar_docs``
     - ``collapsed_docs``
     - 响应键仍为 ``similar_docs_*``。内置的主题只读取 ``collapsed_docs_*``，因此不会显示折叠的文档数。请改为 ``collapsed_docs``。
   * - ``online.help.name.sereq``
     - ``sereq``
     - ``esreq``
     - “对OpenSearch的请求”页面（``/admin/sereq/``）的帮助图标会打开不存在的 ``sereq-guide.html``。请使用该页面指南的名称 ``esreq``。
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*passphrase|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - ``client.proxyPassword``、``client.secretKey`` 等参数以未加密的形式保存。请设置 15.11 的值，并重新保存包含该参数的配置。
   * - ``index.export.exclude.fields``
     - ``cache,tag``
     - ``cache,tag,content_chunk_vector``
     - Index Export 作业写出的文件中包含分块向量（``content_chunk_vector``）。请在该值中添加 ``content_chunk_vector``。

15.9 之后 ``fess_config.properties`` 中还新增了下列键。15.10 新增了 ``api.search.similar``、``api.search.similar.rate.limit.per.minute``、``authentication.local.username.policy``、``crawler.document.ocr.pdf.max.size``、``crawler.metadata.content.image.includes``、``crawler.progress.interval``、``job.stop.processes.on.shutdown``、``passkey.enabled``、``passkey.origins``、``passkey.rp.id``、``passkey.rp.name``、``password.changed.check.interval``、``query.boost.fuzzy.cjk.enabled``、``query.boost.fuzzy.digit.enabled``、``search.result.link.schemes`` 和 ``thumbnail.fetch.other.host.enabled``。15.11 新增的键见 :ref:`upgrade-1511-carried-over-config`。沿用自 15.9 的文件中没有这些键，因此 15.11 对每个键使用其内置值，并在首次读取该键时输出警告（每个键一次）。警告写入读取该键的进程的日志：Web 应用为 ``fess.log``，爬取时例如为 ``fess-crawler.log``。当前设置下没有任何地方读取的键（例如禁用通行密钥时的 ``passkey.rp.id``、``passkey.origins`` 和 ``passkey.rp.name``）不会输出警告。不会出现故障；如需消除警告，请从 15.11 的文件中添加这些键。

.. _upgrade-1510-failure-url:

失败 URL：HTTP 5xx 与疑似 zip 炸弹
----------------------------------

直到 15.9，返回 HTTP 500 的页面既不会被索引，也不会被记录为失败 URL，因为 ``crawler.failure.url.status.codes`` 的默认值是 ``404,403,410,401``。15.10 添加了代表 500 到 599 所有状态的 ``5xx``，因此这类 URL 会显示在“系统信息”→“失败URL”中（请参阅 :doc:`../admin/failureurl-guide` 和 :doc:`../config/crawler-advanced`）。503 会在爬虫放弃重试之后被记录。

沿用自 15.9 的 ``fess_config.properties`` 仍保留旧列表，此时返回 HTTP 500 的页面仍不会被记录。请在列表中添加 ``5xx``，或与 15.11 的文件对比，然后重启 |Fess|。您自行设置的列表不会因升级而改变，如果希望记录这些页面，也请在其中添加 ``5xx``。15.9 及更早版本会把列表的每一项都当作数字读取，无法读取 ``5xx``，因此回滚之前请将其删除（请参阅 :ref:`回滚步骤 <upgrade-1510-rollback-5xx>` 中的警告）。

15.10 还曾将 Tika 提取器判定为疑似 zip 炸弹而拒绝的文档记录为失败 URL 且不编入索引。15.11 并非如此：在默认设置下，这类文档会以其文本的前 1,000,000 个字符编入索引（这部分没有文本时则不含内容），不记录失败 URL，并在爬虫日志中输出警告。当 ``crawler.ignore.zip.bomb.exception=false`` 或 ``crawler.ignore.content.exception=false`` 时，它会被记录为失败 URL，并且不会被索引。提取出的文本长度超过 ``crawler.document.tika.max.uncompression.size`` （10,000,000 个字符），并且超过文件字节大小的 ``crawler.document.tika.max.compression.ratio`` （2）倍时，该文档会被判定为疑似 zip 炸弹。这两个上限现在是 ``fess_config.properties`` 的键，而不是 ``crawler/extractor+tikaExtractor.xml`` 的属性；请参阅 :ref:`upgrade-1511-crawl-limits`。

.. _upgrade-1510-robots-txt:

robots.txt 中的 Request-rate 和 Visit-time
------------------------------------------

直到 15.9，robots.txt 中的 ``Request-rate`` 行和 ``Visit-time`` 行都会被忽略。15.11 在 robots.txt 处理启用时（``crawler.ignore.robots.txt`` 为默认的 ``false``）会遵守它们。声明了 ``Request-rate`` 的站点现在会被限速：|Fess| 会在该源的下一个 URL 之前等待该速率所对应的间隔（最长 60 秒），因此该站点的爬取可能耗时更长。声明了 ``Visit-time`` 的站点只会在该时间段（UTC）内被爬取：在时间段之外从队列取出的该源的 URL 会被跳过，在同一次爬取中不会重试，也不会记录为失败 URL。从不在该时间段内运行的爬取作业不会刷新该站点的文档，在默认的“删除以前的文档”设置（``day.for.cleanup``，3 天）下，这些文档会在最后一次到达它们的爬取之后约 3 天过期。请将爬取作业安排在该时间段内运行。没有只关闭 ``Request-rate`` 或 ``Visit-time`` 的设置，``crawler.ignore.robots.txt=true`` 会关闭全部 robots.txt 处理。详情请参阅 :doc:`../config/rate-limiting`。

.. _upgrade-1510-removed-pages-robots:

已删除的页面与 robots 指令
--------------------------

- 重新爬取时返回 ``410 Gone`` 的页面，会像返回 ``404`` 的页面一样从索引中删除。在 15.9 及之前，其文档会一直留在索引中直到过期（“删除以前的文档”），且该 URL 会被记录为失败 URL。
- 没有最后修改时间的文档（网站不发送 ``Last-Modified`` 头），在重新爬取时如果其页面返回 ``404`` 或 ``410``，会从索引中删除。在 15.9 及之前，这类文档在过期前一直可以被搜索到。现在，HEAD 请求无法判断时（例如服务器对 HEAD 返回 ``405``）也同样处理。
- 删除了文档的 ``404`` 或 ``410`` 不会被记录为失败 URL。索引中没有文档的 URL 的 ``404`` 或 ``410`` 仍会被记录。

这三项变更在“检查上次修改时间”启用期间（默认启用，请参阅 :doc:`../admin/general-guide`）适用于 HTTP/HTTPS 的 URL。

- PDF、Office 文件等非 HTML 文档，如果其 ``X-Robots-Tag`` 响应头中有 ``noindex`` 或 ``none``，则不会被索引。在 15.9 及之前，只检查 HTML 页面。之前已索引的副本不会因爬取而被删除，请在搜索列表（管理界面）中删除。
- robots 元标签和 ``X-Robots-Tag`` 头按指令逐个读取。在 15.9 及之前，会在值中按文本查找 ``none``、\ ``noindex`` 和 ``nofollow``，因此带有 ``max-image-preview:none`` 的页面不会被索引，其链接也不会被跟踪，而 ``googlebot: noindex`` 这样针对其他爬虫的规则也会应用到 |Fess|。现在两者都会被忽略。

``crawler.ignore.robots.tags=true``，或在爬取配置的“配置参数”中指定的 ``config.ignore.robots.tags=true``，会像对 HTML 一样关闭这两项 robots 变更。值的读取方式请参阅 :doc:`../config/crawler-basic`。

.. _upgrade-1510-user-agent:

通用页面保存的用户代理
----------------------

爬虫的默认用户代理包含 |Fess| 的版本（``Mozilla/5.0 (compatible; Fess/<version>; +http://fess.codelibs.org/bot.html)``）。如果您在 15.8 或 15.9 中保存过管理界面的“系统”→“通用”，“用户代理”字段中显示的字符串就会作为 ``crawling.user.agent`` 保存在 ``system.properties`` 中，已保存的值优先于默认值。因此升级后，爬虫仍会沿用保存时的版本，而不是 15.11。

要使用新的默认值，请从 ``system.properties`` （ZIP 包为 ``app/WEB-INF/conf/``，RPM/DEB 包为 ``/etc/fess/``）中删除 ``crawling.user.agent`` 这一行，或者清空通用页面的“用户代理”字段后保存（空字段会删除该键）。如果不清空字段就保存页面，旧值会被再次写入。凡是把 ``system.properties`` 沿用到 15.11 的情况都适用，例如保留该文件的 ZIP、RPM/DEB 和 Docker 步骤。

.. _upgrade-1510-link-schemes:

搜索结果链接的协议
------------------

15.11 通过 ``fess_config.properties`` 中的 ``search.result.link.schemes`` 决定搜索结果链接和 ``/go/`` 重定向可以使用的协议。默认值与 15.9 及更早版本中内置搜索界面（``bootstrap`` 主题）以固定列表允许的协议相同。

::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

URL 的协议不在列表中的搜索结果不会成为链接。对于经过“显示”路径映射之后 URL 的协议不在列表中的文档，``/go/`` 返回 ``404`` （并向 ``fess.log`` 输出警告）。直到 15.9，``/go/`` 会重定向到“显示”路径映射生成的您自己的协议（例如 ``hammerspoon://``）。如果您使用这样的协议，请将其不带冒号添加到 ``search.result.link.schemes`` 中。请不要添加 ``javascript``、``data`` 或 ``vbscript``。值为空表示不允许任何协议。格式和行为请参见 :ref:`search-result-link-schemes`。

.. _upgrade-1510-session-index:

用于会话的 ``fess_config.session`` 索引
---------------------------------------

15.10 新增了一个可选的存储，将 HTTP 会话保存在搜索引擎中，以便多个 |Fess| 节点共享会话。只有当节点上的环境变量 ``FESS_SESSION_STORE`` 为 ``opensearch`` 时才会启用；否则，每个节点仍像以前一样将会话保存在内存中（请参阅 :doc:`../config/session-store`）。

即使该存储处于关闭状态，|Fess| 也会在启动时创建索引 ``fess_config.session``\ （如果尚不存在）。15.11 创建该索引时不将其加入 ``fess_config`` 别名，因此该别名与 15.9 一样有 26 个索引。由 15.10 创建的索引仍保留在别名中，此时有 27 个索引。无论哪种情况，该索引都不包含在备份导出中，因此即使会话被保存，``fess_config.bulk`` 中也不含任何会话记录。

.. _upgrade-1510-passkey:

用于通行密钥的 ``fess_user.passkey`` 索引
-----------------------------------------

15.10 新增了本地用户使用通行密钥（WebAuthn）登录的功能。该功能默认关闭，设置请参见 :doc:`../config/security-passkey`。

即使该功能处于关闭状态，|Fess| 也会在启动时创建新的索引 ``fess_user.passkey``，因为删除、创建和重命名用户以及管理界面的用户详情页面都会用到它。如果不允许 |Fess| 创建索引，请在升级之前根据 ``fess_indices/fess_user.passkey.json`` 和 ``fess_indices/fess_user.passkey/passkey.json`` 创建 ``fess_user.passkey`` （前缀为 ``index.user.index``，默认值为 ``fess_user``）。该索引不属于 ``fess_user`` 别名，因此通行密钥不在 ``fess_user.bulk`` 备份中。恢复之后，用户需要重新注册通行密钥。

.. _upgrade-1510-libraries:

管理界面和主题的库
------------------

15.11 的管理界面不再内置 Bootstrap、AdminLTE、jQuery、Popper、moment.js、日期和时间选择器以及表单验证库。它使用自己的 ``css/admin/admin.css`` 和 ``js/admin/admin.js`` （原生 JavaScript）以及 Font Awesome 7 Free，并遵循操作系统的深色或浅色设置。数据和设置不受影响。如果您添加了依赖已移除库的管理界面、主题调整或脚本，请修改它们：在管理界面中，``$``、``jQuery``、``moment``、``.modal()``、``.tooltip()``、``.daterangepicker()`` 和 ``.timepicker()`` 均未定义。Bootstrap 的 ``data-toggle`` （``modal``、``collapse``、``tab``）、``data-target`` 和 ``data-dismiss="modal"`` 属性仍然可用，工具提示是浏览器的 ``title`` 文本，``admin.css`` 未定义的 Bootstrap 类没有任何效果。“搜索日志”页面的期间由浏览器的两个日期时间输入框指定；发送给服务器的值不变。

搜索主题不再从 Web 应用程序的根目录获取 Bootstrap、Popper 和 Font Awesome。``css/bootstrap.min.css``、``css/font-awesome.min.css``、``css/fonts/``、``js/bootstrap.min.js`` 和 ``js/popper.min.js`` 已被删除，访问时返回 ``404``。内置主题 ``standard`` 在 ``themes/standard/assets/vendor/`` 下带有自己的副本（Bootstrap 5.3.9、Popper 2.11.8、Font Awesome Free 7.3.1），``fess-themes`` 仓库中显示图标的主题也是如此。Font Awesome 7 沿用版本 5 和 6 的图标名称，并在加载 ``v4-shims.min.css`` 后也显示旧的 ``-o`` 名称（``fa fa-star-o``），只附带 ``woff2`` 字体。

仍链接已删除文件的主题会丢失样式、脚本或图标。在 15.9 中自行创建或上传的主题，按升级步骤复制到 15.11 时也是如此（参见 :doc:`../dev/theme-development`）：

- 对于 |Fess| 项目发布的主题，请安装包含 Font Awesome 7 的 15.11 版构建（``bin/fess-setup install theme <name>``，或在“系统”→“主题”→“安装”中选择列表里最新的版本）。
- 对于自己的主题，请将这些库复制到主题内（例如 ``assets/vendor/`` 下），并在 ``index.html`` 中以 ``{{themePath}}/assets/vendor/...`` 的形式链接。

.. _upgrade-1510-suggest-candidates:

从文档生成的建议候选词
----------------------

15.10 会将日语文档中相邻名词的连续序列（复合词，例如 ``新型コロナ`` 或 ``健康診断``）添加到建议候选词中，并且不再将无意义的片段作为候选词：仅由促音和长音符号组成的词、不含字母或数字的词、``なかっ`` 这样的形容词活用形，以及在语言为 ``ja`` 或未设置的文档中的单个 ASCII 字母或数字、单个平假名或片假名。详情请参见 :doc:`../admin/suggest-guide`。

升级时无需任何操作。15.9 创建的建议索引会原样使用，直到下一次运行“Suggest Indexer”作业（默认每天 12:00 运行；也可以从 [系统 > 调度器] 立即启动）。该作业会使用新的候选词构建新索引并切换到新索引。排除词汇和追加词汇会像以前一样根据各自的配置注册到新索引中，因此会被保留。无需清除建议数据。

要恢复 15.9 的候选词，请将以下三个选项添加到 ``FESS_JAVA_OPTS``，重启 |Fess|，然后运行“Suggest Indexer”作业。

::

    -Dfess.suggest.compound.enabled=false -Dfess.suggest.fragment.filter.enabled=false -Dfess.suggest.fragment.inflection.enabled=false

``fess.suggest.fragment.inflection.enabled`` 不依赖于 ``fess.suggest.fragment.filter.enabled``，因此如果不同时设置它，形容词活用形仍会被排除。这些选项由添加搜索日志候选词的 Web 应用程序和“Suggest Indexer”作业的进程使用；|Fess| 会将 Web 应用程序的 ``-Dfess.suggest.*`` 选项传递给该进程。

其他行为变更
------------

- 管理界面“搜索”和“爬网信息”中的“删除全部”需要编辑角色（``admin-searchlist``、``admin-crawlinginfo``）。直到 15.9，只是页面上不显示按钮，仅拥有查看角色（带有 ``-view`` 的角色）的用户发出的请求也会被接受。
- 映射字典的条目必须填写转换后的值（``output``）。直到 15.9，省略它时管理界面和管理 API 也会接受，并且不保存任何内容。
- 在搜索中，用双引号括起来的单个词（如 ``"less"``）只匹配该词。直到 15.9，长度不少于 ``query.boost.fuzzy.min.length`` （默认值为 ``4``）的词还会附加模糊匹配条件，因此包含 ``fess`` 的文档也会匹配 ``"less"``。不带引号的词和指定了字段的词（如 ``content:"less"``）不变。
- 搜索时，``fields.<name>`` 参数的值（例如 ``fields.label=a"b``）作为一个值放入查询，其中的 ``\`` 和 ``"`` 由 |Fess| 转义。自行转义了引号的客户端（``fields.label=a\"b``）在 15.9 及之前会得到引号，因为查询解析器会去掉反斜杠；15.11 中反斜杠作为值的字符保留，因此请直接发送未转义的值。``x" OR label:"other`` 这样的值是一个值，不能添加条件。搜索查询 ``q`` 中没有配对的 ``"`` （例如 ``5" pipe``）不再以错误页面结束：会对引号转义后重试搜索。``ex_q`` 是查询语法，不会被转义。
- 已登录的用户由会话识别，而不是由请求携带的 ``userCode`` 参数或 Cookie 识别（例如收藏 API）。匿名请求仍使用其携带的 ``userCode`` 参数或 Cookie，但属于已登录用户的代码会被忽略，客户端会获得自己的 ID。
- ``suggest.popular.word.cache.expire`` 按秒读取，与 ``fess_config.properties`` 和 :doc:`../config/properties` 中的说明一致。直到 15.9，该值被当作分钟使用，因此默认值 ``60`` 会让热门词缓存 60 分钟；15.11 中是 60 秒。若要保持更长的缓存，请设置以秒为单位的更大值（60 分钟为 ``3600``）。每次建议作业运行之后，缓存也会被清除。
- 按文档 ID 获取文档时，现在也会像搜索一样应用虚拟主机过滤。直到 15.9，``/api/v2/cache/{docId}``、``/go/`` 重定向、缩略图、收藏端点以及其他按文档 ID 获取文档的处理只应用角色过滤，因此角色匹配时，也会对属于其他虚拟主机的文档作出响应。15.11 中，这样的文档会被视为不存在。与搜索一样，当请求确定了虚拟主机时，不含虚拟主机值的文档不会被返回。对于没有确定虚拟主机的请求（默认主机），行为不变。
- 建议作业不再从搜索中被隐藏的文档中获取词语。没有 ``role`` 值的文档，以及带有拒绝条目的文档（值以 ``role.search.denied.prefix``\ （默认值 ``D``）开头，后接用户、组或角色的前缀，默认即 ``D1``、``D2``、``DR``）都会被跳过。直到 15.9，这些文档中的词语会建议给所有用户。同时带有允许条目和拒绝条目的文档会整体跳过，因为建议请求无法表达只拒绝某一个用户。已经从这类文档生成的建议条目，会通过清除旧建议数据的常规处理过期。
- 登录次数限制不再区分用户名的大小写。直到 15.9，``Admin`` 和 ``admin`` 被当作不同的用户名统计，因此变换写法分散进行的失败不会达到同一账户的失败上限（5 次）。15.11 无论是登录表单（``/login/``）还是 ``/api/v2/auth/login``，都把大小写不同的写法统计为同一个账户。
- 不发送旧密码调用 ``POST /login/changePassword`` 时，15.9 及之前返回 HTTP 500。15.11 返回验证错误，密码不会改变。
- 对管理界面表单的 POST 不包含 ``crudMode`` 时（例如来自脚本的调用），15.9 返回 HTTP 500（15.8 及更早版本不会返回 500）。15.11 返回验证错误。
- 删除插件只针对插件目录正下方的文件。名称或版本中包含 ``../`` 时，不会删除目录之外的文件，而是在 ``fess.log`` 中输出警告。直到 15.9，这样的名称可以删除目录之外的文件。删除在后台执行，因此无论删除是否成功，``DELETE /api/admin/plugin`` 都返回 ``status`` 为 ``0`` 的响应。请在 ``fess.log`` 中确认结果。
- 本地用户的密码被更改、用户的角色或群组被更改，或用户被删除后，该用户的其他登录会话会在下一次检查时结束（见下）。15.9 及更早版本中，其他会话会一直保持打开，只有执行更改的会话会结束（且仅限通过 ``/api/v2`` 更改密码的情况）；更改角色或群组以及删除用户都不会结束任何会话。用户本人的更改和管理员的更改（用户管理界面和 Admin API）都适用。每个会话最多每隔 ``password.changed.check.interval`` 秒（默认值 ``60``，参见 :doc:`security`）从用户索引读取一次更改，因此其他会话会在该时间内结束。LDAP 和 SSO 用户不在检查范围内。升级前已开始的会话（仅在会话被持久化或复制的配置下；默认配置重启后不会保留会话）会在其 HTTP 会话创建之后密码被更改时结束；升级前更改的密码没有记录更改时间，因此这类会话会保持打开。启动时会向用户索引添加 ``password_changed_at`` 字段，因此无需重新索引。
- LDAP 登录会先去除输入的用户名前后的空白再进行处理。15.9 及更早版本中，会话的用户 ID、审计日志和登录次数限制使用的是输入原样的名称（例如前面带有空白的名称），因此被视为同一账户的另一种写法。另外，``ldap.max.username.length`` 的截断在 15.9 及更早版本中只应用于绑定，用户名、角色搜索、权限名称和会话仍使用截断前的名称。15.11 在所有这些地方都使用截断后的名称（参见 :doc:`../config/ldap-integration`）。
- 以 UTF-8 计超过 72 字节的密码在设置或修改时会被拒绝（用户管理界面、登录表单中的强制修改密码、``/api/v2/auth/password`` 和 Admin API），与 ``password.max.length`` （默认 ``100``）允许的长度无关。BCrypt 只读取前 72 字节，因此直到 15.9，更长的密码也会被接受，并且只用前 72 字节进行验证：无论后面是什么都可以登录。非 ASCII 字符占用多个字节（大多数日文、中文和韩文字符占 3 字节）。拒绝时的消息是“密码长度不能超过 72 个字节。”（``errors.password_too_long``），``/api/v2/auth/password`` 会把该键作为 ``reason`` 与 ``max_bytes`` 一起返回。现有账户不受影响：登录时不检查长度，因此升级前设置的超过 72 字节的密码仍可登录。但它仍只用前 72 字节验证，请修改它。
- 15.11 的 ``audit.log`` 记录与 15.9 有三点不同（请参阅 :doc:`security`）。``ACCESS`` 记录新增了字段 ``method`` （HTTP 方法）和 ``id`` （请求参数 ``id``，仅在存在时）。新的操作 ``UPDATE_PASSWORD`` 会记录密码修改，以及执行操作的用户（``user``）和被修改密码的用户（``target``）。被访问令牌检查拒绝的 Admin REST API 请求现在会记录为 ``ACCESS_DENIED``。如果有解析 ``audit.log`` 的程序，请确认它能处理这些变化。
- 其他网站上指向 ``/logout/`` 的链接不再结束会话。跟随这种链接的浏览器会在请求头 ``Sec-Fetch-Site`` 中说明这一点（``cross-site``，同一站点的其他主机名则为 ``same-site``），|Fess| 会返回重定向到登录页面的响应，既不结束会话，也不写入注销记录。直接输入的地址、书签、|Fess| 内部的链接，以及搜索页面和管理界面的注销都不变。因此，自家门户等为 |Fess| 提供的注销链接将不再起作用，用户请在 |Fess| 自身的页面中注销。浏览器只向 HTTPS 地址和 ``localhost`` 发送该请求头，因此从其他主机以普通 HTTP 提供的 |Fess| 不受影响。
- 过期的用户编辑会被拒绝。用户管理界面的编辑表单带有已保存用户的版本，``PUT /api/admin/user/setting`` 请求体中的 ``version_no`` 也是如此。如果用户在被读取之后发生了变更（被其他管理员、用户本人，或因删除了用户拥有的角色或组），则不会写入任何内容：页面显示“用户已被其他人更改。请重新加载后再试。”，Admin API 则返回 HTTP 400，``status`` 为 ``1``，消息相同。15.9 及更早版本中，表单和 API 的任意 ``version_no`` 都会覆盖在该变更之上保存。用户列表会返回每个用户的实际 ``version_no``，因此从 ``GET /api/admin/user/settings`` 或 ``GET /api/admin/user/setting/{id}`` 读取的值可以原样发回；被拒绝后，请重新读取用户。|Fess| 自身写入用户时版本也会改变（重新生成密码哈希的登录、删除通行密钥时结束用户其他会话的处理、修改密码），因此读取用户后跨过此类写入再等待的客户端同样会被拒绝（:doc:`../api/admin/api-admin-user`）。
- 同一本地用户携带相同 ``current_password`` 的两个 ``POST /api/v2/auth/password`` 请求同时到达时，不再两个都成功。只有在保存的密码仍是已验证的 ``current_password`` 时才会写入密码，因此后处理的请求返回 ``409`` （``conflict``）且不做任何更改；客户端需要确认当前密码后重试。15.9 及更早版本中，两者都返回 ``200``，以最后一次写入为准（:doc:`../api/api-auth`）。这仅适用于本地用户：通过目录（LDAP）登录的用户的密码在目录中修改，当前密码不会与本地哈希比较，因此同时到达的请求仍可能都成功。
- 密码哈希算法现在是一个组件。保存的 ``{id}hash`` 值中的 ID 和 ``app.password.algorithm`` 中的 ID 会被解析为 DI 组件 ``<id>PasswordEncoder`` （|Fess| 注册了 ``bcryptPasswordEncoder``），因此插件可以提供带有自身长度限制的其他算法（参见 :ref:`webapp-plugin-password-encoder`）。只要 ``app.password.algorithm`` 为 ``bcrypt``，就没有任何变化。如果它指定了没有组件的 ID（例如删除插件 jar 之后），|Fess| 仍会启动，哈希带有其他 ID 的用户仍可登录，但哈希带有该 ID 的用户无法登录，设置密码也会失败，并给出指明 ``app.password.algorithm`` 的错误。``index.user.initial_password`` 超过算法接受的长度（BCrypt 为 72 字节）的全新安装无法启动：它会在创建用户索引之前停止，并给出指明该属性的消息。已存在 ``admin`` 用户的安装只会记录一条警告。
- 新增设置 ``authentication.local.username.policy`` （默认 ``preserved``）。与 15.9 相同，|Fess| 仍按输入原样比较本地用户的名称，因此 ``Alice`` 和 ``alice`` 是两个用户。设为 ``mapped`` 后，在用户管理界面或通过 Admin API 创建或重命名本地用户时，如果忽略字符宽度、大小写和 Unicode 组合方式后名称与其他用户的名称相同，或是 ``authentication.admin.users`` 中某个条目的另一种写法，就会被拒绝。登录、用户 ID、保存的名称、权限和已建立索引的文档都不会改变。详细信息和限制请参见 :ref:`local-username-policy`。
- 1 KB 及以上的脚本、样式和 SVG 文件现在默认以 gzip 压缩后发送；15.9 不压缩任何内容。页面和 JSON 不会被压缩。可通过 ``tomcat_config.properties`` 中的 ``tomcat.compression`` （``on`` 或 ``off``）和 ``tomcat.compression.mime`` （添加到列表中的类型，以逗号分隔）进行控制。沿用自 15.9 的 ``tomcat_config.properties`` 中没有这两个键，因此压缩处于开启状态。如果 |Fess| 前面的反向代理自行压缩响应，请设置 ``tomcat.compression=off``。
- 内置 ``standard`` 主题的文件以 ``Cache-Control: no-cache`` 和 ``ETag`` 发送，文件未变化时，浏览器会携带 ``If-None-Match`` 再次请求并得到 ``304``。直到 15.9，它们带有 ``max-age=86400``，因此浏览器会将已更新的文件保留最长 24 小时。
- 设置可以通过环境变量而不是 ``-D`` 选项来指定：``fess_config.properties`` 的键使用 ``FESS_CONFIG_<KEY>``，``system.properties`` 的键使用 ``FESS_SYSTEM_<KEY>`` （键使用大写，字母和数字以外的每个字符都替换为 ``_``；``search_engine.password`` 对应 ``FESS_CONFIG_SEARCH_ENGINE_PASSWORD``）。有值的 ``-D`` 选项优先于环境变量，环境变量优先于 ``fess_config.properties``；``system.properties`` 中已有的键不会被覆盖。与 ``-D`` 选项不同，环境变量不会被 ``ps`` 或 ``docker top`` 显示，系统信息也会屏蔽其值。在 15.9.0 中，保存通用页面时会把其中的所有设置（包括保持默认值的值）写入 ``system.properties``，而保存在那里的键优先于 ``FESS_SYSTEM_<KEY>``。因此升级后，对于 15.9.0 中保存通用页面时存入的键，``FESS_SYSTEM_*`` 环境变量不起作用，直到从 ``system.properties`` 中删除这些行为止。15.11 在保存通用页面时，对于 ``system.properties`` 中尚未包含的键，如果字段保持为来自 ``-Dfess.system.<key>`` 或 ``FESS_SYSTEM_<KEY>`` 的值，则不会写入；在页面上更改的值会被保存，并从此优先。
- 当机密值（密码、API 密钥或私钥）以 ``-Dfess.config.<key>`` 或 ``-Dfess.system.<key>`` 选项给出时，15.11 会在启动时向 ``fess.log`` 输出一条警告，其中包含键名和应改用的变量，但不包含值。
- 环境变量 ``FESS_SESSION_STORE=opensearch`` 会把 HTTP 会话保存在搜索引擎中，以便多个节点共享。默认关闭（请参阅 :ref:`用于会话的 fess_config.session 索引 <upgrade-1510-session-index>` 和 :doc:`../config/session-store`）。
- 另外 19 个管理 API（例如 ``webconfig``、``fileconfig``、``dataconfig``、``role``、``group``、``labeltype``、``pathmap`` 和 ``scheduler``；不包括 ``tagtype``、``general``、``theme`` 和 ``dict``）的 ``PUT /api/admin/<name>/setting`` 会像上面的用户 API 一样拒绝过期的 ``version_no``，返回 HTTP 400，``status`` 为 ``1``。直到 15.9，该值从不比较，列表返回 ``-1``，因此发送固定 ``version_no`` 的脚本现在会失败：请发送从 ``GET /api/admin/<name>/setting/{id}`` 读取的值，被拒绝后请重新读取该设置。对同一设置的并发更新也会被拒绝：使用相同的 ``version_no`` 同时发送 5 个 ``PUT`` 请求时，只有 1 个生效，其余 4 个返回 HTTP 400，``status`` 为 ``1``。请使用当前的 ``version_no`` 重新发送更新。
- 不带 ``permissions`` 的 ``POST /api/admin/webconfig/setting``、``/api/admin/fileconfig/setting`` 和 ``/api/admin/dataconfig/setting`` 会保存 ``{role}guest``。直到 15.9，它们不保存任何权限。不带 ``permissions`` 的 ``PUT`` 会保留已保存的值；在 15.9 中它会把该字段留空。
- 登录表单、修改密码表单以及用户管理界面的密码字段不再去除密码开头和结尾的空白。直到 15.9，它们会去除，而 ``/api/v2/auth/login`` 和 Admin API 不会，因此通过 API 设置的、前后带有空白的密码无法通过表单登录。现在所有入口都按输入原样接受密码。如果某用户的密码在 15.9 中保存时空白被去除了，则该用户需要输入不带空白的密码。
- 无法编译的正则表达式在保存时会被拒绝：Web 和文件爬取设置的包含与排除模式、标签类型的路径，以及路径映射的正则表达式。此前保存的值保持原样，在更正之前无法原样再次保存。在 15.9 中，已保存的带有无效正则表达式的路径映射会导致每次搜索都没有命中结果（``fess.log`` 中会显示来自 ``PathMapping`` 的 ``PatternSyntaxException``）。15.11 会跳过这样的路径映射：搜索会返回命中结果，其他路径映射仍然适用，``fess.log`` 中会输出一次类似 ``The regex of the path mapping "(" is not valid, so the mapping is skipped`` 的警告。请更正或删除该路径映射。
- 搜索页面的标签菜单、管理界面表单中的标签选项以及为已爬取文档添加标签，都会使用所有标签类型。直到 15.9，只读取前 ``page.labeltype.max.fetch.size`` （1,000）个标签类型，因此超出的标签类型不会出现在菜单和表单中，本应由其添加标签的文档也没有被添加标签。现在该设置只用于管理界面中标签类型列表的每页大小。标签类型超过 1,000 个时，``/api/v2/ui/config`` 的响应会变大（每个标签类型约 45 字节）。
- 用全角字符书写的权限条目（例如用日语键盘输入的 ``（deny）{user}name`` 或 ``(deny)｛user｝name``），会在管理界面的权限字段和 Admin API 中被拒绝，并显示要求改用半角写法（如 ``(deny){user}name``）的消息。直到 15.9，这样的条目会被保存为不匹配任何人的值或被丢弃，因此本应隐藏文档的 deny 没有效果。标记后面的名称不会被改变，因此用日语或全角字母命名的角色仍然可以使用。
- 在 ``(allow)`` / ``(deny)`` 前缀或名称开头处带有不可见字符（零宽空格、字节顺序标记或控制字符）的权限条目（例如 ``(deny)<U+200B>{user}name``）会被拒绝，并显示要求删除该字符的消息。这种字符通常是在粘贴文本时一起带入的。直到 15.9，这样的条目会被保存为不匹配任何人的值或被丢弃。位于名称中间或末尾的此类字符不会被拒绝。不换行空格（U+00A0）、数字空格（U+2007）或窄不换行空格（U+202F）会被视为空格：条目首尾的这类字符会被去除（直到 15.9，它会随条目一起保存，该条目因此不匹配任何人）；在 ``(allow)`` / ``(deny)`` 前缀之后紧接着或在名称开头带有这种字符的条目（例如 ``(deny)<U+00A0>{user}name``）会像 ASCII 空格一样被拒绝；15.9 以这种形式保存的值在更正之前会保持原样。通过 Admin API ``POST`` 爬虫配置时，如果 ``permissions`` 只包含这类空格，会与空值一样设置为 ``{role}guest``。
- 已登录的用户打开 ``/login/`` 时，会被重定向到登录后会进入的页面：管理员为仪表板，拥有管理角色的用户为其角色允许访问的第一个管理界面，其他用户为搜索页面。匿名访问者仍会看到登录表单。要以其他账户登录，请先注销。其他网站上指向 ``/logout/`` 的链接（见上文）会保留会话，因此同样会到达该页面。
- 以 ``$2b$`` （Python 的 bcrypt 及许多其他系统）或 ``$2y$`` （PHP、``htpasswd -B``）开头的已保存 ``{bcrypt}`` 哈希，现在会像 ``$2a$`` 哈希一样被验证。直到 15.9，此类用户的登录总是失败。新的哈希仍以 ``$2a$`` 写入。
- 搜索引擎无法连接时，管理界面返回 ``503`` （15.9 及更早版本为 500），登录表单会显示搜索引擎不可用的提示，而不是错误页面。搜索引擎不可用期间，``/go/`` （搜索结果的链接）也会返回 ``503`` （15.9 及更早版本为 ``404``）。这些 ``503`` 响应带有 ``Retry-After: 5``。搜索引擎重置连接时也会被视为不可用，因此返回 ``503`` 而不是 ``500``。
- 当某个 |Fess| 索引拒绝写入（带有写入阻止）时，``GET /api/v2/health`` 的 ``engine.status`` 为 ``YELLOW``，直到 15.9 为 ``GREEN``。不属于 |Fess| 的索引上的写入阻止会被忽略。
- 15.11 的 SAML 插件（``fess-sso-saml``）使用 saml4j 代替 java-saml。旧库中有而新库不使用的 ``saml.*`` 属性，例如 ``saml.security.digest_algorithm`` 或 ``saml.sp.contact``，会被忽略；会向 ``fess.log`` 输出一条列出它们的警告。15.11 的 OpenID Connect 插件（``fess-sso-oidc``）默认使用 PKCE（S256）。对于拒绝 PKCE 的 OpenID 提供方，请在 ``system.properties`` 中设置 ``oic.pkce=false`` （请参阅 :doc:`../config/sso-oidc`）。
- 设为 ``entraid.use.ds=true`` （默认值）时，15.11 的 Entra ID 插件（``fess-sso-entraid``）仅对租户的成员账户（Microsoft Graph 中 ``userType`` 为 ``Member``）将登录用户名称的本地部分（``name@domain`` 中的 ``name``）添加为用户级权限。15.9 及之前对来宾账户也会添加。来宾仅能通过该权限找到的文档将不再对其显示；完整的用户名和对象 ID 仍然是权限。登录刚完成、Microsoft Graph 作出响应之前，成员也暂时没有该权限。无论 ``entraid.use.ds`` 如何设置，如果在得到响应之前查询账户是否为成员失败，搜索界面会提示用户无法完整加载其组和角色权限（请参阅 :doc:`../config/sso-entraid`）。
- 当 Entra ID 拒绝续订用户的令牌时，15.11 的 Entra ID 插件（``fess-sso-entraid``）会在下一次请求时结束登录会话：刷新令牌已被吊销、账户已被禁用、其密码已被重置、其登录已被阻止，或 Entra ID 出于条件访问、登录频率策略等策略原因要求重新登录。搜索界面、``/api/v2`` 和管理界面都是如此，用户需要通过 Entra ID 重新登录。15.9 及之前，会话会保持登录时的组继续进行。续订会在访问令牌即将过期时进行。使用 ``FESS_SESSION_STORE=opensearch`` 时，在处理登录的节点以外的节点上使用的会话不会在该节点上结束（请参阅 :doc:`../config/sso-entraid`）。
- 15.11 的 OpenID Connect 插件（``fess-sso-oidc``）和 SAML 插件（``fess-sso-saml``）对于 ``system.properties`` 中没有的 ``oic.*`` 键和 ``saml.*`` 键，会从 ``-Dfess.system.<key>`` 选项和环境变量 ``FESS_SYSTEM_<KEY>`` 中读取。在 15.9 及之前，插件对其中的大多数键会忽略这样的值。升级前，请检查服务器的 JVM 选项和环境变量中是否有您并不打算使用的 ``oic.*`` 和 ``saml.*`` 值，尤其是 ``oic.pkce``、``oic.jwks.uri``、``saml.idp.x509cert*`` 和 ``saml.security.*``。现在，不对应任何 ``saml.*`` 键的选项会使所有 SAML 登录失败；``-Dfess.system.oic.token.server.url=`` 这样值为空的选项，在未设置环境变量时会用空值替换默认值。``system.properties`` 中保存的值仍然优先。详情请参阅 :doc:`../config/sso-oidc` 和 :doc:`../config/sso-saml`。
- 15.11 的 SPNEGO 插件（``fess-sso-spnego``）对于 ``system.properties`` 中没有的 ``spnego.*`` 键，也会从 ``-Dfess.system.<key>`` 选项和环境变量 ``FESS_SYSTEM_<KEY>`` 中读取。直到 15.9，插件会忽略这类值。升级之前，请检查服务器的 JVM 选项和环境变量中是否存在您不打算使用的 ``spnego.*`` 值，尤其是 ``spnego.allow.localhost`` 和 ``spnego.allow.unsecure.basic``。``system.properties`` 中保存的值仍然优先。详细内容请参阅 :doc:`../config/sso-spnego`。
- 使用 15.11 的 SPNEGO 插件（``fess-sso-spnego``）时，Basic 认证登录还需要服务器主体的服务票据。在 Active Directory 中，服务器主体的账户需要具有服务主体名称，其他领域的用户需要有通向服务器领域的信任关系。因该原因被拒绝的登录与密码错误一样返回 401，原因会以 ``Basic Auth refused: ...`` 记录在 ``logs/server_0.log`` （ZIP 版）中。详细内容请参阅 :doc:`../config/sso-spnego`。
- 管理 API 的调用不再创建 HTTP 会话：带有有效或无效访问令牌的调用（包括被 HTTP 401 拒绝的调用）不会设置 ``JSESSIONID`` Cookie。直到 15.9，每次这样的调用都会创建一个会话。通过 ``/api/v2/auth/login`` 登录仍会创建其会话。
- 请求中没有 ``Accept-Language`` 头时，即使服务器的默认区域设置是其他语言，API 拒绝消息也使用英语；错误代码不变。直到 15.9，消息遵循服务器的默认区域设置。要获得其他语言的消息，请发送 ``Accept-Language``。
- ``Accept-Language`` 为 ``zh-Hans`` 的请求会得到简体中文，``Accept-Language`` 为 ``zh-Hant``、``zh-HK`` 或 ``zh-MO`` 的请求会得到繁体中文。直到 15.9，这些请求都会回退为英语。
- 声明为 ISO-8859-1 的 HTML 页面会按 ``windows-1252`` 解码，因此 0x80-0x9F 范围内的字符（例如弯引号和欧元符号）会被索引，而不是被丢弃。升级前爬取的文档在重新爬取之前仍保留旧的文本。
- Web 认证和文件认证页面不再显示已保存的密码：密码字段为空，保持为空保存时会保留已保存的密码。当已保存的密码无法解密时，不带密码的 ``webauth`` 或 ``fileauth`` 管理 API 的 ``PUT`` 会以 HTTP 400 被拒绝。
- 用户管理界面的用户表单中的角色选项会列出所有角色。直到 15.9，只提供前 1,000 个角色。
- 访问令牌的管理界面以固定长度的掩码显示令牌，而不是其值。请从页面复制该值，而不是读取它。
- 关闭 |Fess| 现在也会停止正在运行的作业的进程（爬虫、Suggest Indexer、缩略图生成器、分块向量索引器和 Python 作业）。直到 15.9，这些进程不会被停止：例如向 |Fess| 进程发送 ``SIGTERM`` 之后，正在运行的爬虫仍会继续爬取。以这种方式中断的作业不会完成，请重新运行。要让这些进程继续运行，请在 ``fess_config.properties`` 中设置 ``job.stop.processes.on.shutdown=false``。但是，如果停止 |Fess| 的一方也会结束这些进程（例如 DEB/RPM 包的 systemd 单元或停止容器），则该设置无法让它们继续运行。

.. _upgrade-1510-experimental:

实验性（Experimental）功能
----------------------------

从 15.10 起，部分功能被标记为实验性功能（请参阅 :doc:`../config/experimental-features`）：通行密钥（WebAuthn）登录、OpenSearch 会话存储、相似文档 API、用户标签、在搜索引擎中执行 Rank Fusion、语义搜索、内容分块以及 AI 搜索模式。

用户标签、在搜索引擎中执行 Rank Fusion、语义搜索、内容分块和 AI 搜索模式在以前的版本中就已提供；此项指定本身不改变它们的行为和设置。对于每个已启用的实验性功能，|Fess| 会在启动时向 ``fess.log`` 输出警告。

从 15.11 起，在搜索引擎中执行 Rank Fusion 不再是实验性功能，语义搜索的设置方式也已更改（请参阅 :ref:`upgrade-1511-rank-fusion-mode` ）。

.. _upgrade-1510-new-api:

15.10 新增的 API
----------------

15.10 新增了以下 API。OpenAPI 的变更仅为新增，现有客户端无需修改即可继续使用。

- ``GET /api/v2/documents/{docId}/similar``：列出内容相同的文档（:doc:`../api/api-similar`）。调用受 ``api.search.similar.rate.limit.per.minute`` （默认 ``30``）限制。仅当设置了 ``api.search.similar=true`` 时可用（默认禁用）。可通过 ``GET /api/v2/ui/config`` 的 ``features.similar_documents`` 确认。
- ``GET /api/v2/ui/config`` 中的 ``theme_settings``：管理界面“系统”→“通用”中“主题设置”的内容（:doc:`../api/api-uiconfig`）。
- ``GET /api/admin/crawlinginfo/progress``：正在运行的爬取设置各自的进度（:doc:`../api/admin/api-admin-crawlinginfo`）。
- ``/api/admin/failureurl`` 中的 ``mime_type``、``http_status_code``、``content_length``：失败 URL 的响应信息（:doc:`../api/admin/api-admin-failureurl`）。
- ``/api/v2/auth/passkey``：使用通行密钥（WebAuthn）登录，以及注册、列出和删除通行密钥。默认关闭；关闭时所有端点都返回 ``404`` （:doc:`../config/security-passkey`）。
- ``GET /api/v2/ui/config`` 中的 ``result_link_schemes`` 和 ``features.passkey_enabled``：搜索结果可以链接的协议，以及通行密钥是否可用（:doc:`../api/api-uiconfig`）。

.. _upgrade-1510-implicit-fuzzy:

隐式模糊匹配改为作用于分析后的词
--------------------------------

对于不带 ``~`` 的普通搜索词，当其长度不少于 ``query.boost.fuzzy.min.length``\ （默认值 ``4``）时，|Fess| 会附加一个权重很小的隐式模糊匹配条件（``query.boost.fuzzy.*``）（参见 :doc:`../user/search-fuzzy` 中的说明）。直到 15.9，该条件把输入的文本原样与索引中的词进行比较，而索引中的词是以分析后的形式（转换为小写等）保存的。因此含有大写字母的词或经过词干处理的词，被计算为比实际更远离索引中的词，几乎无法模糊匹配。

15.11 先用搜索分析器分析输入的文本，再进行比较。直到 15.9 无法匹配的拼写差异现在可以匹配。另一方面，对于订单号、型号、工单 ID 等含有数字的搜索词（例如 ``ZQFZ15`` 或 ``zqfz15``），不再附加隐式模糊匹配条件。含有数字的词通常是标识符，模糊匹配会连拼写相近的其他标识符（如 ``ZQFZ14``）也一并命中。在 15.9 中，只用小写字母和数字输入的标识符（如 ``zqfz15``）会匹配相近的标识符，而在 15.11 中只匹配它本身。仅由字母构成的标识符（例如 ``ABCD`` 对应的 ``ABCE``）仍可能匹配拼写相近的标识符。包含搜索词本身的文档通常排名更靠前，但只包含相近标识符的文档也会加入结果。

对于仅由字母构成的标识符，如需避免这种情况，请执行以下任一操作。

- 用双引号括起该词（``"ABCD"``）。用双引号括起来的单个词会被当作短语，只匹配该词（参见上文“其他行为变更”）。
- 若要在所有搜索中取消隐式模糊匹配条件，请在 ``fess_config.properties`` 中设置 ``query.boost.fuzzy.min.length=-1`` 并重启 |Fess|。

如果希望含有数字的搜索词也附加隐式模糊匹配条件（标识符将再次匹配拼写相近的标识符），请将 ``query.boost.fuzzy.digit.enabled`` 设置为 ``true``\ （默认值 ``false``）。此时上述避免方法也同样适用于这类标识符。

对于包含汉字、平假名、片假名或谚文的文本，默认不附加隐式模糊匹配条件：内置的 ``standard_analyzer`` 会把这类文本切分为两个字符的词元，而 ``AUTO`` 模糊度对此不允许任何编辑。15.9 的条件也无法匹配这类文本中的拼写错误，因此搜索结果通常不会改变。如果 ``title`` 和 ``content`` 使用的分析器不会生成这类词元（例如形态分析器），可将 ``query.boost.fuzzy.cjk.enabled`` 设置为 ``true``\ （默认值 ``false``），使条件也应用于这类文本。

.. _upgrade-1510-tika:

Apache Tika 4 和 ``tika.xml``
-----------------------------

15.9.0 使用 Apache Tika 3.3.2，15.11 使用 Apache Tika 4.3.0。
Tika 4 没有 XML 配置文件，因此 |Fess| 15.11 在代码中构建 Tika 解析器，不再读取 ``tika.xml``。
15.11 的 ZIP 版、RPM/DEB 版和 Docker 镜像中不包含该文件。

在 ``tika.xml`` 中编写的 ``parser-exclude`` 等设置将不再生效，被排除的解析器会重新运行。如果配置目录中残留有以前版本的 ``tika.xml``，|Fess| 会忽略该文件，并在启动时向 ``fess.log`` 输出警告。如果升级后该文件仍然存在，请删除。

- ZIP 版：在 15.9 及更早的 ZIP 版中，该文件位于 ``app/WEB-INF/classes/tika.xml``。15.11 启动时的警告会同时检查 ``app/WEB-INF/classes`` 和 ``app/WEB-INF/conf``。请手动删除该文件
- RPM/DEB 版：该文件为 ``/etc/fess/tika.xml``，如果您没有编辑过，升级时会将其删除。如果编辑过，升级会把您的副本保留为 ``/etc/fess/tika.xml.rpmsave`` （RPM）或 ``/etc/fess/tika.xml.dpkg-bak`` （DEB）。|Fess| 不会读取这些副本，也不会对其发出警告。不再需要时请删除。如果回滚到旧软件包，旧的 ``tika.xml`` 会被重新安装。

.. _upgrade-1510-tika-metadata:

元数据名称
----------

Tika 4 更改了许多元数据名称。例如，``pdf:charsPerPage`` 变为 ``pdf:chars-per-page``，``access_permission:*`` 变为 ``access-permission:*``，``Message:*`` 变为 ``message:*``。对于 Tika 的 ``LegacyKeyMigrationFilter`` 能够识别的名称，|Fess| 会将其还原为 Tika 3 的名称，因此使用这些名称的 ``crawler.metadata.name.mapping`` 设置可以继续使用。该过滤器不会转换的名称将以 Tika 4 的名称传递。例如，Excel 文件的 ``protected`` 现在是 ``msoffice:excel:protected-worksheet``。如果 ``crawler.metadata.name.mapping`` 中使用了这样的名称，请改为 Tika 4 的名称。

Tika 4 新增的元数据与其他元数据一样处理，只要名称不匹配 ``crawler.metadata.content.excludes``，就会添加到内容中。

例外是以 ``tk:``、``X-TIKA:`` 或 ``zip:`` 开头的名称，Tika 将它们用于内部管理（Tika 3 的 ``X-TIKA:Parsed-By`` 现在是 ``tk:parsed-by``）。|Fess| 会在这些名称到达文档之前将其删除。它们不会被还原为 Tika 3 的名称，无论是否列在 ``crawler.metadata.content.excludes`` 中，也都不会添加到内容中。如果在 ``crawler.metadata.name.mapping`` 中映射了 ``X-TIKA:*`` 或 ``tk:*`` 名称，或者在脚本中使用了它们，将无法再获得这些值。

内容中的图像元数据
------------------

15.9 及之前，图像文件（PNG、JPEG、TIFF、GIF、BMP 等）的所有元数据都会添加到内容中，因此图像的内容是一串关于像素、色彩配置文件和相机设置的数值。
15.11 中，对于 MIME 类型为 ``image/*`` 的文档，只有名称与 ``crawler.metadata.content.image.includes`` 匹配的元数据才会添加到内容中。默认情况下，包括 EXIF、XMP、IPTC 的标题、说明、作者、关键字、注释、版权和地名，以及 Windows 资源管理器的属性和 PNG 的文本块。其他元数据仍会被提取，因此可以用于 ``crawler.metadata.name.mapping`` 和脚本。``crawler.metadata.content.excludes`` 同样适用于与该列表匹配的名称。

升级之前已建立索引的图像，其内容在重新爬取该图像之前不会改变。启用“检查上次修改时间”（:doc:`../admin/general-guide`，默认启用）时，重新爬取会跳过未变化的图像，因此内容保持原样。要更新内容，请临时禁用“检查上次修改时间”后爬取一次，或者先从索引中删除这些文档后重新爬取。

爬取配置的 Tesseract 和 PDF 属性文件
------------------------------------

如果爬取配置中指定了 ``config.tika.tesseract.config`` 或 ``config.tika.pdf.config``，请检查对应的属性文件，因为 Tika 4 重命名或删除了部分属性。对于无法应用的每个键，|Fess| 会在 ``fess-crawler.log`` 中输出警告并忽略该键。

- Tesseract 文件中的 ``timeoutSeconds`` 变为 ``timeoutMillis``。|Fess| 会将 ``timeoutSeconds`` 转换为 ``timeoutMillis``\ （数值乘以 1000），但今后请在 ``timeoutMillis`` 中以毫秒为单位编写。``crawler.document.ocr.timeout`` 仍以秒为单位。
- PDF 文件中的 ``ocrStrategy``、``ocrDPI``、``ocrImageType``、``ocrImageFormatName``、``ocrImageQuality``、``ocrRenderingStrategy``、``accessChecker`` 和 ``renderer`` 等属性已从 Tika 4 的 ``PDFParserConfig`` 中删除。|Fess| 会忽略这些属性，并在 ``fess-crawler.log`` 中输出警告。此时 PDF 的 OCR 遵循 Tika 4 的默认行为（自动）：在 ``tesseract`` 可用且 |Fess| 中启用了 OCR 时，对文字很少的页面执行 OCR。
- ``tesseract`` 的位置不能再在 ``tika.xml`` 中设置，Tesseract 文件中的 ``tesseractPath``、``tessdataPath`` 和 ``imageMagickPath`` 也不起作用。``tesseract``\ （以及使用时的 ImageMagick）必须能在爬虫进程的 ``PATH`` 中找到。

字符编码检测
------------

Tika 4 为文本文件报告的字符编码名称可能与 15.9 不同。例如，Shift_JIS 会被报告为 ``windows-31j``，ISO-8859-1 会被报告为 ``windows-1252``，EUC-JP 会被报告为 ``x-eucJP-Open``。

``Content-Length`` 不再被添加到内容中
-------------------------------------

15.8.0 和 15.9.0 会把 ``Content-Length`` 元数据的值添加到文档的内容中。对于纯文本文件，该值为 ``0``，因此索引中的内容末尾会多出一个空格和 ``0``。15.11 不会把 ``Content-Length`` 添加到内容中，无论 ``crawler.metadata.content.excludes`` 是否列出它。该值仍会被提取，因此可以用于 ``crawler.metadata.name.mapping`` 和脚本。升级前已建立索引的文档，其内容在重新爬取之前不会改变。与图像的情况相同（请参阅上文的“内容中的图像元数据”），重新爬取会跳过未变化的文档，因此请临时禁用“检查上次修改时间”后爬取一次，或者先删除这些文档后重新爬取。

登录表单的次数限制
------------------

在 15.9 中，``theme.api.login.rate.limit.*`` 的次数限制只适用于 ``/api/v2/auth/login``，不适用于登录页面（``/login/``）的登录表单。在 15.11 中，登录表单使用相同的限制和相同的计数器。当同一 IP 地址的登录失败达到每分钟 10 次，或同一用户名的密码从同一 IP 地址被拒绝 5 次时，来自该 IP 地址（或该 IP 地址与用户名的组合）的登录将在 ``theme.api.login.lockout.seconds``\ （默认 900 秒）内被拒绝。统计次数时，用户名不区分大小写，因此来自同一 IP 地址的 ``alice`` 和 ``Alice`` 合并为一个计数。用于认证和写入日志的用户名保持输入时的样子。被拒绝期间，即使密码正确也无法登录，页面显示的消息与密码错误时相同。登录成功后，该次尝试占用的名额会被退还。对于可能发送错误密码的脚本，以及许多用户共用一个 IP 地址的环境，请考虑这一限制。

当反向代理将 ``X-Forwarded-For`` 作为单独的行添加时（例如 HAProxy 的 ``option forwardfor``），15.11 会读取所有行，并将从右数第一个不是信任代理的地址作为客户端 IP（参见 :doc:`../config/rate-limiting`）。15.9 及之前只读取第一行（客户端发送的那一行），因此客户端可以自行选择次数限制所用的地址。

爬取配置权限字段中的 (deny)
---------------------------

如果在爬取配置或类似设置的权限字段中，在 ``(deny)`` 后面加空格书写，例如 ``(deny) {user}name``，15.9 不会将其保存为拒绝，而是原样保存带空格的文本。随后在管理界面打开该配置并保存，它会变成允许（``{user}name``）。
15.11 不会转换这样的条目。管理界面和管理 API 会拒绝在 ``(deny)`` 或 ``(allow)`` 后面有空格、或在 ``{user}``、``{group}``、``{role}`` 前面有空格的权限条目，并在权限字段上显示错误。请不加空格，写成 ``(deny){user}name`` 或 ``(allow){user}name``。不含 ``{user}``、``{group}`` 或 ``{role}`` 的 ``(deny)`` 行不会被保存。

在 15.9 或更早版本中保存的设置不会自动修复，管理界面会按保存时的原样显示该条目，开头带有空格。不做修改直接保存，会因上述错误被拒绝。请检查每个使用 ``(deny)`` 的爬取配置的权限字段，将每一条这样的行按 ``(deny){user}name``\ （或 ``(allow){user}name``）的形式重新输入并保存，然后重新爬取。

audit.log 中的控制字符
----------------------

在 LTSV 格式中，字段值中的所有控制字符以及 Unicode 行分隔符（NEL、LS、PS）都会被替换为空格（制表符替换为下划线），因此输入的用户名无法开始第二条记录。15.9 只替换 CR 和 LF。

从 ACL 读取的文件角色
---------------------

在爬取带有 ACL 的文件系统（例如 NTFS）上的本地文件（``file:`` 的 URL），且 ``file.role.from.file`` 保持默认值 ``true`` 时，15.9 会把文件的每个 ACL 条目都变成可以读取该文档的角色，而不管条目的类型和权限。因此，被拒绝读取的用户，或只被授予写入权限的用户，也成为了已建立索引文档的读者。

15.11 会检查每个条目的类型和权限：

- 包含读取数据（``READ_DATA``）的 ALLOW 条目，与之前一样，为该用户或组授予角色。
- 包含 ``READ_DATA`` 的 DENY 条目会产生拒绝角色，即在角色前加上 ``role.search.denied.prefix``\ （默认值 ``D``），与 SMB 爬取使用的前缀相同。搜索会对该用户或组隐藏该文档。
- AUDIT 和 ALARM 条目，以及不包含 ``READ_DATA`` 的条目，会被忽略。

在使用 POSIX 权限的文件系统上，15.10 及之前的版本无论能否读取文件，都会向文件的所有者和组赋予角色。15.11 仅在所有者具有读取权限时向所有者赋予角色，仅在组具有读取权限时向组赋予角色。其他用户（others）的权限与以前一样不会成为角色。

文档会保留建立索引时的角色，直到再次被爬取。要将新规则应用于已有文档，请再次运行文件爬取。差分爬取会重新获取角色发生变化的文件，因此“检查上次修改时间”可以保持启用。

LDAP 的角色 OU 与嵌套组
-----------------------

|Fess| 解析 LDAP / Active Directory 用户的权限时（参阅 :doc:`../config/ldap-integration`），组条目的 DN 决定它是角色（权限前缀 ``role.search.role.prefix``，默认值 ``R``）还是组（``role.search.group.prefix``，默认值 ``2``）。直到 15.9，只要 DN 的任意位置包含文本 ``ou=role``，该条目就是角色，因此 ``OU=Roles-Requests`` 或 ``OU=RoleOwners`` 之下的条目也会被当作角色。

15.11 会解析 DN，只有当某个 ``ou`` 组成部分恰好是 ``Role`` 或 ``Roles``\ （不区分大小写）时，才把条目当作角色。其他所有条目都是组，无法解析 DN 的条目也是组。

因此，``OU=Roles-Requests`` 之类 OU 之下的条目会得到组的权限名称，而不是角色的权限名称（``2name`` 而不是 ``Rname``），权限中包含旧名称的文档将不再匹配这些组的用户。如果依赖这样的 OU，请把条目移到 ``OU=Role`` 或 ``OU=Roles`` 下，或者更新使用旧名称的权限设置，然后重新爬取（或重新建立索引）。

设置了 ``ldap.group.filter`` 时（默认为空），|Fess| 会用它查找包含用户所属组的组（嵌套组）。直到 15.9，用户所属组的 DN 是不经转义直接放入该过滤器的。包含转义字符的 DN（例如 ``CN=Sales\, EMEA,...`` 中的逗号）无法匹配，因此这类组的嵌套组会在没有任何错误的情况下缺失；包含 LDAP 过滤器特殊字符的 DN 则会改变过滤器。15.11 会转义 DN（RFC 4515）。这类组的嵌套组现在可以找到，相关用户也会获得这些组的权限。

未设置 cipher 时请求中的角色
----------------------------

当 ``fess.xml`` 中的 ``roleQueryHelper`` 组件设置了 ``parameterKey``、``headerKey`` 或 ``cookieKey`` 时，|Fess| 可以从请求参数、请求头或 Cookie 中读取用户的角色。除非将 ``encryptedParameterValue``、``encryptedHeaderValue`` 或 ``encryptedCookieValue`` 设为 ``false``，否则值应为加密状态（三者的默认值都是 ``true``）。

直到 15.9，应为加密状态的值在未设置 ``cipher`` 时会被当作明文读取，因此任何客户端都可以发送角色列表。15.11 会忽略这样的值，并在启动后向 ``fess.log`` 输出一次警告。标志为 ``false`` 的值仍按原样读取，设置了 ``cipher`` 时仍会解密。

如果 ``roleQueryHelper`` 设置了其中的键却没有设置 ``cipher``，请设置 ``cipher`` 并发送加密后的值，或者对未加密发送的值把标志设为 ``false``。内置的 ``fess.xml`` 中这些设置处于注释状态，因此默认安装不受影响。

面向插件开发者的变更
--------------------

以下变更会影响使用 ``fess-crawler`` 类的插件。请针对 15.11 重新构建此类插件（参阅 :ref:`upgrade-plugin-versions`）。

- ``ExtractData`` 不再实现 Tika 的接口（``TikaCoreProperties``、``HttpHeaders`` 等）。字符串常量 ``CONTENT_TYPE`` 和 ``CONTENT_ENCODING`` 由 ``ExtractData`` 自身定义。``RESOURCE_NAME_KEY`` 仍为 ``"resourceName"``。
- 已删除 ``TikaExtractor.setTikaConfig`` 和 ``fess.xml`` 中的 ``tikaConfig`` 组件。
- 日志级别为 ``debug`` 时，``CrawlJob`` 不再向爬虫传递 ``-Dorg.apache.tika.service.error.warn=true``，因为 Tika 4 不再读取该属性。

15.11 的 ``WEB-INF/lib`` 中也不再包含以下 15.9 内置的库。它们原先由 Tika 3 的模块引入，而 15.11 使用的 Tika 4 模块不再依赖它们。15.11 的 WAR 中没有任何类引用它们。

- 不再包含的库有 JAXB（``jakarta.xml.bind-api``、``jaxb-core``、``jaxb-runtime``、``txw2``、``istack-commons-runtime``）、``jempbox``、``xmpbox`` 和 ``juniversalchardet``。``jakarta.activation-api`` 和 ``angus-activation`` 仍然包含。
- 如果插件使用这些库中的类，请将这些库包含在插件的 JAR 中（例如使用 Maven Shade Plugin 打包）。插件可以依赖 WAR 提供的类，但不能依赖其他插件的类，而 15.11 的 WAR 不再提供这些类。``WEB-INF/lib`` 中的类先于 ``WEB-INF/plugin`` 中的类解析，因此包含 WAR 中没有的库不会产生重复。
- 插件是否受影响，可以通过它所需的类是否存在于 15.11 的 ``WEB-INF/lib`` 的 JAR 中来确认。使用已移除类的处理会在运行时失败，例如抛出 ``NoClassDefFoundError``；不使用这些类的处理不受影响。

扩展了 ``PasswordHashHelper`` 的插件或自定义代码需要修改。公共常量 ``BCRYPT_PREFIX`` 和 ``BCRYPT_MAX_PASSWORD_BYTES``，以及受保护成员 ``getEncoders``、``ID_BCRYPT``、``parseBcryptCost``、``resolveBcryptCost`` 和 ``getDummyBcryptHash`` 已被删除。BCrypt 特有的处理已移至 ``BcryptPasswordEncoder`` （它带有 ``MAX_PASSWORD_BYTES``），内部的 ``PasswordEncoder`` 接口现在是公共接口 ``org.codelibs.fess.crypto.password.PasswordEncoder`` （参见 :ref:`webapp-plugin-password-encoder`）。

为 15.9 构建的插件
------------------

已确认，为 15.9.0 构建的插件无需重新构建，即可在 15.10 的 war 中安装、启动并执行爬取。但这只是检查的结果，并不是兼容性的保证，使用 ``fess-crawler`` 类的插件仍需按“面向插件开发者的变更”所述重新构建。

即便如此，也请将插件替换为 15.11 的版本（参见 :ref:`upgrade-plugin-versions`）。``bin/fess-setup check`` 会将 15.9.0 插件的 jar 报告为 FAIL（“为其他版本构建”），并提示使用 ``upgrade plugins``。

尤其不要保留 ``fess-storage-s3`` 和 ``fess-storage-gcs`` 的 15.9.0 jar。15.9.0 的这两个插件在存储列表获取失败时不会返回错误。因此，无论是存储无法连接、认证不正确，还是存储桶不存在，管理 API 的 ``/api/admin/storage/list`` 都会返回表示成功的空列表 ``{"items":[],"status":0}``。15.11 的插件会以异常的形式抛出失败，15.11 再将其转换为错误响应。如果保留旧的 jar，15.11 的这一改进就不会生效。

从 15.8 升级到 15.11
====================

若从 15.8 升级，以下为不向后兼容的变更。若从 15.7 及更早版本升级，这些变更同样适用：请阅读从“内置 OpenSearch 的移除”到“将新字段和假名规范化应用到现有文档索引”的所有小节（内置
OpenSearch、脚本引擎、S3 与 SSO 插件、Index Exporter 作业等），以及本页末尾的“按功能划分的迁移工作”。

内置 OpenSearch 的移除
----------------------

15.8 之前，未设置 ``SEARCH_ENGINE_HTTP_URL`` 而启动 ``bin/fess`` 时，|Fess| 会在自身的 JVM 内启动 OpenSearch 节点。15.11 移除了该配置，搜索引擎始终是独立的服务器。

``bin/fess.in.sh`` 现在默认设置 ``SEARCH_ENGINE_HTTP_URL=http://localhost:9200``。如果没有可连接的 OpenSearch，|Fess| 将无法启动。可以使用 ``bin/fess-setup install opensearch``
进行安装（仅限 Linux 和 Windows。OpenSearch 没有官方的 macOS 发行版，请使用 Homebrew 或
Docker）。

|Fess| 还需要 ``FESS_DICTIONARY_PATH`` 与该 OpenSearch 的 ``opensearch.yml`` 中的 ``configsync.config_path`` 一致；否则 |Fess| 无法创建索引。当 |Fess| 目录下的 ``opensearch/`` 中恰好只有一个通过 ``bin/fess-setup install opensearch`` 安装的 OpenSearch 时，15.11 的 ``bin/fess.in.sh``\ （Windows 上为 ``bin\fess.in.bat``）会自动设置该变量。使用其他 OpenSearch 时，请按照 :doc:`install-linux` 或 :doc:`install-windows` 的说明进行设置。

以下内容也一并移除：

- ``es/`` 目录（``es/modules``、``es/plugins``、``es/data``）
- ``-Dfess.es.dir`` 和 ``SEARCH_ENGINE_HOME``
- ``bin/module.xml`` 和 ``bin/plugin.xml``
- 对旧 ``elasticsearch.*`` 配置键的回退处理

此外，连接早于 OpenSearch 3 的版本时，15.8 只记录错误日志并继续运行，而 15.11 将启动失败。这些版本未实现遍历全部文档的处理所依赖的 ``_shard_doc`` 排序，通过 HTTP 时此类请求不会失败，而是不返回响应。

.. warning::

   使用内置 OpenSearch 运行时的索引数据无法继承。请新建外部 OpenSearch 服务器，通过管理界面的“备份”迁移配置后重新爬取。备份包含爬取配置、用户和日志，**不包含已爬取的文档**。

.. note::

   将 15.8 的备份恢复到新的 15.11 服务器时，请注意以下两点。

   - 作业仅在比服务器上的作业更新时才会恢复。因此，在 15.8 中从未编辑过的内置作业会保留 15.11 的 JavaScript 版本。在 15.8 中编辑或创建的作业会以保存时的脚本引擎恢复（内置作业为 ``groovy``），没有 ``fess-script-groovy``
     插件时会因 ``groovy is not found`` 而失败。请安装该插件，或将这些作业切换为 JavaScript；两种做法都在 :ref:`upgrade-159-script-engine` 中说明。
   - Web 认证、爬取配置和数据存储配置的参数中保存的密码和密钥，是用 ``app.cipher.key`` 加密的。请将旧环境的值设置到新服务器的 ``fess_config.properties`` 中（参阅
     :ref:`upgrade-159-carried-over-config`）。否则无法解密。

Playwright 爬虫移至插件
-----------------------

Playwright 爬虫及其使用的 Node.js 可执行文件不再包含在发行包中。在 ``fess-15.8.0.zip``\ （457.1 MiB）中，包含 Node.js 可执行文件的 Playwright 驱动包占用了 204.3 MiB。

如果爬取配置的设置参数中指定了 Playwright 客户端（例如
``client.crawlerClients=playwright:http://.*``），请同时安装插件与 Node.js。插件也可以从管理界面的“系统 > 插件”页面安装。``bin/fess.in.sh`` 会检测 Node.js
的安装位置并设置 ``PLAYWRIGHT_NODEJS_PATH``。

::

    $ bin/fess-setup install plugin fess-crawler-playwright
    $ bin/fess-setup install nodejs

没有插件时，此类配置仍会被爬取，但使用的是普通 HTTP 客户端，因此只有 JavaScript 才会生成的文本不会被索引。爬取作业仍会正常结束，也不会记录失败 URL。每次爬取时，``fess-crawler.log``
会按每个爬取配置记录一条警告，其中给出插件名称和上面的两条命令。

使用 Playwright 为 HTML 页面生成缩略图的 ``fess-thumbnail-playwright`` 插件同样依赖 Node.js 运行。如果使用该插件，请同样通过 ``bin/fess-setup install nodejs`` 安装 Node.js，同一份安装由两个插件共用。

如果既不使用 Playwright 爬虫，也不使用 ``fess-thumbnail-playwright`` 插件，则无需处理。

Google Cloud Storage 移至插件
-----------------------------

Google Cloud Storage 的 SDK 不再包含在发行包中，``gcs://`` 爬取与 ``gcs`` 存储类型改由
``fess-storage-gcs`` 插件提供。请从管理界面的“系统 > 插件”页面安装，或执行以下命令。

::

    $ bin/fess-setup install plugin fess-storage-gcs

``crawler.file.protocols`` 的内置取值中也去掉了 ``gcs``，现为
``file,smb,smb1,ftp``。安装插件后会重新加入。在此之前，路径以 ``gcs:`` 开头的文件爬取配置只会记录一条警告，且什么都取不到。升级后的现有安装会保留自己的
``crawler.file.protocols``，因此路径仍被接受，但没有可处理它的爬虫客户端；新安装中
``gcs:`` 不是已配置的协议，管理界面会拒绝保存该路径，而先前保存的路径会被当作本地文件路径处理。存储页面同样会记录警告，并把失败作为错误显示出来，文字中包含需要安装的插件名称；此前它只显示一个空的文件列表。

如果不使用 Google Cloud Storage，则无需处理。Amazon S3 以及兼容 S3 的存储也以同样的方式移至插件，请参阅下一节。

Amazon S3 移至插件
------------------

AWS SDK 不再包含在发行包中，``s3://`` 爬取与 ``s3``、``s3_compat`` 存储类型改由
``fess-storage-s3`` 插件提供。请从管理界面的“系统 > 插件”页面安装，或执行以下命令。

::

    $ bin/fess-setup install plugin fess-storage-s3

``crawler.file.protocols`` 的内置取值中也去掉了 ``s3``，现为 ``file,smb,smb1,ftp``。安装插件后会重新加入。``storage.type`` 的默认值仍为 ``auto``，未设置端点时会解析为
S3，因此即使从未显式指定 ``s3``，在安装插件之前管理界面的存储功能也无法使用。
``storage.*`` 的取值位于 ``WEB-INF/conf/system.properties``，因此会保留下来，现有的
``crawler.file.protocols`` 也不会被升级覆盖。

如果不使用 Amazon S3 或兼容 S3 的存储，则无需处理。

SSO 认证移至插件
----------------

四种 SSO 认证均不再包含在发行包中，每个 ``sso.type`` 取值改由各自的插件提供，插件中同时附带所需的认证库：``saml`` 对应 ``fess-sso-saml``，``spnego`` 对应
``fess-sso-spnego``，``entraid``\ （旧名 ``aad`` 亦同）对应 ``fess-sso-entraid``，
``oic`` 对应 ``fess-sso-oidc``。请注意最后一组：插件名为 ``fess-sso-oidc``，而
``sso.type`` 的取值仍为 ``oic``，两者不一致的地方仅此一处。请从管理界面的“系统 > 插件”页面安装所需的插件，或执行以下命令。

::

    $ bin/fess-setup install plugin fess-sso-saml

``sso.type`` 与 ``saml.*``、``spnego.*``、``entraid.*``、``aad.*``、``oic.*``
各项位于 ``WEB-INF/conf/system.properties``，因此设置值会保留下来。管理界面“系统”→“通用”也仍将四种类型全部列为选项，设置项也保留。这是因为插件无法提供 JSP，因此该页面不会提示插件尚未安装。

安装插件之前，对 ``/sso/`` 的请求会被重定向回登录页面，页面上会提示 SSO 登录失败，无法通过 SSO 登录。15.11 会将包含所查找的组件名与提供方插件名的警告记录到 ``fess.log``；
15.8 及之前在任何日志级别下都不会输出任何内容。

``oic`` 插件的校验比 15.8 的认证功能更严格。``oic.token.server.url`` 必须为 HTTPS（只有
``localhost``、``127.x.x.x`` 和 ``::1`` 可以使用 ``http``），并会校验 ID Token 的 ``aud`` 与
``exp`` 声明；设置了新增的 ``oic.issuer`` 键时，还会校验 ``iss``。详情请参阅
:doc:`../config/sso-oidc`。

在 15.8 中，``oic.token.server.url`` 可以指定任意主机的 ``http`` URL。在 15.11 中，指向 Docker Compose 服务名（如 ``http://keycloak:8080/...``）或内部主机名的 ``http`` 会被拒绝，即使它指向同一台机器。被拒绝时登录失败，``fess.log`` 中会输出以 ``Failed to process the OpenID Connect callback: oic.token.server.url must be https`` 开头的警告。请在更新前将令牌端点改为 HTTPS 的 URL。

此外，建议将 ``oic.issuer`` 设置为 OP 的 Discovery 文档中 ``issuer`` 的值。未设置时不会校验 ``iss``，并在启动后的首次登录时输出警告。设置 ``oic.issuer`` 不会放宽 HTTPS 规则。

15.11 还会校验 ID Token 的 ``nonce``。每次授权请求都会发送 ``nonce``，如果 ID Token 中没有值相同的 ``nonce`` 声明，则拒绝登录。OpenID Connect Core 要求 OP 原样返回 ``nonce``，但不返回的 OP 将无法登录，且没有关闭此校验的设置。更新前请确认所使用的 OP 会返回 ``nonce`` 声明。另外，在更新插件之前开始的登录会失败一次，请重新登录。

如果不使用 SSO，即 ``sso.type`` 为 ``none`` 或未设置，则无需处理。

.. _upgrade-159-script-engine:

内置脚本引擎由 Groovy 改为 JavaScript
-------------------------------------

15.8 及之前内置的脚本引擎为 Groovy，``job.default.script`` 的默认值也是 ``groovy``。15.11 中内置引擎为 JavaScript，默认值为 ``javascript``。Groovy 已不再内置，改由 ``fess-script-groovy``
插件提供；要让 ``scriptType`` 的 ``groovy`` 生效，必须安装该插件。

升级不会更改各设置中保存的脚本引擎，而 15.9 之前保存且未记录引擎的设置会被视为 ``groovy``。没有该插件时，以下内容将无法正常工作：

- 以 ``groovy`` 保存的计划作业。
  **15.8 自动注册的作业也属于这种情况。**\ Default Crawler、Suggest Indexer、Config Reloader、
  Log Aggregator、Doc Purger 等内置作业都以 ``groovy`` 保存，而 15.11 启动时只会添加尚不存在的内置作业，因此不会改动它们。这些作业每次按计划触发都会失败，Default Crawler 也不再进行爬取。大多数内置作业的“日志记录”处于关闭状态，因此失败不会出现在作业日志中，只会在 ``fess.log``
  中留下 ``Failed to execute job`` 警告。
- 在“配置参数”中编写了字段脚本（``field.script.<字段名>``）的 Web 爬取配置和文件爬取配置。该配置的所有文档都会因 ``ScriptEngineException`` 失败并记录为失败 URL，而爬取作业本身仍会正常结束。
- 设置了“脚本”的数据存储配置。除参数名本身以外的值无法求值。请参阅
  :doc:`../config/datastore/ds-overview`。
- 文档提升规则。该规则不会提升任何文档。
- “替换”以 ``groovy:`` 开头的路径映射。该映射不会被应用，URL 保持不变。

首次启动后，请在 ``fess.log`` 中查找以
``Settings use the script engine groovy, which is not registered`` 开头的警告。\ |Fess| 会在启动时检查一次上述设置，并按类型输出使用了没有任何插件提供的引擎的设置数量。如果从 15.8 沿用的
``fess_config.properties`` 中仍为 ``job.default.script=groovy``，警告中也会列出该项，此时升级后新建的作业同样会使用 Groovy（参阅 :ref:`upgrade-159-carried-over-config`）。请采用以下任一方式处理：

- 安装该插件并重启 |Fess|。已保存的 Groovy 脚本可原样运行，警告也不再输出。也可以在管理界面“系统”→“插件”中安装该插件。

  ::

      $ bin/fess-setup install plugin fess-script-groovy

- 将各设置改用 JavaScript。先改写只有 Groovy 才接受的语法，再选择 JavaScript：

  - 计划作业：在管理界面“系统”→“调度器”中将“执行方法”改为 ``javascript``。内置作业的脚本除以下两项外，原样即是有效的 JavaScript：Thumbnail Purger 使用了 Groovy 的 ``long``
    字面量 ``1000L``，在 JavaScript 中会成为语法错误（请写成 ``1000``）；Index Exporter
    需要进行 :ref:`upgrade-159-index-exporter` 中所述的修改。JavaScript 的数组字面量会自动转换为
    Java 的 ``String[]``，因此不再需要 Groovy 写法中的 ``as String[]``。

    ::

        return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

  - Web 爬取配置和文件爬取配置：在“配置参数”中添加 ``config.script.type=javascript``。
  - 数据存储配置：在“参数”中添加 ``script_type=javascript``。
  - 文档提升规则：将“脚本类型”改为 ``javascript``。
  - 路径映射：将“替换”的开头由 ``groovy:`` 改为 ``javascript:``。
  - ``job.default.script``：在从 15.8 沿用的 ``fess_config.properties`` 中将其设置为
    ``javascript``。

``crawler.default.script`` 已删除
---------------------------------

``fess_config.properties`` 中已不存在 ``crawler.default.script``。请从配置中删除该项；以该名称保留的值不会生效。

爬取协议 ``storage`` 已删除
---------------------------

``crawler.file.protocols`` 中不再接受 ``storage``，内置的值为 ``file,smb,smb1,ftp``。请改用 ``s3``，并将路径以 ``storage:`` 开头的文件爬取配置改为 ``s3:`` 路径。``s3`` 需要
``fess-storage-s3`` 插件。

.. _upgrade-159-index-exporter:

Index Exporter 作业引用了已删除的包
-----------------------------------

15.11 不再包含 ``org.opensearch`` 的类，作业脚本使用的查询构建器已移至
``org.codelibs.fesen.opensearch`` 下。15.8 为 Index Exporter 作业保存的脚本引用了
``org.opensearch.index.query.QueryBuilders``，而升级不会替换该脚本，因此即使安装了
``fess-script-groovy``，该作业仍会失败。该作业内置时处于禁用状态且没有计划，因此只有在运行它时才会受到影响。请在管理界面“系统”→“调度器”中打开该作业，将脚本中的包改为 15.11 所用的包：

::

    return new org.codelibs.fess.job.IndexExportJob().query(org.codelibs.fesen.opensearch.index.query.QueryBuilders.matchAllQuery()).execute()

如果自行编写的脚本中引用了 ``org.opensearch.index.query``，也请以同样方式修改。更多查询示例请参阅 :doc:`../config/admin-index-export`。

.. _upgrade-159-carried-over-config:

从 15.8 沿用的配置文件
----------------------

步骤 3 的 ZIP 版步骤会从旧安装中复制 ``fess_config.properties`` 与 ``bin/fess.in.sh``；RPM 版升级则会保留修改过的 ``/etc/fess/fess_config.properties`` （15.11 的文件以
``fess_config.properties.rpmnew`` 的形式并存）。DEB 版升级在询问时保留自己的版本，也是同样的结果（15.11 的文件以 ``fess_config.properties.dpkg-dist`` 的形式并存）。无论哪种情况，15.11 都会以
15.8 的值运行，15.11 中内置值已变更的键也不例外。请至少确认以下各键。

.. list-table::
   :header-rows: 1

   * - 键
     - 15.8.0
     - 15.11
     - 保留 15.8 的值时的影响
   * - ``job.default.script``
     - ``groovy``
     - ``javascript``
     - 在管理界面“系统”→“调度器”中新建的作业默认使用 ``groovy``，没有
       ``fess-script-groovy`` 插件时会失败。
   * - ``job.template.script``
     - 含 ``as String[]`` 的 Groovy 写法
     - JavaScript 写法
     - 从爬取配置创建的作业会得到 Groovy 脚本。
   * - ``crawler.file.protocols``
     - ``file,smb,smb1,ftp,storage,s3,gcs``
     - ``file,smb,smb1,ftp``
     - 以 ``s3:`` 或 ``gcs:`` 开头的路径即使没有对应插件也会被接受，爬取时记录警告并跳过。
       ``storage`` 已不再受支持。
   * - ``search_engine.http.url``
     - ``http://localhost:9201``
     - ``http://localhost:9200``
     - 在未设置 ``SEARCH_ENGINE_HTTP_URL`` 时使用。从 15.8 复制的 ``bin/fess.in.sh`` 中未设置该变量时即属于这种情况，此时 |Fess| 会在 9201 端口查找 OpenSearch，即 15.11 已移除的内置
       OpenSearch 所用的端口。
   * - ``jvm.crawler.options``、\ ``jvm.thumbnail.options``
     - ``-Djcifs.smb.client.*``、\ ``-Djcifs.smb1.smb.client.*``
     - ``-Djcifs.client.*``
     - SMB 超时保持为 jcifs 的默认值。请参阅 :ref:`upgrade-159-jcifs`。
   * - ``response.headers``
     - 包含 ``text/html=Content-Security-Policy: reflected-xss block`` 这一行
     - 已删除该行
     - 登录页面、管理界面等由 |Fess| 自身渲染的页面，其响应会带有浏览器无法识别的
       ``Content-Security-Policy: reflected-xss block`` 头，浏览器控制台会输出
       ``Unrecognized Content-Security-Policy directive 'reflected-xss'``。该头不起任何限制作用。请按下文说明删除该行。
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - 名称以 ``passphrase`` 结尾的参数（例如数据存储配置的 ``ssh.passphrase``）会以明文保存。``client.proxyPassword``、``client.secretKey`` 等参数也是如此，因为旧模式区分大小写。之前已保存的值会一直是明文，直到用 15.11 的模式重新保存该设置。
   * - ``index.backup.log.targets``
     - ``click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - ``chat_log.ndjson,click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - “系统信息”→“备份”页面不会显示 ``chat_log.ndjson``。
   * - ``index.export.exclude.fields``
     - ``cache``
     - ``cache,tag,content_chunk_vector``
     - 保存用户标签的 ``tag`` 字段和保存分块向量的 ``content_chunk_vector`` 字段，不会从 Index Export 作业写出的文件中排除。
   * - ``crawler.default.script``、\ ``theme.allowed.archive.extensions``、
       ``theme.assets.cache.max.age``、\ ``theme.assets.precompressed``、
       ``rag.chat.message.max.length``、\ ``supported.uploaded.js.extentions``、
       ``supported.uploaded.css.extentions``、\ ``supported.uploaded.media.extentions``、
       ``supported.uploaded.files``、\ ``online.help.name.design``
     - 存在
     - 已删除
     - 不起作用，请删除。

15.0 至 15.8 内置的 ``response.headers`` 中包含
``text/html=Content-Security-Policy: reflected-xss block`` 这一行。``reflected-xss`` 是
Content-Security-Policy 早期草案中的指令，现在的浏览器已不再识别，因此该头不起任何限制作用，只会在控制台中产生错误。15.11 的内置值已删除这一行（``X-XSS-Protection`` 与 ``X-Frame-Options`` 两行保持不变），但从 15.8 沿用的 ``response.headers`` 仍会保留它。请仅从 ``fess_config.properties`` 的
``response.headers`` 中删除下面这一行。每行末尾的 ``\n\`` 表示值在下一行继续，因此删除整行后，其余各行可以原样使用::

    text/html=Content-Security-Policy: reflected-xss block\n\

如果是通过 ``-Dfess.config.response.headers`` 指定 ``response.headers``，请从该值中删除相同的项。

从 15.8 复制的 ``bin/fess.in.sh`` 还缺少 15.11 文件中的以下两点。15.11 会将
``SEARCH_ENGINE_HTTP_URL`` 设置为 ``http://localhost:9200``，而 15.8 的文件除非自行设置，否则保持未设置状态。此外，它不会查找通过 ``bin/fess-setup install nodejs`` 安装的 Node.js，因此除非自行设置 ``PLAYWRIGHT_NODEJS_PATH``，否则 Playwright 插件找不到 Node.js。

请不要整体复制这两个文件，而是以 15.11 内置的文件为基础，重新应用自己修改过的值。可以用
``diff`` 查看这些值::

    $ diff /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/fess_config.properties
    $ diff /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/fess.in.sh

RPM 版请以同样方式比较 ``/etc/fess/fess_config.properties`` 与
``/etc/fess/fess_config.properties.rpmnew``，DEB 版升级则比较 ``/etc/fess/fess_config.properties``
与 ``/etc/fess/fess_config.properties.dpkg-dist``。DEB 版升级时，从未编辑过的
``fess_config.properties`` 会被替换为 15.11 的文件（参阅步骤 3），因此从 15.11 的值开始。

``app.cipher.key`` 是即使 15.11 没有变更也必须沿用的值。它是对 Web 认证、爬取配置和数据存储配置的参数中保存的密码和密钥进行加密的密钥。升级或恢复到的目标环境必须使用与保存这些数据的环境相同的
``app.cipher.key``：请将密钥与备份一起沿用。

如果环境使用的是不同的密钥（例如使用了内置的 ``fess_config.properties``，或将备份恢复到了使用其他密钥的服务器），就无法解密已保存的值：``fess-crawler.log`` 中会记录 ``CipherFailureException``，此类配置不会被爬取。

只会跳过含有无法解密的值的配置，属于同一次爬取对象的其他配置照常索引。跳过 Web 或文件爬取配置时，爬取作业会在爬取完其他配置后失败；跳过数据存储配置不会使作业失败。两种情况下，作业日志都会记录被跳过配置的名称和 ID。``CipherFailureException`` 的消息中会显示该配置的类型、名称和 ID，以及无法解密的参数的键，并写明 ``app.cipher.key`` 可能与保存时的密钥不同（加密后的值和密钥本身不会被输出）。请将 ``app.cipher.key`` 恢复为原来的值。

如果要有意更改 ``app.cipher.key``，请在更改后重新输入已保存的机密值。从编辑页面打开每个含有加密值的 Web 或文件爬取配置、
Web 认证或文件认证以及数据存储配置，把每个以 ``{cipher}`` 开头的参数值替换为其明文值。只要还剩一个，保存就会失败，并显示“无法更新数据。”和指明该键的 ``Failed to decrypt a parameter: key=...``。对于 Web 认证或文件认证，还要重新输入密码：页面上的密码字段为空，并显示“无法使用当前的 app.cipher.key 解密已保存的密码。请重新输入密码。”还要重新输入通用页面中的 LDAP 管理员密码（Bind DN 的密码）：它以 ``{cipher}`` 值的形式加密保存在 ``system.properties`` 中。保存失败后，请重新打开编辑页面，而不要从错误页面再次提交。保存时 |Fess| 会用新密钥加密这些值，下一次爬取会对其解密。已登录用户的用户代码是用 ``app.cipher.key`` 加密的用户 ID，因此更改后已登录用户会获得新的用户代码；以旧用户代码记录的数据（例如收藏和搜索日志）不会与新的用户代码关联。

请在原处编辑这些设置，而不要删除后重新创建。重新创建的爬取配置会获得新的 ID，而它的 Web 认证或文件认证和请求头、指定该 ID 的计划作业，以及已索引的文档（其 ``config_id``）引用的都是旧 ID。删除 Web 爬取配置时，其认证和请求头也会被删除。

.. note::

   |Fess| 15.9 同样使用 ``app.cipher.key`` 加密保存 Web 认证和文件认证的 ``password``，因此备份中的
   ``fess_basic_config.bulk`` 和 ``fess_config.bulk`` 包含加密后的值。请将这样的备份恢复到使用相同 ``app.cipher.key`` 的环境中；密钥不同时，在设置原来的密钥之前，使用这些认证信息的爬取会因错误而失败。15.9 之前创建的备份以明文包含这些值，可以继续正常使用（详见 :doc:`../admin/backup-guide`）。

.. _upgrade-159-jcifs:

SMB 超时改用 jcifs 3 的属性名
-----------------------------

|Fess| 爬取 SMB 文件服务器时使用的 jcifs 在版本 3 中更改了属性名：``jcifs.smb.client.*`` 改为
``jcifs.client.*``，SMB1 专用的 ``jcifs.smb1.smb.client.*`` 也合并到了相同的属性中。15.8 及之前，
``jvm.crawler.options`` 与 ``jvm.thumbnail.options`` 仍传递旧名称，而 jcifs 不读取这些名称，因此
SMB 爬取一直以 jcifs 的默认值运行。15.11 传递新名称：

::

    -Djcifs.client.responseTimeout=30000
    -Djcifs.client.soTimeout=35000
    -Djcifs.client.connTimeout=60000
    -Djcifs.client.sessionTimeout=60000

因此，连接超时与会话超时首次生效，从 jcifs 默认的 35 秒延长到 60 秒：对于没有响应的 SMB
服务器，爬取现在最多会等待 60 秒。响应超时与套接字超时与 jcifs 的默认值相同，因此不会变化。

如果修改过这些超时，请在两个选项中改用新名称。使用旧名称时，它们在 15.8 中同样不起作用。从 15.8
沿用的 ``fess_config.properties`` 会保留旧名称，也就仍使用 jcifs 的默认值。

删除了四个不起作用的属性
------------------------

以下键已从 ``fess_config.properties`` 中删除。\ |Fess| 从未从该文件读取它们，因此以这些名称保留的值与以前一样不起作用。

- ``theme.allowed.archive.extensions``
- ``theme.assets.cache.max.age``
- ``theme.assets.precompressed``
- ``rag.chat.message.max.length``

``rag.chat.message.max.length`` 设定的上限仍然有效，但会作为系统属性读取：请按照
:doc:`../config/rag-chat` 中的说明，在 ``app/WEB-INF/conf/system.properties`` 中或通过
``-Dfess.system.rag.chat.message.max.length`` 进行设置。

.. _upgrade-159-static-theme:

搜索界面现已改为主题
------------------------

除非选择了其他主题，搜索界面由 |Fess| 内置的主题 ``standard`` 提供。这适用于 ``/``、
``/search``、``/advance``、``/help``、``/profile``、``/cache``、``/chat`` 以及错误页面。在 15.8
及之前的版本中，除非设置了默认主题，这些页面都是 JSP。

升级时同样会进行切换。从未设置过默认主题的 15.8 环境，``system.properties`` 中没有
``theme.default``，因此升级后会显示主题；不会向配置写入任何内容，也不会输出任何日志。没有可以恢复 JSP 搜索界面的设置。如果在 15.8 中设置了默认主题，该设置会被保留；请安装该主题面向 15.11 的构建（``bin/fess-setup install theme <name>``），因为若默认主题指定的是未安装的主题，将回退到 ``standard``，并在 ``fess.log`` 中输出警告。

如果通过管理界面的“页面设计”或 JAR 主题插件修改过搜索界面的 JSP、CSS 或图片，这些修改将不再显示。请在主题中进行修改：按照 :ref:`theme-customize-bundled` 的说明复制内置主题并修改副本，或者从管理界面的“系统”→“主题”或使用 ``bin/fess-setup install theme <name>``
安装已发布的主题。按虚拟主机区分的外观现在是以虚拟主机命名的主题；参阅
:doc:`../config/security-virtual-host`。

以下两项也已不再提供。

- 按虚拟主机区分的登录界面。在 15.8 及之前，保存“系统”→“通用”时，包括登录界面在内的 JSP
  会被复制到 ``WEB-INF/view/<虚拟主机名>/``，可以按虚拟主机分别编辑。15.11 不再创建这些副本。登录界面（``/login/``）仍然是 JSP，但所有虚拟主机都显示共用的 ``WEB-INF/view/admin/login/``
  中的界面。以前复制的 JSP 不会被使用。
- JAR 主题插件（``fess-theme-*``）。即使安装，它也只会作为种类为 ``jar`` 的通用 JAR 放置，界面不会改变。遗留的 JAR 可以在“系统”→“插件”页面或使用
  ``bin/fess-setup remove plugin <name>`` 删除（参见 :doc:`../dev/theme-development`）。

如果在 15.8 中曾在 JSP 的搜索结果中显示自定义字段，除了 ``query.additional.response.fields``
之外，还请在 ``query.additional.api.response.fields`` 中添加相同的字段。主题从
``/api/v2/search`` 获取搜索结果。``query.additional.response.fields`` 只是增加从搜索引擎获取的字段，而该 API 在响应中只包含 ``query.additional.api.response.fields`` 中列出的字段（参见 :doc:`../config/search-advanced`）。另外，请修改主题以显示该字段。

客户端看到的变化
~~~~~~~~~~~~~~~~

错误现在会在所请求的 URL 上直接渲染，并返回真实的 HTTP 状态码。浏览器（``Accept`` 头中包含
``text/html`` 的请求）会收到主题的错误页面；其他客户端会收到一行 ``text/plain`` 正文（例如
``404`` 时为 ``Not Found.``）。在 15.8 及之前的版本中，大多数错误会以 ``302`` 重定向到
``/error/...`` 页面，而该页面本身返回 ``200``。请检查监控、健康检查，以及跟随 ``Location``
头或期望 ``/error/`` URL 的客户端。

.. list-table::
   :header-rows: 1

   * - 请求
     - 15.8 及之前
     - 15.11
   * - 缺少参数，或针对不存在的文档的 ``/go/``
     - ``200``，或 ``302`` 到 ``/error/``
     - ``400`` 或 ``404``
   * - 缺少参数、针对未知文档或没有缩略图的 ``/thumbnail/``
     - ``200`` 或 ``302``
     - ``400`` 或 ``404``
   * - 所配置的 SSO 类型不处理时的 ``/sso/metadata`` 和 ``/sso/logout``
     - ``302`` 到 ``/error/badrequest/``
     - ``400``
   * - ``/api/v1/*``、``/json`` 以及任何未知 URL
     - ``302`` 到 ``/error/notfound/``
     - ``404``
   * - 未捕获的异常（包括管理 API 中的异常）
     - ``302`` 到 ``/error/systemerror/``
     - ``500``，正文为 ``System Error.`` （不是 JSON）
   * - ``/error/notfound/``、``/error/badrequest/``、``/error/systemerror/`` 本身
     - ``200``
     - ``404``、``400``、``500``

在 ``login.required=true`` 时，搜索页面不再重定向匿名用户。它们会返回 ``200`` 和主题，由主题提示用户登录，而其背后的数据则会被拒绝：除 ``/health``、``/auth/*`` 和 ``/ui/config`` 以外的所有
``/api/v2/`` 端点（包括 ``/api/v2/search``）在用户登录之前都会返回 ``401``。``/go/``、
``/thumbnail/`` 和 ``/osdd`` 仍会重定向到登录页面。期望匿名请求 ``/`` 时发生重定向的检查，需要改为检查 ``/api/v2/search`` 是否返回 ``401``。

搜索界面也通过 ``/api/v2/search`` 进行搜索，因此搜索日志是在调用该 API 时记录的，而不是在请求
``/search`` 时记录。不执行 JavaScript 的客户端会收到没有搜索结果的页面。

搜索界面的 HTML 带有 ``X-Frame-Options: DENY``，以及包含 ``frame-ancestors 'none'`` 的 ``Content-Security-Policy``，因此其他页面无法将它放入框架中显示。15.8 的 JSP 搜索界面按 ``response.headers`` 的默认值发送 ``X-Frame-Options: SAMEORIGIN``，可以显示在同源页面的 ``iframe`` 中。如果已将搜索界面嵌入同源的 ``iframe``，请在 ``fess_config.properties`` 中把 ``theme.index.frame.ancestors`` （默认值 ``'none'``）设置为 ``'self'``。如需从其他源嵌入，请指定该源（参见 :doc:`../dev/theme-development`）。

删除了管理界面的“页面设计”
----------------------------

删除了管理界面中的 [系统 > 页面设计]。无法再从管理界面编辑搜索界面的 JSP、CSS 和图片。如需更改搜索界面的外观，请使用主题（参见 :ref:`theme-customize-bundled`）。

以下键也已从 ``fess_config.properties`` 中删除。以这些名称保留的值不会被使用。

- ``supported.uploaded.js.extentions``
- ``supported.uploaded.css.extentions``
- ``supported.uploaded.media.extentions``
- ``supported.uploaded.files``
- ``online.help.name.design``

``admin-design`` 和 ``admin-design-view`` 角色不再授予任何权限。仅拥有这些角色的用户登录后会进入搜索界面，而不是管理界面。

``api.access.token.required`` 已删除
------------------------------------

``fess_config.properties`` 中已不存在 ``api.access.token.required``。以该名称保留的值不会生效，包括从 15.8 沿用的 ``fess_config.properties`` 中的值。设置为 ``true`` 时，它会拒绝所有来自未登录用户的
API 请求。由于搜索界面现在通过 ``/api/v2/search`` 进行搜索，该设置还会使匿名用户看到没有结果的搜索界面。

曾将其设置为 ``true`` 的环境，现在会像对待搜索界面一样，以访客角色响应匿名用户的 API 请求。如需禁止匿名用户搜索，请设置 ``login.required=true``。访问令牌的行为不变：带有已注册访问令牌的请求会获得该令牌的权限，带有未注册或已过期令牌的请求会被拒绝。

.. _upgrade-159-api-requests:

API 现在会拒绝的请求
--------------------

15.11 会拒绝以下 15.8 曾接受的请求。请检查为 15.8 编写的客户端和脚本是否发送了这些请求。管理 API 以 HTTP ``400`` 拒绝请求，响应正文中的 ``status`` 为 ``1``。

.. list-table::
   :header-rows: 1

   * - 请求
     - 15.8 及之前
     - 15.11
   * - 向 ``/api/v2/search`` 同时指定 ``facet.field`` 或 ``facet.query`` 与小于等于 ``0`` 的 ``facet.size``，或者不是整数的 ``facet.size``、``facet.minDocCount``
     - ``200``。但结果为空：``record_count`` 为 ``0``，``partial`` 为 ``true``
     - ``400`` （``invalid_request``）。``facet.size`` 必须大于等于 ``1``
   * - 指定 ``track_total_hits=false``。如果把 ``query.track.total.hits`` 设置为 ``false``，所有搜索都会受到影响
     - ``200``。但没有搜索结果
     - 搜索会被拒绝（``/api/v2/search`` 返回 ``400`` 和 ``invalid_request``）。``true`` 和正整数的行为不变
   * - 通过管理 API 向 ``mapping`` 或 ``kuromoji`` 字典添加或更新与已有条目重复的条目
     - 会被保存。之后加载字典时失败，可能导致无法搜索
     - ``400``
   * - 通过管理 API 向 ``kuromoji`` 字典添加或更新 ``token`` 含有空格的条目，或 ``segmentation`` 与 ``reading`` 按空格分隔的词数不同的条目
     - 会被保存。与上面相同，加载字典时失败
     - ``400``
   * - 没有删除任何内容的 ``DELETE /api/admin/searchlist/doc/{doc_id}`` （不存在的 ``doc_id``，或像文档列表所返回的 ``_id`` 那样不是 ``doc_id`` 的值）
     - ``200`` （``status`` 为 ``0``）。文档不会被删除
     - ``400``
   * - 在管理 API 的用户的 ``roles``、``groups`` 中指定角色名、组名
     - 会被保存，但所指定的名称不会作为角色起作用。对于某些名称，读取该用户会失败
     - ``400``。请指定角色、组的 ID（``GET /api/admin/role/settings``、``GET /api/admin/group/settings`` 所返回的 ``id``）
   * - 为管理 API 的用户设置违反密码策略（例如 ``password.min.length``，默认值 ``8``）的密码；创建时省略密码；发送与 ``password`` 不一致的 ``confirm_password``
     - 会被保存，该用户可以用该密码登录
     - ``400``
   * - ``GET /api/admin/log/file/{id}`` 指定了不允许作为日志文件的名称（例如不以 ``.log`` 或 ``.log.gz`` 结尾），或不在日志目录中的文件
     - 不允许的名称返回 ``200`` 和空响应
     - ``400``
   * - 通过管理 API 创建或更新省略了 ``output`` 的 ``mapping`` 字典条目
     - ``200`` （``id`` 为 ``0``）；不保存任何内容
     - ``400``
   * - 无法访问存储时的 ``GET /api/admin/storage/list`` （包括未安装存储客户端插件的情况）
     - ``200`` （``status`` 为 ``0``）和空列表
     - ``400``。``message`` 给出原因；缺少插件时会指出需要安装的插件
   * - 在登录表单（``POST /login/login``）上，短时间内从同一 IP 地址，或从同一 IP 地址针对同一用户重复登录失败
     - 无限制
     - 超过按 IP 或按 IP 与用户组合的上限（``theme.api.login.rate.limit.per.ip.per.minute``、``theme.api.login.rate.limit.per.user.per.minute``）后，来自该 IP 地址（按用户上限时为来自该 IP 地址的该用户）的登录，即使凭据正确，也会在 ``theme.api.login.lockout.seconds`` 秒内被拒绝。响应与凭据错误时相同，均为登录错误。上限和锁定与 ``/api/v2/auth/login`` 共用（参见 :doc:`../api/api-auth`）。在地址未列入 ``rate.limit.trusted.proxies`` 的反向代理之后，所有客户端会被算作同一个地址，因此连续失败可能使所有用户无法登录。请将代理的地址添加到 ``rate.limit.trusted.proxies`` （当 ``X-Forwarded-For`` 来自不受信任的对端时，``fess.log`` 中会输出一次警告）。

``/api/v2/documents/all`` 的每一行不再带有 ``score``。15.8 及之前，每个文档都带有搜索得分；15.11 使用 point in time 和 ``search_after`` 获取全部结果，因此不会产生得分。旧 API 插件的 ``/json?type=scroll`` 和 ``/api/v1/documents/all`` 也是如此。读取 ``score`` 的脚本需要能够处理该值不存在的情况。

管理 API 的文件上传（6 种字典、``badword``、``elevateword``、``storage``）通过 ``POST`` 接收。15.8 的文档曾介绍使用 ``PUT``，但 ``multipart/form-data`` 的 ``PUT`` 不会传送文件，因此在 15.8 和 15.11 中都会因“需要文件”的验证错误而失败。``PUT`` 端点仍然保留，但上传请使用 ``POST``。

以下变更不属于请求被拒绝，但可能影响使用 API 或管理界面的脚本和客户端。

- 管理 API ``webauth`` 和 ``fileauth`` 的获取请求（``/api/admin/webauth/settings``、``/api/admin/webauth/setting/{id}`` 以及 ``fileauth`` 下相同的端点）不再返回已保存的密码。``PUT`` 时省略密码或发送空密码，将保留已保存的密码；发送非空密码则会替换。
- 已登录的用户由会话识别，而不是由请求携带的 ``userCode`` 参数或 Cookie 识别（例如收藏 API）。匿名请求仍使用其携带的 ``userCode`` 参数或 Cookie，但属于已登录用户的代码会被忽略，客户端会获得自己的 ID。
- 管理界面中“搜索”和“爬网信息”的“删除全部”需要编辑角色（``admin-searchlist``、``admin-crawlinginfo``）。仅拥有查看角色（带有 ``-view`` 后缀的角色）的用户的请求会被拒绝。
- 如果在 ``fess.xml`` 的 ``roleQueryHelper`` 中启用了 ``parameterKey``、``headerKey`` 或 ``cookieKey``，却没有设置 ``cipher``，并且值加密标志（``encryptedParameterValue``、``encryptedHeaderValue`` 或 ``encryptedCookieValue``）仍为默认值 ``true``，则 15.8 会把该值当作未加密的角色信息读取。15.11 会忽略该值，并在日志中输出一次警告。如果值已加密，请设置 ``cipher``；如果本意是接收未加密的值，请将该标志设为 ``false``。
- ``Content-Type`` 中指定了 JVM 不认识的字符集（例如 ``charset=nope``）的请求，将按未指定字符集处理。此前 ``/api/v2/search`` 会返回 ``500`` （``internal_error``）。
- 通过管理 API 上传或下载 ``kuromoji``、``mapping``、``stemmeroverride``、``synonym`` 字典失败时，消息现在会指明该字典。在 15.8 中，所有这些字典都显示“Protwords文件”。

``search_engine.type`` 的 ``cloud`` 已弃用
------------------------------------------

15.9 为 ``search_engine.type`` 新增了 ``vanilla`` 值，用于不含 CodeLibs 插件的原生 OpenSearch（请参阅 :doc:`../config/search-engine-type`）。``cloud`` 成为 ``vanilla`` 的已弃用别名，仍可继续使用，但启动时会在日志中输出警告。在 15.11 上运行后，请改为 ``vanilla``。``aws`` 的行为与之前相同。

* ``vanilla`` 需要 15.9 及更高版本。\ |Fess| 15.8 及更早版本无法识别该值，因此在仍有可能回退到 15.8 期间，请保持 ``cloud`` 不变。
* ``aws`` 和 ``cloud`` 的索引定义现在从 ``fess_indices/_vanilla/`` 读取。内置的 ``fess_indices/_aws/`` 和 ``fess_indices/_cloud/`` 已不存在，自行添加的 ``fess_indices/_aws/`` 或 ``fess_indices/_cloud/`` 也不再被读取，请将修改内容移到 ``fess_indices/_vanilla/``。已存在的索引不会改变。
* 15.8 保存在搜索引擎中的建议（suggest）设置会自动迁移，无需任何操作。

CSV 数据存储会解析带引号的字段
------------------------------

15.11 的 ``fess-ds-csv`` 插件默认会解释引号。``"山田, 太郎"`` 这样的字段会成为一列，而 15.8.0 的插件会在逗号处将其拆分。执行 ``bin/fess-setup upgrade plugins`` 之后，请检查读取含有带引号字段的
CSV 文件的数据存储配置。要保持 15.8 的行为，请在“参数”中添加 ``quote_disabled=true``；请参阅 :doc:`../config/datastore/ds-csv`，其中也说明了引号不匹配时的行为。

.. _upgrade-reindex-new-fields:

将新字段和假名规范化应用到现有文档索引
--------------------------------------

15.11 在启动时会向配置、日志和用户索引添加新字段。对于文档索引，只会添加保存用户标签的 ``tag``
字段（``keyword``），映射的其余部分和分析设置不会更改。如果继续使用由 15.8 或更早版本创建的文档索引，以下 15.11 的变更不会生效。

- **文件的所有者和最后修改者**\ （\ ``owner``、\ ``last_modifier``）：文件系统、SMB 和 FTP 爬取时新索引的字段。现有文档索引中没有它们的定义，因此会根据首次爬取的值被自动映射为 ``text`` 类型，
  ``owner:alice`` 之类的搜索和 ``facet.field=owner`` 无法按预期工作。
- **ETag**\ （\ ``etag``）：爬虫保存所爬取页面 ETag 的字段，15.11 会将其作为 ``If-None-Match``
  回传，以避免重复获取未更改的页面。现有文档索引中同样没有它的定义，因此会被自动映射为 ``text``
  类型，而不是内置的不索引的 ``keyword``。使用该映射时条件请求仍可正常工作。
- **假名异体和代替长音符号书写的破折号的规范化**\ （例如将 ``サ―バ－`` 视为与 ``サーバー`` 相同的词）：规则位于文档索引的分析设置和词典 ``mapping.txt`` 中，因此不会应用到现有索引。

要同时应用两者，请在管理界面的“系统信息”→“维护”中启用“更新别名”和“重置字典”，然后运行“重新索引”。重新索引会将现有文档复制到新索引，因此无需重新爬取。

.. warning::

   “重置字典”会用内置的词典文件覆盖 OpenSearch 端的词典。如果在管理界面的“字典”中编辑过同义词等，请事先下载，并在重新索引后重新应用：从下载的文件中删除重复或无效的条目（参阅步骤 7），上传后，在“系统信息”→“维护”的“重新加载文档索引”中单击 [重新加载]。在此之前，文档索引的分析器会继续使用内置的词典，恢复的同义词无论等待多久都不会匹配。在索引时生效的词典，还需要重新爬取文档；请参阅 :ref:`dict-apply-changes`。

.. note::

   由 15.8 或更早版本索引的文件没有所有者和最后修改者的值。增量爬取不会重新获取未更改的文件，因此要添加这些值，请暂时禁用“系统”→“通用”中的“检查上次修改时间”后再进行爬取。


按功能划分的迁移工作
====================

从 15.7 及更早版本升级到 15.11 时，需要根据所使用的功能执行以下工作。

若此前使用过语义搜索
----------------------------------

在 |Fess| 15.7 及更早版本中提供语义搜索功能的 ``fess-webapp-semantic-search`` 插件，已在 15.8 中并入核心，现已不再需要（已弃用）。需要移除该插件、删除
``-Dfess.semantic_search.*`` 及 ``-Drank.fusion.searchers=default,semantic``，并解除旧的 ingest pipeline。详细步骤请参阅
:ref:`semantic-search-migration`\ （:doc:`../config/search-semantic`）。

若此前使用过 AI 搜索模式（RAG Chat）
---------------------------------------------

自 15.6 起，AI 搜索模式（RAG Chat）功能已拆分为 ``fess-llm-ollama``、\ ``fess-llm-openai``、
``fess-llm-gemini`` 等插件。请在管理界面“系统”→“插件”中安装与所使用的提供商对应的插件。15.9 还新增了面向 Amazon Bedrock 的
``fess-llm-bedrock``。

若此前使用过 SPNEGO（Windows 集成认证）
---------------------------------------

自 15.8 起，如果客户端主体的 Kerberos 领域与服务器的领域不同，SPNEGO 登录将被拒绝。如果用户来自 AD 域树的子域或建立了信任关系的林，请在管理界面“系统”→“通用”或
``app/WEB-INF/conf/system.properties`` 的 ``spnego.allowed.realms`` 中以逗号分隔列出这些领域。否则，在 15.7 及之前能够登录的用户将因 ``Kerberos realm is not allowed`` 而被拒绝。详细内容请参阅 :doc:`../config/sso-spnego`。

此外，15.8 中 ``spnego.allow.unsecure.basic`` 与 ``spnego.allow.localhost`` 的代码默认值也从
``true`` 改为了 ``false``。在 ``app/WEB-INF/conf/system.properties`` 中不存在这些键的环境中，升级后会自动采用更严格的行为。特别是当 ``spnego.allow.unsecure.basic=false`` 时，SPNEGO 库仅对
``HttpServletRequest#isSecure()`` 返回 ``true`` 的请求提供 Basic 认证，因此在反向代理上终止 TLS 并以 HTTP 转发的环境中，此前回退到 Basic 认证的客户端将无法登录。此时请在 ``tomcat_config.properties`` 中设置 ``tomcat.secure=true``。详细内容请参阅 :doc:`../config/sso-spnego`。

.. warning::

   代码默认值仅在该键不存在时才生效，而管理界面“系统”→“通用”每次保存都会写入所有
   ``spnego.*`` 键。因此，在 15.7 中曾经在该页面上执行过更新的环境，仍然保存着
   ``spnego.allow.unsecure.basic=true`` 与 ``spnego.allow.localhost=true``，升级到 15.11 并不会使其变得更严格：宽松的行为会被静默沿用，15.11 只会在 SPNEGO 初始化时向 ``fess.log`` 输出一条警告。请在管理界面“系统”→“通用”或 ``system.properties`` 中有意识地关闭这两项。其中 ``spnego.allow.localhost=true`` 更为危险：SPNEGO 库会把来自同一主机的请求以服务器的 OS 用户身份进行认证，完全不做 Kerberos 验证，在同一主机上部署反向代理时并不安全。

.. _upgrade-159-saml:

若此前使用过 SAML 认证（SSO）
-----------------------------

自 15.8 起，|Fess| 会将每个 SAML 响应与自身发出的 AuthnRequest 的 ID 进行绑定校验，因此 IdP 发起（未经请求的 unsolicited）的 SSO 无法再使用。从 IdP 门户（如 Okta 仪表板或
Microsoft Entra ID 的“我的应用”）中的 |Fess| 磁贴发起的登录没有可匹配的 AuthnRequest，会被拒绝。在 15.7 及之前它之所以可用，是因为 |Fess| 会将无法匹配的响应退回给 IdP，而 IdP 会立即返回一个经过请求的断言。如果要在 IdP 侧放置磁贴，请将其链接指向 |Fess| 的
``/sso/`` 端点，使登录由 SP 发起。

此外，IdP 通过跨站 POST 返回断言，因此必须将 ``tomcat_config.properties`` 中的
``tomcat.sameSiteCookies`` 设置为 ``none``。使用附带的默认值 ``lax`` 时，会话 Cookie
不会随该请求发送，SAML 登录无法完成。该文件在 ZIP 软件包中位于 ``lib/classes/``，在 DEB/RPM 软件包中位于 ``/etc/fess/``，修改后需要重启 |Fess|。浏览器仅对同时带有
``Secure`` 属性的 Cookie 接受 ``none``，因此 |Fess| 必须通过 HTTPS 提供服务。在 15.7 及之前，同样的配置错误不会产生明确的错误，而是表现为不断重定向到 IdP 的死循环，因此即使站点看起来正常，也请确认该设置。15.11 不再循环，而是一次性失败。详细内容请参阅 :doc:`../config/sso-saml`。

若此前使用过 Microsoft Entra ID（Azure AD）
-------------------------------------------

自 15.8 起，向授权端点请求的响应模式默认值由 ``form_post`` 变更为 ``query``。15.7 及之前回调以跨站 POST 返回，而 |Fess| 的默认值 ``tomcat.sameSiteCookies = lax`` 不会随该请求发送会话
Cookie，因此需要将其改为 ``tomcat.sameSiteCookies = none``。如果仅为此才设置了 ``none``，可以恢复为默认值。若要保持原有行为，请指定 ``entraid.response.mode=form_post`` 并保留
``tomcat.sameSiteCookies = none``。浏览器仅对同时带有 ``Secure`` 属性的 Cookie 接受
``none``，因此这种方式同样要求通过 HTTPS 提供 |Fess|。

自 15.8 起，|Fess| 还会在登录完成后于后台解析用户所属的组和角色，而不再让登录等待 Microsoft
Graph。在解析完成之前——或解析未能完全成功时——用户拥有的仅有其自身的用户级权限，以及在
``entraid.default.groups`` 和 ``entraid.default.roles`` 中配置的组和角色。若两者都未配置（即附带的默认值），这段时间内的搜索将一条文档都搜不到，因为按附带的默认值创建的爬取配置会授予
``{role}guest``，而已登录用户并不持有该角色。解析进行期间，搜索界面会显示相应提示，未能完全成功时则显示另一条提示（只有直接所属查询和嵌套组遍历都成功，解析才算成功）。每次刷新访问令牌时都会重新解析，之后一旦成功，提示即会消失，因此对于持续时间超过令牌有效期的会话，失败并不一定就是最终结果；若要立即重试，请先注销再重新登录。详细内容请参阅 :doc:`../config/sso-entraid`。

在后台解析还带来一个影响：在解析完成之前，尚无法得知用户已解析的角色。因此，管理员会被重定向到搜索界面而不是管理仪表板，在此期间打开管理界面也会被送回搜索界面。这段时间为最多约 1 秒的调度延迟，加上 Microsoft Graph 调用本身（直接所属查询 1 次，再为每个直接所属的组各 1 次以遍历嵌套组，依次串行执行，且缓存为空时），因此会随用户所属组的数量增加而变长。在此期间访问只会被拒绝，绝不会被放行；而且无需任何配置即可度过这段时间：授权会在同一会话的每个请求上重新评估，因此解析完成后重新打开管理界面即可正常访问，无需重新登录。

.. warning::

   请勿通过把 |Fess| 的管理员角色配置到 ``entraid.default.roles`` 来缩短这段时间。该属性是单个全局值，\ |Fess| 会在登录时将其应用于每一个 Entra ID 用户，并在之后每次解析时重新应用，这会让租户中的所有用户永久获得 |Fess| 管理员权限。

若此前使用过 LDAP / Active Directory 集成
------------------------------------------

从 15.8 开始，组和角色的权限名称取自条目 RDN 的值，而不再是从 DN 文本中截取的片段。CN 中包含在 DN 内被转义的字符（通常是逗号）的组，其权限名称将与 15.7 及之前不同。

.. list-table::
   :header-rows: 1

   * - 组条目的 DN
     - 15.7 及之前的权限名称
     - 15.11 的权限名称
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

在 15.7 及之前，逗号之前部分相同的多个组会合并为同一个权限名称，因此 ``Sales, EMEA`` 与
``Sales, APAC`` 的成员可以读取对方的文档以及 ``Sales`` 组的文档。在 15.11 中，各自获得独立的权限名称，这种跨组访问不会再发生。

作为代价，\ **以旧权限名称索引的文档将不再对该组的用户可见**。如果爬取设置的“权限”中配置了旧的权限名称，请更新为新的权限名称并重新爬取（或重新索引）。如果没有使用 CN 中包含逗号等转义字符的组，权限名称不会发生变化。

``ldap.role.search.user.enabled`` 的行为变更
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

在 15.7 及之前，即使设置了 ``ldap.role.search.user.enabled=false``，仍会授予从用户名派生的权限（``role.search.user.prefix`` 加用户名）。从 15.8 开始该设置将实际生效，为 ``false`` 时不再授予。

在设置为 ``false`` 的环境中，升级后用户会失去以自身命名的权限，因此针对单个用户设置了权限的文档将无法被该用户搜索到。若要保持原有行为，请恢复为内置的默认值 ``true``。

若此前修改过 /api/v2 配置键
------------------------------------------------

从 15.8.0 起，有四个配置键去掉了 ``api.v2.`` 前缀。其取值、默认值和行为均未改变，但\
**没有保留向后兼容的别名**：仍使用旧名称的设置会被静默忽略，实际生效的是内置的默认值。

.. list-table::
   :header-rows: 1

   * - 15.7 及以前
     - 15.8.0 及以后
     - 默认值
   * - ``api.v2.chat.stream.keepalive.interval.ms``
     - ``api.chat.stream.keepalive.interval.ms``
     - ``15000``
   * - ``api.v2.param.max.length``
     - ``api.param.max.length``
     - ``1000``
   * - ``api.v2.param.max.array.size``
     - ``api.param.max.array.size``
     - ``100``
   * - ``api.v2.click.max.rt``
     - ``api.click.max.timestamp``
     - ``9999999999999``

如果曾在 ``fess_config.properties`` 中或通过 ``-Dfess.config.<键>`` JVM 参数设置过这些键，\
请改用新名称。只有显式设置过的情况才会受影响；从未修改过的环境无需处理。

第一个键决定 ``POST /api/v2/chat/stream`` 等待模型响应期间发送 keep-alive 帧的间隔，\
因此设置失效会在 AI 搜索模式中显现。最后一个键的改名也是为了更准确：它限制的是点击日志中\
``rt`` 的取值上限，而该值是时间戳而非响应时间。


.. _upgrade-plugin-versions:

插件版本更新
------------------------

安装在 ``app/WEB-INF/plugin/`` 中的插件，需要替换为与 |Fess| 版本对应的版本。
``bin/fess-setup upgrade plugins`` 会针对所有已安装的插件，安装为此 |Fess| 构建的版本并删除旧版本。之后请重启 |Fess|。``bin/fess-setup check`` 会报告 OpenSearch 及其插件、已安装的 |Fess| 插件的状态，出现问题时以退出码 1 结束。它不会读取 ``bin/fess.in.sh``、``/etc/sysconfig/fess`` 和
``/etc/default/fess``，因此当 OpenSearch 不在 ``http://localhost:9200`` 时，请指定 ``--url``，或在运行它的 shell 中设置 ``SEARCH_ENGINE_HTTP_URL``；否则它会报告无法连接到引擎。

::

    $ bin/fess-setup upgrade plugins
    $ bin/fess-setup check

``upgrade plugins`` 只处理已安装的插件。``fess-script-groovy`` 等用于补充 15.9 从发行包中移除部分的插件，请按照前面各节的说明，使用 ``bin/fess-setup install plugin`` 安装。

如果在 Docker 版中指定了 ``FESS_PLUGINS``，请按照 ``fess-ds-wikipedia:15.11.0``
的形式更新版本号部分。

回滚步骤
==============

如果升级失败，可以按照以下步骤回滚。

步骤 1：停止新版本
------------------------------

RPM/DEB 版::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

ZIP 版（Linux / macOS）::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

使用 Windows ZIP 版时，请在运行 ``fess.bat`` 和 OpenSearch 的控制台中按 ``Ctrl+C``。如果已将新版本注册为 Windows 服务，请在新目录中执行 ``bin\service.bat stop`` 和 ``bin\service.bat remove``。

步骤 2：恢复旧版本
----------------------------

从备份恢复配置文件和数据。

使用 ZIP 版时，直接使用升级前的目录即可。配置文件只是复制到了新目录中，因此旧目录中的配置文件仍然可用（OpenSearch 请参阅步骤 3）。如果已经删除了旧目录，请将旧版本的 ZIP 重新解压到相同的路径，并放回步骤 1 中备份的配置文件。如果添加过插件或主题，请重新安装适用于旧版本的插件和主题。如果使用 Windows 服务，请在旧目录中执行 ``bin\service.bat install`` 重新注册。

RPM/DEB 版的情况::

    $ sudo rpm -Uvh --oldpackage --nodeps fess-<old-version>.rpm

或::

    $ sudo dpkg -i fess-<old-version>.deb

.. note::

   RPM 需要 ``--nodeps``。15.8.0 的软件包要求存在 ``fess`` 和 ``opensearch`` 用户及组，不指定时
   ``rpm`` 会以 ``Failed dependencies: group(fess) is needed by fess-15.8.0`` 拒绝降级。

.. warning::

   15.8.0 的 DEB 软件包没有将 ``/etc/fess/*`` 注册为 conffile，因此 ``dpkg -i`` 会覆盖编辑过的
   ``/etc/fess/fess_config.properties`` 等文件，且不保留副本。请从步骤 1 中获取的备份恢复。

RPM/DEB 版即使重新安装旧软件包，``/usr/share/fess/app/WEB-INF/plugin`` 中的 15.11 插件 JAR 仍会保留，旧版 |Fess| 无法与它们配合工作（例如 ``/api/v1`` 返回 ``500``）。回退到 15.9 或 15.10 时，请在启动 |Fess| 之前执行 ``sudo /usr/share/fess/bin/fess-setup upgrade plugins``，即可换回对应版本的插件。该命令会在没有旧版本对应发布版的插件处停止，其后的插件仍停留在 15.11，因此请先删除这类插件的 JAR。更早的版本没有 ``fess-setup``，请删除 15.11 的 JAR 并重新安装插件。

.. _upgrade-1510-rollback-5xx:

.. warning::

   **启动旧版本之前，请从失败 URL 的状态码列表中删除 5xx。**
   15.11 内置的 ``crawler.failure.url.status.codes`` 为 ``404,403,410,401,5xx``。|Fess| 15.9.0 及更早版本会把该列表的每一项都当作数字读取，因此如果 ``fess_config.properties`` 中含有 ``5xx``，则每爬取一个页面都会抛出
   ``NumberFormatException``，所有页面（包括成功获取的页面）都会被记录为失败 URL（日志中会出现 ``NumberFormatException``）。请打开旧版本使用的 ``fess_config.properties`` （RPM/DEB 版为 ``/etc/fess/fess_config.properties``，ZIP 版为
   ``app/WEB-INF/classes/fess_config.properties``），删除 ``5xx``，使该行为 ``crawler.failure.url.status.codes=404,403,410,401``
   （15.9 的值）；如果设置了 ``-Dfess.config.crawler.failure.url.status.codes`` JVM 参数，也请从中删除。请在启动 |Fess| 之前完成此操作；修改在重启后才会生效。从升级前所做的备份中恢复的文件保留的是 15.9 的值，无需修改。

.. _upgrade-1510-rollback-opensearch:

步骤 3：恢复数据
----------------------

.. warning::

   **如果升级前词典目录位于 OpenSearch 配置目录之外，请回退到之前使用的 OpenSearch 版本，而不是 3.8.0 或更高版本。** 15.7 及更早版本的指南将 ``configsync.config_path`` 设在数据目录下，因此按这些指南安装的环境属于此情况，此时本流程中提到其他 OpenSearch 版本时以本条为准。OpenSearch 3.8.0 及更高版本会拒绝配置目录之外的文件，因此在这些版本上恢复后，使用词典的索引会一直为 red（``Resource path must be inside config directory``）。

   如果您原样保留了升级前的 OpenSearch 及其数据目录，重新启动它即可，无需恢复。否则，请为旧版 OpenSearch（装有其对应版本的插件）使用空的数据目录，并将 ``configsync.config_path`` 设回原值。清空数据目录会删除词典文件，缺少词典时恢复的索引会一直为 red，因此请在恢复之前，从升级时移动到的位置将词典文件复制回去。如果升级后修改过词典，请改用升级前制作的备份中的文件。RPM/DEB 版::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   ZIP 版请复制新版 OpenSearch 的 ``config/dictionary/``。然后按以下步骤恢复。

.. warning::

   **从 15.10.x 升级的情况下，请保留 OpenSearch 3.10.1。** 15.10 同样运行在 OpenSearch 3.10.1 上，因此无需更换，
   按下文所述恢复升级前创建的备份即可。

   **从 15.9 或更早版本升级的情况下，请同时回退到 OpenSearch 3.9.x；OpenSearch 3.10.1 的数据无法带回旧版本。**
   OpenSearch 3.9.0 无法在已被 3.10.1 节点打开过的数据目录上启动（它会以
   ``IndexFormatTooNewException`` 退出），并且在 3.10.1 上创建的快照无法恢复到 3.9.x
   （``the snapshot was created with OpenSearch version [3.10.1] which is higher than the version of
   this node``）。请按以下方式回退到升级前的状态：

   1. 停止 OpenSearch 3.10.1。
   2. 安装 OpenSearch 3.9.x（即旧 |Fess| 所使用的版本，15.9.0 对应 3.9.0）及针对同一版本构建的
      4 个插件（使用 :ref:`步骤 4：升级 OpenSearch <upgrade-opensearch>` 中的 URL，将
      ``3.10.1`` 替换为 ``3.9.0``；请先删除其他版本的插件），并使用 **空的数据目录**。请勿复制 3.10.1 的数据。词典目录和 ``configsync.config_path`` 请保持原样，位于相同的绝对路径。
   3. 启动 OpenSearch 3.9.x，并按下文所述恢复升级前创建的快照（请参阅“步骤 1：数据备份”），包括删除插件在启动时创建的索引（``configsync``）。

   据观察，让 |Fess| 15.9.0 连接保留不动的 OpenSearch 3.10.1，在其上恢复快照之后可以启动并搜索，但这不是受支持的组合。

   从 15.9 或更早版本升级的情况下，Docker 版同样如此：OpenSearch 3.10.1 写入过的卷无法被 3.9.0 重用。请在空卷上启动新的
   3.9.0 节点并恢复快照，或按下文所示恢复升级前创建的卷归档。

.. note::

   使用 ZIP 版时，如果在步骤 4 中按照“将 OpenSearch 主目录保持在旧路径”的操作移开了旧主目录，只需将其移回原路径，即可回到升级前的 OpenSearch 和数据（此时无需恢复快照）。请停止 OpenSearch 3.10.1 后执行以下命令::

       $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
       $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
       $ mv $OLD /path/to/opensearch-3.10.1
       $ mv /path/to/opensearch-3.9.0-orig $OLD

从快照恢复。请保持 OpenSearch 运行，|Fess| 停止：

1. 启动 OpenSearch::

       $ sudo systemctl start opensearch.service

   使用 ZIP 版时，请执行 OpenSearch 目录中的 ``bin/opensearch -d`` 来启动（Windows 上为 ``bin\opensearch.bat``）。

   删除之前，请确认快照存在且其 ``state`` 为 ``SUCCESS``。在未注册该仓库的 OpenSearch 上（例如数据目录为空时），请先注册（参见“步骤 1：数据备份”）::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. 快照无法恢复到已存在的索引之上，因此请先删除所有 |Fess| 的索引，包括升级后（例如通过重新索引）创建的索引，以及 OpenSearch 插件创建的 ``configsync`` 索引。如果只删除快照中包含的索引，重新索引创建的索引会残留，``fess.search`` 会指向两个索引，15.8.0 无法启动::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   对第一条命令列出的每个索引，分别执行第二条命令。

3. 指定要恢复的索引，恢复快照::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   按步骤 1 创建的快照包含集群中的所有索引，其中包括 ``.plugins-ml-config`` 或 ``.opensearch-sap-log-types-config`` 等 OpenSearch 插件的系统索引。这类索引在运行中的集群上处于打开状态，因此不指定 ``indices`` 的恢复会被拒绝，并提示 ``cannot restore index [<index>] because an open index with same name already exists``。指定 ``indices`` 后，只会恢复 |Fess| 的索引和 ``configsync`` 索引。

.. note::

   词典目录（``configsync.config_path``，其中包含词典文件）必须与以前一样存在。在丢失了该目录的机器上，恢复虽然会完成，但使用词典的索引会一直是 red 状态。

或从备份恢复目录（请指定步骤 1 中创建的归档文件名）。请先检查归档文件，仅当下面的命令输出以 ``var/lib/opensearch/nodes/`` 开头的路径时才继续（路径不同时请替换）::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

然后进行恢复::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

下面的 ``old-opensearch`` 指备份时所用版本的 OpenSearch。如果已经将旧主目录移走，请改按上面的说明操作，不要执行此目录恢复。

使用 ZIP 版（Linux / macOS）时，请停止 OpenSearch 后按如下方式恢复::

    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ rm -rf /path/to/old-opensearch/data /path/to/old-opensearch/config/dictionary
    $ tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /path/to/old-opensearch

使用 Windows ZIP 版时，请停止 OpenSearch 后按如下方式恢复::

    C:\> robocopy C:\backup\opensearch-data-<YYYYMMDD> C:\path\to\old-opensearch\data /MIR
    C:\> robocopy C:\backup\opensearch-dictionary-<YYYYMMDD> C:\path\to\old-opensearch\config\dictionary /MIR

Docker 版中，请先切换回旧版本的 Compose 文件，再恢复卷中的内容::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   从管理界面下载的配置数据，可在 |Fess| 启动后，通过“系统信息”→“备份”页面的上传功能重新导入并恢复。可以上传的文件仅限于
   ``*.bulk``、以 ``system``\ 开头的 ``*.properties``、以 ``gsa``\ 开头的 ``*.xml``、以 ``fess``\ 开头的 ``*.json``、以 ``doc``\ 开头的 ``*.json``，且每次操作只能上传 1 个文件。搜索日志等 ``*.ndjson`` 文件不被接受，会导致错误。

.. warning::

   上传 ``fess.json`` 和 ``doc.json`` 会覆盖 |Fess| 内置的索引定义文件本身。升级后如果上传旧版本的 ``fess.json`` 或 ``doc.json``，会导致新版本的索引设置和映射丢失。除回滚外，请勿上传这些文件。

.. note::

   上传的 ``system.properties`` 仅会加载到内存中，不会写入文件。因此 ``system.properties`` 的内容会在 |Fess| 重启后丢失。如需确保可靠恢复，请将备份的文件直接放置到指定位置（ZIP 版为
   ``app/WEB-INF/conf/``，RPM/DEB 版为 ``/etc/fess/``）后再启动。

.. note::

   导入操作以异步方式执行，页面上仅会显示已开始的提示。请通过 ``fess.log`` 确认是否真正成功。

.. warning::

   15.11 在创建用户和更改用户密码时，会向用户文档（索引 ``fess_user``）写入数值字段 ``password_changed_at`` （更改密码的时间）。包括已发布的 15.9.0 在内的 15.9 及更早版本无法读取该字段，因此如果在仍保留着在 15.11 中创建或更改过密码的用户的索引上启动这些版本，该用户的登录和 Admin API 的用户列表会返回 HTTP 500（``ClassCastException``）。如果在步骤 3 中恢复的是升级前的快照，则不包含这些用户。否则，请删除在 15.11 中创建或更改的用户并重新创建，或在回滚之前从用户索引中移除 ``password_changed_at``。

步骤 4：启动和确认服务
----------------------------

RPM/DEB 版::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

使用 ZIP 版（Linux / macOS）时，请先启动 OpenSearch，再启动旧目录中的 |Fess|::

    $ /path/to/old-opensearch/bin/opensearch -d
    $ /path/to/old-fess/bin/fess -d

使用 Windows ZIP 版时，请先执行 OpenSearch 的 ``bin\opensearch.bat``，再执行旧目录中的 ``bin\fess.bat`` （如果是 Windows 服务，则执行 ``bin\service.bat start``）。

确认运行并验证已恢复正常。

常见问题
==========

Q: 可以无停机时间升级吗？
--------------------------------------------

A: |Fess| 的升级需要停止服务。要最小化停机时间，请考虑以下方法：

- 提前在测试环境确认步骤
- 提前获取备份
- 确保充足的维护时间

Q: 需要升级 OpenSearch 吗？
-------------------------------------------------

A: 每个 |Fess| 版本都是针对特定的 OpenSearch 版本发布的。
|Fess| 15.11 支持 OpenSearch 3.10.1。启动时它不会检查所运行的 OpenSearch 3.x 版本，但其他任何版本（例如 3.9.0）都不受支持。由于 ``opensearch-analysis-fess`` 等 |Fess| 专用 OpenSearch 插件必须与 OpenSearch 版本完全一致，因此在升级 OpenSearch 时，请同时将插件更新为对应版本（3.10.1）。

另外，|Fess| 15.11 强制要求安装 k-NN 插件，并会在索引设置中始终发送
``knn.derived_source.enabled``。如果 OpenSearch 版本过旧，会导致新索引创建失败，因此实质上必须升级 OpenSearch。详情请参阅步骤 4。

Q: 需要重建索引吗？
------------------------------------------

A: 对于 |Fess| 的小版本升级（15.x → 15.11），如果不使用分块向量搜索，通常不需要重建索引。现有索引可以直接使用，\ ``content_chunker.enabled`` 等选项默认为禁用，因此行为不会改变。

以下情况需要重建索引并重新索引。

- **新启用分块向量搜索（语义搜索）时**：由于现有索引不会反映新的映射，必须进行重新索引。详情请参阅
  :ref:`semantic-search-migration`\ （:doc:`../config/search-semantic`）。
- **从 14.x 升级时**：由于 OpenSearch 会从 2.x 主版本升级到 3.x，建议重建索引。
- **在由 15.8 或更早版本创建的文档索引上使用所有者搜索或假名规范化时**：需要重新索引。详情请参阅 :ref:`upgrade-reindex-new-fields`。

.. warning::

   新建索引的操作（包括重新索引）在没有 k-NN 插件的 OpenSearch 中会失败。请确认步骤 4 中的注意事项。

Q: 升级后搜索结果不显示
------------------------------------------

A: 请确认以下内容：

1. 确认 OpenSearch 是否启动
2. 确认索引是否存在（``curl http://localhost:9200/_cat/indices``）
3. 重新执行爬取

下一步
==========

升级完成后：

- :doc:`run` - 确认启动和初始设置
- :doc:`security` - 重新检查安全配置
- :doc:`../config/search-semantic` - 分块向量搜索（语义搜索）的配置与迁移步骤
- 在发布说明中确认新功能
