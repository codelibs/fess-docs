==============
検索関連の設定
==============

以下で説明している設定は fess_config.properties で指定します。
変更後は |Fess| の再起動が必要です。

ファジー検索
============

4文字以上はファジー検索が適用されており、1文字違いもヒットします。
この設定を無効にする場合は、 ``-1`` を指定します。
::

    query.boost.fuzzy.min.length=-1

初期値は ``4`` です。ファジー検索の詳細な設定については後述の「関連度(ブースト)の設定」を参照してください。

検索時のタイムアウト値
======================

検索時のタイムアウト値をミリ秒で指定することができます。
初期値は10秒(10000ミリ秒)です。
::

    query.timeout=10000

検索時の最大文字数
==================

検索クエリの最大文字数を指定することができます。
この値を超える長さの検索クエリは受け付けられません。
初期値は1000文字です。
::

    query.max.length=1000

検索時のタイムアウトのログ出力
==============================

クエリのタイムアウトやシャードの失敗により結果が不完全になった検索を、ログに出力するかどうかの設定です。
有効な場合、以下のときに WARN レベルのログを出力します。

- ``[SEARCH TIMEOUT]`` : 検索時のタイムアウト値 ``query.timeout`` を超え、検索エンジンが結果の収集を打ち切った場合
- ``[SEARCH SHARD FAILURE]`` : 1つ以上のシャードで検索が失敗した場合

両方が発生した場合は、両方のログを出力します。
各ログには ``exec_time`` （ミリ秒）、リクエスト、およびレスポンス全体が含まれます。
シャードの失敗理由は、そのレスポンスの ``_shards.failures`` に記録されています。検索エンジン自体はこの理由を DEBUG レベルでしかログに出力しません。
初期値は ``true`` (有効)です。
::

    query.timeout.logging=true

ヒット件数表示
==============

正確に計上するヒット件数の上限を指定します。
初期値では、10,000件以上ヒットする場合に以下のような表示になります。

``xxxxx の検索結果 約 10,000 件以上 1 - 10 件目 (4.94 秒)``

10,000 件を超える正確なヒット件数の表示が必要な場合に、より大きな値を指定します。
::

    query.track.total.hits=10000

.. note::
   大きな値を設定すると検索パフォーマンスに影響する可能性があります。利用状況に応じて適切な値を設定してください。

検索結果の最大オフセット
========================

検索結果として取得できるオフセット(検索開始位置)の上限を指定します。
この値を超えるオフセットが指定された場合、検索はエラーになります。
ページングで深いページまで遷移する場合の上限値として機能します。
初期値は100000です。
::

    query.max.search.result.offset=100000

OR検索による再検索のしきい値
============================

通常の検索でのヒット件数がここで指定した値以下の場合に、検索演算子を OR に切り替えて再検索を行います。
これにより、AND検索でヒット件数が少ない場合でも結果を補完できます。
初期値は ``-1`` で、この機能は無効です。
::

    query.orsearch.min.hit.count=-1

位置情報検索時のフィールド名
============================

位置情報検索時に対象とするフィールド名を指定します。
複数のフィールドを指定する場合はカンマ区切りで指定します。
初期値は ``location`` です。
::

    query.geo.fields=location

位置情報検索の利用方法については :doc:`search-geosearch` を参照してください。

リクエストパラメータの言語指定
==============================

リクエストパラメータで言語指定する場合のパラメーター名を指定します。
例えばリクエストパラメーターとして、 ``browser_lang=en`` のようにURLで渡すと、画面の表示言語が英語に切り替わります。
::

    query.browser.lang.parameter.name=browser_lang

検索対象のデフォルト言語
========================

検索時に対象とするデフォルトの言語をカンマ区切りで指定します。
値が設定されている場合、リクエストパラメータやブラウザの言語よりも優先して使用されます。
初期値は空(未指定)で、リクエストパラメータまたはブラウザの言語が使用されます。
ブラウザの言語が使われるのは、全般設定の「ブラウザロケールを使用」が有効な場合（初期状態）です。
::

    query.default.languages=

言語コードのマッピング
======================

検索時に使用する言語コードの正規化マッピングを指定します。
ブラウザやリクエストから渡された言語コードを、 |Fess| が内部で使用する言語コードへ変換します。
通常は変更する必要はありません。初期値には主要な言語のマッピングが定義されています。
::

    query.language.mapping=\
    ar=ar\n\
    bg=bg\n\
    ...

前方一致検索の指定
==================

検索語の末尾に ``*`` を付けた場合(例: ``検索*``)、その語句を前方一致クエリとして検索します。
初期値は ``true`` (有効)です。 ``false`` を指定すると、 ``*`` を末尾に持つ語句もそのまま検索します。
::

    query.replace.term.with.prefix.query=true

ハイライトの文字列
==================

ここで指定した文字列で文を区切り、自然な形のハイライト表示を実現します。
指定する文字列は、uを開始区切り文字としてUnicodeの文字にします。
::

    query.highlight.terminal.chars=u0021u002Cu002Eu003Fu0589u061Fu06D4u0700u0701u0702u0964u104Au104Bu1362u1367u1368u166Eu1803u1809u203Cu203Du2047u2048u2049u3002uFE52uFE57uFF01uFF0EuFF1FuFF61

初期値は以下で設定されています。(デコード変換したものです)

``! , . ? ։ ؟ ۔ ܀ ܁ ܂ । ၊ ။ ። ፧ ፨ ᙮ ᠃ ᠉ ‼ ‽ ⁇ ⁈ ⁉ 。 ﹒ ﹗ ！ ． ？ ｡``

ハイライトのフラグメント
========================

OpenSearchから取得するハイライトのフラグメントの文字数や、フラグメント数を指定します。
::

    query.highlight.fragment.size=60
    query.highlight.number.of.fragments=2

ハイライト生成方法
==================

OpenSearchのハイライトの生成方法を指定します。
::

    query.highlight.type=fvh

ハイライト対象のタグ
====================

ハイライト対象の開始と終了のタグを指定します。
::

    query.highlight.tag.pre=<strong>
    query.highlight.tag.post=</strong>

OpenSearchのハイライターに渡す値
================================

OpenSearchのハイライターに渡す値を指定します。
::

    query.highlight.boundary.chars=u0009u000Au0013u0020
    query.highlight.boundary.max.scan=20
    query.highlight.boundary.scanner=chars
    query.highlight.encoder=default

ハイライトの高度な設定
======================

ハイライトの詳細な動作を制御するための設定です。
::

    query.highlight.force.source=false
    query.highlight.fragmenter=span
    query.highlight.fragment.offset=-1
    query.highlight.no.match.size=0
    query.highlight.order=score
    query.highlight.phrase.limit=256
    query.highlight.content.description.fields=hl_content,digest
    query.highlight.boundary.position.detect=true
    query.highlight.text.fragment.type=query
    query.highlight.text.fragment.size=3
    query.highlight.text.fragment.prefix.length=5
    query.highlight.text.fragment.suffix.length=5

レスポンスに追加するフィールド名
================================

通常の検索、またはAPI検索時のレスポンスに追加するフィールド名を指定します。
それぞれ、通常の検索、API(JSON/GSA)検索、スクロール検索、キャッシュ表示時のレスポンスに対応します。
::

    query.additional.response.fields=
    query.additional.api.response.fields=
    query.additional.scroll.response.fields=
    query.additional.cache.response.fields=

.. note::

   ``query.additional.api.response.fields`` は、検索API（ ``/api/v2/search`` ）のレスポンスに出力してよい
   フィールドの一覧に追加するだけで、それだけではフィールドはレスポンスに現れません。
   検索APIは ``query.additional.response.fields`` を含む通常の検索と同じフィールドを検索エンジンから取得し、
   その中から出力してよい一覧にあるフィールドだけを返します。
   独自のフィールドを検索APIのレスポンスに含めるには、両方に同じフィールド名を指定してください。

   ::

       query.additional.response.fields=category
       query.additional.api.response.fields=category

スクロール検索のレスポンスフィールドの詳細については :doc:`search-scroll` を参照してください。

フィールド名の追加
==================

検索フィールド名や、ファセットのフィールド名、ソート対象のフィールド名などを追加する際に指定します。
::

    query.additional.default.fields=
    query.additional.search.fields=
    query.additional.facet.fields=
    query.additional.sort.fields=
    query.additional.highlighted.fields=
    query.additional.analyzed.fields=
    query.additional.not.analyzed.fields=

それぞれの設定の意味は以下のとおりです。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 設定
     - 説明
   * - ``query.additional.default.fields``
     - フィールド指定のないクエリで検索対象とするデフォルトフィールドに追加します。
   * - ``query.additional.search.fields``
     - フィールド指定して検索できるフィールドに追加します。
   * - ``query.additional.facet.fields``
     - ファセットとして利用できるフィールドに追加します。
   * - ``query.additional.sort.fields``
     - ソート対象として利用できるフィールドに追加します。
   * - ``query.additional.highlighted.fields``
     - ハイライト対象とするフィールドに追加します。
   * - ``query.additional.analyzed.fields``
     - Analyzer による解析対象として扱うフィールドに追加します。
   * - ``query.additional.not.analyzed.fields``
     - Analyzer による解析を行わないフィールドに追加します。

.. _search-custom-field-facet-sort-range:

独自フィールドをファセット・ソート・範囲検索に使う
--------------------------------------------------

データストアのスクリプトやクロール設定で追加したフィールド（ ``category`` や ``price`` など）は、
インデックスのマッピングに定義がありません。OpenSearch は、そのフィールドで最初に登録した値から
定義を作ります。

- 文字列は ``text`` 型のフィールドになり、 ``<フィールド名>.keyword`` という ``keyword`` 型の
  サブフィールドが付きます（256 文字を超える文字列はサブフィールドに格納されません）。
- 数値は数値型のフィールドになります。整数は ``long`` 型、小数は ``float`` 型です。JavaScript
  エンジンはすべての数値を浮動小数点数として渡すので、 ``parseInt`` で変換した値も ``float`` 型に
  なります。

用途ごとに使うフィールドが違います。

.. list-table::
   :header-rows: 1
   :widths: 15 45 40

   * - 用途
     - 使うフィールド
     - 設定
   * - ファセット
     - ``<フィールド名>.keyword`` 。 ``text`` 型のフィールドそのものでファセットを取ると ``400`` になります。
     - ``query.additional.facet.fields``
   * - ソート
     - 数値型（または日付型）のフィールド。ソートの値は ``<フィールド名>.asc`` または
       ``<フィールド名>.desc`` なので、 ``<フィールド名>.keyword`` のようにドットを含む名前では
       ソートできません。 ``text`` 型のフィールドでソートすると ``400`` になります。
     - ``query.additional.sort.fields``
   * - 範囲検索
     - 数値型（または日付型）のフィールド。文字列のフィールドでは境界が文字列として比較され、
       ``price:[1000 TO 5000]`` が ``120000`` にも一致します。エラーは出ません。
     - ``query.additional.search.fields`` 。ここに無いフィールドは範囲検索になりません。

CSV、JSON、データベースから読んだ値は、スクリプトで変換しない限り文字列です。ソートや範囲検索に
使う値は変換してください。15.9 で作成したデータストア設定の既定である JavaScript エンジン
（ ``script_type=javascript`` ）では次のようにします::

    url="https://example.com/product/" + id
    title=name
    content=description
    category=category
    price=parseInt(price, 10)

数値のフィールドは、そのフィールドを持つ最初の文書を登録する前にインデックスのマッピングに定義して
ください。自動で作られる ``float`` 型の有効桁数は 7 桁程度で、16,777,216 を超える整数は近い値に
丸められることがあります。たとえば ``price`` が ``20000001`` の文書が ``price:[20000000 TO 20000000]`` に一致し、
ソートでも区別されません。整数には ``long`` 型、小数には ``double`` 型を使います。

1. ``fess.update`` エイリアスを通して、現在のドキュメントインデックスにフィールドを追加します。

   ::

       $ curl -X PUT http://localhost:9200/fess.update/_mapping -H 'Content-Type: application/json' \
           -d '{"properties":{"price":{"type":"long"}}}'

2. 同じ定義を、インストール先の ``app/WEB-INF/classes/fess_indices/fess/doc.json`` の
   ``properties`` にも追加します。 |Fess| があとで作成するドキュメントインデックス（空のクラスターで
   初めて起動したとき、および :doc:`../admin/maintenance-guide` の再インデクシング）にも定義が
   入ります。 ``doc.json`` はアップグレードで新しい版のファイルに置き換わるので、アップグレード後に
   もう一度追加してください。

   ::

       "properties": {
         "price": {
           "type": "long"
         },
         "anchor": {
           "type": "keyword"
         },
         ...

そのうえで ``fess_config.properties`` にフィールドを追加し、 |Fess| を再起動します::

    query.additional.search.fields=price
    query.additional.facet.fields=category.keyword
    query.additional.sort.fields=price

これで検索 API からフィールドを使えます::

    $ curl -G http://localhost:8080/api/v2/search --data-urlencode 'q=price:[1000 TO 5000]' \
        --data-urlencode 'facet.field=category.keyword' --data-urlencode 'sort=price.desc'

.. note::

   フィールドの型は、そのフィールドを持つ最初の文書を登録したときに決まり、あとからマッピングの
   API で変えることはできません。すでに文字列や ``float`` 型で登録したフィールドの型を変えるには、
   上記の手順 2 のとおり ``doc.json`` に定義を追加してから、 :doc:`../admin/maintenance-guide` で
   「エイリアスの更新」を有効にして再インデクシングを実行します。 ``doc.json`` から作成した新しい
   インデックスに文書がコピーされます。

.. note::

   |Fess| に同梱の検索画面（テーマ ``standard`` ）が表示するファセットは ``label`` （と
   ``query.facet.queries`` のファセットクエリー）だけで、ソートのメニューにも標準のフィールドしか
   ありません。ほかのフィールドのファセットは、API または独自のテーマで使ってください。範囲検索と、
   検索ボックスに ``sort:price.desc`` と書いたソートは、検索画面でも使えます。

類似ドキュメントの折りたたみ(collapse)
======================================

グループごとに検索結果を1件へ折りたたんで表示する collapse 機能の設定です。
何で折りたたむかは、管理画面の [システム] > [全般] の「重複結果の折り畳み」で選びます（ :doc:`../admin/general-guide` を参照）。
``minhash`` は類似(ニアデュプリケート)ドキュメントを ``content_minhash_bits`` フィールドで、 ``host`` は同じホストのドキュメントを折りたたみます。
``query.collapse.inner.hits.name`` は折りたたんだヒットの応答キーの接頭辞(既定値は ``collapsed_docs``)で、複数のドキュメントをまとめたヒットには ``collapsed_docs_count`` と ``collapsed_docs_group`` が付きます。
``query.collapse.inner.hits.size`` は1グループあたりに取得するドキュメント数(``0`` は取得しない)、
``query.collapse.inner.hits.sorts`` はそれらのドキュメント取得時のソート条件、
``query.collapse.max.concurrent.group.results`` はグループ取得時の最大同時リクエスト数を表します。
::

    query.collapse.max.concurrent.group.results=4
    query.collapse.inner.hits.name=collapsed_docs
    query.collapse.inner.hits.size=0
    query.collapse.inner.hits.sorts=

検索プリファレンス
==================

JSON形式のAPI検索時に、OpenSearchへ渡すプリファレンス(検索するシャードを決める値)を指定します。
``_query`` を指定すると、検索クエリのハッシュ値がプリファレンスとして使用され、同一クエリが同じシャードに振り分けられます。
初期値は ``_query`` です。
::

    query.json.default.preference=_query

関連度(ブースト)の設定
======================

検索時の関連度(スコア)計算に使用するブースト値を指定します。
``.lang`` が付く設定は、言語別フィールド(例: ``content_ja``)に対するブースト値です。
::

    query.boost.title=0.5
    query.boost.title.lang=1.0
    query.boost.content=0.05
    query.boost.content.lang=0.1
    query.boost.important_content=-1.0
    query.boost.important_content.lang=-1.0

ファジー検索のブースト値や挙動は以下で指定します。
``query.boost.fuzzy.min.length`` はファジー検索を適用する最小文字数(``-1`` で無効)です。
::

    query.boost.fuzzy.min.length=4
    query.boost.fuzzy.title=0.01
    query.boost.fuzzy.title.fuzziness=AUTO
    query.boost.fuzzy.title.expansions=10
    query.boost.fuzzy.title.prefix_length=0
    query.boost.fuzzy.title.transpositions=true
    query.boost.fuzzy.content=0.005
    query.boost.fuzzy.content.fuzziness=AUTO
    query.boost.fuzzy.content.expansions=10
    query.boost.fuzzy.content.prefix_length=0
    query.boost.fuzzy.content.transpositions=true

クエリタイプの設定
==================

検索時に使用するクエリの種類や、その詳細な挙動を指定します。
``query.default.query_type`` は標準で使用するクエリタイプ、
``query.dismax.tie_breaker`` は dismax クエリの tie breaker 値、
``query.bool.minimum_should_match`` は bool クエリの minimum_should_match 値(空の場合は未指定)です。
::

    query.default.query_type=bool
    query.dismax.tie_breaker=0.1
    query.bool.minimum_should_match=

プレフィックス検索とファジー検索の詳細設定
==========================================

プレフィックスクエリおよびファジークエリの詳細な挙動を指定します。
::

    query.prefix.expansions=50
    query.prefix.slop=0
    query.fuzzy.prefix_length=0
    query.fuzzy.expansions=50
    query.fuzzy.transpositions=true

ファセットの設定
================

ファセット検索のデフォルト動作を指定します。
``query.facet.fields`` はファセット対象のフィールド、
``query.facet.fields.size`` は取得するファセット数の上限、
``query.facet.fields.min_doc_count`` はファセットに表示する最小ドキュメント数、
``query.facet.fields.sort`` はファセットのソート順、
``query.facet.fields.missing`` は値が存在しないドキュメントに割り当てる値です。
::

    query.facet.fields=label
    query.facet.fields.size=100
    query.facet.fields.min_doc_count=1
    query.facet.fields.sort=count.desc
    query.facet.fields.missing=

|Fess| に同梱の検索画面は、 ``query.facet.fields`` の値にかかわらず ``label`` のファセットだけを要求します。
:ref:`search-custom-field-facet-sort-range` を参照してください。

.. _search-result-link-schemes:

検索結果のリンクに使えるスキーム
================================

検索結果のタイトルは、文書の URL へのリンクになります。リンクにしてよい URL のスキーム（ ``http`` など、 ``:`` の前の部分）を ``search.result.link.schemes`` に指定します。
初期値は次のとおりで、15.9 までの同梱の検索画面（テーマ ``bootstrap`` ）が固定で許可していたスキームと同じです。
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

- カンマ区切りで指定し、スキームに ``:`` は付けません（付けても取り除かれます）。各項目の前後の空白は取り除かれ、大文字と小文字は区別されません（ ``HTTP`` は ``http`` と同じです）。同じスキームを重ねて書いても 1 つとして扱われます。
- 値を空にすると、どのスキームも許可されません。検索結果はリンクにならず、 ``/go/`` もスキームを持つ URL の文書には ``404`` を返します。
- スキームを持たない URL（相対 URL）は、 ``/go/`` では常に許可されます。
- この設定は管理画面の「システム」→「全般」にはありません。 ``fess_config.properties`` のキーです。

この設定は次の場所で使われます。

- 同梱の検索画面（テーマ ``standard`` ）は、 ``/api/v2/ui/config`` の ``result_link_schemes`` から一覧を受け取ります（ :doc:`../api/api-uiconfig` を参照）。許可されないスキームの URL を持つ検索結果は、リンクになりません。
- ``/go/`` は、「表示」のパスマッピングを適用した後の URL のスキームを確認します。許可されないスキームの場合は ``404`` を返し、 ``fess.log`` に ``The scheme of the redirect URL is not allowed by search.result.link.schemes`` の警告を出力します。
- 管理画面の「検索」の、タイトルのリンクにも同じ一覧が使われます。
- fess-themes の ``docsearch`` テーマも ``result_link_schemes`` に従います。ほかのテーマには、許可するスキームを自分で固定して持つものがあります。そのようなテーマでは、この設定を変えてもリンクになるかどうかは変わらないため、使っているテーマで確認してください。

パスマッピング（ :doc:`../admin/pathmap-guide` ）の「表示」で URL を独自のスキーム（たとえば ``hammerspoon://...`` ）に書き換える場合は、そのスキームを追加します。
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs,hammerspoon

.. warning::

   ``javascript`` 、 ``data`` 、 ``vbscript`` は指定しないでください。 ``/go/`` は URL がこれらのスキームで始まる文書に ``404`` を返すため、クリックしても実行されません。しかし管理画面の「検索」は、許可されたスキームの URL をそのままリンク先に使うため、指定すると、そのスキームの URL を持つ文書が管理画面にリンクとして表示されます。

検索結果をGSA互換のXML形式で取得する際の設定
============================================

検索結果をGSA互換のXML形式で取得する際に使用します。

GSA互換のXML形式を使用する時のレスポンスに追加するフィールド名を指定。
    ::

        query.gsa.response.fields=UE,U,T,RK,S,LANG

GSA互換のXML形式を使用する時の言語を指定。
    ::

        query.gsa.default.lang=en

GSA互換のXML形式を使用する時のデフォルトのソートを指定。
    ::

        query.gsa.default.sort=

GSA互換のXML形式を使用する時のメタデータのプレフィックスを指定。
    ::

        query.gsa.meta.prefix=MT_

GSA互換のXML形式を使用する時のcharsetフィールドを指定。
    ::

        query.gsa.index.field.charset=charset

GSA互換のXML形式を使用する時のcontent_typeフィールドを指定。
    ::

        query.gsa.index.field.content_type.=content_type

GSA互換のXML形式を使用する時のデフォルトのpreferenceを指定。
    ::

        query.gsa.default.preference=_query
