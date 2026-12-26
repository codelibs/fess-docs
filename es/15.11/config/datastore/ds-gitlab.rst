==================================
Conector de GitLab
==================================

Visión General
==============

El conector de GitLab proporciona funcionalidad para obtener las incidencias, los merge requests, los archivos de texto y las páginas Wiki de los proyectos de un GitLab autogestionado (Self-Managed) y registrarlos en el índice de |Fess|. Se autentica con un token de acceso. Cada documento puede restringirse para que solo puedan buscarlo los miembros que pueden verlo en su proyecto (consulte «Permisos» más adelante).

Esta funcionalidad requiere el plugin ``fess-ds-gitlab``.

.. note::

   Este plugin es nuevo y tiene carácter experimental (Experimental). Los parámetros y el comportamiento pueden cambiar en el futuro. Envíe los informes de problemas y las solicitudes de funciones a `GitHub Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__ del repositorio.

Contenido Soportado
===================

- Incidencias, incidentes y tareas (incluidas la descripción y los comentarios)
- Merge requests (incluidas la descripción y los comentarios)
- Archivos de texto de la rama predeterminada (las extensiones se indican con ``file_suffixes``)
- Páginas Wiki de los proyectos

No se leen las funciones que están desactivadas en el proyecto. Los proyectos archivados también se indexan. No se indexan las incidencias confidenciales, las notas internas, las notas del sistema (como «se cambió el título») ni el contenido escrito por usuarios bloqueados permanentemente (banned).

Cada rastreo es un rastreo completo.

Requisitos Previos
==================

1. Se requiere |Fess| 15.11 o posterior
2. Se requiere la instalación del plugin
3. Se requiere un token de acceso de GitLab

Instalación del Plugin
----------------------

Instale desde "Sistema" -> "Plugin" en la pantalla de administración, o ejecute ``bin/fess-setup install plugin fess-ds-gitlab`` y reinicie |Fess|. Consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración en GitLab
-----------------------

Cree un token de acceso con el ámbito ``read_api``. Las direcciones de correo de los usuarios solo se devuelven a los tokens de administrador, por lo que para usar ``user_name=email`` se necesita un token de administrador. Si usa un token de administrador en un entorno con Admin Mode activado, también se necesita el ámbito ``admin_mode``.

.. warning::

   El token puede leer todo el contenido al que tiene acceso su propietario.

Si no se utiliza ``user_name=email``, también funciona con otra cuenta que sea al menos Reporter en todos los proyectos que se van a rastrear. En ese caso, indique los proyectos de destino en ``projects``. Si el token no puede leer las incidencias de un proyecto, el rastreo falla.

``token`` se cifra al guardarse y no se pasa al script.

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
     - Company GitLab
   * - Nombre del manejador
     - GitLabDataStore
   * - Permisos
     - (déjelo vacío si utiliza ``role=gitlab.roles``; consulte «Permisos»)
   * - Habilitado
     - Activado

Configuración de Parámetros
---------------------------

::

    url=https://gitlab.example.com
    token=glpat-********************
    user_name=username

Lista de Parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``url``
     - Sí
     - URL de GitLab (``http`` o ``https``). Si funciona en una subruta, incluya también la subruta
   * - ``token``
     - Sí
     - Token de acceso
   * - ``projects``
     - No
     - Lista separada por comas de rutas completas de proyectos, como ``group/subgroup/project``. Si está vacía, se rastrean todos los proyectos que pueden listarse con el token. Con un token que no sea de administrador, esto incluye también los proyectos públicos e internos de los que la cuenta no es miembro
   * - ``content``
     - No
     - Lista separada por comas de ``issues``, ``merge_requests``, ``files`` y ``wiki`` (predeterminado: todos)
   * - ``file_suffixes``
     - No
     - Lista separada por comas de las extensiones de los archivos que se indexan (no distingue mayúsculas de minúsculas. Predeterminado: ``.md,.markdown,.txt,.rst,.adoc``)
   * - ``max_file_size``
     - No
     - Los archivos que superen este número de bytes se omiten (predeterminado: ``10485760``)
   * - ``user_name``
     - Condicional
     - Tipo de nombre que corresponde al nombre de usuario de |Fess|. ``username`` o ``email``. Obligatorio si el script utiliza ``gitlab.roles``
   * - ``default_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``gitlab.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``gitlab.roles`` del contenido de los proyectos públicos que cualquiera puede ver
   * - ``internal_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``gitlab.roles`` del contenido de los proyectos internos (internal) que todos los usuarios con sesión iniciada pueden ver. No se pueden indicar roles de invitado
   * - ``max_retry_count``
     - No
     - Número de reintentos ante HTTP 429, 5xx y fallos de conexión (predeterminado: ``3``)
   * - ``connection_timeout``
     - No
     - Tiempo de espera de conexión (milisegundos, predeterminado: ``10000``)
   * - ``read_timeout``
     - No
     - Tiempo de espera de lectura (milisegundos, predeterminado: ``30000``)

.. note::

   Si ``url``, ``token``, ``content``, ``projects``, ``user_name``, los valores numéricos o los permisos no son válidos, el rastreo falla.

Configuración de Script
-----------------------

::

    url=gitlab.url
    title=gitlab.title
    content=gitlab.content
    digest=gitlab.content
    last_modified=gitlab.updated
    role=gitlab.roles

Campos Disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Campo
     - Tipos
     - Descripción
   * - ``gitlab.type``
     - todos
     - ``issue``, ``merge_request``, ``file`` o ``wiki``
   * - ``gitlab.project``
     - todos
     - Ruta completa del proyecto
   * - ``gitlab.url``
     - todos
     - URL de la página en GitLab
   * - ``gitlab.title``
     - todos
     - En las incidencias, los merge requests y las páginas Wiki, el título; en los archivos, la ruta
   * - ``gitlab.content``
     - todos
     - La descripción y los comentarios, el contenido del archivo o el texto de la Wiki
   * - ``gitlab.path``
     - archivo
     - Ruta dentro del repositorio
   * - ``gitlab.number``, ``gitlab.author``, ``gitlab.labels``, ``gitlab.state``
     - incidencia, merge request
     - Número dentro del proyecto, nombre de usuario del autor, lista de nombres de etiquetas, estado
   * - ``gitlab.created``, ``gitlab.updated``
     - incidencia, merge request
     - Fechas de creación y de actualización. En los archivos y las páginas Wiki no tienen valor
   * - ``gitlab.roles``
     - todos
     - Roles de búsqueda (consulte «Permisos»). Solo se establecen si el script los referencia

Permisos
========

Relación entre el campo «Permisos» y el script
----------------------------------------------

- Si el script no tiene una línea ``role=``, los roles de un documento son únicamente el valor del campo «Permisos» de la configuración del almacén de datos. No se obtienen los miembros, ``user_name`` no es necesario, y ``default_permissions``, ``public_permissions`` e ``internal_permissions`` no tienen efecto. El contenido de los proyectos privados también puede ser buscado por los usuarios indicados en el campo «Permisos».
- Si se indica ``role=gitlab.roles``, los roles de un documento se sustituyen por el valor de ``gitlab.roles``. Como el conector incluye el valor del campo «Permisos» en ``gitlab.roles``, el valor del campo «Permisos» sigue aplicándose.
- Un documento sin ningún rol no aparece en las búsquedas.

``gitlab.roles`` incluye lo siguiente:

- Los usuarios que, de entre los miembros del proyecto del documento (directos, a través de grupos o a través de grupos invitados), cumplen las condiciones de la tabla siguiente
- El valor de ``default_permissions``
- El valor del campo «Permisos» de la configuración del almacén de datos
- En los proyectos públicos o internos, el valor de ``public_permissions`` o de ``internal_permissions``

No hay roles de grupos.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Documento
     - Miembros que reciben un rol
   * - Incidencias, páginas Wiki
     - Guest o superior
   * - Merge requests, archivos
     - Reporter o superior

Estas condiciones son las mismas en los proyectos privados, internos y públicos. No reciben ningún rol los usuarios bloqueados, desactivados, bloqueados permanentemente (banned) o con la cuenta bloqueada (locked), ni las pertenencias cuya fecha de expiración sea el día actual o anterior.

Si se utiliza ``gitlab.roles``, un tipo de contenido que nadie puede ver, ni entre los miembros ni entre los permisos de los parámetros (``default_permissions``, etc.), no se indexa, sea cual sea el contenido del campo «Permisos».

.. warning::

   Si utiliza ``gitlab.roles``, elimine ``{role}guest`` del campo «Permisos». La pantalla de creación rellena de antemano este campo con ``{role}guest`` (el rol que se asigna a los buscadores anónimos, sin sesión iniciada). Si se deja, se añade a ``gitlab.roles`` y el contenido privado también puede buscarse sin iniciar sesión. Si hay un rol de invitado en el campo «Permisos» o en ``default_permissions``, el conector escribe una advertencia en el registro en cada rastreo.

Correspondencia de los nombres de usuario
-----------------------------------------

``user_name`` indica qué nombre del usuario de GitLab coincide con el nombre de usuario de |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nombre utilizado
     - Observaciones
   * - ``email``
     - Dirección de correo principal de la cuenta
     - Se necesita un token de administrador. Las cuentas no confirmadas (confirm) no reciben ningún rol. Compruebe si GitLab exige obligatoriamente la confirmación de la dirección de correo
   * - ``username``
     - Nombre de usuario de GitLab
     - Utilícelo únicamente en entornos en los que las cuentas de GitLab y de |Fess| se emiten desde el mismo directorio. Si cada persona puede elegir su nombre de usuario, puede coincidir con el nombre de otra persona en |Fess|

Los nombres se usan tal como los devuelve GitLab. Como |Fess| compara los roles distinguiendo mayúsculas de minúsculas, el nombre debe coincidir con el nombre de usuario de |Fess|, incluidas las mayúsculas y minúsculas. Los usuarios cuyo nombre coincide con el del usuario invitado de |Fess| (``guest``) o contiene una barra invertida no reciben ningún rol.

Proyectos públicos y proyectos internos
---------------------------------------

Si no se especifican ``public_permissions`` ni ``internal_permissions``, ``gitlab.roles`` designa, también en los proyectos públicos e internos, únicamente a las mismas personas que en los proyectos privados. Especificarlos significa que usted mismo ha decidido que los destinatarios indicados pueden ver el proyecto.

- ``public_permissions`` se añade a los documentos de los proyectos públicos. Si se indica ``{role}guest``, aparecen en las búsquedas anónimas. Compruebe que GitLab muestra los proyectos públicos también a quienes no han iniciado sesión.
- ``internal_permissions`` se añade a los documentos de los proyectos internos. No indique permisos que tengan los usuarios externos (external user) de GitLab. Es posible que los usuarios externos no puedan ver los proyectos internos.

Ninguno de los dos se añade al contenido de las funciones configuradas como «Solo miembros del proyecto».

``{role}guest`` se aplica solo a las búsquedas anónimas; los usuarios de |Fess| que han iniciado sesión no tienen el rol de invitado. Para mostrar también los proyectos públicos a los usuarios que han iniciado sesión, añada un permiso que tengan todos (por ejemplo: ``{role}guest,{group}staff``).

Contenido Eliminado y Acceso Revocado
=====================================

Si el script utiliza ``gitlab.roles``, se aplica ``keep_expires_docs=false``, salvo que se indique otra cosa en la configuración del almacén de datos. Cuando el rastreo se completa correctamente, se eliminan los documentos que no se leyeron en ese rastreo. También se eliminan los documentos antiguos que tienen roles de usuarios a los que se ha revocado el acceso. Los cambios de miembros, visibilidad y funciones se reflejan a partir del siguiente rastreo correcto.

Si no se utiliza ``gitlab.roles``, se aplica el comportamiento predeterminado de |Fess|: el contenido eliminado en GitLab sigue siendo buscable hasta que vence el periodo de validez del documento («Eliminar documentos anteriores» de la configuración general, 3 días de forma predeterminada).

.. warning::

   Mientras el rastreo falla, los documentos antiguos no se eliminan y siguen siendo buscables hasta que vence su periodo de validez. Lo mismo ocurre con los documentos con un acceso revocado. Vigile "Información del sistema" -> "URL de fallo".

Manejo de Errores
=================

- Si falla la lectura de un proyecto, una lista, los miembros, un elemento o un archivo, se interrumpe el procesamiento de ese proyecto y se pasa al siguiente proyecto. Si no se pudo indexar un documento, se pasa al documento siguiente.
- Si hay aunque sea un solo fallo, el rastreo se considera fallido al final y no se eliminan los documentos de rastreos anteriores. El estado del propio trabajo de rastreo sigue siendo ``ok``, así que revise "Información del sistema" -> "URL de fallo" y el registro del rastreador.
- HTTP 429 y 5xx y los fallos de conexión se reintentan hasta ``max_retry_count`` veces. Si está presente el encabezado ``Retry-After``, se espera ese tiempo (como máximo 600 segundos).

Limitaciones
============

Limitaciones relativas a los permisos:

- No se aplican las restricciones que GitLab comprueba en cada solicitud. Se trata de la restricción por dirección IP, la autorización externa, la obligatoriedad del inicio de sesión único SAML de grupo, la autenticación de dos factores obligatoria y la aceptación de los términos de uso. Los miembros que no pueden acceder a GitLab por estas restricciones también pueden buscar los documentos. No indexe los proyectos afectados.
- Las siguientes personas pueden ver el contenido en GitLab pero no pueden buscarlo:

  - Los administradores y auditores que no son miembros (utilice ``default_permissions``)
  - En los merge requests y los archivos, los Planner, y los Guest de proyectos públicos o internos
  - Las personas que no son miembros de los proyectos públicos o internos (si no se indican con los parámetros de permisos anteriores)
  - Si se utiliza un token que no es de administrador, los miembros de grupos privados invitados que el propietario del token no puede ver
  - Los miembros que solo tienen acceso mediante un rol personalizado que añade permisos a un rol base inferior

Limitaciones relativas al contenido:

- No se indexan las Wiki de grupo, las epics, los snippets, los comentarios de commits, las releases, los archivos adjuntos, las pipelines, los registros de jobs, los tickets de Service Desk, los casos de prueba, las ramas distintas de la predeterminada, los enlaces simbólicos ni los submódulos. De los archivos gestionados con Git LFS se indexa el archivo puntero. Los archivos que no son de texto (los que contienen caracteres NUL) no se indexan, y los archivos se leen como UTF-8.
- No hay rastreo incremental. Cada incidencia, merge request y archivo requiere al menos una solicitud.
- Si se elimina un elemento mientras se lee un proyecto, el rastreo puede fallar o puede omitirse otro elemento hasta el siguiente rastreo.

Solución de Problemas
=====================

El rastreo falla
----------------

1. Compruebe que ``url`` es la URL definitiva, que no redirige. El conector no sigue las redirecciones HTTP
2. Compruebe que ``token`` es válido y tiene el ámbito ``read_api``
3. Con ``user_name=email``, compruebe que es un token de administrador
4. Con un token que no es de administrador, compruebe que es al menos Reporter en todos los proyectos de ``projects``

No aparece en los resultados de búsqueda
----------------------------------------

1. Si el script tiene ``role=gitlab.roles``, compruebe que el nombre de usuario de |Fess| coincide con el nombre indicado por ``user_name`` (incluidas las mayúsculas y minúsculas)
2. Revise en el registro si hay mensajes de que algo no se indexa porque nadie puede verlo, o advertencias sobre usuarios excluidos
3. Si no hay una línea ``role=``, compruebe que el campo «Permisos» no está vacío

Información de Referencia
=========================

- :doc:`ds-overview` - Visión general de conectores de almacén de datos
- :doc:`ds-git` - Conector Git
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- :doc:`../../admin/failureurl-guide` - URL de fallo
- :doc:`../../admin/plugin-guide` - Guía de gestión de plugins
- `fess-ds-gitlab <https://github.com/codelibs/fess-ds-gitlab>`__
