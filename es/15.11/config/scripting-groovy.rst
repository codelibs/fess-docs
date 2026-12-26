==================================
Guía de scripting Groovy
==================================

Descripción general
===================

Groovy es uno de los lenguajes de scripting disponibles en |Fess|.
Se ejecuta en la máquina virtual Java (JVM) y permite escribir scripts con una sintaxis más concisa
mientras mantiene alta compatibilidad con Java.

.. important::
   A partir de |Fess| 15.9, Groovy se proporciona como el plugin ``fess-script-groovy`` y
   **el plugin no forma parte de la distribución**. Instálelo desde la página
   **Sistema > Plugin** de la pantalla de administración o con
   ``bin/fess-setup install plugin fess-script-groovy``. Para instalarlo manualmente,
   coloque el archivo JAR correspondiente (por ejemplo,
   ``fess-script-groovy-15.11.0.jar``) en ``app/WEB-INF/plugin/`` y reinicie |Fess|
   después de la instalación.

   El lenguaje de scripting predeterminado a partir de |Fess| 15.9 es JavaScript. Una
   configuración de script sin tipo de script registrado se trata como Groovy, por lo que
   una configuración creada antes de 15.9 sigue funcionando sin cambios tras la
   actualización, con su script en sintaxis Groovy intacto. Si crea una configuración
   nueva a partir de 15.9 que deba usar Groovy, establezca explícitamente su tipo de
   script como ``groovy``. Consulte :doc:`scripting-javascript` para JavaScript.

Sintaxis básica
===============

Declaración de variables
------------------------

::

    // Inferencia de tipo (def)
    def name = "Fess"
    def count = 100

    // Especificación de tipo explícita
    String title = "Document Title"
    int pageNum = 1

Operaciones de cadenas
----------------------

::

    // Interpolación de cadenas (GString)
    def id = 123
    def url = "https://example.com/doc/${id}"

    // Cadena multilínea
    def content = """
    This is a
    multi-line string
    """

    // Reemplazo
    title.replace("old", "new")
    title.replaceAll(/\s+/, " ")  // Expresión regular

    // División y unión
    def tags = "tag1,tag2,tag3".split(",")
    def joined = tags.join(", ")

    // Conversión de mayúsculas/minúsculas
    title.toUpperCase()
    title.toLowerCase()

Operaciones de colecciones
--------------------------

::

    // Lista
    def list = [1, 2, 3, 4, 5]
    list.each { println it }
    def doubled = list.collect { it * 2 }
    def filtered = list.findAll { it > 3 }

    // Mapa
    def map = [name: "Fess", version: "15.11"]
    println map.name
    println map["version"]

Estructuras condicionales
-------------------------

::

    // if-else
    if (data.status == "active") {
        return "Activo"
    } else {
        return "Inactivo"
    }

    // Operador ternario
    def result = data.count > 0 ? "Hay" : "No hay"

    // Operador Elvis (operador de coalescencia null)
    def value = data.title ?: "Sin título"

    // Operador de navegación segura
    def length = data.content?.length() ?: 0

Bucles
------

::

    // for-each
    for (item in items) {
        println item
    }

    // Closure
    items.each { item ->
        println item
    }

    // Rango
    (1..10).each { println it }

Scripts de almacén de datos
===========================

Ejemplos de scripts en configuración de almacén de datos.

.. note::
   En los scripts de almacén de datos, cada línea ``campo=expresión`` se evalúa de forma independiente como una única expresión.
   Por lo tanto, no se pueden usar sentencias ``import``, declaraciones ``def`` multilínea ni estructuras de control multilínea que establezcan varios campos a la vez (como bloques ``if``).
   Al usar clases Java, escríbalas como una única expresión con el nombre de clase completamente calificado (FQCN), y use el operador ternario por campo para los valores condicionales (por ejemplo, ``url=data.published ? data.url : null``).
   Además, el nombre de variable ``data`` usado aquí es solo un ejemplo; el nombre de variable real depende del conector de almacén de datos utilizado. Consulte :doc:`../admin/dataconfig-guide` para más detalles.

Mapeo básico
------------

::

    url=data.url
    title=data.title
    content=data.content
    last_modified=data.updated_at

Generación de URL
-----------------

::

    // Generación de URL basada en ID
    url="https://example.com/article/" + data.id

    // Combinación de múltiples campos
    url="https://example.com/" + data.category + "/" + data.slug + ".html"

    // URL condicional
    url=data.external_url ?: "https://example.com/default/" + data.id

Procesamiento de contenido
--------------------------

::

    // Eliminación de etiquetas HTML
    content=data.html_content.replaceAll(/<[^>]+>/, "")

    // Concatenación de múltiples campos
    content=data.title + "\n" + data.description + "\n" + data.body

    // Limitación de longitud
    content=data.content.length() > 10000 ? data.content.substring(0, 10000) : data.content

Procesamiento de fechas
-----------------------

::

    // Parseo de fecha (expresión única usando FQCN)
    last_modified=new java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss").parse(data.date_string)

    // Conversión desde segundos epoch
    last_modified=new Date(data.timestamp * 1000L)

Objetos disponibles
===================

Los objetos disponibles en los scripts varían según el contexto de ejecución.

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Contexto
     - Objeto
     - Descripción
   * - Todos los contextos
     - ``container``
     - Contenedor DI. Se usa para acceder a los componentes mediante ``container.getComponent("...")``
   * - Trabajos programados
     - ``executor``
     - Control de ejecución de trabajos (``JobExecutor``). Necesario para el soporte de detención de trabajos
   * - Almacén de datos
     - (específico del conector)
     - Variables de registro de datos proporcionadas por cada almacén de datos. El nombre de la variable depende del conector
   * - Mapeo de rutas
     - ``url``, ``matcher``
     - La cadena de URL a convertir y el resultado de coincidencia de expresión regular (``Matcher``). Disponible en configuraciones de reemplazo con el prefijo ``groovy:``
   * - Impulso de documento
     - (campos del documento)
     - Cada campo del documento objetivo está disponible como variable (se usa en expresiones de condición y de valor de boost)

Scripts de trabajos programados
===============================

Ejemplos de scripts Groovy para trabajos programados.
En los trabajos programados, ``container`` y ``executor`` están disponibles.
Pasar ``executor`` al método ``execute()`` del trabajo habilita el control de detención del trabajo.

.. note::
   Un script de trabajo programado se evalúa como un único script Groovy completo.
   Por lo tanto, a diferencia de los scripts de almacén de datos, puede usar sentencias ``import``, declaraciones ``def`` multilínea y estructuras de control multilínea.
   Los ejemplos de "Uso de clases Java", "Acceso a componentes de |Fess|", "Manejo de errores" y "Depuración y salida de registros" que aparecen a continuación también asumen este contexto de script completo.

Ejecución de trabajo de rastreo
-------------------------------

::

    return container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor);

Rastreo condicional
-------------------

::

    import java.util.Calendar

    def cal = Calendar.getInstance()
    def hour = cal.get(Calendar.HOUR_OF_DAY)

    // Rastreo solo fuera de horario laboral
    if (hour < 9 || hour >= 18) {
        return container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor)
    }
    return "Skipped during business hours"

Ejecución secuencial de múltiples trabajos
------------------------------------------

::

    def results = []

    // Actualización de suggest
    results << container.getComponent("suggestJob").logLevel("info").sessionId("SUGGEST").execute(executor)

    // Ejecución de rastreo
    results << container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor)

    return results.join("\n")

Uso de clases Java
==================

Dentro de los scripts Groovy, puede usar la biblioteca estándar de Java y las clases de |Fess|.

Fecha y hora
------------

::

    import java.time.LocalDateTime
    import java.time.format.DateTimeFormatter

    def now = LocalDateTime.now()
    def formatted = now.format(DateTimeFormatter.ISO_LOCAL_DATE_TIME)

Operaciones de archivo
----------------------

::

    import java.nio.file.Files
    import java.nio.file.Paths

    def content = new String(Files.readAllBytes(Paths.get("/path/to/file.txt")))

Comunicación HTTP
-----------------

::

    import java.net.URL

    def url = new URL("https://api.example.com/data")
    def response = url.text

.. warning::
   El acceso a recursos externos afecta el rendimiento,
   manténgalo al mínimo necesario.

Acceso a componentes de |Fess|
==============================

Puede acceder a los componentes de |Fess| usando ``container``.

System Helper
-------------

::

    def systemHelper = container.getComponent("systemHelper")
    def currentTime = systemHelper.getCurrentTimeAsLong()

Obtención de valores de configuración
-------------------------------------

::

    def fessConfig = container.getComponent("fessConfig")
    def indexName = fessConfig.getIndexDocumentUpdateIndex()

Ejecución de búsqueda
---------------------

::

    def searchHelper = container.getComponent("searchHelper")
    // Configurar parámetros de búsqueda y ejecutar

Manejo de errores
=================

Las sentencias ``import`` deben colocarse al principio del script (no pueden colocarse dentro de bloques como ``try-catch``).
Puede capturar excepciones con ``try-catch`` para controlar los errores del trabajo.

::

    import org.apache.logging.log4j.LogManager

    def logger = LogManager.getLogger("script")

    try {
        return container.getComponent("crawlJob").logLevel("info").gcLogging().execute(executor)
    } catch (Exception e) {
        logger.error("Failed to execute crawl job: {}", e.message, e)
        return "Error: " + e.message
    }

Depuración y salida de registros
================================

Salida de registros
-------------------

::

    import org.apache.logging.log4j.LogManager

    def logger = LogManager.getLogger("script")

    logger.debug("Debug message: {}", value)
    logger.info("Processing: {}", title)
    logger.warn("Warning: {}", message)
    logger.error("Error: {}", e.message, e)

Salida de depuración
--------------------

::

    // Salida a consola (solo durante desarrollo)
    println "data.id = ${data.id}"
    println "data.title = ${data.title}"

Mejores prácticas
=================

1. **Mantenerlo simple**: Evitar lógica compleja, escribir código legible
2. **Verificación de null**: Usar operadores ``?.`` y ``?:``
3. **Manejo de excepciones**: Manejar errores inesperados con try-catch apropiado
4. **Salida de registros**: Escribir registros para facilitar la depuración
5. **Rendimiento**: Minimizar acceso a recursos externos

Información de referencia
=========================

- `Documentación oficial de Groovy <https://groovy-lang.org/documentation.html>`__
- :doc:`scripting-overview` - Descripción general de scripting
- :doc:`scripting-javascript` - Guía de scripting JavaScript (el lenguaje de scripting predeterminado)
- :doc:`../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- :doc:`../admin/scheduler-guide` - Guía de configuración del programador
