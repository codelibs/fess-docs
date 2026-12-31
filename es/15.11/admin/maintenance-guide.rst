===============
Mantenimiento
===============

Descripción general
===================

La página de mantenimiento se utiliza al ejecutar operaciones de datos del sistema.

|image0|

Método de operación
===================

.. note::

   Salvo la descarga de diagnóstico, las operaciones de esta página no se inician mientras haya un trabajo en ejecución en cualquier instancia, y la pantalla muestra los nombres de los trabajos en ejecución. Espere a que terminen o deténgalos y vuelva a intentarlo. Los trabajos que se ejecutan cada minuto, como ``Thumbnail Generator``, también cuentan mientras se ejecutan; si se muestra uno de ellos, vuelva a intentarlo al cabo de unos segundos. Un trabajo que se estaba ejecutando en una instancia detenida o reiniciada sigue contando hasta ``coordinator.heartbeat.ttl`` (3 minutos por defecto).

Reindexación
------------

Puede recrear un nuevo índice a partir del índice fess existente.
Se ejecuta cuando desea cambiar el mapeo del índice, etc.

.. note::

   Mientras se ejecuta una reindexación, los trabajos que escriben documentos fallan: los trabajos de rastreo (como ``Default Crawler``), ``Content Chunk Vector Indexer``, ``Tag Updater``, ``Label Updater`` y, si hay un impulso de puntuación (score booster) configurado, ``Score Updater``. Vuelva a ejecutarlos después de la reindexación o espere a su siguiente ejecución programada.


Parámetros de configuración
----------------------------

Actualizar alias
::::::::::::::::

Al habilitarlo, después de que se complete la reindexación, puede reasignar los alias fess.search y fess.update asignados al índice existente al nuevo índice.


Restablecer diccionarios
::::::::::::::::::::::::::

Al habilitarlo, puede restablecer la configuración de los diccionarios.

Si ``search_engine.type`` es ``vanilla`` o ``aws``, este elemento no se muestra.


Número de fragmentos
:::::::::::::::::::::

Puede especificar el número de fragmentos de OpenSearch (index.number_of_shards).


Número máximo de réplicas
::::::::::::::::::::::::::

Puede especificar el número máximo de réplicas de OpenSearch (index.auto_expand_replicas).


Reconstruir índice de configuración
-------------------------------------

Puede reconstruir los índices de configuración (fess_config, fess_user, fess_log) con los mapeos más recientes.
Esta operación se ejecuta en segundo plano. Realice una copia de seguridad de la configuración antes de ejecutar.

Mientras se reconstruye fess_config o fess_user, no se aceptan cambios en la configuración ni en los usuarios. Los cambios en la pantalla de administración y a través de la Admin API se rechazan (la Admin API devuelve HTTP 503), salvo detener un trabajo y las operaciones de mantenimiento. Los cambios de contraseña, passkeys, favoritos y etiquetas de usuario mediante la API v2 también reciben 503. También se rechaza el cambio de contraseña que pide la pantalla de inicio de sesión. Durante ese tiempo no se inician trabajos. La búsqueda, el chat y el inicio de sesión con contraseña siguen funcionando; el inicio de sesión con passkey puede fallar. Repita el cambio cuando la reconstrucción haya terminado.

Índices de destino
::::::::::::::::::

Seleccione los índices a reconstruir. Puede elegir entre fess_config, fess_user y fess_log.

Cargar datos predeterminados
::::::::::::::::::::::::::::

Al habilitarlo, se cargarán los datos predeterminados durante la reconstrucción. Los documentos existentes no se sobrescribirán.

Si la reconstrucción falla
::::::::::::::::::::::::::

La reconstrucción copia el índice original en un índice llamado ``<nombre del índice>.backup.<fecha y hora>``, vuelve a crear el original y copia de vuelta los documentos. Si el número de documentos restaurados no coincide, o si no se puede volver a crear el índice, la copia de seguridad no se elimina y ``fess.log`` muestra un mensaje como los siguientes. Siga estos pasos cuando el registro indique de este modo una copia de seguridad (``Keeping backup:``).

.. code-block:: text

    [Rebuild] Failed to restore fess_user.user: expected=4, actual=1. Keeping backup: fess_user.user.backup.20261217182017543. Recover the documents from it before rebuilding again.
    [Rebuild] Failed to recreate index: fess_user.user. Keeping backup: fess_user.user.backup.20261217182244555
    [Rebuild] Document count mismatch after rebuild: expected=10, actual=12 for fess_log.search_log. Keeping backup: fess_log.search_log.backup.20261217182244555

Una reconstrucción interrumpida, por ejemplo porque se fuerza la terminación del proceso, puede dejar una copia de seguridad sin escribir ningún mensaje de este tipo. En ese caso, puede que sea la única copia completa de los documentos. Siga los mismos pasos y tome los nombres de índice y de copia de seguridad de la lista del paso 1. Si el paso 1 no muestra ninguna copia de seguridad, no hay nada que copiar: vuelva a ejecutar la reconstrucción con los mismos índices de destino.

.. warning::

   No vuelva a ejecutar la reconstrucción hasta que haya terminado la recuperación. El índice incompleto sería el origen de la nueva reconstrucción, por lo que los documentos que faltan no volverían aunque esta tuviera éxito. Si ya la ha vuelto a ejecutar y hay varias copias de seguridad de un mismo índice, utilice la copia y el mensaje del registro de la primera ejecución fallida.

   Bloquee el acceso externo hasta que se copien los documentos si el registro indica ``Failed to recreate index`` (o si la reconstrucción se interrumpió) y ``fess_user.user`` no aparece en la lista o se creó después que la copia de seguridad, o si vuelve a crear ``fess_user.user`` en el paso 3. Puede crearse con los datos predeterminados al arrancar |Fess|, o sin reiniciar mediante una tarea ejecutada por |Fess|, de modo que el usuario ``admin`` puede iniciar sesión con la contraseña inicial.

Si no se pudo restaurar la información de los usuarios, es posible que no pueda iniciar sesión en la pantalla de administración, por lo que los pasos siguientes acceden directamente a OpenSearch. Sustituya ``http://localhost:9200`` por su punto de conexión y, si se requiere autenticación, añada opciones como ``-u`` de curl. Utilice los nombres de índice y de copia de seguridad que aparecen en el registro.

Las copias de la reconstrucción se ejecutan en OpenSearch y pueden continuar después de que |Fess| se haya detenido. Antes del paso 1, espere a que no haya ninguna copia en ejecución, es decir, a que ``nodes`` esté vacío en la respuesta de la siguiente solicitud. El número de documentos comparado antes puede inducir a error, y un índice que se elimina mientras todavía se está copiando en él puede volver a crearse con mapeos generados automáticamente.

.. code-block:: bash

    curl "http://localhost:9200/_tasks?actions=*reindex&pretty"

1. Compruebe el número de documentos y la fecha de creación de los índices.

   .. code-block:: bash

       curl "http://localhost:9200/_cat/indices/fess_config.*,fess_user.*,fess_log.*?v&h=index,docs.count,creation.date.string&s=index"

2. En la lista, compare la fecha de creación y el número de documentos del índice con los de su copia de seguridad. En cualquiera de los casos siguientes, el índice ya tiene los documentos. Omita los pasos 3 y 4 y vaya al paso 5.

   - El registro indica ``Failed to recreate index``, o no contiene ningún mensaje ``Keeping backup:`` para esta copia de seguridad (como tras una reconstrucción interrumpida), y el índice se creó antes que la copia de seguridad. Es el índice original, que no llegó a eliminarse.
   - El registro indica ``Document count mismatch`` y el índice aparece en la lista. Los documentos ya están restaurados.
   - El registro no contiene ningún mensaje ``Keeping backup:`` para esta copia de seguridad, el índice se creó después que ella, tiene al menos tantos documentos como ella y contiene sus propios datos anteriores a la reconstrucción, como su configuración y sus usuarios, y no solo los datos predeterminados. Ya está restaurado. Los datos predeterminados pueden sumar el mismo número que la copia de seguridad (en ``fess_user.user`` son únicamente el usuario ``admin``), así que el número por sí solo no lo demuestra.

   Si no se cumple ninguno, o si no está seguro, vaya al paso 3.

3. Si el índice no aparece en la lista, reinicie |Fess|. El índice se crea al arrancar con los mapeos correctos y los datos predeterminados. Si el índice existe, compruebe sus mapeos.

   .. code-block:: bash

       curl "http://localhost:9200/fess_user.user/_mapping?pretty"

   Si los mapeos están vacíos, o un campo que es ``keyword`` en la copia de seguridad aparece como ``text``, detenga |Fess|, elimine ese índice y vuelva a arrancar |Fess|. Al eliminarlo se pierde lo que se haya escrito en él desde la reconstrucción, así que, si lo necesita, cópielo antes en un índice con otro nombre. Si los mapeos son correctos, conserve el índice aunque le falten documentos: el paso 4 los añade.

   No ejecute el paso 4 mientras el índice no exista. Los mapeos se generarían automáticamente y |Fess| no funcionaría correctamente.

4. Copie los documentos desde la copia de seguridad y compruebe que ``failures`` esté vacío en la respuesta. Use la primera solicitud de abajo para un índice que solo tiene los datos predeterminados, como uno que |Fess| volvió a crear al arrancar: no está restaurado. Use la segunda para un índice que tiene sus propios datos pero menos documentos que la copia de seguridad, o si no está seguro: pueden faltar documentos.

   La primera solicitud sobrescribe los documentos con el mismo ID con los de la copia de seguridad, y los documentos eliminados después de la reconstrucción vuelven a aparecer. Los datos predeterminados que no están en la copia de seguridad, como un usuario ``admin`` que usted hubiera eliminado, permanecen después de la copia. Ajústelos si es necesario. Si el índice se ha modificado desde que se creó la copia de seguridad, guárdelo primero, por ejemplo copiándolo en un índice con otro nombre, o use la segunda solicitud.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user"}}'

   La segunda solicitud solo añade los documentos que faltan. Los documentos que ya están en el índice se quedan como están, incluidos los datos predeterminados que |Fess| carga al arrancar: el usuario ``admin``, los roles ``admin`` y ``guest`` y las tareas programadas predeterminadas. Sus cambios en ellos quedan solo en la copia de seguridad, así que compárelos antes de eliminarla. Los documentos eliminados también vuelven a aparecer en este caso.

   .. code-block:: bash

       curl -X POST "http://localhost:9200/_reindex?wait_for_completion=true&refresh=true" \
         -H "Content-Type: application/json" \
         -d '{"conflicts":"proceed","source":{"index":"fess_user.user.backup.20261217182017543"},"dest":{"index":"fess_user.user","op_type":"create"}}'

   Si ha copiado de vuelta ``fess_config.scheduled_job``, reinicie después |Fess| en todas las instancias. Un trabajo cuya hora programada llega mientras falta en el índice se retira de la programación, y copiarlo de vuelta al índice no basta para que vuelva a ejecutarse según lo programado.

5. Compruebe el número de documentos, el inicio de sesión y su configuración, y después elimine la copia de seguridad. Consérvela si el índice tiene menos documentos que ella y no los ha eliminado usted.

   .. code-block:: bash

       curl -X DELETE "http://localhost:9200/fess_user.user.backup.20261217182017543"

   Si la reconstrucción se interrumpió, vuelva a ejecutarla cuando haya tratado todas las copias de seguridad de la lista, con los mismos índices de destino (reconstruir solo ``fess_config``, por ejemplo, no desbloquea un índice de ``fess_user``). Un índice de usuarios puede seguir rechazando escrituras, de modo que falle al guardar un usuario, un rol o un grupo. La nueva reconstrucción lo corrige. Durante un máximo de ``coordinator.heartbeat.ttl`` (por defecto 3 minutos) después de que |Fess| se detuviera, la solicitud puede rechazarse porque la reconstrucción todavía figura como en ejecución; en ese caso, vuelva a intentarlo más tarde.

Recargar índice de documentos
------------------------------

Puede recargar el índice de documentos para reflejar la configuración del índice.
También es la forma de aplicar a las búsquedas los cambios de diccionario: los diccionarios
guardados se escriben en sus archivos de OpenSearch y, a continuación, se cierra y se abre el
índice al que apunta el alias ``fess.update``. Mientras el índice está cerrado no se puede buscar
en él. Consulte :ref:`dict-apply-changes`.

Si ``search_engine.type`` es ``vanilla`` o ``aws``, esta función no se muestra.


Índice del rastreador
---------------------

Puede eliminar el índice fess_crawler (información de rastreo).
No lo ejecute mientras el rastreador esté en ejecución.


Diagnóstico
-----------

Puede descargar un archivo zip de diagnóstico. El zip contiene los siguientes archivos en el directorio ``log<yyyyMMddHHmm>/``.

- Los archivos ``*.log`` y ``*.log.gz`` del directorio de registros (``fess.log``, ``fess-crawler.log``, ``audit.log``, ``searchlog.log``, etc.)
- ``system.properties`` (configuración del sistema) y ``fess_config.properties`` (configuración de la aplicación)
- ``fess_basic_config.bulk`` (contenido de los índices de configuración, como la configuración de rastreo, la de autenticación y las etiquetas; no incluye los tokens de acceso de la API de administración)
- ``es_cat_*.txt`` y ``es_*.json`` (salida de las API ``_cat`` de OpenSearch y estado del clúster, los nodos y las tareas)

Subir el ``fess_basic_config.bulk`` de este zip no restaura nada; para migrar la configuración, use los archivos que se descargan en la página :doc:`backup-guide`.

En ``system.properties`` y ``fess_config.properties``, los valores secretos se sustituyen por ``XXXXXXXX`` con la misma regla que usa la pantalla Información del Sistema. Esto incluye, por ejemplo, la clave secreta del almacenamiento, las URL de webhook (Slack y Google Chat), los secretos de cliente de SSO, las claves de API de LLM y de embedding, y la clave de cifrado de la aplicación (``app.cipher.key``). Las claves se conservan, por lo que sigue siendo posible ver qué ajustes existen.

.. note::

   Los archivos de registro no se enmascaran. En ``fess_basic_config.bulk`` se sustituyen por ``XXXXXXXX`` los siguientes valores: los de los encabezados de solicitud, las contraseñas de la autenticación web y de archivos, los valores de las líneas ``name=value`` de los parámetros y de los scripts de almacén de datos (las líneas con otro formato, por completo), los scripts de los trabajos programados, el script usado como reemplazo en un mapeo de rutas (después del nombre del motor) y los valores de los parámetros de consulta de las URL y rutas de las configuraciones de rastreo, los mapeos de rutas y las etiquetas. La información de usuario (``user:password@``) de esas URL y rutas se elimina. Los tokens de acceso no se incluyen. Todo lo demás se escribe tal como está almacenado. Revise el contenido antes de enviar el zip fuera de su organización.

.. |image0| image:: ../../../resources/images/es/15.11/admin/maintenance-1.png
