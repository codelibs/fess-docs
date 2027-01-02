==============
簡単構築ガイド
==============

はじめに
========

|Fess|\ （フェス）は、オープンソースの全文検索サーバーです。
Webサイトやファイルサーバーなどを対象にクロール（巡回）し、収集したコンテンツを横断検索できます。

ここでの説明は素早く |Fess| に触れてみたい人向けのものです。
|Fess| を利用するための最小限の手順を記述します。

どちらの方法を使う？
====================

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Docker（推奨）
     - ZIP パッケージ
   * - 事前準備
     - Docker と Docker Compose
     - Java 21（OpenSearch は ``fess-setup`` コマンドでインストールします）
   * - 起動の手軽さ
     - ◎ コマンド数行のみ
     - △ Java をインストールし、数個のセットアップコマンドを実行
   * - こんな人に
     - まず試してみたい人
     - Docker を使えない環境の人

どちらの方法でも |Fess| と OpenSearch を実行します。試すには、4 GB 以上のメモリと 10 GB 以上の空きディスク容量が必要です
（Docker Desktop では、Docker に割り当てたメモリを指します）。本番環境では 8 GB 以上のメモリを推奨します。
詳しくは :doc:`システム要件 <15.10/install/prerequisites>` を参照してください。

Docker を使った起動（推奨）
===========================

所要時間の目安：**初回 5〜10 分程度**\ （Docker イメージのダウンロード時間を含む）

Docker と Docker Compose がインストールされている場合、以下のコマンドで |Fess| をすぐに起動できます。

**コマンド 1 つで起動する**

インストールスクリプトは |Fess| と OpenSearch を起動し、検索を試せるように |Fess| のドキュメントを最大 50 ページ登録して、URL と管理者パスワードを表示します。

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh |
        FESS_SAMPLE_URL=https://fess.codelibs.org/ja/stable/admin/index.html bash -s -- --sample

このスクリプトは Linux（WSL2 を含む）と macOS に対応しています。Windows の場合は :doc:`setup` を参照してください。

Docker Compose 2.24.4 以降が必要です。実行前にスクリプトの内容を確認する方法とオプションは `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__ を参照してください。手順を追って起動する場合は、以下の手順に従ってください。

**1. 設定ファイルのダウンロード**

::

    $ mkdir fess-docker && cd fess-docker
    $ curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    $ curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

**2. コンテナの起動**

Linux では、OpenSearch のために ``vm.max_map_count`` が 262144 以上である必要があります。``sysctl vm.max_map_count`` で現在の値を確認し、小さい場合はコンテナを起動する前に引き上げてください::

    $ sudo sysctl -w vm.max_map_count=262144

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**3. 起動の確認**

数分後、以下の URL にアクセスしてください：

- 検索画面: http://localhost:8080/
- 管理画面: http://localhost:8080/admin （admin/admin でログイン）

.. warning::

   初回ログイン時に、新しい管理者パスワード（8 文字以上）の設定を求められます。

**4. 停止方法**

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

より詳細な Docker 環境の設定については、:doc:`Docker インストールガイド <15.10/install/install-docker>` を参照してください。

----

ZIP パッケージを使った起動
==========================

所要時間の目安：**初回 20〜30 分程度**\ （Java のインストールと OpenSearch のダウンロード時間を含む）

Docker を使用しない場合は、以下の手順で ZIP パッケージから起動できます。
|Fess| には検索エンジンが同梱されていないため、ZIP パッケージに含まれる ``fess-setup`` コマンドで
OpenSearch をダウンロードし、|Fess| に必要なプラグインをインストールします。

.. note::

   ここでの手順は、|Fess| を試すための簡易な起動方法です。OpenSearch は認証なしで動作し、サービス登録も行いません。
   ZIP パッケージ自体は本番環境でも利用できます。本番環境を構築する場合は、
   :doc:`Windows へのインストール <15.10/install/install-windows>` または
   :doc:`Linux へのインストール <15.10/install/install-linux>` （Linux では RPM/DEB パッケージを推奨）と、
   :doc:`セキュリティ設定 <15.10/install/security>` を参照してください。

事前準備
--------

起動する前に Java 21 をインストールしてください。`Eclipse Temurin <https://adoptium.net/temurin>`__ の Java 21 を推奨します。
Windows では、環境変数 ``JAVA_HOME`` も設定してください（未設定の場合、``bin\fess.bat`` はエラーで終了します）。
OpenSearch を事前にインストールする必要はありません。ステップ 2 でインストールします。

.. note::

   OpenSearch の公式ビルドが提供されているのは Linux と Windows のみです。macOS では
   ``fess-setup install opensearch`` はエラーで終了します。Docker を使用するか、
   Homebrew で OpenSearch をインストールする方法は :doc:`15.10/install/install-linux` を参照してください。

ステップ 1: ダウンロードと展開
------------------------------

`GitHubのリリースサイト <https://github.com/codelibs/fess/releases>`__ から最新の\ |Fess|\ のZIPパッケージをダウンロードし、
展開してディレクトリに移動します。

::

    $ unzip fess-x.y.z.zip
    $ cd fess-x.y.z

ステップ 2: OpenSearch のインストール
-------------------------------------

``fess-setup`` は ``root`` ではなく一般ユーザーで実行してください。OpenSearch は ``root`` では起動しません。

::

    # Linux
    $ bin/fess-setup install opensearch

    # Windows
    > bin\fess-setup.bat install opensearch

このコマンドは、この |Fess| が対応するバージョンの OpenSearch を |Fess| ディレクトリ内の ``opensearch/`` にダウンロードし、
|Fess| に必要な 4 つのプラグインをインストールして、|Fess| に必要な設定を ``config/opensearch.yml`` に追加します。
``bin/fess`` はこの OpenSearch を自動的に見つけるため、OpenSearch を同じホストで実行する限り、設定ファイルを編集する必要はありません。

.. warning::

   このコマンドは ``plugins.security.disabled: true`` を設定するため、OpenSearch は認証なしでリクエストを受け付けます。
   デフォルトではループバックアドレスのみで待ち受けます。ネットワークに公開しないでください。
   本番環境向けの設定は :doc:`15.10/install/security` を参照してください。

すべてのコマンド（Node.js やプラグインのインストール、``check`` など）については、:doc:`15.10/install/fess-setup` を参照してください。

ステップ 3: OpenSearch と |Fess| の起動
---------------------------------------

先に OpenSearch を起動し、次に |Fess| を起動します。

::

    # Linux
    $ opensearch/opensearch-3.10.1/bin/opensearch -d
    $ bin/fess

.. code-block:: bat

    :: Windows（それぞれ別のコマンドプロンプトで実行）
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

|Fess| の起動まで 30 秒ほど待ってから、以下にアクセスします。

- http://localhost:8080/ （検索画面）
- http://localhost:8080/admin （管理画面 - ログイン: admin/admin）

インストールを確認するには、``bin/fess-setup check`` を実行します（Windows では ``bin\fess-setup.bat check``）。
OpenSearch に接続できるか、|Fess| に必要なプラグインが入っているかを報告します。

管理 UI にアクセス
------------------

\http://localhost:8080/admin にアクセスします。
デフォルトの管理者アカウントのユーザー名/パスワードは、admin/admin になります。

.. warning::

   初回ログイン時に、新しい管理者パスワード（8 文字以上）の設定を求められます。

|Fess| の停止（ZIP版）
----------------------

Ctrl-C や kill コマンド等で fess のプロセスを停止します。
続けて、OpenSearch も同様に停止します（プロセスを ``kill`` するか、フォアグラウンドで実行している場合は Ctrl-C）。

----

クロール設定と検索
==================

**1. クロール設定の作成**

ログイン後、左側のメニューの「クローラー」>「ウェブ」をクリックします。
「新規作成」ボタンをクリックして、ウェブクロールの設定情報を作ります。

以下の情報を入力してください：

- **名前**: クロール設定の名前（例：会社のWebサイト）
- **URL**: クロール対象の URL（例：https://fess.codelibs.org/ja/）
- **クロール対象とするURL**: ``https://fess.codelibs.org/ja/.*``\ （このサイトの外に出ないようにします）
- **最大アクセス数**: クロールするページ数の上限（初めての場合は ``10`` 程度の小さい値を推奨）
- **間隔**: クロールの間隔（ミリ秒）（デフォルトの ``10000`` ミリ秒を推奨）

入力欄はタブに分かれています。「名前」と「URL」は「基本」、「クロール対象とするURL」は「対象と除外」、「最大アクセス数」と「間隔」は「クロール設定」のタブにあります。

.. warning::

   最大アクセス数を大きくしすぎると、対象サイトに過剰な負荷をかける場合があります。
   動作確認の際は必ず小さい値（10〜100程度）から始めてください。
   自分が管理していないサイトをクロールする場合は、robots.txt の設定に従ってください。

**2. クロールの実行**

左側のメニューの「システム」>「スケジューラ」をクリックします。
「Default Crawler」ジョブの「今すぐ開始」ボタンをクリックして、即座にクロールを開始できます。

スケジュール実行する場合は、「Default Crawler」を選択して、スケジュールを設定します。
開始時刻が 10:35 am の場合は、35 10 \* \* \* とします（フォーマットは「分 時 日 月 曜日」）。
更新すると、その時間以降にクロールが開始されます。

開始されているかどうかは、「システム情報」>「クロール情報」で確認できます。
クロール完了後、「クロール情報」でセッションを開くと、「インデックスのサイズ (ウェブ/ファイル)」で登録された件数を確認できます。

**3. 検索**

クロール完了後、\http://localhost:8080/ にアクセスし、たとえば ``Fess`` を検索すると検索結果が表示されます。

次のステップ
============

最初の検索ができたら、自分のデータと利用者で |Fess| を試してみてください。
Docker では、以下で挙げるデータストア、AI、MCP のプラグインは、``compose.yaml`` の ``FESS_PLUGINS`` に列挙して追加します。
すべて空白で区切って 1 行にまとめてください。管理画面からインストールしたプラグインは、コンテナを作り直すと失われます。
``compose-openai.yaml`` のように ``FESS_PLUGINS`` を設定するファイルも使う場合は、すべてのプラグインをそのファイルに列挙してください。そのファイルの行が ``compose.yaml`` の行を置き換えるためです。
シングルサインオンのプラグインは、イメージにすでに含まれています。
ZIP、RPM、DEB のパッケージでは、**システム** → **プラグイン** からプラグインを追加します（追加後に |Fess| を再起動してください）。
プラグインは、お使いの |Fess| に合うバージョンを使ってください。

権限を考慮して自分のファイルサーバーを検索する
----------------------------------------------

|Fess| は、SMB で Windows のファイル共有や NAS をクロールし、各ファイルのアクセス制御リスト（ACL）を読み取ります。
詳しくは :doc:`articles/file-server-search` を参照してください。

.. warning::

   新しいクロール設定の **パーミッション** には ``{role}guest`` が入っているため、ログインしていないユーザーは、
   ACL で制限されたファイルも含め、その設定でクロールしたすべての文書を検索できます。
   ファイルの権限で検索結果を制限するには、**パーミッション** から ``{role}guest`` を削除してクロールをもう一度実行するか、
   **システム** → **全般** の **ログインが必要** を有効にして、ログインしないと誰も検索できないようにします。

利用者が読み取りを許可されたファイルを検索できるようにするには、Active Directory や LDAP との連携を通じて、
|Fess| が利用者のグループも把握している必要があります。:doc:`articles/guide-05` を参照してください。
Docker では、**ログインが必要** を含め、**全般** のページで保存した設定は、|Fess| のコンテナを作り直すと失われます。
:doc:`articles/guide-15` を参照してください。
**ログインが必要** を有効に保つには、``fess01`` の ``environment`` に ``FESS_SYSTEM_LOGIN_REQUIRED=true`` を追加します。

データソースを接続する
----------------------

データストアプラグインは、Microsoft 365、SharePoint、Google Workspace、Slack、Confluence と Jira、
Box、Dropbox、Notion、Salesforce、データベースなどからコンテンツを取り込みます。
まず :doc:`articles/datastore-basics` を読み、各プラグインについては :doc:`コネクタリファレンス <15.10/config/datastore/index>` を参照してください。
既定の設定では、取り込んだ文書はログインしなくても検索できます。

シングルサインオンを設定する
----------------------------

プラグインを使うと、Microsoft Entra ID、OpenID Connect、SAML、SPNEGO（Windows 統合認証）でログインできます。
:doc:`articles/guide-15` を参照してください。

AI 検索モードを試す（Experimental）
-----------------------------------

AI 検索モードでは、利用者が質問すると、根拠にした文書へのリンクを添えた回答が返ります。
LLM は、Ollama で自分で実行するモデルか、クラウドサービスのどちらかを選びます。
質問と、見つかった文書の内容は、その LLM に送信されます。
このモードは既定で無効です。Experimental の機能のため、非互換な変更や削除を行う可能性があります。
:doc:`articles/guide-19` を参照してください。

AI エージェントから |Fess| を使う（MCP）
----------------------------------------

``fess-webapp-mcp`` プラグインを入れると、|Fess| は Model Context Protocol（MCP）のサーバーになります。
Claude Code などの AI エージェントが、インデックスに登録した文書を検索して読めるようになります。
検索結果は検索画面と同じようにロールで絞り込まれ、|Fess| 側で LLM を設定する必要はありません。

上記の Docker の構成では、``compose.yaml`` の ``fess01`` の ``environment`` に次の行を追加します
（すでに ``FESS_PLUGINS`` の行がある場合は、その行にプラグインを追加してください）。

.. code-block:: yaml

    - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"

もう一度 ``up -d`` のコマンドを実行し、|Fess| の起動を待ちます。
これで |Fess| のコンテナが作り直されるため、**全般** のページで保存した設定はリセットされます。
**ログインが必要** を有効にしていた場合は、:doc:`articles/guide-15` の手順で復元するか、
上の行と並べて ``FESS_SYSTEM_LOGIN_REQUIRED=true`` を追加してください。
**ログインが必要** が有効な間は、アクセストークン認証に切り替えるまで、``/mcp`` はすべてのリクエストを拒否します（:doc:`articles/guide-20`）。

次に、エージェントにエンドポイントを登録します。Claude Code の場合は次のとおりです。

.. code-block:: bash

    claude mcp add --transport http fess http://localhost:8080/mcp

.. warning::

   既定では、``/mcp`` は認証を必要としません。到達できる人は誰でも、ログインしていないユーザーに見える内容を
   検索して読むことができます。Compose ファイルはポート 8080 をすべてのインターフェースで公開するため、
   この手順はほかの人が到達できないマシンでのみ実行し、|Fess| を共有する前にアクセストークンを必須にしてください。

認証、権限、そのほかの AI エージェントについては :doc:`articles/guide-20` を参照してください。

さらに詳しく
------------

* :doc:`ドキュメント一覧 <documentation>` - 完全なリファレンス
* :doc:`実践ガイド <guide>` - 活用事例と実践ガイドの記事
* :doc:`インストールガイド <15.10/install/index>` - 本番環境への導入方法
* :doc:`管理ガイド <15.10/admin/index>` - 設定と管理
* :doc:`API リファレンス <15.10/api/index>` - アプリケーションへの検索の組み込み
* `[連載] 簡単導入！ OSS全文検索サーバーFess入門 <https://news.mynavi.jp/techplus/series/_ossfess/>`__
* :doc:`開発者向け情報 <development>`
* `ディスカッションフォーラム <https://discuss.codelibs.org/c/fessja/>`__ - 質問や情報交換
* `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - 不具合の報告、機能の要望
