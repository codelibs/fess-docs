==================
Synonym Dictionary
==================

Overview
========

Synonyms are words that are written differently but have the same (or nearly the same) meaning. For example, "GB" and "gigabyte," "PC" and "personal computer," and "TV" and "television" are synonyms.

Registering synonyms in |Fess|'s synonym dictionary means that a search for either word will also return documents containing the other words registered as its synonyms. This helps prevent missed search results caused by spelling variations and improves the search hit rate.

You can manage synonyms for words with the same meaning (such as GB, gigabyte, etc.).

Management Operations
=====================

Display Method
--------------

To open the synonym configuration list page shown below, click [System > Dictionary] in the left menu, then click synonym.

|image0|

Click the configuration name to edit it.

The buttons at the top right of the page are Dictionary (returns to the dictionary list), List, Create New, Download and Upload (open the download page and the upload page).

Configuration Method
--------------------

To open the synonym configuration page, click the Create New button.

|image1|

Configuration Items
-------------------

Since the default configuration for index creation uses bi-gram, you need to register words so that the converted word is not a single character.
When registering synonyms, follow these guidelines:

* Register hiragana as katakana
* Register small katakana as large katakana
* Register full-width alphanumeric characters as half-width alphanumeric characters
* Do not register duplicate synonyms

Source
::::::

Enters the word to be treated as a synonym.

Target
::::::

Expands the word entered in the source field with the converted word.
For example, to treat "TV" as both "TV" and "television", enter "TV" in the source field and enter "TV" and "television" in the target field.

.. note::

   Adding or changing a synonym does not affect search results by itself. Reload the document index
   as described in :ref:`dict-apply-changes`.

Download
========

You can download in the synonym dictionary format provided by Apache Lucene.

Upload
======

You can upload in the synonym dictionary format provided by Apache Lucene.
Since synonyms replace one word group with another word group, the dictionary notation uses commas (,) and conversion (=>).
For example, to replace "TV" with "television", use => and write as follows:

::

    TV=>television

To treat "car" and "automobile" as equivalent, write as follows:

::

    car,automobile=>car,automobile

In cases like above, you can omit => and write as follows:

::

    car,automobile

Related Topics
==============

- :doc:`../user/search-or` - OR search syntax
- :doc:`../user/search-field` - Field-specified search
- :doc:`dict-guide` - Dictionary management overview

.. |image0| image:: ../../../resources/images/en/15.11/admin/synonym-1.png
.. |image1| image:: ../../../resources/images/en/15.11/admin/synonym-2.png
