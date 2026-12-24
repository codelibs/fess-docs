==========================================
Configuración de SSO con OpenID Connect
==========================================

Descripción general
===================

|Fess| soporta autenticación Single Sign-On (SSO) utilizando OpenID Connect (OIDC).
OpenID Connect es un protocolo de autenticación basado en OAuth 2.0 que utiliza ID Tokens (JWT) para la autenticación de usuarios.
Al utilizar autenticación OpenID Connect, la información del usuario autenticada por un OpenID Provider (OP) puede integrarse con |Fess|.

.. note::
   La compatibilidad con la autenticación OpenID Connect proviene del plugin ``fess-sso-oidc``,
   que no forma parte de la distribución. Instálelo desde la página **Sistema > Plugin** de la
   pantalla de administración o con ``bin/fess-setup install plugin fess-sso-oidc``. El plugin
   se llama ``fess-sso-oidc`` mientras que el valor de ``sso.type`` sigue siendo ``oic``.
   Hasta entonces, con ``sso.type=oic`` toda solicitud a ``/sso/`` solo se redirige de vuelta a
   la página de inicio de sesión.

Cómo funciona la autenticación OpenID Connect
----------------------------------------------

En la autenticación OpenID Connect, |Fess| opera como Relying Party (RP) y colabora con un OpenID Provider (OP) externo para la autenticación.

1. El usuario accede al endpoint SSO de |Fess| (``/sso/``)
2. |Fess| redirige al endpoint de autorización del OP
3. El usuario se autentica en el OP
4. El OP redirige el código de autorización a |Fess|
5. |Fess| utiliza el código de autorización para obtener un ID Token del endpoint de token
6. |Fess| comprueba los claims del ID Token (JWT), obtiene la información del usuario e inicia sesión del usuario

.. note::
   |Fess| utiliza el flujo de código de autorización (Authorization Code Flow). El ID Token se obtiene directamente desde el endpoint de token a través de un canal secundario (back-channel; comunicación servidor a servidor) entre |Fess| y el OP, sin pasar por el navegador.
   |Fess| decodifica el ID Token y extrae los claims (como ``email`` y ``groups``) para construir la información del usuario, pero no realiza la verificación criptográfica de la firma JWT. OpenID Connect Core lo permite porque el token se recibe directamente del endpoint de token a través de TLS, por lo que la URL del endpoint de token (``oic.token.server.url``) debe ser HTTPS. ``http`` solo se acepta para ``localhost``, ``127.x.x.x`` y ``::1``.
   |Fess| sí comprueba los claims: ``aud`` debe contener ``oic.client.id`` (y ``azp``, si está presente, debe ser igual a este valor), ``exp`` debe estar presente y no haber expirado (se tolera un desfase horario de hasta 300 segundos), y el claim ``iss`` debe ser igual a ``oic.issuer`` cuando esa clave está definida. Sin ``oic.issuer``, ``iss`` no se comprueba y se registra una advertencia en el primer inicio de sesión tras cada arranque. Con cada solicitud de autorización se envía un ``nonce``, y el claim ``nonce`` del ID Token debe ser igual a él; un token sin ese claim, o con otro valor, se rechaza. No se puede usar un OP que no devuelva el ``nonce``, y no existe ningún ajuste para desactivar esta comprobación. PKCE (S256) se utiliza de forma predeterminada: cada solicitud de autorización incluye un ``code_challenge`` y la solicitud de token envía el ``code_verifier``. Defina ``oic.pkce=false`` en ``system.properties`` solo para un OP que rechace PKCE (la pantalla de administración no tiene ningún campo para ello; la clave se lee en cada inicio de sesión, por lo que no es necesario reiniciar). ``iat`` y ``nbf`` no se comprueban.

Para la integración con búsqueda basada en roles, consulte :doc:`security-role`.

.. note::
   La sesión de inicio de sesión de |Fess| no termina cuando caducan los tokens emitidos por el OP. |Fess| comprueba ``exp`` del ID Token solo cuando el usuario inicia sesión, y la vigencia del token no se usa para la sesión. Si ``oic.jwks.uri`` no está definido, el inicio de sesión dura hasta que el usuario cierra sesión o se alcanza el tiempo de espera de la sesión. Para que la sesión de |Fess| termine cuando el usuario cierra sesión en el OP, configure el `Cierre de sesión por canal secundario (back-channel logout)`_. SAML es distinto: su sesión termina con la sesión del IdP (consulte :doc:`sso-saml`).

.. note::
   Si ejecuta varios nodos, defina la variable de entorno ``FESS_SESSION_STORE=opensearch`` para compartir la sesión HTTP entre ellos; un inicio de sesión iniciado en un nodo podrá entonces completarse en otro. Actualice el plugin en cada nodo a 15.11 antes de activarlo: un plugin 15.9.0 no comparte el estado del inicio de sesión, y un usuario que vuelve a otro nodo permanece como anónimo. Configure sesiones persistentes (sticky sessions) en el balanceador de carga, tanto si las sesiones se comparten como si no.

   Con ``FESS_SESSION_STORE=opensearch``, añadir o quitar un plugin SSO (``fess-sso-saml``, ``fess-sso-oidc`` o ``fess-sso-entraid``) cambia la versión de formato de las sesiones almacenadas. Todas las sesiones almacenadas dejan entonces de ser válidas y todos los usuarios deben iniciar sesión de nuevo. Instale o quite estos plugins en todos los nodos: un nodo cuyo conjunto de estos plugins difiere del de los demás nodos no puede leer las sesiones que estos almacenaron, y ellos no pueden leer las suyas. Los demás plugins, como los de almacenamiento, de scripts y SPNEGO, no cambian el formato.

Prerrequisitos
==============

Antes de configurar la autenticación OpenID Connect, verifique los siguientes prerrequisitos:

- |Fess| 15.11 o superior está instalado
- Un proveedor compatible con OpenID Connect (OP) está disponible
- |Fess| es accesible a través de HTTPS (requerido para entornos de producción)
- Tiene permiso para registrar |Fess| como cliente (RP) en el lado del OP

Ejemplos de proveedores soportados:

- Microsoft Entra ID (Azure AD)
- Google Workspace / Google Cloud Identity
- Okta
- Keycloak
- Auth0
- Otros proveedores compatibles con OpenID Connect

Configuración básica
====================

Habilitar SSO
-------------

Para habilitar la autenticación OpenID Connect, agregue la siguiente configuración en ``app/WEB-INF/conf/system.properties``:

::

    sso.type=oic

.. note::
   Los ajustes de ``sso.type`` y los de ``oic.*`` descritos a continuación, excepto ``oic.issuer``, ``oic.jwks.uri`` y ``oic.email.verified.required``, también pueden configurarse y modificarse desde la página "Sistema > General" de la pantalla de administración.
   Los cambios realizados en la pantalla de administración se guardan en ``system.properties`` y se conservan tras el reinicio.
   La pantalla de administración no tiene ningún campo para ``oic.issuer``, ``oic.jwks.uri`` ni ``oic.email.verified.required``; escríbalos en ``system.properties`` o indíquelos como se describe a continuación.

.. note::
   Una clave ``oic.*`` que no está en ``system.properties`` también se lee de la opción ``-Dfess.system.<key>`` y de
   la variable de entorno ``FESS_SYSTEM_<KEY>`` (``oic.client.secret`` es ``FESS_SYSTEM_OIC_CLIENT_SECRET``). Un valor
   guardado en ``system.properties`` tiene prioridad, después una opción con valor y después la variable. Indique el
   secreto del cliente mediante la variable: una opción es visible en la lista de procesos. Para más detalles, consulte
   :ref:`config-env-override`.

Configuración del proveedor
---------------------------

Configure la información obtenida de su OP.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Por defecto
   * - ``oic.auth.server.url``
     - URL del endpoint de autorización
     - ``https://accounts.google.com/o/oauth2/auth``
   * - ``oic.token.server.url``
     - URL del endpoint de token
     - ``https://accounts.google.com/o/oauth2/token``
   * - ``oic.issuer``
     - Identificador del emisor (opcional). Si se define, el claim ``iss`` del ID Token debe ser exactamente igual a este valor (una barra final cuenta)
     - (vacío: no se comprueba ``iss``)
   * - ``oic.jwks.uri``
     - El ``jwks_uri`` del OP (opcional). Al definirlo se activa el back-channel logout (consulte `Cierre de sesión por canal secundario (back-channel logout)`_)
     - (vacío: no se usa el back-channel logout)

.. note::
   Estas URLs y el emisor se pueden obtener del endpoint Discovery del OP (``/.well-known/openid-configuration``); el emisor es su valor ``issuer``.

   La URL del endpoint de token (``oic.token.server.url``) debe ser HTTPS. ``http`` solo se acepta cuando el host es ``localhost`` (sin distinguir mayúsculas y minúsculas), una dirección IPv4 con la forma ``127.x.x.x`` o ``::1``. El host se compara tal como está escrito y nunca se resuelve, por lo que un nombre de servicio de Docker Compose (como ``http://keycloak:8080/...``) o un nombre de host interno se rechaza con ``http`` aunque apunte a la misma máquina.

   Solo se comprueba el endpoint de token, no el endpoint de autorización (``oic.auth.server.url``). La comprobación se realiza en el inicio de sesión, no al arrancar. Definir ``oic.issuer`` no relaja esta regla; solo activa la comprobación del claim ``iss``.

Configuración del cliente
-------------------------

Configure la información del cliente registrada con el OP.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Por defecto
   * - ``oic.client.id``
     - ID de cliente
     - (vacío)
   * - ``oic.client.secret``
     - Secreto del cliente
     - (vacío)
   * - ``oic.scope``
     - Scopes solicitados
     - (vacío)

.. note::
   El scope debe incluir al menos ``openid``.
   Para recuperar la dirección de correo electrónico del usuario, especifique ``openid email``.

Configuración de URL de redirección
------------------------------------

Configure la URL de callback después de la autenticación.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Por defecto
   * - ``oic.redirect.url``
     - URL de redirección (URL de callback)
     - ``{oic.base.url}/sso/``
   * - ``oic.base.url``
     - URL base de |Fess|
     - ``http://localhost:8080``

.. note::
   Si ``oic.redirect.url`` se omite, se construye automáticamente a partir de ``oic.base.url``.
   Para entornos de producción, configure ``oic.base.url`` con una URL HTTPS.

.. warning::
   «Omitir» significa que la clave no existe en absoluto. Si guarda ``oic.redirect.url`` en blanco en la página "Sistema > General" de la pantalla de administración, la clave se elimina y se usa ``{oic.base.url}/sso/``.
   En cambio, una línea ``oic.redirect.url=`` (solo el valor vacío) escrita a mano en ``system.properties`` no es un ajuste omitido sino un valor vacío: la solicitud de autorización lleva entonces un parámetro ``redirect_uri`` sin valor.
   No coincide con el URI de redirección registrado en el OP, por lo que el OP lo rechaza y el inicio de sesión falla.
   Indique un valor o elimine la línea.
   Una opción vacía ``-Dfess.system.oic.redirect.url=`` sin la variable definida tiene el mismo efecto.

Configuración de atributos de usuario
--------------------------------------

Configure los grupos y roles por defecto que se asignarán a los usuarios autenticados con OIDC.
El ID de usuario, los grupos y los roles se determinan de la siguiente manera:

- **ID de usuario**: se obtiene del claim ``email`` del ID Token (JWT). Por este motivo, en la práctica es necesario incluir ``email`` en el scope (si no se puede obtener el claim ``email``, el inicio de sesión no funcionará correctamente).
- **Grupos**: se obtienen del claim ``groups`` del ID Token. Si el claim ``groups`` no existe, se utiliza el valor de ``oic.default.groups``. Un array ``groups`` vacío se considera presente, por lo que no se utiliza ``oic.default.groups`` y el usuario se trata como si no tuviera grupos.
- **Roles**: siempre se utiliza el valor de ``oic.default.roles`` (no existe mecanismo para obtener roles desde los claims del ID Token).

.. note::
   |Fess| utiliza directamente los valores del claim ``groups``: no realiza ninguna consulta al
   directorio ni expande los grupos anidados (transitivos). Por lo tanto, que aparezcan los grupos
   padre depende únicamente de la configuración de claims del OP, a diferencia de
   :doc:`sso-entraid`, donde |Fess| resuelve los grupos padre mediante la API de Microsoft Graph.
   El valor del claim se convierte literalmente en el permiso de búsqueda. Si el OP está configurado
   para emitir rutas de grupo completas, envía valores como ``/padre/hijo``, que no coinciden con los
   documentos etiquetados solo con el nombre del grupo.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Por defecto
   * - ``oic.default.groups``
     - Grupos por defecto (separados por comas)
     - (vacío)
   * - ``oic.default.roles``
     - Roles por defecto (separados por comas)
     - (vacío)
   * - ``oic.email.verified.required``
     - Con ``true``, se rechaza el inicio de sesión si el claim ``email_verified`` del ID Token no es true. La clave se lee en cada inicio de sesión, por lo que no es necesario reiniciar
     - ``false``

.. note::
   De forma predeterminada, |Fess| no comprueba si el OP ha verificado la dirección del claim ``email``.
   Si los usuarios pueden establecer o cambiar su propia dirección en el OP, configure ``oic.email.verified.required=true``.
   En ese caso se rechaza el inicio de sesión cuando el claim ``email_verified`` es false o no existe, por lo que debe comprobar antes que el OP envía el claim con el valor true para sus usuarios.
   Keycloak, por ejemplo, envía ``false`` para un usuario creado por un administrador sin activar "Email verified".

.. note::
   Si utiliza búsqueda basada en roles, debe asignar los grupos o roles apropiados al usuario.
   Para más detalles, consulte :doc:`security-role`.

Configuración del lado del OP
==============================

Al registrar |Fess| como cliente (RP) en el lado del OP, configure la siguiente información:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Configuración
     - Valor
   * - Tipo de aplicación
     - Aplicación web
   * - URI de redirección / URL de callback
     - ``https://<Host de Fess>/sso/``
   * - Scopes permitidos
     - ``openid`` y scopes requeridos (``email``, ``profile``, etc.)

Información a obtener del OP
-----------------------------

Obtenga la siguiente información de la pantalla de configuración o endpoint Discovery del OP para usar en la configuración de |Fess|:

- **Endpoint de autorización (Authorization Endpoint)**: URL para iniciar la autenticación del usuario
- **Endpoint de token (Token Endpoint)**: URL para obtener tokens
- **Issuer** (opcional): valor ``issuer`` del documento Discovery, utilizado para ``oic.issuer``
- **ID de cliente**: Identificador de cliente emitido por el OP
- **Secreto del cliente**: Clave secreta utilizada para la autenticación del cliente

.. note::
   La mayoría de los OP le permiten verificar las URLs de los endpoints de autorización y token desde el
   endpoint Discovery (``https://<OP>/.well-known/openid-configuration``).

Cierre de sesión por canal secundario (back-channel logout)
===========================================================

Con `OpenID Connect Back-Channel Logout 1.0 <https://openid.net/specs/openid-connect-backchannel-1_0.html>`__, el OP notifica a |Fess|, de servidor a servidor, que un inicio de sesión ha terminado en el OP, y |Fess| finaliza la sesión de ese inicio de sesión.
Sin esta función, una sesión de |Fess| continúa después del cierre de sesión en el OP.

Habilitación
------------

Defina el ``jwks_uri`` del OP en ``app/WEB-INF/conf/system.properties``. Al definirlo se activa el back-channel logout; no es necesario cambiar ningún otro ajuste.

::

    oic.jwks.uri=https://op.example.com/jwks

- La pantalla de administración no tiene ningún campo para ``oic.jwks.uri``.
- ``oic.issuer`` y ``oic.client.id`` también deben estar definidos, porque el token de cierre de sesión se comprueba con ellos. Si alguno está vacío, se rechazan todas las solicitudes de cierre de sesión.
- ``oic.jwks.uri`` debe ser HTTPS. Al igual que con el endpoint de token, ``http`` solo se acepta cuando el host es ``localhost``, ``127.x.x.x`` o ``::1``. La comprobación se realiza cuando se obtienen las claves para una solicitud de cierre de sesión, y una URL que no la supera hace que se rechace la solicitud.
- ``jwks_uri`` e ``issuer`` se pueden obtener del endpoint Discovery del OP (``/.well-known/openid-configuration``), donde ``backchannel_logout_supported`` indica si el OP admite esta función.

Registro en el OP
-----------------

- En la configuración del cliente en el OP, registre ``https://<host de Fess>/sso/logout`` como URL de back-channel logout.
- Si el OP ofrece la opción (``backchannel_logout_session_required``), haga que incluya el ID de sesión (``sid``) en el token de cierre de sesión. Con ``sid`` solo termina la sesión correspondiente, no todas las sesiones del usuario. El ID Token emitido al iniciar sesión debe contener el mismo ``sid``.

Comportamiento
--------------

- El OP envía por POST un parámetro ``logout_token`` a ``/sso/logout``. |Fess| responde ``200`` cuando se registró el cierre de sesión y ``400`` en caso contrario, con ``Cache-Control: no-store`` en ambos casos.
- Del token de cierre de sesión se comprueban la firma (RS256, RS384, RS512, ES256, ES384 o ES512, con una clave del documento ``jwks_uri``), ``iss`` (``oic.issuer``), ``aud`` (``oic.client.id``), ``iat`` y ``exp`` (con el mismo desfase horario de 300 segundos que para el ID Token; se rechaza un token emitido hace más de una hora), ``jti``, ``events``, la ausencia de ``nonce`` y la presencia de ``sid`` o ``sub``. Un token que no supera una comprobación y un token ya aceptado (el mismo ``jti``) se rechazan con ``400`` y no termina ninguna sesión. Si ``oic.jwks.uri`` no está definido, todas las solicitudes de cierre de sesión también se rechazan con ``400``.
- Con ``sid`` en el token, solo termina la sesión del inicio de sesión que tiene ese ``sid``. Con solo ``sub``, terminan todas las sesiones de ese usuario abiertas antes de que |Fess| recibiera la solicitud. Un inicio de sesión cuyo ID Token no tenía ``sid`` no termina con un token que contiene ``sid``.
- Una sesión termina la próxima vez que se usa, y esa solicitud se trata como anónima. No se envía ningún cierre de sesión al OP; solo termina la sesión de |Fess|. El registro de auditoría registra ``SESSION_END`` con el ``reason`` ``idp_session_ended`` (consulte :doc:`../install/security`).
- El cierre de sesión se registra en el índice coordinador del motor de búsqueda (``fess_config.coordinator``), que leen todos los nodos, por lo que funciona con varios nodos tanto si las sesiones HTTP se comparten con ``FESS_SESSION_STORE=opensearch`` como si no. En el nodo que recibió la solicitud, la sesión termina sin demora en su siguiente solicitud. Otro nodo comprueba el registro como máximo cada 30 segundos, por lo que allí una sesión puede continuar hasta 30 segundos después de la solicitud.
- Si no se puede leer el índice coordinador, no termina ninguna sesión (se registra una advertencia). Con solo ``sub``, la hora de un inicio de sesión puede compararse con la hora en que otro nodo recibió la solicitud, así que mantenga sincronizados los relojes de los nodos.
- La primera solicitud rechazada de cada tipo se registra como advertencia, y las siguientes en el nivel DEBUG. No se registran el token, ``sid`` ni ``sub``.
- No se admiten los tokens de cierre de sesión cifrados (JWE) ni el front-channel logout.

Ejemplos de configuración
=========================

Configuración mínima (para pruebas)
-------------------------------------

El siguiente es un ejemplo de configuración mínima para verificación en un entorno de pruebas.

::

    # Habilitar SSO
    sso.type=oic

    # Configuración del proveedor (establecer valores obtenidos del OP)
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # Configuración del cliente
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email

    # URL de redirección (entorno de pruebas)
    oic.redirect.url=http://localhost:8080/sso/

Configuración recomendada (para producción)
--------------------------------------------

El siguiente es un ejemplo de configuración recomendada para entornos de producción.

::

    # Habilitar SSO
    sso.type=oic

    # Configuración del proveedor
    oic.auth.server.url=https://op.example.com/authorize
    oic.token.server.url=https://op.example.com/token

    # Issuer (el valor "issuer" del documento Discovery)
    oic.issuer=https://op.example.com

    # Configuración del cliente
    oic.client.id=your-client-id
    oic.client.secret=your-client-secret
    oic.scope=openid email profile

    # URL base (usar HTTPS para producción)
    oic.base.url=https://fess.example.com

Solución de problemas
=====================

Problemas comunes y soluciones
--------------------------------

No se puede regresar a |Fess| después de la autenticación
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Verifique que la URI de redirección esté configurada correctamente en el lado del OP
- Asegúrese de que el valor de ``oic.redirect.url`` o ``oic.base.url`` coincida con la configuración del OP
- Verifique que el protocolo (HTTP/HTTPS) coincida

Ocurren errores de autenticación
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Verifique que el ID de cliente y el secreto del cliente estén configurados correctamente
- Asegúrese de que el scope incluya ``openid``
- Verifique que la URL del endpoint de autorización y la URL del endpoint de token sean correctas
- Si el inicio de sesión falla, ``fess.log`` contiene una advertencia ``Failed to process the OpenID Connect callback:`` seguida del motivo
- ``The ID token was not issued for this client``: el claim ``aud`` del ID Token no es ``oic.client.id``; verifique el ID de cliente
- ``The ID token has expired``: los relojes del host de |Fess| y del OP difieren en más de 300 segundos; sincronice la hora (NTP)
- ``The ID token was not issued by the configured issuer``: ``oic.issuer`` difiere del ``iss`` que muestra el mensaje; copie exactamente el valor ``issuer`` del documento Discovery
- ``oic.token.server.url must be https``: utilice una URL de endpoint de token HTTPS (``http`` solo funciona con ``localhost``, ``127.x.x.x`` y ``::1``; ``http`` hacia el nombre de un servicio de Docker Compose o un nombre de host interno también se rechaza)
- ``The email_verified claim of the ID token is absent or not true``: ``oic.email.verified.required`` es ``true``, pero el OP no envió ``email_verified`` con el valor true; verifique la dirección del usuario en el OP o compruebe que el OP envía el claim

No se puede recuperar información del usuario
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Asegúrese de que el scope incluya los permisos requeridos (``email``, ``profile``, etc.)
- Verifique que los scopes requeridos estén permitidos para el cliente en el lado del OP
- Con Microsoft Entra ID, el claim ``groups`` contiene los ``ObjectId`` (GUID) de los grupos salvo
  que se seleccione otro atributo de origen, por lo que los valores no coincidirán con los nombres
  de grupo
- Microsoft Entra ID omite por completo el claim ``groups`` cuando el usuario pertenece a más de
  200 grupos (los grupos anidados cuentan para este límite), y entonces |Fess| recurre a
  ``oic.default.groups``

Configuración de depuración
-----------------------------

Para investigar problemas, puede mostrar registros detallados relacionados con OpenID Connect ajustando el nivel de registro de |Fess|.

En ``app/WEB-INF/classes/log4j2.xml``, puede agregar el siguiente logger para cambiar el nivel de registro:

::

    <Logger name="org.codelibs.fess.sso.oic" level="DEBUG"/>

.. warning::
   Con este logger en DEBUG, los claims del ID Token (como ``email`` y ``groups``) se escriben en el
   archivo de registro. Restaure el nivel de registro cuando termine la investigación y trate la salida del registro
   en consecuencia.

Referencia
==========

- :doc:`security-role` - Configuración de búsqueda basada en roles
- :doc:`sso-saml` - Configuración de SSO con autenticación SAML
- :doc:`sso-entraid` - Configuración de SSO específica para Microsoft Entra ID (si utiliza Entra ID, también puede usar la configuración dedicada en lugar de la configuración genérica de OpenID Connect)
