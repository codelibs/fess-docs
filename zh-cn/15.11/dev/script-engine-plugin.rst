==================================
脚本引擎插件
==================================

概述
====

通过开发脚本引擎插件，可以为 |Fess| 添加新的脚本语言支持。

基本实现
========

继承实现了 ``ScriptEngine`` 接口的 ``AbstractScriptEngine``：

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
            // 脚本求值逻辑（在此对模板求值并返回结果）
            return template;
        }
    }

注册
====

``AbstractScriptEngine#register()`` 会以 ``getName()`` 返回的名称将引擎注册到脚本引擎工厂。
请在插件内的 DI 定义文件（\ ``fess_se++.xml``\ ）中将其作为 ``postConstruct`` 调用：

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

使用示例
========

在管理界面中选择脚本类型：

::

    scriptType=example
    scriptData=your script here

参考信息
========

- :doc:`plugin-architecture` - 插件架构
- :doc:`../config/scripting-overview` - 脚本概述

