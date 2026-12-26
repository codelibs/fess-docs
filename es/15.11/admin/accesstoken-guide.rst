===============
Token de acceso
===============

Descripción general
===================

La página de configuración de tokens de acceso gestiona los tokens de acceso.

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista de configuración de tokens de acceso que se muestra a continuación, haga clic en [Sistema > Token de acceso] en el menú izquierdo.

|image0|

Haga clic en el nombre de la configuración para abrir su página de detalles y, a continuación, haga clic en el botón Editar para editarla.

Crear configuración
-------------------

Para abrir la página de configuración de token de acceso, haga clic en el botón "Crear nuevo".

|image1|

Parámetros de configuración
----------------------------

Nombre
::::::

Especifique un nombre para describir este token de acceso.

Permisos
::::::::

Configure los permisos del token de acceso.
Descríbalo en el formato ``{user|group|role}name``.
Por ejemplo, para que los usuarios que pertenecen al grupo developer vean los resultados de búsqueda, configure el permiso como "{group}developer".

.. warning::

   Un token de acceso con el permiso ``{role}admin-api`` (almacenado como ``Radmin-api``) puede usar todos los endpoints de la Admin API; consulte :doc:`../api/admin/api-admin-overview`. Un usuario con el rol ``admin-accesstoken`` puede emitir un token de este tipo y mostrar su valor, por lo que debe tratar este rol como equivalente al rol de administrador y concederlo únicamente a operadores de confianza. Un usuario que solo tiene ``admin-accesstoken-view`` puede abrir la lista y los detalles de los tokens de acceso, pero no se le muestran los valores de los tokens.

Nombre del parámetro
::::::::::::::::::::

Especifique el nombre del parámetro de solicitud al especificar permisos como consulta de búsqueda.

.. warning::

   La funcionalidad de nombre de parámetro está diseñada únicamente para su uso en entornos internos de confianza.
   Cuando esta funcionalidad está habilitada, se pueden especificar permisos adicionales a través de parámetros de URL.
   Sin embargo, en entornos accesibles externamente o cuando se expone como una API pública,
   usuarios malintencionados pueden manipular los parámetros de URL para escalar a privilegios que no deberían tener.

   Tenga en cuenta lo siguiente:

   * Use esta funcionalidad solo cuando |Fess| esté integrado dentro de otra aplicación o servicio que controle completamente las solicitudes entrantes.
   * No configure un nombre de parámetro cuando |Fess| esté expuesto a redes no confiables.
   * Asegúrese de que los parámetros de URL no puedan ser manipulados por usuarios externos al usar tokens de acceso.
   * Los permisos indicados mediante el parámetro no solo se usan para filtrar los resultados de búsqueda, sino también para comprobar los «Permisos del chat» del modo de búsqueda IA.

Caduca
:::::::

Especifique la fecha de vencimiento del token de acceso.

Eliminar configuración
----------------------

Haga clic en el nombre de la configuración en la página de lista y haga clic en el botón de eliminar para que aparezca un cuadro de diálogo de confirmación.
Al presionar el botón de eliminar del cuadro de diálogo, se eliminará la configuración.



.. |image0| image:: ../../../resources/images/es/15.11/admin/accesstoken-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/accesstoken-2.png
