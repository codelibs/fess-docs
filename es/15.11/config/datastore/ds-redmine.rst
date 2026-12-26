==================================
Conector de Redmine
==================================

Visión General
==============

El conector de Redmine proporciona funcionalidad para obtener las peticiones y las páginas Wiki de los proyectos de Redmine y registrarlas en el índice de |Fess|. Se autentica con una clave de API de la REST API. Cada documento puede restringirse para que solo puedan buscarlo los miembros que pueden verlo en su proyecto (consulte «Permisos» más adelante).

Esta funcionalidad requiere el plugin ``fess-ds-redmine``.

.. note::

   Este plugin es nuevo y tiene carácter experimental (Experimental). Los parámetros y el comportamiento pueden cambiar en el futuro. Envíe los informes de problemas y las solicitudes de funciones a `GitHub Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__ del repositorio.

Contenido Soportado
===================

- Peticiones (asunto, descripción, notas). Las notas privadas no se indexan
- Páginas Wiki (el texto actual se indexa tal cual. Las macros como ``{{include}}`` no se expanden)

Se incluyen los proyectos que tienen activado el módulo de seguimiento de peticiones o el de Wiki. Los proyectos cerrados también se indexan, pero los proyectos archivados no.

Cada rastreo es un rastreo completo.

Requisitos Previos
==================

1. Se requiere |Fess| 15.11 o posterior
2. Se requiere la instalación del plugin
3. Es necesario activar la REST API de Redmine y disponer de la clave de API de un administrador

Instalación del Plugin
----------------------

Instale desde "Sistema" -> "Plugin" en la pantalla de administración, o ejecute ``bin/fess-setup install plugin fess-ds-redmine`` y reinicie |Fess|. Consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración en Redmine
------------------------

1. En «Administración» -> «Configuración» -> «API», active la REST API.
2. Obtenga la clave de API en la página de la cuenta de un administrador.

.. warning::

   La clave de API de un administrador tiene todos los permisos del administrador, incluida la escritura. Este plugin solo realiza lecturas.

``api_key`` se cifra al guardarse y no se pasa al script.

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
     - Company Redmine
   * - Nombre del manejador
     - RedmineDataStore
   * - Permisos
     - (déjelo vacío si utiliza ``role=redmine.roles``; consulte «Permisos»)
   * - Habilitado
     - Activado

Configuración de Parámetros
---------------------------

::

    url=https://redmine.example.com
    api_key=****************************************
    user_name=login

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
     - URL de Redmine (``http`` o ``https``). Si funciona en una subruta, incluya también la subruta. Es además la base de las URL de los documentos
   * - ``api_key``
     - Sí
     - Clave de API de un administrador
   * - ``projects``
     - No
     - Lista separada por comas de identificadores de proyectos. Si está vacía, se rastrean todos los proyectos no archivados. Los subproyectos no se incluyen automáticamente, por lo que deben indicarse uno a uno
   * - ``content``
     - No
     - Lista separada por comas de ``issues`` y ``wiki`` (predeterminado: ``issues,wiki``)
   * - ``user_name``
     - Condicional
     - Tipo de nombre que corresponde al nombre de usuario de |Fess|. ``login`` o ``mail``. Obligatorio si el script utiliza ``redmine.roles``
   * - ``default_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``redmine.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``redmine.roles`` de los proyectos públicos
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

   Si ``url``, ``api_key``, ``content``, ``projects``, ``user_name``, los valores numéricos o los permisos no son válidos, el rastreo falla.

Configuración de Script
-----------------------

::

    url=redmine.url
    title=redmine.title
    content=redmine.content
    digest=redmine.content
    last_modified=redmine.updated
    role=redmine.roles

Campos Disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Campo
     - Tipos
     - Descripción
   * - ``redmine.type``
     - todos
     - ``issue`` o ``wiki``
   * - ``redmine.project``
     - todos
     - Identificador del proyecto
   * - ``redmine.url``
     - todos
     - URL de la página en Redmine
   * - ``redmine.title``
     - todos
     - Asunto de la petición o título de la página Wiki
   * - ``redmine.content``
     - todos
     - En las peticiones, la descripción y las notas; en las páginas Wiki, el texto de la Wiki
   * - ``redmine.author``
     - todos
     - Nombre del autor
   * - ``redmine.created``, ``redmine.updated``
     - todos
     - Fechas de creación y de actualización
   * - ``redmine.number``, ``redmine.tracker``, ``redmine.state``
     - petición
     - Número de la petición, nombre del tipo de petición (tracker), nombre del estado
   * - ``redmine.roles``
     - todos
     - Roles de búsqueda (consulte «Permisos»). Solo se establecen si el script los referencia

Permisos
========

Relación entre el campo «Permisos» y el script
----------------------------------------------

- Si el script no tiene una línea ``role=``, los roles de un documento son únicamente el valor del campo «Permisos» de la configuración del almacén de datos. No se obtienen los miembros, ``user_name`` no es necesario, y ``default_permissions`` y ``public_permissions`` no tienen efecto. Las peticiones privadas también pueden ser buscadas por los usuarios indicados en el campo «Permisos».
- Si se indica ``role=redmine.roles``, los roles de un documento se sustituyen por el valor de ``redmine.roles``. Como el conector incluye el valor del campo «Permisos» en ``redmine.roles``, el valor del campo «Permisos» sigue aplicándose.
- Un documento sin ningún rol no aparece en las búsquedas.

``redmine.roles`` incluye lo siguiente:

- Los usuarios que, de entre los miembros del proyecto del documento, tienen permitido verlo por su rol
- El valor de ``default_permissions``
- El valor del campo «Permisos» de la configuración del almacén de datos
- En los proyectos públicos, el valor de ``public_permissions`` (véase más adelante)

No hay roles de grupos.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Documento
     - Miembros que reciben un rol
   * - Páginas Wiki
     - Los miembros con un rol que tiene el permiso «Ver wiki»
   * - Peticiones
     - Los miembros con un rol que tiene el permiso «Ver peticiones» y que cumplen alguna de las condiciones siguientes: la visibilidad de peticiones del rol es «Todas las peticiones»; la visibilidad es «Todas las peticiones no privadas» y la petición no es privada; el propio miembro es el autor de la petición o la tiene asignada; la petición está asignada a un grupo al que pertenece el miembro

Los usuarios bloqueados no reciben ningún rol.

.. warning::

   Si utiliza ``redmine.roles``, elimine ``{role}guest`` del campo «Permisos». La pantalla de creación rellena de antemano este campo con ``{role}guest`` (el rol que se asigna a los buscadores anónimos, sin sesión iniciada). Si se deja, se añade a ``redmine.roles`` y el contenido privado, incluidas las peticiones privadas, también puede buscarse sin iniciar sesión. Si hay un rol de invitado en el campo «Permisos» o en ``default_permissions``, el conector escribe una advertencia en el registro en cada rastreo.

Correspondencia de los nombres de usuario
-----------------------------------------

``user_name`` indica qué nombre del usuario de Redmine coincide con el nombre de usuario de |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nombre utilizado
     - Observaciones
   * - ``mail``
     - Dirección de correo de la cuenta
     - Se utiliza en los entornos en los que los nombres de usuario de |Fess| son direcciones de correo
   * - ``login``
     - Identificador de inicio de sesión de Redmine
     - Utilícelo únicamente en entornos en los que las cuentas de Redmine y de |Fess| se emiten desde el mismo directorio. En un Redmine que permite que los usuarios se registren por sí mismos, cada persona puede elegir su identificador de inicio de sesión, por lo que puede coincidir con el nombre de otra persona en |Fess|

Los nombres se usan tal como los devuelve Redmine. Como |Fess| compara los roles distinguiendo mayúsculas de minúsculas, el nombre debe coincidir con el nombre de usuario de |Fess|, incluidas las mayúsculas y minúsculas. Los usuarios cuyo nombre no puede convertirse en un rol (como el nombre del usuario invitado o un nombre que contiene una barra invertida) se excluyen y se anotan en el registro.

Proyectos públicos
------------------

Si no se especifica ``public_permissions``, ``redmine.roles`` designa, también en los proyectos públicos, únicamente a las mismas personas que en los proyectos no públicos. Especificarlo significa que usted mismo ha decidido que todos los destinatarios indicados pueden ver las peticiones y la Wiki de los proyectos públicos. El conector no comprueba qué permiten los roles «No miembro» y «Anónimo» de Redmine. ``public_permissions`` no se añade a las peticiones privadas ni a los proyectos que tienen como miembro el grupo «No miembro» o «Anónimo». Los permisos que quiera conceder solo a los proyectos públicos indíquelos aquí, no en ``default_permissions``.

``{role}guest`` se aplica solo a las búsquedas anónimas; los usuarios de |Fess| que han iniciado sesión no tienen el rol de invitado. Para mostrar también los proyectos públicos a los usuarios que han iniciado sesión, añada un permiso que tengan todos (por ejemplo: ``{role}guest,{group}staff``).

Contenido Eliminado y Acceso Revocado
=====================================

Si el script utiliza ``redmine.roles``, se aplica ``keep_expires_docs=false``, salvo que se indique otra cosa en la configuración del almacén de datos. Cuando el rastreo se completa correctamente, se eliminan los documentos que no se leyeron en ese rastreo. También se eliminan los documentos antiguos que tienen roles de usuarios a los que se ha revocado el acceso.

Si no se utiliza ``redmine.roles``, se aplica el comportamiento predeterminado de |Fess|: el contenido eliminado en Redmine sigue siendo buscable hasta que vence el periodo de validez del documento («Eliminar documentos anteriores» de la configuración general, 3 días de forma predeterminada).

.. warning::

   Mientras el rastreo falla, los documentos antiguos no se eliminan y siguen siendo buscables hasta que vence su periodo de validez. Lo mismo ocurre con los documentos con un acceso revocado. Vigile "Información del sistema" -> "URL de fallo".

Manejo de Errores
=================

- Si falla la lectura de un proyecto, una lista, los miembros, una petición o una página Wiki, se interrumpe el procesamiento de ese proyecto y se pasa al siguiente proyecto. Si no se pudo indexar un documento, se pasa al documento siguiente.
- Si hay aunque sea un solo fallo, el rastreo se considera fallido al final y no se eliminan los documentos de rastreos anteriores. El estado del propio trabajo de rastreo sigue siendo ``ok``, así que revise "Información del sistema" -> "URL de fallo" y el registro del rastreador.
- HTTP 429 y 5xx y los fallos de conexión se reintentan hasta ``max_retry_count`` veces. Si está presente el encabezado ``Retry-After``, se espera ese tiempo (como máximo 600 segundos).

Limitaciones
============

- No se aplican las restricciones por tipo de petición (tracker) de los roles. Un rol que solo muestra las peticiones de algunos tipos se trata como si mostrara las peticiones de todos los tipos (porque la REST API no devuelve esta restricción). No indexe los proyectos afectados.
- En los proyectos públicos, los documentos se muestran también a los miembros con un rol que tiene un alcance de visualización más reducido que el de «No miembro», si ``public_permissions`` indica un permiso que ese miembro tiene.
- Las siguientes personas pueden ver el contenido en Redmine pero no pueden buscarlo: los administradores que no son miembros (utilice ``default_permissions``), los no miembros que pueden ver una petición como autores o asignados, y las personas que pueden ver un proyecto a través de la configuración de miembro de «No miembro» o «Anónimo».
- No se indexan los campos personalizados, los archivos adjuntos, los foros, las noticias, los documentos, los archivos ni el historial de las páginas Wiki.
- No hay rastreo incremental. Cada petición y cada página Wiki requieren una solicitud.
- Si se elimina una petición mientras se lee la lista, puede omitirse otra petición hasta el siguiente rastreo. Si se elimina antes de leerla, ese rastreo falla.

Solución de Problemas
=====================

El rastreo falla
----------------

1. Compruebe que la REST API de Redmine está activada y que ``api_key`` es la de un administrador
2. Compruebe que ``url`` es la URL definitiva, que no redirige. El conector no sigue las redirecciones HTTP
3. Compruebe que en ``projects`` se indican identificadores y no nombres de proyectos, y que no se indican proyectos archivados

No aparece en los resultados de búsqueda
----------------------------------------

1. Si el script tiene ``role=redmine.roles``, compruebe que el nombre de usuario de |Fess| coincide con el nombre indicado por ``user_name`` (incluidas las mayúsculas y minúsculas)
2. Compruebe que el rol del miembro del proyecto permite ver el contenido
3. Si no hay una línea ``role=``, compruebe que el campo «Permisos» no está vacío

Información de Referencia
=========================

- :doc:`ds-overview` - Visión general de conectores de almacén de datos
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- :doc:`../../admin/failureurl-guide` - URL de fallo
- :doc:`../../admin/plugin-guide` - Guía de gestión de plugins
- `fess-ds-redmine <https://github.com/codelibs/fess-ds-redmine>`__
