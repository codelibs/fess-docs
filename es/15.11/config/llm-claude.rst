=====================================================
Configuración de Anthropic Claude (Búsqueda IA / RAG)
=====================================================

Descripción general
===================

Esta página explica cómo configurar el plugin ``fess-llm-claude`` para que |Fess| pueda usar Anthropic Claude en el **modo de búsqueda IA (RAG: Retrieval-Augmented Generation)** y en el :ref:`resumen de IA <rag-summary>`. El plugin llama a la Messages API de Anthropic. No proporciona embeddings (búsqueda semántica).

Modelos compatibles
-------------------

Indique el ID del modelo en ``rag.llm.claude.model``. Por ejemplo:

- ``claude-haiku-5-5`` - predeterminado
- ``claude-sonnet-5-6``
- ``claude-opus-5-6``
- ``claude-fable-5-2``

.. note::
   Consulte los modelos disponibles en la lista de modelos de Anthropic. Un modelo distinto del predeterminado puede necesitar otra :ref:`configuración de razonamiento <claude-thinking>`.

Requisitos previos
==================

Antes de usar Claude, prepare lo siguiente.

1. **Cuenta de Anthropic**: Cree una cuenta en `Claude Developer Platform <https://platform.claude.com/>`__
2. **Clave API**: Cree una clave como se describe en `Get your API key <https://platform.claude.com/docs/en/get-api-key>`__

.. warning::
   La clave API es información confidencial. No la incluya en el control de versiones y guárdela de forma segura.

Instalación del plugin
======================

La integración con Claude se ofrece como un plugin.

1. Descargue ``fess-llm-claude-15.11.0.jar``
2. Coloque el archivo JAR en el directorio ``app/WEB-INF/plugin/`` de |Fess|::

       cp fess-llm-claude-15.11.0.jar /path/to/fess/app/WEB-INF/plugin/

3. Reinicie |Fess|

.. note::
   La versión del plugin debe coincidir con la versión de |Fess|.

Configuración básica
====================

``system.properties`` (también configurable en Administración > Sistema > General):

::

    # Establecer Claude como proveedor de LLM
    rag.llm.name=claude

``app/WEB-INF/classes/fess_config.properties``:

::

    # Activar el modo de búsqueda IA
    rag.chat.enabled=true

    # Clave API de Claude
    rag.llm.claude.api.key=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx

    # Modelo que se va a usar
    rag.llm.claude.model=claude-haiku-5-5

Elementos de configuración
==========================

Todos los ajustes excepto ``rag.llm.name`` se configuran en ``fess_config.properties``.

.. list-table::
   :header-rows: 1
   :widths: 35 45 20

   * - Propiedad
     - Descripción
     - Predeterminado
   * - ``rag.llm.claude.api.key``
     - Clave API de Claude (obligatoria)
     - ``""``
   * - ``rag.llm.claude.api.url``
     - URL base de la API (se le añaden ``/v1/messages``, etc.)
     - ``https://api.anthropic.com``
   * - ``rag.llm.claude.model``
     - ID del modelo que se va a usar
     - ``claude-haiku-5-5``
   * - ``rag.llm.claude.timeout``
     - Tiempo de espera de la solicitud (milisegundos)
     - ``120000``
   * - ``rag.llm.claude.anthropic.version``
     - Valor del encabezado ``anthropic-version``. Con ``2026-10-21`` o posterior la API no acepta ``temperature``, así que no configure ``temperature``
     - ``2023-06-01``
   * - ``rag.llm.claude.max.tokens``
     - Valor usado en una solicitud que no indica el máximo de tokens
     - ``4096``
   * - ``rag.llm.claude.thinking.type``
     - Valor de ``thinking.type`` (consulte :ref:`claude-thinking`)
     - ``disabled``
   * - ``rag.llm.claude.retry.max``
     - Número máximo de intentos de la solicitud HTTP (incluido el primero)
     - ``3``
   * - ``rag.llm.claude.retry.base.delay.ms``
     - Retardo base del retroceso exponencial (milisegundos)
     - ``2000``
   * - ``rag.llm.claude.availability.check.interval``
     - Intervalo de comprobación de disponibilidad (segundos)
     - ``60``
   * - ``rag.llm.claude.max.concurrent.requests``
     - Número máximo de solicitudes simultáneas
     - ``5``
   * - ``rag.llm.claude.concurrency.wait.timeout``
     - Tiempo de espera para obtener un hueco de solicitud simultánea (milisegundos)
     - ``30000``
   * - ``rag.llm.claude.chat.evaluation.max.relevant.docs``
     - Máximo de documentos relevantes en la evaluación
     - ``3``
   * - ``rag.llm.claude.chat.evaluation.description.max.chars``
     - Máximo de caracteres de la descripción de un documento en la evaluación
     - ``500``
   * - ``rag.llm.claude.history.max.chars``
     - Máximo de caracteres del historial de conversación
     - ``10000``
   * - ``rag.llm.claude.history.assistant.max.chars``
     - Máximo de caracteres de un mensaje del asistente
     - ``1000``
   * - ``rag.llm.claude.history.assistant.summary.max.chars``
     - Máximo de caracteres de un resumen del asistente
     - ``1000``
   * - ``rag.llm.claude.intent.history.max.messages``
     - Máximo de mensajes del historial para detectar la intención
     - ``10``
   * - ``rag.llm.claude.intent.history.max.chars``
     - Máximo de caracteres del historial para detectar la intención
     - ``5000``

Configuración por tipo de prompt
================================

Para cada tipo de prompt se puede configurar lo siguiente en ``fess_config.properties``.

- ``rag.llm.claude.{promptType}.temperature`` - Solo se envía si se configura. Los modelos Claude actuales rechazan valores distintos del predeterminado, así que normalmente no lo configure
- ``rag.llm.claude.{promptType}.max.tokens`` - Número máximo de tokens
- ``rag.llm.claude.{promptType}.context.max.chars`` - Máximo de caracteres del contexto (predeterminado: ``16000`` para ``answer`` y ``summary``, ``10000`` para los demás)

Los valores predeterminados de ``max.tokens`` son los siguientes.

.. list-table::
   :header-rows: 1
   :widths: 60 40

   * - Tipo de prompt
     - Max Tokens
   * - ``evaluation``, ``queryregeneration``
     - 256
   * - ``intent``, ``unclear``, ``noresults``, ``docnotfound``
     - 512
   * - ``direct``, ``faq``
     - 2048
   * - ``summary``, ``searchsummary``
     - 4096
   * - ``answer``
     - 8192

``searchsummary`` lo usa el :ref:`resumen de IA <rag-summary>`. El máximo de tokens del resumen de IA está limitado por ``rag.summary.max.tokens`` de |Fess| (``2048`` de forma predeterminada).

.. _claude-thinking:

Configuración de razonamiento
=============================

Los modelos Claude recientes razonan de forma predeterminada, y los tokens de razonamiento cuentan para el máximo de tokens. De forma predeterminada, el plugin envía ``thinking: {"type": "disabled"}``. Un modelo que no admite ``disabled`` devuelve HTTP 400, así que ajuste el valor al modelo. El valor se aplica a todos los tipos de prompt.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Modelo
     - ``rag.llm.claude.thinking.type``
   * - ``claude-haiku-5-5``
     - ``disabled`` (predeterminado)
   * - ``claude-sonnet-5-5``
     - ``between_tools`` (desactiva el razonamiento; solo este modelo admite el valor)
   * - ``claude-sonnet-5-6``, ``claude-opus-5-6``, ``claude-opus-5-5``, ``claude-fable-5-2`` y otros modelos que no admiten ``disabled``
     - ``adaptive``, o vacío (no se envía el campo ``thinking``)

Cuando el modelo razona, aumente ``{promptType}.max.tokens`` (y ``rag.summary.max.tokens`` para el resumen de IA) para que las respuestas no se corten. El contenido del razonamiento no se muestra a los usuarios.

Comportamiento de reintentos
============================

Las respuestas ``429``, ``500``, ``502``, ``503``, ``504`` o ``529`` se reintentan con retroceso exponencial (con fluctuación), hasta ``rag.llm.claude.retry.max`` intentos incluido el primero. Un encabezado ``Retry-After`` (segundos) tiene prioridad (60 segundos como máximo). Los errores de conexión y los tiempos de espera agotados no se reintentan. En streaming, solo se reintenta antes de que empiece el cuerpo de la respuesta.

Configuración vía opciones JVM
==============================

Se recomienda configurar la clave API con la variable de entorno ``FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY`` en lugar de un archivo. Sobre cómo se forman los nombres de las variables de entorno, consulte :ref:`config-env-override`.

Entorno Docker
--------------

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-claude:15.11.0"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
          - "FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=${ANTHROPIC_API_KEY:-}"

No hay archivo de superposición de Compose para Claude, así que añada los ajustes anteriores a su ``compose.yaml``. ``-Dfess.system.rag.llm.name=claude`` es el valor predeterminado del primer arranque, cuando todavía no se ha guardado ninguno. Después también se puede cambiar en Administración > Sistema > General.

Entorno systemd
---------------

Añada lo siguiente a ``/etc/sysconfig/fess`` (o ``/etc/default/fess``). Escriba la línea de la clave API sin ``export``.

::

    FESS_JAVA_OPTS="-Dfess.config.rag.chat.enabled=true -Dfess.system.rag.llm.name=claude"
    FESS_CONFIG_RAG_LLM_CLAUDE_API_KEY=sk-ant-...

Uso a través de proxy HTTP
==========================

El cliente de Claude usa la configuración de proxy HTTP de |Fess| (``http.proxy.host``, ``http.proxy.port``, ``http.proxy.username``, ``http.proxy.password``). En entornos Docker, indíquela en ``FESS_JAVA_OPTS`` de la siguiente manera::

    -Dfess.config.http.proxy.host=proxy.example.com
    -Dfess.config.http.proxy.port=8080

Solución de problemas
=====================

El modo de búsqueda IA no está disponible
-----------------------------------------

Compruebe lo siguiente.

1. El plugin ``fess-llm-claude`` está instalado
2. ``rag.llm.name=claude`` está configurado
3. ``rag.chat.enabled=true`` está configurado
4. ``rag.llm.claude.api.key`` está configurado

Errores de la API
-----------------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Error (estado HTTP)
     - Qué comprobar
   * - ``auth_error`` (401, 403)
     - La clave API es correcta y válida
   * - ``model_not_found`` (404)
     - El ID del modelo en ``rag.llm.claude.model``
   * - ``unknown`` (400)
     - ``rag.llm.claude.thinking.type`` es adecuado para el modelo y ``temperature`` no está configurado
   * - ``rate_limit`` (429)
     - Reduzca ``rag.llm.claude.max.concurrent.requests``
   * - ``timeout``
     - Aumente ``rag.llm.claude.timeout``

Consulte los detalles en ``[LLM:CLAUDE] API error.`` del registro.

Las respuestas se cortan
------------------------

Si el registro muestra ``[LLM:CLAUDE] Stream finished abnormally`` o ``Chat finished abnormally`` con ``stopReason=max_tokens``, aumente ``{promptType}.max.tokens`` para ese tipo de prompt.

Configuración de depuración
---------------------------

``app/WEB-INF/classes/log4j2.xml``:

::

    <Logger name="org.codelibs.fess.llm.claude" level="DEBUG"/>

Notas de seguridad
==================

1. **Privacidad de los datos**: Las preguntas, el historial de conversación y el contenido de los resultados de búsqueda se envían a los servidores de Anthropic
2. **Gestión de la clave API**: La filtración de una clave permite su uso no autorizado
3. **Cumplimiento**: Si los datos son confidenciales, consulte la política de su organización

Información de referencia
=========================

- `Claude Developer Platform <https://platform.claude.com/>`__
- `Models overview <https://platform.claude.com/docs/en/models/overview>`__
- :doc:`llm-overview` - Descripción general de la integración LLM
- :doc:`rag-chat` - El modo de búsqueda IA en detalle
- :doc:`../user/chat-search` - Cómo usar el modo de búsqueda IA
