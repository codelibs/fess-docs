==================================
Git Connector
==================================

Overview
========

The Git Connector provides functionality to retrieve files from Git repositories
and register them in the |Fess| index.

This feature requires the ``fess-ds-git`` plugin.

Supported Repositories
======================

- GitHub (public/private)
- GitLab (public/private)
- Bitbucket (public/private)
- Local Git repositories
- Other Git hosting services

Prerequisites
=============

1. Plugin installation is required
2. Authentication credentials are required for private repositories
3. Read access to the repository is required

Plugin Installation
-------------------

Install from "System" -> "Plugins" in the admin console.

Or refer to :doc:`../../admin/plugin-guide` for details.

Configuration
=============

Configure from admin console via "Crawler" -> "Data Store" -> "Create New".

Basic Settings
--------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Item
     - Example
   * - Name
     - Project Git Repository
   * - Handler Name
     - GitDataStore
   * - Enabled
     - On

Parameter Settings
------------------

Public repository example:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,
    prev_commit_id=

Private repository example (with authentication):

::

    uri=https://github.com/company/private-repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN
    base_url=https://github.com/company/private-repo/blob/master/
    extractors=text/.*:textExtractor,application/xml:textExtractor,
    prev_commit_id=

Parameter List
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``uri``
     - Yes
     - Git repository URI (for cloning). Do not put credentials (user name, password, token) in the URI; specify them with ``username`` and ``password`` instead. ``uri`` is not encrypted
   * - ``base_url``
     - No
     - Base URL for file viewing. If not set, URLs will be empty and automatic deletion of removed files will be disabled
   * - ``username``
     - No
     - Git authentication username. Used with ``password``
   * - ``password``
     - No
     - Git authentication password or token. Used with ``username``. Stored encrypted
   * - ``extractors``
     - No
     - Extractor settings by MIME type. It does not limit which files are indexed
   * - ``default_extractor``
     - No
     - Fallback extractor when no MIME pattern matches (default: ``tikaExtractor``)
   * - ``prev_commit_id``
     - No
     - Previous commit ID (for incremental crawl). Automatically updated after successful crawl
   * - ``commit_id``
     - No
     - Target commit ID (default: HEAD). Branch or tag can be specified (for a tag, see also "Specifying a Branch" below)
   * - ``ref_specs``
     - No
     - Git ref specs (default: ``+refs/heads/*:refs/heads/*``). To fetch tags, specify ``+refs/tags/*:refs/tags/*`` (see "Specifying a Branch" below)
   * - ``repository_path``
     - No
     - Local repository path. If not set, a temporary directory is created and cleaned up after crawl
   * - ``include_pattern``
     - No
     - File path inclusion filter (regex)
   * - ``exclude_pattern``
     - No
     - File path exclusion filter (regex)
   * - ``max_size``
     - No
     - Maximum file size to index in bytes (default: ``10000000``)
   * - ``cache_threshold``
     - No
     - Threshold in bytes for switching between memory and disk buffering (default: ``1000000``)
   * - ``readInterval``
     - No
     - Wait time in milliseconds after a file whose processing failed with an unexpected error. There is no wait between files which are processed normally (default: ``0``)

Script Settings
---------------

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    cache=""
    digest=author.toExternalString()
    anchor=
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Field
     - Description
   * - ``url``
     - File URL
   * - ``path``
     - File path within repository
   * - ``name``
     - File name
   * - ``content``
     - File text content
   * - ``contentLength``
     - Content length
   * - ``timestamp``
     - Last modified date
   * - ``mimetype``
     - File MIME type
   * - ``author``
     - Last commit author information (PersonIdent)
   * - ``committer``
     - Committer information (PersonIdent). May differ from author
   * - ``uri``
     - Git repository URI

Git Repository Authentication
=============================

GitHub Personal Access Token
----------------------------

1. Generate Personal Access Token on GitHub
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Access https://github.com/settings/tokens:

1. Click "Generate new token" -> "Generate new token (classic)"
2. Enter token name (e.g., |Fess| Crawler)
3. Check "repo" in scopes
4. Click "Generate token"
5. Copy the generated token

2. Set the token as the password
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN

GitLab Private Token
--------------------

1. Generate Access Token on GitLab
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

GitLab User Settings -> Access Tokens:

1. Enter token name
2. Check "read_repository" in scopes
3. Click "Create personal access token"
4. Copy the generated token

2. Set the token as the password
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://gitlab.com/company/repo.git
    username=your_username
    password=YOUR_GITLAB_TOKEN

Authentication with Username and Password
-----------------------------------------

Specify credentials with the ``username`` and ``password`` parameters instead of embedding them in ``uri``:

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN

Credentials are used only when both ``username`` and ``password`` are specified.

.. warning::
   Do not put credentials in ``uri`` (for example ``https://<token>@github.com/...``). ``uri`` is not encrypted and is shown as is in the data store settings of the admin console and in the Admin API. ``password`` is encrypted when saved. A setting with credentials embedded in the URI still works, but split it into ``username`` and ``password``.

.. note::
   The Git connector supports only HTTP/HTTPS authentication (username and password, or an access token). SSH key authentication (``git@...`` style URIs) is not supported. Use an HTTPS-style URI.

Extractor Settings
==================

Extractors by MIME Type
-----------------------

Specify extractors by file type using ``extractors`` parameter:

::

    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,application/json:textExtractor,

Format: ``<MIME type regex>:<extractor name>,``

Default Extractors
~~~~~~~~~~~~~~~~~~

- ``textExtractor`` - For text files
- ``tikaExtractor`` - For binary files (PDF, Word, etc.)

Crawl Text Files Only
~~~~~~~~~~~~~~~~~~~~~

To limit the crawl to text files, filter by file extension with ``include_pattern`` (a regular expression that must match the whole file path):

::

    include_pattern=.*\.(txt|md|rst|csv|html?|xml|json|ya?ml)

Crawl All Files
~~~~~~~~~~~~~~~

All files are crawled by default. The following setting does not change which files are crawled; it only makes every file be extracted with Tika:

::

    extractors=.*:tikaExtractor,

Specific File Types Only
~~~~~~~~~~~~~~~~~~~~~~~~

To crawl only specific file types, filter by file extension with ``include_pattern``:

::

    # Markdown, YAML, JSON only
    include_pattern=.*\.(md|ya?ml|json)

Incremental Crawl
=================

Crawl Only Changes Since Last Commit
------------------------------------

After initial crawl, set ``prev_commit_id`` to the previous commit ID:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    prev_commit_id=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0

.. note::
   ``prev_commit_id`` is automatically updated to the latest commit ID after a successful crawl.
   Set it to empty for the initial crawl to process all files; subsequent crawls will only process changes.

Handling Deleted Files
----------------------

When ``base_url`` is set, files detected as deleted via Git DiffEntry (``ChangeType.DELETE``) are automatically removed from the index. When a file is renamed (``ChangeType.RENAME``), the document at the old path is deleted and the file at the new path is re-indexed.

.. note::
   Automatic deletion of removed files is only effective when ``base_url`` is set. If ``base_url`` is not set, the document URL is empty, so deletion is not performed.

If the document of a removed or renamed file cannot be deleted, a failure URL is recorded and ``prev_commit_id`` is not updated, so the next run processes the same difference again.

Usage Examples
==============

GitHub Public Repository
------------------------

Parameters:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,

Script:

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    last_modified=timestamp
    mimetype=mimetype

GitHub Private Repository
-------------------------

Parameters:

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN
    base_url=https://github.com/company/repo/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,

Script:

::

    url=url
    title=name
    content=content
    digest=author.toExternalString()
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

GitLab (Self-Hosted)
--------------------

Parameters:

::

    uri=https://gitlab.company.com/team/project.git
    username=your_username
    password=glpat-abc123
    base_url=https://gitlab.company.com/team/project/-/blob/main/
    extractors=text/.*:textExtractor,
    prev_commit_id=

Script:

::

    url=url
    host="gitlab.company.com"
    site="gitlab.company.com/team/project/" + path
    title=name
    content=content
    last_modified=timestamp

Crawl Documentation Only (Markdown Files)
-----------------------------------------

Parameters:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/markdown:textExtractor,text/plain:textExtractor,
    include_pattern=.*\.(md|txt)

Script:

::

    url=url
    title=name
    content=content
    last_modified=timestamp

Crawl Specific Directory Only
-----------------------------

Filter with ``include_pattern`` (a regular expression that must match the whole file path):

::

    include_pattern=docs/.*|README.*

Troubleshooting
===============

Authentication Error
--------------------

**Symptom**: ``Authentication failed`` or ``Not authorized``

**Check**:

1. Verify Personal Access Token is correct
2. Verify token has appropriate permissions (``repo`` scope)
3. Verify URI format is correct:

   ::

       # Correct
       uri=https://github.com/company/repo.git
       username=your_username
       password=YOUR_TOKEN

       # Wrong
       uri=https://github.com/company/repo.git?token=...

4. Verify token has not expired

Repository Not Found
--------------------

**Symptom**: ``Repository not found``

**Check**:

1. Verify repository URL is correct
2. Verify repository exists and is not deleted
3. Verify authentication credentials are correct
4. Verify access permissions to repository

Files Not Retrieved
-------------------

**Symptom**: Crawl succeeds but 0 files

**Check**:

1. Verify ``include_pattern`` / ``exclude_pattern`` do not filter out the files
2. Verify repository contains files
3. Verify script settings are correct
4. Verify files exist on target branch
5. In an incremental crawl, 0 files are processed if there are no changes since ``prev_commit_id``

Certain Files Are Not Crawled
-----------------------------

**Symptom**: Certain files are not crawled

**Solution**:

``extractors`` does not limit which files are indexed, so adding MIME types to it does not add files. Check the following:

- The file path matches ``include_pattern`` (if set) and does not match ``exclude_pattern``. Each is a regular expression that must match the whole path inside the repository
- The file size does not exceed ``max_size`` (default: ``10000000`` bytes)

Large Repositories
------------------

**Symptom**: Crawl takes long time or runs out of memory

**Solution**:

1. Exclude unneeded files with ``exclude_pattern``
2. Filter specific directories with ``include_pattern``
3. Use incremental crawl (``prev_commit_id`` setting)
4. Adjust crawl interval

Specifying Branch
-----------------

To crawl a branch other than the default, specify the branch name or tag using the ``commit_id`` parameter:

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/develop/
    commit_id=develop

To crawl a tag, the tag must be fetched. If the default ``ref_specs`` does not fetch tags, specify ``ref_specs=+refs/tags/*:refs/tags/*`` (only tags are fetched, not branches):

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/v1.0/
    commit_id=v1.0
    ref_specs=+refs/tags/*:refs/tags/*

URL Generation
==============

base_url Setting Patterns
-------------------------

**GitHub**:

::

    base_url=https://github.com/user/repo/blob/master/

**GitLab**:

::

    base_url=https://gitlab.com/user/repo/-/blob/main/

**Bitbucket**:

::

    base_url=https://bitbucket.org/user/repo/src/master/

The URL is generated by simply concatenating ``base_url`` and the file path (no separator is inserted). Therefore, ``base_url`` must end with a trailing ``/``.

In the file path, only ``%``, ``#`` and ``?`` are percent-encoded (``%`` becomes ``%25``, ``#`` becomes ``%23`` and ``?`` becomes ``%3F``), so that a file name containing them is not read as an escape sequence, a fragment or a query. For example, ``100%.txt`` becomes ``100%25.txt``. All other characters, including ``/``, spaces and non-ASCII characters, are kept as is, and ``base_url`` is not modified. The encoding is applied once, so a ``%23`` that is already in a file name becomes ``%2523``. The same URL is used to delete removed files. The ``path`` field is not encoded, so a URL built in a script (``"https://..." + path``) is not encoded either.

URL Generation in Script
------------------------

::

    url=url
    title=name
    content=content

Or custom URL:

::

    url="https://github.com/mycompany/repo/blob/main/" + path
    title=name
    content=content

Reference
=========

- :doc:`ds-overview` - DataStore Connector Overview
- :doc:`ds-database` - Database Connector
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- `GitHub Personal Access Tokens <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token>`_
- `GitLab Personal Access Tokens <https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html>`_

