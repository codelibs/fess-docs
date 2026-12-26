==========================================
Búsqueda autoalojada sin acceso a Internet
==========================================

Introducción
============

Esta página está dirigida a lectores cuyos datos deben permanecer dentro de la organización, o que tienen que ejecutar un servidor de búsqueda en una red sin acceso a Internet.
Muestra qué se ejecuta en sus propios servidores, qué necesita acceso a la red y cómo prepararlo de antemano con |Fess|, un servidor de búsqueda empresarial de código abierto bajo la Apache License 2.0.

El contenido se basa en |Fess| 15.10 y Docker.
Ejecutamos los pasos con los contenedores en una red de Docker marcada como ``internal``, que no tiene ruta hacia el exterior.
En esa red, |Fess| y OpenSearch arrancaron con volúmenes vacíos, |Fess| rastreó archivos de un directorio montado, la búsqueda funcionó y el modo de búsqueda con IA respondió a una pregunta con un Ollama local.

Esta página describe cómo se comporta el software. No es una evaluación de seguridad y no ofrece ninguna garantía sobre el cumplimiento de leyes o normas.

Qué se ejecuta en sus servidores
================================

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Componente
     - Función
   * - |Fess|
     - La página de búsqueda, la consola de administración, la API y el rastreador
   * - OpenSearch
     - Almacena el índice, la configuración, los usuarios y los registros
   * - Ollama (opcional)
     - Ejecuta el modelo de lenguaje para el modo de búsqueda con IA

La búsqueda no necesita ningún LLM
==================================

El rastreo y la búsqueda funcionan sin un modelo de lenguaje de gran tamaño (LLM).
El modo de búsqueda con IA y la búsqueda semántica están deshabilitados de forma predeterminada.

Si habilita uno de ellos, elija dónde se ejecuta el modelo.
Con Ollama, se ejecuta en su propio servidor.
Con un servicio en la nube como OpenAI, Gemini o Amazon Bedrock, las preguntas y el contenido de los documentos se envían a ese servicio.

Qué necesita acceso a la red
============================

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - Elemento
     - Sin acceso a Internet
     - Qué hacer de antemano
   * - Imágenes de contenedor
     - No se pueden descargar
     - Guárdelas con ``docker save`` y cárguelas con ``docker load``
   * - Plugins indicados en ``FESS_PLUGINS``
     - La descarga se intenta cada vez que arranca el contenedor. Falla con una línea ``ERROR`` en el registro, y |Fess| arranca **sin** el plugin
     - Cree una imagen que contenga los plugins y deje ``FESS_PLUGINS`` sin definir
   * - Modelos para Ollama
     - ``ollama pull`` falla
     - Descárguelos en una máquina con conexión y copie el directorio de modelos
   * - La lista de plugins en **Sistema** → **Plugin**
     - La pantalla de instalación muestra "No se encontraron plugins disponibles."
     - Añada los plugins a la imagen. Un archivo JAR subido en esa pantalla se pierde al volver a crear el contenedor
   * - La lista de temas en **Sistema** → **Tema**
     - La pantalla indica que no se encontró ningún tema instalable
     - Suba el archivo ZIP de un tema. Se pierde al volver a crear el contenedor
   * - Las solicitudes de Ollama a ``ollama.com``
     - Fallan con advertencias en el registro; el modo de búsqueda con IA siguió respondiendo
     - Establezca ``OLLAMA_NO_CLOUD=1``, que desactiva las funciones en la nube de Ollama
   * - Las imágenes opcionales de Tesseract (OCR) y Playwright de docker-fess
     - Construirlas descarga paquetes
     - Constrúyalas en una máquina con conexión
   * - Los enlaces de ayuda de la consola de administración
     - Apuntan a ``fess.codelibs.org``
     - Conserve una copia de la documentación que necesite

Los plugins para scripts Groovy, almacenamiento S3 y GCS e inicio de sesión único ya están en la imagen de |Fess|.
Los demás plugins, incluidos los de almacén de datos y los de LLM, no lo están.

En nuestra prueba, el HTML, el JavaScript y el CSS de la página de búsqueda, la página de chat y la página de inicio de sesión no cargaron archivos de otros servidores.

Lo que usted configure puede, por supuesto, necesitar la red: un rastreo de un sitio web o de un servicio en la nube tiene que llegar a ese sitio o servicio, y el inicio de sesión único con un proveedor de identidad externo tiene que llegar al proveedor.

Preparar en una máquina con conexión
====================================

Las imágenes deben ser para la arquitectura de CPU de la máquina que las va a ejecutar.
Si las dos máquinas son distintas, especifique la plataforma, por ejemplo ``--platform linux/amd64``, en ``docker pull`` y ``docker build``.

1. Obtener los archivos de Compose
----------------------------------

::

    $ mkdir fess-offline && cd fess-offline
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose.yaml
    $ curl -LO https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0/compose/compose-opensearch3.yaml

En ``compose-opensearch3.yaml``, cambie el puerto de OpenSearch para que solo sea accesible desde el propio servidor (consulte "Puertos y autenticación" más abajo).

.. code-block:: yaml

    ports:
      - "127.0.0.1:9200:9200"

2. Crear una imagen con sus plugins
-----------------------------------

Este ejemplo añade el plugin de Ollama. Indique sus plugins de almacén de datos de la misma forma, por ejemplo ``fess-ds-db:15.10.0``.

.. code-block:: bash

    $ mkdir image
    $ cat > image/Dockerfile <<'EOF'
    FROM ghcr.io/codelibs/fess:15.10.0
    RUN /usr/share/fess/bin/fess-setup install plugin fess-llm-ollama:15.10.0
    EOF
    $ docker build -t fess-offline:15.10.0 image

3. Añadir un archivo de superposición
-------------------------------------

Guarde lo siguiente como ``compose-offline.yaml``. Usa su imagen, añade Ollama y habilita el modo de búsqueda con IA, que es una :doc:`función experimental <guide-19>`.
Si no necesita el modo de búsqueda con IA, conserve solo la línea ``image`` bajo ``fess01``.

.. code-block:: yaml

    services:
      fess01:
        image: fess-offline:15.10.0
        environment:
          - "FESS_JAVA_OPTS=-Dfess.config.rag.chat.enabled=true -Dfess.config.rag.llm.ollama.api.url=http://ollama01:11434 -Dfess.config.rag.llm.ollama.model=gemma3:1b"
        depends_on:
          - ollama01

      ollama01:
        image: ollama/ollama:latest
        container_name: ollama01
        environment:
          - "OLLAMA_NO_CLOUD=1"
        volumes:
          - ./ollama-data:/root/.ollama
        networks:
          - search_net
        restart: unless-stopped

``gemma3:1b`` es un modelo pequeño que usamos para comprobar que la instalación funciona. Dice poco sobre la calidad de las respuestas, así que elija un modelo adecuado a su hardware y a su idioma (:doc:`guide-19`).
Sin GPU, las respuestas tardan más.

4. Descargar las imágenes y el modelo
-------------------------------------

.. code-block:: bash

    $ docker pull ghcr.io/codelibs/fess-opensearch:3.10.1
    $ docker pull ollama/ollama:latest
    $ docker run -d --name ollama-pull -v "$PWD/ollama-data:/root/.ollama" ollama/ollama:latest
    $ sleep 5
    $ docker exec ollama-pull ollama pull gemma3:1b
    $ docker rm -f ollama-pull
    $ docker save -o images.tar ghcr.io/codelibs/fess-opensearch:3.10.1 fess-offline:15.10.0 ollama/ollama:latest

En nuestra prueba, ``images.tar`` ocupaba unos 5 GB, y el directorio con el modelo unos 800 MB.

Copie el directorio ``fess-offline``, con ``images.tar``, los archivos de Compose y ``ollama-data``, a la máquina de destino.

Arrancar en la máquina de destino
=================================

En Linux, establezca ``vm.max_map_count`` para OpenSearch como se describe en :doc:`guide-02`.
Después, en el directorio copiado:

.. code-block:: bash

    $ docker load -i images.tar
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml -f compose-offline.yaml up -d --pull never

Abra ``http://localhost:8080/admin/`` en esa máquina y siga :doc:`guide-02` para iniciar sesión y configurar un rastreo.

Sin Docker, consulte `Entornos sin conexión a Internet <https://fess.codelibs.org/es/stable/install/fess-setup.html>`__ para instalar plugins con ``fess-setup``. No probamos una instalación sin Docker para esta página.

No use ``internal: true`` en la red para bloquear el tráfico saliente de un servidor al que tengan que acceder los navegadores: en nuestra prueba, Docker no publicó los puertos de los contenedores que solo estaban en una red así.
En su lugar, controle el tráfico saliente con el cortafuegos de su red o del host.

Puertos y autenticación
=======================

Compruebe estos puntos antes de que otras personas puedan acceder al servidor.

- El **puerto 8080** (|Fess|) se publica en todas las interfaces del host. La configuración de Compose sirve HTTP sin cifrar
- El **puerto 9200** (OpenSearch) lo publican en todas las interfaces los archivos de Compose de la etiqueta ``v15.10.0``, y el plugin de seguridad de OpenSearch está deshabilitado en ellos. Cualquiera que pueda acceder al puerto puede leer, modificar y eliminar los datos sin iniciar sesión. Los archivos de la rama ``main`` de docker-fess lo vinculan a ``127.0.0.1``
- **La búsqueda no requiere inicio de sesión** de forma predeterminada. Una configuración de rastreo nueva tiene ``{role}guest`` en **Permisos**, así que cualquiera que pueda acceder al puerto 8080 puede encontrar lo que rastrea. Active **Requiere inicio de sesión** en **Sistema** → **General** o cambie los permisos. Con **Requiere inicio de sesión** activado, los usuarios corrientes con sesión iniciada no tienen el rol ``guest``, así que asigne a los documentos roles que esos usuarios tengan (:doc:`guide-05`)
- **El administrador** empieza como ``admin`` con la contraseña ``admin``. En el primer inicio de sesión, |Fess| le pide que establezca una nueva
- **La clave de cifrado** que cifra las contraseñas almacenadas tiene un valor predeterminado público. Establezca la suya antes de registrar credenciales (`Seguridad <https://fess.codelibs.org/es/stable/install/security.html>`__). Con Docker, añada ``FESS_CONFIG_APP_CIPHER_KEY`` (16, 24 o 32 caracteres) en ``environment`` de ``fess01`` y conserve el mismo valor a partir de entonces: las contraseñas almacenadas no se pueden descifrar con otra clave
- **Ollama** no tiene autenticación en esta configuración. La superposición anterior no publica ningún puerto para él. El archivo ``compose-ollama.yaml`` de docker-fess publica el puerto 11434 en todas las interfaces

.. warning::

   La configuración guardada en **Sistema** → **General**, incluido **Requiere inicio de sesión**, se pierde al volver a crear el contenedor de |Fess|, por ejemplo después de cambiar un archivo de Compose.
   Descargue antes ``system.properties`` desde **Información del sistema** → **Copia de seguridad**, súbalo después y, a continuación, haga clic en **Actualizar** en **Sistema** → **General** para guardarlo (:doc:`guide-15`).
   Para conservar solo **Requiere inicio de sesión**, puede en su lugar añadir ``FESS_SYSTEM_LOGIN_REQUIRED=true`` en ``environment`` de ``fess01``.
   Los datos almacenados en OpenSearch, como las configuraciones de rastreo y la contraseña del administrador, se conservan en su volumen.

Más información
===============

- Qué puede rastrear |Fess|: :doc:`connectors`
- Implantar la búsqueda de texto completo para servidores de archivos: :doc:`file-server-search`
- Modo de búsqueda con IA: :doc:`guide-19`
- Operar |Fess|: :doc:`guide-10`
