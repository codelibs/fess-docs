===========================================
API de configuración de interfaz de usuario
===========================================

Descripción general
===================

La API de configuración de interfaz de usuario devuelve la configuración inicial que necesita una aplicación de página única (SPA): tema, indicadores de características, límite de paginación y, cuando se requiere CSRF, un nuevo token CSRF.
Este endpoint se llama de forma anónima antes del inicio de sesión.

Para el sobre de respuesta común y el modelo de errores, consulte :doc:`api-overview`.

Obtención de la configuración de interfaz de usuario
=====================================================

Solicitud
---------

==================  ====================================================
Método HTTP         GET
Endpoint            ``/api/v2/ui/config``
==================  ====================================================

Devuelve la configuración inicial que necesita la SPA.

Respuesta
---------

En caso de éxito (HTTP 200, UiConfigResponse), se devuelve una respuesta con el formato de sobre común como la siguiente (extracto):

.. code-block:: json

    {
      "response": {
        "status": 0,
        "site_name": "Fess",
        "login_required": false,
        "locales": ["en", "ja"],
        "ui_locale": "ja",
        "default_label_values": [],
        "default_sort": "",
        "theme": {
          "name": "default",
          "display_name": "Default Theme",
          "version": "1.0.0",
          "supported_locales": ["en", "ja"]
        },
        "theme_settings": {},
        "features": {
          "user_favorite": false,
          "search_history": true,
          "search_export": false,
          "similar_documents": false,
          "collapse_type": "none",
          "user_tag": false,
          "popular_word": true,
          "suggest_search_log": true,
          "suggest_documents": true,
          "login_required": false,
          "eoled": false,
          "development_mode": false,
          "search_log_enabled": true,
          "thumbnail_enabled": true,
          "display_label_type": false,
          "clipboard_copy_icon": true,
          "eol_link": "",
          "installation_link": "https://fess.codelibs.org/15.11/install/",
          "login_link": true,
          "sso_enabled": false,
          "osdd_link": true,
          "rag_chat_enabled": false,
          "ai_summary_enabled": false,
          "ai_summary_rate_limit_notice": true,
          "passkey_enabled": false
        },
        "result_link_schemes": ["http", "https", "ftp", "ftps", "file", "smb", "smb1", "storage", "s3", "gcs"],
        "page_size_default": 20,
        "page_size_max": 100,
        "sort_options": [
          {"value": "", "label_key": "labels.search_result_sort_score_desc"}
        ],
        "num_options": [10, 20, 30, 40, 50, 100],
        "lang_options": [
          {"value": "all", "label_key": "labels.searchoptions_all_langs"},
          {"value": "ja", "label_key": "labels.lang_ja"}
        ],
        "label_options": [],
        "notifications": {
          "search_top": "",
          "advance_search": "",
          "login": ""
        },
        "facet_views": [],
        "facet_fields": ["label"],
        "filetype_options": [
          {"value": "html", "label_key": "labels.facet_filetype_html"}
        ],
        "csrf_required": true,
        "csrf_token": "0c1f2e3d4a5b6c7d8e9f"
      }
    }

Los elementos de ``response`` son los siguientes. Todos los campos son obligatorios.

.. tabularcolumns:: |p{4cm}|p{2.5cm}|p{8.5cm}|
.. list-table:: Información de respuesta
   :header-rows: 1
   :widths: 25 15 60

   * - Campo
     - Tipo
     - Descripción
   * - ``site_name``
     - string
     - Nombre del sitio. Cuando el tema activo incluye un manifiesto, es su nombre para mostrar (``display_name``); de lo contrario, ``Fess``.
   * - ``login_required``
     - boolean
     - Si se requiere inicio de sesión.
   * - ``locales``
     - string[]
     - Array de configuraciones regionales disponibles.
   * - ``ui_locale``
     - string
     - El idioma de visualización de la pantalla de búsqueda como etiqueta BCP 47 (por ejemplo, ``ja`` o ``pt-BR``). Se determina en este orden: el parámetro de solicitud ``browser_lang`` (una vez indicado, se recuerda en la sesión), la sesión y el encabezado ``Accept-Language``. Vacío cuando no se puede determinar. No es lo mismo que ``locales``, que enumera los idiomas de búsqueda. Sin parámetro de solicitud, sin sesión y sin encabezado ``Accept-Language``, es la configuración regional predeterminada del servidor.
   * - ``default_label_values``
     - string[]
     - Valores de etiqueta que la pantalla de búsqueda preselecciona. Para el usuario actual se toman de "Valor de etiqueta por defecto" en [Sistema > General] de la pantalla de administración, incluidos los valores definidos por rol o grupo. Un array vacío cuando ``label_options`` está vacío. ``/api/v2/search`` no los aplica.
   * - ``default_sort``
     - string
     - Valor de ordenación que la pantalla de búsqueda preselecciona. Para el usuario actual se toma de "Valor de ordenación por defecto" en [Sistema > General]. Vacío cuando no se aplica ninguno. ``/api/v2/search`` no lo aplica.
   * - ``theme``
     - object
     - Descriptor del tema activo. Consulte la tabla siguiente para más detalles.
   * - ``theme_settings``
     - object
     - Contenido de "Configuración del tema" en [Sistema > General] de la pantalla de administración, como objeto plano de valores de texto por clave; ``{}`` si no hay nada configurado. Consulte ``theme_settings`` más abajo.
   * - ``features``
     - object
     - Indicadores de características. Consulte la tabla siguiente para más detalles.
   * - ``result_link_schemes``
     - string[]
     - Los esquemas de URL (en minúsculas, sin los dos puntos) que pueden usar un enlace de resultado de búsqueda y una redirección de ``/go/``. Es el valor de ``search.result.link.schemes`` en ``fess_config.properties``, y una matriz vacía cuando el valor está en blanco (consulte :ref:`search-result-link-schemes`).
   * - ``page_size_default``
     - integer
     - Tamaño de página predeterminado.
   * - ``page_size_max``
     - integer
     - Tamaño máximo de página.
   * - ``sort_options``
     - object[]
     - Opciones de ordenación para la interfaz de búsqueda. Consulte la tabla siguiente para más detalles.
   * - ``num_options``
     - integer[]
     - Array de tamaños de página seleccionables. Se limita a valores que no superen ``page_size_max``.
   * - ``lang_options``
     - object[]
     - Opciones para el filtro de idioma. Consulte la tabla siguiente para más detalles.
   * - ``label_options``
     - object[]
     - Opciones para las etiquetas configuradas. Consulte la tabla siguiente para más detalles.
   * - ``notifications``
     - object
     - Fragmentos HTML de notificación que se muestran en la parte superior de vistas específicas. Consulte la tabla siguiente para más detalles.
   * - ``facet_views``
     - object[]
     - Grupos de vistas de consultas de faceta configurados. Consulte la tabla siguiente para más detalles.
   * - ``facet_fields``
     - string[]
     - Campos indicados en ``query.facet.fields`` por los que una búsqueda puede crear facetas. Los campos no integrados deben indicarse además en ``query.additional.facet.fields``. Como máximo ``api.param.max.array.size`` elementos (100 de forma predeterminada). Vacío si no hay ninguno.
   * - ``filetype_options``
     - object[]
     - Opciones de faceta de tipo de archivo para el formulario de búsqueda avanzada. Consulte la tabla siguiente para más detalles.
   * - ``csrf_required``
     - boolean
     - Si se requiere token CSRF.
   * - ``csrf_token``
     - string
     - Cadena vacía cuando ``csrf_required`` es ``false``; en caso contrario, el nuevo token asociado a la sesión actual.

theme
~~~~~

``theme`` siempre existe, pero es un objeto vacío cuando no hay un tema personalizado asociado a la solicitud.
Las claves derivadas del manifiesto (``display_name`` / ``version`` / ``supported_locales``) solo existen cuando el tema activo incluye un manifiesto.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: theme
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``name``
     - string
     - Nombre del tema.
   * - ``display_name``
     - string
     - Nombre para mostrar del tema.
   * - ``version``
     - string
     - Versión del tema.
   * - ``supported_locales``
     - string[]
     - Array de configuraciones regionales admitidas por el tema.

theme_settings
~~~~~~~~~~~~~~

Devuelve la configuración que un administrador introdujo en "Configuración del tema" de [Sistema > General] de la pantalla de administración (la propiedad del sistema ``theme.settings``), como objeto plano de valores de texto por clave. |Fess| no la interpreta: el tema activo define las claves y su significado. El objeto está vacío si no hay nada configurado.

.. code-block:: json

    "theme_settings": {
      "filesearch.roots": "smb://server/share/Documents/|file:/data/docs/"
    }

- Una clave coincide con ``[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`` y no es ``__proto__``, ``constructor`` ni ``prototype``.
- Un valor tiene como máximo 1000 caracteres y no contiene caracteres de control.
- Solo se devuelven las entradas válidas, como máximo 100, en el orden almacenado. Si una clave aparece más de una vez, se usa el valor de la última línea.
- Este endpoint se puede llamar sin iniciar sesión incluso cuando "Requiere inicio de sesión" está habilitado. En ese caso, un llamante anónimo recibe un objeto vacío.
- Los valores son visibles para todos los usuarios de la interfaz de búsqueda, por lo que no deben contener secretos. Un tema debe tratar los valores solo como datos: nunca insertarlos como HTML ni usarlos como destino de un enlace o de una redirección.

features
~~~~~~~~

Todos los campos son obligatorios.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: features
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``user_favorite``
     - boolean
     - Si la función de favoritos de usuario está habilitada.
   * - ``search_history``
     - boolean
     - Si el historial de búsqueda (``GET /api/v2/search-history``) está disponible (``true`` cuando ``search.history.enabled`` y el registro de búsqueda están habilitados).
   * - ``search_export``
     - boolean
     - Si la exportación de resultados de búsqueda (``GET /api/v2/documents/export``) está habilitada (``api.search.export``).
   * - ``similar_documents``
     - boolean
     - Si la API de documentos similares (``GET /api/v2/documents/{docId}/similar``) está activada (``api.search.similar``). Siempre es ``false`` cuando ``search_engine.type`` es ``vanilla``, ``aws`` o ``cloud``.
   * - ``collapse_type``
     - string
     - Criterio por el que se contraen los resultados de búsqueda (``result.collapsed``): ``none``, ``minhash`` (contenido similar) o ``host``.
   * - ``user_tag``
     - boolean
     - Si las etiquetas de usuario están habilitadas (``user.tag.enabled``): los endpoints de etiquetas (``/api/v2/tags``, ``/api/v2/documents/{docId}/tags``) responden y los resultados de búsqueda incluyen ``tags``.
   * - ``popular_word``
     - boolean
     - Si la función de palabras populares está habilitada.
   * - ``suggest_search_log``
     - boolean
     - Si las sugerencias basadas en el registro de búsqueda están habilitadas.
   * - ``suggest_documents``
     - boolean
     - Si las sugerencias basadas en documentos están habilitadas.
   * - ``login_required``
     - boolean
     - Si se requiere inicio de sesión.
   * - ``eoled``
     - boolean
     - Si esta compilación de |Fess| ha alcanzado el fin de vida útil (EOL).
   * - ``development_mode``
     - boolean
     - Siempre ``false``. Indicaba que se estaba utilizando el motor de búsqueda integrado (para desarrollo), una configuración eliminada en 15.9.
   * - ``search_log_enabled``
     - boolean
     - Si el registro de búsqueda está habilitado.
   * - ``thumbnail_enabled``
     - boolean
     - Si las miniaturas están habilitadas.
   * - ``display_label_type``
     - boolean
     - ``true`` cuando hay una o más etiquetas configuradas.
   * - ``clipboard_copy_icon``
     - boolean
     - Si se muestra el icono de copiar al portapapeles.
   * - ``eol_link``
     - string
     - URL resuelta de información de EOL. Cadena vacía si no está en EOL o no se puede resolver.
   * - ``installation_link``
     - string
     - URL resuelta de la guía de instalación. Cadena vacía si no se puede resolver.
   * - ``login_link``
     - boolean o string
     - Indica si se debe mostrar el enlace de inicio de sesión ("Mostrar enlace de inicio de sesión" en [Sistema > General] de la pantalla de administración). Si el enlace está habilitado y el inicio de sesión se hace mediante SSO (``sso_enabled`` más abajo es ``true``), en lugar de un booleano se devuelve la cadena ``"sso/"``, una URL relativa a la URL base de la página.
   * - ``sso_enabled``
     - boolean
     - ``true`` cuando ``sso.type`` está definido y el plugin ``fess-sso-*`` que lo atiende está instalado.
   * - ``osdd_link``
     - boolean
     - ``true`` cuando se sirve el documento de descripción de OpenSearch (``osdd``) (``osdd.link.enabled``; con ``auto`` no se sirve bajo SSO).
   * - ``rag_chat_enabled``
     - boolean
     - Si la función de chat RAG está disponible.
   * - ``ai_summary_enabled``
     - boolean
     - Si el resumen con IA (``POST /api/v2/search/summary``) está disponible: ``true`` cuando ``rag.summary.enabled`` es ``true`` y hay un LLM disponible. No depende de ``rag.chat.enabled`` (consulte :doc:`api-summary`).
   * - ``ai_summary_rate_limit_notice``
     - boolean
     - Si el tema indica que el resumen con IA no está disponible cuando se ha superado su límite de velocidad (por el LLM o por ``api.summary.rate.limit.per.user.per.minute``), en lugar de limitarse a ocultarlo. Lo establece ``rag.summary.rate.limit.notice.enabled`` (``true`` de forma predeterminada; consulte :doc:`api-summary`).
   * - ``passkey_enabled``
     - boolean
     - Si el inicio de sesión con passkey (WebAuthn) está disponible: ``true`` cuando ``passkey.enabled`` es ``true`` y ``passkey.rp.id`` y ``passkey.origins`` contienen valores utilizables. Mientras es ``false``, todos los endpoints bajo ``/api/v2/auth/passkey`` responden ``404`` (consulte :doc:`../config/security-passkey`).

sort_options
~~~~~~~~~~~~

Array de opciones de ordenación para la interfaz de búsqueda.
Cada elemento tiene ``value`` y ``label_key``.
Los elementos ``click_count.*`` solo existen cuando el registro de búsqueda está habilitado; los elementos ``favorite_count.*`` solo existen cuando los favoritos de usuario están habilitados.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elementos de sort_options
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``value``
     - string
     - Valor de ordenación.
   * - ``label_key``
     - string
     - Clave de etiqueta.

num_options
~~~~~~~~~~~

Array de enteros con los tamaños de página seleccionables. Se limita a valores que no superen ``page_size_max``.

lang_options
~~~~~~~~~~~~

Array de opciones para el filtro de idioma.
Cada elemento tiene ``value`` y ``label_key``.
El primer elemento es el centinela ``all``, seguido de un elemento por cada código de idioma admitido.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elementos de lang_options
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``value``
     - string
     - Valor de idioma.
   * - ``label_key``
     - string
     - Clave de etiqueta.

label_options
~~~~~~~~~~~~~

Array de opciones para las etiquetas configuradas. Devuelve un array vacío cuando no hay etiquetas definidas.
Cada elemento tiene ``value`` y ``name``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elementos de label_options
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``value``
     - string
     - Valor de etiqueta.
   * - ``name``
     - string
     - Nombre de etiqueta.

notifications
~~~~~~~~~~~~~

Fragmentos HTML de notificación que se muestran en la parte superior de vistas específicas. Una cadena vacía significa que no hay notificación para esa vista.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: notifications
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``search_top``
     - string
     - Notificación que se muestra en la página principal de búsqueda.
   * - ``advance_search``
     - string
     - Notificación que se muestra en la búsqueda avanzada.
   * - ``login``
     - string
     - Notificación que se muestra en el inicio de sesión.

facet_views
~~~~~~~~~~~

Array de grupos de vistas de consultas de faceta configurados. Devuelve un array vacío cuando no está definido.
Cada elemento tiene ``group_name`` y ``queries``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elementos de facet_views
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``group_name``
     - string
     - Nombre del grupo.
   * - ``queries``
     - object[]
     - Array de consultas de faceta de ese grupo. Cada elemento tiene ``label_key`` (string) y ``value`` (string).

filetype_options
~~~~~~~~~~~~~~~~

Array de opciones de faceta de tipo de archivo para el formulario de búsqueda avanzada.
Cada elemento tiene ``value`` y ``label_key``.

.. tabularcolumns:: |p{4.5cm}|p{2.5cm}|p{8cm}|
.. list-table:: Elementos de filetype_options
   :header-rows: 1
   :widths: 28 15 57

   * - Campo
     - Tipo
     - Descripción
   * - ``value``
     - string
     - Valor del tipo de archivo.
   * - ``label_key``
     - string
     - Clave de etiqueta.

Respuesta de error
------------------

.. tabularcolumns:: |p{4cm}|p{11cm}|
.. list-table:: Respuesta de error
   :header-rows: 1
   :widths: 25 75

   * - Código de estado
     - Descripción
   * - 400 Bad Request
     - Cuando se ha indicado un parámetro de la solicitud que no se puede decodificar (por ejemplo, ``?q=%ff``). El ``error.code`` es ``invalid_request``.
   * - 405 Method Not Allowed
     - Cuando se especifica un método HTTP no admitido.
   * - 500 Internal Server Error
     - Cuando se produce un error interno del servidor.
