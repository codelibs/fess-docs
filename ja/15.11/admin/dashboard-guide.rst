==============
ダッシュボード
==============

概要
====

ダッシュボードでは、 |Fess| がアクセスしている OpenSearch のクラスターとインデックスを管理するウェブ管理ツールを提供します。

|image0|

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table:: |Fess| が管理するインデックス
   :header-rows: 1

   * - インデックス名
     - 説明
   * - fess.yyyyMMddHHmmssSSS
     - インデックスされたドキュメント
   * - fess_log
     - アクセスログ
   * - fess.suggest.yyyyMMddHHmmssSSS
     - サジェストワード
   * - fess_config
     - |Fess| の設定
   * - fess_user
     - ユーザー/ロール/グループのデータ
   * - configsync
     - 辞書の設定
   * - fess_suggest
     - サジェストのメタデータ
   * - fess_suggest_array
     - サジェストのメタデータ
   * - fess_suggest_badword
     - サジェストのNGワードリスト
   * - fess_suggest_analyzer
     - サジェストのメタデータ
   * - fess_crawler
     - クロール情報

インデックス名の ``fess.`` および ``fess.suggest.`` に続く部分は、インデックスを作成した日時（ ``yyyyMMddHHmmssSSS`` の17桁）です。

ドット(.)で始まるインデックス名はシステム用のインデックスであるため、表示されていません。
システム用のインデックスも表示するためには、「特殊」のチェックボックスを有効にしてください。

インデックスされているドキュメント数の確認
==========================================

インデックスされているドキュメントの数は、fessインデックスのヘッダーに表示されています。インデックスを探すには、下図のようにインデックスの絞り込み欄（「インデックス名で絞り込み...」）に ``fess.2`` と入力します。

|image1|

各インデックスの名前をクリックすると、インデックスに対する操作メニューが表示されます。
インデックスされたドキュメントを削除する場合は管理用の検索画面で削除します。「インデックスを削除」で削除しないように注意してください。

.. |image0| image:: ../../../resources/images/ja/15.11/admin/dashboard-1.png
.. |image1| image:: ../../../resources/images/ja/15.11/admin/dashboard-2.png
.. pdf            :width: 400 px
