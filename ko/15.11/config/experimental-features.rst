.. _experimental-features:

===========================
Experimental(실험적) 기능
===========================

Experimental 기능은 향후 호환되지 않게 변경되거나 제거될 수 있는 기능입니다. 이 기능이 만든 인덱스나 필드의 데이터 마이그레이션은 보장하지 않습니다. 변경, 제거, 정식 기능으로의 전환은 릴리스 노트와 ``UPGRADING.md`` 를 통해 알립니다. 문제가 있으면 포럼 등을 통해 알려 주십시오.

취급 방식
===========

- Experimental 기능은 기본적으로 모두 비활성화되어 있습니다. 활성화하지 않는 한 동작은 바뀌지 않습니다.
- 정식 기능이 되면 Experimental 표시를 제거하고 릴리스 노트에서 알립니다.
- 제거하는 경우에는 릴리스 노트와 ``UPGRADING.md`` 에 기재합니다. 사전 지원 중단 예고 기간이 없을 수 있습니다.

대상 기능
===========

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - 기능
     - 추가된 버전
     - 활성화 설정
     - 문서
   * - 패스키(WebAuthn) 로그인
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - OpenSearch 세션 저장소
     - 15.10
     - 환경 변수 ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - 유사 문서 API
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - AI 요약
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary`, :doc:`../api/api-summary`
   * - 봇 챌린지
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - 사용자 태그
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide`, :doc:`../api/api-tag`
   * - 시맨틱 검색
     - 15.8
     - ``keyword`` 이외의 ``rank.fusion.mode``
     - :doc:`search-semantic`
   * - Rank Fusion의 ``fusion`` 모드
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - 콘텐츠 청킹
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - AI 검색 모드(RAG)
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`, :doc:`../api/api-chat`

시맨틱 검색을 사용하는 플러그인( ``fess-webapp-multimodal`` 등)은 Experimental 기능을 사용하게 됩니다.

데이터 스토어 커넥터 중에도 Experimental 인 것이 있습니다. :doc:`datastore/ds-support-matrix` 표의 "Experimental" 열을 참조하십시오. :doc:`datastore/ds-salesforce` 의 ``auth_type=oauth_client_credentials`` 와 :doc:`datastore/ds-atlassian` 의 권한 동기화도 Experimental 입니다. 이들은 시작 시 경고를 출력하지 않습니다.

15.10까지 Experimental이었던 검색 엔진 측에서의 Rank Fusion( ``rank.fusion.engine.enabled`` )은 더 이상 Experimental이 아닙니다. ``rank.fusion.mode=hybrid`` 입니다(:ref:`rank-fusion-mode` 참조).

시작 시 로그
==============

활성화된 Experimental 기능이 있으면 |Fess| 를 시작할 때 기능마다 경고 한 줄을 ``fess.log`` 에 출력합니다::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

연락처
========

- 포럼: https://discuss.codelibs.org/c/FessEN/
- GitHub Issues: https://github.com/codelibs/fess/issues
