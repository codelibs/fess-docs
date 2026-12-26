===================================================
Migración desde Elastic Enterprise Search o Kendra
===================================================

Introducción
============

Si utiliza Elastic Enterprise Search (App Search, Workplace Search o el rastreador web gestionado) o Amazon Kendra para la búsqueda en sitios web o la búsqueda interna, ambos proveedores han publicado cambios en la disponibilidad de estos productos.
Esta página está dirigida a quienes necesitan decidir adónde trasladar esa búsqueda y quieren saber qué puede asumir |Fess| y qué hay que volver a construir.
Enumera las fechas publicadas por los proveedores con enlaces a las fuentes, relaciona las partes de esos productos con las funciones equivalentes de |Fess| e indica el orden de trabajo para una migración.

Las afirmaciones sobre |Fess| corresponden a la versión 15.10.
La información de los proveedores se comprobó en diciembre de 2026 en las páginas que se enumeran en «Lo que han publicado los proveedores».
Las páginas de los proveedores pueden cambiar, así que vuelva a comprobarlas antes de decidir.
Esta página no clasifica los productos. Solo trata lo que hace |Fess| y lo que usted necesita volver a construir.

Lo que han publicado los proveedores
====================================

La siguiente tabla contiene únicamente lo que dice la página de cada proveedor.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Producto
     - Lo que dice la página del proveedor
   * - Elastic Enterprise Search
     - La línea de producto es Enterprise Search 8.x, que incluye App Search, Workplace Search, los rastreadores gestionados (App Search Web Crawler y Elastic Web Crawler) y los conectores gestionados. La fecha del aviso de retirada es el 15 de abril de 2025. Las versiones 8.x se mantienen hasta el 15 de enero de 2027 y cuentan con soporte hasta el 15 de julio de 2027. Elastic indica que no puede ofrecer soporte ampliado más allá del periodo de soporte oficial. Elastic recomienda Elasticsearch (Elastic Cloud Serverless o la versión 9.0 alojada) y, para los rastreadores gestionados, su Open Crawler autogestionado
   * - Amazon Kendra
     - AWS puso Amazon Kendra en modo de mantenimiento (Maintenance Mode) con efecto el 30 de junio de 2026, y el servicio está cerrado a nuevos clientes desde el 30 de julio de 2026. Durante el modo de mantenimiento el servicio sigue contando con soporte completo, con correcciones de errores y actualizaciones de seguridad para los clientes existentes, pero sin desarrollo de nuevas funciones. AWS recomienda Amazon Bedrock Managed Knowledge Base. Ni la página del cambio de disponibilidad ni la página del producto, que incluye un encabezado «End of Support Notice» sobre el aviso para nuevos clientes, indican una fecha de fin de soporte

Fuentes (última comprobación: diciembre de 2026):

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS documentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Amazon Kendra (AWS) <https://aws.amazon.com/kendra/>`__

|Fess| es un posible destino.
Las vías que recomiendan los proveedores siguen disponibles.
|Fess| es una opción si desea una búsqueda que usted mismo opere y cuyo código fuente sea público.

Qué cambia al migrar a |Fess|
=============================

- |Fess| es software de código abierto bajo la Apache License 2.0 que usted opera por su cuenta, junto con OpenSearch. |Fess| almacena su índice en OpenSearch; no utiliza Elasticsearch como motor de búsqueda
- |Fess| no importa un índice de Elasticsearch, un motor de App Search ni un índice de Kendra existentes. Usted vuelve a construir el índice, ya sea rastreando de nuevo los datos originales o registrando documentos mediante la API
- La configuración y la API son distintas. Los ajustes de rastreo, los ajustes de permisos y el código de cliente que llama a la API de búsqueda deben volver a escribirse para |Fess|
- Las funciones no se corresponden una a una. Ejecute |Fess| con sus propios documentos y consultas y compare los resultados, como se describe más abajo

Cómo se corresponden las partes
===============================

La tabla enumera las partes que nombran las páginas de los proveedores y la función de |Fess| que usaría para cada una.
Relaciona funciones, no equivalencia de características.

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - En Elastic Enterprise Search o Kendra
     - En |Fess|
     - Dónde leer más
   * - Rastreadores web (App Search Web Crawler, Elastic Web Crawler, Open Crawler)
     - Configuración de rastreo web en [Rastreador] > [Web]: URL de inicio, patrones de URL que se incluyen y se excluyen, y autenticación web (BASIC, DIGEST, NTLM y formulario)
     - :doc:`guide-04`
   * - Archivos y carpetas compartidas; Amazon S3 como origen de datos
     - Configuración de rastreo de archivos en [Rastreador] > [Sistema de archivos]. Se admiten las rutas ``file:``, ``smb:``, ``smb1:`` y ``ftp:``, y ``s3://`` y ``gcs://`` con los plugins ``fess-storage-s3`` y ``fess-storage-gcs``
     - :doc:`file-server-search`
   * - Conectores gestionados; conectores de orígenes de datos de Kendra
     - Plugins de almacén de datos (``fess-ds-*``). Consulte la lista en la sección siguiente
     - :doc:`datastore-basics`
   * - Índice de Kendra; motores y documentos de App Search
     - El índice que |Fess| crea y administra en OpenSearch, por lo que no es necesario diseñar un índice por motor. Use etiquetas para que los usuarios acoten los resultados por origen, y roles para controlar quién ve qué. Para atender a organizaciones distintas desde un único |Fess|, consulte el artículo sobre hosts virtuales
     - :doc:`guide-13`
   * - Documentos enviados mediante una API (por ejemplo, ``BatchPutDocument`` de Kendra)
     - ``PUT /api/admin/documents/bulk`` de la API de administración
     - :doc:`guide-11`
   * - API de búsqueda (Query y Retrieve de Kendra, búsqueda de App Search)
     - ``GET /api/v2/search``, que devuelve JSON. Los parámetros de la solicitud y los campos de la respuesta son distintos, por lo que hay que modificar el código de cliente
     - :doc:`guide-11`
   * - Facetas
     - Los parámetros ``facet.field`` y ``facet.query`` de ``/api/v2/search``
     - `API de búsqueda <https://fess.codelibs.org/es/stable/api/api-search.html>`__
   * - Sugerencias de consultas
     - ``GET /api/v2/suggest-words``. Las palabras proceden de los documentos rastreados, de los términos de búsqueda y de las palabras que registra un administrador
     - `API de sugerencias <https://fess.codelibs.org/es/stable/api/api-suggest.html>`__
   * - Sinónimos (el tesauro de Kendra)
     - El diccionario de sinónimos en [Sistema] > [Diccionario]. Los datos deben introducirse de nuevo en el formato de |Fess|
     - `Diccionario de Sinónimos <https://fess.codelibs.org/es/stable/admin/synonym-guide.html>`__
   * - Control de acceso por usuario y grupo
     - Roles, grupos y usuarios en las configuraciones de rastreo y en los documentos; LDAP y inicio de sesión único
     - :doc:`guide-05`, :doc:`guide-15`
   * - Respuestas generadas a partir de los resultados de búsqueda
     - Modo de búsqueda IA (experimental, desactivado de forma predeterminada). Consulte «Funciones de búsqueda IA» más abajo
     - :doc:`guide-19`

Orígenes de datos que |Fess| puede recopilar
--------------------------------------------

Además de los rastreos web y de archivos, para la versión 15.10 se publican los siguientes plugins de almacén de datos.
Si un origen que usa no está en esta lista, puede escribir un plugin de almacén de datos (:doc:`guide-17`) o registrar documentos mediante la API de administración.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Categoría
     - Plugin (destino)
   * - Almacenamiento en la nube
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams y otros)
   * - Colaboración
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (SharePoint Server local)
   * - Sistemas de desarrollo y de negocio
     - ``fess-ds-git`` (repositorios Git), ``fess-ds-salesforce`` (Salesforce)
   * - Datos
     - ``fess-ds-db`` (bases de datos accesibles mediante JDBC), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (volcados de Wikipedia)

Compare esta lista con los conectores que utiliza actualmente.
No dé por hecho que todos los conectores que usa hoy tienen aquí un equivalente, y lea la página de cada plugin que necesite para ver qué recopila.

Control de acceso
=================

|Fess| puede filtrar los resultados de búsqueda por rol.
Los documentos reciben permisos como ``{role}name``, ``{group}name`` o ``{user}name`` a partir del campo Permisos de una configuración de rastreo o de los datos que los registran, y una búsqueda devuelve solo los documentos cuyos permisos coinciden con el usuario que busca (un visitante que no ha iniciado sesión se trata como invitado).
Los roles, grupos y usuarios pueden proceder del propio |Fess|, de LDAP (incluido Active Directory) o del inicio de sesión único con OpenID Connect, SAML, SPNEGO (Kerberos) o Microsoft Entra ID.
Al rastrear archivos SMB o locales, los permisos de los archivos también pueden importarse como roles (consulte :doc:`file-server-search`); lo que se toma depende del sistema de archivos.

La forma en que se toman los permisos de un origen de datos depende del plugin de almacén de datos, y algunos plugins no importan ninguno.
En las pantallas de administración, el campo Permisos de una configuración nueva viene rellenado con ``{role}guest`` y, en muchos conectores y en el rastreo de archivos, los permisos importados se añaden a él en lugar de reemplazarlo, así que revise primero este campo.
Consulte la documentación de cada plugin que utilice y, antes de confiar en ello, haga pruebas tanto como usuario que ha iniciado sesión y no debe ver un documento como sin iniciar sesión.

Páginas de búsqueda y clientes
==============================

|Fess| proporciona una página de búsqueda generada por un tema, por lo que puede usarla tal cual o cambiar su aspecto.
Para conservar su propia aplicación o página de búsqueda del sitio, llame desde ella a ``/api/v2/search`` y a los demás puntos de conexión ``/api/v2`` relacionados.
``/api/v1`` y las API JSON anteriores solo están disponibles con los plugins ``fess-webapp-v1-api`` y ``fess-webapp-classic-api``.

Funciones de búsqueda IA
========================

El modo de búsqueda IA (RAG) y la búsqueda semántica son funciones experimentales y están desactivadas de forma predeterminada.
Pueden cambiar de forma incompatible o eliminarse en una versión futura (consulte `Funciones experimentales <https://fess.codelibs.org/es/stable/config/experimental-features.html>`__).
El modo de búsqueda IA necesita uno de los plugins ``fess-llm-ollama``, ``fess-llm-openai``, ``fess-llm-gemini`` o ``fess-llm-bedrock``, y la pregunta y el contenido de los documentos encontrados se envían al LLM que usted elija.
Consulte :doc:`guide-19` para el modo de búsqueda IA y :doc:`guide-18` para la búsqueda semántica.

Orden de trabajo
================

1. **Haga una lista de lo que utiliza hoy.** Anote los orígenes de datos, quién puede ver qué documentos, las páginas y aplicaciones que llaman a la API de búsqueda y las palabras que ha ajustado (sinónimos, sugerencias)
2. **Ponga en marcha** |Fess| **y rastree una parte de sus datos.** Siga :doc:`guide-02`
3. **Reconstruya la recopilación.** Cree configuraciones web, de archivos y de almacén de datos para cada origen y establezca la programación. Registre mediante la API de administración los documentos que proceden de sus propios sistemas
4. **Reconstruya los permisos.** Establezca permisos en cada configuración e inicie sesión como usuarios con distintos roles para comprobar qué ven
5. **Migre los clientes.** Cambie la aplicación o la página que llama a la antigua API de búsqueda para que llame a ``/api/v2/search``, o pase a la página de búsqueda de |Fess|
6. **Compare.** Ejecute en ambos sistemas las consultas que más escriben sus usuarios y compruebe los resultados. :doc:`guide-08` muestra cómo encontrar las búsquedas sin resultados y corregirlas con sinónimos y coincidencia de clave (Key Match)
7. **Cambie y retire.** Cambie el punto de entrada a |Fess|, conserve el sistema anterior hasta que esté satisfecho y después retírelo. Para Elastic Enterprise Search, planifique esto antes de la fecha de fin de soporte indicada más arriba

Compruebe lo siguiente antes de decidir la migración.

- Si los orígenes que utiliza están cubiertos por los rastreos y los plugins de almacén de datos de |Fess|, o pueden cubrirse con un plugin o con la API
- Si puede operar usted mismo |Fess| y OpenSearch (:doc:`guide-10` y :doc:`guide-14`)
- Si los permisos en los que se apoya pueden reproducirse en |Fess|

Para ver cómo se compara |Fess| con otros tipos de soluciones de búsqueda, lea :doc:`comparison`.

Referencias
===========

- `Enterprise Search FAQ (Elastic) <https://www.elastic.co/resources/search/enterprise-search-faq>`__
- `Elastic Product End of Life Dates <https://www.elastic.co/support/eol>`__
- `Amazon Kendra availability change (AWS documentation) <https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html>`__
- `Descripción general de los conectores de almacén de datos <https://fess.codelibs.org/es/stable/config/datastore/ds-overview.html>`__
- `Configuración de Búsqueda Basada en Roles <https://fess.codelibs.org/es/stable/config/security-role.html>`__
- `Descripción general de la API <https://fess.codelibs.org/es/stable/api/api-overview.html>`__
- `API de Documents <https://fess.codelibs.org/es/stable/api/admin/api-admin-documents.html>`__
- `Tipo de motor de búsqueda <https://fess.codelibs.org/es/stable/config/search-engine-type.html>`__
