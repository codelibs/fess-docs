======================
노드 간 HTTP 세션 공유
======================

.. note::

   이 기능은 Experimental(실험적) 기능입니다. 향후 호환되지 않게 변경되거나 제거될 수 있습니다(:doc:`experimental-features` 참조). 문제가 있으면 포럼 등을 통해 알려 주십시오.

개요
====

기본적으로 각 |Fess| 노드는 HTTP 세션을 자신의 메모리에 보관합니다. 로드 밸런서 뒤에서 여러 |Fess| 노드를 실행하는 경우에는 모든 노드에 환경 변수 ``FESS_SESSION_STORE=opensearch`` 를 설정하십시오. 세션은 검색 엔진의 ``fess_config.session`` 인덱스에 저장되며, 한 노드가 만든 세션을 다른 노드가 읽을 수 있습니다. 여기에는 로그인 상태와, 패스키 절차나 SSO 로그인이 두 요청 사이에 세션에 보관하는 정보가 포함됩니다(:doc:`security-passkey` 과 :doc:`sso-saml` 참조). 값을 설정하지 않았거나 비어 있거나 ``memory`` 인 경우에는 세션이 각 노드의 메모리에 보관됩니다. 알 수 없는 값은 표준 오류 출력에 보고되며 ``memory`` 로 처리됩니다.

SSO 플러그인을 추가하거나 삭제하면 저장된 모든 세션이 무효가 되는 점은 :doc:`sso-saml` 의 주의 사항을 참조하십시오.

설정 방법
=========

모든 노드에서 ``FESS_SESSION_STORE=opensearch`` 를 다음과 같이 지정한 후 |Fess| 를 재시작하십시오.

- ZIP 버전: ``bin/fess`` 를 실행하는 셸에서 ``export FESS_SESSION_STORE=opensearch`` 를 실행하거나, ``bin/fess.in.sh`` 에 이 줄을 추가합니다. Windows에서 ``bin\fess.bat`` 로 실행하는 경우에는 ``bin\fess.in.bat`` 에 ``set FESS_SESSION_STORE=opensearch`` 를 추가합니다. ``service.bat`` 로 등록한 Windows 서비스에는 ``fess.in.bat`` 의 ``FESS_SESSION_STORE`` 가 전달되지 않으므로 시스템 환경 변수로 설정하십시오.
- RPM / DEB 버전: 환경 설정 파일(RPM은 ``/etc/sysconfig/fess``, DEB는 ``/etc/default/fess``)에 ``FESS_SESSION_STORE=opensearch`` 를 추가합니다. SysV init 스크립트(``/etc/init.d/fess``)로 시작하는 경우에는 ``export FESS_SESSION_STORE=opensearch`` 로 작성하십시오.
- Docker: ``compose.yaml`` 의 |Fess| 서비스 ``environment`` 에 추가합니다::

      services:
        fess01:
          environment:
            - "FESS_SESSION_STORE=opensearch"

세션 타임아웃을 변경하는 방법은 :ref:`session-timeout` 을 참조하십시오. 모든 노드에서 같은 값을 사용하십시오.

저장 시점과 장애 시 동작
========================

노드는 요청이 사용한 세션을 응답을 보내기 전에 검색 엔진에 저장합니다. 따라서 로그인 직후처럼 응답 직후에 다음 요청을 다른 노드로 보내는 클라이언트도 그 노드에서 세션을 찾을 수 있습니다. 응답 전송을 시작한 뒤에 이루어진 변경은 요청이 끝날 때 저장됩니다.

검색 엔진을 읽거나 쓸 수 없는 경우에도 요청에는 정상적으로 응답하며, "Failed to save the session to the session store." 또는 "Failed to load the session from the session store. The session is kept in memory only." 같은 경고가 로그에 기록됩니다(최대 1분에 1회). 이때 노드는 세션을 자신의 메모리에만 보관하며, 다시 저장할 수 있게 될 때까지 다른 노드에서는 보이지 않습니다. 해당 세션의 사본이 없는 노드가 세션을 읽지 못하면 요청을 로그인하지 않은 것으로 처리하므로 사용자가 로그아웃될 수 있습니다. 로그아웃 시 저장된 세션을 삭제하지 못한 경우, 그 노드는 이후 해당 세션을 거부하지만 다른 노드는 만료될 때까지 이를 받아들입니다. 노드는 거부하는 세션을 메모리에만 기록하며(최근 1,024개), 재시작하면 잊습니다.

``FESS_SESSION_STORE`` 를 설정하지 않으면 각 노드는 세션을 자신의 메모리에만 보관하며, 다른 노드로 전달된 클라이언트는 그 노드에서 로그인하지 않은 상태가 됩니다. 위에서 설명한 대로 세션을 공유하거나, 로드 밸런서가 같은 클라이언트를 항상 같은 노드로 보내도록 하십시오.

노드 간에 공유되지 않는 것
==========================

- 관리 화면 목록의 검색 조건과 페이지 번호는 노드마다 보관됩니다. 관리 화면에는 로드 밸런서의 스티키 세션을 사용하십시오.
- 같은 세션의 요청을 여러 노드가 동시에 처리하면 마지막에 저장한 내용이 세션 전체를 대체하며, 다른 노드에서 변경한 내용은 사라집니다.

세션 인덱스를 삭제하는 경우
===========================

노드가 실행 중일 때 ``fess_config.session`` 인덱스를 삭제하면 다음 저장 시 올바른 매핑이 없는 인덱스가 다시 만들어집니다. 삭제하려면 모든 노드를 중지하고 인덱스를 삭제한 다음 노드를 시작하십시오. 시작할 때 올바른 정의로 만들어집니다.
