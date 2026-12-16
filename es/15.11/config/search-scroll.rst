==========================================
Obtención Masiva de Resultados de Búsqueda
==========================================

Descripción General
===================

En las búsquedas normales de |Fess|, solo se muestra un número limitado de resultados de búsqueda mediante la función de paginación.
Si desea obtener todos los resultados de búsqueda de una sola vez, utilice la función de Búsqueda Scroll (Scroll Search).

Esta función es útil cuando necesita procesar todos los resultados de búsqueda, como en exportaciones masivas de datos, copias de seguridad y análisis de grandes volúmenes de datos.

Casos de Uso
============

La búsqueda scroll es adecuada para los siguientes propósitos:

- Exportación completa de resultados de búsqueda
- Obtención de grandes volúmenes de datos para análisis
- Obtención de datos en procesos por lotes
- Sincronización de datos con sistemas externos
- Recopilación de datos para generación de informes

.. warning::
   La búsqueda scroll devuelve grandes volúmenes de datos, por lo que consume más recursos del servidor en comparación con las búsquedas normales. Habilítela solo cuando sea necesario.

Método de Configuración
=======================

Habilitación de la Búsqueda Scroll
------------------------------------

Por defecto, la búsqueda scroll está deshabilitada por motivos de seguridad y rendimiento.
Para habilitarla, modifique la siguiente configuración en ``app/WEB-INF/classes/fess_config.properties`` (en paquetes RPM/DEB,
``/etc/fess/fess_config.properties``).

::

    api.search.scroll=true

.. note::
   Después de cambiar la configuración, es necesario reiniciar |Fess|.

Duración del Contexto de Scroll
---------------------------------

La duración del contexto de scroll de la búsqueda scroll está fijada internamente en |Fess| en ``1m`` (1 minuto).
Este valor no se puede cambiar desde ``fess_config.properties``.

.. note::
   Existe una configuración llamada ``index.scroll.search.timeout``, pero esta se utiliza para operaciones internas que implican actualización o eliminación del índice (update by query / delete by query) y no afecta al tiempo de espera de esta función (scroll de búsqueda).

Configuración de Campos de Respuesta
--------------------------------------

Puede personalizar los campos que se incluyen en la respuesta de los resultados de búsqueda.
Por defecto, se devuelven muchos campos, pero puede especificar campos adicionales.

::

    query.additional.scroll.response.fields=content
    query.additional.api.response.fields=content

Al especificar múltiples campos, enumérelos separados por comas.

.. note::
   El campo ``content`` no está incluido en la respuesta predeterminada. Para obtener el texto
   completo se necesitan las dos configuraciones anteriores. ``query.additional.scroll.response.fields``
   añade el campo a los que se obtienen del índice, y ``query.additional.api.response.fields`` lo añade a los
   campos que la API puede devolver. Con solo una de ellas, ``content`` no se emite.

Método de Uso
=============

Uso Básico
----------

Para acceder a la búsqueda scroll, utilice la siguiente URL.

::

    http://localhost:8080/api/v2/documents/all?q=palabra_clave_búsqueda

Los resultados de búsqueda se devuelven en formato NDJSON (Newline Delimited JSON).
Cada línea representa un documento en formato JSON.

**Ejemplo:**

::

    curl "http://localhost:8080/api/v2/documents/all?q=Fess"

Parámetros de Solicitud
------------------------

En la búsqueda scroll, puede utilizar los siguientes parámetros.

.. note::
   La búsqueda scroll solo admite el método GET. Con los métodos que modifican el estado, como ``POST``,
   la validación del token CSRF se realiza primero, por lo que una solicitud sin un encabezado
   ``X-Fess-CSRF-Token`` válido recibe ``403 Forbidden`` (``forbidden``) (consulte :doc:`../api/api-overview`).
   Con un token válido se devuelve ``405 Method Not Allowed`` (``method_not_allowed``).

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Nombre del Parámetro
     - Descripción
   * - ``q``
     - Consulta de búsqueda (obligatorio)
   * - ``num``
     - Número de resultados a obtener en cada scroll (predeterminado: 10, máximo: 100)
   * - ``fields.label``
     - Filtrado por etiqueta

.. note::
   El valor máximo de ``num`` se controla mediante ``paging.search.page.max.size`` (predeterminado: 100).
   Si se especifica un valor superior al máximo, se recortará automáticamente al valor máximo.
   El valor predeterminado se toma de ``paging.search.page.size`` (predeterminado: 10).
   Si se especifica un valor de 0 o inferior en ``num``, se devuelve un error (``INVALID_REQUEST``).

Especificación de Consulta de Búsqueda
---------------------------------------

Puede especificar consultas de búsqueda de la misma manera que en las búsquedas normales.

**Ejemplo: Búsqueda por palabra clave**

::

    curl "http://localhost:8080/api/v2/documents/all?q=motor_búsqueda"

**Ejemplo: Búsqueda con campo especificado**

::

    curl "http://localhost:8080/api/v2/documents/all?q=title:Fess"

**Ejemplo: Obtención completa (sin condiciones de búsqueda)**

::

    curl "http://localhost:8080/api/v2/documents/all?q=*:*"

Especificación del Número de Resultados a Obtener
--------------------------------------------------

Puede cambiar el número de resultados a obtener en cada scroll.

::

    curl "http://localhost:8080/api/v2/documents/all?q=Fess&num=100"

.. note::
   Si el parámetro ``num`` es demasiado grande, aumentará el uso de memoria.
   El valor máximo predeterminado es 100. Si necesita un valor mayor,
   modifique la configuración ``paging.search.page.max.size``.

Filtrado por Etiqueta
----------------------

Puede obtener solo los documentos que pertenecen a una etiqueta específica.

::

    curl "http://localhost:8080/api/v2/documents/all?q=*:*&fields.label=public"

Acerca del Control de Acceso
------------------------------

.. note::
   En la búsqueda scroll, al igual que en las búsquedas normales, se aplica el control de acceso basado en roles (RBAC).
   Solo se devuelven los documentos a los que se puede acceder según la información de roles de la solicitud,
   por lo que los documentos sin permiso de visualización no se incluyen en los resultados.

.. warning::
   El endpoint de la búsqueda scroll no requiere autenticación de forma predeterminada (cualquiera puede acceder a él).
   Sin embargo, los documentos devueltos son filtrados por el control de acceso basado en roles descrito anteriormente.
   Si desea restringir el acceso al propio endpoint, configure restricciones de dirección IP o
   autenticación mediante un proxy inverso u otro mecanismo.

Formato de Respuesta
====================

Formato NDJSON
--------------

La respuesta de la búsqueda scroll se devuelve en formato NDJSON (Newline Delimited JSON).
El Content-Type es ``application/x-ndjson; charset=UTF-8``.
Cada línea representa un documento envuelto en el formato ``{"data": {...}}``.

**Ejemplo:**

::

    {"data":{"url":"http://example.com/page1","title":"Page 1","digest":"..."}}
    {"data":{"url":"http://example.com/page2","title":"Page 2","digest":"..."}}
    {"data":{"url":"http://example.com/page3","title":"Page 3","digest":"..."}}

.. note::
   Cada documento se almacena bajo la clave ``data``. En el lado del cliente, tras parsear cada línea,
   acceda al valor de la clave ``data``.

Comportamiento ante Errores
-----------------------------

Si se produce un error en el servidor después de que ha comenzado el envío del stream, se emite
en la última línea de la respuesta la siguiente línea terminadora de error:

::

    {"error":{"code":"internal_error","message":"stream error"}}

.. note::
   En el lado del cliente, puede determinar si el stream se completó correctamente o si se produjo
   un error intermedio en el servidor verificando si la última línea contiene la clave ``error``.
   Tenga en cuenta que si la escritura de la propia línea terminadora de error falla, no se emite
   dicha línea y el stream finaliza de forma incompleta, por lo que trate también las desconexiones
   inesperadas como errores.

Campos de Respuesta
--------------------

Campos incluidos por defecto:

- ``score``: Puntuación de búsqueda
- ``_id``: ID del documento (ID de documento de OpenSearch)
- ``doc_id``: ID del documento (interno de |Fess|)
- ``boost``: Valor de boost
- ``content_length``: Longitud del contenido
- ``host``: Nombre del host
- ``site``: Sitio
- ``last_modified``: Fecha y hora de la última modificación
- ``timestamp``: Marca de tiempo
- ``mimetype``: Tipo MIME
- ``filetype``: Tipo de archivo
- ``filename``: Nombre de archivo
- ``created``: Fecha y hora de creación
- ``title``: Título
- ``digest``: Extracto del contenido
- ``url``: URL del documento
- ``thumbnail``: Miniatura
- ``click_count``: Número de clics
- ``favorite_count``: Número de favoritos
- ``has_cache``: Disponibilidad de caché
- ``content_title``: Título para visualización
- ``content_description``: Extracto del contenido para visualización
- ``url_link``: URL de enlace para visualización
- ``site_path``: Ruta del sitio

.. note::
   Los campos efectivamente emitidos se limitan a los campos permitidos como respuesta de la API.
   Los campos sin valor no se emiten.

.. note::
   ``content`` (texto completo) no está incluido por defecto.
   Se emite si se agrega tanto a ``query.additional.scroll.response.fields`` como a
   ``query.additional.api.response.fields`` (consulte "Configuración de Campos de Respuesta").

Ejemplos de Procesamiento de Datos
====================================

Ejemplo de Procesamiento en Python
-------------------------------------

.. code-block:: python

    import requests
    import json

    # Ejecutar búsqueda scroll
    url = "http://localhost:8080/api/v2/documents/all"
    params = {
        "q": "Fess",
        "num": 100
    }

    response = requests.get(url, params=params, stream=True)

    # Procesar respuesta NDJSON línea por línea
    for line in response.iter_lines():
        if line:
            record = json.loads(line)
            if "error" in record:
                # Se produjo un error durante el stream
                print("stream error:", record["error"])
                break
            doc = record["data"]
            print(f"Title: {doc.get('title')}")
            print(f"URL: {doc.get('url')}")
            print("---")

Guardar en Archivo
------------------

Ejemplo de cómo guardar los resultados de búsqueda en un archivo:

.. code-block:: bash

    curl "http://localhost:8080/api/v2/documents/all?q=*:*" > all_documents.ndjson

Conversión a CSV
----------------

Ejemplo de conversión a CSV utilizando el comando jq:

.. code-block:: bash

    curl "http://localhost:8080/api/v2/documents/all?q=Fess" | \
        jq -r '.data | [.url, .title, .score] | @csv' > results.csv

Análisis de Datos
-----------------

Ejemplo de análisis de datos obtenidos:

.. code-block:: python

    import json
    import pandas as pd

    # Leer archivo NDJSON (extrayendo la clave data de cada línea)
    documents = []
    with open('all_documents.ndjson', 'r') as f:
        for line in f:
            record = json.loads(line)
            if "data" in record:
                documents.append(record["data"])

    # Convertir a DataFrame
    df = pd.DataFrame(documents)

    # Estadísticas básicas
    print(f"Total documents: {len(df)}")
    print(f"Average score: {df['score'].mean()}")

    # Análisis de dominios de URL
    df['domain'] = df['url'].apply(lambda x: x.split('/')[2])
    print(df['domain'].value_counts())

Rendimiento y Mejores Prácticas
=================================

Uso Eficiente
-------------

1. **Configuración Apropiada del Parámetro num**

   - Si es demasiado pequeño, aumenta la sobrecarga de comunicación
   - Si es demasiado grande, aumenta el uso de memoria
   - Máximo predeterminado: 100

2. **Optimización de Condiciones de Búsqueda**

   - Especifique condiciones de búsqueda para obtener solo los documentos necesarios
   - Ejecute la obtención completa solo cuando sea realmente necesario

3. **Uso en Horarios de Baja Demanda**

   - Ejecute la obtención de grandes volúmenes de datos durante períodos de baja carga del sistema

4. **Uso en Procesos por Lotes**

   - Ejecute sincronizaciones de datos periódicas como trabajos por lotes

Optimización del Uso de Memoria
---------------------------------

Al procesar grandes volúmenes de datos, utilice procesamiento en streaming para reducir el uso de memoria.

.. code-block:: python

    import requests
    import json

    url = "http://localhost:8080/api/v2/documents/all"
    params = {"q": "*:*", "num": 100}

    # Procesar en streaming
    with requests.get(url, params=params, stream=True) as response:
        for line in response.iter_lines(decode_unicode=True):
            if line:
                record = json.loads(line)
                if "error" in record:
                    break
                # Procesar documento
                process_document(record["data"])

Consideraciones de Seguridad
==============================

Restricciones de Acceso
------------------------

Dado que la búsqueda scroll devuelve grandes volúmenes de datos, configure restricciones de acceso apropiadas.
El endpoint en sí no requiere autenticación de forma predeterminada, por lo que considere las siguientes
medidas según sea necesario.

1. **Restricción por Dirección IP**

   Permitir acceso solo desde direcciones IP específicas

2. **Autenticación de API**

   Utilizar tokens de API o autenticación básica mediante un proxy inverso u otro mecanismo

3. **Control de Acceso Basado en Roles**

   Los documentos devueltos son filtrados por el control de acceso basado en roles de |Fess|

Limitación de Tasa
-------------------

Se recomienda configurar limitación de tasa en el proxy inverso para evitar accesos excesivos.

Solución de Problemas
======================

La Búsqueda Scroll No Está Disponible
---------------------------------------

1. Verifique que ``api.search.scroll`` esté configurado como ``true``.
2. Verifique que haya reiniciado |Fess|.
3. Revise los registros de errores.

Se Produce un Error de Tiempo de Espera
-----------------------------------------

1. Reduzca el parámetro ``num`` para distribuir el procesamiento.
2. Refine las condiciones de búsqueda para reducir la cantidad de datos obtenidos.

Error de Memoria Insuficiente
------------------------------

1. Reduzca el parámetro ``num``.
2. Aumente el tamaño de memoria heap de |Fess|.
3. Verifique el tamaño de memoria heap de OpenSearch.

La Respuesta Está Vacía
------------------------

1. Verifique que la consulta de búsqueda sea correcta.
2. Verifique que las etiquetas o condiciones de filtro especificadas sean correctas.
3. Los documentos sin permiso de visualización no se incluyen en los resultados debido al control de acceso basado en roles. Verifique la configuración de roles de la solicitud.

Información de Referencia
==========================

- :doc:`search-basic` - Detalles de la función de búsqueda
- :doc:`search-advanced` - Configuración relacionada con la búsqueda
- `OpenSearch Scroll API <https://opensearch.org/docs/latest/api-reference/scroll/>`_
