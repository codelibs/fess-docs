=========
Downloads
=========

.. tip::

   Die neueste stabile Version ist |Fess| **15.10.0** ( `Release Notes <https://github.com/codelibs/fess/releases/tag/fess-15.10.0>`_ / `Java 21 <https://adoptium.net/temurin/releases?version=21>`_ / `OpenSearch 3.10.1 <https://github.com/opensearch-project/OpenSearch/releases/tag/3.10.1>`_ ). Die Support-Frist finden Sie unter :doc:`eol`.

Docker (Empfohlen)
==================

Mit Docker genügt ein einziger Befehl. Das Installationsskript startet |Fess| und OpenSearch, indexiert höchstens 50 Seiten der |Fess|-Dokumentation, damit es etwas zu suchen gibt, und gibt die URL und das Administratorpasswort aus:

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh | bash -s -- --sample

Dafür wird Docker Compose 2.24.4 oder neuer benötigt. Die Anleitung Schritt für Schritt und den Weg über das ZIP-Paket beschreibt der :doc:`quick-start`.

Alternativ mit den Compose-Dateien:

.. code-block:: bash

    mkdir fess && cd fess
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml
    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Nach wenigen Minuten: http://localhost:8080/

Für Docker-Images siehe:

* `ghcr.io/codelibs/fess <https://github.com/orgs/codelibs/packages/container/package/fess>`_

Stabile Releases
================

Getestete stabile Releases.

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Version
     - Java
     - Suchmaschine
   * - `Fess 15.10.0 <https://github.com/codelibs/fess/releases/tag/fess-15.10.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.10.1 <https://github.com/opensearch-project/OpenSearch/releases/tag/3.10.1>`_
   * - `Fess 15.9.0 <https://github.com/codelibs/fess/releases/tag/fess-15.9.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.9.0 <https://github.com/opensearch-project/OpenSearch/releases/tag/3.9.0>`_
   * - `Fess 15.8.0 <https://github.com/codelibs/fess/releases/tag/fess-15.8.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.8.0 <https://github.com/opensearch-project/OpenSearch/releases/tag/3.8.0>`_
   * - `Fess 15.7.0 <https://github.com/codelibs/fess/releases/tag/fess-15.7.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.7.0 <https://github.com/opensearch-project/OpenSearch/releases/tag/3.7.0>`_
   * - `Fess 15.6.1 <https://github.com/codelibs/fess/releases/tag/fess-15.6.1>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.6.0 <https://opensearch.org/versions/opensearch-3-6-0.html>`_
   * - `Fess 15.5.0 <https://github.com/codelibs/fess/releases/tag/fess-15.5.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.5.0 <https://opensearch.org/versions/opensearch-3-5-0.html>`_
   * - `Fess 15.4.0 <https://github.com/codelibs/fess/releases/tag/fess-15.4.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.4.0 <https://opensearch.org/versions/opensearch-3-4-0.html>`_
   * - `Fess 15.3.0 <https://github.com/codelibs/fess/releases/tag/fess-15.3.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.3.0 <https://opensearch.org/versions/opensearch-3-3-0.html>`_
   * - `Fess 15.2.0 <https://github.com/codelibs/fess/releases/tag/fess-15.2.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.2.0 <https://opensearch.org/versions/opensearch-3-2-0.html>`_
   * - `Fess 15.1.0 <https://github.com/codelibs/fess/releases/tag/fess-15.1.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.1.0 <https://opensearch.org/versions/opensearch-3-1-0.html>`_

Für Installationsinformationen siehe die :doc:`Installationsanleitung <setup>`.

Ältere Releases (EOL)
=====================

14.x
----

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Version
     - Java
     - Suchmaschine
   * - `Fess 15.0.0 <https://github.com/codelibs/fess/releases/tag/fess-15.0.0>`_
     - `21 <https://adoptium.net/temurin/releases?version=21>`_
     - `OpenSearch 3.0.0 <https://opensearch.org/versions/opensearch-3-0-0.html>`_
   * - `Fess 14.19.2 <https://github.com/codelibs/fess/releases/tag/fess-14.19.2>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.19.1 <https://opensearch.org/versions/opensearch-2-19-1.html>`_
   * - `Fess 14.18.0 <https://github.com/codelibs/fess/releases/tag/fess-14.18.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.18.0 <https://opensearch.org/versions/opensearch-2-18-0.html>`_
   * - `Fess 14.17.0 <https://github.com/codelibs/fess/releases/tag/fess-14.17.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.17.0 <https://opensearch.org/versions/opensearch-2-17-0.html>`_
   * - `Fess 14.16.0 <https://github.com/codelibs/fess/releases/tag/fess-14.16.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.16.0 <https://opensearch.org/versions/opensearch-2-16-0.html>`_
   * - `Fess 14.15.0 <https://github.com/codelibs/fess/releases/tag/fess-14.15.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.15.0 <https://opensearch.org/versions/opensearch-2-15-0.html>`_
   * - `Fess 14.14.0 <https://github.com/codelibs/fess/releases/tag/fess-14.14.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.14.0 <https://opensearch.org/versions/opensearch-2-14-0.html>`_
   * - `Fess 14.13.0 <https://github.com/codelibs/fess/releases/tag/fess-14.13.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.13.0 <https://opensearch.org/versions/opensearch-2-13-0.html>`_
   * - `Fess 14.12.0 <https://github.com/codelibs/fess/releases/tag/fess-14.12.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.12.0 <https://opensearch.org/versions/opensearch-2-12-0.html>`_
   * - `Fess 14.11.1 <https://github.com/codelibs/fess/releases/tag/fess-14.11.1>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.11.0 <https://opensearch.org/versions/opensearch-2-11-1.html>`_
   * - `Fess 14.10.1 <https://github.com/codelibs/fess/releases/tag/fess-14.10.1>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.9.0 <https://opensearch.org/versions/opensearch-2-9-0.html>`_
   * - `Fess 14.9.1 <https://github.com/codelibs/fess/releases/tag/fess-14.9.1>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.8.0 <https://opensearch.org/versions/opensearch-2-8-0.html>`_
   * - `Fess 14.8.0 <https://github.com/codelibs/fess/releases/tag/fess-14.8.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - `OpenSearch 2.7.0 <https://opensearch.org/versions/opensearch-2-7-0.html>`_
   * - `Fess 14.7.0 <https://github.com/codelibs/fess/releases/tag/fess-14.7.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `OpenSearch 2.6.0 <https://opensearch.org/versions/opensearch-2-6-0.html>`_
       | `Elasticsearch 8.6.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-6-2>`_
   * - `Fess 14.6.1 <https://github.com/codelibs/fess/releases/tag/fess-14.6.1>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `OpenSearch 2.4.1 <https://opensearch.org/versions/opensearch-2-4-1.html>`_
       | `Elasticsearch 8.6.0 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-6-0>`_
   * - `Fess 14.5.0 <https://github.com/codelibs/fess/releases/tag/fess-14.5.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `OpenSearch 2.3.0 <https://opensearch.org/versions/opensearch-2-3-0.html>`_
       | `Elasticsearch 8.5.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-5-1>`_
   * - `Fess 14.4.0 <https://github.com/codelibs/fess/releases/tag/fess-14.4.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `Elasticsearch 8.4.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-4-1>`_
       | `OpenSearch 2.2.1 <https://opensearch.org/versions/opensearch-2-2-1.html>`_
   * - `Fess 14.3.0 <https://github.com/codelibs/fess/releases/tag/fess-14.3.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `Elasticsearch 8.3.3 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-3-3>`_
       | `OpenSearch 2.1.0 <https://opensearch.org/versions/opensearch-2-1-0.html>`_
   * - `Fess 14.2.0 <https://github.com/codelibs/fess/releases/tag/fess-14.2.0>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `Elasticsearch 8.2.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-2-2>`_
       | `OpenSearch 2.0.0 <https://opensearch.org/versions/opensearch-2-0-0.html>`_
   * - `Fess 14.1.1 <https://github.com/codelibs/fess/releases/tag/fess-14.1.1>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `Elasticsearch 8.1.3 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-1-3>`_
       | `OpenSearch 1.3.1 <https://github.com/opensearch-project/OpenSearch/releases/tag/1.3.1>`_
   * - `Fess 14.0.1 <https://github.com/codelibs/fess/releases/tag/fess-14.0.1>`_
     - `17 <https://adoptium.net/temurin/releases?version=17>`_
     - | `Elasticsearch 8.0.0 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-8-0-0>`_
       | `OpenSearch 1.2.4 <https://github.com/opensearch-project/OpenSearch/releases/tag/1.2.4>`_

13.x
----

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Version
     - Java
     - Suchmaschine
   * - `Fess 13.16.0 <https://github.com/codelibs/fess/releases/tag/fess-13.16.0>`_
     -
     - `Elasticsearch 7.16.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-16-2>`_
   * - `Fess 13.15.3 <https://github.com/codelibs/fess/releases/tag/fess-13.15.3>`_
     -
     - `Elasticsearch 7.15.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-15-2>`_
   * - `Fess 13.14.1 <https://github.com/codelibs/fess/releases/tag/fess-13.14.1>`_
     -
     - `Elasticsearch 7.14.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-14-2>`_
   * - `Fess 13.13.2 <https://github.com/codelibs/fess/releases/tag/fess-13.13.2>`_
     -
     - `Elasticsearch 7.13.4 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-13-4>`_
   * - `Fess 13.12.2 <https://github.com/codelibs/fess/releases/tag/fess-13.12.2>`_
     -
     - `Elasticsearch 7.12.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-12-1>`_
   * - `Fess 13.11.3 <https://github.com/codelibs/fess/releases/tag/fess-13.11.3>`_
     -
     - `Elasticsearch 7.11.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-11-2>`_
   * - `Fess 13.10.4 <https://github.com/codelibs/fess/releases/tag/fess-13.10.4>`_
     -
     - `Elasticsearch 7.10.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-10-2>`_
   * - `Fess 13.9.3 <https://github.com/codelibs/fess/releases/tag/fess-13.9.3>`_
     -
     - `Elasticsearch 7.9.3 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-9-3>`_
   * - `Fess 13.8.2 <https://github.com/codelibs/fess/releases/tag/fess-13.8.2>`_
     -
     - `Elasticsearch 7.8.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-8-1>`_
   * - `Fess 13.7.2 <https://github.com/codelibs/fess/releases/tag/fess-13.7.2>`_
     -
     - `Elasticsearch 7.7.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-7-1>`_
   * - `Fess 13.6.4 <https://github.com/codelibs/fess/releases/tag/fess-13.6.4>`_
     -
     - `Elasticsearch 7.6.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-6-2>`_
   * - `Fess 13.5.1 <https://github.com/codelibs/fess/releases/tag/fess-13.5.1>`_
     -
     - `Elasticsearch 7.5.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-5-2>`_
   * - `Fess 13.4.5 <https://github.com/codelibs/fess/releases/tag/fess-13.4.5>`_
     -
     - `Elasticsearch 7.4.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-4-2>`_
   * - `Fess 13.3.3 <https://github.com/codelibs/fess/releases/tag/fess-13.3.3>`_
     -
     - `Elasticsearch 7.3.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-3-2>`_
   * - `Fess 13.2.1 <https://github.com/codelibs/fess/releases/tag/fess-13.2.1>`_
     -
     - `Elasticsearch 7.2.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-2-1>`_
   * - `Fess 13.1.1 <https://github.com/codelibs/fess/releases/tag/fess-13.1.1>`_
     -
     - `Elasticsearch 7.1.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-1-1>`_
   * - `Fess 13.0.2 <https://github.com/codelibs/fess/releases/tag/fess-13.0.2>`_
     -
     - `Elasticsearch 7.0.1 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-7-0-1>`_

12.x
----

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Version
     - Java
     - Suchmaschine
   * - `Fess 12.7.0 <https://github.com/codelibs/fess/releases/tag/fess-12.7.0>`_
     -
     - `Elasticsearch 6.8.0 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-8-0>`_
   * - `Fess 12.6.2 <https://github.com/codelibs/fess/releases/tag/fess-12.6.2>`_
     -
     - `Elasticsearch 6.7.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-7-2>`_
   * - `Fess 12.5.3 <https://github.com/codelibs/fess/releases/tag/fess-12.5.3>`_
     -
     - `Elasticsearch 6.6.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-6-2>`_
   * - `Fess 12.4.4 <https://github.com/codelibs/fess/releases/tag/fess-12.4.4>`_
     -
     - `Elasticsearch 6.5.4 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-5-4>`_
   * - `Fess 12.3.5 <https://github.com/codelibs/fess/releases/tag/fess-12.3.5>`_
     -
     - `Elasticsearch 6.4.3 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-4-3>`_
   * - `Fess 12.2.3 <https://github.com/codelibs/fess/releases/tag/fess-12.2.3>`_
     -
     - `Elasticsearch 6.3.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-3-2>`_
   * - `Fess 12.1.5 <https://github.com/codelibs/fess/releases/tag/fess-12.1.5>`_
     -
     - `Elasticsearch 6.2.4 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-2-4>`_
   * - `Fess 12.0.4 <https://github.com/codelibs/fess/releases/tag/fess-12.0.4>`_
     -
     - `Elasticsearch 6.1.4 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-6-1-4>`_

11.x
----

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Version
     - Java
     - Suchmaschine
   * - `Fess 11.4.12 <https://github.com/codelibs/fess/releases/tag/fess-11.4.12>`_
     -
     - `Elasticsearch 5.6.9 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-5-6-9>`_
   * - `Fess 11.3.4 <https://github.com/codelibs/fess/releases/tag/fess-11.3.4>`_
     -
     - `Elasticsearch 5.5.3 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-5-5-3>`_
   * - `Fess 11.2.3 <https://github.com/codelibs/fess/releases/tag/fess-11.2.3>`_
     -
     - `Elasticsearch 5.4.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-5-4-2>`_
   * - `Fess 11.1.2 <https://github.com/codelibs/fess/releases/tag/fess-11.1.2>`_
     -
     - `Elasticsearch 5.3.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-5-3-2>`_
   * - `Fess 11.0.5 <https://github.com/codelibs/fess/releases/tag/fess-11.0.5>`_
     -
     - `Elasticsearch 5.2.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-5-2-2>`_

10.x
----

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Version
     - Java
     - Suchmaschine
   * - `Fess 10.3.4 <https://github.com/codelibs/fess/releases/tag/fess-10.3.4>`_
     -
     - `Elasticsearch 2.4.4 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-2-4-4>`_
   * - `Fess 10.2.3 <https://github.com/codelibs/fess/releases/tag/fess-10.2.3>`_
     -
     - `Elasticsearch 2.3.5 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-2-3-5>`_
   * - `Fess 10.1.3 <https://github.com/codelibs/fess/releases/tag/fess-10.1.3>`_
     -
     - `Elasticsearch 2.3.3 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-2-3-3>`_
   * - `Fess 10.0.4 <https://github.com/codelibs/fess/releases/tag/fess-10.0.4>`_
     -
     - `Elasticsearch 2.1.2 <https://www.elastic.co/jp/downloads/past-releases/elasticsearch-2-1-2>`_

Sonstiges
=========

* :doc:`Support-Frist <eol>`
