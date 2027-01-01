==================================
Configuración de OCR
==================================

Descripción general
===================

|Fess| extrae texto de los documentos con Apache Tika.
El analizador OCR de Tesseract de Tika se incluye en |Fess|. Al activarlo, |Fess| reconoce el texto de las imágenes y de los PDF escaneados y lo hace buscable.

El OCR se ejecuta cuando se cumplen las dos condiciones siguientes:

- El comando ``tesseract`` está instalado en el host donde se ejecuta el proceso del rastreador de |Fess|
- El OCR está activado en |Fess|, para todas las configuraciones de rastreo (``crawler.document.ocr.enabled``) o para una sola configuración de rastreo (véase más abajo)

El OCR está desactivado de forma predeterminada.
Si ``tesseract`` no está instalado, |Fess| omite el OCR. No se produce ningún error.

A qué se aplica el OCR
======================

Cuando el OCR está activado, se aplica a lo siguiente:

- Archivos de imagen (PNG, JPEG, TIFF, GIF, BMP, WebP, etc.)
- Imágenes incrustadas en documentos que procesa Tika (por ejemplo, archivos de Office)
- PDF cuya capa de texto está vacía (PDF escaneados)

Tratamiento de los PDF escaneados
---------------------------------

|Fess| normalmente extrae el texto de los PDF con PDFBox.
Cuando el OCR está activado y PDFBox no obtiene ningún texto de un PDF, |Fess| vuelve a extraer el PDF mediante Tika.
Tika convierte las páginas en imágenes y les aplica OCR.

.. note::
   Los PDF que ya contienen algo de texto no se procesan con OCR.
   Los PDF mixtos, en los que solo algunas páginas son imágenes escaneadas, no están cubiertos.

Instalación de Tesseract
========================

Instale Tesseract en el host donde se ejecuta |Fess|.
Para reconocer texto en japonés, también necesita los datos de entrenamiento en japonés (traineddata).

El comando ``tesseract`` (e ImageMagick, si lo usa) debe encontrarse en el ``PATH`` del proceso del rastreador de |Fess|. La ruta de ``tesseract`` ya no se puede definir en ``tika.xml``, porque |Fess| 15.11 no lee ese archivo.

Debian / Ubuntu::

    $ sudo apt-get install tesseract-ocr tesseract-ocr-jpn

RHEL / Rocky Linux / AlmaLinux (active EPEL antes)::

    $ sudo dnf install tesseract tesseract-langpack-jpn

Para comprobar los idiomas instalados, ejecute::

    $ tesseract --list-langs

Activación del OCR
==================

Configure las siguientes propiedades en ``fess_config.properties``.

- Paquete ZIP: ``app/WEB-INF/classes/fess_config.properties``
- Paquete RPM/DEB: ``/etc/fess/fess_config.properties``

::

    # Activar el OCR (predeterminado: false)
    crawler.document.ocr.enabled=true

    # Idioma(s) de Tesseract, unidos con + (predeterminado: eng)
    crawler.document.ocr.language=jpn+eng

    # Tiempo de espera en segundos para una ejecución de Tesseract (predeterminado: 120)
    crawler.document.ocr.timeout=120

    # Tamaño máximo en bytes de un PDF al que se aplica OCR (0 sin límite, predeterminado: 0)
    crawler.document.ocr.pdf.max.size=0

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Propiedad
     - Predeterminado
     - Descripción
   * - ``crawler.document.ocr.enabled``
     - ``false``
     - Establézcala en ``true`` para activar el OCR.
   * - ``crawler.document.ocr.language``
     - ``eng``
     - Idioma(s) de Tesseract. Los varios idiomas se unen con ``+`` (por ejemplo, ``jpn+eng``). Deben estar instalados los datos de entrenamiento (traineddata) correspondientes. El chino simplificado es ``chi_sim`` y el chino tradicional es ``chi_tra``.
   * - ``crawler.document.ocr.timeout``
     - ``120``
     - Tiempo de espera de una ejecución de Tesseract (una imagen o una página de PDF), en segundos.
   * - ``crawler.document.ocr.pdf.max.size``
     - ``0``
     - No se aplica OCR a un PDF mayor que este tamaño en bytes. ``0`` significa sin límite. Consulte :ref:`ocr-pdf-max-size`.

También puede establecerlas como propiedades del sistema de la JVM.
Por ejemplo, indíquelas en ``FESS_JAVA_OPTS``. Resulta práctico en entornos Docker.

::

    -Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng

.. note::
   Reinicie |Fess| después de cambiar esta configuración.

.. _ocr-pdf-max-size:

Omitir el OCR en PDF grandes
----------------------------

Aplicar OCR a un PDF escaneado de un plano o un mapa de gran tamaño requiere mucho tiempo y memoria.
Con ``crawler.document.ocr.pdf.max.size``, no se aplica OCR a un PDF mayor que el tamaño indicado.
Por ejemplo, para excluir los PDF de más de 10 MB::

    crawler.document.ocr.pdf.max.size=10485760

Un PDF que supera el tamaño se indexa igualmente y puede encontrarse, por ejemplo, por su nombre de archivo. El contenido de un PDF escaneado sin texto queda vacío.
La extracción de texto de los PDF que contienen texto no cambia. La omisión del OCR se registra en ``fess-crawler.log``.

Un PDF que supera el :doc:`tamaño máximo de archivo que se indexa <crawler-basic>` (10 MB de forma predeterminada) se indexa sin su contenido y no se le aplica OCR, independientemente de esta propiedad (con ``crawler.ignore.max.content.length.exception=false`` no se indexa).
Para aplicar OCR a PDF de más de 10 MB, aumente ese límite en ``fess_config.properties``. Por ejemplo, para fijar en 50 MB el límite de los PDF::

    crawler.document.max.content.length.mimetypes=application/pdf=52428800

- Solo se comprueba el tamaño del archivo, no el número de páginas. Tampoco se aplica OCR a un PDF escaneado de varias páginas que supere el tamaño. A un PDF que no lo supere se le aplica OCR aunque sus páginas sean grandes.
- El límite se aplica también cuando una configuración de rastreo especifica ``config.tika.tesseract.config``.
- El límite se aplica a los PDF adjuntos a correos electrónicos (EML). No se aplica a los PDF contenidos en archivos ZIP, a los archivos de imagen ni a las imágenes incrustadas en documentos.

Uso del OCR con Docker
======================

Para usar el OCR en un entorno Docker, añada Tesseract a la imagen de |Fess|.
Construya una imagen con Tesseract usando ``compose/tesseract/Dockerfile`` de `docker-fess <https://github.com/codelibs/docker-fess>`__.

Ejemplo de ``compose/tesseract/Dockerfile``::

    FROM ghcr.io/codelibs/fess:15.11.0

    ARG TESSERACT_LANGS="eng jpn"

    RUN apk add --no-cache tesseract-ocr tesseract-ocr-data-osd \
        $(printf 'tesseract-ocr-data-%s ' $TESSERACT_LANGS)

Indique los idiomas que se instalarán en el argumento de compilación ``TESSERACT_LANGS``, como nombres de traineddata separados por espacios (por defecto, ``eng jpn``). Para leer chino simplificado, por ejemplo, asigne ``eng chi_sim`` a ``TESSERACT_LANGS`` y ``eng+chi_sim`` a ``crawler.document.ocr.language``.

En ``compose/compose.yaml``, sustituya la línea ``image:`` por el bloque ``build:`` siguiente y active la línea ``FESS_JAVA_OPTS``.

::

    services:
      fess01:
        # image: ghcr.io/codelibs/fess:15.11.0
        build:
          context: ./tesseract
          args:
            TESSERACT_LANGS: "${TESSERACT_LANGS:-eng jpn}"
        container_name: fess01
        environment:
          - "SEARCH_ENGINE_HTTP_URL=http://search01:9200"
          - "FESS_JAVA_OPTS=-Dfess.config.crawler.document.ocr.enabled=true -Dfess.config.crawler.document.ocr.language=jpn+eng"

Después del cambio, reconstruya la imagen e inicie los contenedores::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d --build

.. note::
   Si usa una imagen base que no es Alpine, como ``-noble``, añada Tesseract con el gestor de paquetes de esa distribución en lugar de ``apk``.
   Los repositorios estándar de Amazon Linux 2023 no incluyen el paquete ``tesseract``, así que para OCR use la imagen Alpine o la imagen ``-noble``.

Consulte :doc:`../install/install-docker` para más detalles.

Configuración por configuración de rastreo
==========================================

Si especifica ``config.tika.tesseract.config`` en el campo "Parámetro de configuración" de una configuración de rastreo, puede sobrescribir los ajustes de OCR solo para esa configuración de rastreo.

::

    config.tika.tesseract.config=tesseract.properties

``tesseract.properties`` es el nombre de un recurso del classpath, no una ruta del sistema de archivos.
Coloque el archivo en el directorio de configuración de |Fess|, que está en el classpath del rastreador.

- Paquete ZIP: ``app/WEB-INF/classes/``
- Paquete RPM/DEB: ``/etc/fess/``

En ``tesseract.properties``, escriba propiedades de ``TesseractOCRConfig`` de Tika.
Solo se aplican de forma fiable las claves simples, como ``language`` y ``timeoutMillis``.

::

    language=jpn
    preserveInterwordSpacing=true
    timeoutMillis=300000

``timeoutMillis`` se expresa en milisegundos (el ajuste global ``crawler.document.ocr.timeout`` se expresa en segundos).
|Fess| convierte la clave ``timeoutSeconds`` de Tika 3 en ``timeoutMillis`` (el valor multiplicado por 1000) y escribe una advertencia en ``fess-crawler.log``.
Una clave que ``TesseractOCRConfig`` no puede establecer se ignora, con una advertencia en el mismo registro.
``tesseractPath``, ``tessdataPath`` y ``imageMagickPath`` no tienen efecto en este archivo.

El archivo no se combina con los ajustes globales: una propiedad que el archivo no establece tiene el valor predeterminado de Tika, no el valor de ``crawler.document.ocr.*``. El valor predeterminado de ``language`` es ``eng``, el de ``timeoutMillis`` es ``120000`` y el de ``preserveInterwordSpacing`` es ``false``.
Escriba siempre ``language`` cuando indique este archivo.
Para reconocer japonés, chino o coreano, escriba también ``preserveInterwordSpacing=true``, que |Fess| establece para los ajustes globales. Sin él, Tesseract inserta un espacio entre los caracteres (por ejemplo, ``請 求 書``) y una búsqueda de ``請求書`` no encuentra el documento.

Indicar ``config.tika.tesseract.config`` también activa o desactiva el OCR para esa configuración de rastreo:

- El OCR se ejecuta para la configuración de rastreo aunque ``crawler.document.ocr.enabled`` sea ``false``. Esto se aplica a las imágenes, a las imágenes incrustadas en documentos y a los PDF escaneados. El comando ``tesseract`` sigue siendo necesario.
- Para desactivar el OCR en la configuración de rastreo aunque ``crawler.document.ocr.enabled`` sea ``true``, escriba ``skipOcr=true`` en el archivo.

Notas operativas
================

- El OCR consume mucha CPU y ralentiza considerablemente el rastreo. Considere reducir el número de hilos del rastreador o activar el OCR solo en las configuraciones de rastreo que lo necesiten.
- En las configuraciones de rastreo web nuevas, el patrón de URL excluidas predeterminado excluye las URL de imágenes (jpg, png, gif, etc.). Para rastrear imágenes de un sitio web, elimínelas de "URLs a excluir del rastreo". El rastreo de archivos incluye las imágenes.
- También se aplican los límites de tamaño del rastreador. Para el límite de tamaño de indexación por tipo de archivo (predeterminado: 10 MB), consulte :doc:`crawler-basic`.
- La precisión del OCR depende de la calidad del escaneo. En general, la escritura a mano no se reconoce bien.
- Tesseract puede no detectar la orientación de una página al revés con poco texto, por lo que conviene escanear las páginas en posición vertical.
- Los archivos indexados antes de activar el OCR no se procesan con OCR por sí solos. Con el rastreo incremental activado ("Comprobar fecha de última modificación" en :doc:`../admin/general-guide`), un archivo cuya fecha de modificación no ha cambiado no se vuelve a obtener al rastrear de nuevo. Para aplicar el OCR a esos archivos, desactive "Comprobar fecha de última modificación" durante un rastreo, o elimine los documentos del índice y vuelva a rastrear.

Notas de actualización
======================

Hasta la versión 15.8, el ``tika.xml`` incluido excluía ``org.apache.tika.parser.ocr.TesseractOCRParser``, por lo que el OCR seguía desactivado incluso con ``crawler.document.ocr.enabled=true``.
El ``tika.xml`` de la versión 15.9 no excluye este analizador.
La versión 15.11 usa Apache Tika 4, que no tiene archivo de configuración XML. |Fess| ya no incluye ``tika.xml`` ni lo lee. El OCR se activa con ``crawler.document.ocr.enabled``. También permanece desactivado si el archivo de propiedades de Tesseract de la configuración de rastreo define ``skipOcr=true``, si no existe el comando ``tesseract`` o si los ajustes de OCR no son válidos.

Para un ``tika.xml`` que quedó de una versión anterior y para el archivo de propiedades de una configuración de rastreo, consulte :ref:`upgrade-1510-tika`.

Verificación del OCR
====================

1. Cree una configuración de rastreo de archivos para una carpeta que contenga una imagen escaneada (una imagen con texto).
2. Ejecute el rastreo.
3. Busque una palabra que aparezca en la imagen y compruebe que la imagen aparece en los resultados de búsqueda.

Si la imagen no aparece, compruebe lo siguiente:

- ``tesseract --list-langs`` muestra el idioma que usa
- ``crawler.document.ocr.enabled`` es ``true``
- El ``fess-crawler.log`` del rastreo muestra ``OCR is enabled`` (la advertencia ``Tesseract OCR is not available`` indica que |Fess| no puede usar Tesseract)
