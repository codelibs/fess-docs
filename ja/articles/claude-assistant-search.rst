===================================================
Claude に社内文書を聞く: 見える範囲は人ごとに変わる
===================================================

はじめに
========

「大阪オフィスの計画を教えて」と Claude に聞くと、営業担当には売上目標が、人事担当には人員計画が返ります。
同じ質問でも、その人が見てよい文書だけが答えの根拠になります。
|Fess| を MCP（Model Context Protocol）サーバーとして動かすと、このような使い方ができます。

利用者は Claude から |Fess| にサインインし、接続を許可します。
検索は、サインインした利用者の権限で行われます。共有のアクセストークンを配る必要はありません。

本ページでは、架空の会社の文書が入ったお試し環境 `docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ を自分のパソコンで動かし、Claude から試すまでを説明します。
|Fess| 15.10.0 と ``fess-webapp-mcp`` 15.10.1 で動作を確認しています。

.. note::

   アクセストークンを使って AI エージェントから接続する方法と、``/mcp`` が提供するツールの一覧は :doc:`guide-20` を参照してください。

用意するもの
============

- Docker（Compose v2.24 以降）と、約 4 GB の空きメモリー
- Python 3.9 以降（追加のライブラリーは不要です。Windows では、以下の ``python3`` を ``py`` に読み替えてください）
- Git
- Claude Code、または claude.ai のアカウント

Linux では、OpenSearch のために ``vm.max_map_count`` を ``262144`` 以上にします。

::

    $ sudo sysctl -w vm.max_map_count=262144

お試し環境を起動する
====================

::

    $ git clone https://github.com/codelibs/docker-assistantsearch.git
    $ cd docker-assistantsearch
    $ python3 bin/setup.py
    $ docker compose up -d
    $ python3 bin/configure.py

``setup.py`` は、推測されにくいパスワードを作って ``.env`` に保存します。
``configure.py`` は、利用者の作成と文書のクロールを行い、最後に 2 人のパスワードを表示します。
クロールが終わるまで 1〜2 分かかります。

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - 文書
     - ``sales-user`` （営業）
     - ``hr-user`` （人事）
   * - 全社向けのお知らせと規程
     - 見える
     - 見える
   * - 営業部限りの文書（売上目標など）
     - 見える
     - 見えない
   * - 人事部限りの文書（人員計画など）
     - 見えない
     - 見える

次のコマンドは、2 人として実際にサインインし、互いの部署の文書が見えないことを確かめます。

::

    $ python3 bin/verify.py

すべての行が ``PASS`` になれば準備は完了です。

ポート 8080 をほかのアプリケーションが使っている場合は、``docker compose up -d`` の前に、``.env`` に ``FESS_HTTP_PORT=18080`` のような行を追加します。
以降の説明の ``8080`` は、指定した番号に読み替えてください。

Claude Code から試す
====================

Claude Code は自分のパソコンで動くため、|Fess| をインターネットに公開せずに試せます。

::

    $ claude mcp add --transport http assistantsearch http://localhost:8080/mcp

``claude`` を起動して ``/mcp`` と入力し、``assistantsearch`` を選んで認証します。
ブラウザーが開いたら ``sales-user`` でサインインし、接続を許可します。
その後、次のように質問します。

    大阪オフィスの計画を、assistantsearch で検索して教えて

claude.ai から試す
==================

claude.ai は、Anthropic のサーバーから |Fess| に接続します。
パソコンの ``localhost`` には届かないため、外部から接続できる ``https`` の URL が必要です。
お試し環境には、Cloudflare の `Quick Tunnel <https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/>`__ で一時的な URL を作るスクリプトがあります。
Cloudflare のアカウントは不要です。

.. warning::

   実行中は、URL を知っている人なら誰でもサインイン画面に到達できます。
   スクリプトは、サンプル以外の文書、利用者、クロール設定があると公開を中止します。
   自分の文書で使う場合は、「自分の文書で使う」の構成にしてください。

1. 一時的な URL を作る
----------------------

::

    $ python3 bin/tunnel.py

URL が表示されるまで 3〜4 分かかります。
新しいアドレスが DNS に登録されるのを待つためで、止まっているわけではありません。
表示の前に、検索画面や管理画面が外部から見えないことと、サインインなしでは検索できないことをスクリプトが確かめます。

::

    Add this URL as a custom connector, without a client ID or secret:

        https://<ランダムな名前>.trycloudflare.com/mcp

公開されるのは、サインイン、接続の許可、``/mcp`` に必要なパスだけです。
30 分たつと自動で閉じます。時間は ``--minutes 60`` のように変えられます。
このターミナルは開いたままにします。

2. Claude にコネクタを追加する
------------------------------

1. claude.ai の `コネクタの画面 <https://claude.ai/customize/connectors>`__ を開き、［Add］>［Add custom connector］を選びます
2. 表示された URL を、末尾の ``/mcp`` まで含めて入力し、［Continue］をクリックします
3. サインイン方法に［OAuth］、OAuth クライアントに［Automatic registration (DCR)］を選んで追加します。クライアント ID とシークレットは不要です
4. ［Connect］をクリックし、|Fess| の画面で ``sales-user`` としてサインインします
5. 接続先と、許可する内容を確かめて許可します

.. TODO(image): screenshot of the custom connector form (sign-in method and OAuth client), and of the Fess consent page. Hide the URL and account names.

Free プランで追加できるカスタムコネクタは 1 つです。
Team プランと Enterprise プランでは、組織のオーナーがコネクタを追加し、その後に各利用者が接続します。

3. 質問する
-----------

新しいチャットで［+］>［Connectors］を開き、追加したコネクタを有効にして質問します。

    大阪オフィスの計画を、社内文書を検索して教えて

Claude は質問から検索語を考え、必要に応じて検索式も組み立てます。
実際に試したときは、次の 2 つで検索していました。

::

    大阪オフィス 計画
    (大阪 AND (オフィス OR 拠点 OR 支社 OR 開設 OR 移転))

.. TODO(image): screenshot of the answer for sales-user. Hide the account name.

見つかったのは、営業計画と、全社向けの開設のお知らせです。
人事部限りの人員計画は、検索結果に含まれません。

4. 別の利用者で比べる
---------------------

1. ``https://<ランダムな名前>.trycloudflare.com/logout/`` を開いて、|Fess| からサインアウトします
2. claude.ai でコネクタを削除し、もう一度追加します
3. ``hr-user`` でサインインし、新しいチャットで同じ質問をします

今度は人員計画と開設のお知らせが見つかり、営業計画は含まれません。
先にサインアウトしないと、ブラウザーに残っている前の利用者で接続されます。

5. 片付ける
-----------

1. claude.ai でコネクタを削除します
2. ターミナルで Ctrl+C を押し、``The public URL is closed.`` と表示されるのを確かめます
3. ``http://localhost:8080/mcp-oauth/grants`` を開き、許可した利用者でサインインして、接続の許可を取り消します

コネクタを削除しても、|Fess| 側の許可は取り消されません。
|Fess| で管理する利用者の場合、許可は最長 7 日間残ります。

ターミナルを強制終了した場合は、次のコマンドで片付けます。

::

    $ python3 bin/tunnel.py --stop

お試し環境をすべて削除するには、``docker compose down -v`` を実行します。

自分の文書で使う
================

社内で使うときは、固定のドメイン名を持つサーバーで動かします。
``.env`` に ``DOMAIN=search.example.com`` のように書いて次のコマンドを実行すると、Let's Encrypt の証明書を使う ``https`` のサイトになります。
ポート 80 と 443 に外部から接続できる必要があります。

::

    $ docker compose -f compose.yaml -f compose-production.yaml up -d

利用者は ``https://search.example.com/mcp`` をコネクタに追加します。
自分の文書を入れる前に、次の点を決めてください。

- **文書の権限**: クロール設定の「パーミッション」で、見せる相手を絞ります。考え方は :doc:`guide-05` を参照してください
- **利用者**: LDAP や SSO で既存のアカウントを使えます。:doc:`guide-15` を参照してください。LDAP と SSO の利用者の許可は、初期設定では 8 時間で切れます
- **サンプルの削除**: ``Sample:`` で始まるクロール設定、``sales-user`` と ``hr-user``、サンプルの文書を削除します
- **接続を許すサービス**: 利用者が質問すると、検索結果と文書の本文がそのサービスに送られます。この構成では、Claude と ChatGPT（Experimental）を初期設定で許可しています。Claude だけにするには、``.env`` に ``MCP_REDIRECT_URIS=https://claude.ai/api/mcp/auth_callback`` を追加します

うまくいかないとき
==================

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 症状
     - 原因と対処
   * - ``the MCP server with its sign-in is not there`` と表示される
     - プラグインをダウンロードできていません。``docker compose logs fess01`` で原因を確かめ、``docker compose up -d --force-recreate fess01`` でやり直します
   * - ``The URL cannot be resolved`` と表示される
     - Cloudflare のアドレスが 5 分以内に使えるようになりませんでした。スクリプトが自動で作り直すので、そのまま待ちます
   * - ``there are other documents or crawl configurations`` と表示される
     - サンプル以外の文書かクロール設定があります。一時的な URL では公開できません
   * - 前と同じ利用者で接続される
     - ブラウザーに |Fess| のサインインが残っています。``/logout/`` を開いてから接続し直します
   * - Claude が検索せずに答える
     - チャットでコネクタが有効になっているかを確かめ、「社内文書を検索して」のように書き添えます

次に読む記事
============

- アクセストークンで接続する、``/mcp`` の設定を詳しく知る: :doc:`guide-20`
- 文書を見せる相手をロールで分ける: :doc:`guide-05`
- |Fess| 自身に LLM で回答させる: :doc:`guide-19`

参考資料
========

- `docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__
- `fess-webapp-mcp README（15.10.1） <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Claude のカスタムコネクタ <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
