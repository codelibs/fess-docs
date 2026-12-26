==================
Mots de suggestion
==================

Présentation
============

La page Mots de suggestion gère les mots à afficher dans les suggestions de mots-clés.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste des mots de suggestion illustrée ci-dessous, cliquez sur [Suggérer > Suggérer un mot] dans le menu de gauche.

|image0|

Cliquez sur le bouton Supprimer d'un type de mot si vous souhaitez supprimer ses mots. Une boîte de dialogue de confirmation s'affiche.


Type de mot
:::::::::::

- Tous : Tous les mots enregistrés
- Document : Mots générés à partir de documents indexés
- Terme de recherche : Mots générés à partir des journaux de recherche

Nombre de mots
::::::::::::::

Nombre de mots enregistrés

.. note::
   La suppression de tous les mots (type « Tous ») ne retire pas les mots à élever des suggestions : ils sont enregistrés de nouveau à partir de la configuration des mots à élever juste après la suppression. Pour qu'un mot à élever ne soit plus suggéré, supprimez sa configuration dans [Suggérer > Élever un mot] (voir :doc:`elevateword-guide`).

Candidats de suggestion issus des documents
===========================================

La tâche « Suggest Indexer » crée des candidats de suggestion à partir des mots des documents indexés. |Fess| 15.10 ajoute deux étapes :

- Mots composés : une suite de noms adjacents (``新型コロナ``, ``健康診断``) est ajoutée comme un seul candidat ; elle est repérée à partir des parties du discours que renvoie l'analyseur japonais. Seule une suite de 2 à ``fess.suggest.compound.max.tokens`` tokens comptant au plus ``fess.suggest.compound.max.length`` caractères est utilisée, et aucune partie d'une suite plus longue n'est créée. Les mots de la suite restent des candidats à part entière. Un document dans une langue dont l'analyseur ne renvoie pas de partie du discours n'obtient aucun mot composé.
- Exclusion des fragments : un mot formé uniquement du petit tsu et de la marque de voyelle longue (``ッ``, ``ー``), un mot sans lettre ni chiffre (un symbole, un emoji) et une forme fléchie d'adjectif qui n'est pas un mot (``なかっ``, ``大き``) ne deviennent pas des candidats. Dans un document dont la langue est ``ja`` ou n'est pas définie, une seule lettre ou un seul chiffre ASCII et un seul caractère hiragana ou katakana ne le deviennent pas non plus. Les candidats issus des journaux de recherche ne sont exclus que par les deux premières règles, si bien que des termes de recherche courts comme ``ai`` et ``月`` sont conservés.

Les propriétés système suivantes modifient ce comportement.

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Propriété
     - Valeur par défaut
     - Description
   * - ``fess.suggest.compound.enabled``
     - ``true``
     - Crée les mots composés. Toute valeur autre que ``true`` (sans tenir compte de la casse) désactive cette fonction.
   * - ``fess.suggest.compound.max.tokens``
     - ``5``
     - Le nombre maximal de tokens d'un mot composé. Une valeur inférieure à 2, ou une valeur qui n'est pas un nombre, revient à la valeur par défaut.
   * - ``fess.suggest.compound.max.length``
     - ``20``
     - Le nombre maximal de caractères d'un mot composé. Une valeur supérieure à 30 est utilisée comme 30. Une valeur inférieure ou égale à 0, ou une valeur qui n'est pas un nombre, revient à la valeur par défaut.
   * - ``fess.suggest.compound.break.chars``
     - Les parenthèses, crochets, accolades et chevrons ``()[]{}<>`` et leurs formes pleine chasse et japonaises (``（）［］｛｝＜＞〈〉《》「」『』【】〔〕``)
     - Les caractères qui interrompent un mot composé ; chaque caractère de la valeur en est un. Un token qui en contient un n'est pas placé dans un mot composé, et la suite s'arrête avant lui. La valeur remplace la valeur par défaut au lieu de s'y ajouter. Une valeur vide signifie qu'il n'y a aucun caractère d'interruption.
   * - ``fess.suggest.compound.break.tokens``
     - ``ら``
     - Les formes de surface des tokens qui interrompent un mot composé, séparées par des virgules (par exemple ``ら,たち,等``). Un token dont la forme de surface est exactement l'une d'elles (en tenant compte de la casse) est traité comme un token contenant un caractère d'interruption. La valeur remplace la valeur par défaut. Une valeur vide signifie qu'il n'y a aucun token d'interruption.
   * - ``fess.suggest.fragment.filter.enabled``
     - ``true``
     - Exclut les fragments décrits ci-dessus. ``false`` (toute valeur autre que ``true``) désactive toutes les règles sauf celle des adjectifs fléchis, y compris les règles des deux propriétés suivantes. Les symboles aux deux extrémités d'un mot composé sont supprimés quelle que soit cette valeur.
   * - ``fess.suggest.fragment.inflection.enabled``
     - ``true``
     - Exclut les formes fléchies d'adjectifs qui ne sont pas des mots (``なかっ``, ``大き``, ``難し``). Elle ne dépend pas de ``fess.suggest.fragment.filter.enabled`` ; toute valeur autre que ``true`` la désactive.
   * - ``fess.suggest.fragment.latin.short.enabled``
     - ``false``
     - ``true`` exclut aussi les mots de 2 lettres ou chiffres ASCII (``jp``, et aussi ``ai``). Utilisée uniquement lorsque ``fess.suggest.fragment.filter.enabled`` est activée.
   * - ``fess.suggest.fragment.single.han.enabled``
     - ``false``
     - ``true`` exclut aussi un seul caractère han (``月``). Utilisée uniquement lorsque ``fess.suggest.fragment.filter.enabled`` est activée.

Les mots composés et les adjectifs fléchis sont repérés au moyen d'une requête supplémentaire à l'analyseur pour chaque bloc de texte. La requête n'est pas envoyée uniquement lorsque ``fess.suggest.compound.enabled`` et ``fess.suggest.fragment.inflection.enabled`` sont toutes deux désactivées.

Ajoutez les propriétés comme options JVM à ``FESS_JAVA_OPTS`` : dans ``bin/fess.in.sh`` (``bin\fess.in.bat`` sous Windows) ou, avec Docker, dans la variable d'environnement ``FESS_JAVA_OPTS`` du conteneur.

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.suggest.compound.max.length=15"

Les propriétés sont lues au démarrage de |Fess|. Après une modification, redémarrez |Fess| et exécutez la tâche « Suggest Indexer » pour mettre à jour les candidats de suggestion. L'application web, qui ajoute les candidats issus des journaux de recherche, et la tâche « Suggest Indexer », qui s'exécute dans un processus distinct, les lisent toutes les deux ; |Fess| transmet à ce processus les options ``-Dfess.suggest.*`` de l'application web.

Pour retrouver les candidats de la 15.9, définissez les trois options ``-Dfess.suggest.compound.enabled=false``, ``-Dfess.suggest.fragment.filter.enabled=false`` et ``-Dfess.suggest.fragment.inflection.enabled=false`` (voir :ref:`upgrade-1510-suggest-candidates`).


.. |image0| image:: ../../../resources/images/fr/15.10/admin/suggest-1.png

