.. _experimental-features:

=====================
Experimental の機能
=====================

Experimental の機能は、今後、非互換な変更や削除を行う可能性がある機能です。この機能が作成したインデックスやフィールドのデータ移行は保証しません。変更・削除・正式化は、リリースノートと ``UPGRADING.md`` でお知らせします。お気づきの点があれば、フォーラムなどでお知らせください。

扱い
======

- Experimental の機能は、既定ではすべて無効です。有効にしない限り、動作は変わりません。
- 正式な機能になった場合は Experimental の表示を外し、リリースノートでお知らせします。
- 削除する場合は、リリースノートと ``UPGRADING.md`` に記載します。事前の非推奨期間は設けない場合があります。

対象の機能
============

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - 機能
     - 追加されたバージョン
     - 有効にする設定
     - ドキュメント
   * - パスキー（WebAuthn）ログイン
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - OpenSearch セッションストア
     - 15.10
     - 環境変数 ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - 類似ドキュメント API
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - AI要約
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary` 、 :doc:`../api/api-summary`
   * - ボットチャレンジ
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - ユーザータグ
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide` 、 :doc:`../api/api-tag`
   * - セマンティック検索
     - 15.8
     - ``rank.fusion.mode`` が ``keyword`` 以外
     - :doc:`search-semantic`
   * - ランクフュージョンの ``fusion`` モード
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - コンテンツチャンク
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - AI検索モード（RAG）
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat` 、 :doc:`../api/api-chat`

セマンティック検索を利用するプラグイン（ ``fess-webapp-multimodal`` など）は、Experimental の機能を利用することになります。

データストアコネクタにも Experimental のものがあります。 :doc:`datastore/ds-support-matrix` の表の「Experimental」の列を参照してください。 :doc:`datastore/ds-salesforce` の ``auth_type=oauth_client_credentials`` と、 :doc:`datastore/ds-atlassian` の権限の同期も Experimental です。これらは起動時の警告を出力しません。

15.10 まで Experimental だった検索エンジン側でのランクフュージョン（ ``rank.fusion.engine.enabled`` ）は、Experimental ではなくなりました。 ``rank.fusion.mode=hybrid`` です（ :ref:`rank-fusion-mode` を参照）。

起動時のログ
==============

有効になっている Experimental の機能があると、|Fess| の起動時に、機能ごとに 1 行の警告を ``fess.log`` へ出力します。::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

連絡先
========

- フォーラム: https://discuss.codelibs.org/c/FessJA/
- GitHub Issues: https://github.com/codelibs/fess/issues
