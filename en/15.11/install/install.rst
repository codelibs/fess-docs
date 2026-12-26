===============================
Choosing an Installation Method
===============================

This page provides an overview of |Fess| installation methods.
Select the appropriate installation method based on your environment.

.. note::

   |Fess| does not bundle a search engine. Every installation method below needs a
   separate OpenSearch server.

Verify Prerequisites
====================

Before starting the installation, verify the system requirements.

For details, refer to :doc:`prerequisites`.

Installation Method Comparison
===============================

|Fess| can be installed using the following methods. Choose according to your environment and use case.

.. list-table::
   :header-rows: 1
   :widths: 15 25 30 30

   * - Method
     - Target OS
     - Recommended Use
     - Detailed Documentation
   * - Docker
     - Linux, Windows, macOS
     - Development/evaluation environments, rapid setup
     - :doc:`install-docker`
   * - ZIP
     - Linux, macOS
     - Environments requiring customization
     - :doc:`install-linux`
   * - RPM
     - RHEL, CentOS, Fedora
     - Production environments (RPM-based)
     - :doc:`install-linux`
   * - DEB
     - Debian, Ubuntu
     - Production environments (DEB-based)
     - :doc:`install-linux`
   * - ZIP
     - Windows
     - Development/production on Windows
     - :doc:`install-windows`

Features of Each Installation Method
=====================================

Docker Version
--------------

**Advantages:**

- Fastest setup possible
- No need to manage dependencies
- Ideal for development environments
- Easy to start and stop containers

**Disadvantages:**

- Requires Docker knowledge

**Recommended Environments:** Development, evaluation, PoC, and production environments

Details: :doc:`install-docker`

Linux Package Versions (ZIP/RPM/DEB)
----------------------------------------

**Advantages:**

- High performance in native environments
- Can be managed as system services (RPM/DEB)
- Allows detailed customization

**Disadvantages:**

- Requires installing Java and setting up OpenSearch separately (the ZIP package can use ``bin/fess-setup install opensearch`` on Linux / Windows)
- Configuration requires more effort

**Recommended Environments:** Production environments (RPM/DEB, which can be managed as a system service, are recommended), environments requiring customization

Details: :doc:`install-linux`

Windows Version (ZIP)
---------------------

**Advantages:**

- Runs in Windows native environments
- No installer required

**Disadvantages:**

- Requires installing Java and setting up OpenSearch separately (the ZIP package can use ``bin/fess-setup install opensearch`` on Linux / Windows)
- Configuration requires more effort

**Recommended Environments:** Development/evaluation on Windows, production operation on Windows Server

Details: :doc:`install-windows`

Basic Installation Flow
========================

The basic flow is the same for all installation methods.

1. **Verify System Requirements**

   Refer to :doc:`prerequisites` to ensure system requirements are met.

2. **Download Software**

   Download |Fess| from the `download site <https://fess.codelibs.org/downloads.html>`__.

   For the Docker version, obtain the Docker Compose file.

3. **Set Up OpenSearch**

   For non-Docker versions, OpenSearch must be set up separately.

   - Install OpenSearch 3.10.1
   - Install required plugins
   - Edit configuration files

4. **Set Up** |Fess|

   - Install |Fess|
   - Edit configuration files (connection information to OpenSearch, etc.)

5. **Start and Verify**

   - Start services
   - Verify operation by accessing through a browser

   For details, refer to :doc:`run`.

Required Components
===================

The following components are required to run |Fess|.

|Fess| Main System
------------------

The main full-text search system. Provides functionality such as web interface, crawler, and indexer.

OpenSearch
----------

OpenSearch is used as the search engine.

- **Supported Version**: OpenSearch 3.10.1
- **Required Plugins**:

  - opensearch-analysis-fess
  - opensearch-analysis-extension
  - opensearch-minhash
  - opensearch-configsync
  - analysis-nori
  - analysis-smartcn

.. note::

   ``analysis-nori`` and ``analysis-smartcn`` are official OpenSearch plugins that ``opensearch-analysis-fess`` uses for language-specific analysis of Korean and Chinese. Without them, the Korean and Chinese tokenizers of ``opensearch-analysis-fess`` output no terms (they return an empty tokenizer), so language-specific analysis of Korean and Chinese yields no terms. Japanese is not affected. The OpenSearch image used by the Docker version of |Fess| (``ghcr.io/codelibs/fess-opensearch``) includes these two from 3.10.1 on. For non-Docker environments (ZIP, RPM / DEB) and for images older than 3.10.1, run ``bin/opensearch-plugin install analysis-nori`` and ``bin/opensearch-plugin install analysis-smartcn`` in the OpenSearch directory to install them. ``bin/fess-setup install opensearch`` installs only the four plugins for |Fess|.

.. important::

   The OpenSearch version and plugin versions must match.
   Version mismatches can cause startup errors or unexpected behavior.

``bin/fess-setup install opensearch`` sets up OpenSearch with the four plugins for |Fess| (excluding ``analysis-nori`` and ``analysis-smartcn``) on Linux and Windows. See :doc:`install-linux` for details, including macOS, where OpenSearch has to be installed another way, and :doc:`fess-setup` for all commands.

.. note::

   If you use an OpenSearch to which you cannot add these plugins, such as a managed service, set ``search_engine.type`` to ``vanilla`` (|Fess| 15.9 and later). Some features, such as dictionary management, are then unavailable. See :doc:`../config/search-engine-type`.

Java (Non-Docker Versions)
---------------------------

For ZIP/RPM/DEB versions, Java 21 is required.

- Recommended: `Eclipse Temurin <https://adoptium.net/temurin>`__
- OpenJDK 21 can also be used

.. note::

   For the Docker version, Java is included in the Docker image and does not need to be installed separately.

Next Steps
==========

Verify the system requirements and select the appropriate installation method.

1. :doc:`prerequisites` - Verify system requirements
2. Choose an installation method:

   - :doc:`install-docker` - Docker installation
   - :doc:`install-linux` - Linux installation
   - :doc:`install-windows` - Windows installation

3. :doc:`run` - Starting |Fess| and initial setup
4. :doc:`security` - Security configuration (for production environments)

Frequently Asked Questions
===========================

Q: Is OpenSearch required?
---------------------------

A: Yes, it is required. |Fess| uses OpenSearch as its search engine.
For the Docker version, it is automatically set up. With the ZIP package, ``bin/fess-setup install opensearch`` sets it up on Linux and Windows. In other cases, install it manually.

Q: Can I upgrade from a previous version?
------------------------------------------

A: Yes, you can. For details, refer to :doc:`upgrade`.

Q: Can I configure with multiple servers?
------------------------------------------

A: Yes, you can. |Fess| and OpenSearch can run on separate servers.
Additionally, by configuring OpenSearch as a cluster, high availability and improved performance can be achieved.

Download
========

|Fess| and related components can be downloaded from:

- |Fess|: `Download Site <https://fess.codelibs.org/downloads.html>`__
- **OpenSearch**: `Download OpenSearch <https://opensearch.org/downloads.html>`__
- **Java (Adoptium)**: `Adoptium <https://adoptium.net/>`__
- **Docker**: `Get Docker <https://docs.docker.com/get-docker/>`__

Version Information
===================

This document covers the following versions:

- |Fess|: 15.11.0
- **OpenSearch**: 3.10.1
- **Java**: 21
- **Docker**: 20.10 or later
- **Docker Compose**: 2.0 or later

For documentation on previous versions, please refer to the documentation for each version.
