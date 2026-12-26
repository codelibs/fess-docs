============================================
Trying |Fess| on Windows with Docker Desktop
============================================

About This Page
===============

This page walks through trying |Fess| on **Windows with Docker Desktop**, from installing Docker Desktop to logging in for the first time.
It is a setup for evaluation, not for production use or load testing.

For other platforms, other packages, and production environments, see the installation guide:

- :doc:`Installation Guide <15.10/install/index>` — overview of all installation methods
- :doc:`Docker <15.10/install/install-docker>` — Docker and Docker Compose in detail
- :doc:`Linux <15.10/install/install-linux>` — ZIP, RPM, and DEB packages
- :doc:`Windows <15.10/install/install-windows>` — ZIP package without Docker
- :doc:`System requirements <15.10/install/prerequisites>`

To try |Fess|, give Docker at least 4 GB of memory and have at least 10 GB of free disk space.

Setup Overview
--------------

Follow these steps in order:

1. Install Docker Desktop
2. Configure the OS (adjust vm.max_map_count)
3. Download |Fess| startup files
4. Start |Fess| and verify operation

Installing Docker Desktop
==========================

If Docker Desktop is not already installed, please follow these steps.

Download
--------

Download the installer for your OS from `Docker Desktop <https://www.docker.com/products/docker-desktop/>`__.

Running the Installer
----------------------

Double-click the downloaded installer to start installation.

Confirm that "Install required Windows components for WSL 2" or
"Install required Enable Hyper-V Windows Features" is selected, and
click the OK button.

|image0|

When installation is complete, click the "close" button to close the screen.

|image1|

Starting Docker Desktop
-----------------------

Click "Docker Desktop" in the Windows menu to start it.

After Docker Desktop starts, the terms of service will be displayed. Check "I accept the terms" and click the "Accept" button.

A tutorial start prompt will appear, but here we'll click "Skip tutorial" to skip it.
After clicking "Skip tutorial", the Dashboard will be displayed.

|image3|

Configuration
=============

OpenSearch needs the kernel setting ``vm.max_map_count`` to be 262144 or higher.
With the WSL 2 backend of Docker Desktop, open a command prompt and set the value in the ``docker-desktop`` distribution:

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

If OpenSearch stops starting after you restart Windows or Docker Desktop, check this value again.
For Linux and other environments, see `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__ in the OpenSearch documentation.

Setting Up |Fess|
=================

Creating Startup Files
----------------------

Create a directory and download `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ and `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_.

.. note::

   ``compose-opensearch3.yaml`` is an additional configuration file for using OpenSearch 3.x.
   It is used in combination with ``compose.yaml``.

You can also download them using the curl command as follows:

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

Starting |Fess|
---------------

Start |Fess| with the docker compose command.

Open a command prompt, navigate to the folder containing the compose.yaml file, and execute the following command:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Startup may take several minutes.
   You can check the logs with the following command:

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   You can exit the log display with ``Ctrl+C``.


Verification
============

.. note::

   Once startup is complete, access the following URLs in your browser to verify.

   - **Search:** http://localhost:8080/
   - **Admin console:** http://localhost:8080/admin/

The default administrator account username/password is admin/admin.

.. warning::

   At the first login, |Fess| asks you to set a new administrator password (8 characters or more).

Users, roles, and groups are managed by |Fess| itself, under **User** in the left menu of the admin console.
By default, users who have the ``admin`` role are administrators (the ``authentication.admin.roles`` setting).

The search screen has nothing to find until you crawl something.
To crawl a first website and search it, continue with :doc:`Crawl Configuration and Search <quick-start>` in the Quick Start Guide.

Other
=====

Stopping |Fess|
---------------

To stop |Fess|, execute the following command in the folder where you started |Fess|:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

To stop and remove containers:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   To also remove volumes with the ``down`` command, add the ``-v`` option.
   Note that this will delete all data.

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

Changing Administrator Password
--------------------------------

To change the password again after the first login:

1. Access http://localhost:8080/admin/ and log in.
2. In the left menu, select **User** → **User**.
3. Click the ``admin`` user, and then click **Edit**.
4. Enter the new password in **Password** and **Password (Confirm)**, and click **Update**.

Next Steps
==========

Now that |Fess| is set up, refer to the following documentation to get started:

- :doc:`quick-start` — Crawl your first site, and then try your own data
- :doc:`15.10/install/run` — Detailed startup, stop, and configuration
- :doc:`15.10/admin/index` — Administrator guide (crawl settings, user management, etc.)
- :doc:`15.10/user/index` — User guide (how to search)

If you encounter any issues, refer to :doc:`15.10/install/troubleshooting`.

.. |image0| image:: ../resources/images/en/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/en/install/dockerdesktop-2.png
.. |image3| image:: ../resources/images/en/install/dockerdesktop-4.png
