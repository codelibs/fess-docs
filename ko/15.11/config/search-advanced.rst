==============
검색 관련 설정
==============

다음 설명의 설정은 fess_config.properties 에서 지정합니다.
변경 후에는 |Fess| 의 재시작이 필요합니다.

퍼지 검색
=========

4자 이상은 퍼지 검색이 적용되어 1자 차이도 히트합니다.
이 설정을 비활성화하려면 ``-1`` 을 지정합니다.
::

    query.boost.fuzzy.min.length=-1

기본값은 ``4`` 입니다. 퍼지 검색의 상세 설정에 대해서는 뒤에서 설명하는 "관련도(부스트) 설정"을 참조하십시오.

검색 시 타임아웃 값
===================

검색 시 타임아웃 값을 밀리초 단위로 지정할 수 있습니다.
기본값은 10초(10000밀리초)입니다.
::

    query.timeout=10000

검색 시 최대 문자 수
====================

검색 쿼리의 최대 문자 수를 지정할 수 있습니다.
이 값을 초과하는 길이의 검색 쿼리는 허용되지 않습니다.
기본값은 1000자입니다.
::

    query.max.length=1000

검색 시 타임아웃 로그 출력
==========================

쿼리 타임아웃이나 샤드 실패로 인해 결과가 불완전해진 검색을 로그에 출력할지 여부를 설정합니다.
활성화된 경우 다음과 같은 때에 WARN 레벨의 로그를 출력합니다.

- ``[SEARCH TIMEOUT]`` : 검색 시 타임아웃 값 ``query.timeout`` 을 초과하여 검색 엔진이 결과 수집을 중단한 경우
- ``[SEARCH SHARD FAILURE]`` : 하나 이상의 샤드에서 검색이 실패한 경우

둘 다 발생한 경우에는 두 로그를 모두 출력합니다.
각 로그에는 ``exec_time`` (밀리초), 요청 및 전체 응답이 포함됩니다.
샤드 실패 원인은 해당 응답의 ``_shards.failures`` 에 기록됩니다. 검색 엔진 자체는 이 원인을 DEBUG 레벨로만 로그에 출력합니다.
기본값은 ``true`` (활성화)입니다.
::

    query.timeout.logging=true

히트 건수 표시
==============

정확하게 집계하는 히트 건수의 상한을 지정합니다.
기본값에서는 10,000건 이상 히트하는 경우 다음과 같은 표시가 됩니다.

``xxxxx의 검색 결과 약 10,000건 이상 1 - 10건째 (4.94초)``

10,000건을 초과하는 정확한 히트 건수 표시가 필요한 경우에 더 큰 값을 지정합니다.
::

    query.track.total.hits=10000

.. note::
   큰 값을 설정하면 검색 성능에 영향을 줄 수 있습니다. 사용 상황에 맞게 적절한 값을 설정하십시오.

검색 결과의 최대 오프셋
=======================

검색 결과로 가져올 수 있는 오프셋(검색 시작 위치)의 상한을 지정합니다.
이 값을 초과하는 오프셋이 지정된 경우 검색 오류가 발생합니다.
페이징에서 깊은 페이지까지 이동하는 경우의 상한값으로 동작합니다.
기본값은 100000입니다.
::

    query.max.search.result.offset=100000

OR 검색에 의한 재검색 임계값
============================

일반 검색에서의 히트 건수가 여기서 지정한 값 이하인 경우 검색 연산자를 OR 로 전환하여 재검색을 실행합니다.
이를 통해 AND 검색에서 히트 건수가 적은 경우에도 결과를 보완할 수 있습니다.
기본값은 ``-1`` 로, 이 기능은 비활성화됩니다.
::

    query.orsearch.min.hit.count=-1

위치 정보 검색 시 필드명
========================

위치 정보 검색 시 대상으로 하는 필드명을 지정합니다.
여러 필드를 지정하는 경우 쉼표로 구분하여 지정합니다.
기본값은 ``location`` 입니다.
::

    query.geo.fields=location

위치 정보 검색의 사용 방법에 대해서는 :doc:`search-geosearch` 을 참조하십시오.

요청 파라미터의 언어 지정
=========================

요청 파라미터로 언어를 지정하는 경우의 파라미터명을 지정합니다.
예를 들어 요청 파라미터로 ``browser_lang=en`` 과 같이 URL 로 전달하면 화면의 표시 언어가 영어로 전환됩니다.
::

    query.browser.lang.parameter.name=browser_lang

검색 대상 기본 언어
===================

검색 시 대상으로 하는 기본 언어를 쉼표로 구분하여 지정합니다.
값이 설정되어 있는 경우 요청 파라미터나 브라우저의 언어보다 우선하여 사용됩니다.
기본값은 비어 있음(미지정)으로, 요청 파라미터 또는 브라우저의 언어가 사용됩니다.
브라우저의 언어는 일반 설정의 "브라우저 로케일 사용"이 활성화된 경우(기본값)에 사용됩니다.
::

    query.default.languages=

언어 코드 매핑
=================

검색 시 사용하는 언어 코드의 정규화 매핑을 지정합니다.
브라우저나 요청에서 전달된 언어 코드를 |Fess| 가 내부적으로 사용하는 언어 코드로 변환합니다.
일반적으로 변경할 필요는 없습니다. 기본값에는 주요 언어의 매핑이 정의되어 있습니다.
::

    query.language.mapping=\
    ar=ar\n\
    bg=bg\n\
    ...

전방 일치 검색 지정
===================

검색어 끝에 ``*`` 를 붙인 경우(예: ``검색*``), 해당 어구를 전방 일치 쿼리로 검색합니다.
기본값은 ``true`` (활성화)입니다. ``false`` 를 지정하면 ``*`` 를 끝에 가진 어구도 그대로 검색합니다.
::

    query.replace.term.with.prefix.query=true

하이라이트 문자열
=================

여기서 지정한 문자열로 문장을 구분하여 자연스러운 형태의 하이라이트 표시를 구현합니다.
지정하는 문자열은 u를 시작 구분 문자로 하는 Unicode 문자로 합니다.
::

    query.highlight.terminal.chars=u0021u002Cu002Eu003Fu0589u061Fu06D4u0700u0701u0702u0964u104Au104Bu1362u1367u1368u166Eu1803u1809u203Cu203Du2047u2048u2049u3002uFE52uFE57uFF01uFF0EuFF1FuFF61

기본값은 다음과 같이 설정되어 있습니다(디코딩한 것입니다).

``! , . ? ։ ؟ ۔ ܀ ܁ ܂ । ၊ ။ ። ፧ ፨ ᙮ ᠃ ᠉ ‼ ‽ ⁇ ⁈ ⁉ 。 ﹒ ﹗ ！ ． ？ ｡``

하이라이트 프래그먼트
=====================

OpenSearch 에서 가져오는 하이라이트 프래그먼트의 문자 수나 프래그먼트 수를 지정합니다.
::

    query.highlight.fragment.size=60
    query.highlight.number.of.fragments=2

하이라이트 생성 방법
====================

OpenSearch 의 하이라이트 생성 방법을 지정합니다.
::

    query.highlight.type=fvh

하이라이트 대상 태그
====================

하이라이트 대상의 시작 및 종료 태그를 지정합니다.
::

    query.highlight.tag.pre=<strong>
    query.highlight.tag.post=</strong>

OpenSearch 하이라이터에 전달할 값
=================================

OpenSearch 하이라이터에 전달할 값을 지정합니다.
::

    query.highlight.boundary.chars=u0009u000Au0013u0020
    query.highlight.boundary.max.scan=20
    query.highlight.boundary.scanner=chars
    query.highlight.encoder=default

고급 하이라이트 설정
====================

하이라이트의 세부 동작을 제어하기 위한 설정입니다.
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

응답에 추가할 필드명
========================

일반 검색 또는 API 검색 시 응답에 추가할 필드명을 지정합니다.
각각 일반 검색, API(JSON/GSA) 검색, 스크롤 검색, 캐시 표시 시의 응답에 대응합니다.
::

    query.additional.response.fields=
    query.additional.api.response.fields=
    query.additional.scroll.response.fields=
    query.additional.cache.response.fields=

.. note::

   ``query.additional.api.response.fields`` 는 검색 API( ``/api/v2/search`` )의 응답에 출력해도 되는
   필드 목록에 추가할 뿐이며, 이것만으로는 필드가 응답에 나타나지 않습니다.
   검색 API는 ``query.additional.response.fields`` 를 포함하여 일반 검색과 같은 필드를 검색 엔진에서
   가져온 뒤, 그중 이 목록에 있는 필드만 반환합니다.
   사용자 정의 필드를 검색 API의 응답에 포함하려면 두 설정에 같은 필드명을 지정하십시오.

   ::

       query.additional.response.fields=category
       query.additional.api.response.fields=category

스크롤 검색의 응답 필드에 대한 자세한 내용은 :doc:`search-scroll` 를 참조하십시오.

필드명 추가
==============

검색 필드명이나 패싯 필드명, 정렬 대상 필드명 등을 추가할 때 지정합니다.
::

    query.additional.default.fields=
    query.additional.search.fields=
    query.additional.facet.fields=
    query.additional.sort.fields=
    query.additional.highlighted.fields=
    query.additional.analyzed.fields=
    query.additional.not.analyzed.fields=

각 설정의 의미는 다음과 같습니다.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 설정
     - 설명
   * - ``query.additional.default.fields``
     - 필드 지정이 없는 쿼리에서 검색 대상으로 하는 기본 필드에 추가합니다.
   * - ``query.additional.search.fields``
     - 필드를 지정하여 검색할 수 있는 필드에 추가합니다.
   * - ``query.additional.facet.fields``
     - 패싯으로 이용할 수 있는 필드에 추가합니다.
   * - ``query.additional.sort.fields``
     - 정렬 대상으로 이용할 수 있는 필드에 추가합니다.
   * - ``query.additional.highlighted.fields``
     - 하이라이트 대상으로 하는 필드에 추가합니다.
   * - ``query.additional.analyzed.fields``
     - Analyzer 에 의한 분석 대상으로 취급하는 필드에 추가합니다.
   * - ``query.additional.not.analyzed.fields``
     - Analyzer 에 의한 분석을 수행하지 않는 필드에 추가합니다.

.. _search-custom-field-facet-sort-range:

사용자 정의 필드를 패싯, 정렬, 범위 검색에 사용하기
---------------------------------------------------

데이터 스토어 스크립트나 크롤링 설정에서 추가한 ``category`` 나 ``price`` 같은 필드는 인덱스 매핑에
정의가 없습니다. OpenSearch 는 그 필드에 대해 처음 인덱싱하는 값으로부터 정의를 만듭니다.

- 문자열은 ``text`` 필드가 되며, ``<field>.keyword`` 라는 ``keyword`` 서브 필드를 가집니다
  (256자보다 긴 문자열은 서브 필드에 저장되지 않습니다).
- 숫자는 숫자형 필드가 됩니다. 정수는 ``long`` 유형, 소수는 ``float`` 유형입니다. JavaScript
  엔진은 모든 숫자를 부동소수점 값으로 넘기므로 ``parseInt`` 로 변환한 값도 ``float`` 유형이
  됩니다.

용도마다 알맞은 필드를 사용해야 합니다.

.. list-table::
   :header-rows: 1
   :widths: 15 45 40

   * - 용도
     - 사용할 필드
     - 설정
   * - 패싯
     - ``<field>.keyword``. ``text`` 필드 자체에 대한 패싯은 ``400`` 으로 실패합니다.
     - ``query.additional.facet.fields``
   * - 정렬
     - 숫자형(또는 날짜형) 필드. 정렬 값은 ``<field>.asc`` 또는 ``<field>.desc`` 이므로,
       ``<field>.keyword`` 처럼 점을 포함하는 필드명으로는 정렬할 수 없으며, ``text`` 필드에
       대한 정렬은 ``400`` 으로 실패합니다.
     - ``query.additional.sort.fields``
   * - 범위 검색
     - 숫자형(또는 날짜형) 필드. 문자열 필드에서는 범위의 경계가 텍스트로 비교되어
       ``price:[1000 TO 5000]`` 이 오류 없이 ``120000`` 에도 일치합니다.
     - ``query.additional.search.fields``. 여기에 나열되지 않은 필드는 범위 검색 자체가
       수행되지 않습니다.

CSV, JSON, 데이터베이스에서 읽은 값은 스크립트가 변환하지 않는 한 문자열이므로, 정렬이나 범위
검색에 사용할 값은 변환하십시오. 15.9 에서 만든 데이터 스토어 설정의 기본값인 JavaScript 엔진
( ``script_type=javascript`` )에서는 다음과 같습니다::

    url="https://example.com/product/" + id
    title=name
    content=description
    category=category
    price=parseInt(price, 10)

숫자 필드는 그 필드를 가진 첫 번째 문서를 인덱싱하기 전에 인덱스 매핑에 정의하십시오. 그렇지 않으면
만들어지는 ``float`` 유형은 유효 자릿수가 7자리 정도이며, 16,777,216 보다 큰 정수는 가까운 값으로
반올림될 수 있습니다. 예를 들어 ``price`` 가 ``20000001`` 인 문서가 ``price:[20000000 TO 20000000]`` 에
일치하고, 정렬에서도 둘을 구별하지 못합니다. 정수에는 ``long`` 유형, 소수에는 ``double`` 유형을
사용합니다.

1. ``fess.update`` 별칭을 통해 현재 문서 인덱스에 필드를 추가합니다.

   ::

       $ curl -X PUT http://localhost:9200/fess.update/_mapping -H 'Content-Type: application/json' \
           -d '{"properties":{"price":{"type":"long"}}}'

2. 같은 정의를 설치 위치의 ``app/WEB-INF/classes/fess_indices/fess/doc.json`` 의 ``properties`` 에도
   추가합니다. 그러면 |Fess| 가 나중에 만드는 문서 인덱스(빈 클러스터로 처음 시작할 때, 그리고
   :doc:`../admin/maintenance-guide` 의 재인덱싱)에도 정의가 들어갑니다. 업그레이드하면
   ``doc.json`` 이 새 버전의 파일로 바뀌므로 업그레이드 후에 다시 추가하십시오.

   ::

       "properties": {
         "price": {
           "type": "long"
         },
         "anchor": {
           "type": "keyword"
         },
         ...

그런 다음 ``fess_config.properties`` 에 필드를 나열하고 |Fess| 를 재시작합니다::

    query.additional.search.fields=price
    query.additional.facet.fields=category.keyword
    query.additional.sort.fields=price

이제 검색 API 에서 이 필드들을 사용할 수 있습니다::

    $ curl -G http://localhost:8080/api/v2/search --data-urlencode 'q=price:[1000 TO 5000]' \
        --data-urlencode 'facet.field=category.keyword' --data-urlencode 'sort=price.desc'

.. note::

   필드의 유형은 그 필드를 가진 첫 번째 문서가 인덱싱될 때 고정되며, 나중에 매핑 API 로 바꿀 수
   없습니다. 이미 문자열이나 ``float`` 유형으로 인덱싱된 필드의 유형을 바꾸려면 위의 2단계처럼
   ``doc.json`` 에 정의를 추가한 다음, :doc:`../admin/maintenance-guide` 에서 "에일리어스 갱신"을
   활성화하고 재인덱싱을 실행합니다. ``doc.json`` 으로 만든 새 인덱스에 문서가 복사됩니다.

.. note::

   |Fess| 에 번들된 검색 화면(테마 ``standard`` )은 ``label`` 패싯(과
   ``query.facet.queries`` 의 패싯 쿼리)만 표시하며, 정렬 메뉴에는 표준 필드만 있습니다.
   다른 필드의 패싯은 API 또는 직접 만든 테마에서 사용할 수 있습니다. 범위 검색과, 검색창에
   ``sort:price.desc`` 처럼 입력한 정렬은 검색 화면에서도 동작합니다.

유사 문서 접기(collapse)
================================

그룹별로 검색 결과를 1건으로 접어서 표시하는 collapse 기능의 설정입니다.
무엇을 기준으로 접을지는 관리 화면의 [시스템] > [일반]에서 "중복 결과 접기"로 선택합니다(:doc:`../admin/general-guide` 참조).
``minhash`` 는 유사(니어 중복) 문서를 ``content_minhash_bits`` 필드로, ``host`` 는 같은 호스트의 문서를 접습니다.
``query.collapse.inner.hits.name`` 은 접힌 검색 결과 항목의 응답 키 접두사(기본값은 ``collapsed_docs`` )이며, 여러 문서를 묶은 항목에는 ``collapsed_docs_count`` 와 ``collapsed_docs_group`` 이 붙습니다.
``query.collapse.inner.hits.size`` 는 1그룹당 가져오는 문서 수( ``0`` 은 가져오지 않음),
``query.collapse.inner.hits.sorts`` 는 해당 문서를 가져올 때의 정렬 조건,
``query.collapse.max.concurrent.group.results`` 는 그룹을 가져올 때의 최대 동시 요청 수를 나타냅니다.
::

    query.collapse.max.concurrent.group.results=4
    query.collapse.inner.hits.name=collapsed_docs
    query.collapse.inner.hits.size=0
    query.collapse.inner.hits.sorts=

검색 프리퍼런스
===============

JSON 형식의 API 검색 시 OpenSearch 에 전달하는 프리퍼런스(검색할 샤드를 결정하는 값)를 지정합니다.
``_query`` 를 지정하면 검색 쿼리의 해시값이 프리퍼런스로 사용되어 동일한 쿼리가 같은 샤드로 배분됩니다.
기본값은 ``_query`` 입니다.
::

    query.json.default.preference=_query

관련도(부스트) 설정
===================

검색 시 관련도(스코어) 계산에 사용하는 부스트 값을 지정합니다.
``.lang`` 이 붙는 설정은 언어별 필드(예: ``content_ja``)에 대한 부스트 값입니다.
::

    query.boost.title=0.5
    query.boost.title.lang=1.0
    query.boost.content=0.05
    query.boost.content.lang=0.1
    query.boost.important_content=-1.0
    query.boost.important_content.lang=-1.0

퍼지 검색의 부스트 값과 동작은 다음에서 지정합니다.
``query.boost.fuzzy.min.length`` 는 퍼지 검색을 적용하는 최소 문자 수( ``-1`` 로 비활성화)입니다.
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

쿼리 타입 설정
==============

검색 시 사용하는 쿼리의 종류와 그 세부 동작을 지정합니다.
``query.default.query_type`` 은 기본으로 사용하는 쿼리 타입,
``query.dismax.tie_breaker`` 는 dismax 쿼리의 tie breaker 값,
``query.bool.minimum_should_match`` 는 bool 쿼리의 minimum_should_match 값(비어 있는 경우 미지정)입니다.
::

    query.default.query_type=bool
    query.dismax.tie_breaker=0.1
    query.bool.minimum_should_match=

프리픽스 검색 및 퍼지 검색 상세 설정
====================================

프리픽스 쿼리 및 퍼지 쿼리의 세부 동작을 지정합니다.
::

    query.prefix.expansions=50
    query.prefix.slop=0
    query.fuzzy.prefix_length=0
    query.fuzzy.expansions=50
    query.fuzzy.transpositions=true

패싯 설정
============

패싯 검색의 기본 동작을 지정합니다.
``query.facet.fields`` 는 패싯 대상 필드,
``query.facet.fields.size`` 는 가져오는 패싯 수의 상한,
``query.facet.fields.min_doc_count`` 는 패싯에 표시하는 최소 문서 수,
``query.facet.fields.sort`` 는 패싯의 정렬 순서,
``query.facet.fields.missing`` 은 값이 존재하지 않는 문서에 할당하는 값입니다.
::

    query.facet.fields=label
    query.facet.fields.size=100
    query.facet.fields.min_doc_count=1
    query.facet.fields.sort=count.desc
    query.facet.fields.missing=

|Fess| 에 번들된 검색 화면은 ``query.facet.fields`` 의 값과 관계없이 ``label`` 패싯만 요청합니다.
:ref:`search-custom-field-facet-sort-range` 를 참조하십시오.

.. _search-result-link-schemes:

검색 결과가 링크할 수 있는 URL 스킴
===================================

검색 결과의 제목은 문서의 URL로 링크됩니다. ``search.result.link.schemes`` 는 검색 결과가 링크할 수 있는 URL 스킴(``http`` 와 같이 ``:`` 앞의 부분)을 나열합니다.
기본값은 아래 목록이며, 15.9까지 번들된 검색 화면(``bootstrap`` 테마)이 고정 목록으로 허용하던 스킴과 같습니다.
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

- 스킴은 ``:`` 없이 쉼표로 구분하여 지정합니다(``:`` 를 적으면 제거됩니다). 각 항목 앞뒤의 공백은 제거되고 대소문자는 구분하지 않습니다(``HTTP`` 는 ``http`` 와 같습니다). 같은 스킴을 두 번 적어도 한 번으로 취급합니다.
- 값이 비어 있으면 어떤 스킴도 허용하지 않습니다. 검색 결과는 어느 것도 링크가 되지 않으며, 스킴이 있는 URL의 문서에 대해 ``/go/`` 는 ``404`` 를 반환합니다.
- 스킴이 없는 URL(상대 URL)은 ``/go/`` 에서 항상 허용됩니다.
- 이 설정은 관리 화면의 "시스템 > 일반"에 없습니다. ``fess_config.properties`` 의 키입니다.

이 목록은 다음 위치에서 사용됩니다.

- 번들된 검색 화면(``standard`` 테마)은 목록을 ``/api/v2/ui/config`` 의 ``result_link_schemes`` 로 받습니다( :doc:`../api/api-uiconfig` 참조). URL의 스킴이 허용되지 않는 검색 결과는 링크가 되지 않습니다.
- ``/go/`` 는 "표시" 경로 매핑을 적용한 후의 URL 스킴을 확인합니다. 허용되지 않는 스킴에는 ``404`` 를 반환하고 ``fess.log`` 에 경고 ``The scheme of the redirect URL is not allowed by search.result.link.schemes`` 를 기록합니다.
- 관리 화면 "검색"(검색 목록)의 제목 링크도 같은 목록을 사용합니다.
- fess-themes의 ``docsearch`` 테마도 ``result_link_schemes`` 를 따릅니다. 일부 다른 테마는 자체 고정 스킴 목록을 유지합니다. 그러한 테마에서는 이 설정을 바꿔도 결과가 링크가 되는지 여부가 바뀌지 않으므로, 사용하는 테마에서 확인하십시오.

"표시" 경로 매핑(:doc:`../admin/pathmap-guide` )이 URL을 독자적인 스킴(예: ``hammerspoon://...`` )으로 바꾸는 경우에는 그 스킴을 추가하십시오.
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs,hammerspoon

.. warning::

   ``javascript``, ``data``, ``vbscript`` 는 나열하지 마십시오. 이러한 스킴으로 시작하는 URL의 문서에 대해 ``/go/`` 는 ``404`` 를 반환하므로 클릭해도 실행되지 않습니다. 다만 관리 화면의 "검색"은 허용된 스킴을 가진 문서의 URL을 링크 대상으로 그대로 사용하므로, 이들 중 하나를 나열하면 그 스킴의 URL을 가진 문서가 그곳에 링크로 표시됩니다.

검색 결과를 GSA 호환 XML 형식으로 가져올 때의 설정
==================================================

검색 결과를 GSA 호환 XML 형식으로 가져올 때 사용합니다.

GSA 호환 XML 형식을 사용할 때 응답에 추가할 필드명을 지정합니다.
    ::

        query.gsa.response.fields=UE,U,T,RK,S,LANG

GSA 호환 XML 형식을 사용할 때의 언어를 지정합니다.
    ::

        query.gsa.default.lang=en

GSA 호환 XML 형식을 사용할 때 기본 정렬을 지정합니다.
    ::

        query.gsa.default.sort=

GSA 호환 XML 형식을 사용할 때 메타데이터 접두사를 지정합니다.
    ::

        query.gsa.meta.prefix=MT_

GSA 호환 XML 형식을 사용할 때 charset 필드를 지정합니다.
    ::

        query.gsa.index.field.charset=charset

GSA 호환 XML 형식을 사용할 때 content_type 필드를 지정합니다.
    ::

        query.gsa.index.field.content_type.=content_type

GSA 호환 XML 형식을 사용할 때 기본 preference를 지정합니다.
    ::

        query.gsa.default.preference=_query
