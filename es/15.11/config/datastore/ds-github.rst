==================================
Conector de GitHub
==================================

Visión General
==============

El conector de GitHub proporciona funcionalidad para obtener las incidencias, los pull requests y los archivos de texto de los repositorios de GitHub y registrarlos en el índice de |Fess|. Utiliza la API de GitHub y se autentica con un token de acceso personal o con una GitHub App. Cada documento puede restringirse para que solo puedan buscarlo los usuarios que pueden ver su repositorio (consulte «Permisos» más adelante).

Esta funcionalidad requiere el plugin ``fess-ds-github``.

.. note::

   Este plugin es nuevo y tiene carácter experimental (Experimental). Los parámetros y el comportamiento pueden cambiar en el futuro. Envíe los informes de problemas y las solicitudes de funciones a `GitHub Issues <https://github.com/codelibs/fess-ds-github/issues>`__ del repositorio.

Contenido Soportado
===================

- Incidencias (incluidos los comentarios)
- Pull requests (incluidos los comentarios y los comentarios de revisión)
- Archivos de texto de la rama predeterminada (las extensiones se indican con ``file_suffixes``)

Cada rastreo es un rastreo completo.

Cuándo usar este conector o el conector Git
-------------------------------------------

:doc:`ds-git` también lee repositorios. Ambos solo coinciden en los archivos de texto de la rama predeterminada.

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Elemento
     - Conector Git
     - Conector de GitHub
   * - Objeto
     - Archivos de cualquier repositorio Git (también formatos binarios a través de los extractores)
     - Incidencias, pull requests, comentarios y archivos de texto de GitHub
   * - Método de lectura
     - Clona el repositorio y lee los cambios desde el último rastreo
     - Llama a la API de GitHub y lo lee todo cada vez
   * - Permisos
     - Se indican en la configuración del almacén de datos
     - Pueden obtenerse de los usuarios que pueden ver el repositorio

Utilice el conector Git para el código fuente y para servidores Git distintos de GitHub, y el conector de GitHub para las incidencias, los pull requests y el control de permisos por repositorio. Si utiliza ambos con el mismo repositorio, indique ``content=issues,pulls`` en el conector de GitHub para que los archivos no se indexen dos veces.

Requisitos Previos
==================

1. Se requiere |Fess| 15.11 o posterior
2. Se requiere la instalación del plugin
3. Se requieren credenciales de GitHub (una GitHub App instalada o un token de acceso personal)

Instalación del Plugin
----------------------

Instale desde "Sistema" -> "Plugin" en la pantalla de administración, o ejecute ``bin/fess-setup install plugin fess-ds-github`` y reinicie |Fess|. Consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración en GitHub
-----------------------

La autenticación se realiza con uno de los métodos siguientes. Si se especifica ``token``, se utiliza ``token`` y no se utilizan los parámetros de la GitHub App.

**GitHub App**

1. Cree una GitHub App y concédale como permisos de repositorio la lectura de Metadata, Contents, Issues y Pull requests. Si utiliza ``saml`` o ``verified_email`` en ``user_name``, conceda también la lectura de los miembros de la organización.
2. Instale la App en la organización o cuenta de destino.
3. Indique el App ID (o el ID de cliente), el ID de instalación y la clave privada en ``app_id``, ``installation_id`` y ``private_key``. La clave privada es un PEM sin cifrar (PKCS#1 o PKCS#8) que se indica en una sola línea, sustituyendo los saltos de línea por ``\n``.

**Token de acceso personal**

Indique el token en ``token``. Si utiliza ``github.roles``, el token necesita permiso de push en el repositorio, porque GitHub solo devuelve la lista de colaboradores a las credenciales que tienen permisos suficientes sobre el repositorio. Si el token también puede acceder a repositorios en los que no tiene permiso de push, enumere en ``repositories`` los repositorios en los que sí lo tiene.

``token`` y ``private_key`` se cifran al guardarse y no se pasan al script.

Método de Configuración
=======================

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración Básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo
   * - Nombre
     - Company GitHub
   * - Nombre del manejador
     - GitHubDataStore
   * - Permisos
     - (déjelo vacío si utiliza ``role=github.roles``; consulte «Permisos»)
   * - Habilitado
     - Activado

Configuración de Parámetros
---------------------------

Ejemplo de autenticación con una GitHub App:

::

    app_id=123456
    installation_id=7890123
    private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----\n
    repositories=example/app,example/docs
    user_name=saml

Ejemplo de autenticación con un token de acceso personal:

::

    token=github_pat_**********************
    repositories=example/app
    user_name=login

Lista de Parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``token``
     - Condicional
     - Token de acceso personal. Obligatorio si no se utiliza una GitHub App
   * - ``app_id``
     - Condicional
     - App ID o ID de cliente de la GitHub App. Obligatorio si no hay ``token``
   * - ``private_key``
     - Condicional
     - Clave privada de la GitHub App (PEM en una sola línea, con los saltos de línea como ``\n``). Obligatorio si no hay ``token``
   * - ``installation_id``
     - Condicional
     - ID de instalación de la GitHub App. Obligatorio si no hay ``token``
   * - ``api_url``
     - No
     - URL base de la API. En GitHub Enterprise Server, indique ``https://nombre_del_host/api/v3`` (predeterminado: ``https://api.github.com``)
   * - ``repositories``
     - No
     - Lista separada por comas de los ``owner/name`` que se rastrean. Si está vacía, con una GitHub App se rastrean todos los repositorios de la instalación y con un token todos los repositorios a los que puede acceder el token
   * - ``include_archived``
     - No
     - Rastrear también los repositorios archivados de entre los obtenidos al listar (predeterminado: ``false``). Los repositorios indicados en ``repositories`` se rastrean siempre
   * - ``content``
     - No
     - Lista separada por comas de ``issues``, ``pulls`` y ``files`` (predeterminado: ``issues,pulls,files``)
   * - ``file_suffixes``
     - No
     - Lista separada por comas de las extensiones de los archivos que se indexan (no distingue mayúsculas de minúsculas. Predeterminado: ``.md,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - No
     - Los archivos que superen este número de bytes se omiten (predeterminado: ``10485760``)
   * - ``user_name``
     - Condicional
     - Tipo de nombre que corresponde al nombre de usuario de |Fess|. Uno de ``login``, ``verified_email`` o ``saml``. Obligatorio si el script utiliza ``github.roles``
   * - ``default_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``github.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``github.roles`` de los repositorios públicos
   * - ``max_retry_count``
     - No
     - Número de reintentos ante fallos de conexión y HTTP 5xx (predeterminado: ``3``)
   * - ``max_rate_limit_wait``
     - No
     - Límite del tiempo total que se espera en un rastreo a que se levante el límite de tasa (segundos, predeterminado: ``14400``)
   * - ``connection_timeout``
     - No
     - Tiempo de espera de conexión (milisegundos, predeterminado: ``10000``)
   * - ``read_timeout``
     - No
     - Tiempo de espera de lectura (milisegundos, predeterminado: ``30000``)

.. note::

   Si ``content``, ``repositories``, ``user_name``, los valores numéricos o los permisos no son válidos, el rastreo falla.

Configuración de Script
-----------------------

::

    url=github.url
    title=github.title
    content=github.content
    digest=github.content
    last_modified=github.updated
    role=github.roles

Campos Disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Campo
     - Tipos
     - Descripción
   * - ``github.type``
     - todos
     - ``issue``, ``pull_request`` o ``file``
   * - ``github.repository``
     - todos
     - ``owner/name``
   * - ``github.url``
     - todos
     - URL de la página en GitHub (en los archivos, la URL ``/blob/`` de la rama predeterminada)
   * - ``github.title``
     - todos
     - En las incidencias y los pull requests, el título; en los archivos, la ruta
   * - ``github.content``
     - todos
     - En las incidencias y los pull requests, el cuerpo y los comentarios (en los pull requests, también los comentarios de revisión); en los archivos, el contenido
   * - ``github.number``, ``github.author``, ``github.labels``, ``github.state``
     - incidencia, pull request
     - Número, nombre de inicio de sesión del autor, lista de nombres de etiquetas, estado
   * - ``github.created``, ``github.updated``
     - incidencia, pull request
     - Fechas de creación y de actualización. En los archivos no tienen valor
   * - ``github.path``
     - archivo
     - Ruta dentro del repositorio
   * - ``github.roles``
     - todos
     - Roles de búsqueda (consulte «Permisos»). Solo se establecen si el script los referencia

Permisos
========

Relación entre el campo «Permisos» y el script
----------------------------------------------

- Si el script no tiene una línea ``role=``, los roles de un documento son únicamente el valor del campo «Permisos» de la configuración del almacén de datos. No se obtienen los colaboradores, ``user_name`` no es necesario, y ``default_permissions`` y ``public_permissions`` no tienen efecto. El contenido de los repositorios privados también puede ser buscado por los usuarios indicados en el campo «Permisos».
- Si se indica ``role=github.roles``, los roles de un documento se sustituyen por el valor de ``github.roles``. Como el conector incluye el valor del campo «Permisos» en ``github.roles``, el valor del campo «Permisos» sigue aplicándose.
- Un documento sin ningún rol no aparece en las búsquedas.

``github.roles`` incluye lo siguiente:

- Los colaboradores que pueden leer el repositorio (incluido el acceso a través de equipos, del permiso base de la organización y como propietario)
- El valor de ``default_permissions``
- El valor del campo «Permisos» de la configuración del almacén de datos
- En los repositorios públicos, el valor de ``public_permissions``

No hay roles de equipos ni de grupos.

.. warning::

   Si utiliza ``github.roles``, elimine ``{role}guest`` del campo «Permisos». La pantalla de creación rellena de antemano este campo con ``{role}guest`` (el rol que se asigna a los buscadores anónimos, sin sesión iniciada). Si se deja, se añade a ``github.roles`` y el contenido privado también puede buscarse sin iniciar sesión. Si hay un rol de invitado en el campo «Permisos» o en ``default_permissions``, el conector escribe una advertencia en el registro en cada rastreo.

Correspondencia de los nombres de usuario
-----------------------------------------

``user_name`` indica qué nombre del usuario de GitHub coincide con el nombre de usuario de |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nombre utilizado
     - Observaciones
   * - ``saml``
     - NameID de la identidad SAML dentro de la organización
     - La organización debe utilizar el inicio de sesión único SAML
   * - ``verified_email``
     - Dirección de correo de un dominio verificado por la organización
     - Solo se aplica a los miembros de la organización. Los colaboradores externos no reciben ningún rol
   * - ``login``
     - Nombre de inicio de sesión de GitHub
     - Utilícelo únicamente en entornos en los que los nombres de inicio de sesión se emiten desde un directorio (Enterprise Managed Users, GitHub Enterprise Server). En los demás casos, cada persona puede elegir su nombre de inicio de sesión, por lo que puede coincidir con el nombre de otra persona en |Fess|

``saml`` y ``verified_email`` se aplican a los repositorios que pertenecen a una organización.

Los nombres se usan tal como los devuelve GitHub. Como |Fess| compara los roles distinguiendo mayúsculas de minúsculas, el nombre debe coincidir con el nombre de usuario de |Fess|, incluidas las mayúsculas y minúsculas. Los colaboradores sin nombre y los colaboradores cuyo nombre no puede convertirse en un rol (como el nombre del usuario invitado) se excluyen y se anotan en el registro.

Repositorios públicos
---------------------

Los permisos que quiera conceder solo a los repositorios públicos indíquelos en ``public_permissions``, no en ``default_permissions``. Los repositorios ``internal`` se tratan igual que los privados.

``{role}guest`` se aplica solo a las búsquedas anónimas; los usuarios de |Fess| que han iniciado sesión no tienen el rol de invitado. Para mostrar también los repositorios públicos a los usuarios que han iniciado sesión, añada a ``public_permissions`` un permiso que tengan todos (por ejemplo: ``{role}guest,{group}staff``).

Contenido Eliminado y Acceso Revocado
=====================================

Si el script utiliza ``github.roles``, se aplica ``keep_expires_docs=false``, salvo que se indique otra cosa en la configuración del almacén de datos. Cuando el rastreo se completa correctamente, se eliminan los documentos que no se leyeron en ese rastreo. También se eliminan los documentos antiguos que tienen roles de usuarios a los que se ha revocado el acceso.

Si no se utiliza ``github.roles``, se aplica el comportamiento predeterminado de |Fess|: el contenido eliminado en GitHub sigue siendo buscable hasta que vence el periodo de validez del documento («Eliminar documentos anteriores» de la configuración general, 3 días de forma predeterminada).

.. warning::

   Mientras el rastreo falla, los documentos antiguos no se eliminan y siguen siendo buscables hasta que vence su periodo de validez. Lo mismo ocurre con los documentos con un acceso revocado. Vigile "Información del sistema" -> "URL de fallo".

Manejo de Errores
=================

- Si falla la obtención de la lista de repositorios, la obtención de los permisos, la obtención de archivos, etc., se interrumpe el procesamiento de ese repositorio y se pasa al siguiente repositorio. Si no se pudo indexar un documento, se pasa al documento siguiente.
- Si hay aunque sea un solo fallo, el rastreo se considera fallido al final y no se eliminan los documentos de rastreos anteriores. El estado del propio trabajo de rastreo sigue siendo ``ok``, así que revise "Información del sistema" -> "URL de fallo" y el registro del rastreador.
- Si se alcanza el límite de tasa de GitHub, se espera hasta que se levante el límite. Si el tiempo total de espera supera ``max_rate_limit_wait``, se produce un fallo.
- Cada archivo requiere una solicitud. Si en un entorno grande el rastreo falla por el límite de tasa, aumente ``max_rate_limit_wait`` o acote el alcance con ``repositories``, ``content`` y ``file_suffixes``.
- Los repositorios con las incidencias desactivadas y los repositorios vacíos no provocan un fallo.

Limitaciones
============

- No hay rastreo incremental. Los comentarios de un repositorio se mantienen en memoria mientras se rastrea ese repositorio.
- No se indexan las Discussions, las Wiki, los archivos adjuntos, el historial de los archivos ni las ramas distintas de la predeterminada.
- No se indexan los comentarios de resumen escritos en el cuerpo de una revisión de pull request (los comentarios de revisión sobre líneas sí se indexan).
- No se indexan los enlaces simbólicos, los submódulos ni los archivos que no son de texto (los que contienen caracteres NUL). Los archivos se leen como UTF-8.

Solución de Problemas
=====================

El rastreo falla al iniciarse
-----------------------------

1. Compruebe que se ha especificado ``token``, o bien los tres parámetros ``app_id``, ``private_key`` e ``installation_id``
2. Compruebe que ``private_key`` es un PEM sin cifrar y que los saltos de línea están como ``\n``
3. Si se ha indicado ``role=github.roles``, compruebe que se ha especificado ``user_name``

Un repositorio falla
--------------------

1. Compruebe que las credenciales pueden acceder al repositorio y tienen los permisos necesarios
2. Compruebe que no se ha cambiado el nombre del repositorio. El conector no sigue las redirecciones HTTP, así que indique el nombre actual
3. Con ``user_name=saml``, compruebe que la configuración SAML de la organización puede consultarse con las credenciales

No aparece en los resultados de búsqueda
----------------------------------------

1. Si el script tiene ``role=github.roles``, compruebe que el nombre de usuario de |Fess| coincide con el nombre indicado por ``user_name`` (incluidas las mayúsculas y minúsculas)
2. Revise en el registro si se ha excluido a algún colaborador por no tener nombre
3. Si no hay una línea ``role=``, compruebe que el campo «Permisos» no está vacío

Información de Referencia
=========================

- :doc:`ds-overview` - Visión general de conectores de almacén de datos
- :doc:`ds-git` - Conector Git
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- :doc:`../../admin/failureurl-guide` - URL de fallo
- :doc:`../../admin/plugin-guide` - Guía de gestión de plugins
- `fess-ds-github <https://github.com/codelibs/fess-ds-github>`__
