==================================
Conector de Microsoft 365
==================================

Descripción general
===================

El conector de Microsoft 365 proporciona la funcionalidad para obtener datos de los servicios de Microsoft 365
(OneDrive, OneNote, Teams, SharePoint, correo de Outlook) y registrarlos en el índice de |Fess|.

Esta funcionalidad requiere el plugin ``fess-ds-microsoft365``.

.. note::

   El SharePoint al que se dirige este conector es SharePoint Online (Microsoft 365). Para rastrear
   una implementación local (on-premises) de SharePoint Server (2013, 2016, 2019 o Subscription
   Edition), utilice :doc:`ds-sharepoint` en su lugar.

Servicios compatibles
=====================

- **OneDrive**: Unidades de usuario, unidades de grupo, documentos compartidos
- **OneNote**: Cuadernos (sitio, usuario, grupo)
- **Teams**: Canales, mensajes, chats
- **SharePoint Document Libraries**: Metadatos de bibliotecas de documentos
- **SharePoint Lists**: Listas y elementos de lista
- **SharePoint Pages**: Páginas del sitio, artículos de noticias
- **Correo de Outlook** (Experimental): Cuerpos de los mensajes de los buzones que indique (véase «Correo de Outlook (Experimental)» más adelante)

Requisitos previos
==================

1. Se requiere la instalación del plugin
2. Se requiere el registro de la aplicación en Azure AD
3. Se requieren la configuración de permisos de Microsoft Graph API y el consentimiento del administrador
4. Java 21, |Fess| 15.2.0 o superior

Instalación del plugin
----------------------

Método 1: Colocar el archivo JAR directamente

::

    # Descargar desde el repositorio de CodeLibs (15.8.0 y posteriores no están en Maven Central)
    wget https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-microsoft365/X.X.X/fess-ds-microsoft365-X.X.X.jar

    # Colocar el archivo
    cp fess-ds-microsoft365-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # O
    sudo cp fess-ds-microsoft365-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

Método 2: Compilar desde el código fuente

::

    git clone https://github.com/codelibs/fess-ds-microsoft365.git
    cd fess-ds-microsoft365
    mvn clean package
    cp target/fess-ds-microsoft365-*.jar $FESS_HOME/app/WEB-INF/plugin/

Después de la instalación, reinicie |Fess|.

Método de configuración
=======================

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo de configuración
   * - Nombre
     - Microsoft 365 OneDrive
   * - Nombre del manejador
     - OneDriveDataStore / OneNoteDataStore / TeamsDataStore / SharePointDocLibDataStore / SharePointListDataStore / SharePointPageDataStore / OutlookDataStore
   * - Habilitado
     - Activado

.. warning::

   La pantalla «Crear nuevo» rellena de antemano el campo «Permisos» con ``{role}guest``. Los almacenes de datos de OneDrive, OneNote, Teams, bibliotecas de documentos de SharePoint, listas de SharePoint y páginas de SharePoint añaden el valor de «Permisos» a los roles de todos los documentos (``file.roles``, ``message.roles``, etc.). Si se deja, cualquiera, incluso sin iniciar sesión, puede encontrar todos los documentos, incluidos los archivos de las unidades personales de OneDrive y los mensajes de chat de Teams. Para que se apliquen los permisos de Microsoft 365, elimine ``{role}guest`` del campo «Permisos» y vuelva a rastrear. Las listas de SharePoint, las páginas de SharePoint y los blocs de notas de sitio de OneNote no reciben permisos de Microsoft 365: indique sus lectores en ``default_permissions`` o en «Permisos»; de lo contrario, nadie puede encontrarlos. El almacén de datos de correo de Outlook se detiene con un error cuando hay un rol de invitado (consulte «Correo de Outlook (Experimental)»).

Configuración de parámetros (común)
------------------------------------

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=abcdefghijklmnopqrstuvwxyz123456
    number_of_threads=1
    ignore_error=false

Lista de parámetros comunes
~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``tenant``
     - Sí
     - ID de tenant de Azure AD
   * - ``client_id``
     - Sí
     - ID de cliente del registro de aplicación
   * - ``client_secret``
     - Sí (no es necesario si se definen ``username`` y ``password``)
     - Secreto de cliente del registro de aplicación
   * - ``username``
     - No
     - Nombre de usuario para la autenticación delegada. Obligatorio para ``OneNoteDataStore`` (véase «Permisos necesarios por almacén de datos» más adelante)
   * - ``password``
     - No
     - Contraseña para la autenticación delegada. Defínala siempre junto con ``username``
   * - ``number_of_threads``
     - No
     - Número de hilos para procesamiento paralelo (predeterminado: 1)
   * - ``ignore_error``
     - No
     - Continuar procesando en caso de error (predeterminado: false)
   * - ``max_content_length``
     - No
     - Tamaño máximo del contenido obtenido (predeterminado: -1, sin límite)
   * - ``cache_size``
     - No
     - Tamaño de caché para información de usuarios y grupos (predeterminado: 10000)
   * - ``proxy_host``
     - No
     - Host del proxy HTTP
   * - ``proxy_port``
     - No
     - Puerto del proxy HTTP
   * - ``proxy_username``
     - No
     - Nombre de usuario de autenticación del proxy
   * - ``proxy_password``
     - No
     - Contraseña de autenticación del proxy

Registro de aplicación en Azure AD
====================================

1. Registrar la aplicación en Azure Portal
-------------------------------------------

Abra Azure Active Directory en https://portal.azure.com:

1. Haga clic en "Registros de aplicaciones" -> "Nuevo registro"
2. Ingrese el nombre de la aplicación
3. Seleccione los tipos de cuenta compatibles
4. Haga clic en "Registrar"

2. Crear secreto de cliente
----------------------------

En "Certificados y secretos":

1. Haga clic en "Nuevo secreto de cliente"
2. Configure la descripción y la fecha de vencimiento
3. Copie el valor del secreto (no podrá verlo posteriormente)

3. Agregar permisos de API
---------------------------

En "Permisos de API":

1. Haga clic en "Agregar un permiso"
2. Seleccione "Microsoft Graph"
3. Seleccione "Permisos de aplicación" (para OneNote, "Permisos delegados"; véase OneNoteDataStore más adelante)
4. Agregue los permisos necesarios (ver más abajo)
5. Haga clic en "Conceder consentimiento del administrador"

Permisos necesarios por almacén de datos
=========================================

OneDriveDataStore
-----------------

Permisos requeridos:

- ``Files.Read.All``

Permisos condicionales:

- ``User.Read.All`` - cuando user_drive_crawler=true
- ``Group.Read.All`` - cuando group_drive_crawler=true
- ``Sites.Read.All`` - cuando shared_documents_drive_crawler=true

OneNoteDataStore
----------------

.. note::

   Microsoft retiró el 31 de marzo de 2025 el acceso solo de aplicación a la API de OneNote de Microsoft Graph, por lo que ``OneNoteDataStore`` tiene que iniciar sesión como un usuario. Defina ``username`` y ``password`` únicamente en los parámetros de la configuración de almacén de datos de OneNote; allí no hace falta ``client_secret``. Definir solo uno de los dos es un error. En el registro de la aplicación, habilite "Permitir flujos de clientes públicos" y conceda los permisos siguientes como permisos **delegados** con consentimiento del administrador. La cuenta no debe estar sujeta a autenticación multifactor ni a una directiva de acceso condicional que bloquee este inicio de sesión (se usa el flujo de credenciales de contraseña del propietario del recurso, que Microsoft ha declarado obsoleto). El rastreo solo llega a lo que esta cuenta puede ver: los blocs de notas de los sitios que puede leer, los de los grupos de los que es miembro, y los blocs personales solo cuando su propietario los ha compartido con la cuenta.

Permisos requeridos:

- ``Notes.Read.All``

Permisos condicionales:

- ``User.Read.All`` - cuando user_note_crawler=true
- ``Group.Read.All`` - cuando group_note_crawler=true
- ``Sites.Read.All`` - cuando site_note_crawler=true

TeamsDataStore
--------------

Permisos requeridos:

- ``Team.ReadBasic.All``
- ``Group.Read.All``
- ``Channel.ReadBasic.All``
- ``ChannelMessage.Read.All``
- ``ChannelMember.Read.All``
- ``User.Read.All``

Permisos condicionales:

- ``Chat.Read.All`` - cuando se especifica chat_id
- ``Files.Read.All`` - cuando append_attachment=true

SharePointDocLibDataStore
-------------------------

Permisos requeridos:

- ``Files.Read.All``
- ``Sites.Read.All``

O ``Sites.Selected`` (cuando se especifica site_id, es necesario configurarlo por sitio)

SharePointListDataStore / SharePointPageDataStore
-------------------------------------------------

Permisos requeridos:

- ``Sites.Read.All``

O ``Sites.Selected`` (cuando se especifica site_id, es necesario configurarlo por sitio)

OutlookDataStore
----------------

Permisos requeridos:

- ``User.Read.All``
- ``Mail.Read``

``Mail.Read`` puede limitarse a los buzones que rastrea: en lugar de dar el consentimiento en Microsoft Entra ID, asigne a la aplicación el rol RBAC de Exchange Online ``Application Mail.Read`` con un ámbito de administración que contenga esos buzones (véase `Control de acceso basado en roles para aplicaciones <https://learn.microsoft.com/en-us/exchange/permissions-exo/application-rbac>`__). No dé además el consentimiento de ``Mail.Read`` en Entra ID: las dos concesiones se suman, y la aplicación podría leer todos los buzones. ``Mail.ReadBasic`` no devuelve el cuerpo de los mensajes.

Configuración de scripts
========================

OneDrive
--------

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Campos disponibles:

- ``file.name`` - Nombre del archivo
- ``file.description`` - Descripción del archivo
- ``file.contents`` - Contenido de texto
- ``file.mimetype`` - Tipo MIME
- ``file.filetype`` - Tipo de archivo
- ``file.created`` - Fecha y hora de creación
- ``file.last_modified`` - Fecha y hora de última modificación
- ``file.size`` - Tamaño del archivo
- ``file.web_url`` - URL para abrir en el navegador
- ``file.url`` - URL del archivo
- ``file.id`` - ID del elemento de unidad
- ``file.ctag`` - Etiqueta de cambio (cTag)
- ``file.etag`` - Etiqueta de entidad (eTag)
- ``file.webdav_url`` - URL de WebDAV
- ``file.parent_id`` - ID de la carpeta padre
- ``file.parent_name`` - Nombre de la carpeta padre
- ``file.parent_path`` - Ruta de la carpeta padre
- ``file.roles`` - Permisos de acceso

.. note::

   Además de los anteriores, también están disponibles campos de metadatos de Microsoft Graph como
   ``file.createdby_user``, ``file.last_modifiedby_user``, ``file.image``,
   ``file.video``, ``file.special_folder``, entre otros.

OneNote
-------

::

    title=notebook.name
    content=notebook.contents
    created=notebook.created
    last_modified=notebook.last_modified
    url=notebook.web_url
    role=notebook.roles
    size=notebook.size

Campos disponibles:

- ``notebook.name`` - Nombre del cuaderno
- ``notebook.contents`` - Contenido integrado de secciones y páginas, incluidas las de los grupos de secciones
- ``notebook.size`` - Tamaño del contenido (número de caracteres)
- ``notebook.created`` - Fecha y hora de creación
- ``notebook.last_modified`` - Fecha y hora de última modificación
- ``notebook.web_url`` - URL para abrir en el navegador
- ``notebook.roles`` - Permisos de acceso

Teams
-----

::

    title=message.title
    content=message.content
    created=message.created_date_time
    last_modified=message.last_modified_date_time
    url=message.web_url
    role=message.roles

Campos disponibles:

- ``message.title`` - Título del mensaje
- ``message.content`` - Contenido del mensaje
- ``message.body`` - Cuerpo del mensaje (datos sin procesar, incluido HTML)
- ``message.subject`` - Asunto del mensaje
- ``message.summary`` - Resumen del mensaje
- ``message.importance`` - Importancia
- ``message.from`` - Información del remitente
- ``message.created_date_time`` - Fecha y hora de creación
- ``message.last_modified_date_time`` - Fecha y hora de última modificación
- ``message.last_edited_date_time`` - Fecha y hora de última edición
- ``message.deleted_date_time`` - Fecha y hora de eliminación
- ``message.web_url`` - URL para abrir en el navegador
- ``message.id`` - ID del mensaje
- ``message.etag`` - Etiqueta de entidad
- ``message.locale`` - Configuración regional
- ``message.chat_id`` - ID del chat
- ``message.reply_to_id`` - ID del mensaje al que se responde
- ``message.channel_identity`` - Información de identidad del canal (ID de equipo e ID de canal)
- ``message.mentions`` - Información de menciones
- ``message.attachments`` - Información de archivos adjuntos
- ``message.replies`` - Mensajes de respuesta
- ``message.hosted_contents`` - Contenido en línea (imágenes, etc.)
- ``message.roles`` - Permisos de acceso

Campos de nivel superior (se establecen únicamente para mensajes de canal):

- ``team`` - Equipo (objeto ``Group`` de Microsoft Graph)
- ``channel`` - Canal (objeto ``Channel`` de Microsoft Graph)
- ``parent`` - Mensaje padre (se establece cuando es un mensaje de respuesta)

Miembros y permisos:

- Los roles de un canal compartido proceden de todos sus miembros (``allMembers``), incluidos los de los equipos con los que se comparte y los de otros inquilinos.
- Un chat se indexa como un solo documento, por lo que un miembro recibe un rol únicamente si el historial compartido con él (``visibleHistoryStartDateTime``) llega hasta el primer mensaje, sin contar los eventos del sistema. Quien se añadió con solo parte del historial no puede encontrar el chat.

SharePoint Document Libraries
------------------------------

::

    title=doclib.name
    content=doclib.content
    created=doclib.created
    last_modified=doclib.modified
    url=doclib.url
    role=doclib.roles

Campos disponibles:

- ``doclib.name`` - Nombre de la biblioteca de documentos
- ``doclib.description`` - Descripción de la biblioteca
- ``doclib.content`` - Contenido integrado para búsqueda
- ``doclib.created`` - Fecha y hora de creación
- ``doclib.modified`` - Fecha y hora de última modificación
- ``doclib.url`` - URL de SharePoint
- ``doclib.web_url`` - URL para abrir en el navegador
- ``doclib.id`` - ID de la biblioteca de documentos
- ``doclib.type`` - Tipo de documento
- ``doclib.site_name`` - Nombre del sitio
- ``doclib.site_url`` - URL del sitio
- ``doclib.roles`` - Permisos de acceso

SharePoint Lists
----------------

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Campos disponibles:

- ``item.title`` - Título del elemento de lista
- ``item.content`` - Contenido de texto
- ``item.created`` - Fecha y hora de creación
- ``item.modified`` - Fecha y hora de última modificación
- ``item.url`` - URL de SharePoint
- ``item.web_url`` - URL para abrir en el navegador
- ``item.id`` - ID del elemento de lista
- ``item.content_type`` - Tipo de contenido
- ``item.fields`` - Mapa de todos los campos
- ``item.roles`` - Permisos de acceso

SharePoint Pages
----------------

::

    title=page.title
    content=page.content
    created=page.created
    last_modified=page.modified
    url=page.url
    role=page.roles

Campos disponibles:

- ``page.title`` - Título de la página
- ``page.content`` - Contenido de la página
- ``page.created`` - Fecha y hora de creación
- ``page.modified`` - Fecha y hora de última modificación
- ``page.url`` - URL de SharePoint
- ``page.web_url`` - URL para abrir en el navegador
- ``page.id`` - ID de la página
- ``page.description`` - Descripción de la página
- ``page.author`` - Autor
- ``page.type`` - Tipo de página (news/article/page)
- ``page.site_name`` - Nombre del sitio
- ``page.site_url`` - URL del sitio
- ``page.promotion_state`` - Estado de promoción
- ``page.roles`` - Permisos de acceso

Páginas sin publicar: solo se indexa una página cuyo ``publishingState.level`` es ``published`` o para la que Graph no informa ningún nivel.
Una página desprotegida (un borrador, o una página publicada con cambios sin publicar) se omite, porque Graph devuelve su última versión y no permite leer la publicada.
Un documento indexado por un rastreo anterior permanece hasta que caduca. Con ``keep_expires_docs=false`` en los parámetros, se elimina después del siguiente rastreo correcto.

Correo de Outlook
-----------------

::

    title=mail.title
    content=mail.from + "\n" + mail.to + "\n" + mail.cc + "\n" + mail.content
    created=mail.created_date_time
    last_modified=mail.last_modified_date_time
    url=mail.web_url
    role=mail.roles

Campos disponibles:

- ``mail.title`` - Asunto
- ``mail.content`` - Cuerpo como texto
- ``mail.from`` - Remitente, como ``Nombre <dirección>``
- ``mail.to`` - Destinatarios, separados por comas
- ``mail.cc`` - Destinatarios en copia (Cc), separados por comas (Bcc no se lee)
- ``mail.mailbox`` - Nombre principal de usuario del buzón
- ``mail.id`` - ID del mensaje
- ``mail.web_url`` - Enlace que abre el mensaje en Outlook en la web
- ``mail.roles`` - Permisos de acceso
- ``mail.received_date_time`` - Fecha y hora de recepción
- ``mail.sent_date_time`` - Fecha y hora de envío
- ``mail.created_date_time`` - Fecha y hora de creación
- ``mail.last_modified_date_time`` - Fecha y hora de la última modificación

Parámetros adicionales por almacén de datos
============================================

OneDrive
--------

::

    max_content_length=-1
    ignore_folder=true
    supported_mimetypes=.*
    include_pattern=
    exclude_pattern=
    url_filter=
    default_permissions=
    drive_id=
    shared_documents_drive_crawler=true
    user_drive_crawler=true
    group_drive_crawler=true

.. note::

   Todos los archivos de una unidad de grupo de Microsoft 365 (``group_drive_crawler``) reciben el rol del grupo, además de los roles de los permisos propios del archivo. Por tanto, un archivo o una carpeta compartidos solo con algunos miembros del grupo pueden encontrarlos todos ellos. Para no indexar esos archivos, exclúyalos con ``exclude_pattern``, una expresión regular que tiene que coincidir con la URL completa del archivo (``file.url``, codificada con porcentajes), por ejemplo ``exclude_pattern=.*/Confidential/.*``. El patrón se aplica a todas las unidades que rastrea la configuración del almacén de datos.

OneNote
-------

::

    username=crawler@contoso.onmicrosoft.com
    password=your_password
    site_note_crawler=true
    user_note_crawler=true
    group_note_crawler=true

Teams
-----

::

    team_id=
    exclude_team_ids=
    include_visibility=
    channel_id=
    chat_id=
    default_permissions=
    ignore_replies=false
    append_attachment=true
    ignore_system_events=true
    title_dateformat=yyyy/MM/dd'T'HH:mm:ss
    title_timezone_offset=Z

SharePoint Document Libraries
-----------------------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_libraries=true

SharePoint Lists
----------------

::

    site_id=hostname,siteCollectionId,siteId
    list_id=
    exclude_list_id=
    list_template_filter=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_lists=true

SharePoint Pages
----------------

::

    site_id=
    exclude_site_id=
    include_pattern=
    exclude_pattern=
    default_permissions=
    ignore_error=false
    ignore_system_pages=true
    page_type_filter=

Correo de Outlook
-----------------

::

    mailboxes=user1@contoso.com,support@contoso.com
    default_permissions=

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``mailboxes``
     - Sí
     - Lista separada por comas de los buzones que se rastrean: nombres principales de usuario o ID de objeto. No hay ningún ajuste para todos los buzones
   * - ``default_permissions``
     - No
     - Permisos que se añaden a todos los mensajes de esta configuración del almacén de datos. Todos los que se nombren aquí pueden leer todos los buzones de la configuración

También se requieren ``tenant``, ``client_id`` y ``client_secret``; ``username`` y ``password`` no se aceptan. Se aplican los parámetros de proxy. ``number_of_threads``, ``ignore_error``, ``include_pattern`` y ``exclude_pattern`` no se usan: los buzones se leen de uno en uno.

Correo de Outlook (Experimental)
================================

``OutlookDataStore`` indexa los cuerpos de los mensajes de los buzones indicados en ``mailboxes``, un documento por cada mensaje y buzón. Forma parte del plugin ``fess-ds-microsoft365`` a partir de la versión 15.11.

.. note::

   Este almacén de datos es nuevo y tiene carácter experimental (Experimental). Los parámetros y el comportamiento pueden cambiar en el futuro. Envíe los informes de problemas y las solicitudes de funciones a `GitHub Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__ del repositorio.

Quién puede leer un mensaje
---------------------------

Cada mensaje se indexa con los roles de:

- la cuenta de su buzón (su ID de objeto y su nombre principal de usuario; un usuario que inicia sesión en |Fess| con otro nombre, por ejemplo un nombre corto de Active Directory, no coincide)
- ``default_permissions``
- el campo «Permisos» de la configuración del almacén de datos

Los delegados, los miembros y el uso compartido de carpetas no se leen de Microsoft 365. Mantenga ``role=mail.roles`` en el script; sin él, un documento tiene solo el campo «Permisos», y un mensaje que se indexaría sin ningún rol hace que el rastreo falle.

.. warning::

   Elimine ``{role}guest`` del campo «Permisos», que la pantalla «Crear nuevo» rellena de antemano. Si «Permisos» o ``default_permissions`` contienen un rol de invitado, el rastreo se detiene con un error antes de leer nada.

- **Buzones personales**: deje vacíos «Permisos» y ``default_permissions``, de modo que solo el propietario encuentre los mensajes.
- **Un buzón compartido**: asígnele su propia configuración del almacén de datos y nombre a sus lectores en «Permisos». Su propia cuenta recibe un rol como cualquier buzón; si el inicio de sesión de esa cuenta está bloqueado, como recomienda Microsoft para los buzones compartidos, nadie tiene ese rol.
- Todos los que figuren en «Permisos» o ``default_permissions`` pueden leer todos los buzones de la configuración, así que no mezcle buzones personales y compartidos en una misma configuración.

Qué se lee
----------

Se leen todas las carpetas de correo de cada buzón, excepto los borradores y los mensajes que están directamente en Correo no deseado o en Elementos eliminados. Los mensajes de las subcarpetas de esas dos carpetas se indexan. El mismo mensaje en dos buzones son dos documentos, cada uno con sus propios lectores.

Limitaciones del correo de Outlook
----------------------------------

- No hay límite de fechas ni rastreo incremental: cada ejecución lee e indexa todos los mensajes, y los cambios y eliminaciones se reflejan en la siguiente ejecución.
- Un rastreo en el que falla un buzón o un mensaje termina con un error, registra una URL con fallos y no elimina ningún documento antiguo. Mientras algo siga fallando, el correo eliminado, los buzones retirados y los lectores retirados siguen pudiendo buscarse hasta que un rastreo tenga éxito o caduquen sus documentos: corrija la entrada o elimínela.
- Los lectores son los del último rastreo con éxito. Un nombre principal de usuario que más tarde se asigne a otra persona coincide hasta entonces con los documentos antiguos.
- Un mensaje que se mueva o elimine mientras se enumera su buzón puede hacer que se omita otro hasta la siguiente ejecución.
- Solo se indexa el cuerpo del mensaje, no los adjuntos. El correo cifrado o protegido con derechos puede no tener texto legible.
- No se rastrean calendarios, contactos, buzones de grupos de Microsoft 365 ni buzones de archivo.
- ``keep_expires_docs`` es ``false`` salvo que lo establezca, para que los documentos con roles obsoletos se eliminen en el siguiente rastreo con éxito.

Ejemplos de uso
===============

Rastrear todas las unidades de OneDrive
----------------------------------------

Parámetros:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    user_drive_crawler=true
    group_drive_crawler=true
    shared_documents_drive_crawler=true

Script:

::

    title=file.name
    content=file.description + "\n" + file.contents
    mimetype=file.mimetype
    created=file.created
    last_modified=file.last_modified
    url=file.web_url
    role=file.roles

Rastrear mensajes de Teams de un equipo específico
---------------------------------------------------

Parámetros:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    team_id=19:abc123def456@thread.tacv2
    ignore_replies=false
    append_attachment=true
    title_timezone_offset=+09:00

Script:

::

    title=message.title
    content=message.content
    created=message.created_date_time
    url=message.web_url
    role=message.roles

Rastrear listas de SharePoint
------------------------------

Parámetros:

::

    tenant=12345678-1234-1234-1234-123456789abc
    client_id=87654321-4321-4321-4321-123456789abc
    client_secret=your_client_secret
    site_id=contoso.sharepoint.com,686d3f1a-a383-4367-b5f5-93b99baabcf3,12048306-4e53-420e-bd7c-31af611f6d8a
    list_template_filter=100,101
    ignore_system_lists=true

Script:

::

    title=item.title
    content=item.content
    created=item.created
    last_modified=item.modified
    url=item.url
    role=item.roles

Solución de problemas
=====================

Error de autenticación
----------------------

**Síntoma**: ``Authentication failed`` o ``Insufficient privileges``

**Puntos a verificar**:

1. Verificar que el ID de tenant, el ID de cliente y el secreto de cliente sean correctos
2. Verificar que los permisos de API necesarios estén otorgados en Azure Portal
3. Verificar que se haya otorgado el consentimiento del administrador
4. Verificar la fecha de vencimiento del secreto de cliente

Error de límite de tasa de la API
----------------------------------

**Síntoma**: ``429 Too Many Requests``

**Solución**:

1. Reducir ``number_of_threads`` (establecer en 1 o 2)
2. Aumentar el intervalo de rastreo
3. Establecer ``ignore_error=true`` para continuar el procesamiento

No se pueden obtener datos
--------------------------

**Síntoma**: El rastreo se completa correctamente pero hay 0 documentos

**Puntos a verificar**:

1. Verificar que los datos de destino existan
2. Verificar que los permisos de API estén configurados correctamente
3. Verificar la configuración del rastreador de unidades de usuario/grupo
4. Revisar los mensajes de error en los registros

Cómo verificar el ID de sitio de SharePoint
--------------------------------------------

Verificar con PowerShell:

::

    Connect-PnPOnline -Url "https://contoso.sharepoint.com/sites/yoursite" -Interactive
    Get-PnPSite | Select Id

O con Microsoft Graph API:

::

    GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/yoursite

Rastrear grandes volúmenes de datos
-------------------------------------

**Solución**:

1. Dividir en múltiples almacenes de datos (por sitio, por unidad, etc.)
2. Distribuir la carga mediante la configuración de programación
3. Ajustar ``number_of_threads`` para procesamiento paralelo
4. Rastrear únicamente carpetas o sitios específicos

Información de referencia
=========================

- :doc:`ds-overview` - Descripción general de conectores de almacén de datos
- :doc:`ds-sharepoint` - Conector de SharePoint Server (on-premises)
- :doc:`ds-gsuite` - Conector de Google Workspace
- :doc:`../../admin/dataconfig-guide` - Guía de configuración del almacén de datos
- `Microsoft Graph API <https://docs.microsoft.com/en-us/graph/>`_
- `Azure AD App Registration <https://docs.microsoft.com/en-us/azure/active-directory/develop/>`_
