==========================================
커넥터 지원 현황 (권한, 증분 크롤링, 삭제)
==========================================

|Fess| 15.11의 데이터 스토어 커넥터가 원본의 권한, 증분 크롤링, 삭제를 어떻게 처리하는지 정리한 목록입니다.
파라미터와 자세한 조건은 표의 커넥터 이름을 눌러 각 페이지를 참조하십시오.

"권한" 항목과 role=의 관계
==========================

- 데이터 스토어 설정의 "권한" 항목에 지정한 권한이 그 설정으로 색인하는 문서의 권한이 됩니다.
  새로 만드는 화면에는 ``{role}guest`` 가 미리 입력되어 있습니다. 이는 로그인하지 않은 사용자의 검색에 문서를 표시하는 권한입니다.
- 원본의 권한을 반영하려면 스크립트에 ``role=`` 행을 지정합니다 (예: ``role=file.roles``).
  ``role=`` 을 지정하면 문서의 권한은 "권한" 항목의 값이 아니라 그 행의 값이 됩니다.
- 아래 표의 "권한 항목"이 "합류"이면 커넥터가 "권한" 항목의 값을 원본의 권한에 더합니다.
  원본의 권한만으로 제한하려면 ``{role}guest`` 를 삭제하십시오. 남겨 두면 원본에서 비공개인 문서도 로그인하지 않은 사용자의 검색에 표시됩니다.
- "대체"이면 ``role=`` 을 지정했을 때 "권한" 항목의 값은 사용되지 않습니다.
- ``role=`` 행이 없으면 "권한" 항목의 값만 사용됩니다 (변수가 "자동"인 커넥터는 제외).
- 사용자 이름과 그룹 이름은 |Fess| 에 로그인한 사용자의 이름 및 그룹과 일치해야 합니다.

원본 권한의 반영
================

원본의 권한을 문서에 반영할 수 있는 커넥터입니다.

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - 커넥터
     - 변수
     - 반영되는 권한
     - 반영되지 않는 것
     - 권한 항목
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - 소유자, 파일과 상위 폴더의 공동 작업자 (수락한 사용자, 업로더 제외). ``company_shared_link_role`` 을 지정하면 회사 내 공유 링크도 반영
     - 그룹 구성원으로의 전개, 그룹 이름 (그룹은 ID와 로그인 이름으로 지정), 회사 내 링크 이외의 공유 링크
     - 합류
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - 구성원의 파일은 해당 구성원. 팀 폴더는 기본적으로 폴더 구성원 (그룹은 전개), ``use_team_folder_members=false`` 이면 팀 전원. ``basic_plan`` 은 ``default_permissions`` 만
     - 공유 링크와 공유 설정, 팀 폴더 안 하위 폴더의 제한, 팀 외부 사용자
     - 대체
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - 소유자, 사용자, 그룹 (메일 주소), 도메인, 검색으로 찾을 수 있는 전체 공개 (게스트). 권한이 없는 파일은 ``default_permissions`` 를 사용하고, 지정하지 않으면 색인하지 않음. 크롤링 대상 중 공유할 수 있는 사용자가 없는 내 드라이브 파일은 소유자와 그 파일을 나열한 사용자만 부여
     - 그룹 구성원으로의 전개, 링크를 아는 사람만 열 수 있는 공유
     - 대체
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - 파일별 사용자와 그룹, 드라이브 소유자 (그룹 드라이브는 모든 파일에 그 그룹), 조직 내 링크 (그룹 ``EVERYONE_IN_TENANT``)
     - SharePoint 사이트 그룹, 익명 링크, 앱에 부여한 권한
     - 합류
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - 전자 필기장을 소유한 사용자 또는 그룹. 사이트의 전자 필기장은 ``default_permissions`` 만
     - 전자 필기장과 섹션의 공유 설정
     - 합류
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - 채널 구성원 (공유 채널은 공유된 팀의 구성원 포함). ``chat_id`` 는 색인하는 기록 전체를 볼 수 있는 채팅 구성원
     - 첨부 파일 자체의 권한 (메시지의 권한을 사용)
     - 합류
   * - :doc:`SharePoint 문서 라이브러리 <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - 라이브러리 루트의 사용자와 그룹 (색인하는 것은 라이브러리 정보)
     - SharePoint 사이트 그룹
     - 합류
   * - :doc:`SharePoint 목록 및 페이지 <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - ``default_permissions`` 에 지정한 값만
     - 사이트, 목록, 항목, 페이지에 설정된 권한
     - 합류
   * - :doc:`Outlook 메일 <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - 사서함 소유자
     - 대리인과 폴더 공유. 게스트 권한이 지정되어 있으면 크롤링을 중단
     - 합류
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - 자동 (``role=`` 불필요)
     - 목록 항목과 파일별 사용자와 그룹 (SharePoint 그룹은 전개). "항목 보기"를 포함하는 사용자 지정 권한 수준도 반영
     - 항목을 읽을 수 없는 권한 수준만 있는 할당 (제한된 액세스만 있는 경우 등), Windows와 ``membership`` 이외의 클레임
     - 합류
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       ``permission_sync=true`` 필요
     - 비공개 채널의 구성원 (메일 주소). ``include_private=true`` 일 때 대상이 됨
     - 공개 채널의 구성원 (공개 채널은 "권한" 항목과 ``default_permissions`` 만), 사용자 그룹, 메일 주소가 없는 구성원
     - 합류
   * - :doc:`Confluence 및 Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental. Confluence는 Cloud만
     - Jira는 프로젝트 찾아보기 권한(Cloud는 보안 수준 포함), Confluence Cloud는 스페이스 보기 권한과 열람 제한
     - ``issue.roles``·``content.roles`` 를 사용하지 않을 때의 모든 권한, Confluence Data Center 권한, 스페이스 역할과 익명 액세스, Jira의 사용자 정의 필드와 포털 고객에 대한 부여. Data Center의 보안 수준이 있는 이슈와 팀 관리형 프로젝트의 이슈는 색인하지 않음
     - 합류
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - 프로젝트 구성원 (메일 주소와 사용자 ID)
     - 과제나 Wiki 페이지별 제한, 기능별 권한, 구성원이 아닌 관리자
     - 합류
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - 앱 접근 권한과 비공개 스페이스의 구성원 (그룹과 조직은 사용자로 전개)
     - 레코드 접근 권한 (설정된 앱은 색인하지 않음), 필드 접근 권한 (해당 필드는 색인하지 않음), 앱 그룹의 제한
     - 합류
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - 지식 베이스와 문서의 사용자 조건 (사용자, 그룹, 역할)
     - 스크립트나 회사, 위치, 부서를 사용하는 조건, 문서의 ``roles`` 필드, 지식 블록 (해당 문서는 색인하지 않음), ACL과 비즈니스 규칙
     - 합류
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - 리포지토리를 읽을 수 있는 협력자 (사용자 단위)
     - 팀 이름과 조직 이름의 역할 (팀과 조직을 통한 권한은 사용자로 전개하여 반영), SSO와 IP 주소 제한
     - 합류
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - 프로젝트 구성원 (사용자 단위). 기밀 이슈와 내부 노트는 색인하지 않음
     - 그룹 이름의 역할 (그룹을 통한 구성원은 사용자로 전개하여 반영), IP 주소 제한처럼 GitLab이 접근할 때마다 확인하는 제한
     - 합류
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - 프로젝트 구성원 (그룹은 전개), 일감의 표시 범위, 비공개 일감. 비공개 노트는 색인하지 않음
     - 역할의 트래커 제한 (제한된 역할도 모든 트래커를 볼 수 있는 것으로 처리), 비구성원과 익명 사용자의 역할
     - 합류
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - ``role.user_pointer`` 와 ``role.group_pointer`` 로 지정한 레코드 안의 사용자 이름과 그룹 이름 (템플릿에 없으므로 ``role=json.roles`` 를 추가)
     - 거부 지정, 그룹 구성원으로의 전개
     - 합류
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - 임의의 열 (``role=열이름``)
     - 열의 값을 그대로 사용. 값은 ``1사용자이름``, ``2그룹이름``, ``R역할이름`` 형식 (여러 개는 스크립트에서 배열로 분할)
     - 값의 변환 (값이 빈 문서는 검색에 표시되지 않음)
     - 대체
   * - :doc:`데이터베이스 <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - 임의의 열 (``role=열이름``)
     - 열의 값을 그대로 사용. 값은 ``1사용자이름``, ``2그룹이름``, ``R역할이름`` 형식 (여러 개는 스크립트에서 배열로 분할)
     - 값의 변환 (값이 빈 문서는 검색에 표시되지 않음)
     - 대체
   * - :doc:`CSV 목록 <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - 자동 (``role=`` 불필요)
     - 크롤링한 파일의 ACL (파일, SMB, FTP)
     - HTTP와 S3 URL의 권한 ("권한" 항목만), 스크립트의 ``role=``
     - 합류

다음 커넥터는 원본의 권한을 반영하지 않으며, 문서의 권한은 "권한" 항목의 값이 됩니다. 공개해도 되는 범위를 "권한" 항목에 지정하십시오.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 커넥터
     - 반영되지 않는 것
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - 페이지의 공유 설정
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - 리포지토리의 접근 권한
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - 공유 규칙, 개체와 필드의 권한
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - 없음 (덤프 파일에는 권한 정보가 없음)

증분 크롤링과 삭제의 반영
=========================

표의 "유효 기간"과 "크롤링 성공 시"는 다음을 의미합니다.

- **유효 기간**: 문서에는 만료 기한(일반 설정의 "이전 문서 삭제", 기본값 3일)이 붙으며, 다시 크롤링할 때마다 갱신됩니다.
  원본에서 삭제되었거나 읽을 수 없게 된 문서는 갱신되지 않으므로 기한이 지난 뒤 삭제됩니다.
- **크롤링 성공 시**: 커넥터가 ``keep_expires_docs=false`` 를 설정하며, 크롤링이 성공하면 그 크롤링에서 읽지 않은 문서를 삭제합니다.

15.11에서는 실패하거나 중지된 크롤링은 읽지 않은 문서를 삭제하지 않습니다. 권한 변경은 문서를 다시 크롤링할 때 반영됩니다.

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - 커넥터
     - 증분 크롤링
     - 삭제와 권한 회수의 반영
     - Experimental
   * - :doc:`Confluence 및 Jira <ds-atlassian>`
     - 없음 (매번 전체)
     - 스크립트의 어느 값에서든 ``issue.roles`` 또는 ``content.roles`` 를 참조하면 크롤링 성공 시, 그 외에는 유효 기간
     - —
   * - :doc:`Box <ds-box>`, :doc:`Dropbox <ds-dropbox>`, :doc:`Microsoft 365 (Outlook 제외) <ds-microsoft365>`, :doc:`SharePoint Server <ds-sharepoint>`, :doc:`Slack <ds-slack>`, :doc:`Salesforce <ds-salesforce>`, :doc:`데이터베이스 <ds-database>`, :doc:`CSV <ds-csv>`, :doc:`Wikipedia <ds-wikipedia>`
     - 없음 (매번 전체)
     - 유효 기간
     - —
   * - :doc:`Notion <ds-notion>`, :doc:`Backlog <ds-backlog>`
     - 없음 (매번 전체)
     - 유효 기간
     - Experimental
   * - :doc:`Outlook 메일 <ds-microsoft365>`
     - 없음 (매번 전체)
     - 크롤링 성공 시
     - Experimental
   * - :doc:`kintone <ds-kintone>`, :doc:`ServiceNow <ds-servicenow>`, :doc:`GitHub <ds-github>`, :doc:`GitLab <ds-gitlab>`, :doc:`Redmine <ds-redmine>`
     - 없음 (매번 전체)
     - 스크립트의 ``role=`` 에 커넥터의 권한 변수를 사용하면 크롤링 성공 시, 그 외에는 유효 기간
     - Experimental
   * - :doc:`JSON <ds-json>`
     - 없음 (매번 전체)
     - ``urls`` 만을 원본으로 하고 ``role=json.roles`` 를 사용하면 크롤링 성공 시, 그 외에는 유효 기간
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - ``incremental=true`` 로 지원
     - 증분 크롤링에서는 삭제와 휴지통 이동을 다음 크롤링에서 반영하며, 문서에 만료 기한이 붙지 않습니다. 상위 폴더 등의 권한 변경은 주기적인 전체 순회(``full_walk_interval_hours``, 기본값 23시간)에서 반영합니다. 권한이 아무것도 확인되지 않는 파일이나, 파일 자체의 권한 조회를 Drive가 거부한 파일은 크롤링한 시점에 색인에서 삭제합니다(전체 크롤링에서도 같습니다). 공유 드라이브를 삭제한 경우에는 문서가 남으며, ``incremental=false`` 로 한 번 실행하면 삭제됩니다. 크롤링하는 계정이 공유 드라이브의 권한을 조회할 수 없고 ``default_permissions`` 가 미지정인 경우에도 문서가 남습니다. 증분 크롤링을 사용하지 않으면 유효 기간
     - —
   * - :doc:`Git <ds-git>`
     - 지원 (이전 커밋과의 차이)
     - 삭제되거나 이름이 바뀐 파일은 다음 크롤링에서 삭제합니다 (``base_url`` 지정 필요). 문서에 만료 기한이 붙지 않습니다
     - —
   * - :doc:`CSV 목록 <ds-csv>`
     - CSV의 행(``create``, ``modify``, ``delete``)에 지정한 URL을 처리
     - ``delete`` 행으로 삭제합니다. ``delete_processed_file=true`` (기본값)에서는 문서에 만료 기한이 붙지 않으며, ``time_to_live`` 를 지정하거나 스크립트에서 ``expires`` 를 설정하지 않는 한 ``delete`` 행으로 삭제할 때까지 남습니다. ``delete_processed_file=false`` 인 경우는 유효 기간
     - —

"유효 기간"인 커넥터도 파라미터에 ``keep_expires_docs=false`` 를 지정하면 크롤링 성공 시 삭제합니다.
다만 일부 항목을 읽지 못해도 크롤링이 성공하는 커넥터에서는 읽지 못한 문서도 삭제됩니다.
크롤링 간격은 만료 기한보다 짧게 하십시오.

기능 요청
=========

반영되지 않는 권한이나 증분 크롤링 등 필요한 기능이 있으면, 표의 "Issues" 링크에서 각 리포지토리에 기능 요청을 등록해 주십시오.
