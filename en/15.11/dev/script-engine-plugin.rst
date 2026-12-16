==================================
Script Engine Plugin
==================================

Overview
========

By developing a Script Engine plugin, you can add support for new scripting
languages to |Fess|.

Basic Implementation
====================

Extend ``AbstractScriptEngine``, which implements the ``ScriptEngine`` interface:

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
            // Script evaluation logic (replace this with the evaluation of the template)
            return template;
        }
    }

Registration
============

``AbstractScriptEngine#register()`` adds the engine to the script engine factory under
the name returned by ``getName()``. Call it as a ``postConstruct`` from a DI definition file
(``fess_se++.xml``) in the plugin:

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

Usage Example
=============

Select as script type in admin console:

::

    scriptType=example
    scriptData=your script here

Reference
=========

- :doc:`plugin-architecture` - Plugin Architecture
- :doc:`../config/scripting-overview` - Scripting Overview

