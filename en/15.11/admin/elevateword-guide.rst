============
Elevate Word
============

Overview
========

Elevate Word page manages preferred words to display on a keyword suggest.
The keyword suggest words are generated from search queries and indexed contents automatically, and you can add words to them.

Management Operations
=====================

Display Configurations
----------------------

Select Suggest > Elevate Word in the left menu to display a list page of Elevate Word Configuration, as below.

|image0|

Click a configuration name if you want to edit it.

Create Configuration
--------------------

Click Create New button to display a form page for Elevate Word configuration.

|image1|

Configurations
--------------

Word
::::

Displayed suggest word.

Reading
:::::::

Reading for suggest word.

Permissions
:::::::::::

Roles to restrict suggesting.
If roles are specified, suggest word is displayed in users which has roles.
User-level: {user}username, Role-level: {role}rolename, Group-level: {group}groupname.

.. note::
   The permissions of an elevate word cannot have a ``(deny)`` entry, because suggest offers the word to every user who has one of its roles and cannot hide it from a given user. Permissions with a ``(deny)`` entry are refused on the screen and by the admin API; on a CSV upload, the row is skipped with a warning in ``fess.log``, and the other rows are registered.

Label
:::::

Labels to restrict suggesting.
If labels are specified, suggest word is displayed in users which has labels.

Boost
:::::

Boost value.
Higher value is displayed at the top.

.. note::
   Words that you register, edit or delete (including by uploading a CSV file) are not applied to Suggest immediately. They are applied when the "Suggest Indexer" job, which rebuilds the suggest index, runs (by default it runs every day at 12:00). To apply them right away, click "Suggest Indexer" in [System > Scheduler] and click the Start Now button.

Delete Configuration
--------------------

Click a configuration on a list page, and click Delete button to display a confirmation dialog.
Click Delete button to delete the configuration.

Download
========

You can download a word list file as CSV file.
Click Download at the top right of the page to open the download page, and click the Download button.

|image2|


Upload
======

You can upload CSV file containing a word list to add to Suggest.
Click Upload at the top right of the page to open the upload page, select the CSV file in Elevate Word File, and click the Upload button.

|image3|

CSV File
---------------

The content of downloaded/uploaded CSV file is 5 column. The first line is a header, and the words are written from the second line.

::

    "SuggestWord","Reading","Permissions","Labels","Boost"
    "fess","fess","{role}role1","label1","100"

.. note::
   In the Permissions column, specify each value with one of ``{role}``, ``{user}`` and ``{group}``, such as ``{role}role1`` (separate multiple values with commas). A value without a prefix, such as ``role1``, is not treated as a role, and the word is not suggested to users who have that role. A row with a ``(deny)`` entry is not registered (see Permissions above).



.. |image0| image:: ../../../resources/images/en/15.11/admin/elevateword-1.png
.. |image1| image:: ../../../resources/images/en/15.11/admin/elevateword-2.png
.. |image2| image:: ../../../resources/images/en/15.11/admin/elevateword-3.png
.. |image3| image:: ../../../resources/images/en/15.11/admin/elevateword-4.png
