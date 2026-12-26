============
추천 단어
============

개요
====

추천 단어 페이지는 키워드 추천에서 표시할 단어를 관리합니다.

관리 방법
=========

표시 방법
---------

아래 그림의 추천 단어 목록 페이지를 열려면 왼쪽 메뉴의 [추천 > 추천 단어]를 클릭합니다.

|image0|

단어를 삭제하려면 단어 종류의 삭제 버튼을 클릭합니다. 확인 대화상자가 표시됩니다.


단어 종류
:::::::::

- 전체: 등록된 모든 단어
- 문서: 인덱싱된 문서에서 생성된 단어
- 검색어: 검색 로그에서 생성된 단어

단어 수
:::::::

등록된 단어 수

.. note::
   단어 종류 "전체"의 단어를 삭제해도 추가 단어는 추천에서 제거되지 않습니다. 삭제 직후 추가 단어 설정에서 다시 등록되기 때문입니다. 추가 단어를 추천하지 않으려면 [추천 > 추가 단어]에서 해당 설정을 삭제합니다( :doc:`elevateword-guide` 참조).

문서에서 생성되는 추천 후보
===========================

"Suggest Indexer" 작업은 인덱싱된 문서의 단어에서 추천 후보를 생성합니다. |Fess| 15.10에서는 다음 두 가지 처리가 추가되었습니다.

- 복합어: 일본어 분석기가 반환하는 품사를 바탕으로, 인접한 명사의 연속( ``新型コロナ`` , ``健康診断`` )을 하나의 후보로 추가합니다. 2개부터 ``fess.suggest.compound.max.tokens`` 개까지의 토큰으로 이루어지고 ``fess.suggest.compound.max.length`` 자 이하인 연속만 대상이며, 더 긴 연속의 일부분은 만들어지지 않습니다. 연속을 이루는 각 단어도 지금처럼 개별 후보가 됩니다. 품사를 반환하지 않는 분석기로 분석되는 언어의 문서에서는 복합어가 만들어지지 않습니다.
- 조각 제외: 촉음과 장음 기호로만 이루어진 단어( ``ッ`` , ``ー`` ), 문자나 숫자를 포함하지 않는 단어(기호, 이모지), 단어가 되지 않는 형용사의 활용형( ``なかっ`` , ``大き`` )은 후보로 만들지 않습니다. 언어가 ``ja`` 이거나 설정되지 않은 문서에서는 1자의 ASCII 영문자나 숫자, 1자의 히라가나나 가타카나도 후보로 만들지 않습니다. 검색 로그에서 만들어지는 후보는 처음 두 규칙으로만 제외되므로, ``ai`` 나 ``月`` 같은 짧은 검색어는 남습니다.

다음 시스템 속성으로 이 동작을 변경할 수 있습니다.

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - 속성
     - 기본값
     - 설명
   * - ``fess.suggest.compound.enabled``
     - ``true``
     - 복합어를 만듭니다. ``true`` (대소문자 구분 없음) 이외의 값이면 비활성화됩니다.
   * - ``fess.suggest.compound.max.tokens``
     - ``5``
     - 복합어의 최대 토큰 수입니다. 2 미만의 값이나 숫자가 아닌 값은 기본값으로 처리됩니다.
   * - ``fess.suggest.compound.max.length``
     - ``20``
     - 복합어의 최대 문자 수입니다. 30보다 큰 값은 30으로 처리됩니다. 0 이하의 값이나 숫자가 아닌 값은 기본값으로 처리됩니다.
   * - ``fess.suggest.compound.break.chars``
     - 괄호 ``()[]{}<>`` 와 그 전각·일본어 괄호( ``（）［］｛｝＜＞〈〉《》「」『』【】〔〕`` )
     - 복합어를 끊는 문자입니다. 값의 각 문자가 하나의 구분 문자가 됩니다. 구분 문자를 포함하는 토큰은 복합어에 들어가지 않으며, 연속은 그 앞에서 끝납니다. 지정한 값은 기본값에 추가되지 않고 기본값을 대체합니다. 빈 값을 지정하면 구분 문자가 없어집니다.
   * - ``fess.suggest.compound.break.tokens``
     - ``ら``
     - 복합어를 끊는 토큰의 표층형을 쉼표로 구분하여 지정합니다(예: ``ら,たち,等`` ). 표층형이 이 중 하나와 정확히 일치하는(대소문자 구분) 토큰은 구분 문자를 포함하는 토큰과 같이 처리됩니다. 지정한 값은 기본값을 대체합니다. 빈 값을 지정하면 구분 토큰이 없어집니다.
   * - ``fess.suggest.fragment.filter.enabled``
     - ``true``
     - 위에서 설명한 조각을 제외합니다. ``false`` ( ``true`` 이외의 값)로 하면 다음 두 속성의 규칙을 포함하여 형용사 활용형 규칙을 제외한 모든 규칙이 비활성화됩니다. 복합어 양 끝의 기호는 이 값과 관계없이 제거됩니다.
   * - ``fess.suggest.fragment.inflection.enabled``
     - ``true``
     - 단어가 되지 않는 형용사의 활용형( ``なかっ`` , ``大き`` , ``難し`` )을 제외합니다. ``fess.suggest.fragment.filter.enabled`` 와는 독립적이며, ``true`` 이외의 값이면 비활성화됩니다.
   * - ``fess.suggest.fragment.latin.short.enabled``
     - ``false``
     - ``true`` 로 하면 2자의 ASCII 영문자나 숫자( ``jp`` , ``ai`` 등)도 제외합니다. ``fess.suggest.fragment.filter.enabled`` 가 활성화된 경우에만 사용됩니다.
   * - ``fess.suggest.fragment.single.han.enabled``
     - ``false``
     - ``true`` 로 하면 1자의 한자( ``月`` )도 제외합니다. ``fess.suggest.fragment.filter.enabled`` 가 활성화된 경우에만 사용됩니다.

복합어와 형용사 활용형의 판정에는 텍스트 청크마다 분석기에 대한 추가 요청이 1회 사용됩니다. 이 요청은 ``fess.suggest.compound.enabled`` 와 ``fess.suggest.fragment.inflection.enabled`` 를 모두 비활성화한 경우에만 보내지지 않습니다.

속성은 JVM 옵션으로 ``FESS_JAVA_OPTS`` 에 추가합니다. ``bin/fess.in.sh`` (Windows에서는 ``bin\fess.in.bat`` )의 ``FESS_JAVA_OPTS`` 에 추가하거나, Docker에서는 컨테이너의 환경 변수 ``FESS_JAVA_OPTS`` 에 지정합니다.

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.suggest.compound.max.length=15"

속성은 |Fess| 시작 시 읽힙니다. 변경한 후에는 |Fess| 를 재시작하고 "Suggest Indexer" 작업을 실행하면 추천 후보에 반영됩니다. 속성은 검색 로그에서 후보를 추가하는 웹 애플리케이션과 별도의 프로세스로 실행되는 "Suggest Indexer" 작업 모두가 읽습니다. |Fess| 는 웹 애플리케이션에 지정된 ``-Dfess.suggest.*`` 옵션을 그 프로세스에도 전달합니다.

15.9와 같은 후보로 되돌리려면 ``-Dfess.suggest.compound.enabled=false`` , ``-Dfess.suggest.fragment.filter.enabled=false`` , ``-Dfess.suggest.fragment.inflection.enabled=false`` 세 가지를 모두 지정합니다( :ref:`upgrade-1510-suggest-candidates` 참조).


.. |image0| image:: ../../../resources/images/ko/15.11/admin/suggest-1.png

