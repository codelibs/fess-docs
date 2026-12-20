==================================
LDAP統合ガイド
==================================

概要
====

|Fess| はLDAP（Lightweight Directory Access Protocol）サーバーとの統合をサポートしており、
エンタープライズ環境での認証とユーザー管理を実現できます。

LDAP統合により:

- Active DirectoryやOpenLDAPでのユーザー認証（ログイン）
- グループ・ロールベースのアクセス制御
- 管理画面からのLDAPユーザー／ロール／グループ管理（オプション）

が可能になります。

対応LDAPサーバー
================

|Fess| は以下のLDAPサーバーとの統合をサポートしています:

- Microsoft Active Directory
- OpenLDAP
- 389 Directory Server
- Apache Directory Server
- その他のLDAP v3互換サーバー

前提条件
========

- LDAPサーバーへのネットワークアクセス
- LDAP検索用のサービスアカウント（バインドDN）
- LDAPの構造（ベースDN、属性名など）の理解

設定方法の概要
==============

|Fess| のLDAP設定は、用途によって2つの場所で管理されます。

接続・認証設定（管理画面 / ``system.properties``）
   LDAPサーバーへの接続とログイン認証に関する設定です。
   管理画面の **「システム > 全般」** ページにある「LDAP」セクションから設定でき、
   ``app/WEB-INF/conf/system.properties`` に保存されます。

LDAP管理機能・動作設定（``fess_config.properties``）
   管理画面からLDAPユーザー／ロール／グループを管理する機能や、
   ロール解決などの動作に関する設定です。これらは
   ``app/WEB-INF/classes/fess_config.properties`` に定義されており、
   値を変更する場合はこのファイルを編集します。

.. note::

   ログイン認証だけを利用する場合は、「接続・認証設定」のみで動作します。
   「LDAP管理機能」（``ldap.admin.enabled``）は、管理画面からLDAP側の
   ユーザー／ロール／グループを作成・更新・削除する場合にのみ必要です。

接続・認証設定
==============

これらの設定は管理画面「システム > 全般」のLDAPセクションから設定でき、
``app/WEB-INF/conf/system.properties`` に保存されます。直接ファイルを編集することもできます。

.. list-table:: 接続・認証プロパティ
   :header-rows: 1
   :widths: 30 15 55

   * - プロパティ
     - デフォルト値
     - 説明
   * - ``ldap.provider.url``
     - （なし）
     - LDAPサーバーのURL。例: ``ldap://ldap.example.com:389``\ 。LDAPSの場合は ``ldaps://ldap.example.com:636``\ 。スペース区切りで複数指定するとフェイルオーバーになります。
   * - ``ldap.base.dn``
     - （なし）
     - LDAP検索のベースDN。例: ``dc=example,dc=com``
   * - ``ldap.security.principal``
     - （なし）
     - ユーザー認証（バインド）に使用するDNテンプレート。\ ``%s`` がユーザー名に置換されます。例: ``uid=%s,ou=People,dc=example,dc=com``
   * - ``ldap.security.authentication``
     - ``simple``
     - LDAP認証方式（JNDIの ``java.naming.security.authentication``）。通常は ``simple`` を使用します。
   * - ``ldap.initial.context.factory``
     - ``com.sun.jndi.ldap.LdapCtxFactory``
     - JNDIの初期コンテキストファクトリクラス。通常は変更不要です。
   * - ``ldap.admin.security.principal``
     - （なし）
     - LDAP検索用サービスアカウントのバインドDN。例: ``cn=fess,ou=services,dc=example,dc=com``
   * - ``ldap.admin.security.credentials``
     - （なし）
     - 上記サービスアカウントのパスワード。
   * - ``ldap.account.filter``
     - （なし）
     - ユーザーのロール解決時に、ユーザーエントリを検索するためのフィルター。\ ``%s`` がユーザー名に置換されます。例: ``uid=%s``
   * - ``ldap.group.filter``
     - （空）
     - グループ解決時に使用する検索フィルター。\ ``%s`` がユーザーのDNなどに置換されます。例: ``(member=%s)``
   * - ``ldap.memberof.attribute``
     - ``memberOf``
     - グループメンバーシップを表す属性名。Active Directoryやこの属性を持つサーバーでロールを解決する際に使用します。

設定例（``system.properties`` を直接編集する場合）:

::

    # LDAPサーバーのURL
    ldap.provider.url=ldap://ldap.example.com:389

    # ベースDN
    ldap.base.dn=dc=example,dc=com

    # ユーザー認証用バインドDNテンプレート（%sにユーザー名が埋め込まれる）
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # 検索用サービスアカウントのバインドDNとパスワード
    ldap.admin.security.principal=cn=fess,ou=services,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # ロール解決用のフィルター
    ldap.account.filter=uid=%s
    ldap.group.filter=(member=%s)

.. note::

   ``%s`` プレースホルダーはJavaの ``String.format()`` で処理されます。
   ``ldap.security.principal`` ・ ``ldap.account.filter`` ・ ``ldap.group.filter`` ・
   各管理用フィルターはいずれも ``%s`` 形式を使用します（``{0}`` 形式ではありません）。
   なお、フィルターに渡されるユーザー名はLDAPインジェクション対策として
   |Fess| 内部で自動的にエスケープされます。

LDAP管理機能・動作設定
======================

以下のプロパティは ``app/WEB-INF/classes/fess_config.properties`` で定義されています。
値を変更する場合はこのファイルを編集します。

管理機能の有効化
----------------

.. list-table:: 管理機能プロパティ
   :header-rows: 1
   :widths: 35 15 50

   * - プロパティ
     - デフォルト値
     - 説明
   * - ``ldap.admin.enabled``
     - ``false``
     - 管理画面からLDAPのユーザー／ロール／グループを作成・更新・削除する機能を有効にします。\ **ログイン認証には不要**\ で、有効にしなくてもLDAPによるログインは機能します。
   * - ``ldap.admin.sync.password``
     - ``true``
     - 管理画面でユーザーを更新した際に、|Fess| 側のパスワードをLDAPと同期します。
   * - ``ldap.auth.validation``
     - ``true``
     - ログイン時にLDAP認証の検証を行います。

ユーザー／ロール／グループの管理用フィルターとベースDN
------------------------------------------------------

``ldap.admin.enabled=true`` の場合に、管理画面からLDAPエントリを操作するために使用します。

.. list-table:: 管理用フィルター／ベースDN
   :header-rows: 1
   :widths: 38 47 15

   * - プロパティ
     - 説明
     - デフォルト値
   * - ``ldap.admin.user.filter``
     - ユーザー検索フィルター（``%s`` がユーザー名に置換）
     - ``uid=%s``
   * - ``ldap.admin.user.base.dn``
     - ユーザー検索ベースDN
     - ``ou=People,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.user.object.classes``
     - ユーザー作成時のobjectClass
     - ``organizationalPerson,top,person,inetOrgPerson``
   * - ``ldap.admin.role.filter``
     - ロール検索フィルター
     - ``cn=%s``
   * - ``ldap.admin.role.base.dn``
     - ロール検索ベースDN
     - ``ou=Role,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.role.object.classes``
     - ロール作成時のobjectClass
     - ``groupOfNames``
   * - ``ldap.admin.group.filter``
     - グループ検索フィルター
     - ``cn=%s``
   * - ``ldap.admin.group.base.dn``
     - グループ検索ベースDN
     - ``ou=Group,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.group.object.classes``
     - グループ作成時のobjectClass
     - ``groupOfNames``

ロール解決と動作の制御
----------------------

ログイン後のロール／グループ解決の挙動を制御します。

.. list-table:: 動作制御プロパティ
   :header-rows: 1
   :widths: 40 15 45

   * - プロパティ
     - デフォルト値
     - 説明
   * - ``ldap.role.search.user.enabled``
     - ``true``
     - ユーザー名に基づくロールを付与します。
   * - ``ldap.role.search.group.enabled``
     - ``true``
     - グループに基づくロールを付与します。
   * - ``ldap.role.search.role.enabled``
     - ``true``
     - ロールに基づくロールを付与します。
   * - ``ldap.allow.empty.permission``
     - ``true``
     - グループ／ロールが空のユーザーのログインを許可します。
   * - ``ldap.ignore.netbios.name``
     - ``true``
     - グループ名などからNetBIOS名（``DOMAIN\`` 形式の接頭辞）を除去します。
   * - ``ldap.group.name.with.underscores``
     - ``false``
     - グループ名にアンダースコアを許可します。
   * - ``ldap.lowercase.permission.name``
     - ``false``
     - パーミッション名を小文字に変換します。
   * - ``ldap.samaccountname.group``
     - ``false``
     - グループの権限を、グループ名（CN）に加えて ``sAMAccountName`` 属性の名前でも付与します（Active Directory向け）。管理用アカウント（ ``ldap.admin.security.principal`` ）には、グループの ``sAMAccountName`` を読み取る権限が必要です。ディレクトリがグループのエントリーや属性を返さない場合は、その名前の権限が付かないまま解決が完了し、その名前で指定した拒否（deny）は適用されません。
   * - ``ldap.max.username.length``
     - ``-1``
     - 入力されたユーザー名がこの文字数を超える場合、先頭からこの文字数に切り詰めます（旧Active Directoryの20文字のログオン名向け）。バインド、ユーザー名、ロール検索、権限名、セッションのすべてに切り詰め後の名前が使われ、長さを理由にログインが拒否されることはありません。負の値（既定の ``-1`` ）は切り詰めを行いません。

.. note::
   LDAPのユーザー名とパスワードによるログインでは、入力されたユーザー名の前後の空白が取り除かれます（名前の途中の空白は残ります）。切り詰めはその後で行われ、切り詰めた名前の末尾に残った空白も取り除かれます。

LDAP のロール OU とネストされたグループ
---------------------------------------

グループエントリーがロール（権限の接頭辞は ``role.search.role.prefix`` 、既定は ``R`` ）になるか、グループ（ ``role.search.group.prefix`` 、既定は ``2`` ）になるかは、そのエントリーの DN で決まります。15.9 からの変更点は :doc:`../install/upgrade` を参照してください。

15.11 は DN を解析し、``ou`` の要素のいずれかがちょうど ``Role`` または ``Roles`` である（大文字小文字は区別しません）場合だけ、そのエントリーをロールとして扱います。それ以外のエントリーはすべてグループです。DN を解析できないエントリーもグループです。

``ldap.group.filter`` を設定している場合（既定は空です）、|Fess| はこのフィルターで、ユーザーのグループを含むグループ（ネストされたグループ）を検索します。15.9 までは、ユーザーのグループの DN をエスケープせずにこのフィルターへ入れていました。``CN=Sales\, EMEA,...`` のカンマのようにエスケープされた文字を含む DN には一致しないため、そのグループのネストされたグループはエラーも出ずに取得されず、LDAP フィルターで特別な意味を持つ文字を含む DN はフィルターそのものを変えてしまいました。15.11 は DN をエスケープします（RFC 4515）。そのようなグループのネストされたグループも取得されるようになり、該当するユーザーはそれらのグループの権限も持つようになります。

予約された管理ユーザー名
------------------------

``authentication.admin.users`` に列挙した名前は |Fess| が自身のために予約します。SSOではブロックリストとして働き、
一致した名前は ``SpnegoAuthenticator`` が資格情報を解決せず、フォームログインでもLDAP認証に回りません。

ディレクトリはアカウント名の大文字・小文字を区別しません（Active Directoryはどの綴りでもチケットを発行します）。
そのため比較を完全一致にしていると、同じアカウントが綴りを変えるだけでログインできてしまいます。
``authentication.admin.users.ignore.case`` がこの比較方法を決めます。

.. list-table:: 予約名の比較
   :header-rows: 1
   :widths: 40 15 45

   * - プロパティ
     - デフォルト値
     - 説明
   * - ``authentication.admin.users``
     - ``admin``
     - 予約する管理ユーザー名。カンマ区切りで指定します。
   * - ``authentication.admin.users.ignore.case``
     - ``auto``
     - 予約名の比較方法。``auto`` は ``ldap.provider.url`` が設定されている場合のみ大文字・小文字を無視し、未設定なら完全一致で比較します。``true`` / ``false`` は明示的に固定します。

.. note::
   ``ldap.provider.url`` を設定した構成では ``auto`` は大文字・小文字を無視します。この場合、予約名と大文字・小文字だけが異なるディレクトリ上のアカウントはログインできなくなり、管理画面からディレクトリへ同期されなくなります。従来どおり完全一致で比較するには ``authentication.admin.users.ignore.case=false`` を設定してください。

.. _local-username-policy:

ローカルユーザー名のポリシー
----------------------------

|Fess| は、ローカルユーザー（ユーザー管理画面のユーザー。LDAP や SSO のユーザーではありません）の名前を、入力されたとおりに比較します。 ``Alice`` 、 ``alice`` 、 ``ＡＬＩＣＥ`` （全角の英字）は 3 人の別のユーザーで、それぞれが自分のログインを持ちます。 ``authentication.local.username.policy`` は、ローカルユーザーの作成や名前の変更で、ほかのユーザーの名前と大文字小文字、文字幅、Unicode の合成の違いしかない名前も拒否するかどうかを決めます。

.. list-table:: ローカルユーザー名のポリシー
   :header-rows: 1
   :widths: 40 15 45

   * - プロパティ
     - デフォルト
     - 説明
   * - ``authentication.local.username.policy``
     - ``preserved``
     - ``preserved`` は 15.9 までと同じく、名前を入力されたとおりに比較します。 ``mapped`` は、新しい名前や変更後の名前が、マッピング（後述）した結果でほかのユーザーの名前と同じになる場合に拒否します。値は大文字小文字を区別せずに比較されます。不明な値は ``preserved`` として扱われ、警告が一度だけ記録されます。

``mapped`` のとき、ユーザー管理画面または Admin API（ ``/api/admin/user/setting`` の ``POST`` と ``PUT`` ）でのユーザーの作成と名前の変更は、次の 2 つの場合に拒否されます。

- マッピングした名前が、ほかのユーザーのマッピングした名前と同じ場合。マッピングは RFC 8265 の ``UsernameCaseMapped`` と同じです。全角形と半角形（半角カタカナなど）と全角スペースを分解マッピングで置き換え、ルートロケールで小文字にし、Unicode 正規化形式 C にします（NFKC ではありません）。 ``Alice`` 、 ``alice`` 、 ``ＡＬＩＣＥ`` は、マッピングすると同じ名前になります。
- 名前が ``authentication.admin.users`` のエントリの別の表記である場合（前節を参照）。 ``admin`` はエントリそのものなので、作り直すことができますが、 ``Admin`` 、 ``ADMIN`` 、全角表記は拒否されます。

すでにその名前で保存されているユーザーを同じ名前のまま保存する場合は拒否されないため、今衝突しているユーザーも編集できます。 ``mapped`` で |Fess| を起動すると、マッピングすると同じになる保存済みの名前を最大 20 組と、空白や制御文字を含む保存済みの名前を最大 20 件、 ``fess.log`` に 1 つの警告として記録します。何も変更はしません。これらのユーザーは引き続きログインでき、編集できます。

.. note::

   ポリシーは名前を受け付けるかどうかだけを決めます。ログイン（入力されたとおりの名前でユーザーを検索します）、ユーザー ID、保存される名前は変わりません。名前から作られるパーミッションの文字列（ロールフィルター、クロール設定のパーミッション、文書の中の ``{user}Alice`` と ``{user}alice`` ）や、すでにインデックスされた文書も変わりません。RFC 8265 の文字の規則も適用しません。空白、記号、制御文字を含む名前も受け付けられます。

   バックアップの復元、初回起動時の初期 ``admin`` ユーザーの作成、ユーザーインデックスへの直接の書き込みでは、この確認は行われません。 ``Alice`` と ``alice`` を 2 人の管理者が同時に作成すると、両方が成功することがあります。マッピングした名前は保存されないためです。ログインやパーミッションで名前を畳み込むには、保存済みのユーザー、ロール、インデックス済みの文書の移行が必要になるため、この設定には含まれません。

属性マッピング
--------------

LDAP属性と |Fess| のユーザー属性の対応は ``ldap.attr.*`` プロパティで定義されています。
通常は変更不要ですが、スキーマが異なる場合に調整できます。代表的な例:

::

    ldap.attr.surname=sn
    ldap.attr.givenName=givenName
    ldap.attr.mail=mail
    ldap.attr.displayName=displayName
    ldap.attr.telephoneNumber=telephoneNumber

.. note::

   ``ldap.attr.state`` は ``st``、``ldap.attr.city`` は ``l`` にマッピングされるなど、
   プロパティ名とLDAP属性名が一致しないものもあります。
   完全な一覧は ``fess_config.properties`` の ``ldap.attr.`` で始まる行を参照してください。

Active Directory設定
====================

Microsoft Active Directory向けの設定例です（``system.properties`` または管理画面）。

::

    ldap.provider.url=ldap://ad.example.com:389
    ldap.base.dn=dc=example,dc=com

    # ユーザー認証用バインドDNテンプレート（UPN形式）
    ldap.security.principal=%s@example.com

    # 検索用サービスアカウント
    ldap.admin.security.principal=cn=fess,cn=Users,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # アカウントフィルター
    ldap.account.filter=sAMAccountName=%s

    # memberOf属性を使用
    ldap.memberof.attribute=memberOf

    # グループフィルター
    ldap.group.filter=(member=%s)

入れ子グループ（ネストグループ）を解決する場合は、Active Directory固有の
``LDAP_MATCHING_RULE_IN_CHAIN`` を使用できます。

::

    ldap.group.filter=(member:1.2.840.113556.1.4.1941:=%s)

OpenLDAP設定
============

OpenLDAP向けの設定例です。

::

    ldap.provider.url=ldap://openldap.example.com:389
    ldap.base.dn=dc=example,dc=com

    # ユーザー認証用バインドDNテンプレート
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # 検索用サービスアカウント
    ldap.admin.security.principal=cn=admin,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # アカウントフィルター
    ldap.account.filter=uid=%s

    # グループフィルター（posixGroupの場合）
    ldap.group.filter=(memberUid=%s)

.. note::

   標準のOpenLDAPは ``memberOf`` 属性を持たないため、
   ``ldap.group.filter`` を使ってグループを解決します。
   ``memberof`` オーバーレイを有効にしている場合は ``ldap.memberof.attribute`` も利用できます。

セキュリティ設定
================

LDAPS（SSL/TLS）
----------------

暗号化された接続を使用:

::

    # LDAPSを使用
    ldap.provider.url=ldaps://ldap.example.com:636

自己署名証明書の場合は、Java truststore に証明書をインポートします。

::

    keytool -import -alias ldap-server -keystore $JAVA_HOME/lib/security/cacerts \
            -file ldap-server.crt

パスワードの保護
----------------

``ldap.admin.security.credentials`` は ``system.properties`` に保存されます。
管理画面から設定した認証情報は内部的に暗号化されて保存されます。
ファイルのアクセス権限を適切に制限してください。

LDAP管理機能（ ``ldap.admin.enabled`` ）でユーザーを作成・更新するとき、またはパスワードを変更するとき、 |Fess| はパスワードをハッシュ化せずに ``userPassword`` 属性へ書き込みます。パスワードのハッシュ化とパスワードポリシーは、ディレクトリサーバー側で設定してください。たとえば、OpenLDAP の ppolicy オーバーレイの ``ppolicy_hash_cleartext`` ディレクティブを指定すると、追加や変更のリクエストに含まれる平文のパスワードは、ハッシュ化されてから保存されます。接続を保護するには ``ldaps://`` を使用してください（上の「LDAPS（SSL/TLS）」を参照）。

フェイルオーバー
================

複数のLDAPサーバーへフェイルオーバーする場合は、``ldap.provider.url`` に
スペース区切りで複数のURLを指定します。

::

    ldap.provider.url=ldap://ldap1.example.com:389 ldap://ldap2.example.com:389

トラブルシューティング
======================

接続エラー
----------

**症状**: LDAP接続に失敗する

**確認事項**:

1. LDAPサーバーが起動しているか
2. ファイアウォールでポートが開いているか（389または636）
3. ``ldap.provider.url`` が正しいか（``ldap://`` または ``ldaps://``）
4. ``ldap.admin.security.principal`` とパスワードが正しいか

認証エラー
----------

**症状**: ユーザー認証に失敗する

**確認事項**:

1. ``ldap.security.principal`` のテンプレートが正しいか（``%s`` を含むか）
2. ユーザーが指定したベースDN内に存在するか
3. ``ldap.account.filter`` が正しいか

グループ／ロールが取得できない
------------------------------

**症状**: ユーザーのグループやロールが取得できない

**確認事項**:

1. ``ldap.group.filter`` が正しいか
2. ``ldap.memberof.attribute`` が正しいか（Active Directoryの場合）
3. グループが検索ベースDN内に存在するか
4. ``ldap.role.search.*.enabled`` が有効になっているか

管理画面からのユーザー管理ができない
------------------------------------

**症状**: 管理画面でLDAPユーザーを作成・編集・削除できない

**確認事項**:

1. ``ldap.admin.enabled`` が ``true`` になっているか
2. ``ldap.admin.user.base.dn`` などの管理用ベースDNが正しいか
3. ``ldap.admin.security.principal`` のサービスアカウントに書き込み権限があるか

デバッグ設定
------------

詳細なログを出力するには、``app/WEB-INF/classes/log4j2.xml`` にロガーを追加します。

::

    <Logger name="org.codelibs.fess.ldap" level="DEBUG"/>

参考情報
========

- :doc:`security-role` - ロールベースのアクセス制御
- :doc:`sso-spnego` - SPNEGO（Kerberos）認証
- :doc:`../admin/user-guide` - ユーザー管理ガイド
