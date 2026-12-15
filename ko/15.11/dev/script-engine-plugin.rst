==================================
스크립트 엔진 플러그인
==================================

개요
====

스크립트 엔진 플러그인을 개발하면 |Fess|\ 에 새로운 스크립트 언어
지원을 추가할 수 있습니다.

기본 구현
=========

``ScriptEngine`` 인터페이스를 구현한 ``AbstractScriptEngine`` 을 상속합니다:

.. code-block:: java

    package org.codelibs.fess.script.example;

    import java.util.Map;

    import org.codelibs.fess.script.AbstractScriptEngine;

    public class ExampleEngine extends AbstractScriptEngine {

        @Override
        protected String getName() {
            return "example";
        }

        @Override
        public Object evaluate(final String template, final Map<String, Object> paramMap) {
            // 스크립트 평가 로직(여기서 템플릿을 평가하여 결과를 반환합니다)
            return template;
        }
    }

등록
====

``AbstractScriptEngine#register()`` 는 ``getName()`` 이 반환하는 이름으로 스크립트 엔진 팩토리에
엔진을 등록합니다. 플러그인 내의 DI 정의 파일(``fess_se++.xml``)에서 ``postConstruct`` 로
호출합니다:

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

사용 예
========

관리 화면에서 스크립트 유형으로 선택:

::

    scriptType=example
    scriptData=your script here

참고 정보
=========

- :doc:`plugin-architecture` - 플러그인 아키텍처
- :doc:`../config/scripting-overview` - 스크립팅 개요
