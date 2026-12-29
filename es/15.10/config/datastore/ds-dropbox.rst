==================================
Conector de Dropbox
==================================

Descripción General
===================

El conector de Dropbox proporciona funcionalidad para obtener archivos del almacenamiento
en la nube Dropbox y registrarlos en el índice de |Fess|.

Esta funcionalidad requiere el plugin ``fess-ds-dropbox``.

Servicios Compatibles
=====================

- Dropbox (almacenamiento de archivos)
- Dropbox Paper (documentos)

Requisitos Previos
==================

1. Se requiere instalación del plugin
2. Se requiere una cuenta de desarrollador de Dropbox y la creación de una aplicación
3. Se requiere obtener un token de acceso o un token de actualización (el token de actualización requiere el plugin 15.10.2 o posterior)

Instalación del Plugin
----------------------

Instale desde la consola de administración en "Sistema" -> "Plugins":

1. Descargue ``fess-ds-dropbox-X.X.X.jar`` del `repositorio de CodeLibs <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-dropbox/>`__ (a partir de la versión 15.8.0 ya no está en Maven Central)
2. Cargue e instale desde la pantalla de administración de plugins
3. Reinicie |Fess|

O consulte :doc:`../../admin/plugin-guide` para más detalles.

.. note::

   El SDK de Dropbox incluido en el plugin 15.10.2 y anteriores falla en la negociación TLS con la API de Dropbox (``SSLHandshakeException``), por lo que los rastreos fallan. Use el plugin 15.10.3 o posterior.

Método de Configuración
=======================

Configure desde la consola de administración en "Rastreador" -> "Almacén de Datos" -> "Crear Nuevo".

Configuración Básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo de Configuración
   * - Nombre
     - Company Dropbox
   * - Nombre del Manejador
     - DropboxDataStore o DropboxPaperDataStore
   * - Habilitado
     - Activado

Configuración de Parámetros
----------------------------

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Lista de Parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``access_token``
     - Si no se usa ``refresh_token``
     - Token de acceso de Dropbox (generado en App Console). Caduca al cabo de unas cuatro horas, por lo que para rastreos programados use ``refresh_token`` (plugin 15.10.2 o posterior). No se usa cuando ``refresh_token`` está configurado
   * - ``refresh_token``
     - No
     - Plugin 15.10.2 o posterior. Token de actualización de Dropbox, con el que se obtienen tokens de acceso cuando se necesitan (véase "Autenticación con token de actualización")
   * - ``app_key``
     - Con ``refresh_token``
     - Plugin 15.10.2 o posterior. App key de su aplicación de Dropbox
   * - ``app_secret``
     - Con ``refresh_token``
     - Plugin 15.10.2 o posterior. App secret de su aplicación de Dropbox
   * - ``basic_plan``
     - No
     - ``true`` para cuenta individual, ``false`` para cuenta de equipo (predeterminado: ``false``)
   * - ``use_team_folder_members``
     - No
     - Plugin 15.10.1 o posterior. Los archivos de una carpeta de equipo reciben solo los roles de los miembros de esa carpeta, directamente o a través de un grupo. Con ``false`` reciben los roles de todos los miembros del equipo (predeterminado: ``true``). Véase "Miembros de las carpetas de equipo"
   * - ``proxy_host``
     - No
     - Nombre de host del proxy HTTP a través del cual se conecta a Dropbox. Si no se define, se accede a Dropbox directamente. Los ajustes de proxy de la JVM (como ``-Dhttps.proxyHost``) no se usan porque el SDK de Dropbox los ignora, así que defina este parámetro en entornos que solo salen al exterior a través de un proxy. Se aplica a los almacenes de datos Dropbox y Dropbox Paper. No hay un parámetro para la autenticación del proxy
   * - ``proxy_port``
     - Si se define ``proxy_host``
     - Puerto del proxy HTTP. Si ``proxy_host`` está definido y este valor falta o no es un número, el almacén de datos falla con un error
   * - ``max_size``
     - No
     - Tamaño máximo de archivo para indexación en bytes (predeterminado: ``10000000``)
   * - ``number_of_threads``
     - No
     - Número de hilos para rastreo (predeterminado: ``1``)
   * - ``ignore_folder``
     - No
     - Indica si se omiten los metadatos de carpetas (predeterminado: ``true``)
   * - ``ignore_error``
     - No
     - Indica si se ignoran los errores durante la extracción de contenido (predeterminado: ``true``)
   * - ``supported_mimetypes``
     - No
     - Patrones regex para tipos MIME permitidos, separados por comas (predeterminado: ``.*``)
   * - ``include_pattern``
     - No
     - Patrón de URL a incluir en el rastreo
   * - ``exclude_pattern``
     - No
     - Patrón de URL a excluir del rastreo
   * - ``default_permissions``
     - No
     - Permisos predeterminados para documentos indexados, separados por comas
   * - ``max_cached_content_size``
     - No
     - Tamaño máximo de contenido almacenado en caché en memoria en bytes. El contenido que supere este límite se escribe en un archivo temporal (predeterminado: ``1048576``)

Configuración de Script
-----------------------

Para Archivos de Dropbox
~~~~~~~~~~~~~~~~~~~~~~~~

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Campos disponibles:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Descripción
   * - ``file.url``
     - Enlace de vista previa del archivo
   * - ``file.contents``
     - Contenido de texto del archivo
   * - ``file.mimetype``
     - Tipo MIME del archivo
   * - ``file.filetype``
     - Tipo de archivo
   * - ``file.name``
     - Nombre del archivo
   * - ``file.path_display``
     - Ruta del archivo
   * - ``file.size``
     - Tamaño del archivo (bytes)
   * - ``file.client_modified``
     - Fecha de ultima modificacion del lado del cliente
   * - ``file.server_modified``
     - Fecha de ultima modificacion del lado del servidor
   * - ``file.roles``
     - Permisos de acceso del archivo
   * - ``file.id``
     - ID del archivo de Dropbox
   * - ``file.path_lower``
     - Ruta del archivo en minúsculas
   * - ``file.parent_shared_folder_id``
     - ID de la carpeta compartida principal
   * - ``file.content_hash``
     - Hash del contenido
   * - ``file.rev``
     - Revisión del archivo

Para Dropbox Paper
~~~~~~~~~~~~~~~~~~

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Campos disponibles:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Descripción
   * - ``paper.url``
     - Enlace de vista previa del documento Paper
   * - ``paper.contents``
     - Contenido de texto del documento Paper
   * - ``paper.mimetype``
     - Tipo MIME
   * - ``paper.filetype``
     - Tipo de archivo
   * - ``paper.title``
     - Título del documento Paper
   * - ``paper.owner``
     - Propietario del documento Paper
   * - ``paper.roles``
     - Permisos de acceso del documento
   * - ``paper.revision``
     - Revisión del documento Paper

Configuración de Autenticación de Dropbox
==========================================

Tipo de Cuenta y Token de Acceso
---------------------------------

Este conector alterna entre dos modos de operación según el parámetro ``basic_plan``.
Dado que el tipo de aplicación y de token de acceso que se debe crear difiere, verifíquelo primero.

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - Modo
     - ``basic_plan``
     - Descripción
   * - Cuenta de equipo (predeterminado)
     - ``false``
     - Destinado a cuentas Dropbox Business (equipo). Requiere un token de acceso con permisos de administrador del equipo, y rastrea archivos de los miembros del equipo y carpetas de equipo de forma transversal.
   * - Cuenta individual
     - ``true``
     - Destinado a cuentas individuales (no de equipo). Utiliza un token de acceso con alcance estándar y rastrea directamente los archivos dentro de esa cuenta.

.. note::
   Con la configuración predeterminada (``basic_plan=false``), se utilizan las API de administración de equipos
   (lista de miembros, acceso a archivos por miembro, carpetas de equipo), por lo que es obligatorio
   disponer de una cuenta Dropbox Business y un token con permisos de administrador del equipo.
   Si utiliza una cuenta individual, asegúrese de configurar ``basic_plan=true``.

Pasos para Obtener el Token de Acceso
--------------------------------------

1. Crear una aplicación en Dropbox App Console
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Acceda a https://www.dropbox.com/developers/apps:

1. Haga clic en "Create app"
2. Seleccione "Scoped access" para el tipo de API
3. Seleccione el tipo de acceso (se recomienda "Full Dropbox" para rastrear cuentas de equipo de forma transversal)
4. Ingrese el nombre de la aplicación y cree

2. Configuración de Permisos
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

En la pestaña "Permissions", seleccione los permisos requeridos:

**Permisos necesarios para el rastreo de archivos y Paper**:

- ``files.metadata.read`` - Lectura de metadatos de archivos
- ``files.content.read`` - Lectura de contenido de archivos y documentos Paper
- ``sharing.read`` - Lectura de información de uso compartido

**Permisos adicionales requeridos para cuentas de equipo** (``basic_plan=false``):

- ``members.read`` - Lectura de la lista de miembros del equipo
- ``groups.read`` - Lectura de los miembros de los grupos (carpetas de equipo que tienen un grupo entre sus miembros)
- Permisos de acceso a datos de equipo y espacios de equipo (necesarios para rastrear archivos por miembro y carpetas de equipo)

.. note::
   En el modo de cuenta de equipo, se accede a cada miembro y carpeta de equipo como administrador del equipo.
   Habilite los permisos de equipo mencionados en la pestaña Permissions y genere un token de administrador del equipo.

3. Generar Token de Acceso
~~~~~~~~~~~~~~~~~~~~~~~~~~

En la pestaña "Settings":

1. Desplácese hasta la sección "Generated access token"
2. Haga clic en el botón "Generate"
3. Copie el token generado (este token se muestra solo una vez)

Un token generado en App Console es de corta duración y caduca al cabo de unas cuatro horas. Para rastreos programados, use un token de actualización (plugin 15.10.2 o posterior; véase "Autenticación con token de actualización"). Los tokens emitidos anteriormente como de larga duración siguen funcionando.

.. warning::
   Guarde el token de acceso de forma segura. Con este token,
   es posible acceder a la cuenta de Dropbox.

4. Configurar el Token
~~~~~~~~~~~~~~~~~~~~~~

Configure el token obtenido en los parámetros:

::

    access_token=sl.your-dropbox-token-here

Autenticación con token de actualización
----------------------------------------

.. note::
   La autenticación con token de actualización es nueva y sus parámetros y comportamiento pueden cambiar. Si no funciona como espera, infórmelo en `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__.

Cuando se configuran ``refresh_token``, ``app_key`` y ``app_secret``, el almacén de datos obtiene los tokens de acceso por sí mismo. Los tres deben configurarse juntos. Los scripts no pueden leerlos.

::

    refresh_token=<REFRESH_TOKEN>
    app_key=<APP_KEY>
    app_secret=<APP_SECRET>

Obtenga un token de actualización de la siguiente manera (consulte también la `OAuth Guide <https://developers.dropbox.com/oauth-guide>`__ de Dropbox).

1. Abra su aplicación en la `App Console <https://www.dropbox.com/developers/apps>`__, seleccione en la pestaña "Permissions" los permisos que necesita el rastreo y anote el App key y el App secret.
2. Abra en un navegador la siguiente URL, con su App key, y permita el acceso. ``token_access_type=offline`` es lo que hace que Dropbox emita un token de actualización. A continuación se muestra un código de autorización.

   ::

       https://www.dropbox.com/oauth2/authorize?client_id=<APP_KEY>&response_type=code&token_access_type=offline

3. Canjee el código de autorización, que solo puede usarse una vez, por los tokens.

   ::

       curl https://api.dropboxapi.com/oauth2/token \
           -d grant_type=authorization_code \
           -d code=<AUTHORIZATION_CODE> \
           -d client_id=<APP_KEY> \
           -d client_secret=<APP_SECRET>

4. Configure el valor ``refresh_token`` de la respuesta en el parámetro ``refresh_token``.

Si cambia los permisos de la aplicación, obtenga un nuevo token de actualización.

Requiere el plugin 15.10.2 o posterior. Si está actualizando, tenga en cuenta que una configuración con solo algunos de los tres ahora falla. Por ejemplo, ``access_token`` junto con solo ``app_key`` o ``app_secret`` antes funcionaba porque estos se ignoraban, y ahora produce un error.

Configuración para Cuenta Individual
=====================================

Uso con Cuentas Individuales
-----------------------------

Para cuentas individuales (no cuentas de equipo),
configure el parámetro ``basic_plan`` como ``true``:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=true

Cuando es ``false`` (predeterminado), opera como cuenta de equipo y rastrea archivos de miembros y carpetas del equipo.
Cuando es ``true``, opera como cuenta individual y rastrea archivos directamente de la cuenta.

Ejemplos de Uso
===============

Rastrear Todos los Archivos de Dropbox
---------------------------------------

Parámetros:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Script:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filetype=file.filetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Rastrear Documentos de Dropbox Paper
--------------------------------------

Parámetros:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false

Script:

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Rastrear con Permisos
----------------------

Parámetros:

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    default_permissions={role}admin

Script (archivos de Dropbox):

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    content_length=file.size
    last_modified=file.client_modified
    role=file.roles

Script (Dropbox Paper):

::

    title=paper.title
    content=paper.contents
    url=paper.url
    mimetype=paper.mimetype
    filetype=paper.filetype
    role=paper.roles

Rastrear Solo Tipos de Archivo Específicos
-------------------------------------------

Para indexar únicamente tipos MIME específicos, especifique en el parámetro ``supported_mimetypes``
las expresiones regulares de los tipos MIME permitidos, separadas por comas.

.. note::
   Los scripts del almacén de datos evalúan cada línea como una expresión independiente con el formato ``campo=expresion``.
   Por ello, no es posible asignar múltiples campos en un bloque ``if`` de varias lineas.
   El filtrado por tipo MIME debe realizarse mediante el parámetro ``supported_mimetypes``, no con scripts.

Parámetros (solo PDF y archivos Word):

::

    access_token=sl.your-dropbox-token-here
    basic_plan=false
    supported_mimetypes=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

Script:

::

    url=file.url
    title=file.name
    content=file.contents
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified
    role=file.roles

Solución de Problemas
======================

Errores de Autenticación
-------------------------

**Síntoma**: ``Invalid access token`` o ``401 Unauthorized``

**Verifique**:

1. Verifique que el token de acceso se haya copiado correctamente
2. Verifique que el token no haya expirado (un token de acceso caduca al cabo de unas cuatro horas; para rastreos programados use ``refresh_token``, con el plugin 15.10.2 o posterior)
3. Verifique que los permisos requeridos estén otorgados en Dropbox App Console
4. Verifique que la aplicación no esté desactivada

No Se Pueden Obtener Archivos
------------------------------

**Síntoma**: El rastreo tiene éxito pero hay 0 archivos

**Verifique**:

1. Verifique que el "Access type" de la aplicación sea apropiado:

   - "Full Dropbox": Puede acceder a todo Dropbox
   - "App folder": Solo puede acceder a una carpeta específica

2. Verifique que los permisos requeridos estén otorgados:

   - ``files.metadata.read``
   - ``files.content.read``
   - ``sharing.read``

3. Verifique que existan archivos en la cuenta de Dropbox

Errores de Límite de Tasa de API
----------------------------------

**Síntoma**: Error ``429 Too Many Requests``

**Solución**:

1. Reduzca ``number_of_threads`` para disminuir el número de solicitudes simultáneas
2. Divida el almacén de datos en varios (por carpeta u otro criterio) y escalone los horarios de ejecución

.. note::
   ``basic_plan`` es un parámetro que alterna el tipo de cuenta (equipo/individual)
   y no afecta al ajuste de los límites de tasa. Configúrelo correctamente según su cuenta.

No Se Pueden Obtener Documentos Paper
---------------------------------------

**Síntoma**: Los documentos Paper no se rastrean

**Verifique**:

1. Verifique que el nombre del manejador sea ``DropboxPaperDataStore``
2. Verifique que se incluya el permiso ``files.content.read``
3. Verifique que realmente existan documentos Paper

Cuando Hay un Gran Número de Archivos
---------------------------------------

**Síntoma**: El rastreo toma mucho tiempo o se agota el tiempo

**Solución**:

1. Divida los almacenes de datos en múltiples (por unidad de carpeta, etc.)
2. Distribuya la carga con configuración de programacion
3. En el plan Basic, tenga en cuenta los límites de tasa de API

Permisos y Control de Acceso
==============================

Reflejar Permisos de Acceso de Dropbox
--------------------------------------

Con ``role=file.roles`` (``role=paper.roles`` para Paper) en el script, los roles determinados durante el rastreo se asignan a los documentos:

Parámetros:

::

    access_token=sl.your-dropbox-token-here
    default_permissions={role}dropbox-users

Script:

::

    url=file.url
    title=file.name
    content=file.contents
    role=file.roles
    mimetype=file.mimetype
    filename=file.name
    last_modified=file.client_modified

En una cuenta de equipo (``basic_plan=false``), ``file.roles`` y ``paper.roles`` contienen el rol
correspondiente a la dirección de correo del miembro del equipo del que se obtuvo el archivo
(para los archivos de carpetas de equipo, de forma predeterminada, los miembros de la carpeta) y los valores de
``default_permissions``. Con ``basic_plan=true`` contienen solo los valores de
``default_permissions`` y, si no se define ninguno, los documentos no aparecen en los resultados
de nadie. Aparte de los miembros de las carpetas de equipo, la configuración de uso compartido de Dropbox no se refleja.

Miembros de las carpetas de equipo
----------------------------------

De forma predeterminada, los archivos de una carpeta de equipo reciben solo los roles de quienes son miembros de esa carpeta, directamente o a través de un grupo. Con ``use_team_folder_members=false``, reciben los roles de todos los miembros del equipo (solo ``DropboxDataStore`` con una cuenta de equipo).

- Requiere el plugin 15.10.1 o posterior. Con 15.10.0, todos los miembros del equipo pueden encontrar los archivos de las carpetas de equipo.
- Con el plugin 15.10.3 o posterior, las carpetas de equipo archivadas, o en proceso de archivado, no se rastrean. Los documentos indexados anteriormente permanecen hasta que expiran.
- Para listar los miembros de una carpeta y de un grupo se requieren los permisos ``sharing.read`` y ``groups.read``. Sin ellos, el rastreo falla. Un token no recibe un permiso añadido a la aplicación después de su emisión, así que obtenga uno nuevo.
- Los scripts necesitan ``role=file.roles``. Sin ello, ni los roles de los miembros ni ``default_permissions`` llegan a los documentos.
- Una carpeta de equipo cuyos miembros no se pueden listar no se indexa y el rastreo falla. Los documentos de rastreos anteriores permanecen hasta que expiran. Sin embargo, si no tienen fecha de expiración («Eliminar documentos anteriores» de General está en ``-1``) o con ``keep_expires_docs=false``, |Fess| 15.10 los elimina aunque el rastreo falle.
- Si ningún miembro del equipo es miembro de la propia carpeta de equipo (por ejemplo, cuando los miembros se añaden solo a carpetas situadas dentro de ella), sus archivos no reciben ningún rol de miembro y solo se pueden encontrar mediante ``default_permissions``. Se registra una advertencia.
- Los miembros se toman de la propia carpeta de equipo. Los miembros de una carpeta interior no se usan, por lo que un miembro añadido solo a ella no obtiene ningún rol en los documentos de la carpeta de equipo. Una carpeta interior con miembros propios recibe los miembros de la carpeta de equipo.
- Tras actualizar desde 15.10.0, los documentos cuyos roles cambiaron no sustituyen a los antiguos, por lo que los documentos que todos los miembros del equipo pueden encontrar permanecen hasta que expiran (unos tres días con la configuración predeterminada). Elimínelos si no deben encontrarse hasta entonces.

Información de Referencia
==========================

- :doc:`ds-overview` - Descripción General de Conectores de Almacén de Datos
- :doc:`ds-box` - Conector de Box
- :doc:`ds-gsuite` - Conector de Google Workspace
- :doc:`../../admin/dataconfig-guide` - Guía de Configuración de Almacén de Datos
- `Desarrolladores de Dropbox <https://www.dropbox.com/developers>`_
- `Documentación de API de Dropbox <https://www.dropbox.com/developers/documentation>`_
