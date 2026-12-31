==========================
Maintenance API
==========================

概要
====

Maintenance APIは、管理画面の :doc:`../../admin/maintenance-guide` にある操作を、アクセストークンで実行するためのAPIです。再インデクシングの開始、ドキュメントインデックスのリロード、クローラーインデックスの削除、設定インデックスの再構築、診断情報のダウンロードと、操作の実行状態の取得ができます。

認証
====

本APIへのアクセスには、アクセストークンによる認証が必要です。リクエストヘッダーにアクセストークンを指定してください。

::

    Authorization: Bearer <アクセストークン>

アクセストークンには、Admin APIの権限（既定では ``Radmin-api``）が付与されている必要があります。アクセストークンの取得方法や権限の詳細は :doc:`api-admin-overview` を参照してください。

ベースURL
=========

::

    /api/admin/maintenance

エンドポイント一覧
==================

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - メソッド
     - パス
     - 説明
   * - GET
     - /
     - 実行状態の取得
   * - PUT
     - /reindex
     - 再インデクシングの開始
   * - PUT
     - /reload
     - ドキュメントインデックスのリロード
   * - DELETE
     - /crawler
     - クローラーインデックスの削除
   * - PUT
     - /rebuild
     - 設定インデックスの再構築
   * - GET
     - /diagnostic
     - 診断情報のダウンロード

再インデクシング、リロード、削除、再構築は非同期で実行されます。``status`` が ``0`` のレスポンスは、操作を受け付けたことを示します。完了や成功を示すものではありません。同じ操作が実行中の場合、リクエストは拒否されます。

.. note::

   これらの操作は、いずれかのインスタンスでジョブが実行中の場合も開始されず、HTTPステータス ``400`` が返ります。``message`` には実行中のジョブ名が含まれます。 ``Thumbnail Generator`` のように毎分実行されるジョブも実行中は対象になるため、拒否された場合は数秒待ってからやり直してください。停止または再起動したインスタンスで実行中だったジョブは、最大で ``coordinator.heartbeat.ttl``\ （既定では180000ミリ秒＝3分）の間、実行中とみなされます。

実行状態の取得
==============

リクエスト
----------

::

    GET /api/admin/maintenance

レスポンス
----------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "operations": [
          {"name": "reindex", "running": false},
          {"name": "reload_doc_index", "running": true, "hostname": "fess-node1", "created_time": 1796431977058},
          {"name": "clear_crawler_index", "running": false},
          {"name": "reindex_config", "running": false}
        ]
      }
    }

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - フィールド
     - 説明
   * - ``operations[].name``
     - 操作の名前。``reindex``\ （再インデクシング、``/reindex``）、``reload_doc_index``\ （リロード、``/reload``）、``clear_crawler_index``\ （クローラーインデックスの削除、``/crawler``）、``reindex_config``\ （設定インデックスの再構築、``/rebuild``）
   * - ``operations[].running``
     - 実行中の場合は ``true``
   * - ``operations[].hostname``
     - 操作を実行しているホスト名（実行中の場合のみ）
   * - ``operations[].created_time``
     - 操作を開始した日時（エポックミリ秒、実行中の場合のみ）

.. note::

   ``running`` を参照するときは、次の点に注意してください。

   - ``false`` は成功を意味しません。操作が失敗した場合も ``false`` になります。失敗はサーバーのログに記録されます。
   - 再インデクシングの実行中の状態は、``replace_aliases`` が ``false`` の場合も含め、コピーが終わるまで延長されます。実行しているインスタンスが停止した場合は、最大で ``coordinator.heartbeat.ttl``\ （既定では180000ミリ秒＝3分）後に期限切れになります。ただし、コピーのタスクの状態を読み取れない場合（検索エンジンのユーザーに ``cluster:monitor/task/get`` の権限がない場合など）は、コピー中でも解除され、``false`` になります。
   - 設定インデックスの再構築（``reindex_config``）の実行中の状態は、再構築が終わるまで延長されます。実行しているインスタンスが停止した場合は、最大で ``coordinator.heartbeat.ttl`` 後に期限切れになります。再構築が応答しなくなった場合は、そのインスタンスを再起動するまで実行中のままです。再起動した場合は、再構築をやり直す前に、:doc:`../../admin/maintenance-guide` の説明に従ってバックアップのインデックスが残っていないか確認してください。
   - ``reload_doc_index`` と ``clear_crawler_index`` の実行中の状態は、``coordinator.operation.ttl``\ （既定では7200000ミリ秒＝2時間）で期限切れになり、延長されません。それより長くかかる操作は、実行中でも ``false`` になり、同じ操作を再び受け付けます。
   - 検索エンジンから状態を読み取れない場合も ``false`` になります。

再インデクシングの開始
======================

現在のドキュメントインデックスの内容を、新しいインデックスにコピーします。すべての項目は省略でき、ボディなしでも実行できます。

リクエスト
----------

::

    PUT /api/admin/maintenance/reindex

.. code-block:: json

    {
      "replace_aliases": true,
      "reset_dictionaries": false,
      "number_of_shards_for_doc": "5",
      "auto_expand_replicas_for_doc": "0-1"
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 20 35

   * - フィールド
     - 型
     - 既定値
     - 説明
   * - ``replace_aliases``
     - boolean
     - ``true``
     - コピーの完了後に、``fess.search`` と ``fess.update`` のエイリアスを新しいインデックスに張り替える
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - 辞書の設定を初期化する。CodeLibs のプラグインがない検索エンジンでは効果がない
   * - ``number_of_shards_for_doc``
     - string
     - ``index.number_of_shards`` の設定値
     - 新しいインデックスのシャード数（10文字以内）。空文字の場合は既定値
   * - ``auto_expand_replicas_for_doc``
     - string
     - ``index.auto_expand_replicas`` の設定値
     - 新しいインデックスの ``index.auto_expand_replicas``\ （10文字以内）。空文字の場合は既定値

新しいインデックスを作成できなかった場合（シャード数が不正な場合など）は、HTTPステータス ``400`` が返ります。

レスポンス
----------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

ドキュメントインデックスのリロード
==================================

保存されている辞書を検索エンジンのファイルへ書き出してから、``fess.update`` エイリアスが指すインデックスを close して open します。close している間は、そのインデックスを検索できません。ボディはありません。

リクエスト
----------

::

    PUT /api/admin/maintenance/reload

.. note::

   CodeLibs のプラグインがない検索エンジン（``search_engine.type`` が ``vanilla``、``aws``、``cloud``）では利用できず、HTTPステータス ``404`` が返ります。

クローラーインデックスの削除
============================

クローラーのインデックス（``fess_crawler.queue``、``fess_crawler.data``、``fess_crawler.filter``）を削除します。ボディはありません。

リクエスト
----------

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   クローラーの実行中には実行しないでください。

設定インデックスの再構築
========================

設定系のインデックスを、最新のマッピングで作り直します。登録されているデータは引き継がれます。

設定インデックスまたはユーザーインデックス（``rebuild_config_index`` または ``rebuild_user_index``）の再構築中は、Admin APIの変更のリクエスト（``POST``・``PUT``・``DELETE``）を受け付けず、HTTPステータス ``503`` を返します（このページの操作と ``PUT /api/admin/scheduler/{id}/stop`` を除く）。管理画面での変更と、v2 APIのパスワード・パスキー・お気に入り・タグの変更も受け付けません。この間、ジョブは開始されません。ログインデックスだけの再構築では、変更は拒否されません。

リクエスト
----------

::

    PUT /api/admin/maintenance/rebuild

.. code-block:: json

    {
      "rebuild_config_index": true,
      "rebuild_user_index": false,
      "rebuild_log_index": false,
      "load_bulk_data": false
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 40

   * - フィールド
     - 型
     - 既定値
     - 説明
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - 設定インデックス（``fess_config``）を再構築する
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - ユーザーインデックス（``fess_user``）を再構築する
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - ログインデックス（``fess_log``）を再構築する
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - 再構築時にデフォルトデータを読み込む。既存のデータは上書きされません

``rebuild_config_index``、``rebuild_user_index``、``rebuild_log_index`` のうち、少なくとも1つに ``true`` を指定してください。管理画面と異なり、初期状態で選択されている対象はありません。

.. warning::

   実行する前に、設定のバックアップを取得してください。

   ``rebuild_config_index`` では、アクセストークンを保持するインデックス（``fess_config.access_token``）も一度削除して作り直します。その間は、APIの認証が失敗することがあります。データが少ない環境での確認では、約1秒間隔のリクエストは失敗しませんでした。実行状態を保持するインデックス（``fess_config.coordinator``）は作り直しません。

診断情報のダウンロード
======================

管理画面の「ログのダウンロード」と同じ診断用のzipファイルを取得します。含まれるファイルは :doc:`../../admin/maintenance-guide` を参照してください。

リクエスト
----------

::

    GET /api/admin/maintenance/diagnostic

レスポンス
----------

``log<yyyyMMddHHmm>.zip`` というファイル名の ``application/octet-stream`` が返ります。管理APIのアクセストークンは含まれず、設定ファイルの秘密の値は ``XXXXXXXX`` に置き換えられます。

.. warning::

   ログファイルはマスクされません。 ``fess_basic_config.bulk`` では、次の値を ``XXXXXXXX`` に置き換えます。リクエストヘッダーの値、ウェブ認証・ファイル認証のパスワード、パラメーターとデータストアのスクリプトの ``name=value`` 形式の行の値（それ以外の形式の行は行全体）、スケジュールジョブのスクリプト、パスマッピングの置換に指定したスクリプト（エンジン名より後ろ）、クロール設定・パスマッピング・ラベルの URL やパスに含まれるクエリパラメーターの値です。これらの URL やパスのユーザー情報（ ``user:password@`` ）は削除します。アクセストークンは出力されません。それ以外は保存されている内容のまま出力されます。zipを外部へ送る前に、内容を確認してください。

エラーレスポンス
================

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - HTTPステータス
     - ``status``
     - 原因
   * - 400
     - 1
     - 同じ操作が実行中
   * - 400
     - 1
     - ジョブが実行中
   * - 400
     - 1
     - 再インデクシング先のインデックスを作成できない
   * - 400
     - 1
     - 再構築する対象が指定されていない
   * - 400
     - 1
     - 項目の値が不正（10文字を超える文字列など）
   * - 401
     - 3
     - アクセストークンが未指定・無効、または権限が不足している
   * - 404
     - 9
     - CodeLibs のプラグインがない検索エンジンでのリロード

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "fess-node1で操作が既に実行中です。"
      }
    }

boolean の項目に ``true``、``false`` 以外の文字列を指定してもエラーにはならず、``false`` として扱われます。

``status`` の値や HTTP ステータスコードの詳細は :doc:`api-admin-overview` を参照してください。

使用例
======

実行状態の取得
--------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

再インデクシングの開始
----------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

ドキュメントインデックスのリロード
----------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

クローラーインデックスの削除
----------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

設定インデックスの再構築
------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

診断情報のダウンロード
----------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

参考情報
========

- :doc:`api-admin-overview` - Admin API概要
- :doc:`api-admin-backup` - バックアップAPI
- :doc:`../../admin/maintenance-guide` - メンテナンス管理ガイド
