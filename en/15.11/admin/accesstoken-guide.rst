============
Access Token
============

Overview
========

The access token settings page manages access tokens.

Management Operations
=====================

Display Method
--------------

To open the access token configuration list page shown below, click [System > Access Token] in the left menu.

|image0|

Click the configuration name to open its details page, then click the Edit button to edit it.

Creating Configuration
----------------------

To open the access token configuration page, click the Create New button.

|image1|

Configuration Items
-------------------

Name
::::

Specifies the name to describe this access token.

Permissions
:::::::::::

Sets the permission for the access token.
Described in ``{user|group|role}name`` format.
For example, to allow users belonging to the developer group to view search results, set the permission to "{group}developer".

.. warning::

   An access token with the ``{role}admin-api`` permission (stored as ``Radmin-api``) can use every Admin API endpoint; see :doc:`../api/admin/api-admin-overview`. A user with the ``admin-accesstoken`` role can issue such a token and display its value, so treat this role as equivalent to the administrator role and grant it only to trusted operators. A user who has only ``admin-accesstoken-view`` can open the list and the details of the access tokens, but the token values are not shown.

Parameter Name
::::::::::::::

Specifies the request parameter name when specifying permission as a search query.

.. warning::

   The parameter name feature is designed for use in trusted internal environments only.
   When this feature is enabled, additional permissions can be specified through URL parameters.
   However, in externally accessible environments or when exposed as a public API,
   malicious users may manipulate URL parameters to escalate to privileges they should not have.

   Please note the following:

   * Use this feature only when |Fess| is embedded within another application or service that fully controls inbound requests.
   * Do not configure a parameter name when |Fess| is exposed to untrusted networks.
   * Ensure that URL parameters cannot be manipulated by external users when using access tokens.
   * Permissions passed through the parameter are used not only to filter search results but also to check the "Chat Permissions" of the AI mode.

Expires
:::::::

Specifies the expiration date for the access token.

Deleting Configuration
----------------------

Click the configuration name on the list page, then click the Delete button to display a confirmation dialog.
Click the Delete button in the dialog to remove the configuration.

.. |image0| image:: ../../../resources/images/en/15.11/admin/accesstoken-1.png
.. |image1| image:: ../../../resources/images/en/15.11/admin/accesstoken-2.png

