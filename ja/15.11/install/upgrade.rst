====================
アップグレード手順
====================

このページでは、 |Fess| を以前のバージョンから最新版にアップグレードする手順について説明します。

.. warning::

   **アップグレード前の重要な注意事項**

   - アップグレード前に必ずバックアップを取得してください
   - テスト環境で事前にアップグレードを検証することを強く推奨します
   - アップグレード中はサービスが停止するため、適切なメンテナンス時間を設定してください
   - バージョンによっては、設定ファイルの形式が変更されている場合があります

対応バージョン
==============

このアップグレード手順は、以下のバージョン間のアップグレードに対応しています：

- |Fess| 14.x → |Fess| 15.11
- |Fess| 15.x → |Fess| 15.11

.. important::

   |Fess| 14.x は OpenSearch 2.x 系、\ |Fess| 15.11 は OpenSearch 3.10.1 に対応しています。
   |Fess| 用の OpenSearch プラグインは OpenSearch のバージョンと完全に一致している必要があるため、
   14.x からアップグレードする場合は OpenSearch のメジャーバージョンアップも必須です。
   :ref:`upgrade-opensearch` を参照してください。

.. note::

   さらに古いバージョン（13.x 以前）からアップグレードする場合は、段階的なアップグレードが必要な場合があります。
   詳細はリリースノートを確認してください。

アップグレード前の準備
======================

バージョン互換性の確認
----------------------

アップグレード先のバージョンと現在のバージョンの互換性を確認してください。

- `リリースノート <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - |Fess| 15.11 の動作環境（Java、OpenSearch のバージョン）

ダウンタイムの計画
------------------

アップグレード作業には、システムの停止が必要です。以下を考慮してダウンタイムを計画してください：

- バックアップ時間: 10分 〜 数時間（データ量による）
- アップグレード時間: 10 〜 30分
- 動作確認時間: 30分 〜 1時間
- 予備時間: 30分

**推奨メンテナンス時間**: 合計 2 〜 4時間

ステップ 1: データのバックアップ
================================

アップグレード前に、すべてのデータをバックアップしてください。

設定データのバックアップ
------------------------

1. **管理画面からのバックアップ**

   管理画面にログインし、「システム情報」→「バックアップ」をクリックします。

   バックアップページには、以下の設定データが項目ごとに一覧表示されます。
   各行をクリックしてダウンロードします（単一の ZIP ファイルではなく、項目ごとの個別ファイルです。
   一括ダウンロードの機能はないため、必要な項目を 1 つずつダウンロードします）。

   - ``fess_basic_config.bulk`` - 設定インデックス（クロール設定、スケジューラー、ラベル、
     キーマッチ、ロール、Web/ファイル認証など 19 インデックス）
   - ``fess_config.bulk`` - 上記 19 インデックスに加えて、クロール情報、障害 URL、ジョブログ、
     サムネイルキューなどの実行時データを含む 25 インデックス（15.8 まで。15.9 ではユーザータグを
     保持する ``tag_type`` インデックスが加わり 26 インデックス。15.10 では ``session`` インデックスが
     加わり、 ``fess_config`` エイリアスは 27 インデックス。15.11 はこのインデックスをエイリアスの外に
     作成するため 26 インデックス。ファイルにセッションのレコードは含まれません。 :ref:`セッション用のインデックス fess_config.session <upgrade-1510-session-index>` を参照）
   - ``fess_user.bulk`` - ユーザー、ロール、グループ
   - ``system.properties`` - 全般設定を含むシステム設定
   - ``fess.json`` - インデックスの設定（シャード数、\ ``index.knn`` など）
   - ``doc.json`` - ドキュメントのマッピング（フィールド定義）

   .. note::

      ``fess_config.bulk`` は ``fess_basic_config.bulk`` を包含しています。アップグレード前の
      設定バックアップとしては、\ ``fess_basic_config.bulk``\ 、\ ``fess_user.bulk``\ 、
      ``system.properties`` の 3 つで十分です。ただし、バックアップ元が 15.9 以降でユーザータグを使っている場合は、ユーザータグを保持する ``tag_type`` インデックスが ``fess_basic_config.bulk`` には含まれないため、\ ``fess_config.bulk`` も取得してください（ :doc:`../admin/tagtype-guide` を参照）。

   .. note::

      検索ログやクリックログなどのログデータ（``search_log.ndjson``、``click_log.ndjson``、
      ``favorite_log.ndjson``、``user_info.ndjson``。15.9 では ``chat_log.ndjson`` も表示されます）も
      同じページからダウンロードできます。
      設定のみをバックアップする場合は不要です。なお、これらの ``*.ndjson`` ファイルは
      バックアップページからアップロードして復元することはできません
      （「ロールバック手順」を参照）。

2. **設定ファイルのバックアップ**

   ZIP 版::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   Windows の ZIP 版では、``app\WEB-INF\conf\system.properties`` 、``app\WEB-INF\classes\fess_config.properties`` 、``bin\fess.in.bat`` をコピーします（``bin\service.bat`` を編集した場合は、それもコピーします）。

   RPM 版::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   DEB 版::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess``\ （RPM 版）と ``/etc/default/fess``\ （DEB 版）は、
      ``FESS_PORT``\ 、\ ``FESS_HEAP_SIZE``\ 、\ ``SEARCH_ENGINE_HTTP_URL``\ 、
      ``FESS_DICTIONARY_PATH`` などを指定する環境変数ファイルです。
      ZIP 版でこれらに相当する設定は ``bin/fess.in.sh`` （Windows は ``bin\fess.in.bat`` ）にあります。

3. **カスタマイズした設定ファイル**

   カスタマイズした設定ファイルがある場合、それらもバックアップします::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/
       $ cp /path/to/fess/lib/classes/tomcat_config.properties /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` は |Fess| 本体（Web）プロセスのログ設定です。
      クローラーなどの子プロセスは別々のファイル
      （``app/WEB-INF/env/crawler/resources/log4j2.xml`` など、\ ``crawler``\ 、\ ``suggest``\ 、
      ``thumbnail``\ 、\ ``chunk`` の 4 つ）を使用するため、これらを変更している場合は
      あわせてバックアップしてください。

   RPM/DEB 版::

       $ sudo cp /etc/fess/tomcat_config.properties /etc/fess/logging.properties /backup/
       $ sudo cp /usr/share/fess/app/WEB-INF/classes/log4j2.xml /backup/log4j2.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/crawler/resources/log4j2.xml /backup/log4j2-crawler.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/suggest/resources/log4j2.xml /backup/log4j2-suggest.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/thumbnail/resources/log4j2.xml /backup/log4j2-thumbnail.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/chunk/resources/log4j2.xml /backup/log4j2-chunk.xml

   パッケージのアップグレードは、これらの ``log4j2.xml`` をコピーを残さずに置き換えます。

インデックスデータのバックアップ
--------------------------------

OpenSearch のインデックスデータをバックアップします。

方法 1: スナップショット機能を使用（推奨）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

OpenSearch のスナップショット機能を使用して、インデックスをバックアップします。

.. note::

   ファイルシステムリポジトリ（``fs``）を登録するには、事前に OpenSearch の ``opensearch.yml`` の
   ``path.repo`` にバックアップ先ディレクトリを指定し、OpenSearch を再起動しておく必要があります。

1. リポジトリの設定::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. スナップショットの作成::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. スナップショットの確認::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

RPM/DEB 版では、復元に必要な辞書ディレクトリ（ ``configsync.config_path`` ）も ``sudo cp -a /etc/opensearch/dictionary /backup/`` などで保存してください。``configsync.config_path`` が別のディレクトリを指している場合は、そのディレクトリをコピーしてください。

方法 2: ディレクトリごとバックアップ
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

OpenSearch を停止してから、データディレクトリをバックアップします。

RPM/DEB 版::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch /etc/opensearch/dictionary
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

3 つ目のコマンドはアーカイブを確認します。 ``var/lib/opensearch/nodes/`` で始まるパスが表示されない場合は、アーカイブを作り直してください。

パッケージ版の OpenSearch はデータを ``/var/lib/opensearch`` の直下に置くため、このガイドが以前に示していたコマンド（ ``/var/lib/opensearch/data`` ）で作ったアーカイブには、インデックスのデータが含まれません。 ``path.data`` や ``configsync.config_path`` が異なる場合は、そのパスに置き換えてください。``/etc/opensearch/dictionary`` が存在しない場合（15.7 以前の手順で導入した場合など）は、コマンドから外してください。

ZIP 版では、OpenSearch のディレクトリ（ ``bin/fess-setup`` で導入した場合は |Fess| の ``opensearch/`` の下）の ``data`` と、辞書ディレクトリ（ ``configsync.config_path`` 。``bin/fess-setup`` で導入した場合は ``config/dictionary`` ）を保存します。

ZIP 版（Linux / macOS）::

    $ kill <opensearch_pid>
    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz -C /path/to/opensearch data config/dictionary
    $ /path/to/opensearch/bin/opensearch -d

ZIP 版（Windows）では、OpenSearch を停止してから、次のようにコピーします::

    C:\> robocopy C:\path\to\opensearch\data C:\backup\opensearch-data-<YYYYMMDD> /E
    C:\> robocopy C:\path\to\opensearch\config\dictionary C:\backup\opensearch-dictionary-<YYYYMMDD> /E

Docker 版のバックアップ
-----------------------

OpenSearch のデータは Docker ボリュームに保存されます。\ ``compose-opensearch3.yaml`` では、
インデックスデータ用の ``search01_data`` と、辞書ファイル用の ``search01_dictionary`` の
2 つのボリュームが定義されています。

.. note::

   実際のボリューム名には、Compose のプロジェクト名（既定では Compose ファイルを配置した
   ディレクトリ名）が接頭辞として付与されます。正確な名前は次のコマンドで確認してください::

       $ docker volume ls

コンテナーを停止してから、ボリュームをバックアップします。\ ``docker run`` の ``-v`` には、
接頭辞を含む実際のボリューム名を指定します::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   ``-v`` に接頭辞なしの ``search01_data`` を指定すると、Docker は既存のボリュームを参照せず、
   同名の空のボリュームを新規作成します。コマンドはエラーにならず中身が空のアーカイブが
   作成されるため、バックアップが取得できたように見えてしまいます。

.. note::

   |Fess| 本体（``fess01``）のコンテナーには専用のボリュームがないため、バックアップ対象は
   上記の 2 つのみです。ただし、管理画面から変更した全般設定や、管理画面からインストールした
   プラグインはコンテナー内にのみ保存され、コンテナーを再作成すると失われます。
   これらは Compose ファイルの ``FESS_JAVA_OPTS`` や ``FESS_PLUGINS`` で指定して永続化してください。

ステップ 2: 現在のバージョンの停止
==================================

.. _upgrade-dictionary-paths:

**OpenSearch を停止する前に: 辞書ファイルが設定ディレクトリの外にある場合**

TAR.GZ/ZIP 版または RPM/DEB 版で、15.7 までのインストール手順のとおり ``configsync.config_path`` に OpenSearch の設定ディレクトリの外（ ``/var/lib/opensearch/data/config/`` や OpenSearch の ``data/config/`` ）を指定している場合だけ実施してください。Docker 版は辞書ファイルを設定ディレクトリに置いているため、対象外です。

既存のインデックスの設定には、各辞書ファイルのパスが保存されています。OpenSearch 3.8.0 以降は、パスが設定ディレクトリの外を指すインデックスを開けず、インデックスは ``Resource path must be inside config directory`` のエラーで red のままになります。新しい OpenSearch ではパスの変更も拒否されるため、古い OpenSearch が動いているうちにパスを変更します。

1. 下記のコマンドで |Fess| を停止します。OpenSearch は起動したままにします。

2. 辞書ファイルを OpenSearch の設定ディレクトリの下の ``dictionary/`` へコピーします。RPM/DEB 版の場合::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   ZIP 版の場合::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. 古いディレクトリを使っているインデックスを一覧表示します。 ``OLD`` には古いディレクトリ、つまりインデックスを作成した時点の ``FESS_DICTIONARY_PATH`` の値を末尾のスラッシュ付きで指定します。Windows では、この値は ``bin\fess.in.bat`` の ``-Dfess.dictionary.path`` の行にあります。 ``NEW`` は OpenSearch の設定ディレクトリからの相対パスです。コマンドには bash または zsh のシェルと ``curl`` 、 ``jq`` が必要です::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. パスを変更します。インデックスごとにクローズ、更新、再オープンを行い、各リクエストは ``"acknowledged":true`` を返します::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   項目 3 のコマンドをもう一度実行し、何も表示されないことを確認します。設定の変更リクエストが拒否された場合、インデックスは古いパスのまま再びオープンされます。原因を取り除いて項目 4 をやり直してください。 ``GET /_cat/indices`` でインデックスが ``close`` と表示される場合は、 ``POST /<index>/_open`` を送ってください。

5. OpenSearch を停止して、アップグレードを続けます。古い設定のままでは辞書の変更が古いディレクトリに書き込まれ、これらのインデックスはそれを読まないため、新しい |Fess| が起動するまで辞書を変更しないでください。ZIP 版では、新しい OpenSearch をインストールした後、古い OpenSearch の ``config/dictionary/`` を新しい OpenSearch の同じ場所へコピーします。データを復元せずに古い OpenSearch に戻す場合、インデックスは新しいディレクトリのファイルを読むようになっているため、 ``configsync.config_path`` と ``FESS_DICTIONARY_PATH`` を新しいディレクトリに変更してください。

**すでに OpenSearch 3.8.0 以降を起動していて、これらのインデックスが red の場合**

その状態ではパスを変更できません。ステップ 1（方法 1）で取得したスナップショットから、新しいパスを指定して復元します。 |Fess| は停止したままにし、先に辞書ディレクトリを移動してください（ステップ 4 の項目 3）。辞書ファイルが設定ディレクトリの下の ``dictionary/`` にあり、 ``configsync.config_path`` がそこを指し、その変更後に OpenSearch を再起動している必要があります。スナップショットリポジトリ ``fess_backup`` が登録されている必要があります。 ``OLD`` には新しいディレクトリではなく古いディレクトリを指定したまま、上の項目 3 のコマンドを実行してから、次を実行します::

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

このコマンドは、インデックスごとにリクエストを ``restore-<index>.json`` に保存し、インデックスを削除してスナップショットから復元します。スナップショットに含まれないインデックスは削除しません。スナップショットより後に登録した文書は復元されないため、再クロールしてください。このようなスナップショットがない場合は、本ガイドのロールバック手順で古いバージョンに戻してから、上記の手順を実施してください。

各復元の応答が ``"failed":0`` であること、その後の ``GET /_cluster/health`` が ``red`` でないことを確認します。そうでない場合は、 ``dictionary/`` に辞書ファイルがないなどの原因を取り除き、保存したリクエストでそのインデックスをもう一度復元します::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**現在のバージョンの停止**

|Fess| と OpenSearch を停止します。

ZIP 版には、Linux / macOS 向けの停止スクリプトは同梱されていません。\ ``bin/fess`` を ``-p`` オプション付きで
起動していた場合は、PID ファイルを使って停止します::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

``-p`` を指定せずに起動していた場合は、プロセス ID を確認して ``kill`` します
（``-d`` だけでは PID ファイルは作成されません）。

Windows の ZIP 版では、``fess.bat`` を実行しているコンソールで ``Ctrl+C`` を押します。Windows サービスに登録している場合は、``bin\service.bat stop`` を実行します。OpenSearch も停止してください。

RPM/DEB 版 (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Docker 版::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   ステップ 3 を始める前に |Fess| が停止していることを確認してください。起動中の |Fess| のパッケージや
   ファイルを入れ替えないでください。起動中の 15.8 の |Fess| で DEB パッケージを 15.9 のものに
   入れ替えたところ、|Fess| を再起動するまで検索画面が ``404`` を返しました。パッケージ版では
   ``systemctl status fess.service`` で確認できます。

ステップ 3: 新しいバージョンのインストール
==========================================

インストール方法により、手順が異なります。

ZIP 版
-------------

1. 新しいバージョンをダウンロードして展開::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip

   .. note::

      |Fess| のアーカイブ版は ZIP 形式でのみ配布されています（``fess-15.11.0.tar.gz`` は
      提供されていません）。

2. 古いバージョンの設定をコピー::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.11.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/

   .. warning::

      ``fess_config.properties`` と ``fess.in.sh`` をそのままコピーすると、15.9 で既定値が変わった
      値も含めて、旧バージョンの値が引き継がれます。たとえば、アップグレード後に作成したジョブの
      既定は Groovy になります。後の 2 つのコマンドを実行する前に、各ファイルを ``fess-15.11.0``
      のファイルと比較し、自分で変更した値だけを移してください。確認すべき項目は
      :ref:`upgrade-159-carried-over-config` （15.8 から）、 :ref:`upgrade-1510-carried-over-config` （15.9 から）、 :ref:`upgrade-1511-carried-over-config` （15.10 から） を参照してください。

   Windows の ZIP 版では、``cp`` の代わりに ``copy`` を使います。また、``bin/fess.in.sh`` ではなく ``bin\fess.in.bat`` を新しいファイルと比較し、自分で変更した値だけを移してください（``service.bat`` を編集した場合も同様です）。手順 3 のディレクトリは ``robocopy <コピー元> <コピー先> /E`` でコピーします。

3. カスタマイズしている場合は、以下もコピーします::

       # Tomcat の設定（SAML で必要な tomcat.sameSiteCookies=none もここにあります）
       $ cp /path/to/old-fess/lib/classes/tomcat_config.properties /path/to/fess-15.11.0/lib/classes/
       # インストール済みプラグイン
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.11.0/app/WEB-INF/plugin/
       # 自分でアップロードしたテーマ（テーマごとのディレクトリ。bootstrap は除く）
       $ cp -r /path/to/old-fess/app/themes/<your-theme> /path/to/fess-15.11.0/app/themes/

   .. warning::

      旧バージョンの ``tomcat_config.properties`` をコピーしないと、 ``tomcat.sameSiteCookies`` は
      何も知らせずに既定値の ``lax`` に戻り、SAML ログインが動作しなくなります
      （ :ref:`upgrade-159-saml` を参照）。15.11 に同梱のファイルが 15.8.0 と 15.9.0 のものと異なるのは
      コメント行（コメントアウトされた ``tomcat.sessionTimeout`` 、 ``tomcat.sessionCookieName`` 、
      ``tomcat.sessionCookieSecure`` 、 ``tomcat.sessionTrackingModes`` 、 ``tomcat.compression`` 、
      ``tomcat.compression.mime`` の行を含みます）だけなので、旧バージョンのファイルはそのままコピーできます。

   .. warning::

      ``log4j2.xml`` を 15.11 のファイルに上書きコピーしないでください。15.11 のファイルは
      ``RequestLoggingFilter`` のロガーを ``warn`` に固定しており、15.8 のファイルをコピーすると
      この設定が失われます。ログレベルを DEBUG にすると、リクエストヘッダー（ ``Authorization`` を含む）と
      リクエストパラメーター（ログインフォームに入力したパスワードを含む）がログに書き出されます。
      2 つのファイルを ``diff`` で比較し、自分で変更した内容だけを 15.11 のファイルに再適用してください。

   .. warning::

      ``app/themes/`` ディレクトリ全体はコピーしないでください。このディレクトリには旧バージョンの
      |Fess| に同梱のテーマ ``bootstrap`` も入っていますが、15.11 の同梱テーマは ``standard`` です。
      コピーするのは自分で作成したテーマのディレクトリだけにしてください。 ``standard`` という名前の
      テーマは、同梱のテーマを上書きしないように、先に名前を変えてください
      （ :ref:`upgrade-1511-bundled-theme-name` を参照）。 |Fess| プロジェクトが公開しているテーマは、
      ``bin/fess-setup install theme <name>`` で 15.11 向けのビルドをインストールしてください
      （ :doc:`fess-setup` を参照）。

   .. warning::

      管理画面「デザイン」で編集した JSP（``app/WEB-INF/view/``）はコピーしないでください。
      15.11 の検索画面はテーマで、これらの JSP を使いません。変更内容の移し先は
      :ref:`upgrade-159-static-theme` を参照してください。

   .. note::

      ``app/WEB-INF/plugin/`` からコピーしたプラグインは、旧バージョン向けにビルドされています。
      コピーした後、 ``fess-15.11.0`` で ``bin/fess-setup upgrade plugins`` を実行し、15.11 向けに
      ビルドされたバージョンに入れ替えてください（ :ref:`upgrade-plugin-versions` を参照）。

4. 設定差分を確認し、必要に応じて調整します

5. Windows サービスを登録している場合は、新しいバージョンで登録し直します。サービスには登録時のディレクトリが記録されているため、登録し直さないと旧バージョンが起動します。
   旧ディレクトリで ``bin\service.bat remove`` を実行します。新しいバージョンの登録は、辞書ディレクトリなどの設定を終えてから、ステップ 5 で行います（サービスは登録時の設定を使います）。

6. ``bin/fess-setup install opensearch`` で導入した OpenSearch は旧ディレクトリの ``opensearch/`` にあり、インデックスデータも含まれます。旧ディレクトリは削除しないでください。
   15.10 からのアップグレードで、この OpenSearch 3.10.1 を使い続ける場合は、環境変数 ``FESS_DICTIONARY_PATH=dictionary/`` を指定します（新しい |Fess| の起動スクリプトは、自分のディレクトリの ``opensearch/`` だけを参照します）。Windows では、代わりに新しい ``bin\fess.in.bat`` の ``-Dfess.dictionary.path`` の行の ``REM`` を外して、値を ``dictionary/`` にします。15.9 以前からのアップグレードでは、ステップ 4 に従って OpenSearch をアップグレードします。

RPM/DEB 版
----------

新しいバージョンのパッケージをインストール::

    # RPM
    $ sudo rpm -Uvh fess-15.11.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.11.0.deb

.. note::

   RPM 版では ``/etc/fess/*`` の設定ファイルは ``%config(noreplace)`` として登録されているため、
   アップグレード時も保持されます（新しい既定のファイルは ``.rpmnew`` として併置されます）。
   新しい設定オプションが追加されている場合は、手動で調整が必要です。変更を加えた
   ``/etc/fess/fess_config.properties`` は、ZIP 版の手順でコピーしたファイルと同様に、15.11 でも
   旧バージョンの値のまま使われます。 :ref:`upgrade-159-carried-over-config` 、 :ref:`upgrade-1510-carried-over-config` 、 :ref:`upgrade-1511-carried-over-config` を参照してください。

.. warning::

   DEB 版では、 ``/etc/fess`` 以下のファイル（ ``fess_config.properties`` や
   ``tomcat_config.properties`` など）は、 ``/etc/default/fess``\ 、\ ``/etc/init.d/fess``\ 、
   ``/usr/lib/systemd/system/fess.service`` と同様に conffile として登録されています。15.8 からの
   最初のアップグレードでは、 ``dpkg`` は次のように扱います。

   - 編集していないファイルは、確認なしに 15.11 のファイルへ置き換えられます。
   - 編集したファイルについては、 ``dpkg`` が確認を求めます。自分のファイルを残す場合（既定の回答、または
     ``--force-confold`` ）は、15.11 のファイルが ``<ファイル名>.dpkg-dist`` として併置されます。新しいファイルを
     インストールする場合（ ``Y`` または ``--force-confnew`` ）は、自分のファイルが
     ``<ファイル名>.dpkg-old`` として保存されます。
   - 回答する人がいないとき、 ``dpkg -i`` と ``apt-get install -y`` は最初の確認で停止します。
     無人でアップグレードする場合は ``--force-confold`` を指定してください（ ``--force-confdef`` でも確認は
     出なくなります）。たとえば ``sudo dpkg --force-confold -i fess-15.11.0.deb`` や
     ``sudo apt-get install -y -o Dpkg::Options::=--force-confold ./fess-15.11.0.deb`` です。

   いずれの場合も、事前に ``/etc/fess`` をバックアップしてください（ステップ 1）。残したファイルは 15.8 の値の
   ままなので、そのまま使わず ``.dpkg-dist`` のファイルと比較してください（
   :ref:`upgrade-159-carried-over-config` を参照）。なお ``/etc/fess/system.properties`` はパッケージに
   含まれない実行時生成ファイルのため、上書きされません。

Docker 版
---------

1. 新しいバージョンの Compose ファイルを取得::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

2. 新しいイメージを取得::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

ステップ 4: OpenSearch のアップグレード
=======================================

|Fess| 15.11 は OpenSearch 3.10.1 に対応しています。接続先の OpenSearch がこれより古い場合は、
以下の手順でアップグレードしてください。

.. note::

   この手順は ZIP 版および RPM/DEB 版で OpenSearch を手動運用している場合の手順です。
   Docker 版では、ステップ 3 で新しいイメージを取得すると OpenSearch とプラグインも
   まとめて更新されるため、本ステップは不要です。ただし、Compose ファイルが 15.11 のタグ
   （ステップ 3 の ``v15.11.0`` ）のものである場合に限ります。Compose ファイルがまだ 15.9 のタグのままだと、
   イメージは |Fess| 15.9.0 と OpenSearch 3.9.0 のままです。リリースの異なる |Fess| と OpenSearch は
   サポート対象の組み合わせではないため、イメージのタグは両方をそろえて変更するか、15.11 のファイルを
   使ってください。ボリューム名は変わらないため、OpenSearch 3.9.0 のボリュームは移行の手順なしに 3.10.1 で
   起動します。この移行は一方向です。元に戻す場合は「ロールバック手順」を参照してください。

.. important::

   |Fess| 15.11 は、チャンクベクトル検索（セマンティック検索）の利用有無にかかわらず、
   検索インデックスの設定に ``index.knn`` を、マッピングに ``content_chunk_vector``\ （\ ``knn_vector``
   型）を常に含めます。そのため、接続先の OpenSearch には **k-NN プラグインが必須** です。

   - 標準配布の OpenSearch および Docker 版のイメージには同梱されています。
   - **minimal 配布には含まれないため、インデックスの新規作成に失敗し、**\ |Fess|\ **が起動できません。**
   - インデックス設定には ``knn.derived_source.enabled`` も常に送信されます。これを認識できない
     古い OpenSearch では、k-NN プラグインの有無にかかわらずインデックスの作成に失敗します。

   詳細は :doc:`../config/search-semantic` の「前提条件」を参照してください。

.. warning::

   OpenSearch のメジャーバージョンアップグレードは慎重に行ってください。
   インデックスの互換性に問題が発生する可能性があります。
   |Fess| 14.x は OpenSearch 2.x 系のため、14.x からのアップグレードでは必ずこのケースに該当します。

   OpenSearch 3.10.1 で取得したスナップショットは、3.9.x 以前の OpenSearch には復元できません。また、3.10.1 のノードが一度開いたデータディレクトリでは、OpenSearch 3.9.x は起動しません。切り戻しに備えて、アップグレード前に取得したスナップショットを残しておいてください（「ロールバック手順」を参照）。

   |Fess| 15.11 は、動作している OpenSearch の 3.x のバージョンを確認しません。15.10 では変更していない OpenSearch 3.9.0 でも起動して検索できることが確認されていますが、この組み合わせはサポート対象外です。また、 ``bin/fess-setup check`` が警告するのは、クラスターのノード間で OpenSearch のバージョンが異なる場合だけです。OpenSearch 用の |Fess| のプラグインは、動作させる OpenSearch のバージョン（|Fess| 15.11 では 3.10.1）用にビルドされたものである必要があります。

1. 新しいバージョンの OpenSearch をインストール

   ZIP 版では、OpenSearch のホームを旧バージョンと同じ絶対パスに置く必要があります。データを移動する前に、下の :ref:`ZIP 版: OpenSearch のホームを旧バージョンと同じパスに置く <upgrade-opensearch-zip-path>` を参照してください。RPM/DEB 版は、辞書ディレクトリが ``/etc/opensearch/dictionary`` のまま変わらず（アップグレードの前後で同じパス）、特別な作業は不要です。 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` が必要なのはパッケージを新しくインストールする場合だけで、OpenSearch の RPM/DEB パッケージのアップグレードには必要ありません。

2. プラグインを再インストール。OpenSearch のディレクトリに旧バージョンの 4 つのプラグインが
   すでにある場合は、先に削除します（ ``bin/fess-setup install opensearch`` も 4 つのプラグインをインストールします）::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-fess
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-extension
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove minhash
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove configsync

   そのうえで、新しいバージョンのプラグインをインストールします::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   .. note::

      これらのプラグインのバージョンは、使用する OpenSearch のバージョンと一致させる必要があります。
      |Fess| 15.11 は OpenSearch 3.10.1 に対応しています。バージョンが一致しない場合、
      プラグインのインストールに失敗します。

      |Fess| 用の 4 つのプラグインは maven.codelibs.org で公開しているため、URL で指定します。 ``opensearch-plugin install`` の ``groupId:artifactId:version`` 形式は Maven Central だけを参照します。

   .. warning::

      プラグインのディレクトリがすでにある場合、 ``opensearch-plugin install`` は ``plugin directory [...] already exists`` で失敗し、古いプラグインがそのまま残ります。その後、OpenSearch 3.10.1 は ``Plugin [...] was built for OpenSearch version 3.9.0 but version 3.10.1 is running`` を出力して起動を拒否します。 ``bin/fess-setup install opensearch-plugins`` は、要求したバージョンでインストール済みのプラグインはそのまま残し、別のバージョンのプラグインについては、プラグイン名、インストール済みのバージョンと要求したバージョン、実行する ``opensearch-plugin remove`` コマンドを表示して、終了コード ``1`` で終了します。新しいプラグインをインストールする前に、上記のとおり古いプラグインを削除してください。

      ``opensearch-plugin install`` は、追加の権限を要求するプラグインについて確認（ ``Continue with installation?`` ）を求めます。答えられない環境では、そのプラグインはインストールされません。入力が ``/dev/null`` の場合（端末のない ``sudo`` も同じです）は、数秒後に ``IllegalStateException: unable to read from standard input`` を出力してコード ``1`` で終了し、入力が開いたまま何も届かない場合は待ち続けて終了しません。 ``y`` と答えるか、 ``--batch`` （ ``-b`` ）を付けて確認を省略してください。

3. 辞書ディレクトリを OpenSearch の設定ディレクトリの下へ移動

   OpenSearch 3.8.0 以降は、辞書ファイルが OpenSearch の設定ディレクトリの外にあるとインデックスの作成を拒否します。
   以前の手順どおり ``configsync.config_path`` に ``/var/lib/opensearch/data/config/`` （ZIP 版では ``/path/to/opensearch/data/config/``）など設定ディレクトリの外を指定している場合、
   |Fess| はインデックスを作成できず、起動しません。
   RPM/DEB 版では、次のように辞書ファイルを ``/etc/opensearch/dictionary/`` へコピーします::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   そのうえで、 ``/etc/opensearch/opensearch.yml`` の ``configsync.config_path`` と、 |Fess| の ``FESS_DICTIONARY_PATH`` （RPM 版は ``/etc/sysconfig/fess`` 、DEB 版は ``/etc/default/fess``）を、どちらも ``/etc/opensearch/dictionary/`` に変更します。
   ZIP 版では、OpenSearch の ``config/dictionary/`` を使用します。詳細は :doc:`install-linux` を参照してください。

   既存のインデックスには古いパスが残ります。ステップ 2 の前に変更してください（ :ref:`既存インデックスの辞書パス <upgrade-dictionary-paths>` を参照）。

4. OpenSearch を起動::

       $ sudo systemctl start opensearch.service

.. _upgrade-opensearch-zip-path:

**ZIP 版: OpenSearch のホームを旧バージョンと同じパスに置く**

.. warning::

   既存のインデックスの分析設定（ ``*_path`` の設定）には、辞書ファイルの絶対パスが記録されています（例: ``/path/to/fess-15.9.0/opensearch/opensearch-3.9.0/config/dictionary/ja/mapping.txt`` ）。
   OpenSearch は、そのパスが自身の設定ディレクトリの中にある場合にだけ、そのインデックスを開きます。
   ``bin/fess-setup install opensearch`` のように OpenSearch 3.10.1 を別のディレクトリにインストールし（ ``opensearch-3.9.0`` の隣に ``opensearch-3.10.1`` が作られます）、
   ``data/`` と辞書ファイルを手作業でそこへ移すと、文書インデックスと、同じく 15.9.0 の絶対パスの ``*_path`` 設定を持つ ``fess_suggest_analyzer`` は未割り当てのままになり（割り当ての説明に ``Resource path must be inside config directory`` と出ます）、クラスターは red になります。
   一度起動したホームに ``data/`` をコピーした場合も同じです。
   15.9.0 で取得したスナップショットを、OpenSearch のホームが別のパスにある新しい 15.11 の環境に復元した場合も同じで、復元した文書インデックスは ``Resource path must be inside config directory`` で red になります。
   そのようなスナップショットは、旧バージョンと同じパスにあるエンジンに復元してください。次の手順で、新しいエンジンを、インデックスが作成されたときのパスに置きます。

   1. OpenSearch を停止した状態（ステップ 2）で、OpenSearch 3.10.1 とそのプラグインを別のディレクトリにインストールし
      （たとえば ``fess-15.11.0`` で ``bin/fess-setup install opensearch`` ）、起動はしません。旧ホームの ``data/`` と ``config/dictionary/`` をコピーします::

          $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
          $ NEW=/path/to/fess-15.11.0/opensearch/opensearch-3.10.1
          $ mkdir -p $NEW/data $NEW/config/dictionary
          $ cp -a $OLD/data/. $NEW/data/
          $ cp -a $OLD/config/dictionary/. $NEW/config/dictionary/

   2. 旧ホームを ``opensearch/`` ディレクトリの外へ退避し（アップグレードが終わるまで残しておきます。 ``opensearch/`` の下に OpenSearch のディレクトリが 2 つあると、
      ``bin/fess.in.sh`` は ``FESS_DICTIONARY_PATH`` を設定しません）、新しいホームを旧ホームのパスに置きます。
      ディレクトリ名には旧バージョンの番号が残ります::

          $ mv $OLD /path/to/opensearch-3.9.0-orig
          $ mv $NEW $OLD

   3. 移動したホームの ``config/opensearch.yml`` で、 ``configsync.config_path`` を旧バージョンの絶対パス
      （変数ではなく、 ``$OLD/config/dictionary`` の完全なパス）に戻します。 |Fess| の ``FESS_DICTIONARY_PATH`` には、旧バージョンの絶対パスではなく、
      OpenSearch の設定ディレクトリを基準とする相対パスの ``FESS_DICTIONARY_PATH=dictionary/`` （末尾のスラッシュを付けます）を設定してください。
      旧バージョンの絶対パスのままだと、ステップ 7 の「再インデクシング」で作り直すインデックスにも絶対パスの ``*_path`` 設定が記録されます。
      ``dictionary/`` であれば、新しいインデックスには相対パスが記録され、古いインデックスと並んで green になり、検索できます。
      15.11 の ``bin/fess-setup install opensearch`` で新しくインストールした場合も ``dictionary/`` が設定されます。
      ``bin/fess.in.sh`` が自動で設定するのは |Fess| のディレクトリ内の ``opensearch/`` にある OpenSearch だけなので、
      環境変数または ``bin/fess.in.sh`` で明示的に設定してください。ステップ 3（ZIP 版の手順 2）で 15.9.0 の ``bin/fess.in.sh`` をコピーし、何も設定しないと、
      この配置では ``FESS_DICTIONARY_PATH`` が設定されず、ステップ 7 の「再インデクシング」は ``Failed to create index`` を出力して何も作成しません。

      Windows では、新しい |Fess| の ``bin\fess.in.bat`` にある ``-Dfess.dictionary.path`` の行の ``REM`` を外し、値を ``dictionary/`` にします。``fess.bat`` と、その後に登録する Windows サービスの両方に適用されます。

      ステップ 7 の「再インデクシング」は ``fess_suggest_analyzer`` を作り直さないため、15.9.0 の絶対パスの ``*_path`` 設定が残ります。
      相対パスで作り直すには、 |Fess| を停止して ``fess_suggest_analyzer`` を削除し、 ``FESS_DICTIONARY_PATH=dictionary/`` で |Fess| を起動します。
      |Fess| は起動時に相対パスでこれを作り直し、次に「Suggest Indexer」ジョブが実行された後からサジェストが動作します。

   4. ``$OLD`` から OpenSearch を起動し、失敗したシャードの割り当てを再試行させ（以前に別のパスで起動したためにクラスターが red の場合に必要です）、
      ヘルスを確認します::

          $ curl -X POST "http://localhost:9200/_cluster/reroute?retry_failed=true"
          $ curl "http://localhost:9200/_cluster/health"

ステップ 5: 新しいバージョンの起動
==================================

ZIP 版で OpenSearch が起動していない場合は、先に OpenSearch のディレクトリの ``bin/opensearch -d`` （Windows では ``bin\opensearch.bat`` ）で起動します。

ZIP 版::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess -d -p /path/to/fess-15.11.0/fess.pid

.. note::

   ``-p`` を指定すると PID ファイルが作成され、次回の停止時に
   ``kill $(cat /path/to/fess-15.11.0/fess.pid)`` で停止できます。

ZIP 版（Windows）::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

Windows サービスとして起動する場合は、代わりに ``FESS_START_TYPE`` などの環境変数を設定してから、新しいディレクトリで ``bin\service.bat install`` と ``bin\service.bat start`` を実行します。

RPM/DEB 版::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Docker 版::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

ステップ 6: 動作確認
====================

1. **ログの確認**

   エラーがないことを確認します。

   ZIP 版::

       $ tail -f /path/to/fess/logs/fess.log

   RPM/DEB 版::

       $ sudo tail -f /var/log/fess/fess.log

   Docker 版::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      同じログディレクトリーに、クロール処理の ``fess-crawler.log``\ 、認証や管理操作の
      ``audit.log``\ 、検索リクエストの ``searchlog.log`` も出力されます。

2. **Web インターフェースへのアクセス**

   ブラウザーで http://localhost:8080/ にアクセスします。

3. **管理画面へのログイン**

   http://localhost:8080/admin にアクセスし、管理者アカウントでログインします。

4. **バージョンの確認**

   管理画面で「システム情報」→「設定情報」をクリックし、「システムのプロパティ」に表示される
   ``fess.version`` が新しいバージョンになっていることを確認します。

5. **検索の動作確認**

   検索画面で検索を実行し、正常に結果が返されることを確認します。

ステップ 7: インデックスの再作成（推奨）
========================================

メジャーバージョンアップの場合、インデックスを再作成することを推奨します。

.. note::

   以下の手順はクロールの再実行であり、インデックスのマッピング（フィールド定義）自体は
   更新されません。チャンクベクトル検索（セマンティック検索）を新たに有効にする場合など、
   マッピングの更新を伴う再インデックスが必要な場合は、管理画面 > システム情報 > メンテナンス の
   「再インデクシング」を別途実行してください。詳細は
   :ref:`semantic-search-migration`\ （:doc:`../config/search-semantic`）を
   参照してください。

   15.8 以前で作成した文書インデックスを引き続き使う場合は、 :ref:`upgrade-reindex-new-fields` も参照してください。

.. warning::

   15.8 が受け付けた辞書のエントリーのうち、OpenSearch 3.9.0 以降（15.11 が使う 3.10.1 を含む）が
   拒否するものがあります。たとえば同じ ``mapping`` のエントリーを 2 回保存している場合や、
   ``kuromoji`` のトークンに空白が含まれる場合です。そのようなエントリーがあると「再インデクシング」は新しい文書インデックスを作成しません。
   ``fess.log`` には ``Failed to create index`` としか出力されず、古いインデックスが検索を提供し続けます。
   「システム」→「辞書」で辞書をダウンロードし、重複または不正な行を削除してから再度アップロードし、
   「再インデクシング」をもう一度実行してください。15.11 が保存しなくなったエントリーは
   :ref:`upgrade-159-api-requests` を参照してください。

1. 既存のクロールスケジュールを確認
2. 「システム」→「スケジューラ」から「Default Crawler」を実行
3. クロールが完了するまで待機
4. 検索結果を確認

.. warning::

   再インデクシングでは新しいマッピングでインデックスが作り直されるため、k-NN プラグインの
   ない OpenSearch では失敗します。ステップ 4 の注意事項を確認してください。

15.10 から 15.11 へのアップグレード
===================================

このセクションの変更は、15.11 へのすべてのアップグレードに関係します。15.9 以前からアップグレードする場合は、続くセクションも読んでください。

.. _upgrade-1511-plugins:

プラグインも |Fess| と一緒に入れ替える
--------------------------------------

ZIP、RPM、DEB の配布物にはプラグインの JAR が含まれないため、 |Fess| をアップグレードしても ``app/WEB-INF/plugin`` の JAR は入れ替わりません。15.10 向けの ``fess-webapp-v1-api`` （ ``/api/v1`` ）、 ``fess-webapp-classic-api`` （ ``/json`` ）、 ``fess-webapp-mcp`` （ ``/mcp`` の ``search`` ツール）を残したままでも |Fess| 15.11 は起動しますが、これらの検索は ``AbstractMethodError`` で失敗します。 ``/api/v1`` と ``/json`` は ``500`` を返し、エラーは ``logs/server_0.log`` に出力されます。15.10 向けの ``fess-ds-git`` を残すと、クロールジョブは成功しますが、追加・変更されたファイルはインデックスされず（ ``NoSuchMethodError`` ）、名前を変更したファイルはインデックスから削除され、保存されるコミット ID は先に進みます。次のクロールより前にこのプラグインを入れ替えてください。15.11 向けの JAR で最初に行うクロールは、すべてのファイルをインデックスし直すため、取りこぼしたファイルもインデックスされます。15.10 向けの ``fess-storage-gcs`` を残すと、 ``endpoint`` を設定した ``gcs://`` のクロールは何もインデックスせず、 ``NoSuchMethodError`` を障害 URL に記録しますが、ジョブは正常に終了します。

アップグレード後に ``bin/fess-setup upgrade plugins`` を実行してください（Docker では ``FESS_PLUGINS`` に指定したバージョンを変更します。 :ref:`upgrade-plugin-versions` を参照）。 ``SearchRequestParams`` を継承する独自のプラグインは、ビルドし直してください。 ``bin/fess-setup check`` は、別のリリース向けにビルドされた JAR を報告します。

.. _upgrade-1511-rank-fusion-mode:

ベクトル検索を続けるには ``rank.fusion.mode`` を設定する
--------------------------------------------------------

15.11 では ``content_chunker.search.enabled`` （システムプロパティ）と ``rank.fusion.engine.enabled``
（ ``fess_config.properties`` ）が削除され、どちらも無視されます。代わりに ``fess_config.properties`` の
``rank.fusion.mode`` で設定します。デフォルトは ``keyword`` のため、
**セマンティック検索を有効にしていた環境は、このモードを設定するまでキーワード検索のみになります**。
反映には再起動が必要です。Docker の場合は ``-Dfess.config.rank.fusion.mode=hybrid`` を ``FESS_JAVA_OPTS``
に追加します。

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 15.10 の ``content_chunker.search.enabled``
     - 15.10 の ``rank.fusion.engine.enabled``
     - 15.11 の ``rank.fusion.mode``
   * - ``false`` （デフォルト）
     - 任意
     - ``keyword`` （デフォルト）
   * - ``true``
     - ``false`` （デフォルト）
     - ``hybrid`` （推奨）。順位付けを変えない場合は ``legacy``
   * - ``true``
     - ``true``
     - ``hybrid``

削除された設定が ``true`` のまま残っている場合と、非推奨の ``rank.fusion.mode=legacy`` を設定した場合は、
起動時に警告ログを出力します。値の説明は :ref:`rank-fusion-mode` を参照してください。

.. _upgrade-1511-bundled-theme-name:

同梱の検索テーマの名前は ``standard`` になる
--------------------------------------------

同梱の検索テーマの名前が ``bootstrap`` から ``standard`` に変わりました。テーマは ``app/themes/standard/`` にあり、 ``GET /api/v2/ui/config`` は ``theme.name`` として ``standard`` を、 ``theme.display_name`` と ``site_name`` として ``Fess Standard`` を返します。 ``theme.default=bootstrap`` 、仮想ホストキー ``bootstrap`` 、 ``/themes/bootstrap/`` で始まる URL は引き続き動作し、 ``standard`` テーマを選びます。 ``bootstrap`` という名前は予約されているため、この名前のテーマはアップロードもインストールもできません。インストール先に残った ``themes/bootstrap/`` ディレクトリは、 ``standard`` テーマがある間は読み込まれず、削除できます（ ``theme.yml`` が残っている場合は、 ``fess.log`` に警告が出力されます）。アップグレードの前に、次の点を確認してください。

- 同梱のテーマのファイルを直接変更していた場合や、コンテナーで独自のディレクトリやファイルを ``themes/bootstrap/`` にマウントしていた場合、その変更は使われなくなります。テーマを独自の名前でコピーするか、変更を ``themes/standard/`` に適用してください。RPM/DEB 版のアップグレードは、パッケージに含まれていたファイルを、変更の有無にかかわらず削除するため、アップグレードの前にコピーしておいてください。
- ``standard`` という名前の独自のテーマがある場合は、先にバックアップして名前を変えてください。そのディレクトリは同梱のテーマが使います。RPM/DEB 版のアップグレードは、同じ名前のファイルを上書きします。
- ``standard`` を仮想ホストキーに使っている場合、 ``theme.default`` が別のテーマを指定していても、そのホストには同梱のテーマが表示されます。このキーは、そのホストで検索・表示する内容も決めます。キーの名前を変える場合は、そのキーを指定しているクロール設定、ラベル、タグ、キーマッチ、関連コンテンツ、関連クエリーも変更し、クロールし直してください。
- ``app/themes`` が以前のリリースのファイルを保持するボリュームの場合、そこには ``standard`` テーマがないため、15.10 の ``bootstrap`` テーマが使われ続けます。15.11 の配布物の ``themes/standard/`` をボリュームにコピーしてください。
- 1 つのロードバランサーの背後で 15.10 と 15.11 のノードが動いている間、15.11 のノードから返されたページのファイルが 15.10 のノードに要求されると、15.10 のノードには ``/themes/standard/`` がないため、ページは空白のままになります。各クライアントを 1 つのノードに固定する（スティッキーセッション）か、すべてのノードをまとめてアップグレードしてください。

.. _upgrade-1511-themes:

テーマをインストールし直す
--------------------------

`fess-themes <https://github.com/codelibs/fess-themes>`__ のテーマなど、インストールしたテーマは |Fess| をアップグレードしても更新されません（配布物に含まれるのは、同梱のテーマ ``standard`` だけです）。インストールしたテーマは、それぞれ 15.11 向けのビルドをインストールし直してください（ ``bin/fess-setup install theme <名前>`` 、または「システム」→「テーマ」→「インストール」で一覧の最新のバージョン）。15.10 向けのテーマを残すと、次のようになります。

- 検索結果の折り畳みを有効にしている場合、まとめられた残りのドキュメントへのリンクが表示されません。 ``query.collapse.inner.hits.name`` が ``similar_docs`` のままの場合はリンクが表示されますが、検索は絞り込まれません（ :ref:`upgrade-1511-result-collapsing` を参照）。
- パスワードの変更が必要なセッションに対応していません。新しいパスワードの入力画面を閉じるかページを再読み込みすると、ログインしているように見えたまま検索が失敗します（ :ref:`upgrade-1511-password-change` を参照）。
- ボットチャレンジを有効にしている場合、ホーム画面からの最初の検索がエラーになります（ :doc:`../config/bot-challenge` を参照）。

.. _upgrade-1511-theme-yml:

``theme.yml`` は 1 つの項目に 1 つの値だけ
------------------------------------------

``theme.yml`` の ``author`` などの項目にリストやマッピングを指定しているテーマ、または YAML のエイリアスでリストやマッピングを再利用しているテーマは、読み込まれなくなります。 ``fess.log`` に ``Skipping malformed theme`` と出力され、読み込まれなかったテーマが既定のテーマだった場合は ``standard`` が使われます。そのような ``theme.yml`` を含む ZIP ファイルは、「テーマ」画面でインストールされません。項目を 1 つの値に直してください。リストにできるのは ``supportedLocales`` だけです。

.. _upgrade-1511-plugin-catalog:

プラグインのカタログにローカルのファイルは指定できない
------------------------------------------------------

YAML 形式のプラグインカタログ（ ``plugin.repositories`` のうち ``.yaml`` で終わるもの）では、各アーティファクトの ``url`` が ``http://`` または ``https://`` で始まる必要があります。15.10 までは、それ以外の値は |Fess| サーバー上のファイルのパスとして読み込まれました。15.11 はこのような URL を拒否しますが、プラグイン画面と ``POST /api/admin/plugin`` は成功として応答し、 ``fess.log`` に ``Failed to install`` の警告が出力されるだけです。 ``bin/fess-setup`` はこのカタログを使わないため、 ``--repository`` に ``file:`` の URL を指定する方法はこれまでどおり利用できます。

JAR ファイルを HTTP または HTTPS で公開するか、プラグインのインストール画面の「ローカル」タブの「Jarファイル」で JAR ファイルをアップロードしてください。アップロードはこれまでどおり利用できます（古いバージョンのプラグインは、インストール済みプラグインの一覧から削除してください）。

.. _upgrade-1511-crawl-protocols:

クロールは設定の種類に応じたプロトコルだけをたどる
--------------------------------------------------

15.10 までは、 ``crawler.web.protocols`` （デフォルトは ``http,https`` ）と ``crawler.file.protocols`` （デフォルトは ``file,smb,smb1,ftp`` ）は、開始URLと開始パスにだけ適用されていました。そのため、ウェブクロールは ``file:`` 、 ``smb:`` 、 ``smb1:`` 、 ``ftp:`` へのリンクやリダイレクトもたどることがありました。15.11 では、ウェブクロールは ``crawler.web.protocols`` のプロトコルだけを、ファイルクロールは ``crawler.file.protocols`` のプロトコルだけをたどります（いずれも、プラグインが追加するプロトコルを含みます）。それ以外のプロトコルのリンクはスキップされ、DEBUG レベルのログにだけ記録されます。データストアクロールは影響を受けません。次の点を確認してください。

- Web サイトのリンクを経由してファイルをインデックスしていた場合は、そのファイルを対象とするファイルクロール設定を作成してください。
- ``crawler.web.protocols`` にプロトコルを追加すると、ウェブクロール設定の開始URLにもそのプロトコルを指定できるようになります。
- ``crawler.file.protocols`` から ``file`` を削除している場合、ローカルのパス（ ``file:`` のURLとしてクロールされます）はスキップされます。

.. _upgrade-1511-playwright-auth:

Playwright クローラはウェブ認証の資格情報を指定したサーバーだけに送る
---------------------------------------------------------------------

15.10 までの Playwright クローラは、最初の BASIC・DIGEST・NTLM のウェブ認証のユーザー名とパスワードを、
要求してきたすべてのサーバーに送っていました。15.11 の ``fess-crawler-playwright`` プラグインでは、
各ウェブ認証はホスト名とポートで指定したサーバーにだけ送られ、登録したすべてのウェブ認証が使われます。
別のホストやポートにもログインする必要がある場合は、そのウェブ認証を追加してください。
詳しくは :doc:`../admin/webauth-guide` を参照してください。

.. _upgrade-1511-ftps:

FTPS はサーバー証明書を検証し、データを TLS で転送する
------------------------------------------------------

対象は ``client.isImplicit`` を指定した ``ftp://`` パスのファイルクロールです。通常の FTP は変わりません。
15.10 までは、既定では証明書の有効期間だけを確認し、一覧とファイルは
暗号化せずに転送していました。15.11 は JVM のトラストストアで証明書チェーンを検証し、証明書がパスのホスト名を
含むことを要求し、データ接続を保護します（ ``PROT P`` ）。自己署名証明書のようにこの検証を通らないサーバーや、
データ接続で TLS セッションの再利用を必須にするサーバーは、設定を変えないとクロールできなくなります。
:doc:`../admin/fileconfig-guide` の「設定パラメーター」を参照してください。

.. _upgrade-1511-playwright-headers:

Playwright クローラはリクエストヘッダーをクロール対象のサイトだけに送る
-----------------------------------------------------------------------

Chromium（既定）と 15.11 の ``fess-crawler-playwright`` プラグインでは、ウェブクロールのリクエストヘッダー
（ :doc:`../admin/reqheader-guide` ）は、スキーム・ホスト・ポートがクロール中の URL と同じリクエストにだけ付きます。
ポート 80 の ``http`` の URL では、同じホストのポート 443 の ``https`` にも付きます。15.10 までは、別のサーバーの
画像、スクリプト、フレームを含むすべてのリクエストにブラウザーが付けていました。

- サブドメインを含め、別のホストへのリダイレクトには付きません。 ``example.com`` が ``www.example.com`` に
  リダイレクトする場合は、 ``www`` の URL をクロールしてください。
- クロール対象のサイト外のリダイレクト先の robots.txt はヘッダーなしで取得します。そこで 401 または 403 が
  返ると、そのオリジンのすべての URL がクロールの終わりまで許可されます。
- ページが開くウィンドウと WebSocket 接続には付きません。ヘッダーを設定している間、サービスワーカーは使われません。

クローラ自身が取得する URL には、ホストにかかわらず引き続き付きます。Firefox と WebKit はこれまでどおりすべての
リクエストに付けて送り、警告をログに出力するようになりました。

.. _upgrade-1511-crawl-limits:

大きなファイルと zip 爆弾の疑いがある文書もインデックスする
-----------------------------------------------------------

15.10 は、最大コンテンツ長を超えるファイルやページと、Tika の抽出処理が zip 爆弾と判定した文書を、障害 URL に記録してインデックスしませんでした。15.11 は、これらをそれぞれの権限を付けてインデックスします。上限を超えるファイルやページは本文なしでインデックスするため、名前で検索できます。zip 爆弾の疑いがある文書は、テキストの先頭 1,000,000 文字を本文としてインデックスします（その範囲にテキストがない場合は本文なし）。クローラーのログには警告（前者は ``The content is over the maximum length`` 、後者は ``The extracted text is truncated because of a suspected zip bomb`` 、テキストを残さない場合は ``Could not extract a text`` ）を出力します。上限を超えるサイトマップは、引き続き失敗になります。サイズの上限の変更は、データストアクロールには影響しません。次に述べる厳しくなった zip 爆弾の判定はデータストアクロールにも適用され、データストアクロールも同じようにテキストの先頭部分を残します。 ``crawler.ignore.zip.bomb.exception=false`` または ``crawler.ignore.content.exception=false`` の場合、zip 爆弾と判定された文書は、プラグインが抽出の失敗を扱うのと同じように扱われます。

- Web クロールとファイルクロールで以前のように障害 URL として記録するには、 ``fess_config.properties`` で ``crawler.ignore.max.content.length.exception=false`` または ``crawler.ignore.zip.bomb.exception=false`` を設定してください。
- zip 爆弾の判定は厳しくなりました。15.10 は、10,000,000 文字を超えるテキストがファイルのサイズの 100 倍も超える場合にだけ zip 爆弾と判定しましたが、15.11 は 2 倍を超えるとそう判定するため、大きな通常のアーカイブや Office 文書がテキストの先頭部分だけでインデックスされることがあります。15.10 と同じようにテキスト全体を取り込むには、 ``crawler.document.tika.max.compression.ratio=100`` を設定してください（クローラーのヒープがより多く必要です）。
- これらの上限は ``fess_config.properties`` で設定できるようになりました（ :doc:`../config/crawler-basic` を参照）。 ``app/WEB-INF/classes`` の ``crawler/contentlength.xml`` 、 ``crawler_opensearch+dataService.xml`` 、 ``crawler/extractor+tikaExtractor.xml`` に独自のコピーを置いている場合は、15.11 のファイルを使い、これらのキーで値を設定してください。15.10 向けに作ったコピーは、これらのキーを読み込みません。
- 全般画面の「障害数のしきい値」に達した URL は、引き続きスキップされます。該当するファイルを再びクロールするには、その障害 URL を削除してください。
- インデックス済みの文書は、ファイルが変更されるまで再度読み込まれません。上限を変更したあとは、全般画面の「最終更新日時の確認」を無効にして一度クロールしてください。

.. _upgrade-1511-password-change:

初期パスワードのままのログインはパスワードの変更しかできない
------------------------------------------------------------

15.10 までは、 ``password.invalid.admin.passwords`` に含まれるパスワード（既定では ``admin`` ユーザーの ``admin`` ）でログインすると、パスワードの変更を求められるものの、ログインはすでに成立しており、変更しなくても管理画面や ``/api/v2`` を使えました。15.11 では、ログイン画面または ``POST /api/v2/auth/login`` で、ローカルユーザーがそのようなパスワードを使って開いたセッションは、パスワードを変更するまで変更しかできません。管理画面などの画面はパスワードの変更画面に移動し、 ``/api/v2`` は ``403 password_change_required`` を返します（使えるエンドポイントは :ref:`api-password-change-required` を参照）。プラグインが提供する Web API（ ``/api/v1`` 、 ``/json`` 、 ``/suggest`` 、 ``/mcp`` など）も、このようなセッションには ``403 password_change_required`` を返します。Admin API の呼び出しなど、アクセストークンだけを使うセッションのないリクエストは影響を受けません。LDAP や SSO のユーザーは対象外です。 ``password.invalid.admin.passwords`` を空にすると、この確認は無効になります。

初期パスワードでログインしたセッションを使うスクリプトは、先にパスワードを変更してください。新規に構築する場合は、 ``admin`` ユーザーが作成される初回起動の前に、 ``bin/fess-setup init`` を実行するか ``index.user.initial_password`` （環境変数 ``FESS_CONFIG_INDEX_USER_INITIAL_PASSWORD`` でも指定できます）を設定する方法もあります。

``admin`` ユーザーのパスワードが一覧に含まれたままの場合、 |Fess| は起動時に ``fess.log`` へ警告を出力します。 ``admin`` でログインして新しいパスワードを設定するか、別の管理者アカウントで「ユーザー」画面から変更してください。

アップグレードの前に開いたログインセッションは、そのようなパスワードで開いたものでも制限されません。15.10 と 15.11 のノードが混在している間は、15.10 のノードはこの制限をかけず、15.10 のノードが保存したセッションは制限されなくなります。該当するアカウントのパスワードは、アップグレード後に変更してください。

.. _upgrade-1511-classic-login:

classic API プラグインが login.required に従う
----------------------------------------------

``login.required`` が有効な間、classic API プラグイン（ ``fess-webapp-classic-api`` ）の ``/json`` と ``/suggest`` は、 ``/api/v1`` や ``/api/v2`` と同じように、ログインしていない呼び出しに ``401`` を返します（ping はこれまでどおり応答します）。検索、スクロール、ラベル、人気ワード、サジェストは、有効なアクセストークンがあれば利用できます。お気に入りはログインしたユーザーだけが使えます。この動作にするには、プラグインを 15.11 のバージョンに更新してください。

.. _upgrade-1511-result-collapsing:

検索結果の折り畳み：ホストの追加と名前の変更
----------------------------------------------------

全般画面の「重複結果の折り畳み」（ ``result.collapsed`` ）は、オン/オフから、 ``none`` 、 ``minhash`` （類似コンテンツ。以前の「オン」）、 ``host`` の 3 つから選ぶ設定になりました。保存されている ``true`` と ``on`` は ``minhash`` 、 ``false`` は ``none`` として扱われるため、変更は不要です。 ``host`` はプラグインを必要としないため、 ``search_engine.type`` が ``vanilla`` または ``aws`` でも選べます（ ``minhash`` は使えません）。 ``host`` では、 ``record_count`` 、ページ数、検索ログのヒット数は、ドキュメントではなくホストの数になります。管理 API（ ``/api/admin/general`` の ``result_collapsed`` ）は、 ``true`` / ``false`` ではなく種類の名前を返します（指定はどちらも受け付けます）。

独自のクライアントやテーマがある場合は、次の名前を変更してください。古い名前は読み取られません。同梱のテーマは新しい名前を使います。

.. list-table::
   :header-rows: 1

   * - 15.10 まで
     - 15.11
   * - 応答の ``similar_docs_count``
     - ``collapsed_docs_count``
   * - 応答の ``similar_docs_hash``
     - ``collapsed_docs_group``
   * - 検索パラメーター ``sdh``
     - ``collapse_group``

応答のキーの接頭辞である ``query.collapse.inner.hits.name`` の既定値は、 ``similar_docs`` から ``collapsed_docs`` に変わりました。 ``fess_config.properties`` に設定した値はそのまま使われ、キーもその接頭辞のままになります。同梱のテーマは ``collapsed_docs_*`` だけを読むため、 ``query.collapse.inner.hits.name=similar_docs`` が残っている場合は ``collapsed_docs`` に変更してください。

15.11 で折り畳みの設定を変更すると、値は ``minhash`` などの種類の名前で保存されます。15.10 はこれらの名前をオフとして読むため、15.10 に戻すと折り畳みは無効になります。

.. _upgrade-1511-long-address:

長すぎる検索の URL には 414 で応答する
--------------------------------------

15.11 に同梱の Tomcat では、 ``tomcat.maxHttpHeaderSize`` （デフォルト 8 KB）より長いリクエスト行に ``414 URI Too Long`` で応答します。15.10 では ``400 Bad Request`` でした。 ``400`` を前提にした監視やクライアントは修正してください。長すぎるリクエストヘッダーには、これまでどおり ``400`` で応答します。

.. _upgrade-1511-carried-over-config:

15.10 から引き継いだ設定
------------------------

15.10 から引き継いだ ``fess_config.properties`` （ZIP の手順でコピーしたファイル、または RPM/DEB のアップグレードで残る、変更済みの ``/etc/fess/fess_config.properties`` ）には、15.11 で追加された次のキーがありません。

- ``api.summary.rate.limit.per.user.per.minute`` 、 ``api.summary.stream.keepalive.interval.ms``
- ``api.suggest.max.languages`` 、 ``api.suggest.max.terms``
- ``crawler.data.max.bytes`` 、 ``crawler.document.max.content.length`` 、 ``crawler.document.max.content.length.mimetypes`` 、 ``crawler.document.tika.max.compression.ratio`` 、 ``crawler.document.tika.max.text.bytes`` 、 ``crawler.document.tika.max.uncompression.size`` 、 ``crawler.ignore.max.content.length.exception`` 、 ``crawler.ignore.zip.bomb.exception`` （ :ref:`upgrade-1511-crawl-limits` を参照）
- ``bot.challenge.enabled`` 、 ``bot.challenge.exempt.ips`` 、 ``bot.challenge.exempt.user.agents`` 、 ``bot.challenge.paths`` 、 ``bot.challenge.pow.difficulty.bits`` 、 ``bot.challenge.secret`` 、 ``bot.challenge.ttl.seconds`` （ :doc:`../config/bot-challenge` を参照）
- ``rag.summary.cache.max.entries`` 、 ``rag.summary.cache.ttl.seconds`` 、 ``rag.summary.circuit.breaker.seconds`` 、 ``rag.summary.context.max.chars`` 、 ``rag.summary.context.max.documents`` 、 ``rag.summary.enabled`` 、 ``rag.summary.log.enabled`` 、 ``rag.summary.max.tokens`` 、 ``rag.summary.rate.limit.notice.enabled`` （ :ref:`rag-summary` を参照）
- ``theme.api.login.rate.limit.idle.window.seconds`` 、 ``theme.api.login.rate.limit.sweep.interval.seconds``
- ``rank.fusion.mode`` （ :ref:`upgrade-1511-rank-fusion-mode` を参照）
- ``rate.limit.ipv6.prefix.length``
- ``search_engine.http.connection_timeout`` 、 ``search_engine.http.socket_timeout``
- ``thumbnail.html.image.max.pixels`` （ :doc:`../config/crawler-thumbnail` を参照）

15.11 は各キーについて同梱の値を使い、そのキーを最初に読み込むときに、キーごとに 1 回、警告を出力します。警告の出力先は、そのキーを読み込むプロセスのログです。Web アプリケーションは ``fess.log`` 、クロールは ``fess-crawler.log`` などです。動作に問題はありません。警告を止めるには、15.11 のファイルからキーを追加してください。

また、 ``query.collapse.inner.hits.name`` は同梱の値が変わりました。引き継いだファイルは ``similar_docs`` のままになるため、 ``collapsed_docs`` に変更してください（ :ref:`upgrade-1511-result-collapsing` を参照）。

``index.export.exclude.fields`` も同梱の値が変わりました。引き継いだファイルでは、Index Export ジョブが書き出すファイルにチャンクのベクトルが含まれるため、値に ``content_chunk_vector`` を追加してください。

``app.encrypt.property.pattern`` も同梱の値が変わりました。先頭に ``(?i)`` が付き、パラメーター名を大文字小文字の区別なく照合します。引き継いだファイルは古い値のままになるため、 ``client.proxyPassword`` や ``client.secretKey`` のようなパラメーターは暗号化されずに保存されます。 ``app.encrypt.property.pattern=(?i).*password|.*passphrase|.*key|.*token|.*secret`` を設定して |Fess| を再起動し、15.10 で保存した値を暗号化するために、該当するパラメーターを持つクロール設定や認証設定を再度保存してください。

.. _upgrade-1511-ai-summary:

AI要約（Experimental）
----------------------

AI要約は 15.11 の新しい Experimental の機能で、既定では無効です。 ``POST /api/v2/search/summary`` が検索の上位ヒットの短い要約を返します。要約を画面に表示できるのは、それに対応したテーマだけです。同梱の ``standard`` テーマは対応しておらず、 `fess-themes <https://github.com/codelibs/fess-themes>`__ リポジトリの ``helpdesk`` テーマ（15.11.6 以降）は対応しています。利用するには ``rag.summary.enabled=true`` と LLM プラグイン（ ``rag.llm.name`` ）が必要です。 ``rag.chat.enabled`` は不要です。無効の間、このエンドポイントは ``400`` の ``invalid_request`` を返し、 ``GET /api/v2/ui/config`` の ``features.ai_summary_enabled`` は ``false`` になります。有効にすると、起動時に ``fess.log`` へ警告を出力します。詳細は :ref:`rag-summary` と :doc:`../api/api-summary` を参照してください。

AI要約は AI検索モード（チャット）とは別の機能です。LLM の呼び出しには LLM プラグインの ``searchsummary`` プロンプトタイプの設定（ ``rag.llm.<name>.searchsummary.*`` ）が使われ、チャットの ``summary`` プロンプトタイプは使われません。そのため、 ``searchsummary`` の既定値を持つ 15.11 の LLM プラグインを使ってください。 ``rag.chat.permissions`` と ``rag.chat.labels`` は適用されません。利用状況は ``rag.summary.log.enabled=false`` にしない限り記録され、検索ログ画面の「AI要約」タブに表示されます。

AI要約がレート制限された場合（LLM によるもの、または ``api.summary.rate.limit.per.user.per.minute`` によるもの）、 ``GET /api/v2/ui/config`` の ``features.ai_summary_rate_limit_notice`` は、テーマに対して、要約を隠すだけでなく、要約が利用できないことを表示するよう求めます。 ``helpdesk`` テーマは表示します。表示せず隠したままにするには ``rag.summary.rate.limit.notice.enabled=false`` にしてください。 :doc:`../api/api-uiconfig` を参照してください。

.. _upgrade-1511-deny-labels:

``(deny)`` でラベルとタグが非表示になる
---------------------------------------

15.10 までは、ラベルの一覧とユーザータグは、権限の ``(deny)`` を無視していました。15.11 では、拒否されたユーザー、グループ、ロールにはそのラベルが表示されず、ほかのユーザーが所有するタグも表示されません（所有者には表示されます）。共有のロール（既定では ``{role}guest`` ）を拒否すると、タグは所有者以外の全員に表示されなくなります。ディレクトリのユーザーのグループが解決されない間は、 ``(deny)`` を 1 つでも含むラベルとタグは表示されません。表示したいラベルやタグは、権限から ``(deny)`` の指定を外してください。

.. _upgrade-1511-chat-errors:

チャット API の LLM エラーのステータス
--------------------------------------

``POST /api/v2/chat`` は、LLM の失敗に専用のステータスを返すようになりました。15.10 までは、これらはすべて ``500`` の ``internal_error`` でした。15.11 では、LLM がレート制限中、接続できない、応答が遅すぎる、認証情報が拒否された、モデルがない、または利用できない場合は ``503`` の ``service_unavailable`` を返し、 ``error.details.error_code`` に LLM のエラーコードが入ります。失敗を ``500`` だけで扱っていたクライアントは、 ``503`` も扱ってください。 :doc:`../api/api-chat` を参照してください。

.. _upgrade-1511-too-long-search-parameters:

長すぎる ``collapse_group`` と ``track_total_hits`` は不正なリクエストになる
----------------------------------------------------------------------------

``GET /api/v2/search`` は、 ``api.param.max.length`` を超える ``collapse_group`` と、100 文字を超える ``track_total_hits`` に ``400`` の ``invalid_request`` を返します。 :doc:`../api/api-search` を参照してください。

.. _upgrade-1511-badword-length:

除外ワードは 120 文字まで
-------------------------

除外ワードの画面と管理 API は、これより長い語を受け付けません。CSV アップロードでは、その語を読み飛ばして警告を出力します。

15.9 から 15.11 へのアップグレード
==================================

このセクションの変更は、15.9 以前から 15.11 へアップグレードする場合に関係します。15.8 以前からアップグレードする場合は、続く「15.8 から 15.11 へのアップグレード」も読んでください。

.. _upgrade-1510-client-ip:

ログに記録されるクライアントの IP アドレス
------------------------------------------

15.9 までは、監査ログの ``ip`` と検索ログの ``clientIp`` には、リクエストの ``X-Forwarded-For`` ヘッダーの値が、送信元にかかわらずそのまま記録されていました。複数のアドレスがあれば全体が記録され、クライアントが任意の値を送ることもできました。
15.11 は、回数制限（ :doc:`../config/rate-limiting` ）と同じ規則でアドレスを決めます。リクエストの送信元が ``rate.limit.trusted.proxies`` （既定値は ``127.0.0.1,::1`` ）に含まれる場合だけ ``X-Forwarded-For`` （複数の行に分かれていればすべての行）と ``X-Real-IP`` を使い、 ``X-Forwarded-For`` は右端から読んで、信頼するプロキシではない最初のアドレスを記録します。含まれない場合は送信元のアドレスを記録します。この規則は ``rate.limit.enabled`` が ``false`` でも適用されます。

``rate.limit.trusted.proxies`` に含まれないリバースプロキシの背後では、すべてのリクエストがプロキシのアドレスで記録されます。元のクライアントのアドレスを記録するには、プロキシのアドレスを ``rate.limit.trusted.proxies`` に追加してください。

``rate.limit.trusted.proxies`` に含まれないアドレスから届いたリクエストが ``X-Forwarded-For`` または ``X-Real-IP`` を持っている場合、15.11 は、送信元のアドレスと ``rate.limit.trusted.proxies`` を示す警告を ``fess.log`` へ出力します。警告はリクエストごとではなく起動後に 1 回だけ出力されるため、示されるのは最初に見つかったアドレスだけで、ヘッダーの値は含まれません。ヘッダーは従来どおり無視されるので、ログ以外の動作は変わりません。ログインフォームも同じ制限を使うため（下の「ログインフォームの回数制限」を参照）、このようなプロキシの背後にあるすべてのクライアントは 1 つのアドレスとして数えられ、ログインの失敗が制限に達すると、そのすべてのクライアントのログインが拒否されます。この警告が出た場合は、プロキシのアドレスを ``rate.limit.trusted.proxies`` に追加してください。

.. _upgrade-1510-cipher-key:

``app.cipher.key`` の検査
-------------------------

``app.cipher.key`` が空の場合、15.11 は起動を中止します。キー名 ``app.cipher.key`` を含むエラーが ``fess.log`` に出力されます。16、24、32 文字のキーを設定するか、初回起動の前に ``bin/fess-setup init`` を実行してください。
``fess_config.properties`` に同梱の値（ ``___change__me___`` ）のままの場合は、起動を続け、起動時に ``fess.log`` へ警告を出力します。クローラーなどのジョブのプロセスは出力しません。
この鍵は、クロール設定やデータストア設定に保存されるパスワードなどの暗号化に使われ、同梱の値は公開されています。|Fess| は鍵を自動では変更しません。変更すると、以前の鍵で暗号化された値は復号できなくなるため、運用を始める前に設定してください。

鍵の長さが正しくない場合も、15.11 は起動を中止します。 ``app.cipher.algorithm`` が ``aes`` （同梱の値。 ``blowfish`` 、 ``des`` 、 ``rsa`` 以外の値も AES になります）の場合、鍵は 16、24、32 バイトのいずれかでなければなりません。エラーには ``app.cipher.key`` と鍵の長さ（バイト数）が示されます。15.9 まではこのような鍵でも起動し、暗号化や復号が ``Invalid AES key length`` などのエラーで失敗していました。この理由で起動しない場合は、次のようにしてください。

- 有効な長さの鍵から変更していた場合は、その鍵に戻してください。 ``{cipher}`` で始まる保存済みの値が読めるようになります。
- 該当する鍵がない（紛失した、または有効な長さの鍵で動かしたことがない）場合は、16、24、32 文字の ASCII 文字の新しい鍵を設定し、暗号化される値を入力し直してください（ :ref:`upgrade-159-carried-over-config` の ``app.cipher.key`` の説明を参照）。
- 以前の値を切り詰めたり、文字を足したりしないでください。別の鍵になり、以前の鍵で保存した値は読めません。

.. _upgrade-1510-carried-over-config:

15.9 から引き継いだ設定ファイル
-------------------------------

ステップ 3 の ZIP 版の手順では、旧バージョンの ``fess_config.properties`` をコピーします。RPM/DEB 版のアップグレードでは、変更を加えた ``/etc/fess/fess_config.properties`` がそのまま残ります。いずれの場合も 15.11 は 15.9 の値のまま動作し、15.11 で同梱の値が変わったキーも例外ではありません。15.9.0 と 15.11 で値が異なる ``fess_config.properties`` のキーは次のとおりです。

.. list-table::
   :header-rows: 1

   * - キー
     - 15.9.0
     - 15.11
     - 15.9 の値が残った場合の影響
   * - ``crawler.failure.url.status.codes``
     - ``404,403,410,401``
     - ``404,403,410,401,5xx``
     - HTTP 500 などの 5xx のステータスを返したページが障害 URL として記録されません（下記の「障害 URL: HTTP 5xx と zip 爆弾の疑い」を参照）。 ``5xx`` を追加してください。15.8.0 のファイルでは ``404,403,410`` です。
   * - ``crawler.metadata.content.excludes``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,X-FESS.*``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length``
     - なし。15.11 は、一覧に含まれているかどうかにかかわらず、 ``tk:`` ・ ``X-TIKA:`` ・ ``zip:`` で始まる名前を取り除き、 ``Content-Length`` をコンテンツに追加しません（下記の「メタデータ名」と「 ``Content-Length`` がコンテンツに追加されなくなった」を参照）。
   * - ``crawler.document.html.pruned.tags``
     - ``noscript,script,style,header,footer,aside,nav,a[rel=nofollow]``
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
     - 15.11 の値では、HTML ページの ``<template>`` 要素の内容がインデックスされる本文に含まれなくなります。15.9 の値が残った場合は、これまでどおりインデックスされます。新しい動作にするには ``template`` を追加してください。すでにインデックスされた文書は、再クロールしたときにだけ変わります。
   * - ``query.collapse.inner.hits.name``
     - ``similar_docs``
     - ``collapsed_docs``
     - 応答のキーが ``similar_docs_*`` のままになります。同梱のテーマは ``collapsed_docs_*`` だけを読むため、まとめた件数が表示されません。 ``collapsed_docs`` に変更してください。
   * - ``online.help.name.sereq``
     - ``sereq``
     - ``esreq``
     - 「OpenSearchへのリクエスト」画面（ ``/admin/sereq/`` ）のヘルプアイコンが、存在しない ``sereq-guide.html`` を開きます。この画面のガイドの名前である ``esreq`` にしてください。
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*passphrase|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - ``client.proxyPassword`` や ``client.secretKey`` のようなパラメーターが暗号化されずに保存されます。15.11 の値を設定し、そのパラメーターを持つ設定を再度保存してください。
   * - ``index.export.exclude.fields``
     - ``cache,tag``
     - ``cache,tag,content_chunk_vector``
     - Index Export ジョブが書き出すファイルに、チャンクのベクトル（ ``content_chunk_vector`` ）が含まれます。値に ``content_chunk_vector`` を追加してください。

``fess_config.properties`` には、15.9 より後に次のキーも追加されています。15.10 で追加されたキーは ``api.search.similar`` 、 ``api.search.similar.rate.limit.per.minute`` 、 ``authentication.local.username.policy`` 、 ``crawler.document.ocr.pdf.max.size`` 、 ``crawler.metadata.content.image.includes`` 、 ``crawler.progress.interval`` 、 ``job.stop.processes.on.shutdown`` 、 ``passkey.enabled`` 、 ``passkey.origins`` 、 ``passkey.rp.id`` 、 ``passkey.rp.name`` 、 ``password.changed.check.interval`` 、 ``query.boost.fuzzy.cjk.enabled`` 、 ``query.boost.fuzzy.digit.enabled`` 、 ``search.result.link.schemes`` 、 ``thumbnail.fetch.other.host.enabled`` です。15.11 で追加されたキーは :ref:`upgrade-1511-carried-over-config` に記載しています。15.9 から引き継いだファイルにはこれらがないため、15.11 は各キーについて同梱の値を使い、そのキーを最初に読み込むときに、キーごとに 1 回、警告を出力します。警告の出力先は、そのキーを読み込むプロセスのログです。Web アプリケーションは ``fess.log`` 、クロールは ``fess-crawler.log`` などです。設定で使われないキー（たとえばパスキーが無効のときの ``passkey.rp.id`` 、 ``passkey.origins`` 、 ``passkey.rp.name`` ）は警告を出力しません。動作に問題はありません。警告を止めるには、15.11 のファイルからキーを追加してください。

.. _upgrade-1510-failure-url:

障害 URL: HTTP 5xx と zip 爆弾の疑い
------------------------------------

15.9 までは、 ``crawler.failure.url.status.codes`` の既定値が ``404,403,410,401`` だったため、HTTP 500 を返したページはインデックスされず、障害 URL にも記録されませんでした。15.10 は 500 から 599 までのすべてのステータスを表す ``5xx`` を追加したため、そのような URL は「システム情報」→「障害URL」に表示されます（ :doc:`../admin/failureurl-guide` と :doc:`../config/crawler-advanced` を参照）。503 は、クローラーが再試行をあきらめた後に記録されます。

15.9 から引き継いだ ``fess_config.properties`` には古い一覧が残っており、HTTP 500 を返すページは引き続き記録されません。一覧に ``5xx`` を追加するか、15.11 のファイルと比較して、 |Fess| を再起動してください。自分で設定した一覧はアップグレードで変更されないため、これらのページを記録したい場合は、その一覧にも ``5xx`` を追加してください。15.9 以前は一覧の各項目を数値として読み、 ``5xx`` を読めないため、ロールバックする前に取り除いてください（ :ref:`ロールバック手順 <upgrade-1510-rollback-5xx>` の警告を参照）。

15.10 では、Tika の抽出処理が zip 爆弾の疑いで拒否した文書も、障害 URL に記録してインデックスしないようにしました。15.11 ではそうではありません。既定の設定では、このような文書はテキストの先頭 1,000,000 文字を本文としてインデックスされ（その範囲にテキストがない場合は本文なし）、障害 URL には記録されず、クローラーのログに警告が出力されます。 ``crawler.ignore.zip.bomb.exception=false`` または ``crawler.ignore.content.exception=false`` の場合は、障害 URL として記録され、インデックスされません。抽出したテキストが ``crawler.document.tika.max.uncompression.size`` （10,000,000 文字）を超え、かつファイルのバイト数の ``crawler.document.tika.max.compression.ratio`` （2）倍を超える文書が zip 爆弾の疑いと判定されます。この 2 つの上限は ``crawler/extractor+tikaExtractor.xml`` のプロパティではなく、 ``fess_config.properties`` のキーになりました。 :ref:`upgrade-1511-crawl-limits` を参照してください。

.. _upgrade-1510-robots-txt:

robots.txt の Request-rate と Visit-time
----------------------------------------

15.9 までは、robots.txt の ``Request-rate`` 行と ``Visit-time`` 行は無視されていました。15.11 は、robots.txt の処理が有効なとき（ ``crawler.ignore.robots.txt`` が既定の ``false`` のとき）に、これらを尊重します。 ``Request-rate`` を宣言しているサイトにはペース配分が働くようになり、 |Fess| はそのレートが示す間隔（最大 60 秒）だけ、そのオリジンの次の URL まで待つため、そのサイトのクロールに時間がかかることがあります。 ``Visit-time`` を宣言しているサイトは、その時刻帯（UTC）の中でだけクロールされます。時刻帯の外でキューから取り出したそのオリジンの URL はスキップされ、同じクロール中に再試行されず、障害 URL としても記録されません。時刻帯の中で一度も実行されないクロールジョブは、そのサイトの文書を更新しません。既定の「以前のドキュメントを削除」設定（ ``day.for.cleanup`` 、3 日）では、その文書に最後に到達したクロールから約 3 日で期限切れになります。クロールジョブは時刻帯の中で実行されるようにスケジュールしてください。 ``Request-rate`` または ``Visit-time`` だけを無効にする設定はなく、 ``crawler.ignore.robots.txt=true`` は robots.txt の処理全体を無効にします。詳細は :doc:`../config/rate-limiting` を参照してください。

.. _upgrade-1510-removed-pages-robots:

削除されたページと robots ディレクティブ
----------------------------------------

- 再クロールで ``410 Gone`` を返すページは、 ``404`` を返すページと同じく索引から削除されます。15.9 までは、その文書は期限切れ（「以前のドキュメントを削除」）まで索引に残り、URL は障害 URL に記録されていました。
- 最終更新日時がない文書（サイトが ``Last-Modified`` ヘッダーを送らない）は、再クロールでそのページが ``404`` または ``410`` を返すと索引から削除されます。15.9 までは、このような文書は期限切れまで検索できる状態のままでした。HEAD リクエストで判断できない場合（サーバーが HEAD に ``405`` を返す場合など）も、同じように扱われるようになりました。
- 文書を削除した ``404`` や ``410`` は、障害 URL に記録されません。索引に文書がない URL の ``404`` や ``410`` は、引き続き記録されます。

これら 3 つの変更は、「最終更新日時の確認」が有効な間（既定で有効。 :doc:`../admin/general-guide` を参照）、HTTP/HTTPS の URL に適用されます。

- PDF や Office ファイルなど HTML 以外の文書は、 ``X-Robots-Tag`` レスポンスヘッダーに ``noindex`` または ``none`` があると索引されません。15.9 までは HTML のページだけを確認していました。以前に索引された文書はクロールでは削除されないため、検索リスト（管理画面）で削除してください。
- robots メタタグと ``X-Robots-Tag`` ヘッダーの値は、ディレクティブごとに読み取られます。15.9 までは値の中から ``none`` 、 ``noindex`` 、 ``nofollow`` を文字列として探していたため、 ``max-image-preview:none`` を指定したページは索引されずリンクもたどられず、 ``googlebot: noindex`` のような別のクローラー向けの規則も |Fess| に適用されていました。15.11 では、どちらも無視されます。

``crawler.ignore.robots.tags=true`` 、またはクロール設定の「設定パラメーター」の ``config.ignore.robots.tags=true`` は、HTML と同じく、これら 2 つの robots の変更も無効にします。値の読み取り方は :doc:`../config/crawler-basic` を参照してください。

.. _upgrade-1510-user-agent:

全般画面が保存したユーザーエージェント
--------------------------------------

クローラーの既定のユーザーエージェントには |Fess| のバージョンが含まれます（ ``Mozilla/5.0 (compatible; Fess/<version>; +http://fess.codelibs.org/bot.html)`` ）。15.8 または 15.9 で管理画面の「システム」→「全般」を保存した場合、「ユーザーエージェント」欄に表示されていた文字列が ``crawling.user.agent`` として ``system.properties`` に保存されており、保存された値が既定値より優先されます。そのため、アップグレード後もクローラーは 15.11 ではなく、保存時のバージョンを名乗り続けます。

新しい既定値を使うには、 ``system.properties`` （ZIP 版は ``app/WEB-INF/conf/`` 、RPM/DEB 版は ``/etc/fess/`` ）から ``crawling.user.agent`` の行を削除するか、全般画面の「ユーザーエージェント」欄を空にして保存してください（空欄にするとキーが削除されます）。欄を空にせずに画面を保存すると、古い値が再び書き込まれます。この手順は、 ``system.properties`` を 15.11 に引き継ぐすべての場合（ZIP 版、RPM/DEB 版、ファイルを保持している Docker 版）に当てはまります。

.. _upgrade-1510-link-schemes:

検索結果のリンクのスキーム
--------------------------

15.11 は、検索結果のリンクと ``/go/`` のリダイレクトに使えるスキームを、 ``fess_config.properties`` の ``search.result.link.schemes`` で決めます。既定値は、15.9 までの同梱の検索画面（テーマ ``bootstrap`` ）が固定で許可していたスキームと同じです。

::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

一覧にないスキームの URL を持つ検索結果は、リンクになりません。 ``/go/`` は、「表示」のパスマッピングを適用した後の URL のスキームが一覧にない文書に、 ``404`` を返します（ ``fess.log`` には警告が出力されます）。15.9 までは、「表示」のパスマッピングで URL を独自のスキーム（ ``hammerspoon://`` など）に書き換えても、 ``/go/`` はそのスキームにリダイレクトしていました。独自のスキームを使っている場合は、コロンを付けずにそのスキームを ``search.result.link.schemes`` に追加してください。 ``javascript`` 、 ``data`` 、 ``vbscript`` は追加しないでください。値を空にすると、どのスキームも許可されません。書式と動作の詳細は :ref:`search-result-link-schemes` を参照してください。

.. _upgrade-1510-session-index:

セッション用のインデックス ``fess_config.session``
--------------------------------------------------

15.10 は、HTTP セッションを検索エンジンに保存し、複数の |Fess| ノードで共有できるようにする機能を追加しました。既定では無効で、ノードの環境変数 ``FESS_SESSION_STORE`` が ``opensearch`` のときだけ有効になります。設定しない場合は、これまでどおり各ノードがメモリ上にセッションを保持します（ :doc:`../config/session-store` を参照）。

この機能が無効でも、 |Fess| は起動時にインデックス ``fess_config.session`` がなければ作成します。15.11 はこのインデックスを ``fess_config`` エイリアスに含めずに作成するため、エイリアスは 15.9 と同じ 26 インデックスです。ただし、15.10 が作成したインデックスはエイリアスに含まれたままで、その場合は 27 インデックスです。いずれの場合もこのインデックスはバックアップのエクスポートから除外されるため、セッションを保存していても ``fess_config.bulk`` にセッションのレコードは含まれません。

.. _upgrade-1510-passkey:

パスキーのインデックス ``fess_user.passkey``
--------------------------------------------

15.10 は、ローカルユーザーがパスキー（WebAuthn）でログインする機能を追加しました。既定では無効で、設定は :doc:`../config/security-passkey` を参照してください。

機能が無効でも、 |Fess| は起動時に新しいインデックス ``fess_user.passkey`` を作成します。ユーザーの削除、作成、名前の変更と、管理画面のユーザーの詳細が、このインデックスを使うためです。|Fess| にインデックスの作成を許可していない環境では、アップグレードの前に、 ``fess_indices/fess_user.passkey.json`` と ``fess_indices/fess_user.passkey/passkey.json`` から、 ``fess_user.passkey`` を作成してください（接頭辞は ``index.user.index`` で、既定値は ``fess_user`` です）。このインデックスは ``fess_user`` のエイリアスに含まれないため、 ``fess_user.bulk`` のバックアップにパスキーは含まれません。バックアップから復元した後は、利用者がパスキーを登録し直します。

.. _upgrade-1510-libraries:

管理画面とテーマのライブラリ
----------------------------

15.11 の管理画面は、Bootstrap、AdminLTE、jQuery、Popper、moment.js、日付・時刻のピッカー、フォームの検証ライブラリを同梱しなくなりました。独自の ``css/admin/admin.css`` と ``js/admin/admin.js`` （素の JavaScript）と Font Awesome 7 Free を使い、OS のダークまたはライトの設定に従います。データと設定は変わりません。取り除かれたライブラリに依存する管理画面のページ、テーマの調整、スクリプトを追加している場合は、修正してください。管理画面のページでは ``$`` 、 ``jQuery`` 、 ``moment`` 、 ``.modal()`` 、 ``.tooltip()`` 、 ``.daterangepicker()`` 、 ``.timepicker()`` は定義されていません。Bootstrap の ``data-toggle`` （ ``modal`` 、 ``collapse`` 、 ``tab`` ）、 ``data-target`` 、 ``data-dismiss="modal"`` は引き続き使えます。ツールチップはブラウザの ``title`` の表示になり、 ``admin.css`` が定義していない Bootstrap のクラスは効果がありません。「検索ログ」画面の期間は、ブラウザの日時入力 2 つで指定します。サーバーに送られる値は変わりません。

検索テーマは、Bootstrap、Popper、Font Awesome を Web アプリケーションのルートから受け取らなくなりました。 ``css/bootstrap.min.css`` 、 ``css/font-awesome.min.css`` 、 ``css/fonts/`` 、 ``js/bootstrap.min.js`` 、 ``js/popper.min.js`` は削除され、 ``404`` を返します。同梱のテーマ ``standard`` は、 ``themes/standard/assets/vendor/`` に自分用のコピー（Bootstrap 5.3.9、Popper 2.11.8、Font Awesome Free 7.3.1）を持ち、アイコンを表示する ``fess-themes`` リポジトリのテーマも同様です。Font Awesome 7 は、バージョン 5 と 6 のアイコン名を引き継ぎ、 ``v4-shims.min.css`` を読み込むと古い ``-o`` の名前（ ``fa fa-star-o`` ）も表示します。フォントは ``woff2`` だけが同梱されます。

削除されたファイルをリンクしたままのテーマは、スタイル、スクリプト、アイコンを失います。15.9 で自分で作成またはアップロードしたテーマを、アップグレードの手順に従って 15.11 へコピーした場合も同じです（ :doc:`../dev/theme-development` を参照）。

- |Fess| プロジェクトが公開しているテーマは、Font Awesome 7 を含む 15.11 向けのビルドをインストールし直してください（ ``bin/fess-setup install theme <名前>`` 、または「システム」→「テーマ」→「インストール」で一覧の最新のバージョン）。
- 自作のテーマは、ライブラリをテーマの中（たとえば ``assets/vendor/`` ）にコピーし、 ``index.html`` から ``{{themePath}}/assets/vendor/...`` としてリンクしてください。

.. _upgrade-1510-suggest-candidates:

ドキュメントから作成されるサジェスト候補
----------------------------------------

15.10 は、日本語のドキュメントの隣接する名詞の連続（複合語。 ``新型コロナ`` 、 ``健康診断`` など）をサジェスト候補に追加し、意味のない断片（促音と長音記号だけからなる語、文字も数字も含まない語、 ``なかっ`` のような形容詞の活用形、言語が ``ja`` または未設定のドキュメントの 1 文字の英数字・ひらがな・カタカナ）を候補にしなくなりました。詳細は :doc:`../admin/suggest-guide` を参照してください。

アップグレードの作業は必要ありません。15.9 が作成したサジェストのインデックスは、「Suggest Indexer」ジョブが次に実行されるまで、そのまま使われます（既定では毎日 12:00 に実行されます。 [システム > スケジューラ] から今すぐ開始することもできます）。ジョブは新しい候補で新しいインデックスを作成し、それに切り替えます。除外ワードと追加ワードは、これまでどおりそれぞれの設定から新しいインデックスに登録されるため、引き継がれます。サジェストのデータを消去する必要はありません。

15.9 と同じ候補に戻すには、 ``FESS_JAVA_OPTS`` に次の 3 つのオプションを追加して |Fess| を再起動し、「Suggest Indexer」ジョブを実行してください。

::

    -Dfess.suggest.compound.enabled=false -Dfess.suggest.fragment.filter.enabled=false -Dfess.suggest.fragment.inflection.enabled=false

``fess.suggest.fragment.inflection.enabled`` は ``fess.suggest.fragment.filter.enabled`` とは独立しているため、指定しないと形容詞の活用形は除外されたままです。これらのオプションは、検索ログから候補を追加する Web アプリケーションと「Suggest Indexer」ジョブのプロセスの両方で使われ、 |Fess| は Web アプリケーションの ``-Dfess.suggest.*`` のオプションをジョブのプロセスにも引き継ぎます。

その他の動作の変更
------------------

- 管理画面の「検索」と「クロール情報」の「すべて削除」には、編集ロール（ ``admin-searchlist`` ・ ``admin-crawlinginfo`` ）が必要です。15.9 までは、画面にボタンが表示されないだけで、表示ロール（ ``-view`` が付くロール）だけを持つユーザーのリクエストも受け付けていました。
- マッピング辞書の項目は、変換後（ ``output`` ）が必須です。15.9 までは、省略しても管理画面と管理 API が受け付け、何も保存されませんでした。
- 検索で、ダブルクォーテーションで囲んだ 1 語（ ``"less"`` など）は、その語だけに一致します。15.9 までは、 ``query.boost.fuzzy.min.length`` （既定値は ``4`` ）以上の長さの語に、あいまい一致の条件が加わり、 ``fess`` を含む文書も ``"less"`` に一致していました。引用符のない語と、フィールドを指定した語（ ``content:"less"`` など）は変わりません。
- 検索で、 ``fields.<name>`` パラメーターの値（例: ``fields.label=a"b`` ）は 1 つの値としてクエリーに組み込まれ、値の中の ``\`` と ``"`` は |Fess| がエスケープします。クライアントが自分で引用符をエスケープしていた場合（ ``fields.label=a\"b`` ）、15.9 まではクエリーパーサーがバックスラッシュを取り除くため引用符が元に戻りましたが、15.11 ではバックスラッシュも値の文字として残ります。エスケープせずに値をそのまま送ってください。 ``x" OR label:"other`` のような値は 1 つの値として扱われ、条件を追加することはできません。検索クエリー ``q`` の対にならない ``"`` （例: ``5" pipe`` ）は、エラーページにならず、引用符をエスケープして検索をやり直します。 ``ex_q`` はクエリー構文そのものであり、エスケープされません。
- ログインしているユーザーは、リクエストに含まれる ``userCode`` パラメーターや Cookie ではなく、セッションで識別されます（お気に入りの API など）。匿名のリクエストは、従来どおりリクエストに含まれる ``userCode`` パラメーターや Cookie を使いますが、ログインしているユーザーのコードは無視され、そのクライアントには専用の ID が割り当てられます。
- ``suggest.popular.word.cache.expire`` は秒として読み込まれます（``fess_config.properties`` と :doc:`../config/properties` の記載どおりです）。15.9 までは値が分として使われていたため、既定値の ``60`` では人気ワードが 60 分間キャッシュされていましたが、15.11 では 60 秒間です。長いキャッシュを維持するには、秒単位でより大きい値（60 分なら ``3600``）を設定してください。キャッシュは、サジェストジョブが実行されるたびにクリアもされます。
- 文書 ID による文書の取得にも、検索と同じように仮想ホストの絞り込みが適用されます。15.9 までは、``/api/v2/cache/{docId}``、``/go/`` のリダイレクト、サムネイル、お気に入りのエンドポイントなど、文書 ID による取得にはロールの絞り込みだけが適用されていたため、ロールが一致すれば別の仮想ホストの文書にも応答していました。15.11 では、そのような文書は見つからないものとして扱われます。検索と同じく、リクエストで仮想ホストが決まる場合は、仮想ホストの値を持たない文書は返されません。仮想ホストが決まらないリクエスト（既定のホスト）では、動作は変わりません。
- サジェストジョブは、検索で隠れる文書から語を取り込まなくなりました。``role`` の値を持たない文書と、拒否エントリーを持つ文書（``role.search.denied.prefix``\ （既定は ``D``）の後にユーザー、グループ、ロールのいずれかの接頭辞が続く値。既定では ``D1``、``D2``、``DR``）は、対象外になります。15.9 までは、これらの文書の語がすべてのユーザーにサジェストされていました。許可エントリーと拒否エントリーの両方を持つ文書は、サジェストのリクエストでは特定のユーザーだけを拒否する条件を表せないため、文書全体が対象外になります。すでにこれらの文書から作られたサジェストのエントリーは、サジェストの古いデータを消去する通常の処理で期限切れになります。
- ログインの回数制限は、ユーザー名の大文字と小文字を区別しません。15.9 までは ``Admin`` と ``admin`` が別のユーザー名として数えられたため、綴りを変えながら失敗を重ねると、同じアカウントに対する失敗の上限（5 回）に達しませんでした。15.11 は、ログインフォーム（``/login/``）と ``/api/v2/auth/login`` のどちらでも、大文字小文字の違いを同じアカウントとして数えます。
- 旧パスワードを送らずに ``POST /login/changePassword`` を呼ぶと、15.9 までは HTTP 500 を返していました。15.11 は検証エラーを返し、パスワードは変わりません。
- 管理画面のフォームへの POST に ``crudMode`` が含まれていないと（スクリプトからの呼び出しなど）、15.9 は HTTP 500 を返していました（15.8 以前では 500 になりません）。15.11 は検証エラーを返します。
- プラグインの削除は、プラグインのディレクトリの直下のファイルだけを対象にします。名前やバージョンに ``../`` を含めても、ディレクトリの外のファイルは削除されず、``fess.log`` に警告が出力されます。15.9 までは、このような名前でディレクトリの外のファイルを削除できました。削除はバックグラウンドで行われるため、``DELETE /api/admin/plugin`` は削除の成否にかかわらず ``status`` が ``0`` の応答を返します。結果は ``fess.log`` で確認してください。
- ローカルユーザーのパスワードが変更されたとき、ロールまたはグループが変更されたとき、ユーザーが削除されたときに、そのユーザーの他のログインセッションは次の確認時に終了します（下記）。15.9 までは、他のセッションは開いたままで、終了するのは変更を行ったセッションだけでした（ ``/api/v2`` のパスワード変更の場合のみ）。ロールやグループの変更とユーザーの削除では、どのセッションも終了しませんでした。ユーザー自身による変更と、管理者による変更（ユーザー管理画面と Admin API）のどちらも対象です。各セッションは変更をユーザーインデックスから ``password.changed.check.interval`` 秒（既定値は ``60`` 。 :doc:`security` を参照）に 1 回までの間隔で確認するため、他のセッションはその時間内に終了します。LDAP や SSO のユーザーは対象外です。アップグレード前に開始したセッション（セッションを永続化または複製している構成のみ。既定の構成では、再起動でセッションは残りません）は、その HTTP セッションの作成後にパスワードが変更された場合に終了します。アップグレード前に変更されたパスワードには変更時刻が記録されていないため、そのセッションは開いたままです。ユーザーのインデックスにはフィールド ``password_changed_at`` が起動時に追加されるため、再インデックスは不要です。
- LDAP のログインでは、入力したユーザー名の前後の空白を取り除いてから処理します。15.9 までは、入力のままの名前（前後に空白が付いた名前など）がセッションのユーザー ID、監査ログ、ログインの回数制限に使われ、同じアカウントの別の綴りとして扱われていました。また、 ``ldap.max.username.length`` による切り詰めは、15.9 まではバインドにだけ適用され、ユーザー名、ロール検索、権限名、セッションには切り詰め前の名前が使われていました。15.11 は、これらすべてに切り詰め後の名前を使います（ :doc:`../config/ldap-integration` を参照）。
- パスワードが UTF-8 で 72 バイトを超える場合、設定または変更の際に拒否されます（ユーザー管理画面、ログインフォームの強制パスワード変更、 ``/api/v2/auth/password`` 、Admin API）。 ``password.max.length`` （既定 ``100`` ）が許可する長さにかかわらず適用されます。BCrypt は先頭の 72 バイトしか読まないため、15.9 までは、それより長いパスワードも受け付けられ、先頭の 72 バイトだけで検証されていました。つまり、後ろをどう変えてもログインできました。ASCII 以外の文字は 1 文字が複数バイトになります（日本語・中国語・韓国語の文字の多くは 3 バイト）。拒否のメッセージは「パスワードは72バイト以内である必要があります。」（ ``errors.password_too_long`` ）で、 ``/api/v2/auth/password`` は ``reason`` としてこのキーを、 ``max_bytes`` とともに返します。既存のアカウントは影響を受けません。ログイン時には長さを確認しないため、アップグレード前に設定した 72 バイトを超えるパスワードでも引き続きログインできます。ただし先頭の 72 バイトだけで検証されるため、変更してください。
- 15.11 の ``audit.log`` は、15.9 と次の 3 点が異なります（ :doc:`security` を参照）。 ``ACCESS`` レコードに、 ``method`` （HTTP メソッド）と ``id`` （ ``id`` リクエストパラメーター。ある場合のみ）が追加されました。新しいアクション ``UPDATE_PASSWORD`` が、パスワードの変更を、操作したユーザー（ ``user`` ）とパスワードが変更されたユーザー（ ``target`` ）とともに記録します。アクセストークンの確認で拒否された Admin API のリクエストは、 ``ACCESS_DENIED`` として記録されるようになりました。 ``audit.log`` を解析するプログラムがある場合は、これらに対応しているか確認してください。
- 別のサイトにある ``/logout/`` へのリンクは、セッションを終了しなくなりました。そのリンクをたどったブラウザは、リクエストヘッダー ``Sec-Fetch-Site`` （ ``cross-site`` 、同じサイトの別のホスト名からなら ``same-site`` ）でそれを知らせ、 |Fess| はセッションを終了せず、ログアウトの記録も残さずに、ログインページへのリダイレクトを返します。アドレスの直接入力、ブックマーク、 |Fess| 内のリンク、検索画面と管理画面のログアウトは変わりません。そのため、自社のポータルなどに置いた |Fess| へのログアウトのリンクは機能しなくなります。ログアウトは |Fess| の画面から行ってください。ブラウザがこのヘッダーを送るのは HTTPS のアドレスと ``localhost`` だけなので、別のホストから HTTP で配信している |Fess| では動作は変わりません。
- 古くなったユーザーの編集は拒否されます。ユーザー管理画面の編集フォームは保存されているユーザーのバージョンを持っており、 ``PUT /api/admin/user/setting`` の本文の ``version_no`` も同じです。ユーザーを読み取った後に変更された場合（別の管理者による変更、ユーザー自身による変更、ユーザーが持っていたロールやグループの削除など）は何も書き込まず、画面には「ユーザーが他のユーザーによって変更されました。再読み込みしてからやり直してください。」と表示され、Admin API は ``status`` ``1`` で HTTP 400 と同じメッセージを返します。15.9 までは、フォームも API の任意の ``version_no`` も、変更の上から保存されていました。ユーザー一覧は各ユーザーの実際の ``version_no`` を返すため、 ``GET /api/admin/user/settings`` や ``GET /api/admin/user/setting/{id}`` で読み取った値をそのまま送れます。拒否された後は、ユーザーを読み取り直してください。 |Fess| 自身がユーザーを書き込んだときにもバージョンは変わるため（パスワードのハッシュを作り直すログイン、パスキーの削除で他のセッションを終了させる処理、パスワードの変更）、ユーザーを読み取ってから、そのような書き込みをまたいで待ったクライアントも拒否されます（ :doc:`../api/admin/api-admin-user` ）。
- 同じローカルユーザーの、同じ ``current_password`` を持つ 2 つの ``POST /api/v2/auth/password`` が同時に届いても、両方は成功しなくなりました。パスワードは、保存されているものが検証済みの ``current_password`` のままである間だけ書き込まれるため、後から処理されたリクエストは ``409`` （ ``conflict`` ）を返し、何も変更しません。クライアントは現在のパスワードを確認してやり直してください。15.9 までは、どちらも ``200`` を返し、最後の書き込みが残りました（ :doc:`../api/api-auth` ）。これはローカルユーザーだけの動作です。ディレクトリ（LDAP）でログインするユーザーのパスワードはディレクトリで変更され、現在のパスワードはローカルのハッシュと照合されないため、同時に届いたリクエストが両方成功することがあります。
- パスワードのハッシュアルゴリズムがコンポーネントになりました。保存された ``{id}hash`` の値と ``app.password.algorithm`` の ID は、DI コンポーネント ``<id>PasswordEncoder`` として解決されます（ |Fess| は ``bcryptPasswordEncoder`` を登録します）。プラグインは、独自の長さの制限を持つ別のアルゴリズムを提供できます（ :ref:`webapp-plugin-password-encoder` を参照）。 ``app.password.algorithm`` が ``bcrypt`` の間は何も変わりません。コンポーネントのない ID を指定した場合（たとえばプラグインの jar を削除したあとなど）、 |Fess| は起動し、別の ID のハッシュを持つユーザーはログインできますが、その ID のハッシュを持つユーザーはログインできず、パスワードの設定は ``app.password.algorithm`` を示すエラーで失敗します。 ``index.user.initial_password`` がアルゴリズムの受け付ける長さ（BCrypt では 72 バイト）を超えている新規インストールは起動しません。ユーザーインデックスを作る前に、プロパティ名を示すメッセージで停止します。 ``admin`` ユーザーがすでにあるインストールでは、警告を記録するだけです。
- 新しい設定 ``authentication.local.username.policy`` （既定は ``preserved`` ）があります。 |Fess| は、15.9 までと同じく、ローカルユーザーの名前を入力されたとおりに比較するため、 ``Alice`` と ``alice`` は 2 人のユーザーです。 ``mapped`` にすると、ユーザー管理画面または Admin API でのローカルユーザーの作成と名前の変更は、文字幅、大文字小文字、Unicode の合成の違いを無視したときに、名前がほかのユーザーの名前と同じになる場合や、 ``authentication.admin.users`` のエントリの別の表記になる場合に拒否されます。ログイン、ユーザー ID、保存される名前、パーミッション、インデックス済みの文書は変わりません。詳細と制限は :ref:`local-username-policy` を参照してください。
- スクリプト、スタイルシート、SVG ファイルのうち 1 KB 以上のものは、既定で gzip 圧縮して送信されます。15.9 は何も圧縮しませんでした。ページと JSON は圧縮されません。 ``tomcat_config.properties`` の ``tomcat.compression`` （ ``on`` または ``off`` ）と ``tomcat.compression.mime`` （一覧に追加する種別。カンマ区切り）で制御します。15.9 から引き継いだ ``tomcat_config.properties`` にはどちらのキーもないため、圧縮は有効です。|Fess| の前段にあるリバースプロキシが自分で応答を圧縮する場合は、 ``tomcat.compression=off`` を設定してください。
- 同梱の ``standard`` テーマのファイルは、 ``Cache-Control: no-cache`` と ``ETag`` を付けて送信されます。ブラウザは ``If-None-Match`` で再確認し、ファイルが変わっていなければ ``304`` を受け取ります。15.9 までは ``max-age=86400`` が付いていたため、更新したファイルがブラウザに最長 24 時間残ることがありました。
- 設定は、 ``-D`` オプションの代わりに環境変数でも指定できます。 ``fess_config.properties`` のキーは ``FESS_CONFIG_<KEY>`` 、 ``system.properties`` のキーは ``FESS_SYSTEM_<KEY>`` です（キーは大文字にし、英数字以外の文字は ``_`` に置き換えます。 ``search_engine.password`` は ``FESS_CONFIG_SEARCH_ENGINE_PASSWORD`` ）。値を持つ ``-D`` オプションが環境変数より優先され、環境変数は ``fess_config.properties`` より優先されます。 ``system.properties`` にすでにあるキーは上書きされません。環境変数は ``-D`` オプションと違って ``ps`` や ``docker top`` に表示されず、システム情報では値がマスクされます。15.9.0 では、「全般」画面を保存すると、既定値のままの値も含めて「全般」の設定が ``system.properties`` に書き込まれ、そこに保存されたキーは ``FESS_SYSTEM_<KEY>`` より優先されます。このため、アップグレード後は、15.9.0 で「全般」画面の保存によって保存されたキーには ``FESS_SYSTEM_*`` 環境変数が効かず、その行を ``system.properties`` から削除するまでその状態が続きます。15.11 は「全般」画面を保存するとき、 ``system.properties`` にまだないキーについて、 ``-Dfess.system.<key>`` または ``FESS_SYSTEM_<KEY>`` から来た値のままの欄は書き込みません。画面で値を変更すると、その値が保存され、以後はそれが優先されます。
- シークレット（パスワード、API キー、秘密鍵）を ``-Dfess.config.<key>`` または ``-Dfess.system.<key>`` のオプションで渡すと、15.11 は起動時に、そのキーと代わりに使う環境変数の名前を示す警告を ``fess.log`` に出力します。値は出力しません。
- 環境変数 ``FESS_SESSION_STORE=opensearch`` を指定すると、HTTP セッションを検索エンジンに保存し、複数のノードで共有します。既定では無効です（ :ref:`セッション用のインデックス fess_config.session <upgrade-1510-session-index>` と :doc:`../config/session-store` を参照）。
- ほかの 19 の管理 API（たとえば ``webconfig`` 、 ``fileconfig`` 、 ``dataconfig`` 、 ``role`` 、 ``group`` 、 ``labeltype`` 、 ``pathmap`` 、 ``scheduler`` 。 ``tagtype`` 、 ``general`` 、 ``theme`` 、 ``dict`` は対象外）の ``PUT /api/admin/<name>/setting`` も、上のユーザー API と同じように古い ``version_no`` を HTTP 400 と ``status`` ``1`` で拒否します。15.9 までは値が比較されず、一覧は ``-1`` を返していたため、 ``version_no`` に固定値を送るスクリプトは失敗するようになります。 ``GET /api/admin/<name>/setting/{id}`` で読み取った値を送り、拒否されたら設定を読み直してください。同じ設定への同時の更新も拒否されます。同じ ``version_no`` を付けた 5 つの ``PUT`` を同時に送ると、反映されるのは 1 つだけで、残りの 4 つは ``status`` ``1`` で HTTP 400 になります。現在の ``version_no`` を付けて更新を送り直してください。
- ``permissions`` を指定しない ``POST /api/admin/webconfig/setting`` 、 ``/api/admin/fileconfig/setting`` 、 ``/api/admin/dataconfig/setting`` は ``{role}guest`` を保存します。15.9 までは権限を保存しませんでした。 ``permissions`` を指定しない ``PUT`` は保存済みの値を保持します（15.9 ではこの項目が空になっていました）。
- ログインフォーム、パスワード変更フォーム、ユーザー管理画面のパスワード欄は、パスワードの前後の空白を取り除かなくなりました。15.9 までは取り除いていましたが、 ``/api/v2/auth/login`` と Admin API は取り除かなかったため、API で設定した前後に空白のあるパスワードで、フォームからはログインできませんでした。15.11 では、どの入口でも入力されたとおりに扱います。15.9 で保存時に空白が取り除かれたユーザーは、空白を付けずに入力してください。
- コンパイルできない正規表現は、保存時に拒否されます。対象は、Web クロール設定とファイルクロール設定の対象・除外パターン、ラベルタイプのパス、パスマッピングの正規表現です。以前に保存された値はそのまま残り、修正するまで変更なしでは再保存できません。15.9 では、正規表現が不正なパスマッピングが保存されていると、すべての検索のヒットが 0 件になります（ ``fess.log`` に ``PathMapping`` からの ``PatternSyntaxException`` が出力されます）。15.11 はそのようなパスマッピングを飛ばします。検索はヒットを返し、ほかのパスマッピングはそのまま適用され、 ``fess.log`` には ``The regex of the path mapping "(" is not valid, so the mapping is skipped`` のような警告が 1 回出力されます。そのパスマッピングを修正するか削除してください。
- 検索画面のラベルのメニュー、管理画面のフォームのラベルの選択肢、クロールした文書へのラベル付けは、すべてのラベルタイプを使います。15.9 までは先頭の ``page.labeltype.max.fetch.size`` （1,000）件のラベルタイプだけを読み込んでいたため、それを超えるラベルタイプはメニューとフォームに表示されず、そのラベルを付けるはずの文書にもラベルが付きませんでした。この設定は、管理画面のラベルタイプ一覧のページの大きさだけに使われます。ラベルタイプが 1,000 件を超えると、 ``/api/v2/ui/config`` の応答が大きくなります（ラベルタイプ 1 件あたり約 45 バイト）。
- 全角文字で書いた権限（ ``（deny）{user}name`` や ``(deny)｛user｝name`` など、日本語キーボードで入力したもの）は、管理画面の権限の欄と Admin API で拒否され、 ``(deny){user}name`` のように半角で書くよう求めるメッセージが表示されます。15.9 までは、どれにも一致しない値として保存されるか取り除かれていたため、文書を隠すための deny が効いていませんでした。マーカーの後の名前は変更されないので、日本語や全角文字のロール名は引き続き使えます。
- ``(allow)`` ・ ``(deny)`` の接頭辞や名前の始まりに見えない文字（ゼロ幅スペース、バイトオーダーマーク、制御文字）がある権限（ ``(deny)<U+200B>{user}name`` など）は、その文字を削除するよう求めるメッセージとともに拒否されます。このような文字は、テキストを貼り付けたときに一緒に入ることがほとんどです。15.9 までは、どれにも一致しない値として保存されるか取り除かれていました。名前の途中や末尾にあるこのような文字は拒否されません。ノーブレークスペース（U+00A0）、フィギュアスペース（U+2007）、狭いノーブレークスペース（U+202F）は空白として扱われ、権限の前後にあるものは取り除かれます（15.9 までは付いたまま保存され、その権限はどれにも一致しませんでした）。 ``(allow)`` ・ ``(deny)`` の接頭辞の直後や名前の始まりにこれがある権限（ ``(deny)<U+00A0>{user}name`` など）は、半角スペースと同じように拒否されます。15.9 がこの形で保存した値は、修正するまでそのまま残ります。Admin API でクロール設定を ``POST`` するとき、 ``permissions`` がこのような空白だけの場合は、空欄の場合と同じく ``{role}guest`` が設定されます。
- ログイン済みのユーザーが ``/login/`` を開くと、ログインしたときと同じページにリダイレクトされます。管理者はダッシュボード、管理ロールを持つユーザーはそのロールで開ける最初の管理画面、それ以外のユーザーは検索画面です。ログインしていない訪問者には、これまでどおりログインフォームが表示されます。別のアカウントでログインするには、先にログアウトしてください。他のサイトからの ``/logout/`` へのリンク（上記）はセッションを終了しないため、このページで終わります。
- ``$2b$`` （Python の bcrypt など多くのシステム）や ``$2y$`` （PHP、 ``htpasswd -B`` ）で始まる ``{bcrypt}`` のハッシュも、 ``$2a$`` と同じように検証されるようになりました。15.9 までは、このようなユーザーのログインは常に失敗していました。新しいハッシュは引き続き ``$2a$`` で書き込まれます。
- 検索エンジンに接続できない間、管理画面は ``503`` を返し（15.9 までは 500）、ログインフォームはエラーページではなく、検索エンジンが利用できないことを知らせるメッセージを表示します。検索エンジンを利用できない間は、 ``/go/`` （検索結果のリンク）も ``503`` を返します（15.9 までは ``404`` ）。これらの ``503`` の応答には ``Retry-After: 5`` が付きます。検索エンジンとの接続がリセットされた場合も利用できないものとして扱われ、 ``500`` ではなく ``503`` を返します。
- ``GET /api/v2/health`` の ``engine.status`` は、 |Fess| のインデックスが書き込みを拒否している間（書き込みブロックがある場合）は ``YELLOW`` になります。15.9 までは ``GREEN`` でした。 |Fess| のものではないインデックスの書き込みブロックは無視されます。
- 15.11 の SAML プラグイン（ ``fess-sso-saml`` ）は、java-saml の代わりに saml4j を使います。以前のライブラリにあり新しいライブラリが使わない ``saml.*`` プロパティ（ ``saml.security.digest_algorithm`` や ``saml.sp.contact`` など）は無視され、それらを示す警告が ``fess.log`` に 1 回出力されます。15.11 の OpenID Connect プラグイン（ ``fess-sso-oidc`` ）は、既定で PKCE（S256）を使います。PKCE を拒否する OpenID プロバイダーでは、 ``system.properties`` に ``oic.pkce=false`` を設定してください（ :doc:`../config/sso-oidc` を参照）。
- ``entraid.use.ds=true`` （既定値）の場合、15.11 の Entra ID プラグイン（ ``fess-sso-entraid`` ）は、サインインしたユーザーの名前のローカル部（ ``name@domain`` の ``name`` ）を、テナントのメンバーアカウント（Microsoft Graph の ``userType`` が ``Member`` ）の場合だけユーザーレベルの権限として追加します。15.9 まではゲストアカウントにも追加していました。その権限でしか見つからなかった文書は、ゲストの検索結果に出なくなります。ユーザー名全体とオブジェクト ID は引き続き権限になります。ログイン直後、Microsoft Graph の応答があるまでは、メンバーにもこの権限はまだ付きません。 ``entraid.use.ds`` の設定にかかわらず、応答を得る前にメンバーかどうかの取得に失敗した場合は、検索画面にグループ・ロール権限をすべて取得できなかった旨のメッセージが表示されます（ :doc:`../config/sso-entraid` を参照）。
- 15.11 の Entra ID プラグイン（ ``fess-sso-entraid`` ）は、Entra ID がユーザーのトークンの更新を拒否した場合（リフレッシュトークンが失効した、アカウントが無効化された、パスワードがリセットされた、サインインがブロックされた、または条件付きアクセスやサインイン頻度ポリシーなどのポリシー上の理由で Entra ID が再サインインを求めた場合）、次のリクエストでログインセッションを終了します。検索画面、 ``/api/v2`` 、管理画面のいずれでも同じで、ユーザーは Entra ID で再度サインインします。15.9 までは、ログイン時のグループのままセッションが続いていました。更新はアクセストークンの有効期限が近づいたときに行われます。 ``FESS_SESSION_STORE=opensearch`` の場合、ログインを処理したノード以外のノードで使われたセッションは、そのノードでは終了しません（ :doc:`../config/sso-entraid` を参照）。
- 15.11 の OpenID Connect プラグイン（ ``fess-sso-oidc`` ）と SAML プラグイン（ ``fess-sso-saml`` ）は、 ``system.properties`` にない ``oic.*`` キーと ``saml.*`` キーを ``-Dfess.system.<key>`` オプションと環境変数 ``FESS_SYSTEM_<KEY>`` から読み込みます。15.9 まで、プラグインはこれらのキーの多くについて、そのような値を無視していました。アップグレードの前に、サーバーの JVM オプションと環境変数に、使うつもりのない ``oic.*`` や ``saml.*`` の値がないかを確認してください。特に ``oic.pkce`` 、 ``oic.jwks.uri`` 、 ``saml.idp.x509cert*`` 、 ``saml.security.*`` に注意してください。どの ``saml.*`` キーでもないオプションがあると、すべての SAML ログインが失敗するようになります。また、 ``-Dfess.system.oic.token.server.url=`` のような値が空のオプションは、環境変数が設定されていなければ、既定値を空の値に置き換えます。 ``system.properties`` に保存された値は引き続き優先されます。詳しくは :doc:`../config/sso-oidc` と :doc:`../config/sso-saml` を参照してください。
- 15.11 の SPNEGO プラグイン（ ``fess-sso-spnego`` ）は、 ``system.properties`` にない ``spnego.*`` キーを、 ``-Dfess.system.<key>`` オプションと環境変数 ``FESS_SYSTEM_<KEY>`` からも読み込みます。15.9 まで、プラグインはこれらの値を無視していました。アップグレードの前に、サーバーの JVM オプションと環境変数に意図しない ``spnego.*`` の値（特に ``spnego.allow.localhost`` と ``spnego.allow.unsecure.basic`` ）がないか確認してください。 ``system.properties`` に保存された値が引き続き優先されます。詳細は :doc:`../config/sso-spnego` を参照してください。
- 15.11 の SPNEGO プラグイン（ ``fess-sso-spnego`` ）では、Basic 認証のログインに、サーバーのプリンシパルのサービスチケットも必要です。Active Directory では、サーバーのプリンシパルのアカウントにサービスプリンシパル名が必要です。別のレルムのユーザーには、サーバーのレルムに到達する信頼関係が必要です。この理由で拒否されたログインは、パスワード誤りと同じく 401 になります。理由は ``logs/server_0.log`` （ZIP版）に ``Basic Auth refused: ...`` として記録されます。詳細は :doc:`../config/sso-spnego` を参照してください。
- 管理 API の呼び出しは、HTTP セッションを作成しなくなりました。有効または無効なアクセストークンを付けた呼び出し（HTTP 401 で拒否される呼び出しを含みます）では、 ``JSESSIONID`` の Cookie は設定されません。15.9 までは、このような呼び出しのたびにセッションが作成されていました。 ``/api/v2/auth/login`` によるログインは、これまでどおりセッションを作成します。
- リクエストに ``Accept-Language`` ヘッダーがない場合、API の拒否のメッセージは、サーバーの既定のロケールが別の言語であっても英語になります。エラーコードは変わりません。15.9 までは、メッセージはサーバーの既定のロケールに従っていました。別の言語のメッセージを受け取るには ``Accept-Language`` を送ってください。
- ``Accept-Language`` が ``zh-Hans`` のリクエストは簡体字中国語に、 ``Accept-Language`` が ``zh-Hant`` 、 ``zh-HK`` 、 ``zh-MO`` のリクエストは繁体字中国語になります。15.9 までは英語になっていました。
- ISO-8859-1 を宣言した HTML ページは ``windows-1252`` としてデコードされるため、0x80〜0x9F の範囲の文字（カーリークォートやユーロ記号など）が取り除かれずにインデックスされます。アップグレード前にクロールした文書は、再クロールするまで以前のテキストのままです。
- Web 認証とファイル認証の画面は、保存されているパスワードを表示しません。パスワード欄は空欄で、空欄のまま保存すると保存されているパスワードがそのまま残ります。 ``webauth`` ・ ``fileauth`` の管理 API の ``PUT`` は、保存されているパスワードを復号できない場合、パスワードを含まないと HTTP 400 で拒否されます。
- ユーザー管理画面のフォームのロールの選択肢には、すべてのロールが表示されます。15.9 までは、最初の 1,000 件のロールだけが表示されていました。
- アクセストークンの管理画面は、トークンの値ではなく固定長のマスクを表示します。値は、読み取るのではなく画面からコピーしてください。
- |Fess| を停止すると、実行中のジョブのプロセス（クローラー、Suggest Indexer、サムネイル生成、チャンクベクトル生成、Python ジョブ）も停止するようになりました。15.9 まではこれらのプロセスは停止されず、たとえば |Fess| のプロセスに ``SIGTERM`` を送っても、実行中のクローラーはクロールを続けていました。こうして中断されたジョブは完了しないため、もう一度実行してください。プロセスの実行を続けさせるには、 ``fess_config.properties`` で ``job.stop.processes.on.shutdown=false`` を設定します。ただし、 |Fess| を停止する側がそれらのプロセスも終了させる場合（DEB / RPM パッケージの systemd ユニットやコンテナの停止）は、この設定でも実行は続きません。

.. _upgrade-1510-experimental:

Experimental の機能
---------------------

15.10 から、一部の機能を Experimental と表示します（ :doc:`../config/experimental-features` ）。対象は、パスキー（WebAuthn）ログイン、OpenSearch セッションストア、類似ドキュメント API、ユーザータグ、検索エンジン側でのランクフュージョン、セマンティック検索、コンテンツチャンク、AI検索モードです。

ユーザータグ、検索エンジン側でのランクフュージョン、セマンティック検索、コンテンツチャンク、AI検索モードは以前のバージョンから提供している機能ですが、Experimental の指定そのものによる動作や設定の変更はありません。有効にしている Experimental の機能は、起動時に ``fess.log`` へ警告を出力します。

15.11 からは、検索エンジン側でのランクフュージョンは Experimental ではなくなり、セマンティック検索の設定も変わりました（ :ref:`upgrade-1511-rank-fusion-mode` を参照）。

.. _upgrade-1510-new-api:

15.10 で追加された API
----------------------

15.10 は次の API を追加しました。OpenAPI の変更は追加のみで、既存のクライアントは変更なしで動作します。

- ``GET /api/v2/documents/{docId}/similar``: 内容が同じドキュメントを一覧します（:doc:`../api/api-similar`）。呼び出しは ``api.search.similar.rate.limit.per.minute``\ （既定は ``30``）で制限されます。 ``api.search.similar=true`` を設定した場合に利用できます（既定は無効）。有効かどうかは ``GET /api/v2/ui/config`` の ``features.similar_documents`` で確認できます。
- ``GET /api/v2/ui/config`` の ``theme_settings``: 管理画面「システム」→「全般」の「テーマ設定」の内容です（:doc:`../api/api-uiconfig`）。
- ``GET /api/admin/crawlinginfo/progress``: 実行中のクロールの設定ごとの進捗です（:doc:`../api/admin/api-admin-crawlinginfo`）。
- ``/api/admin/failureurl`` の ``mime_type``・``http_status_code``・``content_length``: 失敗した URL の応答の情報です（:doc:`../api/admin/api-admin-failureurl`）。
- ``/api/v2/auth/passkey`` 以下: パスキー（WebAuthn）でのログインと、パスキーの登録・一覧・削除です。既定では無効で、無効の間は ``404`` を返します（:doc:`../config/security-passkey`）。
- ``GET /api/v2/ui/config`` の ``result_link_schemes`` と ``features.passkey_enabled``: 検索結果のリンクに使えるスキームと、パスキーが使えるかどうかです（:doc:`../api/api-uiconfig`）。

.. _upgrade-1510-implicit-fuzzy:

暗黙のあいまい検索が分析後の語に適用される
------------------------------------------

「~」を付けない通常の検索語には、``query.boost.fuzzy.min.length``\ （既定値は ``4``）以上の長さがあれば、わずかな重みの暗黙のあいまい一致の条件（``query.boost.fuzzy.*``）が加わります（:doc:`../user/search-fuzzy` の注記を参照）。15.9 までは、この条件に入力した文字列がそのまま使われ、分析された形（小文字化など）で保存されているインデックスの語と比較されていました。そのため、大文字を含む語や語幹処理された語は、実際より離れた語として扱われ、あいまい一致がほとんど成立しませんでした。

15.11 は、入力した文字列を検索用のアナライザで分析してから比較します。15.9 までは一致しなかった綴りの違いも一致します。一方、注文番号・型番・チケット ID のような数字を含む検索語（``ZQFZ15``、``zqfz15`` など）には、暗黙のあいまい一致の条件を加えなくなりました。数字を含む語は多くの場合識別子で、あいまい一致では綴りの近い別の識別子（``ZQFZ14`` など）にも一致してしまうためです。15.9 では、小文字と数字だけで入力した識別子（``zqfz15`` など）が近い識別子に一致していましたが、15.11 では、その識別子自身にしか一致しません。数字を含まない英字だけの識別子（たとえば ``ABCD`` に対する ``ABCE``）は、引き続き綴りの近い識別子にも一致することがあります。検索語そのものを含む文書のほうが通常は上位になりますが、近い識別子だけを含む文書も結果に加わります。

英字だけの識別子でこれを避けるには、次のいずれかを行います。

- 語をダブルクォーテーションで囲みます（``"ABCD"``）。囲んだ 1 語はフレーズとして扱われ、その語だけに一致します（上の「その他の動作の変更」を参照）。
- すべての検索で暗黙のあいまい一致の条件をなくすには、``fess_config.properties`` に ``query.boost.fuzzy.min.length=-1`` を設定して |Fess| を再起動します。

数字を含む検索語にも暗黙のあいまい一致の条件を加えたい場合（識別子が、綴りの近い識別子に再び一致するようになります）は、``query.boost.fuzzy.digit.enabled`` を ``true``\ （既定値は ``false``）にします。この場合、数字を含む識別子にも上記の回避方法が必要です。

漢字・ひらがな・カタカナ・ハングルを含む検索語には、既定では暗黙のあいまい一致の条件を加えません。同梱の ``standard_analyzer`` がこのような語を 2 文字ずつに分割し、``AUTO`` のあいまい度では 2 文字に編集を許さないためです。15.9 までの条件もこのような語の誤字には一致しなかったため、検索結果は通常変わりません。``title`` と ``content`` に、2 文字ずつに分割しないアナライザ（形態素解析など）を使っている場合は、``query.boost.fuzzy.cjk.enabled`` を ``true``\ （既定値は ``false``）にすると、このような語にも条件を加えます。

.. _upgrade-1510-tika:

Apache Tika 4 と ``tika.xml``
-----------------------------

15.9.0 は Apache Tika 3.3.2 を使用していましたが、15.11 は Apache Tika 4.3.0 を使用します。
Tika 4 には XML 形式の設定ファイルがないため、|Fess| 15.11 は Tika のパーサーをコード内で構築し、``tika.xml`` を読み込みません。
15.11 の ZIP 版、RPM/DEB 版、Docker イメージには、このファイルは含まれません。

``tika.xml`` に記述した ``parser-exclude`` などの設定は適用されなくなり、除外していたパーサーは再び動作します。
以前のバージョンの ``tika.xml`` が設定ディレクトリに残っている場合、|Fess| はそのファイルを無視し、起動時に ``fess.log`` へ警告を出力します。アップグレード後もファイルが残っている場合は、削除してください。

- ZIP 版: 15.9 以前の ZIP 版では ``app/WEB-INF/classes/tika.xml`` にあります。15.11 の起動時の警告は、``app/WEB-INF/classes`` と ``app/WEB-INF/conf`` の両方を調べます。ファイルは手動で削除してください
- RPM/DEB 版: ファイルは ``/etc/fess/tika.xml`` で、編集していなければアップグレードで削除されます。編集している場合は、アップグレードがあなたのコピーを ``/etc/fess/tika.xml.rpmsave`` （RPM）または ``/etc/fess/tika.xml.dpkg-bak`` （DEB）として残します。 |Fess| はこれらのコピーを読み込まず、警告も出力しません。不要になったら削除してください。古いパッケージにロールバックすると、古い ``tika.xml`` が再びインストールされます。

.. _upgrade-1510-tika-metadata:

メタデータ名
------------

Tika 4 では、多くのメタデータ名が変更されました。たとえば、``pdf:charsPerPage`` は ``pdf:chars-per-page`` に、``access_permission:*`` は ``access-permission:*`` に、``Message:*`` は ``message:*`` になりました。
Tika の ``LegacyKeyMigrationFilter`` が対応しているメタデータ名は、|Fess| が Tika 3 の名前に戻します。そのため、それらの名前を使った ``crawler.metadata.name.mapping`` の設定はそのまま動作します。
このフィルターが変換しないメタデータ名は、Tika 4 の名前のまま渡されます。たとえば、Excel ファイルの ``protected`` は ``msoffice:excel:protected-worksheet`` になりました。このような名前を ``crawler.metadata.name.mapping`` で使っている場合は、Tika 4 の名前に変更してください。

Tika 4 で新たに加わったメタデータは、ほかのメタデータと同じように扱われ、``crawler.metadata.content.excludes`` に名前が一致しない限りコンテンツに追加されます。

例外は、Tika が内部の管理用に使う ``tk:``、``X-TIKA:``、``zip:`` で始まる名前です（Tika 3 の ``X-TIKA:Parsed-By`` は ``tk:parsed-by`` になりました）。|Fess| はこれらの名前をドキュメントに渡す前に削除します。Tika 3 の名前には戻されず、``crawler.metadata.content.excludes`` に指定があるかどうかにかかわらずコンテンツにも追加されません。``crawler.metadata.name.mapping`` で ``X-TIKA:*`` や ``tk:*`` の名前をマッピングしている場合や、スクリプトで使っている場合、これらの値は取得できなくなります。

画像のメタデータとコンテンツ
----------------------------

15.9 までは、画像ファイル（PNG、JPEG、TIFF、GIF、BMP など）のメタデータがすべてコンテンツに追加されていたため、画像のコンテンツは、ピクセル、カラープロファイル、カメラの設定に関する値の羅列になっていました。
15.11 では、MIME タイプが ``image/*`` のドキュメントのコンテンツには、名前が ``crawler.metadata.content.image.includes`` に一致するメタデータだけを追加します。デフォルトでは、EXIF、XMP、IPTC のタイトル、説明、作成者、キーワード、コメント、著作権、地名と、Windows エクスプローラーのプロパティ、PNG のテキストチャンクが対象です。
それ以外のメタデータも抽出はされるため、``crawler.metadata.name.mapping`` やスクリプトで使えます。このリストに一致する名前にも ``crawler.metadata.content.excludes`` は適用されます。

アップグレード前にインデックスした画像のコンテンツは、その画像を再度クロールするまで変わりません。「最終更新日時の確認」（ :doc:`../admin/general-guide` ）が有効（既定）の場合、再クロールは変更のない画像を取得し直さないため、コンテンツは変わりません。更新するには、「最終更新日時の確認」を 1 回だけ無効にしてクロールするか、文書をインデックスから削除してからクロールし直してください。

クロール設定の Tesseract と PDF のプロパティファイル
----------------------------------------------------

クロール設定で ``config.tika.tesseract.config`` または ``config.tika.pdf.config`` を指定している場合は、Tika 4 でプロパティの名前変更や削除があったため、そのプロパティファイルを確認してください。
適用できないキーがあると、|Fess| はキーごとに ``fess-crawler.log`` へ警告を出力し、そのキーを無視します。

- Tesseract のファイルの ``timeoutSeconds`` は ``timeoutMillis`` になりました。|Fess| は ``timeoutSeconds`` を ``timeoutMillis``\ （値を 1000 倍）に変換しますが、今後は ``timeoutMillis`` にミリ秒で記述してください。``crawler.document.ocr.timeout`` は引き続き秒単位です。
- PDF のファイルの ``ocrStrategy``、``ocrDPI``、``ocrImageType``、``ocrImageFormatName``、``ocrImageQuality``、``ocrRenderingStrategy``、``accessChecker``、``renderer`` などのプロパティは、Tika 4 の ``PDFParserConfig`` から削除されました。|Fess| はこれらを無視し、``fess-crawler.log`` に警告を出力します。この場合、PDF の OCR は Tika 4 の既定の動作（自動）に従います。つまり、``tesseract`` が使用でき、|Fess| で OCR が有効なときに、テキストの少ないページに対して OCR が実行されます。
- ``tesseract`` の場所は ``tika.xml`` では設定できなくなり、Tesseract のファイルの ``tesseractPath``、``tessdataPath``、``imageMagickPath`` も効果がありません。``tesseract``\ （および使用する場合は ImageMagick）は、クローラープロセスの ``PATH`` から見つかる必要があります。

文字エンコーディングの判定
--------------------------

Tika 4 がテキストファイルについて報告する文字エンコーディング名は、15.9 と異なる場合があります。たとえば、Shift_JIS は ``windows-31j``、ISO-8859-1 は ``windows-1252``、EUC-JP は ``x-eucJP-Open`` と報告されます。

``Content-Length`` がコンテンツに追加されなくなった
---------------------------------------------------

15.8.0 と 15.9.0 は、文書のコンテンツに ``Content-Length`` メタデータの値を追加していました。プレーンテキストのファイルではその値が ``0`` だったため、索引内のコンテンツの末尾に空白と ``0`` が付いていました。15.11 は、 ``crawler.metadata.content.excludes`` に含まれているかどうかにかかわらず、 ``Content-Length`` をコンテンツに追加しません。値の抽出は引き続き行われるため、 ``crawler.metadata.name.mapping`` やスクリプトでは利用できます。アップグレード前にインデックスした文書のコンテンツは、再クロールするまで変わりません。画像の場合と同様に（上記の「画像のメタデータとコンテンツ」を参照）、再クロールは変更のない文書を取得し直さないため、「最終更新日時の確認」を 1 回だけ無効にしてクロールするか、文書を削除してからクロールし直してください。

ログインフォームの回数制限
--------------------------

15.9 では、``theme.api.login.rate.limit.*`` の回数制限は ``/api/v2/auth/login`` だけに適用され、ログイン画面（``/login/``）のログインフォームには適用されませんでした。
15.11 では、ログインフォームも同じ制限と同じカウンターを使います。同じ IP アドレスから失敗したログインが毎分 10 回に達するか、同じ IP アドレスから同じユーザー名でパスワードを 5 回間違えると、``theme.api.login.lockout.seconds``\ （既定は 900 秒）の間、その IP アドレス、またはその IP アドレスとユーザー名の組み合わせからのログインが拒否されます。
回数を数えるときのユーザー名は大文字と小文字を区別しないため、同じ IP アドレスからの ``alice`` と ``Alice`` は 1 つの回数として数えられます。認証とログに使われるユーザー名は、入力されたままです。
拒否されたときは正しいパスワードでもログインできず、画面にはパスワードを間違えたときと同じメッセージが表示されます。ログインに成功すると、その試行が使った枠は戻ります。
パスワードを間違える可能性のあるスクリプトや、同じ IP アドレスを共有する多数の利用者がいる環境では、この制限を考慮してください。

リバースプロキシが ``X-Forwarded-For`` を別の行として追加する場合（HAProxy の ``option forwardfor`` など）、15.11 はすべての行を読んで右端から信頼するプロキシではない最初のアドレスをクライアントの IP とします（:doc:`../config/rate-limiting`）。15.9 までは 1 行目（クライアントが送った値）だけを読むため、クライアントが回数制限に使われるアドレスを選べました。

クロール設定のパーミッションの (deny)
-------------------------------------

クロール設定などのパーミッション欄に ``(deny) {user}name`` のように ``(deny)`` の後に空白を入れて書くと、15.9 では拒否として保存されず、空白付きの文字列がそのまま保存されました。さらに、その設定を編集画面で開いて更新すると、許可（``{user}name``）に変わりました。
15.11 ではこのような記述を変換して保存することはしません。管理画面と管理 API は、``(deny)`` や ``(allow)`` の後ろ、または ``{user}``、``{group}``、``{role}`` の前に空白がある記述を受け付けず、パーミッション欄にエラーを表示します。空白を入れずに ``(deny){user}name`` または ``(allow){user}name`` の形で記述してください。``{user}``、``{group}``、``{role}`` のいずれも伴わない ``(deny)`` の行は保存されません。

15.9 以前に保存した設定は自動では直りません。管理画面にはその記述が保存されたまま、先頭に空白が付いた形で表示され、そのまま保存すると上記のエラーになります。``(deny)`` を使っているクロール設定のパーミッション欄を確認し、該当する行を ``(deny){user}name``\ （または ``(allow){user}name``）の形で入力し直して保存してから再クロールしてください。

監査ログの制御文字
------------------

LTSV 形式では、フィールドの値に含まれるすべての制御文字と、Unicode の行区切り（NEL・LS・PS）が空白に置き換わります（タブはアンダースコア）。入力された利用者名で 2 件目のレコードを始めることはできません。15.9 が置き換えていたのは CR と LF だけでした。

ACL から読み取るファイルのロール
--------------------------------

ACL を持つファイルシステム（NTFS など）上のローカルファイル（``file:`` の URL）をクロールし、``file.role.from.file`` が既定の ``true`` のままの場合、15.9 は、ファイルのすべての ACL エントリーを、エントリーの種類や権限にかかわらず、その文書を読めるロールにしていました。そのため、読み取りを拒否されたユーザーや、書き込みだけを許可されたユーザーも、インデックスされた文書の閲覧者になっていました。

15.11 は、各エントリーの種類と権限を確認します。

- データの読み取り（``READ_DATA``）を含む ALLOW エントリーは、従来どおり、そのユーザーまたはグループにロールを与えます。
- ``READ_DATA`` を含む DENY エントリーは、拒否ロール、つまり ``role.search.denied.prefix``\ （既定は ``D``）を前に付けたロールを与えます。SMB クロールが使う接頭辞と同じです。検索では、そのユーザーまたはグループに対して文書が表示されなくなります。
- AUDIT と ALARM のエントリー、および ``READ_DATA`` を含まないエントリーは無視されます。

POSIX 権限を持つファイルシステムでは、15.10 まではファイルの所有者とグループに、読み取り権限の有無にかかわらずロールを与えていました。15.11 は、所有者の読み取り権限がある場合だけ所有者に、グループの読み取り権限がある場合だけグループにロールを与えます。その他（others）の権限は、従来どおりロールになりません。

文書は、再度クロールされるまで、インデックスされたときのロールを保持します。すでにある文書に新しい規則を適用するには、ファイルクロールをもう一度実行してください。ロールが変わるファイルは差分クロールでも取得し直されるため、「最終更新日時の確認」は有効のままで構いません。

LDAP のロール OU とネストされたグループ
---------------------------------------

|Fess| が LDAP / Active Directory のユーザーの権限を解決するとき（:doc:`../config/ldap-integration` を参照）、グループエントリーの DN によって、そのエントリーがロール（権限の接頭辞は ``role.search.role.prefix``、既定は ``R``）になるか、グループ（``role.search.group.prefix``、既定は ``2``）になるかが決まります。15.9 までは、DN のどこかに ``ou=role`` というテキストが含まれていればロールとして扱われたため、``OU=Roles-Requests`` や ``OU=RoleOwners`` の下のエントリーもロールになっていました。

15.11 は DN を解析し、``ou`` の要素のいずれかがちょうど ``Role`` または ``Roles`` である（大文字小文字は区別しません）場合だけ、そのエントリーをロールとして扱います。それ以外のエントリーはすべてグループです。DN を解析できないエントリーもグループです。

そのため、``OU=Roles-Requests`` のような OU の下のエントリーは、ロールの権限名ではなくグループの権限名（``Rname`` ではなく ``2name``）になり、古い権限名を持つ文書は、これらのグループのユーザーに一致しなくなります。このような OU を利用していた場合は、エントリーを ``OU=Role`` または ``OU=Roles`` に移すか、古い権限名を使っている権限設定を更新し、もう一度クロール（または再インデックス）してください。

``ldap.group.filter`` を設定している場合（既定は空です）、|Fess| はこのフィルターで、ユーザーのグループを含むグループ（ネストされたグループ）を検索します。15.9 までは、ユーザーのグループの DN をエスケープせずにこのフィルターへ入れていました。``CN=Sales\, EMEA,...`` のカンマのようにエスケープされた文字を含む DN には一致しないため、そのグループのネストされたグループはエラーも出ずに取得されず、LDAP フィルターで特別な意味を持つ文字を含む DN はフィルターそのものを変えてしまいました。15.11 は DN をエスケープします（RFC 4515）。そのようなグループのネストされたグループも取得されるようになり、該当するユーザーはそれらのグループの権限も持つようになります。

cipher を設定していない場合のリクエストのロール
-----------------------------------------------

``fess.xml`` の ``roleQueryHelper`` コンポーネントに ``parameterKey``、``headerKey``、``cookieKey`` を設定すると、|Fess| はリクエストのパラメーター、ヘッダー、Cookie からユーザーのロールを読み取ります。値は、``encryptedParameterValue``、``encryptedHeaderValue``、``encryptedCookieValue`` を ``false`` にしない限り、暗号化されていることが前提です（3 つとも既定は ``true`` です）。

15.9 までは、暗号化されていることが前提の値でも、``cipher`` が設定されていなければ平文として読み取られたため、どのクライアントでもロールの一覧を送ることができました。15.11 はそのような値を無視し、起動後に 1 回だけ ``fess.log`` へ警告を出力します。フラグが ``false`` の値は従来どおりそのまま読み取られ、``cipher`` が設定されていれば従来どおり復号されます。

``roleQueryHelper`` でキーを設定しているのに ``cipher`` を設定していない場合は、``cipher`` を設定して暗号化した値を送るか、暗号化せずに送る値のフラグを ``false`` にしてください。同梱の ``fess.xml`` ではこれらの設定がコメントアウトされているため、既定の構成は影響を受けません。

プラグイン開発者向けの変更
--------------------------

次の変更は、``fess-crawler`` のクラスを使うプラグインに影響します。そのようなプラグインは 15.11 向けに再ビルドしてください（:ref:`upgrade-plugin-versions` を参照）。

- ``ExtractData`` は Tika のインターフェース（``TikaCoreProperties``、``HttpHeaders`` など）を実装しなくなりました。文字列定数 ``CONTENT_TYPE`` と ``CONTENT_ENCODING`` は ``ExtractData`` 自身が定義します。``RESOURCE_NAME_KEY`` は従来どおり ``"resourceName"`` です。
- ``TikaExtractor.setTikaConfig`` と、``fess.xml`` の ``tikaConfig`` コンポーネントを削除しました。
- ログレベルが ``debug`` のとき、``CrawlJob`` はクローラーに ``-Dorg.apache.tika.service.error.warn=true`` を渡さなくなりました。Tika 4 がこの値を読まないためです。

15.11 の ``WEB-INF/lib`` には、15.9 に含まれていた次のライブラリも含まれなくなりました。これらは Tika 3 のモジュールが引き込んでいたもので、15.11 が使う Tika 4 のモジュールは依存していません。15.11 の WAR のクラスはこれらを参照していません。

- 含まれなくなったライブラリは、JAXB（``jakarta.xml.bind-api``、``jaxb-core``、``jaxb-runtime``、``txw2``、``istack-commons-runtime``）、``jempbox``、``xmpbox``、``juniversalchardet`` です。``jakarta.activation-api`` と ``angus-activation`` は引き続き含まれます。
- プラグインがこれらのライブラリのクラスを使う場合は、ライブラリをプラグインの JAR に含めてください（たとえば Maven Shade Plugin で同梱します）。プラグインは WAR が提供するクラスには依存できますが、他のプラグインのクラスには依存できず、15.11 の WAR はこれらを提供しません。``WEB-INF/lib`` のクラスは ``WEB-INF/plugin`` のクラスより先に解決されるため、WAR に無いライブラリを同梱しても重複しません。
- プラグインが影響を受けるかどうかは、必要とするクラスが 15.11 の ``WEB-INF/lib`` の JAR に含まれているかで確認できます。削除されたクラスを使う処理は、たとえば ``NoClassDefFoundError`` で実行時に失敗します。これらのクラスを使わない処理には影響しません。

``PasswordHashHelper`` を拡張しているプラグインやカスタマイズは変更が必要です。public 定数 ``BCRYPT_PREFIX`` と ``BCRYPT_MAX_PASSWORD_BYTES`` 、protected メンバー ``getEncoders`` 、 ``ID_BCRYPT`` 、 ``parseBcryptCost`` 、 ``resolveBcryptCost`` 、 ``getDummyBcryptHash`` を削除しました。BCrypt 固有の処理は ``BcryptPasswordEncoder`` （ ``MAX_PASSWORD_BYTES`` を持ちます）に移り、内部の ``PasswordEncoder`` インターフェースは public な ``org.codelibs.fess.crypto.password.PasswordEncoder`` になりました（ :ref:`webapp-plugin-password-encoder` を参照）。

15.9 向けにビルドされたプラグイン
---------------------------------

15.9.0 向けにビルドされたプラグインは、再ビルドしなくても 15.10 の war で導入・起動・クロールができることを確認しています。ただしこれは確認した結果であり、互換性の保証ではありません。 ``fess-crawler`` のクラスを使うプラグインは、「プラグイン開発者向けの変更」のとおり再ビルドが必要です。

それでもプラグインは 15.11 のものに入れ替えてください（ :ref:`upgrade-plugin-versions` ）。 ``bin/fess-setup check`` は、15.9.0 のプラグインの jar を「別のリリース向けにビルドされている」として FAIL と報告し、 ``upgrade plugins`` を案内します。

特に、 ``fess-storage-s3`` と ``fess-storage-gcs`` の 15.9.0 の jar を残さないでください。15.9.0 のこれらのプラグインは、ストレージの一覧取得に失敗してもエラーを返しません。そのため、ストレージに到達できない場合、認証が正しくない場合、バケットが存在しない場合のいずれでも、管理 API の ``/api/admin/storage/list`` は成功を表す空の一覧 ``{"items":[],"status":0}`` を返します。15.11 のプラグインは失敗を例外として返し、15.11 はそれをエラー応答にします。古い jar が残っていると、この 15.11 の改善は効きません。

15.8 から 15.11 へのアップグレード
==================================

15.8 からアップグレードする場合、以下が互換性のない変更です。15.7 以前からアップグレードする場合も
これらがすべて当てはまります。「組み込み OpenSearch の廃止」から「既存の文書インデックスへの新しい
フィールドとかなの正規化の反映」までの各節（組み込み OpenSearch、スクリプトエンジン、S3 と SSO の
プラグイン、Index Exporter ジョブなど）と、このページの最後にある「機能別の移行作業」をすべて
読んでください。

組み込み OpenSearch の廃止
--------------------------

15.8 までは ``SEARCH_ENGINE_HTTP_URL`` を設定せずに ``bin/fess`` を起動すると、|Fess| が自身の
JVM 内で OpenSearch ノードを起動していました。15.11 ではこの構成がなくなり、検索エンジンは常に
別のサーバーになります。

``bin/fess.in.sh`` は既定で ``SEARCH_ENGINE_HTTP_URL=http://localhost:9200`` を設定します。
接続先の OpenSearch がない場合、|Fess| は起動に失敗します。 ``bin/fess-setup install opensearch``
で導入できます（Linux と Windows のみ。macOS には OpenSearch の公式配布がないため、Homebrew か
Docker を使用してください）。

また、 ``FESS_DICTIONARY_PATH`` をその OpenSearch の ``opensearch.yml`` にある ``configsync.config_path`` と一致させる必要があります。設定されていないか一致していないと、 |Fess| はインデックスを作成できません。15.11 の ``bin/fess.in.sh`` （Windows では ``bin\fess.in.bat`` ）は、 |Fess| のディレクトリの ``opensearch/`` に ``bin/fess-setup install opensearch`` で導入した OpenSearch が 1 つだけある場合に、これを自動で設定します。それ以外の OpenSearch を使う場合は、 :doc:`install-linux` または :doc:`install-windows` のとおりに設定してください。

あわせて次が廃止されました。

- ``es/`` ディレクトリ（ ``es/modules`` 、 ``es/plugins`` 、 ``es/data`` ）
- ``-Dfess.es.dir`` と ``SEARCH_ENGINE_HOME``
- ``bin/module.xml`` と ``bin/plugin.xml``
- 旧 ``elasticsearch.*`` 設定キーのフォールバック

また、OpenSearch 3 より前のバージョンに接続した場合、15.8 まではエラーログを出して起動を続行して
いましたが、15.11 では起動に失敗します。これらのバージョンは全文書を走査する処理が使う
``_shard_doc`` ソートを実装しておらず、HTTP 経由では失敗せずに応答が返らなくなるためです。

.. warning::

   組み込み OpenSearch で運用していた場合、インデックスデータは引き継げません。外部の
   OpenSearch サーバーを新しく構築し、管理画面「バックアップ」で設定を移したうえで
   再クロールしてください。バックアップに含まれるのはクロール設定・ユーザー・ログで、
   **クロール済みの文書は含まれません**。

.. note::

   15.8 のバックアップを新しい 15.11 のサーバーへ復元するときは、次の 2 点に注意してください。

   - ジョブは、サーバー上のものより新しい場合にだけ復元されます。そのため、15.8 で編集していない同梱ジョブは
     15.11 の JavaScript 版のまま残ります。15.8 で編集または作成したジョブは、保存されたスクリプトエンジン
     （同梱ジョブなら ``groovy``）のまま復元され、 ``fess-script-groovy`` プラグインがないと
     ``groovy is not found`` で失敗します。プラグインを導入するか、そのジョブを JavaScript に切り替えてください。
     どちらも :ref:`upgrade-159-script-engine` で説明しています。
   - Web 認証、クロール設定、データストア設定のパラメーターに保存されたパスワードやシークレットは
     ``app.cipher.key`` で暗号化されています。新しいサーバーの ``fess_config.properties`` に、旧環境の値を
     設定してください（ :ref:`upgrade-159-carried-over-config` を参照）。そうしないと復号できません。

Playwright クローラをプラグインへ移動
-------------------------------------

Playwright クローラと、それが使用する Node.js の実行ファイルは、配布物に含まれなく
なりました。 ``fess-15.8.0.zip``\ （457.1 MiB）では、Node.js の実行ファイルを収めた
Playwright のドライバーバンドルが 204.3 MiB を占めていました。

クロール設定の設定パラメータで ``client.crawlerClients=playwright:http://.*`` のように
Playwright クライアントを指定している場合は、プラグインと Node.js の両方を導入してください。
プラグインは管理画面の「システム > プラグイン」ページからも導入できます。 ``bin/fess.in.sh``
が Node.js の導入先を検出し、 ``PLAYWRIGHT_NODEJS_PATH`` を設定します。

::

    $ bin/fess-setup install plugin fess-crawler-playwright
    $ bin/fess-setup install nodejs

プラグインがない場合でも、そのような設定はクロールされますが、通常の HTTP クライアントが
使われるため、JavaScript によって生成されるテキストはインデックスされません。クロールジョブは
正常に終了し、障害 URL も記録されません。クロールのたびに、 ``fess-crawler.log`` にはクロール設定
ごとに 1 件、プラグイン名と上記の 2 つのコマンドを示す警告が記録されます。

Playwright で HTML ページのサムネイルを生成する ``fess-thumbnail-playwright`` プラグインも
Node.js で動作します。このプラグインを使用している場合も、 ``bin/fess-setup install nodejs``
で Node.js を導入してください。導入した Node.js は 2 つのプラグインで共用されます。

Playwright クローラも ``fess-thumbnail-playwright`` プラグインも使用していない場合、対応は不要です。

Google Cloud Storage をプラグインへ移動
---------------------------------------

Google Cloud Storage の SDK は配布物に含まれなくなり、 ``gcs://`` のクロールと ``gcs``
ストレージタイプは ``fess-storage-gcs`` プラグインから提供されます。管理画面の
「システム > プラグイン」ページ、または次のコマンドで導入してください。

::

    $ bin/fess-setup install plugin fess-storage-gcs

``crawler.file.protocols`` の既定値からも ``gcs`` が外れ、 ``file,smb,smb1,ftp`` に
なりました。プラグインを導入すると再び追加されます。導入前は、パスが ``gcs:`` で始まる
ファイルクロール設定について警告がログに記録されるだけで、何も取得できません。
アップグレードした既存インストールでは ``crawler.file.protocols`` がそのまま残るため、
パスは受け付けられますが、対応するクローラクライアントがありません。新規インストールでは
``gcs:`` が設定済みのプロトコルではないため、管理画面はそのパスの保存を拒否し、以前に
保存されたパスはローカルファイルパスとして扱われます。ストレージ画面も警告をログに記録し、
導入すべきプラグイン名を含むエラーを表示します。以前は空のファイル一覧を表示するだけでした。

Google Cloud Storage を使用していない場合、対応は不要です。Amazon S3 と S3 互換
ストレージも同じようにプラグインへ移動しました。次の節を参照してください。

Amazon S3 をプラグインへ移動
----------------------------

AWS SDK は配布物に含まれなくなり、 ``s3://`` のクロールと ``s3`` および ``s3_compat`` の
ストレージタイプは ``fess-storage-s3`` プラグインから提供されます。管理画面の
「システム > プラグイン」ページ、または次のコマンドで導入してください。

::

    $ bin/fess-setup install plugin fess-storage-s3

``crawler.file.protocols`` の既定値からも ``s3`` が外れ、 ``file,smb,smb1,ftp`` に
なりました。プラグインを導入すると再び追加されます。 ``storage.type`` の既定値は ``auto``
のままで、エンドポイントが未設定なら S3 に解決されるため、 ``s3`` を明示していなくても
プラグインを導入するまで管理画面のストレージは機能しません。 ``storage.*`` の設定値は
``WEB-INF/conf/system.properties`` にあるため残り、既存の ``crawler.file.protocols`` も
アップグレードで置き換わりません。

Amazon S3 と S3 互換ストレージを使用していない場合、対応は不要です。

SSO 認証をプラグインへ移動
--------------------------

4 種類の SSO 認証はいずれも配布物に含まれなくなり、 ``sso.type`` の値ごとに専用の
プラグインから提供されます。プラグインには必要な認証ライブラリも含まれます。 ``saml`` は
``fess-sso-saml`` 、 ``spnego`` は ``fess-sso-spnego`` 、 ``entraid`` （旧名の ``aad`` も
同じ）は ``fess-sso-entraid`` 、 ``oic`` は ``fess-sso-oidc`` です。最後の組み合わせに
注意してください。プラグイン名は ``fess-sso-oidc`` ですが ``sso.type`` の値は ``oic`` の
ままで、両者が異なるのはここ 1 か所だけです。使用するものを管理画面の
「システム > プラグイン」ページ、または次のコマンドで導入してください。

::

    $ bin/fess-setup install plugin fess-sso-saml

``sso.type`` と ``saml.*`` 、 ``spnego.*`` 、 ``entraid.*`` 、 ``aad.*`` 、 ``oic.*`` の各キーは
``WEB-INF/conf/system.properties`` にあるため、設定値はそのまま残ります。管理画面
「システム」→「全般」も 4 種類すべてを選択肢として表示し、設定欄も残ります。プラグインから
JSP を提供できないためで、この画面はプラグインが未導入であることを知らせません。

プラグインを導入するまで、 ``/sso/`` へのリクエストは SSO ログインの失敗を表示する
ログインページへリダイレクトされ、SSO でログインできません。15.11 では探した
コンポーネント名と提供元のプラグイン名を含む警告が ``fess.log`` に記録されます。
15.8 まではどのログレベルでも何も出力されませんでした。

``oic`` プラグインは、15.8 の認証機能より検証が厳しくなっています。 ``oic.token.server.url`` は HTTPS
である必要があり（ ``http`` が使えるのは ``localhost`` 、 ``127.x.x.x`` 、 ``::1`` のみです）、ID Token の ``aud`` と
``exp`` を検証します。新しいキー ``oic.issuer`` を設定した場合は ``iss`` も検証します。詳しくは
:doc:`../config/sso-oidc` を参照してください。

15.8 では ``oic.token.server.url`` に ``http`` のURLを指定でき、ホスト名の制限もありませんでした。15.11 では、Docker Composeのサービス名（``http://keycloak:8080/...`` など）や社内のホスト名への ``http`` は、同じマシンを指していても拒否されます。拒否されるとログインに失敗し、 ``fess.log`` に ``Failed to process the OpenID Connect callback: oic.token.server.url must be https`` で始まる警告が出力されます。更新する前に、トークンエンドポイントを HTTPS のURLに変更してください。

あわせて ``oic.issuer`` に、OPのDiscoveryドキュメントの ``issuer`` の値を設定することをお勧めします。設定しない場合、 ``iss`` は検証されず、起動後の最初のログインで警告が出力されます。 ``oic.issuer`` を設定しても HTTPS の規則は緩和されません。

15.11 では ID Token の ``nonce`` も検証します。認可リクエストごとに ``nonce`` を送信し、ID Token に同じ値の ``nonce`` クレームがない場合は、ログインを拒否します。OpenID Connect Core はOPに ``nonce`` をそのまま返すことを求めていますが、返さないOPではログインできなくなり、この検証を無効にする設定はありません。更新する前に、使用中のOPが ``nonce`` クレームを返すことを確認してください。また、プラグインの更新前に開始したログインは1回失敗するため、ログインをやり直してください。

SSO を使用していない場合、つまり ``sso.type`` が ``none`` または未設定の場合、
対応は不要です。

.. _upgrade-159-script-engine:

標準のスクリプトエンジンが Groovy から JavaScript に変更
--------------------------------------------------------

15.8 までは標準のスクリプトエンジンが Groovy で、 ``job.default.script`` の既定値も ``groovy``
でした。15.11 では標準のエンジンが JavaScript になり、既定値は ``javascript`` です。Groovy は
標準では組み込まれなくなり、 ``fess-script-groovy`` プラグインで提供されます。 ``scriptType``
に ``groovy`` を指定するには、このプラグインをインストールしておく必要があります。

アップグレードでは、各設定に保存されたスクリプトエンジンは変更されません。また、15.9 より前に
保存され、エンジンを記録していない設定は ``groovy`` として扱われます。プラグインがない場合、
次の設定が動作しなくなります。

- ``groovy`` として保存されたスケジュールジョブ。
  **15.8 が自動で登録したジョブもこれに該当します。**\ Default Crawler、Suggest Indexer、
  Config Reloader、Log Aggregator、Doc Purger などの同梱ジョブはすべて ``groovy`` として保存されて
  おり、15.11 は起動時にまだ存在しない同梱ジョブだけを追加するため、これらは書き換えられません。
  各ジョブはスケジュールで起動されるたびに失敗し、Default Crawler によるクロールも行われなく
  なります。同梱ジョブの多くは「ロギング」が無効なため、失敗はジョブログには残らず、
  ``fess.log`` に ``Failed to execute job`` の警告として出力されるだけです。
- 「設定パラメーター」にフィールドスクリプト（ ``field.script.<フィールド名>`` ）を書いた Web
  クロール設定とファイルクロール設定。その設定のドキュメントはすべて ``ScriptEngineException``
  で失敗して障害 URL に記録されますが、クロールジョブ自体は正常に終了します。
- 「スクリプト」を設定したデータストア設定。パラメーター名そのもの以外の値は評価できません。
  :doc:`../config/datastore/ds-overview` を参照してください。
- ドキュメントブーストのルール。そのルールは何もブーストしません。
- 「置換」が ``groovy:`` で始まるパスマッピング。そのマッピングは適用されず、URL は変更されません。

最初の起動後、 ``fess.log`` で
``Settings use the script engine groovy, which is not registered`` で始まる警告を確認して
ください。\ |Fess| は起動時に上記の設定を一度確認し、どのプラグインも提供していないエンジンを
使う設定の数を種類ごとに出力します。15.8 から引き継いだ ``fess_config.properties`` に
``job.default.script=groovy`` が残っている場合はそれも示され、この場合はアップグレード後に作成した
ジョブも Groovy を使います（ :ref:`upgrade-159-carried-over-config` を参照）。次のいずれかで
対応してください。

- プラグインをインストールして |Fess| を再起動します。保存済みの Groovy スクリプトはそのまま
  動作し、警告も出力されなくなります。プラグインは管理画面「システム」→「プラグイン」からも
  インストールできます。

  ::

      $ bin/fess-setup install plugin fess-script-groovy

- 各設定を JavaScript に移行します。Groovy だけが受け付ける構文を先に書き換えてから、
  JavaScript を選択します。

  - スケジュールジョブ: 管理画面「システム」→「スケジューラ」で「実行方法」を ``javascript``
    にします。同梱ジョブのスクリプトは、次の 2 つを除いてそのまま JavaScript として有効です。
    Thumbnail Purger は Groovy の ``long`` リテラル ``1000L`` を使っており、JavaScript では
    構文エラーになります（ ``1000`` と書きます）。Index Exporter には
    :ref:`upgrade-159-index-exporter` の変更が必要です。JavaScript では配列リテラルが Java の
    ``String[]`` へ自動的に変換されるため、Groovy 形式の ``as String[]`` は不要です。

    ::

        return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

  - Web クロール設定とファイルクロール設定: 「設定パラメーター」に
    ``config.script.type=javascript`` を追加します。
  - データストア設定: 「パラメーター」に ``script_type=javascript`` を追加します。
  - ドキュメントブーストのルール: 「スクリプト種別」を ``javascript`` にします。
  - パスマッピング: 「置換」の先頭を ``groovy:`` から ``javascript:`` に変えます。
  - ``job.default.script``: 15.8 から引き継いだ ``fess_config.properties`` で ``javascript``
    に設定します。

``crawler.default.script`` の削除
---------------------------------

``crawler.default.script`` は ``fess_config.properties`` から削除されました。設定に残していても
効果はないため、削除してください。

クロールプロトコル ``storage`` の削除
-------------------------------------

``crawler.file.protocols`` で ``storage`` は指定できなくなりました。同梱の値は
``file,smb,smb1,ftp`` です。代わりに ``s3`` を使用し、 ``storage:`` で始まるパスを
指定しているファイルクロール設定は ``s3:`` のパスへ変更してください。 ``s3`` には
``fess-storage-s3`` プラグインが必要です。

.. _upgrade-159-index-exporter:

Index Exporter ジョブが削除されたパッケージを参照
-------------------------------------------------

15.11 には ``org.opensearch`` のクラスが含まれなくなり、ジョブのスクリプトで使用するクエリビルダーは
``org.codelibs.fesen.opensearch`` の下に移りました。15.8 が Index Exporter ジョブに保存した
スクリプトは ``org.opensearch.index.query.QueryBuilders`` を参照しており、アップグレードでも
置き換えられないため、 ``fess-script-groovy`` をインストールしてもこのジョブは失敗します。
このジョブは無効かつスケジュールなしの状態で同梱されているため、影響があるのは実行している
場合だけです。管理画面「システム」→「スケジューラ」でジョブを開き、スクリプトのパッケージを
15.11 のものに変更してください。

::

    return new org.codelibs.fess.job.IndexExportJob().query(org.codelibs.fesen.opensearch.index.query.QueryBuilders.matchAllQuery()).execute()

独自に作成したスクリプトで ``org.opensearch.index.query`` を参照している場合も、同じように
変更してください。クエリの例は :doc:`../config/admin-index-export` を参照してください。

.. _upgrade-159-carried-over-config:

15.8 から引き継いだ設定ファイル
-------------------------------

ステップ 3 の ZIP 版の手順では、旧バージョンの ``fess_config.properties`` と ``bin/fess.in.sh``
をコピーします。RPM 版のアップグレードでは、変更を加えた ``/etc/fess/fess_config.properties``
がそのまま残ります（15.11 のファイルは ``fess_config.properties.rpmnew`` として併置されます）。
DEB 版でも、確認で自分のファイルを残した場合は同様です（15.11 のファイルは
``fess_config.properties.dpkg-dist`` として併置されます）。
いずれの場合も 15.11 は 15.8 の値のまま動作し、15.11 で同梱の値が変わったキーも例外ではありません。
少なくとも次のキーを確認してください。

.. list-table::
   :header-rows: 1

   * - キー
     - 15.8.0
     - 15.11
     - 15.8 の値が残った場合の影響
   * - ``job.default.script``
     - ``groovy``
     - ``javascript``
     - 管理画面「システム」→「スケジューラ」で作成するジョブの既定が ``groovy`` になり、
       ``fess-script-groovy`` プラグインがないと失敗します。
   * - ``job.template.script``
     - ``as String[]`` を含む Groovy 形式
     - JavaScript 形式
     - クロール設定から作成したジョブのスクリプトが Groovy 形式になります。
   * - ``crawler.file.protocols``
     - ``file,smb,smb1,ftp,storage,s3,gcs``
     - ``file,smb,smb1,ftp``
     - ``s3:`` や ``gcs:`` で始まるパスがプラグインなしでも受け付けられ、クロール時に警告を
       出して処理されません。 ``storage`` はサポートされなくなりました。
   * - ``search_engine.http.url``
     - ``http://localhost:9201``
     - ``http://localhost:9200``
     - ``SEARCH_ENGINE_HTTP_URL`` が設定されていない場合に使われます。15.8 からコピーした
       ``bin/fess.in.sh`` で設定していなかった場合がこれに当たり、\ |Fess| は 15.11 で廃止された
       組み込み OpenSearch のポートである 9201 で OpenSearch を探します。
   * - ``jvm.crawler.options``\ 、\ ``jvm.thumbnail.options``
     - ``-Djcifs.smb.client.*``\ 、\ ``-Djcifs.smb1.smb.client.*``
     - ``-Djcifs.client.*``
     - SMB のタイムアウトが jcifs の既定値のままになります。 :ref:`upgrade-159-jcifs` を
       参照してください。
   * - ``response.headers``
     - ``text/html=Content-Security-Policy: reflected-xss block`` の行を含む
     - その行なし
     - ログイン画面や管理画面など、\ |Fess| 自身が描画するページのレスポンスに、ブラウザーが認識しない
       ``Content-Security-Policy: reflected-xss block`` ヘッダーが付き、ブラウザーのコンソールに
       ``Unrecognized Content-Security-Policy directive 'reflected-xss'`` が出ます。このヘッダーは
       何も制限しません。次の段落のとおり、その行を削除してください。
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - 名前が ``passphrase`` で終わるパラメーター（たとえばデータストア設定の ``ssh.passphrase``）が
       平文で保存されます。古いパターンは大文字小文字を区別するため、 ``client.proxyPassword`` や ``client.secretKey`` のようなパラメーターも同様です。すでに保存されている値は、15.11 のパターンで設定を保存し直すまで平文のままです。
   * - ``index.backup.log.targets``
     - ``click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - ``chat_log.ndjson,click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - 「システム情報」→「バックアップ」ページに ``chat_log.ndjson`` が表示されません。
   * - ``index.export.exclude.fields``
     - ``cache``
     - ``cache,tag,content_chunk_vector``
     - ユーザータグを保持する ``tag`` フィールドと、チャンクのベクトルを保持する ``content_chunk_vector`` フィールドが、
       Index Export ジョブが書き出すファイルから除外されません。
   * - ``crawler.default.script``\ 、\ ``theme.allowed.archive.extensions``\ 、
       ``theme.assets.cache.max.age``\ 、\ ``theme.assets.precompressed``\ 、
       ``rag.chat.message.max.length``\ 、\ ``supported.uploaded.js.extentions``\ 、
       ``supported.uploaded.css.extentions``\ 、\ ``supported.uploaded.media.extentions``\ 、
       ``supported.uploaded.files``\ 、\ ``online.help.name.design``
     - あり
     - 削除
     - 効果はありません。削除してください。

``response.headers`` の同梱の値には、15.0 から 15.8 まで ``text/html=Content-Security-Policy: reflected-xss block``
の行があります。 ``reflected-xss`` は Content-Security-Policy の初期の草案にあったディレクティブで、現在の
ブラウザーは認識しないため、このヘッダーは何も制限せず、コンソールにエラーを出すだけです。15.11 は同梱の値から
この行を削除しました。 ``X-XSS-Protection`` と ``X-Frame-Options`` の行は変わりません。15.8 から引き継いだ
``response.headers`` にはこの行が残るため、 ``fess_config.properties`` の ``response.headers`` から、次の行だけを
削除してください。各行の末尾の ``\n\`` は値が次の行に続くことを表すため、行ごと削除すれば、ほかの行はそのまま
使えます::

    text/html=Content-Security-Policy: reflected-xss block\n\

``response.headers`` を ``-Dfess.config.response.headers`` で指定している場合は、その値から同じ項目を削除してください。

15.8 からコピーした ``bin/fess.in.sh`` には、15.11 のファイルにある次の 2 点もありません。
15.11 は ``SEARCH_ENGINE_HTTP_URL`` に ``http://localhost:9200`` を設定しますが、15.8 のファイルは
自分で設定しない限り未設定のままです。また、 ``bin/fess-setup install nodejs`` で導入した
Node.js を検出しないため、 ``PLAYWRIGHT_NODEJS_PATH`` を自分で設定しない限り、Playwright
系のプラグインは Node.js を見つけられません。

どちらのファイルも丸ごとコピーするのではなく、15.11 に同梱のファイルを元にして、変更した値を
再適用してください。変更した値は ``diff`` で確認できます::

    $ diff /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/fess_config.properties
    $ diff /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/fess.in.sh

RPM 版では、同じように ``/etc/fess/fess_config.properties`` と
``/etc/fess/fess_config.properties.rpmnew`` を、DEB 版では
``/etc/fess/fess_config.properties.dpkg-dist`` を比較してください。DEB 版のアップグレードでは、
編集していない ``fess_config.properties`` は 15.11 のファイルに置き換えられるため（ステップ 3 を参照）、
15.11 の値から始まります。

``app.cipher.key`` は、15.11 で変わっていなくても必ず引き継ぐ必要がある値です。Web 認証、クロール設定、
データストア設定のパラメーターに保存されたパスワードやシークレットを暗号化する鍵だからです。アップグレード先や
復元先の環境では、データを保存した環境と同じ ``app.cipher.key`` を使う必要があります。バックアップと一緒に鍵も引き継いでください。

別の鍵で動作していると（同梱の ``fess_config.properties`` を使った場合や、別の鍵を使うサーバーへバックアップを
復元した場合など）、保存された値を復号できず、 ``fess-crawler.log`` に ``CipherFailureException`` が記録され、
そのような設定はクロールされません。

飛ばされるのは復号できない値を持つ設定だけで、同じクロールの対象になっているほかの設定は索引されます。
Web・ファイルのクロール設定が飛ばされた場合、ほかの設定をクロールした後にクロールジョブは失敗します。
データストア設定が飛ばされても、ジョブは失敗しません。どちらの場合も、飛ばされた設定の名前と ID がジョブログに記録されます。
``CipherFailureException`` のメッセージには、
その設定の種類・名前・ID と、復号できなかったパラメーターのキーが示され、 ``app.cipher.key`` が保存したときの鍵と
異なる可能性があることも書かれています（暗号化された値と鍵そのものは出力されません）。 ``app.cipher.key`` を元の値に戻してください。

意図して ``app.cipher.key`` を変更する場合は、変更後に、保存されている秘密の値を入力し直してください。暗号化された値を持つ
Web・ファイルのクロール設定、Web 認証・ファイル認証、データストア設定をそれぞれ編集画面で開き、 ``{cipher}`` で始まる
パラメーターの値をすべて平文の値に置き換えます。1 つでも残っていると保存は失敗し、「データの更新に失敗しました。」と
``Failed to decrypt a parameter: key=...`` でそのキーが示されます。Web 認証とファイル認証では、パスワードも入力し直してください。
画面ではパスワード欄が空欄になり、「保存されたパスワードを現在の app.cipher.key で復号できません。パスワードを入力し直してください。」と
表示されます。「全般」画面の LDAP 管理者のパスワード（Bind DN のパスワード）も入力し直してください。これは ``system.properties`` に
``{cipher}`` の値として暗号化して保存されています。保存に失敗した後は、エラーの画面から送信し直すのではなく、編集画面を開き直してください。保存すると |Fess| が
新しい鍵で値を暗号化し、次のクロールでそれが復号されます。ログインしているユーザーのユーザーコードは、ユーザー ID を ``app.cipher.key`` で
暗号化したものなので、変更後はログインしているユーザーに新しいユーザーコードが付きます。古いユーザーコードで記録されたデータ
（お気に入りや検索ログなど）は、新しいユーザーコードとは結び付きません。

設定は、削除して作り直すのではなく、その場で編集してください。作り直したクロール設定には新しい ID が付きますが、
その Web 認証・ファイル認証とリクエストヘッダー、その ID を指定したスケジュールのジョブ、インデックスされた文書（その ``config_id`` ）は
古い ID を参照しています。Web クロール設定を削除すると、その認証とリクエストヘッダーも削除されます。

.. note::

   15.9 の |Fess| は、Web 認証とファイル認証の ``password`` も ``app.cipher.key`` で暗号化して保存するため、
   バックアップの ``fess_basic_config.bulk`` と ``fess_config.bulk`` には暗号化された値が含まれます。
   このようなバックアップは、同じ ``app.cipher.key`` を使う環境に復元してください。鍵が異なると、元の鍵を設定するまで、
   これらの認証情報を使うクロールはエラーで失敗します。15.9 より前のバックアップには平文で含まれており、そのまま使えます
   （詳細は :doc:`../admin/backup-guide` を参照）。

.. _upgrade-159-jcifs:

SMB のタイムアウトは jcifs 3 のプロパティ名を使用
-------------------------------------------------

SMB ファイルサーバーのクロールに |Fess| が使用する jcifs は、バージョン 3 でプロパティ名を
変更しました。 ``jcifs.smb.client.*`` は ``jcifs.client.*`` になり、SMB1 用の
``jcifs.smb1.smb.client.*`` も同じプロパティに統合されました。15.8 までの ``jvm.crawler.options``
と ``jvm.thumbnail.options`` は旧名を渡しており、jcifs はそれを読まないため、SMB のクロールは
jcifs の既定値で動作していました。15.11 は新しい名前を渡します。

::

    -Djcifs.client.responseTimeout=30000
    -Djcifs.client.soTimeout=35000
    -Djcifs.client.connTimeout=60000
    -Djcifs.client.sessionTimeout=60000

そのため、接続タイムアウトとセッションタイムアウトが初めて有効になり、jcifs の既定値の 35 秒から
60 秒に延びます。応答しない SMB サーバーに対して、クロールは最大 60 秒待つようになります。
応答タイムアウトとソケットタイムアウトは jcifs の既定値と同じ値のため、変わりません。

これらのタイムアウトを変更していた場合は、両方のオプションで名前を変更してください。旧名のままでは
15.8 でも効果はありませんでした。15.8 から引き継いだ ``fess_config.properties`` には旧名が残り、
jcifs の既定値のままになります。

効果のなかった 4 つのプロパティの削除
-------------------------------------

次のキーは ``fess_config.properties`` から削除されました。\ |Fess| はこれらをこのファイルから
読み込んでいなかったため、これまでと同様、この名前で残した値に効果はありません。

- ``theme.allowed.archive.extensions``
- ``theme.assets.cache.max.age``
- ``theme.assets.precompressed``
- ``rag.chat.message.max.length``

``rag.chat.message.max.length`` による上限は引き続き有効ですが、システムプロパティとして
読み込まれます。 :doc:`../config/rag-chat` のとおり、 ``app/WEB-INF/conf/system.properties``
または ``-Dfess.system.rag.chat.message.max.length`` で設定してください。

.. _upgrade-159-static-theme:

検索画面はテーマに
----------------------

別のテーマを選んでいない限り、検索画面は |Fess| に同梱のテーマ ``standard`` で表示されます。
対象は ``/`` 、 ``/search`` 、 ``/advance`` 、 ``/help`` 、 ``/profile`` 、 ``/cache`` 、 ``/chat`` と
エラーページです。15.8 までは、既定のテーマを設定していなければ、これらのページは JSP でした。

この切り替えはアップグレードでも起こります。既定のテーマを設定したことのない 15.8 の環境では
``system.properties`` に ``theme.default`` が無いため、アップグレード後はテーマで表示されます。
設定ファイルには何も書き込まれず、ログにも何も出ません。JSP の検索画面に戻す設定はありません。
15.8 で既定のテーマを設定していた場合、その設定は引き継がれます。そのテーマは 15.11 向けのビルドを
インストールしてください（ ``bin/fess-setup install theme <name>`` ）。インストールされていないテーマを
既定に指定していると、 ``fess.log`` に警告を出して ``standard`` で表示します。

管理画面の「ページのデザイン」や JAR テーマプラグインで検索画面の JSP、CSS、画像を変更していた場合、
その変更は表示されなくなります。変更はテーマで行ってください。同梱のテーマを複製して変更するか
（ :ref:`theme-customize-bundled` を参照）、公開されているテーマを管理画面の「システム」>「テーマ」または
``bin/fess-setup install theme <name>`` でインストールします。仮想ホストごとの見た目は、仮想ホスト名と
同じ名前のテーマで変えます（ :doc:`../config/security-virtual-host` を参照）。

次の 2 つも無くなりました。

- 仮想ホストごとのログイン画面。15.8 までは「システム」>「全般」を保存すると、ログイン画面を含む
  JSP が ``WEB-INF/view/<仮想ホスト名>/`` にコピーされ、仮想ホストごとに編集できました。15.11 は
  このコピーを作りません。ログイン画面（ ``/login/`` ）は引き続き JSP ですが、すべての仮想ホストで
  共通の ``WEB-INF/view/admin/login/`` のものが表示されます。以前にコピーされた JSP は使われません。
- JAR テーマプラグイン（ ``fess-theme-*`` ）。インストールしても種類 ``jar`` の汎用 JAR として
  置かれるだけで、画面は変わりません。残っている JAR は「システム」>「プラグイン」ページ、または
  ``bin/fess-setup remove plugin <name>`` で削除できます（ :doc:`../dev/theme-development` を参照）。

15.8 で JSP の検索結果に独自のフィールドを表示していた場合は、 ``query.additional.response.fields``
に加えて ``query.additional.api.response.fields`` にも同じフィールドを追加してください。テーマは
検索結果を ``/api/v2/search`` から取得します。 ``query.additional.response.fields`` は検索エンジンから
取得するフィールドを追加するだけで、この API が応答に含めるのは ``query.additional.api.response.fields``
に列挙されたフィールドだけです（ :doc:`../config/search-advanced` を参照）。そのフィールドを表示するように
テーマも変更してください。

クライアントから見た変化
~~~~~~~~~~~~~~~~~~~~~~~~

エラーは、要求された URL のまま、実際の HTTP ステータスで返るようになりました。ブラウザ
（ ``Accept`` ヘッダーに ``text/html`` を含むリクエスト）にはテーマのエラーページを、それ以外の
クライアントには ``Not Found.`` のような 1 行の ``text/plain`` を返します。15.8 までは、ほとんどの
エラーが ``/error/...`` のページへの ``302`` リダイレクトになり、そのページが ``200`` を返していました。
監視、ヘルスチェック、 ``Location`` ヘッダーをたどるクライアントや ``/error/`` の URL を前提とする
クライアントを見直してください。

.. list-table::
   :header-rows: 1

   * - リクエスト
     - 15.8 まで
     - 15.11
   * - パラメーターが欠けた、または存在しない文書に対する ``/go/``
     - ``200`` 、または ``/error/`` への ``302``
     - ``400`` または ``404``
   * - パラメーターが欠けた、未知の文書に対する、またはサムネイルの無い ``/thumbnail/``
     - ``200`` または ``302``
     - ``400`` または ``404``
   * - 設定した SSO の種類が扱わない ``/sso/metadata`` と ``/sso/logout``
     - ``/error/badrequest/`` への ``302``
     - ``400``
   * - ``/api/v1/*`` 、 ``/json`` 、および存在しない URL
     - ``/error/notfound/`` への ``302``
     - ``404``
   * - 捕捉されない例外（管理 API を含む）
     - ``/error/systemerror/`` への ``302``
     - ``500`` 。本文は ``System Error.`` （JSON ではありません）
   * - ``/error/notfound/`` 、 ``/error/badrequest/`` 、 ``/error/systemerror/`` そのもの
     - ``200``
     - ``404`` 、 ``400`` 、 ``500``

``login.required=true`` のとき、検索系のページは未ログインのユーザーをリダイレクトしなくなりました。
ページはテーマとともに ``200`` を返してログインを求め、その裏のデータの方を拒否します。 ``/health`` 、
``/auth/*`` 、 ``/ui/config`` 以外の ``/api/v2/`` のエンドポイントは、 ``/api/v2/search`` を含め、ログインするまで
``401`` を返します。 ``/go/`` 、 ``/thumbnail/`` 、 ``/osdd`` は従来どおりログインへ
リダイレクトします。未ログインで ``/`` にアクセスしたときのリダイレクトを確認している監視は、
``/api/v2/search`` が ``401`` を返すことを確認するように変えてください。

検索画面は ``/api/v2/search`` を使って検索するため、検索ログは ``/search`` へのリクエストではなく
この API の呼び出しで記録されます。JavaScript を実行しないクライアントには、検索結果の無いページが
返ります。

検索画面の HTML には ``X-Frame-Options: DENY`` と、 ``frame-ancestors 'none'`` を含む
``Content-Security-Policy`` が付き、他のページのフレームには表示されません。15.8 の JSP の検索画面は
``response.headers`` の既定値により ``X-Frame-Options: SAMEORIGIN`` で、同じオリジンのページの ``iframe`` に\
表示できました。検索画面を同じオリジンの ``iframe`` に埋め込んでいる場合は、 ``fess_config.properties`` の
``theme.index.frame.ancestors`` （既定値 ``'none'`` ）に ``'self'`` を設定してください。別のオリジンから\
埋め込むときは、そのオリジンを指定します（ :doc:`../dev/theme-development` を参照）。

管理画面の「ページのデザイン」を削除
------------------------------------

管理画面の [システム > ページのデザイン] を削除しました。検索画面の JSP、CSS、画像を管理画面から
編集することはできません。検索画面の見た目はテーマで変更してください（ :ref:`theme-customize-bundled`
を参照）。

次のキーも ``fess_config.properties`` から削除しました。この名前で残した値は使われません。

- ``supported.uploaded.js.extentions``
- ``supported.uploaded.css.extentions``
- ``supported.uploaded.media.extentions``
- ``supported.uploaded.files``
- ``online.help.name.design``

``admin-design`` と ``admin-design-view`` のロールは、何の権限も与えなくなりました。これらのロールだけを
持つユーザーは、ログインすると管理画面ではなく検索画面に移動します。

``api.access.token.required`` の削除
------------------------------------

``api.access.token.required`` は ``fess_config.properties`` から削除されました。15.8 から引き継いだ
``fess_config.properties`` に残っている場合も含め、この名前の値は効果がありません。 ``true`` にすると、
ログインしていないユーザーからの API リクエストをすべて拒否していました。検索画面は
``/api/v2/search`` を使って検索するようになったため、この設定では匿名ユーザーに結果のない検索画面が
表示されることにもなります。

``true`` に設定していた環境では、匿名ユーザーからの API リクエストにも、検索画面と同じくゲストのロールで
応答するようになります。匿名ユーザーに検索させない場合は ``login.required=true`` を設定してください。
アクセストークンの動作は変わりません。登録済みのアクセストークンを付けたリクエストにはそのトークンの
権限が与えられ、未登録または期限切れのトークンを付けたリクエストは拒否されます。

.. _upgrade-159-api-requests:

API が拒否するようになったリクエスト
------------------------------------

15.8 では受け付けられていた次のリクエストを、15.11 は拒否します。15.8 向けに作ったクライアントやスクリプトが\
送っていないか確認してください。管理 API の拒否は HTTP ``400`` で、本文の ``status`` は ``1`` です。

.. list-table::
   :header-rows: 1

   * - リクエスト
     - 15.8
     - 15.11
   * - ``/api/v2/search`` に ``facet.field`` または ``facet.query`` と一緒に、 ``0`` 以下の ``facet.size`` 、\
       または整数でない ``facet.size`` ・ ``facet.minDocCount`` を指定する
     - ``200`` 。ただし ``record_count`` が ``0`` で ``partial`` が ``true`` の空の結果
     - ``400`` （ ``invalid_request`` ）。 ``facet.size`` は ``1`` 以上です
   * - ``track_total_hits=false`` を指定する。 ``query.track.total.hits`` を ``false`` にしている場合は\
       すべての検索が対象です
     - ``200`` 。ただし検索結果が 0 件
     - 検索が拒否されます（ ``/api/v2/search`` は ``400`` で ``invalid_request`` ）。 ``true`` と正の整数は\
       従来どおりです
   * - 管理 API の辞書（ ``mapping`` ・ ``kuromoji`` ）に、既にある項目と重複する項目を登録・更新する
     - 保存されます。辞書を読み込むときに失敗し、検索できなくなる原因になります
     - ``400``
   * - 管理 API の ``kuromoji`` 辞書に、 ``token`` が空白を含む項目や、 ``segmentation`` と ``reading`` で\
       空白区切りの語の数が異なる項目を登録・更新する
     - 保存されます。上と同じく、辞書を読み込むときに失敗します
     - ``400``
   * - ``DELETE /api/admin/searchlist/doc/{doc_id}`` で、何も削除されなかった場合（存在しない ``doc_id`` 、\
       または文書一覧が返す ``_id`` のように ``doc_id`` でない値）
     - ``200`` （ ``status`` は ``0`` ）。文書は削除されません
     - ``400``
   * - 管理 API のユーザーの ``roles`` ・ ``groups`` に、ロール名・グループ名を指定する
     - 保存されますが、指定した名前はロールとして働きません。名前によっては、そのユーザーの読み込みに失敗します
     - ``400`` 。ロール・グループの ID（ ``GET /api/admin/role/settings`` ・ ``GET /api/admin/group/settings`` の
       ``id`` ）を指定します
   * - 管理 API のユーザーに、パスワードポリシー（ ``password.min.length`` の既定値 ``8`` など）に反する\
       パスワードを設定する。作成時にパスワードを省略する。 ``confirm_password`` を送り、 ``password`` と\
       一致しない
     - 保存され、そのパスワードでログインできます
     - ``400``
   * - ``GET /api/admin/log/file/{id}`` で、ログファイルとして許可されない名前（ ``.log`` ・ ``.log.gz`` で終わらない名前など）や、ログのディレクトリにないファイルを指定する
     - 許可されない名前は ``200`` で空のレスポンス
     - ``400``
   * - 管理 API の ``mapping`` 辞書に、 ``output`` を省略した項目を登録・更新する
     - ``200`` （ ``id`` は ``0`` ）。何も保存されません
     - ``400``
   * - ストレージにアクセスできないときの ``GET /api/admin/storage/list`` （ストレージクライアントのプラグインが導入されていない場合を含む）
     - ``200`` （ ``status`` は ``0`` ）。空の一覧
     - ``400`` 。 ``message`` に原因が入り、プラグインがない場合は導入するプラグインが示されます
   * - ログインフォーム（ ``POST /login/login`` ）で、同じ IP アドレスから、または同じ IP アドレスから同じユーザーに対して、ログインを短時間に繰り返し失敗する
     - 制限なし
     - IP 単位または IP とユーザーの組ごとの上限（ ``theme.api.login.rate.limit.per.ip.per.minute`` ・ ``theme.api.login.rate.limit.per.user.per.minute`` ）を超えると、その IP アドレス（ユーザー単位の上限の場合は、その IP アドレスからのそのユーザー）からのログインは、正しい資格情報でも ``theme.api.login.lockout.seconds`` 秒間拒否されます。応答は資格情報が誤っているときと同じログインエラーです。上限とロックアウトは ``/api/v2/auth/login`` と共有されます（ :doc:`../api/api-auth` を参照）リバースプロキシの背後で、そのアドレスが ``rate.limit.trusted.proxies`` に含まれていない場合、すべてのクライアントが 1 つのアドレスとして数えられ、失敗が続くと全ユーザーがログインできなくなります。プロキシのアドレスを ``rate.limit.trusted.proxies`` に追加してください（ ``X-Forwarded-For`` が信頼されないピアから届くと、 ``fess.log`` に警告が一度出力されます）。

``/api/v2/documents/all`` の各行から ``score`` がなくなりました。15.8 では各文書に検索スコアが付いていましたが、
15.11 は全件の取得を point in time と ``search_after`` で行うため、スコアは付きません。旧 API プラグインの
``/json?type=scroll`` ・ ``/api/v1/documents/all`` も同じです。 ``score`` を読むスクリプトは、値がない場合を\
扱えるようにしてください。

管理 API のファイルのアップロード（辞書 6 種類、 ``badword`` 、 ``elevateword`` 、 ``storage`` ）は、 ``POST`` で\
受け付けます。15.8 の文書は ``PUT`` を案内していましたが、 ``multipart/form-data`` の ``PUT`` ではファイルが\
届かず、15.8 でも 15.11 でも「ファイルが必要です」という検証エラーになります。 ``PUT`` のエンドポイントは\
残っていますが、アップロードには ``POST`` を使ってください。

次の変更は、リクエストの拒否ではありませんが、API や管理画面を使うスクリプトやクライアントに影響する場合があります。

- 管理 API の ``webauth`` ・ ``fileauth`` の取得（ ``/api/admin/webauth/settings`` ・ ``/api/admin/webauth/setting/{id}`` と、 ``fileauth`` の同じエンドポイント）は、保存されているパスワードを返さなくなりました。 ``PUT`` でパスワードを省略するか空にすると、保存されているパスワードが残ります。空でないパスワードを送ると置き換えられます。
- ログインしているユーザーは、リクエストに含まれる ``userCode`` パラメーターや Cookie ではなく、セッションで識別されます（お気に入りの API など）。匿名のリクエストは、従来どおりリクエストに含まれる ``userCode`` パラメーターや Cookie を使いますが、ログインしているユーザーのコードは無視され、そのクライアントには専用の ID が割り当てられます。
- 管理画面の「検索」と「クロール情報」の「すべて削除」には、編集ロール（ ``admin-searchlist`` ・ ``admin-crawlinginfo`` ）が必要です。表示ロール（ ``-view`` が付くロール）だけを持つユーザーのリクエストは拒否されます。
- ``fess.xml`` の ``roleQueryHelper`` で ``parameterKey`` ・ ``headerKey`` ・ ``cookieKey`` を有効にしたのに ``cipher`` を設定せず、値の暗号化のフラグ（ ``encryptedParameterValue`` ・ ``encryptedHeaderValue`` ・ ``encryptedCookieValue`` ）が既定値の ``true`` のままの場合、15.8 は値を暗号化されていないロール情報として読んでいました。15.11 はその値を無視し、警告を一度ログに出力します。暗号化した値を使うなら ``cipher`` を設定し、暗号化していない値を受け取る意図なら、フラグを ``false`` にしてください。
- Content-Type に、JVM が認識しない文字コード（ ``charset=nope`` など）を指定したリクエストは、文字コードの指定がないものとして処理されます。以前は ``/api/v2/search`` が ``500`` （ ``internal_error`` ）を返していました。
- ``kuromoji`` ・ ``mapping`` ・ ``stemmeroverride`` ・ ``synonym`` の辞書をアップロード・ダウンロードする管理 API が失敗したときのメッセージは、その辞書の種類を示すようになりました。15.8 では、どの辞書でも「protwords ファイル」と表示されていました。

``search_engine.type`` の ``cloud`` は非推奨
--------------------------------------------

15.9 では、CodeLibs のプラグインを含まない素の OpenSearch 用に、 ``search_engine.type`` の値として ``vanilla`` が追加されました（ :doc:`../config/search-engine-type` を参照）。 ``cloud`` は ``vanilla`` の非推奨の別名になりました。引き続き動作しますが、起動時に警告をログに出力します。15.11 で運用するようになったら、 ``vanilla`` に変更してください。 ``aws`` はこれまでどおり動作します。

* ``vanilla`` は 15.9 以降で使えます。15.8 以前の |Fess| はこの値を認識しません。15.8 に戻す可能性がある間は ``cloud`` のままにしてください。
* ``aws`` と ``cloud`` のインデックス定義は ``fess_indices/_vanilla/`` から読み込まれます。同梱されていた ``fess_indices/_aws/`` と ``fess_indices/_cloud/`` はなくなりました。独自に追加した ``fess_indices/_aws/`` または ``fess_indices/_cloud/`` は読み込まれなくなるため、変更内容を ``fess_indices/_vanilla/`` に移してください。作成済みのインデックスは変更されません。
* 15.8 が検索エンジンに保存したサジェストの設定は、自動的に移行されます。対応は不要です。

CSV データストアが引用符で囲まれたフィールドを解釈
--------------------------------------------------

15.11 の ``fess-ds-csv`` プラグインは、既定で引用符を解釈します。 ``"山田, 太郎"`` のようなフィールドは
1 つの列になります。15.8.0 のプラグインはカンマの位置で分割していました。
``bin/fess-setup upgrade plugins`` の実行後は、引用符で囲まれたフィールドを含む CSV ファイルを読む
データストア設定を確認してください。15.8 の動作を維持するには、「パラメーター」に
``quote_disabled=true`` を追加します。対応する引用符がない場合の動作も含め、
:doc:`../config/datastore/ds-csv` を参照してください。

.. _upgrade-reindex-new-fields:

既存の文書インデックスへの新しいフィールドとかなの正規化の反映
--------------------------------------------------------------

15.11 は起動時に、設定・ログ・ユーザーのインデックスへ新しいフィールドを追加します。文書の
インデックスに追加するのは、ユーザータグを保持する ``tag`` フィールド（ ``keyword`` ）だけで、
マッピングのそれ以外の部分と解析の設定は変更しません。15.8 以前で作成した文書インデックスを
そのまま使うと、次の 15.11 の変更が効きません。

- **ファイルの所有者と最終更新者**\ （\ ``owner``\ ・\ ``last_modifier``\ ）: ファイルシステム・SMB・FTP の
  クロールで新たに索引されるフィールドです。既存の文書インデックスには定義がないため、最初に
  クロールした値から ``text`` 型として自動でマッピングされ、\ ``owner:alice`` のような検索や
  ``facet.field=owner`` が期待どおりに動きません。
- **ETag**\ （\ ``etag``\ ）: クロールしたページの ETag を保存するフィールドです。15.11 はこれを
  ``If-None-Match`` として送り返し、変更のないページを再取得しません。既存の文書インデックスにはこれも
  定義がないため、同梱の「索引されない ``keyword``」ではなく ``text`` 型として自動でマッピングされます。
  このマッピングでも条件付きリクエストは動作します。
- **かなの表記ゆれと、長音符の代わりに書かれたダッシュの正規化**\ （例: ``サ―バ－`` を ``サーバー`` と
  同じ語として扱う）: 規則は文書インデックスの解析の設定と辞書 ``mapping.txt`` にあるため、
  既存のインデックスには反映されません。

両方を反映するには、管理画面の「システム情報」→「メンテナンス」で「エイリアスの更新」と
「辞書の初期化」を有効にして「再インデクシング」を実行します。再インデクシングは既存の文書を
新しいインデックスへコピーするため、クロールし直す必要はありません。

.. warning::

   「辞書の初期化」は、同梱の辞書ファイルで OpenSearch 側の辞書を上書きします。管理画面の「辞書」で
   同義語などを編集している場合は、事前にダウンロードしておき、再インデクシングの後に反映し直して
   ください。ダウンロードしたファイルから重複または不正なエントリーを削除し（ステップ 7 を参照）、
   アップロードしたうえで、「システム情報」→「メンテナンス」の「ドキュメントインデックスのリロード」で
   [リロード] をクリックしてください。リロードするまで、文書インデックスのアナライザーは同梱の辞書を
   使い続けるため、復元した同義語は、どれだけ待っても一致しません。インデックス時に効く辞書は、さらに
   文書の再クロールが必要です。 :ref:`dict-apply-changes` を参照してください。

.. note::

   15.8 以前に索引したファイルには、所有者と最終更新者の値がありません。差分クロールでは変更のない
   ファイルは取得し直されないため、値を付けるには「システム」→「全般」の「最終更新日時の確認」を
   一時的に無効にしてクロールしてください。


機能別の移行作業
================

15.7 以前から 15.11 へアップグレードする場合、利用している機能に応じて以下の作業が必要です。

セマンティック検索を利用していた場合
------------------------------------

15.7 以前でセマンティック検索を提供していた ``fess-webapp-semantic-search`` プラグインは、
15.8 でコアに統合されたため不要になりました（非推奨）。プラグインの削除、\ ``-Dfess.semantic_search.*``
および ``-Drank.fusion.searchers=default,semantic`` の削除、旧 ingest pipeline のデタッチが
必要です。手順は :ref:`semantic-search-migration`\ （:doc:`../config/search-semantic`）を
参照してください。

AI 検索モード（RAG チャット）を利用していた場合
-----------------------------------------------

15.6 から、AI 検索モード（RAG チャット）の機能は ``fess-llm-ollama``\ 、\ ``fess-llm-openai``\ 、
``fess-llm-gemini`` などのプラグインとして分離されました。利用しているプロバイダーに対応する
プラグインを管理画面「システム」→「プラグイン」からインストールしてください。
また、15.9 では Amazon Bedrock 用の ``fess-llm-bedrock`` が追加されています。

SPNEGO（Windows 統合認証）を利用していた場合
--------------------------------------------

15.8 から、クライアントのプリンシパルの Kerberos レルムがサーバーのレルムと異なる場合、
SPNEGO ログインは拒否されます。AD のドメインツリーの子ドメインや信頼関係を結んだフォレストの
ユーザーがログインする構成では、管理画面「システム」→「全般」または
``app/WEB-INF/conf/system.properties`` の ``spnego.allowed.realms`` に該当するレルムを
カンマ区切りで列挙してください。列挙しない場合、15.7 まではログインできていたユーザーが
``Kerberos realm is not allowed`` として拒否されます。
詳細は :doc:`../config/sso-spnego` を参照してください。

また、15.8 では ``spnego.allow.unsecure.basic`` と ``spnego.allow.localhost`` のコード上の
既定値が ``true`` から ``false`` へ変更されました。これらのキーが
``app/WEB-INF/conf/system.properties`` に存在しない環境では、アップグレードによって
より厳格な挙動が適用されます。特に ``spnego.allow.unsecure.basic=false`` では、SPNEGO ライブラリは
``HttpServletRequest#isSecure()`` が ``true`` を返すリクエストにのみ Basic 認証を提示するため、
TLS をリバースプロキシで終端して HTTP で転送している構成では、これまで Basic 認証へ
フォールバックしていたクライアントがログインできなくなります。その場合は
``tomcat_config.properties`` で ``tomcat.secure=true`` を設定してください。
詳細は :doc:`../config/sso-spnego` を参照してください。

.. warning::

   コード上の既定値は、キーが存在しない場合にのみ適用されます。管理画面「システム」→「全般」は
   保存のたびにすべての ``spnego.*`` キーを書き込むため、15.7 でこの画面から一度でも更新した環境には
   ``spnego.allow.unsecure.basic=true`` と ``spnego.allow.localhost=true`` が保存されたままです。
   この場合、15.11 へアップグレードしても設定は強化されず、緩い挙動が黙って引き継がれます。
   15.11 は SPNEGO の初期化時に ``fess.log`` へ警告を出力するだけです。管理画面「システム」→「全般」
   または ``system.properties`` で、両方を明示的に無効化してください。特に
   ``spnego.allow.localhost=true`` は危険です。SPNEGO ライブラリが同一ホストからのリクエストを
   Kerberos の検証なしにサーバーの OS ユーザーとして認証するため、同一ホスト上にリバースプロキシを
   置く構成では安全ではありません。

.. _upgrade-159-saml:

SAML 認証（SSO）を利用していた場合
----------------------------------

15.8 から、\ |Fess| は送信した AuthnRequest の ID と SAML レスポンスを対応付けて検証するため、
IdP-Initiated（未承諾・unsolicited）SSO は動作しなくなりました。IdP のポータル（Okta の
ダッシュボードや Microsoft Entra ID の「マイアプリ」など）に置いたタイルから開始したログインは、
対応付ける AuthnRequest が存在せず拒否されます。15.7 では、\ |Fess| が対応付けできないレスポンスを
IdP へ差し戻し、IdP が即座に SP-Initiated のアサーションを返していたため動作していました。
IdP 側にタイルを配置する場合は、リンク先を |Fess| の ``/sso/`` に変更し、SP-Initiated の
ログインにしてください。

また、IdP はアサーションをクロスサイトの POST で返すため、``tomcat_config.properties`` の
``tomcat.sameSiteCookies`` に ``none`` を設定する必要があります。同梱の既定値 ``lax`` のままでは
セッション Cookie がこのリクエストに送信されず、SAML ログインが完了しません。このファイルは
ZIP 版では ``lib/classes/``\ 、DEB/RPM 版では ``/etc/fess/`` に配置されており、変更後は
|Fess| の再起動が必要です。``none`` はブラウザーが ``Secure`` 属性付きの Cookie に対してのみ
受け入れるため、\ |Fess| を HTTPS で提供する必要があります。15.7 までは同じ設定不備が明確な
エラーにならず、IdP への再リダイレクトが繰り返されるループになっていたため、動作しているように
見えていた環境でも設定を確認してください。15.11 ではループせずに 1 回で失敗します。
詳細は :doc:`../config/sso-saml` を参照してください。

Microsoft Entra ID（Azure AD）を利用していた場合
------------------------------------------------

15.8 から、認可エンドポイントに要求するレスポンスモードの既定値が ``form_post`` から ``query``
に変わりました。15.7 まではコールバックがクロスサイトの POST で返るため、\ |Fess| の既定値である
``tomcat.sameSiteCookies = lax`` ではセッションクッキーが送信されず、\ ``none`` への変更が必要で
した。この回避策のためだけに ``none`` を設定していた場合は、既定値に戻せます。従来どおり
``form_post`` を使う場合は ``entraid.response.mode=form_post`` を指定し、
``tomcat.sameSiteCookies = none`` を維持してください。``none`` はブラウザーが ``Secure`` 属性付きの
Cookie に対してのみ受け入れるため、この場合も |Fess| を HTTPS で提供する必要があります。

また 15.8 からは、ログイン完了後にユーザーのグループ・ロール権限をバックグラウンドで解決するように
なり、ログインがMicrosoft Graphの応答を待って止まることはなくなりました。解決が完了するまでの間、
または解決が完全には成功しなかった場合、ユーザーが保持するのは、ユーザー自身のユーザーレベルの
権限と、\ ``entraid.default.groups``\ ・\ ``entraid.default.roles``\ に設定したグループ・ロール
だけです。どちらも未設定（同梱の既定値）の場合、この間の検索は1件もヒットしません。同梱の既定値の
まま作成したクロール設定でクロールした文書には ``{role}guest`` が付与されますが、
ログイン済みユーザーはこのロールを持たないためです。解決中は検索画面にその旨のメッセージが表示され、
完全には成功しなかった場合は別のメッセージが表示されます（直接所属の取得とネストしたグループの
探索の両方が成功しない限り、解決は失敗として扱われます）。アクセストークンが更新されるたびに解決が
再実行され、その後成功すればメッセージは消えるため、トークンの有効期間を超えて続くセッションでは
失敗が最終的なものになるとは限りません。すぐに再試行したい場合は、いったんログアウトしてから
ログインし直してください。
詳細は :doc:`../config/sso-entraid` を参照してください。

バックグラウンドで解決することの副作用として、解決が完了するまでの間は、解決済みの
ロールがまだ分かりません。そのため、管理者は管理ダッシュボードではなく検索画面にリダイレクトされ、
その間に管理画面を開いても検索画面に戻されます。この時間は、最大で約1秒のスケジューリング遅延に
加えて、Microsoft Graphの呼び出しそのもの（直接所属の取得で1回、さらにネストしたグループをたどる
ために直接所属グループごとに1回ずつを順番に実行。キャッシュが未作成の場合）だけかかるため、
ユーザーが所属するグループ数に応じて長くなります。この間にアクセスが許可されてしまうことはなく、
拒否されるだけです。また、この時間帯をなくすための設定は必要ありません。認可は同じセッションの
リクエストごとに評価し直されるため、解決の完了後に開き直せば、ログインし直さなくても管理画面に
正常にアクセスできます。

.. warning::

   この時間帯を短くするために、\ |Fess| の管理者ロールを
   ``entraid.default.roles``\ に設定してはいけません。この設定は単一のグローバル設定で、\
   |Fess| はログイン時にすべてのEntra IDユーザーへ適用し、その後の解決のたびに再適用します。
   テナント内のすべてのユーザーに、永続的な |Fess| の管理者権限を与えてしまいます。

LDAP / Active Directory 連携を利用していた場合
------------------------------------------------

15.8 から、グループやロールの権限名はエントリーの DN をテキストとして切り出すのではなく、
RDN として解析した値になりました。DN の中でエスケープされる文字（一般的にはカンマ）を CN に含む
グループは、15.7 までとは異なる権限名になります。

.. list-table::
   :header-rows: 1

   * - グループのエントリー DN
     - 15.7 までの権限名
     - 15.11 の権限名
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

15.7 までは、カンマの手前までが一致する複数のグループが同じ権限名に潰れていたため、\
``Sales, EMEA`` と ``Sales, APAC`` の所属者は互いの文書と ``Sales`` グループの文書を
読めていました。
15.11 ではそれぞれ別の権限名になり、この横断的なアクセスは発生しません。

その代わり、\ **旧来の権限名でインデックスされた文書は、該当グループの利用者から見えなくなります**\ 。
クロール設定の「パーミッション」に旧来の権限名を設定していた場合は、新しい権限名に更新して
再クロール（または再インデクシング）してください。CN にカンマなどを含むグループを使っていない場合、
権限名は変わりません。

``ldap.role.search.user.enabled`` の挙動変更
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

15.7 までは、\ ``ldap.role.search.user.enabled=false`` を設定していても、ユーザー名から導出した
権限（``role.search.user.prefix`` ＋ ユーザー名）は付与されていました。15.8 からはこの設定が
実際に反映され、\ ``false`` の場合は付与されません。

``false`` を設定している環境では、アップグレード後にユーザーが自分自身の権限を失うため、
個々のユーザーに対して設定した権限を持つ文書が検索できなくなります。従来の挙動を維持する場合は、
同梱の既定値である ``true`` に戻してください。

/api/v2 の設定キーを変更していた場合
------------------------------------------------

15.8.0 から、4 つの設定キーが ``api.v2.`` の接頭辞を失いました。値・既定値・挙動は変わりませんが、\
**後方互換のための別名は用意されていません**\ 。古い名前のまま残した設定は警告もなく無視され、\
同梱の既定値が使われます。

.. list-table::
   :header-rows: 1

   * - 15.7 まで
     - 15.8.0 以降
     - 既定値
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

``fess_config.properties`` または ``-Dfess.config.<キー>`` の JVM 引数でこれらを設定していた場合は、\
新しい名前に変更してください。影響を受けるのは明示的に設定していた場合だけで、\
変更していなかった環境で対応は不要です。

1 つ目のキーは ``POST /api/v2/chat/stream`` がモデルの応答を待つあいだに送出する keep-alive の\
間隔を決めるため、設定が失われたことに気づくのは AI 検索モードの利用時になります。\
最後のキーは名前の正確さのためにも変更されました。これはクリックログが持てる ``rt`` の値の上限で、\
応答時間ではなくタイムスタンプを指します。


.. _upgrade-plugin-versions:

プラグインのバージョン更新
--------------------------

``app/WEB-INF/plugin/`` にインストールされているプラグインは、\ |Fess| のバージョンに対応した
ものへ入れ替えが必要です。 ``bin/fess-setup upgrade plugins`` は、インストール済みのすべての
プラグインについて、この |Fess| 向けにビルドされたバージョンをインストールし、古いものを
削除します。その後 |Fess| を再起動してください。 ``bin/fess-setup check`` は、OpenSearch と
そのプラグイン、インストール済みの |Fess| プラグインの状態を報告し、問題がある場合は終了コード 1
で終了します。 ``bin/fess.in.sh``\ 、\ ``/etc/sysconfig/fess``\ 、\ ``/etc/default/fess`` は読み込まないため、
OpenSearch が ``http://localhost:9200`` にない場合は、 ``--url`` を指定するか、実行するシェルで
``SEARCH_ENGINE_HTTP_URL`` を設定してください。そうしないと、エンジンに接続できないと報告されます。

::

    $ bin/fess-setup upgrade plugins
    $ bin/fess-setup check

``upgrade plugins`` が対象にするのはインストール済みのプラグインだけです。 ``fess-script-groovy``
など、15.9 で配布物から外れた部分を補うプラグインは、前述の各節のとおり
``bin/fess-setup install plugin`` でインストールしてください。

Docker 版で ``FESS_PLUGINS`` を指定している場合は、
``fess-ds-wikipedia:15.11.0`` のようにバージョン部分を更新してください。

ロールバック手順
================

アップグレードに失敗した場合、以下の手順でロールバックできます。

ステップ 1: 新しいバージョンの停止
----------------------------------

RPM/DEB 版::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

ZIP 版（Linux / macOS）::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

ZIP 版（Windows）では、``fess.bat`` と OpenSearch を実行しているコンソールで ``Ctrl+C`` を押します。新しいバージョンを Windows サービスに登録した場合は、新しいディレクトリで ``bin\service.bat stop`` と ``bin\service.bat remove`` を実行します。

ステップ 2: 古いバージョンの復元
--------------------------------

バックアップから設定ファイルとデータを復元します。

ZIP 版では、アップグレード前のディレクトリをそのまま使います。設定ファイルは新しいディレクトリにコピーしただけなので、旧ディレクトリのものが使えます（OpenSearch はステップ 3 を参照してください）。
旧ディレクトリを削除した場合は、旧バージョンの ZIP を同じパスに展開し直し、ステップ 1 でバックアップした設定ファイルを戻します。追加したプラグインやテーマがある場合は、旧バージョン向けのものを入れ直してください。
Windows サービスを使う場合は、旧ディレクトリで ``bin\service.bat install`` を実行して登録し直します。

RPM/DEB 版の場合::

    $ sudo rpm -Uvh --oldpackage --nodeps fess-<old-version>.rpm

または::

    $ sudo dpkg -i fess-<old-version>.deb

.. note::

   RPM では ``--nodeps`` が必要です。15.8.0 のパッケージは ``fess`` と ``opensearch`` のユーザーとグループを
   必須としているため、指定しないと ``rpm`` は ``Failed dependencies: group(fess) is needed by fess-15.8.0``
   でダウングレードを拒否します。

.. warning::

   15.8.0 の DEB パッケージは ``/etc/fess/*`` を conffile として登録していないため、 ``dpkg -i`` は、
   編集した ``/etc/fess/fess_config.properties`` などを、コピーを残さずに上書きします。ステップ 1 で
   取ったバックアップから戻してください。

RPM/DEB 版では、古いパッケージを入れ直しても ``/usr/share/fess/app/WEB-INF/plugin`` の 15.11 向けプラグインの JAR が残り、旧 |Fess| はそれらと組み合わせて動作しません（たとえば ``/api/v1`` は ``500`` を返します）。15.9 または 15.10 に戻す場合は、 |Fess| を起動する前に ``sudo /usr/share/fess/bin/fess-setup upgrade plugins`` を実行すると、戻し先のリリース向けのバージョンに入れ替わります。このコマンドは、戻し先向けのリリースがないプラグインで停止し、それ以降のプラグインは 15.11 のまま残るため、そのようなプラグインの JAR は先に削除してください。それより古いリリースには ``fess-setup`` がないため、15.11 向けの JAR を削除して、プラグインを入れ直してください。

.. _upgrade-1510-rollback-5xx:

.. warning::

   **旧バージョンを起動する前に、障害 URL のステータスコードの一覧から 5xx を取り除いてください。**
   15.11 は ``crawler.failure.url.status.codes`` を ``404,403,410,401,5xx`` で出荷します。 |Fess| 15.9.0 以前は
   この一覧の各項目を数値として読むため、 ``5xx`` を含む ``fess_config.properties`` では、クロールするページごとに
   ``NumberFormatException`` が発生し、正常に取得できたページを含むすべてのページが障害 URL として記録されます
   （ログに ``NumberFormatException`` が出力されます）。旧バージョンが使う ``fess_config.properties``
   （RPM/DEB 版では ``/etc/fess/fess_config.properties`` 、ZIP 版では ``app/WEB-INF/classes/fess_config.properties`` ）を開き、
   ``5xx`` を取り除いて ``crawler.failure.url.status.codes=404,403,410,401`` （15.9 の値）の行にしてください。
   ``-Dfess.config.crawler.failure.url.status.codes`` の JVM 引数を指定している場合は、そこからも取り除いてください。
   この作業は |Fess| を起動する前に行ってください。変更は再起動してはじめて反映されます。アップグレード前に取ったバックアップから
   戻したファイルには 15.9 の値が入っているため、変更は不要です。

.. _upgrade-1510-rollback-opensearch:

ステップ 3: データの復元
------------------------

.. warning::

   **アップグレード前の辞書ディレクトリが OpenSearch の設定ディレクトリの外にあった場合は、3.8.0 以降ではなく、以前に使っていたバージョンの OpenSearch に戻してください。** 15.7 以前の手順では ``configsync.config_path`` をデータディレクトリの下に設定していたため、その手順で導入した環境が該当します。該当する場合は、このページで示すほかの OpenSearch のバージョンより、こちらを優先してください。OpenSearch 3.8.0 以降は設定ディレクトリの外のファイルを拒否するため、そのバージョンに復元すると、辞書を使うインデックスは red のままになります（``Resource path must be inside config directory``）。

   アップグレード前の OpenSearch をデータディレクトリごとそのまま残してある場合は、それを起動してください。復元は不要です。それ以外の場合は、戻す OpenSearch（そのバージョンのプラグインを入れたもの）に空のデータディレクトリを使い、``configsync.config_path`` を以前の値にしてください。データディレクトリを空にすると辞書ファイルも失われ、辞書がないまま復元したインデックスは red のままになるため、復元する前に、アップグレードで移動した先から辞書ファイルをコピーして戻してください。アップグレード後に辞書を変更した場合は、代わりにアップグレード前に取得したバックアップから戻してください。RPM/DEB 版の場合::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   ZIP 版の場合は、新しい OpenSearch の ``config/dictionary/`` をコピーしてください。そのうえで、以下の手順で復元してください。

.. warning::

   **15.10.x からアップグレードした場合は、OpenSearch を 3.10.1 のままにします。** 15.10 も OpenSearch 3.10.1 を使うため、
   OpenSearch は入れ替えず、アップグレード前に取得したバックアップを以下のとおり復元してください。

   **15.9 以前からアップグレードした場合は、OpenSearch も 3.9.x に戻してください。OpenSearch 3.10.1 のデータは持ち帰れません。**
   OpenSearch 3.9.0 は、3.10.1 のノードが一度開いたデータディレクトリでは起動せず（ ``IndexFormatTooNewException`` で終了します）、
   3.10.1 で取得したスナップショットは 3.9.x に復元できません（ ``the snapshot was created with OpenSearch version [3.10.1] which is higher than the version of
   this node`` ）。アップグレード前の状態へ戻すには、次のようにします。

   1. OpenSearch 3.10.1 を停止します。
   2. 旧 |Fess| が使っていたバージョンの OpenSearch 3.9.x（15.9.0 なら 3.9.0）と、同じバージョン用にビルドされた 4 つのプラグイン
      （ :ref:`ステップ 4: OpenSearch のアップグレード <upgrade-opensearch>` の URL の ``3.10.1`` を ``3.9.0`` に置き換えたもの。別のバージョンのプラグインは先に削除します）を、
      **空のデータディレクトリ** でインストールします。3.10.1 のデータはコピーしないでください。辞書ディレクトリと
      ``configsync.config_path`` は、同じ絶対パスのまま変えません。
   3. OpenSearch 3.9.x を起動し、アップグレード前（「ステップ 1: データのバックアップ」）に取得したスナップショットを、
      起動時にプラグインが作成するインデックス（ ``configsync`` ）の削除を含め、以下のとおり復元します。

   OpenSearch 3.10.1 のまま残した環境で |Fess| 15.9.0 を動かすと、スナップショットを復元した後に起動して検索できることが確認されていますが、サポート対象の組み合わせではありません。

   15.9 以前からアップグレードした場合は、Docker 版でも同じです。OpenSearch 3.10.1 が書き込んだボリュームは 3.9.0 では再利用できません。空のボリュームで新しい 3.9.0 のノードを起動してスナップショットを復元するか、
   アップグレード前に取得したボリュームのアーカイブを、以下のとおり復元してください。

.. note::

   ZIP 版で、ステップ 4 の「OpenSearch のホームを旧バージョンと同じパスに置く」手順により旧ホームを退避した場合は、退避した旧ホームを元のパスに戻すと、アップグレード前の OpenSearch とデータに戻ります（この場合、スナップショットの復元は不要です）。
   OpenSearch 3.10.1 を停止してから、次のように実行します::

       $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
       $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
       $ mv $OLD /path/to/opensearch-3.10.1
       $ mv /path/to/opensearch-3.9.0-orig $OLD

スナップショットから復元します。OpenSearch を起動し、 |Fess| は停止したままにしてください。

1. OpenSearch を起動します::

       $ sudo systemctl start opensearch.service

   ZIP 版では、OpenSearch のディレクトリの ``bin/opensearch -d`` （Windows では ``bin\opensearch.bat`` ）で起動します。

   削除する前に、スナップショットがあり、``state`` が ``SUCCESS`` であることを確認してください。リポジトリが登録されていない OpenSearch（データディレクトリが空の場合など）では、先に登録してください（「ステップ 1: データのバックアップ」を参照）::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. スナップショットは、存在するインデックスの上には復元できません。そのため、アップグレード後に
   （再インデクシングなどで）作成されたものと、OpenSearch のプラグインが作成する ``configsync``
   インデックスを含め、|Fess| のインデックスをすべて先に削除します。スナップショットに含まれる
   インデックスだけを削除すると、再インデクシングで作られたインデックスが残り、 ``fess.search`` が
   2 つのインデックスを指して、15.8.0 が起動しません::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   2 つ目のコマンドは、1 つ目が表示したインデックスごとに実行します。

3. 復元するインデックスを指定して、スナップショットを復元します::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   ステップ 1 の方法で取得したスナップショットには、 ``.plugins-ml-config`` や ``.opensearch-sap-log-types-config`` などの OpenSearch プラグインのシステムインデックスを含む、クラスターのすべてのインデックスが含まれています。このようなインデックスは稼働中のクラスターでオープンされているため、 ``indices`` を指定しない復元は ``cannot restore index [<index>] because an open index with same name already exists`` で拒否されます。 ``indices`` を指定すると、|Fess| のインデックスと ``configsync`` インデックスだけが復元されます。

.. note::

   辞書ディレクトリ（ ``configsync.config_path`` 。辞書ファイルを含む）は、以前と同じように存在している
   必要があります。失われたマシンでは、復元は完了しても、辞書を使うインデックスは red のままになります。

または、バックアップからディレクトリを復元します（ステップ 1 で作成したアーカイブの名前を指定します）。まず、アーカイブを確認し、次のコマンドで ``var/lib/opensearch/nodes/`` で始まるパスが表示された場合にだけ先へ進んでください（パスが異なる場合は置き換えます）::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

続いて復元します::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

以下の ``old-opensearch`` は、バックアップを取得したバージョンの OpenSearch です。旧ホームを退避した場合は、上の注記の手順で戻し、このディレクトリの復元は行いません。

ZIP 版（Linux / macOS）では、OpenSearch を停止してから、次のように復元します::

    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ rm -rf /path/to/old-opensearch/data /path/to/old-opensearch/config/dictionary
    $ tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /path/to/old-opensearch

ZIP 版（Windows）では、OpenSearch を停止してから、次のように復元します::

    C:\> robocopy C:\backup\opensearch-data-<YYYYMMDD> C:\path\to\old-opensearch\data /MIR
    C:\> robocopy C:\backup\opensearch-dictionary-<YYYYMMDD> C:\path\to\old-opensearch\config\dictionary /MIR

Docker 版では、旧バージョンの Compose ファイルに戻したうえで、ボリュームの内容を復元します::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   管理画面からダウンロードした設定データは、\ |Fess| の起動後に「システム情報」→「バックアップ」
   ページのアップロード機能から再度インポートして復元できます。アップロードできるのは
   ``*.bulk``\ 、\ ``system`` で始まる ``*.properties``\ 、\ ``gsa`` で始まる ``*.xml``\ 、
   ``fess`` で始まる ``*.json``\ 、\ ``doc`` で始まる ``*.json`` のみで、1 回の操作につき 1 ファイルです。
   検索ログなどの ``*.ndjson`` ファイルは受け付けられず、エラーになります。

.. warning::

   ``fess.json`` と ``doc.json`` のアップロードは、\ |Fess| に同梱されているインデックス定義
   ファイルそのものを上書きします。アップグレード後に旧バージョンの ``fess.json`` や
   ``doc.json`` をアップロードすると、新しいバージョンのインデックス設定・マッピングが失われます。
   ロールバックの目的以外ではアップロードしないでください。

.. note::

   アップロードされた ``system.properties`` はメモリー上にのみ読み込まれ、ファイルには
   書き出されません。そのため ``system.properties`` の内容は |Fess| を再起動すると失われます。
   確実に復元するには、バックアップしたファイルを所定の場所（ZIP 版は
   ``app/WEB-INF/conf/``\ 、RPM/DEB 版は ``/etc/fess/``\ ）へ直接配置してから起動してください。

.. note::

   インポートは非同期で実行され、画面には開始した旨のみが表示されます。
   実際に成功したかどうかは ``fess.log`` を確認してください。

.. warning::

   15.11 は、ユーザーを作成したときと、ユーザーのパスワードを変更したときに、ユーザー文書（インデックス ``fess_user`` ）へ数値のフィールド ``password_changed_at`` （パスワードを変更した時刻）を書き込みます。公開されている 15.9.0 を含む 15.9 以前はこのフィールドを読めないため、15.11 で作成またはパスワードを変更したユーザーが残っているインデックスでそれらを起動すると、そのユーザーのログインと Admin API のユーザー一覧が HTTP 500（ ``ClassCastException`` ）になります。ステップ 3 でアップグレード前のスナップショットを復元した場合、これらのユーザーは含まれません。そうでない場合は、15.11 で作成・変更したユーザーを削除して作り直すか、ロールバックの前にユーザーのインデックスから ``password_changed_at`` を取り除いてください。

ステップ 4: サービスの起動と確認
--------------------------------

RPM/DEB 版::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

ZIP 版（Linux / macOS）では、OpenSearch を起動してから、旧ディレクトリの |Fess| を起動します::

    $ /path/to/old-opensearch/bin/opensearch -d
    $ /path/to/old-fess/bin/fess -d

ZIP 版（Windows）では、OpenSearch の ``bin\opensearch.bat`` を実行してから、旧ディレクトリの ``bin\fess.bat`` を実行します（Windows サービスの場合は ``bin\service.bat start`` ）。

動作を確認し、正常に戻ったことを確認します。

よくある質問
============

Q: ダウンタイムなしでアップグレードできますか？
-----------------------------------------------

A: |Fess| のアップグレードには、サービスの停止が必要です。ダウンタイムを最小限にするには、以下を検討してください：

- 事前にテスト環境で手順を確認する
- バックアップを事前に取得しておく
- メンテナンス時間を十分に確保する

Q: OpenSearch もアップグレードする必要がありますか？
----------------------------------------------------

A: |Fess| のバージョンごとに対応する OpenSearch のバージョンが決まっています。
|Fess| 15.11 は OpenSearch 3.10.1 に対応しています。起動時に OpenSearch の 3.x のどのバージョンで動いているかは
確認しませんが、それ以外のバージョン（たとえば 3.9.0）はサポート対象外です。
``opensearch-analysis-fess`` などの |Fess| 用 OpenSearch プラグインは OpenSearch のバージョンと
完全に一致している必要があるため、OpenSearch をアップグレードする場合は、
対応するバージョン（3.10.1）のプラグインに更新してください。

なお |Fess| 15.11 は k-NN プラグインを必須とし、インデックス設定に ``knn.derived_source.enabled``
を常に送信します。古い OpenSearch のままでは新しいインデックスの作成に失敗するため、
実質的に OpenSearch のアップグレードが必要です。詳細はステップ 4 を参照してください。

Q: インデックスを再作成する必要がありますか？
---------------------------------------------

A: |Fess| のマイナーバージョンアップ（15.x → 15.11）で、チャンクベクトル検索を利用しない場合は
通常不要です。既存インデックスはそのまま利用でき、\ ``content_chunker.enabled`` などは既定で
無効のため挙動は変わりません。

次の場合は再作成・再インデクシングが必要です。

- **新たにチャンクベクトル検索（セマンティック検索）を有効にする場合**: 既存インデックスには
  新しいマッピングが反映されないため、再インデクシングが必須です。詳細は
  :ref:`semantic-search-migration`\ （:doc:`../config/search-semantic`）を参照してください。
- **14.x からアップグレードする場合**: OpenSearch が 2.x から 3.x へメジャーバージョンアップ
  するため、インデックスの再作成を推奨します。
- **15.8 以前で作成した文書インデックスで、所有者での検索やかなの正規化を使う場合**: 再インデクシングが
  必要です。詳細は :ref:`upgrade-reindex-new-fields` を参照してください。

.. warning::

   インデックスを新規に作成する操作（再インデクシングを含む）は、k-NN プラグインのない
   OpenSearch では失敗します。ステップ 4 の注意事項を確認してください。

Q: アップグレード後、検索結果が表示されません
---------------------------------------------

A: 以下を確認してください：

1. OpenSearch が起動しているか確認
2. インデックスが存在するか確認（``curl http://localhost:9200/_cat/indices``）
3. クロールを再実行

次のステップ
============

アップグレードが完了したら：

- :doc:`run` - 起動と初期設定の確認
- :doc:`security` - セキュリティ設定の見直し
- :doc:`../config/search-semantic` - チャンクベクトル検索（セマンティック検索）の設定と移行手順
- リリースノートで新機能を確認

