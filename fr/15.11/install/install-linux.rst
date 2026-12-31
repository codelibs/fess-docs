================================================
Installation sur Linux (Procédure détaillée)
================================================

Cette page décrit la procédure d'installation de |Fess| sur un environnement Linux.
Elle prend en charge les formats de packages ZIP, RPM et DEB.

.. note::

   |Fess| n'intègre pas de moteur de recherche. Un serveur OpenSearch est nécessaire ;
   les étapes ci-dessous le mettent en place.

Prérequis
=========

- La configuration requise décrite dans :doc:`prerequisites` doit être satisfaite
- Java 21 doit être installé
- OpenSearch 3.10.1 doit être disponible (ou nouvelle installation)

Choix de la méthode d'installation
===================================

Pour les environnements Linux, vous pouvez choisir parmi les méthodes d'installation suivantes :

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Méthode
     - Environnement recommandé
     - Caractéristiques
   * - ZIP
     - Environnements qui exécutent |Fess| depuis un répertoire de votre choix, sans gestionnaire de paquets
     - Peut être déployé dans un répertoire arbitraire (aucune unité systemd incluse)
   * - RPM
     - Systèmes RHEL, CentOS, Fedora
     - Gestion des services possible avec systemd
   * - DEB
     - Systèmes Debian, Ubuntu
     - Gestion des services possible avec systemd

Configuration système pour l'exécution d'OpenSearch
=====================================================

Pour qu'OpenSearch fonctionne de manière stable sous Linux, configurez les paramètres du noyau et les limites de ressources suivants.
Ces réglages sont principalement nécessaires pour la version TAR.GZ (lorsque OpenSearch est installé manuellement).
Avec les versions RPM / DEB, les packages OpenSearch et |Fess| configurent notamment le nombre de descripteurs de fichiers via systemd, mais comme ``vm.max_map_count`` est un paramètre du noyau côté hôte, vérifiez-le quelle que soit la méthode utilisée.

Nombre maximal de mappages de mémoire virtuelle
------------------------------------------------

OpenSearch utilise un grand nombre de mappages mémoire ; définissez donc ``vm.max_map_count`` à ``262144`` ou plus.

Pour une configuration temporaire :

::

    $ sudo sysctl -w vm.max_map_count=262144

Pour une configuration permanente :

::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

Nombre de descripteurs de fichiers
------------------------------------

Lorsque vous exécutez OpenSearch manuellement (version TAR.GZ), définissez la limite du nombre de descripteurs de fichiers de l'utilisateur exécutant OpenSearch à ``65535`` ou plus.

Ajoutez ce qui suit dans ``/etc/security/limits.conf`` (remplacez ``opensearch`` par le nom de l'utilisateur exécutant OpenSearch) :

::

    opensearch  -  nofile  65535

.. note::

   Avec les versions RPM / DEB, cette configuration n'est pas nécessaire, car la limite du nombre de descripteurs de fichiers est définie dans la définition du service systemd.

Installation avec la version ZIP
=====================================

Étape 1 : Installation d'OpenSearch
--------------------------------------

.. important::

   Installez et exécutez OpenSearch avec un utilisateur ordinaire, et non en tant que ``root`` :
   OpenSearch refuse de démarrer en tant que ``root``. Exécutez également ``bin/fess-setup``
   ci-dessous avec cet utilisateur, afin que les fichiers qu'il extrait lui appartiennent.
   Consultez :doc:`run` si un démarrage en tant que ``root`` a déjà été refusé.

.. tip::

   ``bin/fess-setup``, fourni avec |Fess|, exécute les étapes 1 à 3 ci-dessous en une seule
   commande : il télécharge et extrait OpenSearch dans ``opensearch/`` du répertoire de |Fess|,
   installe les plugins requis, puis ajoute ``configsync.config_path`` et
   ``plugins.security.disabled: true`` à son ``config/opensearch.yml``. Décompressez d'abord le
   ZIP de |Fess|, comme décrit à l'étape 2.

   ::

       $ cd /path/to/fess-15.11.0
       $ bin/fess-setup install opensearch

   ``bin/fess.in.sh`` trouve un OpenSearch installé de cette façon et définit
   ``FESS_DICTIONARY_PATH`` par lui-même : « Configuration de |Fess| » à l'étape 2 ne nécessite donc
   aucune modification tant qu'OpenSearch s'exécute sur le même hôte. La commande affiche les
   paramètres ajoutés et indique si ``bin/fess.in.sh`` trouve l'installation. Lisez
   l'avertissement de l'étape 3 avant qu'OpenSearch n'écoute sur une autre adresse que
   ``localhost``.

   Suivez les étapes ci-dessous pour les dérouler une à une, ou lorsque vous utilisez un
   OpenSearch existant. Pour n'installer que les plugins dans un OpenSearch existant, utilisez
   ``bin/fess-setup install opensearch-plugins --opensearch-home /path/to/opensearch``.
   Consultez :doc:`fess-setup` pour toutes les commandes.

.. note::

   OpenSearch ne publie pas de version macOS : sous macOS, ``bin/fess-setup install opensearch``
   se termine donc par une erreur. Installez OpenSearch avec Homebrew et ajoutez les plugins avec
   ``bin/fess-setup install opensearch-plugins``, ou utilisez plutôt :doc:`install-docker` :

   ::

       $ brew install opensearch
       $ bin/fess-setup install opensearch-plugins --opensearch-home $(brew --prefix opensearch)

   Configurez ensuite cet OpenSearch comme à l'étape 3, et définissez ``FESS_DICTIONARY_PATH``
   comme décrit dans « Configuration de |Fess| » à l'étape 2.

1. Téléchargement d'OpenSearch

   Téléchargez la version TAR.GZ depuis `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.tar.gz
       $ tar -xzf opensearch-3.10.1-linux-x64.tar.gz
       $ cd opensearch-3.10.1

   Sur une machine arm64 (aarch64), remplacez ``linux-x64`` par ``linux-arm64`` dans les noms de fichier ci-dessus (par exemple, ``opensearch-3.10.1-linux-arm64.tar.gz``).

   .. note::

      Cet exemple utilise OpenSearch 3.10.1.
      |Fess| 15.11 est compatible avec OpenSearch 3.10.1.

2. Installation des plugins OpenSearch

   Installez les plugins requis par |Fess|.

   ::

       $ cd /path/to/opensearch-3.10.1
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Lorsqu'aucun terminal n'est attaché (par exemple dans un script, une construction de conteneur ou un outil d'automatisation), personne ne peut répondre à la confirmation ``Continue with installation?`` que ``opensearch-plugin install`` demande pour un plugin qui réclame des permissions supplémentaires, et un tel plugin n'est pas installé : avec une entrée depuis ``/dev/null`` (ou ``sudo`` sans terminal), la commande se termine avec le code ``1`` au bout de quelques secondes avec ``IllegalStateException: unable to read from standard input``, et avec une entrée qui reste ouverte mais ne répond jamais, elle attend et ne se termine pas. Ajoutez ``--batch`` (``-b``) à la commande pour ignorer la confirmation.

   .. important::

      Les versions des plugins doivent correspondre à la version d'OpenSearch.
      Dans l'exemple ci-dessus, toutes sont spécifiées en 3.10.1.

      Les quatre plugins de |Fess| sont publiés sur maven.codelibs.org ; ils s'installent donc par
      leur URL. La forme ``groupId:artifactId:version`` de ``opensearch-plugin install`` ne cherche
      que dans Maven Central.

3. Configuration d'OpenSearch

   Ajoutez les paramètres suivants dans ``config/opensearch.yml``.

   ::

       # Chemin pour la synchronisation de configuration (spécifier en chemin absolu)
       configsync.config_path: /path/to/opensearch-3.10.1/config/dictionary/

       # Désactivation du plugin de sécurité (environnement de développement uniquement)
       plugins.security.disabled: true

   .. important::

      Indiquez pour ``configsync.config_path`` un répertoire situé sous le répertoire de configuration d'OpenSearch (``/path/to/opensearch-3.10.1/config/`` dans cet exemple).
      À partir d'OpenSearch 3.8.0, la création d'un index est refusée si les fichiers de dictionnaire se trouvent en dehors du répertoire de configuration.
      Si vous indiquez un emplacement situé en dehors du répertoire de configuration, comme ``/path/to/opensearch-3.10.1/data/config/``, |Fess| ne peut pas créer ses index et ne démarre pas.

   .. warning::

      **Remarque importante concernant la sécurité**

      ``plugins.security.disabled: true`` ne doit être utilisé que dans les environnements de développement ou de test.
      Pour les environnements de production, activez le plugin de sécurité d'OpenSearch et configurez une authentification et une autorisation appropriées.
      Si vous activez le plugin de sécurité avec OpenSearch 2.12 ou une version ultérieure, vous devez définir un mot de passe administrateur (variable d'environnement ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``) lors du premier démarrage.
      Pour plus de détails, consultez :doc:`security`.

   .. tip::

      Vous pouvez ajuster d'autres paramètres tels que le nom du cluster et la configuration réseau en fonction de votre environnement.
      Exemple de configuration :

      ::

          cluster.name: fess-cluster
          node.name: fess-node-1
          network.host: 0.0.0.0
          discovery.type: single-node

   .. tip::

      La taille du tas (heap) d'OpenSearch se configure via ``-Xms`` / ``-Xmx`` dans ``config/jvm.options``.
      Il est recommandé d'utiliser une valeur inférieure ou égale à la moitié de la mémoire physique disponible, et inférieure à 32 Go, en indiquant la même valeur pour ``-Xms`` et ``-Xmx``.

Étape 2 : Installation de |Fess|
-----------------------------------

1. Téléchargement et décompression de |Fess|

   Téléchargez la version ZIP depuis le `site de téléchargement <https://fess.codelibs.org/fr/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip
       $ cd fess-15.11.0

   .. note::

      Choisissez un répertoire dont le chemin ne contient pas d'espaces (sous macOS également). ``bin/fess`` démarre même si le chemin contient un espace, mais les valeurs que vous passez en argument à ``bin/fess`` (avec ``-p`` ou ``-D``, par exemple) ou que vous ajoutez vous-même à ``FESS_JAVA_OPTS`` sont toujours découpées aux espaces.

2. Configuration de |Fess|

   Les informations de connexion à OpenSearch se trouvent dans ``bin/fess.in.sh``. Avec un OpenSearch que ``bin/fess-setup install opensearch`` a installé dans ``opensearch/`` du répertoire de |Fess| et qui s'exécute sur le même hôte, ce fichier ne nécessite aucune modification : ``SEARCH_ENGINE_HTTP_URL`` vaut ``http://localhost:9200`` par défaut, et ``FESS_DICTIONARY_PATH`` est défini sur ``dictionary/``. OpenSearch résout ce chemin relatif par rapport à son propre répertoire de configuration : il désigne donc le répertoire ``config/dictionary`` de cet OpenSearch. |Fess| écrit cette valeur dans les paramètres d'Analyzer de chaque index qu'il crée ; un chemin relatif permet donc à l'index de continuer à fonctionner lorsque le répertoire d'OpenSearch est déplacé, par exemple lors d'une mise à niveau vers un répertoire voisin. Un chemin absolu peut toujours être défini, comme décrit ci-dessous.

   .. note::

      Un index créé avec un ``FESS_DICTIONARY_PATH`` absolu, par exemple par |Fess| 15.9.0, conserve ce chemin absolu. Seuls les index créés ensuite reçoivent le chemin relatif.

   Modifiez ``bin/fess.in.sh`` dans l'un des cas suivants :

   - OpenSearch a été installé d'une autre manière, par exemple avec les étapes 1 à 3 ci-dessus ou avec Homebrew, ou avec ``--dest`` en dehors du répertoire de |Fess|.
   - ``opensearch/`` dans le répertoire de |Fess| contient plus d'un OpenSearch installé par ``bin/fess-setup``, par exemple deux versions. ``bin/fess.in.sh`` ne peut pas déterminer lequel est utilisé : il affiche donc un avertissement et laisse ``FESS_DICTIONARY_PATH`` non défini.
   - OpenSearch s'exécute sur un autre hôte ou un autre port.

   ::

       $ vi bin/fess.in.sh

   Près du début du fichier, supprimez le ``#`` en début de la ligne ``FESS_DICTIONARY_PATH`` et indiquez le chemin, puis modifiez si nécessaire l'URL de la ligne ``SEARCH_ENGINE_HTTP_URL``.

   Avant modification (état par défaut, lignes de commentaire omises) :

   ::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       #FESS_DICTIONARY_PATH=/var/lib/opensearch/config/

   Après modification :

   ::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       FESS_DICTIONARY_PATH=/path/to/opensearch-3.10.1/config/dictionary/

   .. note::

      - Définissez pour ``FESS_DICTIONARY_PATH`` le même chemin que celui indiqué dans ``configsync.config_path`` du fichier ``opensearch.yml`` d'OpenSearch. Sans ce paramètre, |Fess| ne peut pas créer ses index et ne démarre pas.
      - Si ``configsync.config_path`` est le répertoire ``config/dictionary`` de cet OpenSearch, comme l'écrit ``bin/fess-setup``, vous pouvez définir ``FESS_DICTIONARY_PATH=dictionary/`` à la place du chemin absolu.
      - Si OpenSearch s'exécute sur un autre hôte, remplacez l'URL de la ligne ``SEARCH_ENGINE_HTTP_URL`` par celle de cet hôte. Exemple : ``SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://192.168.1.100:9200}``. ``FESS_DICTIONARY_PATH`` est alors le ``configsync.config_path`` de ce serveur.
      - Au lieu de modifier le fichier, les deux variables peuvent être exportées dans l'environnement à partir duquel |Fess| est démarré. Un ``SEARCH_ENGINE_HTTP_URL`` exporté est prioritaire sur l'URL du fichier, et un ``FESS_DICTIONARY_PATH`` exporté est utilisé tant que sa ligne dans le fichier reste commentée.
      - N'ajoutez pas une nouvelle ligne ``SEARCH_ENGINE_HTTP_URL=...`` ; modifiez plutôt la ligne existante.

   .. tip::

      Pour modifier la taille du tas (heap) de |Fess|, modifiez ``FESS_MIN_MEM`` (par défaut : ``256m``) et ``FESS_MAX_MEM`` (par défaut : ``2g``) dans ``bin/fess.in.sh``, ou définissez la variable d'environnement ``FESS_HEAP_SIZE``.

3. Vérification de l'installation

   Vérifiez que le fichier de configuration a été correctement modifié :

   ::

       $ grep "SEARCH_ENGINE_HTTP_URL" bin/fess.in.sh
       $ grep "FESS_DICTIONARY_PATH" bin/fess.in.sh

   Une fois OpenSearch démarré, ``bin/fess-setup check`` indique s'il est joignable, s'il dispose des plugins requis par |Fess| et si ``configsync`` répond. La commande se termine avec le code ``0`` lorsqu'aucune vérification n'a échoué. Indiquez ``--url`` lorsqu'OpenSearch ne se trouve pas à ``http://localhost:9200``.

Étape 3 : Démarrage
----------------------

Pour la procédure de démarrage, consultez :doc:`run`.

Installation avec la version RPM
===================================

La version RPM est utilisée sur les distributions Linux basées sur RPM telles que Red Hat Enterprise Linux, CentOS, Fedora, etc.

Étape 1 : Installation d'OpenSearch
--------------------------------------

1. Téléchargement et installation du RPM OpenSearch

   Téléchargez et installez le package RPM depuis `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.rpm
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> rpm -ivh opensearch-3.10.1-linux-x64.rpm

   Sur une machine arm64 (aarch64), remplacez ``linux-x64`` par ``linux-arm64`` dans les noms de fichier ci-dessus (par exemple, ``opensearch-3.10.1-linux-arm64.rpm``).

   .. note::

      À partir d'OpenSearch 2.12, l'installation du package crée aussi la configuration de sécurité de démonstration, qui exige un mot de passe administrateur pour OpenSearch (distinct du compte ``admin`` de |Fess|). Indiquez-le dans la variable d'environnement ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` comme ci-dessus. Sans elle, la configuration effectuée par le package échoue : rpm affiche ``%post scriptlet failed``, mais se termine quand même avec le code 0 et laisse le package installé. Dans ce cas, supprimez le package avec ``sudo rpm -e opensearch`` et réinstallez-le avec la variable.

      Remplacez ``<password>`` par un mot de passe fort : de 8 à 100 caractères, avec au moins une majuscule, une minuscule, un chiffre et un caractère spécial, et évalué ``strong`` ou mieux par le contrôle de robustesse ``zxcvbn`` d'OpenSearch. Si le mot de passe contient des caractères interprétés par le shell, placez-le entre apostrophes simples. Il en va de même si vous installez depuis un dépôt.

      Cela n'est nécessaire que pour installer le package. ``plugins.security.disabled: true`` au point 3 ci-dessous continue de désactiver le plugin de sécurité pour le développement. Pour la configuration de la sécurité en environnement de production, consultez :doc:`security`.

   Vous pouvez également ajouter un dépôt pour l'installation.
   Pour plus de détails, consultez `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/rpm/>`__.

2. Installation des plugins OpenSearch

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Lorsqu'aucun terminal n'est attaché (par exemple dans un script, une construction de conteneur ou un outil d'automatisation), personne ne peut répondre à la confirmation ``Continue with installation?`` que ``opensearch-plugin install`` demande pour un plugin qui réclame des permissions supplémentaires, et un tel plugin n'est pas installé : avec une entrée depuis ``/dev/null`` (ou ``sudo`` sans terminal), la commande se termine avec le code ``1`` au bout de quelques secondes avec ``IllegalStateException: unable to read from standard input``, et avec une entrée qui reste ouverte mais ne répond jamais, elle attend et ne se termine pas. Ajoutez ``--batch`` (``-b``) à la commande pour ignorer la confirmation.

3. Configuration d'OpenSearch

   Ajoutez les paramètres suivants dans ``/etc/opensearch/opensearch.yml``.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Paramètres à ajouter :

   ::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Créez le répertoire des fichiers de dictionnaire :

   ::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Indiquez pour ``configsync.config_path`` un répertoire situé sous le répertoire de configuration d'OpenSearch ``/etc/opensearch/``.
      À partir d'OpenSearch 3.8.0, la création d'un index est refusée si les fichiers de dictionnaire se trouvent en dehors du répertoire de configuration.
      Si vous indiquez un emplacement situé en dehors du répertoire de configuration, comme ``/var/lib/opensearch/data/config/``, |Fess| ne peut pas créer ses index et ne démarre pas.

   .. warning::

      N'utilisez pas ``plugins.security.disabled: true`` en environnement de production.
      Consultez :doc:`security` pour configurer une sécurité appropriée.

Étape 2 : Installation de |Fess|
-----------------------------------

1. Installation du RPM |Fess|

   Téléchargez et installez le package RPM depuis le `site de téléchargement <https://fess.codelibs.org/fr/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.rpm
       $ sudo rpm -ivh fess-15.11.0.rpm

2. Configuration de |Fess|

   Pour la version RPM, modifiez le fichier de configuration des variables d'environnement ``/etc/sysconfig/fess``.
   Ce fichier est conservé lors des mises à niveau du package (ne modifiez pas directement ``/usr/share/fess/bin/fess.in.sh``, car il est écrasé lors des mises à niveau).

   ::

       $ sudo vi /etc/sysconfig/fess

   Configurez les informations de connexion à OpenSearch. La valeur par défaut de ``FESS_DICTIONARY_PATH``, ``/var/lib/opensearch/config/``, diffère de ``configsync.config_path`` défini à l'étape 3 : modifiez-la comme suit. Modifiez ``SEARCH_ENGINE_HTTP_URL`` si nécessaire :

   ::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Indiquez pour ``FESS_DICTIONARY_PATH`` le même chemin que celui défini dans ``configsync.config_path`` du fichier ``opensearch.yml``.

3. Enregistrement et activation du service

   Activez les services à l'aide de systemd (systemd est standard à partir de RHEL 8 et CentOS 8) :

   ::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      Le service |Fess| dépend du service OpenSearch ; OpenSearch doit donc être démarré en premier.

   .. note::

      Dans les environnements traditionnels n'utilisant pas systemd, vous pouvez enregistrer |Fess| avec ``chkconfig`` :

      ::

          $ sudo /sbin/chkconfig --add fess

Étape 3 : Démarrage
----------------------

Pour la procédure de démarrage, consultez :doc:`run`.

Installation avec la version DEB
===================================

La version DEB est utilisée sur les distributions Linux basées sur DEB telles que Debian, Ubuntu, etc.

Étape 1 : Installation d'OpenSearch
--------------------------------------

1. Téléchargement et installation du DEB OpenSearch

   Téléchargez et installez le package DEB depuis `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.deb
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> dpkg -i opensearch-3.10.1-linux-x64.deb

   Sur une machine arm64 (aarch64), remplacez ``linux-x64`` par ``linux-arm64`` dans les noms de fichier ci-dessus (par exemple, ``opensearch-3.10.1-linux-arm64.deb``).

   .. note::

      À partir d'OpenSearch 2.12, l'installation du package crée aussi la configuration de sécurité de démonstration, qui exige un mot de passe administrateur pour OpenSearch (distinct du compte ``admin`` de |Fess|). Indiquez-le dans la variable d'environnement ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` comme ci-dessus. Sans elle, l'installation échoue (dpkg affiche ``error processing package opensearch``).

      Remplacez ``<password>`` par un mot de passe fort : de 8 à 100 caractères, avec au moins une majuscule, une minuscule, un chiffre et un caractère spécial, et évalué ``strong`` ou mieux par le contrôle de robustesse ``zxcvbn`` d'OpenSearch. Si le mot de passe contient des caractères interprétés par le shell, placez-le entre apostrophes simples. Il en va de même si vous installez depuis un dépôt.

      Cela n'est nécessaire que pour installer le package. ``plugins.security.disabled: true`` au point 3 ci-dessous continue de désactiver le plugin de sécurité pour le développement. Pour la configuration de la sécurité en environnement de production, consultez :doc:`security`.

   Vous pouvez également ajouter un dépôt pour l'installation.
   Pour plus de détails, consultez `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/>`__.

2. Installation des plugins OpenSearch

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Lorsqu'aucun terminal n'est attaché (par exemple dans un script, une construction de conteneur ou un outil d'automatisation), personne ne peut répondre à la confirmation ``Continue with installation?`` que ``opensearch-plugin install`` demande pour un plugin qui réclame des permissions supplémentaires, et un tel plugin n'est pas installé : avec une entrée depuis ``/dev/null`` (ou ``sudo`` sans terminal), la commande se termine avec le code ``1`` au bout de quelques secondes avec ``IllegalStateException: unable to read from standard input``, et avec une entrée qui reste ouverte mais ne répond jamais, elle attend et ne se termine pas. Ajoutez ``--batch`` (``-b``) à la commande pour ignorer la confirmation.

3. Configuration d'OpenSearch

   Ajoutez les paramètres suivants dans ``/etc/opensearch/opensearch.yml``.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Paramètres à ajouter :

   ::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Créez le répertoire des fichiers de dictionnaire :

   ::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Indiquez pour ``configsync.config_path`` un répertoire situé sous le répertoire de configuration d'OpenSearch ``/etc/opensearch/``.
      À partir d'OpenSearch 3.8.0, la création d'un index est refusée si les fichiers de dictionnaire se trouvent en dehors du répertoire de configuration.
      Si vous indiquez un emplacement situé en dehors du répertoire de configuration, comme ``/var/lib/opensearch/data/config/``, |Fess| ne peut pas créer ses index et ne démarre pas.

   .. warning::

      N'utilisez pas ``plugins.security.disabled: true`` en environnement de production.
      Consultez :doc:`security` pour configurer une sécurité appropriée.

Étape 2 : Installation de |Fess|
-----------------------------------

1. Installation du DEB |Fess|

   Téléchargez et installez le package DEB depuis le `site de téléchargement <https://fess.codelibs.org/fr/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.deb
       $ sudo dpkg -i fess-15.11.0.deb

2. Configuration de |Fess|

   Pour la version DEB, modifiez le fichier de configuration des variables d'environnement ``/etc/default/fess``.
   Ce fichier est conservé lors des mises à niveau du package (ne modifiez pas directement ``/usr/share/fess/bin/fess.in.sh``, car il est écrasé lors des mises à niveau).

   ::

       $ sudo vi /etc/default/fess

   Configurez les informations de connexion à OpenSearch. La valeur par défaut de ``FESS_DICTIONARY_PATH``, ``/var/lib/opensearch/config/``, diffère de ``configsync.config_path`` défini à l'étape 3 : modifiez-la comme suit. Modifiez ``SEARCH_ENGINE_HTTP_URL`` si nécessaire :

   ::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Indiquez pour ``FESS_DICTIONARY_PATH`` le même chemin que celui défini dans ``configsync.config_path`` du fichier ``opensearch.yml``.

3. Enregistrement et activation du service

   Activez le service à l'aide de systemd :

   ::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      Le service |Fess| dépend du service OpenSearch ; OpenSearch doit donc être démarré en premier.

Étape 3 : Démarrage
----------------------

Pour la procédure de démarrage, consultez :doc:`run`.

Vérification après l'installation
====================================

Une fois l'installation terminée, veuillez vérifier les éléments suivants :

1. **Vérification des fichiers de configuration**

   - Fichier de configuration d'OpenSearch (opensearch.yml)
   - Fichier de configuration de |Fess|

     - Version ZIP : ``bin/fess.in.sh``
     - Version RPM : ``/etc/sysconfig/fess``
     - Version DEB : ``/etc/default/fess``

2. **Permissions des répertoires**

   Vérifiez que le répertoire spécifié dans la configuration (``configsync.config_path`` / ``FESS_DICTIONARY_PATH``) existe et dispose des permissions appropriées.

   Pour la version ZIP :

   ::

       $ ls -ld /path/to/opensearch-3.10.1/config/dictionary/

   Pour les versions RPM/DEB :

   ::

       $ sudo ls -ld /etc/opensearch/dictionary/

3. **Vérification des paramètres du noyau**

   ::

       $ sysctl vm.max_map_count

   Vérifiez que la valeur est ``262144`` ou plus.

4. **Vérification de la version de Java**

   ::

       $ java -version

   Vérifiez que Java 21 est installé.

Étapes suivantes
================

Une fois l'installation terminée, consultez les documents suivants :

- :doc:`run` - Démarrage de |Fess| et configuration initiale
- :doc:`security` - Configuration de la sécurité pour les environnements de production
- :doc:`troubleshooting` - Dépannage

Questions fréquemment posées
=============================

Q : D'autres versions d'OpenSearch fonctionnent-elles ?
------------------------------------------------------------------

R : |Fess| dépend d'une version spécifique d'OpenSearch.
Pour garantir la compatibilité des plugins, il est fortement recommandé d'utiliser la version recommandée (3.10.1).
Si vous utilisez une autre version, vous devrez également ajuster les versions des plugins de manière appropriée.

Q : Peut-on partager le même OpenSearch avec plusieurs instances |Fess| ?
--------------------------------------------------------------------------

R : C'est possible, mais ce n'est pas recommandé. Nous recommandons de prévoir un cluster OpenSearch dédié pour chaque instance |Fess|.
Si vous partagez OpenSearch avec plusieurs instances |Fess|, faites attention aux collisions de noms d'index.

Q : Comment configurer OpenSearch en cluster ?
-----------------------------------------------

R : Consultez la documentation officielle d'OpenSearch `Cluster formation <https://opensearch.org/docs/latest/tuning-your-cluster/cluster/>`__.
Pour une configuration en cluster, vous devez supprimer le paramètre ``discovery.type: single-node`` et ajouter une configuration de cluster appropriée.
