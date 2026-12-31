=======
General
=======

Descripción general
===================

En esta página de administración, puede gestionar la configuración de |Fess|.
Puede cambiar varias configuraciones de |Fess| sin necesidad de reiniciarlo.
La configuración se divide en pestañas (Sistema, Rastreador, Registro, Sugerir, LDAP, OpenID Connect, SAML, SPNEGO, Entra ID, Mostrar notificación, Notificación y Almacenamiento). Las pestañas se guardan juntas con el botón [Actualizar] situado en la parte inferior del formulario.

Contenido de la configuración
==============================

Sistema
-------

|image0|

Respuesta JSON
::::::::::::::

Especifique si desea habilitar la API JSON.

Requiere inicio de sesión
:::::::::::::::::::::::::

Especifique si desea hacer que el inicio de sesión sea obligatorio para la función de búsqueda.

Mostrar enlace de inicio de sesión
:::::::::::::::::::::::::::::::::::

Configure si desea mostrar el enlace a la página de inicio de sesión en la pantalla de búsqueda.

Contraer resultados duplicados
:::::::::::::::::::::::::::::::

Indica según qué criterio se contraen los resultados de búsqueda. Una búsqueda contraída devuelve un resultado por cada grupo de documentos.

* ``Ninguno``: los resultados no se contraen.
* ``Contenido similar``: los documentos de contenido similar (casi duplicados) se contraen en un solo resultado.
* ``Mismo host``: los documentos de un mismo host se contraen en un solo resultado.

El ajuste (``result.collapsed``) y la API de administración los expresan como ``none``, ``minhash`` y ``host``. De los valores del antiguo interruptor de activación, ``true`` y ``on`` se leen como ``minhash`` y ``false`` como ``none``.

Si ``search_engine.type`` es ``vanilla`` o ``aws``, no se ofrece «Contenido similar» y un valor ``minhash`` almacenado se trata como ``none``. «Mismo host» no necesita plugins, por lo que se puede seleccionar (consulte :doc:`../config/search-engine-type`).

Al contraer por «Mismo host», el número de resultados y el número de páginas cuentan los hosts, no los documentos.

Mostrar miniatura
::::::::::::::::::

Configure si desea habilitar la visualización de miniaturas.

Propiedad del sistema
:::::::::::::::::::::::

Configure las propiedades del sistema de |Fess|.
Especifique en formato ``key=value``, una por línea.

ID de medición de Google Analytics 4
::::::::::::::::::::::::::::::::::::

Especifique el ID de medición de Google Analytics 4 (``G-XXXXXXXXXX``).
Mientras haya un ID configurado, las páginas de búsqueda cargan la etiqueta de Google y envían a Google los términos de búsqueda y los ID de los documentos pulsados.
Deje vacíos tanto este campo como el ID de contenedor de Google Tag Manager para no enviar nada.

ID de contenedor de Google Tag Manager
::::::::::::::::::::::::::::::::::::::

Especifique el ID de contenedor de Google Tag Manager (``GTM-XXXXXXX``).
Se aplica lo mismo que para el ID de medición de Google Analytics 4: mientras haya un ID configurado, las páginas de búsqueda cargan la etiqueta de Google.

Valor de etiqueta por defecto
:::::::::::::::::::::::::::::

Describa el valor de etiqueta que se agregará a las condiciones de búsqueda de forma predeterminada.
Si especifica por rol o grupo, añada "role:" o "group:" como en "role:admin=label1".

Valor de ordenación por defecto
::::::::::::::::::::::::::::::::

Describa el valor de ordenación que se agregará a las condiciones de búsqueda de forma predeterminada.
Si especifica por rol o grupo, añada "role:" o "group:" como en "role:admin=content_length.desc".

Host virtual
::::::::::::

Configure el host virtual.
Para más detalles, consulte :doc:`Host virtual en la guía de configuración <../config/security-virtual-host>`.

Respuesta de palabras populares
::::::::::::::::::::::::::::::::

Especifique si desea habilitar la API de palabras populares.

Codificación de archivo CSV
:::::::::::::::::::::::::::

Especifique la codificación de los archivos CSV que se descargarán.

Añadir parámetro de búsqueda
::::::::::::::::::::::::::::

Habilite esto si desea pasar parámetros a la visualización de resultados de búsqueda.

Proxy de archivos de búsqueda
:::::::::::::::::::::::::::::

Especifique si desea habilitar el proxy de archivos para los resultados de búsqueda.

Usar la configuración regional del navegador
::::::::::::::::::::::::::::::::::::::::::::

Si está activada, una búsqueda cuya solicitud no incluye el parámetro ``lang`` busca también en los campos de idioma correspondientes al idioma del navegador, como ``title_ja``. Está activada de forma predeterminada.
Si está desactivada, una búsqueda de este tipo no busca en ningún campo de idioma. No afecta a las sugerencias.
Si se define ``query.default.languages``, ese valor tiene prioridad (consulte :doc:`../config/search-advanced`).

Tipo de SSO
:::::::::::

Especifique el tipo de inicio de sesión único (Single Sign-On).

- **Ninguno**: No usar SSO
- **OpenID Connect**: Usar OpenID Connect (requiere el plugin ``fess-sso-oidc``)
- **SAML**: Usar SAML (requiere el plugin ``fess-sso-saml``)
- **SPNEGO**: Usar SPNEGO (requiere el plugin ``fess-sso-spnego``)
- **Entra ID**: Usar Microsoft Entra ID (requiere el plugin ``fess-sso-entraid``)

Configuración del tema
::::::::::::::::::::::

Especifique la configuración que se pasa al tema, un ``key=value`` por línea. |Fess| no la interpreta: el tema define las claves y su significado (consulte :ref:`theme-settings`). La configuración llega al tema como ``theme_settings`` en la API de la interfaz de búsqueda (``GET /api/v2/ui/config``).

- Una clave empieza por una letra o un dígito y se compone de letras, dígitos, guiones bajos, puntos y guiones (hasta 64 caracteres). No se pueden usar ``__proto__``, ``constructor`` ni ``prototype``.
- Un valor tiene como máximo 1000 caracteres y no contiene caracteres de control.
- Se pueden guardar como máximo 100 ajustes. Si una clave aparece en varias líneas, prevalece la última.
- Una línea que incumpla estas reglas, o más de 100 ajustes, se rechaza al guardar. Si guarda con el campo vacío, se eliminan los ajustes.
- Un cambio surte efecto sin reiniciar |Fess|.

.. warning::

   Los valores son visibles para todos los usuarios de la interfaz de búsqueda. No introduzca secretos como contraseñas. Cuando "Requiere inicio de sesión" está habilitado, no se pasa nada a los usuarios que no han iniciado sesión.

Rastreador
----------

|image1|

Comprobar fecha de última modificación
:::::::::::::::::::::::::::::::::::::::

Habilite esto para realizar rastreo diferencial.

Para las URL HTTP/HTTPS, cuando el ``Last-Modified`` de la respuesta HEAD no permite decidir (no hay
fecha de modificación en el índice, la respuesta HEAD no tiene ``Last-Modified`` o el HEAD devuelve un
estado distinto de 200/404/410), el GET se envía como GET condicional con ``If-None-Match`` (el ``ETag``
indexado) y/o ``If-Modified-Since``. Una página que responde ``304 Not Modified`` se trata como una
página sin cambios y no se vuelve a obtener. Para obtener todo de nuevo, por ejemplo tras cambiar la
configuración de rastreo, desactive esta opción durante un rastreo.

Cuando una página HTTP/HTTPS cuyo documento está en el índice responde ``404`` o ``410`` a la solicitud HEAD o al GET, el documento se elimina del índice y la URL no se registra como URL de fallo. Un ``404`` o ``410`` de una URL que no tiene documento en el índice se sigue registrando como URL de fallo. Con esta opción desactivada, un ``404`` o ``410`` no elimina el documento.

Una página cuyo ``Last-Modified`` de la respuesta HEAD es igual o anterior a la fecha de última modificación registrada en el índice se considera sin cambios y no se vuelve a obtener. Si el servidor ha devuelto alguna vez un ``Last-Modified`` más reciente que la fecha real de modificación (por ejemplo, la hora de la respuesta), ese valor queda registrado en el índice y, a partir de entonces, no se detectan las modificaciones cuyo ``Last-Modified`` siga siendo igual o anterior a ese valor. La fecha de caducidad de un documento considerado sin cambios se prolonga en cada rastreo. Por ello, mientras se siga rastreando, el documento no se vuelve a obtener aunque venza el plazo determinado por «Eliminar documentos anteriores». Para que se refleje el cambio, elimine el documento del índice y vuelva a rastrear, o desactive esta opción durante un rastreo.

Configuración de rastreadores simultáneos
::::::::::::::::::::::::::::::::::::::::::

Especifique el número de configuraciones de rastreo que se ejecutarán simultáneamente.

Agente de usuario (User Agent)
::::::::::::::::::::::::::::::

Especifique el nombre del agente de usuario utilizado por el rastreador.

Eliminar documentos anteriores
:::::::::::::::::::::::::::::::

Especifique el período de validez de los documentos en días. Un documento registrado o actualizado por un rastreo caduca esa cantidad de días después del inicio del rastreo, y la validez de un documento que vuelve a encontrarse en el siguiente rastreo se prolonga. El trabajo Doc Purger del programador de trabajos (se ejecuta cada minuto de forma predeterminada) elimina del índice los documentos caducados.

El valor predeterminado es ``3`` y los valores permitidos van de ``-1`` a ``1000``. Con ``-1`` no se establece caducidad en los documentos registrados o actualizados por rastreos posteriores (una caducidad ya establecida no se prolonga).

Tipos de error a ignorar
:::::::::::::::::::::::::

Las URL de fallo que excedan el umbral se excluyen del rastreo, pero los nombres de excepción especificados aquí seguirán siendo objeto de rastreo incluso si exceden el umbral de URL de fallo.

Umbral de recuento de fallos
::::::::::::::::::::::::::::

Si un documento objeto de rastreo se registra en las URL de fallo al menos tantas veces como el número especificado aquí, se excluirá del próximo rastreo.

Registro
--------

|image2|

Registro de búsqueda
::::::::::::::::::::

Especifique si desea habilitar el registro de búsquedas.

Registro de usuario
:::::::::::::::::::

Especifique si desea habilitar el registro de usuarios.

Registro de favoritos
:::::::::::::::::::::

Especifique si desea habilitar el registro de favoritos.

Eliminar registros de búsqueda anteriores
::::::::::::::::::::::::::::::::::::::::::

Elimina los registros de búsqueda anteriores al número de días especificado. El valor predeterminado es ``-1``; con ``-1`` los registros no se eliminan y se conservan indefinidamente.
Los registros de clics, de favoritos y de chat también se eliminan con este mismo número de días.

Eliminar registros de trabajos anteriores
::::::::::::::::::::::::::::::::::::::::::

Elimina los registros de trabajo anteriores al número de días especificado. El valor predeterminado es ``-1``; con ``-1`` no se eliminan.

Eliminar registros de usuarios anteriores
::::::::::::::::::::::::::::::::::::::::::

Elimina los registros de usuario anteriores al número de días especificado. El valor predeterminado es ``-1``; con ``-1`` no se eliminan.

Nombre del bot para eliminar registros
:::::::::::::::::::::::::::::::::::::::

Especifique los nombres de bots que se excluirán de los registros de búsqueda.

Nivel de registro
:::::::::::::::::

Especifique el nivel de registro para fess.log.

Sugerir
-------

|image3|

Sugerir por término de búsqueda
::::::::::::::::::::::::::::::::

Especifique si desea generar candidatos de sugerencia a partir de los registros de búsqueda.

Sugerir por documentos
::::::::::::::::::::::

Especifique si desea generar candidatos de sugerencia a partir de los documentos indexados.

Eliminar información de sugerencias anterior
:::::::::::::::::::::::::::::::::::::::::::::

Elimina los datos de sugerencias anteriores al número de días especificado.

LDAP
----

|image4|

URL de LDAP
:::::::::::

Especifique la URL del servidor LDAP.

DN base
:::::::

Especifique el nombre distinguido base para iniciar sesión en la pantalla de búsqueda.

DN de enlace
::::::::::::

Especifique el DN de enlace del administrador.

Contraseña
::::::::::

Especifique la contraseña del DN de enlace.

DN de usuario
:::::::::::::

Especifique el nombre distinguido del usuario.

Filtro de cuenta
::::::::::::::::

Especifique el Common Name o uid del usuario.

Filtro de grupo
:::::::::::::::

Especifique las condiciones de filtro para los grupos que desea obtener.

Atributo memberOf
:::::::::::::::::

Especifique el nombre del atributo memberOf disponible en el servidor LDAP.
Para Active Directory, es memberOf.
Para otros servidores LDAP, puede ser isMemberOf.

Autenticación de seguridad (Security Authentication)
::::::::::::::::::::::::::::::::::::::::::::::::::::

Especifique el método de autenticación de seguridad LDAP (ej.: simple).

Fábrica de contexto inicial (Initial Context Factory)
:::::::::::::::::::::::::::::::::::::::::::::::::::::

Especifique la clase de fábrica de contexto inicial LDAP (ej.: com.sun.jndi.ldap.LdapCtxFactory).

OpenID Connect
--------------

|image5|

ID de cliente
:::::::::::::

Especifique el ID de cliente del proveedor de OpenID Connect.

Secreto de cliente
::::::::::::::::::

Especifique el secreto de cliente del proveedor de OpenID Connect.

URL del servidor de autorización
:::::::::::::::::::::::::::::::::

Especifique la URL del servidor de autorización para OpenID Connect.

URL del servidor de tokens
::::::::::::::::::::::::::

Especifique la URL del servidor de tokens para OpenID Connect.

URL de redirección
::::::::::::::::::

Especifique la URL de redirección para OpenID Connect.

Ámbito (Scope)
::::::::::::::

Especifique el ámbito (scope) para OpenID Connect.

URL base
::::::::

Especifique la URL base para OpenID Connect.

Grupos por defecto
::::::::::::::::::

Especifique los grupos por defecto que se asignarán a los usuarios durante la autenticación OpenID Connect.

Roles por defecto
:::::::::::::::::

Especifique los roles por defecto que se asignarán a los usuarios durante la autenticación OpenID Connect.

SAML
----

|image6|

ID de entidad del IdP (IdP Entity ID)
:::::::::::::::::::::::::::::::::::::

Especifique el ID de entidad del IdP (Identity Provider).

URL SSO del IdP (IdP SSO URL)
:::::::::::::::::::::::::::::

Especifique la URL del servicio de inicio de sesión único del IdP.

URL SLO del IdP (IdP SLO URL)
:::::::::::::::::::::::::::::

Especifique la URL del servicio de cierre de sesión único del IdP.

Certificado X.509 del IdP
:::::::::::::::::::::::::

Especifique el certificado de clave pública X.509 para la verificación de firma de aserción SAML del IdP.
Especifique solo el contenido codificado en Base64 sin las líneas ``-----BEGIN CERTIFICATE-----`` y ``-----END CERTIFICATE-----``.

URL base del SP
:::::::::::::::

Especifique la URL base del proveedor de servicios SAML.

ID de entidad del SP (SP Entity ID)
:::::::::::::::::::::::::::::::::::

Especifique el ID de entidad del SP (Service Provider).
Se configura automáticamente cuando se establece la ``URL base del SP``.

URL ACS del SP (SP ACS URL)
:::::::::::::::::::::::::::

Especifique la URL del Assertion Consumer Service (ACS) que recibe las aserciones SAML.
Se configura automáticamente cuando se establece la ``URL base del SP``.

URL SLO del SP (SP SLO URL)
:::::::::::::::::::::::::::

Especifique la URL del servicio de cierre de sesión único del SP.
Se configura automáticamente cuando se establece la ``URL base del SP``.

Formato NameID del SP
:::::::::::::::::::::

Especifique el formato NameID utilizado en las aserciones SAML.

Nombre del atributo de grupo
::::::::::::::::::::::::::::

Especifique el nombre del atributo para obtener grupos de la respuesta SAML.

Nombre del atributo de rol
::::::::::::::::::::::::::

Especifique el nombre del atributo para obtener roles de la respuesta SAML.

Grupos por defecto
::::::::::::::::::

Especifique los grupos por defecto que se asignarán a los usuarios durante la autenticación SAML.

Roles por defecto
:::::::::::::::::

Especifique los roles por defecto que se asignarán a los usuarios durante la autenticación SAML.

SPNEGO
------

|image7|

.. note::
   La configuración de SPNEGO se comparte a nivel de proceso dentro de la biblioteca subyacente, por lo que es necesario reiniciar |Fess| para aplicar los cambios.

Configuración Krb5
:::::::::::::::::::

Especifique la ruta al archivo de configuración de Kerberos 5.

Configuración de inicio de sesión
::::::::::::::::::::::::::::::::::

Especifique la ruta al archivo de configuración de inicio de sesión JAAS (Java Authentication and Authorization Service).

Módulo de cliente de inicio de sesión
::::::::::::::::::::::::::::::::::::::

Especifique el nombre del módulo de inicio de sesión del cliente JAAS.

Módulo de servidor de inicio de sesión
:::::::::::::::::::::::::::::::::::::::

Especifique el nombre del módulo de inicio de sesión del servidor JAAS.

Nombre de usuario de preautenticación
::::::::::::::::::::::::::::::::::::::

Especifique el nombre de usuario para la preautenticación SPNEGO.
Si el nombre de usuario y la contraseña se dejan vacíos, se habilita el inicio de sesión del servidor basado en keytab.

Contraseña de preautenticación
:::::::::::::::::::::::::::::::

Especifique la contraseña para la preautenticación SPNEGO.

Permitir autenticación Basic
::::::::::::::::::::::::::::

Especifique si desea permitir la autenticación básica como alternativa.

Permitir autenticación Basic no segura
::::::::::::::::::::::::::::::::::::::

Especifique si desea permitir la autenticación básica a través de conexiones no seguras (HTTP).
Esto está deshabilitado de forma predeterminada para evitar que las credenciales se envíen en texto claro (la autenticación básica sigue estando disponible en las conexiones HTTPS).

Solicitud NTLM (Prompt NTLM)
::::::::::::::::::::::::::::

Especifique si desea habilitar la solicitud NTLM.

Permitir localhost
::::::::::::::::::

Especifique si desea permitir el acceso desde localhost.
Esto está deshabilitado de forma predeterminada por motivos de seguridad, ya que si se habilita, las solicitudes desde el mismo host se autentican como el usuario del sistema operativo del servidor sin verificación Kerberos.

Permitir delegación
:::::::::::::::::::

Especifique si desea permitir la delegación Kerberos.

Dominios de autenticación permitidos
::::::::::::::::::::::::::::::::::::

Especifique los dominios (realms) Kerberos que se aceptan además del dominio del servidor, separados por comas.
Para más detalles, consulte :doc:`../config/sso-spnego`.

Nivel de registro
:::::::::::::::::

Especifique el nivel de salida de registro para la autenticación SPNEGO como valor numérico de 0 a 7.
Si se deja vacío o se establece un valor no numérico, el nivel de registro se detecta automáticamente.

Entra ID
--------

|image8|

Inquilino (ID o dominio)
::::::::::::::::::::::::

Especifique el ID de inquilino o dominio para Microsoft Entra ID.

Autoridad (Authority)
:::::::::::::::::::::

Especifique la URL de autoridad para Microsoft Entra ID.

ID de cliente
:::::::::::::

Especifique el ID de aplicación (cliente) para Microsoft Entra ID.

Secreto de cliente
::::::::::::::::::

Especifique el secreto de cliente para Microsoft Entra ID.

URL de respuesta
::::::::::::::::

Especifique la URL de respuesta (redirección) para Microsoft Entra ID.

Modo de respuesta
:::::::::::::::::

Especifique cómo se devuelve la respuesta de autorización: ``query`` o ``form_post``. El valor predeterminado es ``query``.
Para conocer las condiciones en las que funciona ``form_post``, consulte :doc:`../config/sso-entraid`.

TTL de estado (State TTL)
:::::::::::::::::::::::::

Especifique el tiempo de vida (TTL) del estado de autenticación.

Campos de permisos
::::::::::::::::::

Especifique los campos para obtener información de permisos de Entra ID.

Grupos por defecto
::::::::::::::::::

Especifique los grupos por defecto que se asignarán a los usuarios durante la autenticación Entra ID.

Roles por defecto
:::::::::::::::::

Especifique los roles por defecto que se asignarán a los usuarios durante la autenticación Entra ID.

Usar servicios de dominio
:::::::::::::::::::::::::

Especifique si desea utilizar el servicio de dominio de Entra ID.

Mostrar notificación
--------------------

|image9|

.. note::

   Los avisos aceptan HTML. Cuando un tema de búsqueda muestra un aviso, solo se conservan las etiquetas y los atributos de una lista de permitidos: se eliminan los elementos ``<script>`` y ``<style>``, ``<iframe>``, los atributos de controladores de eventos como ``onclick`` y los enlaces ``javascript:``, y cualquier otra etiqueta fuera de la lista, como ``<form>``, pierde su marcado pero conserva su texto. Dado que el HTML se muestra a todos los visitantes de la página, permita editar estos campos únicamente a administradores de confianza.

.. note::

   El aviso de la página de inicio de sesión se muestra en el cuadro de diálogo de inicio de sesión del tema y se filtra de la misma manera. La página de inicio de sesión estándar de la pantalla de administración (``/login/``) no lo muestra.

Página de inicio de sesión
:::::::::::::::::::::::::::

Describa el mensaje que se mostrará en la pantalla de inicio de sesión.

Página superior de búsqueda
:::::::::::::::::::::::::::

Describa el mensaje que se mostrará en la pantalla principal de búsqueda.

Página de búsqueda avanzada
:::::::::::::::::::::::::::

Describa el mensaje que se mostrará en la pantalla de búsqueda avanzada.

Notificación
------------

|image10|

Correo de notificación
::::::::::::::::::::::

Especifique las direcciones de correo electrónico que recibirán notificaciones al completarse el rastreo.
Se pueden especificar varias direcciones separadas por comas. Se requiere un servidor de correo para su uso.
Haga clic en el botón Enviar correo de prueba situado junto al campo para enviar un correo de prueba a las direcciones especificadas. Las direcciones también se guardan al enviar el correo de prueba.

El ``Status`` del correo de notificación indica si el procesamiento del rastreo o el registro en el índice falló con una excepción. El hecho de que no se pudiera obtener una URL concreta no se refleja en ``Status`` (aunque fallen todas las URL, es ``ok``) y se registra en las URL de fallo. Verifique los fallos de obtención en [Información del sistema > URL de fallo] de la pantalla de administración.

URL de webhook de Slack (Slack Webhook URLs)
::::::::::::::::::::::::::::::::::::::::::::

Especifique la URL del webhook para las notificaciones de Slack.

URL de webhook de Google Chat (Google Chat Webhook URLs)
::::::::::::::::::::::::::::::::::::::::::::::::::::::::

Especifique la URL del webhook para las notificaciones de Google Chat.

Notificación de registro
::::::::::::::::::::::::

Especifique si se habilita la función de notificación de registro que captura automáticamente eventos de registro de nivel ERROR y WARN y envía notificaciones.
Para más detalles, consulte :doc:`Configuración de notificaciones de registro <../config/admin-log-notification>`.

Nivel de notificación de registro
:::::::::::::::::::::::::::::::::

Especifique el nivel de registro para las notificaciones de registro.
Los eventos de registro en el nivel seleccionado y superiores serán notificados.

- **ERROR**: Solo notificar errores (predeterminado)
- **WARN**: Notificar advertencias y superiores
- **INFO**: Notificar información y superiores
- **DEBUG**: Notificar depuración y superiores
- **TRACE**: Notificar todos los registros

Almacenamiento
--------------

|image11|

Después de configurar cada elemento, aparecerá un menú [Sistema > Almacenamiento] en el menú izquierdo.
Para la gestión de archivos, consulte :doc:`Almacenamiento <../admin/storage-guide>`.

Tipo
::::

Especifique el tipo de almacenamiento.
Cuando se selecciona "Automático", el tipo de almacenamiento se determina automáticamente a partir del punto final.

- **Automático**: Detección automática desde el punto final
- **S3**: Amazon S3 (requiere el plugin ``fess-storage-s3``)
- **GCS**: Google Cloud Storage (requiere el plugin ``fess-storage-gcs``)

Cubo
::::

Especifique el nombre del cubo a gestionar.

Punto final
:::::::::::

Especifique la URL del punto final del servidor de almacenamiento.

- S3: Utiliza el punto final predeterminado de AWS si está vacío
- GCS: Utiliza el punto final predeterminado de Google Cloud si está vacío
- Almacenamiento compatible con S3 (como shelfgate): La URL del punto final del servidor de almacenamiento

Clave de acceso
:::::::::::::::

Especifique la clave de acceso para S3 o almacenamiento compatible con S3.

Clave secreta
:::::::::::::

Especifique la clave secreta para S3 o almacenamiento compatible con S3.

Región
::::::

Especifique la región de S3 (ej.: ap-northeast-1).

ID de proyecto
::::::::::::::

Especifique el ID del proyecto de Google Cloud para GCS.

Ruta de credenciales
::::::::::::::::::::

Especifique la ruta al archivo JSON de credenciales de la cuenta de servicio para GCS.

LLM
---

Esta sección solo se muestra cuando ``rag.chat.enabled`` o ``rag.summary.enabled`` es ``true`` y hay un plugin de LLM instalado.
El LLM seleccionado aquí lo usan el modo de búsqueda IA y el resumen con IA (consulte :ref:`rag-summary`).

Proveedor de LLM
::::::::::::::::

Seleccione el proveedor de LLM que se utilizará (``rag.llm.name``).

Nivel de registro
:::::::::::::::::

Seleccione el nivel de registro de los paquetes relacionados con LLM (OFF, ERROR, WARN, INFO, DEBUG, TRACE).

Búsqueda IA
-----------

Esta sección solo se muestra cuando ``rag.chat.enabled`` es ``true`` y hay un plugin de LLM instalado.
Para más detalles sobre el modo de búsqueda IA, consulte :doc:`Configuración del modo de búsqueda IA <../config/rag-chat>`.

Permisos del chat
:::::::::::::::::

Especifique, separados por comas, los permisos que pueden usar el chat, con la misma notación que los permisos de una configuración de rastreo.
Incluya el rol de invitado para permitir usuarios anónimos. Si se deja vacío, todos los usuarios pueden usar el chat.
En esta comprobación también se incluyen los permisos indicados en una solicitud mediante el nombre de parámetro de un token de acceso (consulte :doc:`accesstoken-guide`).

Etiquetas del chat
::::::::::::::::::

Especifique, separados por comas, los valores de etiqueta de los que el chat puede recuperar documentos.
Si se deja vacío, se utilizan todos los documentos que el usuario puede ver.

Ejemplo
=======

Ejemplo de configuración LDAP
------------------------------

.. tabularcolumns:: |p{4cm}|p{4cm}|p{4cm}|
.. list-table:: Configuración de LDAP/Active Directory
   :header-rows: 1

   * - Nombre
     - Valor (LDAP)
     - Valor (Active Directory)
   * - URL de LDAP
     - ldap://SERVERNAME:389
     - ldap://SERVERNAME:389
   * - DN base
     - dc=fess,dc=codelibs,dc=org
     - dc=fess,dc=codelibs,dc=org
   * - DN de enlace
     - cn=Directory Manager
     - manager@fess.codelibs.org
   * - DN de usuario
     - uid=%s,ou=People,dc=fess,dc=codelibs,dc=org
     - %s@fess.codelibs.org
   * - Filtro de cuenta
     - cn=%s o uid=%s
     - (&(objectClass=user)(sAMAccountName=%s))
   * - Filtro de grupo
     -
     - (member:1.2.840.113556.1.4.1941:=%s)
   * - memberOf
     - isMemberOf
     - memberOf


.. |image0| image:: ../../../resources/images/es/15.11/admin/general-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/general-2.png
.. |image2| image:: ../../../resources/images/es/15.11/admin/general-3.png
.. |image3| image:: ../../../resources/images/es/15.11/admin/general-4.png
.. |image4| image:: ../../../resources/images/es/15.11/admin/general-5.png
.. |image5| image:: ../../../resources/images/es/15.11/admin/general-6.png
.. |image6| image:: ../../../resources/images/es/15.11/admin/general-7.png
.. |image7| image:: ../../../resources/images/es/15.11/admin/general-8.png
.. |image8| image:: ../../../resources/images/es/15.11/admin/general-9.png
.. |image9| image:: ../../../resources/images/es/15.11/admin/general-10.png
.. |image10| image:: ../../../resources/images/es/15.11/admin/general-11.png
.. |image11| image:: ../../../resources/images/es/15.11/admin/general-12.png
.. pdf            :height: 940 px