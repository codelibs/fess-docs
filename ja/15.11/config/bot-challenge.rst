======================
ボットチャレンジの設定
======================

.. note::

   ボットチャレンジは :doc:`experimental-features` です。既定では無効で、今後、非互換な変更や削除を行う可能性があります。

概要
====

ボットチャレンジは、検索を実行するリクエストに「通行証（Cookie）」を求める機能です。通行証を持たないクライアントには、ブラウザ上で小さな計算（proof-of-work）を解かせるページを返し、解けたクライアントだけに通行証を発行します。スクレイパーによる検索ページ・検索 API への大量アクセスの負荷を減らすために使います。

仕組み
======

1. 通行証のないクライアントが、対象のパス（既定では検索ページ、チャットページ、検索 API、チャット API）にアクセスすると、HTTP 403 を返します。ページへのアクセスにはチャレンジページ、API へのアクセスには JSON（ ``{"error":"challenge_required",...}`` ）を返します。
2. チャレンジページのスクリプトが、SHA-256 の proof-of-work を解き、ブラウザの ``navigator.webdriver`` の値と一緒に |Fess| へ送ります。
3. |Fess| は解を検証し、``webdriver`` が ``true`` のクライアントや、User-Agent または ``Sec-CH-UA`` に ``HeadlessChrome`` を含むクライアントを拒否します。
4. 合格したクライアントには、署名つきの通行証 Cookie（ ``fess_bot_pass`` 、HttpOnly、SameSite=Lax）を発行します。ページは自動で再読み込みされ、検索結果が表示されます。
5. 通行証の有効期間内は、チャレンジなしで検索できます。

通行証とチャレンジは、有効期限を含む HMAC 署名つきの文字列で、User-Agent に紐づけられます（IP アドレスには紐づけません）。|Fess| はこれらを保存しません。

設定
====

``app/WEB-INF/classes/fess_config.properties`` に設定します。

::

    # ボットチャレンジを有効にする（既定: false）
    bot.challenge.enabled=true

    # 署名に使う鍵。複数ノードでは全ノードに同じ値を設定する
    bot.challenge.secret=<ランダムな文字列>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - 設定
     - 既定値
     - 説明
   * - ``bot.challenge.enabled``
     - ``false``
     - ボットチャレンジを有効にします。
   * - ``bot.challenge.secret``
     - （空）
     - 通行証とチャレンジの署名鍵です。空の場合は、プロセスごとにランダムな鍵を生成します。
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - 通行証の有効期間（秒）です。
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - proof-of-work のハッシュが持つべき先頭のゼロビット数です。1 増えるごとに、平均の計算量が 2 倍になります。0 にすると proof-of-work を行わず、ブラウザの申告だけを確認します。
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - 通行証を求めるパスです（コンテキストパスを除く）。指定したパスと、その配下（ ``/search`` なら ``/search/...`` ）が対象です。ヘルスチェック（ ``/api/v1/health`` 、 ``/api/v2/health`` ）は対象になりません。
   * - ``bot.challenge.exempt.ips``
     - （空）
     - チャレンジを免除するクライアント IP です。監視用の IP などを指定します。リバースプロキシが ``X-Forwarded-For`` を送らない構成では、全クライアントがプロキシの IP に見えるため、 ``127.0.0.1`` を指定しないでください。
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - チャレンジを免除する User-Agent の部分文字列です（大文字小文字を区別しません）。

設定を変更したら、|Fess| を再起動してください。

免除
====

次のリクエストには、通行証を求めません。

- ``bot.challenge.exempt.ips`` に含まれる IP アドレスからのリクエスト
- User-Agent が ``bot.challenge.exempt.user.agents`` のいずれかを含むリクエスト
- API へのリクエストで、登録済みで有効期限内のアクセストークンを持つもの（ :doc:`../admin/accesstoken-guide` を参照）

監視で ``/json?type=ping`` を使う場合は、監視元の IP アドレスを ``bot.challenge.exempt.ips`` に指定するか、アクセストークンを付けてください。ヘルスチェック（ ``/api/v1/health`` 、 ``/api/v2/health`` ）は通行証が不要なため、免除の設定は要りません。

検索エンジンに公開インスタンスをインデックスさせる場合は、既定の ``Googlebot,bingbot`` を残してください。User-Agent は偽装できるため、この免除は、チェック全体を 1 つのヘッダーで迂回できることを意味します。

複数ノードで使う場合
====================

``bot.challenge.secret`` を空にすると、プロセスごとに別の鍵を使います。ロードバランサーの背後に複数のノードを置く場合は、全ノードに同じ値を設定してください。設定しないと、あるノードが発行した通行証を、別のノードが拒否します。

``bot.challenge.secret`` には、``app.cipher.key`` とは別の値を使ってください。``app.cipher.key`` の既定値は公開されています。

テーマ
======

同梱の ``bootstrap`` テーマは、検索 API が ``challenge_required`` を返すと、ページを再読み込みしてチャレンジを通します（10 秒に 1 回まで）。

独自の SPA テーマを使う場合は、同じ処理が必要です。検索 API（チャット API を含む）の応答が HTTP 403 で本文が ``{"error":"challenge_required","challenge_url":"..."}`` のときに、検索ページのアドレスを開いたままページを再読み込みするか、 ``challenge_url`` へ移動してください。

制限
====

- ボットチャレンジは、この仕組みを想定していないクライアントを止めるためのものです。JS を実行しない HTTP クライアントや、既定の設定のままブラウザを自動操作するクライアントは止まります。
- この仕組みを想定して作られたスクレイパーは止められません。チャレンジを取得し、自前で proof-of-work を解き、 ``webdriver=false`` と通常の User-Agent を送れば、通行証を得られます。自動化の目印を隠したブラウザも同様です。
- 通行証は期限まで再利用できるため、proof-of-work の計算は、リクエストごとではなく通行証ごとに 1 回です。
- 別のオリジンのブラウザから API を呼ぶクライアント（CORS を使うウィジェットなど）は、 ``SameSite=Lax`` の Cookie が送られないため、常に拒否されます。
- チャレンジページは、短い文言（計算中・確認に失敗したとき・JavaScript が使えないブラウザ向け）を、ブラウザの ``Accept-Language`` ヘッダーの言語（コンソールの 16 言語）で表示します。該当する言語がなければ英語です。
- 次のパスは、既定では対象にしていません。

  - ``/api/v2/suggest-words`` と ``/api/v2/popular-words`` : 同梱テーマがトップページから呼びます。トップページは対象外で、初めてのアクセスでは通行証がないため、追加するとサジェストと人気ワードが表示されなくなります。
  - ``/api/v2/labels`` : テーマによっては、トップページから呼びます。
  - ``/mcp`` （MCP サーバープラグイン）: MCP クライアントはチャレンジを実行できません。保護する場合は、 ``mcp.auth.mode`` を ``fess_token`` にしてアクセストークンを必須にしてください。 ``/mcp`` を ``bot.challenge.paths`` に追加することはサポートしていません（アクセストークンがあっても HTML のチャレンジページが返ります）。
  - ``/go/`` とサムネイル: 必要な場合は ``bot.challenge.paths`` に追加してください。

- 確実に止めたい場合は、前段のリバースプロキシや WAF（レート制限、ボット対策サービスなど）を使ってください。

ログ
====

- 有効にすると、起動時に ``fess.log`` へ Experimental の機能を有効にした旨の警告を 1 行出力します。
- ``bot.challenge.secret`` が空のときは、鍵を生成した旨を INFO で 1 行出力します。
- 拒否したリクエストは、DEBUG レベルでのみ記録します。
