==================================
Conector de Atlassian
==================================

Descripción General
===================

El conector de Atlassian proporciona funcionalidad para obtener datos de productos Atlassian
(Jira, Confluence) y registrarlos en el índice de |Fess|.

Esta funcionalidad requiere el plugin ``fess-ds-atlassian``.

Productos Compatibles
=====================

- Jira (Cloud / Server / Data Center)
- Confluence (Cloud / Server / Data Center)

Requisitos Previos
==================

1. Se requiere instalación del plugin
2. Se requieren credenciales de autenticación apropiadas para productos Atlassian
3. Para la versión Cloud, se puede usar OAuth 2.0; para Server, OAuth 1.0a o autenticación básica

Instalación del Plugin
----------------------

Instale desde la pantalla de administración en "Sistema" -> "Plugin":

1. Descargue ``fess-ds-atlassian-X.X.X.jar`` del `repositorio de CodeLibs <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-atlassian/>`__ (a partir de la versión 15.8.0 ya no está en Maven Central)
2. Cargue e instale desde la pantalla de administración de plugins
3. Reinicie |Fess|

Método de Configuración
=======================

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración Básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo de Configuración
   * - Nombre
     - Company Jira/Confluence
   * - Nombre del manejador
     - JiraDataStore o ConfluenceDataStore
   * - Habilitado
     - Activado

Configuración de Parámetros
---------------------------

Ejemplo versión Cloud (OAuth 2.0):

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=your_client_id
    oauth2.client_secret=your_client_secret
    oauth2.access_token=your_access_token
    oauth2.refresh_token=your_refresh_token

Ejemplo versión Server (Autenticación Básica):

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=admin
    basic.password=your_password

Ejemplo versión Server (OAuth 1.0a):

::

    home=https://jira.yourcompany.com
    deployment=datacenter
    auth_type=oauth
    oauth.consumer_key=OauthKey
    oauth.private_key=-----BEGIN RSA PRIVATE KEY-----\nMIIE...=\n-----END RSA PRIVATE KEY-----
    oauth.secret=verification_code
    oauth.access_token=your_access_token

Lista de Parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``home``
     - Sí
     - URL de la instancia de Atlassian
   * - ``deployment``
     - No
     - ``cloud`` para Atlassian Cloud, ``datacenter`` para Data Center o Server (también se aceptan ``data_center`` y ``dc``). Si se omite, un nombre de host que termina en ``.atlassian.net`` se trata como Cloud y cualquier otro como Data Center.
   * - ``is_cloud``
     - No
     - **Obsoleto** (use ``deployment``). ``true`` para Cloud, ``false`` para Data Center / Server. Sigue funcionando y registra una advertencia en el registro; si se indican ambos, ``deployment`` tiene prioridad. Se eliminará en la versión 16.0.
   * - ``auth_type``
     - Sí
     - Tipo de autenticación: ``oauth``, ``oauth2``, ``basic``, ``pat``
   * - ``oauth.consumer_key``
     - Para OAuth 1.0a
     - Clave del consumidor (normalmente ``OauthKey``)
   * - ``oauth.private_key``
     - Para OAuth 1.0a
     - Clave privada RSA (formato PEM)
   * - ``oauth.secret``
     - Para OAuth 1.0a
     - Código de verificación
   * - ``oauth.access_token``
     - Para OAuth 1.0a
     - Token de acceso
   * - ``oauth2.client_id``
     - Para OAuth 2.0
     - ID de cliente
   * - ``oauth2.client_secret``
     - Para OAuth 2.0
     - Secreto del cliente
   * - ``oauth2.access_token``
     - Para OAuth 2.0
     - Token de acceso
   * - ``oauth2.refresh_token``
     - No
     - Token de actualización (OAuth 2.0)
   * - ``oauth2.token_url``
     - No
     - URL del token (OAuth 2.0, predeterminado: ``https://auth.atlassian.com/oauth/token``)
   * - ``oauth2.grant_type``
     - No
     - Tipo de concesión (OAuth 2.0): ``authorization_code`` (predeterminado) o ``client_credentials``. Con ``client_credentials`` solo se requieren ``oauth2.client_id`` y ``oauth2.client_secret``, y los tokens obtenidos no se vuelven a guardar en la configuración del almacén de datos.
   * - ``basic.username``
     - Para autenticación básica
     - Nombre de usuario
   * - ``basic.password``
     - Para autenticación básica
     - Contraseña
   * - ``pat.token``
     - Para autenticación PAT
     - Token de acceso personal (``auth_type=pat``, solo Data Center)
   * - ``user_name``
     - Para la sincronización de permisos
     - Cómo se identifica a un usuario de |Fess|. Cloud: ``email`` o ``account_id``. Data Center: ``username`` o ``email``. Consulte «Sincronización de permisos (Experimental)»
   * - ``default_permissions``
     - No
     - Sincronización de permisos: permisos que se añaden a todos los documentos (por ejemplo, ``{role}admin``)
   * - ``public_permissions``
     - No
     - Sincronización de permisos de Jira: permisos que se añaden a los documentos de incidencias que cualquiera, incluidos los usuarios anónimos, puede ver (por ejemplo, ``{role}guest``)
   * - ``max_permissions``
     - No
     - Sincronización de permisos en Cloud: máximo de usuarios y grupos de una incidencia con nivel de seguridad o de un contenido restringido (predeterminado: ``1000``)
   * - ``jira.jql``
     - No
     - JQL (solo Jira, condiciones de búsqueda avanzadas). Si no se especifica, se procesan todas las incidencias (``created is not empty``).
   * - ``jira.max_results``
     - No
     - Resultados máximos por solicitud de API de Jira (predeterminado: ``50``, solo Jira)
   * - ``confluence.limit``
     - No
     - Elementos máximos por solicitud de API de Confluence (predeterminado: ``25``, solo Confluence)
   * - ``issue.jql``
     - No
     - **Obsoleto** (use ``jira.jql``). Sigue funcionando y registra una advertencia en el registro; si se indican ambos, el nombre nuevo tiene prioridad. Se eliminará en la versión 16.0.
   * - ``issue_max_results``
     - No
     - **Obsoleto** (use ``jira.max_results``). Mismo tratamiento que el anterior.
   * - ``content_limit``
     - No
     - **Obsoleto** (use ``confluence.limit``). Mismo tratamiento que el anterior.
   * - ``ignore_error``
     - No
     - Continuar procesamiento en caso de error (predeterminado: ``true``)
   * - ``include_pattern``
     - No
     - Patrón de inclusión de URL (regex)
   * - ``exclude_pattern``
     - No
     - Patrón de exclusión de URL (regex)
   * - ``number_of_threads``
     - No
     - Número de hilos para procesamiento paralelo (predeterminado: ``1``)
   * - ``proxy_host``
     - No
     - Nombre de host del proxy HTTP
   * - ``proxy_port``
     - No
     - Número de puerto del proxy HTTP
   * - ``connection_timeout``
     - No
     - Tiempo de espera de conexión HTTP (milisegundos, predeterminado: ``20000``)
   * - ``read_timeout``
     - No
     - Tiempo de espera de lectura HTTP (milisegundos, predeterminado: ``60000``)
   * - ``read_interval``
     - No
     - Intervalo mínimo entre solicitudes a la API (en milisegundos, predeterminado: ``0``). El intervalo es compartido por todos los hilos, por lo que se mantiene aunque ``number_of_threads`` sea mayor que ``1``.

Configuración de Script
-----------------------

Para Jira
~~~~~~~~~

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\n" + issue.comments
    last_modified=issue.last_modified

Campos disponibles:

- ``issue.view_url`` - URL de la incidencia
- ``issue.summary`` - Resumen de la incidencia
- ``issue.description`` - Descripción de la incidencia
- ``issue.comments`` - Comentarios de la incidencia
- ``issue.last_modified`` - Fecha de última modificación
- ``issue.roles`` - Roles de quienes pueden leer la incidencia (consulte «Sincronización de permisos (Experimental)»)

Para Confluence
~~~~~~~~~~~~~~~

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\n" + content.comments
    last_modified=content.last_modified

Campos disponibles:

- ``content.view_url`` - URL de la página
- ``content.title`` - Título de la página
- ``content.body`` - Cuerpo de la página
- ``content.comments`` - Comentarios de la página
- ``content.last_modified`` - Fecha de última modificación
- ``content.roles`` - Roles de quienes pueden leer el contenido (solo Cloud; consulte «Sincronización de permisos (Experimental)»)

.. note::
   El conector de Confluence recupera tanto páginas regulares (page) como entradas de blog (blogpost).

Sincronización de permisos (Experimental)
=========================================

``JiraDataStore`` puede dar a cada documento los permisos de su incidencia, y ``ConfluenceDataStore`` los permisos de visualización de su página o entrada de blog.
Se activa cuando un script hace referencia a ``issue.roles`` o ``content.roles``; no hay ningún parámetro para activarla.
Sin esa referencia, el comportamiento no cambia.
La sincronización de permisos de Confluence solo funciona en Cloud: en Data Center, un rastreo cuyo script use ``content.roles`` falla.

Parámetros:

::

    user_name=email
    default_permissions={role}admin
    public_permissions={role}guest

Script (para Jira; para Confluence, ``role=content.roles``):

::

    role=issue.roles

``public_permissions`` solo lo usa Jira.

.. warning::

   Elimine ``{role}guest`` del campo «Permisos» de la configuración del almacén de datos. Una configuración nueva lo trae rellenado;
   si lo conserva, todas las incidencias y contenidos aparecen también en las búsquedas de usuarios que no han iniciado sesión.

``default_permissions`` y el valor del campo «Permisos» se añaden a los permisos del origen.
Los nombres de grupo se usan tal como están en Atlassian, por lo que los usuarios de |Fess| necesitan grupos con los mismos nombres (por ejemplo, de LDAP o de un proveedor SSO).
Atlassian Cloud suele ocultar las direcciones de correo. Con ``user_name=email``, un usuario cuya dirección no se puede leer se omite y se registra;
``account_id`` no depende de ella.

Los permisos son los del momento del rastreo; rastree con regularidad para aplicar los cambios.
Cuando un script usa los roles, se aplica ``keep_expires_docs=false`` salvo que usted establezca el parámetro, y un rastreo correcto
elimina los documentos que no leyó.

Permisos de Jira
----------------

``issue.roles`` contiene a quienes tienen **Explorar proyectos** (Browse Projects) en el esquema de permisos del proyecto.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Titular del permiso
     - Se añade al documento
   * - Grupo
     - El grupo
   * - Usuario, responsable del proyecto, informador, responsable actual de la incidencia
     - El usuario
   * - Rol de proyecto
     - Los usuarios y grupos del rol en el proyecto
   * - Acceso a aplicación
     - Los grupos de la aplicación, o de todas las aplicaciones para «cualquier usuario conectado»
   * - Cualquiera (anyone)
     - ``public_permissions``
   * - Campo personalizado, cliente de un proyecto de servicio (portal)
     - Nada

En Cloud, una incidencia con nivel de seguridad la pueden leer quienes pueden explorar el proyecto y además están en el nivel.
El documento recibe los grupos que ambos nombran y los usuarios presentes en ambos una vez expandidos los grupos a sus miembros.
``public_permissions`` solo se añade cuando cualquiera puede hacer ambas cosas.
Los miembros de un grupo presente en ambos se listan además como usuarios, por lo que un grupo grande puede superar ``max_permissions``.
Una incidencia que supera ``max_permissions``, o cuyo nivel está oculto para el usuario de rastreo, se trata como una cuyos permisos no se pueden leer.

No se indexa lo siguiente, y se elimina si un rastreo anterior lo indexó:

- En Data Center, las incidencias con nivel de seguridad
- Las incidencias de proyectos gestionados por el equipo (next-gen), cuyos permisos no se pueden leer. Cada proyecto se registra una vez
- Las incidencias que nadie puede leer, cuando ``default_permissions`` y el campo «Permisos» están vacíos

Cuando Jira deniega los permisos de un proyecto o de una incidencia (403 o 404, por ejemplo) o responde algo inesperado, sus documentos reciben solo ``default_permissions`` y no se indexan si está vacío.
Un fallo transitorio (un error de red, o 401, 408, 429 o 5xx tras los reintentos) y una lista truncada de incidencias, miembros de grupo o miembros de un nivel de seguridad hacen fallar el rastreo, de modo que no se elimina ningún documento por ello.
Los comentarios restringidos a un grupo o rol y los comentarios internos de proyectos de servicio no se incluyen en ``issue.comments``.
En Data Center, un comentario de un proyecto de servicio solo se incluye si está marcado como público.

El usuario de rastreo necesita el permiso global **Administrar Jira** y poder ver las incidencias.
Con OAuth 2.0 se necesitan los ámbitos ``read:jira-work``, ``read:jira-user`` y ``manage:jira-configuration``.
El rastreo falla antes de guardar nada cuando los endpoints de permisos están prohibidos o no se pueden leer los miembros de un nivel de seguridad.

Permisos de Confluence (Cloud)
------------------------------

Un contenido lo pueden leer quienes pueden ver su espacio y están nombrados en todas las restricciones de visualización que le afectan:
la propia y, en una página, las de todas las páginas, carpetas, pizarras y bases de datos superiores. Una entrada de blog no hereda ninguna.
Una restricción de visualización nombra a quienes pueden ver y a quienes pueden editar; una restricción solo de edición no reduce quién puede ver.
Con una sola capa que limite, el documento recibe sus usuarios y grupos.
Con varias, recibe los grupos que todas nombran y los usuarios presentes en todas una vez expandidos los grupos a sus miembros.

- Solo se leen los usuarios y grupos con el permiso de espacio para ver. El acceso dado a otra cosa, como un rol de espacio o una clase de usuarios (todos los usuarios con licencia, usuarios anónimos), no concede nada; por ello no se detecta el acceso anónimo y no se usa ``public_permissions``.
- Cuando no se puede leer una capa (por ejemplo, debajo de una inserción (Smart Link)), o un contenido restringido tiene más de ``max_permissions`` usuarios y grupos, el documento recibe solo ``default_permissions``.
- Un contenido sin roles no se indexa, y se elimina si un rastreo anterior lo indexó.
- El rastreo falla cuando una lista de contenidos, restricciones, contenidos superiores, permisos de espacio o miembros de grupo está truncada, o cuando la lectura de un permiso falla de forma transitoria (un error de red, o 401, 408, 429 o 5xx tras los reintentos), de modo que no se elimina ningún documento por ello.
- El cuerpo y los comentarios se generan a partir del formato de almacenamiento y no de la página renderizada, por lo que no se indexa el texto que macros como *Include Page* y *Excerpt Include* toman de otro contenido.
- Los comentarios no se pueden restringir por separado, así que se incluyen todos.

El usuario de rastreo necesita poder ver los espacios y contenidos que se van a indexar.
Con OAuth 2.0, además de los ámbitos de la búsqueda de contenido, se necesitan: ``read:space:confluence``, ``read:page:confluence``,
``read:content.metadata:confluence``, ``read:folder:confluence``, ``read:whiteboard:confluence``, ``read:database:confluence``,
``read:confluence-groups`` y ``read:confluence-user``.
Cuando no se pueden leer los permisos en absoluto, el rastreo falla antes de guardar nada.

Configuración de Autenticación OAuth 2.0
========================================

Para la Versión Cloud (Recomendado)
-----------------------------------

1. Cree una aplicación en Atlassian Developer Console
2. Obtenga credenciales de OAuth 2.0
3. Configure los ámbitos requeridos:

   - Jira: ``read:jira-work``, ``read:jira-user``
   - Confluence: ``search:confluence``, ``read:confluence-content.all``, ``read:confluence-user``
   - La sincronización de permisos requiere ámbitos adicionales (consulte «Sincronización de permisos (Experimental)»)

4. Obtenga tokens de acceso y actualización

Configuración de Autenticación OAuth 1.0a
=========================================

Para la Versión Server
----------------------

1. Cree un Application Link en Jira o Confluence
2. Genere un par de claves RSA:

   ::

       openssl genrsa -out private_key.pem 2048
       openssl rsa -in private_key.pem -pubout -out public_key.pem

3. Registre la clave pública en el Application Link
4. Configure la clave privada en los parámetros

Configuración de Autenticación Básica
=====================================

Configuración Simple para Versión Server
----------------------------------------

.. warning::
   La autenticación básica no se recomienda por razones de seguridad. Use autenticación OAuth siempre que sea posible.

Al usar autenticación básica:

1. Prepare una cuenta de usuario con permisos de administrador
2. Configure el nombre de usuario y contraseña en los parámetros
3. Asegure una conexión segura usando HTTPS

Búsqueda Avanzada con JQL
=========================

Filtrar Incidencias de Jira con JQL
-----------------------------------

Rastree solo incidencias que coincidan con condiciones específicas:

::

    # Solo un proyecto específico
    jira.jql=project = "MYPROJECT"

    # Excluir estados específicos
    jira.jql=project = "MYPROJECT" AND status != "Closed"

    # Especificar periodo
    jira.jql=updated >= -30d

    # Combinación de múltiples condiciones
    jira.jql=project IN ("PROJ1", "PROJ2") AND updated >= -90d AND status != "Done"

Para más detalles sobre JQL, consulte la `Documentación JQL de Atlassian <https://confluence.atlassian.com/jirasoftwarecloud/advanced-searching-764478330.html>`_.

Ejemplos de Uso
===============

Rastreo de Jira Cloud
---------------------

Parámetros:

::

    home=https://yourcompany.atlassian.net
    deployment=cloud
    auth_type=oauth2
    oauth2.client_id=Abc123DefGhi456
    oauth2.client_secret=xyz789uvw456rst123
    oauth2.access_token=eyJhbGciOiJIUzI1...
    oauth2.refresh_token=def456ghi789jkl012
    jira.jql=project = "SUPPORT" AND status != "Closed"

Script:

::

    url=issue.view_url
    title=issue.summary
    content=issue.description + "\n\nComentarios:\n" + issue.comments
    last_modified=issue.last_modified

Rastreo de Confluence Server
----------------------------

Parámetros:

::

    home=https://wiki.yourcompany.com
    deployment=datacenter
    auth_type=basic
    basic.username=crawler_user
    basic.password=secure_password

Script:

::

    url=content.view_url
    title=content.title
    content=content.body + "\n\nComentarios:\n" + content.comments
    last_modified=content.last_modified
    digest=content.title

Solución de Problemas
=====================

Errores de Autenticación
------------------------

**Síntoma**: ``401 Unauthorized`` o ``403 Forbidden``

**Verifique**:

1. Verifique que las credenciales de autenticación sean correctas
2. Para la versión Cloud, verifique que los ámbitos apropiados estén configurados
3. Para la versión Server, verifique que el usuario tenga los permisos apropiados
4. Para OAuth 2.0, verifique la expiración del token

Errores de Conexión
-------------------

**Síntoma**: ``Connection refused`` o tiempo de espera de conexión

**Verifique**:

1. Verifique que la URL ``home`` sea correcta
2. Verifique la configuración del firewall
3. Verifique que la instancia de Atlassian esté en ejecución
4. Verifique que el parámetro ``deployment`` esté configurado correctamente (o, si se omite, que el nombre de host de ``home`` corresponda al entorno)

No Se Pueden Obtener Datos
--------------------------

**Síntoma**: El rastreo tiene éxito pero hay 0 documentos

**Verifique**:

1. Verifique que JQL no esté filtrando demasiado
2. Verifique que el usuario tenga permisos de lectura en los proyectos/espacios
3. Verifique la configuración del script
4. Revise los registros en busca de errores

Actualización de Token OAuth 2.0
--------------------------------

**Síntoma**: Ocurren errores de autenticación después de un tiempo

**Solución**:

Los tokens de acceso OAuth 2.0 tienen fechas de expiración. Configure el token de actualización para permitir la renovación automática:

::

    oauth2.refresh_token=your_refresh_token

Cuando los tokens se renuevan, el nuevo token de acceso y el token de actualización se guardan automáticamente en la configuración del almacén de datos, por lo que los rastreos posteriores utilizan los tokens actualizados sin necesidad de actualizarlos manualmente.

Información de Referencia
=========================

- :doc:`ds-overview` - Descripción General de Conectores de Almacén de Datos
- :doc:`ds-database` - Conector de Base de Datos
- :doc:`../../admin/dataconfig-guide` - Guía de Configuración de Almacén de Datos
- `Atlassian Developer <https://developer.atlassian.com/>`_
