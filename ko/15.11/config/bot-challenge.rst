==============
봇 챌린지 설정
==============

.. note::

   :doc:`Experimental 기능 <experimental-features>` 입니다. 기본적으로 비활성화되어 있으며, 향후 호환되지 않게 변경되거나 제거될 수 있습니다.

개요
====

봇 챌린지는 검색을 실행하는 요청에 "통행증(Cookie)"을 요구하는 기능입니다. 통행증이 없는 클라이언트에는 브라우저에서 작은 계산(proof-of-work)을 풀게 하는 페이지를 반환하고, 푼 클라이언트에게만 통행증을 발급합니다. 스크레이퍼가 검색 페이지와 검색 API에 대량으로 접근하여 발생하는 부하를 줄이기 위해 사용합니다.

동작 방식
=========

1. 통행증이 없는 클라이언트가 대상 경로(기본값은 검색 페이지, 채팅 페이지, 검색 API, 채팅 API)에 접근하면 HTTP 403을 반환합니다. 페이지 접근에는 챌린지 페이지를, API 접근에는 JSON( ``{"error":"challenge_required",...}`` )을 반환합니다.
2. 챌린지 페이지의 스크립트가 SHA-256 proof-of-work를 풀고, 브라우저의 ``navigator.webdriver`` 값과 함께 |Fess|\ 로 전송합니다.
3. |Fess|\ 는 해답을 검증하고, ``webdriver`` 가 ``true`` 인 클라이언트나 User-Agent 또는 ``Sec-CH-UA`` 에 ``HeadlessChrome`` 이 포함된 클라이언트를 거부합니다.
4. 통과한 클라이언트에는 서명된 통행증 Cookie( ``fess_bot_pass`` , HttpOnly, SameSite=Lax)를 발급합니다. 페이지는 자동으로 다시 로드되어 검색 결과가 표시됩니다.
5. 통행증의 유효 기간 내에는 챌린지 없이 검색할 수 있습니다.

통행증과 챌린지는 유효 기간을 포함한 HMAC 서명 문자열이며, User-Agent에 연결됩니다(IP 주소에는 연결하지 않습니다). |Fess|\ 는 이들을 저장하지 않습니다.

설정
====

``app/WEB-INF/classes/fess_config.properties`` 에 설정합니다.

::

    # 봇 챌린지 활성화(기본값: false)
    bot.challenge.enabled=true

    # 서명에 사용하는 키. 여러 노드에서는 모든 노드에 같은 값을 설정
    bot.challenge.secret=<임의의 문자열>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - 설정
     - 기본값
     - 설명
   * - ``bot.challenge.enabled``
     - ``false``
     - 봇 챌린지를 활성화합니다.
   * - ``bot.challenge.secret``
     - (비어 있음)
     - 통행증과 챌린지의 서명 키입니다. 비어 있으면 프로세스마다 임의의 키를 생성합니다.
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - 통행증의 유효 기간(초)입니다.
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - proof-of-work의 해시가 가져야 할 선두의 0 비트 수입니다. 1 늘어날 때마다 평균 계산량이 2배가 됩니다. 0으로 하면 proof-of-work를 수행하지 않고 브라우저의 신고 내용만 확인합니다.
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - 통행증을 요구하는 경로입니다(컨텍스트 경로 제외). 지정한 경로와 그 하위( ``/search`` 라면 ``/search/...`` )가 대상입니다. 헬스 체크( ``/api/v1/health`` , ``/api/v2/health`` )는 대상이 되지 않습니다.
   * - ``bot.challenge.exempt.ips``
     - (비어 있음)
     - 챌린지를 면제하는 클라이언트 IP입니다. 모니터링용 IP 등을 지정합니다. ``X-Forwarded-For`` 를 보내지 않는 리버스 프록시 뒤에서는 모든 클라이언트가 프록시의 IP로 보이므로 ``127.0.0.1`` 을 지정하지 마십시오.
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - 챌린지를 면제하는 User-Agent의 부분 문자열입니다(대소문자를 구분하지 않습니다).

설정을 변경한 후에는 |Fess|\ 를 재시작해 주십시오.

면제
====

다음 요청에는 통행증을 요구하지 않습니다.

- ``bot.challenge.exempt.ips`` 에 포함된 IP 주소로부터의 요청
- User-Agent가 ``bot.challenge.exempt.user.agents`` 중 하나를 포함하는 요청
- API에 대한 요청으로, 등록되어 있고 유효 기간 내인 액세스 토큰을 가진 것( :doc:`../admin/accesstoken-guide` 참조)

모니터링에서 ``/json?type=ping`` 을 사용하는 경우에는 모니터링 서버의 IP 주소를 ``bot.challenge.exempt.ips`` 에 지정하거나 액세스 토큰을 함께 보내십시오. 헬스 체크( ``/api/v1/health`` , ``/api/v2/health`` )는 통행증이 필요 없으므로 면제 설정이 필요하지 않습니다.

검색 엔진이 공개 인스턴스를 인덱싱하도록 하려면 기본값인 ``Googlebot,bingbot`` 을 남겨 두십시오. User-Agent는 위장할 수 있으므로, 이 면제는 검사 전체를 하나의 헤더로 우회할 수 있다는 것을 의미합니다.

여러 노드에서 사용하는 경우
===========================

``bot.challenge.secret`` 을 비워 두면 프로세스마다 다른 키를 사용합니다. 로드 밸런서 뒤에 여러 노드를 두는 경우에는 모든 노드에 같은 값을 설정해 주십시오. 설정하지 않으면 한 노드가 발급한 통행증을 다른 노드가 거부합니다.

``bot.challenge.secret`` 에는 ``app.cipher.key`` 와는 다른 값을 사용해 주십시오. ``app.cipher.key`` 의 기본값은 공개되어 있습니다.

테마
====

번들 ``bootstrap`` 테마는 검색 API가 ``challenge_required`` 를 반환하면 페이지를 다시 로드하여 챌린지를 통과합니다(10초에 1회까지).

독자적인 SPA 테마를 사용하는 경우에는 같은 처리가 필요합니다. 검색 API(채팅 API 포함)의 응답이 HTTP 403이고 본문이 ``{"error":"challenge_required","challenge_url":"..."}`` 일 때, 검색 페이지의 주소를 연 채로 페이지를 다시 로드하거나 ``challenge_url`` 로 이동해 주십시오.

제한 사항
=========

- 봇 챌린지는 이 구조를 상정하지 않은 클라이언트를 막기 위한 것입니다. JS를 실행하지 않는 HTTP 클라이언트나, 기본 설정 그대로 브라우저를 자동 조작하는 클라이언트는 차단됩니다.
- 이 구조를 상정하여 만들어진 스크레이퍼는 막을 수 없습니다. 챌린지를 가져와 직접 proof-of-work를 풀고 ``webdriver=false`` 와 일반 User-Agent를 보내면 통행증을 얻을 수 있습니다. 자동화의 표식을 숨긴 브라우저도 마찬가지입니다.
- 통행증은 만료 시까지 재사용할 수 있으므로, proof-of-work 계산은 요청마다가 아니라 통행증마다 1회입니다.
- 다른 오리진의 브라우저에서 API를 호출하는 클라이언트(CORS를 사용하는 위젯 등)는 ``SameSite=Lax`` Cookie가 전송되지 않으므로 항상 거부됩니다.
- 챌린지 페이지는 짧은 문구(계산 중, 확인에 실패했을 때, JavaScript를 쓸 수 없는 브라우저용)를 브라우저의 ``Accept-Language`` 헤더에서 우선순위가 가장 높은 언어(콘솔의 16개 언어 중 하나)로 표시합니다. 읽는 것은 그 첫 번째 언어뿐이어서, ``sr, ja;q=0.9`` 이면 일본어가 아니라 영어로 표시됩니다. 해당하는 언어가 없거나 헤더가 없으면 영어입니다.
- 다음 경로는 기본적으로 대상이 아닙니다.

  - ``/api/v2/suggest-words`` 와 ``/api/v2/popular-words`` : 번들 테마가 첫 화면에서 호출합니다. 첫 화면은 대상이 아니어서 처음 방문한 사용자에게는 통행증이 없으므로, 이 경로를 추가하면 추천 단어와 인기 단어가 표시되지 않습니다.
  - ``/api/v2/labels`` : 테마에 따라서는 첫 화면에서 호출합니다.
  - ``/mcp`` (MCP 서버 플러그인): MCP 클라이언트는 챌린지를 실행할 수 없습니다. 보호하려면 ``mcp.auth.mode`` 를 ``fess_token`` 으로 설정하여 액세스 토큰을 필수로 하십시오. ``/mcp`` 를 ``bot.challenge.paths`` 에 추가하는 것은 지원하지 않습니다(액세스 토큰이 있어도 HTML 챌린지 페이지가 반환됩니다).
  - ``/go/`` 와 썸네일: 필요하면 ``bot.challenge.paths`` 에 추가하십시오.

- 확실하게 막고 싶다면 앞단의 리버스 프록시나 WAF(속도 제한, 봇 대책 서비스 등)를 사용해 주십시오.

로그
====

- 활성화하면 시작 시 ``fess.log`` 에 Experimental 기능을 활성화했다는 경고를 1행 출력합니다.
- ``bot.challenge.secret`` 이 비어 있을 때는 키를 생성했다는 내용을 INFO로 1행 출력합니다.
- 거부한 요청은 DEBUG 레벨에서만 기록합니다.
