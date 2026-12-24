==========================
API de Documents
==========================

Visión General
==============

La API de Documents es una Admin API de |Fess| para registrar documentos de forma masiva en el índice.
Permite a sistemas externos agregar documentos generados directamente al índice sin necesidad de un rastreador.
Se pueden registrar varios documentos en una sola solicitud.

URL Base
========

::

    /api/admin/documents

Autenticación
=============

Para llamar a esta API se requiere autenticación mediante token de acceso, tal como se describe en :doc:`api-admin-overview`.
El token debe tener el permiso de acceso a Admin API (por defecto ``Radmin-api``).
Este permiso se puede cambiar mediante la clave de configuración ``api.admin.access.permissions``.

.. warning::

   Un token con este permiso puede llamar a todas las API de administración, no solo a este endpoint.
   Emita un token dedicado para el registro, establezca una fecha de caducidad y manténgalo en secreto.
   En el campo de permisos de la pantalla de tokens de acceso, introduzca ``{role}admin-api`` (se guarda como ``Radmin-api``).

Lista de Endpoints
==================

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - Método
     - Ruta
     - Descripción
   * - PUT
     - /bulk
     - Registro masivo de documentos

.. note::

   Este endpoint acepta únicamente el método ``PUT``.

Registro Masivo de Documentos
==============================

Registra varios documentos en el índice de forma masiva.

Solicitud
---------

::

    PUT /api/admin/documents/bulk
    Content-Type: application/json

Cuerpo de la Solicitud
~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: json

    {
      "documents": [
        {
          "url": "https://example.com/page1",
          "title": "Página de ejemplo 1",
          "content": "Este es el texto del cuerpo de la página 1."
        },
        {
          "url": "https://example.com/page2",
          "title": "Página de ejemplo 2",
          "content": "Este es el texto del cuerpo de la página 2."
        }
      ]
    }

Descripción de Campos
~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Campo
     - Requerido
     - Descripción
   * - ``documents``
     - Sí
     - Array de documentos a registrar. Cada documento se especifica como un mapa de nombres de campo y valores. Si es ``null`` o un array vacío, se devuelve un error (``status`` = ``1``).

Campos del Documento
~~~~~~~~~~~~~~~~~~~~

En cada documento se pueden especificar libremente los campos del índice como un mapa de nombres y valores.
Como mínimo, se deben especificar ``url`` y ``title`` (según la configuración de campos requeridos
``index.admin.required.fields``; el valor predeterminado es ``url,title,role,boost``, y dado que
``role`` y ``boost`` se autocompletan como se describe más adelante, en la práctica ``url`` y ``title`` son obligatorios).

Si a un solo documento le falta un campo obligatorio o tiene un tipo incorrecto, se rechaza toda la solicitud y no se registra ningún documento.

Los siguientes campos se completan automáticamente si se omiten:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Valor predeterminado al omitir
   * - ``content_length``
     - Suma del número de caracteres de ``title`` y ``content``
   * - ``favorite_count``
     - ``0``
   * - ``click_count``
     - ``0``
   * - ``boost``
     - ``1.0``
   * - ``role``
     - ``["Rguest", "1guest"]`` (roles de invitado, cuando ``role.search.guest.permissions`` tiene el valor predeterminado)
   * - ``last_modified``
     - Hora actual
   * - ``timestamp``
     - Hora actual

Además, los siguientes campos se generan automáticamente al registrar:

- ``id`` - Se genera de forma determinista a partir de la ``url`` del documento (y de ``role`` y ``virtual_host``),
  y se utiliza como ID de documento en OpenSearch (``_id``). Este valor se devuelve en ``items[].id``
  de la respuesta.
- ``doc_id`` - Se genera un UUID aleatorio en cada registro y se almacena como campo del documento.

.. note::

   ``id`` se genera a partir de la combinación de ``url``, ``role`` y ``virtual_host``. Si se vuelve a registrar la
   misma combinación, se sustituye todo el documento existente (``items[].result`` es ``OK``). Los campos omitidos no
   se conservan y valores como ``click_count`` vuelven a los predeterminados.

   Si se registra con otro ``role`` o ``virtual_host``, se crea otro documento y el de los permisos anteriores
   permanece. Para cambiar los permisos, elimine por URL (consulte Ejemplos de Uso) y vuelva a registrar.

Especificación de permisos (role)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Los valores de ``role`` no se convierten: se almacenan tal como se indican.
Los valores con la forma ``{user}taro`` o ``{role}guest`` no coinciden con ningún usuario de búsqueda.
Indique en un array valores codificados como los siguientes.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Valor
     - Significado
   * - ``1taro``
     - Usuario ``taro`` (prefijo ``1``)
   * - ``2sales``
     - Grupo ``sales`` (prefijo ``2``)
   * - ``Radmin``
     - Rol ``admin`` (prefijo ``R``)
   * - ``D2sales``
     - Denegar el grupo ``sales`` (anteponga ``D`` al valor que se deniega)

Los nombres se comparan de forma exacta, distinguiendo mayúsculas y minúsculas.
Indique los valores de denegación junto con valores de permiso. Un documento que solo tiene valores de denegación no aparece en los resultados.
Si se omite ``role``, se asignan los roles de invitado y el documento aparece también en las búsquedas de usuarios sin sesión iniciada.

Notas Adicionales
~~~~~~~~~~~~~~~~~

- Si se incluye ``"auto"`` en el campo ``lang``, el idioma se detecta automáticamente a partir del cuerpo del documento.
- Si se especifica ``config_id``, se aplica el pipeline de ingesta (ingest pipeline) de la configuración de rastreo correspondiente.
- Si la generación de miniaturas está habilitada (``thumbnail.crawler.enabled``), se intentará generar una miniatura al registrar.
- Los valores de cada campo se validan según la configuración de tipo del campo (``index.admin.array.fields``,
  ``index.admin.date.fields``, ``index.admin.long.fields``, etc.).
  Si el tipo no coincide, se devuelve un error (``status`` = ``1``).
- No se aplican los plugins de ingesta de |Fess| (el ingest pipeline elegido con ``config_id`` es una función del motor de búsqueda, distinta de esos plugins).
- No se asigna ``label`` según las URL objetivo de la configuración de etiquetas. Si es necesario, indique en ``label`` un array de valores de etiqueta.
  Al ejecutar el trabajo "Label Updater", ``label`` se sobrescribe con los valores basados en la URL.

Respuesta
---------

La respuesta devuelve el resultado de procesamiento de cada documento registrado en el array ``items``.
Los elementos exitosos incluyen ``result`` e ``id``, y los elementos fallidos incluyen ``result`` y ``message``.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 0,
        "items": [
          {
            "result": "CREATED",
            "id": "abcdef0123456789"
          },
          {
            "result": "CREATED",
            "id": "0123456789abcdef"
          }
        ]
      }
    }

Cuando ``status`` es ``0``, indica que todos los documentos se registraron correctamente.
En ``items[].result`` se establece ``CREATED`` para nuevos documentos y ``OK`` para documentos existentes actualizados.

Si el registro falla en alguno de los elementos, ``status`` será ``9`` (FAILED) y
el elemento correspondiente incluirá el campo ``message`` (en ``result`` se establecerá
el nombre del estado de error, como ``CONFLICT`` o ``BAD_REQUEST``). Los elementos exitosos devuelven su ``id`` normalmente.

.. code-block:: json

    {
      "response": {
        "version": "15.11",
        "status": 9,
        "items": [
          {
            "result": "CREATED",
            "id": "abcdef0123456789"
          },
          {
            "result": "BAD_REQUEST",
            "message": "failure reason ..."
          }
        ]
      }
    }

.. note::

   Si la solicitud en sí es inválida (``documents`` no especificado o vacío, campos requeridos ausentes,
   tipo de campo incorrecto, etc.), el proceso de registro de documentos no se ejecuta y
   se devuelve una respuesta de error con ``status`` = ``1`` (BAD_REQUEST) y ``message``.
   En este caso, no se devuelve el array ``items``.

Campos de Respuesta
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Descripción
   * - ``items``
     - Array de resultados de procesamiento de cada documento
   * - ``items[].result``
     - Nombre del estado del resultado de procesamiento. ``CREATED`` para nuevos documentos, ``OK`` para actualizaciones, o nombre del estado de error como ``BAD_REQUEST`` en caso de fallo
   * - ``items[].id``
     - ID del documento registrado (solo en caso de éxito)
   * - ``items[].message``
     - Mensaje con el motivo del fallo (solo en caso de fallo)

Ejemplos de Uso
===============

Registro Masivo de Documentos
------------------------------

.. code-block:: bash

    curl -X PUT "http://localhost:8080/api/admin/documents/bulk" \
         -H "Authorization: Bearer ${FESS_TOKEN}" \
         -H "Content-Type: application/json" \
         -d '{
           "documents": [
             {
               "url": "https://example.com/page1",
               "title": "Página de ejemplo 1",
               "content": "Este es el texto del cuerpo de la página 1.",
               "role": ["Rguest"]
             }
           ]
         }'

Eliminación de Documentos por URL
---------------------------------

Para eliminar, use ``DELETE /api/admin/searchlist/query`` de la :doc:`api-admin-searchlist`.
Indique ``q`` en un cuerpo de solicitud JSON, no en la cadena de consulta de la URL.
Al encerrar la URL entre comillas dobles, como en ``url:"..."``, se seleccionan los documentos cuya URL coincide exactamente.

.. code-block:: bash

    curl -X DELETE "http://localhost:8080/api/admin/searchlist/query" \
         -H "Authorization: Bearer ${FESS_TOKEN}" \
         -H "Content-Type: application/json" \
         -d '{"q": "url:\"https://example.com/page1\""}'

También se eliminan los documentos con otro ``role`` o ``virtual_host`` y los documentos rastreados con la misma URL.
El número de documentos eliminados se devuelve en ``count`` (``status`` es ``0`` aunque no haya coincidencias).
``items[].id`` del registro masivo no es un ``doc_id``, por lo que no sirve para ``DELETE /api/admin/searchlist/doc/{id}``.

Información de Referencia
=========================

- :doc:`api-admin-overview` - Visión general de Admin API
- :doc:`api-admin-searchlist` - API de búsqueda y gestión de documentos
- :doc:`api-admin-crawlinginfo` - API de información de rastreo
- :doc:`../../admin/searchlist-guide` - Guía de gestión de lista de búsqueda
