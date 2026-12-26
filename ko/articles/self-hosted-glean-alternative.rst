========================
Glean의 셀프 호스팅 대안
========================

들어가며
========

이 페이지는 직접 호스팅하고 운영할 수 있는 Glean 대안을 찾는 분을 위한 글입니다.
|Fess|\ 는 Apache License 2.0의 오픈소스 엔터프라이즈 검색 서버입니다.
이 페이지에서는 Glean의 공식 페이지에 적힌 내용, 같은 용도에 사용할 수 있는 |Fess|\ 의 기능, |Fess|\ 가 제공하지 않는 것을 설명합니다.

|Fess|\ 에 관한 내용은 15.10 기준입니다.
Glean에 관한 정보는 2026년 12월에 "참고 자료"에 실은 페이지에서 확인했습니다.
벤더의 페이지는 바뀔 수 있으므로 판단하기 전에 다시 확인하십시오.
이 페이지는 제품의 순위를 매기지 않습니다. Glean은 해당 권리자의 상표이며, |Fess| 프로젝트는 Glean과 제휴 관계에 있지 않습니다.

Glean의 공식 페이지에 적힌 내용
===============================

다음 표는 Glean의 공식 페이지에 적힌 내용만 정리한 것입니다.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - 관점
     - Glean 페이지의 기재 내용
   * - 제공 형태
     - 두 가지 형태가 있습니다. "Glean Hosted"에서는 Glean이 GCP에서 서비스를 운영합니다. "Customer Hosted"에서는 고객의 GCP 또는 AWS 환경에서 실행되며, 이 경우에도 Glean이 관리형 서비스로 운영합니다
   * - 커넥터
     - 기본 제공 커넥터가 275개 이상이며, 커스텀 커넥터나 MCP 서버 등 데이터 소스를 추가하는 다른 방법도 있습니다
   * - 권한
     - 커넥터가 각 데이터 소스에서 권한을 가져오며, 검색 결과는 연결된 애플리케이션에 설정된 권한을 따릅니다
   * - LLM
     - OpenAI, Google, Anthropic, Amazon 등의 모델을 자체 키 또는 Glean의 키로 사용합니다. 사용할 수 있는지 여부는 제공 형태에 따라 다릅니다

|Fess|\ 와의 차이
=================

- |Fess|\ 는 OpenSearch와 함께 직접 설치하여 운영하는 소프트웨어입니다. 자체 서버나 자체 클라우드 계정에서 실행하며, Docker, Linux(ZIP·RPM·DEB), Windows(ZIP)에 설치할 수 있습니다
- 소스 코드가 공개되어 있으며, 라이선스 비용은 들지 않습니다. 비용은 서버와 운영 공수입니다
- 인덱스는 직접 운영하는 OpenSearch에 저장됩니다. LLM이나 임베딩에 외부 서비스를 사용하는 경우 질문과 문서 본문이 해당 서비스로 전송됩니다

구성 요소의 대응
================

다음 표는 역할의 대응을 보여 줄 뿐, 기능이 동등하다는 뜻은 아닙니다.

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - 필요한 것
     - |Fess|\ 의 경우
     - 참고할 글
   * - 웹 사이트와 파일 서버
     - 웹 크롤링과 파일 크롤링(HTTP/HTTPS, ``file``, ``smb``, ``smb1``, ``ftp``). 스토리지 플러그인을 사용하면 ``s3://``\ 와 ``gcs://``\ 도 대상이 됩니다
     - :doc:`file-server-search`
   * - SaaS와 데이터베이스
     - 데이터스토어 플러그인(``fess-ds-*``). 아래 목록을 참조하십시오
     - :doc:`datastore-basics`
   * - 권한에 따른 검색 결과
     - 역할·그룹·사용자 단위로 제어하며, LDAP와 싱글 사인온(OpenID Connect, SAML, SPNEGO, Microsoft Entra ID)에 대응합니다
     - :doc:`guide-05`, :doc:`guide-15`
   * - 검색 결과를 바탕으로 한 답변 생성
     - Ollama, OpenAI, Gemini, Amazon Bedrock을 사용하는 AI 검색 모드(RAG). Experimental 기능이며, 기본적으로 비활성화되어 있습니다
     - :doc:`guide-19`
   * - AI 에이전트에서의 검색
     - MCP 서버 플러그인(``fess-webapp-mcp``)으로 AI 에이전트가 |Fess|\ 를 검색할 수 있습니다
     - :doc:`guide-20`
   * - 검색 화면과 API
     - 테마 기반의 검색 화면과 ``/api/v2`` API
     - :doc:`guide-11`

15.10용으로는 다음 데이터스토어 플러그인이 공개되어 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 분류
     - 플러그인(대상)
   * - 클라우드 스토리지
     - ``fess-ds-box``\ (Box), ``fess-ds-dropbox``\ (Dropbox), ``fess-ds-gsuite``\ (Google 드라이브), ``fess-ds-microsoft365``\ (OneDrive, SharePoint Online, Teams 등)
   * - 협업
     - ``fess-ds-atlassian``\ (Confluence, Jira), ``fess-ds-slack``\ (Slack), ``fess-ds-notion``\ (Notion), ``fess-ds-backlog``\ (Backlog), ``fess-ds-sharepoint``\ (온프레미스 SharePoint Server)
   * - 개발·업무 시스템
     - ``fess-ds-git``\ (Git 저장소), ``fess-ds-salesforce``\ (Salesforce)
   * - 데이터
     - ``fess-ds-db``\ (JDBC로 접속할 수 있는 데이터베이스), ``fess-ds-csv``\ (CSV), ``fess-ds-json``\ (JSON), ``fess-ds-wikipedia``\ (Wikipedia 덤프)

|Fess|\ 가 제공하지 않는 것
===========================

|Fess|\ 를 대체 수단으로 선택하기 전에 다음 사항을 확인하십시오.

- **같은 범위의 커넥터.** 위 목록은 Glean이 밝힌 것보다 훨씬 적습니다. 목록에 없는 데이터 소스는 데이터스토어 플러그인을 직접 만들거나(:doc:`guide-17`) 관리 API로 문서를 등록합니다
- **에이전트 작성 기능.** |Fess|\ 는 검색과 AI 검색 모드를 제공합니다. 업무 워크플로를 에이전트로 만들거나 실행하지는 않습니다
- **데이터 소스에 대한 실시간 조회.** |Fess|\ 는 자신이 구축한 인덱스를 검색하므로 변경 사항은 다음 크롤링 이후에 반영됩니다
- **프로젝트가 대신 운영해 주는 서비스.** |Fess|\ 와 OpenSearch는 직접 운영합니다. 상용 지원은 `상용 지원 <https://fess.codelibs.org/ko/support-services.html>`__\ 에서 안내하고 있습니다
- **모든 데이터 소스에 대한 권한의 자동 매핑.** 권한을 가져오는 방식은 데이터스토어 플러그인에 따라 다르며, 아무것도 가져오지 않는 플러그인도 있습니다. 새 설정의 "권한" 항목에는 ``{role}guest``\ 가 미리 입력되어 있으므로 이를 검토하고, 문서를 보면 안 되는 사용자로 테스트하십시오

|Fess|\ 가 후보가 되는 경우
===========================

다음에 해당하면 |Fess|\ 가 후보가 됩니다.

- 검색 시스템을 직접 운영하고 인덱스를 자체 환경에 두고 싶다
- 데이터가 주로 웹 사이트와 파일 서버, 또는 데이터스토어 플러그인이 지원하는 소스에 있다
- 필요한 것은 검색 자체이며, 답변 생성은 선택적인 추가 기능이면 된다

많은 SaaS 커넥터와 에이전트 기능이 개발 없이 필요하고, 운영을 벤더에 맡기고 싶다면 관리형 제품이 더 적합합니다.

자신의 데이터로 사용해 보기
===========================

:doc:`guide-02`\ 의 절차로 |Fess|\ 를 Docker로 기동하고, 데이터의 일부를 크롤링한 다음 다음 사항을 확인합니다.

- 예상한 문서가 인덱싱되었는지
- 사용자가 검색하는 단어로 원하는 문서가 상위에 나오는지
- 권한이 없는 사용자가 제한된 문서를 찾을 수 없는지

|Fess|\ 를 다른 종류의 검색 솔루션과 비교한 내용은 :doc:`comparison`\ 을 읽어 보십시오.

참고 자료
=========

- `Glean의 제공 형태(영어) <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `Glean 커넥터 개요(영어) <https://docs.glean.com/connectors/about>`__
- `Glean 커넥터 목록(영어) <https://www.glean.com/platform/connectors>`__
- `Glean의 LLM(영어) <https://docs.glean.com/administration/llms>`__
- `데이터스토어 커넥터 개요 <https://fess.codelibs.org/ko/stable/config/datastore/ds-overview.html>`__
- `역할 기반 검색 설정 <https://fess.codelibs.org/ko/stable/config/security-role.html>`__
- `Experimental(실험적) 기능 <https://fess.codelibs.org/ko/stable/config/experimental-features.html>`__
