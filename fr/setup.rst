======================================================
Essayer |Fess| sous Windows avec Docker Desktop
======================================================

À propos de cette page
======================

Cette page vous guide pour essayer |Fess| sous **Windows avec Docker Desktop**, depuis l'installation de Docker Desktop jusqu'à la première connexion.
Il s'agit d'une configuration d'évaluation, qui n'est destinée ni à un usage en production ni à des tests de charge.

Pour les autres plateformes, les autres packages et les environnements de production, consultez le guide d'installation :

- :doc:`Guide d'installation <15.10/install/index>` — vue d'ensemble de toutes les méthodes d'installation
- :doc:`Docker <15.10/install/install-docker>` — Docker et Docker Compose en détail
- :doc:`Linux <15.10/install/install-linux>` — packages ZIP, RPM et DEB
- :doc:`Windows <15.10/install/install-windows>` — package ZIP sans Docker
- :doc:`Configuration système requise <15.10/install/prerequisites>`

Pour essayer |Fess|, attribuez à Docker au moins 4 Go de mémoire et disposez d'au moins 10 Go d'espace disque libre.

Vue d'ensemble de la configuration
------------------------------------

Suivez ces étapes dans l'ordre :

1. Installer Docker Desktop
2. Configurer le système d'exploitation (ajuster vm.max_map_count)
3. Télécharger les fichiers de démarrage de |Fess|
4. Démarrer |Fess| et vérifier le fonctionnement

Installation de Docker Desktop
==============================

Si Docker Desktop n'est pas installé, veuillez l'installer en suivant la procédure ci-dessous.

Téléchargement
--------------

Téléchargez le programme d'installation pour votre système d'exploitation depuis `Docker Desktop <https://www.docker.com/products/docker-desktop/>`__.

Exécution du programme d'installation
-------------------------------------

Double-cliquez sur le programme d'installation téléchargé pour démarrer l'installation.

Vérifiez que « Install required Windows components for WSL 2 » ou
« Install required Enable Hyper-V Windows Features » est sélectionné,
puis cliquez sur le bouton OK.

|image0|

Une fois l'installation terminée, cliquez sur le bouton « close » pour fermer l'écran.

|image1|

Démarrage de Docker Desktop
---------------------------

Cliquez sur « Docker Desktop » dans le menu Windows pour le démarrer.

Après le démarrage de Docker Desktop, les conditions d'utilisation s'affichent. Cochez « I accept the terms » et cliquez sur le bouton « Accept ».

Un message vous invite à commencer le tutoriel, mais cliquez ici sur « Skip tutorial » pour le passer.
Après avoir cliqué sur « Skip tutorial », le tableau de bord (Dashboard) s'affiche.

|image3|

Configuration
=============

OpenSearch exige que le paramètre du noyau ``vm.max_map_count`` soit égal ou supérieur à 262144.
Avec le backend WSL 2 de Docker Desktop, ouvrez une invite de commandes et définissez la valeur dans la distribution ``docker-desktop`` :

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

Si OpenSearch ne démarre plus après un redémarrage de Windows ou de Docker Desktop, vérifiez de nouveau cette valeur.
Pour Linux et les autres environnements, consultez `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__ dans la documentation d'OpenSearch.

Configuration de |Fess|
=======================

Création des fichiers de démarrage
----------------------------------

Créez un dossier et téléchargez `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ et `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_.

.. note::

   ``compose-opensearch3.yaml`` est un fichier de configuration supplémentaire pour utiliser OpenSearch 3.x.
   Il est utilisé en combinaison avec ``compose.yaml``.

Vous pouvez également les télécharger avec la commande curl comme suit :

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

Démarrage de |Fess|
-------------------

Démarrez |Fess| avec la commande docker compose.

Ouvrez l'invite de commandes, déplacez-vous vers le dossier contenant le fichier compose.yaml et exécutez la commande suivante :

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Le démarrage peut prendre plusieurs minutes.
   Vous pouvez vérifier les journaux avec la commande suivante :

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   Appuyez sur ``Ctrl+C`` pour quitter l'affichage des journaux.


Vérification du fonctionnement
==============================

.. note::

   Une fois le démarrage terminé, accédez aux URL suivantes dans votre navigateur pour vérifier :

   - **Recherche :** http://localhost:8080/
   - **Console d'administration :** http://localhost:8080/admin/

Le nom d'utilisateur et le mot de passe par défaut du compte administrateur sont admin/admin.

.. warning::

   À la première connexion, |Fess| vous demande de définir un nouveau mot de passe administrateur (8 caractères minimum).

Les utilisateurs, les rôles et les groupes sont gérés par |Fess| lui-même, sous **Utilisateur** dans le menu de gauche de la console d'administration.
Par défaut, les utilisateurs qui ont le rôle ``admin`` sont administrateurs (paramètre ``authentication.admin.roles``).

L'écran de recherche n'a rien à trouver tant que vous n'avez rien exploré.
Pour explorer un premier site web et y effectuer des recherches, poursuivez avec :doc:`Configuration du crawl et recherche <quick-start>` dans le guide de construction rapide.

Autres
======

Arrêt de |Fess|
---------------

Pour arrêter |Fess|, exécutez la commande suivante dans le dossier où |Fess| a été démarré :

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

Pour arrêter et supprimer les conteneurs :

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Pour supprimer également les volumes avec la commande ``down``, ajoutez l'option ``-v``.
   Notez que cela supprimera toutes les données.

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

Modification du mot de passe administrateur
-------------------------------------------

Pour modifier de nouveau le mot de passe après la première connexion :

1. Accédez à http://localhost:8080/admin/ et connectez-vous.
2. Dans le menu de gauche, sélectionnez **Utilisateur** → **Utilisateur**.
3. Cliquez sur l'utilisateur ``admin``, puis sur **Modifier**.
4. Saisissez le nouveau mot de passe dans **Mot de passe** et **Mot de passe (confirmer)**, puis cliquez sur **Mettre à jour**.

Prochaines étapes
=================

Maintenant que |Fess| est configuré, consultez la documentation suivante pour commencer :

- :doc:`quick-start` — Explorez votre premier site, puis essayez vos propres données
- :doc:`15.10/install/run` — Démarrage, arrêt et configuration détaillée
- :doc:`15.10/admin/index` — Guide administrateur (paramètres de crawl, gestion des utilisateurs, etc.)
- :doc:`15.10/user/index` — Guide utilisateur (comment effectuer des recherches)

En cas de problème, consultez :doc:`15.10/install/troubleshooting`.

.. |image0| image:: ../resources/images/fr/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/fr/install/dockerdesktop-2.png
.. |image3| image:: ../resources/images/fr/install/dockerdesktop-4.png
