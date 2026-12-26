============
Suggest Word
============

Overview
========

Suggest Word page manages registered words to display on a keyword suggest.

Management Operations
=====================

Display Configurations
----------------------

Select Suggest > Suggest Word in the left menu to display a list page of Suggest Word Configuration, as below.

|image0|

Click the Delete button of a word type if you want to delete its words. A confirmation dialog will appear.

Word Type
:::::::::

- All: All registered words.
- Document: words are registered from indexed documents.
- Query: words are registered from search logs.

Number of Words
:::::::::::::::

The number of registered words.

.. note::
   Deleting All words does not remove the elevate words from suggest: they are registered again from the elevate word settings right after the deletion. To stop suggesting an elevate word, delete its setting in [Suggest > Elevate Word] (see :doc:`elevateword-guide`).

Suggest Candidates from Documents
=================================

The Suggest Indexer job makes suggest candidates from the words of the indexed documents. |Fess| 15.10 adds two steps:

- Compound words: a run of adjacent nouns (``新型コロナ``, ``健康診断``) is added as one candidate, found from the parts of speech that the Japanese analyzer returns. Only a run of 2 to ``fess.suggest.compound.max.tokens`` tokens with at most ``fess.suggest.compound.max.length`` characters is used, and no part of a longer run is made. The words of the run are still candidates of their own. A document in a language whose analyzer returns no part of speech gets no compound word.
- Fragment exclusion: a word made only of the small tsu and the long vowel mark (``ッ``, ``ー``), a word without a letter or a digit (a symbol, an emoji), and an inflected form of an adjective that is not a word (``なかっ``, ``大き``) are not made candidates. In a document whose language is ``ja`` or not set, a single ASCII letter or digit and a single hiragana or katakana are not either. The candidates from the search logs are excluded by the first two rules only, so short search words such as ``ai`` and ``月`` are kept.

The following system properties change this behaviour.

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Property
     - Default
     - Description
   * - ``fess.suggest.compound.enabled``
     - ``true``
     - Makes the compound words. Any value other than ``true`` (ignoring case) disables it.
   * - ``fess.suggest.compound.max.tokens``
     - ``5``
     - The maximum number of tokens of a compound word. A value less than 2, or a value that is not a number, falls back to the default.
   * - ``fess.suggest.compound.max.length``
     - ``20``
     - The maximum number of characters of a compound word. A value larger than 30 is used as 30. A value of 0 or less, or a value that is not a number, falls back to the default.
   * - ``fess.suggest.compound.break.chars``
     - The brackets ``()[]{}<>`` and their full-width and Japanese forms (``（）［］｛｝＜＞〈〉《》「」『』【】〔〕``)
     - The characters that break a compound word; each character of the value is one. A token that has one of them is not put in a compound word, and the run ends before it. The value replaces the default instead of being added to it. An empty value means no break character.
   * - ``fess.suggest.compound.break.tokens``
     - ``ら``
     - The surfaces of the tokens that break a compound word, comma-separated (for example ``ら,たち,等``). A token whose surface is exactly one of them (case-sensitive) is treated like a token with a break character. The value replaces the default. An empty value means no break token.
   * - ``fess.suggest.fragment.filter.enabled``
     - ``true``
     - Excludes the fragments described above. ``false`` (any value other than ``true``) disables every rule except the one for the inflected adjectives, including the rules of the next two properties. The symbols at both ends of a compound word are removed whatever this value is.
   * - ``fess.suggest.fragment.inflection.enabled``
     - ``true``
     - Excludes the inflected forms of adjectives that are not words (``なかっ``, ``大き``, ``難し``). It does not depend on ``fess.suggest.fragment.filter.enabled``; any value other than ``true`` disables it.
   * - ``fess.suggest.fragment.latin.short.enabled``
     - ``false``
     - ``true`` also excludes the words of 2 ASCII letters or digits (``jp``, and also ``ai``). Used only while ``fess.suggest.fragment.filter.enabled`` is enabled.
   * - ``fess.suggest.fragment.single.han.enabled``
     - ``false``
     - ``true`` also excludes a single han character (``月``). Used only while ``fess.suggest.fragment.filter.enabled`` is enabled.

The compound words and the inflected adjectives are found with one additional request to the analyzer for each chunk of text. The request is not sent only when both ``fess.suggest.compound.enabled`` and ``fess.suggest.fragment.inflection.enabled`` are disabled.

Add the properties as JVM options to ``FESS_JAVA_OPTS``: in ``bin/fess.in.sh`` (``bin\fess.in.bat`` on Windows), or, for Docker, in the ``FESS_JAVA_OPTS`` environment variable of the container.

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.suggest.compound.max.length=15"

The properties are read when |Fess| starts. After a change, restart |Fess| and run the Suggest Indexer job to update the suggest candidates. Both the web application, which adds the candidates from the search logs, and the Suggest Indexer job, which runs as a separate process, read them; |Fess| passes the ``-Dfess.suggest.*`` options of the web application on to that process.

To get the candidates of 15.9 back, set all three of ``-Dfess.suggest.compound.enabled=false``, ``-Dfess.suggest.fragment.filter.enabled=false`` and ``-Dfess.suggest.fragment.inflection.enabled=false`` (see :ref:`upgrade-1510-suggest-candidates`).


.. |image0| image:: ../../../resources/images/en/15.10/admin/suggest-1.png

