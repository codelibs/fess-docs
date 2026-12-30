======================================
Configuración Avanzada del Rastreador
======================================

Descripción General
===================

Esta guía explica la configuración avanzada del rastreador de |Fess|.
Para la configuración básica del rastreador, consulte :doc:`crawler-basic`.

.. warning::
   Las configuraciones de esta página pueden afectar al sistema completo.
   Al modificar la configuración, realice pruebas exhaustivas antes de aplicarlas en el entorno de producción.

Configuración General
=====================

Ubicación de los Archivos de Configuración
-------------------------------------------

La configuración avanzada del rastreador se realiza en los siguientes archivos:

- **Configuración principal**: ``/etc/fess/fess_config.properties`` (o ``app/WEB-INF/classes/fess_config.properties``)
- **Configuración de longitud de contenido**: ``app/WEB-INF/classes/crawler/contentlength.xml``
- **Configuración de componentes**: ``app/WEB-INF/classes/crawler/container.xml``

.. _config-env-override:

Sobrescritura de la configuración (opciones JVM y variables de entorno)
-----------------------------------------------------------------------

Un ajuste de ``fess_config.properties`` puede sobrescribirse al iniciar con una opción JVM o una variable de entorno, sin editar el archivo. Un ajuste de ``system.properties`` puede indicarse de la misma forma.

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Destino
     - Opción JVM
     - Variable de entorno
   * - Una clave de ``fess_config.properties``
     - ``-Dfess.config.<key>=valor``
     - ``FESS_CONFIG_<KEY>``
   * - Una clave de ``system.properties``
     - ``-Dfess.system.<key>=valor``
     - ``FESS_SYSTEM_<KEY>``
   * - Una clave ``tomcat.<name>`` de ``tomcat_config.properties``
     - ``-Dfess.tomcat.<name>=valor``
     - ``FESS_TOMCAT_<NAME>``

El nombre de la variable es el prefijo (``FESS_CONFIG_`` o ``FESS_SYSTEM_``) seguido de la clave en mayúsculas, con cada carácter que no sea una letra o un dígito sustituido por ``_``. Por ejemplo, ``http.proxy.password`` es ``FESS_CONFIG_HTTP_PROXY_PASSWORD``, ``rag.llm.gemini.api.key`` es ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` y ``rag.llm.name`` es ``FESS_SYSTEM_RAG_LLM_NAME``.

- Una clave de ``fess_config.properties`` se lee de la opción ``-D``, después de la variable de entorno, después de ``fess_config.properties`` y por último del valor predeterminado incluido con |Fess|.
- Para una clave de ``system.properties``, se usa el valor de ``system.properties`` (incluido uno establecido en Administración > Sistema > General) cuando existe. La opción ``-D`` y la variable de entorno se aplican solo cuando ``system.properties`` no tiene valor, y la opción ``-D`` tiene prioridad.
- Una clave de ``tomcat_config.properties`` se lee de la opción ``-D``, después de la variable de entorno y después del archivo. La variable de ``tomcat.sessionTimeout`` es ``FESS_TOMCAT_SESSIONTIMEOUT``. Estas opciones no se repiten en la línea de comandos de los procesos que inicia |Fess|.
- Una variable de entorno vacía cuenta como no definida. Una opción ``-D`` con valor vacío no oculta una variable de entorno que esté definida.
- Las variables son heredadas por los procesos que |Fess| inicia, como el rastreador.
- Un ajuste para el que no se respeta la opción ``-D`` tampoco respeta la variable de entorno.

Pase un secreto, como una contraseña o una clave de API, mediante una variable de entorno. Una opción ``-D`` forma parte de la línea de comandos que muestran ``ps`` y ``docker top``, y se repite en la línea de comandos de los procesos del rastreador, de sugerencias, de miniaturas y de fragmentos que |Fess| inicia. Cuando se pasa un secreto como opción ``-Dfess.config.*`` o ``-Dfess.system.*``, |Fess| escribe una advertencia en ``fess.log`` al iniciar. La advertencia nombra la clave y la variable, nunca el valor. Abarca las claves cuyos valores se enmascaran como secretos en Administración > Información del sistema (por ejemplo ``search_engine.password``, ``app.cipher.key`` y ``rag.llm.*.api.key``), y no una opción con valor vacío. Un ID de cliente SSO (``*.client.id``) se envía en la URL de la redirección de inicio de sesión y no es un secreto, por lo que no genera advertencia. Los valores de las variables ``FESS_CONFIG_*`` y ``FESS_SYSTEM_*`` se enmascaran en Administración > Información del sistema.

El lugar donde definir la variable depende de cómo se inicie |Fess|:

- Docker: páselo con ``environment:`` en ``compose.yaml`` o con ``docker run -e``. ``docker inspect`` muestra el valor a cualquiera que pueda usar el socket de Docker.
- Paquetes RPM / DEB (systemd): ``/etc/sysconfig/fess`` (``/etc/default/fess`` para DEB) se lee como un ``EnvironmentFile`` de systemd, por lo que debe añadir una línea ``FESS_CONFIG_<KEY>=valor`` sin ``export``. El script de init SysV pasa a |Fess| solo una lista fija de variables, así que escriba allí ``export FESS_CONFIG_<KEY>=valor``. Haga que el archivo sea legible solo por ``root``.

Script Predeterminado
---------------------

La propiedad ``crawler.default.script`` se eliminó en |Fess| 15.9, y cada regla de impulso de documento ahora selecciona su propio tipo de script en la pantalla :doc:`../admin/boostdoc-guide`.

Pool de Hilos HTTP
------------------

Configuración del pool de hilos del rastreador HTTP.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.http.thread_pool.size``
     - Tamaño del pool de hilos HTTP
     - ``0``

::

    # 0 para configuración automática
    crawler.http.thread_pool.size=0

Configuración de Procesamiento de Documentos
=============================================

Configuración Básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.max.site.length``
     - Longitud máxima de caracteres del campo de nombre del sitio
     - ``100``
   * - ``crawler.document.site.encoding``
     - Codificación del sitio del documento
     - ``UTF-8``
   * - ``crawler.document.unknown.hostname``
     - Valor alternativo para nombres de host desconocidos
     - ``unknown``
   * - ``crawler.document.use.site.encoding.on.english``
     - Usar codificación del sitio en documentos en inglés
     - ``false``
   * - ``crawler.document.append.data``
     - Agregar datos al documento
     - ``true``
   * - ``crawler.document.append.filename``
     - Agregar nombre de archivo al documento
     - ``false``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.max.site.length=100
    crawler.document.site.encoding=UTF-8
    crawler.document.unknown.hostname=unknown
    crawler.document.use.site.encoding.on.english=false
    crawler.document.append.data=true
    crawler.document.append.filename=false

Configuración de Procesamiento de Palabras
-------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.max.alphanum.term.size``
     - Longitud máxima de palabras alfanuméricas
     - ``20``
   * - ``crawler.document.max.symbol.term.size``
     - Longitud máxima de palabras con símbolos
     - ``10``
   * - ``crawler.document.duplicate.term.removed``
     - Eliminar palabras duplicadas
     - ``false``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Cambiar la longitud máxima alfanumérica a 50 caracteres
    crawler.document.max.alphanum.term.size=50

    # Cambiar la longitud máxima de símbolos a 20 caracteres
    crawler.document.max.symbol.term.size=20

    # Eliminar palabras duplicadas
    crawler.document.duplicate.term.removed=true

.. note::
   Aumentar ``max.alphanum.term.size`` permite indexar IDs largos, tokens, URLs, etc.
   en su forma completa, pero aumentará el tamaño del índice.

Configuración de Procesamiento de Caracteres
---------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.space.chars``
     - Definición de caracteres de espacio
     - ``u0009u000A...``
   * - ``crawler.document.fullstop.chars``
     - Definición de caracteres de punto final
     - ``u002eu06d4...``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Valores predeterminados (incluyendo caracteres Unicode)
    crawler.document.space.chars=u0009u000Au000Bu000Cu000Du001Cu001Du001Eu001Fu0020u00A0u1680u180Eu2000u2001u2002u2003u2004u2005u2006u2007u2008u2009u200Au200Bu200Cu202Fu205Fu3000uFEFFuFFFDu00B6

    crawler.document.fullstop.chars=u002eu06d4u2e3cu3002

Configuración de Protocolos
============================

Protocolos Compatibles
----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.web.protocols``
     - Protocolos para rastreo web
     - ``http,https``
   * - ``crawler.file.protocols``
     - Protocolos para rastreo de archivos
     - ``file,smb,smb1,ftp``
   * - ``crawler.crawling.data.encoding``
     - Codificación de datos de rastreo
     - ``UTF-8``

Un rastreo web solo sigue los protocolos de ``crawler.web.protocols`` y un rastreo de archivos solo los de ``crawler.file.protocols``; en ambos casos se incluyen los protocolos que añaden los plugins. Esto se aplica a las URL y rutas de inicio, y también a las URL que el rastreador encuentra durante el rastreo y añade a su cola, como los enlaces de los documentos, las URL de los sitemaps y los destinos de las redirecciones. Las URL con otros protocolos encontradas durante el rastreo se omiten, y esto solo se registra en el nivel DEBUG. Los rastreos de almacenes de datos no se ven afectados.

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.web.protocols=http,https
    crawler.file.protocols=file,smb,smb1,ftp
    crawler.crawling.data.encoding=UTF-8

Parámetros de Variables de Entorno
-----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.data.env.param.key.pattern``
     - Patrón de clave de parámetro de variable de entorno
     - ``^FESS_ENV_.*``

::

    # Variables de entorno que comienzan con FESS_ENV_ están disponibles en la configuración de rastreo
    crawler.data.env.param.key.pattern=^FESS_ENV_.*

Serializador de Datos
---------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.data.serializer``
     - Método de serialización para datos de rastreo
     - ``kryo``

::

    crawler.data.serializer=kryo

Configuración de robots.txt
============================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.ignore.robots.txt``
     - Ignorar robots.txt
     - ``false``
   * - ``crawler.ignore.robots.tags``
     - Ignorar etiquetas meta robots
     - ``false``
   * - ``crawler.ignore.content.exception``
     - Ignorar excepción de contenido
     - ``true``
   * - ``crawler.ignore.zip.bomb.exception``
     - Indexar con el comienzo de su texto un documento sospechoso de zip bomb
     - ``true``
   * - ``crawler.ignore.max.content.length.exception``
     - Indexar sin contenido un archivo o una página que supera el tamaño máximo
     - ``true``

Ejemplo de Configuración
-------------------------

::

    # Ignorar robots.txt (no recomendado)
    crawler.ignore.robots.txt=false

    # Ignorar etiquetas meta robots (incluyendo X-Robots-Tag)
    crawler.ignore.robots.tags=false

    # Ignorar excepciones de contenido
    crawler.ignore.content.exception=true

.. note::
   Un documento que el extractor Tika considera una zip bomb se indexa con los primeros 1.000.000 de caracteres de su texto, o sin contenido cuando estos no contienen texto, y se escribe una advertencia en el registro del rastreador. Con ``crawler.ignore.zip.bomb.exception=false``, o con ``crawler.ignore.content.exception=false``, se registra como URL de fallo y no se indexa. El extractor considera que un documento es una zip bomb cuando su texto supera ``crawler.document.tika.max.uncompression.size`` (por defecto: ``10000000``) caracteres y además ``crawler.document.tika.max.compression.ratio`` (por defecto: ``2``) veces el tamaño del archivo en bytes.

   Un archivo o una página que supera el tamaño máximo también se indexa sin su contenido. Con ``crawler.ignore.max.content.length.exception=false``, se registra como URL de fallo y no se indexa (consulte :doc:`crawler-basic`).

.. warning::
   Configurar ``crawler.ignore.robots.txt=true`` puede violar los términos de servicio del sitio.
   Tenga cuidado al rastrear sitios externos.

Configuración de Manejo de Errores
===================================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.failure.url.status.codes``
     - Códigos de estado HTTP considerados como fallo (separados por comas)
     - ``404,403,410,401,5xx``

Una clase como ``5xx`` representa todos los códigos de estado de 500 a 599.

Ejemplo de Configuración
-------------------------

::

    # Para no tratar 5xx (500–599) como URL de fallo, quite 5xx
    crawler.failure.url.status.codes=404,403,410,401

Configuración de Monitoreo del Sistema
=======================================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.system.monitor.interval``
     - Intervalo de monitoreo del sistema (segundos)
     - ``60``

::

    # Monitorear el sistema cada 30 segundos
    crawler.system.monitor.interval=30

Configuración de Hot Threads
-----------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.hotthread.ignore_idle_threads``
     - Ignorar hilos inactivos
     - ``true``
   * - ``crawler.hotthread.interval``
     - Intervalo de instantáneas
     - ``500ms``
   * - ``crawler.hotthread.snapshots``
     - Número de instantáneas
     - ``10``
   * - ``crawler.hotthread.threads``
     - Número de hilos a monitorear
     - ``3``
   * - ``crawler.hotthread.timeout``
     - Tiempo de espera
     - ``30s``
   * - ``crawler.hotthread.type``
     - Tipo de monitoreo
     - ``cpu``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.hotthread.ignore_idle_threads=true
    crawler.hotthread.interval=500ms
    crawler.hotthread.snapshots=10
    crawler.hotthread.threads=3
    crawler.hotthread.timeout=30s
    crawler.hotthread.type=cpu

Configuración de Metadatos
===========================

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.metadata.content.excludes``
     - Metadatos a excluir
     - ``resourceName,X-Parsed-By...``
   * - ``crawler.metadata.content.image.includes``
     - Metadatos que se añaden al contenido de una imagen
     - ``dc:title,dc:description...``
   * - ``crawler.metadata.name.mapping``
     - Mapeo de nombres de metadatos
     - ``title=title:string...``

Ejemplo de Configuración
-------------------------

::

    # Metadatos a excluir
    crawler.metadata.content.excludes=resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length

    # Metadatos que se añaden al contenido de una imagen (image/*)
    crawler.metadata.content.image.includes=dc:title,dc:description,dc:creator,dc:subject,dc:rights,w:Comments,Exif IFD0:Image Description,Exif IFD0:Artist,Exif IFD0:Copyright,Exif IFD0:Windows XP .*,Exif SubIFD:User Comment,Object Name,Headline,Caption/Abstract,By-line,By-line Title,Credit,Source,Copyright Notice,Sub-location,City,Province/State,Country/Primary Location Name,Special Instructions,tEXt tEXtEntry,iTXt iTXtEntry,zTXt zTXtEntry

    # Mapeo de nombres de metadatos
    crawler.metadata.name.mapping=\
        title=title:string\n\
        Title=title:string\n\
        dc:title=title:string

Los nombres de metadatos que empiezan por ``tk:``, ``X-TIKA:`` o ``zip:`` los elimina |Fess| antes de que lleguen al documento, figuren o no en ``crawler.metadata.content.excludes``. Por tanto, no se pueden usar en ``crawler.metadata.name.mapping`` ni en scripts. Tika 4 también cambió el nombre de muchos otros metadatos; para su efecto en ``crawler.metadata.name.mapping``, consulte :ref:`upgrade-1510-tika-metadata`.

Los metadatos de un documento cuyo tipo MIME es ``image/*`` se añaden al contenido solo si su nombre coincide con ``crawler.metadata.content.image.includes``, porque el resto de los metadatos de una imagen (su tamaño, su perfil de color y los ajustes de la cámara) no sirve para una búsqueda. De forma predeterminada son el título, la descripción, el autor, las palabras clave, los comentarios, los derechos de autor y los nombres de lugar de EXIF, XMP e IPTC, las propiedades del Explorador de Windows y los fragmentos de texto de un PNG. El resto de los metadatos se sigue extrayendo, por lo que se puede usar en ``crawler.metadata.name.mapping`` y en scripts. ``crawler.metadata.content.excludes`` también se aplica a los nombres que coinciden con la lista.

Configuración del Rastreador HTML
==================================

Configuración de XPath
----------------------

Configuración de XPath para extraer elementos HTML.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.html.content.xpath``
     - XPath del contenido
     - ``//BODY``
   * - ``crawler.document.html.lang.xpath``
     - XPath del idioma
     - ``//HTML/@lang``
   * - ``crawler.document.html.digest.xpath``
     - XPath del resumen
     - ``//META[@name='description']/@content``
   * - ``crawler.document.html.canonical.xpath``
     - XPath de URL canónica
     - ``//LINK[@rel='canonical'][1]/@href``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Configuración predeterminada
    crawler.document.html.content.xpath=//BODY
    crawler.document.html.lang.xpath=//HTML/@lang
    crawler.document.html.digest.xpath=//META[@name='description']/@content
    crawler.document.html.canonical.xpath=//LINK[@rel='canonical'][1]/@href

Ejemplos de XPath Personalizados
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Extraer solo un elemento div específico como contenido
    crawler.document.html.content.xpath=//DIV[@id='main-content']

    # Incluir también meta keywords en el resumen
    crawler.document.html.digest.xpath=//META[@name='description']/@content|//META[@name='keywords']/@content

Estas son opciones de todo el sistema y se aplican a todas las configuraciones de rastreo web.

.. note::

   Los cambios se aplican a los documentos a medida que se vuelven a rastrear y registrar en el índice.
   Si «Comprobar fecha de última modificación» (rastreo incremental) está habilitado en la configuración general,
   los documentos que no han cambiado desde el rastreo anterior (cuyo ``Last-Modified`` no es posterior a la
   fecha de última modificación del índice) no se vuelven a obtener y conservan el contenido extraído con el
   XPath anterior. Para aplicar el cambio a los documentos ya rastreados, reconstruya el índice, por ejemplo
   eliminando esos documentos del índice y volviendo a rastrear.

Para usar un XPath distinto en una configuración de rastreo, indíquelo en el campo «Parámetro de configuración»
de la configuración de rastreo web como se muestra a continuación.
En esa configuración de rastreo tiene prioridad sobre el valor de ``crawler.document.html.*.xpath``.
El idioma y el resumen también se pueden indicar con ``field.xpath.default.lang`` y ``field.xpath.default.digest``.

::

    field.xpath.default.content=//DIV[@id='main-content']

Procesamiento de Etiquetas HTML
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.html.pruned.tags``
     - Etiquetas HTML a eliminar
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
   * - ``crawler.document.html.max.digest.length``
     - Longitud máxima del resumen
     - ``120``
   * - ``crawler.document.html.default.lang``
     - Idioma predeterminado
     - (vacío)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Agregar etiquetas a eliminar
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form

    # Longitud del resumen a 200 caracteres
    crawler.document.html.max.digest.length=200

    # Idioma predeterminado a japonés
    crawler.document.html.default.lang=ja

Filtros de Patrón de URL
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.html.default.include.index.patterns``
     - Patrones de URL a incluir en el índice
     - (vacío)
   * - ``crawler.document.html.default.exclude.index.patterns``
     - Patrones de URL a excluir del índice
     - ``(?i).*(css|js|jpeg...)``
   * - ``crawler.document.html.default.include.search.patterns``
     - Patrones de URL a incluir en resultados de búsqueda
     - (vacío)
   * - ``crawler.document.html.default.exclude.search.patterns``
     - Patrones de URL a excluir de resultados de búsqueda
     - (vacío)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Patrón de exclusión predeterminado
    crawler.document.html.default.exclude.index.patterns=(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)

    # Indexar solo rutas específicas
    crawler.document.html.default.include.index.patterns=https://example\\.com/docs/.*

Configuración del Rastreador de Archivos
=========================================

Configuración Básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.file.name.encoding``
     - Codificación del nombre de archivo
     - (vacío)
   * - ``crawler.document.file.no.title.label``
     - Etiqueta para archivos sin título
     - ``No title.``
   * - ``crawler.document.file.ignore.empty.content``
     - Ignorar contenido vacío
     - ``false``
   * - ``crawler.document.file.max.title.length``
     - Longitud máxima del título
     - ``100``
   * - ``crawler.document.file.max.digest.length``
     - Longitud máxima del resumen
     - ``200``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Procesar nombres de archivo en Windows-31J
    crawler.document.file.name.encoding=Windows-31J

    # Etiqueta para archivos sin título
    crawler.document.file.no.title.label=Sin título

    # Ignorar archivos vacíos
    crawler.document.file.ignore.empty.content=true

    # Longitud de título y resumen
    crawler.document.file.max.title.length=200
    crawler.document.file.max.digest.length=500

Procesamiento de Contenido
---------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.file.append.meta.content``
     - Agregar metadatos al contenido
     - ``true``
   * - ``crawler.document.file.append.body.content``
     - Agregar cuerpo al contenido
     - ``true``
   * - ``crawler.document.file.default.lang``
     - Idioma predeterminado
     - (vacío)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    crawler.document.file.append.meta.content=true
    crawler.document.file.append.body.content=true
    crawler.document.file.default.lang=ja

Filtros de Patrón de URL de Archivos
-------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.file.default.include.index.patterns``
     - Patrones a incluir en el índice
     - (vacío)
   * - ``crawler.document.file.default.exclude.index.patterns``
     - Patrones a excluir del índice
     - (vacío)
   * - ``crawler.document.file.default.include.search.patterns``
     - Patrones a incluir en resultados de búsqueda
     - (vacío)
   * - ``crawler.document.file.default.exclude.search.patterns``
     - Patrones a excluir de resultados de búsqueda
     - (vacío)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Indexar solo extensiones específicas
    crawler.document.file.default.include.index.patterns=.*\\.(pdf|docx|xlsx|pptx)$

    # Excluir carpetas temp
    crawler.document.file.default.exclude.index.patterns=.*/temp/.*

Anulación de Detección de Tipo MIME
-------------------------------------

De forma predeterminada, |Fess| utiliza Apache Tika para la detección de tipo MIME basada en contenido.
En algunos casos, la detección basada en contenido puede producir resultados incorrectos.
Por ejemplo, los archivos SQL de Oracle que comienzan con comentarios ``REM`` pueden ser
detectados erróneamente como archivos por lotes (``application/x-bat``) porque la palabra clave
``REM`` coincide con el patrón mágico de los archivos por lotes.

La propiedad ``crawler.document.mimetype.extension.overrides`` permite anular la detección
de tipo MIME basándose en extensiones de archivo, omitiendo la detección basada en contenido
para tipos de archivo específicos.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.mimetype.extension.overrides``
     - Asignaciones de extensión a tipo MIME (una por línea, formato: ``.ext=mime/type``)
     - (vacío)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Anular la detección de tipo MIME para archivos SQL
    crawler.document.mimetype.extension.overrides=\
    .sql=text/x-sql\n\
    .plsql=text/x-plsql\n\
    .pls=text/x-plsql

Cada línea contiene una asignación en el formato ``.ext=mime/type``.
Las asignaciones múltiples se separan con ``\n`` (nueva línea).
La coincidencia de extensiones no distingue entre mayúsculas y minúsculas (``.SQL`` y ``.sql`` se tratan igual).

.. note::
   Cuando una extensión de archivo coincide con una entrada en este mapa, el tipo MIME configurado
   se devuelve inmediatamente sin realizar la detección basada en contenido.
   Los archivos con extensiones que no están en el mapa continúan usando la detección normal de Tika.

Configuración de Caché
======================

Caché de Documentos
-------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``crawler.document.cache.enabled``
     - Habilitar caché de documentos
     - ``true``
   * - ``crawler.document.cache.max.size``
     - Tamaño máximo de caché (bytes)
     - ``2621440`` (2.5MB)
   * - ``crawler.document.cache.supported.mimetypes``
     - Tipos MIME a almacenar en caché
     - ``text/html``
   * - ``crawler.document.cache.html.mimetypes``
     - Tipos MIME a tratar como HTML
     - ``text/html``

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    # Habilitar caché de documentos
    crawler.document.cache.enabled=true

    # Tamaño de caché a 5MB
    crawler.document.cache.max.size=5242880

    # Tipos MIME a almacenar en caché
    crawler.document.cache.supported.mimetypes=text/html,application/xhtml+xml

    # Tipos MIME a tratar como HTML
    crawler.document.cache.html.mimetypes=text/html,application/xhtml+xml

.. note::
   Al habilitar la caché, se muestra un enlace de caché en los resultados de búsqueda,
   lo que permite a los usuarios ver el contenido en el momento del rastreo.

Opciones de JVM
===============

Puede configurar las opciones de JVM para el proceso del rastreador.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``jvm.crawler.options``
     - Opciones de JVM del rastreador
     - ``-Xms128m``, ``-Xmx512m``, ...

Configuración Predeterminada
-----------------------------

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
   Lo anterior muestra solo las opciones principales. Los valores predeterminados reales incluyen aproximadamente 40 opciones que cubren tiempos de espera jcifs SMB, configuración de Netty, configuración de Log4j, configuración detallada de G1GC, configuración de PDFBox, etc.
   Consulte ``fess_config.properties`` para los valores predeterminados completos.
   Al personalizar, cambie solo las opciones necesarias y mantenga los demás valores predeterminados.

.. note::
   Escriba una opción por línea y termine cada línea con ``\n\``. ``\n`` es el separador y la ``\`` final continúa el valor en la línea siguiente. ``...`` representa las líneas omitidas.
   |Fess| divide el valor en ``\n`` y pasa cada elemento a la JVM como un único argumento. Si separa las opciones con espacios, como en ``-Xms128m -Xmx512m``, todo el texto se convierte en un solo argumento, la JVM no se inicia y el rastreo no se ejecuta.
   Al definir esta propiedad se reemplazan todas las opciones predeterminadas, por lo que debe conservar los valores predeterminados de ``fess_config.properties`` y modificar solo las líneas que desee cambiar.

Descripción de las Opciones Principales
----------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Opción
     - Descripción
   * - ``-Xms128m``
     - Tamaño inicial del heap (128MB)
   * - ``-Xmx512m``
     - Tamaño máximo del heap (512MB)
   * - ``-XX:MaxMetaspaceSize=128m``
     - Tamaño máximo del Metaspace (128MB)
   * - ``-XX:+UseG1GC``
     - Usar recolector de basura G1
   * - ``-XX:MaxGCPauseMillis=60000``
     - Objetivo de tiempo de pausa del GC (60 segundos)
   * - ``-XX:-HeapDumpOnOutOfMemoryError``
     - Deshabilitar heap dump en OutOfMemory

Ejemplos de Configuración Personalizada
----------------------------------------

Los ejemplos siguientes muestran solo las líneas del valor predeterminado que se modifican. Deje sin cambios el resto de las líneas.

**Al rastrear archivos grandes:**

::

    -Xms256m\n\
    -Xmx2g\n\
    -XX:MaxMetaspaceSize=256m\n\

**Durante depuración:**

::

    -XX:+HeapDumpOnOutOfMemoryError\n\
    -XX:HeapDumpPath=/tmp/crawler_dump.hprof\n\

Sustituya la línea predeterminada ``-XX:-HeapDumpOnOutOfMemoryError`` por estas dos líneas.

Para más detalles, consulte :doc:`setup-memory`.

.. _crawler-smb-encryption:

Configuración del cliente SMB
-----------------------------

El cliente SMB del rastreador (``smb://``) lee su configuración ``jcifs.*`` solo de las propiedades del sistema de la JVM del proceso del rastreador. Establézcala como opciones ``-D`` en ``jvm.crawler.options``, como hace el valor predeterminado con los tiempos de espera de SMB. Una línea ``jcifs.*`` en el «Parámetro de configuración» de una configuración de rastreo de archivos no llega al cliente SMB.

**Para un servidor que exige cifrado SMB3:**

Con la configuración predeterminada el cliente no ofrece cifrado, por lo que no se puede rastrear un recurso compartido que lo exige, ya sea porque todo el servidor exige cifrado (por ejemplo, Samba con ``server smb encrypt = required``) o porque lo exige el propio recurso: el rastreo falla con ``SmbAuthException: Access is denied.`` y no se indexa nada de él. Añada la siguiente línea al valor de ``jvm.crawler.options`` y conserve las demás líneas:

::

    -Djcifs.client.encryptionEnabled=true\n\

El cliente ofrece entonces el cifrado. Cifra las sesiones y los recursos compartidos para los que el servidor lo pide, incluido un servidor que solo lo prefiere (Samba con ``server smb encrypt = desired``), y lee los demás servidores sin cifrado como antes. La opción se aplica a todas las configuraciones de rastreo de archivos.

Con esta opción falla el acceso sin cuenta (sin autenticación de archivos) a un servidor con ``server smb encrypt = desired``: un recurso compartido de invitado que sin la opción se puede leer así falla entonces con ``Encryption is required but no session key is available``. Para un servidor así, configure una autenticación de archivos con una cuenta.

Para cifrar todas las conexiones SMB desde el principio, use en su lugar la siguiente línea:

::

    -Djcifs.client.encryptionRequired=true\n\

Una conexión que no se puede cifrar falla entonces en lugar de continuar sin cifrar: un servidor o una versión del protocolo sin cifrado SMB3, y una sesión anónima.

El trabajo de miniaturas lee los archivos en un proceso propio, iniciado con ``jvm.thumbnail.options``. Si se generan miniaturas para archivos de un recurso compartido así, añada también allí la línea que añadió a ``jvm.crawler.options``.

Un archivo descargado desde los resultados de búsqueda lo lee el propio proceso del servidor de |Fess|. Para los archivos de un recurso compartido que exige cifrado, añada la opción elegida, sin ``\n\``, también a ``FESS_JAVA_OPTS``: en ``bin/fess.in.sh`` (``bin\fess.in.bat`` en Windows) o, con Docker, en la variable de entorno ``FESS_JAVA_OPTS`` del contenedor.

``smb1://`` usa SMB1, que no tiene cifrado.

Optimización del Rendimiento
=============================

Optimización de la Velocidad de Rastreo
----------------------------------------

**1. Ajuste del Número de Hilos**

Puede mejorar la velocidad de rastreo aumentando el número de rastreos paralelos.

::

    # Ajustar el número de hilos en la configuración de rastreo de la interfaz administrativa
    Número de hilos: 10

Sin embargo, tenga cuidado con la carga en el servidor objetivo.

**2. Ajuste de Tiempos de Espera**

Para sitios con respuesta lenta, ajuste los tiempos de espera.

::

    # Agregar a «Parámetro de configuración» en la configuración de rastreo
    client.connectionTimeout=10000
    client.soTimeout=30000

**3. Exclusión de Contenido Innecesario**

Excluir imágenes, CSS, archivos JavaScript, etc. puede mejorar la velocidad de rastreo.

::

    # Patrón de URL de exclusión
    .*\.(jpg|jpeg|png|gif|css|js|ico)$

**4. Configuración de Reintentos**

El número de reintentos del rastreo HTTP (predeterminado 5) y el intervalo de reintento (predeterminado 500 ms) son valores fijos integrados y no pueden modificarse desde el campo «Parámetro de configuración» de una configuración de rastreo. Para reducir el tiempo de espera ante URLs que no responden, ajuste los tiempos de espera descritos anteriormente o excluya las URLs innecesarias.

Optimización del Uso de Memoria
--------------------------------

**1. Ajuste del Tamaño del Heap**

Modifique las líneas ``-Xms128m`` y ``-Xmx512m`` del valor predeterminado de la siguiente manera.

::

    -Xms256m\n\
    -Xmx1g\n\

**2. Ajuste del Tamaño de Caché**

::

    # 1MB
    crawler.document.cache.max.size=1048576

**3. Omisión del Contenido de Archivos Grandes**

::

    # Agregar a «Parámetro de configuración» en la configuración de rastreo
    client.maxContentLength=10485760

Un archivo más grande se indexa por su nombre, sin su contenido (consulte :doc:`crawler-basic`).

Para más detalles, consulte :doc:`setup-memory`.

Mejora de la Calidad del Índice
--------------------------------

**1. Optimización de XPath**

Excluya elementos innecesarios (navegación, publicidad, etc.).

::

    crawler.document.html.content.xpath=//DIV[@id='main-content']
    crawler.document.html.pruned.tags=noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow],form,iframe

**2. Optimización del Resumen**

::

    crawler.document.html.max.digest.length=200

**3. Mapeo de Metadatos**

::

    crawler.metadata.name.mapping=\
        title=title:string\n\
        description=digest:string\n\
        keywords=label:string

Solución de Problemas
=====================

Falta de Memoria
----------------

**Síntomas:**

- Se registra ``OutOfMemoryError`` en ``fess-crawler.log``
- El rastreo se detiene a mitad de camino

**Soluciones:**

1. Aumentar el tamaño del heap del rastreador (modifique las líneas ``-Xms`` y ``-Xmx`` del valor predeterminado de ``jvm.crawler.options``)

   ::

       -Xms256m\n\
       -Xmx2g\n\

2. Reducir el número de hilos paralelos

3. Excluir archivos grandes

Para más detalles, consulte :doc:`setup-memory`.

Rastreo Lento
-------------

**Síntomas:**

- El rastreo tarda demasiado tiempo
- Se producen tiempos de espera frecuentes

**Soluciones:**

1. Aumentar el número de hilos (tenga cuidado con la carga del servidor objetivo)

2. Ajustar los tiempos de espera

   ::

       client.connectionTimeout=5000
       client.soTimeout=10000

3. Excluir URLs innecesarias

No se Puede Extraer Contenido Específico
-----------------------------------------

**Síntomas:**

- El texto de la página no se extrae correctamente
- La información importante no se incluye en los resultados de búsqueda

**Soluciones:**

1. Verificar y ajustar el XPath

   ::

       crawler.document.html.content.xpath=//DIV[@class='content']

2. Verificar las etiquetas eliminadas

   ::

       crawler.document.html.pruned.tags=script,style

3. Para contenido generado dinámicamente con JavaScript, considere métodos alternativos (como rastreo de API)

Caracteres Corruptos
--------------------

**Síntomas:**

- Se producen caracteres corruptos en los resultados de búsqueda
- Ciertos idiomas no se muestran correctamente

**Soluciones:**

1. Verificar la configuración de codificación

   ::

       crawler.document.site.encoding=UTF-8
       crawler.crawling.data.encoding=UTF-8

2. Configurar la codificación de nombres de archivo

   ::

       crawler.document.file.name.encoding=Windows-31J

3. Verificar errores de codificación en los registros

   ::

       grep -i "encoding" /var/log/fess/fess-crawler.log

Mejores Prácticas
=================

1. **Verificar en Entorno de Prueba**

   Realice pruebas exhaustivas en un entorno de prueba antes de aplicar en producción.

2. **Ajuste Gradual**

   No realice cambios grandes a la configuración de una sola vez, ajuste gradualmente y verifique los efectos.

3. **Monitoreo de Registros**

   Después de cambiar la configuración, monitoree los registros para verificar que no haya errores o problemas de rendimiento.

   ::

       tail -f /var/log/fess/fess-crawler.log

4. **Copia de Seguridad**

   Siempre realice una copia de seguridad antes de modificar archivos de configuración.

   ::

       cp /etc/fess/fess_config.properties /etc/fess/fess_config.properties.bak

5. **Documentación**

   Documente los cambios realizados en la configuración y su justificación.

Configuración del Rastreador S3/GCS
====================================

Rastreador S3
-------------

.. note::
   La compatibilidad con Amazon S3 y el almacenamiento compatible con S3 proviene del plugin
   ``fess-storage-s3``, que no forma parte de la distribución. Instálelo desde la página
   **Sistema > Plugin** de la pantalla de administración o con
   ``bin/fess-setup install plugin fess-storage-s3``.

Configuración para rastrear Amazon S3 y almacenamiento compatible con S3 (shelfgate, etc.).
Escriba lo siguiente en «Parámetro de configuración» de la configuración de rastreo de archivos.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parámetro
     - Descripción
     - Valor Predeterminado
   * - ``client.endpoint``
     - URL del endpoint de S3
     - (obligatorio)
   * - ``client.accessKey``
     - Clave de acceso
     - (obligatorio)
   * - ``client.secretKey``
     - Clave secreta
     - (obligatorio)
   * - ``client.region``
     - Región de AWS
     - ``us-east-1``
   * - ``client.maxContentLength``
     - Tamaño máximo (bytes) de los objetos a obtener; un objeto más grande se indexa sin su contenido (consulte ``crawler.ignore.max.content.length.exception``)
     - (ilimitado)
   * - ``client.maxCachedContentSize``
     - Tamaño máximo (bytes) almacenado en memoria caché; el contenido mayor utiliza un archivo temporal
     - ``1048576`` (1MB)
   * - ``client.accessTimeout``
     - Tiempo de espera de acceso (segundos). Se deshabilita cuando no está configurado
     - (ilimitado)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    client.endpoint=https://s3.ap-northeast-1.amazonaws.com
    client.accessKey=AKIAIOSFODNN7EXAMPLE
    client.secretKey=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client.region=ap-northeast-1

Rastreador GCS
--------------

.. note::
   La compatibilidad con Google Cloud Storage proviene del plugin ``fess-storage-gcs``, que no
   forma parte de la distribución. Instálelo desde la página **Sistema > Plugin** de la
   pantalla de administración o con ``bin/fess-setup install plugin fess-storage-gcs``.

Configuración para rastrear Google Cloud Storage.
Escriba lo siguiente en «Parámetro de configuración» de la configuración de rastreo de archivos.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parámetro
     - Descripción
     - Valor Predeterminado
   * - ``client.projectId``
     - ID del proyecto de Google Cloud
     - (obligatorio)
   * - ``client.credentialsFile``
     - Ruta del archivo JSON de la cuenta de servicio
     - (opcional)
   * - ``client.endpoint``
     - Endpoint personalizado
     - (opcional)
   * - ``client.maxContentLength``
     - Tamaño máximo (bytes) de los objetos a obtener; un objeto más grande se indexa sin su contenido (consulte ``crawler.ignore.max.content.length.exception``)
     - (ilimitado)
   * - ``client.maxCachedContentSize``
     - Tamaño máximo (bytes) almacenado en memoria caché; el contenido mayor utiliza un archivo temporal
     - ``1048576`` (1MB)
   * - ``client.accessTimeout``
     - Tiempo de espera de acceso (segundos). Se deshabilita cuando no está configurado
     - (ilimitado)

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~~

::

    client.projectId=my-gcp-project
    client.credentialsFile=/etc/fess/gcs-credentials.json

.. note::
   Si omite ``credentialsFile``, se usará la variable de entorno ``GOOGLE_APPLICATION_CREDENTIALS``.

Rastreo de Contenido Dinámico (Playwright)
==========================================

Las páginas renderizadas mediante JavaScript (como las SPA) solo devuelven el
HTML previo al renderizado al rastreador HTTP habitual, por lo que su texto
principal nunca se indexa. El rastreador Playwright renderiza primero la página
en un navegador sin interfaz gráfica y después obtiene el contenido.

Habilitación
------------

Escriba lo siguiente en «Parámetro de configuración» de una configuración de
rastreo web.

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*

La parte que sigue a ``playwright:`` es una expresión regular de las URL que se
obtendrán con Playwright. En el ejemplo anterior, todas las URL HTTP/HTTPS se
obtienen con Playwright. Para usar Playwright únicamente en determinados
sitios, especifíquelos de la siguiente manera.

::

    client.crawlerClients=playwright:https://example\.com/app/.*

.. note::
   Los binarios del navegador de Playwright no se incluyen en el paquete de
   |Fess|. Se descargan durante el primer rastreo, por lo que en un entorno sin
   acceso a la red externa debe instalarlos previamente con el usuario del
   sistema operativo que ejecuta el rastreador.

   ::

       npx playwright install --with-deps

.. note::
   Desde 15.9, el ejecutable de Node.js que utiliza Playwright tampoco forma parte
   del paquete de |Fess|. Instálelo con la orden siguiente; ``bin/fess.in.sh`` lo
   detecta y pasa ``PLAYWRIGHT_NODEJS_PATH`` al proceso del rastreador.

   ::

       $ bin/fess-setup install nodejs

   Para utilizar un Node.js situado en otro lugar, establezca
   ``PLAYWRIGHT_NODEJS_PATH`` en ``bin/fess.in.sh`` con la ruta completa del
   ejecutable. Playwright no consulta ``PATH``.

Parámetros de Configuración
---------------------------

Los siguientes parámetros se escriben en «Parámetro de configuración» de una
configuración de rastreo con el prefijo ``client.``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Parámetro
     - Descripción
     - Valor Predeterminado
   * - ``client.renderedState``
     - Estado de carga que se espera antes de obtener el contenido. Especifique ``LOAD``, ``DOMCONTENTLOADED`` o ``NETWORKIDLE`` en mayúsculas
     - ``NETWORKIDLE``
   * - ``client.renderedStateTimeout``
     - Límite de espera de ``renderedState`` (milisegundos). Con un valor menor o igual que cero se usa el valor predeterminado de Playwright (30000)
     - ``0``
   * - ``client.navigationTimeout``
     - Límite de una navegación (milisegundos). Con un valor menor o igual que cero se usa el valor predeterminado de Playwright (30000)
     - (sin configurar)
   * - ``client.contentWaitDuration``
     - Espera adicional tras alcanzar ``renderedState`` y antes de obtener el contenido (milisegundos)
     - ``0``
   * - ``client.sharedClient``
     - Compartir el worker (navegador) de Playwright entre todos los clientes
     - ``false``
   * - ``client.blockedResourceTypes``
     - Tipos de recursos que el navegador no debe obtener (separados por comas)
     - (vacío)
   * - ``client.ignoreHttpsErrors``
     - Ignorar los errores de validación del certificado HTTPS
     - ``false``
   * - ``client.proxyBypass``
     - Hosts que omiten el proxy (separados por comas)
     - (vacío)

.. note::
   Una página que se redirige a sí misma a otra con ``location.replace(...)`` o ``<meta http-equiv="refresh" content="0;url=...">`` se trata como una redirección: el destino se comprueba con los filtros de URL de la configuración de rastreo y se indexa con su propia URL, y un destino fuera del rastreo se omite sin crear una URL con error. Una redirección que se activa después de alcanzar ``client.renderedState`` (por ejemplo, un temporizador de unos segundos con ``NETWORKIDLE``) indexa la página tal como era antes de la redirección; ``client.contentWaitDuration`` puede cubrir ese caso.

Ejemplo de Configuración
~~~~~~~~~~~~~~~~~~~~~~~~

::

    client.crawlerClients=playwright:http://.*,playwright:https://.*
    client.renderedState=NETWORKIDLE
    client.renderedStateTimeout=20000
    client.navigationTimeout=60000
    client.contentWaitDuration=1000
    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

.. note::
   El User-Agent y los encabezados de solicitud definidos en la configuración
   de rastreo se utilizan tal cual. Los parámetros comunes como
   ``client.proxyHost``, ``client.proxyPort`` y ``client.maxContentLength``
   también se aplican al navegador.
   La autenticación web se trata en parte de otra forma; consulte :doc:`../admin/webauth-guide`.

.. note::
   Un cliente de Playwright utiliza una única página del navegador y sus
   solicitudes se procesan en serie. Aumentar el número de hilos en la
   configuración de rastreo no acelera proporcionalmente la obtención con
   Playwright.

Elementos Configurables Solo en la Definición DI
------------------------------------------------

Los siguientes elementos no se pueden cambiar desde «Parámetro de
configuración». Para modificarlos, cree
``app/WEB-INF/classes/crawler/client+playwrightClient.xml`` y redefina el
componente ``playwrightClient``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Valor Predeterminado
   * - ``browserName``
     - Navegador que se utilizará: ``chromium``, ``firefox`` o ``webkit``
     - ``chromium``
   * - ``launchOptions``
     - Opciones de inicio del navegador (``BrowserType.LaunchOptions``)
     - ``headless=true``
   * - ``newContextOptions``
     - Opciones del contexto del navegador (``Browser.NewContextOptions``)
     - (ninguno)
   * - ``downloadTimeout``
     - Límite de espera para la descarga de un archivo (segundos)
     - ``15``
   * - ``closeTimeout``
     - Límite de espera para el cierre del navegador (segundos)
     - ``15``

Ejemplo de Configuración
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
   Al redefinir ``playwrightClient``, la definición del componente que el
   plugin tiene en ``crawler/client++.xml`` se reemplaza por completo. Las
   propiedades que no escriba vuelven a sus valores predeterminados, por lo
   que debe escribir todas las propiedades que necesite, como en el ejemplo
   anterior. Tampoco copie ``crawler/client++.xml`` tal cual en esa
   ubicación: el mismo componente quedaría registrado dos veces y el inicio
   fallaría.

.. warning::
   ``downloadTimeout`` y ``closeTimeout`` se expresan en segundos, mientras que
   ``navigationTimeout``, ``renderedStateTimeout`` y ``contentWaitDuration`` se
   expresan en milisegundos. Tenga cuidado de no confundirlos.

Bloqueo de Recursos Innecesarios
--------------------------------

``client.blockedResourceTypes`` admite una lista separada por comas de los
tipos de recursos que el navegador no debe obtener. Los valores son los tipos
de recurso de Playwright (``stylesheet``, ``image``, ``media``, ``font``,
``script``, ``texttrack``, ``xhr``, ``fetch``, ``eventsource``,
``websocket``, ``manifest``, ``other``, ``ping``, ``cspreport`` y
``beacon``). De forma predeterminada no se bloquea nada.

``image``, ``media``, ``font``, ``ping``, ``beacon`` y ``cspreport`` son el
conjunto que se puede especificar de forma segura. Los tres últimos son
tráfico de seguimiento de tipo baliza que la página nunca vuelve a leer.

::

    client.blockedResourceTypes=image,media,font,ping,beacon,cspreport

Especifique únicamente los tipos que el rastreo no lee. Obtener menos recursos
de los que la página necesita solo para mostrarse (como imágenes y fuentes) reduce tanto el tiempo que tarda
el rastreo como el volumen de datos transferidos.

.. warning::
   No especifique ``document``. Se bloquearía la obtención de la propia
   página y el rastreo no podría llevarse a cabo, por lo que se ignora y se
   emite una advertencia.

.. note::
   También se emite una advertencia al especificar un tipo que no figura en
   la lista anterior. Un error tipográfico en plural como ``images`` no
   coincide con ninguna solicitud, por lo que no bloquea nada. Además, la
   lista anterior es la unión de los tipos que informan los tres motores de
   navegador, por lo que hay tipos que el navegador utilizado nunca informa:
   ``texttrack`` solo lo informa Chromium, y WebKit no informa ni ``media``
   ni ``manifest``. Especificar un tipo que no se informa simplemente no
   bloquea nada.

.. note::
   Bloquear ``script`` o ``xhr`` impide que JavaScript renderice la página, lo
   que anula el propósito de usar Playwright. Resulta útil en un rastreo
   dirigido únicamente a páginas renderizadas en el servidor, pero
   normalmente debe elegir entre los tipos que se pueden especificar de
   forma segura indicados anteriormente.

Cambios en 15.8
---------------

Al actualizar desde la versión 15.7 o anterior, el comportamiento del
rastreador Playwright ha cambiado de la siguiente manera.

- **User-Agent**: el User-Agent de la configuración de rastreo ahora se envía
  realmente desde el navegador. En 15.7 y versiones anteriores se enviaba el
  valor predeterminado del navegador ``HeadlessChrome/...``. En los sitios
  que varían su respuesta según el User-Agent, el contenido obtenido puede
  cambiar.

- **Encabezados de solicitud**: los encabezados de solicitud de la
  configuración de rastreo ahora se aplican al navegador. Cuando el mismo
  nombre de encabezado aparece más de una vez, los valores se combinan en un
  único valor separado por comas.

- **Descargas a través de una redirección**: la URL registrada ahora es el
  destino de la redirección (la URL que devolvió realmente el archivo). Si el
  destino de la redirección es una URL fuera del alcance del rastreo, se
  excluye por estar fuera de alcance.

- **Espera de** ``renderedState``: que se agote el tiempo de espera ya no
  se considera un fallo; se utiliza tal cual el contenido que se hubiera
  cargado en ese momento. También se pueden indexar las páginas que nunca
  alcanzan ``NETWORKIDLE``.

- **Especificación de los tiempos de espera**: se han añadido
  ``client.navigationTimeout`` y ``client.renderedStateTimeout``, que limitan
  el tiempo de carga de la página completa. ``client.connectionTimeout`` y
  ``client.soTimeout`` son tiempos de espera por socket y no se aplican al
  navegador.

Información de Referencia
==========================

- :doc:`crawler-basic` - Configuración básica del rastreador
- :doc:`crawler-thumbnail` - Configuración de miniaturas
- :doc:`setup-memory` - Configuración de memoria
- :doc:`admin-logging` - Configuración de registros
- :doc:`search-advanced` - Configuración avanzada de búsqueda
