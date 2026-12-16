==================================
スクリプトエンジンプラグイン
==================================

概要
====

スクリプトエンジンプラグインを開発することで、|Fess| に新しいスクリプト言語の
サポートを追加できます。

基本実装
========

``ScriptEngine`` インターフェースを実装した ``AbstractScriptEngine`` を継承します:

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
            // スクリプトの評価ロジック（ここでテンプレートを評価して結果を返します）
            return template;
        }
    }

登録
====

``AbstractScriptEngine#register()`` は、 ``getName()`` が返す名前でスクリプトエンジンファクトリに
エンジンを登録します。プラグイン内の DI 定義ファイル（ ``fess_se++.xml`` ）で ``postConstruct``
として呼び出します:

.. code-block:: xml

    <components>
        <component name="exampleEngine"
            class="org.codelibs.fess.script.example.ExampleEngine">
            <postConstruct name="register"></postConstruct>
        </component>
    </components>

使用例
======

管理画面でスクリプトタイプとして選択:

::

    scriptType=example
    scriptData=your script here

参考情報
========

- :doc:`plugin-architecture` - プラグインアーキテクチャ
- :doc:`../config/scripting-overview` - スクリプティング概要
