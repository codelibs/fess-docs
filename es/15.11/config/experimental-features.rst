.. _experimental-features:

==========================
Funciones experimentales
==========================

Una función experimental puede cambiar de forma incompatible o eliminarse en una versión futura. No se garantiza la migración de los datos de los índices o campos que haya creado. Los cambios, las eliminaciones y el paso a función estable se anuncian en las notas de la versión y en ``UPGRADING.md``. Si observa algún problema, háganoslo saber en el foro o por otra vía.

Cómo se gestionan
===================

- Todas las funciones experimentales están desactivadas de forma predeterminada. Nada cambia si no las activa.
- Cuando una función pasa a ser estable, se retira la marca de experimental y las notas de la versión lo indican.
- Una eliminación se describe en las notas de la versión y en ``UPGRADING.md``. Puede que no haya un periodo previo de obsolescencia.

Funciones experimentales de esta versión
==========================================

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - Función
     - Añadida en
     - Se activa con
     - Documentación
   * - Inicio de sesión con passkey (WebAuthn)
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - Almacén de sesiones en OpenSearch
     - 15.10
     - Variable de entorno ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - API de documentos similares
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - Resumen con IA
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary`, :doc:`../api/api-summary`
   * - Desafío para bots
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - Etiquetas de usuario
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide`, :doc:`../api/api-tag`
   * - Búsqueda semántica
     - 15.8
     - ``rank.fusion.mode`` distinto de ``keyword``
     - :doc:`search-semantic`
   * - Modo ``fusion`` de Rank Fusion
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - Chunking de contenido
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - Modo de búsqueda IA (RAG)
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`, :doc:`../api/api-chat`

Un plugin que utilice la búsqueda semántica, como ``fess-webapp-multimodal``, utiliza una función experimental.

Algunos conectores de almacenes de datos también son experimentales: consulte la columna «Experimental» de la tabla de :doc:`datastore/ds-support-matrix`. También son experimentales ``auth_type=oauth_client_credentials`` del :doc:`datastore/ds-salesforce` y la sincronización de permisos del :doc:`datastore/ds-atlassian`. No registran ninguna advertencia al arrancar.

Rank Fusion en el motor de búsqueda, que era experimental hasta la 15.10 (``rank.fusion.engine.enabled``), ya no es experimental: es ``rank.fusion.mode=hybrid`` (consulte :ref:`rank-fusion-mode`).

Registro al arrancar
======================

Cuando hay una función experimental activada, |Fess| escribe al arrancar una advertencia por cada una en ``fess.log``::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

Contacto
==========

- Foro: https://discuss.codelibs.org/c/FessEN/
- GitHub Issues: https://github.com/codelibs/fess/issues
