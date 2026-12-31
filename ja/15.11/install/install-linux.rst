==================================
Linux へのインストール (詳細手順)
==================================

このページでは、Linux 環境への |Fess| のインストール手順を説明します。
ZIP、RPM、DEB の各パッケージ形式に対応しています。

.. note::

   |Fess| は検索エンジンを同梱していません。OpenSearch サーバーを別途用意する必要があり、
   以下の手順で構築します。

前提条件
========

- :doc:`prerequisites` に記載されているシステム要件を満たしていること
- Java 21 がインストールされていること
- OpenSearch 3.10.1 を利用可能な状態にすること（または新規インストール）

インストール方法の選択
======================

Linux 環境では、以下のインストール方法から選択できます：

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - 方式
     - 推奨環境
     - 特徴
   * - ZIP
     - パッケージ管理を使わず、任意のディレクトリで運用する環境
     - 任意のディレクトリに展開可能（systemd のサービス定義は含まれません）
   * - RPM
     - RHEL、CentOS、Fedora 系
     - systemd によるサービス管理が可能
   * - DEB
     - Debian、Ubuntu 系
     - systemd によるサービス管理が可能

OpenSearch 実行のためのシステム設定
===================================

OpenSearch を Linux 上で安定して動作させるには、以下のカーネルパラメーターおよびリソース制限を設定します。
これらは主に TAR.GZ 版（OpenSearch を手動でインストールする場合）で必要です。
RPM / DEB 版では OpenSearch および |Fess| のパッケージが systemd 経由でファイルディスクリプター数などを設定しますが、``vm.max_map_count`` はホスト側のカーネル設定のため、いずれの方式でも確認してください。

仮想メモリーの最大マップ数
--------------------------

OpenSearch は多数のメモリーマップを使用するため、``vm.max_map_count`` を ``262144`` 以上に設定します。

一時的に設定する場合::

    $ sudo sysctl -w vm.max_map_count=262144

永続的に設定する場合::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

ファイルディスクリプター数
--------------------------

OpenSearch を手動で実行する場合（TAR.GZ 版）は、OpenSearch を実行するユーザーのファイルディスクリプター数の上限を ``65535`` 以上に設定します。

``/etc/security/limits.conf`` に以下を追加します（``opensearch`` は OpenSearch を実行するユーザー名に置き換えてください）::

    opensearch  -  nofile  65535

.. note::

   RPM / DEB 版では、systemd のサービス定義でファイルディスクリプター数の上限が設定されるため、この設定は不要です。

ZIP 版でのインストール
=========================

ステップ 1: OpenSearch のインストール
-------------------------------------

.. important::

   OpenSearch は ``root`` では起動できないため、一般ユーザーで導入して実行してください。以下の ``bin/fess-setup`` も同じユーザーで実行し、展開されるファイルの所有者をそのユーザーにしてください。 ``root`` での起動がすでに拒否された場合は、 :doc:`run` を参照してください。

.. tip::

   |Fess| に同梱の ``bin/fess-setup`` で、以下の手順 1〜3 をまとめて実行できます。OpenSearch を |Fess| のディレクトリの ``opensearch/`` に取得・展開し、必要なプラグインを導入したうえで、その ``config/opensearch.yml`` に ``configsync.config_path`` と ``plugins.security.disabled: true`` を追加します。先にステップ 2 のとおり |Fess| の ZIP を展開しておいてください。

   ::

       $ cd /path/to/fess-15.11.0
       $ bin/fess-setup install opensearch

   この方法で導入した OpenSearch は ``bin/fess.in.sh`` が見つけて ``FESS_DICTIONARY_PATH`` を自動で設定するため、OpenSearch を同じホストで動かす限り、ステップ 2 の「|Fess| の設定」で変更は必要ありません。コマンドは、追加した設定と、 ``bin/fess.in.sh`` がこのインストールを見つけられるかどうかを表示します。OpenSearch を ``localhost`` 以外のアドレスで待ち受けさせる前に、手順 3 の警告を確認してください。

   手順を個別に確認したい場合や、既存の OpenSearch を使う場合は、以下に従ってください。
   既存の OpenSearch にプラグインだけを入れる場合は
   ``bin/fess-setup install opensearch-plugins --opensearch-home /path/to/opensearch`` を使用します。
   すべてのコマンドについては :doc:`fess-setup` を参照してください。

.. note::

   OpenSearch には macOS 向けの公式配布がないため、macOS では ``bin/fess-setup install opensearch`` はエラーで終了します。Homebrew で OpenSearch を導入して ``bin/fess-setup install opensearch-plugins`` でプラグインを入れるか、代わりに :doc:`install-docker` を使用してください::

       $ brew install opensearch
       $ bin/fess-setup install opensearch-plugins --opensearch-home $(brew --prefix opensearch)

   そのうえで、手順 3 のとおりに OpenSearch を設定し、ステップ 2 の「|Fess| の設定」のとおりに ``FESS_DICTIONARY_PATH`` を設定してください。

1. OpenSearch のダウンロード

   `Download OpenSearch <https://opensearch.org/downloads.html>`__ から TAR.GZ 版をダウンロードします。

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.tar.gz
       $ tar -xzf opensearch-3.10.1-linux-x64.tar.gz
       $ cd opensearch-3.10.1

   arm64（aarch64）のマシンでは、上のファイル名の ``linux-x64`` を ``linux-arm64`` に置き換えてください（例: ``opensearch-3.10.1-linux-arm64.tar.gz``）。

   .. note::

      この例では OpenSearch 3.10.1 を使用しています。
      |Fess| 15.11 は OpenSearch 3.10.1 に対応しています。

2. OpenSearch プラグインのインストール

   |Fess| が必要とするプラグインをインストールします。

   ::

       $ cd /path/to/opensearch-3.10.1
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   端末が接続されていない環境（スクリプト、コンテナのビルド、自動化ツールなど）では、 追加の権限を要求するプラグインについての ``opensearch-plugin install`` の確認（ ``Continue with installation?`` ）に答えられず、そのプラグインはインストールされません。入力が ``/dev/null`` の場合（端末のない ``sudo`` も同じです）は、数秒後に ``IllegalStateException: unable to read from standard input`` を出力してコード ``1`` で終了し、入力が開いたまま何も届かない場合は待ち続けて終了しません。コマンドに ``--batch`` （ ``-b`` ）を付けると、確認を省略できます。

   .. important::

      プラグインのバージョンは OpenSearch のバージョンと一致させる必要があります。
      上記の例では、すべて 3.10.1 を指定しています。

      |Fess| 用の 4 つのプラグインは maven.codelibs.org で公開しているため、URL で指定します。 ``opensearch-plugin install`` の ``groupId:artifactId:version`` 形式は Maven Central だけを参照します。

3. OpenSearch の設定

   ``config/opensearch.yml`` に以下の設定を追加します。

   ::

       # 設定同期用のパス（絶対パスで指定）
       configsync.config_path: /path/to/opensearch-3.10.1/config/dictionary/

       # セキュリティプラグインの無効化（開発環境のみ）
       plugins.security.disabled: true

   .. important::

      ``configsync.config_path`` には、OpenSearch の設定ディレクトリ（この例では ``/path/to/opensearch-3.10.1/config/``）の下のディレクトリを指定してください。
      OpenSearch 3.8.0 以降は、辞書ファイルが設定ディレクトリの外にあるとインデックスの作成を拒否します。
      ``/path/to/opensearch-3.10.1/data/config/`` など設定ディレクトリの外を指定すると、 |Fess| はインデックスを作成できず、起動しません。

   .. warning::

      **セキュリティに関する重要な注意**

      ``plugins.security.disabled: true`` は、開発環境やテスト環境でのみ使用してください。
      本番環境では、OpenSearch のセキュリティプラグインを有効にし、適切な認証・認可設定を行ってください。
      OpenSearch 2.12 以降でセキュリティプラグインを有効にする場合は、初回起動時に管理者パスワード（環境変数 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``）の設定が必要です。
      詳細は :doc:`security` を参照してください。

   .. tip::

      クラスター名やネットワーク設定など、その他の設定は環境に応じて調整してください。
      設定例::

          cluster.name: fess-cluster
          node.name: fess-node-1
          network.host: 0.0.0.0
          discovery.type: single-node

   .. tip::

      OpenSearch のヒープサイズは ``config/jvm.options`` の ``-Xms`` / ``-Xmx`` で設定します。
      利用可能な物理メモリの半分以下、かつ 32GB 未満を目安に、``-Xms`` と ``-Xmx`` には同じ値を指定することを推奨します。

ステップ 2: |Fess| のインストール
---------------------------------

1. |Fess| のダウンロードと展開

   `ダウンロードサイト <https://fess.codelibs.org/ja/downloads.html>`__ から ZIP 版をダウンロードします。

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip
       $ cd fess-15.11.0

   .. note::

      パスに空白文字が含まれないディレクトリを選択してください（macOS でも同様です）。``bin/fess`` はパスに空白文字が含まれていても起動しますが、``bin/fess`` の引数（``-p`` や ``-D`` など）や ``FESS_JAVA_OPTS`` に直接指定する値は、空白文字の位置で分割されます。

2. |Fess| の設定

   OpenSearch への接続情報は ``bin/fess.in.sh`` にあります。 ``bin/fess-setup install opensearch`` で |Fess| のディレクトリの ``opensearch/`` に導入し、同じホストで動かしている OpenSearch であれば、このファイルを変更する必要はありません。 ``SEARCH_ENGINE_HTTP_URL`` の既定値は ``http://localhost:9200`` で、 ``FESS_DICTIONARY_PATH`` には ``dictionary/`` が設定されます。OpenSearch はこの相対パスを自身の設定ディレクトリを基準に解決するため、その OpenSearch の ``config/dictionary`` ディレクトリを指します。 |Fess| は作成する各インデックスのアナライザー設定にこの値を書き込むため、相対パスであれば、OpenSearch のディレクトリが移動した場合（たとえば隣のディレクトリへアップグレードした場合）でもインデックスは使い続けられます。絶対パスを設定することもできます（後述）。

   .. note::

      絶対パスの ``FESS_DICTIONARY_PATH`` で作成されたインデックス（たとえば |Fess| 15.9.0 で作成したインデックス）は、その絶対パスのままです。相対パスになるのは、その後に作成したインデックスだけです。

   次のいずれかに当てはまる場合は、 ``bin/fess.in.sh`` を編集します。

   - OpenSearch を上記の手順 1〜3 や Homebrew など別の方法で導入した場合、または ``--dest`` で |Fess| のディレクトリの外に導入した場合
   - |Fess| のディレクトリの ``opensearch/`` に、 ``bin/fess-setup`` で導入した OpenSearch が 2 つ以上ある場合（2 つのバージョンなど）。 ``bin/fess.in.sh`` はどれを使うか判断できないため、警告を表示して ``FESS_DICTIONARY_PATH`` を設定しません
   - OpenSearch を別のホストやポートで実行している場合

   ::

       $ vi bin/fess.in.sh

   ファイルの先頭付近にある ``FESS_DICTIONARY_PATH`` の行のコメント（先頭の ``#``）を解除してパスを設定し、必要に応じて ``SEARCH_ENGINE_HTTP_URL`` の行の URL を変更します。

   変更前（既定の状態、コメント行は省略）::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       #FESS_DICTIONARY_PATH=/var/lib/opensearch/config/

   変更後::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       FESS_DICTIONARY_PATH=/path/to/opensearch-3.10.1/config/dictionary/

   .. note::

      - ``FESS_DICTIONARY_PATH`` には、OpenSearch の ``opensearch.yml`` で指定した ``configsync.config_path`` と同じパスを設定してください。設定しないと、 |Fess| はインデックスを作成できず、起動しません。
      - ``configsync.config_path`` がその OpenSearch の ``config/dictionary`` ディレクトリ（ ``bin/fess-setup`` が設定する値）であれば、絶対パスの代わりに ``FESS_DICTIONARY_PATH=dictionary/`` を指定できます。
      - OpenSearch を別のホストで実行している場合は、 ``SEARCH_ENGINE_HTTP_URL`` の行の URL をそのホストに変更してください。例: ``SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://192.168.1.100:9200}`` 。このとき ``FESS_DICTIONARY_PATH`` には、そのサーバーの ``configsync.config_path`` を設定します。
      - ファイルを編集する代わりに、 |Fess| を起動する環境で両方の変数を export することもできます。export した ``SEARCH_ENGINE_HTTP_URL`` はファイルの URL より優先され、export した ``FESS_DICTIONARY_PATH`` はファイルの行がコメントのままであれば使用されます。
      - 新たに ``SEARCH_ENGINE_HTTP_URL=...`` の行を追加するのではなく、既存の行を編集してください。

   .. tip::

      |Fess| のヒープサイズを変更するには、``bin/fess.in.sh`` の ``FESS_MIN_MEM`` (既定: ``256m``) と ``FESS_MAX_MEM`` (既定: ``2g``) を編集するか、環境変数 ``FESS_HEAP_SIZE`` を設定します。

3. インストールの確認

   設定ファイルが正しく編集されたことを確認します::

       $ grep "SEARCH_ENGINE_HTTP_URL" bin/fess.in.sh
       $ grep "FESS_DICTIONARY_PATH" bin/fess.in.sh

   OpenSearch の起動後は、 ``bin/fess-setup check`` で、OpenSearch に接続できるか、 |Fess| が必要とするプラグインが導入されているか、 ``configsync`` が応答するかを確認できます。失敗した項目がなければ終了コード ``0`` で終了します。OpenSearch が ``http://localhost:9200`` にない場合は ``--url`` を指定してください。

ステップ 3: 起動
----------------

起動手順については、:doc:`run` を参照してください。

RPM 版でのインストール
======================

RPM 版は、Red Hat Enterprise Linux、CentOS、Fedora などの RPM ベースの Linux ディストリビューションで使用します。

ステップ 1: OpenSearch のインストール
-------------------------------------

1. OpenSearch RPM のダウンロードとインストール

   `Download OpenSearch <https://opensearch.org/downloads.html>`__ から RPM パッケージをダウンロードしてインストールします。

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.rpm
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> rpm -ivh opensearch-3.10.1-linux-x64.rpm

   arm64（aarch64）のマシンでは、上のファイル名の ``linux-x64`` を ``linux-arm64`` に置き換えてください（例: ``opensearch-3.10.1-linux-arm64.rpm``）。

   .. note::

      OpenSearch 2.12 以降では、パッケージのインストール時にデモ用のセキュリティ設定も作成されるため、OpenSearch の管理者パスワード（|Fess| の ``admin`` アカウントとは別のものです）が必要です。上のように環境変数 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` で指定してください。指定しないとパッケージ内の設定処理が失敗します。rpm は ``%post scriptlet failed`` を出力しますが、終了コードは 0 で、パッケージはインストールされたまま残ります。その場合は ``sudo rpm -e opensearch`` でパッケージを削除し、環境変数を指定してインストールし直してください。

      ``<password>`` は強力なパスワードに置き換えてください。8 〜 100 文字で、大文字・小文字・数字・記号をそれぞれ 1 文字以上含み、OpenSearch の強度判定（``zxcvbn``）で ``strong`` 以上と評価される必要があります。シェルが解釈する文字を含む場合は、シングルクォートで囲んでください。リポジトリからインストールする場合も同様です。

      この指定はパッケージのインストールにだけ必要です。このあとの項目 3 の ``plugins.security.disabled: true`` は、開発環境向けにセキュリティプラグインを無効にする設定のままです。本番環境のセキュリティ設定は :doc:`security` を参照してください。

   または、リポジトリを追加してインストールすることもできます。
   詳細は `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/rpm/>`__ を参照してください。

2. OpenSearch プラグインのインストール

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   端末が接続されていない環境（スクリプト、コンテナのビルド、自動化ツールなど）では、 追加の権限を要求するプラグインについての ``opensearch-plugin install`` の確認（ ``Continue with installation?`` ）に答えられず、そのプラグインはインストールされません。入力が ``/dev/null`` の場合（端末のない ``sudo`` も同じです）は、数秒後に ``IllegalStateException: unable to read from standard input`` を出力してコード ``1`` で終了し、入力が開いたまま何も届かない場合は待ち続けて終了しません。コマンドに ``--batch`` （ ``-b`` ）を付けると、確認を省略できます。

3. OpenSearch の設定

   ``/etc/opensearch/opensearch.yml`` に以下の設定を追加します。

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   追加する設定::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   辞書ファイル用のディレクトリを作成します::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      ``configsync.config_path`` には、OpenSearch の設定ディレクトリ ``/etc/opensearch/`` の下のディレクトリを指定してください。
      OpenSearch 3.8.0 以降は、辞書ファイルが設定ディレクトリの外にあるとインデックスの作成を拒否します。
      ``/var/lib/opensearch/data/config/`` など設定ディレクトリの外を指定すると、 |Fess| はインデックスを作成できず、起動しません。

   .. warning::

      本番環境では ``plugins.security.disabled: true`` を使用しないでください。
      :doc:`security` を参照して、適切なセキュリティ設定を行ってください。

ステップ 2: |Fess| のインストール
---------------------------------

1. |Fess| RPM のインストール

   `ダウンロードサイト <https://fess.codelibs.org/ja/downloads.html>`__ から RPM パッケージをダウンロードしてインストールします。

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.rpm
       $ sudo rpm -ivh fess-15.11.0.rpm

2. |Fess| の設定

   RPM 版では、環境変数の設定ファイル ``/etc/sysconfig/fess`` を編集します。
   このファイルはパッケージのアップグレード時も保持されます（``/usr/share/fess/bin/fess.in.sh`` はアップグレード時に上書きされるため、直接編集しないでください）。

   ::

       $ sudo vi /etc/sysconfig/fess

   OpenSearch への接続情報を設定します。 ``FESS_DICTIONARY_PATH`` の既定値 ``/var/lib/opensearch/config/`` は手順 3 の ``configsync.config_path`` と異なるため、次のように変更します。 ``SEARCH_ENGINE_HTTP_URL`` は必要に応じて変更してください::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      ``FESS_DICTIONARY_PATH`` は、``opensearch.yml`` の ``configsync.config_path`` と同じパスを指定してください。

3. サービスの登録と有効化

   systemd を使用してサービスを有効化します（RHEL 8 以降、CentOS 8 以降では systemd が標準です）::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      |Fess| のサービスは OpenSearch のサービスに依存しているため、OpenSearch を先に起動する必要があります。

   .. note::

      systemd を使用しない従来の環境では、``chkconfig`` で |Fess| を登録できます::

          $ sudo /sbin/chkconfig --add fess

ステップ 3: 起動
----------------

起動手順については、:doc:`run` を参照してください。

DEB 版でのインストール
======================

DEB 版は、Debian、Ubuntu などの DEB ベースの Linux ディストリビューションで使用します。

ステップ 1: OpenSearch のインストール
-------------------------------------

1. OpenSearch DEB のダウンロードとインストール

   `Download OpenSearch <https://opensearch.org/downloads.html>`__ から DEB パッケージをダウンロードしてインストールします。

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.deb
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> dpkg -i opensearch-3.10.1-linux-x64.deb

   arm64（aarch64）のマシンでは、上のファイル名の ``linux-x64`` を ``linux-arm64`` に置き換えてください（例: ``opensearch-3.10.1-linux-arm64.deb``）。

   .. note::

      OpenSearch 2.12 以降では、パッケージのインストール時にデモ用のセキュリティ設定も作成されるため、OpenSearch の管理者パスワード（|Fess| の ``admin`` アカウントとは別のものです）が必要です。上のように環境変数 ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` で指定してください。指定しないとインストールは失敗します（dpkg は ``error processing package opensearch`` を出力します）。

      ``<password>`` は強力なパスワードに置き換えてください。8 〜 100 文字で、大文字・小文字・数字・記号をそれぞれ 1 文字以上含み、OpenSearch の強度判定（``zxcvbn``）で ``strong`` 以上と評価される必要があります。シェルが解釈する文字を含む場合は、シングルクォートで囲んでください。リポジトリからインストールする場合も同様です。

      この指定はパッケージのインストールにだけ必要です。このあとの項目 3 の ``plugins.security.disabled: true`` は、開発環境向けにセキュリティプラグインを無効にする設定のままです。本番環境のセキュリティ設定は :doc:`security` を参照してください。

   または、リポジトリを追加してインストールすることもできます。
   詳細は `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/>`__ を参照してください。

2. OpenSearch プラグインのインストール

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   端末が接続されていない環境（スクリプト、コンテナのビルド、自動化ツールなど）では、 追加の権限を要求するプラグインについての ``opensearch-plugin install`` の確認（ ``Continue with installation?`` ）に答えられず、そのプラグインはインストールされません。入力が ``/dev/null`` の場合（端末のない ``sudo`` も同じです）は、数秒後に ``IllegalStateException: unable to read from standard input`` を出力してコード ``1`` で終了し、入力が開いたまま何も届かない場合は待ち続けて終了しません。コマンドに ``--batch`` （ ``-b`` ）を付けると、確認を省略できます。

3. OpenSearch の設定

   ``/etc/opensearch/opensearch.yml`` に以下の設定を追加します。

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   追加する設定::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   辞書ファイル用のディレクトリを作成します::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      ``configsync.config_path`` には、OpenSearch の設定ディレクトリ ``/etc/opensearch/`` の下のディレクトリを指定してください。
      OpenSearch 3.8.0 以降は、辞書ファイルが設定ディレクトリの外にあるとインデックスの作成を拒否します。
      ``/var/lib/opensearch/data/config/`` など設定ディレクトリの外を指定すると、 |Fess| はインデックスを作成できず、起動しません。

   .. warning::

      本番環境では ``plugins.security.disabled: true`` を使用しないでください。
      :doc:`security` を参照して、適切なセキュリティ設定を行ってください。

ステップ 2: |Fess| のインストール
---------------------------------

1. |Fess| DEB のインストール

   `ダウンロードサイト <https://fess.codelibs.org/ja/downloads.html>`__ から DEB パッケージをダウンロードしてインストールします。

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.deb
       $ sudo dpkg -i fess-15.11.0.deb

2. |Fess| の設定

   DEB 版では、環境変数の設定ファイル ``/etc/default/fess`` を編集します。
   このファイルはパッケージのアップグレード時も保持されます（``/usr/share/fess/bin/fess.in.sh`` はアップグレード時に上書きされるため、直接編集しないでください）。

   ::

       $ sudo vi /etc/default/fess

   OpenSearch への接続情報を設定します。 ``FESS_DICTIONARY_PATH`` の既定値 ``/var/lib/opensearch/config/`` は手順 3 の ``configsync.config_path`` と異なるため、次のように変更します。 ``SEARCH_ENGINE_HTTP_URL`` は必要に応じて変更してください::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      ``FESS_DICTIONARY_PATH`` は、``opensearch.yml`` の ``configsync.config_path`` と同じパスを指定してください。

3. サービスの登録と有効化

   systemd を使用してサービスを有効化します::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      |Fess| のサービスは OpenSearch のサービスに依存しているため、OpenSearch を先に起動する必要があります。

ステップ 3: 起動
----------------

起動手順については、:doc:`run` を参照してください。

インストール後の確認
====================

インストールが完了したら、以下を確認してください：

1. **設定ファイルの確認**

   - OpenSearch の設定ファイル（opensearch.yml）
   - |Fess| の設定ファイル

     - ZIP 版: ``bin/fess.in.sh``
     - RPM 版: ``/etc/sysconfig/fess``
     - DEB 版: ``/etc/default/fess``

2. **ディレクトリのパーミッション**

   設定で指定したディレクトリ（``configsync.config_path`` / ``FESS_DICTIONARY_PATH``）が存在し、適切な権限が設定されていることを確認します。

   ZIP 版の場合::

       $ ls -ld /path/to/opensearch-3.10.1/config/dictionary/

   RPM/DEB 版の場合::

       $ sudo ls -ld /etc/opensearch/dictionary/

3. **カーネルパラメーターの確認**

   ::

       $ sysctl vm.max_map_count

   値が ``262144`` 以上であることを確認します。

4. **Java のバージョン確認**

   ::

       $ java -version

   Java 21 がインストールされていることを確認します。

次のステップ
============

インストールが完了したら、以下のドキュメントを参照してください：

- :doc:`run` - |Fess| の起動と初回セットアップ
- :doc:`security` - 本番環境でのセキュリティ設定
- :doc:`troubleshooting` - トラブルシューティング

よくある質問
============

Q: OpenSearch のバージョンは他のバージョンでも動作しますか？
------------------------------------------------------------------

A: |Fess| は特定のバージョンの OpenSearch に依存しています。
プラグインの互換性を確保するため、推奨されるバージョン（3.10.1）を使用することを強く推奨します。
他のバージョンを使用する場合は、プラグインのバージョンも適切に調整する必要があります。

Q: 複数の |Fess| インスタンスで同じ OpenSearch を共有できますか？
--------------------------------------------------------------------

A: 可能ですが、推奨されません。各 |Fess| インスタンスには専用の OpenSearch クラスターを用意することを推奨します。
複数の |Fess| インスタンスで OpenSearch を共有する場合は、インデックス名の衝突に注意してください。

Q: OpenSearch をクラスター構成にする方法は？
------------------------------------------------------------------

A: OpenSearch の公式ドキュメント `Cluster formation <https://opensearch.org/docs/latest/tuning-your-cluster/cluster/>`__ を参照してください。
クラスター構成にする場合は、``discovery.type: single-node`` の設定を削除し、適切なクラスター設定を追加する必要があります。
