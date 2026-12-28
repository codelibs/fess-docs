========================================================================================
Configuración del Rastreador: Rastreo Web, de Servidores de Archivos y de Bases de Datos
========================================================================================

Descripción General
===================

El rastreador de |Fess| es una función que recopila automáticamente contenido de sitios web, sistemas de archivos y otros, y lo registra en el índice de búsqueda.
Desde la búsqueda en sitios web mediante el rastreador web, pasando por la búsqueda en servidores de archivos mediante el rastreador de archivos, hasta la búsqueda en bases de datos y otras fuentes de datos mediante el rastreador de almacén de datos, es posible construir con un único |Fess| una búsqueda de texto completo transversal a todas sus fuentes.
Esta guía describe los conceptos básicos del rastreador y los métodos de configuración.

Para el rastreo de bases de datos y otras fuentes de datos, consulte :doc:`datastore/ds-database` y :doc:`datastore/ds-overview`. Para mejorar la relevancia en todo el contenido rastreado con búsqueda híbrida (palabras clave + semántica), consulte :doc:`rank-fusion`.

Conceptos Básicos del Rastreador
=================================

Qué es un Rastreador
--------------------

Un rastreador (Crawler) es un programa que recopila automáticamente contenido siguiendo enlaces, comenzando desde URLs o rutas de archivo especificadas.

El rastreador de |Fess| tiene las siguientes características:

- **Soporte multi-protocolo**: HTTP/HTTPS, sistemas de archivos, SMB, FTP, etc.
- **Ejecución programada**: Rastreo automático periódico
- **Rastreo incremental**: Actualiza solo el contenido modificado
- **Procesamiento paralelo**: Rastreo simultáneo de múltiples URLs
- **Cumplimiento de robots**: Respeta robots.txt

Tipos de Rastreador
-------------------

En |Fess|, existen los siguientes tipos de rastreador según el objetivo.

.. list-table:: Tipos de Rastreador
   :header-rows: 1
   :widths: 20 40 40

   * - Tipo
     - Objetivo
     - Uso
   * - **Rastreador Web**
     - Sitios web (HTTP/HTTPS)
     - Sitios web públicos, sitios web dentro de intranet
   * - **Rastreador de Archivos**
     - Sistema de archivos, SMB, FTP
     - Servidores de archivos, carpetas compartidas
   * - **Rastreador de Almacén de Datos**
     - Bases de datos
     - Fuentes de datos como RDB, CSV, JSON

Creación de Configuración de Rastreo
=====================================

Agregar Configuración Básica de Rastreo
----------------------------------------

1. **Acceder a la Pantalla de Administración**

   Acceda a ``http://localhost:8080/admin`` en su navegador e inicie sesión como administrador.

2. **Abrir Pantalla de Configuración del Rastreador**

   Seleccione "Rastreador" → "Web" o "Sistema de archivos" del menú izquierdo.

3. **Crear Nueva Configuración**

   Haga clic en el botón "Crear nuevo".

4. **Ingresar Información Básica**

   - **Nombre**: Nombre de identificación de la configuración de rastreo (ej: Wiki Corporativo)
   - **URL**: URL de inicio del rastreo (ej: ``https://wiki.example.com/``)
   - **Intervalo**: Intervalo de acceso por URL en milisegundos (ej: 10000)
   - **Número de hilos**: Número de rastreos paralelos (ej: 5)
   - **Profundidad**: Profundidad de niveles de enlaces a seguir (ej: 3)

5. **Guardar**

   Haga clic en el botón "Crear" para guardar la configuración.

Ejemplos de Configuración del Rastreador Web
---------------------------------------------

Rastreo de Sitio de Intranet Corporativa
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nombre: Portal Corporativo
    URL: http://intranet.example.com/
    Intervalo de Rastreo: 1 vez al día
    Número de Hilos: 10
    Profundidad: en blanco (ilimitada)
    Máximo Número de Accesos: 10000

Rastreo de Sitio Web Público
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nombre: Sitio de Productos
    URL: https://www.example.com/products/
    Intervalo de Rastreo: 1 vez por semana
    Número de Hilos: 5
    Profundidad: 5
    Máximo Número de Accesos: 1000

Ejemplos de Configuración del Rastreador de Archivos
-----------------------------------------------------

Sistema de Archivos Local
~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nombre: Carpeta de Documentos
    URL: file:///home/share/documents/
    Intervalo de Rastreo: 1 vez al día
    Número de Hilos: 3
    Profundidad: en blanco (ilimitada)

SMB/CIFS (Compartición de Archivos Windows)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    Nombre: Servidor de Archivos
    URL: smb://fileserver.example.com/share/
    Intervalo de Rastreo: 1 vez al día
    Número de Hilos: 5
    Profundidad: en blanco (ilimitada)

.. note::
   Para un servidor que exige cifrado SMB3, consulte :ref:`crawler-smb-encryption`.

Configuración de Información de Autenticación
----------------------------------------------

Para acceder a sitios o servidores de archivos que requieren autenticación, configure la información de autenticación.

1. Seleccione "Rastreador" → "Autenticación web" (o "Autenticación de archivos" para servidores de archivos) en la pantalla de administración
2. Haga clic en "Crear nuevo"
3. Ingrese la información de autenticación:

   ::

       Nombre de Host: wiki.example.com
       Puerto: 443
       Esquema: Basic
       Nombre de Usuario: crawler_user
       Contraseña: ********

   .. note::
      "Esquema" se selecciona entre Basic / Digest / NTLM / Form.
      Asimismo, asegúrese de seleccionar la configuración de rastreo objetivo en el campo "Configuración web"
      (o la configuración del sistema de archivos en caso de autenticación de archivos).
      Las credenciales están vinculadas a una configuración de rastreo.

4. Haga clic en "Crear"

Ejecución del Rastreo
======================

Ejecución Manual
----------------

Para ejecutar un rastreo de forma inmediata, inicie el trabajo del rastreador desde el menú "Programador":

1. Abra el menú "Programador"
2. Seleccione el trabajo "Default Crawler"
3. Haga clic en el botón "Iniciar ahora"
4. Verifique el estado de ejecución del trabajo

.. note::
   Las páginas de lista de configuración de rastreo (Web / Sistema de archivos) no tienen un botón de inicio individual.
   Los rastreos se ejecutan por unidad de trabajo del programador.
   El trabajo "Default Crawler" se ejecuta contra todas las configuraciones de rastreo habilitadas.

.. note::
   Dentro de una ejecución del trabajo, las configuraciones de rastreo Web y de sistema de archivos se
   inician una a una, con un intervalo de 5 segundos. Las configuraciones de almacén de datos se inician
   del mismo modo, por separado. El número de configuraciones que pueden ejecutarse a la vez se define en
   "Configuración de rastreadores simultáneos" de [Sistema > General] (predeterminado: 5); se aplica a
   Web y sistema de archivos en conjunto, y por separado a almacén de datos. Mientras se alcanza ese
   número, la siguiente configuración se inicia solo cuando termina una de las que están en ejecución.
   Si hay muchas configuraciones, tarda un tiempo hasta que todas están en ejecución.

.. note::
   Una ejecución del trabajo carga como máximo 100 configuraciones de rastreo para cada tipo
   (Web, Sistema de archivos y Almacén de datos), contadas desde el principio del orden
   (normalmente por nombre) (valor predeterminado de ``page.web.config.max.fetch.size``,
   ``page.file.config.max.fetch.size`` y ``page.data.config.max.fetch.size``). Estos valores no
   son un número de elementos por página, sino el límite del número total de configuraciones
   que se cargan. Cuando el número de configuraciones alcanza el límite, las que lo superan no se rastrean y se escribe una línea WARN en el registro del rastreador, ``fess-crawler.log`` (una vez por clave en cada proceso de rastreo). Como se escribe en cuanto el número de configuraciones cargadas es igual al límite, también aparece cuando hay exactamente 100 configuraciones. Ejemplo: ``page.web.config.max.fetch.size=100 limits how many crawling configs are loaded, and that many were found. Any further configs are ignored and are not crawled. Increase page.web.config.max.fetch.size to load more.`` Si crea más de 100 configuraciones, aumente estos valores en
   ``fess_config.properties`` (tras el cambio es necesario reiniciar |Fess|).

Ejecución Programada
--------------------

Para ejecutar el rastreo periódicamente:

1. Abra el menú "Programador"
2. Seleccione el trabajo "Default Crawler"
3. Configure la expresión de programación (formato Cron)

   ::

       # Ejecutar todos los días a las 2 AM
       0 2 * * *

       # Ejecutar cada hora a los 0 minutos
       0 * * * *

       # Ejecutar de lunes a viernes a las 6 PM
       0 18 * * 1-5

4. Haga clic en "Actualizar"

.. note::
   El programador de |Fess| utiliza expresiones de programación en formato cron4j con 5 campos
   (minuto hora día mes día-de-semana). No existe campo de segundos ni se utiliza ``?``
   (a diferencia de Quartz). El día de la semana se indica con ``0`` (domingo) a ``6`` (sábado).

Verificación del Estado del Rastreo
------------------------------------

Para verificar el estado del rastreo en ejecución:

1. Abra el menú "Programador"
2. Verifique los trabajos en ejecución
3. Verifique los detalles en los registros:

   ::

       tail -f /var/log/fess/fess-crawler.log

   .. note::
      La ruta anterior es para instalaciones de paquetes RPM/DEB. Para implementaciones ZIP, los registros se encuentran en el directorio ``logs/``.

Elementos Básicos de Configuración
===================================

Limitación de Objetivos de Rastreo
-----------------------------------

Limitación por Patrón de URL
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Puede incluir solo patrones de URL específicos como objetivos de rastreo, o excluirlos.

**Patrón de URL a Incluir (expresión regular):**

::

    # Rastrear solo bajo /docs/
    https://example\.com/docs/.*

**Patrón de URL a Excluir (expresión regular):**

::

    # Excluir directorios específicos
    .*/admin/.*
    .*/private/.*

    # Excluir extensiones de archivo específicas
    .*\.(jpg|png|gif|css|js)$

Limitación de Profundidad
~~~~~~~~~~~~~~~~~~~~~~~~~~

Limitar la profundidad de niveles de enlaces a seguir:

- **0**: Solo la URL de inicio
- **1**: URL de inicio y páginas enlazadas desde ella
- **en blanco (sin definir)**: Ilimitada (seguir todos los enlaces)

.. note::
   El campo de profundidad en la interfaz de administración acepta únicamente enteros mayores o iguales a 0.
   Para una profundidad ilimitada, deje el campo en blanco
   (internamente se trata como ``-1``, que significa ilimitado).

Máximo Número de Accesos
~~~~~~~~~~~~~~~~~~~~~~~~~

Límite superior del número de páginas a rastrear:

::

    Máximo Número de Accesos: 1000

El rastreo se detiene al llegar a 1000 páginas. Si deja el campo en blanco, no hay límite (sin tope).

Número de Rastreos Paralelos (Número de Hilos)
-----------------------------------------------

Especifique el número de URLs a rastrear simultáneamente.

.. list-table:: Número de Hilos Recomendado
   :header-rows: 1
   :widths: 40 30 30

   * - Entorno
     - Valor Recomendado
     - Descripción
   * - Sitio Pequeño (hasta 10.000 páginas)
     - 3-5
     - Reducir la carga en el servidor objetivo
   * - Sitio Mediano (10.000-100.000 páginas)
     - 5-10
     - Configuración equilibrada
   * - Sitio Grande (más de 100.000 páginas)
     - 10-20
     - Rastreo de alta velocidad requerido
   * - Servidor de Archivos
     - 3-5
     - Considerar la carga de I/O de archivos

.. warning::
   Aumentar demasiado el número de hilos causará carga excesiva en el servidor objetivo.
   Configure un valor apropiado.

.. note::
   El número de hilos predeterminado al crear una nueva configuración es ``1`` para el rastreador Web
   y ``5`` para el rastreador de archivos. El intervalo de solicitudes (intervalo) predeterminado es
   ``10000`` milisegundos para el rastreador Web y ``1000`` milisegundos para el rastreador de archivos.

   Cada hilo espera el intervalo después de procesar una URL. Por ello, con los valores
   predeterminados del rastreador Web (un hilo, 10000 milisegundos) se pueden procesar como
   máximo unas 360 URL por hora. Si rastrea un sitio de varios miles de páginas o más, aumente
   el número de hilos o acorte el intervalo, teniendo en cuenta la carga en el servidor de
   destino.

Intervalo de Rastreo
--------------------

Especifique la frecuencia de ejecución del rastreo.

::

    # Especificación de tiempo
    Intervalo de Rastreo: 3600000  # milisegundos (1 hora)

    # O configure en el programador
    0 2 * * *  # Todos los días a las 2 AM

Orden de Rastreo
----------------

Al establecer ``config.crawl.order`` en los parámetros de configuración de una configuración de
rastreo se cambia el orden en que se toman las URL de la cola. El valor es uno de los
siguientes nombres de componente.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Valor
     - Orden de obtención
   * - ``sequentialUrlQueueOrder``
     - Por peso descendente, luego por orden de descubrimiento (predeterminado)
   * - ``randomUrlQueueOrder``
     - Aleatorio, con una semilla fija por sesión
   * - ``depthFirstUrlQueueOrder``
     - URL más profundas primero
   * - ``newestFirstUrlQueueOrder``
     - URL descubiertas más recientemente primero
   * - ``weightFirstUrlQueueOrder``
     - Solo por peso descendente, dejando los empates al motor de búsqueda

Los pesos son uniformes de forma predeterminada a menos que se instale un
``UrlQueueWeigher`` personalizado, por lo que todas las entradas empatan y
``sequentialUrlQueueOrder`` se ordena, en la práctica, por orden de descubrimiento. El peso es
su clave de ordenación principal, de modo que instalar un weigher cambia el orden de obtención
sin necesidad de establecer ``config.crawl.order``. ``weightFirstUrlQueueOrder`` solo difiere
en el tratamiento de las entradas con el mismo peso: elíjalo para una cola grande y ponderada
en la que solo el peso deba decidir qué se rastrea a continuación.

::

    config.crawl.order=depthFirstUrlQueueOrder

``depthFirstUrlQueueOrder`` no es una búsqueda en profundidad estricta. El rastreador obtiene
un lote de URL y lo consume antes de obtener el siguiente, por lo que las URL más profundas
encontradas mientras se consume un lote esperan al siguiente lote. Por tanto, un rastreo cuya
cola completa cabe en un solo lote avanza nivel por nivel sea cual sea el orden seleccionado.

Un nombre de componente que no se puede resolver se registra como advertencia y se utiliza el
orden predeterminado.

.. note::
   Los valores ``config.crawl.order=sequential`` y ``config.crawl.order=random`` de versiones anteriores siguen funcionando.

URL sin distinguir mayúsculas y minúsculas
--------------------------------------------

Algunos servidores devuelven la misma página para URL que solo difieren en mayúsculas y minúsculas, como ``/Docs/Index.html`` y ``/docs/index.html``. De forma predeterminada, |Fess| las trata como URL distintas e indexa cada una como un documento independiente.

Desde 15.11, si añade lo siguiente al campo "Parámetro de configuración" de una configuración de rastreo web o de archivos, |Fess| las trata como una sola URL:

::

    config.url.ignore.case=true

El valor predeterminado es ``false``. Con ``true``, |Fess| convierte a minúsculas el esquema, el host y la ruta de toda URL que añade a la cola de rastreo: las URL de inicio (rutas), los enlaces encontrados en las páginas, los hijos de los directorios y los destinos de redirección. Las variantes de una URL se unifican en una sola URL y, por tanto, en un solo documento. La información de usuario, la cadena de consulta y el fragmento se conservan tal cual. Las reglas ``Allow:`` y ``Disallow:`` de robots.txt también se comparan sin distinguir mayúsculas y minúsculas en esa configuración de rastreo.

.. warning::
   Actívelo solo para servidores que traten las URL sin distinguir mayúsculas y minúsculas, como los recursos compartidos de archivos de Windows o IIS. En un servidor que sí las distingue, la URL convertida a minúsculas puede no existir y no podrá obtenerse.

Tenga en cuenta lo siguiente:

- Los filtros de URL (URL incluidas/excluidas), la asignación de rutas, las expresiones regulares de las etiquetas y el campo ``url`` reciben la URL convertida a minúsculas. Escriba los patrones en minúsculas.
- Los caracteres no ASCII codificados con porcentaje no se convierten. Las URL ``s3:`` y ``gcs:`` no se modifican, porque las claves de objeto distinguen mayúsculas y minúsculas.
- Los documentos ya indexados con URL en mayúsculas y minúsculas mezcladas no se convierten. Elimínelos en la página de búsqueda (Información del sistema > Búsqueda) de la pantalla de administración y vuelva a rastrear.
- El rastreo de almacenes de datos no está cubierto. Para convertir la ``url`` de un rastreo de almacén de datos, use el script de la configuración del almacén de datos.

Configuración de Tamaño de Archivo
===================================

Puede configurar el límite superior del tamaño de archivo a rastrear.

Límite Superior del Tamaño de Archivo a Obtener
------------------------------------------------

Agregue lo siguiente a "Parámetro de configuración" en la configuración del rastreador:

::

    client.maxContentLength=10485760

Obtiene el contenido de archivos de hasta 10 MB. Por defecto no hay límite, pero también se aplican los límites de la sección siguiente.

.. note::
   Si rastrea archivos grandes, también ajuste la configuración de memoria.
   Consulte :doc:`setup-memory` para más detalles.

Límite Superior del Tamaño de Archivo a Indexar
------------------------------------------------

Puede configurar el límite superior del tamaño a indexar para cada tipo de archivo.

**Valores predeterminados:**

- Archivos HTML: 2,5 MB
- Otros archivos: 10 MB

Para cambiarlos, defina las siguientes claves en ``fess_config.properties``. Ambas están vacías por defecto, lo que mantiene los valores de ``app/WEB-INF/classes/crawler/contentlength.xml``, así que no necesita editar ese archivo.

- ``crawler.document.max.content.length``: tamaño máximo en bytes de un archivo o una página (vacío: 10485760). Un tipo MIME que tiene su propia entrada, como ``text/html`` (2621440), conserva la suya.
- ``crawler.document.max.content.length.mimetypes``: tamaño máximo en bytes por tipo MIME, un ``mimetype=bytes`` por línea. Estos valores prevalecen sobre las entradas de ``contentlength.xml``.

**Ejemplo de personalización (20 MB en general, 5 MB para HTML y 50 MB para PDF):**

::

    crawler.document.max.content.length=20971520
    crawler.document.max.content.length.mimetypes=\
    text/html=5242880\n\
    application/pdf=52428800

.. note::
   Estas dos claves las lee la clase ``org.codelibs.fess.crawler.helper.FessContentLengthHelper``, que el ``contentlength.xml`` de |Fess| indica para ``contentLengthHelper``. Si usa una copia propia del archivo con ``ContentLengthHelper``, las claves se ignoran.

.. warning::
   Si aumenta el tamaño de archivo a manejar, también aumente la configuración de memoria del rastreador.

.. note::
   Si el texto extraído de un documento supera unos 37 MB (por ejemplo, archivos de Excel muy grandes), los límites predeterminados recortan el texto u omiten el documento.
   Consulte `Aumentar el límite para textos extraídos muy grandes`_ para saber cómo aumentarlos. El ajuste es una propiedad del sistema de la JVM de OpenSearch, no un ajuste de ``opensearch.yml``.

Archivos que superan el tamaño máximo
-------------------------------------

Un rastreo web o de archivos indexa un archivo o una página que supera un tamaño máximo sin su contenido y con sus permisos, de modo que se puede encontrar por su nombre. Escribe una advertencia (``The content is over the maximum length``) en el registro del rastreador y no registra ninguna URL de fallo. Para registrar esos archivos como URL de fallo y no indexarlos, defina la siguiente clave en ``fess_config.properties``:

::

    crawler.ignore.max.content.length.exception=false

- Un sitemap que supera el tamaño máximo es un fallo con cualquiera de los dos valores. Los rastreos de almacenes de datos no usan esta clave.
- Un documento indexado sin contenido no se vuelve a leer hasta que el archivo cambie. Después de aumentar un límite, ejecute un rastreo una vez con "Comprobar fecha de última modificación" de la pantalla "General" desactivado.

Aumentar el límite para textos extraídos muy grandes
====================================================

Descripción general
-------------------

OpenSearch no puede leer una cadena de más de 50.000.000 de caracteres en un documento JSON.
El rastreador guarda el texto extraído de un documento en el índice de datos de rastreo como una cadena base64 (4/3 veces el tamaño del texto en UTF-8),
por lo que un texto extraído de unos 37 MB o más (por ejemplo, un archivo de Excel muy grande) alcanza el límite.
Un texto multibyte ocupa 3 bytes por carácter en UTF-8, así que alcanza el límite con menos caracteres.

De forma predeterminada, |Fess| funciona dentro del límite:

- El extractor Tika (documentos de Office, archivos comprimidos y texto) recorta el texto extraído en 36.000.000 de bytes en UTF-8 (``crawler.document.tika.max.text.bytes``). El texto hasta ese punto se indexa y se registra una advertencia.
- Un rastreo web o de archivos no guarda los datos de rastreo de más de 37.000.000 de bytes (``crawler.data.max.bytes``). Se registra una advertencia y el documento no se indexa.
- Si ya hay datos de rastreo guardados que OpenSearch no puede leer, el actualizador de índice los elimina con una advertencia, para que un solo documento no detenga el rastreo.

Aumentar el límite
------------------

Para indexar textos más grandes, aumente a la vez los cuatro ajustes siguientes. Los ejemplos fijan el límite en 100 MB (104857600).

1. **OpenSearch**: añada la siguiente línea a ``config/jvm.options`` de OpenSearch (o a la variable de entorno ``OPENSEARCH_JAVA_OPTS``, por ejemplo en el archivo compose del contenedor) y reinicie todos los nodos de OpenSearch. Es una propiedad del sistema de la JVM; si se escribe en ``opensearch.yml``, OpenSearch no arranca (``unknown setting``).

   ::

       -Dopensearch.xcontent.string.length.max=104857600

2. **Proceso del rastreador**: el rastreador también vuelve a leer los datos, así que añada la misma opción a ``jvm.crawler.options`` en ``fess_config.properties`` (consulte :doc:`setup-memory`). Conserve las demás opciones predeterminadas del valor y aumente también ``-Xmx``.

   ::

       -Dopensearch.xcontent.string.length.max=104857600\n\

3. ``crawler.data.max.bytes``: defínala en ``fess_config.properties``.

   ::

       crawler.data.max.bytes=74000000

4. ``crawler.document.tika.max.text.bytes``: defínala también en ``fess_config.properties``. Por ejemplo, un archivo de Excel muy grande puede considerarse además una zip bomb, es decir, un texto de más de 10.000.000 de caracteres que es más del doble del tamaño del archivo (consulte :doc:`crawler-advanced`), y entonces solo se indexan los primeros 1.000.000 de caracteres de su texto. Aumente también ``crawler.document.tika.max.compression.ratio`` (por defecto: ``2``).

   ::

       crawler.document.tika.max.text.bytes=72000000
       crawler.document.tika.max.compression.ratio=100

Valores que elegir
------------------

Base64 convierte n bytes en 4 * ceil(n / 3) caracteres, así que mantenga este orden:

``crawler.document.tika.max.text.bytes`` < ``crawler.data.max.bytes`` <= (valor de ``opensearch.xcontent.string.length.max``) * 3/4

En el ejemplo de 100 MB, 104857600 * 3/4 = 78.643.200; con ``crawler.data.max.bytes`` de 74.000.000 y ``crawler.document.tika.max.text.bytes`` de 72.000.000 queda margen para los metadatos.
El valor de ``opensearch.xcontent.string.length.max`` es un entero de hasta 2.147.483.647.

.. warning::
   OpenSearch mantiene en memoria una cadena tan grande como el límite cada vez que analiza un documento así, y el rastreador hace lo mismo, así que aumente también el heap de OpenSearch y del rastreador.
   El mismo límite se aplica al indexar el documento, por lo que el texto extraído que se indexa también debe caber en él.
   El límite superior del tamaño del archivo que se rastrea es un ajuste distinto (consulte `Límite Superior del Tamaño de Archivo a Indexar`_).

Limitación de Longitud de Palabras
===================================

Descripción General
-------------------

Las cadenas largas de solo caracteres alfanuméricos o símbolos continuos causan aumento del tamaño del índice y degradación del rendimiento.
Por lo tanto, |Fess| impone las siguientes limitaciones por defecto:

- **Caracteres alfanuméricos continuos**: hasta 20 caracteres
- **Símbolos continuos**: hasta 10 caracteres

Método de Configuración
------------------------

Edite ``fess_config.properties``.

**Configuración predeterminada:**

::

    crawler.document.max.alphanum.term.size=20
    crawler.document.max.symbol.term.size=10

**Ejemplo: Relajar la limitación**

::

    crawler.document.max.alphanum.term.size=50
    crawler.document.max.symbol.term.size=20

.. note::
   De una secuencia de caracteres alfanuméricos ASCII más larga que el límite, solo se indexan los primeros caracteres hasta el límite.
   Por ello, con el valor predeterminado ``20``, la búsqueda de una palabra completa de 34 caracteres, por ejemplo, puede no devolver resultados.
   Si necesita buscar cadenas alfanuméricas largas completas (ej: números de serie, tokens, palabras compuestas largas, nombres de clase largos),
   aumente este valor y vuelva a rastrear. Sin embargo, el tamaño del índice aumentará.

Configuración de Proxy
======================

Descripción General
-------------------

Al rastrear sitios externos desde dentro de una intranet, puede ser bloqueado por el firewall.
En ese caso, rastree a través de un servidor proxy.

Método de Configuración
------------------------

Agregue lo siguiente a "Parámetro de configuración" en la configuración de rastreo de la pantalla de administración.

**Configuración básica de proxy:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

**Proxy con autenticación:**

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

**Proxy SOCKS5 (a partir de la versión 15.10):**

::

    client.socksProxyHost=socks.example.com
    client.socksProxyPort=1080

- Defina tanto ``client.socksProxyHost`` como ``client.socksProxyPort``. Si solo se define uno de los dos, el rastreador se conecta directamente, sin proxy.
- El proxy SOCKS se usa sin autenticación.
- El rastreador resuelve por sí mismo el nombre de host del sitio y entrega al proxy una dirección IP, por lo que un nombre de host que solo el proxy puede resolver no logra conectarse.
- El ajuste se aplica al cliente HTTP predeterminado (HttpClient 5). La versión 15.9 y las anteriores ignoran estas claves y se conectan directamente.

**Excluir hosts específicos del proxy:**

Los hosts a excluir del proxy no se configuran en los parámetros de configuración de rastreo, sino mediante propiedades del sistema JVM.
En Linux / macOS, configure la variable de entorno ``FESS_NON_PROXY_HOSTS``, por ejemplo en ``fess.in.sh``.

::

    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

En Windows, añada la siguiente línea al final de ``bin\fess.in.bat``. El valor contiene ``|``, así que enciérrelo entre comillas.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|127.0.0.1|*.example.com"

Si ejecuta |Fess| como servicio de Windows, vuelva a registrarlo después del cambio con ``bin\service.bat remove`` y ``bin\service.bat install``.

Proxy Común a Todas las Configuraciones de Rastreo
---------------------------------------------------

Si desea aplicar un proxy común a todas las configuraciones de rastreo que no hayan definido su propio proxy,
configúrelo en ``fess_config.properties``:

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

Esta configuración se aplica a todas las configuraciones de rastreo que no especifiquen
``client.proxyHost`` / ``client.proxyPort`` de forma individual (la configuración por rastreo tiene prioridad).

Proxy de Sistema Completo (JVM)
--------------------------------

Para enrutar todo el tráfico HTTP de |Fess| a través de un proxy —incluyendo el rastreador, SSO y la integración con LLM—,
configure las siguientes variables de entorno en ``fess.in.sh`` (Linux/Mac) o ``fess.in.bat`` (Windows).
Estas se convierten en propiedades del sistema JVM (``-Dhttp.proxyHost``, etc.):

::

    export FESS_PROXY_HOST=proxy.example.com
    export FESS_PROXY_PORT=8080
    export FESS_NON_PROXY_HOSTS="localhost|127.0.0.1|*.example.com"

En Windows, use ``set`` en lugar de ``export``. Si las escribe en el script de inicio, añádalas antes de la parte que configura el proxy.

.. code-block:: bat

    set FESS_PROXY_HOST=proxy.example.com
    set FESS_PROXY_PORT=8080

Para saber cómo indicar en Windows los hosts que se excluyen del proxy, consulte "Excluir hosts específicos del proxy" más arriba.

.. note::
   ``FESS_PROXY_HOST`` / ``FESS_PROXY_PORT`` se aplican tanto a HTTP como a HTTPS.
   Las variables de entorno de shell ``http_proxy`` / ``https_proxy`` / ``no_proxy``
   no son leídas por la JVM, por lo que configurarlas no tiene efecto.

Configuración de robots.txt
============================

Descripción General
-------------------

robots.txt es un archivo que instruye a los rastreadores sobre si permitir o no el rastreo.
|Fess| respeta robots.txt por defecto.
Además de las reglas ``Allow:`` y ``Disallow:``, respeta la línea ``Crawl-delay`` y, desde la versión 15.10, las líneas ``Request-rate`` y ``Visit-time``; consulte :doc:`rate-limiting`.

Método de Configuración
------------------------

Para ignorar robots.txt, edite ``fess_config.properties``.

::

    crawler.ignore.robots.txt=true

El valor predeterminado de esta propiedad es ``false``, por lo que |Fess| respeta robots.txt.
Establézcala en ``true`` para ignorarlo.

.. warning::
   Al rastrear sitios externos, respete robots.txt.
   Ignorarlo puede causar carga excesiva en el servidor o violar términos de uso.

Metaetiqueta robots y encabezado X-Robots-Tag
---------------------------------------------

|Fess| también obedece las directivas robots de una página, indicadas en la metaetiqueta robots de una página HTML (``<meta name="robots" content="noindex">``) o en el encabezado de respuesta ``X-Robots-Tag``:

- ``noindex``: el documento no se indexa.
- ``nofollow``: no se siguen los enlaces de la página.
- ``none``: equivale a ``noindex`` y ``nofollow``.

En una página HTML se leen tanto la metaetiqueta como el encabezado. Un documento que no es HTML, como un PDF o un archivo de Office, no tiene metaetiqueta; desde 15.10 no se indexa cuando su encabezado ``X-Robots-Tag`` indica ``noindex`` o ``none``.

El valor se lee directiva por directiva:

- Separe las directivas con comas, como en ``noindex, nofollow``. Cada directiva se compara completa, sin distinguir mayúsculas de minúsculas y sin tener en cuenta los espacios que la rodean, de modo que una directiva con valor como ``max-image-preview:none`` o ``unavailable_after: ...`` no cuenta como ``none`` ni ``noindex``.
- Un valor que empieza por un nombre seguido de dos puntos, como ``googlebot: noindex``, es una regla para un rastreador concreto y se ignora entero. Tampoco se lee una regla dirigida a |Fess| por su nombre; escriba las directivas sin nombre.
- En una página HTML también se leen las directivas separadas solo por espacios (``noindex nofollow``).

El rastreo no elimina un documento que se indexó antes de que la página pidiera no ser indexada. Para quitarlo de los resultados de búsqueda, elimínelo en la lista de búsqueda (pantalla de administración).

Para ignorar la metaetiqueta robots y el encabezado ``X-Robots-Tag``, establezca la siguiente propiedad en ``fess_config.properties`` (el valor predeterminado es ``false``):

::

    crawler.ignore.robots.tags=true

Para ignorarlos solo en una configuración de rastreo, añada ``config.ignore.robots.tags=true`` a su "Parámetro de configuración". Ese valor tiene prioridad sobre la propiedad, de modo que con ``config.ignore.robots.tags=false`` esa configuración obedece las directivas aunque la propiedad sea ``true``.

Configuración de User-Agent
============================

Puede cambiar el User-Agent del rastreador.

Para el Rastreador Web
-----------------------

El rastreador Web dispone de un campo dedicado "User-Agent" en la pantalla de edición de la configuración de rastreo.
Introduzca el valor directamente en ese campo:

::

    User-Agent: MyCompanyCrawler/1.0

.. note::
   En las configuraciones de rastreo Web, si se especifica ``client.userAgent`` en "Parámetro de configuración",
   el valor del campo dedicado "User-Agent" lo sobrescribirá. Para el rastreador Web, utilice siempre el campo dedicado.

Para el Rastreador de Archivos y Otros
---------------------------------------

Los rastreadores sin campo de User-Agent dedicado utilizan "Parámetro de configuración" en la configuración de rastreo:

::

    client.userAgent=MyCompanyCrawler/1.0

Configuración de Codificación
==============================

Codificación de Datos de Rastreo
---------------------------------

Configure en ``fess_config.properties``:

::

    crawler.crawling.data.encoding=UTF-8

Codificación de Nombres de Archivo
-----------------------------------

Codificación de nombres de archivo del sistema de archivos:

::

    crawler.document.file.name.encoding=

Detección de la Codificación de los Documentos
-----------------------------------------------

**HTML (rastreo web):**

Si el ``<meta>`` de la página especifica una codificación (``charset``), se usa esa. El ``<meta>`` se busca en los primeros 2048 bytes de la página (valor predeterminado).
Si no hay ``<meta>``, la codificación se determina a partir de la secuencia de bytes inicial, usando como pista el ``charset`` del ``Content-Type`` HTTP.
El ``charset`` del ``Content-Type`` no se adopta si contradice la secuencia de bytes.

El ``<meta>`` tiene prioridad sobre la BOM. Si ambos se contradicen, por ejemplo una página con una BOM UTF-8 cuyo ``<meta>`` indica Shift_JIS,
se lee con la codificación del ``<meta>`` y el texto aparece corrupto. Haga que el ``<meta>`` coincida con la codificación real.

**Markdown:**

Los archivos Markdown (``.md``) no se someten a detección de codificación. Si hay una BOM (UTF-8, UTF-16 o UTF-32), se sigue; si no, se lee con el
``encoding`` de ``markdownExtractor`` (``UTF-8`` de forma predeterminada). Por ello, un Markdown que no sea UTF-8, como Shift_JIS o EUC-JP, aparece corrupto si no se configura ``encoding``
(un archivo ``.txt`` con el mismo contenido sí se detecta y se lee correctamente). Para configurar ``encoding``, cree ``app/WEB-INF/classes/crawler/extractor+markdownExtractor.xml``
con el siguiente contenido.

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

El mismo valor de ``encoding`` se usa para todos los archivos Markdown. Si hay Markdown con distintas codificaciones, unifíquelos a UTF-8.

Solución de Problemas de Rastreo
=================================

El Rastreo No Inicia
--------------------

**Elementos a verificar:**

1. Verificar si el programador está habilitado

   - Verificar si el trabajo "Default Crawler" está habilitado en el menú "Programador"

2. Verificar si la configuración de rastreo está habilitada

   - Verificar si la configuración objetivo está habilitada en la lista de configuraciones de rastreo

3. Verificar registros

   ::

       tail -f /var/log/fess/fess.log
       tail -f /var/log/fess/fess-crawler.log

El Rastreo se Detiene a Mitad
------------------------------

**Causas posibles:**

1. **Falta de memoria**

   - Verificar si hay ``OutOfMemoryError`` en ``fess-crawler.log``
   - Aumentar la memoria del rastreador (ver :doc:`setup-memory`)

2. **Error de red**

   - Ajuste los tiempos de espera mediante el "Parámetro de configuración" del rastreo:

     ::

         client.connectionTimeout=5000
         client.soTimeout=30000

     ``client.connectionTimeout`` es el tiempo de espera para establecer la conexión y
     ``client.soTimeout`` es el tiempo de espera para la recepción de datos; ambos en milisegundos.

3. **Error en objetivo de rastreo**

   - Verificar si hay muchos errores 404
   - Verificar detalles de error en los registros

Páginas Específicas No se Rastrean
-----------------------------------

**Elementos a verificar:**

1. **Verificar patrón de URL**

   - Verificar si corresponde al patrón de URL excluido

2. **Verificar robots.txt**

   - Verificar ``/robots.txt`` del sitio objetivo

3. **Verificar autenticación**

   - Si es una página que requiere autenticación, verificar configuración de autenticación

4. **Limitación de profundidad**

   - Verificar si la jerarquía de enlaces excede la limitación de profundidad

5. **Máximo número de accesos**

   - Verificar si se ha alcanzado el máximo número de accesos

El Rastreo es Lento
-------------------

**Contramedidas:**

1. **Aumentar número de hilos**

   - Aumentar número de rastreos paralelos (pero tenga cuidado con la carga del servidor objetivo)

2. **Excluir URLs innecesarias**

   - Agregar imágenes y archivos CSS al patrón de URL excluido

3. **Ajustar la configuración de tiempo de espera**

   - Para sitios con respuesta lenta, acortar el tiempo de espera

4. **Aumentar memoria del rastreador**

   - Ver :doc:`setup-memory`

Mejores Prácticas
==================

Recomendaciones para Configuración de Rastreo
----------------------------------------------

1. **Configurar número apropiado de hilos**

   Configure un número apropiado de hilos para no causar carga excesiva en el servidor objetivo.

2. **Optimización de patrones de URL**

   Al excluir archivos innecesarios (imágenes, CSS, JavaScript, etc.),
   reduce el tiempo de rastreo y mejora la calidad del índice.

3. **Configuración de limitación de profundidad**

   Configure una profundidad apropiada según la estructura del sitio.
   Deje el campo en blanco (ilimitada) solo cuando necesite rastrear todo el sitio.

4. **Configuración de máximo número de accesos**

   Configure un límite superior para no rastrear inesperadamente una gran cantidad de páginas.

5. **Ajuste del intervalo de rastreo**

   Configure un intervalo apropiado según la frecuencia de actualización.

   - Sitios actualizados frecuentemente: de cada hora a cada pocas horas
   - Sitios que no se actualizan mucho: de una vez al día a una vez a la semana

Recomendaciones para Configuración de Programación
---------------------------------------------------

1. **Ejecución nocturna**

   Ejecute en horas de baja carga del servidor (ej: 2 AM).

2. **Evitar ejecución duplicada**

   Configure para iniciar el siguiente rastreo después de que se complete el rastreo anterior.

3. **Notificación en caso de error**

   Configure notificación por correo electrónico en caso de falla del rastreo.

Información de Referencia
==========================

- :doc:`crawler-advanced` - Configuración Avanzada del Rastreador
- :doc:`crawler-thumbnail` - Configuración de Miniaturas
- :doc:`setup-memory` - Configuración de Memoria
- :doc:`admin-logging` - Configuración de Registro
- :doc:`datastore/ds-overview` - Descripción General del Rastreo de Almacén de Datos (bases de datos y otras fuentes de datos)
- :doc:`datastore/ds-database` - Configuración del Rastreo de Bases de Datos
- :doc:`rank-fusion` - Búsqueda Híbrida y Rank Fusion
- :doc:`../admin/webconfig-guide`
- :doc:`../admin/fileconfig-guide`
- :doc:`../admin/dataconfig-guide`
- :doc:`datastore/index`
- :doc:`search-basic`
