===========================
Configuration de la mémoire
===========================

Vue d'ensemble
==============

Pour les applications Java, il est nécessaire de configurer la mémoire heap maximale utilisée par chaque processus.
Dans |Fess|, les paramètres de mémoire sont configurés pour les trois composants suivants.

- Application web |Fess|
- Processus d'exploration
- OpenSearch

Une configuration mémoire appropriée permet d'améliorer les performances et d'assurer un fonctionnement stable.

Configuration de la mémoire de l'application web |Fess|
=======================================================

Quand configurer
----------------

Envisagez d'ajuster la taille de la mémoire dans les cas suivants.

- Les erreurs OutOfMemory sont enregistrées dans ``fess.log``
- Vous devez traiter un grand nombre d'accès simultanés
- Les opérations de l'interface d'administration sont lentes ou expirent

La taille de mémoire par défaut est suffisante pour une utilisation générale, mais une augmentation est nécessaire dans les environnements à forte charge.

Configuration par variable d'environnement
------------------------------------------

Définissez la variable d'environnement ``FESS_HEAP_SIZE``.

::

    export FESS_HEAP_SIZE=2g

Unités :

- ``m`` : mégaoctets
- ``g`` : gigaoctets

Contrôle détaillé de la mémoire
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``FESS_HEAP_SIZE`` définit ``-Xms`` et ``-Xmx`` à la même valeur. Pour contrôler indépendamment les tailles de heap initiale et maximale, utilisez les variables d'environnement ``FESS_MIN_MEM`` et ``FESS_MAX_MEM``.

::

    export FESS_MIN_MEM=256m
    export FESS_MAX_MEM=2g

.. list-table:: Configuration mémoire par défaut selon la plateforme
   :header-rows: 1
   :widths: 30 35 35

   * - Plateforme
     - FESS_MIN_MEM (Par défaut)
     - FESS_MAX_MEM (Par défaut)
   * - Linux
     - 256m
     - 2g
   * - Windows
     - 256m
     - 1g

.. note::
   Lorsque ``FESS_HEAP_SIZE`` est défini, ``FESS_MIN_MEM`` et ``FESS_MAX_MEM`` sont ignorés.

.. note::
   Avec les paquets RPM/DEB, le fichier d'environnement (``/etc/sysconfig/fess``, ou ``/etc/default/fess`` pour DEB) définit ``FESS_HEAP_SIZE=512m``. Le heap est donc fixé à 512m au lieu des valeurs par défaut du tableau ci-dessus. Pour modifier la taille du heap, changez cette valeur de ``FESS_HEAP_SIZE``.

Pour les paquets RPM/DEB
-------------------------

Si vous avez installé avec le paquet RPM, éditez ``/etc/sysconfig/fess``.

::

    FESS_HEAP_SIZE=2g

Pour le paquet DEB, éditez ``/etc/default/fess``.

::

    FESS_HEAP_SIZE=2g

.. warning::
   Après avoir modifié la taille de la mémoire, vous devez redémarrer le service |Fess|.

Tailles de mémoire recommandées
-------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Environnement
     - Taille heap recommandée
     - Remarques
   * - Environnement de développement/test
     - 512m à 1g
     - Index de petite taille
   * - Environnement de production à petite échelle
     - 1g à 2g
     - Dizaines de milliers à centaines de milliers de documents
   * - Environnement de production à moyenne échelle
     - 2g à 4g
     - Centaines de milliers à millions de documents
   * - Environnement de production à grande échelle
     - 4g à 8g
     - Plusieurs millions de documents et plus

Configuration de la mémoire du robot d'exploration
==================================================

Quand configurer
----------------

Vous devez augmenter la taille de mémoire du robot d'exploration dans les cas suivants.

- Lorsque vous augmentez le nombre d'explorations parallèles
- Lors de l'exploration de fichiers volumineux
- Lorsque des erreurs OutOfMemory se produisent pendant l'exécution de l'exploration

Méthode de configuration
------------------------

Éditez ``app/WEB-INF/classes/fess_config.properties`` ou ``/etc/fess/fess_config.properties``.

``jvm.crawler.options`` est un paramètre unique qui énumère les options JVM du processus du robot d'exploration, séparées par des retours à la ligne (``\n``). Modifier la valeur remplace toutes les options par défaut : si vous n'écrivez que ``-Xmx512m``, les autres options par défaut, comme ``-Dfile.encoding=UTF-8`` et les réglages G1GC, sont également perdues. Conservez la valeur par défaut indiquée dans ``fess_config.properties`` et ne modifiez que les lignes relatives à la taille du heap.

Par exemple, pour porter le heap maximal à 1 Go, modifiez comme suit la ligne ``-Xmx512m`` de la valeur par défaut.

::

    -Xms128m\n\
    -Xmx1g\n\

.. note::
   Ce paramètre est appliqué par processus d'exploration (par tâche du planificateur).
   Si vous exécutez plusieurs tâches d'exploration simultanément, chaque tâche utilisera la mémoire spécifiée.

Paramètres recommandés
----------------------

- **Exploration web normale** : 512m à 1g
- **Exploration parallèle intensive** : 1g à 2g
- **Exploration de fichiers volumineux** : 2g à 4g

Options JVM détaillées
----------------------

Les options JVM détaillées pour le robot d'exploration peuvent être configurées avec ``jvm.crawler.options``.
Les paramètres par défaut incluent les optimisations suivantes.

**Options principales :**

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Option
     - Description
   * - ``-Xms128m -Xmx512m``
     - Taille heap initiale et maximale
   * - ``-XX:MaxMetaspaceSize=128m``
     - Taille maximale du Metaspace
   * - ``-XX:+UseG1GC``
     - Utilisation du collecteur de déchets G1
   * - ``-XX:MaxGCPauseMillis=60000``
     - Objectif de temps de pause GC maximal (60s), assoupli pour le robot d'exploration (environ 200ms est courant pour une application ordinaire)
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - Désactivation du dump heap lors d'OutOfMemory

Configuration de la mémoire OpenSearch
======================================

Considérations importantes
--------------------------

Pour OpenSearch, vous devez configurer la mémoire en tenant compte des deux points suivants.

1. **Mémoire heap Java** : Utilisée par le processus OpenSearch
2. **Cache du système de fichiers OS** : Important pour les performances de recherche

.. warning::
   Si vous augmentez trop la mémoire heap Java, la mémoire disponible pour
   le cache du système de fichiers OS diminue, ce qui peut dégrader les performances de recherche.

Méthode de configuration
------------------------

Environnement Linux
~~~~~~~~~~~~~~~~~~~

La méthode recommandée pour configurer la mémoire heap OpenSearch est d'éditer ``config/jvm.options`` :

::

    -Xms2g
    -Xmx2g

.. note::
   Il est recommandé de définir la taille heap minimale (``-Xms``) et maximale (``-Xmx``) à la même valeur.

.. note::
   La variable d'environnement ``OPENSEARCH_HEAP_SIZE`` est dépréciée à partir d'OpenSearch 3.x. Utilisez plutôt ``config/jvm.options`` ou la variable d'environnement ``OPENSEARCH_JAVA_OPTS`` :

   ::

       export OPENSEARCH_JAVA_OPTS="-Xms2g -Xmx2g"

Environnement Windows
~~~~~~~~~~~~~~~~~~~~~

Éditez le fichier ``config\jvm.options``.

::

    -Xms2g
    -Xmx2g

Tailles de mémoire recommandées
-------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Taille de l'index
     - Taille heap recommandée
     - Mémoire totale recommandée
   * - Jusqu'à 10 Go
     - 2g
     - 4 Go ou plus
   * - 10 Go à 50 Go
     - 4g
     - 8 Go ou plus
   * - 50 Go à 100 Go
     - 8g
     - 16 Go ou plus
   * - 100 Go et plus
     - 16g à 31g
     - 32 Go ou plus

.. warning::
   Ne configurez pas la mémoire heap OpenSearch au-delà de 32 Go.
   Au-delà de 32 Go, Compressed OOP est désactivé, ce qui réduit l'efficacité de la mémoire.

Bonnes pratiques
------------------

1. **Allouer 50% de la mémoire physique au heap**

   Allouez environ 50% de la mémoire physique du serveur au heap OpenSearch.
   Le reste est utilisé pour l'OS et le cache du système de fichiers.

2. **Maximum 31 Go**

   La taille heap doit être limitée à 31 Go maximum. Si vous avez besoin de plus, augmentez le nombre de nœuds.

3. **Vérification en production**

   Consultez la documentation officielle OpenSearch pour optimiser la configuration selon votre environnement.

Configuration de la mémoire pour les processus de suggestion, de chunk et de miniature
======================================================================================

Processus de génération de suggestions
--------------------------------------

Les paramètres de mémoire pour le processus de génération de suggestions sont configurés avec ``jvm.suggest.options``.

Comme pour le robot d'exploration, ce paramètre contient toutes les options par défaut : ne modifiez que la ligne ``-Xmx256m`` et conservez les autres.

Par défaut, les paramètres suivants sont utilisés :

- Heap initial : 128 Mo
- Heap maximal : 256 Mo
- Metaspace maximal : 128 Mo

Processus de génération de chunks de contenu
--------------------------------------------

Les paramètres de mémoire pour le traitement des chunks de contenu (génération de vecteurs pour la recherche sémantique) sont configurés avec ``jvm.chunk.options``.

Comme pour le robot d'exploration, ce paramètre contient toutes les options par défaut : ne modifiez que la ligne ``-Xmx1g`` et conservez les autres.

Par défaut, les paramètres suivants sont utilisés :

- Heap initial : 128 Mo
- Heap maximal : 1 Go
- Metaspace maximal : 128 Mo

.. note::
   Pour les corpus volumineux, il faut augmenter le heap maximal. Voir :doc:`search-semantic` pour plus de détails.

Processus de génération de miniatures
-------------------------------------

Les paramètres de mémoire pour le processus de génération de miniatures sont configurés avec ``jvm.thumbnail.options``.

Comme pour le robot d'exploration, ce paramètre contient toutes les options par défaut : ne modifiez que la ligne ``-Xmx256m`` et conservez les autres.

Par défaut, les paramètres suivants sont utilisés :

- Heap initial : 128 Mo
- Heap maximal : 256 Mo
- Metaspace maximal : 128 Mo

.. note::
   Si vous traitez de grandes images lors de la génération de miniatures, vous devrez augmenter la mémoire.

Surveillance et optimisation de la mémoire
==========================================

Vérification de l'utilisation de la mémoire
-------------------------------------------

Utilisation de la mémoire |Fess|
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vous pouvez le vérifier dans « Informations système » de l'interface d'administration.

Ou utilisez les outils de surveillance JVM :

::

    jps -l  # Vérifier le processus Fess
    jstat -gcutil <PID> 1000  # Afficher les statistiques GC toutes les secondes

Utilisation de la mémoire OpenSearch
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    curl -X GET "localhost:9200/_nodes/stats/jvm?pretty"
    curl -X GET "localhost:9200/_cat/nodes?v&h=heap.percent,ram.percent"

Signes de manque de mémoire
---------------------------

Si les symptômes suivants apparaissent, il peut y avoir un manque de mémoire.

**Application web** |Fess| :

- Réponses lentes
- ``OutOfMemoryError`` enregistré dans les journaux
- Arrêt inattendu du processus

**Robot d'exploration :**

- L'exploration s'arrête en cours d'exécution
- ``OutOfMemoryError`` enregistré dans ``fess-crawler.log``
- Échec de l'exploration de fichiers volumineux

**OpenSearch :**

- Recherche lente
- Création d'index lente
- Erreurs ``circuit_breaker_exception``

Procédure d'optimisation
------------------------

1. **Vérifier l'utilisation actuelle de la mémoire**

   Surveillez l'utilisation de la mémoire de chaque composant.

2. **Identifier les goulots d'étranglement**

   Identifiez quel composant manque de mémoire.

3. **Augmenter progressivement**

   N'augmentez pas de manière excessive en une fois, augmentez de 25-50% et vérifiez l'effet.

4. **Considérer l'équilibre global du système**

   Assurez-vous que la mémoire totale de tous les composants ne dépasse pas la mémoire physique.

5. **Surveillance continue**

   Surveillez en continu l'utilisation de la mémoire et ajustez si nécessaire.

Prévention des fuites mémoire
-----------------------------

En cas de suspicion de fuite mémoire :

1. **Obtenir un dump heap**

   ::

       jmap -dump:format=b,file=heap.bin <PID>

2. **Analyser le dump heap**

   Analysez avec des outils comme Eclipse Memory Analyzer (MAT).

3. **Signaler le problème**

   Si vous découvrez une fuite mémoire, signalez-la sur GitHub Issues.

Dépannage
======================

OutOfMemoryError se produit
---------------------------

**Application web** |Fess| :

1. Augmentez ``FESS_HEAP_SIZE``.
2. Limitez le nombre d'accès simultanés.
3. Réduisez le niveau de journalisation pour diminuer l'utilisation de la mémoire par les journaux.

**Robot d'exploration :**

1. Augmentez ``-Xmx`` dans ``jvm.crawler.options``.
2. Réduisez le nombre d'explorations parallèles.
3. Ajustez la configuration de l'exploration pour exclure les fichiers volumineux.

**OpenSearch :**

1. Augmentez la taille heap (jusqu'à 31 Go maximum).
2. Revoyez le nombre de shards de l'index.
3. Vérifiez la complexité des requêtes.

Temps d'arrêt GC prolongé
-------------------------

1. Ajustez les paramètres G1GC.
2. Configurez correctement la taille heap (un GC fréquent se produit si elle est trop grande ou trop petite).
3. Envisagez de mettre à jour vers une version Java plus récente.

Les performances ne s'améliorent pas après la configuration de la mémoire
-------------------------------------------------------------------------

1. Vérifiez d'autres ressources comme le CPU, les E/S disque et le réseau.
2. Optimisez l'index.
3. Revoyez les paramètres de requête et d'exploration.

Informations de référence
=========================

- :doc:`setup-port-network` - Configuration du port et du réseau
- :doc:`crawler-advanced` - Configuration avancée du robot d'exploration
- :doc:`admin-logging` - Configuration des journaux
- `OpenSearch Memory Settings <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/index/#important-settings>`_
- `Java GC Tuning <https://docs.oracle.com/en/java/javase/21/gctuning/>`_
