==================================
Conector de kintone
==================================

Visión General
==============

El conector de kintone proporciona funcionalidad para obtener los registros de las aplicaciones de kintone y registrarlos en el índice de |Fess|. Inicia sesión con el nombre de inicio de sesión y la contraseña de un usuario de kintone. Cada documento puede restringirse para que solo puedan buscarlo los usuarios que pueden verlo en kintone (consulte «Permisos» más adelante).

Esta funcionalidad requiere el plugin ``fess-ds-kintone``.

.. note::

   Este plugin es nuevo y tiene carácter experimental (Experimental). Los parámetros y el comportamiento pueden cambiar en el futuro. Envíe los informes de problemas y las solicitudes de funciones a `GitHub Issues <https://github.com/codelibs/fess-ds-kintone/issues>`__ del repositorio.

Contenido Soportado
===================

Se crea un documento por cada registro de las aplicaciones indicadas. Está formado por los campos del registro, incluidos los campos dentro de tablas. El texto enriquecido se indexa sin su formato, y un campo de archivos como los nombres de sus archivos.

Los comentarios de los registros, el contenido de los archivos adjuntos, las listas de registros relacionados y los hilos de los espacios no se indexan.

Cada rastreo es un rastreo completo.

Requisitos Previos
==================

1. Se requiere |Fess| 15.11 o posterior
2. Se requiere la instalación del plugin
3. Se requiere un usuario de kintone para el rastreo con autenticación por contraseña disponible

Instalación del Plugin
----------------------

Instálelo desde «Sistema» -> «Plugins» en la pantalla de administración, o ejecute ``bin/fess-setup install plugin fess-ds-kintone`` y reinicie |Fess|. Consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración en kintone
------------------------

Cree un usuario para el rastreo y concédale lo siguiente:

- El derecho a ver todos los registros y campos de cada aplicación que se vaya a indexar
- Si usa ``kintone.roles``, el derecho a administrar cada una de esas aplicaciones (es necesario para leer sus permisos)
- La pertenencia a cada espacio privado que contenga alguna de las aplicaciones

.. warning::

   Un usuario así es una cuenta con muchos privilegios. Este plugin solo lee.

Tenga en cuenta lo siguiente sobre la autenticación:

- La autenticación por contraseña no funciona con un usuario que tenga autenticación de dos factores
- Cuando cybozu.com solo permite iniciar sesión con SAML, únicamente los administradores de cybozu.com pueden usar la autenticación por contraseña
- No se admiten la autenticación básica ni los certificados de cliente
- Una restricción por dirección IP debe permitir el acceso del servidor de |Fess|

``password`` se cifra al guardarse y no se pasa al script.

Método de Configuración
=======================

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración Básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo
   * - Nombre
     - Company kintone
   * - Nombre del manejador
     - KintoneDataStore
   * - Permisos
     - (déjelo vacío si usa ``role=kintone.roles``; consulte «Permisos»)
   * - Habilitado
     - Activado

Configuración de Parámetros
---------------------------

::

    url=https://example.cybozu.com
    login_name=fess-crawler
    password=********
    apps=1,2
    user_name=code

Lista de Parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``url``
     - Sí
     - URL de su dominio de kintone (``http`` o ``https``). También es la base de las URL de los documentos
   * - ``login_name``
     - Sí
     - Nombre de inicio de sesión del usuario que rastrea
   * - ``password``
     - Sí
     - Contraseña de ese usuario
   * - ``apps``
     - Sí
     - Lista separada por comas de ID de aplicaciones: el número de la URL de una aplicación, ``/k/<ID de la aplicación>/``
   * - ``user_name``
     - Condicional
     - El tipo de nombre que corresponde al nombre de usuario de |Fess|: ``code`` (el nombre de inicio de sesión) o ``email``. Requerido si el script usa ``kintone.roles``
   * - ``default_permissions``
     - No
     - Lista separada por comas de permisos que se añaden a ``kintone.roles`` (``{user}name``, ``{group}name``, ``{role}name``)
   * - ``max_retry_count``
     - No
     - Número de reintentos ante HTTP 429, 5xx y fallos de conexión (predeterminado: ``3``)
   * - ``connection_timeout``
     - No
     - Tiempo de espera de conexión (milisegundos; predeterminado: ``10000``)
   * - ``read_timeout``
     - No
     - Tiempo de espera de lectura (milisegundos; predeterminado: ``30000``)

.. note::

   El rastreo falla si ``url``, ``login_name``, ``password``, ``apps``, ``user_name``, un valor numérico o una especificación de permisos no son válidos.

Configuración de Script
-----------------------

::

    url=kintone.url
    title=kintone.title
    content=kintone.content
    digest=kintone.content
    last_modified=kintone.updated
    role=kintone.roles

Campos Disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Campo
     - Descripción
   * - ``kintone.url``
     - URL del registro
   * - ``kintone.title``
     - Valor del campo de título de la aplicación, o ``<nombre de la aplicación> #<ID del registro>``
   * - ``kintone.content``
     - Valores de los campos del registro, uno por línea
   * - ``kintone.app_id``, ``kintone.app_name``
     - ID y nombre de la aplicación
   * - ``kintone.record_id``
     - ID del registro
   * - ``kintone.creator``, ``kintone.modifier``
     - Nombres de quien creó el registro y de quien lo modificó por última vez
   * - ``kintone.created``, ``kintone.updated``
     - Fechas de creación y actualización
   * - ``kintone.roles``
     - Los roles de búsqueda (consulte «Permisos»). Solo se establece cuando el script hace referencia a él

Permisos
========

Relación entre el campo «Permisos» y el script
----------------------------------------------

El conector ofrece como ``kintone.roles`` quién puede ver un documento, y el script decide si lo utiliza.

- Si se especifica ``role=kintone.roles``, los roles de un documento se sustituyen por el valor de ``kintone.roles``. El conector incluye el valor del campo «Permisos» en ``kintone.roles``, por lo que ese valor sigue aplicándose.
- Si ningún valor del script hace referencia a ``kintone.roles``, un documento tiene solo el valor del campo «Permisos», y **no se lee ni se aplica ningún permiso de kintone**. Se indexan todos los campos de todos los registros de las aplicaciones indicadas, incluidas las aplicaciones con permisos de registro o de campo, y los encuentra cualquiera a quien nombre ese campo. ``user_name`` no es necesario y ``default_permissions`` no tiene efecto.

``kintone.roles`` incluye lo siguiente:

- Los usuarios que pueden ver los registros de la aplicación (véase más abajo)
- El valor de ``default_permissions``
- El valor del campo «Permisos» de la configuración del almacén de datos

No hay roles de grupos. Un registro para el que esta lista queda vacía no se indexa.

.. warning::

   Si usa ``kintone.roles``, elimine ``{role}guest`` del campo «Permisos». La pantalla «Crear nuevo» rellena este campo con ``{role}guest`` (el rol que se da a quienes buscan de forma anónima, sin iniciar sesión). Si se deja, se añade a ``kintone.roles``, y los registros pueden buscarlos todos sin iniciar sesión. Si el campo «Permisos» o ``default_permissions`` contienen el rol de invitado, el conector escribe una advertencia en el registro en cada rastreo.

Quién Recibe un Rol
-------------------

- Los usuarios activos que usan kintone. Los usuarios invitados y los usuarios suspendidos no reciben ningún rol
- Permisos de aplicación: la primera fila que coincide con un usuario decide si puede ver los registros. Un usuario con el que no coincide ninguna fila no puede. Se evalúan las filas que nombran usuarios, grupos, todos, organizaciones (con o sin las inferiores) y el creador de la aplicación
- Espacios privados: una aplicación en un espacio privado se limita a los miembros del espacio. Las aplicaciones en espacios de invitados no se admiten y hacen que el rastreo falle
- Permisos de registro: una aplicación que tiene algún permiso de registro se omite por completo, con una advertencia, y se eliminan sus documentos de rastreos anteriores
- Permisos de campo: un campo con permisos se omite para todos, incluidos los campos de un grupo de campos con permisos

Los cambios de permisos surten efecto en el siguiente rastreo.

Correspondencia de los nombres de usuario
-----------------------------------------

``user_name`` indica qué nombre del usuario de kintone coincide con el nombre de usuario de |Fess|. El nombre debe coincidir incluyendo mayúsculas y minúsculas.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - ``user_name``
     - Nombre utilizado
     - Notas
   * - ``code``
     - Nombre de inicio de sesión
     - Úselo cuando los usuarios de |Fess| se nombren con su nombre de inicio de sesión de cybozu.com, por ejemplo desde el mismo directorio
   * - ``email``
     - Dirección de correo del usuario
     - Un usuario sin dirección, o que la comparte con otro usuario activo, no recibe ningún rol

Lo que Debe Comprobar
---------------------

La API no informa al conector de lo siguiente, por lo que no puede aplicarlo:

- **Grupos de aplicaciones**: la administración del sistema de kintone puede denegar a algunos usuarios el uso de todas las aplicaciones de un grupo de aplicaciones. No indique una aplicación cuyo grupo de aplicaciones deniegue el acceso a alguien, porque esos usuarios seguirían encontrando sus registros en |Fess|
- **Acceso entre organizaciones**: «Block access between organizations» de cybozu.com debe estar desactivado. Cuando está activado, el usuario que rastrea puede ver solo una parte de los miembros de una organización o un grupo, y un usuario que falte en una fila que deniega el acceso podría quedar autorizado por una fila posterior
- **Grupos dinámicos**: si los permisos de una aplicación deniegan a un grupo cuyos miembros se deciden mediante condiciones, compruebe que esos usuarios no encuentran los registros de la aplicación en |Fess|

Contenido Eliminado y Acceso Revocado
=====================================

Cuando un script usa ``kintone.roles``, se aplica ``keep_expires_docs=false`` salvo que se especifique en la configuración del almacén de datos. Cuando un rastreo tiene éxito, se eliminan los documentos que el rastreo no leyó. También se eliminan los documentos antiguos que llevan el rol de un usuario cuyo acceso se ha revocado.

Cuando no se usa ``kintone.roles``, se aplica el comportamiento predeterminado de |Fess|, y el contenido eliminado en kintone sigue pudiendo buscarse hasta que el documento caduque (ajuste «Eliminar documentos anteriores» de la página General, tres días de forma predeterminada).

.. warning::

   Mientras los rastreos fallan, los documentos antiguos no se eliminan y siguen pudiendo buscarse hasta que caducan. Lo mismo ocurre con los documentos con acceso revocado. Vigile «Información del sistema» -> «URL con fallos».

Manejo de Errores
=================

- Si no se puede leer una aplicación, un permiso, un espacio, una lista de usuarios o una lista de registros, o no se puede indexar un documento, el rastreo se considera fallido y no se eliminan los documentos de rastreos anteriores. El estado de la tarea del rastreador sigue siendo ``ok``, así que revise «Información del sistema» -> «URL con fallos» y el registro del rastreador.
- Los errores HTTP 429 y 5xx y los fallos de conexión se reintentan hasta ``max_retry_count`` veces. Si hay una cabecera ``Retry-After``, el conector espera ese tiempo (600 segundos como máximo).

Limitaciones
============

- Los registros pueden ser encontrados por menos personas que en kintone: si usa ``kintone.roles``, nadie encuentra los registros de una aplicación con permisos de registro ni el contenido de un campo con permisos, ni siquiera quienes kintone autoriza.
- La cuenta ``Administrator`` de cybozu.com no recibe ningún rol. Use ``default_permissions`` para los administradores.
- No hay rastreo incremental.
- kintone limita el número de solicitudes de API de cada aplicación por día. Un rastreo usa unas pocas solicitudes por aplicación y una por cada 500 registros.

Solución de Problemas
=====================

El rastreo falla
----------------

1. Compruebe que el usuario puede ver los registros y campos de las aplicaciones y, si usa ``kintone.roles``, que puede administrarlas
2. Compruebe que el usuario no tiene autenticación de dos factores y puede usar la autenticación por contraseña
3. Compruebe que ``apps`` no incluye ninguna aplicación de un espacio de invitados
4. Compruebe que ``url`` es la URL definitiva, que no redirige. El conector no sigue las redirecciones HTTP

No aparece en los resultados de búsqueda
----------------------------------------

1. Si el script tiene ``role=kintone.roles``, compruebe que el nombre de usuario de |Fess| coincide (incluyendo mayúsculas y minúsculas) con el nombre indicado por ``user_name``
2. Revise los permisos de la aplicación y que la aplicación no tenga permisos de registro
3. Si no hay ninguna línea ``role=``, compruebe que el campo «Permisos» no esté vacío

Información de Referencia
=========================

- :doc:`ds-overview` - Descripción general de los conectores de almacén de datos
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacenes de datos
- :doc:`../../admin/failureurl-guide` - URL con fallos
- :doc:`../../admin/plugin-guide` - Guía de gestión de plugins
- `fess-ds-kintone <https://github.com/codelibs/fess-ds-kintone>`__
