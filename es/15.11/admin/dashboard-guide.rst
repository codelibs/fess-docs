==================
Panel de Control
==================

Descripción general
===================

El panel de control proporciona una herramienta de administración web para gestionar el clúster e índices de OpenSearch a los que accede |Fess|.

|image0|

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table:: Índices gestionados por |Fess|
   :header-rows: 1

   * - Nombre del índice
     - Descripción
   * - fess.yyyyMMddHHmmssSSS
     - Documentos indexados
   * - fess_log
     - Registro de accesos
   * - fess.suggest.yyyyMMddHHmmssSSS
     - Palabras de sugerencia
   * - fess_config
     - Configuración de |Fess|
   * - fess_user
     - Datos de usuarios/roles/grupos
   * - configsync
     - Configuración de diccionarios
   * - fess_suggest
     - Metadatos de sugerencias
   * - fess_suggest_array
     - Metadatos de sugerencias
   * - fess_suggest_badword
     - Lista de palabras no deseadas en sugerencias
   * - fess_suggest_analyzer
     - Metadatos de sugerencias
   * - fess_crawler
     - Información de rastreo

La parte que sigue a ``fess.`` y ``fess.suggest.`` es la fecha y hora de creación del índice (17 dígitos, ``yyyyMMddHHmmssSSS``).

Los nombres de índices que comienzan con un punto (.) son índices del sistema y no se muestran.
Para mostrar también los índices del sistema, active la casilla de verificación "Especiales".

Verificar el número de documentos indexados
============================================

El número de documentos indexados se muestra en el encabezado del índice fess. Para encontrar el índice, escriba ``fess.2`` en el filtro de índices («Filtrar índices por nombre...») como se muestra en la figura siguiente.

|image1|

Al hacer clic en el nombre de un índice, se muestra un menú de operaciones para el índice.
Si desea eliminar documentos indexados, elimínelos desde la pantalla de búsqueda administrativa. Tenga cuidado de no eliminarlos con "eliminar el índice".

.. |image0| image:: ../../../resources/images/es/15.11/admin/dashboard-1.png
.. |image1| image:: ../../../resources/images/es/15.11/admin/dashboard-2.png
.. pdf            :width: 400 px
