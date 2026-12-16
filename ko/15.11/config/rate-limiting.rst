==================================
속도 제한 설정
==================================

개요
====

|Fess|\ 에는 시스템의 안정성과 성능을 유지하기 위한 속도 제한 기능이 있습니다.
이 기능으로 과도한 요청으로부터 시스템을 보호하고 리소스를 공정하게 배분할 수 있습니다.

속도 제한은 다음 경우에 적용됩니다:

- 검색 API나 AI 검색 모드 API를 포함한 모든 HTTP 요청(``RateLimitFilter``)
- 크롤러 요청(크롤링 설정에 의한 제어)

HTTP 요청 속도 제한
==========================

|Fess|\ 로의 HTTP 요청 수를 IP 주소 단위로 제한할 수 있습니다.
이 제한은 검색 API, AI 검색 모드 API, 관리 화면 등 모든 HTTP 요청에 적용됩니다.

설정
----

``app/WEB-INF/classes/fess_config.properties``:

::

    # 속도 제한 활성화(기본값: false)
    rate.limit.enabled=true

    # 윈도우당 최대 요청 수(기본값: 100)
    rate.limit.requests.per.window=100

    # 윈도우 크기(밀리초)(기본값: 60000)
    rate.limit.window.ms=60000

동작
----

- 속도 제한을 초과한 요청은 HTTP 429 (Too Many Requests)를 반환합니다
- 제한 초과로 블록된 IP, 그리고 블록 IP 목록에 포함된 IP의 요청은 HTTP 403 (Forbidden)을 반환합니다
- 응답 본문은 JSON 입니다(429 는 ``{"error":"rate_limit_exceeded",...,"retry_after":60}`` , 403 은 ``{"error":"ip_blocked",...}`` ). 429 에는 ``Retry-After`` 헤더가 붙습니다
- 제한은 IP 주소 단위로 적용됩니다
- IP별로 최초 요청부터 윈도우가 시작되며, 윈도우 기간 경과 후 카운트가 리셋됩니다(고정 윈도우 방식)
- 제한 초과 시 IP가 ``rate.limit.block.duration.ms`` 기간 동안 블록됩니다

AI 검색 모드 속도 제한
======================

AI 검색 모드 기능에는 LLM API 비용과 리소스 소비를 제어하기 위한 속도 제한이 있습니다.
AI 검색 모드에는 위의 HTTP 요청 속도 제한에 더하여 AI 검색 모드 고유의 속도 제한도 설정할 수 있습니다.

AI 검색 모드 고유의 속도 제한 설정에 대해서는 :doc:`rag-chat` 을 참조하십시오.

.. note::
   AI 검색 모드 속도 제한은 LLM 프로바이더 측의 속도 제한과 별도로 적용됩니다.
   양쪽 제한을 고려하여 설정하십시오.

크롤러 속도 제한
======================

크롤러가 대상 사이트에 과도한 부하를 주지 않도록 요청 간격을 설정할 수 있습니다.

웹 크롤링 설정
---------------

관리 화면의 "크롤러"→"웹"에서 다음을 설정합니다:

- **요청 간격**: 요청 사이의 대기 시간(밀리초)
- **스레드 수**: 병렬 크롤링 스레드 수

권장 설정:

::

    # 일반적인 사이트
    intervalTime=1000
    numOfThread=1

    # 대규모 사이트(허가가 있는 경우)
    intervalTime=500
    numOfThread=3

robots.txt 준수
----------------

|Fess|\ 는 기본적으로 robots.txt의 Crawl-delay 지시를 준수합니다.

::

    # robots.txt 예
    User-agent: *
    Crawl-delay: 10

robots.txt 처리는 ``app/WEB-INF/classes/fess_config.properties`` 의
``crawler.ignore.robots.txt`` 로 제어합니다(기본값: ``false``).
``true`` 로 설정하면 Crawl-delay 를 포함한 robots.txt 처리가 비활성화됩니다.

::

    # robots.txt를 무시한다(기본값: false)
    crawler.ignore.robots.txt=false

Crawl-delay 는 접속 대상(오리진)별로 적용되며 상한은 60초입니다. 대기는 URL 단위로 이루어지므로, 증분 크롤링에서 하나의 URL 에 보내는 HEAD 와 GET 은 연이어 전송됩니다.
크롤링 설정의 "간격"은 이와 별도로 다음 URL 까지의 대기 시간으로 동작합니다.

robots.txt 는 RFC 9309 에 따라 해석됩니다. ``Allow:`` 와 ``Disallow:`` 는 가장 길게 일치한 규칙이 우선하며, 시작 URL 도 robots.txt 로 확인합니다. robots.txt 로 거부된 URL 은 ``fess-crawler.log`` 에 INFO 로 기록되며 장애 URL 에는 등록되지 않습니다.

Request-rate
------------

15.10 부터 |Fess|\ 는 robots.txt 의 ``Request-rate`` 행과 ``Visit-time`` 행도 준수합니다(15.9 까지는 무시했습니다). 둘 다 RFC 9309 에는 포함되지 않으며, `확장 robots 배제 제안 <https://www.conman.org/people/spc/robots2.html>`__ 에서 정의된 것입니다. Request-rate 는 SeznamBot 도 사용합니다( `Seznam 문서 <https://www.napoveda.seznam.cz/en/crawling-control>`__ 참조). Crawl-delay 와 마찬가지로 robots.txt 처리가 활성화되어 있을 때만 동작하며, ``crawler.ignore.robots.txt=true`` 로 하면 세 가지 모두 비활성화됩니다. 이 중 하나만 비활성화하는 설정은 없습니다. ``Allow:`` 나 ``Disallow:`` 규칙이 아니므로 ``User-agent`` 그룹을 끝내지 않으며, 거부되는 URL 도 바꾸지 않습니다.

``Request-rate: <문서 수>/<시간>[ 단위]`` 는 그 시간 안에 가져올 문서 수의 상한을 크롤러에 요청합니다. 시간의 단위는 ``s`` (초, 기본값), ``m``, ``h``, ``d`` 중 하나입니다. 예:

- ``1/10``: 10초에 1페이지
- ``10/10m``: 10분에 10페이지
- ``20/1h``: 1시간에 20페이지
- ``100/15 m``: 15분에 100페이지

|Fess|\ 는 이 속도를 두 URL 사이의 간격으로 환산하고(``1/10`` 은 10초, ``5/1m`` 은 12초), 오리진별로 Crawl-delay 와 Request-rate 간격 중 긴 쪽만큼 다음 URL 까지 대기합니다. 이 대기에도 상한 60초가 적용되므로 ``1/1h`` 처럼 더 느린 속도는 60초로 제한됩니다. Request-rate 는 URL 의 간격을 두는 것이며, 한꺼번에 가져올 수 있는 양의 한도가 아닙니다. Crawl-delay 와 마찬가지로 오리진의 첫 URL 은 대기 대상이 아니며(그 URL 을 가져오는 동안 robots.txt 를 읽기 때문), 증분 크롤링에서 하나의 URL 에 보내는 HEAD 와 GET 은 연이어 전송됩니다.

속도 뒤에 시간대를 붙일 수 있습니다. 이 경우 속도는 그 시간대에만 적용되며, 시간대 밖에서는 Request-rate 에 의한 제한이 없습니다(Crawl-delay 는 계속 적용됩니다).

::

    User-agent: *
    Request-rate: 1/10 s 1800-1900

시각은 UT/GMT(UTC) 00:00 부터 23:59 까지이며 ``HHMM-HHMM`` 또는 ``HH:MM-HH:MM`` 으로 쓰고 양 끝을 포함합니다. ``2300-0100`` 처럼 자정을 넘길 수도 있습니다. Request-rate 행이 여러 개이면 모두 유효하며, 그 시점에 유효한 것 중 가장 느린 것이 적용됩니다. 형식이 올바르지 않은 속도나 시간대(시가 23 을 넘거나 분이 59 를 넘는 경우 등)는 무시됩니다.

Visit-time
----------

``Visit-time: HH:MM-HH:MM`` (``HHMM-HHMM`` 도 가능)은 그 시간대에만 방문하도록 크롤러에 요청합니다. 시각은 UTC 이며 양 끝을 포함합니다. 여러 행을 쓸 수 있으며, 그 경우 각 행의 합집합이 허용되는 시간대가 됩니다.

::

    User-agent: *
    Visit-time: 02:00-06:00

|Fess|\ 는 시간대가 시작되기를 기다리지 않습니다. 기다리면 크롤링 스레드를 몇 시간이나 점유하기 때문입니다. 시간대 밖에서 큐에서 꺼낸 그 오리진의 URL 은 ``Disallow:`` 로 거부된 URL 과 마찬가지로 건너뜁니다. 오리진마다 한 번 INFO 로 기록되고, 큐에 다시 넣지 않으며(같은 크롤링 중에 나중에 재시도하지 않음), 장애 URL 로 집계되지도 않습니다. 따라서 크롤링은 시간대 안에서 시작해야 합니다. 시간대가 시작되기 전에 큐에서 꺼낸 시작 URL 은 시간대가 시작될 때 크롤링이 아직 실행 중이더라도 그 크롤링에서는 사라집니다. 형식이 올바르지 않은 Visit-time 행은 무시되며 제한이 되지 않습니다.

Visit-time 을 선언한 사이트의 크롤링 작업이 시간대 안에서 한 번도 실행되지 않으면, 그 사이트는 크롤링되지 않고 이미 색인된 문서도 갱신되지 않습니다. 기본 "이전 문서 삭제" 설정(``day.for.cleanup``, 3일)에서는 사이트가 중단되었을 때와 마찬가지로, 그 문서에 마지막으로 도달한 크롤링으로부터 약 3일 뒤에 만료됩니다. 크롤링 작업은 시간대 안에서 실행되도록 스케줄하십시오.

429/503 응답 시 백오프
----------------------

서버가 ``429 Too Many Requests`` 또는 ``503 Service Unavailable`` 을 반환하면 해당 오리진에 대한 접근을 일시적으로 멈추고 그 URL 을 최대 3회까지 재시도합니다.
대기 시간은 ``Retry-After`` 헤더가 있으면 그 값, 없으면 10초부터 시작하여 지수적으로 늘어나는 시간(최대 5분)입니다.
마지막 재시도도 실패하면 ``fess-crawler.log`` 에 WARN 이 출력됩니다.

robots.txt 를 가져올 수 없는 경우
---------------------------------

robots.txt 를 가져오는 것이 5xx, 429, 타임아웃 등으로 실패하면, 해당 오리진의 URL 은 백오프가 끝날 때까지 큐로 되돌려집니다.
첫 실패 후 3회의 재시도도 실패하면, 그 크롤링 동안 해당 오리진의 모든 URL 이 크롤링 대상에서 제외되고 ``fess-crawler.log`` 에 WARN 이 한 번 출력됩니다.
15.8 이전에는 가져올 수 없었던 robots.txt 는 모두 허용으로 취급되었습니다.
이 동작으로 되돌리려면 웹 크롤링 설정의 "설정 파라미터"에 다음을 지정합니다.

::

    client.robotsTxtAllowOnUnavailable=true

robots.txt 처리 자체를 비활성화하려면 ``client.robotsTxtEnabled=false`` (크롤링 설정별) 또는 ``crawler.ignore.robots.txt=true`` 를 사용합니다.

속도 제한 전체 설정 항목
=========================

``app/WEB-INF/classes/fess_config.properties``\ 에서 설정 가능한 모든 프로퍼티입니다.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - 프로퍼티
     - 설명
     - 기본값
   * - ``rate.limit.enabled``
     - 속도 제한 활성화
     - ``false``
   * - ``rate.limit.requests.per.window``
     - 윈도우당 최대 요청 수
     - ``100``
   * - ``rate.limit.window.ms``
     - 윈도우 크기(밀리초)
     - ``60000``
   * - ``rate.limit.block.duration.ms``
     - 제한 초과 시 IP 블록 기간(밀리초)
     - ``300000``
   * - ``rate.limit.retry.after.seconds``
     - Retry-After 헤더 값(초)
     - ``60``
   * - ``rate.limit.whitelist.ips``
     - 속도 제한에서 제외할 IP 주소(쉼표 구분)
     - ``127.0.0.1,::1``
   * - ``rate.limit.blocked.ips``
     - 블록할 IP 주소(쉼표 구분)
     - (비어 있음)
   * - ``rate.limit.trusted.proxies``
     - 신뢰하는 프록시 IP(X-Forwarded-For/X-Real-IP를 읽어 오는 대상. 감사 로그와 검색 로그의 클라이언트 IP에도 사용됩니다)
     - ``127.0.0.1,::1``
   * - ``rate.limit.cleanup.interval``
     - 클린업 간격(요청 수, 예약됨)
     - ``1000``

.. note::
   ``rate.limit.cleanup.interval`` 은 미래 확장을 위해 예약된 설정 항목입니다.
   현재 구현에서는 요청 카운터 및 블록 IP 정보가 내부 캐시의
   유효 기간(``rate.limit.window.ms`` 및 ``rate.limit.block.duration.ms``)에
   따라 자동으로 클린업되므로, 이 설정값은 사용되지 않습니다.

로그인 횟수 제한
================

로그인에는 위의 제한과는 별도로 ``theme.api.login.*`` 으로 설정하는 횟수 제한이 있습니다.
15.10부터 ``/api/v2/auth/login`` 과 로그인 화면(``/login/``)의 로그인 폼은 같은 제한과 잠금을 공유합니다.
각 시도는 클라이언트 IP별 분당 한도(기본값 ``10``) 중 하나를 소비하며, 로그인에 성공하면 되돌려집니다.
같은 IP 주소에서의 시도가 상한을 넘으면 그 IP 주소는 ``theme.api.login.lockout.seconds`` (기본값 ``900``)초 동안 잠기며, 그동안에는 올바른 인증 정보로도 로그인할 수 없습니다.
따라서 같은 IP 주소에서 성공하기 전에 상한을 넘는 수의 시도(동시 로그인 등)가 있으면 잠깁니다.
사용자 단위 상한( ``theme.api.login.rate.limit.per.user.per.minute`` )은 클라이언트 IP 주소와 사용자 이름의 조합마다 셉니다. 사용자 이름은 대소문자를 구분하지 않으므로 ``alice`` 와 ``Alice`` 는 하나의 횟수로 계산됩니다. 인증과 로그에 사용되는 사용자 이름은 입력된 그대로입니다.
자세한 내용은 :doc:`../api/api-auth` 를 참조하십시오.

고급 속도 제한 설정
====================

커스텀 속도 제한
------------------

특정 조건에 따라 다른 속도 제한 로직을 적용하려면
커스텀 컴포넌트 구현이 필요합니다.

::

    // RateLimitHelper 커스터마이즈 예
    public class CustomRateLimitHelper extends RateLimitHelper {
        @Override
        public boolean allowRequest(String ip) {
            // 커스텀 로직
        }
    }

제외 설정
=========

특정 IP 주소를 속도 제한에서 제외하거나 블록할 수 있습니다.

::

    # 화이트리스트 IP(속도 제한에서 제외, 쉼표 구분)
    rate.limit.whitelist.ips=127.0.0.1,::1,192.168.1.100

    # 블록 IP 목록(항상 블록, 쉼표 구분)
    rate.limit.blocked.ips=203.0.113.50

    # 신뢰하는 프록시 IP(쉼표 구분)
    rate.limit.trusted.proxies=127.0.0.1,::1

.. note::
   리버스 프록시를 사용하는 경우 ``rate.limit.trusted.proxies``\ 에
   프록시의 IP 주소를 설정하십시오. 신뢰하는 프록시에서의 요청만
   X-Forwarded-For 및 X-Real-IP 헤더에서 클라이언트 IP를 가져옵니다.
   X-Forwarded-For가 여러 헤더 행으로 나뉘어 있는 경우(예: HAProxy의 ``option forwardfor`` 처럼 프록시가
   자신의 행을 추가하는 경우) 15.10부터는 모든 행을 받은 순서대로 이어 오른쪽부터 읽고, 신뢰하는
   프록시가 아닌 첫 번째 주소를 클라이언트 IP로 사용합니다. 15.9까지는 클라이언트가 보낸 첫 번째 행만
   읽었습니다.

모니터링과 알림
===============

속도 제한 상황을 모니터링하기 위한 설정:

로그 출력
---------

속도 제한이 적용되면 로그에 기록됩니다:

::

    <Logger name="org.codelibs.fess.helper.RateLimitHelper" level="INFO"/>

이 메시지는 INFO 레벨로 출력되므로 기본 로그 레벨(``warn``)에서는 기록되지 않습니다. 위의 ``Logger`` 를 ``log4j2.xml`` 에 추가하거나(위치는 :doc:`admin-logging` 참조) ``FESS_LOG_LEVEL`` 을 ``info`` 로 변경하십시오.

문제 해결
======================

정당한 요청이 블록됨
--------------------------------

**원인**: 제한값이 너무 엄격함

**해결 방법**:

1. ``rate.limit.requests.per.window`` 증가
2. 특정 IP를 화이트리스트에 추가(``rate.limit.whitelist.ips``)
3. 윈도우 크기(``rate.limit.window.ms``) 조정

속도 제한이 작동하지 않음
-------------------------

**원인**: 설정이 올바르게 반영되지 않음

**확인 사항**:

1. ``rate.limit.enabled=true``\ 가 설정되어 있는지
2. 설정 파일이 올바르게 읽히고 있는지
3. |Fess|\ 를 재시작했는지

성능 영향
----------------------

속도 제한 체크 자체가 성능에 영향을 미치는 경우:

1. 화이트리스트를 활용하여 신뢰할 수 있는 IP의 체크를 건너뜀
2. 속도 제한을 비활성화(``rate.limit.enabled=false``)

참고 정보
=========

- :doc:`rag-chat` - AI 검색 모드 기능 설정
- :doc:`../admin/webconfig-guide` - 웹 크롤링 설정 가이드
- :doc:`../api/api-overview` - API 개요
