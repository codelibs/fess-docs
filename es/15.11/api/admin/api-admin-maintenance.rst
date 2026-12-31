==========================
Maintenance API
==========================

Visión General
==============

La API de Maintenance ejecuta con un token de acceso las operaciones de la página :doc:`../../admin/maintenance-guide`: iniciar la reindexación, recargar el índice de documentos, eliminar los índices del rastreador, reconstruir los índices de configuración, descargar información de diagnóstico y consultar el estado de ejecución de estas operaciones.

Autenticación
=============

El acceso a esta API requiere autenticación mediante un token de acceso. Especifique el token de acceso en el encabezado de la solicitud.

::

    Authorization: Bearer <token de acceso>

El token de acceso debe tener el permiso de Admin API (por defecto ``Radmin-api``). Para obtener información sobre cómo obtener un token de acceso y los detalles de los permisos, consulte :doc:`api-admin-overview`.

URL Base
========

::

    /api/admin/maintenance

Lista de Endpoints
==================

.. list-table::
   :header-rows: 1
   :widths: 15 25 60

   * - Método
     - Ruta
     - Descripción
   * - GET
     - /
     - Obtener el estado de ejecución
   * - PUT
     - /reindex
     - Iniciar la reindexación
   * - PUT
     - /reload
     - Recargar el índice de documentos
   * - DELETE
     - /crawler
     - Eliminar los índices del rastreador
   * - PUT
     - /rebuild
     - Reconstruir los índices de configuración
   * - GET
     - /diagnostic
     - Descargar información de diagnóstico

La reindexación, la recarga, la eliminación y la reconstrucción se ejecutan de forma asíncrona. Una respuesta con ``status`` ``0`` significa que la operación se ha aceptado, no que haya terminado ni que haya tenido éxito. La solicitud se rechaza mientras la misma operación está en ejecución.

.. note::

   Estas operaciones tampoco se inician mientras haya un trabajo en ejecución en cualquier instancia. Se devuelve el estado HTTP ``400`` y ``message`` indica los nombres de los trabajos en ejecución. Los trabajos que se ejecutan cada minuto, como ``Thumbnail Generator``, cuentan mientras se ejecutan, así que vuelva a enviar una solicitud rechazada al cabo de unos segundos. Un trabajo que se estaba ejecutando en una instancia detenida o reiniciada sigue contando hasta ``coordinator.heartbeat.ttl`` (por defecto 180000 milisegundos, es decir, 3 minutos).

Obtener el estado de ejecución
==============================

Solicitud
---------

::

    GET /api/admin/maintenance

Respuesta
---------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "operations": [
          {"name": "reindex", "running": false},
          {"name": "reload_doc_index", "running": true, "hostname": "fess-node1", "created_time": 1796431977058},
          {"name": "clear_crawler_index", "running": false},
          {"name": "reindex_config", "running": false}
        ]
      }
    }

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Descripción
   * - ``operations[].name``
     - Nombre de la operación: ``reindex`` (``/reindex``), ``reload_doc_index`` (``/reload``), ``clear_crawler_index`` (``/crawler``) o ``reindex_config`` (``/rebuild``)
   * - ``operations[].running``
     - ``true`` mientras la operación está en ejecución
   * - ``operations[].hostname``
     - Nombre del host que ejecuta la operación (solo durante la ejecución)
   * - ``operations[].created_time``
     - Momento en que se inició la operación, en milisegundos desde la época (solo durante la ejecución)

.. note::

   Tenga en cuenta lo siguiente al consultar ``running``.

   - ``false`` no significa éxito. También es ``false`` después de una operación fallida. Los errores se anotan en el registro del servidor.
   - El estado de ejecución de una reindexación se prolonga hasta que termina la copia, también cuando ``replace_aliases`` está en ``false``. Si la instancia que la ejecuta se detiene, caduca como máximo al cabo de ``coordinator.heartbeat.ttl`` (por defecto 180000 milisegundos, es decir, 3 minutos). Sin embargo, si no se puede leer el estado de la tarea de copia (por ejemplo, cuando el usuario del motor de búsqueda no tiene el permiso ``cluster:monitor/task/get``), el estado de ejecución se libera y muestra ``false`` mientras todavía se están copiando documentos.
   - El estado de ejecución de una reconstrucción de los índices de configuración (``reindex_config``) se prolonga hasta que termina la reconstrucción. Si la instancia que la ejecuta se detiene, caduca como máximo al cabo de ``coordinator.heartbeat.ttl``. Si una reconstrucción se queda bloqueada, el estado permanece hasta que reinicie esa instancia; en ese caso, antes de volver a reconstruir, compruebe si ha quedado un índice de copia de seguridad como se describe en :doc:`../../admin/maintenance-guide`.
   - En ``reload_doc_index`` y ``clear_crawler_index``, el estado de ejecución caduca según ``coordinator.operation.ttl`` (por defecto 7200000 milisegundos, es decir, 2 horas) y no se prolonga. Una operación que tarde más muestra ``false`` aunque siga en ejecución, y la misma operación vuelve a aceptarse.
   - También es ``false`` cuando el estado no se puede leer del motor de búsqueda.

Iniciar la reindexación
=======================

Copia los documentos del índice de documentos actual a un índice nuevo. Todos los campos son opcionales y la solicitud puede enviarse sin cuerpo.

Solicitud
---------

::

    PUT /api/admin/maintenance/reindex

.. code-block:: json

    {
      "replace_aliases": true,
      "reset_dictionaries": false,
      "number_of_shards_for_doc": "5",
      "auto_expand_replicas_for_doc": "0-1"
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 20 35

   * - Campo
     - Tipo
     - Valor por defecto
     - Descripción
   * - ``replace_aliases``
     - boolean
     - ``true``
     - Mover los alias ``fess.search`` y ``fess.update`` al índice nuevo cuando termine la copia
   * - ``reset_dictionaries``
     - boolean
     - ``false``
     - Restablecer la configuración de los diccionarios. No tiene efecto con un motor de búsqueda sin los plugins de CodeLibs
   * - ``number_of_shards_for_doc``
     - string
     - Valor de ``index.number_of_shards``
     - Número de shards del índice nuevo (hasta 10 caracteres). Si está vacío, se usa el valor por defecto
   * - ``auto_expand_replicas_for_doc``
     - string
     - Valor de ``index.auto_expand_replicas``
     - ``index.auto_expand_replicas`` del índice nuevo (hasta 10 caracteres). Si está vacío, se usa el valor por defecto

Se devuelve el estado HTTP ``400`` cuando no se puede crear el índice nuevo, por ejemplo porque el número de shards no es válido.

Respuesta
---------

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0
      }
    }

Recargar el índice de documentos
================================

Escribe los diccionarios guardados en los archivos del motor de búsqueda y después cierra y vuelve a abrir el índice al que apunta el alias ``fess.update``. El índice no se puede consultar mientras está cerrado. La solicitud no tiene cuerpo.

Solicitud
---------

::

    PUT /api/admin/maintenance/reload

.. note::

   No está disponible con un motor de búsqueda sin los plugins de CodeLibs (``search_engine.type`` con el valor ``vanilla``, ``aws`` o ``cloud``); se devuelve el estado HTTP ``404``.

Eliminar los índices del rastreador
===================================

Elimina los índices del rastreador (``fess_crawler.queue``, ``fess_crawler.data`` y ``fess_crawler.filter``). La solicitud no tiene cuerpo.

Solicitud
---------

::

    DELETE /api/admin/maintenance/crawler

.. warning::

   No ejecute esta operación mientras haya un rastreador en ejecución.

Reconstruir los índices de configuración
========================================

Vuelve a crear los índices de configuración con las asignaciones más recientes. Los datos guardados se conservan.

Mientras se reconstruyen los índices de configuración o de usuarios (``rebuild_config_index`` o ``rebuild_user_index``), las solicitudes a la Admin API que modifican algo (``POST``, ``PUT``, ``DELETE``) se rechazan con HTTP ``503``, salvo las operaciones de esta página y ``PUT /api/admin/scheduler/{id}/stop``. También se rechazan los cambios en la pantalla de administración y los cambios de contraseña, passkeys, favoritos y etiquetas de usuario mediante la API v2. Durante ese tiempo no se inician trabajos. La reconstrucción solo de los índices de registro no rechaza los cambios.

Solicitud
---------

::

    PUT /api/admin/maintenance/rebuild

.. code-block:: json

    {
      "rebuild_config_index": true,
      "rebuild_user_index": false,
      "rebuild_log_index": false,
      "load_bulk_data": false
    }

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 40

   * - Campo
     - Tipo
     - Valor por defecto
     - Descripción
   * - ``rebuild_config_index``
     - boolean
     - ``false``
     - Reconstruir los índices de configuración (``fess_config``)
   * - ``rebuild_user_index``
     - boolean
     - ``false``
     - Reconstruir los índices de usuarios (``fess_user``)
   * - ``rebuild_log_index``
     - boolean
     - ``false``
     - Reconstruir los índices de registros (``fess_log``)
   * - ``load_bulk_data``
     - boolean
     - ``false``
     - Cargar los datos por defecto durante la reconstrucción. Los datos existentes no se sobrescriben

Establezca en ``true`` al menos uno de los campos ``rebuild_config_index``, ``rebuild_user_index`` y ``rebuild_log_index``. A diferencia de la pantalla de administración, no hay ningún destino seleccionado por defecto.

.. warning::

   Haga una copia de seguridad de la configuración antes de ejecutar esta operación.

   ``rebuild_config_index`` también elimina y vuelve a crear el índice que contiene los tokens de acceso (``fess_config.access_token``). Mientras tanto, la autenticación de la API puede fallar. En una prueba con pocos datos, las solicitudes enviadas aproximadamente cada segundo no fallaron. El índice que contiene el estado de ejecución (``fess_config.coordinator``) no se vuelve a crear.

Descargar información de diagnóstico
====================================

Devuelve el mismo archivo zip de diagnóstico que el botón «Descargar registros» de la página de mantenimiento. Para saber qué archivos contiene, consulte :doc:`../../admin/maintenance-guide`.

Solicitud
---------

::

    GET /api/admin/maintenance/diagnostic

Respuesta
---------

La respuesta es un archivo ``application/octet-stream`` llamado ``log<yyyyMMddHHmm>.zip``. No contiene tokens de acceso de la Admin API, y los valores secretos de los archivos de configuración se sustituyen por ``XXXXXXXX``.

.. warning::

   Los archivos de registro no se enmascaran. En ``fess_basic_config.bulk`` se sustituyen por ``XXXXXXXX`` los siguientes valores: los de los encabezados de solicitud, las contraseñas de la autenticación web y de archivos, los valores de las líneas ``name=value`` de los parámetros y de los scripts de almacén de datos (las líneas con otro formato, por completo), los scripts de los trabajos programados, el script usado como reemplazo en un mapeo de rutas (después del nombre del motor) y los valores de los parámetros de consulta de las URL y rutas de las configuraciones de rastreo, los mapeos de rutas y las etiquetas. La información de usuario (``user:password@``) de esas URL y rutas se elimina. Los tokens de acceso no se incluyen. Todo lo demás se escribe tal como está almacenado. Revise el contenido antes de enviar el archivo zip a terceros.

Respuestas de error
===================

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - Estado HTTP
     - ``status``
     - Causa
   * - 400
     - 1
     - La misma operación ya está en ejecución
   * - 400
     - 1
     - Hay un trabajo en ejecución
   * - 400
     - 1
     - No se puede crear el índice de destino de la reindexación
   * - 400
     - 1
     - No se ha especificado ningún destino de reconstrucción
   * - 400
     - 1
     - El valor de un campo no es válido, por ejemplo una cadena de más de 10 caracteres
   * - 401
     - 3
     - El token de acceso falta, no es válido o no tiene el permiso necesario
   * - 404
     - 9
     - Recarga con un motor de búsqueda sin los plugins de CodeLibs

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 1,
        "message": "La operación ya se está ejecutando en fess-node1."
      }
    }

Una cadena distinta de ``true`` o ``false`` en un campo booleano no se rechaza; se trata como ``false``.

Para más detalles sobre los valores de ``status`` y los códigos de estado HTTP, consulte :doc:`api-admin-overview`.

Ejemplos de uso
===============

Obtener el estado de ejecución
------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance" \
         -H "Authorization: Bearer YOUR_TOKEN"

Iniciar la reindexación
-----------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reindex" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"replace_aliases": true}'

Recargar el índice de documentos
--------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/reload" \
         -H "Authorization: Bearer YOUR_TOKEN"

Eliminar los índices del rastreador
-----------------------------------

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/maintenance/crawler" \
         -H "Authorization: Bearer YOUR_TOKEN"

Reconstruir los índices de configuración
----------------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/maintenance/rebuild" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -H "Content-Type: application/json" \
         -d '{"rebuild_config_index": true}'

Descargar información de diagnóstico
------------------------------------

.. code-block:: bash

    curl -X GET "http://localhost:8080/api/admin/maintenance/diagnostic" \
         -H "Authorization: Bearer YOUR_TOKEN" \
         -o diagnostic.zip

Referencias
===========

- :doc:`api-admin-overview` - Visión general de Admin API
- :doc:`api-admin-backup` - API de copia de seguridad
- :doc:`../../admin/maintenance-guide` - Guía de administración de mantenimiento
