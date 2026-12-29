=============================================================================
Compatibilidad de los conectores: permisos, rastreo incremental y eliminación
=============================================================================

Esta página muestra cómo tratan los conectores de almacén de datos de |Fess| 15.11 los permisos del origen, el rastreo incremental y las eliminaciones.
Para los parámetros y las condiciones detalladas, siga el nombre del conector en las tablas hasta su página.

El campo "Permisos" y role=
===========================

- Los permisos del campo "Permisos" de la configuración del almacén de datos pasan a ser los permisos de los documentos que indexa esa configuración.
  Una configuración nueva viene rellenada con ``{role}guest``, que muestra los documentos en las búsquedas de usuarios no autenticados.
- Para aplicar los permisos del origen, añada al script una línea ``role=`` (por ejemplo, ``role=file.roles``).
  Con ``role=``, el documento recibe el valor de esa línea en lugar del valor del campo "Permisos".
- Donde la columna "Campo Permisos" indica "Se combina", el conector añade el valor del campo "Permisos" a los permisos del origen.
  Para restringir solo según el origen, borre ``{role}guest``. Si lo deja, los documentos privados en el origen también aparecen en las búsquedas de usuarios no autenticados.
- Donde indica "Se sustituye", el campo "Permisos" no se utiliza una vez definido ``role=``.
- Sin una línea ``role=``, solo se utiliza el campo "Permisos" (excepto en los conectores con la variable "Automática").
- Los nombres de usuario y de grupo deben coincidir con los nombres y grupos de los usuarios que inician sesión en |Fess|.

Permisos del origen
===================

Estos conectores pueden aplicar a los documentos los permisos del origen.

.. list-table::
   :header-rows: 1
   :widths: 16 16 30 28 10

   * - Conector
     - Variable
     - Se refleja
     - No se refleja
     - Campo Permisos
   * - :doc:`Box <ds-box>`

       `Issues <https://github.com/codelibs/fess-ds-box/issues>`__
     - ``file.roles``
     - Propietario y colaboradores del archivo y de sus carpetas superiores (aceptados, salvo quienes solo suben archivos). Con ``company_shared_link_role``, también los enlaces compartidos de la empresa
     - Expansión de los miembros de los grupos, nombres de grupo (los grupos se identifican por ID e inicio de sesión), enlaces compartidos que no sean de la empresa
     - Se combina
   * - :doc:`Dropbox <ds-dropbox>`

       `Issues <https://github.com/codelibs/fess-ds-dropbox/issues>`__
     - ``file.roles``, ``paper.roles``
     - Archivos de un miembro: ese miembro. Carpetas de equipo: los miembros de la carpeta (grupos expandidos) de forma predeterminada, o todo el equipo con ``use_team_folder_members=false``. ``basic_plan``: solo ``default_permissions``
     - Enlaces y ajustes de uso compartido, restricciones de subcarpetas dentro de una carpeta de equipo, usuarios ajenos al equipo
     - Se sustituye
   * - :doc:`Google Drive <ds-gsuite>`

       `Issues <https://github.com/codelibs/fess-ds-gsuite/issues>`__
     - ``file.roles``
     - Propietarios, usuarios, grupos (dirección de correo), dominios y acceso público localizable por búsqueda (invitado). Un archivo sin permisos recibe ``default_permissions`` o no se indexa si no está definido. Un archivo de Mi unidad que ningún usuario rastreado puede compartir recibe solo sus propietarios y los usuarios rastreados que lo listaron
     - Expansión de los miembros de los grupos, uso compartido que solo abre quien tiene el enlace
     - Se sustituye
   * - :doc:`OneDrive <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``file.roles``
     - Usuarios y grupos de cada archivo, propietario de la unidad (en una unidad de grupo, el grupo recibe todos los archivos), enlaces de la organización (grupo ``EVERYONE_IN_TENANT``)
     - Grupos de sitio de SharePoint, enlaces anónimos, permisos concedidos a aplicaciones
     - Se combina
   * - :doc:`OneNote <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``notebook.roles``
     - El usuario o grupo propietario del bloc de notas. Blocs de sitio: solo ``default_permissions``
     - Ajustes de uso compartido de blocs y secciones
     - Se combina
   * - :doc:`Teams <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``message.roles``
     - Miembros del canal (en un canal compartido, incluidos los de los equipos con los que se comparte). Con ``chat_id``, los miembros del chat que pueden ver todo el historial indexado
     - Permisos propios de los archivos adjuntos (se usan los del mensaje)
     - Se combina
   * - :doc:`Bibliotecas de documentos de SharePoint <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``doclib.roles``
     - Usuarios y grupos de la raíz de la biblioteca (se indexa la información de la biblioteca)
     - Grupos de sitio de SharePoint
     - Se combina
   * - :doc:`Listas y páginas de SharePoint <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``item.roles``, ``page.roles``
     - Solo lo indicado en ``default_permissions``
     - Permisos definidos en sitios, listas, elementos y páginas
     - Se combina
   * - :doc:`Correo de Outlook <ds-microsoft365>`

       `Issues <https://github.com/codelibs/fess-ds-microsoft365/issues>`__
     - ``mail.roles``
     - El propietario del buzón
     - Delegados y uso compartido de carpetas. El rastreo se interrumpe si se configura un permiso de invitado
     - Se combina
   * - :doc:`SharePoint Server <ds-sharepoint>`

       `Issues <https://github.com/codelibs/fess-ds-sharepoint/issues>`__
     - Automática (no requiere ``role=``)
     - Usuarios y grupos de cada elemento de lista y archivo (los grupos de SharePoint se expanden). También los niveles de permiso personalizados que incluyen «Ver elementos»
     - Asignaciones cuyo nivel de permiso no permite leer elementos (como solo el acceso limitado), notificaciones distintas de Windows y ``membership``
     - Se combina
   * - :doc:`Slack <ds-slack>`

       `Issues <https://github.com/codelibs/fess-ds-slack/issues>`__
     - ``message.roles``

       Requiere ``permission_sync=true``
     - Miembros de los canales privados (dirección de correo). Los canales privados se rastrean con ``include_private=true``
     - Miembros de los canales públicos (solo reciben el campo "Permisos" y ``default_permissions``), grupos de usuarios, miembros sin dirección de correo
     - Se combina
   * - :doc:`Confluence y Jira <ds-atlassian>`

       `Issues <https://github.com/codelibs/fess-ds-atlassian/issues>`__
     - ``issue.roles``, ``content.roles``

       Experimental; Confluence solo en Cloud
     - Jira: el permiso para explorar el proyecto (en Cloud, también los niveles de seguridad). Confluence Cloud: el permiso de visualización del espacio y las restricciones de visualización
     - Todos los permisos si no se usa ``issue.roles`` ni ``content.roles``; los permisos de Confluence Data Center; roles de espacio y acceso anónimo; en Jira, las concesiones a campos personalizados y clientes del portal. No se indexan las incidencias con nivel de seguridad de Data Center ni las de proyectos gestionados por el equipo
     - Se combina
   * - :doc:`Backlog <ds-backlog>`

       `Issues <https://github.com/codelibs/fess-ds-backlog/issues>`__
     - ``backlog.roles``
     - Miembros del proyecto (dirección de correo e ID de usuario)
     - Restricciones de incidencias o páginas wiki concretas, permisos por función, administradores que no son miembros
     - Se combina
   * - :doc:`kintone <ds-kintone>`

       `Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__
     - ``kintone.roles``
     - Permisos de la aplicación y miembros de espacios privados (grupos y organizaciones expandidos a usuarios)
     - Permisos de registro (una aplicación que los tiene no se indexa), permisos de campo (esos campos no se indexan), restricciones de grupos de aplicaciones
     - Se combina
   * - :doc:`ServiceNow <ds-servicenow>`

       `Issues <https://github.com/codelibs/fess-ds-servicenow/issues>`__
     - ``servicenow.roles``
     - Criterios de usuario de bases de conocimiento y artículos (usuarios, grupos, roles)
     - Criterios con scripts, empresa, ubicación o departamento, el campo ``roles`` de un artículo, bloques de conocimiento (esos artículos no se indexan), ACL y reglas de negocio
     - Se combina
   * - :doc:`GitHub <ds-github>`

       `Issues <https://github.com/codelibs/fess-ds-github/issues>`__
     - ``github.roles``
     - Colaboradores que pueden leer el repositorio (como usuarios)
     - Nombres de equipos y organizaciones como roles (el acceso a través de equipos y organizaciones se refleja expandido a usuarios), restricciones de SSO y de direcciones IP
     - Se combina
   * - :doc:`GitLab <ds-gitlab>`

       `Issues <https://github.com/codelibs/fess-ds-gitlab/issues>`__
     - ``gitlab.roles``
     - Miembros del proyecto (como usuarios). Las incidencias confidenciales y las notas internas no se indexan
     - Nombres de grupos como roles (los miembros a través de grupos se reflejan expandidos a usuarios), restricciones que GitLab comprueba en cada acceso, como las de direcciones IP
     - Se combina
   * - :doc:`Redmine <ds-redmine>`

       `Issues <https://github.com/codelibs/fess-ds-redmine/issues>`__
     - ``redmine.roles``
     - Miembros del proyecto (grupos expandidos), visibilidad de las peticiones y peticiones privadas. Las notas privadas no se indexan
     - Restricciones de tipo de petición de los roles (un rol restringido se trata como si viera todos los tipos), roles de no miembros y de usuarios anónimos
     - Se combina
   * - :doc:`JSON <ds-json>`

       `Issues <https://github.com/codelibs/fess-ds-json/issues>`__
     - ``json.roles``
     - Nombres de usuario y de grupo del registro, señalados por ``role.user_pointer`` y ``role.group_pointer`` (añada ``role=json.roles``, que la plantilla no incluye)
     - Entradas de denegación, expansión de los miembros de los grupos
     - Se combina
   * - :doc:`CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Cualquier columna (``role=<columna>``)
     - El valor de la columna tal cual, con la forma ``1<usuario>``, ``2<grupo>`` o ``R<rol>`` (divida varios valores en una matriz en el script)
     - Sin conversión de valores (un documento con valor vacío no aparece en las búsquedas)
     - Se sustituye
   * - :doc:`Base de datos <ds-database>`

       `Issues <https://github.com/codelibs/fess-ds-db/issues>`__
     - Cualquier columna (``role=<columna>``)
     - El valor de la columna tal cual, con la forma ``1<usuario>``, ``2<grupo>`` o ``R<rol>`` (divida varios valores en una matriz en el script)
     - Sin conversión de valores (un documento con valor vacío no aparece en las búsquedas)
     - Se sustituye
   * - :doc:`Lista CSV <ds-csv>`

       `Issues <https://github.com/codelibs/fess-ds-csv/issues>`__
     - Automática (no requiere ``role=``)
     - La ACL del archivo rastreado (archivo, SMB, FTP)
     - Permisos de URL HTTP y S3 (solo el campo "Permisos"), ``role=`` en el script
     - Se combina

Los siguientes conectores no aplican los permisos del origen, por lo que los documentos reciben el valor del campo "Permisos". Indique en ese campo quién puede verlos.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Conector
     - No se refleja
   * - :doc:`Notion <ds-notion>`

       `Issues <https://github.com/codelibs/fess-ds-notion/issues>`__
     - Ajustes de uso compartido de las páginas
   * - :doc:`Git <ds-git>`

       `Issues <https://github.com/codelibs/fess-ds-git/issues>`__
     - Derechos de acceso del repositorio
   * - :doc:`Salesforce <ds-salesforce>`

       `Issues <https://github.com/codelibs/fess-ds-salesforce/issues>`__
     - Reglas de uso compartido, permisos de objetos y campos
   * - :doc:`Wikipedia <ds-wikipedia>`

       `Issues <https://github.com/codelibs/fess-ds-wikipedia/issues>`__
     - Nada (los archivos de volcado no contienen información de permisos)

Rastreo incremental y eliminación
=================================

"Caducidad" y "Al terminar con éxito" significan en la tabla lo siguiente.

- **Caducidad**: cada documento tiene una fecha de caducidad ("Eliminar documentos anteriores" en la configuración general, 3 días de forma predeterminada), que cada nuevo rastreo renueva.
  Un documento eliminado en el origen, o que ya no se puede leer, no se renueva y se elimina cuando caduca.
- **Al terminar con éxito**: el conector define ``keep_expires_docs=false``, y un rastreo con éxito elimina los documentos que no ha leído.

En 15.11, un rastreo que falla o se detiene no elimina los documentos que no ha leído. Un cambio de permisos se aplica cuando el documento se vuelve a rastrear.

.. list-table::
   :header-rows: 1
   :widths: 28 16 42 14

   * - Conector
     - Rastreo incremental
     - Cómo se reflejan la eliminación y la revocación
     - Experimental
   * - :doc:`Confluence y Jira <ds-atlassian>`
     - No (lee todo)
     - Al terminar con éxito si algún valor del script usa ``issue.roles`` o ``content.roles``; en caso contrario, caducidad
     - —
   * - :doc:`Box <ds-box>`, :doc:`Dropbox <ds-dropbox>`, :doc:`Microsoft 365 (salvo Outlook) <ds-microsoft365>`, :doc:`SharePoint Server <ds-sharepoint>`, :doc:`Slack <ds-slack>`, :doc:`Salesforce <ds-salesforce>`, :doc:`Base de datos <ds-database>`, :doc:`CSV <ds-csv>`, :doc:`Wikipedia <ds-wikipedia>`
     - No (lee todo)
     - Caducidad
     - —
   * - :doc:`Notion <ds-notion>`, :doc:`Backlog <ds-backlog>`
     - No (lee todo)
     - Caducidad
     - Experimental
   * - :doc:`Correo de Outlook <ds-microsoft365>`
     - No (lee todo)
     - Al terminar con éxito
     - Experimental
   * - :doc:`kintone <ds-kintone>`, :doc:`ServiceNow <ds-servicenow>`, :doc:`GitHub <ds-github>`, :doc:`GitLab <ds-gitlab>`, :doc:`Redmine <ds-redmine>`
     - No (lee todo)
     - Al terminar con éxito si ``role=`` en el script usa la variable de permisos del conector; en caso contrario, caducidad
     - Experimental
   * - :doc:`JSON <ds-json>`
     - No (lee todo)
     - Al terminar con éxito si ``urls`` es el único origen y se usa ``role=json.roles``; en caso contrario, caducidad
     - —
   * - :doc:`Google Drive <ds-gsuite>`
     - Sí, con ``incremental=true``
     - En el rastreo incremental, la eliminación y el envío a la papelera se aplican en el siguiente rastreo, y los documentos no caducan. Los cambios de permisos de carpetas superiores y similares se aplican en el recorrido completo periódico (``full_walk_interval_hours``, 23 horas de forma predeterminada). Un archivo cuyos permisos no dan ningún resultado, o cuyos propios permisos Drive se niega a listar, se elimina del índice cuando se rastrea, también en un rastreo completo. Los documentos permanecen en el índice cuando se quita una unidad compartida; una ejecución con ``incremental=false`` los elimina. También permanecen cuando se le deniegan a la cuenta de rastreo los permisos de una unidad compartida y no se ha definido ``default_permissions``. Sin rastreo incremental: caducidad
     - —
   * - :doc:`Git <ds-git>`
     - Sí (diferencia con el commit anterior)
     - Los archivos eliminados o renombrados se quitan en el siguiente rastreo (requiere ``base_url``). Los documentos no caducan
     - —
   * - :doc:`Lista CSV <ds-csv>`
     - Procesa las URL indicadas en las filas del CSV (``create``, ``modify``, ``delete``)
     - Se elimina con una fila ``delete``. Con ``delete_processed_file=true`` (predeterminado), los documentos no tienen fecha de caducidad y permanecen hasta que una fila ``delete`` los elimina, salvo que se defina ``time_to_live`` o que el script establezca ``expires``. Con ``delete_processed_file=false``: caducidad
     - —

Un conector con "Caducidad" también elimina documentos al terminar con éxito si añade el parámetro ``keep_expires_docs=false``.
Sin embargo, si el rastreo de un conector termina con éxito aunque algunos elementos no se hayan podido leer, también se eliminan sus documentos.
Rastree con una frecuencia menor que el plazo de caducidad.

Solicitudes de funciones
========================

Si necesita algo que no aparece como compatible, como un permiso que no se refleja o el rastreo incremental, abra una solicitud de función en el repositorio mediante el enlace "Issues" de las tablas.
