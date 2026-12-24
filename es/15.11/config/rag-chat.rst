========================================================
Configuración de la funcionalidad de modo de búsqueda IA
========================================================

.. note::

   Esta función es experimental. En una versión futura puede cambiar de forma incompatible o eliminarse (consulte :doc:`experimental-features`). Si observa algún problema, háganoslo saber en el foro o por otra vía.

Descripción general
===================

El modo de búsqueda IA (RAG: Retrieval-Augmented Generation) es una funcionalidad que extiende los resultados de búsqueda de |Fess| con LLM (Modelo de Lenguaje Grande),
proporcionando información en formato de diálogo. Los usuarios pueden hacer preguntas en lenguaje natural
y obtener respuestas detalladas basadas en los resultados de búsqueda.

En |Fess| 15.6, la funcionalidad LLM ha sido separada como plugins ``fess-llm-*``.
La configuración del núcleo y la configuración específica del proveedor LLM se realizan en ``fess_config.properties``,
y la selección del proveedor LLM (``rag.llm.name``) se realiza desde ``system.properties`` o la pantalla de administración.

Pipeline de recuperación
========================

El modo de búsqueda IA obtiene sus documentos de origen a través del pipeline estándar de búsqueda de |Fess| (rank fusion), no de un índice vectorial dedicado, con el control de acceso basado en roles y etiquetas habitual de |Fess|. Por defecto se usa búsqueda por palabras clave (BM25); el LLM no realiza por sí mismo la búsqueda, el ranking ni el embedding de los documentos.

Los dos tipos de solicitud ejecutan pipelines ligeramente distintos:

- ``POST /api/v2/chat/stream`` (usado por la interfaz web) ejecuta el flujo completo: **análisis de intención → búsqueda → evaluación de relevancia por el LLM → obtención de contenido → generación de la respuesta** (en streaming).
- ``POST /api/v2/chat`` (sin streaming) ejecuta un flujo más corto: **análisis de intención → búsqueda → generación de la respuesta** (sin fase de evaluación de relevancia ni una fase independiente de obtención de contenido).

En el flujo de streaming, una llamada adicional al LLM **evalúa los resultados de búsqueda** y conserva únicamente los documentos que considera relevantes antes de generar la respuesta.

Cómo funciona el modo de búsqueda IA
====================================

El modo de búsqueda IA opera con el siguiente flujo de múltiples etapas.

1. **Fase de análisis de intención**: Analiza la pregunta del usuario y extrae las palabras clave más adecuadas para la búsqueda
2. **Fase de búsqueda**: Busca documentos usando el motor de búsqueda de |Fess| con las palabras clave extraídas
3. **Fallback de regeneración de consulta**: Cuando no se encuentran resultados, el LLM regenera la consulta y reintenta
4. **Fase de evaluación**: Evalúa la relevancia de los resultados de búsqueda y selecciona los documentos más apropiados
5. **Fase de generación**: El LLM genera una respuesta basada en los documentos seleccionados
6. **Fase de salida**: Devuelve la respuesta y la información de fuentes al usuario (con renderizado Markdown)

Este flujo permite respuestas de alta calidad con comprensión del contexto, superiores a la simple búsqueda por palabras clave.
La regeneración de consultas mejora la cobertura de respuestas cuando la consulta de búsqueda inicial no es óptima.

Configuración básica
====================

La configuración de la funcionalidad de modo de búsqueda IA se divide en configuración del núcleo y configuración del proveedor.

Configuración del núcleo (fess_config.properties)
--------------------------------------------------

Configuración básica para habilitar la funcionalidad de modo de búsqueda IA.
Se configura en ``app/WEB-INF/classes/fess_config.properties``.

::

    # Habilitar la funcionalidad de modo de búsqueda IA
    rag.chat.enabled=true

Configuración del proveedor (system.properties / pantalla de administración)
-----------------------------------------------------------------------------

La selección del proveedor LLM se realiza en la pantalla de administración o en las propiedades del sistema.

**Al configurar desde la pantalla de administración**:

Seleccione el proveedor LLM a usar en la pantalla de configuración de Administración > Sistema > General.

**Al configurar en system.properties**:

::

    # Seleccionar el proveedor LLM (ollama, openai, gemini, bedrock, claude)
    rag.llm.name=ollama

Para la configuración detallada del proveedor LLM, consulte lo siguiente:

- :doc:`llm-ollama` - Configuración de Ollama
- :doc:`llm-openai` - Configuración de OpenAI
- :doc:`llm-gemini` - Configuración de Google Gemini
- :doc:`llm-bedrock` - Configuración de Amazon Bedrock
- :doc:`llm-claude` - Configuración de Anthropic Claude

Referencia rápida de rutas de configuración
===========================================

En |Fess| 15.11 los parámetros están divididos en dos familias: la familia FessConfig
(``fess_config.properties``) y la familia SystemProperty (``system.properties``,
persistida en OpenSearch). Las rutas de configuración difieren; no las mezcle.

.. list-table::
   :header-rows: 1
   :widths: 35 18 32 15

   * - Propiedad
     - Familia
     - Paso vía Docker / opciones JVM
     - UI Admin
   * - ``rag.chat.enabled``
     - FessConfig
     - ``-Dfess.config.rag.chat.enabled=true``
     - No
   * - ``rag.summary.enabled``
     - FessConfig
     - ``-Dfess.config.rag.summary.enabled=true``
     - No
   * - ``rag.llm.name``
     - SystemProperty
     - ``-Dfess.system.rag.llm.name=gemini`` (solo como valor inicial por defecto)
     - Sí (Configuración general)
   * - ``rag.llm.gemini.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.gemini.api.key=...``
     - No
   * - ``rag.llm.gemini.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.gemini.model=...``
     - No
   * - ``rag.llm.openai.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.openai.api.key=...``
     - No
   * - ``rag.llm.openai.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.openai.model=...``
     - No
   * - ``rag.llm.ollama.api.url``
     - FessConfig
     - ``-Dfess.config.rag.llm.ollama.api.url=...``
     - No
   * - ``rag.llm.bedrock.region``
     - FessConfig
     - ``-Dfess.config.rag.llm.bedrock.region=...``
     - No
   * - ``rag.llm.bedrock.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.bedrock.model=...``
     - No
   * - ``rag.llm.claude.api.key``
     - FessConfig
     - ``-Dfess.config.rag.llm.claude.api.key=...``
     - No
   * - ``rag.llm.claude.model``
     - FessConfig
     - ``-Dfess.config.rag.llm.claude.model=...``
     - No

.. note::

   Pase una clave de API (``rag.llm.*.api.key``) mediante una variable de entorno como ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY``, no como una opción ``-D`` (consulte :ref:`config-env-override`). Con una opción como ``-Dfess.config.rag.llm.gemini.api.key=...`` de la tabla anterior, el valor aparece en la lista de procesos y se escribe una advertencia al iniciar.

.. note::

   ``rag.llm.type`` es el nombre de propiedad heredado de |Fess| 15.5 y anteriores.
   En 15.6 y posteriores se renombró a ``rag.llm.name``; los valores escritos bajo
   ``rag.llm.type`` no se leen.

Lista de configuración del núcleo
==================================

Lista de configuraciones del núcleo que se pueden configurar en ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - Propiedad
     - Descripción
     - Predeterminado
   * - ``rag.chat.enabled``
     - Habilitar la funcionalidad de modo de búsqueda IA
     - ``false``
   * - ``rag.chat.context.max.documents``
     - Número máximo de documentos a incluir en el contexto
     - ``5``
   * - ``rag.chat.session.timeout.minutes``
     - Tiempo de espera de la sesión (minutos)
     - ``30``
   * - ``rag.chat.session.max.size``
     - Número máximo de sesiones que se pueden mantener simultáneamente
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - Número máximo de mensajes a mantener en el historial de conversación
     - ``30``
   * - ``rag.chat.content.fields``
     - Campos a obtener de los documentos
     - ``title,url,content,doc_id,content_title,content_description``
   * - ``rag.chat.message.max.length``
     - Número máximo de caracteres del mensaje del usuario. Este valor se lee como System Property. Configúrelo mediante System Properties o ``-Dfess.system.rag.chat.message.max.length``.
     - ``4000``
   * - ``rag.chat.highlight.fragment.size``
     - Tamaño del fragmento de resaltado de búsqueda
     - ``500``
   * - ``rag.chat.highlight.number.of.fragments``
     - Número de fragmentos de resaltado de búsqueda
     - ``3``
   * - ``rag.chat.content.fulltext.max.length``
     - Umbral por encima del cual los documentos (según ``content_length``) usan pasajes resaltados en lugar del texto completo en el contexto de la respuesta
     - ``3000``
   * - ``rag.chat.answer.highlight.fragment.size``
     - Tamaño del fragmento de resaltado al extraer pasajes de documentos grandes para el contexto de la respuesta
     - ``1000``
   * - ``rag.chat.answer.highlight.number.of.fragments``
     - Número de fragmentos de resaltado al extraer pasajes de documentos grandes para el contexto de la respuesta
     - ``5``
   * - ``rag.chat.history.assistant.content``
     - Tipo de contenido a incluir en el historial del asistente ( ``full`` / ``smart_summary`` / ``source_titles`` / ``source_titles_and_urls`` / ``truncated`` / ``none`` )
     - ``smart_summary``
   * - ``rag.chat.history.titles.max.count``
     - Número máximo de títulos de documentos referenciados que se conservan por turno en el modo ``smart_summary``
     - ``5``

Parámetros de generación
========================

En |Fess| 15.11, los parámetros de generación (número máximo de tokens, temperature, etc.) se configuran por proveedor
y por tipo de prompt. Estas configuraciones se gestionan como configuración de cada plugin ``fess-llm-*``,
no como configuración del núcleo.

Para los detalles, consulte la documentación de cada proveedor:

- :doc:`llm-ollama` - Configuración de parámetros de generación de Ollama
- :doc:`llm-openai` - Configuración de parámetros de generación de OpenAI
- :doc:`llm-gemini` - Configuración de parámetros de generación de Google Gemini
- :doc:`llm-bedrock` - Configuración de parámetros de generación de Amazon Bedrock
- :doc:`llm-claude` - Configuración de parámetros de generación de Anthropic Claude

Configuración de contexto
==========================

Configuración del contexto pasado al LLM desde los resultados de búsqueda.

Configuración del núcleo
------------------------

Las siguientes configuraciones se realizan en ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Predeterminado
   * - ``rag.chat.context.max.documents``
     - Número máximo de documentos a incluir en el contexto
     - ``5``
   * - ``rag.chat.content.fields``
     - Campos a obtener de los documentos
     - ``title,url,content,doc_id,content_title,content_description``

Configuración específica del proveedor
---------------------------------------

Las siguientes configuraciones se realizan en ``fess_config.properties`` por proveedor.

- ``rag.llm.{provider}.{promptType}.context.max.chars`` - Número máximo de caracteres del contexto
- ``rag.llm.{provider}.chat.evaluation.max.relevant.docs`` - Número máximo de documentos relevantes a seleccionar en la fase de evaluación

En ``{provider}`` va el nombre del proveedor como ``ollama``, ``openai``, ``gemini``, ``bedrock``, ``claude``, etc.
En ``{promptType}`` va el tipo de prompt como ``intent``, ``evaluation``, ``answer``, ``summary``, ``faq``, ``queryregeneration``, ``unclear``, ``noresults``, ``docnotfound``, ``direct``, etc.
Los tipos de prompt soportados están definidos en la implementación ``*LlmClient`` de cada plugin.

Para los detalles, consulte la documentación de cada proveedor.

Campos de contenido
-------------------

Campos que pueden especificarse en ``rag.chat.content.fields``:

- ``title`` - Título del documento
- ``url`` - URL del documento
- ``content`` - Cuerpo del documento
- ``doc_id`` - ID del documento
- ``content_title`` - Título del contenido
- ``content_description`` - Descripción del contenido

Prompt del sistema
==================

En |Fess| 15.11, los prompts del sistema están definidos en el DI XML (``fess_llm++.xml``) de cada plugin ``fess-llm-*``,
no en archivos de propiedades.

Personalización de prompts
--------------------------

Para personalizar los prompts del sistema, vuelva a definir el componente del plugin.

1. Obtenga ``fess_llm++.xml`` del archivo JAR del plugin en uso
2. Cree ``fess_llm+<nombre del componente>.xml`` (por ejemplo, ``fess_llm+openaiLlmClient.xml``) en ``app/WEB-INF/classes/``, con la definición completa del componente y los cambios necesarios
3. No coloque una copia del propio ``fess_llm++.xml`` en ``app/WEB-INF/classes/``. El componente se registra dos veces y |Fess| no se inicia

Para más detalles, consulte :doc:`llm-overview`.

Para cada tipo de prompt (análisis de intención, evaluación, generación), están definidos diferentes
prompts del sistema, optimizados según el uso.

Para los detalles, consulte la documentación de cada proveedor:

- :doc:`llm-ollama` - Configuración de prompts de Ollama
- :doc:`llm-openai` - Configuración de prompts de OpenAI
- :doc:`llm-gemini` - Configuración de prompts de Google Gemini
- :doc:`llm-bedrock` - Configuración de prompts de Amazon Bedrock
- :doc:`llm-claude` - Configuración de prompts de Anthropic Claude

Gestión de sesiones
===================

Configuración relacionada con la gestión de sesiones de chat.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Predeterminado
   * - ``rag.chat.session.timeout.minutes``
     - Tiempo de espera de la sesión (minutos)
     - ``30``
   * - ``rag.chat.session.max.size``
     - Número máximo de sesiones que se pueden mantener simultáneamente
     - ``10000``
   * - ``rag.chat.history.max.messages``
     - Número máximo de mensajes a mantener en el historial de conversación
     - ``30``

Comportamiento de sesiones
--------------------------

- Cuando un usuario inicia un nuevo chat, se crea una nueva sesión
- El historial de conversación se guarda en la sesión, permitiendo diálogo con contexto mantenido
- Las sesiones se eliminan automáticamente después del tiempo de espera
- Cuando el historial de conversación excede el número máximo de mensajes, los mensajes antiguos se eliminan
- Las sesiones (el historial de conversación) se guardan en la memoria de cada nodo de |Fess|. Se pierden al reiniciar |Fess|, y un chat que indique un ``session_id`` anterior inicia entonces una sesión nueva
- Los nodos no comparten las sesiones de chat (``FESS_SESSION_STORE=opensearch`` no las incluye). Con varios nodos, configure sesiones persistentes (sticky sessions) en el balanceador de carga

Control de concurrencia
=======================

El número de solicitudes simultáneas al LLM se controla por proveedor en ``fess_config.properties``.

::

    # Número máximo de solicitudes simultáneas por proveedor (predeterminado: 5)
    rag.llm.ollama.max.concurrent.requests=5
    rag.llm.openai.max.concurrent.requests=5
    rag.llm.gemini.max.concurrent.requests=5

    # Tiempo de espera para adquirir un permiso de concurrencia (milisegundos, predeterminado: 30000)
    rag.llm.ollama.concurrency.wait.timeout=30000

Consideraciones del control de concurrencia
--------------------------------------------

- Configure también teniendo en cuenta los límites de tasa del lado del proveedor LLM
- En entornos de alta carga, se recomienda configurar valores más pequeños
- Cuando se alcanza el límite del número de solicitudes simultáneas, las solicitudes entran en cola y se procesan en orden
- Si la espera para adquirir un permiso supera ``concurrency.wait.timeout``, la solicitud falla con un error de tiempo de espera agotado

Límites por llamante
--------------------

Los ajustes anteriores limitan las solicitudes al LLM. La Chat API limita además a cada llamante (por usuario para los que han iniciado sesión, por IP del cliente para los invitados). Configure lo siguiente en ``system.properties``.

.. list-table::
   :header-rows: 1
   :widths: 45 40 15

   * - Propiedad
     - Descripción
     - Predeterminado
   * - ``api.chat.rate.limit.per.user.per.minute``
     - Máximo de solicitudes por minuto. ``0`` o menos lo desactiva
     - ``30``
   * - ``api.chat.max.concurrent.requests.per.user``
     - Máximo de solicitudes en ejecución simultánea. ``0`` o menos lo desactiva
     - ``3``

Consulte :doc:`../api/api-chat` para más detalles.

Modo de historial de conversación
==================================

``rag.chat.history.assistant.content`` controla cómo se almacenan las respuestas del asistente en el historial de conversación.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Modo
     - Descripción
   * - ``smart_summary``
     - (Predeterminado) Omite el cuerpo de la respuesta del asistente y conserva, por turno, únicamente la consulta de búsqueda pasada y los títulos de los documentos referenciados (los primeros, hasta ``rag.chat.history.titles.max.count`` elementos)
   * - ``full``
     - Preserva la respuesta completa tal cual
   * - ``source_titles``
     - Preserva solo los títulos de las fuentes
   * - ``source_titles_and_urls``
     - Preserva los títulos y URLs de las fuentes
   * - ``truncated``
     - Trunca la respuesta al límite máximo de caracteres
   * - ``none``
     - No preserva el historial

.. note::

   En el modo ``smart_summary``, el cuerpo de la respuesta se reemplaza por la consulta de búsqueda y los títulos referenciados, preservando el contexto de forma eficiente y reduciendo el uso de tokens.
   Los pares de mensajes de usuario y asistente se agrupan como turnos y se empaquetan óptimamente dentro de un presupuesto de caracteres.
   Los límites máximos de caracteres para el historial y el resumen son gestionados por la implementación ``LlmClient`` de cada plugin ``fess-llm-*``.

Regeneración de consulta
========================

Cuando no se encuentran resultados de búsqueda o no se identifican resultados relevantes, el LLM regenera automáticamente la consulta y reintenta la búsqueda.

- Con cero resultados de búsqueda: Regeneración de consulta con razón ``no_results``
- Cuando no se encuentran documentos relevantes: Regeneración de consulta con razón ``no_relevant_results``
- Recurre a la consulta original si la regeneración falla

Esta funcionalidad está habilitada por defecto e integrada en los flujos RAG síncronos y de streaming.
Los prompts de regeneración de consulta se definen en cada plugin ``fess-llm-*``.

Renderizado Markdown
====================

Las respuestas del modo de búsqueda IA se renderizan en formato Markdown.

- Las respuestas del LLM se analizan como Markdown y se convierten a HTML
- El HTML convertido se sanitiza, permitiendo solo etiquetas y atributos seguros
- Soporta encabezados, listas, bloques de código, tablas, enlaces y otras sintaxis Markdown
- Del lado del cliente se usa ``marked.js`` y ``DOMPurify``; del lado del servidor se usa el sanitizador OWASP

Uso de la API
=============

La funcionalidad de modo de búsqueda IA está disponible a través de la API REST (v2).
La URL base es ``http://<nombre del servidor>/api/v2/``.

La Chat API proporciona los siguientes tres endpoints:

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Endpoint
     - Descripción
   * - ``POST /api/v2/chat``
     - Completado de chat RAG por lotes (sin streaming)
   * - ``POST /api/v2/chat/stream``
     - Completado de chat RAG en streaming (Server-Sent Events)
   * - ``DELETE /api/v2/chat/sessions/{session_id}``
     - Borrar el historial de conversación de una sesión

Las solicitudes se envían con cuerpo JSON usando ``Content-Type: application/json``.
Las solicitudes que modifican el estado (``POST`` / ``DELETE``) requieren el token CSRF (encabezado ``X-Fess-CSRF-Token``).
Las respuestas se almacenan en el sobre común ``response``.

.. note::

   Los endpoints de parámetros de formulario de la familia ``/api/v1/chat`` disponibles en |Fess| 15.5 y anteriores han sido eliminados.
   En la versión 15.11, utilice la API basada en JSON de ``/api/v2/``.

API sin streaming
-----------------

Endpoint: ``POST /api/v2/chat``

Cuerpo de la solicitud (JSON):

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Campo
     - Requerido
     - Descripción
   * - ``message``
     - Sí
     - Mensaje del usuario
   * - ``session_id``
     - No
     - ID de sesión (para continuar la conversación). Si se omite, el servidor lo crea y lo devuelve en la respuesta
   * - ``fields``
     - No
     - Campos de filtro opcionales para el paso de recuperación (objeto)
   * - ``fields.label``
     - No
     - Filtro de búsqueda por etiqueta
   * - ``extra_queries``
     - No
     - Expresiones de consulta adicionales para filtros de faceta

Ejemplo de solicitud:

.. code-block:: bash

    # Obtenga el token CSRF (response.csrf_token) y la cookie de sesión, y ponga el token en <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -d '{"message":"Por favor, explícame cómo instalar Fess"}'

Ejemplo de respuesta:

.. code-block:: json

    {
      "response": {
        "status": 0,
        "session_id": "abc123",
        "content": "El método de instalación de Fess es...",
        "sources": [
          {
            "rank": 1,
            "title": "Guía de instalación",
            "url": "https://...",
            "doc_id": "...",
            "snippet": "..."
          }
        ]
      }
    }

API de streaming
----------------

Endpoint: ``POST /api/v2/chat/stream``

El cuerpo de la solicitud es el mismo que ``POST /api/v2/chat`` (JSON).
La respuesta se transmite en formato Server-Sent Events (SSE).

Ejemplo de solicitud:

.. code-block:: bash

    # Obtenga el token CSRF (response.csrf_token) y la cookie de sesión, y ponga el token en <token>
    curl -c cookies.txt -b cookies.txt "http://localhost:8080/api/v2/ui/config"

    curl -X POST "http://localhost:8080/api/v2/chat/stream" \
         -b cookies.txt \
         -H "Content-Type: application/json" \
         -H "X-Fess-CSRF-Token: <token>" \
         -H "Accept: text/event-stream" \
         --no-buffer \
         -d '{"message":"Por favor, explícame las características de Fess"}'

Eventos SSE:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Evento
     - Descripción (payload)
   * - ``phase``
     - Inicio/fin de fase de procesamiento (``{ phase, status, message?, keywords?, hit_count?, ... }``). Fases: ``intent``, ``search``, ``evaluate``, ``fetch``, ``answer``
   * - ``chunk``
     - Fragmento de texto generado (``{ content }``)
   * - ``retry``
     - Notificado cuando se reintenta una solicitud al LLM (``{ phase, operation, attempt, max_attempts, sleep_ms, cause? }``)
   * - ``waiting``
     - Progreso de una fase de larga duración, como la espera para adquirir un permiso de concurrencia (``{ phase, reason, elapsed_ms, timeout_ms }``)
   * - ``fallback``
     - Notificado cuando la consulta se regenera por cero resultados u otras causas (``{ phase, reason, original_query?, new_query? }``, razón: ``no_results`` o ``no_relevant_results``)
   * - ``warning``
     - Notificado al producirse una advertencia recuperable (``{ phase, code, detail? }``, por ejemplo agotamiento de tokens en modelos de razonamiento)
   * - ``sources``
     - Información de documentos de referencia (``{ sources: [...] }``)
   * - ``done``
     - Procesamiento completado (``{ session_id, html_content? }``). ``html_content`` contiene la cadena HTML renderizada desde Markdown
   * - ``error``
     - Fallo terminal a mitad del stream (``{ phase?, message, error_code }``). Cubre tiempo de espera agotado, longitud de contexto excedida, modelo no encontrado, respuesta inválida y errores de conexión

Borrar una sesión
-----------------

Endpoint: ``DELETE /api/v2/chat/sessions/{session_id}``

Borra el historial de conversación de la sesión especificada. Devuelve ``cleared: true`` si tiene éxito.

Para la documentación completa de la API (autenticación, CSRF, límites de tasa, códigos HTTP), consulte :doc:`../api/api-chat`.

Interfaz web
============

En la interfaz web de |Fess|, puede usar la funcionalidad de modo de búsqueda IA desde la pantalla de búsqueda.

Iniciar chat
------------

1. Acceda a la pantalla de búsqueda de |Fess|
2. Haga clic en el icono de chat
3. Se mostrará el panel de chat

Usar chat
---------

1. Ingrese una pregunta en el cuadro de texto
2. Haga clic en el botón de enviar o presione la tecla Enter
3. Se mostrará la respuesta del asistente de IA
4. La respuesta incluye enlaces a las fuentes de referencia

Continuar conversación
----------------------

- Puede continuar la conversación dentro de la misma sesión de chat
- Las respuestas consideran el contexto de las preguntas anteriores
- Hacer clic en "Nueva conversación" reinicia la sesión

.. _rag-summary:

Resumen con IA
==============

.. note::

   El resumen con IA es experimental, igual que el modo de búsqueda con IA (consulte :doc:`experimental-features`).

El resumen con IA redacta una respuesta breve a partir de los primeros resultados de una búsqueda, con citas como ``[1]``, para que un tema pueda mostrarla encima de los resultados de búsqueda. Es una función independiente del chat: no crea ninguna sesión, hace una sola llamada al LLM y no necesita ``rag.chat.enabled``. Se utiliza mediante ``POST /api/v2/search/summary`` (consulte :doc:`../api/api-summary`). El tema debe admitirlo; el tema ``bootstrap`` incluido no lo admite, y el tema ``helpdesk`` del repositorio `fess-themes <https://github.com/codelibs/fess-themes>`__ (15.11.6 o posterior) sí.

Habilitar el resumen con IA
---------------------------

1. Instale el plugin ``fess-llm-*`` del proveedor de LLM y selecciónelo con ``rag.llm.name`` (consulte :doc:`llm-overview`).
2. Establezca lo siguiente en ``app/WEB-INF/classes/fess_config.properties`` (en Docker, ``-Dfess.config.rag.summary.enabled=true`` en ``FESS_JAVA_OPTS`` o la variable de entorno ``FESS_CONFIG_RAG_SUMMARY_ENABLED=true``) y reinicie |Fess|.

   ::

       rag.summary.enabled=true

3. Utilice un tema que lo admita y compruebe que ``features.ai_summary_enabled`` de ``GET /api/v2/ui/config`` es ``true``.

``rag.summary.enabled`` es una propiedad de la familia FessConfig y no se puede establecer en la pantalla de administración. Mientras está habilitada, |Fess| escribe una advertencia en ``fess.log`` al iniciarse (consulte :doc:`experimental-features`). La comprobación de disponibilidad del LLM también se ejecuta aunque ``rag.chat.enabled`` sea ``false``. Si hay un plugin de LLM instalado, el proveedor de LLM y el nivel de registro del LLM se pueden establecer entonces en Administración > Sistema > General, sección "LLM".

Ajustes del resumen con IA
--------------------------

Los siguientes ajustes se configuran en ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 40 45 15

   * - Propiedad
     - Descripción
     - Valor predeterminado
   * - ``rag.summary.enabled``
     - Habilita el resumen con IA (``POST /api/v2/search/summary``). Debe haber un LLM configurado con ``rag.llm.name``; no se necesita ``rag.chat.enabled``.
     - ``false``
   * - ``rag.summary.context.max.documents``
     - Número de primeros resultados de búsqueda a partir de los cuales se redacta el resumen y que este cita como ``[1]``, ``[2]``, ...
     - ``5``
   * - ``rag.summary.context.max.chars``
     - Número máximo de caracteres de cada resultado que se entregan al LLM.
     - ``1500``
   * - ``rag.summary.log.enabled``
     - Registra el uso del resumen con IA en el registro de chat. ``rag.chat.log.enabled`` se aplica solo al chat.
     - ``true``
   * - ``rag.summary.circuit.breaker.seconds``
     - Segundos durante los cuales no se llama al LLM después de que haya respondido ``rate_limit``, ``service_unavailable``, ``auth_error`` o ``model_not_found``, o después de un ``connection_error`` o ``timeout`` antes de que llegara texto de la respuesta. En ese tiempo, una solicitud que no está en la caché recibe de inmediato un evento ``error``. Un valor de ``0`` o inferior deshabilita el interruptor de circuito (circuit breaker).
     - ``60``
   * - ``rag.summary.rate.limit.notice.enabled``
     - Permite que un tema indique que el resumen no está disponible cuando se ha superado su límite de velocidad (por el LLM o por ``api.summary.rate.limit.per.user.per.minute``), en lugar de limitarse a ocultarlo. Se informa como ``features.ai_summary_rate_limit_notice`` de ``GET /api/v2/ui/config``.
     - ``true``
   * - ``rag.summary.cache.max.entries``
     - Número máximo de resúmenes en caché por nodo de |Fess|. Por encima de este valor se eliminan los menos usados recientemente. Un valor de ``0`` o inferior deshabilita la caché.
     - ``1000``
   * - ``rag.summary.cache.ttl.seconds``
     - Segundos durante los cuales se sirve un resumen en caché. Un valor de ``0`` o inferior deshabilita la caché.
     - ``3600``
   * - ``rag.summary.max.tokens``
     - Límite superior de tokens que el LLM puede generar para un resumen, aplicado después de los ajustes del tipo de prompt ``searchsummary`` descritos a continuación. Un valor de ``0`` o inferior mantiene lo que el plugin de LLM establece para el tipo de prompt ``searchsummary``.
     - ``2048``
   * - ``api.summary.rate.limit.per.user.per.minute``
     - Número máximo de solicitudes de resumen por minuto para cada usuario (para cada IP de cliente en el caso de un invitado). Un valor de ``0`` o inferior deshabilita el límite.
     - ``30``
   * - ``api.summary.stream.keepalive.interval.ms``
     - Intervalo, en milisegundos, entre los comentarios keep-alive de SSE que se envían mientras se transmite el resumen. Un valor de ``0`` o inferior los deshabilita. Es independiente de ``api.chat.stream.keepalive.interval.ms`` del chat.
     - ``15000``

Ajustes del tipo de prompt
--------------------------

El prompt del resumen con IA está integrado en |Fess|. No se lee del ``fess_llm++.xml`` del plugin, por lo que sobrescribir ese archivo no lo cambia. La solicitud al LLM usa los parámetros del tipo de prompt ``searchsummary`` del plugin de LLM. Este tipo de prompt es exclusivo del resumen con IA y se ajusta por separado del tipo de prompt ``summary`` del chat (modo de búsqueda con IA). Estas claves se aplican al resumen con IA:

- ``rag.llm.{provider}.searchsummary.temperature``
- ``rag.llm.{provider}.searchsummary.max.tokens``
- ``rag.llm.{provider}.searchsummary.thinking.budget``
- las claves específicas del proveedor para el tipo de prompt ``searchsummary``, como ``rag.llm.ollama.searchsummary.thinking.level``, ``rag.llm.openai.searchsummary.reasoning.effort`` y ``rag.llm.bedrock.searchsummary.additional.model.request.fields``

``{provider}`` se sustituye por el nombre del proveedor. Para los valores y los valores predeterminados, consulte las páginas de cada proveedor (:doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini`, :doc:`llm-bedrock`, :doc:`llm-claude`). Los plugins de LLM de 15.11 asignan a ``searchsummary`` los mismos valores predeterminados integrados de los parámetros de generación (como temperature y max.tokens) que a ``summary``. El plugin openai además establece en ``low`` el ``reasoning.effort`` de ``searchsummary``. El resumen con IA no usa ``rag.llm.{provider}.searchsummary.context.max.chars``; usa ``rag.summary.context.max.chars``. El límite de concurrencia del proveedor (``rag.llm.{provider}.max.concurrent.requests``) se comparte con el chat.

Notas
-----

- Los títulos, las URL y el texto de los primeros resultados que el usuario puede buscar se envían al proveedor de LLM. Si se usa un proveedor en la nube, salen de su entorno.
- El resumen se redacta solo a partir de los resultados de la búsqueda, con el mismo filtro de roles que la búsqueda. Los ajustes del chat como ``rag.chat.permissions``, ``rag.chat.labels`` y ``rag.chat.response.language`` no se aplican; el resumen se redacta en el idioma de la pregunta.
- El uso de cada llamada al LLM se registra en el registro de chat (tipo de chat ``summary``) mientras ``rag.summary.log.enabled`` sea ``true`` (valor predeterminado), y se muestra en la pestaña "Resumen con IA" de la pantalla de registro de búsqueda; las preguntas y los resúmenes no se registran. La búsqueda se registra en el registro de búsqueda con el nombre del LLM como tipo de acceso.
- Para la API, los eventos y la caché, consulte :doc:`../api/api-summary`.

Solución de problemas
=====================

El botón del modo IA no aparece en la pantalla de búsqueda
----------------------------------------------------------

**Síntoma**: El botón del modo IA no aparece en el encabezado de los resultados
de búsqueda y al acceder a ``/chat`` se redirige a la página principal.

**Lista de verificación**: revise los siguientes puntos en orden.

1. ¿Está ``rag.chat.enabled=true`` configurado?

   - Docker: ¿``-Dfess.config.rag.chat.enabled=true`` está incluido en ``FESS_JAVA_OPTS``?
   - Instalación por paquete: ¿está escrito en ``app/WEB-INF/classes/fess_config.properties``?

2. ¿Está instalado el plugin ``fess-llm-*`` correspondiente?

   - Docker: ``FESS_PLUGINS=fess-llm-gemini:15.11.0`` (o ``fess-llm-openai`` / ``fess-llm-ollama`` / ``fess-llm-bedrock`` / ``fess-llm-claude``) debe estar definido
   - Instalación por paquete: el JAR debe estar en ``app/WEB-INF/plugin/``
   - El registro de inicio debe incluir ``Installing fess-llm-XXX-15.11.0.jar``

3. ¿Coincide ``rag.llm.name`` con un plugin instalado?

   - El valor por defecto es ``ollama``. Si solo el plugin Gemini está instalado, debe definir explícitamente ``gemini`` (igualmente ``openai`` para el plugin OpenAI)
   - Método (a): editar ``rag.llm.name`` desde Administración > Sistema > General (sección "LLM") y guardar
   - Método (b): incluir ``-Dfess.system.rag.llm.name=gemini`` en ``FESS_JAVA_OPTS`` al inicio. Solo actúa como valor inicial por defecto antes de que se persista un valor en OpenSearch

4. ¿Aparece repetidamente un WARN como ``[LLM] LlmClient not found. componentName=ollamaLlmClient`` en el registro?

   - Síntoma típico cuando ``rag.llm.name`` sigue siendo ``ollama`` pero el plugin Ollama no está instalado
   - Definir ``rag.llm.name`` al proveedor realmente usado lo resuelve
   - De forma similar, ``componentName=geminiLlmClient`` indica que ``rag.llm.name=gemini`` está definido pero el plugin ``fess-llm-gemini`` no está instalado

5. ¿Está configurada la clave de API específica del proveedor?

   - Si ``rag.llm.gemini.api.key`` / ``rag.llm.openai.api.key`` está vacía, ``checkAvailabilityNow`` devuelve ``false`` y el modo IA queda desactivado
   - No se necesita clave API cuando Gemini se usa con ``rag.llm.gemini.auth.type=adc`` (consulte :ref:`gemini-vertex-adc`)
   - Activar DEBUG en ``org.codelibs.fess.llm.gemini`` en ``log4j2.xml`` muestra mensajes como ``[LLM:GEMINI] Gemini is not available. apiKey is blank``
   - Para ``bedrock``, debe estar disponible ``rag.llm.bedrock.api.key`` o bien credenciales de AWS; activar DEBUG en ``org.codelibs.fess.llm.bedrock`` muestra por qué no se pudieron resolver las credenciales

6. ¿Hay conectividad de red con el proveedor LLM?

   - Para APIs cloud (Gemini / OpenAI / Bedrock / Claude), el contenedor debe tener acceso saliente a Internet
   - Si se requiere un proxy, configure ``http.proxy.host`` / ``http.proxy.port`` (y opcionalmente ``http.proxy.username`` / ``http.proxy.password``) en ``fess_config.properties``. En entornos Docker, agregue ``-Dfess.config.http.proxy.host=... -Dfess.config.http.proxy.port=...`` a ``FESS_JAVA_OPTS`` (desde |Fess| 15.6.1, los clientes LLM utilizan la configuración de proxy común de |Fess|)

.. note::

   La página "General" no expone una casilla para ``rag.chat.enabled`` (por diseño).
   Es una propiedad de la familia FessConfig y solo puede definirse a través de
   ``fess_config.properties`` o ``-Dfess.config.rag.chat.enabled=true``.

El modo de búsqueda IA no se habilita
-------------------------------------

**Verificaciones**:

1. Si ``rag.chat.enabled=true`` está configurado
2. Si el proveedor LLM está configurado correctamente en ``rag.llm.name``
3. Si el plugin ``fess-llm-*`` correspondiente está instalado
4. Si es posible la conexión al proveedor LLM

Baja calidad de respuestas
--------------------------

**Mejoras**:

1. Usar un modelo LLM de mayor rendimiento
2. Aumentar ``rag.chat.context.max.documents``
3. Personalizar los prompts del sistema en el DI XML
4. Ajustar la configuración de temperature específica del proveedor (consulte la documentación de cada plugin ``fess-llm-*``)

Respuestas lentas
-----------------

**Mejoras**:

1. Usar un modelo LLM más rápido (ej: Gemini Flash)
2. Reducir la configuración de max.tokens específica del proveedor (consulte la documentación de cada plugin ``fess-llm-*``)
3. Reducir ``rag.chat.context.max.documents``

Las sesiones no se mantienen
----------------------------

**Verificaciones**:

1. Si el sessionId se está enviando correctamente del lado del cliente
2. Configuración de ``rag.chat.session.timeout.minutes``
3. Capacidad del almacenamiento de sesiones

Configuración de depuración
---------------------------

Para investigar problemas, puede ajustar el nivel de registro para obtener registros detallados.

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm" level="DEBUG"/>
    <Logger name="org.codelibs.fess.api.v2.handlers" level="DEBUG"/>
    <Logger name="org.codelibs.fess.chat" level="DEBUG"/>

Los mensajes de registro usan el prefijo ``[RAG]``, con subprefijos como ``[RAG:INTENT]``, ``[RAG:EVAL]`` y ``[RAG:ANSWER]`` para cada fase.
A nivel INFO, se emiten registros de finalización del chat (tiempo transcurrido, cantidad de fuentes). A nivel DEBUG, se emiten detalles de uso de tokens, control de concurrencia y empaquetado del historial.

Registro de búsqueda y tipo de acceso
--------------------------------------

Las búsquedas a través del modo de búsqueda IA se registran con el nombre del proveedor LLM (por ejemplo, ``ollama``, ``openai``, ``gemini``, ``bedrock``, ``claude``) como tipo de acceso en los registros de búsqueda. Esto permite distinguir las búsquedas del modo IA de las búsquedas web o API regulares en los análisis.

Información de referencia
=========================

- :doc:`llm-overview` - Descripción general de integración LLM
- :doc:`llm-ollama` - Configuración de Ollama
- :doc:`llm-openai` - Configuración de OpenAI
- :doc:`llm-gemini` - Configuración de Google Gemini
- :doc:`llm-bedrock` - Configuración de Amazon Bedrock
- :doc:`llm-claude` - Configuración de Anthropic Claude
- :doc:`../api/api-chat` - Referencia de Chat API
- :doc:`../api/api-summary` - Referencia de la API de resumen con IA
- :doc:`../user/chat-search` - Guía de búsqueda con chat para usuarios finales
