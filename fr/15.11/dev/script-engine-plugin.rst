==================================
Plugin de moteur de script
==================================

Vue d'ensemble
==============

En développant un plugin de moteur de script, vous pouvez ajouter le support de nouveaux
langages de script à |Fess|.

Implémentation de base
======================

Étendez ``AbstractScriptEngine``, qui implémente l'interface ``ScriptEngine`` :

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
            // Logique d'évaluation du script (remplacez ceci par l'évaluation du modèle)
            return template;
        }
    }

Enregistrement
==============

``AbstractScriptEngine#register()`` ajoute le moteur à la fabrique de moteurs de script
sous le nom retourné par ``getName()``. Appelez-la comme ``postConstruct`` depuis un fichier
de définition DI (``fess_se++.xml``) du plugin :

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

Exemple d'utilisation
=====================

Sélection du type de script dans l'écran d'administration :

::

    scriptType=example
    scriptData=your script here

Informations complémentaires
============================

- :doc:`plugin-architecture` - Architecture des plugins
- :doc:`../config/scripting-overview` - Vue d'ensemble du scripting
