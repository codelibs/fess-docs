================================================================
Configurar la autenticación de usuarios de MCP (modo fess_oauth)
================================================================

Introducción
============

Cuando el plugin ``fess-webapp-mcp`` está en el modo ``fess_oauth``, |Fess| funciona como servidor de autorización OAuth 2.1.
El usuario del cliente MCP inicia sesión en |Fess| y da su consentimiento a la conexión, y el cliente busca con los permisos de ese usuario.

En esta página se describen los requisitos del modo ``fess_oauth``, sus ajustes, las rutas que se deben exponer y la gestión de los consentimientos.
Para la instalación del plugin y las herramientas que ofrece ``/mcp``, consulte :doc:`guide-20`.

Cómo elegir el modo de autenticación
====================================

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - ``mcp.auth.mode``
     - Permisos usados en la búsqueda
     - Uso
   * - ``none`` (valor inicial)
     - Invitado
     - Sin autenticación. Comprobaciones en el entorno local
   * - ``fess_token``
     - Los configurados en el token de acceso
     - Procesos por lotes o agentes que no distinguen entre usuarios
   * - ``oauth``
     - Los que se determinan a partir del JWT emitido por un servidor de autorización externo
     - Entornos que usan un servidor de autorización ya existente
   * - ``fess_oauth``
     - Los del usuario que ha iniciado sesión
     - Entornos que separan el alcance de la búsqueda por usuario. No se necesita un servidor de autorización externo

Requisitos
==========

- |Fess| 15.10 y ``fess-webapp-mcp`` 15.10.1 o posterior
- Cuentas para los usuarios (usuarios de |Fess|, LDAP o un SSO ya configurado)
- Una URL pública con ``https``. Solo se puede usar ``http`` con ``localhost``, ``127.0.0.1`` y ``[::1]``

.. warning::

   ``fess-webapp-mcp`` 15.10.0 no admite ``fess_oauth``.
   Si configura ``mcp.auth.mode=fess_oauth`` mientras sigue en la 15.10.0, ``/mcp`` funciona sin autenticación.
   En una configuración con varios nodos, actualice el plugin de todos los nodos antes de aplicar este ajuste.

Habilitar el modo
=================

Añada las dos líneas siguientes a ``system.properties``.
El archivo se encuentra en ``app/WEB-INF/conf/system.properties`` en la versión ZIP y en ``/etc/fess/system.properties`` en las versiones RPM/DEB.

::

    mcp.auth.mode=fess_oauth
    mcp.oauth.server.issuer=https://fess.example.com

En ``mcp.oauth.server.issuer``, indique la URL de |Fess| a la que acceden los usuarios.
Si hay una ruta de contexto, inclúyala también.
El cambio se aplica en pocos segundos y no hace falta reiniciar.

En la versión Docker, especifique los ajustes en ``compose.yaml``, como variables de entorno de ``fess01``, y vuelva a crear el contenedor.

::

    environment:
      - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"
      - "FESS_SYSTEM_MCP_AUTH_MODE=fess_oauth"
      - "FESS_SYSTEM_MCP_OAUTH_SERVER_ISSUER=https://fess.example.com"

Comprobar la configuración
--------------------------

Obtenga los metadatos del servidor de autorización.
Compruebe que se devuelve HTTP 200 y que ``issuer`` coincide con la URL configurada.

::

    $ curl -sS https://fess.example.com/.well-known/oauth-authorization-server

A continuación, llame a ``/mcp`` sin adjuntar credenciales.
Si se devuelve HTTP 401, la autenticación está habilitada.

::

    $ curl -sS -o /dev/null -w '%{http_code}\n' -X POST https://fess.example.com/mcp \
        -H 'Content-Type: application/json' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

Permitir conexiones desde servicios web
=======================================

Con la configuración inicial, solo pueden registrarse los clientes que reciben el resultado de la autorización en el equipo del usuario (como Claude Code).
Si utiliza un servicio web como claude.ai, registre el URI de redirección de ese servicio.

::

    mcp.oauth.server.allowed.redirect.uris=https://claude.ai/api/mcp/auth_callback

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Servicio
     - URI de redirección
   * - Claude
     - ``https://claude.ai/api/mcp/auth_callback``
   * - ChatGPT (Experimental)
     - ``https://chatgpt.com/connector_platform_oauth_redirect``

Separe varios URI con comas.
Indique las URL ``https`` completas. No se pueden usar comodines.

.. warning::

   Al servicio permitido se le envían los resultados de búsqueda del usuario y el texto de los documentos.
   Decida qué documentos se pueden enviar antes de registrarlo.

Registrar el servidor en el cliente
===================================

En cualquier cliente, registre ``https://fess.example.com/mcp``.
El cliente se registra automáticamente mediante el registro dinámico de clientes (RFC 7591), por lo que no es necesario emitir un ID de cliente ni un secreto.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Cliente
     - Método de registro
   * - Claude Code
     - Ejecute ``claude mcp add --transport http fess https://fess.example.com/mcp`` y autentíquese desde ``/mcp``
   * - Claude (claude.ai)
     - Añádalo como conector personalizado. El método de inicio de sesión es OAuth y el cliente OAuth se registra automáticamente (DCR). En los planes Team y Enterprise, lo añade el propietario de la organización
   * - ChatGPT (Experimental)
     - Añádalo como servidor MCP personalizado que usa OAuth. Está disponible en los espacios de trabajo Business, Enterprise y Edu

.. warning::

   Indique a los usuarios que autoricen solo una conexión que hayan iniciado ellos mismos.
   Autorizar un enlace enviado por otra persona podría permitirle buscar con los permisos del usuario.
   La pantalla de consentimiento también muestra esta advertencia.

Configurar un proxy inverso
===========================

Ajustes de |Fess|
-----------------

Si |Fess| funciona detrás de un proxy inverso, configure los valores siguientes en ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Clave
     - Valor
   * - ``rate.limit.trusted.proxies``
     - Añada la dirección IP del proxy al valor inicial ``127.0.0.1,::1``. Si no la añade, todos los usuarios comparten los límites de inicio de sesión (registro de clientes y solicitudes de token), que se cuentan por dirección IP
   * - ``session.cookie.secure``
     - ``true``

Rutas que se deben exponer
--------------------------

Los servicios web se conectan a |Fess| desde los servidores del propio servicio.
Las únicas rutas que necesitan estar expuestas a Internet son las siguientes.

- ``/mcp``
- ``/mcp-oauth/register``, ``/mcp-oauth/token``, ``/mcp-oauth/revoke``, ``/mcp-oauth/jwks``
- ``/.well-known/oauth-protected-resource``, ``/.well-known/oauth-protected-resource/mcp``
- ``/.well-known/oauth-authorization-server``
- ``/.well-known/openid-configuration``

La pantalla de inicio de sesión y la pantalla de consentimiento las abre el navegador del usuario, por lo que también se pueden exponer únicamente a la red interna.

Permita las rutas por coincidencia exacta.
Si añade una regla de coincidencia por prefijo como ``/css/``, se podrían eludir las restricciones con rutas como ``/css/..;/admin/``.
Si usa la coincidencia por prefijo, rechace las solicitudes cuya ruta contenga ``;``, ``%``, ``\``, ``//`` o ``/..``.

Si usa una ruta de contexto
---------------------------

Los clientes buscan los metadatos directamente en la raíz del host.
Si |Fess| está publicado en ``https://fess.example.com/fess``, configure en el proxy los reenvíos siguientes.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Solicitud
     - Destino del reenvío
   * - ``/.well-known/oauth-authorization-server/fess``
     - ``/fess/.well-known/oauth-authorization-server``
   * - ``/.well-known/oauth-protected-resource/fess/mcp``
     - ``/fess/.well-known/oauth-protected-resource/mcp``

Gestionar los consentimientos
=============================

Periodo de validez
------------------

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Usuario
     - Duración del consentimiento
     - Condiciones que lo finalizan antes de que venza
   * - Usuarios de |Fess|
     - 7 días
     - Revocación, cambio de contraseña, roles o grupos, eliminación del usuario
   * - Usuarios de LDAP y SSO
     - 8 horas
     - Revocación

El token de acceso tiene una validez de 1 hora, y el cliente lo renueva mientras el consentimiento sigue vigente.
Para los usuarios de LDAP y SSO, se usan hasta el final del consentimiento los permisos que tenían al iniciar sesión.
Aunque se desactive la cuenta en el sistema de autenticación, podrán seguir buscando hasta que se revoque el consentimiento o venza el plazo.

Revocación
----------

Al abrir ``https://fess.example.com/mcp-oauth/grants``, puede consultar la lista de consentimientos y revocarlos.
Los usuarios ven sus propios consentimientos y los administradores ven los de todos los usuarios.

Las operaciones siguientes no revocan los consentimientos.

- Cerrar sesión en |Fess|
- Cambiar ``mcp.auth.mode``
- Eliminar un URI de ``mcp.oauth.server.allowed.redirect.uris`` (solo se impiden los consentimientos nuevos)

Aunque elimine la conexión en el cliente, el consentimiento en |Fess| puede permanecer.
Cuando termine de usarla, compruebe en la lista que se ha revocado.

Registro de auditoría
---------------------

Los consentimientos y las revocaciones se registran en el registro de auditoría (``audit.log``) como ``MCP_OAUTH_GRANT`` y ``MCP_OAUTH_REVOKE``.

Ajustes
=======

Los siguientes ajustes se especifican en ``system.properties``.

.. list-table::
   :header-rows: 1
   :widths: 45 15 40

   * - Clave
     - Valor inicial
     - Contenido
   * - ``mcp.oauth.server.issuer``
     - (vacío)
     - URL pública de |Fess|. Es obligatoria
   * - ``mcp.oauth.server.allowed.redirect.uris``
     - (vacío)
     - URI de redirección de los servicios web a los que se permite conectarse
   * - ``mcp.oauth.server.access.token.ttl.seconds``
     - ``3600``
     - Periodo de validez del token de acceso (segundos)
   * - ``mcp.oauth.server.grant.ttl.seconds``
     - ``604800``
     - Periodo de validez del consentimiento de los usuarios de |Fess| (segundos)
   * - ``mcp.oauth.server.external.grant.ttl.seconds``
     - ``28800``
     - Periodo de validez del consentimiento de los usuarios de LDAP y SSO (segundos)

Las claves como ``mcp.oauth.issuer``, que no contienen ``server``, son ajustes del modo ``oauth``.

Solución de problemas
=====================

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Síntoma
     - Causa y solución
   * - ``/mcp`` responde sin autenticación
     - El plugin es anterior a la versión 15.10.1 o ``mcp.auth.mode`` no se ha aplicado. Compruebe la versión en [Sistema] > [Plugin] de la consola de administración
   * - ``/mcp`` devuelve HTTP 503
     - ``mcp.oauth.server.issuer`` está vacío o es una URL ``http`` que no cumple los requisitos indicados arriba. También ocurre si el valor de ``mcp.auth.mode`` es erróneo
   * - El registro del cliente falla con ``invalid_redirect_uri``
     - El URI de redirección del servicio no está en ``mcp.oauth.server.allowed.redirect.uris``
   * - La conexión se establece como otro usuario
     - Queda una sesión de |Fess| iniciada en el navegador. Abra ``/logout/`` y vuelva a conectarse
   * - Un documento concreto no aparece en las búsquedas
     - Los permisos del usuario no incluyen el rol del documento. Busque desde la pantalla de búsqueda con el mismo usuario y compare los resultados

Entorno de prueba
=================

`docker-assistantsearch <https://github.com/codelibs/docker-assistantsearch>`__ es un entorno de Docker Compose con el modo ``fess_oauth`` ya configurado.
Incluye documentos de ejemplo y dos usuarios.
Incluso en un equipo sin URL pública, puede usar el script incluido ``bin/tunnel.py`` para crear una URL ``https`` temporal y conectarse desde claude.ai.
Para los pasos y las limitaciones, consulte el README del repositorio.

Artículos relacionados
======================

- Herramientas de ``/mcp`` y conexión con tokens de acceso: :doc:`guide-20`
- Diseño de los permisos de los documentos: :doc:`guide-05`
- Configuración de LDAP y SSO: :doc:`guide-15`

Referencias
===========

- `fess-webapp-mcp README (15.10.1) <https://github.com/codelibs/fess-webapp-mcp/blob/fess-webapp-mcp-15.10.1/README.md#built-in-authorization-server>`__
- `Conectores personalizados de Claude <https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp>`__
