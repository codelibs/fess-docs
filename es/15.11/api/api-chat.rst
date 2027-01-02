==========================
Chat API
==========================

.. note::

   Esta función es experimental. En una versión futura puede cambiar de forma incompatible o eliminarse (consulte :doc:`../config/experimental-features`). Si observa algún problema, háganoslo saber en el foro o por otra vía.

Descripción general
===================

La Chat API es la API v2 para acceder programáticamente a la función de modo de búsqueda con IA (chat RAG) de |Fess|.
Permite obtener respuestas (completaciones) generadas por un LLM basadas en resultados de búsqueda.

Esta API proporciona los siguientes tres endpoints:

.. tabularcolumns:: |p{6cm}|p{9cm}|
.. list-table::
   :header-rows: 1

   * - Endpoint
     - Descripción
   * - ``POST /chat``
     - Completación de chat RAG en lote (sin streaming).
   * - ``POST /chat/stream``
     - Completación de chat RAG en streaming (Server-Sent Events).
   * - ``DELETE /chat/sessions/{session_id}``
     - Borrar el historial de conversación de una sesión de chat.

Para la URL base y el sobre de respuesta común y los códigos de error, consulte :doc:`api-overview`.

::

    http://<Server Name>/api/v2/

Ejemplo en entorno local:

::

    http://localhost:8080/api/v2

Requisitos previos
==================

Para usar la Chat API, se requiere la siguiente configuración:

1. La función de modo de búsqueda con IA (chat RAG) debe estar habilitada (``rag.chat.enabled=true``)
2. El proveedor LLM debe estar configurado

Cuando la función está deshabilitada (``rag.chat.enabled=false``), las solicitudes resultan en un error ``invalid_request``.

Para el método de configuración detallado, consulte :doc:`../config/rag-chat` y :doc:`../config/llm-overview`.

Autenticación y CSRF
====================

Dado que todos los endpoints de la Chat API son solicitudes que modifican el estado (``POST`` / ``DELETE``), se requiere el encabezado ``X-Fess-CSRF-Token``.
Para la obtención del token CSRF y los detalles de autenticación y sesión, consulte :doc:`api-overview`.

Límite de velocidad
===================

``POST /chat``, ``POST /chat/stream`` y ``DELETE /chat/sessions/{session_id}`` tienen un límite de velocidad por usuario.

- Valor predeterminado: 30 solicitudes por minuto (por usuario)
- Clave de configuración: ``api.chat.rate.limit.per.user.per.minute`` (``system.properties``)
- Establecer el valor en ``0`` o menos desactiva el límite de velocidad.

Cuando se supera el límite de velocidad, se devuelve el error ``rate_limited`` (HTTP 429). El encabezado ``Retry-After`` se establece con un valor fijo de ``60`` (segundos).
Este límite de velocidad se comparte entre ``POST /chat``, ``POST /chat/stream`` y ``DELETE /chat/sessions/{session_id}``.

.. note::

   Los usuarios que han iniciado sesión se cuentan por nombre de usuario, y los invitados (llamadas anónimas) por dirección IP del cliente. Las direcciones IPv6 que comparten el prefijo de ``rate.limit.ipv6.prefix.length`` (``64`` de forma predeterminada) se cuentan juntas. Una llamada con token de acceso pero sin sesión iniciada también se cuenta por dirección IP. Los invitados que están detrás del mismo NAT, o de un proxy inverso que no figura en ``rate.limit.trusted.proxies``, comparten un mismo recuento (consulte :doc:`../config/rate-limiting`).

Límite de solicitudes simultáneas
---------------------------------

``POST /chat`` y ``POST /chat/stream`` limitan además cuántas solicitudes de un mismo llamante (identificado igual que en el límite de velocidad anterior) pueden ejecutarse a la vez. Los dos endpoints comparten el límite, y cada nodo de |Fess| lo cuenta por separado.

- Valor predeterminado: 3
- Clave de configuración: ``api.chat.max.concurrent.requests.per.user`` (``system.properties``)
- Establecer el valor en ``0`` o menos desactiva este límite.

Una solicitud que supera el límite recibe un error ``rate_limited`` (HTTP 429) sin que se llame al LLM. ``error.details.reason`` es ``concurrent_limit`` y el encabezado ``Retry-After`` es ``5`` (segundos). Un hueco queda libre cuando termina una solicitud en ejecución.

POST /chat
==========

Realiza una completación de chat de forma síncrona.
La sesión se identifica mediante ``session_id``. Cuando se omite ``session_id``, el servidor crea una sesión y la devuelve en el ``session_id`` de la respuesta.

Los valores inválidos pasados en ``fields.label`` o ``extra_queries`` se eliminan silenciosamente de la solicitud resuelta y no se reflejan en el sobre de respuesta.

Endpoint
--------

::

    POST /api/v2/chat

Cuerpo de la solicitud
----------------------

Cuerpo JSON con ``Content-Type: application/json``.

El tamaño máximo del cuerpo de la solicitud es de 32 KiB. Si se supera, se produce un error ``payload_too_large`` (HTTP 413).

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: ChatRequest
   :header-rows: 1

   * - Campo
     - Tipo
     - Obligatorio
     - Descripción
   * - ``message``
     - string
     - Sí
     - Mensaje del usuario (pregunta). La longitud máxima está limitada por ``rag.chat.message.max.length`` (valor predeterminado: 4000). Si se supera, se produce un error ``invalid_request`` (HTTP 400).
   * - ``session_id``
     - string
     - No
     - ID de sesión. Cuando se omite, el servidor lo crea y lo devuelve en la respuesta.
   * - ``fields``
     - object
     - No
     - Campos de filtro opcionales para el paso de recuperación.
   * - ``fields.label``
     - string / array de string
     - No
     - Limita la recuperación a etiquetas de la lista de permitidos.
   * - ``extra_queries``
     - string / array de string
     - No
     - Expresiones de consultas de faceta de la lista de permitidos.

Ejemplo de solicitud:

.. code-block:: json

    {
      "message": "¿Qué es Fess?",
      "session_id": "abc123def456",
      "fields": {
        "label": "news"
      },
      "extra_queries": "label:faq"
    }

Respuesta
---------

**En caso de éxito (HTTP 200, ChatResponse)**

La respuesta se almacena en el sobre común ``response``. ``session_id`` siempre existe.

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elementos de response
   :header-rows: 1

   * - Campo
     - Tipo
     - Descripción
   * - ``session_id``
     - string
     - ID de sesión.
   * - ``content``
     - string (nullable)
     - Texto del mensaje generado. Siempre existe, pero puede ser ``null`` si el modelo no generó contenido.
   * - ``sources``
     - array
     - Array de documentos de referencia. Cada elemento es un ChatSource.

**ChatSource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elementos de ChatSource
   :header-rows: 1

   * - Campo
     - Tipo
     - Descripción
   * - ``rank``
     - integer
     - Posición desde 1 en el conjunto recuperado.
   * - ``title``
     - string (nullable)
     - Título del documento.
   * - ``url``
     - string (nullable)
     - URL del documento.
   * - ``doc_id``
     - string (nullable)
     - ID del documento.
   * - ``snippet``
     - string (nullable)
     - Fragmento del documento.
   * - ``url_link``
     - string (nullable)
     - Enlace URL para visualización.
   * - ``go_url``
     - string (nullable)
     - URL para redirección.

Ejemplo de respuesta:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123def456",
        "content": "Fess es un servidor de búsqueda de texto completo. Sus características principales incluyen...",
        "sources": [
          {
            "rank": 1,
            "title": "Descripción general de Fess",
            "url": "https://fess.codelibs.org/es/overview.html",
            "doc_id": "abcdef0123456789",
            "snippet": "Fess es...",
            "url_link": "https://fess.codelibs.org/es/overview.html",
            "go_url": "/go/?docId=abcdef0123456789"
          }
        ]
      }
    }

Códigos de estado HTTP
----------------------

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Código
     - Descripción
   * - 200
     - Solicitud exitosa.
   * - 400
     - Solicitud inválida (ausencia de ``message``, longitud de ``message`` que supera el máximo permitido, ``rag.chat.enabled=false``, etc.).
   * - 401
     - Se requiere autenticación o las credenciales no son válidas (``auth_required``): un solicitante anónimo mientras "Requiere inicio de sesión" esté habilitado, un solicitante anónimo no autorizado por ``rag.chat.permissions``, o un token de acceso mal formado, no registrado o caducado.
   * - 403
     - Token CSRF ausente o expirado, o un usuario con sesión iniciada no autorizado por ``rag.chat.permissions``, entre otros motivos. Una sesión iniciada que debe cambiar primero su contraseña también recibe 403, con ``error.code`` ``password_change_required`` (consulte :ref:`api-password-change-required`).
   * - 405
     - El método HTTP no está permitido.
   * - 413
     - El cuerpo de la solicitud supera el límite de tamaño (32 KiB).
   * - 415
     - ``Content-Type`` no es ``application/json``, está ausente, o el ``charset`` no es UTF-8.
   * - 429
     - Se superó el límite de velocidad o el de solicitudes simultáneas.
   * - 500
     - Error interno del servidor. Si falló el LLM, ``error.details.error_code`` es ``context_length_exceeded``, ``invalid_response`` o ``unknown``.
   * - 503
     - El LLM no está disponible (``service_unavailable``). ``error.details.error_code`` es ``rate_limit``, ``service_unavailable``, ``connection_error``, ``timeout``, ``auth_error`` o ``model_not_found``.

       También se devuelve 503 cuando el motor de búsqueda no puede atender la búsqueda o no la responde dentro de ``index.search.timeout``. En esta respuesta, ``error.code`` es ``service_unavailable``, un encabezado ``Retry-After`` indica los segundos que hay que esperar (``5``) y no hay ``error.details``.

Cuando el LLM falla, ``error.details.error_code`` contiene el código de error del LLM, el mismo que el del evento ``error`` de ``POST /chat/stream``. Un límite de velocidad del LLM se responde con 503, no con 429, y estas respuestas 503 no llevan el encabezado ``Retry-After``. Una respuesta 500 que no se debe al LLM no tiene ``details``. ``message`` nunca incluye el texto del fallo.

Ejemplo de cURL
---------------

.. code-block:: bash

    # Obtenga el token CSRF (response.csrf_token) y la cookie de sesión, y ponga el token en <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"¿Qué es Fess?","session_id":"abc123def456"}'

POST /chat/stream
=================

Realiza una completación de chat en formato de streaming.
El cuerpo de la solicitud es el mismo que ``POST /chat`` (ChatRequest).

La respuesta de éxito son eventos con nombre en formato ``text/event-stream`` (Server-Sent Events).
Cada evento se compone de ``event: <nombre>`` y ``data: <JSON>``.

Los fallos de validación previos al stream siguen devolviendo un sobre JSON (con los mismos códigos de error que ``POST /chat``).
Los valores inválidos en ``fields.label`` o ``extra_queries`` se eliminan silenciosamente y no se reflejan en el sobre de respuesta ni en los eventos SSE.

Endpoint
--------

::

    POST /api/v2/chat/stream

Eventos SSE
-----------

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table::
   :header-rows: 1

   * - Evento
     - Descripción (payload)
   * - ``phase``
     - Transición de fase del pipeline (``{ phase, status, message?, keywords?, hit_count?, ... }``). ``message`` y ``keywords`` se emiten en onPhaseStart. Los campos opcionales adicionales (ejemplo: ``hit_count``) fluyen desde el payload de onPhaseComplete.
   * - ``chunk``
     - Fragmento de texto generado (``{ content }``).
   * - ``sources``
     - Fuentes recuperadas (``{ sources: [ChatSource] }``).
   * - ``retry``
     - Retroceso ante fallo temporal (``{ phase, operation, attempt, max_attempts, sleep_ms, cause? }``).
   * - ``waiting``
     - Progreso de una fase de larga duración (``{ phase, reason, elapsed_ms, timeout_ms }``).
   * - ``fallback``
     - Reescritura de consulta o retroceso de estrategia (``{ phase, reason, original_query?, new_query? }``).
   * - ``warning``
     - Advertencia recuperable (``{ phase, code, detail? }``).
   * - ``done``
     - Fin del stream (``{ session_id, html_content? }``).
   * - ``error``
     - Fallo terminal a mitad del stream (``{ phase?, message, error_code }``). El campo ``message`` tiene la misma cadena que ``error_code``. El cliente debe localizar usando ``error_code``.

Ejemplo de stream SSE:

::

    event: phase
    data: {"phase":"search","status":"start","message":"Searching documents...","keywords":"instalación de Fess"}

    event: chunk
    data: {"content":"Fess es"}

    event: sources
    data: {"sources":[{"rank":1,"title":"Guía de instalación","url":"https://fess.codelibs.org/es/stable/install/index.html"}]}

    event: done
    data: {"session_id":"abc123def456"}

Códigos de estado HTTP
----------------------

Cuando la validación previa al stream falla, se devuelven los siguientes códigos de error en un sobre JSON.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Código
     - Descripción
   * - 200
     - Inicio del stream SSE (éxito).
   * - 400
     - Solicitud inválida (ausencia de ``message``, ``rag.chat.enabled=false``, etc.).
   * - 401
     - Se requiere autenticación o las credenciales no son válidas (``auth_required``): un solicitante anónimo mientras "Requiere inicio de sesión" esté habilitado, un solicitante anónimo no autorizado por ``rag.chat.permissions``, o un token de acceso mal formado, no registrado o caducado.
   * - 403
     - Token CSRF ausente o expirado, o un usuario con sesión iniciada no autorizado por ``rag.chat.permissions``, entre otros motivos. Una sesión iniciada que debe cambiar primero su contraseña también recibe 403, con ``error.code`` ``password_change_required`` (consulte :ref:`api-password-change-required`).
   * - 405
     - El método HTTP no está permitido.
   * - 413
     - El cuerpo de la solicitud supera el límite de tamaño (32 KiB).
   * - 415
     - ``Content-Type`` no es ``application/json``, está ausente, o el ``charset`` no es UTF-8.
   * - 429
     - Se superó el límite de velocidad o el de solicitudes simultáneas.
   * - 500
     - Error interno del servidor.

Ejemplo de cURL
---------------

.. code-block:: bash

    # Obtenga el token CSRF (response.csrf_token) y la cookie de sesión, y ponga el token en <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat/stream" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"message":"Hábleme de las características de Fess"}'

DELETE /chat/sessions/{session_id}
===================================

Borra el historial de conversación de la sesión de chat especificada.
La sesión se identifica mediante ``session_id`` en la ruta.

Cuando tiene éxito, se devuelve ``cleared: true``. Cuando no se encuentra ninguna sesión activa coincidente, se produce un error ``not_found`` (HTTP 404).

Endpoint
--------

::

    DELETE /api/v2/chat/sessions/{session_id}

Parámetros de ruta
------------------

.. tabularcolumns:: |p{3cm}|p{2cm}|p{10cm}|
.. list-table::
   :header-rows: 1

   * - Parámetro
     - Tipo
     - Descripción
   * - ``session_id``
     - string
     - ID de la sesión a borrar. minLength 1, maxLength 100, patrón ``^[A-Za-z0-9._-]+$``.

Respuesta
---------

**En caso de éxito (HTTP 200, ChatClearResponse)**

La respuesta se almacena en el sobre común ``response``. ``session_id`` y ``cleared`` siempre existen.

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elementos de response
   :header-rows: 1

   * - Campo
     - Tipo
     - Descripción
   * - ``session_id``
     - string
     - ID de sesión.
   * - ``cleared``
     - boolean
     - Siempre ``true`` (cuando la sesión fue encontrada y borrada).

Ejemplo de respuesta:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123def456",
        "cleared": true
      }
    }

Códigos de estado HTTP
----------------------

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Código
     - Descripción
   * - 200
     - La sesión fue borrada.
   * - 400
     - La solicitud no es válida (por ejemplo, ``session_id`` no coincide con el patrón ``^[A-Za-z0-9._-]+$`` o con el límite de longitud de 1–100 caracteres, o ``rag.chat.enabled=false``).
   * - 401
     - Se requiere autenticación o las credenciales no son válidas (``auth_required``): un solicitante anónimo mientras "Requiere inicio de sesión" esté habilitado, un solicitante anónimo no autorizado por ``rag.chat.permissions``, o un token de acceso mal formado, no registrado o caducado.
   * - 403
     - Token CSRF ausente o expirado, o un usuario con sesión iniciada no autorizado por ``rag.chat.permissions``, entre otros motivos. Una sesión iniciada que debe cambiar primero su contraseña también recibe 403, con ``error.code`` ``password_change_required`` (consulte :ref:`api-password-change-required`).
   * - 404
     - No se encontró ninguna sesión activa coincidente.
   * - 405
     - El método HTTP no está permitido.
   * - 429
     - Se superó el límite de velocidad.
   * - 500
     - Error interno del servidor.

Ejemplo de cURL
---------------

.. code-block:: bash

    # Obtenga el token CSRF (response.csrf_token) y la cookie de sesión, y ponga el token en <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X DELETE "http://localhost:8080/api/v2/chat/sessions/abc123def456" \
         -b cookies.txt \
         -H "X-Fess-CSRF-Token: <token>"

Seguridad
=========

Notas de seguridad al usar la Chat API:

1. **Autenticación**: La API v2 utiliza autenticación basada en sesión. Consulte :doc:`api-overview` para más detalles.
2. **CSRF**: Las solicitudes que modifican el estado requieren el encabezado ``X-Fess-CSRF-Token``.
3. **Límite de velocidad**: Para prevenir ataques DoS, se aplica un límite de velocidad por usuario (predeterminado 30/min). La clave de configuración es ``api.chat.rate.limit.per.user.per.minute``.

Información de referencia
=========================

- :doc:`../config/rag-chat` - Configuración de la función de modo de búsqueda con IA
- :doc:`../config/llm-overview` - Descripción general de la integración LLM
- :doc:`../user/chat-search` - Guía de búsqueda con chat para usuarios finales
- :doc:`api-overview` - Descripción general de la API
