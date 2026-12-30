=============================
Descripción general de la API
=============================


API proporcionadas por |Fess|
==============================

Este documento describe las API Web (v2) que proporciona |Fess|.
Utilizando las API, puede usar |Fess| como servidor de búsqueda desde sistemas web existentes y aplicaciones de página única (SPA), entre otros.

.. note::

   En |Fess| 15.7, la API ha sido renovada a la versión **v2**. La API de búsqueda
   JSON y la API de chat de ``/api/v1`` han sido eliminadas e integradas en ``/api/v2``.
   Los clientes que utilizaban ``/api/v1`` deben migrar a ``/api/v2``.

URL base
========

Los endpoints de la API v2 de |Fess| se proporcionan con la siguiente URL base:

::

    http://<Server Name>/api/v2/

Por ejemplo, en un entorno local sería:

::

    http://localhost:8080/api/v2/

Sobre de respuesta
==================

Todas las respuestas JSON de v2 se devuelven con una estructura de sobre común.

::

    {
      "response": {
        "status": 0,
        ...
      }
    }

``response.status`` representa el resultado del procesamiento y sigue las convenciones de v1.

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Valores de status

   * - 0
     - Éxito
   * - 1
     - Error de cliente
   * - 9
     - Error del sistema

Tabla: Valores de status

Tenga en cuenta que ``response.status >= 1`` y un código de estado HTTP ``400`` o superior siempre coinciden.

Nombres de campos
-----------------

Todos los campos JSON, incluyendo el cuerpo de la solicitud, el cuerpo de la respuesta y los datos de eventos SSE, utilizan ``snake_case`` de forma uniforme.

Respuesta de error
==================

En caso de error, se añade un objeto ``error`` al sobre.

::

    {
      "response": {
        "status": 1,
        "error": {
          "code": "invalid_request",
          "message": "..."
        }
      }
    }

.. tabularcolumns:: |p{3cm}|p{12cm}|
.. list-table:: Elementos de error

   * - code
     - Código de error estable (``snake_case``). Se recomienda que los clientes realicen la localización basándose en este valor.
   * - message
     - Mensaje de error legible por humanos. Los mensajes que tienen traducción, como el rechazo de parámetros de búsqueda o de entradas de la API de etiquetas de usuario, se devuelven en el idioma del encabezado de solicitud ``Accept-Language`` (si la solicitud no tiene el encabezado ``Accept-Language``, en inglés); los demás (por ejemplo, ``internal error`` o ``invalid access token``) son el mismo texto en inglés en todos los idiomas. ``code`` y el código de estado HTTP no cambian con el idioma, por lo que el cliente debe decidir según ``code`` y no según el texto de ``message``. Si todos los mensajes deben mostrarse en el idioma del usuario, localice en el lado del cliente basándose en ``code``.
   * - details
     - Objeto opcional que contiene información estructurada adicional (puede omitirse). Solo algunos endpoints lo incluyen. Por ejemplo, :doc:`api-health` incorpora una instantánea del clúster del motor de búsqueda en ``error.details.engine``.

Tabla: Elementos de error

Códigos de error y códigos de estado HTTP
-----------------------------------------

El código de estado HTTP predeterminado se determina según ``error.code``.

.. tabularcolumns:: |p{5cm}|p{3cm}|p{7cm}|
.. list-table:: Lista de códigos de error

   * - error.code
     - Estado HTTP
     - Descripción
   * - ``invalid_request``
     - 400
     - La solicitud no es válida.
   * - ``auth_required``
     - 401
     - Se requiere autenticación o las credenciales son inválidas.
   * - ``forbidden``
     - 403
     - No está permitido (token CSRF ausente, expirado, etc.).
   * - ``password_change_required``
     - 403
     - La sesión iniciada debe cambiar primero su contraseña (consulte :ref:`api-password-change-required`).
   * - ``not_found``
     - 404
     - No se encontró el recurso.
   * - ``method_not_allowed``
     - 405
     - El método HTTP no está permitido. Los métodos admitidos se enumeran en el encabezado ``Allow``.
   * - ``not_acceptable``
     - 406
     - La solicitud no es aceptable. Es un código reservado y actualmente ningún endpoint lo devuelve (no se rechaza una solicitud por el valor del encabezado ``Accept``).
   * - ``conflict``
     - 409
     - Se produjo un conflicto de recursos.
   * - ``payload_too_large``
     - 413
     - El cuerpo de la solicitud excede el límite de tamaño.
   * - ``unsupported_media_type``
     - 415
     - ``Content-Type`` no admitido (la mayoría de los endpoints requieren ``application/json``).
   * - ``rate_limited``
     - 429
     - Se superó el límite de intentos propio de un endpoint, como el inicio de sesión, el cambio de contraseña o el chat. El encabezado ``Retry-After`` indica los segundos que se deben esperar.
   * - ``internal_error``
     - 500
     - Se produjo un error interno en el servidor.
   * - ``service_unavailable``
     - 503
     - El servicio no está disponible temporalmente.

Tabla: Lista de códigos de error

.. note::

   La respuesta ``method_not_allowed`` incluye un encabezado ``Allow`` que enumera
   los métodos HTTP admitidos.

.. note::

   El límite de velocidad de solicitudes HTTP de todo el servidor (``rate.limit.enabled=true``, consulte
   :doc:`../config/rate-limiting`) se aplica antes que la API v2, por lo que su respuesta no usa el
   formato de sobre anterior. Una solicitud que supera el límite recibe HTTP 429 con el encabezado
   ``Retry-After`` (``rate.limit.retry.after.seconds``, predeterminado ``60``) y este cuerpo:

   ::

       {"error":"rate_limit_exceeded","message":"Too many requests. Please retry after 60 seconds.","retry_after":60}

   La dirección IP que supera el límite queda bloqueada durante ``rate.limit.block.duration.ms``, y las
   solicitudes durante ese tiempo (igual que las de las direcciones IP incluidas en ``rate.limit.blocked.ips``)
   reciben HTTP 403 con el cuerpo siguiente. Esta respuesta no incluye el encabezado ``Retry-After``.

   ::

       {"error":"ip_blocked","message":"Access denied."}

Autenticación y sesión
======================

La API v2 utiliza autenticación basada en sesión.
El inicio de sesión se realiza mediante ``POST /auth/login``; si tiene éxito, se establece una sesión y se emite un token CSRF.
El estado de autenticación actual puede verificarse con ``GET /auth/me``. Consulte :doc:`api-auth` para más detalles.

Los endpoints que no requieren inicio de sesión, como la búsqueda, pueden utilizarse de forma anónima (dependiendo de la opción "Requiere inicio de sesión" en la Configuración del sistema).

.. _api-password-change-required:

Sesiones que deben cambiar su contraseña
----------------------------------------

Cuando un usuario local inicia sesión con una contraseña incluida en ``password.invalid.admin.passwords`` (``admin`` de forma predeterminada), la sesión solo puede cambiar la contraseña hasta que se cambie. Esto se aplica al inicio de sesión en la página de inicio de sesión (``/login/``) y mediante ``POST /auth/login``. Hasta entonces, la API v2 responde ``403 password_change_required``, salvo en los siguientes endpoints.

- ``/auth/password``
- ``/auth/me``, ``/auth/login``, ``/auth/logout``
- El inicio de sesión con passkey (``/auth/passkey/login/options``, ``/auth/passkey/login/verify``)
- ``/ui/config``, ``/health``

Cambiar la contraseña con ``POST /auth/password`` levanta la restricción. Un cambio correcto invalida la sesión, por lo que debe volver a iniciar sesión con la contraseña nueva. Los usuarios de LDAP y SSO no se ven afectados (un usuario de LDAP que llama a ``POST /auth/login`` con una contraseña de la lista solo recibe ``password_change_required`` en la respuesta). Un ``password.invalid.admin.passwords`` vacío desactiva la comprobación.

Las API web que proporcionan los plugins (como ``/api/v1``, ``/json``, ``/suggest`` y ``/mcp``) también responden a una sesión así con ``403 password_change_required``. Las solicitudes sin sesión, como las llamadas a la API de administración y otras que solo usan un token de acceso, no se ven afectadas.

Credenciales
------------

La definición OpenAPI de la API v2 (``openapi-user.yaml``) enumera en la entrada ``security`` de cada operación las credenciales que acepta. Hay dos tipos:

- ``sessionCookie``: la cookie de sesión ``JSESSIONID`` que establece la respuesta de ``POST /auth/login`` (o del inicio de sesión con passkey). Envíela con cada solicitud posterior al inicio de sesión. El inicio de sesión rota el ID de sesión, así que conserve la cookie de la respuesta del inicio de sesión. La cookie es ``HttpOnly``; se añade el atributo ``Secure`` cuando ``tomcat.sessionCookieSecure`` está habilitado, y ``SameSite`` es ``Lax`` de forma predeterminada (``tomcat.sameSiteCookies``). Su nombre no cambia cuando las sesiones se guardan en el motor de búsqueda (``FESS_SESSION_STORE``). ``tomcat.sessionCookieName`` cambia el nombre (consulte :ref:`session-cookie-name`).
- ``accessToken``: un token de acceso creado por un administrador, enviado como ``Authorization: Bearer <token>`` (también se acepta un simple ``Authorization: <token>``). Solo lo enumeran las operaciones de búsqueda: ``/search``, ``/documents/all``, ``/documents/export``, ``/documents/{docId}/similar``, ``/suggest-words``, ``/labels`` y ``/popular-words``. El token determina qué documentos devuelven y, mientras "Requiere inicio de sesión" esté habilitado, sustituye al inicio de sesión. No sustituye al inicio de sesión en los demás endpoints (favoritos, etiquetas de usuario, historial de búsqueda, cambio de contraseña, passkeys, chat, resumen con IA, clic, caché). Un token mal formado, no registrado o caducado recibe la respuesta ``401 auth_required``.

Una entrada vacía en ``security`` significa que la operación también funciona sin credencial, lo cual solo es cierto mientras "Requiere inicio de sesión" esté deshabilitado. El encabezado ``X-Fess-CSRF-Token`` no es una credencial, sino un requisito aparte (véase más abajo).

Token CSRF
----------

Las solicitudes que modifican el estado (``POST`` / ``PUT`` / ``DELETE``) requieren el encabezado ``X-Fess-CSRF-Token``.
El token CSRF se puede obtener de las siguientes formas:

- Campo ``csrf_token`` en la respuesta de ``POST /auth/login``
- Respuesta de ``GET /ui/config`` (campo ``csrf_token`` cuando ``csrf_required=true``)

El token se rota en cada inicio de sesión, cierre de sesión y cambio de contraseña.

.. note::

   La validación CSRF se realiza **antes** que la autenticación. Por lo tanto, una
   solicitud de cambio de estado sin sesión válida ni token CSRF válido recibirá
   ``403 forbidden`` en lugar de ``401 auth_required``. ``/auth/login`` está
   excluido de la validación CSRF porque el token no existe antes del inicio de sesión.

Formatos de streaming
=====================

Algunos endpoints devuelven respuestas en formato de streaming en lugar de JSON ordinario.

.. tabularcolumns:: |p{4cm}|p{4cm}|p{7cm}|
.. list-table:: Formatos de streaming

   * - Endpoint
     - Content-Type
     - Descripción
   * - ``/chat/stream``
     - ``text/event-stream``
     - Server-Sent Events (SSE). Consulte :doc:`api-chat` para más detalles.
   * - ``/search/summary``
     - ``text/event-stream``
     - Server-Sent Events (SSE). Consulte :doc:`api-summary` para más detalles.
   * - ``/documents/all``
     - ``application/x-ndjson``
     - NDJSON (cada línea es un documento con formato ``{"data":{...}}``. Solo cuando hay un fallo a mitad del stream, la última línea será ``{"error":{...}}``). Consulte :doc:`api-search` para más detalles.

Tabla: Formatos de streaming

Tipos de API
============

|Fess| proporciona las siguientes API v2:

.. tabularcolumns:: |p{3cm}|p{4cm}|p{8cm}|
.. list-table::

   * - Tipo
     - Endpoints principales
     - Descripción
   * - :doc:`search <api-search>`
     - ``/search`` , ``/documents/all``
     - API para buscar documentos y obtener todos los documentos (scroll).
   * - :doc:`label <api-label>`
     - ``/labels``
     - API para obtener la lista de etiquetas configuradas.
   * - :doc:`suggest <api-suggest>`
     - ``/suggest-words``
     - API para obtener palabras sugeridas.
   * - :doc:`popularword <api-popularword>`
     - ``/popular-words``
     - API para obtener palabras populares.
   * - :doc:`related <api-related>`
     - ``/related-queries`` , ``/related-content``
     - API para obtener consultas relacionadas y contenido relacionado.
   * - :doc:`health <api-health>`
     - ``/health``
     - API para obtener el estado del clúster del motor de búsqueda.
   * - :doc:`auth <api-auth>`
     - ``/auth/login`` , ``/auth/logout`` , ``/auth/me`` , ``/auth/password``
     - API para operaciones de autenticación y sesión (inicio de sesión, cierre de sesión, obtención del estado de autenticación, cambio de contraseña).
   * - :doc:`ui <api-uiconfig>`
     - ``/ui/config``
     - API para obtener la configuración inicial (configuración de interfaz de usuario) para SPA.
   * - :doc:`favorite <api-favorite>`
     - ``/favorites`` , ``/documents/{docId}/favorite``
     - API para gestionar documentos favoritos.
   * - :doc:`click <api-click>`
     - ``/click``
     - API para registrar clics en resultados de búsqueda.
   * - :doc:`cache <api-cache>`
     - ``/cache/{docId}``
     - API para obtener el contenido en caché de documentos.
   * - :doc:`similar <api-similar>`
     - ``/documents/{docId}/similar``
     - API para obtener los documentos que tienen el mismo contenido que un documento.
   * - :doc:`summary <api-summary>`
     - ``/search/summary``
     - API para obtener un resumen con IA de los resultados de búsqueda (experimental).
   * - :doc:`chat <api-chat>`
     - ``/chat`` , ``/chat/stream``
     - API para utilizar la función de modo de búsqueda con IA (chat RAG).

Tabla: Tipos de API
