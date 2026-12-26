========
Stockage
========

Présentation
============

La page Stockage permet de gérer les fichiers sur Amazon S3, Google Cloud Storage ou un stockage compatible S3 (comme shelfgate).

Gestion
=======

Configuration du serveur de stockage d'objets
---------------------------------------------

Ouvrez l'onglet [Stockage] de [Système > Général] et configurez les éléments suivants en fonction de votre type de stockage.
Le menu [Système > Stockage] apparaît une fois qu'un compartiment et un point de terminaison sont définis (ou que le type est GCS).

|image0|

Paramètres communs
~~~~~~~~~~~~~~~~~~

- Type : Type de stockage (Auto/S3/GCS)
- Compartiment : Nom du compartiment à gérer

Paramètres S3
~~~~~~~~~~~~~

- Point de terminaison : Point de terminaison S3 (utilise AWS par défaut si vide)
- Clé d'accès : Clé d'accès AWS
- Clé secrète : Clé secrète AWS
- Région : Région AWS

.. note::
   La prise en charge d'Amazon S3 et des stockages compatibles S3 provient du plugin
   ``fess-storage-s3``, qui ne fait pas partie de la distribution. Installez-le depuis la page
   **Système > Plugin** de l'écran d'administration ou avec
   ``bin/fess-setup install plugin fess-storage-s3``.
   Le type « Auto » se résout aussi en S3 lorsque le point de terminaison est vide.

Paramètres GCS
~~~~~~~~~~~~~~

- Point de terminaison : Point de terminaison GCS (utilise Google Cloud par défaut si vide)
- ID de projet : ID de projet Google Cloud
- Chemin des identifiants : Chemin du fichier JSON d'identifiants du compte de service

.. note::
   La prise en charge de Google Cloud Storage provient du plugin ``fess-storage-gcs``, qui ne
   fait pas partie de la distribution. Installez-le depuis la page **Système > Plugin** de
   l'écran d'administration ou avec ``bin/fess-setup install plugin fess-storage-gcs``.

Paramètres du stockage compatible S3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Point de terminaison : URL du point de terminaison du serveur de stockage (par exemple ``http://shelfgate01:9000``)
- Clé d'accès : Clé d'accès du serveur de stockage
- Clé secrète : Clé secrète du serveur de stockage

`shelfgate <https://github.com/codelibs/shelfgate>`__ est un serveur de stockage compatible
S3 qui conserve les objets sous forme de fichiers ordinaires. Avec Docker,
``compose-shelfgate.yaml`` le démarre avec |Fess|, ces éléments étant déjà configurés.
Voir :doc:`../install/install-docker`.


Affichage
---------

Pour ouvrir la page de liste d'objets illustrée ci-dessous, cliquez sur [Système > Stockage] dans le menu de gauche.

|image1|


Nom
~~~~

Nom de fichier de l'objet


Taille
~~~~~~

Taille de l'objet


Dernière modification
~~~~~~~~~~~~~~~~~~~~~

Date de dernière modification de l'objet

Téléchargement
--------------

Vous pouvez télécharger un objet en cliquant sur le bouton Télécharger.


Suppression
-----------

Vous pouvez supprimer un objet en cliquant sur le bouton Supprimer.


Téléversement
-------------

Vous pouvez ouvrir la fenêtre de téléversement de fichier en cliquant sur le bouton Téléverser en haut à droite.


Création de dossier
-------------------

Vous pouvez ouvrir la fenêtre de création de dossier en cliquant sur l'icône de dossier à droite de l'affichage du chemin. Notez que vous ne pouvez pas créer de dossiers vides.


.. |image0| image:: ../../../resources/images/fr/15.10/admin/general-12.png
.. |image1| image:: ../../../resources/images/fr/15.10/admin/storage-1.png
