===========================
Rastreo de Almacén de Datos
===========================

Descripción general
===================

El rastreo del almacén de datos registra diversas fuentes de datos distintas de sitios web o archivos, como bases de datos relacionales (MySQL, PostgreSQL, Oracle) y archivos CSV, en el índice de |Fess| para la búsqueda de texto completo. Las fuentes de datos admitidas se pueden ampliar mediante complementos conectores de almacén de datos.

|Fess| puede rastrear fuentes de datos como bases de datos y CSV.
Aquí se explica la configuración del almacén de datos necesaria para ello.

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista para configurar el almacén de datos que se muestra a continuación, haga clic en [Rastreador > Almacén de datos] en el menú izquierdo.

|image0|

Para editar, haga clic en el nombre de la configuración.

Crear configuración
-------------------

Para abrir la página de configuración del almacén de datos, haga clic en el botón "Crear nuevo".

|image1|

Parámetros de configuración
----------------------------

Nombre
::::::

Especifique el nombre de la configuración de rastreo.

Nombre del manejador
::::::::::::::::::::

Es el nombre del manejador que procesa el almacén de datos.

* DatabaseDataStore: Rastrea bases de datos
* CsvDataStore: Rastrea archivos CSV/TSV
* CsvListDataStore: Rastrea archivos CSV que describen rutas de archivos a indexar

La lista desplegable del nombre del manejador solo muestra los manejadores proporcionados por los complementos conectores de almacén de datos instalados (``fess-ds-*``).
Si no hay ningún complemento instalado, no hay ningún manejador que seleccionar.
Para otros manejadores, consulte las páginas de conectores que se enumeran en :doc:`../config/datastore/ds-overview`.
Tenga en cuenta que ``EsDataStore`` (el complemento ``fess-ds-elasticsearch``), descrito en la documentación de versiones anteriores, no se publica desde la versión 15.6.0 y no está disponible en la 15.10.

.. note::

   ``DatabaseDataStore`` es proporcionado por el complemento conector de base de datos ( ``fess-ds-db`` ), y ``CsvDataStore`` / ``CsvListDataStore`` son proporcionados por el complemento conector de CSV ( ``fess-ds-csv`` ). Para ver la lista completa de conectores disponibles, consulte :doc:`../config/datastore/ds-overview`.

Parámetros
::::::::::

Especifique los parámetros relacionados con el almacén de datos.

El parámetro ``script_type`` selecciona el motor de scripting utilizado para evaluar
el campo Script descrito a continuación. Las configuraciones nuevas se rellenan con
``script_type=javascript``. Si no se especifica ``script_type``, el script se evalúa como Groovy.

Script
::::::

Especifique en qué campos configurar los valores obtenidos del almacén de datos, etc.
Las expresiones se escriben en la sintaxis del motor de scripting seleccionado mediante
``script_type`` (JavaScript de forma predeterminada).

.. warning::

   Con JavaScript, escriba cada línea como una expresión pura sin punto y coma final. Una línea
   que solo puede analizarse como bloque de sentencias —cualquiera con punto y coma final, o una
   declaración ``let`` / ``const``— se evalúa como ``null`` salvo que contenga un ``return``
   explícito, y un mapeo que se evalúa como ``null`` simplemente no establece ese campo. No hay
   ningún error ni ninguna línea de registro; el único síntoma es un campo que se queda vacío en
   silencio. Consulte :ref:`javascript-statement-null`
   (en :doc:`../config/scripting-javascript`).

Valor de impulso
::::::::::::::::

Especifique el valor de impulso de los documentos al rastrear con esta configuración.

Permisos
::::::::

Especifique el permiso para esta configuración.
La forma de especificar permisos es, por ejemplo, para mostrar resultados de búsqueda a usuarios que pertenecen al grupo developer, especifique {group}developer.
La especificación por usuario es {user}nombre_usuario, la especificación por rol es {role}nombre_rol, y la especificación por grupo es {group}nombre_grupo.
Prefije una entrada con ``(deny)``, por ejemplo ``(deny){role}nombre_rol``, para denegar el acceso. En 15.10, las siguientes entradas se rechazan con un error al guardar: un espacio en blanco (incluidos un espacio de ancho completo y un espacio de no separación) justo después de ``(allow)`` / ``(deny)``, o al inicio de una línea antes de ``{user}``, ``{group}`` o ``{role}``; ``(deny)``, ``{role}`` y similares escritos con caracteres de ancho completo; y un carácter invisible (como un espacio de ancho cero o una marca de orden de bytes) al inicio de una entrada o justo después de ``(allow)`` / ``(deny)``. Si un valor guardado por una versión anterior tiene alguna de estas formas, vuelva a introducirlo. Consulte :doc:`../config/security-role` para más detalles.

Hosts virtuales
:::::::::::::::

Especifique los nombres de host de los hosts virtuales, uno por línea.
Para más detalles, consulte :doc:`Host virtual en la guía de configuración <../config/security-virtual-host>`.

Estado
::::::

Especifique si desea utilizar esta configuración de rastreo.

Descripción
:::::::::::

Puede ingresar una descripción.

Eliminar configuración
----------------------

Haga clic en el nombre de la configuración en la página de lista y haga clic en el botón de eliminar para que aparezca un cuadro de diálogo de confirmación.
Al presionar el botón de eliminar, se eliminará la configuración.

.. note::

   Al eliminar una configuración no se eliminan los documentos que ya ha registrado en el índice. Siguen siendo localizables hasta que caducan. Un documento caduca al cabo del número de días indicado en «Eliminar documentos anteriores» de :doc:`general-guide` (``day.for.cleanup``, ``3`` de forma predeterminada), contados desde el inicio del último rastreo que lo registró o actualizó, y entonces el trabajo Doc Purger lo elimina del índice. Con ``-1``, los documentos registrados sin caducidad nunca se eliminan de esta forma.

   Para eliminar los documentos de inmediato, elimínelos usted mismo del índice. En la pantalla Búsqueda (:doc:`searchlist-guide`), busque los documentos de la configuración (por ejemplo con ``url:`` o ``host:``), compruebe los resultados y haga clic en el botón «Eliminar todo con esta consulta». También puede hacerlo con ``DELETE /api/admin/searchlist/query`` (consulte :doc:`../api/admin/api-admin-searchlist`).

Ejemplo
=======

DatabaseDataStore
-----------------

Se explicará el rastreo de bases de datos.

Como ejemplo, se explicará asumiendo que existe la siguiente tabla en una base de datos llamada testdb en MySQL, y que se puede conectar con el nombre de usuario hoge y la contraseña fuga.

::

    CREATE TABLE doc (
        id BIGINT NOT NULL AUTO_INCREMENT,
        title VARCHAR(100) NOT NULL,
        content VARCHAR(255) NOT NULL,
        latitude VARCHAR(20),
        longitude VARCHAR(20),
        versionNo INTEGER NOT NULL,
        PRIMARY KEY (id)
    );

Aquí, se insertarán los siguientes datos.

::

    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Título 1', 'Este es el contenido 1.', '37.77493', ' -122.419416', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Título 2', 'Este es el contenido 2.', '34.701909', '135.494977', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Título 3', 'Este es el contenido 3.', '-33.868901', '151.207091', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Título 4', 'Este es el contenido 4.', '51.500152', '-0.113736', 1);
    INSERT INTO doc (title, content, latitude, longitude, versionNo) VALUES ('Título 5', 'Este es el contenido 5.', '35.681137', '139.766084', 1);

Parámetros
::::::::::

Un ejemplo de configuración de parámetros sería el siguiente.

::

    driver=com.mysql.jdbc.Driver
    url=jdbc:mysql://localhost:3306/testdb?useUnicode=true&characterEncoding=UTF-8
    username=hoge
    password=fuga
    sql=select * from doc

Los parámetros están en formato "clave=valor". La descripción de las claves es la siguiente.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - driver
     - Nombre de la clase del controlador
   * - url
     - URL
   * - username
     - Nombre de usuario para conectarse a la BD
   * - password
     - Contraseña para conectarse a la BD
   * - sql
     - Sentencia SQL para obtener el objeto del rastreo

Tabla: Ejemplo de parámetros de configuración de BD


Script
::::::

Un ejemplo de configuración de script sería el siguiente.

::

    url="http://SERVERNAME/" + id
    host="SERVERNAME"
    site="SERVERNAME"
    title=title
    content=content
    cache=content
    digest=content
    anchor=
    content_length=content.length()
    last_modified=new java.util.Date()
    location=latitude + "," + longitude
    latitude=latitude
    longitude=longitude

Los parámetros están en formato "clave=valor". La descripción de las claves es la siguiente.

En el lado del valor, se describe en la sintaxis del motor de scripting seleccionado mediante ``script_type``.
Las cadenas deben encerrarse entre comillas dobles. Si accede por nombre de columna de la base de datos, será ese valor.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - url
     - URL (Configure una URL que pueda acceder a los datos según su entorno)
   * - host
     - Nombre de host
   * - site
     - Ruta del sitio
   * - title
     - Título
   * - content
     - Contenido del documento (cadena objeto de indexación)
   * - cache
     - Caché del documento (no es objeto de indexación)
   * - digest
     - Parte del resumen que se muestra en los resultados de búsqueda
   * - anchor
     - Enlaces contenidos en el documento (normalmente no es necesario especificarlo)
   * - content_length
     - Longitud del documento
   * - last_modified
     - Fecha de última actualización del documento

Tabla: Contenido de configuración del script


Controlador
:::::::::::

Se necesita un controlador para conectarse a la base de datos. Coloque el archivo jar en app/WEB-INF/lib.

CsvDataStore
------------

Se explicará el rastreo de archivos CSV.

Por ejemplo, genere el archivo test.csv en el directorio /home/taro/csv con el siguiente contenido.
La codificación del archivo debe ser UTF-8.

::

    1,Título 1,Esta es la prueba 1.
    2,Título 2,Esta es la prueba 2.
    3,Título 3,Esta es la prueba 3.
    4,Título 4,Esta es la prueba 4.
    5,Título 5,Esta es la prueba 5.
    6,Título 6,Esta es la prueba 6.
    7,Título 7,Esta es la prueba 7.
    8,Título 8,Esta es la prueba 8.
    9,Título 9,Esta es la prueba 9.


Parámetros
::::::::::

Un ejemplo de configuración de parámetros sería el siguiente.

::

    directories=/home/taro/csv
    fileEncoding=UTF-8

Los parámetros están en formato "clave=valor". La descripción de las claves es la siguiente.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - Directorio que contiene archivos CSV (.csv o .tsv)
   * - files
     - Archivo CSV (si se especifica directamente)
   * - fileEncoding
     - Codificación del archivo CSV
   * - separatorCharacter
     - Carácter separador


Tabla: Ejemplo de parámetros de configuración de archivo CSV


Script
::::::

Un ejemplo de configuración de script sería el siguiente.

::

    url="http://SERVERNAME/" + cell1
    host="SERVERNAME"
    site="SERVERNAME"
    title=cell2
    content=cell3
    cache=cell3
    digest=cell3
    anchor=
    content_length=cell3.length()
    last_modified=new java.util.Date()

Los parámetros están en formato "clave=valor".
Las claves son las mismas que en el caso del rastreo de bases de datos.
Los datos dentro del archivo CSV se mantienen en cell[número] (el número comienza desde 1).
Si no hay datos en una celda del archivo CSV, puede ser nulo.

CsvListDataStore
----------------

Se utiliza al rastrear una gran cantidad de archivos.
Al colocar un archivo CSV que describe las rutas de los archivos actualizados y rastrear solo las rutas especificadas, puede acortar el tiempo de ejecución del rastreo.

El formato para describir las rutas es el siguiente.

::

    [acción]<carácter separador>[ruta]

Especifique una de las siguientes acciones:

* create: Se creó el archivo
* modify: Se actualizó el archivo
* delete: Se eliminó el archivo

Por ejemplo, genere el archivo test.csv en el directorio /home/taro/csv con el siguiente contenido.
La codificación del archivo debe ser UTF-8.

Describa las rutas con la misma notación que cuando especifica rutas objetivo de rastreo en el rastreo de archivos.
Especifique como "``file:/[ruta]``" o "``smb://[ruta]``" de la siguiente manera.

::

    modify,smb://servername/data/testfile1.txt
    modify,smb://servername/data/testfile2.txt
    modify,smb://servername/data/testfile3.txt
    modify,smb://servername/data/testfile4.txt
    modify,smb://servername/data/testfile5.txt
    modify,smb://servername/data/testfile6.txt
    modify,smb://servername/data/testfile7.txt
    modify,smb://servername/data/testfile8.txt
    modify,smb://servername/data/testfile9.txt
    modify,smb://servername/data/testfile10.txt


Parámetros
::::::::::

Un ejemplo de configuración de parámetros sería el siguiente.

::

    directories=/home/taro/csv
    fileEncoding=UTF-8

Los parámetros están en formato "clave=valor". La descripción de las claves es la siguiente.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - directories
     - Directorio que contiene archivos CSV (.csv o .tsv)
   * - fileEncoding
     - Codificación del archivo CSV
   * - separatorCharacter
     - Carácter separador


Tabla: Ejemplo de parámetros de configuración de archivo CSV


Script
::::::

Un ejemplo de configuración de script sería el siguiente.

::

    event_type=cell1
    url=cell2

Los parámetros están en formato "clave=valor".
Las claves son las mismas que en el caso del rastreo de bases de datos.

Si se requiere autenticación en el destino del rastreo, también es necesario configurar lo siguiente.

::

    crawler.file.auth=example
    crawler.file.auth.example.scheme=SAMBA
    crawler.file.auth.example.username=username
    crawler.file.auth.example.password=password

Páginas Relacionadas
====================

- :doc:`../config/datastore/index`
- :doc:`../config/datastore/ds-database`
- :doc:`../config/datastore/ds-overview`
- :doc:`../config/crawler-basic`

.. |image0| image:: ../../../resources/images/es/15.10/admin/dataconfig-1.png
.. |image1| image:: ../../../resources/images/es/15.10/admin/dataconfig-2.png
