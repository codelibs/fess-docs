========================
Diccionario de Sinónimos
========================

Descripción general
===================

Los sinónimos son palabras que se escriben de forma diferente pero tienen el mismo significado (o un significado similar). Por ejemplo, "GB" y "gigabyte", "PC" y "computadora", o "TV" y "televisión" son sinónimos (palabras de significado equivalente). Si los registra en el diccionario de sinónimos de |Fess|, al buscar con una de estas palabras, los documentos que contengan las otras palabras registradas como sinónimo también se incluirán en los resultados de búsqueda. De este modo, puede evitar omisiones en la búsqueda causadas por variaciones en la escritura y aumentar la tasa de acierto de las búsquedas.

Puede administrar sinónimos de palabras con el mismo significado (GB, gigabyte, etc.).

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista de configuración de sinónimos que se muestra a continuación, seleccione [Sistema > Diccionario] en el menú izquierdo y luego haga clic en synonym.

|image0|

Para editar, haga clic en el nombre de la configuración.

Los botones de la parte superior derecha de la página son Diccionario (vuelve a la lista de diccionarios), Lista, Crear nuevo, Descargar y Subir (abren la página de descarga y la página de carga).

Método de configuración
-----------------------

Para abrir la página de configuración de sinónimos, haga clic en el botón "Crear nuevo".

|image1|

Parámetros de configuración
----------------------------

Dado que la configuración estándar para la creación de índices es bi-gram, es necesario registrar de manera que la palabra después de la conversión no sea de un solo carácter.
Además, al registrar sinónimos, es necesario registrar de la siguiente manera:

* Registrar hiragana en katakana
* Registrar los katakana pequeños en katakana de tamaño normal
* Registrar caracteres alfanuméricos de ancho completo en caracteres alfanuméricos de ancho medio
* No registrar sinónimos duplicados

Fuente
::::::

Ingrese la palabra que será objeto de tratamiento como sinónimo.

Destino
:::::::

Expanda la palabra ingresada en Fuente con la palabra convertida.
Por ejemplo, si desea tratar "TV" como "TV" y "テレビ", ingrese "TV" en Fuente e ingrese "TV" y "テレビ" en Destino.

.. note::

   Añadir o cambiar un sinónimo no afecta por sí solo a los resultados de búsqueda. Recargue el índice
   de documentos como se describe en :ref:`dict-apply-changes`.

Descarga
========

Puede descargar en el formato de diccionario de sinónimos proporcionado por Apache Lucene.

Carga
=====

Puede cargar en el formato de diccionario de sinónimos proporcionado por Apache Lucene.
Dado que los sinónimos son el reemplazo de un grupo de palabras por otro grupo de palabras, en la notación del diccionario se utilizan comas (,) y conversión (=>).
Por ejemplo, si desea reemplazar "TV" con "テレビ", use => y escríbalo de la siguiente manera:

::

    TV=>テレビ

Si desea tratar "fess" y "フェス" como lo mismo, escríbalo de la siguiente manera:

::

    fess,フエス=>fess,フエス

En casos como el anterior, también puede omitir => y escribirlo de la siguiente manera:

::

    fess,フエス


Véase también
=============

- :doc:`../user/search-or` - Búsqueda OR
- :doc:`../user/search-field` - Búsqueda con especificación de campos
- :doc:`dict-guide` - Diccionario


.. |image0| image:: ../../../resources/images/es/15.11/admin/synonym-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/synonym-2.png
