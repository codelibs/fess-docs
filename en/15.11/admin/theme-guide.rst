=====
Theme
=====

Overview
========

The Theme feature manages themes — a bundled set of static assets (HTML / CSS / JavaScript, etc.) that define the appearance of the search interface. A theme is uploaded as a ZIP archive and extracted into the theme directory on the server (default: ``themes``, configurable via ``theme.directory.path``). Each theme root must contain a ``theme.yml`` manifest that describes the theme's metadata.

The search interface is always a theme. When no default theme is set, |Fess| uses ``standard``, the theme bundled with it. The bundled theme cannot be deleted. Installing a theme named ``standard`` replaces it, which updates the standard search screen without a new |Fess| release. To make changes of your own, copy it under a new name (see :ref:`theme-customize-bundled`).

The bundled theme was named ``bootstrap`` up to 15.10. ``theme.default=bootstrap``, a virtual host key ``bootstrap`` and ``/themes/bootstrap/`` URLs still select it. The name ``bootstrap`` is reserved: a theme of that name cannot be uploaded or installed.

.. note::
   JSP-based themes (``fess-theme-*`` JAR theme plugins) were removed in 15.9. Use a theme to change the look (see :ref:`upgrade-159-static-theme`).
   The ``admin-theme`` role is required to perform operations on this page (the ``admin-theme-view`` role is sufficient for read-only access).

Obtaining a Theme
=================

The themes developed by the |Fess| project are published as ZIP archives under
https://maven.codelibs.org/release/org/codelibs/fess/themes/ , at
``<name>/<version>/<name>-<version>.zip`` with a ``.sha1`` checksum beside each one.

A theme's version states the |Fess| line it targets: ``15.11.0`` is a theme for |Fess| 15.11, and
its ``minFessVersion`` says the same. There is no upper-bound field. A published archive never
changes, so an upper bound could not be added afterwards for a theme that stops working on a later
|Fess|; that a theme is not published for a line says the same thing, at the point it is known.

There are three ways to install one.

* Install it from the repository on this page, as described in `Installing from the Repository`_
  below.
* ``bin/fess-setup install theme <name>`` downloads the theme built for this |Fess|, checks it
  against the published checksum and installs it. See :doc:`../install/fess-setup`.
* Download the ZIP and upload it on this page, as described in `Uploading a Theme`_ below.

A theme can also be packaged from a checkout of the
`fess-themes <https://github.com/codelibs/fess-themes>`__ repository, which always matches the
source you are looking at; see :doc:`../dev/theme-development`.

Management Operations
=====================

Display Method
--------------

To open the registered theme list page shown below, click [System > Theme] in the left menu.

|image0|

Theme List
----------

The list page displays the themes registered in the theme directory. The columns shown for each entry are as follows.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - Thumbnail
     - Displays ``thumbnail.png`` located in the theme directory. Not shown if the file does not exist.
   * - Name
     - The theme name (the theme's directory name). Click to open the details page.
   * - Display Name
     - The ``displayName`` field from the manifest.
   * - Version
     - The ``version`` field from the manifest.
   * - Default
     - A check mark is shown when the theme is set as the default theme.
   * - Actions
     - A Delete button is shown to remove the theme (not shown for the default theme).

Table: Theme List Columns


Setting the Default Theme
--------------------------

Select a theme from the [Default Theme] pull-down menu at the top of the list page and click the [Set] button to set the default theme applied to the search interface. Selecting [(no default)] and clicking [Set] clears the default theme assignment, and the bundled ``standard`` theme is used again. After saving, the theme information is reloaded and the change takes effect immediately.


Installing from the Repository
------------------------------

The list page also installs themes published in the theme repository (``theme.repositories``, by default https://maven.codelibs.org/release/org/codelibs/fess/themes/ ).

In the "Install Theme" section below the list, pick the theme and then its version.

1. Select the theme in the [Name] pull-down and click [Select]. The page then shows the name of the theme and a [Version] pull-down.
2. Select the version and click [Install]. The newest stable version is selected beforehand; a prerelease version is selected beforehand only when the theme has no stable version.

When the repository's index cannot be read, or no theme is published, the section shows a message instead. Install the theme by uploading its ZIP file in that case (see `Uploading a Theme`_).

The ZIP is downloaded from the repository, checked against its published ``.sha1`` checksum and then installed in the same way as an upload, so the same checks apply. Set the theme as the default afterwards to use it.


Uploading a Theme
-----------------

Click the [Upload] button to open the upload page. Select a theme ZIP file in "Theme ZIP File" and click the [Upload] button to install the theme.

|image1|

* Only ``.zip`` archives can be uploaded.
* The maximum upload size is 50 MB by default (``theme.upload.max.size``).
* The ZIP archive must contain a ``theme.yml`` manifest at its root.

If a theme with the same name already exists, it is replaced. The replaced theme is retained as a backup for a fixed period (default 7 days, ``theme.upload.attic.retention.days``).

If the uploaded archive fails manifest validation, or if the extracted size, entry count, or compression ratio exceeds the server limits (zip bomb protection), the installation is rejected and an error message is displayed.


theme.yml Manifest
------------------

Place a ``theme.yml`` file (YAML format) at the root of the theme to describe the theme's metadata. The available fields are as follows.

.. tabularcolumns:: |p{3cm}|p{2cm}|p{7cm}|
.. list-table::
   :header-rows: 1

   * - Field
     - Required
     - Description
   * - ``apiVersion``
     - Required
     - Specify ``fess.codelibs.org/v1``.
   * - ``kind``
     - Required
     - Specify ``StaticTheme``.
   * - ``name``
     - Required
     - The theme name. Must match the pattern ``^[a-z0-9][a-z0-9_-]{0,63}$`` and must match the theme's directory name.
   * - ``displayName``
     - Required
     - The name displayed on screen (up to 4096 characters).
   * - ``version``
     - Required
     - The version in SemVer format (e.g. ``1.0.0``).
   * - ``author``
     - Optional
     - The author.
   * - ``description``
     - Optional
     - A description.
   * - ``license``
     - Optional
     - The license.
   * - ``homepage``
     - Optional
     - The homepage URL.
   * - ``minFessVersion``
     - Optional
     - The minimum |Fess| version supported by this theme.
   * - ``supportedLocales``
     - Optional
     - The locales supported by this theme.
   * - ``entry``
     - Optional
     - The entry point file (default: ``index.html``).
   * - ``spaFallback``
     - Optional
     - Deprecated and no longer read. Since 15.9 the entry file is always served for the search interface paths.

Table: theme.yml Fields


Deleting a Theme
----------------

A theme can be deleted using the Delete button on the list page or the [Delete] button on the details page. A theme that is set as the default theme cannot be deleted. Clear the default theme assignment before deleting. Deleted themes are retained as a backup for a fixed period (default 7 days, ``theme.upload.attic.retention.days``).


Reload
------

If you have edited the theme directory directly on the server, click the [Reload] button to reload the theme information from disk into memory.


Theme Details
-------------

Click a theme name on the list page to open the details page. The details page shows the manifest contents (name, display name, version, default status, and health).


.. _theme-settings:

Theme Settings
--------------

Some themes let an administrator change their behavior by passing settings. Enter the settings in "Theme Settings" on the [System] tab of [System > General] of the admin console, one ``key=value`` per line (see :doc:`general-guide`). |Fess| does not interpret them; it passes them to the theme as ``theme_settings`` in ``GET /api/v2/ui/config`` (see :doc:`../api/api-uiconfig`). Each theme defines the keys it accepts and what their values mean.

The values are visible to every user of the search UI, so do not enter secrets such as passwords.

``filesearch.roots`` of the File Search Theme
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The File Search theme (``filesearch``, version 15.10.6 or later) lets you choose the folders shown at the top level of its folder tree with ``filesearch.roots``. Without it, the tree starts at the sources (hosts). It requires |Fess| 15.10 or later.

::

    filesearch.roots=smb://server/share/Documents/|file:/data/docs/

- The value is a list of URL prefixes separated by ``|``. Spaces around an item are ignored; a space inside an item is part of the URL.
- Write each prefix as the ``url`` field of a search result stores it: ``smb:`` URLs decoded (``smb://server/share/My Docs/``), ``file:`` URLs percent-encoded (``file:/data/My%20Docs/``). A trailing ``/`` is added when it is missing.
- At most 20 roots are used, and the percent-encoded roots together must also fit in a size limit (fewer fit when paths contain Japanese characters). Roots are taken in the order written and the rest are ignored, so put the important ones first. One root can have up to 500 characters. An item that is not a URL, contains a control character, or lies inside another item is also ignored.
- The top level of the tree is exactly the folders you listed, in alphabetical order. A folder with no document under the current keyword and filters is not shown, so a mistyped prefix shows up as a missing folder.
- The folders only change where the tree starts. They are not access control: the search scope and the documents a user can see do not change. Use roles to restrict what users can see (see :doc:`../config/security-role`).

Configuration Properties
=========================

The main configuration settings for the Theme feature can be changed in ``fess_config.properties``.

.. tabularcolumns:: |p{6cm}|p{3cm}|p{5cm}|
.. list-table::
   :header-rows: 1

   * - Property
     - Default
     - Description
   * - ``theme.directory.path``
     - ``themes``
     - The directory used to store themes (relative to the servlet context, or an absolute path).
   * - ``theme.upload.max.size``
     - ``52428800``
     - The maximum ZIP upload size in bytes (approximately 50 MB).
   * - ``theme.upload.max.extracted.size``
     - ``209715200``
     - The maximum total size after extraction in bytes (approximately 200 MB).
   * - ``theme.upload.max.entries``
     - ``1000``
     - The maximum number of entries allowed in the ZIP.
   * - ``theme.upload.max.compression.ratio``
     - ``100``
     - The maximum compression ratio per entry.
   * - ``theme.upload.zip.ratio.max``
     - ``50``
     - The cumulative compression ratio limit (zip bomb protection).
   * - ``theme.upload.zip.ratio.check.threshold.bytes``
     - ``65536``
     - The number of compressed bytes at which cumulative compression ratio evaluation begins.
   * - ``theme.upload.attic.retention.days``
     - ``7``
     - The number of days to retain backups of replaced or deleted themes.
   * - ``theme.repositories``
     - ``https://maven.codelibs.org/release/org/codelibs/fess/themes/``
     - The repository URLs (comma separated) that themes are installed from.

Table: Theme Configuration Properties

.. |image0| image:: ../../../resources/images/en/15.11/admin/theme-1.png
.. |image1| image:: ../../../resources/images/en/15.11/admin/theme-2.png
