==================
Palabra no deseada
==================

Descripción general
===================

Aquí se explica la configuración de palabras no deseadas de las sugerencias.
Las sugerencias se muestran según el término de búsqueda, pero puede configurar para que esas palabras no se muestren en las sugerencias.


Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista de configuración de palabras no deseadas de las sugerencias que se muestra a continuación, haga clic en [Sugerir > Palabra no deseada] en el menú izquierdo.

|image0|

Para editar, haga clic en el nombre de la configuración.

Crear configuración
-------------------

Para abrir la página de creación de palabra no deseada de sugerencia, haga clic en el botón "Crear nuevo".

|image1|

Parámetros de configuración
----------------------------

Palabra no deseada
:::::::::::::::::::

Registre palabras no deseadas.
Las palabras registradas aquí no se mostrarán en las sugerencias.

.. note::
   Una palabra no deseada registrada no se aplica de inmediato a las sugerencias. Se elimina de los candidatos de sugerencia existentes cuando se ejecuta el trabajo "Suggest Indexer", que reconstruye el índice de sugerencias (por defecto se ejecuta todos los días a las 12:00). Para aplicarla de inmediato, haga clic en "Suggest Indexer" en [Sistema > Programador] y luego haga clic en el botón "Iniciar ahora". Lo mismo se aplica a las palabras registradas mediante la carga de un archivo CSV.

Eliminar configuración
----------------------

Haga clic en el nombre de la configuración en la página de lista y haga clic en el botón de eliminar para que aparezca un cuadro de diálogo de confirmación.
Al presionar el botón de eliminar, se eliminará la configuración.

Descarga
========

Descarga las palabras registradas en formato CSV.
Haga clic en Descargar en la parte superior derecha de la página para abrir la página de descarga y haga clic en el botón Descargar.

|image2|

Contenido del CSV
-----------------

La primera línea es el encabezado.
Desde la segunda línea en adelante se describen las palabras no deseadas.

::

    "BadWord"
    "buscador"

Carga
=====

Registra palabras en formato CSV.
Haga clic en Subir en la parte superior derecha de la página para abrir la página de carga, seleccione el archivo CSV en «Archivo de palabras no deseadas» y haga clic en el botón Subir.

|image3|

Contenido del CSV
-----------------

La primera línea es el encabezado.
Desde la segunda línea en adelante se describen las palabras no deseadas.

::

    "BadWord"
    "buscador"

El archivo se lee como CSV según RFC 4180, con el mismo formato que un archivo descargado. Encierre entre comillas dobles un valor que contenga una coma (``,``) o una comilla doble (``"``), y escriba dos veces una comilla doble dentro de un valor (``"a""b"`` es ``a"b``). Por ejemplo, ``"search,engine"`` se registra como una palabra no deseada que contiene una coma.

.. |image0| image:: ../../../resources/images/es/15.11/admin/badword-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/badword-2.png
.. |image2| image:: ../../../resources/images/es/15.11/admin/badword-3.png
.. |image3| image:: ../../../resources/images/es/15.11/admin/badword-4.png
