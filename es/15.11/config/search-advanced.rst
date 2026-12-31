====================================
Configuración de Búsqueda Avanzada
====================================

Las configuraciones descritas a continuación se especifican en fess_config.properties.
Es necesario reiniciar |Fess| después de realizar los cambios.

Búsqueda Difusa
===============

La búsqueda difusa se aplica a términos de 4 caracteres o más, encontrando coincidencias con una diferencia de 1 carácter.
Para desactivar esta configuración, especifique ``-1``.
::

    query.boost.fuzzy.min.length=-1

El valor predeterminado es ``4``. Para la configuración detallada de la búsqueda difusa, consulte la sección "Configuración de Relevancia (Boost)" que se describe más adelante.

Tiempo de Espera en Búsqueda
=============================

Puede especificar el valor de tiempo de espera para las búsquedas en milisegundos.
El valor predeterminado es 10 segundos (10000 milisegundos).
::

    query.timeout=10000

Longitud Máxima de Consulta
============================

Puede especificar la longitud máxima de caracteres para las consultas de búsqueda.
Las consultas que superen esta longitud no serán aceptadas.
El valor predeterminado es 1000 caracteres.
::

    query.max.length=1000

Registro de Tiempos de Espera en Búsqueda
==========================================

Indica si se registran las búsquedas cuyos resultados están incompletos porque se agotó el tiempo de espera de la consulta o falló un shard.
Si está activada, se escribe una línea de registro de nivel WARN en los siguientes casos:

- ``[SEARCH TIMEOUT]``: se agotó el tiempo de espera de la consulta (``query.timeout``) y el motor de búsqueda dejó de recopilar resultados.
- ``[SEARCH SHARD FAILURE]``: fallaron uno o más shards.

Si ocurren ambos casos, se escriben ambas líneas.
Cada línea contiene ``exec_time`` (milisegundos), la solicitud y la respuesta completa.
En caso de fallo de un shard, el motivo se encuentra en ``_shards.failures`` de esa respuesta; el propio motor de búsqueda solo lo registra en el nivel DEBUG.
El valor predeterminado es ``true`` (activado).
::

    query.timeout.logging=true

Visualización del Número de Resultados
=======================================

Especifica el límite superior del número de resultados que se contabilizan con exactitud.
Con el valor predeterminado, cuando hay más de 10.000 resultados, se muestra de la siguiente manera:

``Resultados de búsqueda para xxxxx 1 - 10 de más de 10.000 (4,94 segundos)``

Especifique un valor mayor cuando sea necesario mostrar el número exacto de resultados que supere los 10.000.
::

    query.track.total.hits=10000

.. note::
   Configurar un valor demasiado grande puede afectar el rendimiento de las búsquedas. Establezca un valor apropiado según el uso previsto.

Desplazamiento Máximo de Resultados de Búsqueda
=================================================

Especifica el límite superior del desplazamiento (posición de inicio de búsqueda) que se puede obtener en los resultados de búsqueda.
Si se especifica un desplazamiento que supere este valor, la búsqueda devolverá un error.
Funciona como valor límite al navegar hasta páginas profundas en la paginación.
El valor predeterminado es 100000.
::

    query.max.search.result.offset=100000

Umbral de Repetición de Búsqueda con OR
=========================================

Cuando el número de resultados de una búsqueda normal es menor o igual al valor aquí especificado, se realiza una nueva búsqueda cambiando el operador a OR.
Esto permite complementar los resultados cuando la búsqueda AND devuelve muy pocos resultados.
El valor predeterminado es ``-1``, lo que significa que esta función está desactivada.
::

    query.orsearch.min.hit.count=-1

Nombre del Campo para Búsqueda Geoespacial
============================================

Especifica el nombre del campo para búsquedas geoespaciales.
Para especificar varios campos, utilice comas como separador.
El valor predeterminado es ``location``.
::

    query.geo.fields=location

Para obtener información sobre cómo usar la búsqueda geoespacial, consulte :doc:`search-geosearch`.

Especificación de Idioma en Parámetros de Solicitud
====================================================

Especifica el nombre del parámetro para especificar el idioma en los parámetros de solicitud.
Por ejemplo, si pasa ``browser_lang=en`` como parámetro de solicitud en la URL, el idioma de visualización de la interfaz cambiará a inglés.
::

    query.browser.lang.parameter.name=browser_lang

Idioma Predeterminado para la Búsqueda
=======================================

Especifica el idioma predeterminado para las búsquedas, separado por comas.
Si se establece un valor, tiene prioridad sobre el idioma indicado en los parámetros de solicitud o en el navegador.
El valor predeterminado está vacío (sin especificar), en cuyo caso se utiliza el idioma del parámetro de solicitud o del navegador.
El idioma del navegador se utiliza cuando «Usar la configuración regional del navegador» está activada en la configuración general, que es el valor predeterminado.
::

    query.default.languages=

Mapeo de Códigos de Idioma
============================

Especifica el mapeo de normalización de los códigos de idioma utilizados durante las búsquedas.
Convierte los códigos de idioma recibidos del navegador o de la solicitud a los códigos de idioma utilizados internamente por |Fess|.
Normalmente no es necesario modificar esta configuración. El valor predeterminado incluye mapeos para los principales idiomas.
::

    query.language.mapping=\
    ar=ar\n\
    bg=bg\n\
    ...

Especificación de Búsqueda por Prefijo
=======================================

Cuando se añade ``*`` al final de un término de búsqueda (por ejemplo: ``búsqueda*``), ese término se busca como una consulta de prefijo.
El valor predeterminado es ``true`` (activado). Si se especifica ``false``, los términos con ``*`` al final también se buscan tal como están.
::

    query.replace.term.with.prefix.query=true

Caracteres de Resaltado
========================

Las oraciones se dividen utilizando las cadenas de caracteres especificadas aquí para lograr una visualización de resaltado natural.
Las cadenas especificadas se convierten en caracteres Unicode utilizando u como delimitador inicial.
::

    query.highlight.terminal.chars=u0021u002Cu002Eu003Fu0589u061Fu06D4u0700u0701u0702u0964u104Au104Bu1362u1367u1368u166Eu1803u1809u203Cu203Du2047u2048u2049u3002uFE52uFE57uFF01uFF0EuFF1FuFF61

El valor predeterminado se establece de la siguiente manera (en formato decodificado):

``! , . ? ։ ؟ ۔ ܀ ܁ ܂ । ၊ ။ ። ፧ ፨ ᙮ ᠃ ᠉ ‼ ‽ ⁇ ⁈ ⁉ 。 ﹒ ﹗ ！ ． ？ ｡``

Fragmentos de Resaltado
========================

Especifica el número de caracteres y el número de fragmentos de resaltado obtenidos de OpenSearch.
::

    query.highlight.fragment.size=60
    query.highlight.number.of.fragments=2

Método de Generación de Resaltado
==================================

Especifica el método de generación de resaltado de OpenSearch.
::

    query.highlight.type=fvh

Etiquetas de Resaltado
======================

Especifica las etiquetas de inicio y fin para el resaltado.
::

    query.highlight.tag.pre=<strong>
    query.highlight.tag.post=</strong>

Valores Pasados al Resaltador de OpenSearch
============================================

Especifica los valores que se pasan al resaltador de OpenSearch.
::

    query.highlight.boundary.chars=u0009u000Au0013u0020
    query.highlight.boundary.max.scan=20
    query.highlight.boundary.scanner=chars
    query.highlight.encoder=default

Configuración Avanzada de Resaltado
=====================================

Configuración para controlar el comportamiento detallado del resaltado.
::

    query.highlight.force.source=false
    query.highlight.fragmenter=span
    query.highlight.fragment.offset=-1
    query.highlight.no.match.size=0
    query.highlight.order=score
    query.highlight.phrase.limit=256
    query.highlight.content.description.fields=hl_content,digest
    query.highlight.boundary.position.detect=true
    query.highlight.text.fragment.type=query
    query.highlight.text.fragment.size=3
    query.highlight.text.fragment.prefix.length=5
    query.highlight.text.fragment.suffix.length=5

Nombres de Campo Adicionales en Respuesta
==========================================

Especifica los nombres de campo adicionales en la respuesta para búsquedas normales o búsquedas API.
Corresponden respectivamente a los resultados de búsqueda normal, búsqueda API (JSON/GSA), búsqueda scroll y visualización de caché.
::

    query.additional.response.fields=
    query.additional.api.response.fields=
    query.additional.scroll.response.fields=
    query.additional.cache.response.fields=

.. note::

   ``query.additional.api.response.fields`` solo añade campos a la lista de campos que se pueden
   incluir en la respuesta de la API de búsqueda (``/api/v2/search``). Por sí solo, no hace que un
   campo aparezca en la respuesta. La API de búsqueda obtiene del motor de búsqueda los mismos campos
   que una búsqueda normal, incluidos los de ``query.additional.response.fields``, y devuelve solo los
   campos obtenidos que están en esa lista. Para incluir un campo propio en la respuesta de la API de
   búsqueda, especifique el mismo nombre de campo en ambos ajustes.

   ::

       query.additional.response.fields=category
       query.additional.api.response.fields=category

Para obtener más detalles sobre los campos de respuesta de la búsqueda scroll, consulte :doc:`search-scroll`.

Adición de Nombres de Campo
============================

Especifique al agregar nombres de campo de búsqueda, nombres de campo de facetas, nombres de campo de ordenación, entre otros.
::

    query.additional.default.fields=
    query.additional.search.fields=
    query.additional.facet.fields=
    query.additional.sort.fields=
    query.additional.highlighted.fields=
    query.additional.analyzed.fields=
    query.additional.not.analyzed.fields=

El significado de cada configuración es el siguiente:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Configuración
     - Descripción
   * - ``query.additional.default.fields``
     - Agrega campos al conjunto de campos predeterminados en los que se busca cuando la consulta no especifica campo.
   * - ``query.additional.search.fields``
     - Agrega campos a los que se pueden buscar especificando el nombre del campo.
   * - ``query.additional.facet.fields``
     - Agrega campos que se pueden utilizar como facetas.
   * - ``query.additional.sort.fields``
     - Agrega campos que se pueden utilizar como criterio de ordenación.
   * - ``query.additional.highlighted.fields``
     - Agrega campos que serán objeto de resaltado.
   * - ``query.additional.analyzed.fields``
     - Agrega campos que serán tratados como objeto de análisis por el Analyzer.
   * - ``query.additional.not.analyzed.fields``
     - Agrega campos que no serán analizados por el Analyzer.

.. _search-custom-field-facet-sort-range:

Uso de un Campo Personalizado para Facetas, Ordenación y Búsqueda por Rango
---------------------------------------------------------------------------

Un campo que añade un script de almacén de datos o una configuración de rastreo, como ``category`` o
``price``, no tiene definición en el mapeo del índice. OpenSearch crea una a partir del primer valor
que indexa para ese campo:

- Una cadena se convierte en un campo ``text``, con un subcampo ``keyword`` llamado
  ``<field>.keyword`` (las cadenas de más de 256 caracteres no se almacenan en el subcampo).
- Un número se convierte en un campo numérico: ``long`` para un número entero, ``float`` para un
  número con decimales. El motor JavaScript entrega todos los números como valores de coma flotante,
  por lo que un valor convertido con ``parseInt`` también se convierte en ``float``.

Cada uso necesita el adecuado:

.. list-table::
   :header-rows: 1
   :widths: 15 45 40

   * - Uso
     - Campo que se debe usar
     - Configuración
   * - Faceta
     - ``<field>.keyword``. Una faceta sobre el propio campo ``text`` falla con ``400``.
     - ``query.additional.facet.fields``
   * - Ordenación
     - Un campo numérico (o de fecha). El valor de ordenación es ``<field>.asc`` o ``<field>.desc``,
       por lo que no se puede ordenar por un nombre de campo que contenga un punto, como
       ``<field>.keyword``, y una ordenación sobre un campo ``text`` falla con ``400``.
     - ``query.additional.sort.fields``
   * - Búsqueda por rango
     - Un campo numérico (o de fecha). En un campo de cadena, los límites se comparan como texto:
       ``price:[1000 TO 5000]`` también coincide con ``120000``, sin ningún error.
     - ``query.additional.search.fields``. Un campo que no figura en la lista no se busca como
       rango en absoluto.

Un valor leído de CSV, JSON o una base de datos es una cadena salvo que el script lo convierta, así
que convierta los valores por los que desee ordenar o buscar por rango. Con el motor JavaScript, el
predeterminado para las configuraciones de almacén de datos creadas en 15.9
(``script_type=javascript``)::

    url="https://example.com/product/" + id
    title=name
    content=description
    category=category
    price=parseInt(price, 10)

Defina un campo numérico en el mapeo del índice antes de indexar el primer documento que lo contiene.
El tipo ``float`` que se crea en caso contrario conserva solo unas siete cifras significativas, y un
número entero mayor que 16.777.216 puede redondearse a un valor cercano: un documento cuyo ``price`` es
``20000001`` coincide con ``price:[20000000 TO 20000000]``, y la ordenación no puede distinguirlos.
Use ``long`` para números enteros y ``double`` para decimales.

1. Añada el campo al índice de documentos actual a través del alias ``fess.update``.

   ::

       $ curl -X PUT http://localhost:9200/fess.update/_mapping -H 'Content-Type: application/json' \
           -d '{"properties":{"price":{"type":"long"}}}'

2. Añada la misma definición en ``properties`` de ``app/WEB-INF/classes/fess_indices/fess/doc.json``
   de la instalación, para que también la tenga un índice de documentos que |Fess| cree más adelante
   (en el primer arranque con un clúster vacío, o mediante una reindexación en la página
   :doc:`../admin/maintenance-guide`). Una actualización reemplaza ``doc.json`` por el archivo de la
   nueva versión, así que vuelva a añadir la definición después de actualizar.

   ::

       "properties": {
         "price": {
           "type": "long"
         },
         "anchor": {
           "type": "keyword"
         },
         ...

A continuación, enumere los campos en ``fess_config.properties`` y reinicie |Fess|::

    query.additional.search.fields=price
    query.additional.facet.fields=category.keyword
    query.additional.sort.fields=price

Después, los campos se pueden utilizar a través de la API de búsqueda::

    $ curl -G http://localhost:8080/api/v2/search --data-urlencode 'q=price:[1000 TO 5000]' \
        --data-urlencode 'facet.field=category.keyword' --data-urlencode 'sort=price.desc'

.. note::

   El tipo de un campo queda fijado cuando se indexa el primer documento que lo contiene, y la API
   de mapeo no puede cambiarlo después. Para cambiar el tipo de un campo ya indexado, como cadena
   o como ``float``, añada la definición a ``doc.json`` como en el paso 2 anterior y ejecute una
   reindexación en la página :doc:`../admin/maintenance-guide` con «Actualizar alias» habilitado.
   Los documentos se copian a un índice nuevo creado a partir de ``doc.json``.

.. note::

   La pantalla de búsqueda incluida con |Fess| (el tema ``standard``) solo muestra la
   faceta ``label`` (y las consultas de faceta de ``query.facet.queries``), y su menú de ordenación
   solo ofrece los campos estándar. Las facetas sobre otros campos están disponibles a través de la
   API o en un tema propio. Una búsqueda por rango, y una ordenación escrita en el cuadro de búsqueda
   como ``sort:price.desc``, también funcionan en la pantalla de búsqueda.

Agrupación de Documentos Similares (collapse)
==============================================

Configuración de la función collapse que agrupa (contrae) los documentos de un grupo en un solo resultado.
Lo que se contrae se elige en «Contraer resultados duplicados» de [Sistema > General] en la pantalla de administración (consulte :doc:`../admin/general-guide`):
``minhash`` contrae documentos similares (casi duplicados) mediante el campo ``content_minhash_bits`` y ``host`` contrae los documentos de un mismo host.
``query.collapse.inner.hits.name`` es el prefijo de las claves de respuesta de un resultado contraído (valor predeterminado ``collapsed_docs``): un resultado que representa más de un documento incluye ``collapsed_docs_count`` y ``collapsed_docs_group``,
``query.collapse.inner.hits.size`` es el número de documentos a obtener por grupo (``0`` significa no obtener ninguno),
``query.collapse.inner.hits.sorts`` es el criterio de ordenación al obtener esos documentos,
``query.collapse.max.concurrent.group.results`` es el número máximo de solicitudes simultáneas al obtener grupos.
::

    query.collapse.max.concurrent.group.results=4
    query.collapse.inner.hits.name=collapsed_docs
    query.collapse.inner.hits.size=0
    query.collapse.inner.hits.sorts=

Preferencia de Búsqueda
=========================

Especifica la preferencia (valor que determina los shards de búsqueda) que se pasa a OpenSearch en las búsquedas API en formato JSON.
Al especificar ``_query``, el valor hash de la consulta de búsqueda se utiliza como preferencia, de modo que la misma consulta se enruta al mismo shard.
El valor predeterminado es ``_query``.
::

    query.json.default.preference=_query

Configuración de Relevancia (Boost)
=====================================

Especifica los valores de boost utilizados para el cálculo de relevancia (puntuación) durante las búsquedas.
Las configuraciones con ``.lang`` son valores de boost para campos específicos de idioma (por ejemplo: ``content_ja``).
::

    query.boost.title=0.5
    query.boost.title.lang=1.0
    query.boost.content=0.05
    query.boost.content.lang=0.1
    query.boost.important_content=-1.0
    query.boost.important_content.lang=-1.0

Los valores de boost y el comportamiento de la búsqueda difusa se especifican a continuación.
``query.boost.fuzzy.min.length`` es el número mínimo de caracteres para aplicar la búsqueda difusa (``-1`` para desactivar).
::

    query.boost.fuzzy.min.length=4
    query.boost.fuzzy.title=0.01
    query.boost.fuzzy.title.fuzziness=AUTO
    query.boost.fuzzy.title.expansions=10
    query.boost.fuzzy.title.prefix_length=0
    query.boost.fuzzy.title.transpositions=true
    query.boost.fuzzy.content=0.005
    query.boost.fuzzy.content.fuzziness=AUTO
    query.boost.fuzzy.content.expansions=10
    query.boost.fuzzy.content.prefix_length=0
    query.boost.fuzzy.content.transpositions=true

Configuración del Tipo de Consulta
====================================

Especifica el tipo de consulta a utilizar durante las búsquedas y su comportamiento detallado.
``query.default.query_type`` es el tipo de consulta estándar a utilizar,
``query.dismax.tie_breaker`` es el valor tie breaker de la consulta dismax,
``query.bool.minimum_should_match`` es el valor minimum_should_match de la consulta bool (sin especificar si está vacío).
::

    query.default.query_type=bool
    query.dismax.tie_breaker=0.1
    query.bool.minimum_should_match=

Configuración Detallada de Búsqueda por Prefijo y Difusa
==========================================================

Especifica el comportamiento detallado de las consultas de prefijo y de las consultas difusas.
::

    query.prefix.expansions=50
    query.prefix.slop=0
    query.fuzzy.prefix_length=0
    query.fuzzy.expansions=50
    query.fuzzy.transpositions=true

Configuración de Facetas
=========================

Especifica el comportamiento predeterminado de la búsqueda por facetas.
``query.facet.fields`` es el campo sobre el que se aplica la faceta,
``query.facet.fields.size`` es el límite superior del número de facetas a obtener,
``query.facet.fields.min_doc_count`` es el número mínimo de documentos para mostrar en la faceta,
``query.facet.fields.sort`` es el orden de clasificación de la faceta,
``query.facet.fields.missing`` es el valor que se asigna a los documentos que no tienen valor.
::

    query.facet.fields=label
    query.facet.fields.size=100
    query.facet.fields.min_doc_count=1
    query.facet.fields.sort=count.desc
    query.facet.fields.missing=

La pantalla de búsqueda incluida con |Fess| solo solicita la faceta ``label``, independientemente de
lo que indique ``query.facet.fields``; consulte :ref:`search-custom-field-facet-sort-range`.

.. _search-result-link-schemes:

Esquemas de URL a los que puede enlazar un resultado de búsqueda
================================================================

El título de un resultado de búsqueda enlaza con la URL del documento. ``search.result.link.schemes`` enumera los esquemas de URL (la parte anterior a ``:``, como ``http``) a los que puede enlazar un resultado.
El valor predeterminado es la lista siguiente, que coincide con los esquemas que la pantalla de búsqueda incluida (el tema ``bootstrap``) permitía en una lista fija hasta 15.9.
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

- Indique los esquemas separados por comas y sin ``:`` (si lo escribe, se elimina). Se eliminan los espacios alrededor de cada entrada y se ignoran las mayúsculas y minúsculas (``HTTP`` equivale a ``http``). Un esquema escrito dos veces cuenta una sola vez.
- Un valor en blanco no permite ningún esquema. Ningún resultado de búsqueda se convierte en enlace y ``/go/`` responde ``404`` para un documento cuya URL tiene un esquema.
- ``/go/`` siempre permite una URL sin esquema (una URL relativa).
- El ajuste no está en «Sistema» > «General» de la pantalla de administración. Es una clave de ``fess_config.properties``.

La lista se usa en estos lugares.

- La pantalla de búsqueda incluida (el tema ``standard``) recibe la lista como ``result_link_schemes`` de ``/api/v2/ui/config`` (consulte :doc:`../api/api-uiconfig`). Un resultado de búsqueda cuya URL tiene un esquema no permitido no se convierte en enlace.
- ``/go/`` comprueba el esquema de la URL después de aplicar los mapeos de ruta de «Visualización». Para un esquema no permitido responde ``404`` y escribe en ``fess.log`` la advertencia ``The scheme of the redirect URL is not allowed by search.result.link.schemes``.
- Los enlaces de título de «Búsqueda» («Lista de búsqueda») en la pantalla de administración usan la misma lista.
- El tema ``docsearch`` de fess-themes también sigue ``result_link_schemes``. Otros temas mantienen su propia lista fija de esquemas. Con un tema así, cambiar este ajuste no cambia si un resultado se convierte en enlace, así que compruébelo con el tema que utilice.

Si un mapeo de ruta de «Visualización» (:doc:`../admin/pathmap-guide`) reescribe las URL con un esquema propio (por ejemplo, ``hammerspoon://...``), añada ese esquema.
::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs,hammerspoon

.. warning::

   No incluya ``javascript``, ``data`` ni ``vbscript``. ``/go/`` responde ``404`` para un documento cuya URL empieza por alguno de ellos, de modo que un clic no lo ejecuta. Sin embargo, «Búsqueda» en la pantalla de administración usa tal cual como destino del enlace la URL de un documento con un esquema permitido, así que si incluye alguno de ellos, un documento cuya URL tenga ese esquema aparece allí como un enlace.

Configuración para Obtener Resultados en Formato XML Compatible con GSA
========================================================================

Se utiliza al obtener resultados de búsqueda en formato XML compatible con GSA.

Especifica los nombres de campo adicionales en la respuesta al usar el formato XML compatible con GSA.
    ::

        query.gsa.response.fields=UE,U,T,RK,S,LANG

Especifica el idioma predeterminado al usar el formato XML compatible con GSA.
    ::

        query.gsa.default.lang=en

Especifica la ordenación predeterminada al usar el formato XML compatible con GSA.
    ::

        query.gsa.default.sort=

Especifica el prefijo de metadatos al usar el formato XML compatible con GSA.
    ::

        query.gsa.meta.prefix=MT_

Especifica el campo charset al usar el formato XML compatible con GSA.
    ::

        query.gsa.index.field.charset=charset

Especifica el campo content_type al usar el formato XML compatible con GSA.
    ::

        query.gsa.index.field.content_type.=content_type

Especifica la preferencia predeterminada al usar el formato XML compatible con GSA.
    ::

        query.gsa.default.preference=_query
