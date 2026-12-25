====================
fess-setup コマンド
====================

``bin/fess-setup`` （Windows では ``bin\fess-setup.bat`` ）は、 |Fess| の ZIP、RPM、DEB の各パッケージに同梱されているコマンドです（以下のパスの例は ZIP パッケージのものです）。 |Fess| に必要でありながら配布物に含まれていないもの、つまり |Fess| が必要とするプラグインを入れた OpenSearch、Playwright 系プラグインが使う Node.js、 |Fess| のプラグイン、テーマを導入します。インストール状態の診断もできます。 ``admin`` ユーザーの初期パスワードと暗号化キーも設定できます（ ``init`` ）。 暗号化キーを変更したときの、保存済みの値の移行もできます（ ``rekey`` ）。

|Fess| のディレクトリで実行します。引数を付けずに実行すると、コマンドの一覧を表示します。

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   RPM / DEB パッケージでは、 ``/usr/share/fess/bin`` の ``fess`` ・ ``fess-setup`` ・ ``fess.in.sh`` ・ ``generate-thumbnail`` は ``fess`` ユーザーの所有で、 ``fess`` ユーザーが書き換えられます。管理者が ``sudo`` で ``fess-setup`` を実行すると、 ``fess`` ユーザーが書き換えられるスクリプトを ``root`` で実行することになります。実行する前に、スクリプトが書き換えられていないことを確認してください。

終了コード
==========

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - コード
     - 意味
   * - ``0``
     - コマンドが成功しました。
   * - ``1``
     - コマンドが失敗しました。ダウンロードに失敗した、指定したバージョンが存在しない、このプラットフォーム向けの OpenSearch が配布されていない、 ``check`` が問題を検出した、などの場合です。
   * - ``2``
     - コマンドラインの誤りです。未知のコマンドを指定した、プラグイン名などの引数が不足している、などの場合です。

OpenSearch と Node.js の導入
============================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

この |Fess| が対応するバージョンの OpenSearch を |Fess| のディレクトリの ``opensearch/`` にダウンロードし、 |Fess| が必要とする 4 つのプラグイン（ ``opensearch-analysis-fess`` 、 ``opensearch-analysis-extension`` 、 ``opensearch-minhash`` 、 ``opensearch-configsync`` ）を導入したうえで、その ``config/opensearch.yml`` に次の設定を追記します。

- ``configsync.config_path`` （値はその OpenSearch の ``config/dictionary`` ディレクトリ）
- ``plugins.security.disabled: true``

また、 |Fess| が使用しない同梱プラグイン ``opensearch-security-analytics`` と ``opensearch-performance-analyzer`` を削除します。Docker イメージの OpenSearch と同じ構成です。配布物に含まれないプラグインは何もせずに進みます。

``opensearch.yml`` にすでにある設定は追記しません。また、 ``plugins.security.*`` の設定が 1 つでもある場合は ``plugins.security.disabled: true`` を追記しません。OpenSearch のディレクトリがすでにある場合はダウンロードを省略するため、既存のインストールに対して再実行すると、足りない設定だけが追記されます。

コマンドは追記した設定を表示し、続けて ``bin/fess.in.sh`` がこの OpenSearch を自動で見つけられるかどうかを表示します。 |Fess| のディレクトリの ``opensearch/`` の下で ``config/dictionary`` ディレクトリを持つ OpenSearch がこれ 1 つだけであれば見つけられます。このとき ``bin/fess.in.sh`` （Windows では ``bin\fess.in.bat`` ）が ``FESS_DICTIONARY_PATH`` を ``dictionary/`` に設定します。OpenSearch はこの相対パスを自身の設定ディレクトリを基準に解決するため、その OpenSearch の ``config/dictionary`` ディレクトリを指します。同じホストで動かす OpenSearch であれば、ほかに設定は必要ありません。見つけられない場合は、設定すべき ``SEARCH_ENGINE_HTTP_URL`` と ``FESS_DICTIONARY_PATH`` の値を表示します。設定方法は :doc:`install-linux` または :doc:`install-windows` を参照してください。相対パスにしておくと、OpenSearch のディレクトリが移動した場合（たとえば隣のディレクトリへアップグレードした場合）でも、 |Fess| が作成したインデックスは使い続けられます。絶対パスの ``FESS_DICTIONARY_PATH`` を設定することもできます。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - オプション
     - 説明
   * - ``--dest <dir>``
     - OpenSearch の展開先を、 |Fess| のディレクトリの ``opensearch/`` の代わりに指定します。 ``bin/fess.in.sh`` は、このディレクトリの外にある OpenSearch を探しません。
   * - ``--version <version>``
     - 導入する OpenSearch のバージョンです。プラグインも同じバージョンで導入されます。
   * - ``--keep-bundled-plugins``
     - 同梱プラグイン（ ``opensearch-security-analytics`` 、 ``opensearch-performance-analyzer`` ）を削除せず、配布物のまま残します。

OpenSearch の公式配布は Linux 向けと Windows 向けだけです。macOS などほかのプラットフォームでは、何もダウンロードせずに終了コード ``1`` で終了し、Homebrew で OpenSearch を導入して ``install opensearch-plugins`` でプラグインを入れる方法か、Docker を使う方法を案内します。

.. warning::

   ``plugins.security.disabled: true`` を設定した OpenSearch は、認証なしでリクエストを受け付けます。OpenSearch は ``network.host`` を設定しない限りループバックアドレスでのみ待ち受けます。それ以外のアドレスで待ち受ける前に、代わりにセキュリティプラグインを設定してください。詳細は :doc:`security` を参照してください。

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

すでにある OpenSearch に、 |Fess| が必要とする 4 つのプラグインを導入します。その OpenSearch の ``bin/opensearch-plugin install`` を 4 回実行する代わりに使えます。 ``--opensearch-home`` には OpenSearch のインストールディレクトリを指定します（必須）。 ``--version`` はプラグインのバージョンで、OpenSearch のバージョンと一致させる必要があります。

要求したバージョンでインストール済みのプラグインは、そのまま残します。別のバージョンのプラグインがある場合（前のリリースのプラグインが残っている OpenSearch のディレクトリなど）は、残りのプラグインも試したうえで、該当するプラグインごとにインストール済みのバージョンと要求したバージョン、 ``opensearch-plugin remove`` コマンドを表示し、終了コード ``1`` で終了します。それらのプラグインを削除してから、コマンドを再実行してください（ :doc:`upgrade` を参照）。

このコマンドは ``opensearch.yml`` を変更しません。 ``configsync.config_path`` などの設定は、 :doc:`install-linux` または :doc:`install-windows` に従って追加してください。

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

Playwright 系のプラグイン（Playwright クローラの ``fess-crawler-playwright`` とサムネイル生成の ``fess-thumbnail-playwright`` ）が必要とする Node.js を、 |Fess| のディレクトリの ``nodejs/`` にダウンロードします。 ``bin/fess.in.sh`` （Windows では ``bin\fess.in.bat`` ）がこれを見つけて ``PLAYWRIGHT_NODEJS_PATH`` を設定します。 ``--dest`` で |Fess| のディレクトリの外に展開した場合は、代わりに ``bin/fess.in.sh`` に追加する ``PLAYWRIGHT_NODEJS_PATH`` の行を表示します。 ``--version`` で別のバージョンの Node.js を指定できます。Playwright クローラについては :doc:`../config/crawler-advanced` を参照してください。

Windows サービスには ``fess.in.bat`` が設定する環境変数が引き継がれないため、サービスで使う場合は ``PLAYWRIGHT_NODEJS_PATH`` をシステム環境変数に設定してください。

初期設定
========

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

``fess_config.properties`` の、既定値が公開されている 2 つの値を設定します。 ``admin`` ユーザーの初期パスワード（ ``index.user.initial_password`` 、同梱の値は ``admin`` ）と、暗号鍵（ ``app.cipher.key`` 、同梱の値は ``___change__me___`` ）です。 |Fess| を初めて起動する前に、1 度だけ実行してください。ファイルにないキーは、 ``fess-setup`` が追加したことを示すコメントとともに追記されます。

初期パスワードは、 |Fess| が初回の起動時にユーザーのインデックスを作成するときに読み込まれます。以降は ``admin`` アカウントがインデックスに保存されているため、あとから ``init`` を実行しても ``admin`` ユーザーのパスワードは変わりません。

暗号鍵は、 |Fess| がクロール設定とデータストア設定に保存するパスワードの暗号化に使われ、ある鍵で保存した値は別の鍵では読めません。そのため ``init`` は、暗号鍵が同梱の値のまま（または空）の間だけ置き換えます。この理由で、2 回目の実行は、どちらの値も変更せずに失敗します。 ``--force`` を指定した場合は置き換えます。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - オプション
     - 説明
   * - ``--admin-password <password>``
     - 初期パスワードです。省略すると、英数字 16 文字のパスワードをランダムに生成し、 ``Password of the admin user:`` に続けて 1 度だけ表示します。パスワードは平文でファイルにも書き込まれます。コマンドラインに指定したパスワードは、同じマシンの他のユーザーにも見えます。 ``admin`` 、空、前後に空白がある文字列、制御文字を含む文字列は指定できません。 ``app.password.algorithm`` が ``bcrypt`` （既定値）または未設定の場合は、UTF-8 で 72 バイトを超えるパスワードも指定できません。
   * - ``--cipher-key <key>``
     - 暗号鍵です。省略すると、英数字 32 文字の鍵をランダムに生成します。指定する鍵は、空白を含まない印字可能な ASCII 文字の 16 文字、24 文字、または 32 文字（AES の鍵長）で、同梱の値以外にしてください。鍵は保管してください。ある鍵で |Fess| が保存した値は、別の鍵では読めません。
   * - ``--config <file>``
     - 変更する ``fess_config.properties`` です。既定は |Fess| のディレクトリの ``app/WEB-INF/classes/fess_config.properties`` です。このファイルがない場合（RPM / DEB パッケージなど）は ``/etc/fess/fess_config.properties`` です。
   * - ``--force``
     - 同梱の値ではなくなっている暗号鍵を置き換えます。古い鍵で |Fess| が保存した値は、 ``rekey`` で移行するまで読めません。

``init`` は、値が受け付けられない場合（上のオプションを参照）、 ``--config`` で指定したファイルがない場合、暗号鍵がすでに変更されていて ``--force`` を指定していない場合、ファイルの ``app.cipher.algorithm`` が ``aes`` 以外に設定されている場合（ ``init`` は ``aes`` の鍵だけを設定します）に、何も変更せずに終了コード ``1`` で終了します。未知のオプションや、値のないオプションは、終了コード ``2`` で終了します。

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

``app.cipher.key`` を変更すると、以前の鍵で保存した値は読めなくなります。 ``rekey`` は、以前の鍵で保存した値を、現在の鍵で暗号化し直します。変換の対象は次のとおりです。

- Web / ファイル認証、クロール設定、データストア設定に保存されたパスワードと ``{cipher}`` の値
- ``system.properties`` の ``{cipher}`` の値（LDAP 管理者のパスワードなど）
- ログインユーザーのお気に入り（ユーザーコードは暗号鍵から作られます）

検索ログ、クリックログ、チャットログは書き換えないため、分析では鍵の変更の前後で同じユーザーが別のユーザーとして数えられます。

手順は次のとおりです。

#. 検索エンジンのデータと ``system.properties`` をバックアップします。
#. |Fess| を停止します。検索エンジンは起動したままにします。
#. ``fess_config.properties`` の ``app.cipher.key`` 、または環境変数 ``FESS_CONFIG_APP_CIPHER_KEY`` に、新しい鍵（ASCII 文字の 16 文字、24 文字、または 32 文字）を設定します。
#. ``bin/fess-setup rekey`` で変換対象を確認します。何も書き換えません。
#. ``bin/fess-setup rekey --apply`` で変換します。
#. |Fess| を起動します。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - オプション
     - 説明
   * - ``--apply``
     - 変換を実行します。指定しない場合は、対象を表示するだけです。
   * - ``--old-key <key>``
     - 値を保存したときの鍵です。既定は同梱の値 ``___change__me___`` です。コマンドラインに指定した鍵は、同じマシンの他のユーザーにも見えます。
   * - ``--config <file>``
     - 読み込む ``fess_config.properties`` です。既定は ``init`` と同じです。
   * - ``--system-properties <file>``
     - 変換する ``system.properties`` です。既定は、 ``FESS_CONF_PATH`` が設定されていればそのディレクトリ、そうでなければ ZIP パッケージでは ``app/WEB-INF/conf`` 、RPM / DEB パッケージでは ``/etc/fess`` のファイルです。
   * - ``--url <engine url>``
     - 検索エンジンの URL です。省略すると、環境変数 ``SEARCH_ENGINE_HTTP_URL`` 、次に ``search_engine.http.url`` を使います。

鍵と検索エンジンの接続設定は、 ``fess_config.properties`` と、コマンドを実行するシェルの ``FESS_CONFIG_*`` 環境変数から読み込みます。 ``/etc/sysconfig/fess`` 、 ``/etc/default/fess`` 、 ``bin/fess.in.sh`` は読み込まないため、そこに設定した値は先に export してください。 ``system.properties`` はサーバーごとのファイルなので、パスワードを保存しているすべてのサーバーで実行してください。 ``sudo`` で実行すると export した環境変数が引き継がれないことがあるため、コマンドが表示する読み込み元と URL を確認してください。

Docker では、 |Fess| のサービスの環境変数に ``FESS_CONFIG_APP_CIPHER_KEY`` を追加し、 |Fess| を停止した状態で、新しいコンテナで実行します。イメージと同じく、 ``/opt/fess`` に ``fess_config.properties`` や ``system.properties`` があれば、そちらを読み込みます。

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

volume に置いていない ``system.properties`` は新しいコンテナからは参照できず、コンテナを作り直すと失われるため、LDAP 管理者のパスワードはあとで入力し直してください。

どちらの鍵でも読めない値は、変更せずに一覧に表示し、終了コード ``1`` で終了します。もう一度実行しても、変換済みの値は変わりません。検索エンジンに |Fess| の設定インデックスがない場合は、何も変更せずに終了します。変更前に取得したバックアップや設定のエクスポートには古い鍵の値が含まれるため、復元した場合はもう一度実行してください。

プラグインの管理
================

以下のコマンドは、 |Fess| のプラグインディレクトリ ``app/WEB-INF/plugin`` を操作します。プラグインを導入、更新、削除した後は |Fess| を再起動してください。プラグインは管理画面の「システム > プラグイン」ページからも管理できます。 :doc:`../admin/plugin-guide` を参照してください。

``install plugin`` 、 ``list plugins`` 、 ``list installed`` 、 ``upgrade plugins`` 、 ``remove plugin`` 、 ``check`` には ``--dest <dir>`` を指定できます。 ``app/WEB-INF/plugin`` の代わりに使うプラグインディレクトリを指定します。指定するのはプラグインの jar が置かれるディレクトリそのもので、その親ディレクトリではありません。相対パスは |Fess| のディレクトリではなく、コマンドを実行したカレントディレクトリからの相対パスです。 ``install opensearch`` と ``install nodejs`` の ``--dest`` は、アーカイブを展開するディレクトリを指します。

``install plugin`` 、 ``list plugins`` 、 ``upgrade plugins`` には ``--repository <url>`` を指定できます。指定すると、バージョンの一覧、jar、チェックサムをすべてその 1 つの Maven リポジトリ（社内のミラーなど）から取得し、既定のリリースリポジトリ、スナップショットリポジトリ、GitHub は使用しません。

``--repository`` には ``file:///`` で始まる URL も指定できます。インターネットに接続できないサーバーでは、Maven リポジトリのコピーをサーバー上に置き、そのディレクトリを指定します。指定するのは、各プラグインのディレクトリ（ ``<name>/maven-metadata.xml`` など）を含むディレクトリで、既定のリポジトリの ``https://maven.codelibs.org/release/org/codelibs/fess/`` に当たる場所です。バージョンの解決とチェックサムの検証は、HTTP のリポジトリと同じように行われます。

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

``http`` 、 ``https`` 、 ``file`` 以外のスキームや、スキームのない URL は 1 行のエラーで拒否されます。

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

``fess-script-groovy`` や ``fess-ds-git`` などの |Fess| プラグインを 1 つ以上導入します。バージョンを付けない名前には、この |Fess| 向けにビルドされた最新のバージョンが導入されます。 ``<name>:<version>`` でそのプラグインのバージョンを固定でき、 ``--version`` はバージョンを付けなかった名前すべてに使われます。新しいバージョンの導入が完了した後に、同じプラグインの以前のバージョンが削除されます。

jar はプラグインの GitHub リリースから取得し、リリースに該当するファイルがない場合は Maven リポジトリから取得します。いずれも Maven リポジトリが公開している SHA-1 チェックサムで検証します。 |Fess| の開発版では、同じ系列のスナップショットビルドも導入対象になり、そちらが優先されます。

使用例は :doc:`../admin/plugin-guide` を参照してください。

導入できるのは、 |Fess| が読み込む種類のプラグイン（名前が ``fess-ds-`` 、 ``fess-ingest-`` 、 ``fess-script-`` 、 ``fess-webapp-`` 、 ``fess-thumbnail-`` 、 ``fess-crawler-`` 、 ``fess-llm-`` 、 ``fess-storage-`` 、 ``fess-sso-`` で始まるもの）だけです。 ``list plugins`` に表示されるものと同じです。それ以外の名前（ ``fess-theme-*`` 、 ``fess`` 、 ``fess-crawler`` などのライブラリ）を指定すると、何もダウンロードせずに 1 行のエラーを表示し、終了コード 2 で終了します。複数の名前のうち 1 つでも該当すると、どれも導入しません。テーマは ``install theme`` で導入してください。

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

この |Fess| 向けに公開されているプラグインを一覧表示し、導入済みのものには ``(installed: <version>)`` を付けます。導入済みでもリポジトリに公開されていないプラグイン（ローカルでビルドした jar など）は、別に一覧表示します。 |Fess| の開発版では、スナップショットリポジトリも参照します。

リポジトリに公開されていても、この |Fess| の系列向けのビルドがないプラグインには、 ``(no build for <line>)`` （たとえば ``(no build for 15.11)`` ）が付きます。 ``install plugin`` はそのようなプラグインを導入しません。プラグインの公開バージョンを読み取れなかった場合は、何も付きません。

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

導入済みのプラグインとそのバージョンを、リポジトリに問い合わせずに一覧表示します。

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

導入済みのすべてのプラグインを、この |Fess| に合うバージョンで導入し直します。すでにそのバージョンになっているプラグインはそのままです。 ``app/WEB-INF/plugin`` のプラグインは特定の |Fess| のリリース向けにビルドされているため、 |Fess| をアップグレードした後に実行してください。

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

指定したプラグインの jar を削除します。導入されていない名前はその旨を表示するだけで、終了コードには影響しません。

.. _fess-setup-offline:

インターネットに接続できない環境
--------------------------------

``install plugin`` 、 ``list plugins`` 、 ``upgrade plugins`` は、プラグインをインターネット上のリポジトリから取得します。管理画面の「システム > プラグイン」のインストール画面も、インストールできるプラグインの一覧をリポジトリ（ ``plugin.repositories`` ）から取得するため、外部に接続できない環境では一覧を表示できません。

このような環境では、プラグインの jar を持ち込んで導入します。

1. インターネットに接続できる環境で、 |Fess| の ZIP パッケージと、必要なプラグインの jar をダウンロードします。jar は ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar`` から取得できます。この |Fess| に対応するバージョン（ |Fess| 15.11 なら 15.11.x）を選んでください。
2. 対象の環境で ZIP を展開し、jar を ``app/WEB-INF/plugin/`` に置きます。 |Fess| の起動後に、管理画面のプラグインのインストール画面の「ローカル」タブからアップロードすることもできます（ :doc:`../admin/plugin-guide` を参照）。
3. |Fess| を起動します。起動中に jar を置いた場合は再起動してください。

プラグインの jar を個別に持ち込む代わりに、Maven リポジトリの必要な部分（ ``org/codelibs/fess/<name>/`` のディレクトリ）をコピーして持ち込み、 ``--repository file:///...`` を指定して ``install plugin`` で導入することもできます。この場合も、チェックサムが検証されます。

テーマの管理
============

これらのコマンドは |Fess| のインストールディレクトリの ``app/themes`` を対象とします。テーマをインストールまたは削除したあとは |Fess| を再起動するか、[システム > テーマ] ページの [再読み込み] をクリックしてください。テーマは同じページからアップロードすることもできます。 :doc:`../admin/theme-guide` を参照してください。

``install theme`` 、 ``list themes`` 、 ``remove theme`` にも同様に ``--dest <dir>`` を指定でき、 ``app/themes`` の代わりに使うテーマディレクトリを指定します。

テーマのバージョンは、そのテーマが対象とする |Fess| の系列を表します。つまり ``15.11.0`` は |Fess| 15.11 用のテーマです。そのためバージョンを付けずに名前だけを指定すると、プラグインの場合と同じように、この |Fess| 用に作られたテーマが選ばれます。

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

``docuforge`` や ``voicebox`` などのテーマをインストールします。バージョンを付けない名前は、この |Fess| 用に作られた最新のものをインストールします。 ``<name>:<version>`` はそのテーマのバージョンを固定し、 ``--version`` は自分のバージョンを持たないすべての名前に適用されます。

アーカイブは Maven リポジトリが公開している SHA-1 チェックサムと照合され、 ``app/themes/<name>`` に展開されます。同じ名前ですでにインストールされているテーマは、管理画面から置き換えた場合と同じ期間バックアップとして保持されます（既定 7 日、 ``theme.upload.attic.retention.days`` ）。

ダウンロード・展開・マニフェストの検査は、インストール済みのものに手を触れる前にすべて行われます。そのため、インストールに失敗してもすでにあるテーマはそのまま残ります。 ``theme.yml`` が別のテーマを名乗っているアーカイブは拒否されます。

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

この |Fess| 向けに公開されているテーマを一覧表示し、インストール済みのものには ``(installed: <version>)`` を付けます。インストールされているがリポジトリの一覧に無いテーマは、別に表示されます。

この一覧はリポジトリのディレクトリ索引から読み取ります。索引は定期的に生成されるため、読み取れないことがあります。その場合は試みた URL を報告したうえで、インストール済みのテーマは引き続き表示します。索引に載っているかどうかにかかわらず、名前を指定すればテーマはインストールできます。

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

指定したテーマを ``app/themes`` から削除します。それぞれ保持期間のあいだバックアップとして残ります。インストールされていない名前は報告されますが、終了コードは変わりません。

削除したテーマがデフォルトテーマだった場合、別のテーマを選ぶまで |Fess| は同梱の ``bootstrap`` テーマにフォールバックします。

インストール状態の確認
======================

list
----

::

    $ bin/fess-setup list

``install`` でダウンロードするコンポーネント（ ``opensearch`` と ``nodejs`` ）を、それぞれのバージョンとともに表示します。

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

インストール状態を診断し、確認項目ごとに ``OK`` 、 ``WARN`` 、 ``FAIL`` のいずれかを付けて 1 行ずつ表示します。

- 検索エンジン: 接続できるか、バージョン（ノード間でバージョンが異なる場合は警告）、 |Fess| が必要とする 4 つのプラグインが導入されているか、 ``configsync`` が応答するか
- |Fess| : プラグインディレクトリが存在して書き込めるか、導入済みの各プラグイン（別の |Fess| のリリース向けのものと、2 つのバージョンが導入されているものは失敗）、 |Fess| のディレクトリの ``nodejs/`` に Node.js が導入されているか

検索エンジンのバージョンが、 ``install opensearch-plugins`` が ``--version`` なしで導入するプラグインのバージョンと異なる場合も、
バージョンの項目は警告になります。そのエンジンにプラグインを導入するには、 ``--version <エンジンのバージョン>`` を指定してください。

``search_engine.type`` が ``vanilla`` または ``aws`` の場合は、4 つのプラグインと ``configsync`` の代わりに、 ``analysis-kuromoji`` 、 ``analysis-nori`` 、 ``analysis-smartcn`` 、k-NN のプラグインが導入されているかを確認し、エンジンとプラグインのバージョンの比較は行いません。種別は、Docker イメージでは環境変数 ``SEARCH_ENGINE_TYPE`` 、次に ``FESS_CONFIG_SEARCH_ENGINE_TYPE`` 、それもなければ ``fess_config.properties`` から読み取ります。 ``FESS_JAVA_OPTS`` に追加した ``-Dfess.config.search_engine.type`` は読み取らないため、 ``check`` を使う場合は ``fess_config.properties`` に指定してください（ :doc:`../config/search-engine-type` を参照）。
``aws`` の場合、欠けているプラグインは失敗ではなく警告になります。 ``fess_config.properties`` を読み取れない場合は、警告を表示して ``default`` として確認します。

検索エンジンの URL は ``--url`` 、指定がなければ環境変数 ``SEARCH_ENGINE_HTTP_URL`` 、それもなければ ``fess_config.properties`` の ``search_engine.http.url`` （既定は ``http://localhost:9200`` ）です。接続には ``search_engine.username`` と ``search_engine.password`` を使い、 ``search_engine.http.ssl.certificate_authorities`` の証明書を信頼します（いずれも ``rekey`` と同じく ``FESS_CONFIG_*`` 環境変数でも指定できます）。 ``bin/fess-setup`` は ``bin/fess.in.sh`` を読まないため、OpenSearch がほかの場所にある場合は ``--url`` を指定してください。Node.js がないことは報告されるだけですが、 ``--playwright`` を指定すると失敗として扱われます。
なお、 ``bin/fess`` で起動した |Fess| は ``bin/fess.in.sh`` の ``SEARCH_ENGINE_HTTP_URL`` を ``search_engine.http.url`` より優先するため、表示される ``Engine`` の URL を確認してください。

失敗した項目がなければ、警告があっても終了コード ``0`` で終了します。失敗した項目があれば終了コード ``1`` で終了します。
