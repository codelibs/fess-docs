======
Tema
======

Descripción general
====================

La función de temas gestiona los temas, que agrupan el aspecto visual de la pantalla de búsqueda (conjunto de activos estáticos como HTML, CSS y JavaScript). Los temas se suben como archivos ZIP y se extraen en el directorio de temas del servidor (predeterminado: ``themes``, modificable con ``theme.directory.path``). En la raíz de cada tema debe colocarse el manifiesto ``theme.yml``, que describe los metadatos del tema.

La pantalla de búsqueda es siempre un tema. Cuando no hay ningún tema predeterminado configurado, |Fess| utiliza ``standard``, el tema incluido con él. El tema incluido no se puede eliminar. Al instalar un tema llamado ``standard``, este reemplaza al incluido, lo que permite actualizar la pantalla de búsqueda estándar sin una nueva versión de |Fess|. Para hacer cambios propios, cópielo con otro nombre (consulte :ref:`theme-customize-bundled`).

Hasta 15.10, el tema incluido se llamaba ``bootstrap``. ``theme.default=bootstrap``, una clave de host virtual ``bootstrap`` y las URL de ``/themes/bootstrap/`` siguen seleccionándolo. El nombre ``bootstrap`` está reservado: un tema con ese nombre no se puede subir ni instalar.

.. note::
   Los temas basados en JSP (plugins de tema JAR ``fess-theme-*``) se eliminaron en 15.9. Para cambiar el aspecto, utilice un tema (consulte :ref:`upgrade-159-static-theme`).
   Para realizar las operaciones de esta página se requiere el rol ``admin-theme`` (o el rol ``admin-theme-view`` si solo se necesita acceso de lectura).

Obtención de un tema
====================

Los temas desarrollados por el proyecto |Fess| se publican como archivos ZIP en
https://maven.codelibs.org/release/org/codelibs/fess/themes/ , en
``<name>/<version>/<name>-<version>.zip`` con una suma ``.sha1`` junto a cada uno.

La versión de un tema indica la línea de |Fess| a la que está destinado: ``15.11.0`` es un tema
para |Fess| 15.11, y ``minFessVersion`` dice lo mismo. No hay ningún campo de límite superior. Un
archivo publicado no cambia nunca, así que no podría añadirse después un límite para un tema que
deja de funcionar en un |Fess| más nuevo; no publicarlo para esa línea dice lo mismo, en el
momento en que se sabe.

Hay tres formas de instalarlo.

* Instalarlo desde el repositorio en esta página, como se describe en `Instalar desde el repositorio`_
  más abajo.
* ``bin/fess-setup install theme <name>`` descarga el tema construido para este |Fess|, lo
  comprueba contra la suma publicada y lo instala. Consulte :doc:`../install/fess-setup`.
* Descargar el ZIP y subirlo en esta página, como se describe en `Subir un tema`_.

También puede empaquetarse un tema desde una copia del repositorio
`fess-themes <https://github.com/codelibs/fess-themes>`__, que siempre coincide con el código que
tiene delante; consulte :doc:`../dev/theme-development`.

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista de temas registrados que se muestra a continuación, haga clic en [Sistema > Tema] en el menú izquierdo.

|image0|

Lista de temas
--------------

La página de lista muestra los temas registrados en el directorio de temas. Las columnas que aparecen en cada fila son las siguientes.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::

   * - Miniatura
     - Muestra el archivo ``thumbnail.png`` del directorio del tema. Si no existe, no se muestra.
   * - Nombre
     - Nombre del tema (nombre del directorio del tema). Al hacer clic se muestra la página de detalles.
   * - Nombre para mostrar
     - Campo ``displayName`` del manifiesto.
   * - Versión
     - Campo ``version`` del manifiesto.
   * - Predeterminado
     - Se marca cuando el tema está configurado como tema predeterminado.
   * - Operaciones
     - Muestra el botón Eliminar para eliminar el tema (no aparece para el tema predeterminado).

Tabla: Columnas de la lista de temas


Establecer el tema predeterminado
----------------------------------

Seleccione un tema en el menú desplegable [Tema predeterminado] de la parte superior de la página de lista y haga clic en el botón [Establecer] para configurar el tema predeterminado que se aplica a la pantalla de búsqueda. Al seleccionar [(sin predeterminado)] y confirmar la configuración, se cancela la asignación del tema predeterminado y se vuelve a utilizar el tema incluido ``standard``. Una vez guardado, la información del tema se recarga y los cambios se aplican de inmediato.


Instalar desde el repositorio
-----------------------------

La página de lista también instala los temas publicados en el repositorio de temas (``theme.repositories``, de forma predeterminada https://maven.codelibs.org/release/org/codelibs/fess/themes/ ).

En la sección "Instalar tema" situada debajo de la lista, elija el tema y después su versión.

1. Seleccione el tema en el menú desplegable [Nombre] y haga clic en [Seleccionar]. La página muestra entonces el nombre del tema y un menú desplegable [Versión].
2. Seleccione la versión y haga clic en [Instalar]. La versión estable más reciente aparece seleccionada de antemano; una versión preliminar solo se selecciona de antemano cuando el tema no tiene ninguna versión estable.

Si no se puede leer el índice del repositorio o no hay ningún tema publicado, la sección muestra un mensaje en su lugar. En ese caso, instale el tema subiendo su archivo ZIP (consulte `Subir un tema`_).

El ZIP se descarga del repositorio, se comprueba contra su suma de verificación ``.sha1`` publicada y después se instala de la misma forma que una subida, por lo que se aplican las mismas comprobaciones. Después, establezca el tema como predeterminado para utilizarlo.


Subir un tema
-------------

Al hacer clic en el botón [Subir] se abre la página de carga. Seleccione el archivo ZIP del tema en "Archivo ZIP del tema" y haga clic en el botón [Subir] para instalar el tema.

|image1|

* Solo se admiten archivos en formato ``.zip``.
* El tamaño máximo del archivo comprimido es 50 MB de forma predeterminada (``theme.upload.max.size``).
* El archivo ZIP debe contener el manifiesto ``theme.yml`` en su raíz.

Si ya existe un tema con el mismo nombre, será reemplazado. El tema original reemplazado se conserva como copia de seguridad durante un período determinado (7 días de forma predeterminada, ``theme.upload.attic.retention.days``).

Si el archivo subido no supera la validación del manifiesto, o si el tamaño extraído, el número de entradas o la tasa de compresión superan los límites del servidor (protección contra bombas ZIP), la instalación será rechazada y se mostrará un mensaje de error.


Manifiesto theme.yml
---------------------

En la raíz del tema debe colocarse el archivo ``theme.yml`` (formato YAML) con los metadatos del tema. Los campos disponibles son los siguientes.

.. tabularcolumns:: |p{3cm}|p{2cm}|p{7cm}|
.. list-table::
   :header-rows: 1

   * - Campo
     - Requerido
     - Descripción
   * - ``apiVersion``
     - Requerido
     - Especifique ``fess.codelibs.org/v1``.
   * - ``kind``
     - Requerido
     - Especifique ``StaticTheme``.
   * - ``name``
     - Requerido
     - Nombre del tema. Debe seguir el patrón ``^[a-z0-9][a-z0-9_-]{0,63}$`` y coincidir con el nombre del directorio del tema.
   * - ``displayName``
     - Requerido
     - Nombre que se muestra en pantalla (máximo 4096 caracteres).
   * - ``version``
     - Requerido
     - Versión en formato SemVer (por ejemplo: ``1.0.0``).
   * - ``author``
     - Opcional
     - Autor del tema.
   * - ``description``
     - Opcional
     - Descripción del tema.
   * - ``license``
     - Opcional
     - Licencia del tema.
   * - ``homepage``
     - Opcional
     - URL de la página de inicio del tema.
   * - ``minFessVersion``
     - Opcional
     - Versión mínima de |Fess| compatible.
   * - ``supportedLocales``
     - Opcional
     - Idiomas (locales) compatibles.
   * - ``entry``
     - Opcional
     - Archivo de punto de entrada (predeterminado: ``index.html``).
   * - ``spaFallback``
     - Opcional
     - Obsoleto; ya no se lee. Desde la versión 15.9 el archivo de entrada se sirve siempre para las rutas de la pantalla de búsqueda.

Tabla: Campos de theme.yml


Eliminar un tema
-----------------

Es posible eliminar un tema desde el botón Eliminar de la página de lista o desde el botón [Eliminar] de la página de detalles. No es posible eliminar el tema configurado como predeterminado; antes de eliminarlo, cancele la asignación de tema predeterminado. El tema eliminado se conserva como copia de seguridad durante un período determinado (7 días de forma predeterminada, ``theme.upload.attic.retention.days``).


Recargar
---------

Si el directorio de temas se edita directamente en el servidor, haga clic en el botón [Recargar] para volver a cargar en memoria la información de los temas almacenada en disco.


Detalles del tema
------------------

Al hacer clic en el nombre de un tema en la página de lista se muestra la página de detalles. En ella puede consultar el contenido del manifiesto (nombre, nombre para mostrar, versión, si es el tema predeterminado y estado).


.. _theme-settings:

Configuración del tema
----------------------

Algunos temas permiten al administrador cambiar su comportamiento mediante ajustes que se les pasan. Introdúzcalos en "Configuración del tema" de la pestaña [Sistema] de [Sistema > General] en la interfaz de administración, un ``key=value`` por línea (consulte :doc:`general-guide`). |Fess| no los interpreta: los pasa al tema como ``theme_settings`` en ``GET /api/v2/ui/config`` (consulte :doc:`../api/api-uiconfig`). Cada tema define las claves que acepta y el significado de sus valores.

Los valores son visibles para todos los usuarios de la interfaz de búsqueda, por lo que no debe introducir secretos como contraseñas.

``filesearch.roots`` del tema File Search
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

El tema File Search (``filesearch``, versión 15.10.6 o posterior) permite elegir con ``filesearch.roots`` las carpetas que se muestran en el nivel superior de su árbol de carpetas. Sin este ajuste, el árbol empieza en las fuentes (hosts). Requiere |Fess| 15.10 o posterior.

::

    filesearch.roots=smb://server/share/Documents/|file:/data/docs/

- El valor es una lista de prefijos de URL separados por ``|``. Se ignoran los espacios alrededor de un elemento; un espacio dentro de un elemento forma parte de la URL.
- Escriba cada prefijo tal como lo almacena el campo ``url`` de un resultado de búsqueda: las URL ``smb:`` decodificadas (``smb://server/share/My Docs/``) y las URL ``file:`` codificadas con porcentaje (``file:/data/My%20Docs/``). Si falta la ``/`` final, se añade.
- Se usan como máximo 20 raíces, y las raíces codificadas con porcentaje deben caber juntas en un límite de tamaño (caben menos si las rutas contienen caracteres japoneses). Las raíces se toman en el orden escrito y el resto se ignora, así que ponga primero las importantes. Una raíz puede tener hasta 500 caracteres. También se ignora un elemento que no sea una URL, que contenga un carácter de control o que esté dentro de otro elemento.
- El nivel superior del árbol son exactamente las carpetas indicadas, en orden alfabético. Una carpeta sin ningún documento para la palabra clave y los filtros actuales no se muestra, por lo que un prefijo mal escrito se nota porque falta la carpeta.
- Las carpetas solo cambian el punto de partida del árbol. No son un control de acceso: el ámbito de búsqueda y los documentos visibles no cambian. Para restringir el acceso, use roles (consulte :doc:`../config/security-role`).

Propiedades de configuración
=============================

Las principales configuraciones relacionadas con la función de temas se pueden modificar en ``fess_config.properties``.

.. tabularcolumns:: |p{6cm}|p{3cm}|p{5cm}|
.. list-table::
   :header-rows: 1

   * - Propiedad
     - Valor predeterminado
     - Descripción
   * - ``theme.directory.path``
     - ``themes``
     - Directorio donde se almacenan los temas (ruta relativa al contexto del servlet o ruta absoluta).
   * - ``theme.upload.max.size``
     - ``52428800``
     - Tamaño máximo del archivo ZIP que se puede subir (bytes, aprox. 50 MB).
   * - ``theme.upload.max.extracted.size``
     - ``209715200``
     - Tamaño total máximo tras la extracción (bytes, aprox. 200 MB).
   * - ``theme.upload.max.entries``
     - ``1000``
     - Número máximo de entradas que puede contener el archivo ZIP.
   * - ``theme.upload.max.compression.ratio``
     - ``100``
     - Tasa máxima de compresión por entrada.
   * - ``theme.upload.zip.ratio.max``
     - ``50``
     - Límite superior de la tasa de compresión acumulada (protección contra bombas ZIP).
   * - ``theme.upload.zip.ratio.check.threshold.bytes``
     - ``65536``
     - Bytes comprimidos a partir de los cuales se evalúa la tasa de compresión acumulada.
   * - ``theme.upload.attic.retention.days``
     - ``7``
     - Número de días que se conserva la copia de seguridad de un tema reemplazado o eliminado.
   * - ``theme.repositories``
     - ``https://maven.codelibs.org/release/org/codelibs/fess/themes/``
     - URL de los repositorios (separadas por comas) desde los que se instalan los temas.

Tabla: Propiedades de configuración de la función de temas

.. |image0| image:: ../../../resources/images/es/15.11/admin/theme-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/theme-2.png
