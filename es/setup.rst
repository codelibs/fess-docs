====================================================
Probar |Fess| en Windows con Docker Desktop
====================================================

Acerca de esta página
=====================

Esta página explica paso a paso cómo probar |Fess| en **Windows con Docker Desktop**, desde la instalación de Docker Desktop hasta el primer inicio de sesión.
Es una configuración para evaluación, no para producción ni para pruebas de carga.

Para otras plataformas, otros paquetes y entornos de producción, consulte la guía de instalación:

- :doc:`Guía de instalación <15.10/install/index>` — descripción general de todos los métodos de instalación
- :doc:`Docker <15.10/install/install-docker>` — Docker y Docker Compose en detalle
- :doc:`Linux <15.10/install/install-linux>` — paquetes ZIP, RPM y DEB
- :doc:`Windows <15.10/install/install-windows>` — paquete ZIP sin Docker
- :doc:`Requisitos del sistema <15.10/install/prerequisites>`

Para probar |Fess|, asigne a Docker al menos 4 GB de memoria y disponga de al menos 10 GB de espacio libre en disco.

Resumen de la Configuración
---------------------------

Siga estos pasos en orden:

1. Instalar Docker Desktop
2. Configurar el sistema operativo (ajustar vm.max_map_count)
3. Descargar los archivos de inicio de |Fess|
4. Iniciar |Fess| y verificar el funcionamiento

Instalación de Docker Desktop
=============================

Si Docker Desktop no está instalado, instálelo siguiendo el siguiente procedimiento.

Descarga
--------

Descargue el instalador del sistema operativo correspondiente en `Docker Desktop <https://www.docker.com/products/docker-desktop/>`__.

Ejecución del Instalador
------------------------

Haga doble clic en el instalador descargado para iniciar la instalación.

Asegúrese de que "Install required Windows components for WSL 2" o
"Install required Enable Hyper-V Windows Features" esté seleccionado,
y haga clic en el botón OK.

|image0|

Una vez completada la instalación, haga clic en el botón "close" para cerrar la pantalla.

|image1|

Inicio de Docker Desktop
------------------------

Haga clic en "Docker Desktop" en el menú de Windows para iniciarlo.

Después de iniciar Docker Desktop, se mostrarán los términos de uso, marque "I accept the terms" y haga clic en el botón "Accept".

Aparecerá una guía para iniciar el tutorial, pero haga clic en "Skip tutorial" para omitirlo.
Al hacer clic en "Skip tutorial", se mostrará el Dashboard.

|image3|

Configuración
=============

OpenSearch necesita que el parámetro del kernel ``vm.max_map_count`` sea 262144 o superior.
Con el backend WSL 2 de Docker Desktop, abra el símbolo del sistema y establezca el valor en la distribución ``docker-desktop``:

.. code-block:: bat

    wsl -d docker-desktop
    sysctl -w vm.max_map_count=262144
    exit

Si OpenSearch deja de iniciarse después de reiniciar Windows o Docker Desktop, compruebe de nuevo este valor.
Para Linux y otros entornos, consulte `Configure important host settings <https://docs.opensearch.org/latest/install-and-configure/install-opensearch/docker/#configure-important-host-settings>`__ en la documentación de OpenSearch.

Configuración de |Fess|
=======================

Creación de archivos de inicio
------------------------------

Cree una carpeta apropiada y descargue `compose.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml>`_ y `compose-opensearch3.yaml <https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml>`_.

.. note::

   ``compose-opensearch3.yaml`` es un archivo de configuración adicional para usar OpenSearch 3.x.
   Se usa en combinación con ``compose.yaml``.

También puede obtenerlos con el comando curl de la siguiente manera:

.. code-block:: bash

    curl -o compose.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose.yaml
    curl -o compose-opensearch3.yaml https://raw.githubusercontent.com/codelibs/docker-fess/v15.10.0-2/compose/compose-opensearch3.yaml

Inicio de |Fess|
----------------

Inicie |Fess| con el comando docker compose.

Abra el símbolo del sistema, navegue a la carpeta donde se encuentra el archivo compose.yaml y ejecute el siguiente comando:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   El inicio puede tardar varios minutos.
   Puede verificar los registros con el siguiente comando:

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f

   Puede finalizar la visualización de registros con ``Ctrl+C``.


Verificación de Funcionamiento
==============================

.. note::

   Una vez completado el inicio, acceda a las siguientes URLs en su navegador para verificar:

   - **Búsqueda:** http://localhost:8080/
   - **Consola de administración:** http://localhost:8080/admin/

El nombre de usuario/contraseña de la cuenta de administrador predeterminada es admin/admin.

.. warning::

   En el primer inicio de sesión, |Fess| le pide que establezca una nueva contraseña de administrador (8 caracteres o más).

Los usuarios, roles y grupos los gestiona el propio |Fess|, en **Usuario**, en el menú izquierdo de la consola de administración.
De forma predeterminada, los usuarios que tienen el rol ``admin`` son administradores (ajuste ``authentication.admin.roles``).

La pantalla de búsqueda no tiene nada que encontrar hasta que se rastrea algo.
Para rastrear un primer sitio web y buscar en él, continúe con :doc:`Configuración de Rastreo y Búsqueda <quick-start>` en la Guía de Configuración Rápida.

Otros
=====

Detención de |Fess|
-------------------

Para detener |Fess|, ejecute el siguiente comando en la carpeta donde inició |Fess|:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml stop

Para detener y eliminar contenedores:

.. code-block:: bash

    docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Para eliminar también los volúmenes con el comando ``down``, agregue la opción ``-v``.
   En este caso, todos los datos se eliminarán, así que tenga cuidado.

   .. code-block:: bash

       docker compose -f compose.yaml -f compose-opensearch3.yaml down -v

Cambio de contraseña de administrador
-------------------------------------

Para volver a cambiar la contraseña después del primer inicio de sesión:

1. Acceda a http://localhost:8080/admin/ e inicie sesión.
2. En el menú izquierdo, seleccione **Usuario** → **Usuario**.
3. Haga clic en el usuario ``admin`` y, a continuación, en **Editar**.
4. Introduzca la nueva contraseña en **Contraseña** y **Contraseña (confirmar)**, y haga clic en **Actualizar**.

Próximos Pasos
==============

Una vez configurado |Fess|, consulte la siguiente documentación para continuar:

- :doc:`quick-start` — Rastree su primer sitio y pruebe después con sus propios datos
- :doc:`15.10/install/run` — Inicio, detención y configuración detallada
- :doc:`15.10/admin/index` — Guía del administrador (configuración de rastreo, gestión de usuarios, etc.)
- :doc:`15.10/user/index` — Guía del usuario (cómo buscar)

Si encuentra algún problema, consulte :doc:`15.10/install/troubleshooting`.

.. |image0| image:: ../resources/images/es/install/dockerdesktop-1.png
.. |image1| image:: ../resources/images/es/install/dockerdesktop-2.png
.. |image3| image:: ../resources/images/es/install/dockerdesktop-4.png
