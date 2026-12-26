==================================================
Elastic Enterprise Search 또는 Kendra에서 이전하기
==================================================

들어가며
========

사이트 검색이나 사내 검색에 Elastic Enterprise Search(App Search, Workplace Search, 관리형 웹 크롤러) 또는 Amazon Kendra를 사용하고 있다면, 두 벤더 모두 이 제품들의 제공 상황이 바뀐다고 공개했습니다.
이 페이지는 그 검색을 어디로 옮길지 판단해야 하고, |Fess|\ 가 이어받을 수 있는 것과 다시 만들어야 하는 것을 알고 싶은 분을 위한 글입니다.
벤더가 공개한 날짜를 출처 링크와 함께 보여 주고, 각 제품의 구성 요소에 대응하는 |Fess|\ 의 기능을 정리한 뒤, 이전 작업의 순서를 설명합니다.

|Fess|\ 에 관한 내용은 15.10 기준입니다.
벤더 정보는 "벤더가 공개한 내용"에 실은 페이지에서 2026년 12월에 확인했습니다.
벤더의 페이지는 바뀔 수 있으므로 판단하기 전에 다시 확인하십시오.
이 페이지는 제품의 우열을 비교하지 않습니다. |Fess|\ 가 하는 일과 다시 만들어야 하는 것만 다룹니다.

벤더가 공개한 내용
==================

다음 표는 각 벤더 자신의 페이지에 적힌 내용만 정리한 것입니다.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 제품
     - 벤더 페이지의 기재 내용
   * - Elastic Enterprise Search
     - 대상은 Enterprise Search 8.x이며, App Search, Workplace Search, 관리형 크롤러(App Search Web Crawler와 Elastic Web Crawler), 관리형 커넥터를 포함합니다. 종료 공지일은 2025년 4월 15일입니다. 8.x는 2027년 1월 15일까지 유지 보수되고 2027년 7월 15일까지 지원됩니다. Elastic은 공식 지원 기간을 넘는 연장 지원은 제공할 수 없다고 밝혔습니다. Elastic은 Elasticsearch(Elastic Cloud Serverless 또는 호스팅형 9.0)를 권장하며, 관리형 크롤러에 대해서는 자체 관리형 Open Crawler를 권장합니다
   * - Amazon Kendra
     - AWS는 Amazon Kendra를 2026년 6월 30일부로 유지 관리 모드(Maintenance Mode)로 전환했으며, 2026년 7월 30일부터 신규 고객에게는 제공하지 않습니다. 유지 관리 모드 동안에도 서비스는 완전히 지원되어 기존 고객에게는 버그 수정과 보안 업데이트가 제공되지만, 새로운 기능 개발은 이루어지지 않습니다. AWS는 Amazon Bedrock Managed Knowledge Base를 권장합니다. 제공 상황 변경 페이지에도, 신규 고객에 대한 안내 위에 "End of Support Notice"라는 제목이 붙어 있는 제품 페이지에도 지원 종료일은 적혀 있지 않습니다

출처(2026년 12월에 확인):

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS 문서) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra (AWS) <https://aws.amazon.com/kendra/>`__

|Fess|\ 는 이전 대상의 후보 중 하나입니다.
벤더가 권장하는 경로도 계속 선택할 수 있습니다.
직접 운영할 수 있고 소스 코드가 공개된 검색을 원한다면 |Fess|\ 가 후보가 됩니다.

|Fess|\ 로 옮기면 무엇이 달라지는가
====================================

- |Fess|\ 는 Apache License 2.0의 오픈소스 소프트웨어이며, OpenSearch와 함께 직접 운영합니다. |Fess|\ 는 인덱스를 OpenSearch에 저장하며, 검색 엔진으로 Elasticsearch를 사용하지 않습니다
- |Fess|\ 는 기존 Elasticsearch 인덱스, App Search 엔진, Kendra 인덱스를 가져오지 않습니다. 원본 데이터를 크롤링하거나 API로 문서를 등록하여 인덱스를 다시 만듭니다
- 설정과 API가 다릅니다. 크롤링 설정, 권한 설정, 검색 API를 호출하는 클라이언트 코드를 |Fess|\ 용으로 다시 작성해야 합니다
- 기능은 일대일로 대응하지 않습니다. 뒤에서 설명하듯이 자신의 문서와 쿼리로 |Fess|\ 를 실행하여 결과를 비교하십시오

구성 요소의 대응
================

다음 표는 벤더의 페이지에 나오는 구성 요소와, 각각에 대해 사용할 |Fess|\ 의 기능을 나란히 정리한 것입니다.
역할의 대응을 보여 줄 뿐, 기능이 동등하다는 뜻은 아닙니다.

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - Elastic Enterprise Search 또는 Kendra
     - |Fess|
     - 참고할 글
   * - 웹 크롤러(App Search Web Crawler, Elastic Web Crawler, Open Crawler)
     - [크롤러] > [웹]의 웹 크롤링 설정: 시작 URL, 포함·제외할 URL 패턴, 웹 인증(BASIC, DIGEST, NTLM, 폼)
     - :doc:`guide-04`
   * - 파일과 공유 폴더, 데이터 소스로서의 Amazon S3
     - [크롤러] > [파일 시스템]의 파일 크롤링 설정. ``file:``, ``smb:``, ``smb1:``, ``ftp:`` 경로를 지원하며, ``fess-storage-s3``, ``fess-storage-gcs`` 플러그인을 사용하면 ``s3://``, ``gcs://``\ 도 지원합니다
     - :doc:`file-server-search`
   * - 관리형 커넥터, Kendra 데이터 소스 커넥터
     - 데이터 스토어 플러그인(``fess-ds-*``). 다음 절의 목록을 참조하십시오
     - :doc:`datastore-basics`
   * - Kendra 인덱스, App Search 엔진과 문서
     - |Fess|\ 가 OpenSearch에 만들어 관리하는 인덱스이므로 엔진별로 인덱스를 설계하지 않습니다. 라벨로 사용자가 소스별로 결과를 좁힐 수 있게 하고, 역할로 누가 무엇을 볼 수 있는지 제어합니다. 하나의 |Fess|\ 로 여러 조직에 서비스하려면 가상 호스트 글을 참조하십시오
     - :doc:`guide-13`
   * - API로 보내는 문서(예: Kendra ``BatchPutDocument``)
     - 관리 API의 ``PUT /api/admin/documents/bulk``
     - :doc:`guide-11`
   * - 검색 API(Kendra Query와 Retrieve, App Search 검색)
     - JSON을 반환하는 ``GET /api/v2/search``. 요청 파라미터와 응답 필드가 다르므로 클라이언트 코드를 변경해야 합니다
     - :doc:`guide-11`
   * - 패싯
     - ``/api/v2/search``\ 의 ``facet.field``, ``facet.query`` 파라미터
     - `검색 API <https://fess.codelibs.org/ko/stable/api/api-search.html>`__
   * - 쿼리 추천
     - ``GET /api/v2/suggest-words``. 단어는 크롤링한 문서, 검색어, 관리자가 등록한 단어에서 가져옵니다
     - `자동완성 API <https://fess.codelibs.org/ko/stable/api/api-suggest.html>`__
   * - 동의어(Kendra 시소러스)
     - [시스템] > [사전]의 동의어 사전. 데이터를 |Fess|\ 의 형식으로 다시 입력해야 합니다
     - `동의어 사전 <https://fess.codelibs.org/ko/stable/admin/synonym-guide.html>`__
   * - 사용자와 그룹에 의한 접근 제어
     - 크롤링 설정과 문서에 대한 역할, 그룹, 사용자. LDAP와 싱글 사인온
     - :doc:`guide-05`, :doc:`guide-15`
   * - 검색 결과를 바탕으로 한 답변 생성
     - AI 검색 모드(Experimental, 기본적으로 비활성화). 아래의 "AI 검색 기능"을 참조하십시오
     - :doc:`guide-19`

|Fess|\ 가 수집할 수 있는 데이터 소스
-------------------------------------

웹 크롤링과 파일 크롤링 외에, 15.10용으로 다음 데이터 스토어 플러그인이 공개되어 있습니다.
사용하는 소스가 이 목록에 없다면 데이터 스토어 플러그인을 직접 만들거나(:doc:`guide-17`) 관리 API로 문서를 등록할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 분류
     - 플러그인(대상)
   * - 클라우드 스토리지
     - ``fess-ds-box``\ (Box), ``fess-ds-dropbox``\ (Dropbox), ``fess-ds-gsuite``\ (Google Drive), ``fess-ds-microsoft365``\ (OneDrive, SharePoint Online, Teams 등)
   * - 협업
     - ``fess-ds-atlassian``\ (Confluence, Jira), ``fess-ds-slack``\ (Slack), ``fess-ds-notion``\ (Notion), ``fess-ds-backlog``\ (Backlog), ``fess-ds-sharepoint``\ (온프레미스 SharePoint Server)
   * - 개발 및 업무 시스템
     - ``fess-ds-git``\ (Git 리포지토리), ``fess-ds-salesforce``\ (Salesforce)
   * - 데이터
     - ``fess-ds-db``\ (JDBC로 접속할 수 있는 데이터베이스), ``fess-ds-csv``\ (CSV), ``fess-ds-json``\ (JSON), ``fess-ds-wikipedia``\ (Wikipedia 덤프)

이 목록을 현재 사용 중인 커넥터와 비교하십시오.
현재 사용 중인 모든 커넥터에 대응하는 것이 여기에 있다고 가정하지 말고, 필요한 각 플러그인의 페이지를 읽어 무엇을 수집하는지 확인하십시오.

접근 제어
=========

|Fess|\ 는 역할에 따라 검색 결과를 필터링할 수 있습니다.
문서에는 크롤링 설정의 "권한" 항목이나 문서를 등록하는 데이터에서 ``{role}name``, ``{group}name``, ``{user}name`` 같은 권한이 부여되며, 검색하면 검색하는 사용자의 권한과 일치하는 문서만 반환됩니다(로그인하지 않은 방문자는 게스트로 취급됩니다).
역할, 그룹, 사용자는 |Fess| 자체, LDAP(Active Directory 포함), 또는 OpenID Connect, SAML, SPNEGO(Kerberos), Microsoft Entra ID를 사용한 싱글 사인온에서 가져올 수 있습니다.
SMB나 로컬 파일을 크롤링할 때는 파일의 접근 권한도 역할로 가져올 수 있습니다(:doc:`file-server-search`\ 를 참조). 어떤 정보를 가져오는지는 파일 시스템에 따라 다릅니다.

데이터 소스에서 권한을 가져오는 방식은 데이터 스토어 플러그인에 따라 다르며, 아무것도 가져오지 않는 플러그인도 있습니다.
관리 화면에서 새 설정의 "권한" 항목에는 ``{role}guest``\ 가 미리 입력되어 있으며, 많은 커넥터와 파일 크롤링에서는 가져온 권한이 이 값을 대체하지 않고 추가되므로 먼저 이 항목을 확인하십시오.
사용하는 각 플러그인의 문서를 확인하고, 의존하기 전에 문서를 보면 안 되는 로그인 사용자로 테스트하는 것과 로그인하지 않고 테스트하는 것을 모두 수행하십시오.

검색 화면과 클라이언트
======================

|Fess|\ 는 테마로 렌더링되는 검색 화면을 제공하므로 그대로 사용하거나 모양을 바꿀 수 있습니다.
자체 애플리케이션이나 사이트 검색 화면을 유지하려면 거기에서 ``/api/v2/search``\ 와 관련 ``/api/v2`` 엔드포인트를 호출하십시오.
``/api/v1``\ 과 이전 JSON API는 ``fess-webapp-v1-api``, ``fess-webapp-classic-api`` 플러그인을 사용할 때만 이용할 수 있습니다.

AI 검색 기능
============

AI 검색 모드(RAG)와 시맨틱 검색은 Experimental 기능이며 기본적으로 비활성화되어 있습니다.
향후 릴리스에서 호환되지 않게 변경되거나 제거될 수 있습니다(`Experimental(실험적) 기능 <https://fess.codelibs.org/ko/stable/config/experimental-features.html>`__\ 을 참조).
AI 검색 모드에는 ``fess-llm-ollama``, ``fess-llm-openai``, ``fess-llm-gemini``, ``fess-llm-bedrock`` 중 하나의 플러그인이 필요하며, 질문과 찾은 문서의 내용은 선택한 LLM으로 전송됩니다.
AI 검색 모드는 :doc:`guide-19`\ 를, 시맨틱 검색은 :doc:`guide-18`\ 을 참조하십시오.

작업 순서
=========

1. **현재 사용하는 것을 정리합니다.** 데이터 소스, 누가 어떤 문서를 볼 수 있는지, 검색 API를 호출하는 페이지와 애플리케이션, 조정해 둔 단어(동의어, 추천)를 적어 둡니다
2. |Fess|\ **를 실행하고 데이터의 일부를 크롤링합니다.** :doc:`guide-02`\ 를 따라 진행합니다
3. **수집을 다시 구축합니다.** 소스별로 웹, 파일, 데이터 스토어 설정을 만들고 스케줄을 설정합니다. 자사 시스템에서 나오는 문서는 관리 API로 등록합니다
4. **권한을 다시 구축합니다.** 각 설정에 권한을 지정하고, 서로 다른 역할의 사용자로 로그인하여 무엇이 보이는지 확인합니다
5. **클라이언트를 옮깁니다.** 이전 검색 API를 호출하던 애플리케이션이나 페이지가 ``/api/v2/search``\ 를 호출하도록 바꾸거나, |Fess| 검색 화면으로 전환합니다
6. **비교합니다.** 사용자가 가장 많이 입력하는 쿼리를 두 시스템에서 실행하여 결과를 확인합니다. :doc:`guide-08`\ 에서는 검색 결과가 0건인 검색어를 찾아 동의어와 키 매치로 고치는 방법을 설명합니다
7. **전환하고 종료합니다.** 진입점을 |Fess|\ 로 전환하고, 만족할 때까지 이전 시스템을 유지한 다음 종료합니다. Elastic Enterprise Search의 경우 위에 적은 지원 종료일 전에 이를 계획하십시오

이전을 결정하기 전에 다음을 확인하십시오.

- 사용하는 소스를 |Fess|\ 의 크롤링과 데이터 스토어 플러그인이 지원하는지, 또는 플러그인이나 API로 지원할 수 있는지
- |Fess|\ 와 OpenSearch를 직접 운영할 수 있는지(:doc:`guide-10`\ 과 :doc:`guide-14`)
- 의존하고 있는 권한을 |Fess|\ 에서 재현할 수 있는지

|Fess|\ 를 다른 종류의 검색 솔루션과 비교한 내용은 :doc:`comparison`\ 을 읽어 보십시오.

참고 자료
=========

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS 문서) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `데이터스토어 커넥터 개요 <https://fess.codelibs.org/ko/stable/config/datastore/ds-overview.html>`__
- `역할 기반 검색 설정 <https://fess.codelibs.org/ko/stable/config/security-role.html>`__
- `API 개요 <https://fess.codelibs.org/ko/stable/api/api-overview.html>`__
- `Documents API <https://fess.codelibs.org/ko/stable/api/admin/api-admin-documents.html>`__
- `검색 엔진 종류 <https://fess.codelibs.org/ko/stable/config/search-engine-type.html>`__
