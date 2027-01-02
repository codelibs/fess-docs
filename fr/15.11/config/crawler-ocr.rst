================================================================
Configuration de l'OCR (reconnaissance de texte dans les images)
================================================================

Aperçu
======

|Fess| extrait le texte des documents avec Apache Tika.
L'analyseur OCR Tesseract de Tika est fourni avec |Fess|. Une fois activé, |Fess| reconnaît le texte des images et des PDF numérisés et le rend consultable par la recherche.

L'OCR s'exécute lorsque les deux conditions suivantes sont réunies :

- La commande ``tesseract`` est installée sur l'hôte où s'exécute le processus du robot d'exploration de |Fess|
- L'OCR est activé dans |Fess|, pour toutes les configurations d'exploration (``crawler.document.ocr.enabled``) ou pour une seule configuration d'exploration (voir ci-dessous)

L'OCR est désactivé par défaut.
Si ``tesseract`` n'est pas installé, |Fess| ignore l'OCR. Aucune erreur ne se produit.

Éléments concernés par l'OCR
============================

Lorsque l'OCR est activé, il s'applique aux éléments suivants :

- Les fichiers image (PNG, JPEG, TIFF, GIF, BMP, WebP, etc.)
- Les images intégrées dans des documents traités par Tika (par exemple, les fichiers Office)
- Les PDF dont la couche de texte est vide (PDF numérisés)

Traitement des PDF numérisés
----------------------------

|Fess| extrait normalement le texte des PDF avec PDFBox.
Lorsque l'OCR est activé et que PDFBox n'obtient aucun texte d'un PDF, |Fess| extrait de nouveau le PDF via Tika.
Tika convertit les pages en images et leur applique l'OCR.

.. note::
   Les PDF qui contiennent déjà du texte ne sont pas traités par l'OCR.
   Les PDF mixtes, dont seules certaines pages sont des images numérisées, ne sont pas couverts.

Installation de Tesseract
=========================

Installez Tesseract sur l'hôte où s'exécute |Fess|.
Pour reconnaître le texte japonais, vous avez aussi besoin des données d'entraînement japonaises (traineddata).

La commande ``tesseract`` (et ImageMagick, si vous l'utilisez) doit être trouvée dans le ``PATH`` du processus du robot d'exploration de |Fess|. Le chemin de ``tesseract`` ne peut plus être défini dans ``tika.xml``, car |Fess| 15.11 ne lit pas ce fichier.

Debian / Ubuntu :

::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-fra

RHEL / Rocky Linux / AlmaLinux (activez d'abord EPEL) :

::

    $ sudo dnf install tesseract tesseract-langpack-fra

Pour vérifier les langues installées, exécutez :

::

    $ tesseract --list-langs

Activation de l'OCR
===================

Définissez les propriétés suivantes dans ``fess_config.properties``.

- Paquet ZIP : ``app/WEB-INF/classes/fess_config.properties``
- Paquet RPM/DEB : ``/etc/fess/fess_config.properties``

::

    # Activer l'OCR (par défaut : false)
    crawler.document.ocr.enabled=true

    # Langue(s) de Tesseract, reliées par + (par défaut : eng)
    crawler.document.ocr.language=fra+eng

    # Délai d'attente en secondes pour une exécution de Tesseract (par défaut : 120)
    crawler.document.ocr.timeout=120

    # Taille maximale en octets d'un PDF soumis à l'OCR (0 : sans limite, par défaut : 0)
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Propriété
     - Par défaut
     - Description
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - Définissez ``true`` pour activer l'OCR.
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Langue(s) de Tesseract. Reliez plusieurs langues avec ``+`` (par exemple, ``fra+eng``). Les données d'entraînement (traineddata) correspondantes doivent être installées. Le chinois simplifié correspond à ``chi_sim`` et le chinois traditionnel à ``chi_tra``.
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Délai d'attente d'une exécution de Tesseract (une image ou une page de PDF), en secondes.
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - Un PDF plus grand que cette taille en octets n'est pas soumis à l'OCR. ``0`` signifie sans limite. Voir :ref:`ocr-pdf-max-size`.

Vous pouvez aussi définir ces propriétés comme propriétés système de la JVM.
Par exemple, indiquez-les dans ``FESS_JAVA_OPTS``. C'est pratique dans les environnements Docker.

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=fra+eng

.. note::
   Redémarrez |Fess| après avoir modifié ces paramètres.

.. _ocr-pdf-max-size:

Ignorer l'OCR pour les PDF volumineux
-------------------------------------

L'OCR d'un PDF numérisé d'un grand plan ou d'une grande carte demande beaucoup de temps et de mémoire.
Avec ``crawler.document.ocr.pdf.max.size``, un PDF plus grand que la taille indiquée n'est pas soumis à l'OCR.
Par exemple, pour exclure les PDF de plus de 10 Mo::

    crawler.document.ocr.pdf.max.size=10485760

Un PDF qui dépasse cette taille est tout de même indexé et peut être trouvé, par exemple, par son nom de fichier. Le contenu d'un PDF numérisé sans texte reste vide.
L'extraction du texte des PDF qui contiennent du texte ne change pas. L'omission de l'OCR est consignée dans ``fess-crawler.log``.

Un PDF qui dépasse la :doc:`taille maximale des fichiers à indexer <crawler-basic>` (10 Mo par défaut) est indexé sans son contenu et n'est pas soumis à l'OCR, quelle que soit cette propriété (avec ``crawler.ignore.max.content.length.exception=false``, il n'est pas indexé).
Pour soumettre à l'OCR des PDF de plus de 10 Mo, augmentez cette limite dans ``fess_config.properties``. Par exemple, pour porter la limite des PDF à 50 Mo::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- Seule la taille du fichier est vérifiée, pas le nombre de pages. Un PDF numérisé de plusieurs pages qui dépasse la taille n'est pas non plus soumis à l'OCR. Un PDF qui ne la dépasse pas y est soumis même si ses pages sont grandes.
- La limite s'applique aussi lorsqu'une configuration d'exploration spécifie ``config.tika.tesseract.config``.
- La limite s'applique aux PDF joints aux courriels (EML). Elle ne s'applique pas aux PDF contenus dans des fichiers ZIP, aux fichiers image ni aux images intégrées dans les documents.

Utiliser l'OCR avec Docker
==========================

Pour utiliser l'OCR dans un environnement Docker, ajoutez Tesseract à l'image de |Fess|.
Construisez une image avec Tesseract à l'aide de ``compose/tesseract/Dockerfile`` de `docker-fess <https://github.com/codelibs/docker-fess>`__.

Exemple de ``compose/tesseract/Dockerfile`` :

::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

Indiquez les langues à installer dans l'argument de construction ``TESSERACT_LANGS``, sous forme de noms traineddata séparés par des espaces (par défaut ``eng jpn``). Pour lire le français, par exemple, affectez ``eng fra`` à ``TESSERACT_LANGS`` et ``fra+eng`` à ``crawler.document.ocr.language``.

Dans ``compose/compose.yaml``, remplacez la ligne ``image:`` par le bloc ``build:`` ci-dessous et activez la ligne ``FESS_JAVA_OPTS``, en y remplaçant ``jpn+eng`` par ``fra+eng``.

::

    services:
      fess01:
        # image: ghcr.io/codelibs/fess:15.11.0
        build:
          context: ./tesseract
          args:
            TESSERACT_LANGS: "${TESSERACT_LANGS:-eng fra}"
        container_name: fess01
        environment:
          - "SEARCH_ENGINE_HTTP_URL=http://search01:9200"
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=fra+eng"

Après la modification, reconstruisez l'image et démarrez les conteneurs :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   Si vous utilisez une image de base qui n'est pas Alpine, comme ``-noble``, ajoutez Tesseract avec le gestionnaire de paquets de cette distribution à la place de ``apk``.
   Les dépôts standard d'Amazon Linux 2023 ne contiennent pas de paquet ``tesseract`` ; pour l'OCR, utilisez donc l'image Alpine ou l'image ``-noble``.

Consultez :doc:`../install/install-docker` pour plus de détails.

Paramètres par configuration d'exploration
==========================================

Si vous indiquez ``config.tika.tesseract.config`` dans les « Paramètres de configuration » d'une configuration d'exploration, vous pouvez remplacer les paramètres d'OCR pour cette seule configuration d'exploration.

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties`` est un nom de ressource du classpath, et non un chemin du système de fichiers.
Placez le fichier dans le répertoire de configuration de |Fess|, qui se trouve dans le classpath du robot d'exploration.

- Paquet ZIP : ``app/WEB-INF/classes/``
- Paquet RPM/DEB : ``/etc/fess/``

Dans ``tesseract.properties``, écrivez des propriétés de ``TesseractOCRConfig`` de Tika.
Seules les clés simples, telles que ``language`` et ``timeoutMillis``, sont appliquées de manière fiable.

::

    language=fra
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` est exprimé en millisecondes (le paramètre global ``crawler.document.ocr.timeout`` est exprimé en secondes).
|Fess| convertit la clé ``timeoutSeconds`` de Tika 3 en ``timeoutMillis`` (valeur multipliée par 1000) et écrit un avertissement dans ``fess-crawler.log``.
Une clé que ``TesseractOCRConfig`` ne peut pas définir est ignorée, avec un avertissement dans le même journal.
``tesseractPath``, ``tessdataPath`` et ``imageMagickPath`` n'ont aucun effet dans ce fichier.

Le fichier n'est pas fusionné avec les paramètres globaux : une propriété que le fichier ne définit pas prend la valeur par défaut de Tika, et non la valeur de ``crawler.document.ocr.*``. La valeur par défaut de ``language`` est ``eng``, celle de ``timeoutMillis`` est ``120000`` et celle de ``preserveInterwordSpacing`` est ``false``.
Écrivez toujours ``language`` lorsque vous indiquez ce fichier.
Pour reconnaître du japonais, du chinois ou du coréen, écrivez aussi ``preserveInterwordSpacing=true``, que |Fess| définit pour les paramètres globaux. Sans lui, Tesseract insère une espace entre les caractères (par exemple, ``請 求 書``), et une recherche de ``請求書`` ne trouve pas le document.

Indiquer ``config.tika.tesseract.config`` active ou désactive aussi l'OCR pour cette configuration d'exploration :

- L'OCR s'exécute pour la configuration d'exploration même si ``crawler.document.ocr.enabled`` vaut ``false``. Cela concerne les images, les images intégrées dans des documents et les PDF numérisés. La commande ``tesseract`` reste nécessaire.
- Pour désactiver l'OCR pour la configuration d'exploration même si ``crawler.document.ocr.enabled`` vaut ``true``, écrivez ``skipOcr=true`` dans le fichier.

Remarques d'exploitation
========================

- L'OCR sollicite fortement le processeur et ralentit considérablement l'exploration. Envisagez de réduire le nombre de threads du robot d'exploration ou de n'activer l'OCR que pour les configurations d'exploration qui en ont besoin.
- Pour les nouvelles configurations d'exploration Web, le motif d'URL exclues par défaut exclut les URL d'images (jpg, png, gif, etc.). Pour explorer les images d'un site Web, supprimez-les de « URL exclues ». L'exploration de fichiers inclut les images.
- Les limites de taille du robot d'exploration s'appliquent également. Pour la limite de taille d'indexation par type de fichier (par défaut : 10 Mo), consultez :doc:`crawler-basic`.
- La précision de l'OCR dépend de la qualité de la numérisation. L'écriture manuscrite n'est en général pas bien reconnue.
- Tesseract peut ne pas détecter l'orientation d'une page à l'envers contenant peu de texte ; numérisez donc les pages à l'endroit.
- Les fichiers indexés avant l'activation de l'OCR ne sont pas traités par l'OCR tels quels. Avec l'exploration incrémentale activée (« Vérifier la dernière modification » dans :doc:`../admin/general-guide`), un fichier dont la date de modification n'a pas changé n'est pas récupéré à nouveau lors d'une nouvelle exploration. Pour appliquer l'OCR à ces fichiers, désactivez « Vérifier la dernière modification » le temps d'une exploration, ou supprimez les documents de l'index puis relancez l'exploration.

Remarques sur la mise à niveau
==============================

Jusqu'à la version 15.8, le fichier ``tika.xml`` fourni excluait ``org.apache.tika.parser.ocr.TesseractOCRParser``, si bien que l'OCR restait désactivé même avec ``crawler.document.ocr.enabled=true``.
Le fichier ``tika.xml`` de la version 15.9 n'excluait plus cet analyseur.
La version 15.11 utilise Apache Tika 4, qui n'a pas de fichier de configuration XML. |Fess| ne fournit plus ``tika.xml`` et ne le lit pas. L'OCR est activé par ``crawler.document.ocr.enabled``. Il reste aussi désactivé si le fichier de propriétés Tesseract de la configuration d'exploration définit ``skipOcr=true``, si la commande ``tesseract`` est absente ou si les paramètres OCR sont invalides.

Pour un fichier ``tika.xml`` resté d'une version antérieure et pour le fichier de propriétés d'une configuration d'exploration, consultez :ref:`upgrade-1510-tika`.

Vérification de l'OCR
=====================

1. Créez une configuration d'exploration de fichiers pour un dossier contenant une image numérisée (une image comportant du texte).
2. Lancez l'exploration.
3. Recherchez un mot qui figure dans l'image et vérifiez que l'image apparaît dans les résultats de recherche.

Si l'image n'apparaît pas, vérifiez les points suivants :

- ``tesseract --list-langs`` affiche la langue utilisée
- ``crawler.document.ocr.enabled`` vaut ``true``
- Le ``fess-crawler.log`` de l'exploration affiche ``OCR is enabled`` (l'avertissement ``Tesseract OCR is not available`` signifie que |Fess| ne peut pas utiliser Tesseract)
