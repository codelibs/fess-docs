==================================
Plugin de Motor de Scripts
==================================

Visión General
==============

Al desarrollar un plugin de motor de scripts, puede agregar soporte para
nuevos lenguajes de script a |Fess|.

Implementación Básica
=====================

Extienda ``AbstractScriptEngine``, que implementa la interfaz ``ScriptEngine``:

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
            // Lógica de evaluación del script (sustituya esto por la evaluación de la plantilla)
            return template;
        }
    }

Registro
========

``AbstractScriptEngine#register()`` agrega el motor a la factoría de motores de scripts
con el nombre que devuelve ``getName()``. Llámelo como ``postConstruct`` desde un archivo de definición de DI
(``fess_se++.xml``) del plugin:

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

Ejemplo de Uso
==============

Seleccione como tipo de script en la pantalla de administración:

::

    scriptType=example
    scriptData=your script here

Información de Referencia
=========================

- :doc:`plugin-architecture` - Arquitectura de plugins
- :doc:`../config/scripting-overview` - Visión general de scripting
