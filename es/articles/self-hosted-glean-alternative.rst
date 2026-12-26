===============================
Alternativa autoalojada a Glean
===============================

Introducción
============

Esta página está dirigida a quienes buscan una alternativa a Glean que puedan alojar y operar por su cuenta.
|Fess| es un servidor de búsqueda empresarial de código abierto bajo la Apache License 2.0.
Esta página muestra lo que dicen las propias páginas de Glean, qué funciones de |Fess| cubren las mismas necesidades y qué no ofrece |Fess|.

Las afirmaciones sobre |Fess| corresponden a la versión 15.10.
La información sobre Glean se comprobó en diciembre de 2026 en las páginas que se enumeran en «Referencias».
Las páginas de los proveedores pueden cambiar, así que vuelva a comprobarlas antes de decidir.
Esta página no clasifica los productos. Glean es una marca comercial de su propietario, y el proyecto |Fess| no está afiliado a Glean.

Lo que dicen las páginas de Glean
=================================

La siguiente tabla contiene únicamente lo que dicen las propias páginas de Glean.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Aspecto
     - Lo que dicen las páginas de Glean
   * - Despliegue
     - Hay dos modelos. Con «Glean Hosted», Glean ejecuta el servicio en GCP. Con «Customer Hosted», se ejecuta en el propio entorno de GCP o AWS del cliente, y Glean sigue operándolo como servicio gestionado
   * - Conectores
     - 275+ conectores listos para usar, además de otras formas de añadir fuentes, como conectores personalizados y servidores MCP
   * - Permisos
     - Los conectores obtienen los permisos de cada fuente, y los resultados de búsqueda respetan los permisos establecidos en la aplicación conectada
   * - LLM
     - Modelos de proveedores como OpenAI, Google, Anthropic y Amazon, con su propia clave o con la clave de Glean. La disponibilidad depende del despliegue

En qué se diferencia |Fess|
===========================

- |Fess| es un software que usted instala y opera por su cuenta, junto con OpenSearch. Se ejecuta en sus propios servidores o en su propia cuenta en la nube, con Docker, en Linux (ZIP, RPM, DEB) o en Windows (ZIP)
- El código fuente es público y no hay costes de licencia. Los costes son los servidores y el esfuerzo de operación
- El índice se guarda en el OpenSearch que usted opera. Si usa un servicio externo de LLM o de embeddings, las preguntas y el contenido de los documentos se envían a ese servicio

Cómo se corresponden las partes
===============================

La tabla relaciona funciones, no indica equivalencia de características.

.. list-table::
   :header-rows: 1
   :widths: 24 54 22

   * - Necesidad
     - En |Fess|
     - Dónde leer más
   * - Sitios web y servidores de archivos
     - Rastreos web y de archivos (HTTP/HTTPS, ``file``, ``smb``, ``smb1``, ``ftp``), y ``s3://`` y ``gcs://`` con los plugins de almacenamiento
     - :doc:`file-server-search`
   * - SaaS y bases de datos
     - Plugins de almacén de datos (``fess-ds-*``), enumerados más abajo
     - :doc:`datastore-basics`
   * - Resultados según los permisos
     - Roles, grupos y usuarios, con LDAP e inicio de sesión único (OpenID Connect, SAML, SPNEGO, Microsoft Entra ID)
     - :doc:`guide-05`, :doc:`guide-15`
   * - Respuestas generadas a partir de los resultados de búsqueda
     - Modo de búsqueda con IA (RAG) con Ollama, OpenAI, Gemini o Amazon Bedrock. Función experimental, desactivada de forma predeterminada
     - :doc:`guide-19`
   * - Búsqueda desde agentes de IA
     - El plugin de servidor MCP (``fess-webapp-mcp``) permite que los agentes de IA busquen en |Fess|
     - :doc:`guide-20`
   * - Página de búsqueda y API
     - Una página de búsqueda basada en un tema y la API ``/api/v2``
     - :doc:`guide-11`

Para 15.10 están publicados los siguientes plugins de almacén de datos.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Categoría
     - Plugin (destino)
   * - Almacenamiento en la nube
     - ``fess-ds-box`` (Box), ``fess-ds-dropbox`` (Dropbox), ``fess-ds-gsuite`` (Google Drive), ``fess-ds-microsoft365`` (OneDrive, SharePoint Online, Teams, etc.)
   * - Colaboración
     - ``fess-ds-atlassian`` (Confluence, Jira), ``fess-ds-slack`` (Slack), ``fess-ds-notion`` (Notion), ``fess-ds-backlog`` (Backlog), ``fess-ds-sharepoint`` (SharePoint Server local)
   * - Desarrollo y sistemas de negocio
     - ``fess-ds-git`` (repositorios Git), ``fess-ds-salesforce`` (Salesforce)
   * - Datos
     - ``fess-ds-db`` (bases de datos accesibles mediante JDBC), ``fess-ds-csv`` (CSV), ``fess-ds-json`` (JSON), ``fess-ds-wikipedia`` (volcados de Wikipedia)

Qué no ofrece |Fess|
====================

Compruebe estos puntos antes de elegir |Fess| como sustituto.

- **La misma variedad de conectores.** La lista anterior es mucho más corta que la que indica Glean. Para una fuente que no figure en la lista, se escribe un plugin de almacén de datos (:doc:`guide-17`) o se registran los documentos mediante la API de administración
- **Un creador de agentes.** |Fess| ofrece búsqueda y el modo de búsqueda con IA. No crea ni ejecuta flujos de trabajo empresariales como agentes
- **Consultas en vivo a las fuentes.** |Fess| busca en el índice que ha construido, por lo que los cambios aparecen después del siguiente rastreo
- **Un servicio que el proyecto opere por usted.** Usted opera |Fess| y OpenSearch. El soporte comercial figura en `Soporte comercial <https://fess.codelibs.org/es/support-services.html>`__
- **Asignación automática de permisos para todas las fuentes.** La forma en que se toman los permisos depende del plugin de almacén de datos, y algunos plugins no importan ninguno. El campo Permisos de una configuración nueva viene rellenado con ``{role}guest``, así que revíselo y haga pruebas con un usuario que no deba ver un documento

Cuándo |Fess| es una opción
===========================

|Fess| es una opción cuando se cumple lo siguiente.

- Quiere operar usted mismo el sistema de búsqueda y mantener el índice en su propio entorno
- Sus datos están principalmente en sitios web y servidores de archivos, o en fuentes que cubren los plugins de almacén de datos
- Necesita la búsqueda en sí, con las respuestas generadas como complemento opcional

Un producto gestionado es más adecuado cuando necesita muchos conectores SaaS y funciones de agentes sin desarrollo, y quiere dejar la operación en manos del proveedor.

Pruébelo con sus propios datos
==============================

Inicie |Fess| con Docker siguiendo :doc:`guide-02`, rastree una parte de sus datos y compruebe lo siguiente.

- Si se han indexado los documentos que espera
- Si las palabras que buscan sus usuarios muestran arriba los documentos correctos
- Si un usuario sin permiso no puede encontrar los documentos restringidos

Para ver cómo se compara |Fess| con otros tipos de soluciones de búsqueda, lea :doc:`comparison`.

Referencias
===========

- `Glean deployment models <https://docs.glean.com/get-started/prepare/about-deployment>`__
- `About Glean connectors <https://docs.glean.com/connectors/about>`__
- `Glean connectors <https://www.glean.com/platform/connectors>`__
- `LLMs in Glean <https://docs.glean.com/administration/llms>`__
- `Descripción general de los conectores de almacén de datos <https://fess.codelibs.org/es/stable/config/datastore/ds-overview.html>`__
- `Configuración de Búsqueda Basada en Roles <https://fess.codelibs.org/es/stable/config/security-role.html>`__
- `Funciones experimentales <https://fess.codelibs.org/es/stable/config/experimental-features.html>`__
