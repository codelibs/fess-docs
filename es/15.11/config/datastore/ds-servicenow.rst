==================================
Conector de ServiceNow
==================================

Visión General
==============

El conector de ServiceNow proporciona funcionalidad para obtener los artículos publicados de las bases de conocimiento de ServiceNow y registrarlos en el índice de |Fess|. Lee la Table API con un token OAuth de credenciales de cliente. Cada documento puede restringirse a los usuarios que pueden leerlo según los criterios de usuario (user criteria) de ServiceNow (consulte «Permisos» más adelante).

Esta funcionalidad requiere el plugin ``fess-ds-servicenow``.

.. note::

   Este plugin es nuevo y tiene carácter experimental (Experimental). Los parámetros y el comportamiento pueden cambiar en el futuro. Envíe los informes de problemas y las solicitudes de funciones a `GitHub Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__ del repositorio.

.. warning::

   No use este conector cuando controles de acceso personalizados (ACL), reglas de negocio, restricciones de IP o SSO, o campos personalizados de los criterios de usuario restrinjan el conocimiento más de lo que lo hacen los criterios de usuario. No se pueden ver a través de la API, por lo que los documentos podrían ser encontrados por personas que no pueden leer los artículos en ServiceNow. Lo mismo ocurre con una instancia con separación de dominios, salvo que el usuario de integración vea todos los dominios.

Contenido Soportado
===================

Se crea un documento por cada artículo publicado y activo, de una base de conocimiento activa, cuya fecha «Valid to» sea hoy (UTC) o posterior. Un artículo sin esa fecha no se indexa, porque ServiceNow lo oculta en la búsqueda.

Los adjuntos, los comentarios, los campos de las plantillas de artículo y los bloques de conocimiento no se indexan.

Cada rastreo es un rastreo completo.

Requisitos Previos
==================

1. Se requiere |Fess| 15.11 o posterior
2. Se requiere la instalación del plugin
3. Se requieren un cliente OAuth y un usuario de integración en ServiceNow

Instalación del Plugin
----------------------

Instálelo desde «Sistema» -> «Plugins» en la pantalla de administración, o ejecute ``bin/fess-setup install plugin fess-ds-servicenow`` y reinicie |Fess|. Consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración en ServiceNow
---------------------------

1. Establezca la propiedad del sistema ``glide.oauth.inbound.client.credential.grant_type.enabled`` en ``true``.
2. Cree un punto de conexión OAuth API para clientes externos (Application Registry) y asigne como su «OAuth Application User» el usuario de integración descrito más abajo. Anote su ID de cliente y su secreto de cliente.
3. Si usa REST API Auth Scopes, asigne al cliente un ámbito que abarque la Table API.

Usuario de integración
~~~~~~~~~~~~~~~~~~~~~~

Use un usuario propio, con un rol personalizado que conceda acceso de **lectura**, y nada más, a estas tablas y a sus campos.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Tabla
     - Cuándo se necesita
   * - ``kb_knowledge_base``, ``kb_knowledge``
     - Siempre
   * - ``kb_uc_can_read_mtom``, ``kb_uc_cannot_read_mtom``, ``kb_uc_cannot_contribute_mtom``, ``user_criteria``
     - Para ``servicenow.roles``
   * - ``sys_user``, ``sys_user_group``, ``sys_user_grmember``, ``sys_user_role``, ``sys_user_has_role``
     - Para ``servicenow.roles``
   * - ``sys_properties`` (``glide.knowman.block_access_with_no_user_criteria``)
     - Para ``servicenow.roles``. Si no se puede leer, una base de conocimiento sin criterio «Can Read» se trata como cerrada
   * - ``m2m_kb_knowledge_to_block``
     - Para ``servicenow.roles``, cuando los bloques de conocimiento están activos

El usuario de integración también debe poder leer todos los artículos publicados de las bases de conocimiento rastreadas, por ejemplo como miembro de su «Can Read». (``knowledge_admin`` también lo permite, pero concede acceso de escritura.)

.. warning::

   El usuario de integración debe ver todas las filas de estas tablas. El rastreo falla cuando detecta que falta un registro o un campo, pero las filas que ServiceNow filtra antes de la consulta (reglas de negocio before query, separación de dominios, filtrado de datos) no se pueden detectar, y una fila «Cannot Read» o una pertenencia a grupo oculta ampliaría el acceso.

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
     - Company ServiceNow
   * - Nombre del manejador
     - ServiceNowDataStore
   * - Permisos
     - (déjelo vacío si usa ``role=servicenow.roles``; consulte «Permisos»)
   * - Habilitado
     - Activado

Configuración de Parámetros
---------------------------

::

    url=https://instance.example.com
    client_id=your_client_id
    client_secret=****************
    user_name=email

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
     - URL de la instancia (``http`` o ``https``). También es la base de las URL de los documentos
   * - ``client_id``
     - Sí
     - ID de cliente del cliente OAuth
   * - ``client_secret``
     - Sí
     - Secreto de cliente. Se cifra al guardarse y no se pasa al script
   * - ``knowledge_bases``
     - No
     - Lista separada por comas de valores ``sys_id`` de bases de conocimiento. Si está vacía, se rastrean todas las bases activas
   * - ``user_name``
     - Condicional
     - El campo de ServiceNow que corresponde al nombre de usuario de |Fess|: ``user_name`` o ``email``. Requerido si el script usa ``servicenow.roles``
   * - ``default_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``servicenow.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``public_permissions``
     - No
     - Lista separada por comas de permisos para los artículos abiertos a todos en ServiceNow, por ejemplo ``{role}guest``
   * - ``max_retry_count``
     - No
     - Número de reintentos ante HTTP 429, 5xx y fallos de conexión (predeterminado: ``3``)
   * - ``connection_timeout``
     - No
     - Tiempo de espera de conexión (milisegundos; predeterminado: ``10000``)
   * - ``read_timeout``
     - No
     - Tiempo de espera de lectura (milisegundos; predeterminado: ``30000``)

.. note::

   El rastreo falla si ``url``, ``client_id``, ``client_secret``, ``knowledge_bases``, ``user_name``, un valor numérico o una especificación de permisos no son válidos.

Configuración de Script
-----------------------

::

    url=servicenow.url
    title=servicenow.title
    content=servicenow.content
    digest=servicenow.content
    last_modified=servicenow.updated
    role=servicenow.roles

Campos Disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Campo
     - Descripción
   * - ``servicenow.url``
     - URL del artículo en ServiceNow (``kb_view.do``)
   * - ``servicenow.title``
     - Descripción breve
   * - ``servicenow.content``
     - Texto del cuerpo HTML, o el texto wiki tal como está escrito
   * - ``servicenow.number``
     - Número de artículo
   * - ``servicenow.knowledge_base``
     - Título de la base de conocimiento
   * - ``servicenow.language``
     - Idioma del artículo
   * - ``servicenow.created``, ``servicenow.updated``, ``servicenow.valid_to``
     - Fechas
   * - ``servicenow.roles``
     - Los roles de búsqueda (consulte «Permisos»). Solo se establece cuando el script hace referencia a él

Permisos
========

Relación entre el campo «Permisos» y el script
----------------------------------------------

El conector ofrece como ``servicenow.roles`` quién puede ver un documento, y el script decide si lo utiliza.

- Si se especifica ``role=servicenow.roles``, los roles de un documento se sustituyen por el valor de ``servicenow.roles``. El conector incluye el valor del campo «Permisos» en ``servicenow.roles``, por lo que ese valor sigue aplicándose.
- Si ningún valor del script hace referencia a ``servicenow.roles``, un documento tiene solo el valor del campo «Permisos». No se leen los criterios de usuario y se indexan todos los artículos publicados, incluidos los que ServiceNow restringe.

``servicenow.roles`` incluye lo siguiente:

- Los usuarios que pueden leer el artículo (véase más abajo)
- El valor de ``default_permissions``
- El valor del campo «Permisos» de la configuración del almacén de datos
- El valor de ``public_permissions``, solo para un artículo abierto a todos

No hay roles de grupos: los grupos y los roles de ServiceNow se expanden a sus usuarios. Un artículo para el que no hay ningún lector, ni ``default_permissions`` ni ``public_permissions``, no se indexa, aunque el campo «Permisos» tenga un valor.

.. warning::

   Si usa ``servicenow.roles``, elimine ``{role}guest`` del campo «Permisos». La pantalla «Crear nuevo» rellena este campo con ``{role}guest`` (el rol que se da a quienes buscan de forma anónima, sin iniciar sesión). Si se deja, se añade a ``servicenow.roles``, y todos pueden buscar los artículos restringidos. Si el campo «Permisos» o ``default_permissions`` contienen el rol de invitado, el conector escribe una advertencia en el registro en cada rastreo.

Quién Puede Leer
----------------

Los lectores son los usuarios activos y no bloqueados que están en los criterios «Can Read» de la base de conocimiento y del artículo (de cada uno cuando existan), y en ninguno de los criterios «Cannot Read» de ambos ni en los criterios «Cannot Contribute» de la base de conocimiento.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Lista de criterios
     - Condiciones evaluadas
   * - Can Read
     - Usuarios; grupos (miembros directos de grupos activos); roles (excepto los de privilegio elevado). Un criterio inactivo no concede nada
   * - Cannot Read, Cannot Contribute
     - Usuarios; grupos con sus grupos hijos. Los criterios y grupos inactivos también cuentan

Una base de conocimiento sin criterio «Can Read» está abierta a todos solo cuando ``glide.knowman.block_access_with_no_user_criteria`` es ``false``. Sus artículos sin criterios «Can Read» están abiertos a todos y reciben ``public_permissions``. Al establecer ``public_permissions``, usted declara que todos los que nombra pueden leerlos. Sin él, solo se encuentran mediante ``default_permissions`` o no se indexan.

``{role}guest`` se aplica solo a las búsquedas anónimas; un usuario de |Fess| que ha iniciado sesión no tiene el rol de invitado. Para mostrar los artículos abiertos también a los usuarios que han iniciado sesión, añada un permiso que todos tengan (por ejemplo, ``{role}guest,{group}staff``).

Lo que se Omite
---------------

Lo que no se puede evaluar fuera de ServiceNow se omite con una advertencia en el registro del rastreador, y el rastreo tiene éxito. Una base de conocimiento o un artículo se omite cuando:

- Un criterio tiene una condición sobre empresa, ubicación o departamento, está programado con script o es avanzado, no tiene ninguna condición, o tiene «Match All» con condiciones de varios tipos
- Un criterio «Can Read» tiene «Match All» con varios valores en una misma condición (en un criterio «Cannot Read» o «Cannot Contribute», cada uno de los valores deniega)
- Un criterio «Cannot Read» o «Cannot Contribute» tiene una condición sobre roles
- Pertenece a un dominio distinto de global

Un artículo también se omite cuando:

- Su campo «Roles» está rellenado
- Tiene, o ha tenido, bloques de conocimiento
- Está abierto a todos pero un criterio deniega a algunos usuarios

No se añaden los colaboradores, propietarios, gestores, administradores de conocimiento ni grupos propietarios de una base de conocimiento, ni los administradores. Use ``default_permissions`` para ellos.

Correspondencia de los nombres de usuario
-----------------------------------------

``user_name`` indica qué campo del usuario de ServiceNow coincide con el nombre de usuario de |Fess|. Elija un campo cuyo valor sea igual al nombre de inicio de sesión en |Fess| y que los usuarios no puedan editar por sí mismos.

Los nombres conservan mayúsculas y minúsculas. Un nombre que tienen varias cuentas, sin distinguir mayúsculas de minúsculas, recibe un rol solo cuando todas esas cuentas son lectoras. El nombre ``guest`` y los nombres con barra invertida nunca reciben un rol.

.. note::

   Después del primer rastreo, busque como un usuario al que se le deniega un artículo y como uno que puede leerlo, y compare los resultados con ServiceNow.

Contenido Eliminado y Acceso Revocado
=====================================

Cuando un script usa ``servicenow.roles``, se aplica ``keep_expires_docs=false`` salvo que se especifique en la configuración del almacén de datos. Cuando un rastreo tiene éxito, se eliminan los documentos que el rastreo no leyó. También se eliminan los documentos antiguos que llevan el rol de un usuario cuyo acceso se ha revocado. Un cambio de pertenencia surte efecto en el siguiente rastreo con éxito.

Cuando no se usa ``servicenow.roles``, se aplica el comportamiento predeterminado de |Fess|, y el contenido retirado de ServiceNow sigue pudiendo buscarse hasta que el documento caduque (ajuste «Eliminar documentos anteriores» de la página General, tres días de forma predeterminada).

.. warning::

   Mientras los rastreos fallan, los documentos antiguos y sus roles no se eliminan y siguen pudiendo buscarse hasta que caducan. Vigile «Información del sistema» -> «URL con fallos».

Manejo de Errores
=================

- Cuando el conector detecta que no puede leer una base de conocimiento, una lista, una página, un campo o un registro referenciado (como el usuario de una pertenencia a grupo), o que no puede indexar un documento, el rastreo se considera fallido y no se eliminan los documentos de rastreos anteriores. El estado de la tarea del rastreador sigue siendo ``ok``, así que revise «Información del sistema» -> «URL con fallos» y el registro del rastreador.
- Los errores HTTP 429 y 5xx y los fallos de conexión se reintentan hasta ``max_retry_count`` veces. Si hay una cabecera ``Retry-After``, el conector espera ese tiempo (600 segundos como máximo).

Limitaciones
============

- No hay rastreo incremental.
- Un público numeroso implica una larga lista de roles en cada uno de sus documentos.
- Los registros añadidos o eliminados mientras se lee una tabla pueden hacer que ese rastreo falle.

Solución de Problemas
=====================

El rastreo falla
----------------

1. Compruebe ``client_id`` y ``client_secret``, y que la concesión de credenciales de cliente está activada
2. Compruebe que el usuario de integración puede leer las tablas y campos anteriores y todos los artículos publicados
3. Compruebe que ``knowledge_bases`` indica los valores ``sys_id`` de bases de conocimiento activas
4. Compruebe que ``url`` es la URL definitiva, que no redirige. El conector no sigue las redirecciones HTTP

No aparece en los resultados de búsqueda
----------------------------------------

1. Revise en el registro del rastreador las bases de conocimiento y artículos omitidos
2. Compruebe que el artículo está publicado y activo y que su fecha «Valid to» es hoy o posterior
3. Si el script tiene ``role=servicenow.roles``, compruebe que el nombre de usuario de |Fess| coincide (incluyendo mayúsculas y minúsculas) con el valor del campo indicado por ``user_name``. Los artículos abiertos a todos necesitan ``public_permissions``
4. Si no hay ninguna línea ``role=``, compruebe que el campo «Permisos» no esté vacío

Información de Referencia
=========================

- :doc:`ds-overview` - Descripción general de los conectores de almacén de datos
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacenes de datos
- :doc:`../../admin/failureurl-guide` - URL con fallos
- :doc:`../../admin/plugin-guide` - Guía de gestión de plugins
- `fess-ds-servicenow <https://github.com/codelibs/fess-ds-servicenow>`__
