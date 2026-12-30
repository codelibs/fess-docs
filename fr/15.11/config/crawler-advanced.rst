============================================
Configuration avancée du robot d'exploration
============================================

Présentation
============

Ce guide explique les paramètres avancés du robot d'exploration de |Fess|.
Pour la configuration de base du robot d'exploration, consultez :doc:`crawler-basic`.

.. warning::
   Les paramètres de cette page peuvent affecter l'ensemble du système.
   Lors de la modification des paramètres, testez-les suffisamment avant de les appliquer à l'environnement de production.

Configuration générale
======================

Emplacement des fichiers de configuration
-----------------------------------------

La configuration détaillée du robot d'exploration s'effectue dans les fichiers suivants.

- **Configuration principale** : ``/etc/fess/fess_config.properties`` (ou ``app/WEB-INF/classes/fess_config.properties``)
- **Configuration de la longueur du contenu** : ``app/WEB-INF/classes/crawler/contentlength.xml``
- **Configuration des composants** : ``app/WEB-INF/classes/crawler/container.xml``

.. _config-env-override:

Remplacement des paramètres (options JVM et variables d'environnement)
----------------------------------------------------------------------

Un paramètre de ``fess_config.properties`` peut être remplacé au démarrage par une option JVM ou une variable d'environnement, sans modifier le fichier. Un paramètre de ``system.properties`` peut être fourni de la même manière.

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Cible
     - Option JVM
     - Variable d'environnement
   * - Une clé de ``fess_config.properties``
     - ``-Dfess.config.<key>=value``
     - ``FESS_CONFIG_<KEY>``
   * - Une clé de ``system.properties``
     - ``-Dfess.system.<key>=value``
     - ``FESS_SYSTEM_<KEY>``
   * - Une clé ``tomcat.<name>`` de ``tomcat_config.properties``
     - ``-Dfess.tomcat.<name>=value``
     - ``FESS_TOMCAT_<NAME>``

Le nom de la variable est le préfixe (``FESS_CONFIG_`` ou ``FESS_SYSTEM_``) suivi de la clé en majuscules, où chaque caractère autre qu'une lettre ou un chiffre est remplacé par ``_``. Par exemple, ``http.proxy.password`` devient ``FESS_CONFIG_HTTP_PROXY_PASSWORD``, ``rag.llm.gemini.api.key`` devient ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` et ``rag.llm.name`` devient ``FESS_SYSTEM_RAG_LLM_NAME``.

- Une clé de ``fess_config.properties`` est lue dans l'option ``-D``, puis dans la variable d'environnement, puis dans ``fess_config.properties``, puis dans la valeur par défaut fournie avec |Fess|.
- Pour une clé de ``system.properties``, une valeur présente dans ``system.properties`` (y compris celle définie sous Administration > Système > Général) est utilisée lorsqu'il y en a une. L'option ``-D`` et la variable d'environnement ne s'appliquent que lorsque ``system.properties`` n'a pas de valeur, et l'option ``-D`` est prioritaire.
- Une clé de ``tomcat_config.properties`` est lue depuis l'option ``-D``, puis la variable d'environnement, puis le fichier. La variable de ``tomcat.sessionTimeout`` est ``FESS_TOMCAT_SESSIONTIMEOUT``. Ces options ne sont pas reprises sur la ligne de commande des processus que |Fess| démarre.
- Une variable d'environnement vide est considérée comme non définie. Une option ``-D`` à valeur vide ne masque pas une variable d'environnement définie.
- Les variables sont héritées par les processus que |Fess| démarre, tels que le robot d'exploration.
- Un paramètre pour lequel l'option ``-D`` n'est pas prise en compte ne prend pas non plus en compte la variable d'environnement.

Transmettez un secret tel qu'un mot de passe ou une clé API par une variable d'environnement. Une option ``-D`` fait partie de la ligne de commande que montrent ``ps`` et ``docker top``, et elle est répétée sur la ligne de commande des processus d'exploration, de suggestion, de vignettes et de chunks que |Fess| démarre. Lorsqu'un secret est transmis par une option ``-Dfess.config.*`` ou ``-Dfess.system.*``, |Fess| écrit un avertissement dans ``fess.log`` au démarrage. L'avertissement nomme la clé et la variable, jamais la valeur. Il concerne les clés dont les valeurs sont masquées comme secrets sous Administration > Informations système > Informations de configuration (par exemple ``search_engine.password``, ``app.cipher.key`` et ``rag.llm.*.api.key``), et non une option à valeur vide. Un identifiant client SSO (``*.client.id``) est envoyé dans l'URL de la redirection de connexion et n'est pas un secret ; il ne donne donc pas lieu à un avertissement. Les valeurs des variables ``FESS_CONFIG_*`` et ``FESS_SYSTEM_*`` sont masquées sous Administration > Informations système > Informations de configuration.

L'endroit où définir la variable dépend de la manière dont |Fess| est démarré :

- Docker : transmettez-la avec ``environment:`` dans ``compose.yaml`` ou avec ``docker run -e``. ``docker inspect`` montre la valeur à toute personne pouvant utiliser le socket Docker.
- Paquets RPM / DEB (systemd) : ``/etc/sysconfig/fess`` (``/etc/default/fess`` pour DEB) est lu comme un ``EnvironmentFile`` de systemd ; ajoutez donc une ligne ``FESS_CONFIG_<KEY>=value`` sans ``export``. Le script d'init SysV ne transmet à |Fess| qu'une liste fixe de variables ; écrivez donc ``export FESS_CONFIG_<KEY>=value`` à cet endroit. Rendez le fichier lisible uniquement par ``root``.

Script par défaut
--------------------

La propriété ``crawler.default.script`` a été supprimée dans |Fess| 15.9, et chaque règle de boost de document sélectionne désormais son propre type de script sur l'écran :doc:`../admin/boostdoc-guide`.

Pool de threads HTTP
--------------------

Configuration du pool de threads du robot d'exploration HTTP.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.http.thread_pool.size``
     - Taille du pool de threads HTTP
     - ``0``

::

    # Si 0, configuration automatique
    crawler.http.thread_pool.size=0

Configuration du traitement des documents
=========================================

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.max.site.length``
     - Longueur maximale en caractères du champ nom de site
     - ``100``
   * - ``crawler.document.site.encoding``
     - Encodage du site du document
     - ``UTF-8``
   * - ``crawler.document.unknown.hostname``
     - Valeur de remplacement pour un nom d'hôte inconnu
     - ``unknown``
   * - ``crawler.document.use.site.encoding.on.english``
     - Utiliser l'encodage du site pour les documents en anglais
     - ``false``
   * - ``crawler.document.append.data``
     - Ajouter des données au document
     - ``true``
   * - ``crawler.document.append.filename``
     - Ajouter le nom de fichier au document
     - ``false``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.max.site.length=100
    crawler.document.site.encoding=UTF-8
    crawler.document.unknown.hostname=unknown
    crawler.document.use.site.encoding.on.english=false
    crawler.document.append.data=true
    crawler.document.append.filename=false

Configuration du traitement des mots
------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.max.alphanum.term.size``
     - Longueur maximale des mots alphanumériques
     - ``20``
   * - ``crawler.document.max.symbol.term.size``
     - Longueur maximale des mots symboles
     - ``10``
   * - ``crawler.document.duplicate.term.removed``
     - Suppression des mots en double
     - ``false``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Modifier la longueur maximale des alphanumériques à 50 caractères
    crawler.document.max.alphanum.term.size=50

    # Modifier la longueur maximale des symboles à 20 caractères
    crawler.document.max.symbol.term.size=20

    # Supprimer les mots en double
    crawler.document.duplicate.term.removed=true

.. note::
   L'augmentation de ``max.alphanum.term.size`` permet d'indexer complètement les longs ID, jetons, URLs, etc.,
   mais la taille de l'index augmentera.

Configuration du traitement des caractères
------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.space.chars``
     - Définition des caractères d'espacement
     - ``u0009u000A...``
   * - ``crawler.document.fullstop.chars``
     - Définition des caractères de ponctuation
     - ``u002eu06d4...``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Valeur par défaut (incluant les caractères Unicode)
    crawler.document.space.chars=u0009u000Au000Bu000Cu000Du001Cu001Du001Eu001Fu0020u00A0u1680u180Eu2000u2001u2002u2003u2004u2005u2006u2007u2008u2009u200Au200Bu200Cu202Fu205Fu3000uFEFFuFFFDu00B6

    crawler.document.fullstop.chars=u002eu06d4u2e3cu3002

Configuration des protocoles
============================

Protocoles supportés
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.web.protocols``
     - Protocoles d'exploration Web
     - ``http,https``
   * - ``crawler.file.protocols``
     - Protocoles d'exploration de fichiers
     - ``file,smb,smb1,ftp``
   * - ``crawler.crawling.data.encoding``
     - Encodage des données d'exploration
     - ``UTF-8``

Une exploration Web ne suit que les protocoles de ``crawler.web.protocols``, et une exploration de fichiers que ceux de ``crawler.file.protocols`` ; dans les deux cas, les protocoles ajoutés par des plugins sont inclus. Cela vaut pour les URL et chemins de départ, ainsi que pour les URL que le robot découvre pendant une exploration et ajoute à sa file d'attente, comme les liens des documents, les URL des sitemaps et les destinations de redirection. Les URL d'autres protocoles découvertes pendant une exploration sont ignorées, ce qui n'est journalisé qu'au niveau DEBUG. Les explorations de magasins de données ne sont pas concernées.

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.web.protocols=http,https
    crawler.file.protocols=file,smb,smb1,ftp
    crawler.crawling.data.encoding=UTF-8

Paramètres de variables d'environnement
---------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.data.env.param.key.pattern``
     - Motif de clé de paramètre de variable d'environnement
     - ``^FESS_ENV_.*``

::

    # Les variables d'environnement commençant par FESS_ENV_ peuvent être utilisées dans la configuration d'exploration
    crawler.data.env.param.key.pattern=^FESS_ENV_.*

Sérialiseur de données
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.data.serializer``
     - Méthode de sérialisation des données d'exploration
     - ``kryo``

::

    crawler.data.serializer=kryo

Configuration de robots.txt
===========================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.ignore.robots.txt``
     - Ignorer robots.txt
     - ``false``
   * - ``crawler.ignore.robots.tags``
     - Ignorer les balises meta robots
     - ``false``
   * - ``crawler.ignore.content.exception``
     - Ignorer les exceptions de contenu
     - ``true``
   * - ``crawler.ignore.zip.bomb.exception``
     - Indexer avec le début de son texte un document suspecté d'être une bombe zip
     - ``true``
   * - ``crawler.ignore.max.content.length.exception``
     - Indexer sans contenu un fichier ou une page qui dépasse la taille maximale
     - ``true``

Exemple de configuration
------------------------

::

    # Ignorer robots.txt (non recommandé)
    crawler.ignore.robots.txt=false

    # Ignorer les balises meta robots (y compris X-Robots-Tag)
    crawler.ignore.robots.tags=false

    # Ignorer les exceptions de contenu
    crawler.ignore.content.exception=true

.. note::
   Un document que l'extracteur Tika prend pour une bombe zip est indexé avec les 1 000 000 premiers caractères de son texte, ou sans contenu lorsqu'ils ne contiennent aucun texte, et un avertissement est écrit dans le journal du robot. Avec ``crawler.ignore.zip.bomb.exception=false``, ou avec ``crawler.ignore.content.exception=false``, il est enregistré comme URL en échec et n'est pas indexé. L'extracteur prend un document pour une bombe zip lorsque son texte dépasse ``crawler.document.tika.max.uncompression.size`` (par défaut : ``10000000``) caractères et aussi ``crawler.document.tika.max.compression.ratio`` (par défaut : ``2``) fois la taille du fichier en octets.

   Un fichier ou une page qui dépasse la taille maximale est aussi indexé sans son contenu. Avec ``crawler.ignore.max.content.length.exception=false``, il est enregistré comme URL en échec et n'est pas indexé (voir :doc:`crawler-basic`).

.. warning::
   Définir ``crawler.ignore.robots.txt=true`` peut violer
   les conditions d'utilisation du site. Soyez prudent lors de l'exploration de sites externes.

Configuration de la gestion des erreurs
=======================================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.failure.url.status.codes``
     - Codes d'état HTTP considérés comme des échecs (séparés par des virgules)
     - ``404,403,410,401,5xx``

Une classe telle que ``5xx`` représente tous les codes d'état de 500 à 599.

Exemple de configuration
------------------------

::

    # Pour ne plus traiter 5xx (500 à 599) comme des URL en échec, retirez 5xx
    crawler.failure.url.status.codes=404,403,410,401

Configuration de la surveillance système
========================================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.system.monitor.interval``
     - Intervalle de surveillance système (secondes)
     - ``60``

::

    # Surveillance du système toutes les 30 secondes
    crawler.system.monitor.interval=30

Configuration des threads actifs
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.hotthread.ignore_idle_threads``
     - Ignorer les threads inactifs
     - ``true``
   * - ``crawler.hotthread.interval``
     - Intervalle d'instantané
     - ``500ms``
   * - ``crawler.hotthread.snapshots``
     - Nombre d'instantanés
     - ``10``
   * - ``crawler.hotthread.threads``
     - Nombre de threads surveillés
     - ``3``
   * - ``crawler.hotthread.timeout``
     - Délai d'attente
     - ``30s``
   * - ``crawler.hotthread.type``
     - Type de surveillance
     - ``cpu``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.hotthread.ignore_idle_threads=true
    crawler.hotthread.interval=500ms
    crawler.hotthread.snapshots=10
    crawler.hotthread.threads=3
    crawler.hotthread.timeout=30s
    crawler.hotthread.type=cpu

Configuration des métadonnées
=============================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.metadata.content.excludes``
     - Métadonnées à exclure
     - ``resourceName,X-Parsed-By...``
   * - ``crawler.metadata.content.image.includes``
     - Métadonnées ajoutées au contenu d'une image
     - ``dc:title,dc:description...``
   * - ``crawler.metadata.name.mapping``
     - Mappage des noms de métadonnées
     - ``title=title:string...``

Exemple de configuration
------------------------

::

    # Métadonnées à exclure
    crawler.metadata.content.excludes=resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length

    # Métadonnées ajoutées au contenu d'une image (image/*)
    crawler.metadata.content.image.includes=dc:title,dc:description,dc:creator,dc:subject,dc:rights,w:Comments,Exif IFD0:Image Description,Exif IFD0:Artist,Exif IFD0:Copyright,Exif IFD0:Windows XP .*,Exif SubIFD:User Comment,Object Name,Headline,Caption/Abstract,By-line,By-line Title,Credit,Source,Copyright Notice,Sub-location,City,Province/State,Country/Primary Location Name,Special Instructions,tEXt tEXtEntry,iTXt iTXtEntry,zTXt zTXtEntry

    # Mappage des noms de métadonnées
    crawler.metadata.name.mapping=\
        title=title:string\n\
        Title=title:string\n\
        dc:title=title:string

Les noms de métadonnées qui commencent par ``tk:``, ``X-TIKA:`` ou ``zip:`` sont supprimés par |Fess| avant d'atteindre le document, qu'ils figurent ou non dans ``crawler.metadata.content.excludes``. Ils ne peuvent donc pas être utilisés dans ``crawler.metadata.name.mapping`` ni dans des scripts. Tika 4 a aussi renommé de nombreux autres noms de métadonnées ; pour l'effet sur ``crawler.metadata.name.mapping``, consultez :ref:`upgrade-1510-tika-metadata`.

Les métadonnées d'un document dont le type MIME est ``image/*`` ne sont ajoutées au contenu que si leur nom correspond à ``crawler.metadata.content.image.includes``, car les autres métadonnées d'une image (sa taille, son profil colorimétrique et les réglages de l'appareil photo) ne servent à rien pour une recherche. Par défaut, ce sont le titre, la description, le créateur, les mots-clés, les commentaires, le copyright et les noms de lieux d'EXIF, XMP et IPTC, les propriétés de l'Explorateur Windows et les segments de texte d'un PNG. Les autres métadonnées sont toujours extraites ; elles peuvent donc être utilisées dans ``crawler.metadata.name.mapping`` et dans les scripts. ``crawler.metadata.content.excludes`` s'applique aussi aux noms que la liste retient.

Configuration du robot d'exploration HTML
=========================================

Configuration XPath
-------------------

Configuration XPath pour extraire les éléments HTML.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.html.content.xpath``
     - XPath du contenu
     - ``//BODY``
   * - ``crawler.document.html.lang.xpath``
     - XPath de la langue
     - ``//HTML/@lang``
   * - ``crawler.document.html.digest.xpath``
     - XPath du résumé
     - ``//META[@name='description']/@content``
   * - ``crawler.document.html.canonical.xpath``
     - XPath de l'URL canonique
     - ``//LINK[@rel='canonical'][1]/@href``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Configuration par défaut
    crawler.document.html.content.xpath=//BODY
    crawler.document.html.lang.xpath=//HTML/@lang
    crawler.document.html.digest.xpath=//META[@name='description']/@content
    crawler.document.html.canonical.xpath=//LINK[@rel='canonical'][1]/@href

Exemples de XPath personnalisés
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Extraire uniquement un élément div spécifique comme contenu
    crawler.document.html.content.xpath=//DIV[@id='main-content']

    # Inclure également les mots-clés meta dans le résumé
    crawler.document.html.digest.xpath=//META[@name='description']/@content|//META[@name='keywords']/@content

Ces paramètres valent pour tout le système et s'appliquent à toutes les configurations d'exploration web.

.. note::

   Les modifications s'appliquent aux documents au fur et à mesure qu'ils sont de nouveau explorés et indexés.
   Si « Vérifier la dernière modification » (exploration incrémentale) est activé dans les paramètres généraux,
   les documents qui n'ont pas changé depuis l'exploration précédente (dont le ``Last-Modified`` n'est pas plus
   récent que la date de dernière modification de l'index) ne sont pas récupérés à nouveau et conservent le
   contenu extrait avec l'ancien XPath. Pour appliquer la modification aux documents déjà explorés,
   reconstruisez l'index, par exemple en supprimant ces documents de l'index puis en relançant l'exploration.

Pour utiliser un XPath différent dans une configuration d'exploration, indiquez-le dans les « Paramètres de
configuration » de la configuration d'exploration web comme ci-dessous.
Pour cette configuration d'exploration, il est prioritaire sur la valeur de ``crawler.document.html.*.xpath``.
La langue et le résumé peuvent aussi être indiqués avec ``field.xpath.default.lang`` et ``field.xpath.default.digest``.

::

    field.xpath.default.content=//DIV[@id='main-content']

Traitement des balises HTML
---------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.html.pruned.tags``
     - Balises HTML à supprimer
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
   * - ``crawler.document.html.max.digest.length``
     - Longueur maximale du résumé
     - ``120``
   * - ``crawler.document.html.default.lang``
     - Langue par défaut
     - (vide)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Ajouter des balises à supprimer
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form

    # Résumé de 200 caractères
    crawler.document.html.max.digest.length=200

    # Langue par défaut en japonais
    crawler.document.html.default.lang=ja

Filtre de motifs d'URL
----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.html.default.include.index.patterns``
     - Motifs d'URL à inclure dans l'index
     - (vide)
   * - ``crawler.document.html.default.exclude.index.patterns``
     - Motifs d'URL à exclure de l'index
     - ``(?i).*(css|js|jpeg...)``
   * - ``crawler.document.html.default.include.search.patterns``
     - Motifs d'URL à inclure dans les résultats de recherche
     - (vide)
   * - ``crawler.document.html.default.exclude.search.patterns``
     - Motifs d'URL à exclure des résultats de recherche
     - (vide)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Motif d'exclusion par défaut
    crawler.document.html.default.exclude.index.patterns=(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)

    # Indexer uniquement des chemins spécifiques
    crawler.document.html.default.include.index.patterns=https://example\\.com/docs/.*

Configuration du robot d'exploration de fichiers
================================================

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.file.name.encoding``
     - Encodage des noms de fichiers
     - (vide)
   * - ``crawler.document.file.no.title.label``
     - Étiquette pour les fichiers sans titre
     - ``No title.``
   * - ``crawler.document.file.ignore.empty.content``
     - Ignorer le contenu vide
     - ``false``
   * - ``crawler.document.file.max.title.length``
     - Longueur maximale du titre
     - ``100``
   * - ``crawler.document.file.max.digest.length``
     - Longueur maximale du résumé
     - ``200``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Traiter les noms de fichiers en Windows-31J
    crawler.document.file.name.encoding=Windows-31J

    # Étiquette pour les fichiers sans titre
    crawler.document.file.no.title.label=Sans titre

    # Ignorer les fichiers vides
    crawler.document.file.ignore.empty.content=true

    # Longueur du titre et du résumé
    crawler.document.file.max.title.length=200
    crawler.document.file.max.digest.length=500

Traitement du contenu
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.file.append.meta.content``
     - Ajouter les métadonnées au contenu
     - ``true``
   * - ``crawler.document.file.append.body.content``
     - Ajouter le corps au contenu
     - ``true``
   * - ``crawler.document.file.default.lang``
     - Langue par défaut
     - (vide)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.file.append.meta.content=true
    crawler.document.file.append.body.content=true
    crawler.document.file.default.lang=ja

Filtre de motifs d'URL de fichiers
----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.file.default.include.index.patterns``
     - Motifs à inclure dans l'index
     - (vide)
   * - ``crawler.document.file.default.exclude.index.patterns``
     - Motifs à exclure de l'index
     - (vide)
   * - ``crawler.document.file.default.include.search.patterns``
     - Motifs à inclure dans les résultats de recherche
     - (vide)
   * - ``crawler.document.file.default.exclude.search.patterns``
     - Motifs à exclure des résultats de recherche
     - (vide)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Indexer uniquement des extensions spécifiques
    crawler.document.file.default.include.index.patterns=.*\\.(pdf|docx|xlsx|pptx)$

    # Exclure le dossier temp
    crawler.document.file.default.exclude.index.patterns=.*/temp/.*

Remplacement de la détection du type MIME
-------------------------------------------

Par défaut, |Fess| utilise Apache Tika pour la détection du type MIME basée sur le contenu.
Dans certains cas, la détection basée sur le contenu peut produire des résultats incorrects.
Par exemple, les fichiers SQL Oracle commençant par des commentaires ``REM`` peuvent être
détectés à tort comme des fichiers batch (``application/x-bat``) car le mot-clé ``REM``
correspond au motif magique des fichiers batch.

La propriété ``crawler.document.mimetype.extension.overrides`` permet de remplacer la détection
du type MIME en se basant sur les extensions de fichier, en contournant la détection basée sur
le contenu pour des types de fichiers spécifiques.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.mimetype.extension.overrides``
     - Correspondances extension vers type MIME (une par ligne, format : ``.ext=mime/type``)
     - (vide)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Remplacer la détection du type MIME pour les fichiers SQL
    crawler.document.mimetype.extension.overrides=\
    .sql=text/x-sql\n\
    .plsql=text/x-plsql\n\
    .pls=text/x-plsql

Chaque ligne contient une correspondance au format ``.ext=mime/type``.
Les correspondances multiples sont séparées par ``\n`` (saut de ligne).
La correspondance des extensions est insensible à la casse (``.SQL`` et ``.sql`` sont traités de la même manière).

.. note::
   Lorsqu'une extension de fichier correspond à une entrée de cette table, le type MIME configuré
   est renvoyé immédiatement sans effectuer de détection basée sur le contenu.
   Les fichiers dont les extensions ne sont pas dans la table continuent d'utiliser la détection Tika normale.

Configuration du cache
======================

Cache de documents
----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``crawler.document.cache.enabled``
     - Activer le cache de documents
     - ``true``
   * - ``crawler.document.cache.max.size``
     - Taille maximale du cache (octets)
     - ``2621440`` (2,5 Mo)
   * - ``crawler.document.cache.supported.mimetypes``
     - Types MIME à mettre en cache
     - ``text/html``
   * - ``crawler.document.cache.html.mimetypes``
     - Types MIME traités comme HTML
     - ``text/html``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Activer le cache de documents
    crawler.document.cache.enabled=true

    # Taille du cache à 5 Mo
    crawler.document.cache.max.size=5242880

    # Types MIME à mettre en cache
    crawler.document.cache.supported.mimetypes=text/html,application/xhtml+xml

    # Types MIME traités comme HTML
    crawler.document.cache.html.mimetypes=text/html,application/xhtml+xml

.. note::
   L'activation du cache affiche un lien de cache dans les résultats de recherche,
   permettant aux utilisateurs de consulter le contenu au moment de l'exploration.

Options JVM
==============

Vous pouvez configurer les options JVM du processus du robot d'exploration.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``jvm.crawler.options``
     - Options JVM du robot d'exploration
     - ``-Xms128m``, ``-Xmx512m``, ...

Configuration par défaut
------------------------

::

    jvm.crawler.options=\
    -Djava.awt.headless=true\n\
    ...
    -Xms128m\n\
    -Xmx512m\n\
    -XX:MaxMetaspaceSize=128m\n\
    ...
    -XX:-HeapDumpOnOutOfMemoryError\n\
    ...
    -XX:+UseG1GC\n\
    ...
    -XX:MaxGCPauseMillis=60000\n\
    ...

.. note::
   Ce qui précède ne montre que les options principales. Les valeurs par défaut réelles comprennent environ 40 options couvrant les délais jcifs SMB, les paramètres Netty, la configuration Log4j, les paramètres détaillés G1GC, les paramètres PDFBox, etc.
   Consultez ``fess_config.properties`` pour les valeurs par défaut complètes.
   Lors de la personnalisation, ne modifiez que les options nécessaires et conservez les autres valeurs par défaut.

.. note::
   Écrivez une option par ligne et terminez chaque ligne par ``\n\``. ``\n`` est le séparateur et le ``\`` final poursuit la valeur sur la ligne suivante. ``...`` représente les lignes omises.
   |Fess| découpe la valeur au niveau de ``\n`` et transmet chaque élément à la JVM comme un seul argument. Si vous séparez les options par des espaces, comme dans ``-Xms128m -Xmx512m``, tout le texte devient un seul argument, la JVM ne démarre pas et l'exploration n'est pas exécutée.
   Définir cette propriété remplace toutes les options par défaut ; conservez donc les valeurs par défaut de ``fess_config.properties`` et ne modifiez que les lignes voulues.

Description des principales options
-----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``-Xms128m``
     - Taille initiale du tas (128 Mo)
   * - ``-Xmx512m``
     - Taille maximale du tas (512 Mo)
   * - ``-XX:MaxMetaspaceSize=128m``
     - Taille maximale du Metaspace (128 Mo)
   * - ``-XX:+UseG1GC``
     - Utiliser le collecteur de déchets G1
   * - ``-XX:MaxGCPauseMillis=60000``
     - Objectif de temps de pause GC (60 secondes)
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - Désactiver le vidage du tas en cas d'OutOfMemory

Exemples de configuration personnalisée
---------------------------------------

Les exemples suivants ne montrent que les lignes de la valeur par défaut à modifier. Laissez toutes les autres lignes inchangées.

**Pour explorer des fichiers volumineux :**

::

    -Xms256m\n\
    -Xmx2g\n\
    -XX:MaxMetaspaceSize=256m\n\

**Lors du débogage :**

::

    -XX:+HeapDumpOnOutOfMemoryError\n\
    -XX:HeapDumpPath=/tmp/crawler_dump.hprof\n\

Remplacez la ligne par défaut ``-XX:-HeapDumpOnOutOfMemoryError`` par ces deux lignes.

Consultez :doc:`setup-memory` pour plus de détails.

.. _crawler-smb-encryption:

Paramètres du client SMB
------------------------

Le client SMB du robot (``smb://``) lit ses paramètres ``jcifs.*`` uniquement dans les propriétés système de la JVM du processus d'exploration. Définissez-les comme options ``-D`` dans ``jvm.crawler.options``, comme le fait la valeur par défaut pour les délais SMB. Une ligne ``jcifs.*`` dans les « Paramètres de configuration » d'une configuration d'exploration de fichiers n'atteint pas le client SMB.

**Pour un serveur qui exige le chiffrement SMB3 :**

Avec les réglages par défaut, le client ne propose pas le chiffrement. Un partage qui l'exige, que ce soit parce que tout le serveur exige le chiffrement (par exemple Samba avec ``server smb encrypt = required``) ou parce que le partage lui-même l'exige, ne peut donc pas être exploré : l'exploration échoue avec ``SmbAuthException: Access is denied.`` et rien de ce partage n'est indexé. Ajoutez la ligne suivante à la valeur de ``jvm.crawler.options`` en conservant les autres lignes :

::

    -Djcifs.client.encryptionEnabled=true\n\

Le client propose alors le chiffrement. Il chiffre les sessions et les partages pour lesquels le serveur le demande, y compris pour un serveur qui ne fait que le préférer (Samba avec ``server smb encrypt = desired``), et lit les autres serveurs sans chiffrement comme auparavant. L'option s'applique à toutes les configurations d'exploration de fichiers.

Avec cette option, l'accès sans compte (sans authentification de fichiers) à un serveur configuré avec ``server smb encrypt = desired`` échoue : un partage invité lisible de cette façon sans l'option échoue alors avec ``Encryption is required but no session key is available``. Pour un tel serveur, définissez une authentification de fichiers avec un compte.

Pour chiffrer chaque connexion SMB dès le début, utilisez plutôt la ligne suivante :

::

    -Djcifs.client.encryptionRequired=true\n\

Une connexion qui ne peut pas être chiffrée échoue alors au lieu de passer en clair : un serveur ou une version du protocole sans chiffrement SMB3, et une session anonyme.

La tâche des vignettes lit les fichiers dans son propre processus, démarré avec ``jvm.thumbnail.options``. Si des vignettes sont générées pour des fichiers d'un tel partage, ajoutez aussi à cette option la ligne ajoutée à ``jvm.crawler.options``.

Un fichier téléchargé depuis les résultats de recherche est lu par le processus du serveur |Fess| lui-même. Pour les fichiers d'un partage qui exige le chiffrement, ajoutez aussi l'option choisie, sans ``\n\``, à ``FESS_JAVA_OPTS`` : dans ``bin/fess.in.sh`` (``bin\fess.in.bat`` sous Windows) ou, avec Docker, dans la variable d'environnement ``FESS_JAVA_OPTS`` du conteneur.

``smb1://`` utilise SMB1, qui n'a pas de chiffrement.

Optimisation des performances
=============================

Optimisation de la vitesse d'exploration
----------------------------------------

**1. Ajustement du nombre de threads**

Vous pouvez améliorer la vitesse d'exploration en augmentant le nombre d'explorations parallèles.

::

    # Ajuster le nombre de threads dans la configuration d'exploration de l'interface d'administration
    Nombre de threads : 10

Cependant, faites attention à la charge sur le serveur cible.

**2. Ajustement des délais d'attente**

Pour les sites à réponse lente, ajustez les délais d'attente.

::

    # Ajouter aux « Paramètres de configuration » de la configuration d'exploration
    client.connectionTimeout=10000
    client.soTimeout=30000

**3. Exclusion du contenu inutile**

La vitesse d'exploration s'améliore en excluant les images, CSS, fichiers JavaScript, etc.

::

    # Motif d'URL d'exclusion
    .*\.(jpg|jpeg|png|gif|css|js|ico)$

**4. Configuration de nouvelle tentative**

Le nombre de nouvelles tentatives d'exploration HTTP (par défaut 5) et l'intervalle entre les tentatives (par défaut 500 ms) sont des valeurs fixes intégrées et ne peuvent pas être modifiés via le champ « Paramètres de configuration » d'une configuration d'exploration. Pour réduire le temps d'attente sur les URLs qui ne répondent pas, ajustez les délais d'attente décrits ci-dessus ou excluez les URLs inutiles.

Optimisation de l'utilisation de la mémoire
-------------------------------------------

**1. Ajustement de la taille du tas**

Modifiez les lignes ``-Xms128m`` et ``-Xmx512m`` de la valeur par défaut comme suit.

::

    -Xms256m\n\
    -Xmx1g\n\

**2. Ajustement de la taille du cache**

::

    # 1 Mo
    crawler.document.cache.max.size=1048576

**3. Omission du contenu des fichiers volumineux**

::

    # Ajouter aux « Paramètres de configuration » de la configuration d'exploration
    client.maxContentLength=10485760

Un fichier plus volumineux est indexé par son nom, sans son contenu (voir :doc:`crawler-basic`).

Consultez :doc:`setup-memory` pour plus de détails.

Amélioration de la qualité de l'index
-------------------------------------

**1. Optimisation du XPath**

Excluez les éléments inutiles (navigation, publicités, etc.).

::

    crawler.document.html.content.xpath=//DIV[@id='main-content']
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form,iframe

**2. Optimisation du résumé**

::

    crawler.document.html.max.digest.length=200

**3. Mappage des métadonnées**

::

    crawler.metadata.name.mapping=\
        title=title:string\n\
        description=digest:string\n\
        keywords=label:string

Dépannage
======================

Mémoire insuffisante
--------------------

**Symptômes :**

- ``OutOfMemoryError`` est enregistré dans ``fess-crawler.log``
- L'exploration s'arrête en cours de route

**Solutions :**

1. Augmenter la taille du tas du robot d'exploration (modifiez pour cela les lignes ``-Xms`` et ``-Xmx`` de la valeur par défaut de ``jvm.crawler.options``)

   ::

       -Xms256m\n\
       -Xmx2g\n\

2. Réduire le nombre de threads parallèles

3. Exclure les fichiers volumineux

Consultez :doc:`setup-memory` pour plus de détails.

L'exploration est lente
-----------------------

**Symptômes :**

- L'exploration prend trop de temps
- Les dépassements de délai d'attente sont fréquents

**Solutions :**

1. Augmenter le nombre de threads (attention à la charge sur le serveur cible)

2. Ajuster les délais d'attente

   ::

       client.connectionTimeout=5000
       client.soTimeout=10000

3. Exclure les URLs inutiles

Impossible d'extraire un contenu spécifique
-------------------------------------------

**Symptômes :**

- Le texte de la page n'est pas extrait correctement
- Les informations importantes ne sont pas incluses dans les résultats de recherche

**Solutions :**

1. Vérifier et ajuster le XPath

   ::

       crawler.document.html.content.xpath=//DIV[@class='content']

2. Vérifier les balises supprimées

   ::

       crawler.document.html.pruned.tags=script,style

3. Pour le contenu généré dynamiquement par JavaScript, envisagez une autre méthode (exploration API, etc.)

Des caractères corrompus apparaissent
-------------------------------------

**Symptômes :**

- Des caractères corrompus apparaissent dans les résultats de recherche
- Certaines langues ne s'affichent pas correctement

**Solutions :**

1. Vérifier les paramètres d'encodage

   ::

       crawler.document.site.encoding=UTF-8
       crawler.crawling.data.encoding=UTF-8

2. Configurer l'encodage des noms de fichiers

   ::

       crawler.document.file.name.encoding=Windows-31J

3. Vérifier les erreurs d'encodage dans les journaux

   ::

       grep -i "encoding" /var/log/fess/fess-crawler.log

Bonnes pratiques
==================

1. **Valider dans un environnement de test**

   Avant d'appliquer en production, validez suffisamment dans un environnement de test.

2. **Ajustement progressif**

   Ne modifiez pas les paramètres de manière importante en une seule fois, ajustez progressivement et vérifiez les effets.

3. **Surveillance des journaux**

   Après avoir modifié les paramètres, surveillez les journaux pour vérifier qu'il n'y a pas d'erreurs ou de problèmes de performance.

   ::

       tail -f /var/log/fess/fess-crawler.log

4. **Sauvegarde**

   Avant de modifier les fichiers de configuration, effectuez toujours une sauvegarde.

   ::

       cp /etc/fess/fess_config.properties /etc/fess/fess_config.properties.bak

5. **Documentation**

   Documentez les paramètres modifiés et leur raison.

Configuration du robot d'exploration S3/GCS
===========================================

Robot d'exploration S3
----------------------

.. note::
   La prise en charge d'Amazon S3 et des stockages compatibles S3 provient du plugin
   ``fess-storage-s3``, qui ne fait pas partie de la distribution. Installez-le depuis la page
   **Système > Plugin** de l'écran d'administration ou avec
   ``bin/fess-setup install plugin fess-storage-s3``.

Configuration pour explorer S3 et le stockage compatible S3 (comme shelfgate).
Ajoutez ce qui suit aux « Paramètres de configuration » dans les paramètres d'exploration de fichiers.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Paramètre
     - Description
     - Par défaut
   * - ``client.endpoint``
     - URL du point de terminaison S3
     - (Obligatoire)
   * - ``client.accessKey``
     - Clé d'accès
     - (Obligatoire)
   * - ``client.secretKey``
     - Clé secrète
     - (Obligatoire)
   * - ``client.region``
     - Région AWS
     - ``us-east-1``
   * - ``client.maxContentLength``
     - Taille maximale (octets) des objets à récupérer ; un objet plus volumineux est indexé sans son contenu (voir ``crawler.ignore.max.content.length.exception``)
     - (illimité)
   * - ``client.maxCachedContentSize``
     - Taille maximale (octets) mise en cache en mémoire ; le contenu plus volumineux utilise un fichier temporaire
     - ``1048576`` (1 Mo)
   * - ``client.accessTimeout``
     - Délai d'accès (secondes). Désactivé si non défini
     - (illimité)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=AKIAIOSFODNN7EXAMPLE
    client.secretKey=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client.region=ap-northeast-1

Robot d'exploration GCS
-----------------------

.. note::
   La prise en charge de Google Cloud Storage provient du plugin ``fess-storage-gcs``, qui ne
   fait pas partie de la distribution. Installez-le depuis la page **Système > Plugin** de
   l'écran d'administration ou avec ``bin/fess-setup install plugin fess-storage-gcs``.

Configuration pour explorer Google Cloud Storage.
Ajoutez ce qui suit aux « Paramètres de configuration » dans les paramètres d'exploration de fichiers.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Paramètre
     - Description
     - Par défaut
   * - ``client.projectId``
     - ID de projet Google Cloud
     - (Obligatoire)
   * - ``client.credentialsFile``
     - Chemin du fichier JSON du compte de service
     - (Optionnel)
   * - ``client.endpoint``
     - Point de terminaison personnalisé
     - (Optionnel)
   * - ``client.maxContentLength``
     - Taille maximale (octets) des objets à récupérer ; un objet plus volumineux est indexé sans son contenu (voir ``crawler.ignore.max.content.length.exception``)
     - (illimité)
   * - ``client.maxCachedContentSize``
     - Taille maximale (octets) mise en cache en mémoire ; le contenu plus volumineux utilise un fichier temporaire
     - ``1048576`` (1 Mo)
   * - ``client.accessTimeout``
     - Délai d'accès (secondes). Désactivé si non défini
     - (illimité)

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    client.projectId=my-gcp-project
    client.credentialsFile=/etc/fess/gcs-credentials.json

.. note::
   Si ``credentialsFile`` est omis, la variable d'environnement ``GOOGLE_APPLICATION_CREDENTIALS`` est utilisée.

Exploration du contenu dynamique (Playwright)
=============================================

Les pages rendues par JavaScript (comme les SPA) ne fournissent au robot
d'exploration HTTP classique que le HTML avant rendu, si bien que leur texte
n'est pas indexé. Le robot d'exploration Playwright affiche d'abord la page
dans un navigateur sans interface graphique, puis récupère le contenu.

Activation
----------

Ajoutez ce qui suit aux « Paramètres de configuration » d'une configuration
d'exploration web.

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*

La partie qui suit ``playwright:`` est une expression régulière désignant les
URLs à récupérer avec Playwright. Dans l'exemple ci-dessus, toutes les URLs
HTTP/HTTPS sont récupérées avec Playwright. Pour n'utiliser Playwright que
pour certains sites, indiquez-les comme suit.

::

    client.crawlerClients=playwright:https://example\.com/app/.*

.. note::
   Les binaires du navigateur Playwright ne sont pas inclus dans le paquet
   |Fess|. Ils sont téléchargés lors de la première exploration ; dans un
   environnement sans accès au réseau externe, installez-les au préalable
   avec l'utilisateur OS qui exécute le robot d'exploration.

   ::

       npx playwright install --with-deps

.. note::
   Depuis la 15.9, l'exécutable Node.js qu'utilise Playwright ne fait plus partie
   du paquet |Fess| non plus. Installez-le avec la commande ci-dessous ;
   ``bin/fess.in.sh`` le détecte et transmet ``PLAYWRIGHT_NODEJS_PATH`` au
   processus du robot d'exploration.

   ::

       $ bin/fess-setup install nodejs

   Pour utiliser un Node.js situé ailleurs, définissez ``PLAYWRIGHT_NODEJS_PATH``
   dans ``bin/fess.in.sh`` avec le chemin complet de l'exécutable. Playwright ne
   consulte pas ``PATH``.

Paramètres de configuration
---------------------------

Les paramètres suivants s'écrivent dans les « Paramètres de configuration »
d'une configuration d'exploration, avec le préfixe ``client.``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Paramètre
     - Description
     - Par défaut
   * - ``client.renderedState``
     - État de chargement à attendre avant de récupérer le contenu. Indiquez ``LOAD``, ``DOMCONTENTLOADED`` ou ``NETWORKIDLE`` en majuscules
     - ``NETWORKIDLE``
   * - ``client.renderedStateTimeout``
     - Limite d'attente de ``renderedState`` (millisecondes). Une valeur inférieure ou égale à 0 utilise la valeur par défaut de Playwright (30000)
     - ``0``
   * - ``client.navigationTimeout``
     - Limite pour une navigation de page (millisecondes). Une valeur inférieure ou égale à 0 utilise la valeur par défaut de Playwright (30000)
     - (non défini)
   * - ``client.contentWaitDuration``
     - Attente supplémentaire après avoir atteint ``renderedState`` et avant de récupérer le contenu (millisecondes)
     - ``0``
   * - ``client.sharedClient``
     - Partager le worker (navigateur) Playwright entre tous les clients
     - ``false``
   * - ``client.blockedResourceTypes``
     - Types de ressources que le navigateur ne doit pas récupérer (séparés par des virgules)
     - (vide)
   * - ``client.ignoreHttpsErrors``
     - Ignorer les erreurs de validation des certificats HTTPS
     - ``false``
   * - ``client.proxyBypass``
     - Hôtes qui contournent le proxy (séparés par des virgules)
     - (vide)

.. note::
   Une page qui se redirige elle-même vers une autre page avec ``location.replace(...)`` ou ``<meta http-equiv="refresh" content="0;url=...">`` est traitée comme une redirection : la destination est vérifiée avec les filtres d'URL de la configuration d'exploration et indexée sous sa propre URL, et une destination hors de l'exploration est ignorée sans créer d'URL en échec. Une redirection qui se déclenche après l'atteinte de ``client.renderedState`` (par exemple un minuteur de quelques secondes avec ``NETWORKIDLE``) indexe la page telle qu'elle était avant la redirection ; ``client.contentWaitDuration`` permet de couvrir ce cas.

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*
    client.renderedState=NETWORKIDLE
    client.renderedStateTimeout=20000
    client.navigationTimeout=60000
    client.contentWaitDuration=1000
    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

.. note::
   L'« Agent utilisateur » et les en-têtes de requête définis dans la
   configuration d'exploration sont utilisés tels quels. Les paramètres communs
   tels que ``client.proxyHost``, ``client.proxyPort`` et
   ``client.maxContentLength`` s'appliquent également au navigateur.
   L'authentification Web est en partie traitée différemment ; consultez :doc:`../admin/webauth-guide`.

.. note::
   Un client Playwright utilise une seule page de navigateur et les requêtes
   y sont traitées en série. Augmenter le nombre de threads de la
   configuration d'exploration n'accélère pas d'autant la récupération avec
   Playwright.

Éléments configurables uniquement dans la définition DI
-------------------------------------------------------

Les éléments suivants ne peuvent pas être modifiés depuis les « Paramètres de
configuration ». Pour les modifier, créez le fichier
``app/WEB-INF/classes/crawler/client+playwrightClient.xml`` et redéfinissez le
composant ``playwrightClient``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propriété
     - Description
     - Par défaut
   * - ``browserName``
     - Navigateur à utiliser : ``chromium``, ``firefox`` ou ``webkit``
     - ``chromium``
   * - ``launchOptions``
     - Options de démarrage du navigateur (``BrowserType.LaunchOptions``)
     - ``headless=true``
   * - ``newContextOptions``
     - Options du contexte de navigateur (``Browser.NewContextOptions``)
     - (aucun)
   * - ``downloadTimeout``
     - Limite d'attente du téléchargement d'un fichier (secondes)
     - ``15``
   * - ``closeTimeout``
     - Limite d'attente de l'arrêt du navigateur (secondes)
     - ``15``

Exemple de configuration
~~~~~~~~~~~~~~~~~~~~~~~~

::

    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE components PUBLIC "-//DBFLUTE//DTD LastaDi 1.0//EN"
        "http://dbflute.org/meta/lastadi10.dtd">
    <components namespace="fessCrawler">
        <include path="crawler/container.xml" />
        <component name="playwrightClient"
            class="org.codelibs.fess.crawler.client.http.PlaywrightClient"
            instance="prototype">
            <property name="downloadTimeout">60</property>
            <property name="closeTimeout">30</property>
            <property name="launchOptions">
                <component
                    class="com.microsoft.playwright.BrowserType$LaunchOptions"
                    instance="prototype">
                    <property name="headless">true</property>
                </component>
            </property>
        </component>
    </components>

.. note::
   Redéfinir ``playwrightClient`` remplace intégralement la définition du
   composant fournie par le ``crawler/client++.xml`` du plugin. Les propriétés
   que vous n'écrivez pas reprennent leur valeur par défaut : indiquez donc
   toutes celles dont vous avez besoin, comme dans l'exemple ci-dessus. Ne
   copiez pas non plus ``crawler/client++.xml`` tel quel : le même composant
   serait alors enregistré deux fois et le démarrage échouerait.

.. warning::
   ``downloadTimeout`` et ``closeTimeout`` sont exprimés en secondes, alors
   que ``navigationTimeout``, ``renderedStateTimeout`` et
   ``contentWaitDuration`` sont exprimés en millisecondes. Veillez à ne pas
   les confondre.

Blocage des ressources inutiles
-------------------------------

``client.blockedResourceTypes`` reçoit, séparés par des virgules, les types
de ressources que le navigateur ne doit pas récupérer. Les valeurs possibles
sont les types de ressources de Playwright (``stylesheet``, ``image``,
``media``, ``font``, ``script``, ``texttrack``, ``xhr``, ``fetch``,
``eventsource``, ``websocket``, ``manifest``, ``other``, ``ping``,
``cspreport`` et ``beacon``). Par défaut, rien n'est bloqué.

``image``, ``media``, ``font``, ``ping``, ``beacon`` et ``cspreport``
constituent l'ensemble que l'on peut spécifier sans risque. Les trois
derniers correspondent à du trafic de traceurs de type balise, que rien dans
la page ne relit.

::

    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

Ne spécifiez que les types qu'une exploration ne lit pas. Réduire la récupération des
ressources qui ne servent qu'à l'affichage de la page (telles que les images et les polices) diminue à la fois la durée de
l'exploration et le volume de données transféré.

.. warning::
   N'indiquez pas ``document``. La récupération de la page elle-même serait
   bloquée et l'exploration ne pourrait pas aboutir : cette valeur est donc
   ignorée avec un avertissement.

.. note::
   Un type absent de la liste ci-dessus donne également lieu à un
   avertissement. Une faute de frappe au pluriel telle que ``images`` ne
   correspond à aucune requête et ne bloque donc rien. La liste est l'union
   des types signalés par les trois moteurs de navigateur : certains ne sont
   jamais signalés par le navigateur utilisé. ``texttrack`` n'est signalé que
   par Chromium, et WebKit ne signale ni ``media`` ni ``manifest``. Spécifier
   un type qui n'est pas signalé ne bloque tout simplement rien.

.. note::
   Bloquer ``script`` ou ``xhr`` empêche le rendu par JavaScript, ce qui
   annule l'intérêt d'utiliser Playwright. C'est utile pour une exploration
   qui ne vise que des pages rendues côté serveur, mais en règle générale,
   choisissez parmi les types que l'on peut spécifier sans risque indiqués
   ci-dessus.

Changements dans 15.8
---------------------

Lors d'une mise à niveau depuis la version 15.7 ou antérieure, le
comportement du robot d'exploration Playwright a changé comme suit.

- **Agent utilisateur** : l'agent utilisateur de la configuration d'exploration
  est désormais réellement envoyé par le navigateur. Dans les versions 15.7
  et antérieures, c'est la valeur par défaut du navigateur
  ``HeadlessChrome/...`` qui était envoyée. Sur les sites qui adaptent leur
  réponse à l'agent utilisateur, le contenu récupéré peut changer.

- **En-têtes de requête** : les en-têtes de requête de la configuration d'exploration sont désormais appliqués au navigateur. Lorsqu'un même nom d'en-tête
  apparaît plusieurs fois, les valeurs sont regroupées en une seule valeur
  séparée par des virgules.

- **Téléchargements via une redirection** : l'URL enregistrée est désormais
  la cible de la redirection (l'URL qui a réellement renvoyé le fichier). Si
  la cible de la redirection est une URL hors du périmètre de l'exploration,
  elle est exclue comme hors périmètre.

- **Attente de** ``renderedState`` : un dépassement du délai d'attente n'est
  plus considéré comme un échec ; le contenu chargé à cet instant est utilisé
  tel quel. Les pages qui n'atteignent jamais ``NETWORKIDLE`` peuvent elles
  aussi être indexées.

- **Spécification des délais d'attente** : ``client.navigationTimeout`` et
  ``client.renderedStateTimeout``, qui limitent le temps de chargement de la
  page entière, ont été ajoutés. ``client.connectionTimeout`` et
  ``client.soTimeout`` sont des délais au niveau du socket et ne s'appliquent
  pas au navigateur.

Informations de référence
=========================

- :doc:`crawler-basic` - Configuration de base du robot d'exploration
- :doc:`crawler-thumbnail` - Configuration des vignettes
- :doc:`setup-memory` - Configuration de la mémoire
- :doc:`admin-logging` - Configuration des journaux
- :doc:`search-advanced` - Configuration de recherche avancée
