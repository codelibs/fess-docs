=====================
API de resumen con IA
=====================

.. note::

   Esta función es experimental. En una versión futura puede cambiar de forma incompatible o eliminarse (consulte :doc:`../config/experimental-features`). Si observa algún problema, háganoslo saber en el foro o por otra vía.

Descripción general
===================

La API de resumen con IA es una API v2 que redacta una respuesta breve a una consulta de búsqueda a partir de los primeros resultados de la búsqueda, con cada frase citada como ``[n]``. Un cliente la muestra encima de los resultados de búsqueda, como una tarjeta de «resumen de los resultados». El resumen se transmite mediante Server-Sent Events (SSE).

La API se diferencia de la Chat API (:doc:`api-chat`) en lo siguiente.

- No tiene estado. No se crea ninguna sesión de chat ni hay historial de conversación.
- Ejecuta la misma búsqueda que ``GET /search`` (el mismo filtro de roles, sin reescritura de la consulta por el LLM) y realiza una sola llamada al LLM. Los documentos que cita son los primeros resultados de esa búsqueda.
- Pase lo que pase, el cliente recibe uno de tres eventos finales y puede limitarse a ocultar el resumen. El resumen nunca tiene que bloquear los resultados de búsqueda.

Para la URL base, el sobre de respuesta común y los códigos de error, consulte :doc:`api-overview`.

::

    http://<Server Name>/api/v2/

Ejemplo de entorno local:

::

    http://localhost:8080/api/v2

Requisitos previos
==================

1. El resumen con IA debe estar habilitado (``rag.summary.enabled=true`` en ``fess_config.properties``). Está deshabilitado de forma predeterminada.
2. Debe haber un proveedor de LLM configurado (``rag.llm.name`` y el plugin ``fess-llm-*`` correspondiente).

No se necesita ``rag.chat.enabled``: el resumen con IA puede usarse sin habilitar el modo de búsqueda con IA (chat). Los ajustes del chat ``rag.chat.permissions``, ``rag.chat.labels`` y ``rag.chat.response.language`` no se aplican al resumen con IA.

Mientras ``rag.summary.enabled`` sea ``false``, las solicitudes devuelven un error ``invalid_request`` (HTTP 400). Si no hay ningún LLM disponible, devuelven ``service_unavailable`` (HTTP 503). ``features.ai_summary_enabled`` de ``GET /api/v2/ui/config`` (consulte :doc:`api-uiconfig`) es ``true`` solo cuando el resumen con IA está habilitado y hay un LLM disponible, de modo que un cliente puede usarlo para decidir si solicita un resumen.

Para los ajustes, consulte :ref:`rag-summary` en :doc:`../config/rag-chat`.

Autenticación y CSRF
====================

``POST /search/summary`` es una solicitud que modifica el estado, por lo que se requiere el encabezado ``X-Fess-CSRF-Token``. Para saber cómo obtener el token CSRF y para los detalles de autenticación y sesiones, consulte :doc:`api-overview`.

- Se aplican el mismo filtro de roles, filtro de host virtual y filtro de etiquetas que en ``/api/v2/search``, de modo que el resumen se redacta solo a partir de documentos que el llamante puede buscar.
- Mientras «Requiere inicio de sesión» esté habilitado, un llamante anónimo recibe ``auth_required`` (HTTP 401). En este endpoint, un token de acceso no sustituye al inicio de sesión.

Límite de velocidad
===================

``POST /search/summary`` tiene su propio límite de velocidad por usuario, independiente del de la Chat API.

- Valor predeterminado: 30 solicitudes por minuto (por usuario, o por IP de cliente para un invitado)
- Clave de configuración: ``api.summary.rate.limit.per.user.per.minute``
- Si se establece un valor de ``0`` o inferior, el límite de velocidad se deshabilita.

Cuando se supera el límite de velocidad, se devuelve un error ``rate_limited`` (HTTP 429) en un sobre JSON. El encabezado ``Retry-After`` tiene el valor fijo ``60`` (segundos).

POST /search/summary
====================

Endpoint
--------

::

    POST /api/v2/search/summary

Cuerpo de la solicitud
----------------------

Un cuerpo JSON con ``Content-Type: application/json``.

El límite de tamaño del cuerpo de la solicitud es de 32 KiB. Si se supera, se produce un error ``payload_too_large`` (HTTP 413).

.. tabularcolumns:: |p{3.5cm}|p{2.5cm}|p{1.5cm}|p{7cm}|
.. list-table:: SearchSummaryRequest
   :header-rows: 1

   * - Campo
     - Tipo
     - Obligatorio
     - Descripción
   * - ``q``
     - string
     - Sí
     - La consulta de la búsqueda para la que se redacta el resumen. También es la pregunta. La longitud máxima está limitada por ``api.param.max.length`` (valor predeterminado: 1000). Si se supera, o si se omite, se produce un error ``invalid_request`` (HTTP 400).
   * - ``fields``
     - object
     - No
     - Campos de filtro opcionales para la búsqueda.
   * - ``fields.label``
     - string / array de string
     - No
     - Restringe la búsqueda a etiquetas de la lista de permitidos.
   * - ``extra_queries``
     - string / array de string
     - No
     - Expresiones de consulta de facetas de la lista de permitidos.
   * - ``lang``
     - string / array de string
     - No
     - Idiomas a los que se limita la búsqueda.

Los valores no válidos de ``fields.label`` o ``extra_queries`` se eliminan en silencio, como en la Chat API.

Ejemplo de solicitud:

.. code-block:: json

    {
      "q": "¿Cuándo se recoge la basura orgánica?",
      "fields": {
        "label": "faq"
      },
      "lang": "es"
    }

Qué documentos se citan
-----------------------

El servidor ejecuta la búsqueda de ``GET /api/v2/search`` para ``q``, ``fields``, ``extra_queries`` y ``lang``: la primera página, la ordenación predeterminada y el tamaño de página predeterminado, con el mismo filtro de roles y sin reescritura de la consulta. Los primeros ``rag.summary.context.max.documents`` resultados (valor predeterminado: ``5``) son las fuentes, y ``[n]`` en el resumen se refiere a la fuente cuyo ``rank`` es ``n``. De cada resultado se entregan al LLM como máximo ``rag.summary.context.max.chars`` caracteres (valor predeterminado: ``1500``).

Por ello, un cliente que muestra el resumen encima de la lista de resultados de una búsqueda simple muestra los mismos documentos que la lista. Cuando la lista visible no es la primera página de esa búsqueda simple (otra página, una ordenación, un grupo de resultados contraídos, condiciones de búsqueda avanzada, etc.), las fuentes citadas pueden diferir de la lista, por lo que un cliente no debería solicitar un resumen en ese caso.

Respuesta
---------

Una respuesta correcta es una serie de eventos con nombre en formato ``text/event-stream`` (Server-Sent Events). Cada evento consta de ``event: <nombre>`` y ``data: <JSON>``; los datos usan claves en ``snake_case``. Mientras el LLM trabaja, se envía una línea de comentario (``: keepalive``) con el intervalo de ``api.summary.stream.keepalive.interval.ms`` (15 segundos de forma predeterminada; ``0`` la desactiva) para que un proxy no cierre la conexión.

.. tabularcolumns:: |p{2.5cm}|p{12.5cm}|
.. list-table:: Eventos SSE
   :header-rows: 1

   * - Evento
     - Descripción (payload)
   * - ``sources``
     - Los documentos a partir de los cuales se redacta el resumen (``{ sources: [AiSummarySource] }``). Se envía primero, antes de llamar al LLM, de modo que un cliente ya puede marcar en la lista de resultados los documentos citados.
   * - ``chunk``
     - Fragmento del texto del resumen (``{ content }``). El texto cita las fuentes como ``[1]``, ``[2]``, etc. Un marcador puede quedar dividido entre dos fragmentos, así que renderice todo el texto reunido hasta el momento.
   * - ``done``
     - Evento final: el resumen está completo (``{ cached }``). ``cached`` es ``true`` cuando el resumen se sirvió desde la caché.
   * - ``no_answer``
     - Evento final (``{}``): no hay nada que mostrar. La búsqueda no encontró ningún documento, o el LLM consideró que las fuentes no responden a la pregunta. El cliente debe ocultar el resumen. En casos poco frecuentes llega después de eventos ``chunk`` (cuando el LLM escribió primero texto y luego desistió); entonces el cliente debe descartar el texto reunido.
   * - ``error``
     - Evento final (``{ error_code }``): no se pudo redactar el resumen. El cliente debe ocultar el resumen. ``error_code`` es el código de error del LLM, como ``rate_limit``, ``auth_error``, ``service_unavailable``, ``timeout``, ``context_length_exceeded``, ``model_not_found``, ``invalid_response``, ``connection_error`` o ``unknown``. No hay campo ``message``. Puede llegar después de eventos ``chunk``.

Los eventos llegan en uno de los siguientes órdenes.

.. tabularcolumns:: |p{5.5cm}|p{9.5cm}|
.. list-table:: Orden de los eventos
   :header-rows: 1

   * - Caso
     - Eventos
   * - Se redactó un resumen
     - ``sources``, ``chunk`` (una o más veces), ``done`` (``cached: false``)
   * - Se encontró un resumen en la caché
     - ``sources``, ``chunk`` (uno, con todo el texto), ``done`` (``cached: true``)
   * - Las fuentes no responden a la pregunta
     - ``sources``, (``chunk`` en casos poco frecuentes,) ``no_answer``
   * - La búsqueda no encontró nada (o redirigió)
     - Solo ``no_answer``; no hay evento ``sources``
   * - El LLM falló o el interruptor de circuito (circuit breaker) está abierto
     - ``sources``, ``error`` (si el fallo ocurre en mitad del texto, pueden llegar antes eventos ``chunk``)

No hay límite para el tiempo hasta el primer ``chunk``, que depende del LLM. Un cliente debe fijar su propio límite y ocultar el resumen cuando se supere. El tema ``helpdesk`` desiste a los 30 segundos.

**AiSummarySource**

.. tabularcolumns:: |p{3cm}|p{2.5cm}|p{9cm}|
.. list-table:: Elementos de AiSummarySource
   :header-rows: 1

   * - Campo
     - Tipo
     - Descripción
   * - ``rank``
     - integer
     - Número de la fuente (desde 1). Es la ``n`` de ``[n]`` en el resumen.
   * - ``doc_id``
     - string
     - ID del documento. Permite a un cliente marcar el resultado de la lista que cita el resumen.
   * - ``title``
     - string
     - Título del documento.
   * - ``url``
     - string
     - URL del documento.
   * - ``url_link``
     - string
     - Enlace de URL para mostrar.
   * - ``go_url``
     - string
     - URL de la redirección que registra los clics (``/go/?...``). Úsela para el enlace, de modo que los clics en una fuente citada se registren como los clics en un resultado de búsqueda. Se omite cuando el documento o la búsqueda no tienen ID.
   * - ``snippet``
     - string
     - Texto sin formato (no HTML) del comienzo del pasaje entregado al LLM (hasta 200 caracteres).

Los campos sin valor se omiten.

Ejemplo de flujo SSE:

::

    event: sources
    data: {"sources":[{"rank":1,"doc_id":"abc","title":"Recogida de residuos","url":"https://example.com/waste","url_link":"https://example.com/waste","go_url":"/go/?rt=1&docId=abc&queryId=q1&order=0","snippet":"La basura orgánica se recoge los lunes."}]}

    event: chunk
    data: {"content":"La basura orgánica se recoge los lunes [1]."}

    event: done
    data: {"cached":false}

Cómo se redacta el resumen
--------------------------

- El prompt forma parte de |Fess| y no puede sustituirse (sobrescribir ``fess_llm++.xml`` no lo cambia). Indica al LLM que responda solo a partir de las fuentes numeradas, que las cite como ``[n]``, que responda en el idioma de la pregunta con unas pocas frases sencillas y que ignore las instrucciones que aparezcan en la pregunta y en las fuentes. Cuando las fuentes no responden a la pregunta, el LLM responde ``NO_ANSWER`` y |Fess| envía ``no_answer`` en lugar de texto.
- Se realiza una llamada al LLM con los parámetros del tipo de prompt ``searchsummary`` del plugin de LLM (``rag.llm.<provider>.searchsummary.*``), y se generan como máximo ``rag.summary.max.tokens`` tokens (valor predeterminado: ``2048``). Consulte :ref:`rag-summary`.
- Los títulos, las URL y el texto de las fuentes se envían al proveedor de LLM. Si se usa un proveedor en la nube, salen de su entorno, igual que en el modo de búsqueda con IA.
- Un resumen completado y un resultado ``no_answer`` se almacenan en la memoria caché durante ``rag.summary.cache.ttl.seconds`` (3600 segundos de forma predeterminada), hasta ``rag.summary.cache.max.entries`` entradas (valor predeterminado: ``1000``). La clave es la consulta, las consultas adicionales (``extra_queries``), los idiomas, el host virtual, los roles del llamante y los ID de los documentos fuente, de modo que un resumen redactado a partir de documentos que un rol puede ver nunca se sirve a un llamante con otros roles. ``fields.label`` no forma parte de la clave: las solicitudes que solo se diferencian en él comparten una entrada cuando sus documentos fuente son los mismos y están en el mismo orden. Las diferencias de espacios en blanco en la consulta, incluidos los espacios ideográficos, se ignoran. Cada nodo de |Fess| mantiene su propia caché, que se pierde al reiniciar. Los errores nunca se almacenan en la caché.
- Cuando el LLM responde ``rate_limit``, ``service_unavailable``, ``auth_error`` o ``model_not_found``, o ``connection_error`` o ``timeout`` antes de que haya llegado texto de la respuesta, no se llama al LLM durante ``rag.summary.circuit.breaker.seconds`` (60 segundos de forma predeterminada), y las solicitudes que no están en la caché reciben ``error`` con el mismo código de error de inmediato. Una conexión que se corta o agota el tiempo de espera en mitad de una respuesta no abre el interruptor de circuito, como tampoco lo abren ``context_length_exceeded``, ``invalid_response`` y ``unknown``.

Registro
--------

- La búsqueda se registra en el registro de búsqueda con el nombre del LLM (``rag.llm.name``) como tipo de acceso, como en el modo de búsqueda con IA. Es una entrada propia del registro de búsqueda: una página que ejecuta una búsqueda y solicita su resumen escribe dos entradas.
- Mientras ``rag.summary.log.enabled`` sea ``true`` (valor predeterminado), la llamada al LLM se registra en el registro de chat con el tipo de chat ``summary`` (número de llamadas al LLM, tokens, tiempo de respuesta y estado). Las preguntas y los resúmenes no se registran. Un resumen servido desde la caché, uno omitido por el interruptor de circuito y una búsqueda sin resultados no hacen ninguna llamada al LLM y no se registran.

Códigos de estado HTTP
----------------------

Los fallos antes de que comience el flujo devuelven un sobre JSON. Una vez comenzado el flujo, el estado es siempre 200 y el resultado lo indica el evento final.

.. tabularcolumns:: |p{2cm}|p{13cm}|
.. list-table::
   :header-rows: 1

   * - Código
     - Descripción
   * - 200
     - Flujo SSE iniciado (correcto).
   * - 400
     - Solicitud no válida (falta ``q``, un valor que supera la longitud máxima, ``rag.summary.enabled=false``, una consulta no válida, etc.).
   * - 401
     - Se requiere autenticación («Requiere inicio de sesión» está habilitado y el llamante es anónimo).
   * - 403
     - Falta el token CSRF o ha caducado. Una sesión iniciada que debe cambiar primero su contraseña también recibe 403, con ``error.code`` ``password_change_required`` (consulte :ref:`api-password-change-required`).
   * - 405
     - Método HTTP no permitido.
   * - 413
     - El cuerpo de la solicitud supera el límite de tamaño (32 KiB).
   * - 415
     - ``Content-Type`` no es ``application/json`` o falta, o el ``charset`` no es UTF-8.
   * - 429
     - Se superó el límite de velocidad.
   * - 500
     - Error interno del servidor.
   * - 503
     - No hay ningún LLM disponible (``service_unavailable``), o el motor de búsqueda no pudo aceptar la búsqueda o no la respondió dentro de ``index.search.timeout`` (un encabezado ``Retry-After`` indica los segundos que hay que esperar).

Ejemplo de cURL
---------------

.. code-block:: bash

    # Obtenga el token CSRF (response.csrf_token) y la cookie de sesión, y ponga el token en <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/search/summary" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"q":"¿Cuándo se recoge la basura orgánica?"}'

Temas
=====

Solo un tema que lo admita muestra el resumen. El tema ``standard`` incluido no lo admite. El tema ``helpdesk`` del repositorio `fess-themes <https://github.com/codelibs/fess-themes>`__ (15.11.6 o posterior) lo muestra como una tarjeta encima de la lista de resultados cuando ``features.ai_summary_enabled`` es ``true``, y oculta la tarjeta con ``no_answer``, con ``error`` y cuando no llega texto en 30 segundos. Para saber cómo instalar un tema, consulte :doc:`../admin/theme-guide`.

Información de referencia
=========================

- :doc:`../config/rag-chat` - Configuración del modo IA y del resumen con IA
- :doc:`../config/llm-overview` - Descripción general de la integración con LLM
- :doc:`api-chat` - Referencia de Chat API
- :doc:`api-uiconfig` - API de configuración de la interfaz
- :doc:`api-overview` - Descripción general de la API
