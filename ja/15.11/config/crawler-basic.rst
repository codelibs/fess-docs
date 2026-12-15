===========================================================
クローラー設定:Web、ファイルサーバー、データベースクロール
===========================================================

概要
====

|Fess| のクローラーは、Webサイトやファイルシステムなどから自動的にコンテンツを収集し、検索インデックスに登録する機能です。
Web クローラーによる Web サイト検索、ファイルクローラーによるファイルサーバー検索、データストアクローラーによるデータベースなど各種データソースの検索まで、1 つの |Fess| で横断的な全文検索を構築できます。
本ガイドでは、クローラーの基本的な概念と設定方法について説明します。

データベースなどその他のデータソースのクロールについては、:doc:`datastore/ds-database` および :doc:`datastore/ds-overview` を参照してください。クロールしたコンテンツ全体の関連性をハイブリッド(キーワード+セマンティック)検索で向上させるには、:doc:`rank-fusion` を参照してください。

クローラーの基本概念
====================

クローラーとは
--------------

クローラー(Crawler)は、指定されたURLやファイルパスを起点として、リンクをたどりながら自動的にコンテンツを収集するプログラムです。

|Fess| のクローラーは以下の特徴があります:

- **マルチプロトコル対応**: HTTP/HTTPS、ファイルシステム、SMB、FTPなど
- **スケジュール実行**: 定期的な自動クロール
- **増分クロール**: 変更されたコンテンツのみを更新
- **並列処理**: 複数URLの同時クロール
- **ロボット規約対応**: robots.txt の遵守

クローラーの種類
----------------

|Fess| では、対象に応じて以下のクローラー種別があります。

.. list-table:: クローラー種別
   :header-rows: 1
   :widths: 20 40 40

   * - 種別
     - 対象
     - 用途
   * - **Webクローラー**
     - Webサイト(HTTP/HTTPS)
     - 公開Webサイト、イントラネット内のWebサイト
   * - **ファイルクローラー**
     - ファイルシステム、SMB、FTP
     - ファイルサーバー、共有フォルダー
   * - **データストアクローラー**
     - データベース
     - RDB、CSV、JSONなどのデータソース

クロール設定の作成
==================

基本的なクロール設定の追加
--------------------------

1. **管理画面にアクセス**

   ブラウザで ``http://localhost:8080/admin`` にアクセスし、管理者でログインします。

2. **クローラー設定画面を開く**

   左メニューから「クローラー」→「ウェブ」または「ファイルシステム」を選択します。

3. **新しい設定を作成**

   「新規作成」ボタンをクリックします。

4. **基本情報を入力**

   - **名前**: クロール設定の識別名(例: 社内Wiki)
   - **URL**: クロール開始URL(例: ``https://wiki.example.com/``)
   - **間隔**: 各URLへのアクセス間隔(ミリ秒)(例: 10000)
   - **スレッド数**: 並列クロール数(例: 5)
   - **深さ**: リンクをたどる階層の深さ(例: 3)

5. **保存**

   「作成」ボタンをクリックして設定を保存します。

Webクローラーの設定例
---------------------

社内イントラネットサイトのクロール
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    名前: 社内ポータル
    URL: http://intranet.example.com/
    クロール間隔: 1日1回
    スレッド数: 10
    深さ: 空欄(無制限)
    最大アクセス数: 10000

公開Webサイトのクロール
~~~~~~~~~~~~~~~~~~~~~~~

::

    名前: 製品サイト
    URL: https://www.example.com/products/
    クロール間隔: 1週間に1回
    スレッド数: 5
    深さ: 5
    最大アクセス数: 1000

ファイルクローラーの設定例
--------------------------

ローカルファイルシステム
~~~~~~~~~~~~~~~~~~~~~~~~

::

    名前: ドキュメントフォルダー
    URL: file:///home/share/documents/
    クロール間隔: 1日1回
    スレッド数: 3
    深さ: 空欄(無制限)

SMB/CIFS(Windowsファイル共有)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    名前: ファイルサーバー
    URL: smb://fileserver.example.com/share/
    クロール間隔: 1日1回
    スレッド数: 5
    深さ: 空欄(無制限)

.. note::
   SMB3 の暗号化を必須とするサーバーについては、 :ref:`crawler-smb-encryption` を参照してください。

認証情報の設定
--------------

認証が必要なサイトやファイルサーバーにアクセスする場合は、認証情報を設定します。

1. 管理画面で「クローラー」→「ウェブ認証」(ファイルサーバーの場合は「ファイル認証」)を選択
2. 「新規作成」をクリック
3. 認証情報を入力:

   ::

       ホスト名: wiki.example.com
       ポート: 443
       スキーム: Basic
       ユーザー名: crawler_user
       パスワード: ********

   .. note::
      「スキーム」は Basic / Digest / NTLM / Form から選択します。
      また、「ウェブ設定」(ファイル認証の場合は「ファイルシステム設定」)で
      対象のクロール設定を必ず選択してください。認証情報はクロール設定に
      ひも付けて使用されます。

4. 「作成」をクリック

クロールの実行
==============

手動実行
--------

設定したクロールをすぐに実行する場合は、「スケジューラー」メニューからクロール用の
ジョブを起動します。

1. 「スケジューラー」メニューを開く
2. 「Default Crawler」ジョブを選択
3. 「今すぐ開始」ボタンをクリック
4. ジョブの実行状況を確認

.. note::
   クロール設定(ウェブ/ファイルシステム)の一覧画面には個別の「開始」ボタンは
   ありません。クロールはスケジューラーのジョブ単位で実行されます。
   「Default Crawler」ジョブは、有効になっている全てのクロール設定を対象に実行されます。

.. note::
   1 回のジョブの中で、ウェブとファイルシステムのクロール設定は 1 つずつ 5 秒間隔で開始されます。データストアのクロール設定も、これとは別に 1 つずつ 5 秒間隔で開始されます。同時に実行できる設定数は [システム > 全般] の「同時クローラー設定」（デフォルト: 5）で指定し、ウェブとファイルシステムを合わせた設定数と、データストアの設定数に、それぞれ適用されます。その数に達している間は、実行中の設定が終わるのを待ってから次の設定を開始します。設定の数が多いと、すべての設定が動き出すまでに時間がかかります。

.. note::
   1 回のジョブが読み込むクロール設定は、ウェブ、ファイルシステム、データストアのそれぞれで、並び順（通常は名前順）の先頭から最大 100 件です（ ``page.web.config.max.fetch.size`` 、 ``page.file.config.max.fetch.size`` 、 ``page.data.config.max.fetch.size`` のデフォルト値）。
   これらの値は 1 ページあたりの件数ではなく、読み込む設定の総数の上限です。
   設定の数が上限に達すると、それを超える分の設定はクロールされません。このとき、クロールのログ ``fess-crawler.log`` に WARN が 1 行出力されます（クロールのプロセスごとに、キーごとに 1 回）。上限と同じ数の設定を読み込んだ時点で出力されるため、設定がちょうど 100 件のときにも出力されます。出力例: ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.``
   100 件を超えて設定を作成する場合は、 ``fess_config.properties`` でこれらの値を大きくしてください（変更後は |Fess| の再起動が必要です）。

スケジュール実行
----------------

定期的にクロールを実行する場合:

1. 「スケジューラー」メニューを開く
2. 「Default Crawler」ジョブを選択
3. スケジュール式を設定(Cron形式)

   ::

       # 毎日午前2時に実行
       0 2 * * *

       # 毎時0分に実行
       0 * * * *

       # 月曜から金曜の午後6時に実行
       0 18 * * 1-5

4. 「更新」をクリック

.. note::
   |Fess| のスケジューラーは cron4j 形式のスケジュール式を使用します。
   フィールドは「分 時 日 月 曜日」の5つで、Quartz のような秒フィールドや
   ``?`` は使用しません。曜日は ``0`` (日曜) ～ ``6`` (土曜) で指定します。

クロール状況の確認
------------------

実行中のクロール状況を確認:

1. 「スケジューラー」メニューを開く
2. 実行中のジョブを確認
3. ログで詳細を確認:

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      上記はRPM/DEBパッケージインストール時のパスです。ZIP展開の場合は ``logs/`` ディレクトリ配下になります。

基本的な設定項目
================

クロール対象の制限
------------------

URLパターンによる制限
~~~~~~~~~~~~~~~~~~~~~

特定のURLパターンのみをクロール対象とする、または除外することができます。

**含めるURLパターン(正規表現):**

::

    # /docs/ 配下のみをクロール
    https://example\.com/docs/.*

**除外するURLパターン(正規表現):**

::

    # 特定のディレクトリを除外
    .*/admin/.*
    .*/private/.*

    # 特定のファイル拡張子を除外
    .*\.(jpg|png|gif|css|js)$

深さの制限
~~~~~~~~~~

リンクをたどる階層の深さを制限:

- **0**: 開始URLのみ
- **1**: 開始URLと、そこからリンクされたページ
- **空欄(未設定)**: 無制限(全てのリンクをたどる)

.. note::
   管理画面の「深さ」フィールドには ``0`` 以上の整数のみ入力できます。
   無制限にする場合はフィールドを空欄のままにしてください
   (内部的には ``-1`` として扱われ、無制限を意味します)。

最大アクセス数
~~~~~~~~~~~~~~

クロールするページ数の上限:

::

    最大アクセス数: 1000

1000ページまでクロールしたら停止します。フィールドを空欄にした場合は無制限(上限なし)になります。

並列クロール数(スレッド数)
--------------------------

同時にクロールするURLの数を指定します。

.. list-table:: 推奨スレッド数
   :header-rows: 1
   :widths: 40 30 30

   * - 環境
     - 推奨値
     - 説明
   * - 小規模サイト(〜1万ページ)
     - 3〜5
     - 対象サーバーへの負荷を抑える
   * - 中規模サイト(1万〜10万ページ)
     - 5〜10
     - バランスの良い設定
   * - 大規模サイト(10万ページ以上)
     - 10〜20
     - 高速クロールが必要
   * - ファイルサーバー
     - 3〜5
     - ファイルI/O負荷を考慮

.. warning::
   スレッド数を増やしすぎると、クロール対象のサーバーに過度な負荷をかけます。
   適切な値を設定してください。

.. note::
   新規作成時のデフォルトのスレッド数は、Webクローラーが ``1``、
   ファイルクローラーが ``5`` です。また、リクエスト間隔(間隔)のデフォルトは
   Webクローラーが ``10000`` ミリ秒、ファイルクローラーが ``1000`` ミリ秒です。

   各スレッドは 1 つのURLを処理するたびに間隔の時間だけ待機します。そのため、Webクローラーのデフォルト(1スレッド、10000ミリ秒)では、1時間に処理できるURLは多くても約360件です。
   数千ページ以上のサイトをクロールする場合は、対象サーバーへの負荷を考慮したうえで、スレッド数を増やすか間隔を短くしてください。

クロール間隔
------------

クロールを実行する頻度を指定します。

::

    # 時間指定
    クロール間隔: 3600000  # ミリ秒(1時間)

    # または、スケジューラーで設定
    0 2 * * *  # 毎日午前2時

クロール順序
------------

クロール設定の設定パラメーターに ``config.crawl.order`` を指定すると、キューから URL を取り出す順序を
変更できます。値には以下のコンポーネント名を指定します。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 値
     - 取り出す順序
   * - ``sequentialUrlQueueOrder``
     - 重み降順、次に発見順（既定値）
   * - ``randomUrlQueueOrder``
     - ランダム（シードはセッションごとに固定）
   * - ``depthFirstUrlQueueOrder``
     - 深い階層から先に取り出す
   * - ``newestFirstUrlQueueOrder``
     - 後から見つかった URL を先に取り出す
   * - ``weightFirstUrlQueueOrder``
     - 重み降順のみ（同じ重みの並びは検索エンジンに任せる）

既定では重みは一律のため、カスタムの ``UrlQueueWeigher`` を導入しない限りすべてが同じ重みになり、
``sequentialUrlQueueOrder`` は実質的に発見順での取り出しになります。
``sequentialUrlQueueOrder`` は重みを第一のソートキーとしているため、weigher を導入すれば
``config.crawl.order`` を設定しなくても取り出し順が変わります。
``weightFirstUrlQueueOrder`` との違いは同じ重みの場合の扱いだけで、重み付けされた大量のキューに対して
重みだけで次を決めたい場合に選択します。

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder`` は厳密な深さ優先探索ではありません。クローラーは URL をまとめて
取り出し、そのバッチを処理し終えてから次のバッチを取り出すため、処理中に見つかったより深い
URL は次のバッチに回ります。キュー全体が 1 つのバッチに収まる規模のクロールでは、どの順序を
指定しても階層ごとの取り出しになります。

解決できないコンポーネント名を指定した場合は警告をログに出力し、既定の順序で動作します。

.. note::
   以前のバージョンの ``config.crawl.order=sequential`` と ``config.crawl.order=random`` はそのまま指定できます。

URL の大文字小文字の区別
--------------------------

``/Docs/Index.html`` と ``/docs/index.html`` のように、大文字小文字だけが異なる URL に同じページを返すサーバーがあります。既定では |Fess| はこれらを別の URL として扱い、別々の文書としてインデックスします。

15.11 から、Web クロール設定またはファイルクロール設定の「設定パラメーター」に次の値を指定すると、これらを同じ URL として扱います。

::

    config.url.ignore.case=true

既定値は ``false`` です。``true`` にすると、|Fess| はクロールキューに入れるすべての URL（開始 URL（パス）、ページ内のリンク、ディレクトリの子、リダイレクト先）のスキーム、ホスト、パスを小文字に変換します。大文字小文字だけが異なる URL は 1 つの URL にまとまり、1 つの文書になります。ユーザー情報、クエリ、フラグメントは変換しません。また、このクロール設定では robots.txt の ``Allow:`` と ``Disallow:`` も大文字小文字を区別せずに照合します。

.. warning::
   Windows のファイル共有や IIS など、URL の大文字小文字を区別しないサーバーに対してのみ有効にしてください。大文字小文字を区別するサーバーでは、小文字に変換した URL が存在せず、取得できないことがあります。

次の点に注意してください。

- URL フィルター（対象 URL・除外 URL）、パスマッピング、ラベルの正規表現、``url`` フィールドには、小文字に変換した URL が渡されます。パターンは小文字で記述してください。
- パーセントエンコードされた非 ASCII 文字は変換しません。``s3:`` と ``gcs:`` の URL は、オブジェクトキーが大文字小文字を区別するため変換しません。
- 大文字小文字が混在した URL で登録済みの文書は変換されません。管理画面の検索画面（システム情報 > 検索）で削除してから、再度クロールしてください。
- データストアクロールは対象外です。データストアクロールの ``url`` を変換する場合は、データストア設定のスクリプトで変換してください。

ファイルサイズの設定
====================

クロールするファイルサイズの上限を設定できます。

取得するファイルサイズの上限
----------------------------

クローラー設定の「設定パラメーター」に以下を追加:

::

    client.maxContentLength=10485760

10MBまでのファイルを取得します。デフォルトでは制限なしです。

.. note::
   大きなファイルをクロールする場合は、メモリ設定も調整してください。
   詳細は :doc:`setup-memory` を参照してください。

インデックスするファイルサイズの上限
------------------------------------

ファイルの種類ごとにインデックスするサイズの上限を設定できます。

**デフォルト値:**

- HTMLファイル: 2.5MB
- その他のファイル: 10MB

**設定ファイル:** ``app/WEB-INF/classes/crawler/contentlength.xml``

**デフォルト設定:**

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
            "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
            <include path="crawler/container.xml" />

            <component name="contentLengthHelper"
                    class="org.codelibs.fess.crawler.helper.ContentLengthHelper" instance="singleton">
                    <property name="defaultMaxLength">10485760</property><!-- 10M -->
                    <postConstruct name="addMaxLength">
                            <arg>"text/html"</arg>
                            <arg>2621440</arg><!-- 2.5M -->
                    </postConstruct>
            </component>
    </components>

**カスタマイズ例（PDFファイルを5MBまで処理する設定を追加）:**

::

    <postConstruct name="addMaxLength">
            <arg>"application/pdf"</arg>
            <arg>5242880</arg><!-- 5M -->
    </postConstruct>

.. warning::
   扱うファイルサイズを増やす場合は、クローラーのメモリ設定も増やしてください。

.. note::
   ドキュメントから抽出したテキストが約37MBを超える場合(非常に大きなExcelファイルなど)、既定の上限によりテキストが切り詰められるか、ドキュメントがスキップされます。
   上限を引き上げる方法は `非常に大きな抽出テキストの上限を引き上げる`_ を参照してください。この設定は ``opensearch.yml`` ではなく、OpenSearchのJVMシステムプロパティです。

非常に大きな抽出テキストの上限を引き上げる
==========================================

概要
----

OpenSearchは、JSONドキュメント内の50,000,000文字を超える文字列を読み込めません。
クローラーはドキュメントから抽出したテキストをbase64文字列(UTF-8のテキストの4/3倍のサイズ)としてクロールデータのインデックスに保存するため、
抽出テキストが約37MB以上になる場合(非常に大きなExcelファイルなど)にこの上限に達します。
マルチバイトのテキストはUTF-8で1文字3バイトのため、より少ない文字数で上限に達します。

既定では、 |Fess| は次のようにして上限の範囲内で動作します:

- ``TikaExtractor`` は抽出テキストをUTF-8で36,000,000バイトで切り詰めます( ``maxTextBytes`` )。そこまでのテキストはインデックスされ、警告がログに出力されます。
- ``OpenSearchDataService`` は37,000,000バイトを超えるクロールデータを保存しません( ``maxDataSize`` )。警告がログに出力され、そのドキュメントはインデックスされません。
- OpenSearchが読み込めないクロールデータがすでに保存されている場合は、インデックス更新処理が警告を出力して削除するため、1件のドキュメントでクロールが止まることはありません。

上限の引き上げ
--------------

より大きなテキストをインデックスするには、次の4つの設定をあわせて引き上げます。例では上限を100MB(104857600)にします。

1. **OpenSearch**: OpenSearchの ``config/jvm.options`` (または環境変数 ``OPENSEARCH_JAVA_OPTS`` 。コンテナの場合はcomposeファイルなど)に以下の行を追加し、すべてのOpenSearchノードを再起動します。これはJVMのシステムプロパティであり、 ``opensearch.yml`` に記述すると ``unknown setting`` エラーで起動しなくなります。

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **クローラープロセス**: クローラーもデータを読み戻すため、 ``fess_config.properties`` の ``jvm.crawler.options`` に同じオプションを追加します(:doc:`setup-memory` を参照)。値の他の既定オプションは残し、 ``-Xmx`` もあわせて引き上げてください。

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``maxDataSize``: ``app/WEB-INF/classes/crawler_opensearch+dataService.xml`` を次の内容で作成します。

   ::

       <?xml version="1.0" encoding="UTF-8"?>
       <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
               "http://dbflute.org/meta/lastadi10.dtd">
       <components namespace="fessCrawler">
               <component name="dataService"
                       class="org.codelibs.fess.crawler.service.impl.OpenSearchDataService">
                       <arg>crawlerConfig</arg>
                       <property name="maxDataSize">74000000</property>
               </component>
       </components>

4. ``maxTextBytes``: ``app/WEB-INF/classes/crawler/extractor+tikaExtractor.xml`` にプロパティを追加します。

   ::

       <component name="tikaExtractor"
               class="org.codelibs.fess.crawler.extractor.impl.TikaExtractor">
               <property name="maxCompressionRatio">100</property>
               <property name="maxUncompressionSize">10000000</property>
               <property name="maxTextBytes">72000000</property>
       </component>

設定値の決め方
--------------

base64ではnバイトが 4 * ceil(n / 3) 文字になるため、次の大小関係を保ってください:

``maxTextBytes`` < ``maxDataSize`` <= ( ``opensearch.xcontent.string.length.max`` の値) * 3/4

100MBの例では 104857600 * 3/4 = 78,643,200 のため、 ``maxDataSize`` を74,000,000、 ``maxTextBytes`` を72,000,000にするとメタデータ分の余裕が残ります。
``opensearch.xcontent.string.length.max`` の値は2,147,483,647までの整数です。

.. warning::
   OpenSearchはこのようなドキュメントを解析するたびに上限サイズの文字列をメモリに保持し、クローラーも同様のため、OpenSearchとクローラーのヒープもあわせて増やしてください。
   ドキュメントをインデックスするときにも同じ上限が適用されるため、インデックスされる抽出テキストもその範囲に収まる必要があります。
   クロール対象のファイルサイズの上限は別の設定です( `インデックスするファイルサイズの上限`_ を参照)。

単語の長さ制限
==============

概要
----

英数字だけの長い文字列や連続する記号は、インデックスサイズの増加やパフォーマンス劣化を引き起こします。
そのため、|Fess| ではデフォルトで以下の制限を設けています:

- **連続する英数字**: 20文字まで
- **連続する記号**: 10文字まで

設定方法
--------

``fess_config.properties`` を編集します。

**デフォルト設定:**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**例: 制限を緩和する場合**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   上限を超える半角英数字の連続は、先頭から上限の文字数までだけが索引に登録されます。そのため、既定の ``20`` では、たとえば 34 文字の語を全体で指定して検索しても、一致しないことがあります。長い英数字列を全体で検索する必要がある場合(例: シリアル番号、トークン、長い複合語、長いクラス名など)は、この値を大きくして、再度クロールしてください。ただし、インデックスサイズが増加します。

プロキシの設定
==============

概要
----

イントラネット内から外部サイトをクロールする場合、ファイアウォールにブロックされることがあります。
その場合はプロキシサーバーを経由してクロールします。

設定方法
--------

管理画面のクロール設定で、「設定パラメーター」に以下を追加します。

**基本的なプロキシ設定:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**認証が必要なプロキシ:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**SOCKS5 プロキシ (15.10 以降):**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- ``client.socksProxyHost`` と ``client.socksProxyPort`` の両方を指定してください。片方だけでは、プロキシを使わずに直接接続します。
- SOCKS プロキシは認証なしで使用します。
- サイトのホスト名はクローラーが名前解決し、プロキシには IP アドレスを渡します。そのため、プロキシ側でしか名前解決できないホスト名は接続に失敗します。
- 既定の HTTP クライアント (HttpClient 5) に適用されます。15.9 以前はこれらのキーを無視し、直接接続します。

**特定のホストをプロキシから除外:**

プロキシから除外するホストは、クロール設定の設定パラメーターではなく、JVMシステムプロパティで設定します。
``fess.in.sh`` (Linux/Mac) または ``fess.in.bat`` (Windows) で環境変数 ``FESS_NON_PROXY_HOSTS`` を設定してください。

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

全てのクロール設定共通のプロキシ設定
------------------------------------

個々のクロール設定でプロキシを指定していない場合に適用される、クローラー共通の
プロキシを ``fess_config.properties`` で設定できます。

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

この設定はクローラーが対象に持つ全てのクロール設定に適用されます
(クロール設定側で ``client.proxyHost`` / ``client.proxyPort`` を指定している場合は、
そのクロール設定の値が優先されます)。

システム全体(JVM)のプロキシ設定
---------------------------------

クローラーだけでなく、SSO や LLM 連携など |Fess| のすべてのHTTP通信をプロキシ経由に
する場合は、``fess.in.sh`` (Linux/Mac) または ``fess.in.bat`` (Windows) で
環境変数を設定します。これらは JVM のシステムプロパティ
(``-Dhttp.proxyHost`` など)に変換されます。

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

.. note::
   ``FESS_PROXY_HOST`` / ``FESS_PROXY_PORT`` は HTTP と HTTPS の両方に適用されます。
   シェルの ``http_proxy`` / ``https_proxy`` / ``no_proxy`` 環境変数は JVM では
   参照されないため、これらを設定しても効果はありません。

robots.txt の設定
=================

概要
----

robots.txt は、クローラーに対してクロール可否を指示するファイルです。
|Fess| はデフォルトで robots.txt を遵守します。``Allow:`` と ``Disallow:`` の規則のほか、 ``Crawl-delay`` 行、および 15.10 からは ``Request-rate`` 行と ``Visit-time`` 行も尊重します（ :doc:`rate-limiting` を参照）。

設定方法
--------

robots.txt を無視する場合は、``fess_config.properties`` を編集します。

::

    crawler.ignore.robots.txt=true

このプロパティのデフォルトは ``false`` で、|Fess| は robots.txt を遵守します。
``true`` に設定すると robots.txt を無視します。

.. warning::
   外部サイトをクロールする場合は、robots.txt を遵守してください。
   無視すると、サーバーに過度な負荷をかけたり、利用規約に違反する可能性があります。

robots メタタグと X-Robots-Tag ヘッダー
---------------------------------------

|Fess| は、HTML のページの robots メタタグ（ ``<meta name="robots" content="noindex">`` ）や ``X-Robots-Tag`` レスポンスヘッダーで指定された robots ディレクティブにも従います。

- ``noindex`` : 文書を索引しません。
- ``nofollow`` : ページのリンクをたどりません。
- ``none`` : ``noindex`` と ``nofollow`` の両方を指定したのと同じです。

HTML のページでは、メタタグとヘッダーの両方を読み取ります。PDF や Office ファイルなど HTML 以外の文書にはメタタグがないため、15.10 からは ``X-Robots-Tag`` ヘッダーに ``noindex`` または ``none`` があれば索引しません。

値はディレクティブごとに読み取ります。

- ディレクティブは ``noindex, nofollow`` のようにカンマで区切ります。各ディレクティブは、大文字・小文字と前後の空白を区別せずに全体で比較します。そのため、 ``max-image-preview:none`` や ``unavailable_after: ...`` のような値を取るディレクティブは、 ``none`` や ``noindex`` とはみなされません。
- ``googlebot: noindex`` のように名前とコロンで始まる値は、特定のクローラー向けの規則とみなされ、値全体が無視されます。 |Fess| の名前を付けた規則も読み取られないため、ディレクティブは名前を付けずに書いてください。
- HTML のページでは、空白だけで区切ったディレクティブ（ ``noindex nofollow`` ）も読み取ります。

ページが索引しないよう求める前に索引された文書は、クロールでは削除されません。検索結果から消すには、検索リスト（管理画面）で削除してください。

robots メタタグと ``X-Robots-Tag`` ヘッダーを無視する場合は、 ``fess_config.properties`` に次のプロパティを設定します（デフォルトは ``false`` ）。

::

    crawler.ignore.robots.tags=true

特定のクロール設定だけで無視する場合は、その設定の「設定パラメーター」に ``config.ignore.robots.tags=true`` を追加します。この値はプロパティより優先されるため、プロパティが ``true`` でも、 ``config.ignore.robots.tags=false`` を指定したクロール設定ではディレクティブに従います。

User-Agent の設定
=================

クローラーのUser-Agentを変更できます。

Webクローラーの場合
-------------------

Webクローラーには専用の「ユーザーエージェント」フィールドがあります。
クロール設定の編集画面で「ユーザーエージェント」フィールドに値を入力してください。

::

    ユーザーエージェント: MyCompanyCrawler/1.0

.. note::
   Webクロール設定では、「設定パラメーター」に ``client.userAgent`` を指定しても
   専用の「ユーザーエージェント」フィールドの値で上書きされます。
   Webクローラーでは必ず専用フィールドを使用してください。

ファイルクローラーなどの場合
----------------------------

専用のユーザーエージェントフィールドを持たないクローラーでは、
クロール設定の「設定パラメーター」に追加して指定します。

::

    client.userAgent=MyCompanyCrawler/1.0

エンコーディング設定
====================

クロールデータのエンコーディング
--------------------------------

``fess_config.properties`` で設定:

::

    crawler.crawling.data.encoding=UTF-8

ファイル名のエンコーディング
----------------------------

ファイルシステムのファイル名のエンコーディング:

::

    crawler.document.file.name.encoding=

文書の文字コードの判定
----------------------

**HTML（ウェブクロール）:**

ページの ``<meta>`` に文字コード（ ``charset`` ）の指定があれば、それを使います。 ``<meta>`` は、ページの先頭 2048 バイト（既定値）から探します。
``<meta>`` の指定がないときは、HTTP の ``Content-Type`` の ``charset`` を手がかりにして、先頭のバイト列から文字コードを判定します。
``Content-Type`` の ``charset`` は、バイト列と食い違うときには採用されません。

``<meta>`` の指定は BOM より優先されます。UTF-8 の BOM があるページに Shift_JIS の ``<meta>`` が書かれているように、
両者が食い違っていると、 ``<meta>`` の文字コードで読むため、文字化けします。 ``<meta>`` を実際の文字コードに合わせてください。

**Markdown:**

Markdown（ ``.md`` ）は、文字コードを判定しません。BOM（UTF-8、UTF-16、UTF-32）があればそれに従い、なければ ``markdownExtractor`` の
``encoding`` （既定は ``UTF-8`` ）で読みます。そのため、Shift_JIS や EUC-JP などの UTF-8 以外の Markdown は、 ``encoding`` を設定しないと文字化けします
（同じ内容の ``.txt`` ファイルは判定されて読めます）。 ``encoding`` は ``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml`` を
次の内容で作成して設定します。

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
            "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
            <include path="crawler/container.xml" />
            <component name="markdownExtractor"
                    class="org.codelibs.fess.crawler.extractor.impl.MarkdownExtractor">
                    <property name="encoding">Shift_JIS</property>
            </component>
    </components>

``encoding`` は、すべての Markdown に同じ値が使われます。文字コードの異なる Markdown が混在する場合は、UTF-8 に揃えてください。

クロールのトラブルシューティング
================================

クロールが開始されない
----------------------

**確認事項:**

1. スケジューラーが有効か確認

   - 「スケジューラー」メニューで「Default Crawler」ジョブが有効か確認

2. クロール設定が有効か確認

   - クロール設定一覧で対象の設定が有効になっているか確認

3. ログを確認

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

クロールが途中で停止する
------------------------

**考えられる原因:**

1. **メモリ不足**

   - ``fess-crawler.log`` に ``OutOfMemoryError`` がないか確認
   - クローラーのメモリを増やす(詳細は :doc:`setup-memory`)

2. **ネットワークエラー**

   - タイムアウト設定を調整(クロール設定の「設定パラメーター」で指定)

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` は接続確立のタイムアウト、
     ``client.soTimeout`` はデータ受信のタイムアウトで、いずれも単位はミリ秒です。

3. **クロール対象のエラー**

   - 404エラーが多発していないか確認
   - ログでエラー詳細を確認

特定のページがクロールされない
------------------------------

**確認事項:**

1. **URLパターンの確認**

   - 除外URLパターンに該当していないか確認

2. **robots.txt の確認**

   - 対象サイトの ``/robots.txt`` を確認

3. **認証の確認**

   - 認証が必要なページの場合、認証設定を確認

4. **深さ制限**

   - リンクの階層が深さ制限を超えていないか確認

5. **最大アクセス数**

   - 最大アクセス数に達していないか確認

クロールが遅い
--------------

**対策:**

1. **スレッド数を増やす**

   - 並列クロール数を増やす(ただし、対象サーバーの負荷に注意)

2. **不要なURLを除外**

   - 画像やCSSファイルなどを除外URLパターンに追加

3. **タイムアウト設定を調整**

   - 応答が遅いサイトの場合、タイムアウトを短くする

4. **クローラーのメモリを増やす**

   - 詳細は :doc:`setup-memory`

ベストプラクティス
==================

クロール設定の推奨事項
----------------------

1. **適切なスレッド数の設定**

   対象サーバーに過度な負荷をかけないよう、適切なスレッド数を設定します。

2. **URLパターンの最適化**

   不要なファイル(画像、CSS、JavaScriptなど)を除外することで、
   クロール時間を短縮し、インデックスの品質を向上させます。

3. **深さ制限の設定**

   サイト構造に応じて適切な深さを設定します。
   深さを空欄(無制限)にするのは、サイト全体をクロールする場合のみにします。

4. **最大アクセス数の設定**

   想定外に大量のページをクロールしないよう、上限を設定します。

5. **クロール間隔の調整**

   更新頻度に応じて適切な間隔を設定します。

   - 頻繁に更新されるサイト: 1時間〜数時間ごと
   - あまり更新されないサイト: 1日〜1週間ごと

スケジュール設定の推奨事項
--------------------------

1. **夜間実行**

   サーバー負荷が低い時間帯(例: 深夜2時)に実行します。

2. **重複実行の回避**

   前回のクロールが完了してから次のクロールを開始するよう設定します。

3. **エラー時の通知**

   クロール失敗時にメール通知を設定します。

参考情報
========

- :doc:`crawler-advanced` - クローラー詳細設定
- :doc:`crawler-thumbnail` - サムネイル設定
- :doc:`setup-memory` - メモリ設定
- :doc:`admin-logging` - ログ設定
- :doc:`datastore/ds-overview` - データストアクロールの概要(データベースなど各種データソース)
- :doc:`datastore/ds-database` - データベースクロールの設定
- :doc:`rank-fusion` - ハイブリッド検索とランクフュージョン
- :doc:`../admin/webconfig-guide`
- :doc:`../admin/fileconfig-guide`
- :doc:`../admin/dataconfig-guide`
- :doc:`datastore/index`
- :doc:`search-basic`
