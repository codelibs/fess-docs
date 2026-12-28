============
URL de fallo
============

Descripción general
===================

Aquí se explica sobre las URL de fallo.
Las URL que no se pudieron obtener durante el rastreo se registran y se pueden verificar como URL de fallo.

Las URL de fallo son un historial. Si corrige la causa y el rastreo de esa URL se realiza correctamente, el registro no se elimina automáticamente.
Elimine los registros que ya no necesite desde la pantalla de administración (el botón Eliminar de la página de detalles o el botón Eliminar todo de la lista) o con la Admin API.

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista para verificar las URL de fallo, haga clic en [Información del sistema > URL de fallo] en el menú izquierdo.

|image0|

Acote la lista con el formulario de búsqueda (URL, Número de errores y Tipo) y el botón Buscar; el botón Restablecer borra las condiciones.
Haga clic en una fila de la lista para mostrar los detalles.
Haga clic en el botón Eliminar todo situado debajo de la lista para eliminar todas las URL de fallo. Aparecerá un cuadro de diálogo de confirmación.

Elementos de la lista
---------------------

La lista muestra la URL, el tipo, el tipo MIME, el estado HTTP, el tamaño (bytes) y la fecha del último acceso.

El tipo MIME, el estado HTTP y el tamaño se registran solo cuando el rastreador los conocía; en caso contrario quedan en blanco.

- Se registran cuando: el procesamiento falló después de obtener el documento, o el servidor devolvió un estado HTTP incluido en ``crawler.failure.url.status.codes``. Cuando un archivo o una página que supera el tamaño máximo se rechaza antes de obtenerlo (con ``crawler.ignore.max.content.length.exception=false``), solo se registra el tamaño.
- No se registran cuando: no se obtuvo respuesta, como en un tiempo de espera agotado o un error de conexión, ni en los fallos de rastreos de almacenes de datos. Un fallo al extraer el texto (por ejemplo, un PDF ilegible) tampoco se registra con el valor predeterminado ``crawler.ignore.content.exception=true``: el documento se indexa sin cuerpo. Solo se registra cuando esta clave es ``false``. Una sospecha de zip bomb tampoco se registra mientras ``crawler.ignore.zip.bomb.exception`` sea también ``true`` (por defecto): se indexa con los primeros 1.000.000 de caracteres de su texto, o sin cuerpo cuando estos no contienen texto. Cuando esa clave es ``false``, se registra como URL de fallo y no se indexa. Un archivo o una página que supera el tamaño máximo se indexa sin su contenido y no se registra mientras ``crawler.ignore.max.content.length.exception`` sea ``true`` (por defecto).
- El estado HTTP solo se registra para URL ``http`` / ``https``. Queda en blanco para archivos, SMB y otros protocolos.
- En una URL de fallo registrada antes de |Fess| 15.10, estos elementos quedan en blanco hasta que la URL vuelva a fallar.
- ``5xx`` en ``crawler.failure.url.status.codes`` solo puede leerlo |Fess| 15.10 o posterior. Las versiones 15.9 y anteriores no pueden leerlo y registran todas las páginas como URL de fallo, así que elimínelo antes de volver atrás (consulte :ref:`Procedimientos de Reversión <upgrade-1510-rollback-5xx>`).

Descarga de CSV
---------------

El botón [Descargar CSV] de la lista descarga en un archivo CSV las URL de fallo que coinciden con las condiciones introducidas en el formulario de búsqueda (URL, número de errores y tipo). El nombre del archivo es ``failureurl_yyyyMMddHHmmss.csv``.

- La primera fila contiene los nombres de las columnas, en este orden: ``url``, ``errorName``, ``errorCount``, ``lastAccessTime``, ``httpStatusCode``, ``mimeType`` y ``contentLength``. El registro (traza de pila) no se incluye.
- Se escriben todas las filas coincidentes, primero la de último acceso más reciente. La paginación no se aplica y no hay límite en el número de filas.
- ``lastAccessTime`` está en formato ISO 8601 en UTC (por ejemplo, ``2026-01-01T00:00:00.000Z``).
- La codificación de caracteres sigue "Codificación de archivo CSV" en [Sistema > General]; un archivo UTF-8 empieza con una marca de orden de bytes.
- Para que una hoja de cálculo no ejecute un valor como fórmula, un valor que empiece por ``=``, ``+``, ``-``, ``@``, un tabulador o un retorno de carro lleva un ``'`` delante.

Detalles de la URL de fallo
===========================

Los detalles de URL de fallo registran las excepciones que ocurrieron durante el rastreo.

|image1|

Contenido de los detalles
--------------------------

ID
::

ID de la URL de fallo.

URL
:::

URL en la que ocurrió la excepción.

Nombre del hilo
:::::::::::::::

Nombre del hilo que estaba ejecutando el rastreo.
Se puede utilizar al verificar archivos de registro.

Tipo
::::

Tipo de excepción.

Estado HTTP
:::::::::::

Estado HTTP de la respuesta para el documento. Se registra solo para URL ``http`` / ``https`` y solo cuando el rastreador lo conocía.

Tipo MIME
:::::::::

Tipo MIME del documento. Se registra solo cuando el rastreador lo conocía.

Tamaño (bytes)
::::::::::::::

Tamaño del documento. Se registra solo cuando el rastreador lo conocía.

Registro
::::::::

Contenido de la excepción.

Número de errores
:::::::::::::::::

Número de veces que ocurrió esta excepción.

Fecha del último acceso
:::::::::::::::::::::::

Hora en la que ocurrió esta excepción.

Haga clic en el botón Eliminar de la página de detalles para eliminar la URL de fallo. Aparecerá un cuadro de diálogo de confirmación.


.. |image0| image:: ../../../resources/images/es/15.11/admin/failureurl-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/failureurl-2.png
