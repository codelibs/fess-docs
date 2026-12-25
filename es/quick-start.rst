==============
Guía de Configuración Rápida
==============

Introducción
============

Fess es un servidor de búsqueda de texto completo de código abierto que rastrea sitios web y servidores de archivos, permitiendo la búsqueda cruzada del contenido recopilado.

Esta guía está destinada a quienes desean probar Fess rápidamente, describiendo los pasos mínimos para ponerlo en marcha.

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

Método 1: Docker (Recomendado)
================================

Tiempo estimado: **5–10 minutos en el primer inicio** (incluyendo la descarga de la imagen Docker)

Docker proporciona la forma más rápida y fiable de ejecutar Fess. Todas las dependencias
están incluidas, por lo que no es necesario instalar nada más.

**Con un solo comando**

El script de instalación inicia Fess y OpenSearch, indexa como máximo 50 páginas de la documentación de Fess para que haya algo que buscar, y muestra la URL y la contraseña de administrador:

.. code-block:: bash

    curl -fsSL https://raw.githubusercontent.com/codelibs/docker-fess/main/install.sh | bash -s -- --sample

Requiere Docker Compose 2.24.4 o posterior. Para leer el script antes de ejecutarlo y conocer sus opciones, consulte `Quick Install <https://github.com/codelibs/docker-fess#quick-install>`__. Para iniciar Fess paso a paso, siga los pasos siguientes.

**Paso 1: Descargar los archivos de configuración**

.. code-block:: bash

    mkdir fess-docker && cd fess-docker
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/main/compose/compose.yaml
    curl -OL https://raw.githubusercontent.com/codelibs/docker-fess/main/compose/compose-opensearch3.yaml

**Paso 2: Iniciar los contenedores**

En Linux, OpenSearch necesita que ``vm.max_map_count`` sea 262144 o superior. Compruebe el valor actual con ``sysctl vm.max_map_count`` y, si es menor, auméntelo antes de iniciar los contenedores::

    $ sudo sysctl -w vm.max_map_count=262144

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

**Paso 3: Acceder a Fess**

Espere un par de minutos para que los servicios se inicialicen, luego abra su navegador:

- **Interfaz de búsqueda:** http://localhost:8080/
- **Panel de administración:** http://localhost:8080/admin
- **Credenciales predeterminadas:** admin / admin

.. warning::

   En el primer inicio de sesión, Fess le pide que establezca una nueva contraseña de administrador (8 caracteres o más).

**Paso 4: Detener Fess**

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

Para configuración avanzada de Docker (ajustes personalizados, OpenSearch externo, Kubernetes),
consulte la :doc:`Guía de instalación con Docker <15.10/install/install-docker>`.

----

Método 2: Paquete ZIP
======================

Tiempo estimado: **20–30 minutos en el primer inicio** (incluyendo la instalación de Java y la descarga de OpenSearch)

Si no desea usar Docker, puede ejecutar Fess directamente desde el paquete ZIP.
Fess no incluye un motor de búsqueda; el comando ``fess-setup`` incluido en el paquete ZIP
descarga OpenSearch e instala los plugins que Fess necesita.

.. note::

   Este método está destinado a fines de evaluación. Para implementaciones en producción,
   recomendamos usar Docker o instalar con :doc:`paquetes RPM/DEB <setup>`.

Preparación Previa
------------------

Instale Java 21 antes de comenzar. Se recomienda `Eclipse Temurin <https://adoptium.net/temurin>`__ para Java 21.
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

Esto descarga la versión de OpenSearch compatible con este Fess en ``opensearch/`` dentro del
directorio de Fess, instala los cuatro plugins que Fess necesita y agrega los ajustes que Fess requiere a su
``config/opensearch.yml``. ``bin/fess`` encuentra este OpenSearch por sí mismo, por lo que no es necesario
editar ningún archivo de configuración mientras OpenSearch se ejecute en el mismo host.

.. warning::

   El comando establece ``plugins.security.disabled: true``, por lo que OpenSearch acepta solicitudes sin
   autenticación. De forma predeterminada solo escucha en la dirección de loopback; no lo exponga a
   una red. Consulte :doc:`15.10/install/security` para la configuración de producción.

Para ver todos los comandos (instalación de Node.js y plugins, ``check``), consulte :doc:`15.10/install/fess-setup`.

Paso 3: Iniciar OpenSearch y Fess
---------------------------------

Inicie primero OpenSearch y después Fess:

.. code-block:: bash

    # Linux
    opensearch/opensearch-3.10.1/bin/opensearch -d
    bin/fess

.. code-block:: bat

    :: Windows (ejecute cada uno en su propio Símbolo del sistema)
    opensearch\opensearch-3.10.1\bin\opensearch.bat
    bin\fess.bat

Espere aproximadamente 30 segundos para que Fess se inicie, luego acceda a:

- http://localhost:8080/ (Búsqueda)
- http://localhost:8080/admin (Administración - usuario: admin/admin)

Para comprobar la instalación, ejecute ``bin/fess-setup check`` (``bin\fess-setup.bat check`` en Windows).
Informa de si OpenSearch es accesible y tiene los plugins que Fess necesita.

.. warning::

   En el primer inicio de sesión, Fess le pide que establezca una nueva contraseña de administrador (8 caracteres o más).

Detención de Fess (ZIP)
------------------------

Presione ``Ctrl+C`` en la terminal, o use ``kill`` para detener el proceso fess.
A continuación, detenga OpenSearch de la misma forma (``kill`` a su proceso, o ``Ctrl+C`` si se ejecuta en primer plano).

----

Configuración de Rastreo y Búsqueda
=====================================

**1. Crear una configuración de rastreo web**

1. Inicie sesión en el Panel de administración (http://localhost:8080/admin)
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

Para saber más
==============

- :doc:`Documentación completa <documentation>` - Guía de referencia completa
- :doc:`Guía de instalación <setup>` - Opciones de implementación en producción
- :doc:`Guía de administración <15.10/admin/index>` - Configuración y gestión
- :doc:`Referencia de API <15.10/api/index>` - Integre la búsqueda en sus aplicaciones
- `Foro de discusión <https://discuss.codelibs.org/c/fessen/>`__ - Haga preguntas, comparta consejos
- `GitHub Issues <https://github.com/codelibs/fess/issues>`__ - Reporte errores, solicite funciones
