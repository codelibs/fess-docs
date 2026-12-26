==============================================
Qué puede rastrear |Fess|: lista de conectores
==============================================

Introducción
============

Esta página enumera las fuentes que |Fess|, un servidor de búsqueda empresarial de código abierto bajo la Apache License 2.0, puede hacer buscables.
Para cada fuente, muestra qué se importa y si los permisos de la fuente vienen incluidos.
El contenido se basa en |Fess| 15.10, y los plugins que aquí se enumeran están publicados como versión 15.10.0.

|Fess| recopila el contenido de dos maneras.

- **Rastreo**: |Fess| sigue los enlaces de los sitios web y recorre los directorios de los servidores de archivos y del almacenamiento de objetos
- **Plugins de almacén de datos** (``fess-ds-*``): un plugin lee registros o archivos de un servicio a través de su API, de una base de datos o de un archivo

Compruebe los permisos antes de rastrear
========================================

Una configuración de rastreo nueva, ya sea web, de sistema de archivos o de almacén de datos, tiene ``{role}guest`` en **Permisos**.
Los usuarios que no han iniciado sesión tienen ese rol, así que, tal como está, pueden encontrar todos los documentos que registra la configuración, **incluidos los documentos que están restringidos en la fuente**.

Para limitar quién ve qué, haga una de las siguientes cosas antes del primer rastreo.

- Elimine ``{role}guest`` de **Permisos** e introduzca los grupos o roles que deban ver los documentos, o deje que los proporcionen los permisos de la fuente
- Active **Requiere inicio de sesión** en **Sistema** → **General**, de modo que nadie pueda buscar sin iniciar sesión. Los usuarios con sesión iniciada no tienen el rol ``guest`` salvo que se les asigne, así que solo ven los documentos de cuyos demás roles dispongan. Un documento cuyo único rol sea ``guest`` queda entonces oculto para ellos

Importar los permisos de una fuente es solo la mitad del trabajo: los usuarios que buscan deben tener en |Fess| los mismos nombres de usuario o de grupo, mediante LDAP, Active Directory o inicio de sesión único.
Los permisos se escriben en el índice cuando se rastrea un documento, por lo que un cambio en la fuente no tiene efecto en la búsqueda hasta que el documento se vuelve a rastrear.
El rol ``guest`` también se asigna al usuario integrado ``admin``, así que haga las pruebas con otros usuarios.

Sitios web, sistemas de archivos y almacenamiento de objetos
============================================================

Estas fuentes se rastrean desde **Rastreador** → **Web** o **Rastreador** → **Sistema de archivos**.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Fuente
     - Qué se importa
     - Permisos de la fuente
   * - `Sitios web (HTTP, HTTPS) <https://fess.codelibs.org/es/stable/admin/webconfig-guide.html>`__
     - Páginas y archivos a los que se llega siguiendo enlaces
     - No. Solo se aplican los **Permisos** de la configuración de rastreo
   * - `Recursos compartidos de Windows y NAS (SMB) <https://fess.codelibs.org/es/stable/admin/fileconfig-guide.html>`__
     - Archivos de las rutas ``smb://`` y ``smb1://``
     - Sí, de forma predeterminada: la lista de control de acceso (ACL) de cada archivo. Los permisos del recurso compartido no se leen
   * - `Directorios locales y montados <https://fess.codelibs.org/es/stable/admin/fileconfig-guide.html>`__
     - Archivos de las rutas ``file:`` del servidor |Fess|
     - Sí, de forma predeterminada: la ACL en Windows. En Linux, solo el propietario y el grupo del archivo, incluso cuando el grupo no tiene permiso de lectura; las ACL POSIX, incluidas las de un NAS montado, no se leen
   * - `Servidores FTP <https://fess.codelibs.org/es/stable/admin/fileconfig-guide.html>`__
     - Archivos de las rutas ``ftp://``
     - Sí, de forma predeterminada: el propietario y el grupo que devuelve el servidor, incluso cuando el grupo no tiene permiso de lectura
   * - `Amazon S3 y almacenamiento compatible con S3 <https://fess.codelibs.org/es/stable/admin/fileconfig-guide.html>`__
     - Objetos de las rutas ``s3://``, con el plugin ``fess-storage-s3``
     - No
   * - `Google Cloud Storage <https://fess.codelibs.org/es/stable/admin/fileconfig-guide.html>`__
     - Objetos de las rutas ``gcs://``, con el plugin ``fess-storage-gcs``
     - No

Los dos plugins de almacenamiento están incluidos en la imagen de Docker. Con los paquetes ZIP, RPM o DEB, instálelos primero.
Para más detalles sobre los servidores de archivos, consulte :doc:`file-server-search`.
Las páginas que generan su contenido con JavaScript necesitan el `plugin de rastreo Playwright <https://fess.codelibs.org/es/stable/config/crawler-advanced.html>`__.

Plugins de almacén de datos
===========================

Con los paquetes ZIP, RPM o DEB, los plugins de almacén de datos se añaden desde **Sistema** → **Plugin** (reinicie |Fess| después).
Con Docker, indíquelos en ``FESS_PLUGINS``, por ejemplo ``fess-ds-slack:15.10.0``, porque los plugins instalados desde la consola de administración se pierden al volver a crear el contenedor.
A continuación, cree una configuración en **Rastreador** → **Almacén de datos**.

En la última columna, **Sí** significa que el plugin lee los permisos de la fuente.
Salvo que se indique lo contrario, solo llegan a los documentos cuando el script de la configuración de almacén de datos los asigna a ``role``, tal como se muestra en esa columna.

.. list-table::
   :header-rows: 1
   :widths: 28 30 42

   * - Fuente y plugin
     - Qué se importa
     - Permisos de la fuente
   * - `Box <https://fess.codelibs.org/es/stable/config/datastore/ds-box.html>`__ (``fess-ds-box``)
     - Archivos de los usuarios de su empresa
     - Sí: las colaboraciones en archivos y carpetas. Asigne ``role=file.roles``
   * - `Dropbox <https://fess.codelibs.org/es/stable/config/datastore/ds-dropbox.html>`__ (``fess-ds-dropbox``)
     - Archivos y documentos de Dropbox Paper
     - En parte, para cuentas de equipo: los archivos de un miembro reciben a ese miembro. Los archivos de las carpetas de equipo reciben a **todos los miembros del equipo**, porque no se lee la pertenencia a la carpeta. El uso compartido de archivos concretos no se lee. Asigne ``role=file.roles`` o ``role=paper.roles``
   * - `Google Drive <https://fess.codelibs.org/es/stable/config/datastore/ds-gsuite.html>`__ (``fess-ds-gsuite``)
     - Archivos de Google Drive
     - Sí: el uso compartido de Drive. Compartir solo mediante enlace no da acceso. En las unidades compartidas, los permisos de las carpetas no se leen, por lo que un archivo de una carpeta con acceso limitado se trata como visible para todos los miembros de la unidad compartida. Asigne ``role=file.roles``
   * - `OneDrive <https://fess.codelibs.org/es/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Archivos de OneDrive y de otras unidades de Microsoft 365
     - Sí: los usuarios y grupos con acceso a cada archivo, además del propietario del OneDrive de un usuario. Todos los archivos de la unidad de un grupo de Microsoft 365 reciben además el grupo completo, incluso cuando el archivo está restringido a menos personas. Asigne ``role=file.roles``
   * - `Microsoft Teams <https://fess.codelibs.org/es/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Mensajes de canales y mensajes de un chat indicado con ``chat_id``
     - Sí: los miembros del canal o del chat. Asigne ``role=message.roles``
   * - `OneNote <https://fess.codelibs.org/es/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Blocs de notas de usuarios, grupos y sitios
     - En parte: el propietario de un bloc de notas de usuario o de grupo. Blocs de notas de sitios: no. Asigne ``role=notebook.roles``
   * - `SharePoint Online <https://fess.codelibs.org/es/stable/config/datastore/ds-microsoft365.html>`__ (``fess-ds-microsoft365``)
     - Elementos de lista y páginas. Las bibliotecas de documentos, como una sola entrada cada una (sus archivos los importa el almacén de datos de OneDrive)
     - Listas y páginas: no. Entradas de bibliotecas de documentos: los permisos de la raíz de la biblioteca, con ``role=doclib.roles``
   * - `SharePoint Server <https://fess.codelibs.org/es/stable/config/datastore/ds-sharepoint.html>`__ (``fess-ds-sharepoint``)
     - Archivos de bibliotecas de documentos, elementos de lista y datos adjuntos de un servidor local (on-premises)
     - Sí, se aplican sin necesidad de una entrada en el script: usuarios y grupos de SharePoint
   * - `Confluence y Jira <https://fess.codelibs.org/es/stable/config/datastore/ds-atlassian.html>`__ (``fess-ds-atlassian``)
     - Contenido de Confluence e incidencias de Jira (Cloud, Server, Data Center)
     - No
   * - `Slack <https://fess.codelibs.org/es/stable/config/datastore/ds-slack.html>`__ (``fess-ds-slack``)
     - Mensajes de canales y, opcionalmente, archivos. No los mensajes directos
     - Sí, cuando está habilitado: los miembros de los canales privados. Establezca ``include_private=true`` y ``permission_sync=true``, y asigne ``role=message.roles``. Sin ``permission_sync``, los mensajes de canales privados reciben solo los **Permisos** de la configuración
   * - `Notion <https://fess.codelibs.org/es/stable/config/datastore/ds-notion.html>`__ (``fess-ds-notion``)
     - Páginas y filas de bases de datos compartidas con la integración
     - No: la API de Notion no los expone
   * - `Backlog <https://fess.codelibs.org/es/stable/config/datastore/ds-backlog.html>`__ (``fess-ds-backlog``)
     - Incidencias, páginas de Wiki, documentos y archivos
     - Sí: los miembros del proyecto. Asigne ``role=backlog.roles``
   * - `Repositorios Git <https://fess.codelibs.org/es/stable/config/datastore/ds-git.html>`__ (``fess-ds-git``)
     - Archivos de un repositorio
     - No
   * - `Salesforce <https://fess.codelibs.org/es/stable/config/datastore/ds-salesforce.html>`__ (``fess-ds-salesforce``)
     - Objetos estándar y personalizados
     - No
   * - `Bases de datos <https://fess.codelibs.org/es/stable/config/datastore/ds-database.html>`__ (``fess-ds-db``)
     - Filas que devuelve su consulta SQL, a través de JDBC
     - No de forma automática: su script puede asignar ``role`` a partir de una columna
   * - `Archivos CSV <https://fess.codelibs.org/es/stable/config/datastore/ds-csv.html>`__ (``fess-ds-csv``)
     - Filas de archivos CSV
     - No de forma automática: su script puede asignar ``role`` a partir de una columna
   * - `Archivos JSON <https://fess.codelibs.org/es/stable/config/datastore/ds-json.html>`__ (``fess-ds-json``)
     - Registros de archivos JSON y JSON Lines del servidor
     - No de forma automática: su script puede asignar ``role`` a partir de un campo
   * - `Wikipedia <https://fess.codelibs.org/es/stable/config/datastore/ds-wikipedia.html>`__ (``fess-ds-wikipedia``)
     - Páginas de volcados de Wikipedia y de otros sitios MediaWiki
     - No

Recuerde que los **Permisos** de la configuración normalmente se añaden a los roles tomados de la fuente, así que un ``{role}guest`` que se deje ahí hace que esos documentos sean visibles para los usuarios que no han iniciado sesión.
Google Drive, Dropbox, las bases de datos, los archivos CSV y los archivos JSON se comportan de otra manera cuando se asigna ``role``: el valor del script sustituye al campo **Permisos**.
Para las bases de datos, los archivos CSV y los archivos JSON, el valor debe ser una cadena de rol como ``1alice`` (usuario), ``2sales`` (grupo) o ``Rguest``, no un nombre sin más.
Cada plugin tiene sus propias condiciones, como la forma de los nombres de usuario y lo que ocurre con los enlaces compartidos. Lea su página de configuración y haga pruebas con un usuario que no deba ver un documento.

Si su fuente no aparece en la lista
===================================

Puede escribir un plugin de almacén de datos (:doc:`guide-17`) o registrar documentos mediante la API (:doc:`guide-11`).

Próximos pasos
==============

- Cómo funcionan los ajustes, los scripts, las etiquetas y la programación de los almacenes de datos: :doc:`datastore-basics`
- Restringir los resultados por usuario y grupo: :doc:`guide-05`
- Ejecutar |Fess| donde no hay acceso a Internet: :doc:`self-hosted-offline-search`
