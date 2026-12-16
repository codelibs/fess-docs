===========
Plugin
===========

Descripción general
===================

La página de configuración de plugins gestiona los plugins.

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista de plugins instalados que se muestra a continuación, haga clic en [Sistema > Plugin] en el menú izquierdo.

|image0|

Para desinstalar, haga clic en el botón de eliminar.

Instalación
-----------

Para instalar un nuevo plugin, haga clic en el botón de instalación.

|image1|

Seleccione el plugin que desea instalar en el menú desplegable de la pestaña «Remoto» y haga clic en el botón de instalación para comenzar la instalación.
La lista del menú desplegable se obtiene de los repositorios de plugins (``plugin.repositories``). Si no se puede conectar con los repositorios, se muestra «No se encontraron plugins disponibles.».

Para instalar un archivo jar local, selecciónelo en «Archivo Jar» de la pestaña «Local» y haga clic en el botón de instalación. Solo se pueden indicar archivos con la extensión ``.jar``.
Deje el menú desplegable de la pestaña «Remoto» en su primera opción (``-``). Si hay otro plugin seleccionado, se instala ese en su lugar.
Para instalar en un entorno sin conexión a Internet, consulte :ref:`fess-setup-offline`.

Reinicie |Fess| después de instalar un plugin.

Instalación desde la línea de comandos
======================================

``bin/fess-setup`` instala plugins desde la línea de comandos.

::

    $ bin/fess-setup install plugin fess-script-groovy

Sin una versión, se selecciona del repositorio la más reciente compilada para este |Fess|, por lo que cada ejecución puede instalar una versión distinta. Para fijarla, escriba la versión después del nombre del plugin, separada por dos puntos.

::

    $ bin/fess-setup install plugin fess-script-groovy:15.11.0 fess-ds-git:15.11.0

Los plugins se publican por separado, así que los que se instalan juntos no están necesariamente en la misma versión. Indique la versión de cada uno. Un plugin indicado sin versión usa el valor de ``--version``.

::

    $ bin/fess-setup install plugin fess-script-groovy fess-ds-git:15.11.1 --version 15.11.0

La versión instalada anteriormente de un plugin se elimina una vez instalada la nueva. Una versión que no existe termina con el código de salida 1, de modo que un paso de compilación como un Dockerfile falla en lugar de continuar sin el plugin.

``bin/fess-setup list plugins`` muestra los plugins publicados para este |Fess| y cuáles de ellos están instalados, ``list installed`` muestra los plugins instalados sin consultar el repositorio, ``upgrade plugins`` vuelve a instalar cada plugin instalado en la versión adecuada para este |Fess| y ``remove plugin`` elimina un plugin. Reinicie |Fess| después de instalar, actualizar o eliminar plugins. Consulte :doc:`../install/fess-setup` para ver todos los comandos y opciones.

.. |image0| image:: ../../../resources/images/es/15.11/admin/plugin-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/plugin-2.png
