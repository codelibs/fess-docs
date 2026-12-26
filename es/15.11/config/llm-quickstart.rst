==========================================
Inicio rápido de la búsqueda IA con Docker
==========================================

.. note::

   Esta función es experimental. En una versión futura puede cambiar de forma incompatible o eliminarse (consulte :doc:`experimental-features`). Si observa algún problema, háganoslo saber en el foro o por otra vía.

Descripción general
===================

Esta página es el camino más corto para activar el modo de búsqueda IA (RAG) en un |Fess| que se ejecuta con Docker Compose.
Utiliza los archivos Compose de superposición que `docker-fess <https://github.com/codelibs/docker-fess>`__ proporciona para Ollama, OpenAI y Google Gemini.
El modo de búsqueda IA está desactivado de forma predeterminada (``rag.chat.enabled=false``); los archivos de superposición lo activan.

Esta página enumera solo lo necesario para empezar.
Para los detalles de cada ajuste, consulte :doc:`llm-overview`, :doc:`llm-ollama`, :doc:`llm-openai` y :doc:`llm-gemini`.
Para instalar sin Docker, consulte :doc:`llm-overview`.
Para el control de acceso, consulte :doc:`rag-chat`.

Qué necesita
============

- Un |Fess| iniciado con Docker Compose, con al menos un rastreo terminado (:doc:`../install/install-docker`)
- Una clave de API de OpenAI, una clave de API de Gemini o un host que pueda ejecutar Ollama (el archivo de Ollama incluido presupone una GPU NVIDIA)
- Una red que pueda llegar a ``maven.codelibs.org``, desde donde el contenedor descarga el plugin al iniciarse

Paso 1: elegir un archivo de superposición
==========================================

Cada archivo de superposición añade un plugin ``fess-llm-*`` a ``fess01`` y establece la conexión con ese LLM.

.. list-table::
   :header-rows: 1
   :widths: 22 22 18 38

   * - Archivo de superposición
     - Plugin (``FESS_PLUGINS``)
     - ``rag.llm.name``
     - Lo que debe proporcionar
   * - ``compose-openai.yaml``
     - ``fess-llm-openai``
     - ``openai`` (lo establece el archivo)
     - La variable de entorno ``OPENAI_API_KEY``. ``OPENAI_MODEL`` es opcional
   * - ``compose-gemini.yaml``
     - ``fess-llm-gemini``
     - ``gemini`` (lo establece el archivo)
     - La variable de entorno ``GEMINI_API_KEY``. ``GEMINI_MODEL`` es opcional
   * - ``compose-ollama.yaml``
     - ``fess-llm-ollama``
     - ``ollama`` (el valor predeterminado; el archivo no lo establece)
     - Un modelo descargado en el contenedor ``ollama01`` (Paso 2)

Amazon Bedrock y Anthropic Claude no tienen archivo de superposición. Consulte :doc:`llm-bedrock` o :doc:`llm-claude`.

Todos los archivos de superposición establecen además ``-Dfess.config.rag.chat.enabled=true`` en ``FESS_JAVA_OPTS``.
En OpenAI y Gemini, la clave de API se pasa como variable de entorno ``FESS_CONFIG_RAG_LLM_OPENAI_API_KEY`` o ``FESS_CONFIG_RAG_LLM_GEMINI_API_KEY`` (|Fess| 15.10 o posterior), de modo que la clave no aparece en la lista de procesos.
En Ollama, el archivo establece ``-Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434``, porque ``localhost`` dentro del contenedor ``fess01`` es el propio contenedor.

De dónde procede el plugin
--------------------------

El nombre del plugin es el nombre del artefacto, y ``FESS_PLUGINS`` toma ``<artifact name>:<version>``, por ejemplo ``fess-llm-openai:15.11.0``.
Cuando se inicia el contenedor, el entrypoint de docker-fess descarga
``https://maven.codelibs.org/release/org/codelibs/fess/<artifact name>/<version>/<artifact name>-<version>.jar``,
comprueba su suma de verificación SHA-1 y lo instala antes de que se inicie |Fess|.
Utilice la misma versión menor que |Fess|.

Sin Docker, la pantalla [Sistema] > [Plugin] muestra los plugins que hay en los repositorios de ``plugin.repositories`` (de forma predeterminada ``maven.codelibs.org``, Maven Central y ``https://fess.codelibs.org/plugin/artifacts.yaml``).
Un plugin cuyo nombre empieza por ``fess-llm`` se trata como plugin de LLM.

Paso 2: iniciar
===============

OpenAI (Gemini es igual con ``compose-gemini.yaml`` y ``GEMINI_API_KEY``)::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-openai.yaml
    $ export OPENAI_API_KEY="sk-..."
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml up -d

Ollama::

    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-ollama.yaml
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-ollama.yaml up -d
    $ docker exec -it ollama01 ollama pull gemma4:e4b

``compose-ollama.yaml`` no establece ningún modelo, por lo que |Fess| usa el valor predeterminado ``gemma4:e4b``.
El cliente de Ollama se declara disponible solo cuando el modelo configurado está en la lista que devuelve Ollama (``/api/tags``), y lo comprueba cada 60 segundos de forma predeterminada (``rag.llm.ollama.availability.check.interval``).
Por ello, el modo de búsqueda IA se puede usar aproximadamente un minuto después de terminar la descarga.
Para usar otro modelo, descárguelo y añada ``-Dfess.config.rag.llm.ollama.model=<model name>`` a ``FESS_JAVA_OPTS``.
El servicio ``ollama01`` del archivo solicita una GPU NVIDIA. Para un entorno sin GPU, consulte :doc:`../install/install-docker`.

Use los mismos tres archivos en los comandos posteriores, como ``ps``, ``logs`` y ``down``.

Paso 3: comprobar
=================

1. Abra ``http://localhost:8080/``. [Búsqueda IA] aparece en la barra de navegación y abre la página del chat (``/chat``)
2. Haga una pregunta que sus documentos rastreados puedan responder. La respuesta incluye los documentos en los que se basa

Para comprobarlo sin la página, ``GET /api/v2/ui/config`` devuelve ``response.features.rag_chat_enabled``, que es ``true`` cuando el chat está disponible para ese usuario.

Para comprobar que el plugin se instaló, busque en el registro del contenedor::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-openai.yaml logs fess01 | grep -E 'Installing|\[LLM\]'

``Installing fess-llm-openai-15.11.0.jar`` significa que el plugin está instalado.
Si ``[LLM] LlmClient not found`` sigue apareciendo, ``rag.llm.name`` no coincide con el plugin instalado.
El valor predeterminado de ``rag.llm.name`` es ``ollama``, por lo que cualquier otro proveedor requiere establecer ``rag.llm.name`` (los archivos de superposición de OpenAI y Gemini lo hacen).

Usar un servidor compatible con OpenAI
======================================

El plugin ``fess-llm-openai`` puede comunicarse con un servidor distinto de OpenAI que ofrezca una API compatible con OpenAI.
Haga que ``rag.llm.openai.api.url`` apunte a la URL base de ese servidor.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Ajuste
     - Significado
   * - ``rag.llm.openai.api.url``
     - URL base. El valor predeterminado es ``https://api.openai.com/v1``. Incluya la ruta de versión (como ``/v1``) si el servidor la espera, y no termine la URL con ``/``, porque el plugin añade la ruta directamente
   * - ``rag.llm.openai.api.key``
     - No debe estar vacío. Si está vacío, el plugin se declara no disponible. El valor se envía como ``Authorization: Bearer <key>``
   * - ``rag.llm.openai.model``
     - El nombre de modelo que espera el servidor. Establézcalo de forma explícita, porque el valor predeterminado es un nombre de modelo de OpenAI
   * - ``rag.llm.name``
     - ``openai``

Para el modo de búsqueda IA, el plugin llama a estas dos rutas bajo ``rag.llm.openai.api.url``.

- ``GET /models`` para la comprobación de disponibilidad. El servidor debe responder con un estado ``2xx``
- ``POST /chat/completions`` para las respuestas, con y sin streaming

La URL no debe contener credenciales con el formato ``user:password@host``.
El plugin rechaza esa URL y registra un error.
Pase la clave con ``rag.llm.openai.api.key`` o configure ``http.proxy.*`` si hay un proxy con autenticación de por medio.

Si el servidor rechaza el campo ``stream_options`` en las solicitudes de streaming, establezca ``rag.llm.openai.stream.include.usage=false`` (consulte :doc:`llm-openai`).

En Docker Compose, una variable como ``FESS_JAVA_OPTS`` o ``FESS_PLUGINS`` que establece un archivo de superposición es reemplazada, no combinada, por un archivo posterior que establezca la misma variable.
Guarde lo siguiente como un archivo (aquí llamado ``compose-compatible.yaml``) que contenga todas las opciones.
La clave de API debe ser una cadena no vacía.
Si su servidor no comprueba la clave, basta cualquier valor de marcador de posición, pero el valor debe estar establecido.

.. code-block:: yaml

    services:
      fess01:
        environment:
          - "FESS_PLUGINS=fess-llm-openai:15.11.0"
          - "FESS_CONFIG_RAG_LLM_OPENAI_API_KEY=${LLM_API_KEY:-placeholder}"
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.openai.api.url=http://llm.example.com:8000/v1 -Dfess.config.rag.llm.openai.model=your-model-name -Dfess.system.rag.llm.name=openai"

Úselo en lugar de ``compose-openai.yaml``::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-compatible.yaml up -d

Si el servidor se ejecuta en el mismo host que Docker, ``localhost`` en la URL se refiere al contenedor ``fess01``, no al host.

Desactivarlo
============

El modo de búsqueda IA está desactivado a menos que ``rag.chat.enabled=true``, por lo que iniciar sin el archivo de superposición lo deja desactivado.
Para saber qué ocurre con los ajustes cambiados en la pantalla [Sistema] > [General] cuando se vuelve a crear el contenedor, consulte :doc:`../install/install-docker`.

Qué leer a continuación
=======================

- :doc:`llm-overview` - Proveedores, instalación de plugins y ajustes comunes
- :doc:`rag-chat` - Cómo funciona el modo de búsqueda IA y el control de acceso del chat
- :doc:`llm-ollama`, :doc:`llm-openai`, :doc:`llm-gemini`, :doc:`llm-bedrock`, :doc:`llm-claude` - Ajustes de cada proveedor
- :doc:`experimental-features` - Qué significa «experimental» y las demás funciones experimentales
- :doc:`../install/install-docker` - Instalación con Docker Compose
