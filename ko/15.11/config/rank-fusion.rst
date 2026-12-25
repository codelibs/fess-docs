================================================
하이브리드 검색과 Rank Fusion(시맨틱 + 키워드)
================================================

개요
====

|Fess|\ 의 **하이브리드 검색**\ 은 기존 키워드 검색(BM25)과 **시맨틱(벡터) 검색**\ 을 결합하고, 두 결과 집합을 **Rank Fusion**\ 으로 병합하여 더 정확하고 관련성 높은 랭킹을 제공합니다. Rank Fusion은 여러 검색기의 결과를 하나의 최적화된 랭킹으로 통합합니다.

|Fess| 15.8\ 부터 시맨틱 검색(콘텐츠 청킹 + 벡터 검색)이 코어 기능으로 제공됩니다. 15.11에서는 ``rank.fusion.mode`` 가
``keyword`` (기본값)가 아니면 시맨틱 검색기가 자동으로 Rank Fusion에 등록됩니다
(:ref:`rank-fusion-mode` 참조). 설정 방법은 :doc:`search-semantic` 을 참조하십시오.

|Fess|\ 의 Rank Fusion 기능은 여러 검색 결과를 통합하여
보다 정확한 검색 결과를 제공합니다.

Rank Fusion이란
================

Rank Fusion은 여러 검색 알고리즘이나 스코어링 방법(예: 키워드/BM25 검색과 시맨틱/벡터 검색)의 결과를
결합하여 단일 최적화된 랭킹을 생성하는 기술입니다.

주요 장점:

- 서로 다른 알고리즘의 장점을 결합
- 검색 정확도 향상
- 다양한 검색 결과 제공

지원 알고리즘
==============

|Fess|\ 에서는 RRF (Reciprocal Rank Fusion) 알고리즘을 지원합니다.

RRF (Reciprocal Rank Fusion)
----------------------------

RRF는 각 검색 결과에서 문서의 순위 역수를 합산하여 스코어를 계산합니다.
여러 검색기(searcher)에서 가져온 문서는 각각의 스코어가 더해집니다.

계산식::

    score(d) = Σ 1 / (k + rank(d))

- ``k``: 순위의 영향도를 조정하는 상수 파라미터 (기본값: 20)
- ``rank(d)``: 각 검색 결과에서 문서 d의 순위 (0부터 시작)
- ``Σ``: 문서 d가 등장한 모든 검색기에 걸친 합계

.. note::

   |Fess| 측에서 융합하는 경우( ``rank.fusion.mode=legacy`` 또는 검색 엔진이 융합할 수 없는 검색), 융합 알고리즘은 RRF로 고정되어 있으며 검색기별 가중치도
   지원하지 않습니다. 각 검색기의 기여도는 동일한 가중치로 합산되며, 랭킹 경향을 조정할 수 있는
   것은 ``rank.fusion.rank_constant`` 뿐입니다. 검색 엔진 측에서 융합하는 경우에는 다른 결합
   방식이나 검색기별 가중치를 지정할 수 있습니다(:ref:`rank-fusion-engine` 참조).

.. _rank-fusion-mode:

검색 모드(rank.fusion.mode)
===========================

``fess_config.properties`` 의 ``rank.fusion.mode`` 로 문서 검색이 키워드 검색과 벡터 검색을 어떻게 결합할지
선택합니다. 변경 사항을 반영하려면 |Fess|\ 를 재시작해야 합니다. Docker에서는
``-Dfess.config.rank.fusion.mode=hybrid`` 를 ``FESS_JAVA_OPTS`` 에 추가합니다.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 값
     - 동작
   * - ``keyword``
     - 기본값. 시맨틱 검색기는 참여하지 않으므로, |Fess|\ 에 포함된 검색기만 있으면 키워드 검색만 수행합니다. 플러그인이 추가한 검색기는 이전과 같이 |Fess|\ 가 융합합니다.
   * - ``hybrid``
     - 하이브리드 검색의 권장값입니다. 검색 엔진이 검색기들을 하나의 요청으로 융합합니다(:ref:`rank-fusion-engine` 참조). 융합할 수 없는 검색은 |Fess|\ 가 융합합니다.
   * - ``legacy``
     - 지원 중단 예정(deprecated)입니다. |Fess|\ 가 모든 검색기를 실행하고 결과를 직접 융합합니다.
   * - ``fusion``
     - Experimental(실험적)입니다. ``hybrid`` 와 같지만 검색 파이프라인 대신 OpenSearch 3.10 이상의 ``fusion`` 블록으로 융합합니다(:ref:`rank-fusion-mode-fusion` 참조).

빈 값은 ``keyword`` 입니다. 알 수 없는 값도 ``keyword`` 로 처리하며, 시작 시 ERROR 로그를 출력합니다.

15.10 이전의 ``content_chunker.search.enabled`` 와 ``rank.fusion.engine.enabled`` 는 제거되었으며
무시됩니다. 업그레이드하는 경우 :ref:`upgrade-1511-rank-fusion-mode` 를 참조하십시오.
``rank.fusion.searchers`` 에 지정하는 ``legacy`` 는 ``rank.fusion.mode=legacy`` 와 관계가 없으며, 키워드
검색 전용 검색기를 가리킵니다. 이는 ``rank.fusion.mode=keyword`` 로 대체합니다.

설정
====

fess_config.properties
----------------------

기본 설정::

    # 윈도우 사이즈 (융합 대상 결과 수)
    # 주의: paging.search.page.max.size × 2 이상이어야 합니다.
    # 설정값이 이 최소값보다 작으면 최소값이 자동으로 사용됩니다.
    rank.fusion.window_size=200

    # RRF의 rank_constant (k 파라미터)
    rank.fusion.rank_constant=20

    # 병렬 처리 스레드 수 (0 이하인 경우 availableProcessors × 3 ÷ 2 + 1 이 사용됩니다)
    rank.fusion.threads=-1

    # 스코어 필드명 (융합 후 스코어를 저장하는 필드)
    rank.fusion.score_field=rf_score

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``rank.fusion.window_size``
     - ``200``
     - 융합 대상으로 각 검색기에서 가져오는 결과의 최대 건수. ``paging.search.page.max.size × 2`` (기본값은 ``200``) 이상이어야 하며, 작은 값이 설정된 경우 자동으로 최소값으로 상향 조정됩니다(시작 시 WARN 로그가 출력됩니다).
   * - ``rank.fusion.rank_constant``
     - ``20``
     - RRF 계산식의 상수 ``k``. 값을 크게 할수록 상위 순위와 하위 순위 간의 스코어 차이가 작아집니다.
   * - ``rank.fusion.threads``
     - ``-1``
     - 여러 검색기를 병렬 실행하는 고정 스레드 풀의 스레드 수. ``0`` 이하를 지정하면 ``availableProcessors × 3 ÷ 2 + 1`` 이 자동으로 사용됩니다(정수 연산이므로 소수점 이하는 버림. 예: 4코어 → 7, 5코어 → 8).
   * - ``rank.fusion.score_field``
     - ``rf_score``
     - 융합 후 스코어를 저장하는 결과 문서의 필드명.

.. note::

   **설정 반영 시점**

   위 4개 설정은 모두 변경 사항을 반영하려면 |Fess|\ 를 재시작해야 합니다.
   ``fess_config.properties`` 에서 읽어 들인 값은 JVM 내에 캐시되므로, 가동 중에 파일을
   수정해도 반영되지 않습니다.

   참고로 ``rank.fusion.window_size`` 는 시작 시 한 번만, ``rank.fusion.threads`` 는
   스레드 풀을 생성하는 시점에 읽힙니다. 스레드 풀은 ``default`` 이외의 검색기(시맨틱 검색기 등)가
   등록될 때 생성되므로, 시맨틱 검색이 비활성화되어 있으면 스레드 풀 자체가 생성되지 않습니다.

JVM 시스템 프로퍼티
-------------------

사용할 검색기는 JVM 시스템 프로퍼티로 지정합니다.
``fess.in.sh`` 에 다음과 같이 작성합니다::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Drank.fusion.searchers=default,semantic_chunk"

``fess.in.bat`` 의 경우에는 다음과 같이 작성합니다::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Drank.fusion.searchers=default,semantic_chunk

이 프로퍼티의 동작은 다음과 같습니다:

- ``fess_config.properties`` 가 아닌 JVM 옵션으로 설정합니다. 키 이름은
  ``rank.fusion.searchers`` 그 자체를 지정하십시오. 다른 설정에서 흔히 사용되는
  ``-Dfess.config.`` 나 ``-Dfess.system.`` 을 붙인 형식(``-Dfess.config.rank.fusion.searchers``
  등)은 인식되지 않습니다.
- JVM 옵션 대신 관리 화면의 "시스템 > 일반"에 있는 "시스템 속성" 칸에
  ``rank.fusion.searchers=default,semantic_chunk`` 과 같이 한 줄로 기술할 수도 있습니다.
  다만 이 칸의 값은 같은 이름의 시스템 프로퍼티가 아직 설정되어 있지 않은 경우에만 적용됩니다.
  따라서 ``-D`` 로 이미 지정되어 있으면 JVM 옵션이 우선하며, 한 번 적용된 값을 변경하려면
  |Fess|\ 를 재시작해야 합니다.
- ``default`` 는 표준 키워드 검색을 수행하는 검색기로 항상 사용할 수 있습니다.
- 검색기 이름은 구현 클래스명에서 끝의 ``Searcher`` 를 제거한 뒤 스네이크 케이스 소문자로 변환한
  형태입니다(``SemanticChunkSearcher`` → ``semantic_chunk``). 코어에 통합된 시맨틱
  검색기(:doc:`search-semantic`)는 ``semantic_chunk`` 라는 이름으로 등록됩니다.
- 이 프로퍼티를 지정하지 않으면 등록된 모든 검색기가 사용됩니다. 지정한 이름 중 어느 것도 등록된 검색기와 일치하지 않으면 ``default`` 검색기만 사용됩니다. 코어에 통합된 시맨틱 검색기(:doc:`search-semantic`)를 사용하는 경우, 일반적으로는 이 프로퍼티 자체를 설정할 필요가 없습니다.
- Rank Fusion에 의한 결과 융합은 사용 가능한 검색기가 2개 이상인 경우에 실행됩니다. 검색기가 1개뿐인 경우에는 융합이 수행되지 않고 일반 검색 결과가 반환됩니다. ``rank.fusion.mode=keyword`` (기본값)에서는 ``default`` 검색기만 동작합니다.

.. warning::

   |Fess| 15.7 이전 버전에서 ``fess-webapp-semantic-search`` 플러그인을 사용하고 있었다면, 이
   프로퍼티를 ``-Drank.fusion.searchers=default,semantic`` 으로 설정하라는 안내를 받았을 수
   있습니다. 그 플러그인은 자신의 검색기를 ``semantic`` 이라는 이름으로 등록했는데, 이는 15.8에서
   도입된 코어 통합 검색기의 이름인 ``semantic_chunk`` 과는 **다른 검색기**\ 입니다. 이 15.7
   시절의 설정을 그대로 15.11로 가져오면 허용 목록에 ``semantic_chunk`` 이 포함되지 않으므로,
   코어에 통합된 시맨틱 검색(콘텐츠 청킹 + 벡터 검색)이 **전혀 동작하지 않고** 일반
   키워드 검색 결과만 계속 반환됩니다(시작 시에는 경고 로그가 남지만,
   요청별 제외 자체는 DEBUG 레벨로만 로그에 남습니다). 설정에 ``default,semantic`` 이 지정되어
   있다면 이 설정을 제거하거나 ``semantic_chunk`` 을 추가하십시오. 자세한 내용은
   :doc:`search-semantic` 의 "15.7 이전 버전에서 업그레이드하는 경우의 마이그레이션"을
   참조하십시오.

.. _rank-fusion-engine:

검색 엔진 측에서의 Rank Fusion
================================

``rank.fusion.mode=hybrid`` (권장)를 설정하면 융합을 |Fess|\ 가 아닌 OpenSearch가 수행합니다.
각 검색기의 쿼리를 하나의 검색 요청(``hybrid`` 쿼리)으로 묶고, OpenSearch의 검색 파이프라인에서
스코어를 정규화·결합합니다. 한 번의 요청으로 융합하므로 총 히트 건수와 패싯 건수도 융합 후의
결과 집합을 나타냅니다.

이 기능에는 OpenSearch의 neural-search 플러그인이 필요합니다. 표준 배포판 OpenSearch와
``ghcr.io/codelibs/fess-opensearch`` 이미지에는 포함되어 있지만, minimal 배포판에는 포함되어 있지
않습니다.

설정은 ``fess_config.properties`` 에 작성합니다(변경 사항을 반영하려면 |Fess|\ 를 재시작해야 합니다)::

    rank.fusion.mode=hybrid
    rank.fusion.combination.technique=rrf
    rank.fusion.normalization.technique=min_max
    rank.fusion.combination.weights=
    rank.fusion.pagination_depth=1000

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - 프로퍼티
     - 기본값
     - 설명
   * - ``rank.fusion.mode``
     - ``keyword``
     - ``hybrid`` (또는 ``fusion`` )로 설정하면 검색 엔진 측에서 융합합니다(:ref:`rank-fusion-mode` 참조).
   * - ``rank.fusion.combination.technique``
     - ``rrf``
     - 스코어 결합 방식. ``rrf``, ``arithmetic_mean``, ``geometric_mean``, ``harmonic_mean`` 중 하나. ``rrf`` 의 상수 ``k`` 에는 ``rank.fusion.rank_constant`` 이 사용되며, |Fess| 측에서 융합하는 경우와 동일한 계산식이 됩니다.
   * - ``rank.fusion.normalization.technique``
     - ``min_max``
     - 결합 전 스코어의 정규화 방식. ``min_max``, ``l2``, ``z_score`` 중 하나. ``rrf`` 에서는 사용되지 않습니다.
   * - ``rank.fusion.combination.weights``
     - (비어 있음)
     - 검색기별 가중치를 ``이름:가중치`` 의 쉼표 구분 형식으로 지정합니다(예: ``default:0.7,semantic_chunk:0.3``). 각 가중치는 ``0.0``\ ~\ ``1.0`` 이어야 하고 합계가 ``1.0`` 이 되어야 하며, 융합에 참여하는 모든 검색기를 지정해야 합니다. 비어 있으면 균등하게 취급됩니다. 조건을 충족하지 않는 경우에는 ERROR 로그를 출력하고, 해당 검색은 |Fess| 측에서 융합됩니다.
   * - ``rank.fusion.pagination_depth``
     - ``1000``
     - 각 검색기가 샤드별로 융합에 제공하는 결과 건수. 페이징할 수 있는 깊이와 융합 대상이 되는 문서의 범위를 결정합니다. 검색 엔진 측에서 융합한 검색은 최대 이 건수까지 페이징할 수 있습니다. 검색 엔진에 보내는 값은 ``indexer.max.result.window.size`` 를 넘지 않습니다. ``fusion`` 모드에서는 1023도 상한이 됩니다.

.. note::

   ``z_score`` 정규화는 ``arithmetic_mean`` 과만 조합할 수 있습니다(neural-search 플러그인의
   제약입니다). ``geometric_mean`` 또는 ``harmonic_mean`` 과 조합한 경우 |Fess|\ 는 이 조합을
   사용하지 않고, 두 설정 이름을 나타내는 ERROR 로그를 출력한 뒤 해당 검색을 |Fess| 측에서
   융합합니다.

다음 경우에는 검색 엔진 측에서의 융합이 수행되지 않고 |Fess| 측에서의 융합으로 처리됩니다.

- 상세 검색 파라미터(``as.*``)를 포함하는 검색
- 정렬, 위치 정보 검색, 유사 문서 검색을 지정한 검색. 이들에서는 시맨틱 검색 자체가 건너뛰어지므로
  키워드 검색만의 결과가 됩니다(:doc:`search-semantic` 참조).
- ``rank.fusion.combination.weights`` 가 조건을 충족하지 않는 경우
- ``z_score`` 정규화를 ``geometric_mean`` 또는 ``harmonic_mean`` 과 조합한 경우(두 설정 이름을
  나타내는 ERROR 로그를 출력합니다)
- OpenSearch가 융합 요청을 전혀 실행할 수 없는 경우(``hybrid`` 쿼리나 검색 파이프라인의
  프로세서를 인식하지 못하는 경우. neural-search 플러그인이 없거나 오래된 경우 등). 해당 검색마다
  WARN 로그를 출력합니다. 다음 검색에서는 다시 OpenSearch에 융합을 요청하므로, 플러그인을 설치하거나
  업데이트하면 |Fess|\ 를 재시작하지 않아도 OpenSearch 측 융합으로 돌아갑니다.

그 밖의 이유로 융합 요청이 실패한 경우(잘못된 쿼리, 닫힌 인덱스, 샤드 장애 등)는 검색 엔진 측에서
융합하지 않는 경우와 마찬가지로 해당 검색에 한해 보고되며, 다음 검색은 다시 검색 엔진 측에서
융합됩니다.

검색 엔진 측에서 융합하는 경우의 주의 사항은 다음과 같습니다.

- ``rank.fusion.timeout`` 은 메인 검색기 이외의 검색기가 쿼리를 구성하는 시간에 적용됩니다.
  시맨틱 검색기는 쿼리를 구성할 때 쿼리를 임베딩하므로, 임베딩 프로바이더의 응답이 느리거나
  응답하지 않는 경우에도 검색이 대기하는 것은 ``rank.fusion.timeout`` 까지입니다. 그때까지
  쿼리를 구성하지 못한 검색기나 구성에 실패한 검색기는 해당 검색에서 제외되고, 검색 결과는
  부분 결과로 취급됩니다(시간 초과인 경우에는 타임아웃으로도 취급됩니다).
- ``rank.fusion.window_size`` 는 |Fess| 측에서 융합하는 경우에만 사용됩니다.
  ``rank.fusion.threads`` 의 스레드 풀은 검색 엔진 측에서 융합하는 경우 메인 검색기 이외의
  검색기의 쿼리 구성에 사용됩니다.
- 검색 엔진 측에서 융합한 검색은 최대 ``rank.fusion.pagination_depth`` 건( ``fusion`` 모드에서는
  최대 1023건)까지 페이징할 수 있습니다. 검색 엔진은 각 검색기의 샤드별 상위 ``rank.fusion.pagination_depth`` 건만 융합하기
  때문입니다. 페이지 수, 다음 페이지 여부, 페이지 번호는 이 건수에서 끝나며, 시작 위치
  (``start``)가 이 건수 이상인 페이지를 요청하면 다른 검색에서
  ``index.max_result_window`` 를 넘는 페이지를 요청한 경우와 같은 오류(검색 API v2에서는 HTTP
  400의 ``invalid_request``)가 됩니다. 이 범위 안이라도 융합 결과의 마지막 건 이후에서 시작하는
  페이지(오래된 링크 등)는 빈 페이지가 됩니다. 검색 엔진 측에서 융합하지 않는 검색은 지금까지와
  마찬가지로 ``index.max_result_window`` 까지 페이징할 수 있습니다.
- ``hybrid`` 모드에서는 총 히트 건수가 ``rank.fusion.pagination_depth`` 미만이면 정확합니다. 이 값 이상이 되면 검색
  엔진이 실제로 일치하는 건수보다 적게 셀 수 있으므로 하한값으로 취급됩니다(검색 API의
  ``record_count_relation`` 은 ``GREATER_THAN_OR_EQUAL_TO`` 가 됩니다).
- ``rank.fusion.pagination_depth`` 를 크게 하면 더 깊은 페이지까지 볼 수 있지만, 융합하는 모든
  검색이 검색기별·샤드별로 그 건수를 수집하므로 깊은 페이지뿐 아니라 모든 검색이 느려집니다.
  ``fusion`` 모드에서는 상한이 1023이므로 그보다 큰 값은 효과가 없습니다.
- 시맨틱 검색기의 knn 쿼리의 ``k``\ (샤드별 이웃 수)는 ``content_chunker.search.knn.k`` 입니다.
  벡터 검색은 유사도가 낮은 문서도 이웃으로
  반환하므로, ``content_chunker.search.min_score`` 를 설정하지 않은 경우 총 히트 건수에는 그만큼의
  벡터 검색 히트가 더해지며, 소규모 인덱스에서는 열람할 수 있는 문서의 대부분이 건수에 포함될 수
  있습니다. 건수를 줄이려면 ``content_chunker.search.min_score`` 를 설정하십시오
  (:doc:`search-semantic` 참조).
- 검색 결과의 ``searcher`` 필드는 동일하게 부여되지만, ``rf_score`` 는 부여되지 않습니다.

.. _rank-fusion-mode-fusion:

fusion 모드(Experimental)
-------------------------

.. note::

   이 모드는 Experimental(실험적) 기능입니다. 향후 호환되지 않게 변경되거나 제거될 수 있습니다(:doc:`experimental-features` 참조). 문제가 있으면 포럼 등을 통해 알려 주십시오.

``rank.fusion.mode=fusion`` 에서는 검색기들의 쿼리를 ``hybrid`` 와 같이 묶지만, 요청에는 검색 파이프라인
대신 ``hybrid`` 쿼리의 ``fusion`` 블록을 붙이므로 순위가 ``hybrid`` 와 다릅니다. 하이브리드 fusion이 켜진
OpenSearch 3.10 이상이 필요합니다. 위의 결합 방식, 정규화, 가중치 설정과 |Fess|\ 가 결과를 직접 융합하는
경우는 이 모드에도 적용됩니다. ``hybrid`` 와의 차이는 다음과 같습니다.

- 블록의 ``window_size`` 는 ``rank.fusion.pagination_depth`` 이며 1023(및
  ``indexer.max.result.window.size`` )이 상한입니다. 따라서 최대 1023건까지 페이징할 수 있습니다.
- 일치하는 문서를 모두 세므로, 총 히트 건수가 이 깊이에 도달했다는 이유만으로 하한값으로 보고하지
  않습니다.
- 검색 결과를 접는 동안( ``result.collapsed`` )에는 ``hybrid`` 와 같은 형식으로 검색을 보냅니다.
  ``fusion`` 블록은 결과를 접기 전에 대상 범위의 순위를 매기기 때문입니다.
- 클러스터가 요청을 거부하면(예: OpenSearch가 3.10보다 오래되었거나, 모든 노드가 충분히 새 버전이
  아니거나, fusion이 꺼져 있는 경우) |Fess|\ 는 WARN 로그를 출력하고 그 검색을 직접 융합합니다. 다음
  검색에서는 다시 검색 엔진에 융합을 요청합니다.
  검색 엔진은 순위를 매기는 결과마다 요청에 절(clause)을 하나씩 추가합니다. 이 때문에 요청이 절 수의
  한도를 넘는 경우에도 |Fess|\ 는 WARN 로그를 출력하고 그 검색을 직접 융합합니다.
  ``rank.fusion.pagination_depth`` 를 작게 설정하면 쿼리의 절에 쓸 수 있는 여유가 생깁니다.

하이브리드 검색과의 연계
==========================

Rank Fusion은 키워드 검색과 시맨틱 검색을 결합한
하이브리드 검색에서 특히 효과적입니다.
시맨틱 검색을 사용하려면 콘텐츠 청킹 기능을 설정한 뒤
``rank.fusion.mode=hybrid`` 를 설정하십시오.

.. warning::

   ``content_chunker.enabled`` 등 ``content_chunker.*`` 설정은 ``fess_config.properties`` 가 아니라
   **시스템 프로퍼티**\ 입니다. ``conf/system.properties`` 에 작성하거나
   ``-Dfess.system.content_chunker.enabled=true`` 와 같이 JVM 옵션으로 지정하십시오.
   ``fess_config.properties`` 에 작성해도 반영되지 않습니다. 반면 ``rank.fusion.mode`` 는
   ``fess_config.properties`` 의 설정이며 시작 시에 읽으므로, 변경한 뒤에는 |Fess|\ 를 재시작해야 합니다.

자세한 내용은 :doc:`search-semantic` 을 참조하십시오.

융합 결과 확인
===============

Rank Fusion이 실제로 동작하고 있는지는 검색 결과에 부여되는 다음 두 가지 필드로 확인할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 필드
     - 내용
   * - ``searcher``
     - 해당 문서를 가져온 검색기 이름의 배열(예: ``["default", "semantic_chunk"]``). 양쪽이 모두 포함되어 있으면 키워드 검색과 시맨틱 검색 양쪽에서 히트했다는 의미입니다.
   * - ``rf_score``
     - RRF로 산출한 융합 후 스코어. 필드명은 ``rank.fusion.score_field`` 으로 변경할 수 있습니다.

둘 다 검색 시 동적으로 부여되는 값이며 인덱스에는 저장되지 않습니다.
또한 기본적으로는 ``/api/v2/search`` 응답에 포함되지 않으므로, 확인하려면
``fess_config.properties`` 에 다음을 설정하고 |Fess|\ 를 재시작하십시오::

    query.additional.api.response.fields=rf_score,searcher

.. note::

   ``query.additional.api.response.fields`` 는 v2 검색 API 응답에 포함해도 되는
   필드의 허용 목록에 항목을 추가하는 설정입니다. ``role`` 이나 ``virtual_host`` 등
   접근 제어용 필드를 추가하면 접근 제어 정보가 검색 API 응답에 노출되므로
   추가하지 마십시오.

히트 건수에 대한 영향
======================

|Fess| 측에서 Rank Fusion이 실행되면 반환되는 총 히트 건수는 메인 검색기(맨 앞에 등록된
``default`` 검색기)의 건수 그대로가 아니라 다음과 같이 보정됩니다::

    총 히트 건수 = 메인 검색기의 총 히트 건수 + 보정값

보정값은 융합 후 상위 ``window_size ÷ 2`` 건 중에서 메인 검색기의 상위
``window_size`` 건에 포함되어 있지 않았던 문서의 건수입니다. 즉, 메인 검색기의 상위
``window_size`` 건에는 없고 시맨틱 검색 결과에 의해 상위에 오른 문서의 수만큼 건수가
늘어납니다.
그래서 같은 쿼리라도 하이브리드 검색의 활성화 여부에 따라 히트 건수가 달라질 수 있습니다.

다만 메인 검색기의 총 히트 건수가 개략값(하한값)으로 반환되는 경우에는 이 보정이 수행되지 않습니다.
또한 패싯(라벨 등)의 건수는 메인 검색기의 검색 결과 값이 그대로 사용됩니다.

검색 엔진 측에서 융합하는 경우(:ref:`rank-fusion-engine` 참조), 총 히트 건수와 패싯 건수는
키워드 검색과 시맨틱 검색 양쪽 히트의 합집합을 셉니다. 각 검색기가 샤드별로 제공하는 것은 최대
``rank.fusion.pagination_depth`` 건이며, 시맨틱 검색기는 추가로 ``content_chunker.search.knn.k``
건이 상한입니다. 그래서 같은 쿼리라도 ``rank.fusion.mode`` 를 전환하면 히트 건수도
패싯 건수도 달라지며, 소규모 인덱스에서는 시맨틱 검색의 히트가 더해지는 검색 엔진 측 융합 쪽이
더 커지기 쉽습니다.

.. _rank-fusion-collapse:

결과 접기와 Rank Fusion
=======================

「중복 결과 접기」(``result.collapsed``, ``minhash`` 또는 ``host``, :doc:`../admin/general-guide` 참조)는 메인 검색기의 쿼리에만 적용됩니다. 시맨틱 검색기의 결과는 접히지 않습니다. 하이브리드 검색에서는 다음과 같이 됩니다.

|Fess| 측에서 융합하는 경우( ``rank.fusion.mode=legacy`` 또는 검색 엔진이 융합할 수 없는 검색):

- 시맨틱 검색만 찾아낸 문서는 해당 호스트나 유사 문서 그룹이 이미 히트에 포함되어 있어도 융합 결과에 추가됩니다. 그래서 하나의 결과에 같은 호스트의 히트가 여러 건 포함될 수 있습니다.
- ``record_count``, 페이지 수, 검색 로그의 히트 건수는 메인 검색기의 건수에 `히트 건수에 대한 영향`_ 에서 설명한 보정분을 더한 값입니다. ``host`` 에서도 호스트의 수가 되지 않습니다.
- 시맨틱 검색만 찾아낸 히트에는 ``collapsed_docs_count`` 와 ``collapsed_docs_group`` 이 붙지 않습니다.

검색 엔진 측에서 융합하는 경우(:ref:`rank-fusion-engine` 참조), 접기는 검색 엔진에서 수행되며 히트와 ``record_count`` 는 그룹을 따릅니다. 다음 점에 주의하세요.

- 히트의 ``collapsed_docs_count`` 는 시맨틱 검색이 찾아낸 그룹 내 문서도 셉니다. ``collapse_group`` 의 목록은 키워드 검색(시맨틱 검색기는 동작하지 않음)이므로 히트가 나타낸 건수보다 적어질 수 있으며, 시맨틱 검색만 찾아낸 히트에서는 비어 있습니다.
- 마지막 그룹 이후에서 시작하는 페이지(오래된 링크 등)는 앞에서 설명한 빈 페이지의 예외로, 비어 있는 채로 반환되지 않습니다. |Fess| 가 직접 융합하므로 그 페이지는 접히지 않습니다.

접은 결과를 그룹마다 1건으로 하고 싶은 용도에서는 ``rank.fusion.mode=keyword`` 로 시맨틱 검색을 사용하지 않거나(정렬 순서를 지정한 검색은 원래 키워드 검색만 수행됩니다), 검색 엔진 측 융합을 선택하여 결과의 페이지 범위 안에서 사용하세요.

``minhash`` 와 청크로 분할된 문서
---------------------------------

스케줄러 작업 **Content Chunk Vector Indexer**\ (:doc:`search-semantic` 참조)는 문서의 본문을 ``content`` 에 여러 청크로 저장하며, 각 청크는 ``content_minhash_bits`` 에 자신만의 유사 콘텐츠 시그니처를 가집니다. 따라서 청크의 내용이 서로 다른 문서는 이 필드에 값이 둘 이상 있으며, ``minhash`` 로 접기를 하면 값이 둘 이상인 필드로는 그룹화할 수 없습니다. ``minhash`` 를 지정한 검색이 그러한 문서와 일치하면 하이브리드 검색 여부와 관계없이 검색 엔진이 접기를 거부합니다.

- |Fess| 측에서 융합하는 경우 또는 키워드 검색만 수행하는 경우: 샤드가 1개이거나 모든 샤드에 일치하는 문서가 있으면 검색이 실패합니다(검색 API v2에서는 ``400`` ``invalid_request``). 샤드가 여러 개이면 일치하는 문서가 있는 샤드는 실패하고, 해당 샤드의 히트를 제외한 응답이 ``partial`` 을 ``true`` 로 하여 반환됩니다. 이 오류는 DEBUG 레벨로만 로그에 남습니다.
- 검색 엔진 측에서 융합하는 경우(:ref:`rank-fusion-engine` 참조): 접기가 시맨틱 검색이 찾아낸 근접 문서에도 미치므로 대부분의 검색이 그러한 문서와 일치하며, 샤드가 여러 개인 경우에도 ``400`` ``invalid_request`` 로 실패합니다.

그러한 문서와 일치하지 않는 검색, 청크가 1개로만 분할된 문서나 청크의 텍스트가 같은 문서, 그리고 ``host`` 는 영향을 받지 않습니다. 인덱스에 청크로 분할된 문서가 있으면 ``host`` 또는 ``none`` 을 선택하세요.

사용 예
========

기본 하이브리드 검색
----------------------

1. 키워드 검색으로 BM25 스코어 계산
2. 시맨틱 검색으로 벡터 유사도 계산
3. RRF로 양쪽 결과를 융합
4. 최종 랭킹 생성

검색 흐름::

    User Query
        ↓
    ┌──────────────────┬──────────────────┐
    │  Keyword Search  │ Semantic Search  │
    │    (BM25)        │  (Vector)        │
    └────────┬─────────┴────────┬─────────┘
             ↓                  ↓
         Rank List 1        Rank List 2
             └────────┬─────────┘
                      ↓
              Rank Fusion (RRF)
                      ↓
              Final Ranking

성능 고려 사항
===============

아래의 메모리 사용량과 처리 시간은 |Fess| 측에서 융합하는 경우(``rank.fusion.mode=legacy``, 또는 검색 엔진이
융합할 수 없는 검색)에 대한 설명입니다. 검색 엔진 측에서 융합하는 경우 |Fess|\ 는 검색 요청을 하나만
보내며 ``rank.fusion.window_size`` 는 사용되지 않습니다(:ref:`rank-fusion-engine` 참조).

메모리 사용량
--------------

- 여러 검색 결과를 보유하므로 메모리 사용량이 증가합니다.
- ``rank.fusion.window_size`` 로 융합 대상 최대 건수를 제한할 수 있습니다. 메인 검색기(맨 앞의 ``default`` 검색기)는 최대 ``window_size`` 건, 그 외의 검색기는 각각 ``window_size ÷ 검색기 수`` 건을 가져옵니다(``검색기 수`` 는 메인 검색기를 포함한 총 개수이며, 나눗셈은 버림입니다).
- 예를 들어 검색기가 2개(``default`` 과 ``semantic_chunk``)이고 ``window_size=200`` 인 경우, 메인 검색기가 200건, 시맨틱 검색기가 100건을 가져오므로 보유되는 문서는 최대 300건이 됩니다.

::

    # 융합 대상 윈도우 사이즈
    rank.fusion.window_size=200

.. warning::

   ``rank.fusion.window_size`` 는 ``paging.search.page.max.size × 2`` 보다 작을 수 없습니다.
   ``paging.search.page.max.size`` 가 기본값 ``100`` 인 경우 하한은 ``200`` 이 되며, 이는
   ``rank.fusion.window_size`` 의 기본값과 동일합니다. 즉 **기본 구성에서는 window_size 를
   기본값보다 작게 설정할 수 없습니다**. 더 작은 값을 설정해도 시작 시 WARN 로그가 출력되고
   ``200`` 으로 상향 조정됩니다. 실제로 더 작게 하려면 ``paging.search.page.max.size`` 를 먼저
   낮춰야 하지만, 이렇게 하면 검색 화면이나 API에서 한 페이지에 요청할 수 있는 최대 건수도
   함께 낮아집니다.

처리 시간
----------

- 여러 검색을 실행하므로 응답 시간이 증가합니다.
- ``rank.fusion.threads`` 로 병렬 실행 스레드 수를 설정합니다.

::

    # 병렬 실행 스레드 수 (0 이하인 경우 availableProcessors × 3 ÷ 2 + 1)
    rank.fusion.threads=-1

.. note::

   |Fess| 측에서 융합하는 경우, 메인 검색기 이외의 검색기는 ``rank.fusion.timeout``\ (밀리초,
   기본값 ``10000``)까지 대기합니다. 그때까지 응답하지 않는 검색기는 해당 검색에서 제외되고,
   검색 결과는 부분 결과(타임아웃)로 취급됩니다. 메인 검색기는 항상 완료될 때까지 대기합니다.
   ``0`` 이하를 지정하면 무제한으로 대기합니다. 검색 엔진 측에서 융합하는 경우에는 이 설정이
   메인 검색기 이외의 검색기가 쿼리를 구성하는 시간에 적용됩니다(:ref:`rank-fusion-engine` 참조).

검색기 장애 시 동작
====================

검색기 중 하나가 예외로 실패한 경우, 해당 검색기의 결과는 비어 있는 것으로 처리되며
WARN 로그를 출력한 뒤 나머지 검색기의 결과만으로 융합이 계속 진행됩니다.
검색 요청 자체는 오류가 되지 않지만, 검색 결과는 부분 결과로 취급됩니다
(검색 API 응답의 ``partial`` 이 ``true`` 가 됩니다).

다만 쿼리 구문 오류(``InvalidQueryException``)와 페이징 상한 초과
(``ResultOffsetExceededException``)는 예외이며, 이들은 그대로 오류로 반환됩니다.
또한 융합이 수행되지 않는 깊은 페이지(``start`` 가 ``rank.fusion.window_size`` 에 요청의
``offset`` 을 더한 값 이상이 되는 위치)에서는 메인 검색기에서 발생한 예외가 그대로 검색 요청의
오류가 됩니다.

시맨틱 검색기는 임베딩 프로바이더에 연결할 수 없는 경우나 임베딩 처리에 실패한 경우
(|Fess| 측에서 융합하는 경우에는 벡터 검색 요청이 실패한 경우에도) 결과를 비어 있는 상태로 반환합니다.
이 경우에도 오류가 되지 않고 키워드 검색만의 결과가 되며, 검색 결과는 부분 결과로 취급됩니다.
임베딩 프로바이더를 사용할 수 없다고 판정된 동안에는 검색할 때마다 스택 트레이스를 포함하지 않는
WARN 로그를 출력합니다. 시맨틱 검색이 비활성화된 경우나 임베딩할 어구가 없는 경우 등
시맨틱 검색이 처음부터 적용되지 않는 검색은 부분 결과가 되지 않습니다.

문제 해결
==========

검색 결과가 기대와 다름
-------------------------

**증상**: Rank Fusion 후 결과가 기대와 다름

**확인 사항**:

1. ``searcher`` 필드를 확인합니다("융합 결과 확인" 참조). 모든 문서가 ``["default"]`` 만
   포함하고 있다면 시맨틱 검색기가 결과를 반환하지 않은 것입니다. ``rank.fusion.mode`` 가
   ``keyword`` (기본값)가 아닌지도 확인하십시오.
2. 시맨틱 검색이 건너뛰어지지 않았는지 확인합니다. 프레이즈 등의 검색 구문을
   포함하는 쿼리 외에, 정렬, 위치 정보 검색, 유사 문서 검색에서는 시맨틱 검색기가 결과를 반환하지
   않고 키워드 검색만의 결과가 됩니다. 건너뛰는 조건에 대한 자세한 내용은 :doc:`search-semantic`
   을 참조하십시오.
3. 각 검색 유형의 결과를 개별적으로 확인
4. ``rank.fusion.rank_constant`` 값을 조정
5. 융합 점수 순으로 정렬되는 것은 상위 ``rank.fusion.window_size ÷ 2`` 건까지이며, 그 이후
   (기본값에서는 101번째 이후)에는 메인 검색기의 결과가 그 순서대로 이어집니다. 또한 ``start`` 가
   ``rank.fusion.window_size`` 에 요청의 ``offset`` 을 더한 값 이상인 페이지(기본값에서 ``offset`` 을
   지정하지 않으면 201번째 이후)에서는 융합이 수행되지 않고 메인 검색기만으로 검색됩니다. 더 많은
   결과에 융합을 적용하려면 ``rank.fusion.window_size`` 를 크게 늘려 주십시오. 검색 엔진 측에서
   융합하는 경우에는 이러한 경계가 없으며, 최대 ``rank.fusion.pagination_depth`` 건까지의 모든
   페이지가 융합됩니다( ``fusion`` 모드에서는 1023건. :ref:`rank-fusion-engine` 참조).

검색이 느림
------------

**증상**: Rank Fusion 활성화 시 검색이 느려짐

**해결 방법**:

1. ``rank.fusion.threads`` 를 조정::

       rank.fusion.threads=4

2. ``rank.fusion.window_size`` 를 줄이기. 다만 하한(``paging.search.page.max.size × 2``)
   보다 작게 할 수 없으므로, 기본 구성에서는 다음 두 가지를 세트로 설정합니다::

       paging.search.page.max.size=50
       rank.fusion.window_size=100

   한 페이지에 요청할 수 있는 최대 건수도 함께 낮아진다는 점에 주의하십시오. 설정 후에는 재시작이 필요합니다.

3. 검색 엔진 측에서 융합하는 경우에는 ``rank.fusion.pagination_depth`` 를 줄이기. 융합 결과를
   페이징할 수 있는 깊이도 함께 얕아진다는 점에 주의하십시오. 설정 후에는 재시작이 필요합니다.
   ``fusion`` 모드에서는 1023보다 작은 값만 효과가 있습니다.

메모리 부족
------------

**증상**: OutOfMemoryError 발생

**해결 방법**:

1. |Fess| 측에서 융합하는 경우, "검색이 느림"과 동일한 절차로 ``rank.fusion.window_size`` 를 줄이기
2. JVM 힙 크기 늘리기

참고 정보
==========

- :doc:`search-semantic` - 시맨틱 검색(콘텐츠 청킹) 설정
- :doc:`scripting-overview` - 스크립팅 개요
- :doc:`search-advanced` - 고급 검색 설정
- :doc:`llm-overview` - LLM 통합 가이드 (시맨틱 검색)
