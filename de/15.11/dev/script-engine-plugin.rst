==================================
Skript-Engine-Plugin
==================================

Übersicht
=========

Durch die Entwicklung eines Skript-Engine-Plugins können Sie |Fess| Unterstützung
für neue Skriptsprachen hinzufügen.

Grundimplementierung
====================

Erweitern Sie ``AbstractScriptEngine``, das das ``ScriptEngine``-Interface implementiert:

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
            // Skript-Auswertungslogik (hier wird das Template ausgewertet und das Ergebnis zurückgegeben)
            return template;
        }
    }

Registrierung
=============

``AbstractScriptEngine#register()`` fügt die Engine unter dem von ``getName()`` zurückgegebenen
Namen zur Skript-Engine-Factory hinzu. Rufen Sie die Methode als ``postConstruct`` aus einer
DI-Definitionsdatei (``fess_se++.xml``) im Plugin auf:

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

Verwendungsbeispiel
===================

Auswahl als Skripttyp in der Verwaltungsoberfläche:

::

    scriptType=example
    scriptData=your script here

Referenzinformationen
=====================

- :doc:`plugin-architecture` - Plugin-Architektur
- :doc:`../config/scripting-overview` - Skripting-Übersicht
