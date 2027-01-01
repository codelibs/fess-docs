==================================
OCR（画像内の文字認識）の設定
==================================

概要
====

|Fess| は Apache Tika を使ってドキュメントからテキストを抽出します。
Tika の Tesseract OCR パーサーは |Fess| に同梱されており、これを有効にすると、画像やスキャンした PDF に含まれる文字を認識して検索対象にできます。

OCR は次の 2 つの条件がそろったときに実行されます。

- |Fess| のクローラープロセスが動作するホストに ``tesseract`` コマンドがインストールされている
- |Fess| で OCR が有効になっている（すべてのクロール設定に対する ``crawler.document.ocr.enabled``、または 1 つのクロール設定に対する指定。後述）

OCR はデフォルトでは無効です。
``tesseract`` がインストールされていない場合、|Fess| は OCR をスキップします。エラーにはなりません。

OCR の対象
==========

OCR を有効にすると、次のものが対象になります。

- 画像ファイル（PNG、JPEG、TIFF、GIF、BMP、WebP など）
- Tika が処理するドキュメントに埋め込まれた画像（Office ファイルなど）
- テキストレイヤーが空の PDF（スキャンした PDF）

スキャンした PDF の扱い
-----------------------

|Fess| は通常、PDFBox で PDF からテキストを抽出します。
OCR が有効で、PDFBox が PDF からまったくテキストを取得できなかった場合、|Fess| はその PDF を Tika で再抽出します。
このとき Tika がページを画像に変換し、OCR を実行します。

.. note::
   すでにテキストを含む PDF は OCR の対象になりません。
   一部のページだけがスキャン画像の PDF（混在した PDF）は対象外です。

Tesseract のインストール
========================

|Fess| を実行するホストに Tesseract をインストールします。
日本語の文字を認識するには、日本語の学習データ（traineddata）も必要です。

``tesseract`` コマンド（および使用する場合は ImageMagick）は、|Fess| のクローラープロセスの ``PATH`` から見つかる必要があります。``tesseract`` のパスは ``tika.xml`` では設定できなくなりました（|Fess| 15.11 は ``tika.xml`` を読み込みません）。

Debian / Ubuntu::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-jpn

RHEL / Rocky Linux / AlmaLinux（EPEL を有効にしてください）::

    $ sudo dnf install tesseract tesseract-langpack-jpn

インストールされている言語は、次のコマンドで確認できます::

    $ tesseract --list-langs

OCR の有効化
============

``fess_config.properties`` に次のプロパティを設定します。

- ZIP 版: ``app/WEB-INF/classes/fess_config.properties``
- RPM/DEB 版: ``/etc/fess/fess_config.properties``

::

    # OCR を有効にする（デフォルト: false）
    crawler.document.ocr.enabled=true

    # Tesseract の言語（複数の場合は + で連結、デフォルト: eng）
    crawler.document.ocr.language=jpn+eng

    # Tesseract 1 回の実行のタイムアウト（秒、デフォルト: 120）
    crawler.document.ocr.timeout=120

    # OCR を実行する PDF の最大サイズ（バイト、0 は無制限、デフォルト: 0）
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - プロパティ
     - デフォルト
     - 説明
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - ``true`` にすると OCR を有効にします。
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Tesseract の言語です。複数の言語は ``+`` で連結します（例: ``jpn+eng``）。対応する traineddata がインストールされている必要があります。簡体字中国語は ``chi_sim``、繁体字中国語は ``chi_tra`` です。
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Tesseract 1 回の実行（画像 1 枚、または PDF の 1 ページ）のタイムアウトです。単位は秒です。
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - このサイズ（バイト）を超える PDF には OCR を実行しません。``0`` は無制限です。:ref:`ocr-pdf-max-size` を参照してください。

これらの設定は、JVM のシステムプロパティとしても指定できます。
たとえば ``FESS_JAVA_OPTS`` に次のように指定します。Docker 環境で便利です。

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng

.. note::
   設定を変更した後は、|Fess| を再起動してください。

.. _ocr-pdf-max-size:

大きな PDF の OCR をスキップする
--------------------------------

大きな図面や地図をスキャンした PDF は、OCR に時間とメモリがかかります。
``crawler.document.ocr.pdf.max.size`` を指定すると、そのサイズを超える PDF には OCR を実行しません。
たとえば 10MB を超える PDF を対象外にするには、次のように指定します::

    crawler.document.ocr.pdf.max.size=10485760

サイズを超えた PDF も索引に登録され、ファイル名などで検索できます。テキストを持たないスキャン PDF の本文は空になります。
テキストを持つ PDF のテキスト抽出は変わりません。OCR をスキップしたことは ``fess-crawler.log`` に出力されます。

:doc:`インデックスするファイルサイズの上限 <crawler-basic>`\ （デフォルトは 10MB）を超える PDF は、このプロパティに関係なく本文なしで索引に登録され、OCR は実行されません（ ``crawler.ignore.max.content.length.exception=false`` の場合は索引に登録されません）。
10MB を超える PDF に OCR を実行するには、``fess_config.properties`` で上限を引き上げます。たとえば PDF の上限を 50MB にするには、次のように指定します::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- 判定に使うのはファイルサイズだけで、ページ数は考慮しません。上限を超える複数ページのスキャン PDF も OCR の対象外になります。上限以下の PDF は、ページの寸法が大きくても OCR の対象です。
- クロール設定で ``config.tika.tesseract.config`` を指定している場合にも適用されます。
- メール（EML）に添付された PDF にも適用されます。ZIP ファイル内の PDF、画像ファイル、ドキュメントに埋め込まれた画像には適用されません。

Docker で使う場合
=================

Docker 環境で OCR を使うには、|Fess| のイメージに Tesseract を追加します。
`docker-fess <https://github.com/codelibs/docker-fess>`__ の ``compose/tesseract/Dockerfile`` を使って、Tesseract を追加したイメージをビルドします。

``compose/tesseract/Dockerfile`` の例::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

インストールする言語は、ビルド引数 ``TESSERACT_LANGS`` に traineddata の名前を空白区切りで指定します（既定は ``eng jpn``）。例えば簡体字中国語を読み取る場合は、 ``TESSERACT_LANGS`` を ``eng chi_sim`` 、 ``crawler.document.ocr.language`` を ``eng+chi_sim`` にします。

``compose/compose.yaml`` では、``image:`` の行を次の ``build:`` の指定に置き換え、``FESS_JAVA_OPTS`` の行を有効にします。

::

    services:
      fess01:
        # image: ghcr.io/codelibs/fess:15.11.0
        build:
          context: ./tesseract
          args:
            TESSERACT_LANGS: "${TESSERACT_LANGS:-eng jpn}"
        container_name: fess01
        environment:
          - "SEARCH_ENGINE_HTTP_URL=http://search01:9200"
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng"

変更後は、イメージを再ビルドしてコンテナーを起動します::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   ``-noble`` など、Alpine 以外のベースイメージを使う場合は、``apk`` の代わりにそのディストリビューションのパッケージマネージャーで Tesseract を追加してください。
   Amazon Linux 2023 の標準リポジトリには ``tesseract`` パッケージがないため、OCR を使う場合は Alpine か ``-noble`` のイメージを使ってください。

詳細は :doc:`../install/install-docker` を参照してください。

クロール設定ごとの設定
======================

クロール設定の「設定パラメーター」に ``config.tika.tesseract.config`` を指定すると、そのクロール設定に限って OCR の設定を上書きできます。

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties`` はクラスパス上のリソース名です。ファイルシステムのパスではありません。
ファイルは、クローラーのクラスパスに含まれる |Fess| の設定ディレクトリに置きます。

- ZIP 版: ``app/WEB-INF/classes/``
- RPM/DEB 版: ``/etc/fess/``

``tesseract.properties`` には、Tika の ``TesseractOCRConfig`` のプロパティを記述します。
確実に反映されるのは ``language`` や ``timeoutMillis`` などの単純なキーです。

::

    language=jpn
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` の単位はミリ秒です（グローバル設定の ``crawler.document.ocr.timeout`` は秒単位です）。
Tika 3 の ``timeoutSeconds`` キーは、|Fess| が ``timeoutMillis``\ （値を 1000 倍）に変換し、``fess-crawler.log`` に警告を出力します。
``TesseractOCRConfig`` に設定できないキーは、同じログに警告を出力したうえで無視されます。
``tesseractPath``、``tessdataPath``、``imageMagickPath`` は、このファイルでは効果がありません。

このファイルはグローバル設定とマージされません。ファイルに書かなかったプロパティは、``crawler.document.ocr.*`` の値ではなく Tika のデフォルト値になります。``language`` のデフォルトは ``eng``、``timeoutMillis`` のデフォルトは ``120000``、``preserveInterwordSpacing`` のデフォルトは ``false`` です。
このファイルを指定するときは、必ず ``language`` を書いてください。
日本語、中国語、韓国語を認識する場合は、``preserveInterwordSpacing=true`` も書いてください。グローバル設定では |Fess| がこれを ``true`` にしています。書かないと Tesseract が文字と文字の間に空白を入れ（例: ``請 求 書``）、``請求書`` で検索してもヒットしません。

``config.tika.tesseract.config`` を指定すると、そのクロール設定の OCR の実行有無も切り替わります。

- ``crawler.document.ocr.enabled`` が ``false`` でも、そのクロール設定では OCR が実行されます。画像、ドキュメントに埋め込まれた画像、スキャンした PDF が対象です。``tesseract`` コマンドは必要です。
- ``crawler.document.ocr.enabled`` が ``true`` でも、そのクロール設定で OCR を実行しない場合は、ファイルに ``skipOcr=true`` を書きます。

運用上の注意
============

- OCR は CPU に高い負荷をかけ、クロールの処理時間が大幅に長くなります。クローラーのスレッド数を減らす、OCR が必要なクロール設定だけで有効にするなど、負荷を考慮してください。
- Web クロール設定では、新規作成時のデフォルトで画像の URL（jpg、png、gif など）がクロール対象から除外されます。Web サイトの画像をクロールするには、「クロール対象から除外するURL」からこれらを削除してください。ファイルクロールでは、画像もクロール対象になります。
- クローラーの取得サイズの上限も適用されます。ファイルの種類ごとのインデックスサイズの上限（デフォルトは 10MB）については :doc:`crawler-basic` を参照してください。
- OCR の精度は、スキャンした画像の品質に左右されます。手書きの文字は、一般に認識されにくくなります。
- 文字の少ないページが上下逆になっていると、Tesseract が向きを判定できないことがあります。ページは正しい向きでスキャンしてください。
- OCR を有効にする前に索引に登録済みのファイルには、そのままでは OCR が適用されません。差分クロール（:doc:`../admin/general-guide` の「最終更新日時の確認」）が有効な場合、ファイルの更新日時が変わっていなければ再クロールでも取得し直されないためです。既存のファイルに OCR を適用するには、「最終更新日時の確認」を一時的に無効にしてクロールするか、対象のドキュメントを索引から削除してからクロールし直してください。

アップグレード時の注意
======================

15.8 以前の同梱の ``tika.xml`` は ``org.apache.tika.parser.ocr.TesseractOCRParser`` を除外していたため、``crawler.document.ocr.enabled=true`` を指定しても OCR は無効のままでした。
15.9 の ``tika.xml`` は、このパーサーを除外していません。
15.11 は XML 形式の設定ファイルを持たない Apache Tika 4 を使用します。|Fess| は ``tika.xml`` を同梱せず、読み込みもしません。OCR は ``crawler.document.ocr.enabled`` で有効になります。クロール設定の Tesseract プロパティファイルで ``skipOcr=true`` を指定した場合、``tesseract`` コマンドがない場合、OCR の設定が不正な場合も、OCR は無効のままです。

以前のバージョンから残った ``tika.xml`` や、クロール設定のプロパティファイルについては、:ref:`upgrade-1510-tika` を参照してください。

動作確認
========

1. スキャンした画像（文字を含む画像）を置いたフォルダーを、ファイルクロールの対象にします。
2. クロールを実行します。
3. 画像に含まれる単語で検索し、その画像が検索結果に表示されることを確認します。

検索結果に表示されない場合は、次の点を確認してください。

- ``tesseract --list-langs`` で、使用する言語が表示される
- ``crawler.document.ocr.enabled`` が ``true`` になっている
- クロール時の ``fess-crawler.log`` に ``OCR is enabled`` が出力されている（``Tesseract OCR is not available`` の警告が出る場合は、|Fess| から Tesseract を利用できていません）
