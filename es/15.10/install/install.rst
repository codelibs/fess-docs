====================================
Selección del Método de Instalación
====================================

Esta página describe una descripción general de los métodos de instalación de |Fess|.
Seleccione el método de instalación apropiado según su entorno.

.. note::

   |Fess| no incluye un motor de búsqueda. Todos los métodos de instalación
   siguientes requieren un servidor OpenSearch independiente.

Verificación de Requisitos Previos
===================================

Antes de comenzar la instalación, verifique los requisitos del sistema.

Para más detalles, consulte :doc:`prerequisites`.

Comparación de Métodos de Instalación
======================================

|Fess| se puede instalar mediante los siguientes métodos. Seleccione según su entorno y propósito.

.. list-table::
   :header-rows: 1
   :widths: 15 25 30 30

   * - Método
     - SO Objetivo
     - Uso Recomendado
     - Documentación Detallada
   * - Docker
     - Linux, Windows, macOS
     - Entorno de desarrollo/evaluación, configuración rápida
     - :doc:`install-docker`
   * - ZIP
     - Linux, macOS
     - Entornos que requieren personalización
     - :doc:`install-linux`
   * - RPM
     - RHEL, CentOS, Fedora
     - Entorno de producción (basado en RPM)
     - :doc:`install-linux`
   * - DEB
     - Debian, Ubuntu
     - Entorno de producción (basado en DEB)
     - :doc:`install-linux`
   * - ZIP
     - Windows
     - Desarrollo/producción en entorno Windows
     - :doc:`install-windows`

Características de Cada Método de Instalación
==============================================

Versión Docker
--------------

**Ventajas:**

- Configuración más rápida posible
- No se requiere gestión de dependencias
- Ideal para construir entornos de desarrollo
- Fácil inicio y detención de contenedores

**Desventajas:**

- Se requiere conocimiento de Docker

**Entorno Recomendado:** Entornos de desarrollo, evaluación, POC y producción

Para más detalles: :doc:`install-docker`

Versión de Paquetes Linux (ZIP/RPM/DEB)
-------------------------------------------

**Ventajas:**

- Alto rendimiento en entorno nativo
- Gestión como servicio del sistema (RPM/DEB)
- Personalización detallada posible

**Desventajas:**

- Requiere instalar Java y configurar OpenSearch por separado (con el paquete ZIP se puede usar ``bin/fess-setup install opensearch`` en Linux / Windows)
- Requiere esfuerzo de configuración

**Entorno Recomendado:** Entorno de producción (se recomienda RPM/DEB para gestión como servicio del sistema), entornos que requieren personalización

Para más detalles: :doc:`install-linux`

Versión Windows (ZIP)
---------------------

**Ventajas:**

- Funciona en entorno nativo de Windows
- No se requiere instalador

**Desventajas:**

- Requiere instalar Java y configurar OpenSearch por separado (con el paquete ZIP se puede usar ``bin/fess-setup install opensearch`` en Linux / Windows)
- Requiere esfuerzo de configuración

**Entorno Recomendado:** Desarrollo/evaluación en entorno Windows, operación de producción en Windows Server

Para más detalles: :doc:`install-windows`

Flujo Básico de Instalación
============================

El flujo básico es el mismo para todos los métodos de instalación.

1. **Verificación de Requisitos del Sistema**

   Consulte :doc:`prerequisites` para verificar que se cumplen los requisitos del sistema.

2. **Descarga del Software**

   Descargue |Fess| desde el `sitio de descargas <https://fess.codelibs.org/es/downloads.html>`__.

   Para la versión Docker, obtenga el archivo Docker Compose.

3. **Configuración de OpenSearch**

   Para versiones que no sean Docker, debe configurar OpenSearch por separado.

   - Instalación de OpenSearch 3.10.1
   - Instalación de plugins requeridos
   - Edición de archivos de configuración

4. **Configuración de** |Fess|

   - Instalación de |Fess|
   - Edición de archivos de configuración (como información de conexión a OpenSearch)

5. **Inicio y Verificación**

   - Inicio del servicio
   - Verificación de funcionamiento accediendo desde el navegador

   Para más detalles, consulte :doc:`run`.

Componentes Necesarios
=======================

Para ejecutar |Fess|, se requieren los siguientes componentes.

|Fess| Principal
----------------

El cuerpo del sistema de búsqueda de texto completo. Proporciona funciones como interfaz Web, rastreador e indexador.

OpenSearch
----------

Se utiliza OpenSearch como motor de búsqueda.

- **Versión Compatible**: OpenSearch 3.10.1
- **Plugins Requeridos**:

  - opensearch-analysis-fess
  - opensearch-analysis-extension
  - opensearch-minhash
  - opensearch-configsync
  - analysis-nori
  - analysis-smartcn

.. note::

   ``analysis-nori`` y ``analysis-smartcn`` son plugins oficiales de OpenSearch que ``opensearch-analysis-fess`` usa para el análisis específico de coreano y chino. Sin ellos, los tokenizadores de coreano y chino de ``opensearch-analysis-fess`` no producen términos (devuelven un tokenizador vacío) y el análisis específico de coreano y chino no obtiene términos. El japonés no se ve afectado. La imagen de OpenSearch que usa la versión Docker de |Fess| (``ghcr.io/codelibs/fess-opensearch``) incluye estos dos plugins a partir de la versión 3.10.1. En entornos que no sean Docker (versión ZIP, RPM / DEB) y con imágenes anteriores a la 3.10.1, instálelos ejecutando ``bin/opensearch-plugin install analysis-nori`` y ``bin/opensearch-plugin install analysis-smartcn`` en el directorio de OpenSearch. Los plugins que instala ``bin/fess-setup install opensearch`` son solo los 4 de |Fess|.

.. important::

   Es necesario que coincidan las versiones de OpenSearch y los plugins.
   La falta de coincidencia de versiones causa errores de inicio y comportamiento inesperado.

``bin/fess-setup install opensearch`` prepara OpenSearch con los 4 plugins de |Fess| (excepto ``analysis-nori`` y ``analysis-smartcn``) en Linux y Windows. Consulte :doc:`install-linux` para más detalles, incluido macOS, donde OpenSearch debe instalarse de otra forma, y :doc:`fess-setup` para ver todos los comandos.

.. note::

   Si utiliza un OpenSearch en el que no puede instalar estos plugins, como un servicio gestionado, establezca ``search_engine.type`` en ``vanilla`` (|Fess| 15.9 y posteriores). En ese caso algunas funciones, como la gestión de diccionarios, no están disponibles. Consulte :doc:`../config/search-engine-type`.

Java (excepto versión Docker)
------------------------------

Para las versiones ZIP/RPM/DEB, se requiere Java 21.

- Recomendado: `Eclipse Temurin <https://adoptium.net/temurin>`__
- También se puede usar OpenJDK 21

.. note::

   Para la versión Docker, Java está incluido en la imagen Docker, por lo que no es necesario instalarlo por separado.

Próximos Pasos
==============

Verifique los requisitos del sistema y seleccione el método de instalación apropiado.

1. :doc:`prerequisites` - Verificación de requisitos del sistema
2. Selección del método de instalación:

   - :doc:`install-docker` - Instalación con Docker
   - :doc:`install-linux` - Instalación en Linux
   - :doc:`install-windows` - Instalación en Windows

3. :doc:`run` - Inicio de |Fess| y configuración inicial
4. :doc:`security` - Configuración de seguridad (en caso de entorno de producción)

Preguntas Frecuentes
=====================

P: ¿Es OpenSearch obligatorio?
-------------------------------

R: Sí, es obligatorio. |Fess| utiliza OpenSearch como motor de búsqueda.
Para la versión Docker, se configura automáticamente. Con el paquete ZIP, ``bin/fess-setup install opensearch`` lo configura en Linux y Windows. En los demás casos, instálelo manualmente.

P: ¿Se puede actualizar desde versiones anteriores?
----------------------------------------------------

R: Sí, es posible. Para más detalles, consulte :doc:`upgrade`.

P: ¿Se puede configurar con múltiples servidores?
--------------------------------------------------

R: Sí, es posible. Puede ejecutar |Fess| y OpenSearch en servidores separados.
Además, al configurar OpenSearch en clúster, es posible lograr alta disponibilidad y mejora del rendimiento.

Descargas
=========

|Fess| y los componentes relacionados se pueden descargar desde:

- |Fess|: `Sitio de descargas <https://fess.codelibs.org/es/downloads.html>`__
- **OpenSearch**: `Download OpenSearch <https://opensearch.org/downloads.html>`__
- **Java (Adoptium)**: `Adoptium <https://adoptium.net/>`__
- **Docker**: `Get Docker <https://docs.docker.com/get-docker/>`__

Información de Versión
=======================

Este documento está dirigido a las siguientes versiones:

- |Fess|: 15.10.0
- **OpenSearch**: 3.10.1
- **Java**: 21
- **Docker**: 20.10 o posterior
- **Docker Compose**: 2.0 o posterior

Para documentación de versiones anteriores, consulte la documentación de cada versión.
