==========================================
Démarrage, arrêt et configuration initiale
==========================================

Cette page décrit les procédures de démarrage, d'arrêt et de configuration initiale du serveur |Fess|.

.. important::

   Avant de démarrer |Fess|, veuillez obligatoirement démarrer OpenSearch.
   Si OpenSearch n'est pas démarré, |Fess| ne fonctionnera pas correctement.

.. tip::

   Avant le premier démarrage, exécutez ``bin/fess-setup init`` pour définir dans ``fess_config.properties`` le mot de passe initial de l'utilisateur ``admin`` et la clé de chiffrement (``app.cipher.key``). Tant que la clé de chiffrement reste celle fournie avec |Fess|, il écrit un avertissement dans ``fess.log`` au démarrage. Voir :doc:`fess-setup` et :doc:`security`.

Méthodes de démarrage
=====================

Les procédures de démarrage diffèrent selon la méthode d'installation.

Version ZIP
--------------

Démarrage d'OpenSearch
~~~~~~~~~~~~~~~~~~~~~~

::

    $ cd /path/to/opensearch-3.10.1
    $ ./bin/opensearch

Pour un démarrage en arrière-plan :

::

    $ ./bin/opensearch -d

.. note::

   ``bin/fess-setup install opensearch`` place OpenSearch dans ``opensearch/opensearch-3.10.1`` du
   répertoire de |Fess|.

.. important::

   Démarrez OpenSearch avec un utilisateur ordinaire. Il refuse de s'exécuter en tant que ``root``
   et se termine avec ``can not run opensearch as root``. Ce démarrage refusé laisse néanmoins des
   fichiers tels que ``config/opensearch.keystore`` appartenant à ``root``, et le démarrage suivant
   avec un utilisateur ordinaire échoue alors avec ``AccessDeniedException``. Rendez le répertoire
   d'OpenSearch à cet utilisateur avant de le démarrer à nouveau, par exemple :

   ::

       $ sudo chown -R <user> /path/to/opensearch-3.10.1

Démarrage de |Fess|
~~~~~~~~~~~~~~~~~~~

::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess

Pour un démarrage en arrière-plan :

::

    $ ./bin/fess -d

.. note::

   Le démarrage peut prendre quelques minutes.
   Vous pouvez vérifier l'état du démarrage dans les fichiers journaux du répertoire ``logs/`` : ``fess.log``
   contient les messages de |Fess| lui-même et ``server_0.log`` ceux du Tomcat intégré (y compris le
   message de fin de démarrage).

.. important::

   La version ZIP écrit dans le répertoire d'extraction (``logs/`` et ``temp/``, mais aussi ``app/WEB-INF/conf/system.properties``, etc.). Extrayez-la dans un emplacement appartenant à l'utilisateur qui exécute |Fess|. L'extraction dans un emplacement en lecture seule ou appartenant à un autre utilisateur n'est pas prise en charge. Même si vous déplacez les journaux et les fichiers temporaires avec ``FESS_LOG_PATH`` et ``FESS_TEMP_PATH``, ``system.properties`` est écrit dans le répertoire d'extraction ; |Fess| échoue donc au démarrage. Le chemin non accessible en écriture est indiqué dans le message d'erreur au démarrage.

Version ZIP (Windows)
---------------------

Démarrage d'OpenSearch
~~~~~~~~~~~~~~~~~~~~~~

1. Ouvrez le répertoire d'installation d'OpenSearch
2. Double-cliquez sur ``opensearch.bat`` dans le dossier ``bin``

Ou depuis l'invite de commandes :

::

    C:\> cd C:\opensearch-3.10.1
    C:\opensearch-3.10.1> bin\opensearch.bat

Démarrage de |Fess|
~~~~~~~~~~~~~~~~~~~

1. Ouvrez le répertoire d'installation de |Fess|
2. Double-cliquez sur ``fess.bat`` dans le dossier ``bin``

Ou depuis l'invite de commandes :

::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

Pour qu'il reste en fonctionnement, enregistrez-le en tant que service Windows avec ``bin\service.bat`` (voir :doc:`install-windows`).

Version RPM/DEB (chkconfig)
---------------------------

Démarrage d'OpenSearch :

::

    $ sudo service opensearch start

Démarrage de |Fess| :

::

    $ sudo service fess start

Vérification de l'état de démarrage :

::

    $ sudo service fess status

Version RPM/DEB (systemd)
-------------------------

Démarrage d'OpenSearch :

::

    $ sudo systemctl start opensearch.service

Démarrage de |Fess| :

::

    $ sudo systemctl start fess.service

Vérification de l'état de démarrage :

::

    $ sudo systemctl status fess.service

Activation du démarrage automatique du service :

::

    $ sudo systemctl enable opensearch.service
    $ sudo systemctl enable fess.service

Version Docker
--------------

.. note::

   ``compose.yaml`` et ``compose-opensearch3.yaml`` ne sont pas inclus dans |Fess| lui-même. Ils sont fournis par le projet docker-fess (https://github.com/codelibs/docker-fess) ; récupérez le dépôt et exécutez les commandes suivantes dans le répertoire ``compose``.

Démarrage avec Docker Compose :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Vérification de l'état de démarrage :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml ps

Vérification des journaux :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

Vérification du démarrage
==========================

Vérifiez que |Fess| a démarré normalement.

Vérification de l'état de santé
--------------------------------

Accédez à l'URL suivante via un navigateur ou la commande curl :

::

    http://localhost:8080/

Si le démarrage est normal, l'écran de recherche de |Fess| s'affiche.

Vérification en ligne de commande :

::

    $ curl -I http://localhost:8080/

Si ``HTTP/1.1 200 OK`` est retourné, le démarrage est normal.

Vérification des journaux
-------------------------

Vérifiez les journaux de démarrage pour confirmer qu'il n'y a pas d'erreurs.

Version ZIP :

::

    $ tail -f /path/to/fess-15.11.0/logs/fess.log

Version RPM/DEB :

::

    $ sudo tail -f /var/log/fess/fess.log

Ou en utilisant journalctl :

::

    $ sudo journalctl -u fess.service -f

Version Docker :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

.. tip::

   Lorsque le démarrage se termine avec succès, un message de fin de démarrage comme celui-ci est écrit dans ``server_0.log``, dans le répertoire des journaux (``logs/`` pour la version ZIP, ``/var/log/fess/`` pour la version RPM/DEB). Il n'apparaît ni sur la console ni dans ``fess.log`` :

   ::

       ...Booting the Tomcat: port=8080 contextPath=
       ...
       Boot successful: url -> http://localhost:8080

Accès via un navigateur
========================

Accédez aux URL suivantes pour vérifier l'interface Web.

Écran de recherche
------------------

**URL** : http://localhost:8080/

L'écran de recherche de |Fess| s'affiche. Dans l'état initial, aucun résultat de recherche ne s'affiche car aucune configuration d'exploration n'a été effectuée.

L'écran de recherche est ``bootstrap``, le thème fourni avec |Fess|. Pour modifier son apparence,
installez un autre thème depuis « Système » → « Thème » dans l'écran d'administration ou avec
``bin/fess-setup install theme <name>`` (voir :doc:`fess-setup`), ou copiez le thème fourni et
modifiez la copie (voir :ref:`theme-customize-bundled`).

Écran d'administration
-----------------------

**URL** : http://localhost:8080/admin

Compte administrateur par défaut :

- **Nom d'utilisateur** : ``admin``
- **Mot de passe** : ``admin``

.. warning::

   **Note importante sur la sécurité**

   À la première connexion avec ``admin`` / ``admin``, il vous est demandé de définir un nouveau mot de passe, et la session ne permet rien d'autre tant que vous ne l'avez pas changé (voir :doc:`security`).
   Si vous avez défini un autre mot de passe initial avec ``bin/fess-setup init`` avant le premier démarrage, connectez-vous avec celui-ci.

Configuration initiale
======================

Après vous être connecté à l'écran d'administration, effectuez les configurations initiales suivantes.

Étape 1 : Modification du mot de passe administrateur
------------------------------------------------------

Si vous avez défini un nouveau mot de passe à la première connexion, vous pouvez ignorer cette étape.

1. Connexion à l'écran d'administration (http://localhost:8080/admin)
2. Cliquez sur « Utilisateur » → « Utilisateur » dans le menu de gauche
3. Cliquez sur l'utilisateur ``admin``
4. Saisissez un nouveau mot de passe dans le champ « Mot de passe »
5. Saisissez à nouveau le même mot de passe dans le champ « Mot de passe (confirmer) »
6. Cliquez sur le bouton « Mettre à jour »

.. important::

   Nous recommandons que le mot de passe satisfasse les conditions suivantes :

   - 8 caractères ou plus (longueur minimale requise définie par ``password.min.length``)
   - Combinaison de majuscules, minuscules, chiffres et symboles
   - Difficile à deviner

   Par défaut, seule la longueur minimale (8 caractères) est requise ; aucune combinaison de types de caractères n'est imposée. Les exigences relatives aux types de caractères peuvent être activées avec des paramètres tels que ``password.require.uppercase``.

Étape 2 : Création de la configuration d'exploration
-----------------------------------------------------

Créez une configuration pour explorer les sites ou systèmes de fichiers à rechercher.

1. Cliquez sur « Robot d'exploration » → « Web » dans le menu de gauche
2. Cliquez sur le bouton « Créer nouveau »
3. Saisissez les informations nécessaires :

   - **Nom** : Nom de la configuration d'exploration (exemple : Site Web de l'entreprise)
   - **URL** : URL cible de l'exploration (exemple : https://www.example.com/). Pour spécifier plusieurs URL, saisissez une URL par ligne
   - **Nombre d'accès maximum** : Nombre maximum de documents à explorer (facultatif)
   - **Intervalle** : Temps d'attente entre les accès (en millisecondes ; valeur par défaut : ``10000``)

   .. note::

      Les autres éléments (tels que l'agent utilisateur, le nombre de threads et la profondeur) utilisent leurs valeurs par défaut lorsqu'ils sont laissés vides.

4. Cliquez sur le bouton « Créer »

Étape 3 : Exécution de l'exploration
-------------------------------------

1. Cliquez sur « Système » → « Planificateur » dans le menu de gauche
2. Ouvrez la tâche « Default Crawler » et cliquez sur le bouton « Démarrer maintenant »
3. Attendez la fin de l'exploration (la progression peut être vérifiée sur le tableau de bord)

Étape 4 : Vérification de la recherche
---------------------------------------

1. Accédez à l'écran de recherche (http://localhost:8080/)
2. Saisissez un mot-clé de recherche
3. Vérifiez que les résultats de recherche s'affichent

.. note::

   L'exploration peut prendre du temps.
   Pour les sites de grande envergure, cela peut prendre de plusieurs heures à plusieurs jours.

Autres configurations recommandées
===================================

Pour une exploitation en environnement de production, veuillez également envisager les configurations suivantes.

Principaux paramètres via les variables d'environnement
--------------------------------------------------------

Les paramètres tels que le numéro de port, la taille du tas JVM et l'URL de connexion à OpenSearch peuvent être modifiés via des variables d'environnement. Modifiez ``bin/fess.in.sh`` pour la version ZIP, ``/etc/sysconfig/fess`` pour la version RPM, et ``/etc/default/fess`` pour la version DEB. Un redémarrage de |Fess| est requis après toute modification.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - Variable d'environnement
     - Valeur par défaut
     - Description
   * - ``FESS_PORT``
     - ``8080``
     - Port HTTP sur lequel |Fess| écoute.
   * - ``FESS_HEAP_SIZE``
     - (non défini)
     - Taille du tas JVM. Définit la même valeur pour le minimum et le maximum. Lorsqu'elle n'est pas définie, un minimum de ``256m`` et un maximum de ``2g`` sont utilisés (la version ZIP Windows utilise un maximum de ``1g``) ; la version RPM/DEB utilise ``512m``.
   * - ``SEARCH_ENGINE_HTTP_URL``
     - ``http://localhost:9200``
     - URL de l'OpenSearch auquel se connecter. Pour la version ZIP, ``bin/fess.in.sh`` définit cette valeur par défaut. Exportez la variable, ou modifiez ``bin/fess.in.sh``, lorsqu'OpenSearch s'exécute sur un port ou un hôte différent. La version RPM/DEB la définit dans le fichier d'environnement du paquet.
   * - ``FESS_LOG_LEVEL``
     - ``warn``
     - Niveau de journalisation de |Fess|.
   * - ``FESS_HEAP_NEWSIZE``
     - (non défini)
     - Taille de la jeune génération du tas JVM (``-Xmn``), par exemple ``256m``. Lorsqu'elle n'est pas définie, la JVM décide.
   * - ``FESS_TEMP_PATH``
     - ``temp`` dans le répertoire de |Fess| (version RPM/DEB : ``/var/tmp/fess``)
     - Répertoire des fichiers temporaires, y compris le répertoire de travail du Tomcat intégré. L'utilisateur qui exécute |Fess| doit pouvoir y écrire.
   * - ``FESS_CONF_PATH``
     - (non défini) (version RPM/DEB : ``/etc/fess``)
     - Répertoire contenant les fichiers de configuration. ``bin/fess`` le place au début du classpath et le transmet à |Fess| sous la forme ``-Dfess.conf.path``. Pour les fichiers tels que ``tomcat_config.properties`` de ``lib/classes``, celui de ce répertoire est prioritaire. Toutefois, dans la version ZIP, l'application Web lit d'abord les fichiers de ``app/WEB-INF/classes`` ; un ``fess_config.properties`` placé dans ce répertoire ne remplace donc pas les valeurs du ``fess_config.properties`` de ``app/WEB-INF/classes`` (les processus enfants, comme le robot d'exploration, lisent ce répertoire avant ``WEB-INF/classes``). Dans la version ZIP, modifiez le fichier de ``app/WEB-INF/classes`` pour changer ``fess_config.properties``. La version RPM/DEB ne place pas de ``fess_config.properties`` dans ``app/WEB-INF/classes`` et utilise uniquement celui de ``/etc/fess``.
   * - ``FESS_USE_IPV4``
     - (non défini)
     - Avec n'importe quelle valeur non vide, la JVM n'utilise que la pile IPv4 (``-Djava.net.preferIPv4Stack=true``).
   * - ``FESS_USE_GC_LOGGING``
     - (non défini)
     - Avec n'importe quelle valeur non vide, la JVM écrit son journal du ramasse-miettes dans ``gc-fess.log``, dans le répertoire des journaux (jusqu'à 5 fichiers de 64 Mo).

.. note::

   Parmi ces variables d'environnement, la version ZIP Windows (``bin\fess.in.bat``) lit ``FESS_HEAP_SIZE``, ``FESS_HEAP_NEWSIZE``, ``FESS_USE_IPV4`` et ``FESS_USE_GC_LOGGING``,
   ainsi que les variables d'environnement suivantes, absentes du tableau :

   - ``FESS_MIN_MEM``, ``FESS_MAX_MEM`` : définissent séparément la taille minimale et maximale du tas (ignorées si ``FESS_HEAP_SIZE`` est défini).
   - ``FESS_DIRECT_SIZE`` : limite de la mémoire directe (``-XX:MaxDirectMemorySize``).
   - ``FESS_DICTIONARY_PATH`` : répertoire des dictionnaires d'OpenSearch, qui doit correspondre à son ``configsync.config_path``. ``dictionary/`` désigne le répertoire ``config\dictionary`` de cet OpenSearch ; c'est la valeur que ``bin\fess.in.bat`` définit lorsque la variable n'est pas définie et que ``opensearch\`` contient exactement un OpenSearch installé par ``bin\fess-setup``.
   - ``FESS_PROXY_HOST``, ``FESS_PROXY_PORT``, ``FESS_NON_PROXY_HOSTS`` : paramètres du proxy. Pour spécifier plusieurs hôtes à exclure, voir :doc:`../config/setup-port-network`.
   - ``FESS_JAVA_OPTS`` : ``fess.in.bat`` ajoute ces options JVM après les valeurs déjà configurées.
   - ``PLAYWRIGHT_NODEJS_PATH`` : exécutable Node.js utilisé par le plugin Playwright.
   - ``JAVA_HOME`` : obligatoire.

   ``FESS_PORT``, ``FESS_LOG_LEVEL``, ``FESS_TEMP_PATH``, ``FESS_CONF_PATH`` et ``SEARCH_ENGINE_HTTP_URL``
   ne sont pas lues. Pour modifier le numéro de port, le niveau de journalisation, le répertoire temporaire ou l'URL d'OpenSearch, modifiez directement la ligne ``-Dfess.port``, ``-Dfess.log.level``, ``-Dfess.temp.path`` ou ``-Dfess.search_engine.http_address`` de ``bin\fess.in.bat``.

   Dans un service Windows enregistré avec ``bin\service.bat``, les valeurs de ``-Dfess.port``, ``-Dfess.context.path``, ``-Dfess.log.level``, ``-Dfess.temp.path`` et ``-Dfess.log.path`` dans ``FESS_PARAMS`` de ``service.bat`` sont prioritaires ; modifiez donc ``service.bat``. Définissez la taille du tas avec des variables d'environnement telles que ``FESS_HEAP_SIZE`` avant l'enregistrement. Les paramètres sont pris en compte au moment de l'enregistrement : après les avoir modifiés, exécutez ``bin\service.bat remove`` puis ``bin\service.bat install``.

Configuration du serveur de messagerie
---------------------------------------

Pour recevoir des notifications d'échec et autres messages par e-mail, configurez le serveur SMTP et l'adresse du destinataire des notifications.

1. Dans ``fess_env_web.properties`` et ``fess_env_crawler.properties``, spécifiez l'hôte et le port du serveur SMTP dans ``mail.smtp.server.main.host.and.port`` (valeur par défaut : ``localhost:25``). Les fichiers se trouvent dans ``app/WEB-INF/classes/`` pour la version ZIP et dans ``/etc/fess/`` pour la version RPM/DEB. Le processus web de |Fess| lit le premier, et le robot d'exploration, qui envoie l'e-mail de fin d'exploration, lit le second ; ``fess_env.properties`` n'est pas utilisé. Un redémarrage de |Fess| est requis après la modification.
2. Dans l'interface d'administration, cliquez sur « Système » → « Général » dans le menu de gauche.
3. Saisissez l'adresse e-mail du destinataire dans le champ « E-mail de notification ».
4. Cliquez sur le bouton « Mettre à jour ».
5. Vous pouvez vérifier que l'envoi d'e-mail fonctionne correctement avec le bouton « Envoyer un e-mail de test ».

Configuration du fuseau horaire
--------------------------------

|Fess| utilise le fuseau horaire du serveur (OS / JVM). Il n'existe pas de paramètre permettant de modifier le fuseau horaire dans l'interface d'administration. Pour le modifier, changez le paramètre de fuseau horaire de l'OS, ou ajoutez l'option JVM ``-Duser.timezone=Asia/Tokyo`` à ``FESS_JAVA_OPTS`` dans ``bin/fess.in.sh`` (sous Windows, ``bin\fess.in.bat``).

Ajustement du niveau de journalisation
--------------------------------------

En production, vous pouvez ajuster le niveau de journalisation pour réduire l'utilisation du disque.

Le niveau de journalisation global de |Fess| peut être modifié avec la variable d'environnement ``FESS_LOG_LEVEL`` (valeur par défaut : ``warn``). Pour contrôler les journaliseurs individuels en détail, modifiez le fichier de configuration ``app/WEB-INF/classes/log4j2.xml``. L'exploration, les suggestions et la génération de miniatures s'exécutent comme des processus séparés ; configurez donc leurs niveaux de journalisation individuellement dans ``app/WEB-INF/env/{crawler,suggest,thumbnail}/resources/log4j2.xml``.

Pour plus de détails, consultez :doc:`../admin/index`.

Méthodes d'arrêt
================

Version ZIP
------------------

Arrêt de |Fess|
~~~~~~~~~~~~~~~

Tuez le processus :

::

    $ ps aux | grep fess
    $ kill <PID>

Ou arrêtez depuis la console avec ``Ctrl+C`` (si vous l'exécutez au premier plan).

Arrêt d'OpenSearch :

::

    $ ps aux | grep opensearch
    $ kill <PID>

Sous Windows, appuyez sur ``Ctrl+C`` dans les consoles qui exécutent ``fess.bat`` et ``opensearch.bat``. Si |Fess| est enregistré en tant que service Windows, exécutez ``bin\service.bat stop``.

Version RPM/DEB (chkconfig)
---------------------------

Arrêt de |Fess| :

::

    $ sudo service fess stop

Arrêt d'OpenSearch :

::

    $ sudo service opensearch stop

Version RPM/DEB (systemd)
-------------------------

Arrêt de |Fess| :

::

    $ sudo systemctl stop fess.service

Arrêt d'OpenSearch :

::

    $ sudo systemctl stop opensearch.service

Version Docker
--------------

Arrêt des conteneurs :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop

Arrêt et suppression des conteneurs :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Pour supprimer également les volumes avec la commande ``down``, ajoutez l'option ``-v``.
   Dans ce cas, toutes les données seront supprimées, soyez vigilant.

Méthodes de redémarrage
========================

Version ZIP
------------------

Arrêtez puis démarrez.

Version RPM/DEB
---------------

chkconfig :

::

    $ sudo service fess restart

systemd :

::

    $ sudo systemctl restart fess.service

Version Docker
--------------

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml restart

Dépannage
=========

En cas de non-démarrage
-----------------------

1. **Vérifiez qu'OpenSearch est démarré**

   ::

       $ curl http://localhost:9200/

   Si OpenSearch n'est pas démarré, démarrez d'abord OpenSearch.

2. **Vérifiez les conflits de ports**

   ::

       $ sudo ss -tuln | grep 8080

   Si net-tools est installé, ``sudo netstat -tuln | grep 8080`` affiche les mêmes informations.

   Si le port 8080 est déjà utilisé, modifiez le numéro de port.

   - Version ZIP : modifiez ``FESS_PORT`` dans ``bin/fess.in.sh``
   - Version ZIP (Windows) : modifiez ``-Dfess.port=8080`` directement dans ``bin\fess.in.bat`` (pour un service Windows, modifiez ``-Dfess.port=8080`` dans ``bin\service.bat`` et enregistrez à nouveau le service)
   - Version RPM : modifiez ``FESS_PORT`` dans ``/etc/sysconfig/fess``
   - Version DEB : modifiez ``FESS_PORT`` dans ``/etc/default/fess``

3. **Vérifiez les journaux**

   Vérifiez les messages d'erreur pour identifier le problème.

4. **Vérifiez la version de Java**

   ::

       $ java -version

   Vérifiez que Java 21 est installé.

Pour un dépannage détaillé, consultez :doc:`troubleshooting`.

Étapes suivantes
================

Une fois |Fess| démarré normalement, consultez les documents suivants pour commencer l'exploitation :

- :doc:`../admin/index` - Détails sur la configuration de l'exploration, la configuration de la recherche et la configuration du système
- :doc:`security` - Configuration de la sécurité pour les environnements de production
- :doc:`troubleshooting` - Problèmes courants et solutions
- :doc:`upgrade` - Procédure de mise à niveau de version
- :doc:`uninstall` - Procédure de désinstallation
