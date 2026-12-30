==================================
テーマ開発ガイド
==================================

概要
====

|Fess| 15.9 の検索画面は、常にテーマで表示されます。テーマは ``/api/v2/*`` API を
利用する独立した SPA(シングルページアプリケーション)です。テーマは ZIP ファイルとして
配布し、管理画面からアップロードして有効化します。テーマを選んでいない場合は、|Fess| に
同梱のテーマ ``standard`` が使われます。

検索画面の見た目を変えるには、別のテーマをインストールするか(:doc:`../admin/theme-guide`
を参照)、独自のテーマを作ります。独自のテーマは、同梱のテーマを複製して変更するのが
最も簡単です(`同梱テーマのカスタマイズ`_ を参照)。

独自のテーマを一から作る手順と、テーマが対応する必要のある API の応答については :doc:`theme-tutorial` を参照してください。

.. note::

   ZIP で配布するテーマは |Fess| 15.7 以降で利用でき、15.9 で既定の検索画面になりました。検索画面の
   JSP を差し替える JAR テーマプラグインは、15.9 で削除されました。
   `JAR テーマプラグイン(15.9 で削除)`_ を参照してください。

テーマとは
==========

テーマは、``theme.yml`` マニフェストと ``index.html`` を含む静的リソースの
集合です。テーマ本体は |Fess| の ``/api/v2/*`` API を呼び出すフロントエンド
アプリケーションとして実装します。

構造
----

テーマは、次のようなディレクトリ構成になります。

::

    example/
    ├── theme.yml          # マニフェスト(必須)
    ├── index.html         # SPA のエントリー HTML
    ├── assets/            # JavaScript・CSS などの静的リソース
    │   └── styles.css
    ├── i18n/              # 多言語メッセージ(messages.<locale>.json)
    │   └── messages.en.json
    ├── help/              # ヘルプ定義(<locale>.json)
    │   └── en.json
    └── thumbnail.png      # プレビュー画像(任意)

マニフェスト (theme.yml)
------------------------

``theme.yml`` は ZIP のルートに配置する必須のマニフェストです。以下は最小構成の
例です。

.. code-block:: yaml

    apiVersion: fess.codelibs.org/v1
    kind: StaticTheme
    name: example
    displayName: "Example Theme"
    version: "15.11.0"
    minFessVersion: "15.11"
    entry: index.html
    spaFallback: true

指定できるフィールドは以下のとおりです。

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - フィールド
     - 必須
     - 説明
   * - ``apiVersion``
     - 必須
     - 固定値 ``fess.codelibs.org/v1``\ 。
   * - ``kind``
     - 必須
     - 固定値 ``StaticTheme``\ 。
   * - ``name``
     - 必須
     - テーマ名。\ ``^[a-z0-9][a-z0-9_-]{0,63}$`` に一致する必要があります。
       ``themes/`` 配下に展開されるテーマのディレクトリ名(アップロード時は
       この ``name`` から自動的に決まります)、および配信 URL
       (``/themes/<name>/``)に使用されます。
   * - ``displayName``
     - 必須
     - 管理画面に表示される名前。
   * - ``version``
     - 必須
     - セマンティックバージョニング形式(例: ``15.11.0``、``15.11.1-beta.1``)。慣例として
       ``major.minor`` はテーマが対象とする |Fess| の系列に合わせます。こうすると
       バージョンだけでどの |Fess| 用のテーマか分かります。
   * - ``author``
     - 任意
     - 作者名。
   * - ``description``
     - 任意
     - テーマの説明。
   * - ``license``
     - 任意
     - ライセンス。
   * - ``homepage``
     - 任意
     - ホームページ URL。
   * - ``minFessVersion``
     - 任意
     - テーマが対応する |Fess| の最小バージョン。 ``version`` の ``major.minor`` と
       同じ値にします。 ``maxFessVersion`` はありません。 `公開`_ を参照してください。
   * - ``supportedLocales``
     - 任意
     - 対応ロケールの一覧(例: ``[en, ja, de]``)。
   * - ``entry``
     - 任意
     - SPA のエントリー HTML。既定値は ``index.html``\ 。
   * - ``spaFallback``
     - 任意
     - 非推奨。互換性のために受け付けますが、読まれません。15.9 からは検索画面の
       各パスで常にエントリー HTML が返ります。

.. note::

   ZIP からアップロードする場合、展開先のディレクトリ名は ``name`` から自動的に
   決まります。\ ``themes/`` ディレクトリに手動でテーマを配置する場合は、ディレクトリ名を
   ``name`` と一致させてください。一致しないテーマは再スキャン時に無視されます。

.. note::

   プレビュー用のサムネイルは、テーマのルートに ``thumbnail.png`` という固定名で
   配置します(管理画面のテーマ一覧で表示されます)。この画像はマニフェストの
   フィールドではなく、ファイル名で認識されます。サイズは 512KB 以内・512×512
   ピクセル以内を推奨します。

配信と API
----------

- テーマは ``/themes/<name>/`` 配下で配信されます(``<name>`` は
  ``theme.yml`` の ``name``)。
- ``/``、``/search``、``/advance``、``/help``、``/error``、``/profile``、
  ``/cache``、``/chat`` の各パスでエントリー HTML(既定は ``index.html``)が返され、
  以降のルーティングは SPA が行います。15.9 からは ``spaFallback`` の値に関係なく
  こう動作し、このフィールドは読まれません。
- エラーもテーマが表示します。リクエストが失敗すると、ブラウザには要求された URL のまま、
  実際の HTTP ステータスでテーマのエントリー HTML が返ります。
- 管理画面(``/admin/*``)、``/api/*``、ログイン画面などはテーマの対象外で、
  |Fess| 本体が処理します。
- テーマの SPA は、検索結果やチャットなどのデータを ``/api/v2/*`` API から取得
  します。
- エントリー HTML の ``{{themePath}}`` は、配信時に ``themes/<name>`` に置き換えられます。
  テーマのファイルを ``index.html`` から参照するときは ``{{themePath}}/assets/styles.css``
  のように書きます。テーマ名を直接書かないので、別の名前でインストールしても自分の
  ファイルを読み込めます。
- エントリー HTML には、スクリプト・スタイル・画像・通信の取得元を |Fess| 自身に限る
  ``Content-Security-Policy`` ヘッダーが付きます(インラインのスタイルは許可され、
  インラインのスクリプトは許可されません)。そのため外部の CDN のフォントやスクリプトは
  読み込まれません。テーマに同梱してください。
- エントリー HTML の ``Content-Security-Policy`` には ``frame-ancestors 'none'`` が含まれ、
  ``X-Frame-Options: DENY`` ヘッダーも付くため、ページは他のページのフレームに表示されません。
  ``frame-ancestors`` の値は ``fess_config.properties`` の ``theme.index.frame.ancestors``
  （デフォルト: ``'none'`` ）で変更できます。空にすると ``frame-ancestors`` を付けません
  （ ``X-Frame-Options: DENY`` は付いたままです）。WebKit 系のブラウザー（Safari など）は、
  ``frame-ancestors 'none'`` のもとではテーマが ``blob:`` URL で表示するフレーム
  （PDF などのファイルのプレビュー）を空にします。これらを表示するには値を空にします。

テーマ設定の受け取り
--------------------

管理者が管理画面の [システム > 全般] の「テーマ設定」に入力した ``key=value`` は、 ``GET /api/v2/ui/config`` の ``theme_settings`` （文字列から文字列へのフラットなオブジェクト）としてテーマに渡されます（ :doc:`../api/api-uiconfig` を参照）。 |Fess| は内容を解釈しないため、キーの名前、値の形式、複数の値の区切り方はテーマが定めます。ファイル検索テーマは ``filesearch.roots`` のように、テーマ名を接頭辞にしたキーを使います（ :ref:`theme-settings` を参照）。

- ``theme_settings`` は常に存在し、設定がなければ ``{}`` です。設定がなくても動作するようにしてください。
- 「ログインが必要」が有効なときは、ログインしていないユーザーには ``{}`` が返ります。
- ``theme_settings`` の内容はログイン状態によって変わります。ユーザーがログインまたはログアウトしたら、 ``GET /api/v2/ui/config`` を取得し直してください。
- 値はデータとしてのみ扱ってください。 ``innerHTML`` で HTML として挿入したり、リンクやリダイレクトの移動先（ ``href`` など）に使ったりしないでください。
- 値は検索画面を使うすべてのユーザーに見えます。

パッケージング
--------------

`fess-themes <https://github.com/codelibs/fess-themes>`__ リポジトリの
``scripts/package.sh`` を使用すると、テーマを配布用の ZIP にまとめられます。

::

    ./scripts/package.sh example

``dist/example-<version>.zip`` が生成されます(``<version>`` は ``theme.yml`` の
``version``)。

.. note::

   ``theme.yml`` は ZIP のルートに配置する必要があります。サブディレクトリに
   入れると、アップロード時に認識されません。

公開
----

|Fess| プロジェクトが開発しているテーマは https://maven.codelibs.org/release/org/codelibs/fess/themes/ 以下に公開されています。配置は ``<name>/<version>/<name>-<version>.zip`` で、隣に ``.sha1`` が、テーマごとに公開済みバージョンを並べた ``maven-metadata.xml`` が置かれます。 ``bin/fess-setup install theme <name>`` はこのメタデータを読み、動作中の |Fess| 用に作られたバージョンを選びます。

テーマのバージョンは対象とする |Fess| の系列に合わせ、アーカイブの中身を変えたときは必ずバージョンを上げてください。公開済みのバージョンが上書きされることはないため、バージョンを据え置いた変更は配布されません。

マニフェストに上限を表すフィールドが無いのも同じ理由です。公開されたアーカイブは変更されないため、新しい |Fess| で動作しなくなったテーマにあとから上限を追加することはできません。その系列向けに公開しないことで、分かった時点で同じことを表せます。

.. note::

   公開済みのバージョンを調べるときは、ディレクトリ一覧ではなく ``maven-metadata.xml`` を使ってください。ディレクトリ索引は定期的に生成されるため、新しく公開したテーマは一覧に現れるより先にメタデータから読み取れます。

インストールと有効化
--------------------

1. 管理画面で「システム」→「テーマ」(``/admin/theme/``)を開きます。
2. 作成した ZIP ファイルをアップロードします。公開済みのテーマは、コマンドラインから
   ``bin/fess-setup install theme <name>`` でインストールすることもできます。
   :doc:`../install/fess-setup` を参照してください。
3. 一覧ページの「デフォルトテーマ」プルダウンから対象テーマを選び、「設定」ボタンを
   押して有効化します。

有効化の仕組みは以下のとおりです。

- 「設定」ボタンを押すと、選択したテーマ名がシステムプロパティ ``theme.default``
  に保存され、システム全体の既定テーマになります。
- テーマ名を仮想ホストのキーと一致させると、その仮想ホストにアクセスしたときだけ
  テーマが適用されます。これにより、仮想ホストごとにテーマを切り替えられます。
- ディスク上の ``themes/`` ディレクトリを直接更新した場合は、「再読み込み」で
  再スキャンできます。

.. note::

   ZIP のアップロードには、ファイルサイズ・展開後の合計サイズ・エントリー数などの
   上限があり、``fess_config.properties`` の ``theme.*`` プロパティで調整できます
   (例: ``theme.upload.max.size`` は既定 50MB、``theme.directory.path`` は既定
   ``themes``)。展開時には ZIP Slip や zip bomb を防ぐための検証が行われます。

.. _theme-customize-bundled:

同梱テーマのカスタマイズ
------------------------

同梱のテーマ ``standard`` は、|Fess| のインストール先の ``app/themes/standard/``
(RPM/DEB パッケージでは ``/usr/share/fess/app/themes/standard/``)にあります。
直接編集しないでください。アップグレードや、``standard`` という名前のテーマの
インストールで置き換わります。削除はできません。自分で変更するには、別の名前で複製して
使います。

同梱のテーマの名前は、15.10 までは ``bootstrap`` でした。
``theme.default=bootstrap`` 、仮想ホストキー ``bootstrap`` 、
``/themes/bootstrap/`` の URL は、引き続き同梱のテーマを選びます。
``bootstrap`` という名前は予約されているため、この名前のテーマは
アップロードもインストールもできません。

1. ディレクトリを複製します。例えば ``mytheme`` とします::

       $ cp -r app/themes/standard /tmp/mytheme

2. ``theme.yml`` の ``name`` を ``mytheme`` に変え、``displayName`` も変えます。
   ``name`` はディレクトリ名と一致させます。

3. ``index.html`` は変更しません。同梱の ``index.html`` は、スタイルシート・ロゴ・
   スクリプトなど自分のファイルを ``{{themePath}}/assets/...`` で参照しており、|Fess| は
   配信時に ``{{themePath}}`` を ``themes/<name>`` (``theme.yml`` の ``name``)に
   置き換えます。そのため、名前を変えるだけで複製したテーマは自分のファイルを読み込みます。
   ``index.html`` から参照するファイルを追加するときも、``{{themePath}}/assets/...`` の
   形で書いてください。

4. 変更を加えます。

   - 配色・レイアウト: ``assets/styles.css``
   - ロゴ: ``assets/logo-head.png`` (ヘッダー)と ``assets/logo.png`` (検索トップ)
   - ブラウザーのタブのアイコン: ``assets/favicon.svg``
   - フッター(``footer.copyright_org``)などの文言: 言語ごとの
     ``i18n/messages.<locale>.json``
   - ページの構造: ``index.html``

5. ``theme.yml`` がルートに来るようにディレクトリを ZIP にまとめ、管理画面の
   「システム」>「テーマ」でアップロードします::

       $ cd /tmp/mytheme && zip -r ../mytheme.zip .

   ディレクトリを ``app/themes/`` に置き、同じページの「再読み込み」を押してもかまいません。

6. 同じページで ``mytheme`` を既定のテーマに設定します。

.. note::

   同梱のテーマは、その |Fess| のバージョンの ``/api/v2/*`` API に合わせてあります。
   |Fess| をアップグレードしたら、新しい同梱テーマから複製し直して変更を再適用してください。

JAR テーマプラグイン(15.9 で削除)
=================================

JSP・CSS・画像を ``fess-theme-*`` の JAR に入れ、仮想ホストのキーと同じ名前のテーマとして
適用する JAR テーマプラグインの種類は、|Fess| 15.9 で削除されました。15.9 は JAR テーマを
展開せず、どの画面にも使いません。

- 管理画面の「システム」→「プラグイン」からインストールしても、種類 ``jar`` の汎用 JAR として
  ``app/WEB-INF/plugin/`` に置かれるだけで、画面は何も変わりません。以前のバージョンから
  残った ``fess-theme-*.jar`` も同じように表示され、この画面または
  ``bin/fess-setup remove plugin <name>`` で削除できます。
- ``bin/fess-setup`` は ``fess-theme-*`` を一覧に表示せず、インストールもしません。

JAR テーマで行っていた変更は、テーマに移してください。

- 検索画面の配色・レイアウト・ロゴは、同梱のテーマを複製して変更します
  (`同梱テーマのカスタマイズ`_ を参照)。
- 仮想ホストごとに見た目を変えていた場合は、仮想ホスト名と同じ名前のテーマを
  インストールします(:doc:`../config/security-virtual-host` を参照)。
- ログイン画面(``/login/``)は、すべての仮想ホストで共通の画面です。テーマで変えることは
  できません。

既存テーマの例
==============

- `fess-themes <https://github.com/codelibs/fess-themes>`__ - テーマ集
  (``codesearch``、``docsearch`` など複数のテーマを収録)

参考情報
========

- :doc:`plugin-architecture` - プラグインアーキテクチャ
- :doc:`../admin/plugin-guide` - プラグインのインストール
