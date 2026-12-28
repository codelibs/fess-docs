==================================================================================================
Configuration du robot d'exploration : exploration Web, serveur de fichiers et bases de données
==================================================================================================

Présentation
============

Le robot d'exploration (crawler) de |Fess| est une fonctionnalité qui collecte automatiquement du contenu à partir de sites Web et de systèmes de fichiers, et l'enregistre dans l'index de recherche.
Du robot Web pour la recherche de site Web, en passant par le robot de fichiers pour la recherche sur serveur de fichiers, jusqu'au robot de magasin de données pour la recherche de bases de données et d'autres sources de données, un seul |Fess| permet de mettre en place une recherche en texte intégral transversale.
Ce guide explique les concepts de base et les méthodes de configuration du robot d'exploration.

Pour l'exploration de bases de données et d'autres sources de données, consultez :doc:`datastore/ds-database` et :doc:`datastore/ds-overview`. Pour améliorer la pertinence sur l'ensemble du contenu exploré grâce à la recherche hybride (mots-clés + sémantique), consultez :doc:`rank-fusion`.

Concepts de base du robot d'exploration
=======================================

Qu'est-ce qu'un robot d'exploration
-----------------------------------

Un robot d'exploration (Crawler) est un programme qui collecte automatiquement du contenu en suivant des liens à partir d'une URL ou d'un chemin de fichier spécifié.

Le robot d'exploration de |Fess| présente les caractéristiques suivantes :

- **Support multi-protocole** : HTTP/HTTPS, système de fichiers, SMB, FTP, etc.
- **Exécution planifiée** : Exploration périodique automatique
- **Exploration incrémentale** : Mise à jour uniquement du contenu modifié
- **Traitement parallèle** : Exploration simultanée de plusieurs URL
- **Conformité aux règles des robots** : Respect du fichier robots.txt

Types de robots d'exploration
-----------------------------

|Fess| propose les types de robots d'exploration suivants selon la cible.

.. list-table:: Types de robots d'exploration
   :header-rows: 1
   :widths: 20 40 40

   * - Type
     - Cible
     - Usage
   * - **Robot Web**
     - Sites Web (HTTP/HTTPS)
     - Sites Web publics, sites Web intranet
   * - **Robot de fichiers**
     - Système de fichiers, SMB, FTP
     - Serveurs de fichiers, dossiers partagés
   * - **Robot de base de données**
     - Bases de données
     - Sources de données RDB, CSV, JSON, etc.

Création de la configuration d'exploration
==========================================

Ajout d'une configuration d'exploration de base
-----------------------------------------------

1. **Accéder à l'interface d'administration**

   Accédez à ``http://localhost:8080/admin`` dans votre navigateur et connectez-vous en tant qu'administrateur.

2. **Ouvrir l'écran de configuration du robot d'exploration**

   Dans le menu de gauche, sélectionnez « Robot d'exploration » → « Web » ou « Système de fichiers ».

3. **Créer une nouvelle configuration**

   Cliquez sur le bouton « Créer nouveau ».

4. **Saisir les informations de base**

   - **Nom** : Nom d'identification de la configuration d'exploration (ex : Wiki d'entreprise)
   - **URL** : URL de départ de l'exploration (ex : ``https://wiki.example.com/``)
   - **Intervalle** : Intervalle d'accès par URL en millisecondes (ex : 10000)
   - **Nombre de threads** : Nombre d'explorations parallèles (ex : 5)
   - **Profondeur** : Profondeur des niveaux de liens à suivre (ex : 3)

5. **Enregistrer**

   Cliquez sur le bouton « Créer » pour enregistrer la configuration.

Exemples de configuration du robot Web
--------------------------------------

Exploration d'un site intranet d'entreprise
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nom : Portail d'entreprise
    URL : http://intranet.example.com/
    Intervalle d'exploration : 1 fois par jour
    Nombre de threads : 10
    Profondeur : vide (illimitée)
    Nombre d'accès maximum : 10000

Exploration d'un site Web public
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nom : Site produit
    URL : https://www.example.com/products/
    Intervalle d'exploration : 1 fois par semaine
    Nombre de threads : 5
    Profondeur : 5
    Nombre d'accès maximum : 1000

Exemples de configuration du robot de fichiers
----------------------------------------------

Système de fichiers local
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nom : Dossier Documents
    URL : file:///home/share/documents/
    Intervalle d'exploration : 1 fois par jour
    Nombre de threads : 3
    Profondeur : vide (illimitée)

SMB/CIFS (Partage de fichiers Windows)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nom : Serveur de fichiers
    URL : smb://fileserver.example.com/share/
    Intervalle d'exploration : 1 fois par jour
    Nombre de threads : 5
    Profondeur : vide (illimitée)

.. note::
   Pour un serveur qui exige le chiffrement SMB3, voir :ref:`crawler-smb-encryption`.

Configuration des informations d'authentification
-------------------------------------------------

Pour accéder à des sites ou des serveurs de fichiers nécessitant une authentification, configurez les informations d'authentification.

1. Dans l'interface d'administration, sélectionnez « Robot d'exploration » → « Authentification Web » (ou « Authentification de fichier » pour les serveurs de fichiers)
2. Cliquez sur « Créer nouveau »
3. Saisissez les informations d'authentification :

   ::

       Nom d'hôte : wiki.example.com
       Port : 443
       Schéma : Basic
       Nom d'utilisateur : crawler_user
       Mot de passe : ********

   .. note::
      Le champ « Schéma » permet de choisir parmi De base / Digest / NTLM / Formulaire.
      Vous devez également sélectionner la configuration d'exploration cible dans le champ « Configuration Web »
      (ou « Configuration de l'exploration de fichiers » pour l'authentification de fichier).
      Les informations d'authentification sont associées à une configuration d'exploration.

4. Cliquez sur « Créer »

Exécution de l'exploration
==========================

Exécution manuelle
------------------

Pour exécuter immédiatement une exploration configurée, démarrez la tâche d'exploration depuis le menu « Planificateur » :

1. Ouvrez le menu « Planificateur »
2. Sélectionnez la tâche « Default Crawler »
3. Cliquez sur le bouton « Démarrer maintenant »
4. Vérifiez l'état d'exécution de la tâche

.. note::
   Les pages de liste des configurations d'exploration (Web / Système de fichiers) ne comportent pas
   de bouton « Démarrer » individuel. Les explorations s'exécutent au niveau de la tâche planifiée.
   La tâche « Default Crawler » s'exécute sur toutes les configurations d'exploration activées.

.. note::
   Au cours d'une exécution de la tâche, les configurations d'exploration Web et Système de fichiers sont
   démarrées une par une, à 5 secondes d'intervalle. Les configurations Magasin de données sont démarrées
   de la même façon, séparément. Le nombre de configurations pouvant s'exécuter simultanément se définit
   dans « Configuration du robot d'exploration simultané » de [Système > Général] (par défaut : 5) ; il
   s'applique à Web et Système de fichiers ensemble, et séparément à Magasin de données. Tant que ce
   nombre est atteint, la configuration suivante n'est démarrée qu'après la fin d'une configuration en
   cours. Quand il y a beaucoup de configurations, il faut un certain temps avant qu'elles soient toutes
   en cours d'exécution.

.. note::
   Une exécution de la tâche charge au plus 100 configurations d'exploration pour chacun des
   types Web, Système de fichiers et Magasin de données, en partant du début de l'ordre de tri
   (normalement par nom) (valeur par défaut de ``page.web.config.max.fetch.size``,
   ``page.file.config.max.fetch.size`` et ``page.data.config.max.fetch.size``). Ces valeurs ne
   correspondent pas à un nombre d'éléments par page : elles plafonnent le nombre total de
   configurations chargées. Lorsque le nombre de configurations atteint la limite, les configurations au-delà ne sont pas explorées et une ligne WARN est écrite dans le journal du robot d'exploration, ``fess-crawler.log`` (une fois par clé et par processus d'exploration). Comme elle est écrite dès que le nombre de configurations chargées est égal à la limite, elle apparaît aussi lorsqu'il y a exactement 100 configurations. Exemple : ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.`` Si vous créez plus de 100 configurations, augmentez ces
   valeurs dans ``fess_config.properties`` (un redémarrage de |Fess| est nécessaire après la
   modification).

Exécution planifiée
-------------------

Pour exécuter l'exploration périodiquement :

1. Ouvrez le menu « Planificateur »
2. Sélectionnez la tâche « Default Crawler »
3. Configurez l'expression de planification (format Cron)

   ::

       # Exécution quotidienne à 2h du matin
       0 2 * * *

       # Exécution chaque heure à 0 minute
       0 * * * *

       # Exécution du lundi au vendredi à 18h
       0 18 * * 1-5

4. Cliquez sur « Mettre à jour »

.. note::
   Le planificateur de |Fess| utilise des expressions cron4j à 5 champs (minute heure jour mois jour-de-semaine).
   Il n'y a pas de champ « secondes » et le caractère ``?`` n'est pas supporté (contrairement à Quartz).
   Le jour de la semaine est exprimé de ``0`` (dimanche) à ``6`` (samedi).

Vérification de l'état de l'exploration
---------------------------------------

Pour vérifier l'état de l'exploration en cours :

1. Ouvrez le menu « Planificateur »
2. Vérifiez les tâches en cours d'exécution
3. Consultez les détails dans les journaux :

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      Le chemin ci-dessus correspond aux installations par paquets RPM/DEB. Pour les déploiements ZIP, les journaux se trouvent dans le répertoire ``logs/``.

Paramètres de configuration de base
===================================

Limitation des cibles d'exploration
-----------------------------------

Limitation par motif d'URL
~~~~~~~~~~~~~~~~~~~~~~~~~~

Vous pouvez cibler ou exclure des motifs d'URL spécifiques pour l'exploration.

**Motifs d'URL à inclure (expression régulière) :**

::

    # Indexer uniquement sous /docs/
    https://example\.com/docs/.*

**Motifs d'URL à exclure (expression régulière) :**

::

    # Exclure des répertoires spécifiques
    .*/admin/.*
    .*/private/.*

    # Exclure des extensions de fichiers spécifiques
    .*\.(jpg|png|gif|css|js)$

Limitation de profondeur
~~~~~~~~~~~~~~~~~~~~~~~~

Limiter la profondeur des niveaux de liens à suivre :

- **0** : URL de départ uniquement
- **1** : URL de départ et pages liées à partir de celle-ci
- **vide (non défini)** : Illimitée (suivre tous les liens)

.. note::
   Le champ « Profondeur » de l'interface d'administration n'accepte que des entiers supérieurs ou
   égaux à 0. Pour une profondeur illimitée, laissez le champ vide
   (traité en interne comme ``-1``, ce qui signifie illimité).

Nombre d'accès maximum
~~~~~~~~~~~~~~~~~~~~~~

Limite supérieure du nombre de pages à explorer :

::

    Nombre d'accès maximum : 1000

L'exploration s'arrête après 1000 pages. Laisser le champ vide signifie illimité (aucune limite supérieure).

Nombre d'explorations parallèles (nombre de threads)
----------------------------------------------------

Spécifie le nombre d'URL à explorer simultanément.

.. list-table:: Nombre de threads recommandé
   :header-rows: 1
   :widths: 40 30 30

   * - Environnement
     - Valeur recommandée
     - Description
   * - Petits sites (jusqu'à 10 000 pages)
     - 3 à 5
     - Réduire la charge sur le serveur cible
   * - Sites moyens (10 000 à 100 000 pages)
     - 5 à 10
     - Configuration équilibrée
   * - Grands sites (plus de 100 000 pages)
     - 10 à 20
     - Exploration rapide nécessaire
   * - Serveurs de fichiers
     - 3 à 5
     - Tenir compte de la charge d'E/S des fichiers

.. warning::
   L'augmentation excessive du nombre de threads impose une charge excessive sur le serveur cible.
   Veuillez définir une valeur appropriée.

.. note::
   Le nombre de threads par défaut à la création est de ``1`` pour le robot Web et de ``5`` pour le robot
   de fichiers. L'intervalle entre les requêtes (intervalle) est par défaut de ``10000`` millisecondes
   pour le robot Web et de ``1000`` millisecondes pour le robot de fichiers.

   Chaque thread attend la durée de l'intervalle après avoir traité une URL. Avec les valeurs
   par défaut du robot Web (un thread, 10000 millisecondes), on ne peut donc traiter qu'environ
   360 URL par heure au maximum. Pour un site de plusieurs milliers de pages ou plus, augmentez
   le nombre de threads ou réduisez l'intervalle, en tenant compte de la charge sur le serveur
   cible.

Intervalle d'exploration
------------------------

Spécifie la fréquence d'exécution de l'exploration.

::

    # Spécification horaire
    Intervalle d'exploration : 3600000  # millisecondes (1 heure)

    # Ou configuré dans le planificateur
    0 2 * * *  # Tous les jours à 2h du matin

Ordre d'exploration
-------------------

Définir ``config.crawl.order`` dans les paramètres de configuration d'une configuration
d'exploration modifie l'ordre dans lequel les URL sont extraites de la file d'attente. La
valeur est l'un des noms de composant suivants.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Valeur
     - Ordre de récupération
   * - ``sequentialUrlQueueOrder``
     - Par poids décroissant, puis par ordre de découverte (par défaut)
   * - ``randomUrlQueueOrder``
     - Aléatoire, avec une graine fixe par session
   * - ``depthFirstUrlQueueOrder``
     - URL les plus profondes en premier
   * - ``newestFirstUrlQueueOrder``
     - URL découvertes le plus récemment en premier
   * - ``weightFirstUrlQueueOrder``
     - Par poids décroissant uniquement, les égalités étant laissées au moteur de recherche

Les poids sont uniformes par défaut : tant qu'aucun ``UrlQueueWeigher`` personnalisé n'est
installé, toutes les entrées ont le même poids et ``sequentialUrlQueueOrder`` s'ordonne en
pratique par ordre de découverte. Comme le poids en est la clé de tri principale, installer un
weigher modifie l'ordre de récupération sans même définir ``config.crawl.order``.
``weightFirstUrlQueueOrder`` ne diffère que sur les entrées de poids égal ; choisissez-le pour
une file d'attente volumineuse et pondérée où seul le poids doit décider de la suite.

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder`` n'est pas un parcours en profondeur strict. Le robot d'exploration récupère
un lot d'URL et le traite entièrement avant d'en récupérer un autre ; les URL plus profondes
découvertes pendant le traitement attendent donc le lot suivant. Une exploration dont toute la file
tient dans un seul lot progresse donc niveau par niveau, quel que soit l'ordre choisi.

Un nom de composant introuvable est journalisé comme avertissement et l'ordre par défaut est
utilisé.

.. note::
   Les valeurs ``config.crawl.order=sequential`` et ``config.crawl.order=random`` des versions précédentes fonctionnent toujours.

URL insensibles à la casse
----------------------------

Certains serveurs renvoient la même page pour des URL qui ne diffèrent que par la casse, comme ``/Docs/Index.html`` et ``/docs/index.html``. Par défaut, |Fess| les traite comme des URL distinctes et indexe chacune comme un document séparé.

À partir de 15.11, si vous ajoutez ce qui suit aux « Paramètres de configuration » d'une configuration d'exploration Web ou de fichiers, |Fess| les traite comme une seule URL :

::

    config.url.ignore.case=true

La valeur par défaut est ``false``. Avec ``true``, |Fess| convertit en minuscules le schéma, l'hôte et le chemin de chaque URL qu'il place dans la file d'exploration : les URL de départ (chemins), les liens trouvés dans les pages, les enfants des répertoires et les cibles de redirection. Les variantes d'une URL sont ainsi fusionnées en une seule URL, donc en un seul document. Les informations utilisateur, la chaîne de requête et le fragment sont conservés tels quels. Les règles ``Allow:`` et ``Disallow:`` de robots.txt sont aussi comparées sans tenir compte de la casse pour cette configuration d'exploration.

.. warning::
   Ne l'activez que pour les serveurs qui traitent les URL sans tenir compte de la casse, comme les partages de fichiers Windows ou IIS. Sur un serveur sensible à la casse, l'URL convertie en minuscules peut ne pas exister et ne pourra pas être récupérée.

Points à noter :

- Les filtres d'URL (URL incluses/exclues), le mappage de chemins, les expressions régulières des étiquettes et le champ ``url`` reçoivent l'URL convertie en minuscules. Écrivez les motifs en minuscules.
- Les caractères non ASCII encodés en pourcentage ne sont pas convertis. Les URL ``s3:`` et ``gcs:`` restent inchangées, car les clés d'objet sont sensibles à la casse.
- Les documents déjà indexés avec des URL en casse mixte ne sont pas convertis. Supprimez-les dans la page de recherche (Informations système > Rechercher) de l'interface d'administration, puis relancez l'exploration.
- L'exploration des magasins de données n'est pas concernée. Pour convertir l'``url`` d'une exploration de magasin de données, utilisez le script de la configuration du magasin de données.

Configuration de la taille des fichiers
=======================================

Vous pouvez définir la limite supérieure de la taille des fichiers à explorer.

Limite supérieure de la taille des fichiers à récupérer
-------------------------------------------------------

Ajoutez ce qui suit aux « Paramètres de configuration » de la configuration du robot d'exploration :

::

    client.maxContentLength=10485760

Récupère le contenu des fichiers jusqu'à 10 Mo. Par défaut, il n'y a pas de limite, mais les limites de la section suivante s'appliquent aussi.

.. note::
   Lors de l'exploration de fichiers volumineux, ajustez également les paramètres de mémoire.
   Consultez :doc:`setup-memory` pour plus de détails.

Limite supérieure de la taille des fichiers à indexer
-----------------------------------------------------

Vous pouvez définir la limite supérieure de la taille à indexer pour chaque type de fichier.

**Valeurs par défaut :**

- Fichiers HTML : 2,5 Mo
- Autres fichiers : 10 Mo

Pour les modifier, définissez les clés suivantes dans ``fess_config.properties``. Toutes deux sont vides par défaut, ce qui conserve les valeurs de ``app/WEB-INF/classes/crawler/contentlength.xml`` ; vous n'avez donc pas besoin de modifier ce fichier.

- ``crawler.document.max.content.length`` : taille maximale en octets d'un fichier ou d'une page (vide : 10485760). Un type MIME qui a sa propre entrée, comme ``text/html`` (2621440), la conserve.
- ``crawler.document.max.content.length.mimetypes`` : taille maximale en octets par type MIME, un ``mimetype=bytes`` par ligne. Ces valeurs remplacent les entrées de ``contentlength.xml``.

**Exemple de personnalisation (20 Mo en général, 5 Mo pour le HTML et 50 Mo pour le PDF) :**

::

    crawler.document.max.content.length=20971520
    crawler.document.max.content.length.mimetypes=\
    text/html=5242880\n\
    application/pdf=52428800

.. note::
   Ces deux clés sont lues par la classe ``org.codelibs.fess.crawler.helper.FessContentLengthHelper``, que le ``contentlength.xml`` de |Fess| indique pour ``contentLengthHelper``. Si vous utilisez votre propre copie du fichier avec ``ContentLengthHelper``, les clés sont ignorées.

.. warning::
   Lors de l'augmentation de la taille des fichiers traités, augmentez également les paramètres de mémoire du robot d'exploration.

.. note::
   Si le texte extrait d'un document dépasse environ 37 Mo (fichiers Excel très volumineux, par exemple), les limites par défaut tronquent le texte ou ignorent le document.
   Voir `Relever la limite pour les textes extraits très volumineux`_ pour savoir comment les relever. Ce réglage est une propriété système de la JVM d'OpenSearch, et non un paramètre de ``opensearch.yml``.

Fichiers qui dépassent la taille maximale
-----------------------------------------

Une exploration Web ou de fichiers indexe un fichier ou une page qui dépasse une taille maximale sans son contenu et avec ses autorisations, de sorte qu'il reste trouvable par son nom. Elle écrit un avertissement (``The content is over the maximum length``) dans le journal du robot et n'enregistre aucune URL en échec. Pour enregistrer ces fichiers comme URL en échec et ne pas les indexer, définissez la clé suivante dans ``fess_config.properties`` :

::

    crawler.ignore.max.content.length.exception=false

- Un sitemap qui dépasse la taille maximale est un échec avec les deux valeurs. Les explorations de magasins de données n'utilisent pas cette clé.
- Un document indexé sans contenu n'est relu que lorsque le fichier change. Après avoir relevé une limite, lancez une exploration une fois avec « Vérifier la dernière modification » de l'écran « Général » désactivé.

Relever la limite pour les textes extraits très volumineux
==========================================================

Présentation
------------

OpenSearch ne peut pas lire une chaîne de plus de 50 000 000 de caractères dans un document JSON.
Le robot d'exploration stocke le texte extrait d'un document dans l'index des données d'exploration sous forme de chaîne base64 (4/3 de la taille du texte en UTF-8),
de sorte qu'un texte extrait d'environ 37 Mo ou plus (par exemple un fichier Excel très volumineux) atteint la limite.
Un texte multioctet occupe 3 octets par caractère en UTF-8 et atteint donc la limite avec moins de caractères.

Par défaut, |Fess| fonctionne dans cette limite :

- L'extracteur Tika (documents Office, archives et texte) tronque le texte extrait à 36 000 000 d'octets en UTF-8 (``crawler.document.tika.max.text.bytes``). Le texte jusqu'à cette limite est indexé et un avertissement est journalisé.
- Une exploration Web ou de fichiers ne stocke pas les données d'exploration de plus de 37 000 000 d'octets (``crawler.data.max.bytes``). Un avertissement est journalisé et le document n'est pas indexé.
- Si des données d'exploration qu'OpenSearch ne peut pas lire sont déjà stockées, le service de mise à jour de l'index les supprime avec un avertissement, afin qu'un seul document n'arrête pas l'exploration.

Relever la limite
-----------------

Pour indexer des textes plus volumineux, relevez ensemble les quatre paramètres suivants. Les exemples fixent la limite à 100 Mo (104857600).

1. **OpenSearch** : ajoutez la ligne suivante à ``config/jvm.options`` d'OpenSearch (ou à la variable d'environnement ``OPENSEARCH_JAVA_OPTS``, par exemple dans le fichier compose du conteneur) et redémarrez tous les nœuds OpenSearch. C'est une propriété système de la JVM ; si elle est écrite dans ``opensearch.yml``, OpenSearch ne démarre pas (``unknown setting``).

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **Processus du robot** : le robot relit aussi les données ; ajoutez donc la même option à ``jvm.crawler.options`` dans ``fess_config.properties`` (voir :doc:`setup-memory`). Conservez les autres options par défaut de la valeur et relevez aussi ``-Xmx``.

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``crawler.data.max.bytes`` : définissez-la dans ``fess_config.properties``.

   ::

       crawler.data.max.bytes=74000000

4. ``crawler.document.tika.max.text.bytes`` : définissez-la aussi dans ``fess_config.properties``. Par exemple, un fichier Excel très volumineux peut aussi être pris pour une bombe zip, c'est-à-dire un texte de plus de 10 000 000 de caractères qui fait plus du double de la taille du fichier (voir :doc:`crawler-advanced`), et seuls les 1 000 000 premiers caractères de son texte sont alors indexés. Augmentez aussi ``crawler.document.tika.max.compression.ratio`` (par défaut : ``2``).

   ::

       crawler.document.tika.max.text.bytes=72000000
       crawler.document.tika.max.compression.ratio=100

Valeurs à choisir
-----------------

Base64 transforme n octets en 4 * ceil(n / 3) caractères ; respectez donc l'ordre suivant :

``crawler.document.tika.max.text.bytes`` < ``crawler.data.max.bytes`` <= (valeur de ``opensearch.xcontent.string.length.max``) * 3/4

Pour l'exemple de 100 Mo, 104857600 * 3/4 = 78 643 200 ; avec ``crawler.data.max.bytes`` à 74 000 000 et ``crawler.document.tika.max.text.bytes`` à 72 000 000, il reste de la marge pour les métadonnées.
La valeur de ``opensearch.xcontent.string.length.max`` est un entier allant jusqu'à 2 147 483 647.

.. warning::
   OpenSearch conserve en mémoire une chaîne aussi grande que la limite à chaque analyse d'un tel document, et le robot fait de même ; relevez donc aussi le heap d'OpenSearch et du robot.
   La même limite s'applique lors de l'indexation du document, le texte extrait indexé doit donc aussi y tenir.
   La limite supérieure de la taille du fichier à explorer est un paramètre distinct (voir `Limite supérieure de la taille des fichiers à indexer`_).

Limitation de la longueur des mots
==================================

Présentation
------------

Les longues chaînes de caractères alphanumériques uniquement ou les symboles consécutifs entraînent une augmentation de la taille de l'index et une dégradation des performances.
Par conséquent, |Fess| impose par défaut les limites suivantes :

- **Caractères alphanumériques consécutifs** : jusqu'à 20 caractères
- **Symboles consécutifs** : jusqu'à 10 caractères

Méthode de configuration
------------------------

Modifiez ``fess_config.properties``.

**Configuration par défaut :**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**Exemple : pour assouplir les limites**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   Dans une suite de caractères alphanumériques ASCII plus longue que la limite, seuls les premiers caractères, jusqu'à la limite, sont indexés.
   Avec la valeur par défaut ``20``, la recherche d'un mot complet de 34 caractères, par exemple, peut donc ne renvoyer aucun résultat.
   Si vous devez rechercher de longues chaînes alphanumériques dans leur ensemble (ex : numéros de série, jetons, longs mots composés, longs noms de classe),
   augmentez cette valeur et relancez l'exploration. Cependant, la taille de l'index augmentera.

Configuration du proxy
======================

Présentation
------------

Lors de l'exploration de sites externes depuis un intranet, ils peuvent être bloqués par un pare-feu.
Dans ce cas, effectuez l'exploration via un serveur proxy.

Méthode de configuration
------------------------

Dans la configuration d'exploration de l'interface d'administration, ajoutez ce qui suit aux « Paramètres de configuration ».

**Configuration proxy de base :**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**Proxy nécessitant une authentification :**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**Proxy SOCKS5 (à partir de la version 15.10) :**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- Définissez à la fois ``client.socksProxyHost`` et ``client.socksProxyPort``. Si un seul des deux est défini, le robot se connecte directement, sans proxy.
- Le proxy SOCKS est utilisé sans authentification.
- Le robot résout lui-même le nom d'hôte du site et transmet une adresse IP au proxy ; un nom d'hôte que seul le proxy peut résoudre provoque donc un échec de connexion.
- Le paramètre s'applique au client HTTP par défaut (HttpClient 5). La version 15.9 et les versions antérieures ignorent ces clés et se connectent directement.

**Exclure des hôtes spécifiques du proxy :**

Les hôtes à exclure du proxy ne sont pas configurés dans les paramètres de configuration de l'exploration, mais via les propriétés système JVM.
Sous Linux / macOS, définissez la variable d'environnement ``FESS_NON_PROXY_HOSTS``, par exemple dans ``fess.in.sh``.

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

Sous Windows, ajoutez la ligne suivante à la fin de ``bin\fess.in.bat``. La valeur contient ``|`` ; placez-la donc entre guillemets.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|127.0.0.1|*.example.com"

Si vous exécutez |Fess| en tant que service Windows, enregistrez-le à nouveau après la modification avec ``bin\service.bat remove`` et ``bin\service.bat install``.

Proxy commun à toutes les configurations d'exploration
------------------------------------------------------

Si vous souhaitez appliquer un proxy à toutes les configurations d'exploration qui ne définissent pas
leur propre ``client.proxyHost`` / ``client.proxyPort``, configurez-le dans ``fess_config.properties`` :

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

Cette configuration s'applique à toutes les configurations d'exploration. Si une configuration
d'exploration définit ``client.proxyHost`` / ``client.proxyPort``, c'est cette valeur qui est
prioritaire.

Proxy système global (JVM)
---------------------------

Pour que l'ensemble du trafic HTTP de |Fess| (robot d'exploration, SSO, LLM, etc.) passe par un
proxy, définissez les variables d'environnement dans ``fess.in.sh`` (Linux/Mac) ou
``fess.in.bat`` (Windows). Ces variables sont converties en propriétés système JVM
(``-Dhttp.proxyHost``, etc.).

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

Sous Windows, utilisez ``set`` à la place de ``export``. Si vous les écrivez dans le script de démarrage, ajoutez-les avant la partie qui configure le proxy.

.. code-block:: bat

    set FESS_PROXY_HOST=proxy.example.com
    set FESS_PROXY_PORT=8080

Pour savoir comment spécifier sous Windows les hôtes à exclure du proxy, voir « Exclure des hôtes spécifiques du proxy » ci-dessus.

.. note::
   ``FESS_PROXY_HOST`` / ``FESS_PROXY_PORT`` s'appliquent à la fois à HTTP et à HTTPS.
   Les variables d'environnement shell ``http_proxy`` / ``https_proxy`` / ``no_proxy`` ne sont
   pas lues par la JVM et n'ont donc aucun effet.

Configuration de robots.txt
===========================

Présentation
------------

robots.txt est un fichier qui indique aux robots d'exploration si l'exploration est autorisée ou non.
|Fess| respecte robots.txt par défaut.
Outre les règles ``Allow:`` et ``Disallow:``, il respecte la ligne ``Crawl-delay`` et, depuis la version 15.10, les lignes ``Request-rate`` et ``Visit-time`` ; voir :doc:`rate-limiting`.

Méthode de configuration
------------------------

Pour ignorer robots.txt, modifiez ``fess_config.properties``.

::

    crawler.ignore.robots.txt=true

La valeur par défaut de cette propriété est ``false`` : |Fess| respecte robots.txt.
Définissez-la à ``true`` pour l'ignorer.

.. warning::
   Lors de l'exploration de sites externes, respectez robots.txt.
   L'ignorer peut imposer une charge excessive sur le serveur ou violer les conditions d'utilisation.

Balise meta robots et en-tête X-Robots-Tag
------------------------------------------

|Fess| respecte aussi les directives robots d'une page, données dans la balise meta robots d'une page HTML (``<meta name="robots" content="noindex">``) ou dans l'en-tête de réponse ``X-Robots-Tag`` :

- ``noindex`` : le document n'est pas indexé.
- ``nofollow`` : les liens de la page ne sont pas suivis.
- ``none`` : équivaut à ``noindex`` et ``nofollow``.

Pour une page HTML, la balise meta et l'en-tête sont lus tous les deux. Un document qui n'est pas du HTML, comme un PDF ou un fichier Office, n'a pas de balise meta ; à partir de 15.10, il n'est pas indexé lorsque son en-tête ``X-Robots-Tag`` indique ``noindex`` ou ``none``.

La valeur est lue directive par directive :

- Séparez les directives par des virgules, comme dans ``noindex, nofollow``. Chaque directive est comparée en entier, sans tenir compte de la casse ni des espaces qui l'entourent ; une directive avec une valeur comme ``max-image-preview:none`` ou ``unavailable_after: ...`` ne compte donc pas comme ``none`` ou ``noindex``.
- Une valeur qui commence par un nom suivi de deux-points, comme ``googlebot: noindex``, est une règle pour un robot particulier, et toute la valeur est ignorée. Une règle adressée à |Fess| par son nom n'est pas lue non plus ; écrivez les directives sans nom.
- Dans une page HTML, les directives séparées seulement par des espaces (``noindex nofollow``) sont lues aussi.

L'exploration ne supprime pas un document indexé avant que la page ne demande à ne pas être indexée. Pour le retirer des résultats de recherche, supprimez-le dans la liste de recherche (interface d'administration).

Pour ignorer la balise meta robots et l'en-tête ``X-Robots-Tag``, définissez la propriété suivante dans ``fess_config.properties`` (valeur par défaut : ``false``) :

::

    crawler.ignore.robots.tags=true

Pour les ignorer dans une seule configuration d'exploration, ajoutez ``config.ignore.robots.tags=true`` à ses « Paramètres de configuration ». Cette valeur prime sur la propriété : avec ``config.ignore.robots.tags=false``, cette configuration respecte les directives même si la propriété vaut ``true``.

Configuration du User-Agent
===========================

Vous pouvez modifier le User-Agent du robot d'exploration.

Pour le robot Web
-----------------

Le robot Web dispose d'un champ dédié « Agent utilisateur » dans l'écran de modification de la configuration
d'exploration. Saisissez la valeur souhaitée dans ce champ.

::

    Agent utilisateur : MyCompanyCrawler/1.0

.. note::
   Pour les configurations d'exploration Web, spécifier ``client.userAgent`` dans les
   « Paramètres de configuration » sera écrasé par la valeur du champ dédié « Agent utilisateur ».
   Utilisez toujours le champ dédié pour le robot Web.

Pour le robot de fichiers et autres
-------------------------------------

Pour les robots qui ne disposent pas d'un champ « Agent utilisateur » dédié, ajoutez le paramètre suivant
aux « Paramètres de configuration » de la configuration d'exploration :

::

    client.userAgent=MyCompanyCrawler/1.0


Configuration de l'encodage
===========================

Encodage des données d'exploration
----------------------------------

Configurez dans ``fess_config.properties`` :

::

    crawler.crawling.data.encoding=UTF-8

Encodage des noms de fichiers
-----------------------------

Encodage des noms de fichiers du système de fichiers :

::

    crawler.document.file.name.encoding=

Détection du jeu de caractères des documents
--------------------------------------------

**HTML (exploration web) :**

Si le ``<meta>`` de la page indique un jeu de caractères (``charset``), il est utilisé. Le ``<meta>`` est recherché dans les 2048 premiers octets de la page (valeur par défaut).
En l'absence de ``<meta>``, le jeu de caractères est déterminé à partir de la séquence d'octets initiale, en s'aidant du ``charset`` de l'en-tête HTTP ``Content-Type``.
Le ``charset`` de ``Content-Type`` n'est pas retenu lorsqu'il est en contradiction avec la séquence d'octets.

L'indication du ``<meta>`` l'emporte sur le BOM. Si les deux sont en contradiction, par exemple une page avec un BOM UTF-8 dont le ``<meta>`` indique Shift_JIS,
la page est lue avec le jeu de caractères du ``<meta>`` et le texte est corrompu. Faites correspondre le ``<meta>`` au jeu de caractères réel.

**Markdown :**

Pour Markdown (``.md``), le jeu de caractères n'est pas détecté. Si un BOM (UTF-8, UTF-16, UTF-32) est présent, il est suivi ; sinon, le fichier est lu avec
le paramètre ``encoding`` de ``markdownExtractor`` (``UTF-8`` par défaut). Les fichiers Markdown dans un jeu de caractères autre que UTF-8, comme Shift_JIS ou EUC-JP,
sont donc corrompus tant que ``encoding`` n'est pas défini (un fichier ``.txt`` de même contenu est détecté et lu correctement). Pour définir ``encoding``, créez
``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml`` avec le contenu suivant.

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
            "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
            <include path="crawler/container.xml" />
            <component name="markdownExtractor"
                    class="org.codelibs.fess.crawler.extractor.impl.MarkdownExtractor">
                    <property name="encoding">Shift_JIS</property>
            </component>
    </components>

La même valeur d'``encoding`` est utilisée pour tous les fichiers Markdown. Si vous avez des fichiers Markdown dans des jeux de caractères différents, convertissez-les tous en UTF-8.

Dépannage de l'exploration
================================

L'exploration ne démarre pas
----------------------------

**Points à vérifier :**

1. Vérifier si le planificateur est activé

   - Dans le menu « Planificateur », vérifiez si la tâche « Default Crawler » est activée

2. Vérifier si la configuration d'exploration est activée

   - Dans la liste des configurations d'exploration, vérifiez si la configuration cible est activée

3. Vérifier les journaux

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

L'exploration s'arrête en cours de route
----------------------------------------

**Causes possibles :**

1. **Mémoire insuffisante**

   - Vérifiez s'il y a des ``OutOfMemoryError`` dans ``fess-crawler.log``
   - Augmenter la mémoire du robot d'exploration (voir :doc:`setup-memory`)

2. **Erreur réseau**

   - Ajustez les délais d'attente via les « Paramètres de configuration » de la configuration d'exploration :

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` est le délai d'établissement de la connexion et
     ``client.soTimeout`` est le délai de réception des données, tous deux en millisecondes.

3. **Erreur de la cible d'exploration**

   - Vérifier s'il y a de nombreuses erreurs 404
   - Vérifier les détails des erreurs dans les journaux

Une page spécifique n'est pas explorée
--------------------------------------

**Points à vérifier :**

1. **Vérifier les motifs d'URL**

   - Vérifier si elle ne correspond pas aux motifs d'URL exclus

2. **Vérifier robots.txt**

   - Vérifier ``/robots.txt`` du site cible

3. **Vérifier l'authentification**

   - Pour les pages nécessitant une authentification, vérifier les paramètres d'authentification

4. **Limitation de profondeur**

   - Vérifier si la hiérarchie des liens dépasse la limite de profondeur

5. **Nombre d'accès maximum**

   - Vérifier si le nombre maximum d'accès a été atteint

L'exploration est lente
-----------------------

**Solutions :**

1. **Augmenter le nombre de threads**

   - Augmenter le nombre d'explorations parallèles (mais attention à la charge sur le serveur cible)

2. **Exclure les URL inutiles**

   - Ajouter les images et les fichiers CSS aux motifs d'URL exclus

3. **Ajuster les paramètres de délai d'attente**

   - Pour les sites à réponse lente, réduire le délai d'attente

4. **Augmenter la mémoire du robot d'exploration**

   - Voir :doc:`setup-memory`

Bonnes pratiques
==================

Recommandations pour la configuration d'exploration
---------------------------------------------------

1. **Définir un nombre de threads approprié**

   Définissez un nombre de threads approprié pour ne pas imposer une charge excessive sur le serveur cible.

2. **Optimisation des motifs d'URL**

   En excluant les fichiers inutiles (images, CSS, JavaScript, etc.),
   vous réduisez le temps d'exploration et améliorez la qualité de l'index.

3. **Configuration de la limitation de profondeur**

   Définissez une profondeur appropriée en fonction de la structure du site.
   Laissez le champ Profondeur vide (illimitée) uniquement pour explorer l'ensemble du site.

4. **Configuration du nombre maximum d'accès**

   Définissez une limite supérieure pour éviter d'explorer un nombre inattendu de pages.

5. **Ajustement de l'intervalle d'exploration**

   Définissez un intervalle approprié en fonction de la fréquence de mise à jour.

   - Sites fréquemment mis à jour : d'une heure à quelques heures d'intervalle
   - Sites rarement mis à jour : d'un jour à une semaine d'intervalle

Recommandations pour la configuration de la planification
---------------------------------------------------------

1. **Exécution nocturne**

   Exécutez pendant les périodes de faible charge du serveur (ex : 2h du matin).

2. **Éviter les exécutions en double**

   Configurez pour démarrer l'exploration suivante après la fin de l'exploration précédente.

3. **Notification en cas d'erreur**

   Configurez une notification par e-mail en cas d'échec de l'exploration.

Informations de référence
=========================

- :doc:`crawler-advanced` - Configuration avancée du robot d'exploration
- :doc:`crawler-thumbnail` - Configuration des vignettes
- :doc:`setup-memory` - Configuration de la mémoire
- :doc:`admin-logging` - Configuration des journaux
- :doc:`datastore/ds-overview` - Aperçu de l'exploration de magasin de données (bases de données et autres sources de données)
- :doc:`datastore/ds-database` - Configuration de l'exploration de bases de données
- :doc:`rank-fusion` - Recherche hybride et Rank Fusion
- :doc:`../admin/webconfig-guide` - Exploration Web (recherche de site Web)
- :doc:`../admin/fileconfig-guide` - Exploration de système de fichiers (recherche sur serveur de fichiers)
- :doc:`../admin/dataconfig-guide` - Exploration de magasin de données (recherche de base de données)
- :doc:`datastore/index` - Guide des connecteurs de magasin de données
- :doc:`search-basic` - Fonction de recherche
