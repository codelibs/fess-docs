============================
Guía de Configuración Rápida
============================

Introducción
============

|Fess| es un servidor de búsqueda de texto completo de código abierto que rastrea sitios web y servidores de archivos, permitiendo la búsqueda cruzada del contenido recopilado.

Esta guía está destinada a quienes desean probar |Fess| rápidamente, describiendo los pasos mínimos para ponerlo en marcha.

¿Qué método usar?
==================

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Docker (Recomendado)
     - Paquete ZIP
   * - Requisitos previos
     - Docker y Docker Compose
     - Java 21 (OpenSearch se instala con el comando ``fess-setup``)
   * - Facilidad de inicio
     - ◎ Solo unos pocos comandos
     - △ Instalar Java y ejecutar unos pocos comandos de configuración
   * - Ideal para
     - Quienes quieren probarlo primero
     - Quienes no pueden usar Docker en su entorno

Cualquiera de los dos métodos ejecuta |Fess| y OpenSearch, que necesitan al menos 4 GB de memoria y 10 GB de espacio libre en disco para una prueba
(con Docker Desktop, es la memoria disponible para Docker). Para producción, se recomiendan 8 GB de memoria o más.
Consulte :doc:`Requisitos del sistema <15.10/install/prerequisites>`.

Método 1: Docker (Recomendado)
================================

Tiempo estimado: **5–10 minutos en el primer inicio** (incluyendo la descarga de la imagen Docker)

Docker proporciona la forma más rápida y fiable de ejecutar |Fess|. Todas las dependencias
están incluidas, por lo que no es necesario instalar nada más.

**Con un solo comando**

El script de instalación inicia |Fess| y OpenSearch, indexa como máximo 50 páginas de la documentación de |Fess| para que haya algo que buscar, y muestra la URL y la contraseña de administrador:

.. code-block:: bash

    curl -fsSL https://github.com/codelibs/docker-fess/releases/latest/download/install.sh |
        FESS_SAMPLE_URL=https://fess.codelibs.org/es/stable/admin/index.html bash -s -- --sample

Requiere Docker Compose 2.24.4 o posterior. Para leer el script antes de ejecutarlo y conocer sus opciones, consulte `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__. Para iniciar |Fess| paso a paso, siga los pasos siguientes.

**Paso 1: Descargar los archivos de configuración**

.. code-block:: bash

    mkdir fess-docker && cd fess-docker
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

**Paso 2: Iniciar los contenedores**

En Linux, OpenSearch necesita que ``vm.max_map_count`` sea 262144 o superior. Compruebe el valor actual con ``sysctl vm.max_map_count`` y, si es menor, auméntelo antes de iniciar los contenedores::

    $ sudo sysctl -w vm.max_map_count=262144

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**Paso 3: Acceder a** |Fess|

Espere un par de minutos para que los servicios se inicialicen, luego abra su navegador:

- **Interfaz de búsqueda:** http://localhost:8080/
- **Consola de administración:** http://localhost:8080/admin
- **Credenciales predeterminadas:** admin / admin

.. warning::

   En el primer inicio de sesión, |Fess| le pide que establezca una nueva contraseña de administrador (8 caracteres o más).

**Paso 4: Detener** |Fess|

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

Para configuración avanzada de Docker (ajustes personalizados, OpenSearch externo, Kubernetes),
consulte la :doc:`Guía de instalación con Docker <15.10/install/install-docker>`.

----

Método 2: Paquete ZIP
======================

Tiempo estimado: **20–30 minutos en el primer inicio** (incluyendo la instalación de Java y la descarga de OpenSearch)

Si no desea usar Docker, puede ejecutar |Fess| directamente desde el paquete ZIP.
|Fess| no incluye un motor de búsqueda; el comando ``fess-setup`` incluido en el paquete ZIP
descarga OpenSearch e instala los plugins que |Fess| necesita.

.. note::

   Los pasos siguientes son una configuración rápida para probar |Fess|: OpenSearch se ejecuta sin
   autenticación y no se registra ningún servicio. El paquete ZIP en sí también puede usarse en producción.
   Para un entorno de producción, consulte :doc:`Instalación en Windows <15.10/install/install-windows>` o
   :doc:`Instalación en Linux <15.10/install/install-linux>` (en Linux se recomiendan los paquetes RPM/DEB),
   además de :doc:`Configuración de seguridad <15.10/install/security>`.

Preparación Previa
------------------

Instale Java 21 antes de comenzar. Se recomienda `Eclipse Temurin <https://adoptium.net/temurin>`__ para Java 21.
En Windows, defina también la variable de entorno ``JAVA_HOME``: sin ella, ``bin\fess.bat`` termina con un error.
No es necesario instalar OpenSearch de antemano: el Paso 2 lo instala.

.. note::

   OpenSearch publica compilaciones oficiales solo para Linux y Windows. En macOS,
   ``fess-setup install opensearch`` termina con un error; utilice Docker (Método 1) o consulte
   :doc:`15.10/install/install-linux` para instalar OpenSearch con Homebrew.

Paso 1: Descargar y extraer
---------------------------

Descargue el paquete ZIP más reciente desde `GitHub Releases <https://github.com/codelibs/fess/releases>`__,
extráigalo e ingrese al directorio:

.. code-block:: bash

    unzip fess-x.y.z.zip
    cd fess-x.y.z

Paso 2: Instalar OpenSearch
---------------------------

Ejecute ``fess-setup`` como usuario normal, no como ``root``: OpenSearch se niega a iniciarse como ``root``.

.. code-block:: bash

    # Linux
    bin/fess-setup install opensearch

    # Windows
    bin\fess-setup.bat install opensearch

Esto descarga la versión de OpenSearch compatible con este |Fess| en ``opensearch/`` dentro del
directorio de |Fess|, instala los cuatro plugins que |Fess| necesita y agrega los ajustes que |Fess| requiere a su
``config/opensearch.yml``. ``bin/fess`` encuentra este OpenSearch por sí mismo, por lo que no es necesario
editar ningún archivo de configuración mientras OpenSearch se ejecute en el mismo host.

.. warning::

   El comando establece ``plugins.security.disabled: true``, por lo que OpenSearch acepta solicitudes sin
   autenticación. De forma predeterminada solo escucha en la dirección de loopback; no lo exponga a
   una red. Consulte :doc:`15.10/install/security` para la configuración de producción.

Para ver todos los comandos (instalación de Node.js y plugins, ``check``), consulte :doc:`15.10/install/fess-setup`.

Paso 3: Iniciar OpenSearch y |Fess|
-----------------------------------

Inicie primero OpenSearch y después |Fess|:

.. code-block:: bash

    # Linux
    opensearch/opensearch-3.10.1/bin/opensearch -d
    bin/fess

.. code-block:: bat

    :: Windows (ejecute cada uno en su propio Símbolo del sistema)
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

Espere aproximadamente 30 segundos para que |Fess| se inicie, luego acceda a:

- http://localhost:8080/ (Búsqueda)
- http://localhost:8080/admin (Administración - usuario: admin/admin)

Para comprobar la instalación, ejecute ``bin/fess-setup check`` (``bin\fess-setup.bat check`` en Windows).
Informa de si OpenSearch es accesible y tiene los plugins que |Fess| necesita.

.. warning::

   En el primer inicio de sesión, |Fess| le pide que establezca una nueva contraseña de administrador (8 caracteres o más).

Detención de |Fess| (ZIP)
--------------------------

Presione ``Ctrl+C`` en la terminal, o use ``kill`` para detener el proceso fess.
A continuación, detenga OpenSearch de la misma forma (``kill`` a su proceso, o ``Ctrl+C`` si se ejecuta en primer plano).

----

Configuración de Rastreo y Búsqueda
=====================================

**1. Crear una configuración de rastreo web**

1. Inicie sesión en la consola de administración (http://localhost:8080/admin)
2. Navegue a **Rastreador** > **Web** en el menú de la izquierda
3. Haga clic en **Crear nuevo** para crear una nueva configuración
4. Complete los campos requeridos:

   - **Nombre:** Mi primer rastreo
   - **URLs:** https://fess.codelibs.org/es/ (URL del sitio a rastrear)
   - **URLs a incluir en el rastreo:** ``https://fess.codelibs.org/es/.*`` (limita el rastreo a este sitio)
   - **Número máximo de accesos:** 10 (para pruebas iniciales, se recomienda un valor pequeño)
   - **Intervalo:** 10000 (milisegundos entre solicitudes; se recomienda el valor predeterminado ``10000`` ms)

5. Haga clic en **Crear** para guardar

Los campos están repartidos en pestañas: **Nombre** y **URLs** en **Básico**, **URLs a incluir en el rastreo** en **Inclusiones y exclusiones**, y **Número máximo de accesos** e **Intervalo** en **Configuración de rastreo**.

.. warning::

   Establecer un Número máximo de accesos demasiado alto puede sobrecargar el sitio objetivo.
   Siempre comience con un valor pequeño (alrededor de 10–100) para las pruebas.
   Al rastrear sitios que no administra, siga la configuración de robots.txt.

**2. Ejecutar el rastreador**

1. Vaya a **Sistema** > **Programador**
2. Encuentre **Default Crawler** en la lista
3. Haga clic en **Iniciar ahora**
4. Monitoree el progreso en **Información del sistema** > **Información de rastreo**

Para la ejecución programada, seleccione **Default Crawler** y configure el horario.
Si la hora de inicio es 10:35 am, ingrese ``35 10 * * *`` (formato: ``minuto hora día mes día_semana``).

**3. Buscar**

Cuando termine el rastreo, abra la sesión en **Información del sistema** > **Información de rastreo** y compruebe **Tamaño del índice (Web/Archivo)**.

Visite http://localhost:8080/ y busque, por ejemplo, ``Fess``.

----

Próximos pasos
==============

Cuando su primera búsqueda funcione, pruebe |Fess| con sus propios datos y sus propios usuarios.
Con Docker, añada los plugins de almacén de datos, de IA y de MCP que se nombran a continuación indicándolos en ``FESS_PLUGINS`` en ``compose.yaml``,
todos en una sola línea y separados por espacios; los plugins instalados desde la consola de administración se pierden al volver a crear el contenedor.
Si además usa un archivo como ``compose-openai.yaml`` que establece ``FESS_PLUGINS``, indique todos los plugins en ese archivo, porque su línea sustituye a la de ``compose.yaml``.
Los plugins de inicio de sesión único ya están en la imagen.
Con los paquetes ZIP, RPM o DEB, añada plugins desde **Sistema** → **Plugin** (reinicie |Fess| después).
Use la versión del plugin que corresponda a su versión de |Fess|.

Buscar en su propio servidor de archivos, con permisos
------------------------------------------------------

|Fess| rastrea los recursos compartidos de Windows y los dispositivos NAS mediante SMB y lee la lista de control de acceso (ACL) de cada archivo.
Consulte :doc:`articles/file-server-search`.

.. warning::

   Una configuración de rastreo nueva tiene ``{role}guest`` en **Permisos**, así que los usuarios que no han iniciado sesión pueden encontrar
   todos los documentos que rastrea, incluidos los archivos que la ACL restringe.
   Para restringir los resultados según los permisos de los archivos, elimine ``{role}guest`` de **Permisos** y ejecute de nuevo el rastreo,
   o active **Requiere inicio de sesión** en **Sistema** → **General** de modo que nadie pueda buscar sin iniciar sesión.

Para que los usuarios encuentren los archivos que tienen permiso para leer, |Fess| también tiene que conocer sus grupos,
mediante la integración con Active Directory o LDAP. Consulte :doc:`articles/guide-05`.
Con Docker, la configuración guardada en la página **General**, incluido **Requiere inicio de sesión**, se pierde al volver a crear el contenedor de |Fess|;
consulte :doc:`articles/guide-15`.
Para mantener activado **Requiere inicio de sesión**, añada ``FESS_SYSTEM_LOGIN_REQUIRED=true`` en ``environment`` de ``fess01``.

Conectar sus fuentes de datos
-----------------------------

Los plugins de almacén de datos importan contenido de Microsoft 365, SharePoint, Google Workspace, Slack, Confluence y Jira,
Box, Dropbox, Notion, Salesforce, bases de datos y más.
Empiece por :doc:`articles/datastore-basics` y consulte la :doc:`referencia de conectores <15.10/config/datastore/index>`
para cada plugin. Con la configuración predeterminada, los documentos importados se pueden buscar sin iniciar sesión.

Configurar el inicio de sesión único
------------------------------------

Los plugins permiten que los usuarios inicien sesión con Microsoft Entra ID, OpenID Connect, SAML o SPNEGO (autenticación integrada de Windows).
Consulte :doc:`articles/guide-15`.

Probar el modo de búsqueda con IA (experimental)
------------------------------------------------

En el modo de búsqueda con IA, los usuarios hacen una pregunta y reciben una respuesta con enlaces a los documentos en los que se basa.
Usted elige el LLM: un modelo que ejecuta usted mismo con Ollama o un servicio en la nube.
La pregunta y el contenido de los documentos encontrados se envían a ese LLM.
El modo está deshabilitado de forma predeterminada y, como función experimental, puede cambiar de forma incompatible o eliminarse.
Consulte :doc:`articles/guide-19`.

Usar |Fess| desde agentes de IA (MCP)
-------------------------------------

Con el plugin ``fess-webapp-mcp``, |Fess| se convierte en un servidor del Model Context Protocol (MCP):
los agentes de IA como Claude Code pueden buscar en sus documentos indexados y leerlos.
Los resultados de búsqueda se filtran por rol como en la página de búsqueda, y no necesita configurar un LLM en |Fess|.

Con la instalación de Docker anterior, añada esta línea en ``environment`` de ``fess01`` en ``compose.yaml``
(si ya tiene una línea ``FESS_PLUGINS``, añada el plugin a ella):

.. code-block:: yaml

    - "FESS_PLUGINS=fess-webapp-mcp:15.10.1"

Ejecute de nuevo el comando ``up -d`` y espere a que |Fess| arranque.
Esto vuelve a crear el contenedor de |Fess|, lo que restablece la configuración guardada en la página **General**:
si había activado **Requiere inicio de sesión**, restáurelo como se describe en :doc:`articles/guide-15`,
o añada ``FESS_SYSTEM_LOGIN_REQUIRED=true`` junto a la línea anterior.
Mientras esté activado, ``/mcp`` rechaza todas las solicitudes hasta que lo cambie a la autenticación con token de acceso (:doc:`articles/guide-20`).

Después, registre el punto de conexión en su agente. Para Claude Code:

.. code-block:: bash

    claude mcp add --transport http fess http://localhost:8080/mcp

.. warning::

   De forma predeterminada, ``/mcp`` no requiere autenticación: cualquiera que pueda acceder a él puede buscar y leer
   todo lo que puede ver un usuario que no ha iniciado sesión. El archivo de Compose publica el puerto 8080 en todas las interfaces,
   así que siga estos pasos solo en una máquina a la que otros no puedan acceder, y exija un token de acceso antes de compartir |Fess|.

:doc:`articles/guide-20` trata la autenticación, los permisos y otros agentes de IA.

Para saber más
--------------

- :doc:`Documentación completa <documentation>` - Guía de referencia completa
- :doc:`Artículos <articles>` - Casos de uso y una serie de guías prácticas
- :doc:`Guía de instalación <15.10/install/index>` - Opciones de implementación en producción
- :doc:`Guía de administración <15.10/admin/index>` - Configuración y gestión
- :doc:`Referencia de API <15.10/api/index>` - Integre la búsqueda en sus aplicaciones
- `Foro de discusión <https://discuss.codelibs.org/c/fessen/>`__ - Haga preguntas, comparta consejos
- `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - Reporte errores, solicite funciones
