==========================================
Windows の Docker Desktop で |Fess| を試す
==========================================

このページについて
==================

このページでは、\ **Windows の Docker Desktop** で |Fess| を試す手順を、Docker Desktop のインストールから初回ログインまで説明します。
これは評価のためのセットアップであり、本番利用や負荷試験のためのものではありません。

その他のプラットフォーム、その他のパッケージ、本番環境については、インストールガイドを参照してください。

- :doc:`インストールガイド <15.10/install/index>` — すべてのインストール方法の概要
- :doc:`Docker <15.10/install/install-docker>` — Docker と Docker Compose の詳細
- :doc:`Linux <15.10/install/install-linux>` — ZIP、RPM、DEB パッケージ
- :doc:`Windows <15.10/install/install-windows>` — Docker を使わない ZIP パッケージ
- :doc:`システム要件 <15.10/install/prerequisites>`

|Fess| を試すには、Docker に 4 GB 以上のメモリを割り当て、10 GB 以上の空きディスク容量を用意してください。

セットアップの流れ
------------------

以下の順番で作業を進めます。

1. Docker Desktop のインストール
2. OS 設定（vm.max_map_count の調整）
3. |Fess| の起動ファイルをダウンロード
4. |Fess| を起動して動作確認

Docker Desktopのインストール
============================

Docker Desktopがインストールされていない場合は、以下の手順でインストールしてください。

ダウンロード
------------

`Docker Desktop <https://www.docker.com/products/docker-desktop/>`__ で該当OSのインストーラーをダウンロードします。

インストーラーの実行
--------------------

ダウンロードしたインストーラーをダブルクリックして、インストールを開始します。

「Install required Windows components for WSL 2」 または
「Install required Enable Hyper-V Windows Features」 が選択されていることを確認して、
OKボタンをクリックします。

|image0|

インストールが完了したら、「close」ボタンをクリックして画面を閉じます。

|image1|

Docker Desktop の起動
---------------------

Windows メニュー内の「Docker Desktop」をクリックして起動します。

|image2|

Docker Desktop 起動後、利用規約が表示されるので、「I accept the terms」にチェックを入れて「Accept」ボタンをクリックします。

チュートリアル開始の案内が出ますが、ここでは「Skip tutorial」をクリックしてスキップします。
「Skip tutorial」をクリックすると Dashboard が表示されます。

|image3|

設定
====

OpenSearch では、カーネル設定 ``vm.max_map_count`` が 262144 以上である必要があります。
Docker Desktop の WSL 2 バックエンドを使う場合は、コマンドプロンプトを開き、``docker-desktop`` ディストリビューションで値を設定します。

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

Windows や Docker Desktop を再起動した後に OpenSearch が起動しなくなった場合は、この値をもう一度確認してください。
Linux やその他の環境については、OpenSearch のドキュメントの `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__ を参照してください。

|Fess|\ のセットアップ
======================

起動ファイルの作成
------------------

適当なフォルダーを作成して、 `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ と `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_ をダウンロードします。

.. note::

   ``compose-opensearch3.yaml`` は OpenSearch 3.x を使用するための追加設定ファイルです。
   ``compose.yaml`` と組み合わせて使用します。

curlコマンドで以下のように取得することもできます。

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

|Fess|\ の起動
--------------

|Fess|\ をdocker composeコマンドで起動します。

コマンドプロンプトを開き、compose.yamlファイルがあるフォルダーに移動して、以下のコマンドを実行します。

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   起動には数分かかる場合があります。
   以下のコマンドでログを確認できます。

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   ``Ctrl+C`` でログ表示を終了できます。


動作確認
========

.. note::

   起動が完了したら、ブラウザで以下のURLにアクセスして動作を確認してください。

   - **検索画面:** http://localhost:8080/
   - **管理画面:** http://localhost:8080/admin/

デフォルトの管理者アカウントのユーザー名/パスワードは、admin/adminになります。

.. warning::

   初回ログイン時に、|Fess| は新しい管理者パスワード（8 文字以上）の設定を求めます。

ユーザー、ロール、グループは |Fess| 自体が管理します。管理画面の左側のメニューの **ユーザー** にあります。
デフォルトでは、``admin`` ロールを持つユーザーが管理者です（``authentication.admin.roles`` の設定）。

検索画面は、何かをクロールするまで検索できる対象がありません。
最初の Web サイトをクロールして検索するには、簡単構築ガイドの :doc:`クロール設定と検索 <quick-start>` に進んでください。

その他
======

|Fess|\ の停止
--------------

|Fess|\ の停止は、|Fess|\ を起動したフォルダーで、以下のコマンドを実行します。

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

コンテナを停止して削除する場合:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   ``down`` コマンドでボリュームも削除する場合は ``-v`` オプションを追加します。
   この場合、すべてのデータが削除されるため注意してください。

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

管理者パスワードの変更
----------------------

初回ログインの後で、もう一度パスワードを変更する手順は次のとおりです。

1. http://localhost:8080/admin/ にアクセスしてログインします。
2. 左側のメニューで **ユーザー** → **ユーザー** を選択します。
3. ``admin`` ユーザーをクリックし、**編集** をクリックします。
4. **パスワード** と **パスワード(確認)** に新しいパスワードを入力して、**更新** をクリックします。

次のステップ
============

|Fess|\ のセットアップが完了したら、以下のドキュメントを参照して\ |Fess|\ を活用してください。

- :doc:`quick-start` — 最初のサイトをクロールし、続けて自分のデータで試す
- :doc:`15.10/install/run` — |Fess|\ の起動・停止・設定の詳細
- :doc:`15.10/admin/index` — 管理者向けガイド（クロール設定、ユーザー管理など）
- :doc:`15.10/user/index` — ユーザーガイド（検索の使い方）

問題が発生した場合は、 :doc:`15.10/install/troubleshooting` を参照してください。

.. |image0| image:: ../resources/images/ja/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/ja/install/dockerdesktop-2.png
.. |image2| image:: ../resources/images/ja/install/dockerdesktop-3.png
.. |image3| image:: ../resources/images/ja/install/dockerdesktop-4.png
