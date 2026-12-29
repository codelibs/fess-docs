==================================
Salesforce Connector
==================================

.. note::

   ``auth_type=oauth_client_credentials`` is experimental. It has not been verified with a Salesforce org (:doc:`../experimental-features`).

Overview
========

The Salesforce Connector provides functionality to retrieve data from Salesforce objects
(standard objects, custom objects) and register them in the |Fess| index.

This feature requires the ``fess-ds-salesforce`` plugin.

Supported Objects
=================

- **Standard Objects**: Predefined standard objects (Account, Contact, Lead, Opportunity, Case, Solution, etc.). The set of standard objects is fixed and ALL of them are retrieved on every crawl.
- **Custom Objects**: User-defined objects specified via the ``custom`` parameter (objects whose API names end with ``__c``).

.. note::

   Standard objects are always crawled in full (you cannot individually select which standard objects to crawl). To exclude unwanted objects, use URL filtering via ``include_pattern`` / ``exclude_pattern``.

Standard Object List
--------------------

The following standard objects are crawled. The "Object Name" is the identifier used in field mapping (e.g. ``<ObjectName>.title``); ``object.type`` is the object-type value you can reference in scripts.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - Object Name
     - ``object.type``
     - Description
   * - ``ACCOUNT``
     - ``Account``
     - Account
   * - ``CONTACT``
     - ``Contact``
     - Contact
   * - ``LEAD``
     - ``Lead``
     - Lead
   * - ``OPPORTUNITY``
     - ``Opportunity``
     - Opportunity
   * - ``CASE``
     - ``Case``
     - Case
   * - ``SOLUTION``
     - ``Solution``
     - Solution
   * - ``CONTRACT``
     - ``Contract``
     - Contract
   * - ``ORDER``
     - ``Order``
     - Order
   * - ``CAMPAIGN``
     - ``Campaign``
     - Campaign
   * - ``PRODUCT2``
     - ``Product2``
     - Product
   * - ``PRICEBOOK2``
     - ``Pricebook2``
     - Price Book
   * - ``ASSET``
     - ``Asset``
     - Asset
   * - ``ASSET_RELATIONSHIP``
     - ``AssetRelationship``
     - Asset Relationship
   * - ``TASK``
     - ``Task``
     - Task
   * - ``USER``
     - ``User``
     - User
   * - ``COLLABORATION_GROUP``
     - ``CollaborationGroup``
     - Chatter Group
   * - ``IDEA``
     - ``Idea``
     - Idea
   * - ``RECOMMENDATION``
     - ``Recommendation``
     - Recommendation
   * - ``QUICK_TEXT``
     - ``QuickText``
     - Quick Text
   * - ``MACRO``
     - ``Macro``
     - Macro
   * - ``LIST_EMAIL``
     - ``ListEmail``
     - List Email
   * - ``IMAGE``
     - ``Image``
     - Image
   * - ``DAND_B_COMPANY``
     - ``DandBCompany``
     - D&B Company

Prerequisites
=============

1. Plugin installation is required
2. A Salesforce external client app or connected app must be created
3. OAuth authentication must be configured
4. Read access to objects is required

Plugin Installation
-------------------

Install from the admin console under "System" -> "Plugins".

Or, see :doc:`../../admin/plugin-guide` for details.

Configuration
=============

Configure in the admin console under "Crawler" -> "Data Store" -> "Create New".

Basic Settings
--------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Item
     - Example
   * - Name
     - Salesforce CRM
   * - Handler Name
     - SalesforceDataStore
   * - Enabled
     - On

Parameter Configuration
-----------------------

OAuth Token authentication (recommended):

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true
    custom=FessObj,CustomProduct
    FessObj.title=Name
    FessObj.contents=Name,Description__c
    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c

OAuth Client Credentials authentication:

::

    base_url=https://MyDomainName.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9...
    client_secret=...
    number_of_threads=1
    ignore_error=true

OAuth Password authentication (being retired by Salesforce):

.. warning::

   Salesforce retires the OAuth 2.0 username-password flow for connected apps on February 20, 2027, and external client apps do not support it.
   Move to ``oauth_client_credentials`` or ``oauth_token``.

::

    base_url=https://login.salesforce.com
    auth_type=oauth_password
    username=admin@example.com
    password=YourPassword
    client_id=3MVG9...
    client_secret=1234567890ABCDEF
    security_token=AbCdEfGhIjKlMnOpQrSt
    number_of_threads=1
    ignore_error=true

Parameter List
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parameter
     - Required
     - Description
   * - ``base_url``
     - For oauth_client_credentials
     - Salesforce URL (default: ``https://login.salesforce.com``, Sandbox: ``https://test.salesforce.com``). For ``oauth_client_credentials``, set the My Domain URL of the org; these two URLs are not supported
   * - ``auth_type``
     - Yes
     - Authentication type (``oauth_client_credentials``, ``oauth_token`` or ``oauth_password``)
   * - ``username``
     - For oauth_token and oauth_password
     - Salesforce username
   * - ``client_id``
     - Yes
     - Consumer Key of the external client app or connected app
   * - ``private_key``
     - For oauth_token
     - Private key (PEM format, newlines as ``\n``)
   * - ``client_secret``
     - For oauth_client_credentials and oauth_password
     - Consumer Secret of the external client app or connected app
   * - ``password``
     - For oauth_password
     - Salesforce password
   * - ``security_token``
     - For oauth_password
     - User's security token
   * - ``number_of_threads``
     - No
     - Number of parallel processing threads (default: 1)
   * - ``ignore_error``
     - No
     - What to do when a batch or a batch status request fails (default: true). With ``true``, that object is skipped, a failure URL (``SalesforceDataStore:<object name>``) is recorded and the crawl goes on; with ``false``, it stops at once. Either way the crawl fails, and the documents of earlier crawls are not deleted as stale (documents with an expiry date still expire). A batch that Salesforce marks as ``NotProcessed`` is treated as failed
   * - ``custom``
     - No
     - Custom object names (comma-separated)
   * - ``<object>.title``
     - No
     - Field name to use for title
   * - ``<object>.contents``
     - No
     - Field names to use for content (comma-separated)
   * - ``<object>.descriptions``
     - No
     - Field names for description (comma-separated)
   * - ``<object>.thumbnail``
     - No
     - Field name for thumbnail
   * - ``include_pattern``
     - No
     - URL filter include pattern (regex)
   * - ``exclude_pattern``
     - No
     - URL filter exclude pattern (regex)
   * - ``refresh_token_interval``
     - No
     - Token refresh interval in seconds for ``oauth_client_credentials`` and ``oauth_token`` (default: 3540). Keep it shorter than the session timeout set in Salesforce
   * - ``proxy_host``
     - No
     - HTTP proxy hostname
   * - ``proxy_port``
     - Required if proxy_host is set
     - HTTP proxy port number
   * - ``connection_timeout``
     - No
     - Connection timeout of each request to Salesforce in milliseconds (default: 20000, 0: no timeout)
   * - ``read_timeout``
     - No
     - Read timeout of each request to Salesforce in milliseconds (default: 0, no timeout). A timed out request skips that object or aborts the crawl. Either way the crawl fails, and the documents of earlier crawls are not deleted as stale

Script Configuration
--------------------

::

    title="[" + object.type + "] " + object.title
    digest=object.description
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Available Fields
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Field
     - Description
   * - ``object.type``
     - Object type (e.g., Case, User, Solution)
   * - ``object.title``
     - Object name
   * - ``object.description``
     - Object description
   * - ``object.content``
     - Object text content
   * - ``object.id``
     - Object ID
   * - ``object.content_length``
     - Content length
   * - ``object.created``
     - Creation date/time
   * - ``object.last_modified``
     - Last modified date/time
   * - ``object.url``
     - Object URL
   * - ``object.thumbnail``
     - Thumbnail URL

Scripts can also read the data store parameters, except ``password``, ``security_token``, ``client_secret`` and ``private_key``.

Salesforce Connected App Configuration
======================================

1. Create Connected App
-----------------------

In Salesforce Setup:

1. Open "App Manager"
2. Click "New Connected App"
3. Enter basic information:

   - Connected App Name: |Fess| Crawler
   - API Name: Fess_Crawler
   - Contact Email: your-email@example.com

4. Check "Enable API (Enable OAuth Settings)"

.. note::

   Since Spring '26, Salesforce restricts the creation of new connected apps and recommends external client apps instead. Existing connected apps can still be used.

2. Configure OAuth Token Authentication (Recommended)
-----------------------------------------------------

In OAuth settings:

1. Check "Use digital signatures"
2. Upload certificate (created using steps below)
3. Selected OAuth Scopes:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

4. Click "Save"
5. Copy Consumer Key

Creating the certificate:

::

    # Generate private key
    openssl genrsa -out private_key.pem 2048

    # Generate certificate
    openssl req -new -x509 -key private_key.pem -out certificate.crt -days 365

    # Verify private key
    cat private_key.pem

Upload the certificate (certificate.crt) to Salesforce and
set the private key (private_key.pem) contents in the parameter.

3. Configure OAuth Client Credentials Authentication
----------------------------------------------------

In an external client app or a connected app:

1. Add the OAuth scope "Manage user data via APIs (api)"
2. Enable the client credentials flow
3. Set the user that the flow runs as ("Run As"). The crawl reads Salesforce as this user, so grant it access to the objects to be indexed
4. Copy Consumer Key and Consumer Secret

Set ``base_url`` to the My Domain URL of the org (see "My Domain" in Setup). ``https://login.salesforce.com`` and ``https://test.salesforce.com`` are not supported by this flow.

4. Configure OAuth Password Authentication
------------------------------------------

In OAuth settings:

1. Callback URL: ``https://localhost`` (not used but required)
2. Selected OAuth Scopes:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

3. Click "Save"
4. Copy Consumer Key and Consumer Secret

Obtaining security token:

1. Open personal settings in Salesforce
2. Click "Reset My Security Token"
3. Copy the token sent via email

5. Authorize Connected App
--------------------------

In "Manage" -> "Manage Connected Apps":

1. Select the created connected app
2. Click "Edit"
3. Change "Permitted Users" to "Admin approved users are pre-authorized"
4. Assign profiles or permission sets

Custom Object Configuration
===========================

Crawling Custom Objects
-----------------------

Specify custom object names in the ``custom`` parameter:

::

    custom=FessObj,CustomProduct,ProjectTask

Field mapping for each object:

::

    FessObj.title=Name
    FessObj.contents=Name,Description__c,Notes__c

    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c,Specifications__c

    ProjectTask.title=Task_Name__c
    ProjectTask.contents=Task_Name__c,Task_Description__c

Field Mapping Rules
~~~~~~~~~~~~~~~~~~~

- ``<object_name>.title`` - Field to use for title (single field)
- ``<object_name>.contents`` - Fields to use for content (comma-separated for multiple)
- ``<object_name>.descriptions`` - Fields to use for description (comma-separated for multiple)
- ``<object_name>.thumbnail`` - Field to use for thumbnail (single field)

Field names are not case-sensitive. A field which is ``null`` or which a record does not have (for example, a relationship field such as ``Owner.Name``) is left empty.

.. note::

   For standard object field mapping, use the UPPER_SNAKE_CASE object name from the "Object Name" column in the `Standard Object List`_ section
   (e.g. ``ACCOUNT.title=Name``, ``DAND_B_COMPANY.title=Name``).
   For custom objects, use the API name directly (e.g. ``Product__c.title=Name``).

Usage Examples
==============

Crawl Standard Objects
----------------------

Parameters:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true

Script:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    digest=object.description
    created=object.created
    timestamp=object.last_modified
    url=object.url

Crawl Custom Objects
--------------------

Parameters:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=2
    ignore_error=true
    custom=Product__c,Contract__c
    Product__c.title=Name
    Product__c.contents=Name,Description__c,Category__c
    Contract__c.title=Contract_Name__c
    Contract__c.contents=Contract_Name__c,Terms__c,Notes__c

Script:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Crawl Sandbox Environment
-------------------------

Parameters:

::

    base_url=https://MyDomainName--SandboxName.sandbox.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    client_secret=1234567890ABCDEF1234567890ABCDEF
    number_of_threads=1
    ignore_error=true

Script:

::

    title="[SANDBOX] [" + object.type + "] " + object.title
    content=object.content
    timestamp=object.last_modified
    url=object.url

Troubleshooting
===============

Authentication Error
--------------------

**Symptom**: ``Authentication failed`` or ``invalid_grant``

**Check**:

1. For OAuth Token authentication:

   - Verify Consumer Key is correct
   - Verify private key is copied correctly (newlines should be ``\n``)
   - Verify certificate is uploaded to Salesforce
   - Verify username is correct

2. For OAuth Password authentication:

   - Verify Consumer Key and Consumer Secret are correct
   - Verify security token is correct
   - Verify password and security token are not concatenated (set separately)

3. For OAuth Client Credentials authentication:

   - Verify ``base_url`` is the My Domain URL of the org
   - Verify the client credentials flow is enabled and a "Run As" user is set
   - Verify Consumer Key and Consumer Secret are correct

4. Common:

   - Verify base_url is correct (production or sandbox environment)
   - Verify connected app is authorized

Cannot Retrieve Objects
-----------------------

**Symptom**: Crawl succeeds but 0 objects found

**Check**:

1. Verify user has read permissions on objects
2. For custom objects, verify object name is correct (API Name)
3. Verify field mapping is correct
4. Check logs for error messages

Custom Object Names
-------------------

Verify custom object API Name:

1. Open "Object Manager" in Salesforce Setup
2. Select the custom object
3. Copy the "API Name" (usually ends with ``__c``)

Example:

- Label: Product
- API Name: Product__c (use this)

Verify Field Names
------------------

Verify custom field API Name:

1. Open "Fields & Relationships" for the object
2. Select the custom field
3. Copy the "Field Name" (usually ends with ``__c``)

Example:

- Field Label: Product Description
- Field Name: Product_Description__c (use this)

API Rate Limiting
-----------------

**Symptom**: ``REQUEST_LIMIT_EXCEEDED``

**Resolution**:

1. Reduce ``number_of_threads`` (set to 1)
2. Increase crawl interval
3. Check Salesforce API usage
4. Purchase additional API limits if needed

Large Amount of Data
--------------------

**Symptom**: Crawl takes too long or times out

**Resolution**:

1. Split objects into multiple data stores
2. Adjust ``number_of_threads`` (around 2-4)
3. Distribute crawl schedules
4. Map only necessary fields

Private Key Format Error
------------------------

**Symptom**: ``Invalid private key format``

**Resolution**:

Verify private key newlines are correctly formatted as ``\n``:

::

    # Correct format
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n

    # Incorrect format (contains actual newlines)
    private_key=-----BEGIN PRIVATE KEY-----
    MIIEvgIBADANBgkqhkiG9w0BAQE...
    -----END PRIVATE KEY-----

Reference Information
=====================

- :doc:`ds-overview` - Data Store Connector Overview
- :doc:`ds-database` - Database Connector
- :doc:`../../admin/dataconfig-guide` - Data Store Configuration Guide
- `Salesforce REST API <https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/>`_
- `Salesforce OAuth 2.0 JWT Bearer Flow <https://help.salesforce.com/s/articleView?id=sf.remoteaccess_oauth_jwt_flow.htm>`_
- `Salesforce OAuth 2.0 Client Credentials Flow <https://help.salesforce.com/s/articleView?id=xcloud.remoteaccess_oauth_client_credentials_flow.htm&type=5>`_
- `Salesforce Connected Apps <https://help.salesforce.com/s/articleView?id=sf.connected_app_overview.htm>`_
