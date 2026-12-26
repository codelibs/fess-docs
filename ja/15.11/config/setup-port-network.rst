========================
ポートとネットワーク設定
========================

概要
====

本セクションでは、|Fess| のネットワーク関連の設定について説明します。
ポート番号の変更、プロキシ設定、HTTP通信の設定など、ネットワーク接続に関する設定を取り扱います。

使用ポートの設定
================

デフォルトポート
----------------

|Fess| はデフォルトで以下のポートを使用します。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - サービス
     - ポート番号
   * - |Fess| ウェブアプリケーション
     - 8080
   * - OpenSearch (HTTP)
     - 9200
   * - OpenSearch (Transport)
     - 9300

|Fess| ウェブアプリケーションのポート変更
-----------------------------------------

Linux環境での設定
~~~~~~~~~~~~~~~~~

Linux / macOS でポート番号を変更する場合は、``bin/fess.in.sh`` の先頭付近で ``FESS_PORT`` を設定します。

::

    FESS_PORT=8080

例えば、ポート 80 を使用する場合:

::

    FESS_PORT=80

.. note::
   1024 以下のポート番号を使用する場合は、root 権限または適切な権限設定(CAP_NET_BIND_SERVICE)が必要です。

環境変数による設定
~~~~~~~~~~~~~~~~~~

環境変数でポート番号を指定することもできます。

::

    export FESS_PORT=8080

.. warning::
   ``FESS_PORT`` 環境変数は Linux / macOS でのみ有効です。Windows 環境では ``bin\fess.in.bat`` の ``-Dfess.port`` を直接編集してください。

RPM/DEBパッケージの場合
~~~~~~~~~~~~~~~~~~~~~~~~

RPMパッケージでは ``/etc/sysconfig/fess``、DEBパッケージでは ``/etc/default/fess`` を編集します。

::

    FESS_PORT=8080

Windows環境での設定
~~~~~~~~~~~~~~~~~~~

Windows 環境では、``bin\fess.in.bat`` を編集します。

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.port=8080

Windowsサービスとして登録する場合
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Windows 環境でサービス登録して使用する場合は、``bin\service.bat`` のポート設定も変更してください。
詳細は :doc:`setup-windows-service` を参照してください。

コンテキストパスの設定
----------------------

|Fess| をサブディレクトリで公開する場合、コンテキストパスを設定できます。

Linux環境:

::

    export FESS_CONTEXT_PATH=/search

Windows環境では、``bin\fess.in.bat`` の ``-Dfess.context.path`` を直接編集してください。

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.context.path=/search

この設定により、``http://localhost:8080/search/`` でアクセスできるようになります。

.. warning::
   ``FESS_CONTEXT_PATH`` 環境変数は Linux / macOS でのみ有効です。Windows 環境では ``bin\fess.in.bat`` を直接編集してください。
   ``service.bat`` で登録した Windows サービスでは ``FESS_PARAMS`` の ``-Dfess.context.path`` が優先されるため、``service.bat`` も編集して登録し直してください。

.. warning::
   コンテキストパスを変更した場合、静的ファイルのパスも適切に設定する必要があります。

プロキシ設定
============

概要
----

イントラネット内から外部サイトをクロールする場合や、外部APIにアクセスする場合、
ファイアウォールによって通信がブロックされることがあります。
そのような環境では、プロキシサーバー経由で通信を行う設定が必要です。

クローラー用プロキシの設定
--------------------------

基本設定
~~~~~~~~

管理画面のクロール設定で、設定パラメーターに以下のように指定します。

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

認証が必要なプロキシの設定
~~~~~~~~~~~~~~~~~~~~~~~~~~

プロキシサーバーで認証が必要な場合は、以下のように追加します。

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

特定のホストをプロキシから除外
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

クローラーのプロキシ設定では、特定ホストの除外（nonProxyHosts）はサポートされていません。
特定のホストをプロキシから除外する場合は、環境変数 ``FESS_NON_PROXY_HOSTS`` を使用してください。
この設定はJavaシステムプロパティ ``http.nonProxyHosts`` に変換され、|Fess|\ 全体のHTTP通信に適用されます。

::

    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

クローラーのデフォルトプロキシ設定
----------------------------------

クロール設定で個別に ``client.proxyHost`` を指定していない場合のデフォルトプロキシを ``fess_config.properties`` で設定できます。
この設定は、クローラーのデフォルトプロキシに加えて、LLM連携のHTTP通信やプラグインのダウンロードにも適用されます。
一方で、SSO認証など一部のJavaライブラリによる通信には適用されません。
|Fess|\ アプリケーション全体(SSO認証を含む)でプロキシを適用する場合は、後述の環境変数(``FESS_PROXY_HOST`` 等)を使用してください。

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

.. warning::
   パスワードは暗号化されずに保存されます。適切なファイルパーミッションを設定してください。

.. note::
   ``http.proxy.*`` 設定はSSO認証などには適用されません。SSO認証を含む\ |Fess|\ アプリケーション全体（JVM全体のHTTP通信）でプロキシを使用する場合は、環境変数 ``FESS_PROXY_HOST``、``FESS_PROXY_PORT`` を設定してください。詳細は後述の「環境変数によるプロキシ設定」を参照してください。

環境変数によるプロキシ設定
~~~~~~~~~~~~~~~~~~~~~~~~~~

SSO認証などのJavaライブラリがプロキシを使用する場合は、環境変数で設定する必要があります。
これらの環境変数はJavaシステムプロパティ（``http.proxyHost``、``https.proxyHost`` 等）に変換されます。

::

    FESS_PROXY_HOST=proxy.example.com
    FESS_PROXY_PORT=8080
    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

RPMパッケージでは ``/etc/sysconfig/fess``、DEBパッケージでは ``/etc/default/fess`` に設定します。

ZIP 版（Windows）でプロキシから除外するホストを指定するには、次の行を ``bin\fess.in.bat`` の末尾に追加してください。値に ``|`` が含まれるため、引用符で囲みます。

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|*.local|192.168.*"

Windows サービスを使っている場合は、変更後に ``bin\service.bat remove`` と ``bin\service.bat install`` を実行して登録し直してください。

.. note::
   ``fess_config.properties`` の ``http.proxy.*`` 設定は、クローラーのデフォルトプロキシのほか、LLM連携やプラグインのダウンロードに使用されます。
   SSO認証を含む\ |Fess|\ アプリケーション全体（JVM全体のHTTP通信）でプロキシを使用する場合は、上記の環境変数を設定してください。

HTTP通信設定
============

ファイルアップロードの制限
--------------------------

管理画面からのファイルアップロードサイズを制限できます。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 設定項目
     - 説明
   * - ``http.fileupload.max.size``
     - 最大ファイルアップロードサイズ(デフォルト: 262144000バイト = 250MB)
   * - ``http.fileupload.threshold.size``
     - メモリ上に保持する閾値サイズ(デフォルト: 262144バイト = 256KB)
   * - ``http.fileupload.max.file.count``
     - 一度にアップロードできるファイル数(デフォルト: 10)

``fess_config.properties`` での設定例:

::

    http.fileupload.max.size=524288000
    http.fileupload.threshold.size=524288
    http.fileupload.max.file.count=20

OpenSearch接続設定
------------------

OpenSearchへの接続先URLとヘルスチェック間隔を設定できます。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 設定項目
     - 説明
   * - ``search_engine.http.url``
     - OpenSearchのURL(デフォルト: http://localhost:9200)。環境変数 ``SEARCH_ENGINE_HTTP_URL`` が優先されます(下記参照)。
   * - ``search_engine.heartbeat_interval``
     - ヘルスチェック間隔(ミリ秒、デフォルト: 10000)

OpenSearchの接続先変更
----------------------

接続先の URL は環境変数 ``SEARCH_ENGINE_HTTP_URL`` で指定します。この環境変数は
``fess_config.properties`` の ``search_engine.http.url`` より優先されます。ZIP 版の
``bin/fess.in.sh`` と RPM/DEB 版の環境設定ファイルはこの環境変数に既定で
``http://localhost:9200`` を設定するため、 ``search_engine.http.url`` を変更しても接続先は
変わりません。なお、Windows の ZIP 版はこの環境変数を参照しません。

設定する場所は、インストール方法によって異なります。

- ZIP 版: ``bin/fess.in.sh`` の ``SEARCH_ENGINE_HTTP_URL`` の行を編集するか、 |Fess| を
  起動する環境で ``SEARCH_ENGINE_HTTP_URL`` を export します(:doc:`../install/install-linux`
  を参照)。
- RPM/DEB 版: ``/etc/sysconfig/fess`` (RPM)または ``/etc/default/fess`` (DEB)の
  ``SEARCH_ENGINE_HTTP_URL``
- Docker: コンテナの環境変数 ``SEARCH_ENGINE_HTTP_URL`` (:doc:`../install/install-docker`
  を参照)
- Windows の ZIP 版: ``bin\fess.in.bat`` の ``-Dfess.search_engine.http_address`` の行
  (:doc:`../install/install-windows` を参照)

::

    SEARCH_ENGINE_HTTP_URL=http://opensearch-cluster.example.com:9200

複数ノードへの接続
~~~~~~~~~~~~~~~~~~

複数の OpenSearch ノードに接続する場合は、URL をカンマ区切りで指定します。一部のノードが
停止していても、 |Fess| は残りのノードに接続します。

::

    SEARCH_ENGINE_HTTP_URL=http://node1:9200,http://node2:9200,http://node3:9200

SSL/TLS接続の設定
-----------------

OpenSearch へ HTTPS で接続する場合は、上記と同じ方法で ``https://`` の URL を指定します。

::

    SEARCH_ENGINE_HTTP_URL=https://opensearch.example.com:9200

CA 証明書と認証情報は ``fess_config.properties`` に設定します。

::

    search_engine.http.ssl.certificate_authorities=/path/to/ca.crt
    search_engine.username=admin
    search_engine.password=admin_password

.. note::
   証明書の検証を行う場合は、``certificate_authorities`` に CA証明書のパスを指定します。

仮想ホスト設定
==============

概要
----

|Fess| にアクセスされたホスト名によって、検索結果を出し分けることができます。
詳細は :doc:`security-virtual-host` を参照してください。

基本設定
--------

仮想ホストは、管理画面の「システム > 全般」(``virtual.host.headers``)で設定します。
1行につき1つの仮想ホストを ``Host:ホスト名[:ポート番号]=仮想ホスト名`` の形式で指定します。
デフォルトは空(未設定)で、仮想ホスト機能は無効です。

::

    Host:search1.example.com=site1
    Host:search2.example.com=site2

.. note::
   ``virtual.host.headers`` の値は、``X-Forwarded-Host,Host`` のようなヘッダー名のリストではありません。
   ``ヘッダー名:ヘッダー値=仮想ホスト名`` という対応を1行ごとに記述します。
   詳細な書式や制約は :doc:`security-virtual-host` を参照してください。

リバースプロキシとの連携
========================

Nginx の設定例
--------------

::

    server {
        listen 80;
        server_name search.example.com;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

Apache の設定例
---------------

::

    <VirtualHost *:80>
        ServerName search.example.com

        ProxyPreserveHost On
        ProxyPass / http://localhost:8080/
        ProxyPassReverse / http://localhost:8080/

        RequestHeader set X-Forwarded-Proto "http"
        RequestHeader set X-Forwarded-Host "search.example.com"
    </VirtualHost>

SSL/TLS終端
-----------

リバースプロキシでSSL/TLS終端を行う場合の設定例(Nginx):

::

    server {
        listen 443 ssl http2;
        server_name search.example.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto https;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

.. note::
   ``X-Forwarded-Proto`` ヘッダーを渡しても、|Fess| が絶対URL(OpenSearch記述ドキュメントやSAMLの宛先URLなど)を組み立てるときのスキームは変わりません。スキームはコネクタの設定で決まります。 ``tomcat_config.properties`` で ``tomcat.secure=true``、``tomcat.scheme=https``、``tomcat.proxyPort=443`` を設定し(既定ではコメントアウトされています)、リバースプロキシが元の ``Host`` ヘッダーをそのまま渡すようにして、|Fess| を再起動してください。

ファイアウォール設定
====================

必要なポートの開放
------------------

|Fess| を外部からアクセス可能にする場合、以下のポートを開放します。

**iptables の設定例:**

::

    # Fess ウェブアプリケーション
    iptables -A INPUT -p tcp --dport 8080 -j ACCEPT

    # HTTPSでアクセスする場合(リバースプロキシ経由)
    iptables -A INPUT -p tcp --dport 443 -j ACCEPT

**firewalld の設定例:**

::

    # Fess ウェブアプリケーション
    firewall-cmd --permanent --add-port=8080/tcp
    firewall-cmd --reload

セキュリティグループの設定(クラウド環境)
------------------------------------------

AWS、GCP、Azureなどのクラウド環境では、セキュリティグループやネットワークACLで
適切なポートを開放してください。

推奨設定:

- インバウンド: 80/443ポート(HTTPリバースプロキシ経由)
- 8080ポートは内部からのみアクセス可能に制限
- OpenSearchの9200/9300ポートは内部からのみアクセス可能に制限

トラブルシューティング
======================

ポート変更後にアクセスできない
------------------------------

1. |Fess| を再起動したか確認してください。
2. ファイアウォールで該当ポートが開放されているか確認してください。
3. ログファイル(``fess.log``)でエラーを確認してください。

プロキシ経由でクロールできない
------------------------------

1. プロキシサーバーのホスト名とポートが正しいか確認してください。
2. プロキシサーバーで認証が必要な場合、ユーザー名とパスワードを設定してください。
3. プロキシサーバーのログで接続試行が記録されているか確認してください。
4. ``nonProxyHosts`` の設定が適切か確認してください。

OpenSearchに接続できない
-------------------------

1. OpenSearchが起動しているか確認してください。
2. ``search_engine.http.url`` の設定が正しいか確認してください。
3. ネットワーク接続を確認してください: ``curl http://localhost:9200``
4. OpenSearchのログでエラーを確認してください。

リバースプロキシ経由でアクセスすると正常に動作しない
----------------------------------------------------

1. ``X-Forwarded-Host`` ヘッダーが正しく設定されているか確認してください。
2. ``X-Forwarded-Proto`` ヘッダーが正しく設定されているか確認してください。また、このヘッダーだけでは |Fess| が組み立てる絶対URLのスキームは変わりません。 ``tomcat.secure``、``tomcat.scheme``、``tomcat.proxyPort`` の設定が必要です(上記のSSL/TLS終端の注記を参照)。
3. コンテキストパスが正しく設定されているか確認してください。
4. リバースプロキシのログでエラーを確認してください。

参考情報
========

- :doc:`setup-memory` - メモリ設定
- :doc:`setup-windows-service` - Windowsサービス設定
- :doc:`security-virtual-host` - 仮想ホスト設定
- :doc:`crawler-advanced` - クローラー詳細設定
- `OpenSearch Configuration <https://opensearch.org/docs/latest/install-and-configure/configuration/>`_
