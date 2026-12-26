==============
Almacenamiento
==============

Descripción general
===================

La página de almacenamiento le permite administrar archivos en Amazon S3, Google Cloud Storage o almacenamiento compatible con S3 (como shelfgate).

Método de gestión
==================

Configuración del servidor de almacenamiento de objetos
--------------------------------------------------------

Abra la pestaña [Almacenamiento] de [Sistema > General] y configure los siguientes elementos según su tipo de almacenamiento.
El menú [Sistema > Almacenamiento] aparece cuando se han configurado un cubo y un punto final (o el tipo es GCS).

|image0|

Configuración común
~~~~~~~~~~~~~~~~~~~

- Tipo: Tipo de almacenamiento (Automático/S3/GCS)
- Cubo: Nombre del cubo a administrar

Configuración de S3
~~~~~~~~~~~~~~~~~~~

- Punto final: Punto final de S3 (utiliza el predeterminado de AWS si está vacío)
- Clave de acceso: Clave de acceso de AWS
- Clave secreta: Clave secreta de AWS
- Región: Región de AWS

.. note::
   La compatibilidad con Amazon S3 y el almacenamiento compatible con S3 proviene del plugin
   ``fess-storage-s3``, que no forma parte de la distribución. Instálelo desde la página
   **Sistema > Plugin** de la pantalla de administración o con
   ``bin/fess-setup install plugin fess-storage-s3``.
   El tipo "Automático" también se resuelve como S3 cuando el punto final está vacío.

Configuración de GCS
~~~~~~~~~~~~~~~~~~~~

- Punto final: Punto final de GCS (utiliza el predeterminado de Google Cloud si está vacío)
- ID de proyecto: ID del proyecto de Google Cloud
- Ruta de credenciales: Ruta del archivo JSON de credenciales de la cuenta de servicio

.. note::
   La compatibilidad con Google Cloud Storage proviene del plugin ``fess-storage-gcs``, que no
   forma parte de la distribución. Instálelo desde la página **Sistema > Plugin** de la
   pantalla de administración o con ``bin/fess-setup install plugin fess-storage-gcs``.

Configuración del almacenamiento compatible con S3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Punto final: URL del punto final del servidor de almacenamiento (por ejemplo, ``http://shelfgate01:9000``)
- Clave de acceso: Clave de acceso del servidor de almacenamiento
- Clave secreta: Clave secreta del servidor de almacenamiento

`shelfgate <https://github.com/codelibs/shelfgate>`__ es un servidor de almacenamiento
compatible con S3 que guarda los objetos como archivos normales. Con Docker,
``compose-shelfgate.yaml`` lo inicia junto con |Fess| y con estos elementos ya configurados.
Consulte :doc:`../install/install-docker`.


Método de visualización
-----------------------

Para abrir la página de lista de objetos que se muestra a continuación, haga clic en [Sistema > Almacenamiento] en el menú izquierdo.

|image1|


Nombre
~~~~~~

Nombre del archivo del objeto


Tamaño
~~~~~~

Tamaño del objeto


Última modificación
~~~~~~~~~~~~~~~~~~~

Última modificación del objeto

Descarga
--------

Puede descargar el objeto haciendo clic en el botón de descarga.


Eliminar
--------

Puede eliminar el objeto haciendo clic en el botón de eliminar.


Carga
-----

Puede abrir la ventana de carga de archivos haciendo clic en el botón Subir en la esquina superior derecha.


Crear carpeta
-------------

Puede abrir la ventana de creación de carpeta haciendo clic en el icono de carpeta a la derecha de la visualización de ruta. Tenga en cuenta que no se pueden crear carpetas vacías.


.. |image0| image:: ../../../resources/images/es/15.11/admin/general-12.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/storage-1.png
