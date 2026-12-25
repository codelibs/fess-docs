====================
Commande fess-setup
====================

``bin/fess-setup`` (``bin\fess-setup.bat`` sous Windows) est fourni avec les packages ZIP, RPM et DEB de |Fess| (les chemins des exemples ci-dessous sont ceux du package ZIP).
Il installe ce dont |Fess| a besoin sans l'intégrer : OpenSearch avec les plugins requis par
|Fess|, Node.js pour les plugins Playwright, les plugins |Fess| et les thèmes. Il peut aussi établir un diagnostic
de l'installation. Il définit en outre le mot de passe initial de l'utilisateur ``admin`` et la clé de chiffrement (``init``). Elle permet aussi de faire passer les valeurs enregistrées à une nouvelle clé de chiffrement (``rekey``).

Exécutez-le depuis le répertoire de |Fess|. Sans argument, il affiche la liste des commandes.

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   Avec les packages RPM / DEB, ``fess``, ``fess-setup``, ``fess.in.sh`` et ``generate-thumbnail`` dans ``/usr/share/fess/bin`` appartiennent à l'utilisateur ``fess``, qui peut les modifier. Si un administrateur exécute ``fess-setup`` avec ``sudo``, il exécute donc avec ``root`` un script que l'utilisateur ``fess`` peut modifier. Avant de l'exécuter, vérifiez que le script n'a pas été modifié.

Codes de sortie
===============

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Code
     - Signification
   * - ``0``
     - La commande a réussi.
   * - ``1``
     - La commande a échoué : par exemple, un téléchargement a échoué, la version demandée n'existe
       pas, OpenSearch ne publie pas de version pour cette plateforme, ou ``check`` a détecté un
       problème.
   * - ``2``
     - La ligne de commande est incorrecte : commande inconnue, ou argument manquant, tel qu'un nom
       de plugin.

Installation d'OpenSearch et de Node.js
=========================================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

Télécharge la version d'OpenSearch prise en charge par ce |Fess| dans ``opensearch/`` du répertoire
de |Fess|, y installe les quatre plugins requis par |Fess| (``opensearch-analysis-fess``,
``opensearch-analysis-extension``, ``opensearch-minhash`` et ``opensearch-configsync``), puis ajoute
les paramètres suivants à son ``config/opensearch.yml`` :

- ``configsync.config_path``, défini sur le répertoire ``config/dictionary`` de cet OpenSearch
- ``plugins.security.disabled: true``

La commande supprime également les plugins fournis ``opensearch-security-analytics`` et
``opensearch-performance-analyzer``, que |Fess| n'utilise pas. La configuration est ainsi la même que
celle de l'OpenSearch de l'image Docker. Un plugin absent du téléchargement est ignoré.

Un paramètre déjà présent dans ``opensearch.yml`` n'est pas ajouté une seconde fois, et
``plugins.security.disabled: true`` n'est pas ajouté lorsque le fichier contient un paramètre
``plugins.security.*``, quel qu'il soit. Lorsque le répertoire d'OpenSearch existe déjà, le
téléchargement est ignoré : exécuter à nouveau la commande sur une installation existante n'ajoute
donc que les paramètres manquants.

La commande affiche chaque paramètre ajouté, puis indique si ``bin/fess.in.sh`` trouve cet
OpenSearch par lui-même. C'est le cas lorsqu'il s'agit du seul OpenSearch possédant un répertoire
``config/dictionary`` sous ``opensearch/`` dans le répertoire de |Fess| : ``bin/fess.in.sh``
(``bin\fess.in.bat`` sous Windows) définit alors ``FESS_DICTIONARY_PATH`` sur ``dictionary/``,
qu'OpenSearch résout par rapport à son propre répertoire de configuration : cette valeur désigne
donc le répertoire ``config/dictionary`` de cet OpenSearch. Rien d'autre n'est à configurer pour un
OpenSearch situé sur le même hôte. Dans le cas contraire, la commande affiche les valeurs de
``SEARCH_ENGINE_HTTP_URL`` et de ``FESS_DICTIONARY_PATH`` à définir, comme décrit dans
:doc:`install-linux` ou :doc:`install-windows`. Un chemin relatif permet aux index créés par |Fess|
de continuer à fonctionner lorsque le répertoire d'OpenSearch est déplacé, par exemple lors d'une
mise à niveau vers un répertoire voisin. Un ``FESS_DICTIONARY_PATH`` absolu peut toujours être
défini.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``--dest <dir>``
     - Répertoire dans lequel extraire OpenSearch, au lieu de ``opensearch/`` dans le répertoire de
       |Fess|. ``bin/fess.in.sh`` ne recherche pas OpenSearch en dehors de ce répertoire.
   * - ``--version <version>``
     - Version d'OpenSearch à installer. Les plugins sont installés dans la même version.
   * - ``--keep-bundled-plugins``
     - Conserve les plugins fournis (``opensearch-security-analytics`` et ``opensearch-performance-analyzer``) au lieu de les supprimer, et les laisse tels qu'ils sont dans le téléchargement.

OpenSearch ne publie de versions officielles que pour Linux et Windows. Sur les autres plateformes,
comme macOS, la commande se termine avec le code ``1`` avant tout téléchargement et suggère
d'installer OpenSearch avec Homebrew puis d'ajouter les plugins avec ``install opensearch-plugins``,
ou d'utiliser Docker.

.. warning::

   Avec ``plugins.security.disabled: true``, OpenSearch accepte les requêtes sans authentification.
   OpenSearch n'écoute que sur l'adresse de bouclage tant que ``network.host`` n'est pas défini.
   Avant qu'il n'écoute sur une autre adresse, configurez plutôt le plugin de sécurité ; consultez
   :doc:`security`.

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

Installe les quatre plugins requis par |Fess| dans un OpenSearch existant, au lieu d'exécuter quatre
fois son ``bin/opensearch-plugin install``. ``--opensearch-home`` est le répertoire d'installation
d'OpenSearch et est obligatoire. ``--version`` définit la version des plugins, qui doit correspondre
à la version d'OpenSearch.

Un plugin déjà installé dans la version demandée est laissé tel quel. Lorsqu'un plugin est installé dans une autre version, par exemple dans un répertoire OpenSearch qui contient encore les plugins de la version précédente, la commande essaie quand même les autres plugins, puis indique chacun de ces plugins avec la version installée, la version demandée et la commande ``opensearch-plugin remove``, et se termine avec le code ``1``. Supprimez ces plugins et relancez la commande (voir :doc:`upgrade`).

Cette commande ne modifie pas ``opensearch.yml``. Ajoutez vous-même ``configsync.config_path`` et
les autres paramètres, comme décrit dans :doc:`install-linux` ou :doc:`install-windows`.

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

Télécharge Node.js, nécessaire aux plugins Playwright (``fess-crawler-playwright`` pour le robot
Playwright et ``fess-thumbnail-playwright`` pour les vignettes), dans ``nodejs/`` du répertoire de |Fess|.
``bin/fess.in.sh`` (``bin\fess.in.bat`` sous Windows) l'y trouve et définit
``PLAYWRIGHT_NODEJS_PATH``. Avec ``--dest`` en dehors du répertoire de |Fess|, la commande affiche à
la place la ligne ``PLAYWRIGHT_NODEJS_PATH`` à ajouter à ``bin/fess.in.sh``. ``--version`` permet de
choisir une autre version de Node.js. Consultez :doc:`../config/crawler-advanced` pour le robot
Playwright.

Un service Windows ne reçoit pas les variables d'environnement définies par ``fess.in.bat`` ; pour l'utiliser dans un service, définissez donc ``PLAYWRIGHT_NODEJS_PATH`` comme variable d'environnement système.

Paramètres initiaux
===================

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

Définit dans ``fess_config.properties`` deux valeurs livrées avec des valeurs par défaut connues de tous : le mot de passe initial de l'utilisateur ``admin`` (``index.user.initial_password``, livré à ``admin``) et la clé de chiffrement (``app.cipher.key``, livrée à ``___change__me___``). Exécutez la commande une seule fois, avant le premier démarrage de |Fess|. Une clé absente du fichier est ajoutée à la fin, avec un commentaire indiquant que ``fess-setup`` l'a ajoutée.

Le mot de passe initial est lu lorsque |Fess| crée l'index des utilisateurs, à son premier démarrage. Ensuite, le compte ``admin`` est stocké dans l'index : exécuter ``init`` plus tard ne modifie donc pas le mot de passe de l'utilisateur ``admin``.

La clé de chiffrement chiffre les mots de passe que |Fess| enregistre dans les configurations d'exploration et de magasins de données, et une valeur enregistrée avec une clé ne peut pas être lue avec une autre. ``init`` ne remplace donc la clé de chiffrement que tant qu'elle a encore la valeur livrée (ou qu'elle est vide). Pour cette raison, une deuxième exécution échoue sans modifier aucune des deux valeurs, sauf si vous indiquez ``--force``.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``--admin-password <password>``
     - Le mot de passe initial. Sans cette option, ``init`` génère un mot de passe aléatoire de 16 lettres et chiffres et l'affiche une seule fois, après ``Password of the admin user:``. Le mot de passe est aussi écrit en clair dans le fichier. Un mot de passe indiqué sur la ligne de commande est visible des autres utilisateurs de la machine. Il ne doit pas être ``admin``, ne doit pas être vide, ne doit ni commencer ni finir par un espace et ne doit contenir aucun caractère de contrôle. Lorsque ``app.password.algorithm`` vaut ``bcrypt`` (valeur par défaut) ou n'est pas défini, il ne doit pas non plus dépasser 72 octets en UTF-8.
   * - ``--cipher-key <key>``
     - La clé de chiffrement. Sans cette option, ``init`` génère une clé aléatoire de 32 lettres et chiffres. Une clé que vous indiquez doit compter 16, 24 ou 32 caractères ASCII imprimables sans espace (les longueurs de clé AES) et ne doit pas être la valeur livrée. Conservez la clé : les valeurs que |Fess| enregistre avec elle ne peuvent pas être lues avec une autre.
   * - ``--config <file>``
     - Le ``fess_config.properties`` à modifier. Par défaut, ``app/WEB-INF/classes/fess_config.properties`` dans le répertoire de |Fess| ; si l'installation n'a pas ce fichier, comme avec les packages RPM et DEB, ``/etc/fess/fess_config.properties``.
   * - ``--force``
     - Remplace une clé de chiffrement qui n'a plus la valeur livrée. Les valeurs que |Fess| a enregistrées avec l'ancienne clé ne pourront pas être lues tant que ``rekey`` ne les aura pas converties.

``init`` se termine avec le code ``1`` et ne modifie rien lorsqu'une valeur n'est pas acceptable (voir les options ci-dessus), lorsque le fichier indiqué par ``--config`` n'existe pas, lorsque la clé de chiffrement a déjà été modifiée et que ``--force`` n'est pas indiqué, ou lorsque ``app.cipher.algorithm`` vaut autre chose que ``aes`` dans le fichier (``init`` ne définit une clé que pour ``aes``). Une option inconnue, ou une option sans valeur, se termine avec le code ``2``.

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

Après un changement de ``app.cipher.key``, les valeurs enregistrées avec la clé précédente ne sont plus lisibles. ``rekey`` les chiffre à nouveau avec la clé désormais utilisée. Sont convertis :

- les mots de passe et les valeurs ``{cipher}`` des authentifications web et fichier, des configurations d'exploration et des configurations de magasin de données
- les valeurs ``{cipher}`` de ``system.properties``, comme le mot de passe de l'administrateur LDAP
- les favoris des utilisateurs connectés (le code utilisateur est produit avec la clé)

Les journaux de recherche, de clics et de discussion ne sont pas réécrits : les analyses comptent donc un même utilisateur deux fois de part et d'autre du changement de clé.

Procédez comme suit.

#. Sauvegardez les données du moteur de recherche et ``system.properties``.
#. Arrêtez |Fess|. Laissez le moteur de recherche en fonctionnement.
#. Définissez une nouvelle clé de 16, 24 ou 32 caractères ASCII comme ``app.cipher.key`` dans ``fess_config.properties`` ou dans la variable d'environnement ``FESS_CONFIG_APP_CIPHER_KEY``.
#. Exécutez ``bin/fess-setup rekey`` pour voir ce qui serait converti. Rien n'est écrit.
#. Exécutez ``bin/fess-setup rekey --apply`` pour convertir.
#. Démarrez |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``--apply``
     - Effectue la conversion. Sans elle, la commande se contente d'un compte rendu.
   * - ``--old-key <key>``
     - La clé avec laquelle les valeurs ont été enregistrées. Par défaut, la valeur fournie ``___change__me___``. Une clé donnée sur la ligne de commande est visible des autres utilisateurs de la machine.
   * - ``--config <file>``
     - Le fichier ``fess_config.properties`` à lire. Par défaut, celui de ``init``.
   * - ``--system-properties <file>``
     - Le fichier ``system.properties`` à convertir. Par défaut, celui de ``FESS_CONF_PATH`` si elle est définie, sinon celui de ``app/WEB-INF/conf`` pour le paquet ZIP et de ``/etc/fess`` pour les paquets RPM et DEB.
   * - ``--url <engine url>``
     - L'URL du moteur de recherche. À défaut, la variable d'environnement ``SEARCH_ENGINE_HTTP_URL`` puis ``search_engine.http.url`` sont utilisées.

La clé et les paramètres de connexion au moteur de recherche sont lus dans ``fess_config.properties`` et dans les variables d'environnement ``FESS_CONFIG_*`` du shell qui exécute la commande. ``/etc/sysconfig/fess``, ``/etc/default/fess`` et ``bin/fess.in.sh`` ne sont pas lus : exportez au préalable ce que vous y avez défini. ``system.properties`` est propre à chaque serveur : exécutez la commande sur chaque serveur qui y conserve un mot de passe. ``sudo`` peut supprimer les variables exportées : vérifiez les fichiers et l'URL qu'affiche la commande.

Avec Docker, ajoutez ``FESS_CONFIG_APP_CIPHER_KEY`` à l'environnement du service |Fess| et exécutez la commande dans un nouveau conteneur pendant que |Fess| est arrêté. Comme l'image, la commande lit ``fess_config.properties`` et ``system.properties`` dans ``/opt/fess`` lorsqu'ils s'y trouvent.

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

Le nouveau conteneur ne voit pas un ``system.properties`` qui n'est pas sur un volume, et la recréation du conteneur fait perdre ce fichier : saisissez ensuite à nouveau le mot de passe de l'administrateur LDAP.

Une valeur qu'aucune des deux clés ne lit est laissée telle quelle et listée, et la commande se termine avec le code ``1``. Une nouvelle exécution ne modifie pas les valeurs déjà converties. Si le moteur de recherche n'a aucun index de configuration de |Fess|, rien n'est modifié. Une sauvegarde ou un export de configuration réalisé avant le changement contient des valeurs chiffrées avec l'ancienne clé ; relancez la commande après l'avoir restauré.

Gestion des plugins
===================

Ces commandes agissent sur le répertoire des plugins ``app/WEB-INF/plugin`` de l'installation de
|Fess|. Redémarrez |Fess| après avoir installé, mis à niveau ou supprimé des plugins. Les plugins
peuvent aussi être gérés depuis la page Système > Plugin de l'écran d'administration ; consultez
:doc:`../admin/plugin-guide`.

``install plugin``, ``list plugins``, ``list installed``, ``upgrade plugins``, ``remove plugin`` et ``check`` acceptent ``--dest <dir>``. Il désigne le répertoire de plugins à utiliser à la place de ``app/WEB-INF/plugin`` : le répertoire qui contient lui-même les jars des plugins, et non son parent. Un chemin relatif est résolu à partir du répertoire courant, et non du répertoire de |Fess|. Pour ``install opensearch`` et ``install nodejs``, en revanche, ``--dest`` est le répertoire dans lequel l'archive est extraite.

``install plugin``, ``list plugins`` et ``upgrade plugins`` acceptent ``--repository <url>``. Cette
option prend la liste des versions, les jars et leurs sommes de contrôle dans ce seul dépôt Maven,
par exemple un miroir interne, au lieu des dépôts release et snapshot par défaut et de GitHub.

``--repository`` accepte aussi une URL qui commence par ``file:///``. Sur un serveur sans accès à
Internet, placez une copie du dépôt Maven sur le serveur et indiquez ce répertoire. Indiquez le
répertoire qui contient le répertoire de chaque plugin (``<name>/maven-metadata.xml``, etc.), c'est-à-dire
l'emplacement qui correspond à ``https://maven.codelibs.org/release/org/codelibs/fess/`` du dépôt par
défaut. Les versions sont résolues et les sommes de contrôle vérifiées de la même façon qu'avec un dépôt
HTTP.

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

Un schéma autre que ``http``, ``https`` et ``file``, ou une URL sans schéma, est refusé avec une erreur
d'une ligne.

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Installe un ou plusieurs plugins |Fess|, par exemple ``fess-script-groovy`` ou ``fess-ds-git``. Un
nom sans version installe la version la plus récente compilée pour ce |Fess|.
``<name>:<version>`` fige la version de ce plugin, et ``--version`` est la version de chaque nom qui
n'en indique pas. La version précédemment installée d'un plugin est supprimée une fois la nouvelle
installée.

Un jar provient de la release GitHub du plugin, ou du dépôt Maven lorsque la release ne contient pas
ce fichier, et est vérifié avec la somme de contrôle SHA-1 publiée par le dépôt Maven. Une version
de développement de |Fess| installe aussi les builds snapshot de sa propre ligne, et les privilégie.

Consultez :doc:`../admin/plugin-guide` pour des exemples.

Seuls les types de plugins que |Fess| charge peuvent être installés : les noms qui commencent par
``fess-ds-``, ``fess-ingest-``, ``fess-script-``, ``fess-webapp-``, ``fess-thumbnail-``,
``fess-crawler-``, ``fess-llm-``, ``fess-storage-`` ou ``fess-sso-``, c'est-à-dire ceux qu'affiche
``list plugins``. Tout autre nom (``fess-theme-*``, ou une bibliothèque comme ``fess`` ou
``fess-crawler``) est refusé avec une erreur d'une ligne et le code de sortie 2, avant tout
téléchargement. Si l'un de plusieurs noms est refusé, aucun n'est installé. Installez un thème avec ``install theme``.

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

Liste les plugins publiés pour ce |Fess| et signale ceux qui sont installés par
``(installed: <version>)``. Les plugins installés mais non publiés dans le dépôt, comme un jar
compilé localement, sont listés à part. Une version de développement de |Fess| consulte aussi le
dépôt snapshot.

Un plugin que le dépôt publie mais qui n'a pas de build pour cette ligne de |Fess| est signalé par ``(no build for <line>)``, par exemple ``(no build for 15.11)``. ``install plugin`` refuse un tel plugin. Rien n'est signalé lorsque les versions publiées d'un plugin ne peuvent pas être lues.

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

Liste les plugins installés et leurs versions, sans contacter le dépôt.

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

Réinstalle chaque plugin installé dans la version adaptée à ce |Fess|. Un plugin qui est déjà dans
cette version est laissé tel quel. Les plugins de ``app/WEB-INF/plugin`` sont compilés pour une
version précise de |Fess| : exécutez donc cette commande après une mise à niveau de |Fess|.

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

Supprime les jars installés des plugins indiqués. Un nom qui n'est pas installé est signalé, sans
modifier le code de sortie.

.. _fess-setup-offline:

Environnements sans accès à Internet
------------------------------------

``install plugin``, ``list plugins`` et ``upgrade plugins`` récupèrent les plugins depuis des dépôts
sur Internet. L'écran d'installation de la page Système > Plugin de l'écran d'administration obtient
lui aussi la liste des plugins installables depuis les dépôts (``plugin.repositories``) ; il ne peut
donc pas afficher cette liste dans un environnement sans accès à l'extérieur.

Dans un tel environnement, apportez les jars des plugins et installez-les ainsi :

1. Dans un environnement ayant accès à Internet, téléchargez le package ZIP de |Fess| et les jars des
   plugins nécessaires. Les jars sont disponibles à l'adresse
   ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar``.
   Choisissez la version correspondant à ce |Fess| (15.11.x pour |Fess| 15.11).
2. Dans l'environnement cible, décompressez le ZIP et placez les jars dans ``app/WEB-INF/plugin/``.
   Vous pouvez aussi les téléverser, une fois |Fess| démarré, depuis l'onglet « Local » de l'écran
   d'installation des plugins de l'écran d'administration (voir :doc:`../admin/plugin-guide`).
3. Démarrez |Fess|. Si vous avez placé les jars pendant que |Fess| était en cours d'exécution,
   redémarrez-le.

Au lieu d'apporter chaque jar, vous pouvez aussi copier la partie nécessaire du dépôt Maven (les
répertoires ``org/codelibs/fess/<name>/``) sur le serveur et installer avec ``install plugin`` et
``--repository file:///...``. Les sommes de contrôle sont vérifiées dans ce cas aussi.

Gestion des thèmes
==================

Ces commandes agissent sur le répertoire de thèmes ``app/themes`` de l'installation |Fess|.
Redémarrez |Fess| après avoir installé ou supprimé un thème, ou cliquez sur [Recharger] dans la
page Système > Thème. Les thèmes peuvent aussi être téléversés depuis cette page ; voir
:doc:`../admin/theme-guide`.

``install theme``, ``list themes`` et ``remove theme`` acceptent ``--dest <dir>`` de la même manière et désignent le répertoire de thèmes à utiliser à la place de ``app/themes``.

La version d'un thème indique la ligne |Fess| qu'il vise : ``15.11.0`` est un thème pour
|Fess| 15.11. Un nom sans version est donc résolu vers le thème construit pour ce |Fess|, comme
pour un plugin.

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Installe un ou plusieurs thèmes, par exemple ``docuforge`` ou ``voicebox``. Un nom sans
version installe la plus récente construite pour ce |Fess|. ``<name>:<version>`` fige la version
de ce thème, et ``--version`` s'applique à tous les noms qui n'en portent pas.

L'archive est vérifiée contre la somme SHA-1 publiée par le dépôt Maven, puis extraite dans
``app/themes/<name>``. Un thème déjà installé sous ce nom est conservé en sauvegarde pendant la
même durée qu'un thème remplacé depuis l'écran d'administration (7 jours par défaut,
``theme.upload.attic.retention.days``).

Le téléchargement, l'extraction et la vérification du manifeste ont tous lieu avant que quoi que
ce soit d'installé ne soit touché : un thème déjà présent survit à une installation qui échoue.
Une archive dont le ``theme.yml`` nomme un autre thème est refusée.

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

Liste les thèmes publiés pour ce |Fess| et marque ceux qui sont installés avec
``(installed: <version>)``. Les thèmes installés que le dépôt ne liste pas apparaissent à part.

Cette liste provient de l'index de répertoire du dépôt, qui est généré périodiquement. Lorsqu'il
ne peut pas être lu, la commande indique l'URL essayée et liste tout de même les thèmes installés :
un thème s'installe en le nommant, que l'index le référence ou non.

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

Supprime de ``app/themes`` les thèmes indiqués, en conservant chacun en sauvegarde pendant la
durée de rétention. Un nom qui n'est pas installé est signalé et ne change pas le code de sortie.

Si un thème supprimé était le thème par défaut, |Fess| revient au thème ``bootstrap`` fourni
jusqu'à ce qu'un autre soit choisi.

Vérification d'une installation
=================================

list
----

::

    $ bin/fess-setup list

Affiche les composants que ``install`` télécharge, ``opensearch`` et ``nodejs``, avec la version de
chacun.

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

Établit un diagnostic de l'installation, une ligne par vérification, chacune marquée ``OK``,
``WARN`` ou ``FAIL`` :

- Le moteur de recherche : s'il est joignable, sa version (un avertissement lorsque les nœuds
  indiquent des versions différentes), si les quatre plugins requis par |Fess| y sont installés, et
  si ``configsync`` répond.
- |Fess| : si le répertoire des plugins existe et est accessible en écriture, chaque plugin installé
  (un échec pour un plugin compilé pour une autre version de |Fess| et pour un plugin installé en
  deux versions), et si Node.js est installé dans ``nodejs/`` du répertoire de |Fess|.

La version donne aussi lieu à un avertissement lorsque le moteur est dans une autre version que celle dont
``install opensearch-plugins`` installe les plugins sans ``--version``. Pour installer les plugins dans un tel
moteur, passez ``--version <version du moteur>`` à cette commande.

Lorsque ``search_engine.type`` vaut ``vanilla`` ou ``aws``, la
commande vérifie la présence des plugins ``analysis-kuromoji``, ``analysis-nori``,
``analysis-smartcn`` et k-NN au lieu des quatre plugins et de ``configsync``, et ne compare pas la
version du moteur à celle des plugins. Elle lit le type dans la variable d'environnement ``SEARCH_ENGINE_TYPE`` pour
l'image Docker, puis dans ``FESS_CONFIG_SEARCH_ENGINE_TYPE``, puis dans
``fess_config.properties``. Elle ne voit pas une option ``-Dfess.config.search_engine.type``
ajoutée à ``FESS_JAVA_OPTS`` : définissez donc le type dans ``fess_config.properties`` si vous
utilisez ``check`` (voir :doc:`../config/search-engine-type`).
Avec ``aws``, un plugin manquant donne un avertissement et non un échec. Lorsque
``fess_config.properties`` ne peut pas être lu, la commande avertit et vérifie comme pour
``default``.

L'URL du moteur est ``--url``, sinon la variable d'environnement ``SEARCH_ENGINE_HTTP_URL``, sinon
``search_engine.http.url`` dans ``fess_config.properties`` (``http://localhost:9200`` par défaut).
La commande se connecte avec ``search_engine.username`` et ``search_engine.password`` et fait
confiance aux certificats de ``search_engine.http.ssl.certificate_authorities`` ; comme pour
``rekey``, les variables d'environnement ``FESS_CONFIG_*`` fonctionnent aussi. ``bin/fess-setup`` ne lit pas ``bin/fess.in.sh`` : indiquez donc
``--url`` lorsqu'OpenSearch se trouve ailleurs. L'absence de Node.js est seulement signalée, sauf si
``--playwright`` est indiqué, auquel cas elle constitue un échec.
Un |Fess| démarré par ``bin/fess`` préfère le ``SEARCH_ENGINE_HTTP_URL`` de ``bin/fess.in.sh`` à
``search_engine.http.url`` : vérifiez donc l'URL de la ligne ``Engine``.

La commande se termine avec le code ``0`` lorsqu'aucune vérification n'a échoué, même si certaines
ont produit des avertissements, et avec le code ``1`` sinon.
