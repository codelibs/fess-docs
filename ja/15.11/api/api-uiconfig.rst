==========
UI設定API
==========

概要
====

UI設定APIは、シングルページアプリケーション (SPA) が必要とする初期設定（テーマ、機能フラグ、ページネーション上限、CSRF が必要な場合は新しい CSRF トークン）を返します。
このエンドポイントはログイン前に匿名で呼び出されます。

共通のレスポンスエンベロープおよびエラーモデルについては :doc:`api-overview` を参照してください。

UI設定の取得
============

リクエスト
----------

==================  ====================================================
HTTPメソッド         GET
エンドポイント        ``/api/v2/ui/config``
==================  ====================================================

SPA が必要とする初期設定を返します。

レスポンス
----------

成功時（HTTP 200, UiConfigResponse）には、以下のような共通エンベロープ形式のレスポンスが返ります（一部抜粋）。

.. code-block:: json

    {
      "response": {
        "status": 0,
        "site_name": "Fess",
        "login_required": false,
        "locales": ["en", "ja"],
        "ui_locale": "ja",
        "default_label_values": [],
        "default_sort": "",
        "theme": {
          "name": "default",
          "display_name": "Default Theme",
          "version": "1.0.0",
          "supported_locales": ["en", "ja"]
        },
        "theme_settings": {},
        "features": {
          "user_favorite": false,
          "search_history": true,
          "search_export": false,
          "similar_documents": false,
          "collapse_type": "none",
          "user_tag": false,
          "popular_word": true,
          "suggest_search_log": true,
          "suggest_documents": true,
          "login_required": false,
          "eoled": false,
          "development_mode": false,
          "search_log_enabled": true,
          "thumbnail_enabled": true,
          "display_label_type": false,
          "clipboard_copy_icon": true,
          "eol_link": "",
          "installation_link": "https://fess.codelibs.org/15.11/install/",
          "login_link": true,
          "sso_enabled": false,
          "osdd_link": true,
          "rag_chat_enabled": false,
          "ai_summary_enabled": false,
          "ai_summary_rate_limit_notice": true,
          "passkey_enabled": false
        },
        "result_link_schemes": ["http", "https", "ftp", "ftps", "file", "smb", "smb1", "storage", "s3", "gcs"],
        "page_size_default": 20,
        "page_size_max": 100,
        "sort_options": [
          {"value": "", "label_key": "labels.search_result_sort_score_desc"}
        ],
        "num_options": [10, 20, 30, 40, 50, 100],
        "lang_options": [
          {"value": "all", "label_key": "labels.searchoptions_all_langs"},
          {"value": "ja", "label_key": "labels.lang_ja"}
        ],
        "label_options": [],
        "notifications": {
          "search_top": "",
          "advance_search": "",
          "login": ""
        },
        "facet_views": [],
        "facet_fields": ["label"],
        "filetype_options": [
          {"value": "html", "label_key": "labels.facet_filetype_html"}
        ],
        "csrf_required": true,
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f"
      }
    }

``response`` の各要素については以下の通りです。すべてのフィールドは必須です。

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: レスポンス情報
   :header-rows: 1
   :widths: 25 15 60

   * - フィールド
     - 型
     - 説明
   * - ``site_name``
     - string
     - サイト名。アクティブなテーマがマニフェストを同梱する場合はその表示名（ ``display_name`` ）、それ以外は ``Fess`` になります。
   * - ``login_required``
     - boolean
     - ログインが必要かどうか。
   * - ``locales``
     - string[]
     - 利用可能なロケールの配列。
   * - ``ui_locale``
     - string
     - 検索画面を表示する言語を BCP 47 のタグ（例: ``ja`` ・ ``pt-BR`` ）で表したもの。リクエストパラメーター ``browser_lang`` （指定するとセッションに記憶されます）、セッション、 ``Accept-Language`` ヘッダーの順に決まります。決められないときは空文字列です。検索言語の一覧である ``locales`` とは別のものです。リクエストパラメーターもセッションもなく、 ``Accept-Language`` ヘッダーもないときは、サーバーの既定のロケールです。
   * - ``default_label_values``
     - string[]
     - 検索画面があらかじめ選択するラベルの値。管理画面「システム」→「全般」の「デフォルトのラベル値」から、ロールやグループごとの指定を含めて、このユーザーに該当する値を返します。 ``label_options`` が空のときは空配列です。 ``/api/v2/search`` はこの値を適用しません。
   * - ``default_sort``
     - string
     - 検索画面があらかじめ選択するソート値。「デフォルトのソート値」から、このユーザーに該当する値を返します。該当するものがないときは空文字列です。 ``/api/v2/search`` はこの値を適用しません。
   * - ``theme``
     - object
     - アクティブなテーマ記述子。詳細は後述の表を参照してください。
   * - ``theme_settings``
     - object
     - 管理画面「システム」→「全般」の「テーマ設定」の内容。キーから文字列値へのフラットなオブジェクトで、設定がなければ ``{}`` です。詳細は後述の ``theme_settings`` を参照してください。
   * - ``features``
     - object
     - 機能フラグ。詳細は後述の表を参照してください。
   * - ``result_link_schemes``
     - string[]
     - 検索結果のリンクと ``/go/`` のリダイレクトに使える URL のスキーム（小文字、コロンなし）。 ``fess_config.properties`` の ``search.result.link.schemes`` の値で、空のときは空配列です（ :ref:`search-result-link-schemes` を参照）。
   * - ``page_size_default``
     - integer
     - デフォルトのページサイズ。
   * - ``page_size_max``
     - integer
     - ページサイズの最大値。
   * - ``sort_options``
     - object[]
     - 検索UI用のソートオプション。詳細は後述の表を参照してください。
   * - ``num_options``
     - integer[]
     - 選択可能なページサイズの配列。 ``page_size_max`` を超えない値に絞られます。
   * - ``lang_options``
     - object[]
     - 言語フィルターのオプション。詳細は後述の表を参照してください。
   * - ``label_options``
     - object[]
     - 設定済みラベルのオプション。詳細は後述の表を参照してください。
   * - ``notifications``
     - object
     - 特定ビューの上部に表示する HTML 通知スニペット。詳細は後述の表を参照してください。
   * - ``facet_views``
     - object[]
     - 設定済みのファセットクエリビューグループ。詳細は後述の表を参照してください。
   * - ``facet_fields``
     - string[]
     - ``query.facet.fields`` に指定したフィールドのうち、検索でファセットに利用できるものの配列。組み込みでないフィールドは ``query.additional.facet.fields`` にも指定する必要があります。最大 ``api.param.max.array.size`` 件（デフォルト 100）。該当がなければ空の配列。
   * - ``filetype_options``
     - object[]
     - 高度な検索フォーム用のファイルタイプファセットオプション。詳細は後述の表を参照してください。
   * - ``csrf_required``
     - boolean
     - CSRF トークンが必要かどうか。
   * - ``csrf_token``
     - string
     - ``csrf_required`` が ``false`` のとき空文字列、それ以外は現在のセッションに紐づく新しいトークン。

theme
~~~~~

``theme`` は常に存在しますが、リクエストにカスタムテーマが紐づかないときは空オブジェクトになります。
マニフェスト由来のキー（ ``display_name`` / ``version`` / ``supported_locales`` ）は、アクティブなテーマがマニフェストを同梱する場合のみ存在します。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: theme
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``name``
     - string
     - テーマ名。
   * - ``display_name``
     - string
     - テーマの表示名。
   * - ``version``
     - string
     - テーマのバージョン。
   * - ``supported_locales``
     - string[]
     - テーマがサポートするロケールの配列。

theme_settings
~~~~~~~~~~~~~~

管理者が管理画面の「システム」→「全般」の「テーマ設定」（システムプロパティ ``theme.settings`` ）に入力した設定を、キーから文字列値へのフラットなオブジェクトとして返します。 |Fess| は内容を解釈せず、キーとその意味はアクティブなテーマが定めます。設定がなければ空オブジェクトです。

.. code-block:: json

    "theme_settings": {
      "filesearch.roots": "smb://server/share/Documents/|file:/data/docs/"
    }

- キーは ``[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`` に一致し、 ``__proto__`` ・ ``constructor`` ・ ``prototype`` ではありません。
- 値は1000文字以内で、制御文字を含みません。
- 返されるのは有効な項目だけで、保存された順に最大100件です。同じキーが複数あるときは後の行の値です。
- このエンドポイントは「ログインが必要」が有効でもログインなしで呼び出せます。その場合、ログインしていない呼び出し元には空オブジェクトを返します。
- 値は検索画面を使うすべてのユーザーに見えるため、秘密情報を入れないでください。テーマは値をデータとしてのみ扱い、HTML として挿入したり、リンクやリダイレクトの移動先として使ったりしないでください。

features
~~~~~~~~

すべてのフィールドが必須です。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: features
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``user_favorite``
     - boolean
     - ユーザーお気に入り機能が有効かどうか。
   * - ``search_history``
     - boolean
     - 検索履歴（ ``GET /api/v2/search-history`` ）が利用できるかどうか（ ``search.history.enabled`` と検索ログの両方が有効な場合に ``true`` ）。
   * - ``search_export``
     - boolean
     - 検索結果のエクスポート（ ``GET /api/v2/documents/export`` ）が有効かどうか（ ``api.search.export`` ）。
   * - ``similar_documents``
     - boolean
     - 類似ドキュメント API（ ``GET /api/v2/documents/{docId}/similar`` ）が有効かどうか（ ``api.search.similar`` ）。 ``search_engine.type`` が ``vanilla`` ・ ``aws`` ・ ``cloud`` の場合は常に ``false`` です。
   * - ``collapse_type``
     - string
     - 検索結果を何で折り畳むか（ ``result.collapsed`` ）。 ``none`` 、 ``minhash`` （類似コンテンツ）、 ``host`` のいずれかです。
   * - ``user_tag``
     - boolean
     - ユーザーごとのタグ（ ``/api/v2/tags`` 、 ``/api/v2/documents/{docId}/tags`` ）が有効で、検索結果のヒットに ``tags`` が付くかどうか（ ``user.tag.enabled`` ）。
   * - ``popular_word``
     - boolean
     - 人気ワード機能が有効かどうか。
   * - ``suggest_search_log``
     - boolean
     - 検索ログによるサジェストが有効かどうか。
   * - ``suggest_documents``
     - boolean
     - ドキュメントによるサジェストが有効かどうか。
   * - ``login_required``
     - boolean
     - ログインが必要かどうか。
   * - ``eoled``
     - boolean
     - この |Fess| ビルドが EOL に達したかどうか。
   * - ``development_mode``
     - boolean
     - 常に ``false`` です。組み込み（開発用）検索エンジンを使用中であることを示す項目でしたが、15.9 でその構成がなくなりました。
   * - ``search_log_enabled``
     - boolean
     - 検索ログが有効かどうか。
   * - ``thumbnail_enabled``
     - boolean
     - サムネイルが有効かどうか。
   * - ``display_label_type``
     - boolean
     - ラベルが1つ以上設定されているとき ``true`` になります。
   * - ``clipboard_copy_icon``
     - boolean
     - クリップボードコピーアイコンを表示するかどうか。
   * - ``eol_link``
     - string
     - 解決済みの EOL 情報 URL。EOL でない、または解決できないときは空文字列です。
   * - ``installation_link``
     - string
     - 解決済みのインストールガイド URL。解決できないときは空文字列です。
   * - ``login_link``
     - boolean または string
     - ログインリンクを表示すべきかどうか（管理画面「システム」→「全般」の「ログインリンク表示」）。このリンクが有効で、SSO でログインする構成（下の ``sso_enabled`` が ``true`` ）のときは、真偽値の代わりに、ページのベース URL からの相対 URL を表す文字列 ``"sso/"`` が返ります。
   * - ``sso_enabled``
     - boolean
     - ``sso.type`` が設定され、それを扱う ``fess-sso-*`` プラグインが導入されているとき ``true`` になります。
   * - ``osdd_link``
     - boolean
     - OpenSearch の記述ドキュメント（ ``osdd`` ）を提供しているとき ``true`` になります（ ``osdd.link.enabled`` 。 ``auto`` では SSO 利用時は提供されません）。
   * - ``rag_chat_enabled``
     - boolean
     - RAG チャット機能が利用可能かどうか。
   * - ``ai_summary_enabled``
     - boolean
     - AI要約（ ``POST /api/v2/search/summary`` ）が利用可能かどうか。 ``rag.summary.enabled`` が ``true`` で、LLM が利用できるときに ``true`` です。 ``rag.chat.enabled`` には依存しません（ :doc:`api-summary` を参照）。
   * - ``ai_summary_rate_limit_notice``
     - boolean
     - AI要約がレート制限された（LLM によるもの、または ``api.summary.rate.limit.per.user.per.minute`` によるもの）とき、要約を隠すだけでなく、利用できないことをテーマが表示するかどうか。 ``rag.summary.rate.limit.notice.enabled`` （既定は ``true`` ）で決まります（ :doc:`api-summary` を参照）。
   * - ``passkey_enabled``
     - boolean
     - パスキー（WebAuthn）でのログインが利用できるかどうか（ ``passkey.enabled`` が ``true`` で、 ``passkey.rp.id`` と ``passkey.origins`` が使える値のとき ``true`` ）。 ``false`` の間、 ``/api/v2/auth/passkey`` 以下は ``404`` を返します（ :doc:`../config/security-passkey` を参照）。

sort_options
~~~~~~~~~~~~

検索UI用のソートオプションの配列です。
各要素は ``value`` と ``label_key`` を持ちます。
``click_count.*`` の項目は検索ログが有効なときのみ、 ``favorite_count.*`` の項目はユーザーお気に入りが有効なときのみ存在します。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: sort_options の要素
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``value``
     - string
     - ソート値。
   * - ``label_key``
     - string
     - ラベルキー。

num_options
~~~~~~~~~~~

選択可能なページサイズの整数配列です。 ``page_size_max`` を超えない値に絞られます。

lang_options
~~~~~~~~~~~~

言語フィルターのオプションの配列です。
各要素は ``value`` と ``label_key`` を持ちます。
先頭は ``all`` センチネルで、続いてサポート言語コードごとに1項目が並びます。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: lang_options の要素
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``value``
     - string
     - 言語値。
   * - ``label_key``
     - string
     - ラベルキー。

label_options
~~~~~~~~~~~~~

設定済みラベルのオプションの配列です。ラベルが未定義のときは空配列になります。
各要素は ``value`` と ``name`` を持ちます。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: label_options の要素
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``value``
     - string
     - ラベル値。
   * - ``name``
     - string
     - ラベル名。

notifications
~~~~~~~~~~~~~

特定ビューの上部に表示する HTML 通知スニペットです。空文字列はそのビューに通知がないことを意味します。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: notifications
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``search_top``
     - string
     - 検索トップに表示する通知。
   * - ``advance_search``
     - string
     - 高度な検索に表示する通知。
   * - ``login``
     - string
     - ログインに表示する通知。

facet_views
~~~~~~~~~~~

設定済みのファセットクエリビューグループの配列です。未定義のときは空配列になります。
各要素は ``group_name`` と ``queries`` を持ちます。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: facet_views の要素
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``group_name``
     - string
     - グループ名。
   * - ``queries``
     - object[]
     - そのグループのファセットクエリの配列。各要素は ``label_key`` （string）と ``value`` （string）を持ちます。

filetype_options
~~~~~~~~~~~~~~~~

高度な検索フォーム用のファイルタイプファセットオプションの配列です。
各要素は ``value`` と ``label_key`` を持ちます。

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: filetype_options の要素
   :header-rows: 1
   :widths: 28 15 57

   * - フィールド
     - 型
     - 説明
   * - ``value``
     - string
     - ファイルタイプ値。
   * - ``label_key``
     - string
     - ラベルキー。

エラーレスポンス
----------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: エラーレスポンス
   :header-rows: 1
   :widths: 25 75

   * - ステータスコード
     - 説明
   * - 400 Bad Request
     - デコードできないリクエストパラメーター（ ``?q=%ff`` など）が指定された場合。 ``error.code`` は ``invalid_request`` です。
   * - 405 Method Not Allowed
     - サポートされていない HTTP メソッドが指定された場合。
   * - 500 Internal Server Error
     - サーバー内部エラーが発生した場合。
