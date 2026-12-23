===========
UI 설정 API
===========

개요
====

UI 설정 API 는 싱글 페이지 애플리케이션 (SPA) 이 필요로 하는 초기 설정 (테마, 기능 플래그, 페이지네이션 상한, CSRF 가 필요한 경우 새 CSRF 토큰) 을 반환합니다.
이 엔드포인트는 로그인 전에 익명으로 호출됩니다.

공통 응답 엔벨로프 및 오류 모델에 대해서는 :doc:`api-overview` 를 참조하십시오.

UI 설정 가져오기
================

요청
----

==================  ====================================================
HTTP 메서드          GET
엔드포인트           ``/api/v2/ui/config``
==================  ====================================================

SPA 가 필요로 하는 초기 설정을 반환합니다.

응답
----

성공 시 (HTTP 200, UiConfigResponse) 에는 다음과 같은 공통 엔벨로프 형식의 응답이 반환됩니다 (일부 발췌).

.. code-block:: json

    {
      "response": {
        "status": 0,
        "site_name": "Fess",
        "login_required": false,
        "locales": ["en", "ja"],
        "ui_locale": "ja",
        "default_label_values": [],
        "default_sort": "",
        "theme": {
          "name": "default",
          "display_name": "Default Theme",
          "version": "1.0.0",
          "supported_locales": ["en", "ja"]
        },
        "theme_settings": {},
        "features": {
          "user_favorite": false,
          "search_history": true,
          "search_export": false,
          "similar_documents": false,
          "collapse_type": "none",
          "user_tag": false,
          "popular_word": true,
          "suggest_search_log": true,
          "suggest_documents": true,
          "login_required": false,
          "eoled": false,
          "development_mode": false,
          "search_log_enabled": true,
          "thumbnail_enabled": true,
          "display_label_type": false,
          "clipboard_copy_icon": true,
          "eol_link": "",
          "installation_link": "https://fess.codelibs.org/15.11/install/",
          "login_link": true,
          "sso_enabled": false,
          "osdd_link": true,
          "rag_chat_enabled": false,
          "ai_summary_enabled": false,
          "ai_summary_rate_limit_notice": true,
          "passkey_enabled": false
        },
        "result_link_schemes": ["http", "https", "ftp", "ftps", "file", "smb", "smb1", "storage", "s3", "gcs"],
        "page_size_default": 20,
        "page_size_max": 100,
        "sort_options": [
          {"value": "", "label_key": "labels.search_result_sort_score_desc"}
        ],
        "num_options": [10, 20, 30, 40, 50, 100],
        "lang_options": [
          {"value": "all", "label_key": "labels.searchoptions_all_langs"},
          {"value": "ja", "label_key": "labels.lang_ja"}
        ],
        "label_options": [],
        "notifications": {
          "search_top": "",
          "advance_search": "",
          "login": ""
        },
        "facet_views": [],
        "facet_fields": ["label"],
        "filetype_options": [
          {"value": "html", "label_key": "labels.facet_filetype_html"}
        ],
        "csrf_required": true,
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f"
      }
    }

``response`` 의 각 요소에 대해서는 다음과 같습니다. 모든 필드는 필수입니다.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: 응답 정보
   :header-rows: 1
   :widths: 25 15 60

   * - 필드
     - 타입
     - 설명
   * - ``site_name``
     - string
     - 사이트 이름. 활성 테마가 매니페스트를 포함하는 경우 해당 표시 이름( ``display_name`` )이며, 그렇지 않으면 ``Fess`` 입니다.
   * - ``login_required``
     - boolean
     - 로그인이 필요한지 여부.
   * - ``locales``
     - string[]
     - 사용 가능한 로케일 배열.
   * - ``ui_locale``
     - string
     - 검색 화면을 표시하는 언어를 BCP 47 태그 (예: ``ja`` , ``pt-BR`` ) 로 나타낸 값. 요청 파라미터 ``browser_lang`` (지정하면 세션에 기억됨), 세션, ``Accept-Language`` 헤더 순으로 결정됩니다. 결정할 수 없으면 빈 문자열입니다. 검색 언어 목록인 ``locales`` 와는 별개입니다. 요청 파라미터도 세션도 ``Accept-Language`` 헤더도 없으면 서버의 기본 로케일입니다.
   * - ``default_label_values``
     - string[]
     - 검색 화면이 미리 선택하는 라벨 값. 현재 사용자에 대해, 관리 화면 "시스템" → "일반"의 "기본 라벨 값"에서 역할이나 그룹별 지정을 포함하여 해당하는 값을 반환합니다. ``label_options`` 가 비어 있으면 빈 배열입니다. ``/api/v2/search`` 는 이 값을 적용하지 않습니다.
   * - ``default_sort``
     - string
     - 검색 화면이 미리 선택하는 정렬 값. 현재 사용자에 대해, 같은 페이지의 "기본 정렬 값"에서 해당하는 값을 반환합니다. 해당하는 값이 없으면 빈 문자열입니다. ``/api/v2/search`` 는 이 값을 적용하지 않습니다.
   * - ``theme``
     - object
     - 활성 테마 디스크립터. 자세한 내용은 아래 표를 참조하십시오.
   * - ``theme_settings``
     - object
     - 관리 화면 "시스템" → "일반"의 "테마 설정" 내용입니다. 키에서 문자열 값으로의 평면 객체이며, 설정이 없으면 ``{}`` 입니다. 자세한 내용은 아래의 ``theme_settings`` 를 참조하십시오.
   * - ``features``
     - object
     - 기능 플래그. 자세한 내용은 아래 표를 참조하십시오.
   * - ``result_link_schemes``
     - string[]
     - 검색 결과 링크와 ``/go/`` 리다이렉트가 사용할 수 있는 URL 스킴(소문자, 콜론 없음)입니다. ``fess_config.properties`` 의 ``search.result.link.schemes`` 값이며, 값이 비어 있으면 빈 배열입니다( :ref:`search-result-link-schemes` 참조).
   * - ``page_size_default``
     - integer
     - 기본 페이지 크기.
   * - ``page_size_max``
     - integer
     - 페이지 크기의 최대값.
   * - ``sort_options``
     - object[]
     - 검색 UI 용 정렬 옵션. 자세한 내용은 아래 표를 참조하십시오.
   * - ``num_options``
     - integer[]
     - 선택 가능한 페이지 크기 배열. ``page_size_max`` 를 초과하지 않는 값으로 좁혀집니다.
   * - ``lang_options``
     - object[]
     - 언어 필터 옵션. 자세한 내용은 아래 표를 참조하십시오.
   * - ``label_options``
     - object[]
     - 설정된 라벨 옵션. 자세한 내용은 아래 표를 참조하십시오.
   * - ``notifications``
     - object
     - 특정 뷰 상단에 표시할 HTML 알림 스니펫. 자세한 내용은 아래 표를 참조하십시오.
   * - ``facet_views``
     - object[]
     - 설정된 패싯 쿼리 뷰 그룹. 자세한 내용은 아래 표를 참조하십시오.
   * - ``facet_fields``
     - string[]
     - ``query.facet.fields`` 에 지정한 필드 중 검색에서 패싯에 사용할 수 있는 필드의 배열입니다. 기본 제공되지 않는 필드는 ``query.additional.facet.fields`` 에도 지정해야 합니다. 최대 ``api.param.max.array.size`` 개(기본값 100)입니다. 해당 필드가 없으면 빈 배열입니다.
   * - ``filetype_options``
     - object[]
     - 고급 검색 폼용 파일 타입 패싯 옵션. 자세한 내용은 아래 표를 참조하십시오.
   * - ``csrf_required``
     - boolean
     - CSRF 토큰이 필요한지 여부.
   * - ``csrf_token``
     - string
     - ``csrf_required`` 가 ``false`` 인 경우 빈 문자열, 그 외에는 현재 세션에 연결된 새 토큰.

theme
~~~~~

``theme`` 는 항상 존재하지만, 요청에 커스텀 테마가 연결되지 않은 경우 빈 객체가 됩니다.
매니페스트 유래 키 ( ``display_name`` / ``version`` / ``supported_locales`` ) 는 활성 테마가 매니페스트를 포함하는 경우에만 존재합니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: theme
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``name``
     - string
     - 테마 이름.
   * - ``display_name``
     - string
     - 테마 표시 이름.
   * - ``version``
     - string
     - 테마 버전.
   * - ``supported_locales``
     - string[]
     - 테마가 지원하는 로케일 배열.

theme_settings
~~~~~~~~~~~~~~

관리자가 관리 화면 "시스템" → "일반"의 "테마 설정"(시스템 속성 ``theme.settings`` )에 입력한 설정을 키에서 문자열 값으로의 평면 객체로 반환합니다. |Fess| 는 내용을 해석하지 않으며, 키와 그 의미는 활성 테마가 정합니다. 설정이 없으면 빈 객체입니다.

.. code-block:: json

    "theme_settings": {
      "filesearch.roots": "smb://server/share/Documents/|file:/data/docs/"
    }

- 키는 ``[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`` 에 일치하며 ``__proto__`` , ``constructor`` , ``prototype`` 이 아닙니다.
- 값은 1000자 이내이며 제어 문자를 포함하지 않습니다.
- 반환되는 것은 유효한 항목뿐이며, 저장된 순서대로 최대 100건입니다. 같은 키가 여러 개 있으면 뒤의 줄의 값입니다.
- 이 엔드포인트는 "로그인 필요"가 활성화되어 있어도 로그인하지 않고 호출할 수 있습니다. 이 경우 로그인하지 않은 호출자에게는 빈 객체를 반환합니다.
- 값은 검색 화면을 사용하는 모든 사용자에게 보이므로 비밀 정보를 넣지 마십시오. 테마는 값을 데이터로만 취급해야 하며, HTML로 삽입하거나 링크 또는 리디렉션의 이동 대상으로 사용해서는 안 됩니다.

features
~~~~~~~~

모든 필드가 필수입니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: features
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``user_favorite``
     - boolean
     - 사용자 즐겨찾기 기능이 활성화되어 있는지 여부.
   * - ``search_history``
     - boolean
     - 검색 기록( ``GET /api/v2/search-history`` )을 사용할 수 있는지 여부( ``search.history.enabled`` 와 검색 로그가 모두 활성화된 경우 ``true`` ).
   * - ``search_export``
     - boolean
     - 검색 결과 내보내기( ``GET /api/v2/documents/export`` )가 활성화되어 있는지 여부( ``api.search.export`` ).
   * - ``similar_documents``
     - boolean
     - 유사 문서 API( ``GET /api/v2/documents/{docId}/similar`` )가 활성화되어 있는지 여부( ``api.search.similar`` ). ``search_engine.type`` 이 ``vanilla`` , ``aws`` , ``cloud`` 인 경우에는 항상 ``false`` 입니다.
   * - ``collapse_type``
     - string
     - 검색 결과를 무엇을 기준으로 접는지( ``result.collapsed`` ). ``none`` , ``minhash`` (유사한 콘텐츠), ``host`` 중 하나입니다.
   * - ``user_tag``
     - boolean
     - 사용자별 태그가 활성화되어 있는지 여부( ``user.tag.enabled`` ). 활성화되어 있으면 태그 엔드포인트( ``/api/v2/tags`` , ``/api/v2/documents/{docId}/tags`` )가 응답하고 검색 히트에 ``tags`` 가 포함됩니다.
   * - ``popular_word``
     - boolean
     - 인기 검색어 기능이 활성화되어 있는지 여부.
   * - ``suggest_search_log``
     - boolean
     - 검색 로그 기반 추천이 활성화되어 있는지 여부.
   * - ``suggest_documents``
     - boolean
     - 문서 기반 추천이 활성화되어 있는지 여부.
   * - ``login_required``
     - boolean
     - 로그인이 필요한지 여부.
   * - ``eoled``
     - boolean
     - 이 |Fess| 빌드가 EOL 에 도달했는지 여부.
   * - ``development_mode``
     - boolean
     - 항상 ``false`` 입니다. 내장(개발용) 검색 엔진을 사용 중임을 나타내는 항목이었으나, 15.9 에서 해당 구성이 없어졌습니다.
   * - ``search_log_enabled``
     - boolean
     - 검색 로그가 활성화되어 있는지 여부.
   * - ``thumbnail_enabled``
     - boolean
     - 썸네일이 활성화되어 있는지 여부.
   * - ``display_label_type``
     - boolean
     - 라벨이 1개 이상 설정되어 있을 때 ``true`` 가 됩니다.
   * - ``clipboard_copy_icon``
     - boolean
     - 클립보드 복사 아이콘을 표시할지 여부.
   * - ``eol_link``
     - string
     - 결정된 EOL 정보 URL. EOL 이 아니거나 결정할 수 없을 때는 빈 문자열입니다.
   * - ``installation_link``
     - string
     - 결정된 설치 가이드 URL. 결정할 수 없을 때는 빈 문자열입니다.
   * - ``login_link``
     - boolean 또는 string
     - 로그인 링크를 표시해야 하는지 여부 (관리 화면 "시스템" → "일반"의 "로그인 링크 표시"). 이 링크가 활성화되어 있고 SSO 로 로그인하는 구성 (아래 ``sso_enabled`` 가 ``true`` ) 이면, boolean 대신 페이지의 기본 URL 에 대한 상대 URL 인 문자열 ``"sso/"`` 가 반환됩니다.
   * - ``sso_enabled``
     - boolean
     - ``sso.type`` 이 설정되어 있고 이를 처리하는 ``fess-sso-*`` 플러그인이 설치되어 있으면 ``true`` 입니다.
   * - ``osdd_link``
     - boolean
     - OpenSearch 설명 문서 ( ``osdd`` ) 를 제공하고 있으면 ``true`` 입니다 ( ``osdd.link.enabled`` . ``auto`` 에서는 SSO 사용 시 제공되지 않습니다).
   * - ``rag_chat_enabled``
     - boolean
     - RAG 채팅 기능이 사용 가능한지 여부.
   * - ``ai_summary_enabled``
     - boolean
     - AI 요약( ``POST /api/v2/search/summary`` )을 사용할 수 있는지 여부. ``rag.summary.enabled`` 가 ``true`` 이고 LLM 을 사용할 수 있을 때 ``true`` 입니다. ``rag.chat.enabled`` 에는 의존하지 않습니다( :doc:`api-summary` 참조).
   * - ``ai_summary_rate_limit_notice``
     - boolean
     - AI 요약이 속도 제한에 걸렸을 때(LLM 에 의한 것이든 ``api.summary.rate.limit.per.user.per.minute`` 에 의한 것이든), 요약을 숨기기만 하지 않고 사용할 수 없음을 테마가 표시하는지 여부. ``rag.summary.rate.limit.notice.enabled`` (기본값은 ``true`` )로 정해집니다( :doc:`api-summary` 참조).
   * - ``passkey_enabled``
     - boolean
     - 패스키(WebAuthn) 로그인을 사용할 수 있는지 여부입니다. ``passkey.enabled`` 가 ``true`` 이고 ``passkey.rp.id`` 와 ``passkey.origins`` 에 사용 가능한 값이 있으면 ``true`` 입니다. ``false`` 인 동안에는 ``/api/v2/auth/passkey`` 아래의 모든 엔드포인트가 ``404`` 를 반환합니다( :doc:`../config/security-passkey` 참조).

sort_options
~~~~~~~~~~~~

검색 UI 용 정렬 옵션 배열입니다.
각 요소는 ``value`` 와 ``label_key`` 를 가집니다.
``click_count.*`` 항목은 검색 로그가 활성화된 경우에만, ``favorite_count.*`` 항목은 사용자 즐겨찾기가 활성화된 경우에만 존재합니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: sort_options 요소
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``value``
     - string
     - 정렬 값.
   * - ``label_key``
     - string
     - 라벨 키.

num_options
~~~~~~~~~~~

선택 가능한 페이지 크기의 정수 배열입니다. ``page_size_max`` 를 초과하지 않는 값으로 좁혀집니다.

lang_options
~~~~~~~~~~~~

언어 필터 옵션 배열입니다.
각 요소는 ``value`` 와 ``label_key`` 를 가집니다.
첫 번째 요소는 ``all`` 센티넬이며, 이후 지원 언어 코드별로 1항목씩 나열됩니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: lang_options 요소
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``value``
     - string
     - 언어 값.
   * - ``label_key``
     - string
     - 라벨 키.

label_options
~~~~~~~~~~~~~

설정된 라벨 옵션 배열입니다. 라벨이 미정의인 경우 빈 배열이 됩니다.
각 요소는 ``value`` 와 ``name`` 을 가집니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: label_options 요소
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``value``
     - string
     - 라벨 값.
   * - ``name``
     - string
     - 라벨 이름.

notifications
~~~~~~~~~~~~~

특정 뷰 상단에 표시할 HTML 알림 스니펫입니다. 빈 문자열은 해당 뷰에 알림이 없음을 의미합니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: notifications
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``search_top``
     - string
     - 검색 상단에 표시할 알림.
   * - ``advance_search``
     - string
     - 고급 검색에 표시할 알림.
   * - ``login``
     - string
     - 로그인에 표시할 알림.

facet_views
~~~~~~~~~~~

설정된 패싯 쿼리 뷰 그룹 배열입니다. 미정의인 경우 빈 배열이 됩니다.
각 요소는 ``group_name`` 과 ``queries`` 를 가집니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: facet_views 요소
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``group_name``
     - string
     - 그룹 이름.
   * - ``queries``
     - object[]
     - 해당 그룹의 패싯 쿼리 배열. 각 요소는 ``label_key`` (string) 와 ``value`` (string) 를 가집니다.

filetype_options
~~~~~~~~~~~~~~~~

고급 검색 폼용 파일 타입 패싯 옵션 배열입니다.
각 요소는 ``value`` 와 ``label_key`` 를 가집니다.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: filetype_options 요소
   :header-rows: 1
   :widths: 28 15 57

   * - 필드
     - 타입
     - 설명
   * - ``value``
     - string
     - 파일 타입 값.
   * - ``label_key``
     - string
     - 라벨 키.

오류 응답
---------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: 오류 응답
   :header-rows: 1
   :widths: 25 75

   * - 상태 코드
     - 설명
   * - 400 Bad Request
     - 디코딩할 수 없는 요청 파라미터 (예: ``?q=%ff``)가 지정된 경우. ``error.code`` 는 ``invalid_request`` 입니다.
   * - 405 Method Not Allowed
     - 지원되지 않는 HTTP 메서드가 지정된 경우.
   * - 500 Internal Server Error
     - 서버 내부 오류가 발생한 경우.
