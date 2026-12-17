============
メンテナンス
============

概要
====

メンテナンスページはシステムのデータ操作を実行するときに利用します。

|image0|

操作方法
========

再インデクシング
----------------

既存のfessインデックスから新しいインデックスを再作成することができます。
インデックスのマッピングを変更したい場合などで実行します。


設定項目
--------

エイリアスの更新
::::::::::::::::

有効にすることで、再インデクシングが完了した後に既存のインデックスに割り当ててあるfess.searchとfess.updateのエイリアスを新しいインデックスに張り替えることができます。


辞書の初期化
::::::::::::

有効にすることで、辞書の設定を初期化することができます。

``search_engine.type`` が ``vanilla`` または ``aws`` の場合、この項目は表示されません。


シャード数
::::::::::

OpenSearchのシャード数(index.number_of_shards)を指定することができます。


最大レプリカ数
::::::::::::::

OpenSearchの最大レプリカ数(index.auto_expand_replicas)を指定することができます。


設定インデックスの再構築
--------------------------

設定インデックス（fess_config、fess_user、fess_log）を最新のマッピングで再構築することができます。
この操作はバックグラウンドで実行されます。実行する前には設定のバックアップ等を取得しておいてください。


対象インデックス
::::::::::::::::

再構築するインデックスを選択します。fess_config、fess_user、fess_logから選択できます。


デフォルトデータの読み込み
::::::::::::::::::::::::::

有効にすることで、再構築時にデフォルトデータを読み込むことができます。既存のドキュメントは上書きされません。


再構築に失敗した場合
::::::::::::::::::::

再構築では、元のインデックスを ``<インデックス名>.backup.<日時>`` という名前のインデックスにコピーしてから作り直し、そこから書き戻します。書き戻したドキュメントの件数が一致しなかった場合や、インデックスを作り直せなかった場合は、バックアップは削除されずに残り、 ``fess.log`` に次のようなメッセージが出力されます。以下の手順は、このようにログにバックアップ名（ ``Keeping backup:`` ）が出力された場合に行います。

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

.. warning::

   復旧が終わるまで、再構築をもう一度実行しないでください。ドキュメントが欠けたインデックスが再構築の元になるため、再構築が成功しても欠けたドキュメントは戻りません。

   ログが ``Failed to recreate index`` で ``fess_user.user`` が一覧に無いか、バックアップより後に作成されている場合は、書き戻すまで外部からのアクセスを止めてください。再起動しなくても、 Fess が実行するジョブによって初期データ付きで作成され、 ``admin`` ユーザーが初期パスワードでログインできる状態になることがあります。

ユーザー情報を書き戻せなかった場合は管理画面にログインできないことがあるため、以下は OpenSearch に直接アクセスして行います。 ``http://localhost:9200`` は実際の接続先に置き換え、認証が必要な場合は curl の ``-u`` オプションなどを指定してください。インデックス名とバックアップ名には、ログに出力された名前を使います。

1. インデックスの件数と作成日時を確認します。

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. 一覧で、インデックスとそのバックアップの作成日時や件数を比べます。次のどちらかに当てはまる場合、ドキュメントはインデックスに揃っています。手順 3 と 4 は行わずに、手順 5 に進みます。

   - ログが ``Failed to recreate index`` で、インデックスの作成日時がバックアップより前である。元のインデックスが削除されずに残っています。
   - ログが ``Document count mismatch`` で、インデックスの件数がバックアップ以上である。

   どちらにも当てはまらない場合は、手順 3 に進みます。

3. インデックスが一覧に無い場合は、Fess を再起動します。起動時に、インデックスが正しいマッピングと初期データ付きで作成されます。インデックスがある場合は、マッピングを確認します。

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   マッピングが空の場合や、バックアップで ``keyword`` の項目が ``text`` になっている場合は、Fess を停止してそのインデックスを削除してから、起動し直します。

   インデックスが無い状態で手順 4 を実行しないでください。マッピングが自動的に作られ、Fess が正しく動作しなくなります。

4. バックアップから書き戻します。レスポンスの ``failures`` が空であることを確認します。

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   同じ ID のドキュメントはバックアップの内容で上書きされ、再構築の後に削除したドキュメントは元に戻ります。ログが ``Failed to restore`` で、再構築の後に Fess を再起動していない（手順 3 を含む）場合に限り、 ``dest`` に ``"op_type":"create"`` を、リクエスト全体に ``"conflicts":"proceed"`` を追加すると、存在しないドキュメントだけがコピーされ、再構築の後の変更が残ります。それ以外の場合に指定すると、初期データが残り、バックアップの内容がコピーされません。初期データのうちバックアップに無いもの（削除していた ``admin`` ユーザーなど）は、書き戻した後も残るので、必要に応じて削除してください。

5. 件数を確認し、ログインや設定の内容に問題がなければ、バックアップを削除します。

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

ドキュメントインデックスのリロード
----------------------------------

インデックスの設定を反映させるために、ドキュメントインデックスをリロードすることができます。
辞書の変更を検索に反映するときにも使います。保存済みの辞書を OpenSearch のファイルへ書き出してから、
``fess.update`` エイリアスが指すインデックスを close して open します。close している間は
そのインデックスを検索できません。詳しくは :ref:`dict-apply-changes` を参照してください。

``search_engine.type`` が ``vanilla`` または ``aws`` の場合、この機能は表示されません。


Crawlerインデックス
-------------------

fess_crawlerインデックス(クロール情報)を削除することができます。
クローラーの実行中には実行しないでください。


診断
----

診断用の zip ファイルをダウンロードできます。zip の ``log<yyyyMMddHHmm>/`` ディレクトリの下に、次のファイルが入ります。

- ログディレクトリにある ``*.log`` と ``*.log.gz`` （ ``fess.log`` 、 ``fess-crawler.log`` 、 ``audit.log`` 、 ``searchlog.log`` など）
- ``system.properties`` （システム設定）と ``fess_config.properties`` （アプリケーション設定）
- ``fess_basic_config.bulk`` （クロール設定、認証設定、ラベルなど設定インデックスの内容。管理 API のアクセストークンは含まれません）
- ``es_cat_*.txt`` と ``es_*.json`` （OpenSearch の ``_cat`` API の出力と、クラスタ・ノード・タスクなどの状態）

``system.properties`` と ``fess_config.properties`` では、システム情報画面と同じ規則で秘密の値を ``XXXXXXXX`` に置き換えます。対象は、ストレージの秘密鍵、Webhook URL（Slack・Google Chat）、SSO のクライアントシークレット、LLM・埋め込みの API キー、アプリケーションの暗号鍵（ ``app.cipher.key`` ）などです。キーは残るので、どの設定があるかは分かります。

.. note::

   ログファイルはマスクされません。 ``fess_basic_config.bulk`` で ``XXXXXXXX`` に置き換わるのは、リクエストヘッダーの値と、ウェブ認証・ファイル認証のパスワードだけです。アクセストークンは出力されません。それ以外は保存されている内容のまま出力されます。zip を外部へ送る前に、内容を確認してください。

.. |image0| image:: ../../../resources/images/ja/15.11/admin/maintenance-1.png
