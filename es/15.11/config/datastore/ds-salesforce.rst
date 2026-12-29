==================================
Conector Salesforce
==================================

.. note::

   ``auth_type=oauth_client_credentials`` es experimental. No se ha comprobado con una organización de Salesforce (:doc:`../experimental-features`).

Descripción general
===================

El conector Salesforce proporciona la funcionalidad para obtener datos de objetos de Salesforce
(objetos estándar, objetos personalizados) y registrarlos en el índice de |Fess|.

Esta funcionalidad requiere el plugin ``fess-ds-salesforce``.

Objetos compatibles
===================

- **Objetos estándar**: objetos estándar predefinidos (Account, Contact, Lead, Opportunity, Case, Solution, etc.). El conjunto de objetos estándar es fijo y todos ellos se recuperan en cada rastreo.
- **Objetos personalizados**: objetos definidos por el usuario y especificados mediante el parámetro ``custom`` (objetos cuyos nombres de API terminan en ``__c``).

.. note::

   Los objetos estándar se rastrean siempre en su totalidad (no es posible seleccionar individualmente cuáles se rastrean). Para excluir objetos no deseados, utilice el filtrado por URL mediante ``include_pattern`` / ``exclude_pattern``.

Lista de objetos estándar
-------------------------

Los siguientes objetos estándar se rastrean. El "Nombre de objeto" es el identificador que se usa en el mapeo de campos (p. ej. ``<NombreObjeto>.title``); ``object.type`` es el valor del tipo de objeto al que puede hacer referencia en los scripts.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - Nombre de objeto
     - ``object.type``
     - Descripción
   * - ``ACCOUNT``
     - ``Account``
     - Account
   * - ``CONTACT``
     - ``Contact``
     - Contact
   * - ``LEAD``
     - ``Lead``
     - Lead
   * - ``OPPORTUNITY``
     - ``Opportunity``
     - Opportunity
   * - ``CASE``
     - ``Case``
     - Case
   * - ``SOLUTION``
     - ``Solution``
     - Solution
   * - ``CONTRACT``
     - ``Contract``
     - Contract
   * - ``ORDER``
     - ``Order``
     - Order
   * - ``CAMPAIGN``
     - ``Campaign``
     - Campaign
   * - ``PRODUCT2``
     - ``Product2``
     - Product
   * - ``PRICEBOOK2``
     - ``Pricebook2``
     - Price Book
   * - ``ASSET``
     - ``Asset``
     - Asset
   * - ``ASSET_RELATIONSHIP``
     - ``AssetRelationship``
     - Asset Relationship
   * - ``TASK``
     - ``Task``
     - Task
   * - ``USER``
     - ``User``
     - User
   * - ``COLLABORATION_GROUP``
     - ``CollaborationGroup``
     - Chatter Group
   * - ``IDEA``
     - ``Idea``
     - Idea
   * - ``RECOMMENDATION``
     - ``Recommendation``
     - Recommendation
   * - ``QUICK_TEXT``
     - ``QuickText``
     - Quick Text
   * - ``MACRO``
     - ``Macro``
     - Macro
   * - ``LIST_EMAIL``
     - ``ListEmail``
     - List Email
   * - ``IMAGE``
     - ``Image``
     - Image
   * - ``DAND_B_COMPANY``
     - ``DandBCompany``
     - D&B Company

Requisitos previos
==================

1. Es necesario instalar el plugin
2. Es necesario crear en Salesforce una aplicación cliente externa (External Client App) o una aplicación conectada (Connected App)
3. Es necesario configurar la autenticación OAuth
4. Se requiere acceso de lectura a los objetos

Instalación del plugin
----------------------

Instale desde la pantalla de administración en "Sistema" -> "Plugin".

O consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración
=============

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo
   * - Nombre
     - Salesforce CRM
   * - Nombre del manejador
     - SalesforceDataStore
   * - Habilitado
     - Activado

Configuración de parámetros
---------------------------

Autenticación OAuth Token (recomendada):

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true
    custom=FessObj,CustomProduct
    FessObj.title=Name
    FessObj.contents=Name,Description__c
    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c

Autenticación OAuth Client Credentials:

::

    base_url=https://MyDomainName.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9...
    client_secret=...
    number_of_threads=1
    ignore_error=true

Autenticación OAuth Password (Salesforce la va a retirar):

.. warning::

   Salesforce retira el flujo de nombre de usuario y contraseña de OAuth 2.0 para las aplicaciones conectadas el 20 de febrero de 2027, y las aplicaciones cliente externas no lo admiten.
   Cambie a ``oauth_client_credentials`` u ``oauth_token``.

::

    base_url=https://login.salesforce.com
    auth_type=oauth_password
    username=admin@example.com
    password=YourPassword
    client_id=3MVG9...
    client_secret=1234567890ABCDEF
    security_token=AbCdEfGhIjKlMnOpQrSt
    number_of_threads=1
    ignore_error=true

Lista de parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``base_url``
     - Para oauth_client_credentials
     - URL de Salesforce (predeterminado: ``https://login.salesforce.com``; Sandbox: ``https://test.salesforce.com``). Con ``oauth_client_credentials``, indique la URL de Mi dominio (My Domain) de la organización; estas dos URL no se admiten
   * - ``auth_type``
     - Sí
     - Tipo de autenticación (``oauth_client_credentials``, ``oauth_token`` u ``oauth_password``)
   * - ``username``
     - Para oauth_token y oauth_password
     - Nombre de usuario de Salesforce
   * - ``password``
     - Para oauth_password
     - Contraseña de Salesforce
   * - ``client_id``
     - Sí
     - Consumer Key de la aplicación cliente externa o conectada
   * - ``private_key``
     - Para oauth_token
     - Clave privada (formato PEM, saltos de línea como ``\n``)
   * - ``client_secret``
     - Para oauth_client_credentials y oauth_password
     - Consumer Secret de la aplicación cliente externa o conectada
   * - ``security_token``
     - Para oauth_password
     - Token de seguridad del usuario
   * - ``number_of_threads``
     - No
     - Número de hilos de procesamiento paralelo (predeterminado: 1)
   * - ``ignore_error``
     - No
     - Qué hacer cuando falla un lote o una consulta del estado de un lote (predeterminado: true). Con ``true``, se omite ese objeto, se registra una URL fallida (``SalesforceDataStore:<nombre del objeto>``) y el rastreo continúa; con ``false``, se detiene de inmediato. En ambos casos el rastreo falla y los documentos de rastreos anteriores no se eliminan como obsoletos (los que tienen fecha de caducidad siguen caducando). Un lote que Salesforce marca como ``NotProcessed`` se trata como fallido
   * - ``custom``
     - No
     - Nombres de objetos personalizados (separados por comas)
   * - ``include_pattern``
     - No
     - Patrón de inclusión del filtro URL (regex)
   * - ``exclude_pattern``
     - No
     - Patrón de exclusión del filtro URL (regex)
   * - ``refresh_token_interval``
     - No
     - Intervalo de actualización del token en segundos para ``oauth_client_credentials`` y ``oauth_token`` (predeterminado: 3540). Debe ser menor que el tiempo de espera de sesión configurado en Salesforce
   * - ``proxy_host``
     - No
     - Nombre del host del proxy HTTP
   * - ``proxy_port``
     - Si proxy_host está configurado
     - Número de puerto del proxy HTTP
   * - ``connection_timeout``
     - No
     - Tiempo de espera de conexión de cada solicitud a Salesforce en milisegundos (predeterminado: 20000, 0: sin límite)
   * - ``read_timeout``
     - No
     - Tiempo de espera de lectura de cada solicitud a Salesforce en milisegundos (predeterminado: 0, sin límite). Una solicitud que agota el tiempo de espera omite ese objeto o aborta el rastreo. En ambos casos el rastreo falla y los documentos de rastreos anteriores no se eliminan como obsoletos
   * - ``<objeto>.title``
     - No
     - Nombre del campo a usar para el título
   * - ``<objeto>.contents``
     - No
     - Nombres de campos a usar para el contenido (separados por comas)
   * - ``<objeto>.descriptions``
     - No
     - Nombres de campos para descripción (separados por comas)
   * - ``<objeto>.thumbnail``
     - No
     - Nombre del campo para miniatura

Configuración de scripts
------------------------

::

    title="[" + object.type + "] " + object.title
    digest=object.description
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Campos disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Descripción
   * - ``object.type``
     - Tipo del objeto (ej: Case, User, Solution)
   * - ``object.title``
     - Nombre del objeto
   * - ``object.description``
     - Descripción del objeto
   * - ``object.content``
     - Contenido de texto del objeto
   * - ``object.id``
     - ID del objeto
   * - ``object.content_length``
     - Longitud del contenido
   * - ``object.created``
     - Fecha y hora de creación
   * - ``object.last_modified``
     - Fecha y hora de última modificación
   * - ``object.url``
     - URL del objeto
   * - ``object.thumbnail``
     - URL de la miniatura

Los scripts también pueden leer los parámetros del almacén de datos, excepto ``password``, ``security_token``, ``client_secret`` y ``private_key``.

Configuración de aplicación conectada de Salesforce
===================================================

1. Crear aplicación conectada
-----------------------------

En Salesforce Setup:

1. Abrir "Application Manager"
2. Hacer clic en "New Connected App"
3. Ingresar información básica:

   - Nombre de aplicación conectada: |Fess| Crawler
   - Nombre de API: Fess_Crawler
   - Email de contacto: your-email@example.com

4. Marcar "Enable OAuth Settings"

.. note::

   Desde Spring '26, Salesforce restringe la creación de nuevas aplicaciones conectadas y recomienda las aplicaciones cliente externas. Las aplicaciones conectadas existentes se pueden seguir usando.

2. Configuración de autenticación OAuth Token (recomendada)
-----------------------------------------------------------

En configuración OAuth:

1. Marcar "Use digital signatures"
2. Subir el certificado (crear según los pasos a continuación)
3. OAuth Scopes seleccionados:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

4. Hacer clic en "Save"
5. Copiar el Consumer Key

Creación del certificado:

::

    # Generar clave privada
    openssl genrsa -out private_key.pem 2048

    # Generar certificado
    openssl req -new -x509 -key private_key.pem -out certificate.crt -days 365

    # Verificar clave privada
    cat private_key.pem

Suba el certificado (certificate.crt) a Salesforce y
configure el contenido de la clave privada (private_key.pem) en los parámetros.

3. Configuración de autenticación OAuth Client Credentials
----------------------------------------------------------

En una aplicación cliente externa o una aplicación conectada:

1. Agregar el OAuth Scope "Manage user data via APIs (api)"
2. Habilitar el flujo de credenciales de cliente (Client Credentials Flow)
3. Establecer el usuario de ejecución ("Run As"). El rastreo lee Salesforce como este usuario, así que concédale acceso a los objetos que se van a indexar
4. Copiar Consumer Key y Consumer Secret

Indique en ``base_url`` la URL de Mi dominio de la organización (consulte "My Domain" en Setup). Este flujo no admite ``https://login.salesforce.com`` ni ``https://test.salesforce.com``.

4. Configuración de autenticación OAuth Password
------------------------------------------------

En configuración OAuth:

1. URL de callback: ``https://localhost`` (no se usa pero es requerido)
2. OAuth Scopes seleccionados:

   - Full access (full)
   - Perform requests on your behalf at any time (refresh_token, offline_access)

3. Hacer clic en "Save"
4. Copiar Consumer Key y Consumer Secret

Obtener el token de seguridad:

1. Abrir configuración personal en Salesforce
2. Hacer clic en "Reset My Security Token"
3. Copiar el token enviado por email

5. Aprobación de aplicación conectada
-------------------------------------

En "Manage" -> "Manage Connected Apps":

1. Seleccionar la aplicación conectada creada
2. Hacer clic en "Edit"
3. Cambiar "Permitted Users" a "Admin approved users are pre-authorized"
4. Asignar perfiles o conjuntos de permisos

Configuración de objetos personalizados
=======================================

Rastreo de objetos personalizados
---------------------------------

Especifique los nombres de objetos personalizados en el parámetro ``custom``:

::

    custom=FessObj,CustomProduct,ProjectTask

Mapeo de campos para cada objeto:

::

    FessObj.title=Name
    FessObj.contents=Name,Description__c,Notes__c

    CustomProduct.title=Product_Name__c
    CustomProduct.contents=Product_Name__c,Product_Description__c,Specifications__c

    ProjectTask.title=Task_Name__c
    ProjectTask.contents=Task_Name__c,Task_Description__c

Reglas de mapeo de campos
~~~~~~~~~~~~~~~~~~~~~~~~~

- ``<nombre_objeto>.title`` - Campo a usar para el título (campo único)
- ``<nombre_objeto>.contents`` - Campos a usar para el contenido (múltiples separados por comas)
- ``<nombre_objeto>.descriptions`` - Campos a usar para la descripción (múltiples separados por comas)
- ``<nombre_objeto>.thumbnail`` - Campo a usar para la miniatura (campo único)

Los nombres de campo no distinguen mayúsculas de minúsculas. Un campo que es ``null`` o que el registro no tiene (por ejemplo, un campo de relación como ``Owner.Name``) queda vacío.

.. note::

   En el mapeo de campos de objetos estándar, el nombre de objeto usa UPPER_SNAKE_CASE
   (el valor de la columna "Nombre de objeto" de la sección `Lista de objetos estándar`_)
   (p. ej. ``ACCOUNT.title=Name``, ``DAND_B_COMPANY.title=Name``).
   Para objetos personalizados, se usa el nombre de referencia de la API tal cual (p. ej. ``Product__c.title=Name``).

Ejemplos de uso
===============

Rastreo de objetos estándar
---------------------------

Parámetros:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=1
    ignore_error=true

Script:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    digest=object.description
    created=object.created
    timestamp=object.last_modified
    url=object.url

Rastreo de objetos personalizados
---------------------------------

Parámetros:

::

    base_url=https://login.salesforce.com
    auth_type=oauth_token
    username=admin@example.com
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n
    number_of_threads=2
    ignore_error=true
    custom=Product__c,Contract__c
    Product__c.title=Name
    Product__c.contents=Name,Description__c,Category__c
    Contract__c.title=Contract_Name__c
    Contract__c.contents=Contract_Name__c,Terms__c,Notes__c

Script:

::

    title="[" + object.type + "] " + object.title
    content=object.content
    created=object.created
    timestamp=object.last_modified
    url=object.url

Rastreo de entorno Sandbox
--------------------------

Parámetros:

::

    base_url=https://MyDomainName--SandboxName.sandbox.my.salesforce.com
    auth_type=oauth_client_credentials
    client_id=3MVG9A2kN3Bn17hvOLkjEo7GFdC...
    client_secret=1234567890ABCDEF1234567890ABCDEF
    number_of_threads=1
    ignore_error=true

Script:

::

    title="[SANDBOX] [" + object.type + "] " + object.title
    content=object.content
    timestamp=object.last_modified
    url=object.url

Solución de problemas
=====================

Error de autenticación
----------------------

**Síntoma**: ``Authentication failed`` o ``invalid_grant``

**Verificaciones**:

1. Para autenticación OAuth Token:

   - Verificar que el Consumer Key sea correcto
   - Verificar que la clave privada esté copiada correctamente (saltos de línea como ``\n``)
   - Confirmar que el certificado esté subido a Salesforce
   - Verificar que el nombre de usuario sea correcto

2. Para autenticación OAuth Password:

   - Verificar que Consumer Key y Consumer Secret sean correctos
   - Verificar que el token de seguridad sea correcto
   - Confirmar que la contraseña y el token de seguridad no estén concatenados (configurar por separado)

3. Para autenticación OAuth Client Credentials:

   - Verificar que ``base_url`` sea la URL de Mi dominio de la organización
   - Confirmar que el flujo de credenciales de cliente esté habilitado y que haya un usuario "Run As"
   - Verificar que Consumer Key y Consumer Secret sean correctos

4. Común:

   - Verificar que base_url sea correcta (entorno de producción o Sandbox)
   - Confirmar que la aplicación conectada esté aprobada

No se obtienen objetos
----------------------

**Síntoma**: El rastreo tiene éxito pero hay 0 objetos

**Verificaciones**:

1. Confirmar que el usuario tiene permisos de lectura en los objetos
2. Para objetos personalizados, verificar que el nombre del objeto sea correcto (API Name)
3. Verificar que el mapeo de campos sea correcto
4. Revisar los mensajes de error en el registro

Nombre de objeto personalizado
------------------------------

Verificar el API Name del objeto personalizado:

1. Abrir "Object Manager" en Salesforce Setup
2. Seleccionar el objeto personalizado
3. Copiar el "API Name" (generalmente termina en ``__c``)

Ejemplo:

- Label: Product
- API Name: Product__c (usar este)

Verificación de nombres de campo
--------------------------------

Verificar el API Name del campo personalizado:

1. Abrir "Fields & Relationships" del objeto
2. Seleccionar el campo personalizado
3. Copiar el "Field Name" (generalmente termina en ``__c``)

Ejemplo:

- Field Label: Product Description
- Field Name: Product_Description__c (usar este)

Límite de tasa de API
---------------------

**Síntoma**: ``REQUEST_LIMIT_EXCEEDED``

**Solución**:

1. Reducir ``number_of_threads`` (configurar a 1)
2. Aumentar el intervalo de rastreo
3. Verificar el uso de la API de Salesforce
4. Comprar límite de API adicional si es necesario

Gran volumen de datos
---------------------

**Síntoma**: El rastreo tarda mucho tiempo o se agota el tiempo de espera

**Solución**:

1. Dividir objetos en múltiples almacenes de datos
2. Ajustar ``number_of_threads`` (aproximadamente 2-4)
3. Distribuir el horario de rastreo
4. Mapear solo los campos necesarios

Error de formato de clave privada
---------------------------------

**Síntoma**: ``Invalid private key format``

**Solución**:

Verificar que los saltos de línea en la clave privada sean correctamente ``\n``:

::

    # Formato correcto
    private_key=-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQE...\n-----END PRIVATE KEY-----\n

    # Formato incorrecto (contiene saltos de línea reales)
    private_key=-----BEGIN PRIVATE KEY-----
    MIIEvgIBADANBgkqhkiG9w0BAQE...
    -----END PRIVATE KEY-----

Información de referencia
=========================

- :doc:`ds-overview` - Descripción general de conectores de almacén de datos
- :doc:`ds-database` - Conector de base de datos
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- `Salesforce REST API <https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/>`_
- `Salesforce OAuth 2.0 JWT Bearer Flow <https://help.salesforce.com/s/articleView?id=sf.remoteaccess_oauth_jwt_flow.htm>`_
- `Salesforce OAuth 2.0 Client Credentials Flow <https://help.salesforce.com/s/articleView?id=xcloud.remoteaccess_oauth_client_credentials_flow.htm&type=5>`_
- `Salesforce Connected Apps <https://help.salesforce.com/s/articleView?id=sf.connected_app_overview.htm>`_
