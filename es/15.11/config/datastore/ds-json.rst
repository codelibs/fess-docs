=============
Conector JSON
=============

Descripción general
===================

El conector JSON proporciona la funcionalidad para leer datos de archivos JSON del
sistema de archivos local, o de JSON obtenido mediante HTTP, y registrarlos en el
índice de |Fess|.

Esta funcionalidad requiere el plugin ``fess-ds-json``.

Es compatible con los siguientes tres formatos, y de forma predeterminada el formato
se determina automáticamente a partir del contenido del archivo.

- Formato JSON Lines (un objeto JSON por línea)
- Un array de objetos JSON (ya sea con formato legible o compactado en una sola línea)
- Un único objeto JSON

Los registros se leen uno por uno, por lo que incluso con un array grande, el archivo
completo no se mantiene en memoria.

.. note::

   La obtención mediante HTTP (parámetro ``urls``) y la configuración de permisos a
   partir de los registros están disponibles en ``fess-ds-json`` 15.11 y posteriores.

Requisitos previos
==================

1. Es necesario instalar el plugin
2. Se requiere acceso a los archivos JSON o a la API
3. Es necesario comprender la estructura del JSON

Instalación del plugin
----------------------

Método 1: Instalar desde la pantalla de administración

1. Abrir "Sistema" -> "Plugin"
2. Subir el archivo JAR
3. Reiniciar |Fess|

Método 2: Colocar el archivo JAR directamente

::

    # Descargar desde el repositorio de CodeLibs
    wget https://maven.codelibs.org/org/codelibs/fess/fess-ds-json/X.X.X/fess-ds-json-X.X.X.jar

    # Colocar
    cp fess-ds-json-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # o
    cp fess-ds-json-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

.. note::

   A partir de la versión 15.8.0, los JAR se distribuyen en el
   `repositorio de CodeLibs <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-json/>`_.
   Para la versión 15.7.0 y anteriores, se encuentran en
   `Maven Central <https://repo1.maven.org/maven2/org/codelibs/fess/fess-ds-json/>`_.

Configuración
=============

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo
   * - Nombre
     - Products JSON
   * - Nombre del manejador
     - JsonDataStore
   * - Habilitado
     - Activado

Configuración de parámetros
---------------------------

Archivo local:

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

Múltiples archivos:

::

    files=/var/data/data1.json,/var/data/data2.json
    file_encoding=UTF-8

Especificar un directorio:

::

    directories=/var/data/json_dir/
    file_encoding=UTF-8

Lista de parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - Parámetro
     - Valor predeterminado
     - Descripción
   * - ``files``
     -
     - Ruta de los archivos JSON a procesar (se pueden especificar varias, separadas por comas). Se procesan en el orden especificado.
   * - ``directories``
     -
     - Ruta de los directorios que contienen archivos JSON (se pueden especificar varias, separadas por comas).
   * - ``recursive``
     - ``false``
     - Indica si se debe recorrer ``directories`` incluyendo sus subdirectorios.
   * - ``max_depth``
     - ``10``
     - Cuando ``recursive=true``, indica hasta cuántos niveles de profundidad se desciende en cada directorio. Si se especifica ``0``, el comportamiento es el mismo que ``recursive=false``.
   * - ``include_pattern``
     -
     - Expresión regular con la que debe coincidir completamente la ruta absoluta del archivo.
   * - ``exclude_pattern``
     -
     - Expresión regular con la que no debe coincidir la ruta absoluta del archivo.
   * - ``file_suffixes``
     - ``.json,.jsonl``
     - Extensiones de los archivos a procesar (se pueden especificar varias, separadas por comas). No distingue entre mayúsculas y minúsculas.
   * - ``file_encoding``
     - ``UTF-8``
     - Codificación de caracteres del archivo.
   * - ``format``
     - ``auto``
     - Formato del documento. Uno de ``auto``, ``jsonl`` o ``json``.
   * - ``root_path``
     -
     - JSON Pointer que indica la posición desde la que se leen los registros (ejemplo: ``/data/items``).

.. note::

   Los nombres de los parámetros se muestran en snake_case, pero también se pueden usar
   en camelCase de la misma manera (por ejemplo, ``fileEncoding`` en lugar de
   ``file_encoding``).

.. note::

   Especifique al menos uno de ``files``, ``directories`` o ``urls``. Si todos están
   vacíos, se produce un error. No son excluyentes entre sí: si se especifican varios,
   se procesan todos. Aunque el mismo archivo sea alcanzable desde ``files`` y
   ``directories``, solo se lee una vez.

Orden de exploración de archivos
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Los archivos especificados en ``files`` se procesan en el orden especificado.
- Los archivos encontrados bajo ``directories`` se procesan en orden de fecha de
  modificación, del más antiguo al más reciente.
- Los archivos especificados en ``files`` se procesan antes que los archivos bajo
  ``directories``.

El filtrado mediante ``file_suffixes`` también se aplica a los archivos especificados
directamente en ``files``. Los archivos cuya extensión no coincide se omiten, y el motivo
se anota en el registro.

El rastreo falla cuando ``files`` o ``directories`` no se pueden leer por completo: una ruta
inexistente, un directorio especificado en ``files``, un archivo especificado en ``directories``,
un directorio que no se puede listar, un archivo que no se puede leer, o un archivo o registro que
no se puede analizar. Cada caso se registra en las URL fallidas y todo lo demás se lee igualmente.
Los documentos de rastreos anteriores se conservan. Un directorio vacío no es un fallo.

``format``
----------

``auto`` lee el inicio del documento y determina el formato a partir de su sintaxis.
Esto permite la detección correcta con cualquiera de los tres formatos, siempre que el
archivo esté escrito correctamente.

Especifique explícitamente ``format=jsonl`` cuando el archivo esté en formato JSON Lines
y exista la posibilidad de que las líneas cercanas al inicio estén dañadas (líneas de
banner, mensajes de progreso, registros cortados a mitad de una transferencia, etc.), ya que
la detección automática necesitaría omitir esas líneas para poder determinar el formato.

Esta configuración también determina el alcance del impacto de los registros no válidos.

- **Formato JSON Lines**: como cada línea se analiza de forma independiente, el costo de
  una línea no válida se limita a esa línea. El fallo se registra en las URL fallidas con
  la clave ``<ruta absoluta del archivo>@<número de línea>``, y el procesamiento continúa
  normalmente desde la línea siguiente.
- **El resto de formatos**: como se leen como un flujo de tokens, un único fallo puede
  afectar a los registros posteriores. Un documento cortado a mitad de un objeto no puede
  recuperarse, y si se producen fallos consecutivos un número determinado de veces, el
  procesamiento de ese archivo se interrumpe con una advertencia.

``root_path``
-------------

Si se especifica un JSON Pointer que apunta a un array anidado, sus elementos se
registran como registros.

::

    root_path=/data/items

.. code-block:: json

    { "meta": { "count": 2 }, "data": { "items": [ { "id": "1" }, { "id": "2" } ] } }

- Si apunta a un array, cada uno de sus elementos se convierte en un registro.
- Si apunta a un objeto, ese objeto se convierte en un único registro.
- Si no coincide con ninguna posición, no se produce un error, sino que el número de
  registros resultante es 0.
- Se pueden usar los caracteres de escape de JSON Pointer (``~1`` para ``/`` y ``~0``
  para ``~``).

``root_path`` tiene prioridad sobre ``format``. Esto se debe a que el documento al que se
llega mediante el JSON Pointer no se lee línea por línea; si se especifica junto con
``format=jsonl``, se anota en el registro una advertencia al respecto.

.. warning::

   ``root_path`` debe comenzar con ``/``. Si se olvida el ``/`` inicial, como en
   ``data/items``, no puede interpretarse como un JSON Pointer y toda la configuración del
   almacén de datos termina en error. En este caso, la URL fallida se registra con el nombre de
   la configuración del almacén de datos, no con el nombre del parámetro, por lo que debe
   identificar el parámetro causante a partir del mensaje
   ``JSON Pointer expression must start with '/'`` en el registro.

.. note::

   Si se lee, sin especificar ``root_path``, un documento con formato legible cuyos
   registros abarcan varias líneas (el llamado formato envoltorio, que incluye
   metainformación y un array), se intentará un análisis línea por línea, por lo que no
   se obtendrán los registros previstos y se registrarán fallos. Para este tipo de
   documentos, especifique ``root_path``.

Obtención desde URL (``urls``)
------------------------------

Si especifica una URL que devuelve JSON, como una API REST, la respuesta se lee y se
registra.

::

    urls=https://api.example.com/v1/articles
    auth_type=bearer
    bearer.token=xxxxxxxx
    paging.type=cursor
    paging.next_pointer=/meta/next_cursor
    root_path=/data

Cada URL se obtiene con ``GET``. Separe varias URL con comas (una coma dentro de la
consulta no actúa como separador). ``format``, ``root_path`` y ``file_encoding``
también se aplican a la respuesta.

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - Parámetro
     - Valor predeterminado
     - Descripción
   * - ``urls``
     -
     - URL con ``http`` / ``https`` (se pueden especificar varias, separadas por comas). No se puede especificar un nombre de usuario en la URL.
   * - ``auth_type``
     - ``none``
     - Uno de ``none``, ``bearer``, ``basic`` o ``api_key``.
   * - ``bearer.token``
     -
     - El token para ``bearer``.
   * - ``basic.username``, ``basic.password``
     -
     - El nombre de usuario y la contraseña para ``basic``.
   * - ``api_key.header``, ``api_key.token``
     -
     - El nombre de la cabecera de solicitud y la clave que se envía en ella para ``api_key``.
   * - ``header.<nombre>``
     -
     - Cabecera de solicitud que se añade.
   * - ``paging.type``
     - ``none``
     - Uno de ``none``, ``page``, ``offset``, ``cursor`` o ``link``.
   * - ``paging.page_param``, ``paging.start``
     - ``page``, ``1``
     - Nombre del parámetro de consulta y número de la primera página en el método ``page``.
   * - ``paging.offset_param``, ``paging.limit_param``, ``paging.limit``
     - ``offset``, ``limit``, ``100``
     - Nombres de los parámetros de consulta y número de elementos por página en el método ``offset``.
   * - ``paging.cursor_param``
     - ``cursor``
     - Nombre del parámetro de consulta con el que se pasa el cursor en el método ``cursor``.
   * - ``paging.next_pointer``
     -
     - JSON Pointer que apunta al siguiente cursor (obligatorio en el método ``cursor``) o a la siguiente URL (método ``link``). Si se omite en el método ``link``, se usa la cabecera ``Link`` con ``rel="next"``.
   * - ``paging.max_pages``
     - ``10000``
     - El rastreo falla si el número de páginas supera este valor.
   * - ``max_retry_count``
     - ``3``
     - Número de reintentos ante una respuesta ``429`` o ``5xx``. Se espera según indique ``Retry-After`` (máximo 60 segundos).
   * - ``connection_timeout``, ``read_timeout``
     - ``10000``, ``30000``
     - Tiempos de espera (en milisegundos).

- ``page`` y ``offset`` finalizan con una respuesta sin registros.
- ``cursor`` y ``link`` finalizan cuando no hay un valor siguiente.
- No se solicita una URL de página siguiente con un esquema, host o puerto diferente.
  Tampoco se siguen las redirecciones.
- A todas las URL de ``urls`` se les envían los mismos datos de autenticación y ``header.*``.
  Especifique únicamente servidores a los que se puedan enviar.
- Especifique las credenciales en ``bearer.token``, ``basic.password`` o
  ``api_key.token``. |Fess| cifra los parámetros con estos nombres. ``urls``,
  ``header.*``, ``auth_type``, ``basic.*``, ``bearer.*`` y ``api_key.*`` no se pueden
  referenciar desde los scripts.
- No se admiten la obtención incremental, OAuth ni ``POST``. Tampoco hay
  configuración de proxy.

Si la obtención falla
~~~~~~~~~~~~~~~~~~~~~

En los siguientes casos, el rastreo de esa configuración del almacén de datos falla.

- El estado de la respuesta no es ``2xx``
- La respuesta está vacía o no se puede analizar
- ``root_path`` no coincide con nada
- Se ha superado ``paging.max_pages``

El motivo se registra en la URL fallida, eliminando la consulta de la URL. La lectura
de las demás URL continúa. En |Fess| 15.11 y posteriores, se conservan los documentos
registrados en rastreos anteriores. En versiones anteriores, se eliminan los
documentos que no se hayan leído esta vez.

.. note::

   Con el método ``page`` u ``offset``, el rastreo falla por este motivo con las API
   que devuelven ``404`` después de la última página, o con las API que dejan de
   devolver la propia clave de ``root_path``.

Uso de los permisos de los registros
------------------------------------

Si los registros contienen nombres de usuarios o grupos, puede usarlos como permisos
de los documentos. Funciona tanto con archivos como con URL.

::

    role.user_pointer=/acl/users
    role.group_pointer=/acl/groups
    default_permissions={role}admin

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Parámetro
     - Descripción
   * - ``role.user_pointer``, ``role.group_pointer``
     - JSON Pointer que apunta, dentro de cada registro (por debajo de ``root_path``), a un nombre o a un array de nombres.
   * - ``default_permissions``
     - Permisos como ``{role}admin`` (separados por comas). Se añaden a ``json.roles``. Solo se usa cuando se especifica alguno de los anteriores.

El plugin no asigna los permisos por sí mismo. Los ofrece al script como
``json.roles``, y se aplican cuando el script contiene la siguiente línea.

::

    role=json.roles

``json.roles`` contiene lo siguiente:

- los nombres de usuarios y grupos del registro a los que apuntan los Pointer
- ``default_permissions``
- el campo **Permisos** de la configuración del almacén de datos

.. warning::

   Elimine ``{role}guest`` del campo **Permisos**. Una configuración de almacén de datos
   nueva lo incluye de forma predeterminada, y se añade a ``json.roles`` como los demás
   valores del campo, por lo que todos los documentos se pueden buscar sin iniciar sesión
   hasta que lo elimine.

Si ningún valor del script hace referencia a ``json.roles``, un documento solo tiene el
campo **Permisos**, y los Pointer y ``default_permissions`` no tienen efecto.

Los nombres deben coincidir con los nombres con los que |Fess| identifica a los
usuarios y grupos. Los objetos y los nombres que contienen una barra invertida se
omiten con una advertencia. A un registro sin nombres solo se le asignan
``default_permissions`` y el campo **Permisos**, y si ambos están vacíos, el documento
no aparece en los resultados de búsqueda. Si especifica ``{role}guest`` en
``default_permissions``, todos los documentos se pueden buscar sin iniciar
sesión.

.. warning::

   Aunque cambien los permisos, la versión anterior de un documento no siempre se
   elimina de inmediato. Como los permisos forman parte del ID del documento, un
   registro modificado se registra como un documento nuevo, y el documento antiguo se
   puede seguir buscando con los permisos anteriores hasta que caduque (el período de
   limpieza, 3 días de forma predeterminada). Lo mismo ocurre con los documentos
   registrados antes de usar ``json.roles`` por primera vez (normalmente tienen
   ``{role}guest``).

   Si el script usa ``json.roles`` y la configuración del almacén de datos lee solo
   ``urls``, se establece ``keep_expires_docs=false`` salvo que la configuración lo
   especifique. Así, un rastreo que finaliza normalmente elimina los documentos que no
   ha vuelto a registrar, incluidos los de los registros que fallaron en el script.

   Con ``files`` o ``directories`` no se establece. Si especifica usted mismo
   ``keep_expires_docs=false``, tiene el mismo efecto.

Configuración de scripts
------------------------

Los valores de cada campo se construyen referenciando los valores de cada campo del
objeto JSON. Los campos de nivel superior del objeto JSON pueden referenciarse
directamente en el script como **variables sin prefijo** (no se usa ningún prefijo como
``data.``).

Objeto JSON simple:

::

    url="https://shop.example.com/product/" + id
    title=name
    content=description
    digest=description
    host="shop.example.com"
    site="shop.example.com"

Los objetos anidados pueden referenciarse como mapas, y los arrays anidados como listas:

::

    url="https://example.com/product/" + id
    title=product.name
    content=product.description
    price=product.pricing.amount
    first_tag=tags[0]

Campos disponibles
~~~~~~~~~~~~~~~~~~

- ``<nombre_de_campo>`` - Referencia directa por nombre a un campo de nivel superior del
  objeto JSON
- ``<padre>.<hijo>`` - Campo de un objeto anidado
- ``<array>[<índice>]`` - Elemento de un array
- ``<array>.<método>`` - Métodos de la ``java.util.List`` recibida, como ``size()``.
  Los métodos de array de JavaScript como ``join()`` y ``map()`` **no** están
  disponibles sobre ella (consulte "Unión de arrays")

.. note::

   Si el valor de un campo es ``null``, ese campo no se registra en el documento.

.. note::

   En |Fess| 15.9, el motor de scripts integrado pasó a ser JavaScript. Groovy se ofrece
   como el plugin ``fess-script-groovy``. El motor a utilizar se especifica mediante el
   parámetro del almacén de datos ``script_type`` (por ejemplo, ``script_type=javascript``). Si
   se omite, se utiliza ``groovy``. Las referencias simples y la concatenación de cadenas
   como en los ejemplos anteriores funcionan igual en ambos motores, pero el resto de la
   sintaxis difiere según el motor.

Consideraciones
===============

Los parámetros cuyo nombre coincide con ``app.encrypt.property.pattern`` (por defecto,
los que terminan en ``password``, ``passphrase``, ``key``, ``token`` o ``secret``, sin distinguir mayúsculas de minúsculas) se referencian desde
el script como ``null``. Esto evita que las credenciales escritas en los parámetros del
almacén de datos se copien a los campos del índice.

Si existe un campo con el mismo nombre en el registro, al igual que con los demás
parámetros, tiene prioridad el valor del registro.

.. note::

   La coincidencia se determina mediante una comparación exacta y sensible a mayúsculas
   y minúsculas sobre el nombre del parámetro. ``access_token`` está incluido, pero su
   variante en camelCase, ``accessToken``, no lo está. Si escribe credenciales en los
   parámetros, hágalo en snake_case.

Errores en los parámetros
=========================

Si se especifica un valor no válido para ``format``, ``include_pattern`` o
``exclude_pattern``, o si la configuración de ``urls``, de la autenticación, ``paging.*``,
``role.*`` o ``default_permissions`` es incorrecta, el rastreo falla antes de leer
ningún dato, y se registra una URL fallida (por ejemplo, ``JsonDataStore:format``).
Los errores de ``urls``, de la autenticación y de ``paging.*`` se registran como
``JsonDataStore:urls``, y los de ``role.*`` y ``default_permissions`` como
``JsonDataStore:role``.

Si se especifica un valor no numérico para ``max_depth``, esto se anota en el registro y se
utiliza el valor predeterminado.

.. note::

   El rastreo del almacén de datos finaliza como un trabajo exitoso incluso si no se obtiene
   ningún objetivo. Si el número de elementos obtenidos difiere de lo esperado, verifique
   el número de documentos en el índice, las URL fallidas y el archivo
   ``fess-crawler.log``.

Ejemplos de uso
===============

Catálogo de productos
---------------------

Parámetros:

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

Script:

::

    url="https://shop.example.com/product/" + product_id
    title=name
    content=description
    digest=category
    host="shop.example.com"
    site="shop.example.com"

Archivo con una respuesta de API guardada
-----------------------------------------

Parámetros:

::

    files=/var/data/response.json
    root_path=/data/items

Script:

::

    url="https://example.com/item/" + id
    title=title
    content=body
    host="example.com"
    site="example.com"

Procesar un directorio de forma recursiva
-----------------------------------------

Parámetros:

::

    directories=/var/data/exports
    recursive=true
    max_depth=3
    include_pattern=.*\.jsonl
    file_encoding=UTF-8

Uso avanzado de scripts
========================

Procesamiento condicional
--------------------------

Cada campo se evalúa como una expresión independiente. Para valores condicionales, utilice el operador ternario:

::

    url=status == "published" ? "https://example.com/product/" + id : null
    title=status == "published" ? name : null
    content=status == "published" ? description : null
    price=status == "published" ? price : null

Unión de arrays
----------------

::

    url="https://example.com/article/" + id
    title=title
    content=content
    tags=tags != null ? java.lang.String.join(", ", tags) : ""
    categories=categories != null ? Java.from(categories).map(c => c.name).join(", ") : ""

.. note::

   Un array JSON se pasa al script como ``java.util.List`` y un objeto JSON anidado como
   ``java.util.Map``, no como un array ni un objeto de JavaScript. Por tanto los métodos de
   array de JavaScript no existen sobre ellos: ``tags.join(", ")`` falla con
   ``TypeError: tags.join is not a function`` y el campo se descarta. Utilice
   ``java.lang.String.join()`` para unir una lista de cadenas, o convierta la lista en un array
   de JavaScript con ``Java.from()`` cuando necesite ``map()`` y los demás métodos de array.
   El acceso por índice (``categories[0]``) y el acceso a propiedades de un objeto anidado
   (``.name``) los proporciona la interoperabilidad con Java y funcionan tal cual.

Configuración de valores predeterminados
-----------------------------------------

::

    url="https://example.com/item/" + id
    title=title || "Sin título"
    content=description || summary || "Sin descripción"
    price=price || 0

Formato de fechas
------------------

::

    url="https://example.com/post/" + id
    title=title
    content=body
    created=created_at
    last_modified=updated_at

Procesamiento de números
-------------------------

::

    url="https://example.com/product/" + id
    title=name
    content=description
    price=parseFloat(price)
    stock=parseInt(stock_quantity, 10)

``parseFloat`` y ``parseInt`` devuelven un número de coma flotante, a partir del cual OpenSearch
crea un campo ``float``. Defina ``price`` (``double``) y ``stock`` (``long``) en el mapeo del índice
antes del primer rastreo, como se describe en :ref:`search-custom-field-facet-sort-range`.

Solución de problemas
=====================

Archivo no encontrado
---------------------

**Síntoma**: en el registro aparece ``... does not exist.``, ``... is not a file.`` o
``... is skipped because its suffix is not one of ...``

**Verificaciones**:

1. Verificar que la ruta del archivo sea correcta
2. Confirmar que el archivo existe
3. Verificar que la extensión del archivo coincide con ``file_suffixes`` (por defecto,
   ``.json`` o ``.jsonl``)
4. Verificar que el usuario que ejecuta |Fess| tiene permisos de lectura

Error de análisis de JSON
-------------------------

**Síntoma**: en el registro aparece ``Failed to parse ...`` o ``Failed to read ...``, o se
registra una URL fallida

**Verificaciones**:

1. Verificar que el archivo sea JSON válido

   ::

       # Para el formato JSON Lines, verificar que cada línea sea un objeto JSON válido
       cat data.jsonl | jq -c .

       # Para arrays u objetos únicos
       jq . data.json

2. Verificar que la codificación de caracteres sea correcta
3. Verificar que el archivo no esté cortado a mitad
4. Verificar que no contenga comentarios (el estándar JSON no admite comentarios)

No se obtienen datos
--------------------

**Síntoma**: el rastreo tiene éxito pero el conteo es 0

**Verificaciones**:

1. Si especifica ``root_path``, verificar que ese JSON Pointer coincide con la
   estructura del documento (si no coincide, no se produce un error, sino que el
   resultado es 0 registros)
2. Verificar que ``include_pattern``, ``exclude_pattern`` o ``file_suffixes`` no estén
   excluyendo todos los objetivos. En ese caso, en el registro aparece
   ``No sources to process``
3. Verificar que la configuración del script sea correcta (comprobar que las referencias
   a campos no llevan el prefijo ``data.``)
4. Verificar que los nombres de los campos sean correctos (incluyendo mayúsculas y
   minúsculas)
5. Verificar que ``url`` se construye correctamente. Si ``url`` está vacío, cada registro
   se cuenta como un fallo

Caracteres ilegibles
--------------------

**Síntoma**: los caracteres del documento registrado están corruptos

Si se especifica en ``file_encoding`` una codificación que existe pero es incorrecta, no
se produce un error y el documento se registra con los caracteres corruptos. Verifique la
codificación real del archivo. Si se especifica el nombre de una codificación que no
existe, se registra una URL fallida por cada archivo.

Archivo JSON grande
-------------------

**Síntoma**: memoria insuficiente o tiempo de espera agotado

Los registros se leen uno por uno, por lo que el tamaño total del archivo no afecta
directamente al uso de memoria. Sin embargo, pueden surgir problemas cuando un registro
individual es extremadamente grande o cuando la carga del registro en el índice es alta.

**Solución**:

1. Dividir el archivo JSON en varios
2. Aumentar el tamaño del heap de |Fess|

Información de referencia
=========================

- :doc:`ds-overview` - Descripción general de conectores de almacén de datos
- :doc:`ds-csv` - Conector CSV
- :doc:`ds-database` - Conector de base de datos
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- `JSON (JavaScript Object Notation) <https://www.json.org/>`_
- `JSON Lines <https://jsonlines.org/>`_
- `JSON Pointer (RFC 6901) <https://datatracker.ietf.org/doc/html/rfc6901>`_
- `jq - JSON processor <https://stedolan.github.io/jq/>`_
